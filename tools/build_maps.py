"""
Ham Contest Map - generatore delle mappe incluse nel programma (web/maps/*.json).

Strumento di sviluppo: non serve per usare il programma, solo per rigenerare le mappe.
Formato di uscita = lo stesso di web/prov.json della v1.0:
  {"shapes": {CODICE: {"d": "<path SVG>", "label": [x, y]}},
   "names":  {CODICE: "Nome"},
   "foreign": {ISO3: {"d": "<path SVG>"}},       # paesi confinanti, in grigio
   "viewBox": [x, y, w, h]}                       # i path vanno disegnati con scale(0.25)

Fonti (pubblico dominio):
  Natural Earth 10m admin_1  https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_1_states_provinces.geojson
  Natural Earth 10m admin_0  https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_countries.geojson
L'Italia NON viene rigenerata: si usa web/prov.json della v1.0 (110 province ARI, ISTAT 2025).

Uso:  python build_maps.py ne_admin1.geojson ne_admin0.geojson ../web/maps          (PL RO HU NL CH ES FR)
      python build_maps.py ne_admin1.geojson ne_admin0.geojson ../web/maps ru-ua    (Russia, Ucraina)
"""
import json
import math
import sys

# ---------------------------------------------------------------- codici dei regolamenti
SP = {"PL-ZP": "Z", "PL-PM": "F", "PL-KP": "P", "PL-WP": "W", "PL-LB": "B", "PL-WN": "J",
      "PL-PD": "O", "PL-MZ": "R", "PL-DS": "D", "PL-OP": "U", "PL-LD": "C", "PL-SK": "S",
      "PL-LU": "L", "PL-PK": "K", "PL-SL": "G", "PL-MA": "M"}
SP_NAMES = {"Z": "Zachodniopomorskie", "F": "Pomorskie", "P": "Kujawsko-Pomorskie", "W": "Wielkopolskie",
            "B": "Lubuskie", "J": "Warmińsko-Mazurskie", "O": "Podlaskie", "R": "Mazowieckie",
            "D": "Dolnośląskie", "U": "Opolskie", "C": "Łódzkie", "S": "Świętokrzyskie",
            "L": "Lubelskie", "K": "Podkarpackie", "G": "Śląskie", "M": "Małopolskie"}
HA_COUNTY = {"HU-BA": "BA", "HU-BE": "BE", "HU-BK": "BN", "HU-BU": "BP", "HU-BZ": "BO", "HU-CS": "CS",
             "HU-FE": "FE", "HU-GS": "GY", "HU-HB": "HB", "HU-HE": "HE", "HU-JN": "SZ", "HU-KE": "KO",
             "HU-NO": "NG", "HU-PE": "PE", "HU-SO": "SO", "HU-SZ": "SA", "HU-TO": "TO", "HU-VA": "VA",
             "HU-VE": "VE", "HU-ZA": "ZA"}
HA_URBAN = {"HU-BC": "BE", "HU-DE": "HB", "HU-DU": "FE", "HU-ED": "PE", "HU-EG": "HE", "HU-GY": "GY",
            "HU-HV": "CS", "HU-KM": "BN", "HU-KV": "SO", "HU-MI": "BO", "HU-NK": "ZA", "HU-NY": "SA",
            "HU-PS": "BA", "HU-SD": "CS", "HU-SF": "FE", "HU-SH": "VA", "HU-SK": "SZ", "HU-SN": "GY",
            "HU-SS": "TO", "HU-ST": "NG", "HU-TB": "KO", "HU-VM": "VE", "HU-ZE": "ZA"}
NL = {"NL-GE": "GD", "NL-ZE": "ZL", "NL-LI": "LB"}
ES = {"ES-OR": "OU", "ES-PM": "IB"}


def code_of(country, iso):
    c = iso.split("-")[1]
    if country == "POL":
        return SP.get(iso)
    if country == "ROU":
        return "BU" if c == "B" else c
    if country == "HUN":
        return HA_COUNTY.get(iso) or HA_URBAN.get(iso)   # citta' di contea = stessa contea
    if country == "NLD":
        return None if iso.startswith("NL-BQ") else NL.get(iso, c)
    if country == "CHE":
        return c
    if country == "ESP":
        return ES.get(iso, c)
    if country == "FRA":
        return c if (c.isdigit() or c in ("2A", "2B")) else None
    return None


# id, paese, paesi confinanti, tolleranza DP (gradi), area minima isole (gradi^2)
MAPS = [
    ("pl", "POL", ["DEU", "CZE", "SVK", "UKR", "BLR", "LTU", "RUS", "DNK", "SWE"], 0.010, 0.003),
    ("ro", "ROU", ["HUN", "SRB", "BGR", "UKR", "MDA"], 0.008, 0.003),
    ("hu", "HUN", ["AUT", "SVK", "UKR", "ROU", "SRB", "HRV", "SVN"], 0.005, 0.0008),
    ("nl", "NLD", ["BEL", "DEU"], 0.003, 0.001),
    ("ch", "CHE", ["FRA", "DEU", "AUT", "ITA", "LIE"], 0.0025, 0.0002),
    ("es", "ESP", ["PRT", "FRA", "AND", "MAR", "GIB"], 0.010, 0.002),
    ("fr", "FRA", ["ESP", "AND", "ITA", "CHE", "DEU", "LUX", "BEL", "MCO", "GBR"], 0.008, 0.002),
]

SPACE = 2400.0   # lato maggiore della mappa in unita' del path (scale 0.25 -> 600)


