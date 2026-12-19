"""
Ham Contest Map v1.2 - mappa mondiale delle entita' DXCC (codice = prefisso principale del file CTY, come
<countryprefix> di N1MM+) e tabella dei prefissi per riconoscere il paese degli spot (web/cty.json).

Fonti: Natural Earth 50m admin_0 e 10m admin_1 (pubblico dominio); dati delle entita' e dei prefissi dal file
CTY di AD1C (country-files.com, copia in pyhamtools test/fixtures/cty.plist), uso libero.
Le entita' senza contorno (isole piccole) sono cerchi nella loro posizione.
Uso:  python build_dxcc.py cty.plist ne_50m_admin_0.geojson ne_10m_admin_1.geojson ../web
"""
import json, math, plistlib, sys
from build_maps import dp, path_d, area
from shapely.geometry import shape, Point, box
from shapely.ops import unary_union
from shapely.affinity import translate
import build_world as BW

# entita' solo WAE (non DXCC): nella mappa DXCC valgono come l'entita' DXCC che le contiene
WAE = {"IT9": "I", "IG9": "I", "GM/s": "GM", "JW/b": "JW", "TA1": "TA", "4U1V": "OE"}
# entita' ricavate da regioni (admin_1 Natural Earth): prefisso -> (ADM0_A3, funzione sulle proprieta')
def _iso(*codes):
    return lambda p: p.get("iso_3166_2") in codes
SPLIT = {
    "IS": ("ITA", _iso("IT-88", "IT-SS", "IT-NU", "IT-CA", "IT-OR", "IT-SU", "IT-CI", "IT-VS", "IT-OG", "IT-OT")),
    "EA6": ("ESP", _iso("ES-PM")), "EA8": ("ESP", _iso("ES-GC", "ES-TF")), "EA9": ("ESP", _iso("ES-CE", "ES-ML")),
    "CU": ("PRT", _iso("PT-20")), "CT3": ("PRT", _iso("PT-30")),
    "TK": ("FRA", _iso("FR-2A", "FR-2B", "FR-20R", "FR-COR")),
    "SV9": ("GRC", lambda p: (p.get("name") or "").lower().startswith(("crete", "kriti")) or p.get("iso_3166_2") in ("GR-M", "GR-91", "GR-92", "GR-93", "GR-94")),
    "KL": ("USA", _iso("US-AK")), "KH6": ("USA", _iso("US-HI")),
    "HC8": ("ECU", _iso("EC-W")),
    "UA2": ("RUS", _iso("RU-KGD")),
    "GM": ("GBR", lambda p: p.get("geonunit") == "Scotland"), "GW": ("GBR", lambda p: p.get("geonunit") == "Wales"),
    "GI": ("GBR", lambda p: p.get("geonunit") == "Northern Ireland"),
    "VU4": ("IND", _iso("IN-AN")), "VU7": ("IND", _iso("IN-LD")),
    "JW": ("NOR", lambda p: "svalbard" in (p.get("name") or "").lower()), "JX": ("NOR", lambda p: "jan mayen" in (p.get("name") or "").lower()),
}
# Russia asiatica: distretti federali a est degli Urali
RU_AS = ("RU-ALT", "RU-AL", "RU-AMU", "RU-BU", "RU-CHE", "RU-CHU", "RU-IRK", "RU-KEM", "RU-KHA", "RU-KHM", "RU-KK", "RU-KYA",
         "RU-KAM", "RU-KGN", "RU-MAG", "RU-NVS", "RU-OMS", "RU-PRI", "RU-SA", "RU-SAK", "RU-SVE", "RU-TOM", "RU-TY", "RU-TYU",
         "RU-YAN", "RU-YEV", "RU-ZAB")


