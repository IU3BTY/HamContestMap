"""
Ham Contest Map v1.2.4 - confini puliti tra zone vicine (stati, regioni, province, contee).

Ogni forma era semplificata da sola: due vicini avevano confini diversi, con fessure sottili e
sovrapposizioni ("seghettato"). Qui le forme di una mappa diventano una copertura unica:
  1. sovrapposizioni piccole tolte (vince la forma disegnata sopra);
  2. fessure tra due o piu' vicini riempite e date al vicino con il confine comune piu' lungo;
  3. (facoltativo) semplificazione della copertura: ogni confine comune e' semplificato una volta sola,
     quindi resta identico per i due vicini (shapely.coverage_simplify, GEOS >= 3.12).
I path SVG si scrivono in coordinate relative con decimali (prima: numeri interi).

Uso diretto su mappe gia' fatte (conserva codici, nomi, etichette, viewBox):
    python coverage.py ../web/maps/fr.json [altre.json ...]
"""
import json
import re
import sys

import shapely
from shapely.geometry import Polygon, MultiPolygon, GeometryCollection
from shapely.ops import unary_union
from shapely.strtree import STRtree

_TOK = re.compile(r"[MmLlHhVvZz]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")


def decode_d(d):
    """path SVG (solo segmenti: M L H V Z, assoluti o relativi) -> lista di anelli [(x, y), ...]"""
    toks = _TOK.findall(d)
    rings, cur = [], []
    x = y = sx = sy = 0.0
    cmd = None
    i = 0
    while i < len(toks):
        t = toks[i]
        if t in "MmLlHhVvZz" and len(t) == 1 and t.isalpha():
            cmd = t
            i += 1
            if cmd in "Zz":
                if len(cur) >= 3:
                    rings.append(cur)
                cur = []
                x, y = sx, sy
            continue
        if cmd in ("M", "m"):
            nx, ny = float(toks[i]), float(toks[i + 1]); i += 2
            if cmd == "m":
                nx, ny = x + nx, y + ny
            if len(cur) >= 3:
                rings.append(cur)
            x, y = sx, sy = nx, ny
            cur = [(x, y)]
            cmd = "l" if cmd == "m" else "L"   # coppie successive = lineto
        elif cmd in ("L", "l"):
            nx, ny = float(toks[i]), float(toks[i + 1]); i += 2
            x, y = (x + nx, y + ny) if cmd == "l" else (nx, ny)
            cur.append((x, y))
        elif cmd in ("H", "h"):
            v = float(toks[i]); i += 1
            x = x + v if cmd == "h" else v
            cur.append((x, y))
        elif cmd in ("V", "v"):
            v = float(toks[i]); i += 1
            y = y + v if cmd == "v" else v
            cur.append((x, y))
        else:
            raise ValueError("comando di path non gestito: %r" % cmd)
    if len(cur) >= 3:
        rings.append(cur)
    return rings


def rings_to_geom(rings):
    """anelli (isole e buchi mescolati) -> poligono valido (pari-dispari, come i buchi delle enclavi)"""
    g = None
    for r in rings:
        p = shapely.make_valid(Polygon(r))
        p = unary_union([q for q in getattr(p, "geoms", [p]) if q.geom_type in ("Polygon", "MultiPolygon")]) if p.geom_type == "GeometryCollection" else p
        if p.is_empty:
            continue
        g = p if g is None else g.symmetric_difference(p)
    return polys_only(g) if g is not None else Polygon()


def polys_only(g):
    if g is None or g.is_empty:
        return Polygon()
    if g.geom_type in ("Polygon", "MultiPolygon"):
        return g
    parts = []
    for q in getattr(g, "geoms", []):
        q = polys_only(q)
        if not q.is_empty:
            parts += list(getattr(q, "geoms", [q]))
    return MultiPolygon([p for p in parts if p.geom_type == "Polygon"]) if parts else Polygon()


