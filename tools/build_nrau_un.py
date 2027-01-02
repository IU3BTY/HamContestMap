# Ham Contest Map - mappe NRAU-Baltic e UN DX (v1.2.5). Strumento di sviluppo.
# Fonti: Natural Earth 10m (pubblico dominio); Estonian Land Board EHAK (github.com/buildig/EHAK);
#        OpenStreetMap (ODbL) via github.com/seporaitis/lt-geojson (citta' lituane);
#        geokz (github.com/arodionoff/geokz, CC BY 4.0, da HDX COD-AB 2024) per i distretti del Kazakistan.
# Codici: regolamento NRAU-Baltic (nraubaltic.eu/rules) e lista KDA (undxc.kz).
import json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_qp as B
from shapely.geometry import shape, mapping, Polygon, MultiPolygon, box
from shapely.ops import unary_union
from shapely import affinity
G = sys.argv[1]            # cartella dati (ne/, ehak/, lt-geojson/, geokz/)
WEB = sys.argv[2]
A1 = json.load(open(f'{G}/ne/ne_10m_admin_1_states_provinces.geojson', encoding='utf-8'))['features']
A0 = {f['properties']['ADM0_A3']: f for f in json.load(open(f'{G}/ne/ne0_10m.geojson', encoding='utf-8'))['features']}
def a1(cc, name=None):
    fs = [f for f in A1 if f['properties']['adm0_a3'] == cc and (name is None or f['properties']['name'] == name)]
    assert fs, (cc, name); return unary_union([shape(f['geometry']).buffer(0) for f in fs])
