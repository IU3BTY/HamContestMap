"""
Ham Contest Map v1.2.4 - mappe nuove (strumento di sviluppo, come build_maps.py):
  gridf.json  campi di locator Maidenhead (324), proiezione di Miller come la mappa delle zone CQ (cqz.json)
  cn.json     Cina: 31 province + Taiwan, Hong Kong, Macao = 34 moltiplicatori del WAPC (sigle GB/T 2260)
  br.json     Brasile: 26 stati + Distretto Federale (LABRE DX)
Fonti: Natural Earth 10m admin_0 / admin_1 (pubblico dominio); coste di gridf: quelle gia' in cqz.json.
  gridland.json confini e coste per la mappa dei quadrati di locator (VHF)
Uso:  python build_v124.py ne_admin1.geojson ne_admin0.geojson ../web/maps
"""
import json, math, sys
sys.path.insert(0, ".")
import build_maps as B

MSC = 2400 / 360


def millerY(lat):
    lat = max(-84, min(84, lat))
    return -1.25 * 180 / math.pi * math.log(math.tan(math.pi / 4 + 0.4 * lat * math.pi / 180))


MY0 = millerY(84)


def proj(lon, lat):
    return round((lon + 180) * MSC + 40), round((millerY(lat) - MY0) * MSC + 40)