def main(plist, ne0, ne1, web):
    d = plistlib.load(open(plist, "rb"))
    ents, pfx = {}, {}
    for k, v in sorted(d.items(), key=lambda kv: bool(kv[1].get("ExactCallsign"))):
        e = WAE.get(v["Prefix"].lstrip("*"), v["Prefix"].lstrip("*"))
        if e not in ents and v["Prefix"].lstrip("*") not in WAE:
            ents[e] = {"name": v["Country"], "cq": v["CQZone"], "itu": v["ITUZone"], "cont": v["Continent"],
                       "lat": v["Latitude"], "lon": -v["Longitude"], "waeonly": v["Prefix"].startswith("*")}
    for k, v in d.items():
        e = WAE.get(v["Prefix"].lstrip("*"), v["Prefix"].lstrip("*"))
        key = ("=" if v.get("ExactCallsign") else "") + k
        pfx[key] = [e, v["CQZone"], v["ITUZone"]]
    print("entita'", len(ents), "prefissi", len(pfx))
    a0 = [f for f in json.load(open(ne0, encoding="utf-8"))["features"]]
    a1 = json.load(open(ne1, encoding="utf-8"))["features"]
    geo = {}       # prefisso -> geometria shapely
    used0 = {}
    # 1) paesi interi: il punto CTY dell'entita' cade nel paese (le entita' "divise" si trattano dopo)
    polys = [(f["properties"]["ADM0_A3"], shape(f["geometry"]).buffer(0)) for f in a0]
    npfx = {}
    for v in pfx.values():
        npfx[v[0]] = npfx.get(v[0], 0) + 1
    # le entita' principali (con piu' prefissi) prendono il paese; le isole lontane comprese nel paese restano cerchi
    for e, v in sorted(ents.items(), key=lambda kv: -npfx.get(kv[0], 0)):
        if e in SPLIT or e == "UA9" or v["waeonly"]:
            continue
        pt = Point(v["lon"], v["lat"])
        for a3, g in polys:
            if g.contains(pt) or g.distance(pt) < 0.05:
                if a3 in used0:   # gia' preso da un'altra entita': resta un punto
                    break
                used0[a3] = e
                geo[e] = g
                break
    # 2) entita' ricavate dalle regioni, tolte dal paese madre
    parent_of = {}
    for e, (a3, fn) in list(SPLIT.items()) + [("UA9", ("RUS", _iso(*RU_AS)))]:
        if e not in ents:
            continue
        parts = [shape(f["geometry"]).buffer(0) for f in a1 if f["properties"].get("adm0_a3") == a3 and fn(f["properties"])]
        if not parts:
            print("nessuna regione per", e)
            continue
        g = unary_union(parts).buffer(0)
        geo[e] = g
        par = used0.get(a3)
        if par and par in geo:
            geo[par] = geo[par].difference(g.buffer(0.05)).buffer(0)
    # 3) cerchi per le entita' senza contorno
    dots = []
    for e, v in ents.items():
        if e not in geo:
            geo[e] = Point(v["lon"], v["lat"]).buffer(0.9, 8)
            dots.append(e)
    print("cerchi:", len(dots))
    shapes, names = {}, {}
    for e, g in geo.items():
        g = BW.wrap(g)
        rs = BW.proj_rings(g, 0.15, 0.002)
        if not rs:
            g2 = Point(ents[e]["lon"], ents[e]["lat"]).buffer(0.9, 8)
            rs = BW.proj_rings(g2, 0.05, 0)
        c = g.representative_point() if e not in dots else Point(ents[e]["lon"], ents[e]["lat"])
        lx, ly = BW.px(c.x, c.y)
        shapes[e] = {"d": path_d(rs), "label": [round(lx / 4, 1), round(ly / 4, 1)]}
        names[e] = ents[e]["name"]
    land = unary_union([g for _, g in polys])
    coast = path_d(BW.proj_rings(land, 0.3, 0.15))
    W = BW.SPACE + 80
    H = (BW.y1 - BW.y0) * BW.SC + 80
    # i piu' piccoli disegnati sopra
    order = sorted(shapes, key=lambda k: -geo[k].area)
    out = {"shapes": {k: shapes[k] for k in order}, "names": names, "foreign": {}, "overlay": {"coast": {"d": coast}},
           "labelScale": 0.55, "viewBox": [-10, -10, round(W / 4 + 20), round(H / 4 + 20)],
           "source": "Natural Earth (public domain); DXCC entities: AD1C CTY country files"}
    json.dump(out, open(f"{web}/maps/dxcc.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    json.dump({"source": "AD1C CTY country files (cty.plist)", "entities": ents, "prefixes": pfx},
              open(f"{web}/cty.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("dxcc", len(shapes), out["viewBox"])


if __name__ == "__main__":
    main(*sys.argv[1:5])
