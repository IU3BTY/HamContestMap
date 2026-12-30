"""
Ham Contest Map v1.2 - mappe mondiali delle zone CQ (40) e ITU (90).

Fonti:
  zone: HB9HIL hamradio-zones-geojson (MIT) https://github.com/HB9HIL/hamradio-zones-geojson  (cqzones / ituzones.geojson)
  contorni dei continenti (livello "overlay"): Natural Earth 50m admin_0 (pubblico dominio)
Proiezione di Miller, longitudini -180..180 (i poligoni che passano la linea del cambio data vengono spezzati).
Uso:  python build_world.py cqzones.geojson ituzones.geojson ne_50m_admin_0_countries.geojson ../web/maps
"""
import json, math, sys
import numpy as np
import shapely
import coverage as CV
from build_maps import dp, path_d, area
from shapely.geometry import shape, box, mapping
from shapely.affinity import translate
from shapely.ops import unary_union

LAT_MAX = 84.0
SPACE = 2400.0


def miller(lon, lat):
    lat = max(-LAT_MAX, min(LAT_MAX, lat))
    return lon, -1.25 * math.degrees(math.log(math.tan(math.pi / 4 + 0.4 * math.radians(lat))))


def wrap(g):
    """porta i pezzi oltre +-180 dall'altra parte del mondo"""
    parts = [g.intersection(box(-180, -90, 180, 90))]
    for lo, hi, dx in ((180, 540, -360), (-540, -180, 360)):
        p = g.intersection(box(lo, -90, hi, 90))
        if not p.is_empty:
            parts.append(translate(p, dx, 0))
    return unary_union([p for p in parts if not p.is_empty]).buffer(0)


def rings_of(g):
    polys = [g] if g.geom_type == "Polygon" else list(getattr(g, "geoms", []))
    out = []
    for p in polys:
        if p.geom_type != "Polygon" or p.is_empty:
            continue
        out.append(list(p.exterior.coords))
        out += [list(i.coords) for i in p.interiors]
    return out


x0, y0 = miller(-180, LAT_MAX)
x1, y1 = miller(180, -LAT_MAX)
SC = SPACE / (x1 - x0)


def px(lon, lat):
    x, y = miller(lon, lat)
    return (round((x - x0) * SC) + 40, round((y - y0) * SC) + 40)


def proj_rings(g, tol, min_area):
    out = []
    for r in rings_of(g):
        pr = [miller(x, y) for x, y in r]
        if abs(area(pr)) < min_area:
            continue
        s = dp(pr, tol)
        if len(s) >= 4:
            out.append([(round((x - x0) * SC) + 40, round((y - y0) * SC) + 40) for x, y in s])
    return out


def build(src, key_num, key_loc, key_name, map_id, coast, out_dir, names_fn):
    shapes, names = {}, {}
    for f in json.load(open(src, encoding="utf-8"))["features"]:
        pr = f["properties"]
        code = str(pr[key_num])
        g = wrap(shape(f["geometry"]).buffer(0))
        rs = proj_rings(g, 0.25, 0.05)
        lat, lon = pr[key_loc]
        lx, ly = px(lon, lat)
        shapes[code] = {"d": path_d(rs), "label": [round(lx / 4, 1), round(ly / 4, 1)]}
        names[code] = names_fn(pr[key_name], code)
    W = SPACE + 80
    H = (y1 - y0) * SC + 80
    out = {"shapes": dict(sorted(shapes.items(), key=lambda kv: int(kv[0]))), "names": names, "foreign": {},
           "overlay": {"coast": {"d": coast}},
           "viewBox": [-10, -10, round(W / 4 + 20), round(H / 4 + 20)],
           "source": "Zones: HB9HIL hamradio-zones-geojson (MIT). Coastlines: Natural Earth 50m (public domain)."}
    json.dump(out, open(f"{out_dir}/{map_id}.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(map_id, len(shapes), out["viewBox"])


def itu_name(s, code):
    """prefissi DXCC elencati nella descrizione della zona: "ITU 28 · DL, E7, HA, ..." """
    import re
    pf = []
    for seg in s.split("#"):
        seg = seg.lstrip("!:")
        m = re.match(r"^([A-Z0-9/.]{1,7}):", seg)
        if m and any(ch.isdigit() for ch in m.group(1)) or (m and m.group(1).isalpha() and len(m.group(1)) <= 3):
            p = m.group(1)
            if p not in pf:
                pf.append(p)
    return f"ITU {code}" + (" · " + ", ".join(pf[:16]) + ("…" if len(pf) > 16 else "") if pf else "")


def main(cq, itu, ne0, out_dir):
    land = unary_union([shape(f["geometry"]).buffer(0) for f in json.load(open(ne0, encoding="utf-8"))["features"]])
    coast = path_d(proj_rings(land, 0.3, 0.15))
    build(cq, "cq_zone_number", "cq_zone_name_loc", "cq_zone_name", "cqz", coast, out_dir, lambda s, c: f"CQ {c} – {s}")
    build(itu, "itu_zone_number", "itu_zone_name_loc", "itu_zone_name", "ituz", coast, out_dir, itu_name)


if __name__ == "__main__":
    main(*sys.argv[1:5])


# v1.2.4: proiezione senza arrotondare e confini comuni puliti (vedi coverage.py)
def proj_float(g):
    def f(a):
        lat = np.clip(a[:, 1], -LAT_MAX, LAT_MAX)
        y = -1.25 * np.degrees(np.log(np.tan(np.pi / 4 + 0.4 * np.radians(lat))))
        return np.column_stack(((a[:, 0] - x0) * SC + 40, (y - y0) * SC + 40))
    return shapely.transform(g, f)


def clean_paths(items, skip=(), tol=0.5, eps=0.5, dec=1, min_area=0.4, land_out=None):
    """items: [(codice, geometria lon/lat gia' portata dentro +-180)] -> {codice: path}; le forme in skip (cerchi) restano sole.
    Copertura pulita e semplificata insieme: confini e coste comuni identici per i vicini; land_out riceve la terra (costa)."""
    from shapely.ops import unary_union
    keys = [k for k, _ in items]
    P = [proj_float(g) for _, g in items]
    idx = [i for i, k in enumerate(keys) if k not in skip]
    G = CV.simplify(CV.repair([P[i] for i in idx], eps), tol)
    for i, r in zip(idx, G):
        P[i] = r
    if land_out is not None:
        land_out.append(unary_union([g for g in G if not g.is_empty]))
    for i, k in enumerate(keys):
        if k in skip:
            P[i] = P[i].simplify(tol * 0.3)
    return {k: CV.path_d(P[i], dec, min_area if k not in skip else 0) for i, k in enumerate(keys)}