def repair(geoms, eps, max_overlap=0.2):
    """geoms: lista di poligoni (ordine di disegno) -> copertura senza fessure ne' sovrapposizioni, confini comuni identici
    (GEOS CoverageCleaner: le sovrapposizioni e le fessure piu' strette di eps vanno al vicino con il confine comune piu' lungo).
    Le forme sovrapposte in modo voluto (oltre max_overlap della piu' piccola: cerchi delle isole, enclavi disegnate sopra)
    restano fuori e non cambiano."""
    g = [polys_only(shapely.make_valid(x)) if not x.is_empty else x for x in geoms]
    tree = STRtree(g)
    over = set()
    for i in range(len(g)):
        if g[i].is_empty:
            continue
        for j in tree.query(g[i]):
            j = int(j)
            if j <= i or g[j].is_empty:
                continue
            a = g[i].intersection(g[j]).area
            if a > max_overlap * min(g[i].area, g[j].area):
                over.add(i if g[i].area < g[j].area else j)
    idx = [i for i in range(len(g)) if not g[i].is_empty and i not in over]
    res = shapely.coverage_clean([g[i] for i in idx], gap_width=eps, merge_strategy="longest_border")
    out = list(g)
    for i, r in zip(idx, res):
        r = polys_only(r)
        if not r.is_empty:
            out[i] = r
    return out


def simplify(geoms, tol, boundary=True):
    """semplificazione della copertura: i confini comuni restano identici per i due vicini"""
    idx = [i for i, x in enumerate(geoms) if not x.is_empty]
    out = list(geoms)
    if not idx or tol <= 0:
        return out
    res = shapely.coverage_simplify(shapely.from_wkb(shapely.to_wkb([geoms[i] for i in idx])), tol, simplify_boundary=boundary)
    for i, r in zip(idx, res):
        r = polys_only(shapely.make_valid(r))
        out[i] = r if not r.is_empty else geoms[i]
    return out


def _fmt(v):
    s = ("%.2f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def path_d(geom, dec=1, min_area=0.0):
    """poligono -> path SVG compatto (relativo, come path_d di build_maps, ma con decimali)"""
    m = 10 ** dec
    out = []
    start = None
    polys = list(getattr(geom, "geoms", [geom])) if not geom.is_empty else []
    for p in polys:
        if p.geom_type != "Polygon" or p.area < min_area:
            continue
        for ring in [p.exterior] + list(p.interiors):
            pts = []
            for x, y in ring.coords[:-1]:
                q = (round(x * m), round(y * m))
                if not pts or q != pts[-1]:
                    pts.append(q)
            if len(pts) > 1 and pts[0] == pts[-1]:
                pts.pop()
            if len(pts) < 3:
                continue
            if start is None:
                seg = "m%s %s" % (_fmt(pts[0][0] / m), _fmt(pts[0][1] / m))
            else:
                seg = "m%s %s" % (_fmt((pts[0][0] - start[0]) / m), _fmt((pts[0][1] - start[1]) / m))
            start = pts[0]
            nums = []
            px, py = pts[0]
            for x, y in pts[1:]:
                nums.append("%s %s" % (_fmt((x - px) / m), _fmt((y - py) / m)))
                px, py = x, y
            out.append((seg + " " + " ".join(nums) + "z").replace(" -", "-"))
    return "".join(out)


def fix_map(path, eps=None, tol=0.0, dec=1):
    """ripara una mappa gia' generata: forme e paesi confinanti grigi insieme, nello stesso ordine di disegno"""
    d = json.load(open(path, encoding="utf-8"))
    keys = [("foreign", k) for k in d.get("foreign", {})] + [("shapes", k) for k in d["shapes"]]
    geoms = []
    for sec, k in keys:
        try:
            geoms.append(rings_to_geom(decode_d(d[sec][k]["d"])))
        except ValueError as e:
            print(path, "saltata:", e)
            return False
    vb = d.get("viewBox", [0, 0, 100, 100])
    if eps is None:
        eps = max(1.5, 0.002 * max(vb[2], vb[3]) * 4)
    before = sum(1 for x in geoms if not x.is_empty)
    a0 = sum(x.area for x in geoms)
    g = repair(geoms, eps)
    a1 = sum(x.area for x in g)
    print("  %s: eps %.1f, area %+.2f%%" % (path.split("/")[-1], eps, 100 * (a1 - a0) / max(a0, 1e-9)))
    if tol:
        g = simplify(g, tol)
    for (sec, k), x, x0 in zip(keys, g, geoms):
        if x.is_empty:
            continue
        d[sec][k]["d"] = path_d(x, dec)
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    return before


if __name__ == "__main__":
    for f in sys.argv[1:]:
        n = fix_map(f)
        print(f, n, "forme")