# ---------------------------------------------------------------- geometria
def dp(points, tol):
    n = len(points)
    if n < 4:
        return points
    keep = [False] * n
    keep[0] = keep[-1] = True
    stack = [(0, n - 1)]
    t2 = tol * tol
    while stack:
        a, b = stack.pop()
        ax, ay = points[a]
        bx, by = points[b]
        dx, dy = bx - ax, by - ay
        l2 = dx * dx + dy * dy
        best, idx = -1.0, -1
        for i in range(a + 1, b):
            px, py = points[i]
            if l2 == 0:
                d = (px - ax) ** 2 + (py - ay) ** 2
            else:
                t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
                d = (px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2
            if d > best:
                best, idx = d, i
        if best > t2 and idx > 0:
            keep[idx] = True
            stack.append((a, idx))
            stack.append((idx, b))
    return [p for p, k in zip(points, keep) if k]


def area(r):
    s = 0.0
    for i in range(len(r)):
        x1, y1 = r[i]
        x2, y2 = r[(i + 1) % len(r)]
        s += x1 * y2 - x2 * y1
    return s / 2


def rings(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"][0]]
    if geom["type"] == "MultiPolygon":
        return [p[0] for p in geom["coordinates"]]
    return []


def clip(ring, x0, y0, x1, y1):
    """Sutherland-Hodgman su rettangolo."""
    def cut(pts, inside, inter):
        out = []
        for i in range(len(pts)):
            cur, prev = pts[i], pts[i - 1]
            if inside(cur):
                if not inside(prev):
                    out.append(inter(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(inter(prev, cur))
        return out

    def ix(x):
        return lambda p, q: (x, p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]))

    def iy(y):
        return lambda p, q: (p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]), y)

    pts = ring
    for inside, inter in ((lambda p: p[0] >= x0, ix(x0)), (lambda p: p[0] <= x1, ix(x1)),
                          (lambda p: p[1] >= y0, iy(y0)), (lambda p: p[1] <= y1, iy(y1))):
        if not pts:
            break
        pts = cut(pts, inside, inter)
    return pts


def inside(pt, ring):
    x, y = pt
    c = False
    for i in range(len(ring)):
        x1, y1 = ring[i]
        x2, y2 = ring[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def label_point(ring):
    a = area(ring)
    if a == 0:
        return ring[0]
    cx = cy = 0.0
    for i in range(len(ring)):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % len(ring)]
        f = x1 * y2 - x2 * y1
        cx += (x1 + x2) * f
        cy += (y1 + y2) * f
    c = (cx / (6 * a), cy / (6 * a))
    # se il baricentro cade fuori (forme concave) prendi il centro del tratto interno piu' largo
    best = None
    ys = sorted(p[1] for p in ring)
    for frac in (0.5, 0.4, 0.6, 0.3, 0.7):
        y = c[1] if frac == 0.5 else ys[0] + (ys[-1] - ys[0]) * frac
        xs = []
        for i in range(len(ring)):
            x1, y1 = ring[i]
            x2, y2 = ring[i - 1]
            if (y1 > y) != (y2 > y):
                xs.append(x1 + (x2 - x1) * (y - y1) / (y2 - y1))
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            w = xs[j + 1] - xs[j]
            if best is None or w > best[0]:
                best = (w, ((xs[j] + xs[j + 1]) / 2, y))
        if frac == 0.5 and inside(c, ring) and best and abs(best[1][0] - c[0]) < best[0] / 3:
            return c
    return best[1] if best else c


def relabel(shapes, rings_px):
    """Etichette fuori dalle enclavi (es. Brandeburgo/Berlino, Brabante/Bruxelles, contee/citta' in VA)."""
    def near(pt, r, m=70):
        xs, ys = [q[0] for q in r], [q[1] for q in r]
        return min(xs) - m <= pt[0] <= max(xs) + m and min(ys) - m <= pt[1] <= max(ys) + m

    def hit(pt, code):  # dentro (o a ridosso) di un'enclave piu' piccola contenuta nella suddivisione
        big = max(rings_px[code], key=lambda x: abs(area(x)))
        return any((inside(pt, r) or (near(pt, r) and inside(r[0], big))) for c, rs in rings_px.items() if c != code
                   for r in rs if abs(area(r)) < abs(area(big)) / 4)
    for code, sh in shapes.items():
        lab = (sh["label"][0] * 4, sh["label"][1] * 4)
        if not hit(lab, code):
            continue
        main = max(rings_px[code], key=lambda r: abs(area(r)))
        xs, ys = [p[0] for p in main], [p[1] for p in main]
        best = None
        for i in range(1, 30):
            for j in range(1, 30):
                pt = (min(xs) + (max(xs) - min(xs)) * i / 30, min(ys) + (max(ys) - min(ys)) * j / 30)
                if not inside(pt, main) or hit(pt, code):
                    continue
                d = min((pt[0] - q[0]) ** 2 + (pt[1] - q[1]) ** 2 for rs in rings_px.values() for r in rs for q in r[::3])
                if best is None or d > best[0]:
                    best = (d, pt)
        if best:
            sh["label"] = [round(best[1][0] / 4, 1), round(best[1][1] / 4, 1)]


def path_d(rings_px):
    """rings in coordinate intere -> path SVG compatto come nella v1.0."""
    out = []
    start = None
    for r in rings_px:
        if start is None:
            seg = [f"m{r[0][0]} {r[0][1]}"]
        else:
            seg = [f"m{r[0][0] - start[0]} {r[0][1] - start[1]}"]
        start = r[0]
        nums = []
        px, py = r[0]
        for x, y in r[1:]:
            dx, dy = x - px, y - py
            if dx == 0 and dy == 0:
                continue
            nums.append(f"{dx} {dy}")
            px, py = x, y
        s = seg[0] + " " + " ".join(nums) + "z"
        out.append(s.replace(" -", "-"))
    return "".join(out)