def a0(cc): return shape(A0[cc]['geometry']).buffer(0)
def fmt(cc, code): return 'XX-' + code
def pseudo(code, g): return {'properties': {'iso_3166_2': 'XX-' + code}, 'geometry': mapping(g)}
def save(tmpid, final, src):
    p, q = f'{WEB}/maps/qp_{tmpid}.json', f'{WEB}/maps/{final}.json'
    m = json.load(open(p, encoding='utf-8')); m['source'] = src
    json.dump(m, open(q, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); os.remove(p)
    print(final, len(m['shapes']), 'forme', len(m['foreign']), 'vicini')

# ---------------- NRAU-Baltic ----------------
F = []
def add(code, name, g): F.append((code, name, mapping(g)))
# Danimarca
hov = a1('DNK', 'Hovedstaden')
born = hov.intersection(box(14.4, 54.8, 15.4, 55.5)); add('BH', 'Bornholm', born); add('KH', 'Hovedstaden', hov.difference(box(14.4, 54.8, 15.4, 55.5)))
for c, n in [('NJ', 'Nordjylland'), ('SJ', 'Syddanmark'), ('VJ', 'Midtjylland'), ('VS', 'Sjaælland')]: add(c, n.replace('Sjaælland', 'Sjælland'), a1('DNK', n))
add('FA', 'Faroe Islands', a0('FRO'))
grl = a0('GRL'); c = grl.centroid
add('GR', 'Greenland (ridotta, fuori scala)', affinity.translate(affinity.scale(grl, 0.3, 0.3, origin=c), -12 - c.x, 75.5 - c.y))
# Estonia (EHAK) + Tallinn
EH = {f['properties']['MNIMI'].replace(' maakond', ''): shape(f['geometry']).buffer(0) for f in json.load(open(f'{G}/ehak/geojson/maakond.json', encoding='utf-8'))['features']}
tln = [shape(f['geometry']).buffer(0) for f in json.load(open(f'{G}/ehak/geojson/omavalitsus.json', encoding='utf-8'))['features'] if f['properties']['ONIMI'] == 'Tallinn'][0]
EST = {'HM': 'Hiiu', 'HR': 'Harju', 'IV': 'Ida-Viru', 'JG': 'Jõgeva', 'JR': 'Järva', 'LN': 'Lääne', 'LV': 'Lääne-Viru', 'PL': 'Põlva', 'PU': 'Pärnu',
       'RP': 'Rapla', 'SR': 'Saare', 'TA': 'Tartu', 'VC': 'Valga', 'VP': 'Viljandi', 'VO': 'Võru'}
for c, n in EST.items(): add(c, n, EH[n].difference(tln) if c == 'HR' else EH[n])
add('TL', 'Tallinn', tln)
# Finlandia
FIN = {'EK': 'South Karelia', 'EP': 'Southern Ostrobothnia', 'ES': 'Southern Savonia', 'KE': 'Central Finland', 'KL': 'Kymenlaakso', 'KP': 'Central Ostrobothnia',
       'KT': 'Tavastia Proper', 'KU': 'Kainuu', 'LA': 'Lapland', 'PH': 'Päijät-Häme', 'PK': 'North Karelia', 'PM': 'Pirkanmaa', 'PO': 'Ostrobothnia',
       'PP': 'Northern Ostrobothnia', 'PS': 'Northern Savonia', 'SA': 'Satakunta', 'UU': 'Uusimaa', 'VA': 'Finland Proper'}
FINN = {'EK': 'Etelä-Karjala', 'EP': 'Etelä-Pohjanmaa', 'ES': 'Etelä-Savo', 'KE': 'Keski-Suomi', 'KL': 'Kymenlaakso', 'KP': 'Keski-Pohjanmaa', 'KT': 'Kanta-Häme',
        'KU': 'Kainuu', 'LA': 'Lappi', 'PH': 'Päijät-Häme', 'PK': 'Pohjois-Karjala', 'PM': 'Pirkanmaa', 'PO': 'Pohjanmaa', 'PP': 'Pohjois-Pohjanmaa',
        'PS': 'Pohjois-Savo', 'SA': 'Satakunta', 'UU': 'Uusimaa', 'VA': 'Varsinais-Suomi'}
for c, n in FIN.items(): add(c, FINN[c], a1('FIN', n))
ala = [k for k in A0 if k in ('ALD', 'ALA')]
add('AL', 'Ahvenanmaa (Åland)', a0(ala[0]))
add('IS', 'Iceland', a0('ISL'))
# Lettonia: 26 distretti storici (rajoni) dai 119 comuni 2009-2021
LV = {'AI': 'Aizkraukles Jaunjelgavas Kokneses Neretas Plavinu Skriveru', 'AU': 'Aluksne Apes', 'BA': 'Bauska Iecavas Rundales Vecumnieku',
      'BV': 'Balvu Baltinavas Rugaju Vilakas', 'CE': 'Cesu Amatas Jaunpiebalgas Vecpiebalgas Priekulu Raunas Ligatnes Pargaujas',
      'DG': 'Daugavpils Ilukstes', 'DO': 'Dobele Auces Tervetes', 'GU': 'Gulbene', 'JE': 'Jelgava Ozolnieku',
      'JP': 'Jekabpils Krustpils Aknistes Salas Viesites', 'KG': 'Kuldigas Alsungas Skrundas', 'KV': 'Kraslavas Dagdas',
      'LI': 'Liepāja Aizputes Durbes Grobinas Nicas Pavilostas Priekules Rucavas Vainodes', 'LM': 'Limbaži Alojas Salacgrivas',
      'LU': 'Ludzas Ciblas Karsavas Zilupes', 'MD': 'Madona Cesvaines Erglu Lubanas Varaklanu', 'OE': 'Ogre Ikskiles Keguma Lielvardes',
      'PR': 'Preilu Aglonas Livanu Riebinu Varkavas', 'RE': 'Rezekne Rezeknes Vilanu',
      'RR': 'Riga Jurmala Babites Baldones Carnikavas Garkalnes Incukalna Kekavas Krimuldas Malpils Marupes Olaines Ropazu Salaspils Saulkrastu Sejas Siguldas Stopinu Ādaži',
      'SD': 'Saldus Brocenu', 'TS': 'Talsi Dundagas Mersraga Rojas', 'TU': 'Tukums Engures Jaunpils Kandavas', 'VE': 'Ventspils',
      'VK': 'Valkas Smiltenes Strencu', 'VR': 'Valmiera Beverinas Burtnieku Kocenu Mazsalacas Nauksenu Rujienas'}
LVN = {'AI': 'Aizkraukle', 'AU': 'Alūksne', 'BA': 'Bauska', 'BV': 'Balvi', 'CE': 'Cēsis', 'DG': 'Daugavpils', 'DO': 'Dobele', 'GU': 'Gulbene', 'JE': 'Jelgava',
       'JP': 'Jēkabpils', 'KG': 'Kuldīga', 'KV': 'Krāslava', 'LI': 'Liepāja', 'LM': 'Limbaži', 'LU': 'Ludza', 'MD': 'Madona', 'OE': 'Ogre', 'PR': 'Preiļi',
       'RE': 'Rēzekne', 'RR': 'Rīga', 'SD': 'Saldus', 'TS': 'Talsi', 'TU': 'Tukums', 'VE': 'Ventspils', 'VK': 'Valka', 'VR': 'Valmiera'}
m2d = {m: c for c, l in LV.items() for m in l.split()}
lvf = [f for f in A1 if f['properties']['adm0_a3'] == 'LVA']
miss = [f['properties']['name'] for f in lvf if f['properties']['name'] not in m2d]; assert not miss, miss
for c in LV: add(c, LVN[c], unary_union([shape(f['geometry']).buffer(0) for f in lvf if m2d[f['properties']['name']] == c]))
# Lituania: 10 contee + 5 citta'
LTC = {f['properties'].get('name', ''): shape(f['geometry']).buffer(0) for f in json.load(open(f'{G}/lt-geojson/geojson/counties.geojson', encoding='utf-8'))['features'] if f['geometry']['type'] in ('Polygon', 'MultiPolygon')}
LTM = {f['properties'].get('name', ''): shape(f['geometry']).buffer(0) for f in json.load(open(f'{G}/lt-geojson/geojson/municipalities.geojson', encoding='utf-8'))['features'] if f['geometry']['type'] in ('Polygon', 'MultiPolygon')}
def lt(d, k):
    hit = [v for n, v in d.items() if n.startswith(k)]; assert hit, (k, list(d)[:12]); return hit[0]
CITY = {'KD': ('Klaipėdos miesto', 'Klaipėda (città)'), 'KM': ('Kauno miesto', 'Kaunas (città)'), 'PN': ('Panevėžio miesto', 'Panevėžys (città)'),
        'SI': ('Šiaulių miesto', 'Šiauliai (città)'), 'VU': ('Vilniaus miesto', 'Vilnius (città)')}
CNTY = {'AT': ('Alytaus', 'Alytus'), 'KI': ('Klaipėdos', 'Klaipėda', 'KD'), 'KN': ('Kauno', 'Kaunas', 'KM'), 'MM': ('Marijampolės', 'Marijampolė'),
        'PA': ('Panevėžio', 'Panevėžys', 'PN'), 'SU': ('Šiaulių', 'Šiauliai', 'SI'), 'TG': ('Tauragės', 'Tauragė'), 'TI': ('Telšių', 'Telšiai'),
        'UT': ('Utenos', 'Utena'), 'VV': ('Vilniaus', 'Vilnius', 'VU')}
cg = {c: lt(LTM, v[0]) for c, v in CITY.items()}
for c, v in CNTY.items():
    g = lt(LTC, v[0] + ' apskritis')
    if len(v) > 2: g = g.difference(cg[v[2]].buffer(0.001))
    add(c, v[1], g)
for c, v in CITY.items(): add(c, v[1], cg[c])
# Norvegia (contee 2024 dalle vecchie 19)
NO = {'AG': ['Aust-Agder', 'Vest-Agder'], 'AK': ['Akershus'], 'BU': ['Buskerud'], 'FI': ['Finnmark'], 'HO': ['Hordaland', 'Sogn og Fjordane'],
      'IN': ['Hedmark', 'Oppland'], 'MO': ['Møre og Romsdal'], 'NO': ['Nordland'], 'OF': ['Østfold'], 'OS': ['Oslo'], 'RL': ['Rogaland'],
      'TE': ['Vestfold', 'Telemark'], 'TR': ['Nord-Trøndelag', 'Sør-Trøndelag'], 'XX': ['Troms']}
NON = {'AG': 'Agder', 'AK': 'Akershus', 'BU': 'Buskerud', 'FI': 'Finnmark', 'HO': 'Vestland', 'IN': 'Innlandet', 'MO': 'Møre og Romsdal', 'NO': 'Nordland',
       'OF': 'Østfold', 'OS': 'Oslo', 'RL': 'Rogaland', 'TE': 'Vestfold og Telemark', 'TR': 'Trøndelag', 'XX': 'Troms'}
for c, l in NO.items(): add(c, NON[c], unary_union([a1('NOR', n) for n in l]))
sv = a1('NOR', 'Svalbard'); bo = box(18, 74, 20, 74.8)
add('SV', 'Svalbard', sv.difference(bo)); add('BO', 'Bjørnøya', sv.intersection(bo))
add('JA', 'Jan Mayen', a0('NOR').intersection(box(-10, 70.5, -7, 71.5)))
# Svezia
SE = {'BL': 'Blekinge', 'DA': 'Dalarna', 'GA': 'Gävleborg', 'GO': 'Gotland', 'HA': 'Halland', 'JL': 'Jämtland', 'JO': 'Jönköping', 'KA': 'Kalmar',
      'KR': 'Kronoberg', 'NB': 'Norrbotten', 'OG': 'Östergötland', 'OR': 'Orebro', 'SE': 'Skåne', 'SL': 'Stockholm', 'SO': 'Södermanland',
      'UP': 'Uppsala', 'VB': 'Västerbotten', 'VD': 'Västra Götaland', 'VL': 'Värmland', 'VM': 'Västmanland', 'VN': 'Västernorrland'}
for c, n in SE.items(): add(c, n.replace('Orebro', 'Örebro'), a1('SWE', n))
assert len(F) == len({c for c, _, _ in F}) == 123, len(F)
nb = [pseudo(k, a0(k)) for k in ('RUS', 'BLR', 'POL', 'DEU', 'GBR', 'IRL', 'NLD', 'CAN')]
print(B.build('nrautmp', F, nb, {}, [], WEB))
save('nrautmp', 'nrau', 'Natural Earth 10m (public domain); Estonian Land Board EHAK; Lithuanian cities © OpenStreetMap contributors (ODbL). Greenland reduced and moved (not to scale).')

# ---------------- UN DX (KDA) ----------------
import shapefile
r = shapefile.Reader(f'{G}/geokz/inst/shape/kaz_admbnda_adm2_2024')
KZ = []
for sr in r.iterShapeRecords():
    rec = sr.record; s = sr.shape; pts = s.points; parts = list(s.parts) + [len(pts)]
    polys = [Polygon(pts[parts[i]:parts[i + 1]]).buffer(0) for i in range(len(parts) - 1)]
    KZ.append((rec[5], rec[9], rec[13], unary_union(polys)))
CODE = {
 ('Mangystau', 'Beyneu'): 'A01', ('Mangystau', 'Tupkaragan'): 'A02', ('Mangystau', 'Mangistau'): 'A03', ('Mangystau', 'Karakiyan'): 'A04',
 ('Mangystau', 'Aktau'): 'A05', ('Mangystau', 'Zhanaozen'): 'A06', ('Mangystau', 'Munayli'): 'A07',
 ('Akmola', 'Zerendi'): 'B01', ('Akmola', 'Burabay'): 'B02', ('Akmola', 'Birzhan sal'): 'B03', ('Akmola', 'Sandyktau'): 'B04', ('Akmola', 'Bulandy'): 'B05',
 ('Akmola', 'Akkol'): 'B06', ('Akmola', 'Ereymentau'): 'B07', ('Akmola', 'Esil'): 'B08', ('Akmola', 'Zhaksy'): 'B09', ('Akmola', 'Atbasar'): 'B10',
 ('Akmola', 'Astrakhan'): 'B11', ('Akmola', 'Shortandy'): 'B12', ('Akmola', 'Zharkain'): 'B13', ('Akmola', 'Egindykol'): 'B14', ('Akmola', 'Tselinograd'): 'B15',
 ('Akmola', 'Arshaly'): 'B16', ('Akmola', 'Korgalzhyn'): 'B17', ('Akmola', 'Kokshetau'): 'B18', ('Akmola', 'Stepnogorsk'): 'B19', ('Akmola', 'Kosshy'): 'B20',
 ('North Kazakhstan', 'Mamlyut'): 'C01', ('North Kazakhstan', 'Kyzylzhar'): 'C02', ('North Kazakhstan', 'Magzhan Zhumabaev'): 'C03', ('North Kazakhstan', 'Zhambyl'): 'C04',
 ('North Kazakhstan', 'Esil'): 'C05', ('North Kazakhstan', 'Akkayin'): 'C06', ('North Kazakhstan', 'Timiryazev'): 'C07', ('North Kazakhstan', 'Shal akyn'): 'C08',
 ('North Kazakhstan', 'Taiynsha'): 'C09', ('North Kazakhstan', 'Akzhar'): 'C10', ('North Kazakhstan', 'Ualikhanov'): 'C11', ('North Kazakhstan', 'Gabit Musirepov'): 'C12',
 ('North Kazakhstan', 'Aiyrtau'): 'C13', ('North Kazakhstan', 'Petropavlovsk'): 'C14',
 ('Abay', 'Abay'): 'D01', ('Abay', 'Aqsuat'): 'D02', ('Abay', 'Ayagoz'): 'D03', ('Abay', 'Beskaragay'): 'D04', ('Abay', 'Borodulikha'): 'D05', ('Abay', 'Zharasemey'): 'D06',
 ('Abay', 'Zharma'): 'D07', ('Abay', 'Kokpekti'): 'D08', ('Abay', 'Maqanshy'): 'D09', ('Abay', 'Urzhar'): 'D10', ('Abay', 'Semey'): 'D11', ('Abay', 'Kurchatov'): 'D12',
 ('Pavlodar', 'Zhelezin'): 'F01', ('Pavlodar', 'Irtysh'): 'F02', ('Pavlodar', 'Terenkol'): 'F03', ('Pavlodar', 'Aktogay'): 'F04', ('Pavlodar', 'Uspen'): 'F05',
 ('Pavlodar', 'Sharbakty'): 'F07', ('Pavlodar', 'Bayanaul'): 'F08', ('Pavlodar', 'May'): 'F09', ('Pavlodar', 'Akkuly'): 'F10', ('Pavlodar', 'Aksu'): 'F12',
 ('Pavlodar', 'Ekibastuz'): 'F13',
 ('Almaty (city)', 'Almaly'): 'G01', ('Almaty (city)', 'Auezov'): 'G02', ('Almaty (city)', 'Alatau'): 'G03', ('Almaty (city)', 'Bostandyk'): 'G04',
 ('Almaty (city)', 'Zhetysu'): 'G05', ('Almaty (city)', 'Medeu'): 'G06', ('Almaty (city)', 'Turksib'): 'G07', ('Almaty (city)', 'Nauryzbay'): 'G08',
 ('Aktobe', 'Martuk'): 'I01', ('Aktobe', 'Kargaly'): 'I02', ('Aktobe', 'Khobda'): 'I03', ('Aktobe', 'Alga'): 'I04', ('Aktobe', 'Khromtau'): 'I05', ('Aktobe', 'Ayteke bi'): 'I06',
 ('Aktobe', 'Oiyl'): 'I07', ('Aktobe', 'Temir'): 'I08', ('Aktobe', 'Mugalzhar'): 'I09', ('Aktobe', 'Yrgyz'): 'I10', ('Aktobe', 'Bayganin'): 'I11', ('Aktobe', 'Shalkar'): 'I12',
 ('Aktobe', 'Aktobe'): 'I13',
 ('East Kazakhstan', 'Shemonaikha'): 'J03', ('East Kazakhstan', 'Glubokoe'): 'J04', ('East Kazakhstan', 'Altay'): 'J05', ('East Kazakhstan', 'Ulan'): 'J06',
 ('East Kazakhstan', 'Katonkaragay'): 'J07', ('East Kazakhstan', 'Kurshum'): 'J11', ('East Kazakhstan', 'Tarbagatay'): 'J13', ('East Kazakhstan', 'Zaysan'): 'J14',
 ('East Kazakhstan', 'Ust-Kamenogorsk'): 'J16', ('East Kazakhstan', 'Ridder'): 'J20', ('East Kazakhstan', 'Samar'): 'J03',
 ('Kyzylorda', 'Aral'): 'K01', ('Kyzylorda', 'Kazaly'): 'K02', ('Kyzylorda', 'Karmakshy'): 'K03', ('Kyzylorda', 'Zhalagash'): 'K04', ('Kyzylorda', 'Syrdariya'): 'K05',
 ('Kyzylorda', 'Shieli'): 'K06', ('Kyzylorda', 'Zhanakorgan'): 'K07', ('Kyzylorda', 'Kyzylorda'): 'K08', ('Kyzylorda', 'Baykonyr'): 'K09',
 ('Kostanay', 'Karabalyk'): 'L01', ('Kostanay', 'Fedorov'): 'L02', ('Kostanay', 'Mendykara'): 'L03', ('Kostanay', 'Uzunkol'): 'L04', ('Kostanay', 'Sarykol'): 'L06',
 ('Kostanay', 'Altynsarin'): 'L07', ('Kostanay', 'Denisov'): 'L08', ('Kostanay', 'Beimbet Mailin'): 'L09', ('Kostanay', 'Auliekol'): 'L10', ('Kostanay', 'Karasu'): 'L11',
 ('Kostanay', 'Zhetikara'): 'L12', ('Kostanay', 'Kamysty'): 'L13', ('Kostanay', 'Naurzum'): 'L14', ('Kostanay', 'Zhangeldi'): 'L15', ('Kostanay', 'Amangeldi'): 'L16',
 ('Kostanay', 'Arkalyk'): 'L18', ('Kostanay', 'Lisakovsk'): 'L19', ('Kostanay', 'Rudnyy'): 'L20',
 ('West Kazakhstan', 'Baiterek'): 'M01', ('West Kazakhstan', 'Terekti'): 'M02', ('West Kazakhstan', 'Burli'): 'M03', ('West Kazakhstan', 'Chingirlau'): 'M04',
 ('West Kazakhstan', 'Taskala'): 'M05', ('West Kazakhstan', 'Akzhaik'): 'M06', ('West Kazakhstan', 'Syrym'): 'M07', ('West Kazakhstan', 'Zhanybek'): 'M08',
 ('West Kazakhstan', 'Kaztalovka'): 'M09', ('West Kazakhstan', 'Karatobe'): 'M10', ('West Kazakhstan', 'Bokeyorda'): 'M11', ('West Kazakhstan', 'Zhanakala'): 'M12',
 ('West Kazakhstan', 'Uralsk'): 'M13',
 ('Turkestan', 'Suzak'): 'N01', ('Turkestan', 'Baydibek'): 'N02', ('Turkestan', 'Otrar'): 'N03', ('Turkestan', 'Ordabasy'): 'N04', ('Turkestan', 'Sayram'): 'N06',
 ('Turkestan', 'Tyulkubas'): 'N07', ('Turkestan', 'Tolebi'): 'N08', ('Turkestan', 'Shardara'): 'N09', ('Turkestan', 'Saryagash'): 'N10', ('Turkestan', 'Kazygurt'): 'N11',
 ('Turkestan', 'Maktaaral'): 'N12', ('Turkestan', 'Zhetysai'): 'N12', ('Turkestan', 'Keles'): 'N10', ('Turkestan', 'Kentau'): 'N14', ('Turkestan', 'Arys'): 'N15',
 ('Turkestan', 'Turkestan'): 'N16',
 ('Shymkent (city)', 'Abay'): 'N13', ('Shymkent (city)', 'Al-Farabi'): 'N13', ('Shymkent (city)', 'Enbekshi'): 'N13', ('Shymkent (city)', 'Karatau'): 'N13', ('Shymkent (city)', 'Turan'): 'N13',
 ('Atyrau', 'Inder'): 'O01', ('Atyrau', 'Kyzylkoga'): 'O02', ('Atyrau', 'Kurmangazy'): 'O03', ('Atyrau', 'Isatay'): 'O04', ('Atyrau', 'Makhambet'): 'O05',
 ('Atyrau', 'Makat'): 'O06', ('Atyrau', 'Zhylyoi'): 'O07', ('Atyrau', 'Atyrau'): 'O08',
 ('Karagandy', 'Osakarov'): 'P01', ('Karagandy', 'Nura'): 'P02', ('Karagandy', 'Bukhar-Zhyrau'): 'P03', ('Karagandy', 'Abay'): 'P04', ('Karagandy', 'Karkaraly'): 'P05',
 ('Ulytau', 'Ulytau'): 'P06', ('Ulytau', 'Zhanaarka'): 'P07', ('Karagandy', 'Shet'): 'P08', ('Karagandy', 'Aktogay'): 'P09', ('Karagandy', 'Karaganda'): 'P10',
 ('Karagandy', 'Balkhash'): 'P11', ('Ulytau', 'Zhezkazgan'): 'P12', ('Ulytau', 'Karazhal'): 'P13', ('Karagandy', 'Priozersk'): 'P14', ('Karagandy', "Saran'"): 'P15',
 ('Ulytau', 'Satpaev'): 'P16', ('Karagandy', 'Temirtau'): 'P17', ('Karagandy', 'Shakhtinsk'): 'P18',
 ('Zhetysu', 'Alakol'): 'Q01', ('Almaty', 'Balkhash'): 'Q02', ('Zhetysu', 'Karatal'): 'Q03', ('Zhetysu', 'Aksu'): 'Q04', ('Zhetysu', 'Sarkand'): 'Q05',
 ('Zhetysu', 'Koksu'): 'Q06', ('Zhetysu', 'Eskeldi'): 'Q07', ('Zhetysu', 'Kerbulak'): 'Q08', ('Zhetysu', 'Panfilov'): 'Q09', ('Almaty', 'Zhambyl'): 'Q10',
 ('Almaty', 'Ile'): 'Q11', ('Almaty', 'Alatau'): 'Q11', ('Almaty', 'Karasay'): 'Q12', ('Almaty', 'Talgar'): 'Q13', ('Almaty', 'Enbekshikazakh'): 'Q14',
 ('Almaty', 'Uygur'): 'Q15', ('Almaty', 'Raiymbek'): 'Q16', ('Almaty', 'Kegen'): 'Q16', ('Zhetysu', 'Taldykorgan'): 'Q17', ('Almaty', 'Konaiev'): 'Q18',
 ('Zhetysu', 'Tekeli'): 'Q19',
 ('Zhambyl', 'Sarysu'): 'T01', ('Zhambyl', 'Moiynkum'): 'T02', ('Zhambyl', 'Talas'): 'T03', ('Zhambyl', 'Bayzak'): 'T04', ('Zhambyl', 'Turar Ryskulov'): 'T05',
 ('Zhambyl', 'Merke'): 'T06', ('Zhambyl', 'Shu'): 'T07', ('Zhambyl', 'Korday'): 'T08', ('Zhambyl', 'Zhambyl'): 'T09', ('Zhambyl', 'Zhualy'): 'T10', ('Zhambyl', 'Taraz'): 'T11',
 ('Astana (city)', 'Almaty'): 'Z01', ('Astana (city)', 'Esil'): 'Z02', ('Astana (city)', 'Saryarka'): 'Z03', ('Astana (city)', 'Baykonyr'): 'Z04', ('Astana (city)', 'Nura'): 'Z02'}
NAMES = {'N13': 'Shymkent', 'N12': 'Maktaaral / Zhetysai', 'N10': 'Saryagash / Keles', 'Q16': 'Raiymbek / Kegen', 'Q11': 'Ile / Alatau', 'Z02': 'Esil / Nura (Astana)', 'J03': 'Shemonaikha / Samar'}
UF = []; seen = {}
for reg, nm, pc, g in KZ:
    if (reg, nm) in CODE: c = CODE[(reg, nm)]
    elif reg == 'Pavlodar' and nm == 'Pavlodar': c = 'F11' if 'F11' not in seen else 'F06'
    elif reg == 'Kostanay' and nm == 'Kostanay': c = 'L17' if 'L17' not in seen else 'L05'
    else: raise SystemExit(f'manca codice: {reg} / {nm}')
    seen[c] = 1
    nmx = NAMES.get(c, nm + (' (città)' if c in ('F11', 'L17') else ''))
    UF.append((c, nmx, mapping(g)))
print('KDA codici', len(seen))
nb = [pseudo(k, a0(k)) for k in ('RUS', 'UZB', 'KGZ', 'CHN', 'TKM', 'MNG')]
print(B.build('undxtmp', UF, nb, {}, [], WEB))
save('undxtmp', 'undx', 'Districts: geokz (CC BY 4.0), from HDX COD-AB Kazakhstan 2024; Natural Earth 10m (public domain). Codes: KDA list, undxc.kz')