def grid_fields(out_dir):
    cqz = json.load(open(f"{out_dir}/cqz.json", encoding="utf-8"))
    shapes, names = {}, {}
    for i in range(18):
        for j in range(18):
            code = chr(65 + i) + chr(65 + j)
            lo, la = i * 20 - 180, j * 10 - 90
            x0, y0 = proj(lo, min(la + 10, 84))
            x1, y1 = proj(lo + 20, max(la, -84))
            if y1 - y0 < 2:
                continue
            shapes[code] = {"d": f"M{x0} {y0}H{x1}V{y1}H{x0}Z", "label": [round((x0 + x1) / 8, 1), round((y0 + y1) / 8, 1)]}
            names[code] = f"{code} ({lo}..{lo + 20}°, {la}..{la + 10}°)"
    out = {"shapes": shapes, "names": names, "foreign": {}, "overlay": cqz["overlay"], "viewBox": cqz["viewBox"],
           "grid": 2, "labelScale": 0.9, "source": "Campi Maidenhead calcolati; coste: Natural Earth 50m (pubblico dominio)"}
    json.dump(out, open(f"{out_dir}/gridf.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("gridf", len(shapes), "campi")


CN_NAMES = {"BJ": "Beijing", "TJ": "Tianjin", "HE": "Hebei", "SX": "Shanxi", "NM": "Nei Mongol", "LN": "Liaoning", "JL": "Jilin",
            "HL": "Heilongjiang", "SH": "Shanghai", "JS": "Jiangsu", "ZJ": "Zhejiang", "AH": "Anhui", "FJ": "Fujian", "JX": "Jiangxi",
            "SD": "Shandong", "HA": "Henan", "HB": "Hubei", "HN": "Hunan", "GD": "Guangdong", "GX": "Guangxi", "HI": "Hainan",
            "CQ": "Chongqing", "SC": "Sichuan", "GZ": "Guizhou", "YN": "Yunnan", "XZ": "Xizang", "SN": "Shaanxi", "GS": "Gansu",
            "QH": "Qinghai", "NX": "Ningxia", "XJ": "Xinjiang", "TW": "Taiwan", "HK": "Hong Kong", "MO": "Macao"}


def country(ne1, ne0, out_dir, map_id, a3, codes, extra0, neigh, tol, min_area, names_fix=None):
    a1 = json.load(open(ne1, encoding="utf-8"))["features"]
    a0 = {f["properties"]["ADM0_A3"]: f for f in json.load(open(ne0, encoding="utf-8"))["features"]}
    feats = []
    for f in a1:
        p = f["properties"]
        if p["adm0_a3"] != a3:
            continue
        c = p["iso_3166_2"].split("-")[1]
        if c in codes:
            feats.append((c, p["name"], f["geometry"]))
    for iso, c in extra0.items():   # Taiwan, Hong Kong, Macao (entita' a se' in Natural Earth)
        feats.append((c, None, a0[iso]["geometry"]))
    lats = [pt[1] for _, _, g in feats for r in B.rings(g) for pt in r]
    k = math.cos(math.radians((min(lats) + max(lats)) / 2))
    pj = lambda r: [(x * k, -y) for x, y in r]
    by, names, big = {}, {}, {}
    for c, n, g in feats:
        if n:
            names.setdefault(c, n)
        for r in B.rings(g):
            pr = pj(r); a = abs(B.area(pr))
            if a > big.get(c, (0, None))[0]:
                big[c] = (a, pr)
    for c, n, g in feats:
        for r in B.rings(g):
            pr = pj(r); a = abs(B.area(pr))
            if a < min_area and a != big[c][0]:
                continue
            s = B.dp(pr, tol if a > min_area * 50 else tol / 6)
            if len(s) < 4:
                s = B.dp(pr, tol / 40)
            if len(s) >= 4:
                by.setdefault(c, []).append(s)
    xs = [p[0] for rs in by.values() for r in rs for p in r]; ys = [p[1] for rs in by.values() for r in rs for p in r]
    bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)
    sc = B.SPACE / max(bx1 - bx0, by1 - by0)
    px = lambda pt: (round((pt[0] - bx0) * sc) + 40, round((pt[1] - by0) * sc) + 40)
    shapes = {}
    for c, rs in sorted(by.items(), key=lambda kv: -big[kv[0]][0]):
        rpx = [[px(p) for p in r] for r in rs]
        lx, ly = px(B.label_point(big[c][1]))
        shapes[c] = {"d": B.path_d(rpx), "label": [round(lx / 4, 1), round(ly / 4, 1)]}
    B.relabel(shapes, {c: [[px(p) for p in r] for r in rs] for c, rs in by.items()})
    W, H = (bx1 - bx0) * sc + 80, (by1 - by0) * sc + 80
    m = 0.25 * max(bx1 - bx0, by1 - by0)
    foreign = {}
    for iso in neigh:
        f = a0.get(iso)
        if not f:
            continue
        rs = []
        for r in B.rings(f["geometry"]):
            pr = B.clip(pj(r), bx0 - m, by0 - m, bx1 + m, by1 + m)
            if len(pr) < 4 or abs(B.area(pr)) < min_area:
                continue
            s = B.dp(pr, tol * 1.5)
            if len(s) >= 4:
                rs.append([px(p) for p in s])
        if rs:
            foreign[iso] = {"d": B.path_d(rs)}
    if names_fix:
        names = dict(names_fix)
    out = {"shapes": shapes, "names": {c: names.get(c, c) for c in shapes}, "foreign": foreign,
           "viewBox": [-10, -10, round(W / 4 + 20), round(H / 4 + 20)], "source": "Natural Earth 10m (public domain)"}
    json.dump(out, open(f"{out_dir}/{map_id}.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(map_id, len(shapes), out["viewBox"], sorted(shapes))


def grid_land(ne0, out_dir, tol=0.04, min_area=0.02):
    """gridland.json: confini e coste (Natural Earth 10m semplificato) per la mappa dei quadrati di locator.
    Coordinate di Miller come la mappa mondiale, in decimi di unita'; un anello per riga: [x0,y0,x1,y1,...]."""
    rings = []
    for f in json.load(open(ne0, encoding="utf-8"))["features"]:
        for r in B.rings(f["geometry"]):
            if abs(B.area(r)) < min_area:
                continue
            s = B.dp([(x, max(-84, min(84, y))) for x, y in r], tol)
            if len(s) < 4:
                continue
            flat = []
            for lon, lat in s:
                X = round(((lon + 180) * MSC + 40) * 10); Y = round(((millerY(lat) - MY0) * MSC + 40) * 10)
                flat += [X, Y]
            rings.append(flat)
    json.dump({"rings": rings, "source": "Natural Earth 10m admin_0 (public domain)"}, open(f"{out_dir}/gridland.json", "w"), separators=(",", ":"))
    print("gridland", len(rings), "anelli", sum(len(r) for r in rings) // 2, "punti")


if __name__ == "__main__":
    ne1, ne0, od = sys.argv[1:4]
    grid_fields(od)
    country(ne1, ne0, od, "cn", "CHN", [c for c in CN_NAMES if c not in ("TW", "HK", "MO")], {"TWN": "TW", "HKG": "HK", "MAC": "MO"},
            ["MNG", "RUS", "KAZ", "KGZ", "TJK", "AFG", "PAK", "IND", "NPL", "BTN", "MMR", "LAO", "VNM", "PRK", "KOR", "JPN", "PHL"],
            0.03, 0.004, CN_NAMES)
    country(ne1, ne0, od, "br", "BRA", ["AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG", "PA", "PB", "PR",
                                         "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO"], {},
            ["ARG", "PRY", "URY", "BOL", "PER", "COL", "VEN", "GUY", "SUR", "FRA", "ECU", "CHL"], 0.03, 0.004)
    grid_land(ne0, od)
