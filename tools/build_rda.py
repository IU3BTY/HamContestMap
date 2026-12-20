"""
Ham Contest Map v1.2.1 - mappa dei distretti RDA (web/maps/rda.json).

Strumento di sviluppo: non serve per usare il programma.
Stessa proiezione e stesse coordinate di web/maps/ru.json (le regioni restano quelle della mappa ru,
disegnate sopra come contorni); dentro, i confini dei distretti da OpenStreetMap.

Fonti:
  rda_eng.txt (elenco ufficiale RDA, https://rdaward.org)
  https://github.com/timurkanaz/Russia_geojson_OSM  (confini OSM admin_level 6, (c) OpenStreetMap contributors, ODbL)
  Natural Earth 10m admin_1 / admin_0 (le stesse di build_maps.py, per ricostruire la proiezione di ru.json)

Abbinamento automatico per nome (traslitterazione + somiglianza) dentro ogni regione:
  - distretto rurale trovato        -> il suo poligono
  - distretti urbani ("... of CITY")  -> tutti sulla forma della citta' (in OSM non hanno un confine proprio)
  - citta' fuse col distretto in OSM   -> sulla stessa forma del distretto
  - regioni senza dati (DO, LU, HE, ZP) e Mosca/San Pietroburgo/Sebastopoli -> sulla regione intera
  - distretti non trovati              -> nessuna forma (contano lo stesso, sono nell'elenco dei mancanti)
Scrive web/maps/rda.json e aggiorna i "groups" del profilo rda in web/profiles.json.

Uso: python build_rda.py rda_eng.txt <cartella Russia_geojson_OSM> ne_admin1.geojson ne_admin0.geojson ../web/maps
"""
import difflib
import glob
import json
import math
import re
import sys

import build_maps as B

R = {'AD': 'Adygea Republic', 'AL': 'Altai Region', 'AM': 'Amur Region', 'AO': 'Astrakhan region', 'AR': 'Arhangelsk region',
     'BA': 'Bashkortostan Republic', 'BO': 'Belgorod region', 'BR': 'Bryansk region', 'BU': 'Buryat Republic',
     'CB': 'Chelyabinsk Region', 'CK': 'Chukotka Autonomous Region', 'CN': 'Chechnya Republic', 'CU': 'Chuvashia Republic',
     'DA': 'Dagestan Republic', 'EA': 'Jewish Autonomous Region', 'GA': 'Altai Republic', 'HA': 'Khaksia Republic',
     'HK': 'Khabarovsk Region', 'HM': 'Khanty-Mansy Autonomous Region', 'IN': 'Ingushetia Republic', 'IR': 'Irkutsk Region',
     'IV': 'Ivanovo region', 'KA': 'Kaliningrad region', 'KB': 'Kabardino-Balkaria Republic',
     'KC': 'Karachayevo-Cherkessiya Republic', 'KE': 'Kemerovo Region', 'KG': 'Kaluga region', 'KI': 'Kirov Region',
     'KK': 'Krasnoyarsk Region', 'KL': 'Karelia region', 'KM': 'Kalmykia Republic', 'KN': 'Kurgan Region', 'KO': 'Komi region',
     'KR': 'Krasnodar region', 'KS': 'Kostroma region', 'KT': 'Kamchatka', 'KU': 'Kursk region', 'LO': 'Leningrad region',
     'LP': 'Lipetsk region', 'MD': 'Mordovia Republic', 'MG': 'Magadan', 'MO': 'Moscow Region', 'MR': 'Mari El Republic',
     'MU': 'Murmansk region', 'NN': 'Nizhny Novgorod Region', 'NO': 'Nenets Autonomous District', 'NS': 'Novosibirsk Region',
     'NV': 'Novgorod region', 'OB': 'Orenburg Region', 'OM': 'Omsk Region', 'OR': 'Orel region', 'PE': 'Penza Region',
     'PK': 'Primorskiy Region', 'PM': 'Perm Region', 'PS': 'Pskov region', 'RA': 'Ryazan region', 'RK': 'Crimea Republic',
     'RO': 'Rostov region', 'SA': 'Saratov Region', 'SE': 'Sevastopol', 'SL': 'Sakhalin', 'SM': 'Smolensk region',
     'SO': 'North Osetia Republic', 'SR': 'Samara Region', 'ST': 'Stavropol Region', 'SV': 'Sverdlovsk Region',
     'TA': 'Tatarstan', 'TB': 'Tambov region', 'TL': 'Tula region', 'TN': 'Tyumen Region', 'TO': 'Tom Region',
     'TU': 'Tyva Republic', 'TV': 'Tver region', 'UD': 'Udmurtia Republic', 'UL': 'Ulyanovsk Region', 'VG': 'Volgograd region',
     'VL': 'Vladimir region', 'VO': 'Vologda region', 'VR': 'Voronezh region', 'YA': 'Yakutia',
     'YN': 'Yamalo-Nenets Autonomous Region', 'YR': 'Yaroslavl region', 'ZK': 'Zabaikalskiy Region'}