def main(ne1, ne0, out_dir):
    a1 = json.load(open(ne1, encoding="utf-8"))["features"]
    a0 = {f["properties"]["ADM0_A3"]: f for f in json.load(open(ne0, encoding="utf-8"))["features"]}
    for map_id, country, neigh, tol, min_area in MAPS:
        feats = []
        for f in a1:
            p = f["properties"]
            if p["adm0_a3"] != country:
                continue
            code = code_of(country, p["iso_3166_2"])
            if code:
                urban = country == "HUN" and p["iso_3166_2"] in HA_URBAN
                feats.append((code, None if urban else p["name"], f["geometry"]))
        lats = [pt[1] for c, _, g in feats if c not in ("GC", "TF") for r in rings(g) for pt in r]
        lat0 = (min(lats) + max(lats)) / 2
        k = math.cos(math.radians(lat0))

        def proj(r, inset=False):
            if inset:   # Canarie spostate in un riquadro a sud-ovest della penisola
                r = [(x + 7.5, y + 6.6) for x, y in r]
            return [(x * k, -y) for x, y in r]   # y verso il basso come in SVG

        by_code, names, biggest = {}, {}, {}
        for code, name, g in feats:
            if name:
                names.setdefault(code, name)
            for r in rings(g):
                pr = proj(r, country == "ESP" and code in ("GC", "TF"))
                a = abs(area(pr))
                if a > biggest.get(code, (0, None))[0]:
                    biggest[code] = (a, pr)
        for code, name, g in feats:
            for r in rings(g):
                pr = proj(r, country == "ESP" and code in ("GC", "TF"))
                a = abs(area(pr))
                main_ring = biggest[code][1] is not None and a == biggest[code][0]
                if a < min_area and not main_ring:
                    continue
                s = dp(pr, tol)
                if len(s) < 4:
                    s = dp(pr, tol / 20)
                if len(s) >= 4:
                    by_code.setdefault(code, []).append(s)
        if map_id == "pl":
            names = dict(SP_NAMES)
        xs = [p[0] for rs in by_code.values() for r in rs for p in r]
        ys = [p[1] for rs in by_code.values() for r in rs for p in r]
        bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)
        sc = SPACE / max(bx1 - bx0, by1 - by0)

        def px(pt):
            return (round((pt[0] - bx0) * sc) + 40, round((pt[1] - by0) * sc) + 40)

        shapes = {}
        for code, rs in sorted(by_code.items(), key=lambda kv: -biggest[kv[0]][0]):  # i piu piccoli (enclavi) sopra
            rpx = [[px(p) for p in r] for r in rs]
            lab = label_point(biggest[code][1])
            lx, ly = px(lab)
            shapes[code] = {"d": path_d(rpx), "label": [round(lx / 4, 1), round(ly / 4, 1)]}
        relabel(shapes, {c: [[px(p) for p in r] for r in rs] for c, rs in by_code.items()})
        W = (bx1 - bx0) * sc + 80
        H = (by1 - by0) * sc + 80
        # paesi confinanti, ritagliati attorno alla mappa
        m = 0.25 * max(bx1 - bx0, by1 - by0)
        cx0, cy0, cx1, cy1 = bx0 - m, by0 - m, bx1 + m, by1 + m
        foreign = {}
        for iso in neigh:
            f = a0.get(iso)
            if not f:
                continue
            rs = []
            for r in rings(f["geometry"]):
                pr = clip(proj(r), cx0, cy0, cx1, cy1)
                if len(pr) < 4 or abs(area(pr)) < min_area:
                    continue
                s = dp(pr, tol * 1.5)
                if len(s) >= 4:
                    rs.append([px(p) for p in s])
            if rs:
                foreign[iso] = {"d": path_d(rs)}
        out = {"shapes": shapes, "names": {c: names.get(c, c) for c in shapes}, "foreign": foreign,
               "viewBox": [-10, -10, round(W / 4 + 20), round(H / 4 + 20)],
               "source": "Natural Earth 10m (public domain)"}
        json.dump(out, open(f"{out_dir}/{map_id}.json", "w", encoding="utf-8"),
                  ensure_ascii=False, separators=(",", ":"))
        print(map_id, len(shapes), "suddivisioni", out["viewBox"])


if __name__ == "__main__" and len(sys.argv) == 4:
    main(*sys.argv[1:4])


