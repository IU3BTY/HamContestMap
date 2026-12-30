"""
Ham Contest Map v1.2 - mappa mondiale delle entita' DXCC (codice = prefisso principale del file CTY, come
<countryprefix> di N1MM+) e tabella dei prefissi per riconoscere il paese degli spot (web/cty.json).

Fonti: Natural Earth 50m admin_0 e 10m admin_1 (pubblico dominio); dati delle entita' e dei prefissi dal file
CTY di AD1C (country-files.com, copia in pyhamtools test/fixtures/cty.plist), uso libero.
Le entita' senza contorno (isole piccole) sono cerchi nella loro posizione.
v1.2.1: scrive anche maps/wae.json (WAE DX: entita' + aree di nominativo); con --wae solo quella.
Uso:  python build_dxcc.py cty.plist ne_10m_admin_0.geojson ne_10m_admin_1.geojson ../web [--wae]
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


# v1.2.1: WAE DX - aree di nominativo che valgono come moltiplicatori per le stazioni europee
# (regolamento WAEDC: W, VE, VK, ZL, ZS, JA, PY e RA8/RA9/RA0; la cifra conta, non il luogo: le zone sono indicative)
def _ab(d, pre):
    return {k: tuple(pre + x for x in v.split()) for k, v in d.items()}
WAE_AREAS = {
    "K": ("USA", _ab({"W1": "CT ME MA NH RI VT", "W2": "NJ NY", "W3": "DE DC MD PA", "W4": "AL FL GA KY NC SC TN VA",
                      "W5": "AR LA MS NM OK TX", "W6": "CA", "W7": "AZ ID MT NV OR UT WA WY", "W8": "MI OH WV",
                      "W9": "IL IN WI", "W0": "CO IA KS MN MO NE ND SD"}, "US-")),
    "VE": ("CAN", _ab({"VE1": "NS NL YT", "VE2": "QC PE", "VE3": "ON", "VE4": "MB", "VE5": "SK", "VE6": "AB", "VE7": "BC",
                       "VE8": "NT", "VE9": "NB", "VE0": "NU"}, "CA-")),
    "VK": ("AUS", _ab({"VK1": "ACT", "VK2": "NSW", "VK3": "VIC", "VK4": "QLD", "VK5": "SA", "VK6": "WA", "VK7": "TAS", "VK8": "NT"}, "AU-")),
    "ZL": ("NZL", _ab({"ZL1": "NTL AUK WKO BOP GIS", "ZL2": "HKB TKI MWT WGN", "ZL3": "TAS NSN MBH WTC CAN", "ZL4": "OTA STL"}, "NZ-")),
    "ZS": ("ZAF", _ab({"ZS1": "WC", "ZS2": "EC", "ZS3": "NC", "ZS4": "FS", "ZS5": "NL", "ZS6": "GT LP MP NW"}, "ZA-")),
    "JA": ("JPN", _ab({"JA0": "15 20", "JA1": "08 09 10 11 12 13 14 19", "JA2": "21 22 23 24", "JA3": "25 26 27 28 29 30",
                       "JA4": "31 32 33 34 35", "JA5": "36 37 38 39", "JA6": "40 41 42 43 44 45 46 47",
                       "JA7": "02 03 04 05 06 07", "JA8": "01", "JA9": "16 17 18"}, "JP-")),
    "PY": ("BRA", _ab({"PY1": "RJ ES", "PY2": "SP DF GO TO", "PY3": "RS", "PY4": "MG", "PY5": "PR SC", "PY6": "BA SE",
                       "PY7": "PE AL PB RN CE", "PY8": "PA AP AM MA PI RR RO AC", "PY9": "MT MS"}, "BR-")),
    "UA9": ("RUS", _ab({"RA9": "CHE SVE KGN TYU KHM YAN OMS NVS TOM KEM ALT AL",
                        "RA0": "KYA KHA YEV SAK MAG AMU CHU PRI BU SA IRK ZAB KK KAM TY"}, "RU-")),
}
WAE_NAMES = {"W1": "New England", "W2": "New York, New Jersey", "W3": "Pennsylvania, Maryland, Delaware, DC",
             "W4": "South-East USA", "W5": "South-Central USA", "W6": "California", "W7": "North-West USA",
             "W8": "Michigan, Ohio, West Virginia", "W9": "Illinois, Indiana, Wisconsin", "W0": "Central USA",
             "VE1": "Nova Scotia, Newfoundland, Yukon (VE1, VO1, VY1)", "VE2": "Québec, Labrador, PEI (VE2, VO2, VY2)",
             "VE3": "Ontario", "VE4": "Manitoba", "VE5": "Saskatchewan", "VE6": "Alberta", "VE7": "British Columbia",
             "VE8": "Northwest Territories", "VE9": "New Brunswick", "VE0": "Nunavut (VY0)",
             "VK1": "ACT", "VK2": "New South Wales", "VK3": "Victoria", "VK4": "Queensland", "VK5": "South Australia",
             "VK6": "Western Australia", "VK7": "Tasmania", "VK8": "Northern Territory",
             "ZL1": "North Island (north)", "ZL2": "North Island (south)", "ZL3": "South Island (north)", "ZL4": "South Island (south)",
             "ZS1": "Western Cape", "ZS2": "Eastern Cape", "ZS3": "Northern Cape", "ZS4": "Free State", "ZS5": "KwaZulu-Natal",
             "ZS6": "Gauteng, Limpopo, Mpumalanga, North West",
             "JA0": "Shin'etsu", "JA1": "Kanto", "JA2": "Tokai", "JA3": "Kinki", "JA4": "Chugoku", "JA5": "Shikoku", "JA6": "Kyushu, Okinawa",
             "JA7": "Tohoku", "JA8": "Hokkaido", "JA9": "Hokuriku",
             "PY1": "Rio de Janeiro, Espírito Santo", "PY2": "São Paulo, Goiás, Tocantins, DF", "PY3": "Rio Grande do Sul",
             "PY4": "Minas Gerais", "PY5": "Paraná, Santa Catarina", "PY6": "Bahia, Sergipe", "PY7": "North-East Brazil",
             "PY8": "North Brazil", "PY9": "Mato Grosso, Mato Grosso do Sul",
             "RA9": "Asiatic Russia (Urals, West Siberia): RA9 and RA8", "RA0": "Asiatic Russia (East Siberia, Far East)"}


def dot(v, polys):
    """cerchio di un'entita' senza contorno disegnabile: piccolo se sta dentro un altro paese (HB0, T7, HV, 3A, 4U1I),
    grande in mezzo al mare (isole)"""
    pt = Point(v["lon"], v["lat"])
    on_land = any(g.contains(pt) for _, g in polys)
    return pt.buffer(0.3 if on_land else 0.9, 12 if on_land else 8)


def coast_d(land):
    """v1.2.4: linea di costa dagli stessi dati 10m dei paesi, con decimali"""
    from coverage import path_d as cpd
    g = BW.proj_float(BW.wrap(land)).simplify(0.3)
    return cpd(g, 1, 0.4)


def write_wae(geo, ents, a1, web, polys, dots):
    geo = dict(geo)
    names = {e: ents[e]["name"] for e in geo}
    cont = {e: ents[e]["cont"] for e in geo}
    for e, (a3, areas) in WAE_AREAS.items():
        if e not in geo:
            continue
        geo.pop(e)
        for code, isos in areas.items():
            parts = [shape(f["geometry"]).buffer(0) for f in a1 if f["properties"].get("adm0_a3") == a3
                     and f["properties"].get("iso_3166_2") in isos and "Lord Howe" not in (f["properties"].get("name") or "")]
            if not parts:
                print("WAE: nessuna regione per", code)
                continue
            geo[code] = unary_union(parts).buffer(0)
            names[code] = WAE_NAMES.get(code, code)
            cont[code] = ents[e]["cont"]
    shapes = {}
    wg = {e: BW.wrap(g) for e, g in geo.items()}
    LAND = []
    ds = BW.clean_paths(list(wg.items()), skip=set(dots), land_out=LAND)   # v1.2.4: confini comuni identici
    for e, g in geo.items():
        g2 = wg[e]
        dd = ds[e]
        if not dd and e in ents:
            dd = BW.clean_paths([(e, dot(ents[e], polys))], skip={e})[e]
        if not dd:
            continue
        c = g2.representative_point()
        if e in dots:   # cerchi delle entita' piccole: etichetta sul punto CTY
            c = Point(ents[e]["lon"], ents[e]["lat"])
        lx, ly = BW.px(c.x, c.y)
        shapes[e] = {"d": dd, "label": [round(lx / 4, 1), round(ly / 4, 1)]}
    land = unary_union([g for _, g in polys])
    W = BW.SPACE + 80
    H = (BW.y1 - BW.y0) * BW.SC + 80
    order = sorted(shapes, key=lambda k: -geo[k].area)
    out = {"shapes": {k: shapes[k] for k in order}, "names": {k: names[k] for k in order}, "foreign": {},
           "overlay": {"coast": {"d": __import__("coverage").path_d(LAND[0], 1, 0.4)}}, "cont": {k: cont[k] for k in order},
           "labelScale": 0.55, "viewBox": [-10, -10, round(W / 4 + 20), round(H / 4 + 20)],
           "source": "Natural Earth (public domain); DXCC entities: AD1C CTY country files; WAE call areas"}
    json.dump(out, open(f"{web}/maps/wae.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("wae", len(shapes))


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
            geo[par] = geo[par].difference(g).buffer(0)   # v1.2.4: senza il bordo vuoto di 0,05 gradi (fessure tra le forme)
    # 3) cerchi per le entita' senza contorno
    dots = []
    for e, v in ents.items():
        if e not in geo:
            geo[e] = dot(v, polys)
            dots.append(e)
    print("cerchi:", len(dots))
    write_wae(geo, ents, a1, web, polys, dots)
    if "--wae" in sys.argv:
        return
    shapes, names = {}, {}
    wg = {e: BW.wrap(g) for e, g in geo.items()}
    LAND = []
    ds = BW.clean_paths(list(wg.items()), skip=set(dots), land_out=LAND)   # v1.2.4: confini comuni identici tra paesi vicini
    for e, g in wg.items():
        dd = ds[e]
        if not dd:   # forma troppo piccola: cerchio
            dd = BW.clean_paths([(e, dot(ents[e], polys))], skip={e})[e]
        c = g.representative_point() if e not in dots else Point(ents[e]["lon"], ents[e]["lat"])
        lx, ly = BW.px(c.x, c.y)
        shapes[e] = {"d": dd, "label": [round(lx / 4, 1), round(ly / 4, 1)]}
        names[e] = ents[e]["name"]
    from coverage import path_d as cpd
    coast = cpd(LAND[0], 1, 0.4)   # la stessa costa dei paesi
    W = BW.SPACE + 80
    H = (BW.y1 - BW.y0) * BW.SC + 80
    # i piu' piccoli disegnati sopra
    order = sorted(shapes, key=lambda k: -geo[k].area)
    out = {"shapes": {k: shapes[k] for k in order}, "names": names, "foreign": {}, "overlay": {"coast": {"d": coast}},
           "cont": {k: ents[k]["cont"] for k in order},  # v1.2.1: continente (zoom EU/AS/AF/NA/SA/OC)
           "labelScale": 0.55, "viewBox": [-10, -10, round(W / 4 + 20), round(H / 4 + 20)],
           "source": "Natural Earth (public domain); DXCC entities: AD1C CTY country files"}
    json.dump(out, open(f"{web}/maps/dxcc.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    json.dump({"source": "AD1C CTY country files (cty.plist)", "entities": ents, "prefixes": pfx},
              open(f"{web}/cty.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("dxcc", len(shapes), out["viewBox"])


if __name__ == "__main__":
    main(*sys.argv[1:5])