RING_ONLY = {"MA", "SP", "SE"}   # citta' federali: tutti i distretti sulla regione intera

TR = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя',
              ['a', 'b', 'v', 'g', 'd', 'e', 'e', 'zh', 'z', 'i', 'y', 'k', 'l', 'm', 'n', 'o', 'p', 'r', 's', 't', 'u', 'f',
               'kh', 'ts', 'ch', 'sh', 'sch', '', 'y', '', 'e', 'yu', 'ya']))


def lat(s):
    return ''.join(TR.get(c, c) for c in s.lower())


def sk(s):
    s = s.lower().replace('kh', 'h')
    s = re.sub(r'ts|tz|tc', 'c', s)
    for a, b in [('sch', 'sh'), ('j', 'y'), ('iy', 'y'), ('yy', 'y'), ('ij', 'y'), ('ii', 'i'), ('w', 'v'), ('x', 'ks'),
                 ('ye', 'e'), ('yo', 'e'), ('io', 'e'), ('`', ''), ("'", '')]:
        s = s.replace(a, b)
    return re.sub(r'[^a-z]', '', s).replace('y', 'i')


def nr(s):  # nome RDA
    s = re.sub(r'/.*', '', s).lower()
    s = re.sub(r'\(.*?\)', '', s)
    s = re.sub(r'\b(area|district|city|of|town|okrug|ulus|kozhuun|raion|rayon|region|the|municipal|urban|administration|territory|zato|g\.)\b', ' ', s)
    return sk(s)


def no(s):  # nome OSM
    s = lat(s).replace('gorod-geroy', ' ')
    s = re.sub(r'\b(rayon|raion|gorodskoy|okrug|munitsipalnyy|munitsipalnyi|ulus|kozhuun|gorod|zato|selskoe|poselenie|r-n|kray|oblasti|oblast|mo|go)\b', ' ', s)
    return sk(s)


CITYRE = re.compile(r'^(.*?)\s+(?:DISTRICT|AREA)\s*(?:OF\s+)?(?:THE\s+)?(?:CITY\s+OF\s+)?([A-Z][A-Z\-\.` ]+?)\s*$', re.I)


def score(a, b):
    return difflib.SequenceMatcher(None, a, b).ratio()


def by_prefix(a, fs):
    """Citta' scritta diversamente (Kemerovo / Kemerovsky, Taiga / Tayginsky): stesso inizio del nome."""
    best = (0, None)
    for i, (n, g) in enumerate(fs):
        b = no(n)
        k = 0
        while k < min(len(a), len(b)) and a[k] == b[k]:
            k += 1
        if k >= min(5, len(a) - 1) and k >= 4:
            best = max(best, (k + (0.5 if 'район' not in n.lower() else 0), i))
        elif len(b) >= 6 and b in a:   # Nizhny Novgorod -> "Новгород"
            best = max(best, (len(b) - 1, i))
    return best[1]


def read_rda(fn):
    rda, regions = {}, {}
    for line in open(fn, encoding='ascii', errors='replace').read().splitlines():
        m = re.match(r'^\s*(.+?)\s+\(([A-Z]{2})\)\s+UA', line)
        if m and not re.match(r'^[A-Z]{2}-\d', line):
            regions[m.group(2)] = m.group(1).strip()
        m = re.match(r'^([A-Z]{2})-(\d{2,3})\s+(.*)$', line)
        if not m:
            continue
        nm = re.split(r'\t+', m.group(3).strip())[0].strip()
        if nm.lower().startswith('deleted'):
            continue
        rda[m.group(1) + m.group(2)] = (m.group(1), nm)
    return rda, regions