# ---------------------------------------------------------------- Russian DX e Ukrainian DX
# Le suddivisioni seguono le liste degli sponsor (rdxc.org/info e regolamento URDXC):
# la mappa visualizza i codici dei regolamenti e non esprime posizioni sui confini.
RDXC = {"RU-SPE": "SP", "RU-LEN": "LO", "RU-KO": "KO", "RU-KR": "KL", "RU-ARK": "AR", "RU-NEN": "NO",
        "RU-VLG": "VO", "RU-NGR": "NV", "RU-PSK": "PS", "RU-MUR": "MU", "RU-KGD": "KA",
        "RU-ORL": "OR", "RU-LIP": "LP", "RU-TVE": "TV", "RU-VOR": "VR", "RU-SMO": "SM", "RU-YAR": "YR",
        "RU-KOS": "KS", "RU-TUL": "TL", "RU-TAM": "TB", "RU-RYA": "RA", "RU-NIZ": "NN", "RU-IVA": "IV",
        "RU-VLA": "VL", "RU-KRS": "KU", "RU-KLU": "KG", "RU-BRY": "BR", "RU-BEL": "BO",
        "RU-VGG": "VG", "RU-SAR": "SA", "RU-PNZ": "PE", "RU-SAM": "SR", "RU-ULY": "UL", "RU-KIR": "KI",
        "RU-TA": "TA", "RU-ME": "MR", "RU-MO": "MD", "RU-UD": "UD", "RU-CU": "CU",
        "RU-KDA": "KR", "RU-KC": "KC", "RU-STA": "ST", "RU-KL": "KM", "RU-SE": "SO", "RU-ROS": "RO",
        "RU-CE": "CN", "RU-IN": "IN", "RU-AST": "AO", "RU-DA": "DA", "RU-KB": "KB", "RU-AD": "AD",
        "UA-43": "RK", "UA-40": "SE", "UA-14": "DO", "UA-09": "LU", "UA-23": "ZP", "UA-65": "HE",
        "RU-CHE": "CB", "RU-SVE": "SV", "RU-PER": "PM", "RU-TOM": "TO", "RU-KHM": "HM", "RU-YAN": "YN",
        "RU-TYU": "TN", "RU-OMS": "OM", "RU-NVS": "NS", "RU-KGN": "KN", "RU-ORE": "OB", "RU-KEM": "KE",
        "RU-BA": "BA", "RU-ALT": "AL", "RU-AL": "GA",
        "RU-KYA": "KK", "RU-KHA": "HK", "RU-YEV": "EA", "RU-SAK": "SL", "RU-MAG": "MG", "RU-AMU": "AM",
        "RU-CHU": "CK", "RU-PRI": "PK", "RU-BU": "BU", "RU-SA": "YA", "RU-IRK": "IR", "RU-ZAB": "ZK",
        "RU-KK": "HA", "RU-TY": "TU", "RU-KAM": "KT"}
RDXC_NAMES = {"MA": "Moscow city", "MO": "Moskovskaya obl."}
URDX = {"UA-71": "CH", "UA-74": "CR", "UA-77": "CN", "UA-12": "DN", "UA-14": "DO", "UA-26": "IF",
        "UA-63": "HA", "UA-65": "HE", "UA-68": "HM", "UA-35": "KI", "UA-32": "KO", "UA-30": "KV",
        "UA-09": "LU", "UA-46": "LV", "UA-48": "NI", "UA-51": "OD", "UA-53": "PO", "UA-56": "RI",
        "UA-59": "SU", "UA-61": "TE", "UA-05": "VI", "UA-07": "VO", "UA-21": "ZA", "UA-18": "ZH",
        "UA-23": "ZP", "UA-43": "KR", "UA-40": "SL"}


def lcc(lon0, lat1, lat2, lat0, wrap=True):
    """Conica conforme di Lambert, unita' ~ gradi (R = 180/pi)."""
    R = 180 / math.pi
    f1, f2, f0 = map(math.radians, (lat1, lat2, lat0))
    n = math.log(math.cos(f1) / math.cos(f2)) / math.log(math.tan(math.pi / 4 + f2 / 2) / math.tan(math.pi / 4 + f1 / 2))
    F = math.cos(f1) * math.tan(math.pi / 4 + f1 / 2) ** n / n
    r0 = R * F / math.tan(math.pi / 4 + f0 / 2) ** n

    def pr(lon, lat):
        if wrap and lon < 0:
            lon += 360
        r = R * F / math.tan(math.pi / 4 + math.radians(max(-89, min(89, lat))) / 2) ** n
        t = n * math.radians(lon - lon0)
        return (r * math.sin(t), r0 - r * math.cos(t))
    return pr


