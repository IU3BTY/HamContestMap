# Ham Contest Map - mappa URC DX RTTY (v1.2.5). Strumento di sviluppo.
# I 1157 territori URC hanno solo un punto (coordinate della URC Territories List, unicomradioclub.com).
# Le aree sono APPROSSIMATE: ogni paese Natural Earth 10m (pubblico dominio) e' diviso tra i suoi
# territori con celle di Voronoi attorno ai loro punti; i territori minuscoli sono un cerchio.
import csv, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_qp as B
from shapely.geometry import shape, mapping, Point, MultiPoint, box
from shapely.ops import unary_union, voronoi_diagram
from shapely.strtree import STRtree
CSV, NE0, WEB = sys.argv[1:4]
T = [(r[0], r[1], int(r[2]) / 10, int(r[3]) / 10) for r in csv.reader(open(CSV))]
C = [(f['properties']['ADM0_A3'], shape(f['geometry']).buffer(0)) for f in json.load(open(NE0, encoding='utf-8'))['features']]
tree = STRtree([g for _, g in C])
TINY = ('4U', '1A', 'C7')      # sedi ONU/SMOM/WMO: dentro altre citta'
grp, circ = {}, []
seen = set()
for code, pfx, lat, lon in T:
    p = Point(lon, lat)
    while (round(p.x, 3), round(p.y, 3)) in seen: p = Point(p.x + 0.05, p.y + 0.03)
    seen.add((round(p.x, 3), round(p.y, 3)))
    if pfx.startswith(TINY): circ.append((code, pfx, p)); continue
    hit = [i for i in tree.query(p) if C[i][1].contains(p)]
    if not hit:
        i = tree.nearest(p)
        if C[i][1].distance(p) > 1.5: circ.append((code, pfx, p)); continue
        hit = [i]
    grp.setdefault(hit[0], []).append((code, pfx, p))
F = []
for i, pts in grp.items():
    g = C[i][1]
    if len(pts) == 1:
        gg = g if g.area >= 0.1 else unary_union([g, pts[0][2].buffer(0.35)])
        F.append((pts[0][0], f'{pts[0][0]} ({pts[0][1]})', mapping(gg))); continue
    env = g.envelope.buffer(5)
    vd = voronoi_diagram(MultiPoint([p for _, _, p in pts]), envelope=env)
    cells = list(vd.geoms)
    for code, pfx, p in pts:
        cell = [c for c in cells if c.contains(p)] or [min(cells, key=lambda c: c.distance(p))]
        part = cell[0].intersection(g)
        if part.is_empty or part.area < 0.1: part = unary_union([part, p.buffer(0.35)])
        F.append((code, f'{code} ({pfx})', mapping(part)))
for code, pfx, p in circ: F.append((code, f'{code} ({pfx})', mapping(p.buffer(0.35))))
used = set(grp)
nb = [{'properties': {'iso_3166_2': 'XX-' + C[i][0]}, 'geometry': mapping(C[i][1])} for i in range(len(C)) if i not in used]
print(len(F), 'territori', len(nb), 'paesi senza territori')
B.build('urctmp', F, nb, {}, [], WEB)
p, q = f'{WEB}/maps/qp_urctmp.json', f'{WEB}/maps/urc.json'
m = json.load(open(p, encoding='utf-8'))
m['source'] = ('URC Territories List (unicomradioclub.com): one point per territory; areas are approximate '
               '(Voronoi cells inside Natural Earth 10m countries, public domain)')
json.dump(m, open(q, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); os.remove(p)
print('urc', len(m['shapes']), 'forme', os.path.getsize(q) // 1024, 'KB')