def main(rda_fn, osm_dir, ne1, ne0, out_dir):
    rda, regnames = read_rda(rda_fn)
    files = {p.split('_')[-1][:-8]: p for p in glob.glob(osm_dir + "/GeoJson's/Regions/**/*.geojson", recursive=True)
             + glob.glob(osm_dir + "/GeoJson's/Cities/*.geojson")}
    osm = {}
    for pf, v in R.items():
        fs = json.load(open(files[v], encoding='utf-8'))['features']
        osm[pf] = [(f['properties'].get('district') or f['properties'].get('name') or '', f['geometry']) for f in fs]

    # --- abbinamento
    kind = {}
    for code, (pf, nm) in rda.items():
        if pf not in osm or pf in RING_ONLY:
            kind[code] = ('ring', None, 0)
            continue
        fs, nn = osm[pf], re.sub(r'/.*', '', nm).strip()
        m = CITYRE.match(nn)
        if m and (re.search(r'\bDISTRICT\b', nn, re.I) or re.search(r'\b(AREA|REGION)\s+OF\b', nn, re.I)) and (re.search(r'\bOF\b', nn, re.I) or len(m.group(2).split()) <= 3):
            cn = sk(m.group(2).upper().replace('ST.', 'SANKT'))
            b = max(((score(cn, no(n)), i) for i, (n, g) in enumerate(fs)), default=(0, -1))
            if b[0] >= 0.8:
                kind[code] = ('city', b[1], b[0])
                continue
            i = by_prefix(cn, fs)
            if i is not None:
                kind[code] = ('city', i, 0.79)
                continue
        a, is_area = nr(nm), bool(re.search(r'\b(AREA|RAION|RAYON|ULUS|KOZHUUN)\b', nm, re.I))
        best = (0, -1)
        for i, (n, g) in enumerate(fs):
            s = score(a, no(n))
            if 'район' in n.lower():     # "Xsky AREA" -> "Xский район"; la citta' X no
                s += 0.04 if is_area else -0.04
            best = max(best, (s, i))
        kind[code] = ('poly', best[1], best[0])
    own = {}
    for code, (t, i, s) in sorted(kind.items(), key=lambda kv: -kv[1][2]):
        if t != 'poly':
            continue
        if s >= 0.8 and (rda[code][0], i) not in own:
            own[(rda[code][0], i)] = code
        else:
            kind[code] = ('dot', i if s >= 0.7 else by_prefix(nr(rda[code][1]), osm[rda[code][0]]), s)

    # --- proiezione identica a ru.json
    a1 = json.load(open(ne1, encoding='utf-8'))['features']
    a0 = {f['properties']['ADM0_A3']: f for f in json.load(open(ne0, encoding='utf-8'))['features']}
    proj = B.lcc(100, 52, 68, 60)
    feats = [(B.RDXC[f['properties']['iso_3166_2']], f['properties']['name'], f['geometry']) for f in a1
             if f['properties']['iso_3166_2'] in B.RDXC]
    ms = sorted([f for f in a1 if f['properties']['iso_3166_2'] in ('RU-MOS', 'RU-MOW')],
                key=lambda f: abs(B.area([proj(x, y) for x, y in B.rings(f['geometry'])[0]])))
    feats += [('MA', None, ms[0]['geometry']), ('MO', None, ms[1]['geometry'])]

    def P(r):
        return [(lambda p: (p[0], -p[1]))(proj(x, y)) for x, y in r]
    biggest, pts = {}, []
    for code, name, g in feats:
        for r in B.rings(g):
            pr = P(r)
            if abs(B.area(pr)) > biggest.get(code, (0,))[0]:
                biggest[code] = (abs(B.area(pr)), pr)
    for code, name, g in feats:
        for r in B.rings(g):
            pr = P(r)
            if abs(B.area(pr)) < 0.02 and abs(B.area(pr)) != biggest[code][0]:
                continue
            s = B.dp(pr, 0.06)
            if len(s) < 4:
                s = B.dp(pr, 0.003)
            if len(s) >= 4:
                pts += s
    bx0, by0 = min(p[0] for p in pts), min(p[1] for p in pts)
    sc = B.SPACE / max(max(p[0] for p in pts) - bx0, max(p[1] for p in pts) - by0)

    def px(pt):
        return (round((pt[0] - bx0) * sc) + 40, round((pt[1] - by0) * sc) + 40)

    ru = json.load(open(out_dir + '/ru.json', encoding='utf-8'))

    shapes, names = {}, {}

    def poly(g):
        rs = []
        for r in B.rings(g):
            pr = [px(p) for p in B.dp(P(r), 0.008)]
            pr = [p for j, p in enumerate(pr) if j == 0 or p != pr[j - 1]]
            if len(pr) >= 4 and abs(B.area(pr)) >= 2:
                rs.append(pr)
        if not rs:   # citta' piccola: niente semplificazione, coordinate con un decimale
            for r in B.rings(g):
                pr = [((p[0] - bx0) * sc + 40, (p[1] - by0) * sc + 40) for p in P(r)]
                if len(pr) >= 3:
                    rs.append(pr)
            if not rs:
                return None
            big = max(rs, key=lambda r: abs(B.area(r)))
            lab = B.label_point(big)
            d = "".join("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in B.dp(r, 0.3)) + "Z" for r in rs)
            return {"d": d, "label": [round(lab[0] / 4, 1), round(lab[1] / 4, 1)]}
        lab = B.label_point(max(rs, key=lambda r: abs(B.area(r))))
        return {"d": B.path_d(rs), "label": [round(lab[0] / 4, 1), round(lab[1] / 4, 1)]}

    def nice(nm):
        t = re.sub(r'\s+', ' ', re.sub(r'\s*/\s*incl\..*$', '', nm, flags=re.I)).strip(' /')
        return ' '.join(w.capitalize() if w.lower() not in ('of', 'and') else w.lower() for w in t.split())
    # gruppi: codice RDA -> forma. Una forma per distretto; citta' (piu' distretti urbani) = una forma sola;
    # citta' federali e regioni senza dati = la regione intera; distretti senza confine = nessuna forma
    gmap = {}
    for (pf, i), code in own.items():
        sh = poly(osm[pf][i][1])
        if sh:
            shapes[code] = sh
            gmap[code] = code
            names[code] = nice(rda[code][1]) + ' · ' + ru['names'].get(pf, pf)
    owner = {k: c for k, c in own.items() if c in shapes}
    for code, (t, i, s) in sorted(kind.items()):
        if code in gmap:
            continue
        pf = rda[code][0]
        if t == 'ring':
            if pf not in shapes:
                shapes[pf] = {"d": ru['shapes'][pf]['d'], "label": ru['shapes'][pf]['label']}
                names[pf] = ru['names'].get(pf, pf)
            gmap[code] = pf
        elif i is not None:
            if (pf, i) in owner:
                gmap[code] = owner[(pf, i)]
            else:
                key = f"{pf}_{i}"
                if key not in shapes:
                    sh = poly(osm[pf][i][1])
                    if not sh:
                        continue
                    shapes[key] = sh
                    m = CITYRE.match(re.sub(r'/.*', '', rda[code][1]).strip()) if t == 'city' else None
                    if m:   # nome della citta' come nell'elenco RDA (Nizhny Novgorod, non "Новгород")
                        nm = m.group(2).strip().title()
                    else:
                        nm = lat(re.sub(r'город-герой|городской округ|город|район', '', osm[pf][i][0], flags=re.I).strip()).title()
                    names[key] = nm + ' · ' + ru['names'].get(pf, pf)
                gmap[code] = key
    for code, (pf, nm) in rda.items():   # anche i distretti senza forma hanno il nome (elenco mancanti)
        names.setdefault(code, nice(nm) + ' · ' + ru['names'].get(pf, pf))
    # contorni delle regioni dagli stessi dati OSM dei distretti (cosi' i confini combaciano); senza dati: Natural Earth
    from shapely.geometry import shape as shp
    from shapely.ops import unary_union
    overlay = {k: {"d": v["d"]} for k, v in ru['shapes'].items()}
    extra_files = {"MA": "Moscow", "SP": "Saint-Petersburg"}
    for pf in list(R) + list(extra_files):
        src = osm[pf] if pf in osm else [(f['properties'], f['geometry']) for f in
                                        json.load(open(files[extra_files[pf]], encoding='utf-8'))['features']]
        u = unary_union([shp(g).buffer(0) for n, g in src]).buffer(0.002).buffer(-0.002)
        rs = []
        for poly in getattr(u, 'geoms', [u]):
            pr = [px(p) for p in B.dp(P(list(poly.exterior.coords)), 0.008)]
            if len(pr) >= 4 and abs(B.area(pr)) >= 6:
                rs.append(pr)
        if rs:
            overlay[pf] = {"d": B.path_d(rs)}
            if pf in shapes:   # Mosca, San Pietroburgo, Sebastopoli: la forma della citta' dai dati OSM (Nuova Mosca compresa)
                shapes[pf]["d"] = overlay[pf]["d"]
    out = {"shapes": dict(sorted(shapes.items(), key=lambda kv: kv[0] in ru['shapes'])),   # regioni intere sotto
           "names": names, "foreign": ru['foreign'],
           "base": {k: {"d": v["d"]} for k, v in ru['shapes'].items()},
           "overlay": overlay,
           "olabels": {k: v["label"] for k, v in ru['shapes'].items()},
           "nolabels": 1, "viewBox": ru['viewBox'], "groups": dict(sorted(gmap.items())),
           "source": "Districts: (c) OpenStreetMap contributors, ODbL (via timurkanaz/Russia_geojson_OSM); regions: Natural Earth"}
    json.dump(out, open(out_dir + '/rda.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    pf_fn = out_dir + '/../profiles.json'   # il profilo "rda" usa gli stessi gruppi (codice -> forma)
    pj = json.load(open(pf_fn, encoding='utf-8'))
    for p in pj['profiles']:
        if p['id'] == 'rda':
            p['groups'] = out['groups']
    open(pf_fn, 'w', encoding='utf-8').write(json.dumps(pj, indent=1, ensure_ascii=False) + "\n")
    import collections
    multi = collections.Counter(gmap.values())
    print('rda', len(shapes), 'forme;', len(gmap), 'distretti sulla mappa,', len(rda) - len(gmap), 'senza forma;',
          sum(1 for v in multi.values() if v > 1), 'forme con piu distretti')


if __name__ == '__main__':
    main(*sys.argv[1:6])