def build_custom(a1, a0, map_id, mapping, names_fix, proj, neigh, tol, min_area, out_dir, moscow=False, feats=None, extra=None):
    """feats (v1.2.1): elenco gia' pronto di (codice, nome, geometria); extra: campi aggiunti al JSON (es. cont)."""
    if feats is None:
        feats = []
        for f in a1:
            iso = f["properties"]["iso_3166_2"]
            if iso in mapping:
                feats.append((mapping[iso], f["properties"]["name"], f["geometry"]))
    if moscow:  # Natural Earth inverte i nomi di Mosca citta'/oblast: decide l'area
        ms = [f for f in a1 if f["properties"]["iso_3166_2"] in ("RU-MOS", "RU-MOW")]
        ar = [(abs(area([proj(x, y) for x, y in rings(f["geometry"])[0]])), f) for f in ms]
        ar.sort(key=lambda t: t[0])
        feats.append(("MA", None, ar[0][1]["geometry"]))
        feats.append(("MO", None, ar[1][1]["geometry"]))

    def P(r):
        return [(lambda p: (p[0], -p[1]))(proj(x, y)) for x, y in r]

    by_code, names, biggest = {}, {}, {}
    for code, name, g in feats:
        if name:
            names.setdefault(code, name)
        for r in rings(g):
            pr = P(r)
            a = abs(area(pr))
            if a > biggest.get(code, (0, None))[0]:
                biggest[code] = (a, pr)
    for code, name, g in feats:
        for r in rings(g):
            pr = P(r)
            a = abs(area(pr))
            if a < min_area and a != biggest[code][0]:
                continue
            s = dp(pr, tol)
            if len(s) < 4:
                s = dp(pr, tol / 20)
            if len(s) >= 4:
                by_code.setdefault(code, []).append(s)
    names.update(names_fix)
    xs = [p[0] for rs in by_code.values() for r in rs for p in r]
    ys = [p[1] for rs in by_code.values() for r in rs for p in r]
    bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)
    sc = SPACE / max(bx1 - bx0, by1 - by0)

    def px(pt):
        return (round((pt[0] - bx0) * sc) + 40, round((pt[1] - by0) * sc) + 40)
    shapes = {}
    for code, rs in sorted(by_code.items(), key=lambda kv: -biggest[kv[0]][0]):  # i piu piccoli (enclavi) sopra
        lab = label_point(biggest[code][1])
        lx, ly = px(lab)
        shapes[code] = {"d": path_d([[px(p) for p in r] for r in rs]), "label": [round(lx / 4, 1), round(ly / 4, 1)]}
    relabel(shapes, {c: [[px(p) for p in r] for r in rs] for c, rs in by_code.items()})
    W, H = (bx1 - bx0) * sc + 80, (by1 - by0) * sc + 80
    m = 0.15 * max(bx1 - bx0, by1 - by0)
    foreign = {}
    for iso in neigh:
        f = a0.get(iso)
        if not f:
            continue
        rs = []
        for r in rings(f["geometry"]):
            pr = clip(P(r), bx0 - m, by0 - m, bx1 + m, by1 + m)
            if len(pr) < 4 or abs(area(pr)) < min_area:
                continue
            s = dp(pr, tol * 1.5)
            if len(s) >= 4:
                rs.append([px(p) for p in s])
        if rs:
            foreign[iso] = {"d": path_d(rs)}
    out = {"shapes": shapes, "names": {c: names.get(c, c) for c in shapes}, "foreign": foreign,
           "viewBox": [-10, -10, round(W / 4 + 20), round(H / 4 + 20)], "source": "Natural Earth 10m (public domain)"}
    if extra:
        out.update(extra)
    json.dump(out, open(f"{out_dir}/{map_id}.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(map_id, len(shapes), "suddivisioni", out["viewBox"])


def main_ex(ne1, ne0, out_dir):
    a1 = json.load(open(ne1, encoding="utf-8"))["features"]
    a0 = {f["properties"]["ADM0_A3"]: f for f in json.load(open(ne0, encoding="utf-8"))["features"]}
    build_custom(a1, a0, "ru", RDXC, RDXC_NAMES, lcc(100, 52, 68, 60),
                 ["FIN", "EST", "LVA", "LTU", "BLR", "UKR", "POL", "GEO", "AZE", "KAZ", "MNG", "CHN", "PRK", "JPN", "NOR", "SWE"],
                 0.06, 0.02, out_dir, moscow=True)

    def eq(lon, lat, k=math.cos(math.radians(48.5))):
        return (lon * k, lat)
    build_custom(a1, a0, "ua", URDX, {"KO": "Kyiv oblast", "KV": "Kyiv city", "KR": "Crimea", "SL": "Sevastopol"}, eq,
                 ["POL", "SVK", "HUN", "ROU", "MDA", "BLR", "RUS"], 0.008, 0.003, out_dir)


if __name__ == "__main__" and len(sys.argv) > 4 and sys.argv[4] == "ru-ua":
    main_ex(*sys.argv[1:4])


# ---------------------------------------------------------------- v1.1: JIDX, LZ DX, Portugal Day, ARRL DX / CQ 160, RAC
# Numerazione JARL delle prefetture (scambio JIDX), dall'elenco WAJA
JARL = ["01", "02", "03", "06", "04", "05", "07", "14", "15", "16", "13", "12", "10", "11", "08", "28", "30", "29", "17",
        "09", "19", "18", "20", "21", "23", "22", "25", "27", "24", "26", "34", "32", "31", "35", "33", "37", "36", "38",
        "39", "40", "41", "42", "43", "44", "45", "46", "47"]   # nell'ordine ISO JP-01..JP-47
JA = {f"JP-{i + 1:02d}": n for i, n in enumerate(JARL)}
JA_NAMES = dict(zip(JARL, ["Hokkaido", "Aomori", "Iwate", "Miyagi", "Akita", "Yamagata", "Fukushima", "Ibaraki", "Tochigi",
                           "Gunma", "Saitama", "Chiba", "Tokyo", "Kanagawa", "Niigata", "Toyama", "Ishikawa", "Fukui",
                           "Yamanashi", "Nagano", "Gifu", "Shizuoka", "Aichi", "Mie", "Shiga", "Kyoto", "Osaka", "Hyogo",
                           "Nara", "Wakayama", "Tottori", "Shimane", "Okayama", "Hiroshima", "Yamaguchi", "Tokushima",
                           "Kagawa", "Ehime", "Kochi", "Fukuoka", "Saga", "Nagasaki", "Kumamoto", "Oita", "Miyazaki",
                           "Kagoshima", "Okinawa"]))
LZ = dict(zip([f"BG-{i:02d}" for i in range(1, 29)],
              ["BL", "BU", "VN", "VT", "VD", "VR", "GA", "DO", "KA", "KD", "LV", "MN", "PA", "PK", "PL", "PD", "RZ",
               "RS", "SS", "SL", "SM", "SF", "SO", "SZ", "TA", "HA", "SN", "YA"]))
CT = dict(zip([f"PT-{i:02d}" for i in range(1, 19)],
              ["AV", "BJ", "BR", "BG", "CB", "CO", "EV", "FR", "GD", "LR", "LX", "PG", "PT", "SR", "ST", "VC", "VR", "VS"]))
VE = {f"CA-{c}": c for c in ["AB", "BC", "MB", "NB", "NL", "NS", "NT", "NU", "ON", "PE", "QC", "SK", "YT"]}


def shift_geom(g, dx, dy):
    def sh(r):
        return [[x + dx, y + dy] for x, y in r]
    if g["type"] == "Polygon":
        return {"type": "Polygon", "coordinates": [sh(r) for r in g["coordinates"]]}
    return {"type": "MultiPolygon", "coordinates": [[sh(r) for r in poly] for poly in g["coordinates"]]}


def main_more(ne1, ne0, out_dir):
    a1 = json.load(open(ne1, encoding="utf-8"))["features"]
    a0 = {f["properties"]["ADM0_A3"]: f for f in json.load(open(ne0, encoding="utf-8"))["features"]}

    def eq(lat0):
        k = math.cos(math.radians(lat0))
        return lambda lon, lat: (lon * k, lat)
    for f in a1:   # Okinawa in riquadro nel mare a sud di Shikoku/Honshu
        if f["properties"]["iso_3166_2"] == "JP-47":
            f["geometry"] = shift_geom(f["geometry"], 9.0, 4.5)
    build_custom(a1, a0, "jp", JA, JA_NAMES, eq(36), ["KOR", "PRK", "RUS", "CHN", "TWN"], 0.012, 0.004, out_dir)
    build_custom(a1, a0, "bg", LZ, {"SF": "Sofia (citta')", "SO": "Sofia (regione)"}, eq(42.7),
                 ["ROU", "SRB", "MKD", "GRC", "TUR"], 0.006, 0.002, out_dir)
    build_custom(a1, a0, "pt", CT, {}, eq(39.5), ["ESP"], 0.004, 0.001, out_dir)
    us = {f["properties"]["iso_3166_2"]: f["properties"]["iso_3166_2"][3:] for f in a1
          if f["properties"]["adm0_a3"] == "USA" and f["properties"]["iso_3166_2"] not in ("US-AK", "US-HI")}
    build_custom(a1, a0, "na", {**us, **VE}, {}, lcc(-96, 38, 60, 50, False), ["MEX", "GRL", "CUB", "BHS"], 0.04, 0.08, out_dir)
    build_custom(a1, a0, "ca", VE, {}, lcc(-96, 50, 70, 60, False), ["USA", "GRL"], 0.05, 0.15, out_dir)


if __name__ == "__main__" and len(sys.argv) > 4 and sys.argv[4] == "more":
    main_more(*sys.argv[1:4])


# ---------------------------------------------------------------- v1.1: YU DX, UBA (province), WAG (distretti DARC)
YU = {"RS-00": "BGD", "RS-01": "SBB", "RS-02": "SBN", "RS-03": "SBT", "RS-04": "JBN", "RS-05": "ZBB", "RS-06": "JBB",
      "RS-07": "SRM", "RS-08": "MAC", "RS-09": "KOL", "RS-10": "POD", "RS-11": "BRA", "RS-12": "SUM", "RS-13": "POM",
      "RS-14": "BOR", "RS-15": "ZAJ", "RS-16": "ZLA", "RS-17": "MOR", "RS-18": "RAS", "RS-19": "RAN", "RS-20": "NIS",
      "RS-21": "TOP", "RS-22": "PIR", "RS-23": "JAB", "RS-24": "PCI"}
# comuni di Natural Earth raggruppati nei distretti della lista dello sponsor (YUDX)
YU_KOS = {"KOS": ["Priština", "Kosovo Polje", "Obilić", "Lipljan", "Glogovac", "Podujevo", "Štimlje", "Štrpce", "Uroševac", "Kačanik"],
          "KMO": ["Kosovska Mitrovica", "Leposavić", "Zubin Potok", "Zvečan", "Srbica", "Vučitrn"],
          "KPO": ["Gnjilane", "Kosovska Kamenica", "Novo Brdo", "Vitina"],
          "PEC": ["Peć", "Istok", "Klina", "Dečani", "Đakovica"],
          "PRI": ["Prizren", "Dragaš", "Orahovac", "Suva Reka", "Mališevo"]}
YU_NAMES = {"BGD": "Beograd", "BOR": "Borski", "BRA": "Braničevski", "JAB": "Jablanički", "JBB": "Južnobački",
            "JBN": "Južnobanatski", "KMO": "Kosovsko-mitrovački", "KOL": "Kolubarski", "KOS": "Kosovski",
            "KPO": "Kosovsko-pomoravski", "MAC": "Mačvanski", "MOR": "Moravički", "NIS": "Nišavski", "PCI": "Pčinjski",
            "PEC": "Pećki", "PIR": "Pirotski", "POD": "Podunavski", "POM": "Pomoravski", "PRI": "Prizrenski",
            "RAN": "Rasinski", "RAS": "Raški", "SBB": "Severnobački", "SBN": "Srednjebanatski", "SBT": "Severnobanatski",
            "SRM": "Sremski", "SUM": "Šumadijski", "TOP": "Toplički", "ZAJ": "Zaječarski", "ZBB": "Zapadnobački",
            "ZLA": "Zlatiborski"}
BE = {"BE-VAN": "AN", "BE-WBR": "BW", "BE-BRU": "BR", "BE-WHT": "HT", "BE-WLG": "LG", "BE-VLI": "LB", "BE-WLX": "LU",
      "BE-WNA": "NM", "BE-VOV": "OV", "BE-VBR": "VB", "BE-VWV": "WV"}
BE_NAMES = {"AN": "Antwerpen", "BW": "Brabant wallon", "BR": "Bruxelles / Brussel", "HT": "Hainaut", "LG": "Liège",
            "LB": "Limburg", "LU": "Luxembourg", "NM": "Namur", "OV": "Oost-Vlaanderen", "VB": "Vlaams-Brabant",
            "WV": "West-Vlaanderen"}
# distretti DARC (prima lettera del DOK) ricostruiti dai Kreise (NUTS 3): confini indicativi
DARC_BY_PREFIX = [("DEA12 DEA13 DEA16 DEA17 DEA31 DEA32 DEA36 DEA51 DEA52 DEA53 DEA54 DEA55 DEA56 DEA5C DEA1F", "L"),
                  ("DEA1", "R"), ("DEA2", "G"), ("DEA57 DEA58 DEA59 DEA5A DEA5B", "O"), ("DEA3 DEA4", "N"),
                  ("DE94 DE5 DE932 DE936", "I"), ("DE9", "H"), ("DE12 DE13", "A"), ("DE11 DE14", "P"),
                  ("DE24 DE25 DE26", "B"), ("DE21", "C"), ("DE27", "T"), ("DE22 DE23", "U"), ("DE3", "D"), ("DE6", "E"),
                  ("DE7", "F"), ("DEB", "K"), ("DEF", "M"), ("DEC", "Q"), ("DED", "S"), ("DE8", "V"), ("DEE", "W"),
                  ("DEG", "X"), ("DE4", "Y")]
DARC_NAMES = {"A": "Baden", "B": "Franken", "C": "Oberbayern", "D": "Berlin", "E": "Hamburg", "F": "Hessen",
              "G": "Köln-Aachen", "H": "Niedersachsen", "I": "Nordsee", "K": "Rheinland-Pfalz", "L": "Ruhrgebiet",
              "M": "Schleswig-Holstein", "N": "Westfalen-Nord", "O": "Westfalen-Süd", "P": "Württemberg", "Q": "Saar",
              "R": "Nordrhein", "S": "Sachsen", "T": "Schwaben", "U": "Bayern-Ost", "V": "Mecklenburg-Vorpommern",
              "W": "Sachsen-Anhalt", "X": "Thüringen", "Y": "Brandenburg"}


def darc_of(nuts):
    for prefs, d in DARC_BY_PREFIX:
        if any(nuts.startswith(p) for p in prefs.split()):
            return d
    return None


def main_v12(ne1, ne0, nuts3, out_dir):
    from shapely.geometry import shape, mapping
    from shapely.ops import unary_union
    a1 = json.load(open(ne1, encoding="utf-8"))["features"]
    a0 = {f["properties"]["ADM0_A3"]: f for f in json.load(open(ne0, encoding="utf-8"))["features"]}

    def eq(lat0):
        k = math.cos(math.radians(lat0))
        return lambda lon, lat: (lon * k, lat)

    def dissolve(groups):
        out = []
        for code, geoms in groups.items():
            u = unary_union([shape(g).buffer(0) for g in geoms]).buffer(0)
            out.append({"properties": {"iso_3166_2": "X-" + code, "name": None}, "geometry": mapping(u)})
        return out
    # YU: okrug serbi + comuni del Kosovo raggruppati secondo la lista YUDX
    kos = {}
    for f in a1:
        if f["properties"]["adm0_a3"] == "KOS":
            for code, names in YU_KOS.items():
                if f["properties"]["name"] in names:
                    kos.setdefault(code, []).append(f["geometry"])
    feats = [f for f in a1 if f["properties"]["iso_3166_2"] in YU] + dissolve(kos)
    mp = dict(YU, **{"X-" + c: c for c in kos})
    build_custom(feats, a0, "yu", mp, YU_NAMES, eq(44), ["HUN", "ROU", "BGR", "MKD", "ALB", "MNE", "BIH", "HRV"],
                 0.006, 0.002, out_dir)
    build_custom(a1, a0, "be", BE, BE_NAMES, eq(50.5), ["NLD", "DEU", "LUX", "FRA"], 0.003, 0.0008, out_dir)
    nf = json.load(open(nuts3, encoding="utf-8"))["features"]
    grp = {}
    for f in nf:
        i = f["properties"]["id"]
        if i.startswith("DE") and darc_of(i):
            grp.setdefault(darc_of(i), []).append(f["geometry"])
    build_custom(dissolve(grp), a0, "de", {"X-" + c: c for c in grp}, DARC_NAMES, eq(51),
                 ["DNK", "POL", "CZE", "AUT", "CHE", "FRA", "LUX", "BEL", "NLD"], 0.008, 0.004, out_dir)


if __name__ == "__main__" and len(sys.argv) > 5 and sys.argv[5] == "v12":
    main_v12(*sys.argv[1:5])


# ---------------------------------------------------------------- v1.1: OK/OM DX (kraje NUTS 3; i distretti sono gruppi)
OKOM_KRAJ = {"CZ010": "PHA", "CZ020": "STC", "CZ031": "JHC", "CZ032": "PLK", "CZ041": "KVK", "CZ042": "ULK", "CZ051": "LBK",
             "CZ052": "HKK", "CZ053": "PAK", "CZ063": "VYS", "CZ064": "JHM", "CZ071": "OLK", "CZ072": "ZLK", "CZ080": "MSK",
             "SK010": "BAK", "SK021": "TTK", "SK022": "TNK", "SK023": "NRK", "SK031": "ZAK", "SK032": "BBK", "SK041": "POK",
             "SK042": "KEK"}
OKOM_NAMES = {"PHA": "Praha", "STC": "Středočeský", "JHC": "Jihočeský", "PLK": "Plzeňský", "KVK": "Karlovarský",
              "ULK": "Ústecký", "LBK": "Liberecký", "HKK": "Královéhradecký", "PAK": "Pardubický", "VYS": "Vysočina",
              "JHM": "Jihomoravský", "OLK": "Olomoucký", "ZLK": "Zlínský", "MSK": "Moravskoslezský",
              "BAK": "Bratislavský", "TTK": "Trnavský", "TNK": "Trenčiansky", "NRK": "Nitriansky", "ZAK": "Žilinský",
              "BBK": "Banskobystrický", "POK": "Prešovský", "KEK": "Košický"}


def main_okom(ne1, ne0, nuts3, out_dir):
    a0 = {f["properties"]["ADM0_A3"]: f for f in json.load(open(ne0, encoding="utf-8"))["features"]}
    feats = [{"properties": {"iso_3166_2": f["properties"]["id"], "name": None}, "geometry": f["geometry"]}
             for f in json.load(open(nuts3, encoding="utf-8"))["features"] if f["properties"]["id"] in OKOM_KRAJ]
    k = math.cos(math.radians(49.6))
    build_custom(feats, a0, "okom", OKOM_KRAJ, OKOM_NAMES, lambda lon, lat: (lon * k, lat),
                 ["DEU", "POL", "AUT", "HUN", "UKR"], 0.006, 0.002, out_dir)


if __name__ == "__main__" and len(sys.argv) > 5 and sys.argv[5] == "okom":
    main_okom(*sys.argv[1:5])


# ---------------------------------------------------------------- v1.1: Mexico RTTY (stati, sigle FMRE)
XE = {"MX-AGU": "AGS", "MX-BCN": "BC", "MX-BCS": "BCS", "MX-CAM": "CAM", "MX-CHH": "CHH", "MX-CHP": "CHS", "MX-COA": "COA",
      "MX-COL": "COL", "MX-DIF": "DF", "MX-DUR": "DGO", "MX-MEX": "EMX", "MX-GRO": "GRO", "MX-GUA": "GTO", "MX-HID": "HGO",
      "MX-JAL": "JAL", "MX-MIC": "MIC", "MX-MOR": "MOR", "MX-NAY": "NAY", "MX-NLE": "NL", "MX-OAX": "OAX", "MX-PUE": "PUE",
      "MX-QUE": "QRO", "MX-ROO": "QTR", "MX-SIN": "SIN", "MX-SLP": "SLP", "MX-SON": "SON", "MX-TAB": "TAB", "MX-TAM": "TMS",
      "MX-TLA": "TLX", "MX-VER": "VER", "MX-YUC": "YUC", "MX-ZAC": "ZAC"}


def main_mx(ne1, ne0, out_dir):
    a1 = json.load(open(ne1, encoding="utf-8"))["features"]
    a0 = {f["properties"]["ADM0_A3"]: f for f in json.load(open(ne0, encoding="utf-8"))["features"]}
    k = math.cos(math.radians(24))
    build_custom(a1, a0, "mx", XE, {"DF": "Ciudad de México", "EMX": "Estado de México"}, lambda lon, lat: (lon * k, lat),
                 ["USA", "GTM", "BLZ"], 0.02, 0.01, out_dir)


if __name__ == "__main__" and len(sys.argv) > 4 and sys.argv[4] == "mx":
    main_mx(*sys.argv[1:4])


# ---------------------------------------------------------------- v1.1: UK/EI DX (regioni GB, contee EI, NI, isole della Corona)
UKREG = {"UKC": "NEA", "UKD": "NWE", "UKE": "YOR", "UKF": "EMI", "UKG": "WMI", "UKH": "EAS", "UKI": "LON", "UKJ": "SEA",
         "UKK": "SWE", "UKL": "WAL", "UKM": "SCO", "UKN": "NIR"}
UKREG_NAMES = {"NEA": "North East", "NWE": "North West", "YOR": "Yorkshire and the Humber", "EMI": "East Midlands",
               "WMI": "West Midlands", "EAS": "East of England", "LON": "London", "SEA": "South East", "SWE": "South West",
               "WAL": "Wales", "SCO": "Scotland", "NIR": "Northern Ireland", "IM": "Isle of Man", "JE": "Jersey", "GY": "Guernsey"}
EI = {"IE-CE": "CE", "IE-CN": "CN", "IE-CO": "CK", "IE-CW": "CL", "IE-D": "DU", "IE-DL": "DO", "IE-G": "GA", "IE-KE": "KD",
      "IE-KK": "KI", "IE-KY": "KE", "IE-LD": "LF", "IE-LH": "LH", "IE-LK": "LI", "IE-LM": "LT", "IE-LS": "LO", "IE-MH": "MT",
      "IE-MN": "MO", "IE-MO": "MA", "IE-OY": "OF", "IE-RN": "RO", "IE-SO": "SI", "IE-TA": "TI", "IE-WD": "WT", "IE-WH": "WM",
      "IE-WW": "WI", "IE-WX": "WX"}


def main_ukei(ne1, ne0, nuts3, out_dir):
    from shapely.geometry import shape, mapping
    from shapely.ops import unary_union
    a1 = json.load(open(ne1, encoding="utf-8"))["features"]
    a0 = {f["properties"]["ADM0_A3"]: f for f in json.load(open(ne0, encoding="utf-8"))["features"]}
    grp = {}
    for f in json.load(open(nuts3, encoding="utf-8"))["features"]:
        i = f["properties"]["id"]
        if i[:3] in UKREG:
            grp.setdefault(UKREG[i[:3]], []).append(f["geometry"])
    for f in a1:
        p = f["properties"]
        if p["iso_3166_2"] in EI:
            grp.setdefault(EI[p["iso_3166_2"]], []).append(f["geometry"])
    for c, code in (("IMN", "IM"), ("JEY", "JE"), ("GGY", "GY")):
        if c in a0:
            grp.setdefault(code, []).append(a0[c]["geometry"])
    feats = [{"properties": {"iso_3166_2": "X-" + c, "name": None},
              "geometry": mapping(unary_union([shape(g).buffer(0) for g in gs]).buffer(0))} for c, gs in grp.items()]
    names = dict(UKREG_NAMES)
    for f in a1:
        p = f["properties"]
        if p["iso_3166_2"] in EI:
            names.setdefault(EI[p["iso_3166_2"]], p["name"])
    k = math.cos(math.radians(54))
    build_custom(feats, a0, "ukei", {"X-" + c: c for c in grp}, names, lambda lon, lat: (lon * k, lat),
                 ["FRA", "BEL", "NLD"], 0.012, 0.002, out_dir)


if __name__ == "__main__" and len(sys.argv) > 5 and sys.argv[5] == "ukei":
    main_ukei(*sys.argv[1:5])
