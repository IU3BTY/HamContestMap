"""
Ham Contest Map v1.2.4 - mappa WPX: paesi DXCC (dxcc.json) con le aree di nominativo dove la cifra del prefisso
corrisponde a una zona per il piano delle licenze del paese (I0..I9 e IT9 Sicilia, W1..W0, JA1..JA0, B1..B0 ...).
Il moltiplicatore resta il prefisso WPX: la mappa colora l'area della cifra del prefisso (IU3, IZ3, I3 -> Italia area 3).
Zone indicative: chi ha cambiato residenza puo' tenere il nominativo; la cifra conta, non il luogo.
Fonti: Natural Earth 10m admin_1 (pubblico dominio); entita' e prefissi: dxcc.json (file CTY di AD1C).
Paesi aggiunti dopo una ricerca dei piani ufficiali: XE, HL, DU, CE, TA, YB, SV, HK, YV, HC, OA; Europa OE, EU, YU, HA, LZ, ES; Africa 5N, ST, 6W, EL, 9Q, 5H; poi OM, OK, BV, CM (Cuba), HP, Brasile per stato, Ucraina e Argentina per lettera del suffisso.
Uso:  python build_wpx.py ne_10m_admin_1.geojson ../web/maps   (dopo build_dxcc.py: parte da dxcc.json)
"""
import json, sys
from shapely.geometry import shape
from shapely.ops import unary_union
from build_maps import path_d
import build_world as BW
from build_dxcc import WAE_AREAS, WAE_NAMES
from build_v121 import SAC_SE, SAC_FI, SAC_NAMES


def by_prop(a3, key, groups, pre=""):
    return (a3, key, {code: tuple(pre + x for x in v.split("|")) for code, v in groups.items()})


# entita' DXCC -> (ADM0_A3, proprieta' di admin_1, {area: valori}), cifra -> area, area di riserva
AREAS = {
    "I": by_prop("ITA", "region", {"I1": "Piemonte|Valle d'Aosta|Liguria", "I2": "Lombardia", "I3": "Veneto|Trentino-Alto Adige|Friuli-Venezia Giulia",
                                   "I4": "Emilia-Romagna", "I5": "Toscana", "I6": "Marche|Abruzzo", "I7": "Apulia|Basilicata",
                                   "I8": "Campania|Calabria|Molise", "I9": "Sicily", "I0": "Lazio|Umbria"}),
    "EA": by_prop("ESP", "region", {"EA1": "Galicia|Asturias|Cantabria|Castilla y León", "EA2": "País Vasco|Foral de Navarra|La Rioja|Aragón",
                                    "EA3": "Cataluña", "EA4": "Madrid|Castilla-La Mancha|Extremadura", "EA5": "Valenciana|Murcia", "EA7": "Andalucía"}),
    "SP": by_prop("POL", "iso_3166_2", {"SP1": "ZP", "SP2": "PM|KP", "SP3": "WP|LB", "SP4": "PD|WN", "SP5": "MZ", "SP6": "DS|OP",
                                        "SP7": "LD|SK", "SP8": "LU|PK", "SP9": "SL|MA"}, "PL-"),
    "YO": by_prop("ROU", "iso_3166_2", {"YO2": "AR|CS|HD|TM", "YO3": "B", "YO4": "BR|CT|GL|TL|VN", "YO5": "AB|BH|BN|CJ|MM|SM|SJ",
                                        "YO6": "BV|CV|HR|MS|SB", "YO7": "AG|DJ|GJ|MH|OT|VL", "YO8": "BC|BT|IS|NT|SV|VS",
                                        "YO9": "BZ|CL|DB|GR|IL|IF|PH|TR"}, "RO-"),
    "BY": by_prop("CHN", "iso_3166_2", {"B1": "BJ", "B2": "HL|JL|LN", "B3": "TJ|HE|NM|SX", "B4": "SH|SD|JS", "B5": "ZJ|JX|FJ",
                                        "B6": "AH|HA|HB", "B7": "HN|GD|GX|HI", "B8": "SC|CQ|GZ|YN", "B9": "SN|GS|NX|QH", "B0": "XJ|XZ"}, "CN-"),
    "UA": by_prop("RUS", "iso_3166_2", {"UA1": "SPE|LEN|KR|MUR|ARK|NEN|VLG|NGR|PSK",
                                        "UA3": "MOW|MOS|BEL|BRY|VLA|VOR|IVA|KLU|KOS|KRS|LIP|ORL|RYA|SMO|TAM|TVE|TUL|YAR",
                                        "UA4": "NIZ|KIR|ME|MO|TA|UD|CU|PNZ|SAM|SAR|ULY|VGG",
                                        "UA6": "KDA|AD|AST|KL|ROS|STA|DA|CE|IN|KB|KC|SE", "UA9/e": "KO|PER|BA|ORE"}, "RU-"),
    "SM": ("SWE", "iso_3166_2", {c: tuple(k for k, v in SAC_SE.items() if v == c) for c in set(SAC_SE.values())}),
    "OH": ("FIN", "iso_3166_2", {c: tuple(k for k, v in SAC_FI.items() if v == c) for c in set(SAC_FI.values())}),
}
for e, (a3, isos) in WAE_AREAS.items():     # le aree gia' usate da WAE / Oceania DX
    AREAS[e] = (a3, "iso_3166_2", isos)
DEFAULT = {"I": "I0", "EA": "EA4", "SP": "SP5", "YO": "YO3", "BY": "B1", "UA": "UA3", "SM": "SM5", "OH": "OH2",
           "K": "W1", "VE": "VE3", "VK": "VK2", "ZL": "ZL2", "ZS": "ZS6", "JA": "JA1", "PY": "PY2", "UA9": "RA9"}
EXTRA_DIGIT = {"UA": {"8": "UA9/e", "9": "UA9/e"}, "UA9": {"8": "RA9"}}   # Russia: R8 come R9
NAMES = dict(WAE_NAMES, **SAC_NAMES)
NAMES.update({"I1": "Piemonte, Valle d'Aosta, Liguria", "I2": "Lombardia", "I3": "Veneto, Trentino-Alto Adige, Friuli-Venezia Giulia",
              "I4": "Emilia-Romagna", "I5": "Toscana", "I6": "Marche, Abruzzo", "I7": "Puglia, Basilicata", "I8": "Campania, Calabria, Molise",
              "I9": "Sicilia (IT9, IW9, IZ9...)", "I0": "Lazio, Umbria",
              "EA1": "Galicia, Asturias, Cantabria, Castilla y León", "EA2": "País Vasco, Navarra, La Rioja, Aragón", "EA3": "Cataluña",
              "EA4": "Madrid, Castilla-La Mancha, Extremadura", "EA5": "Comunidad Valenciana, Murcia", "EA7": "Andalucía",
              "SP1": "Zachodniopomorskie", "SP2": "Pomorskie, Kujawsko-Pomorskie", "SP3": "Wielkopolskie, Lubuskie", "SP4": "Podlaskie, Warmińsko-Mazurskie",
              "SP5": "Mazowieckie", "SP6": "Dolnośląskie, Opolskie", "SP7": "Łódzkie, Świętokrzyskie", "SP8": "Lubelskie, Podkarpackie", "SP9": "Śląskie, Małopolskie",
              "YO2": "Banat (Arad, Caraș-Severin, Hunedoara, Timiș)", "YO3": "București", "YO4": "Dobrogea e Moldova sud", "YO5": "Transilvania nord e Crișana",
              "YO6": "Transilvania centro", "YO7": "Oltenia e Argeș", "YO8": "Moldova", "YO9": "Muntenia",
              "B1": "Beijing", "B2": "Heilongjiang, Jilin, Liaoning", "B3": "Tianjin, Hebei, Nei Mongol, Shanxi", "B4": "Shanghai, Shandong, Jiangsu",
              "B5": "Zhejiang, Jiangxi, Fujian", "B6": "Anhui, Henan, Hubei", "B7": "Hunan, Guangdong, Guangxi, Hainan",
              "B8": "Sichuan, Chongqing, Guizhou, Yunnan", "B9": "Shaanxi, Gansu, Ningxia, Qinghai", "B0": "Xinjiang, Xizang",
              "UA1": "Russia nord-ovest", "UA3": "Russia centrale (Mosca)", "UA4": "Russia del Volga", "UA6": "Russia del sud e Caucaso",
              "UA9/e": "Russia europea, area 9 e 8 (Komi, Perm, Baschiria, Orenburg)"})

# v1.2.4 (seconda parte): piani ufficiali trovati in rete (fonti accanto a ogni paese)
NEW = {
    # Messico: XE1 centro, XE2 nord, XE3 sud (hamwaves.com ON4AA / FMRE)
    "XE": by_prop("MEX", "iso_3166_2", {"XE1": "COL|DIF|MEX|GUA|HID|JAL|MIC|MOR|NAY|PUE|QUE|TLA|VER",
                                        "XE2": "AGU|BCN|BCS|CHH|COA|DUR|NLE|SLP|SIN|SON|TAM|ZAC", "XE3": "CAM|CHP|GRO|OAX|ROO|TAB|YUC"}, "MX-"),
    # Corea del Sud: HL1..HL5 (KARL)
    "HL": by_prop("KOR", "iso_3166_2", {"HL1": "11", "HL2": "28|41|42", "HL3": "30|50|43|44", "HL4": "29|45|46|49", "HL5": "26|27|31|47|48"}, "KR-"),
    # Filippine: distretti 1..9 (NTC / PARA)
    "DU": ("PHL", "region", {"DU1": ("National Capital Region", "CALABARZON (Region IV-A)", "MIMAROPA (Region IV-B)"),
                             "DU2": ("Ilocos (Region I)", "Cagayan Valley (Region II)", "Cordillera Administrative Region (CAR)"),
                             "DU3": ("Central Luzon (Region III)",), "DU4": ("Bicol (Region V)",), "DU5": ("Eastern Visayas (Region VIII)",),
                             "DU6": ("Western Visayas (Region VI)",), "DU7": ("Central Visayas (Region VII)",),
                             "DU8": ("Zamboanga Peninsula (Region IX)", "SOCCSKSARGEN (Region XII)", "name=Basilan", "name=Sulu", "name=Tawi-Tawi", "name=Maguindanao", "name=Cotabato"),
                             "DU9": ("Northern Mindanao (Region X)", "Davao (Region XI)", "Dinagat Islands (Region XIII)", "name=Lanao del Sur")}),
    # Cile: zone 1..8 (SUBTEL, Norma tecnica dei nominativi; elenco per comuni CE5NCV)
    "CE": by_prop("CHL", "iso_3166_2", {"CE1": "AP|TA|AN|AT", "CE2": "CO|VS", "CE3": "RM", "CE4": "LI|ML", "CE5": "BI|NB", "CE6": "AR",
                                        "CE7": "LR|LL|AI", "CE8": "MA"}, "CL-"),
    # Turchia: bolge 1..9 (TRAC, elenco province TA4BU); Istanbul e Canakkale sono divise tra due aree: qui intere
    "TA": by_prop("TUR", "iso_3166_2", {"TA1": "22|39|59|34", "TA2": "41|54|11|14|06|26|67|71|77|74|78|81", "TA3": "35|17|16|10|45",
                                        "TA4": "43|64|09|48|20|32|07|15|03", "TA5": "01|31|42|68|70|50|51|33|80",
                                        "TA6": "18|19|37|66|40|05|60|55|57", "TA7": "38|58|52|28|61|29|69|24|62",
                                        "TA8": "46|27|02|63|44|23|12|21|47|79", "TA9": "53|08|25|36|04|65|49|56|30|13|75|72|73|76"}, "TR-"),
    # Indonesia: call area 0..9 (ORARI)
    "YB": by_prop("IDN", "iso_3166_2", {"YB0": "JK", "YB1": "JB|BT", "YB2": "JT|YO", "YB3": "JI", "YB4": "SS|LA|JA|BE|BB", "YB5": "RI|KR|SB",
                                        "YB6": "SU|AC", "YB7": "KB|KI|KS|KT", "YB8": "SA|GO|SG|SN|SR|ST|MA|MU", "YB9": "BA|NB|NT|PA|PB"}, "ID-"),
    # Grecia: SV1..SV8 (RAAG; SV5 Dodecaneso e SV9 Creta sono paesi DXCC a parte)
    "SV": by_prop("GRC", "iso_3166_2", {"SV1": "A1|H", "SV2": "B|C", "SV3": "J|G", "SV4": "E", "SV6": "D", "SV7": "A", "SV8": "F|K|L"}, "GR-"),
    # Colombia: zone 1..9 (Decreto 1078/2015, MinTIC)
    "HK": by_prop("COL", "iso_3166_2", {"HK1": "ATL|BOL|COR|SUC", "HK2": "LAG|MAG|CES|NSA", "HK3": "CUN|MET|VID", "HK4": "ANT|CHO",
                                        "HK5": "VAC|CAU", "HK6": "CAL|TOL|RIS|QUI|HUI", "HK7": "SAN|BOY|ARA|CAS", "HK8": "NAR|PUT|CAQ",
                                        "HK9": "AMA|VAU|GUA|GUV"}, "CO-"),
    # Venezuela: circuiti 1..9 (CONATEL)
    "YV": by_prop("VEN", "iso_3166_2", {"YV1": "I|T|V", "YV2": "E|L|S", "YV3": "K|P|U", "YV4": "D|G|H", "YV5": "A|J|M|X|W", "YV6": "B|F",
                                        "YV7": "O|R", "YV8": "N|Y", "YV9": "C|Z"}, "VE-"),
    # Ecuador: distretti 1..7 (Reglamento CONATEL 200, art. 23; province nate dopo il 2000 con quella da cui vengono)
    "HC": by_prop("ECU", "iso_3166_2", {"HC1": "C|I|P|SD", "HC2": "G|R|SE", "HC3": "O|L", "HC4": "M|E", "HC5": "H|F|A", "HC6": "X|T|B",
                                        "HC7": "N|U|Y|S|Z|D"}, "EC-"),
    # Peru: zone radiali I..IX (D.S. 024-2019-MTC)
    "OA": by_prop("PER", "iso_3166_2", {"OA1": "TUM|PIU|LAM", "OA2": "LAL|CAJ", "OA3": "ANC|HUC", "OA4": "LIM|CAL|JUN|PAS", "OA5": "ICA|AYA|HUV|APU",
                                        "OA6": "ARE|MOQ|TAC", "OA7": "CUS|PUN|MDD", "OA8": "LOR|UCA", "OA9": "AMA|SAM"}, "PE-"),
}
AREAS.update(NEW)
DEFAULT.update({"XE": "XE1", "HL": "HL1", "DU": "DU1", "CE": "CE3", "TA": "TA2", "YB": "YB0", "SV": "SV1", "HK": "HK3", "YV": "YV5", "HC": "HC1", "OA": "OA4"})
CUT = {"SV8": (26.6, 35.3, 28.7, 37.6)}   # il Dodecaneso (SV5) e' un paese a parte: fuori da SV8
NAMES.update({"XE1": "Messico centrale", "XE2": "Messico del nord", "XE3": "Messico del sud",
              "HL1": "Seoul", "HL2": "Incheon, Gyeonggi, Gangwon", "HL3": "Daejeon, Sejong, Chungcheong", "HL4": "Gwangju, Jeolla, Jeju",
              "HL5": "Busan, Daegu, Ulsan, Gyeongsang",
              "DU1": "Metro Manila, Calabarzon, Mimaropa", "DU2": "Ilocos, Cagayan Valley, Cordillera", "DU3": "Central Luzon", "DU4": "Bicol",
              "DU5": "Eastern Visayas", "DU6": "Western Visayas", "DU7": "Central Visayas", "DU8": "Zamboanga, Soccsksargen, Sulu", "DU9": "Northern Mindanao, Davao, Caraga",
              "CE1": "Arica, Tarapacá, Antofagasta, Atacama", "CE2": "Coquimbo, Valparaíso", "CE3": "Región Metropolitana", "CE4": "O'Higgins, Maule",
              "CE5": "Biobío, Ñuble", "CE6": "Araucanía", "CE7": "Los Ríos, Los Lagos, Aysén", "CE8": "Magallanes",
              "TA1": "Tracia e Istanbul europea", "TA2": "Istanbul asiatica, Kocaeli, Ankara, Mar Nero ovest", "TA3": "Egeo nord, Bursa, Izmir",
              "TA4": "Egeo sud, Antalya", "TA5": "Adana, Konya, Mersin, Hatay", "TA6": "Mar Nero centrale", "TA7": "Kayseri, Sivas, Trabzon",
              "TA8": "Anatolia sud-est", "TA9": "Anatolia est",
              "YB0": "Jakarta", "YB1": "Jawa Barat, Banten", "YB2": "Jawa Tengah, Yogyakarta", "YB3": "Jawa Timur", "YB4": "Sumatra sud",
              "YB5": "Riau, Sumatra Barat", "YB6": "Sumatra Utara, Aceh", "YB7": "Kalimantan", "YB8": "Sulawesi, Maluku", "YB9": "Bali, Nusa Tenggara, Papua",
              "SV1": "Grecia centrale, Attica, Eubea", "SV2": "Macedonia centrale e occidentale", "SV3": "Peloponneso", "SV4": "Tessaglia",
              "SV6": "Epiro", "SV7": "Tracia e Macedonia orientale", "SV8": "Isole (escluse Dodecaneso e Creta)",
              "HK1": "Atlántico, Bolívar, Córdoba, Sucre", "HK2": "La Guajira, Magdalena, Cesar, Norte de Santander", "HK3": "Cundinamarca (Bogotá), Meta, Vichada",
              "HK4": "Antioquia, Chocó", "HK5": "Valle del Cauca, Cauca", "HK6": "Caldas, Tolima, Risaralda, Quindío, Huila",
              "HK7": "Santander, Boyacá, Arauca, Casanare", "HK8": "Nariño, Putumayo, Caquetá", "HK9": "Amazonas, Vaupés, Guainía, Guaviare",
              "YV1": "Falcón, Trujillo, Zulia", "YV2": "Barinas, Mérida, Táchira", "YV3": "Lara, Portuguesa, Yaracuy", "YV4": "Aragua, Carabobo, Cojedes",
              "YV5": "Caracas, Miranda, Guárico, La Guaira", "YV6": "Anzoátegui, Bolívar", "YV7": "Nueva Esparta, Sucre", "YV8": "Monagas, Delta Amacuro",
              "YV9": "Apure, Amazonas",
              "HC1": "Carchi, Imbabura, Pichincha", "HC2": "Guayas, Los Ríos, Santa Elena", "HC3": "El Oro, Loja", "HC4": "Manabí, Esmeraldas",
              "HC5": "Chimborazo, Cañar, Azuay", "HC6": "Cotopaxi, Tungurahua, Bolívar", "HC7": "Amazzonia ecuadoriana",
              "OA1": "Tumbes, Piura, Lambayeque", "OA2": "La Libertad, Cajamarca", "OA3": "Áncash, Huánuco", "OA4": "Lima, Callao, Junín, Pasco",
              "OA5": "Ica, Ayacucho, Huancavelica, Apurímac", "OA6": "Arequipa, Moquegua, Tacna", "OA7": "Cusco, Puno, Madre de Dios",
              "OA8": "Loreto, Ucayali", "OA9": "Amazonas, San Martín"})

# v1.2.4 (terza parte): Europa e Africa
EUAF = {
    # Austria: la cifra e' il Bundesland (OEVSV, corso di Betriebstechnik)
    "OE": by_prop("AUT", "iso_3166_2", {"OE1": "9", "OE2": "5", "OE3": "3", "OE4": "1", "OE5": "4", "OE6": "6", "OE7": "7", "OE8": "2", "OE9": "8"}, "AT-"),
    # Bielorussia: oblast (BFRR)
    "EU": by_prop("BLR", "iso_3166_2", {"EU1": "HM", "EU2": "MI", "EU3": "BR", "EU4": "HR", "EU6": "VI", "EU7": "MA", "EU8": "HO"}, "BY-"),
    # Serbia: YU1 Serbia centrale, YU7 Vojvodina (SRS)
    "YU": by_prop("SRB", "iso_3166_2", {"YU7": "01|02|03|04|05|06|07", "YU1": "00|08|09|10|11|12|13|14|15|16|17|18|19|20|21|22|23|24"}, "RS-"),
    # Ungheria: contee del diploma WAHUC (MRASZ); Natural Earth separa le citta' di contea: vanno con la loro contea
    "HA": by_prop("HUN", "iso_3166_2", {"HA0": "HB|SZ|DE|NY", "HA1": "GS|VA|ZA|GY|NK|SH|SN|ZE", "HA2": "KE|VE|TB|VM", "HA3": "BA|SO|TO|KV|PS|SS",
                                        "HA4": "FE|DU|SF", "HA5": "BU", "HA6": "HE|NO|EG|ST", "HA7": "PE|JN|ED|SK", "HA8": "BK|BE|CS|BC|HV|KM|SD",
                                        "HA9": "BZ|MI"}, "HU-"),
    # Bulgaria: LZ1/3/5/7 a sud dei Balcani, LZ2/4/6 a nord (BFRA)
    "LZ": by_prop("BGR", "iso_3166_2", {"LZ1": "01|02|09|10|13|14|16|20|21|22|23|24|26|28", "LZ2": "03|04|05|06|07|08|11|12|15|17|18|19|25|27"}, "BG-"),
    # Estonia: ES1 Tallinn e ES2 Harju (una contea sola in Natural Earth), ES0 isole occidentali (elenco RW3FO)
    "ES": by_prop("EST", "iso_3166_2", {"ES2": "37", "ES3": "57|70|51", "ES4": "44|59", "ES5": "78|49", "ES6": "65|82|86", "ES7": "84", "ES8": "67", "ES0": "74|39"}, "EE-"),
    # Nigeria (NARS); stati nati dopo con lo stato da cui vengono
    "5N": by_prop("NGA", "iso_3166_2", {"5N1": "OG|OY|ON|EK", "5N2": "KW|KO|NI|OS", "5N3": "ED|DE|AN", "5N4": "EN|RI|AB|BY|EB", "5N5": "CR|AK|IM|BE",
                                        "5N6": "PL|TA|BA|NA|GO", "5N7": "AD|YO|BO", "5N8": "KN|JI", "5N9": "KD|SO|KE|KT|ZA", "5N0": "LA|FC"}, "NG-"),
    # Sudan: regioni storiche (ST9 oggi e' il Sudan del Sud, Z8)
    "ST": by_prop("SDN", "iso_3166_2", {"ST2": "KH", "ST3": "GZ|SI|NW|NB", "ST4": "KN|KS", "ST5": "KA|GD", "ST6": "RS", "ST7": "NR|NO", "ST8": "DE|DN|DS|DW"}, "SD-"),
    # Senegal: regioni (nuove regioni con quella da cui vengono)
    "6W": by_prop("SEN", "iso_3166_2", {"6W1": "DK", "6W2": "ZG", "6W3": "DB", "6W4": "SL|MT", "6W5": "TC|KE", "6W6": "KL|KA", "6W7": "TH", "6W8": "LG",
                                        "6W9": "FK", "6W0": "KD|SE"}, "SN-"),
    # Liberia: contee (Gbapolu con Lofa, River Gee con Grand Gedeh)
    "EL": by_prop("LBR", "iso_3166_2", {"EL1": "GB|RI", "EL2": "MO|BM|MG", "EL3": "SI", "EL4": "MY|GK", "EL5": "LO|X1~", "EL6": "GG|X2~", "EL7": "BG",
                                        "EL8": "NI", "EL9": "CM"}, "LR-"),
    # RD Congo: le 11 province storiche
    "9Q": by_prop("COD", "iso_3166_2", {"9Q1": "KN", "9Q2": "BC", "9Q3": "BN", "9Q4": "EQ", "9Q5": "OR", "9Q6": "NK|SK|MA", "9Q7": "KA", "9Q8": "KE", "9Q9": "KW"}, "CD-"),
    # Tanzania: regioni (nuove regioni con quella da cui vengono)
    "5H": by_prop("TZA", "iso_3166_2", {"5H1": "06|07|10|11|15", "5H2": "01|09|25|26", "5H3": "19|02", "5H4": "16", "5H5": "12|17|21", "5H6": "04|29",
                                        "5H7": "14", "5H8": "08|20|24|28", "5H9": "05|18|13|22|27|30", "5H0": "03|23"}, "TZ-"),
}
AREAS.update(EUAF)
DEFAULT.update({"OE": "OE1", "EU": "EU1", "YU": "YU1", "HA": "HA5", "LZ": "LZ1", "ES": "ES2", "5N": "5N0", "ST": "ST2", "6W": "6W1", "EL": "EL2", "9Q": "9Q1", "5H": "5H3"})
EXTRA_DIGIT.update({"LZ": {"3": "LZ1", "5": "LZ1", "7": "LZ1", "4": "LZ2", "6": "LZ2"}, "ES": {"1": "ES2"}})
NAMES.update({"OE1": "Wien", "OE2": "Salzburg", "OE3": "Niederösterreich", "OE4": "Burgenland", "OE5": "Oberösterreich", "OE6": "Steiermark",
              "OE7": "Tirol", "OE8": "Kärnten", "OE9": "Vorarlberg",
              "EU1": "Minsk città (EU1, EW1)", "EU2": "Regione di Minsk", "EU3": "Brest", "EU4": "Grodno", "EU6": "Vitebsk", "EU7": "Mogilev", "EU8": "Gomel",
              "YU1": "Serbia centrale (YU1, YT1)", "YU7": "Vojvodina (YU7, YT7)",
              "HA0": "Hajdú-Bihar, Szabolcs", "HA1": "Győr-Moson-Sopron, Vas, Zala", "HA2": "Komárom-Esztergom, Veszprém", "HA3": "Baranya, Somogy, Tolna",
              "HA4": "Fejér", "HA5": "Budapest", "HA6": "Heves, Nógrád", "HA7": "Pest, Jász-Nagykun-Szolnok", "HA8": "Bács-Kiskun, Békés, Csongrád", "HA9": "Borsod-Abaúj-Zemplén",
              "LZ1": "Bulgaria sud (LZ1, LZ3, LZ5, LZ7)", "LZ2": "Bulgaria nord (LZ2, LZ4, LZ6)",
              "ES2": "Tallinn e Harju (ES1, ES2)", "ES3": "Lääne, Rapla, Järva", "ES4": "Ida-Viru, Lääne-Viru", "ES5": "Tartu, Jõgeva", "ES6": "Põlva, Valga, Võru",
              "ES7": "Viljandi", "ES8": "Pärnu", "ES0": "Saaremaa, Hiiumaa",
              "5N1": "Ogun, Oyo, Ondo, Ekiti", "5N2": "Kwara, Kogi, Niger, Osun", "5N3": "Edo, Delta, Anambra", "5N4": "Enugu, Rivers, Abia, Bayelsa, Ebonyi",
              "5N5": "Cross River, Akwa Ibom, Imo, Benue", "5N6": "Plateau, Taraba, Bauchi, Nasarawa, Gombe", "5N7": "Adamawa, Yobe, Borno", "5N8": "Kano, Jigawa",
              "5N9": "Kaduna, Sokoto, Kebbi, Katsina, Zamfara", "5N0": "Lagos, Abuja",
              "ST2": "Khartoum", "ST3": "Sudan centrale (Wad Madani)", "ST4": "Kordofan", "ST5": "Kassala, Gedaref", "ST6": "Mar Rosso (Port Sudan)",
              "ST7": "Nilo, Nord (Ad-Damir)", "ST8": "Darfur",
              "6W1": "Dakar", "6W2": "Ziguinchor", "6W3": "Diourbel", "6W4": "Saint-Louis, Matam", "6W5": "Tambacounda, Kédougou", "6W6": "Kaolack, Kaffrine",
              "6W7": "Thiès", "6W8": "Louga", "6W9": "Fatick", "6W0": "Kolda, Sédhiou",
              "EL1": "Grand Bassa, River Cess", "EL2": "Montserrado, Bomi, Margibi", "EL3": "Sinoe", "EL4": "Maryland, Grand Kru", "EL5": "Lofa, Gbarpolu",
              "EL6": "Grand Gedeh, River Gee", "EL7": "Bong", "EL8": "Nimba", "EL9": "Grand Cape Mount",
              "9Q1": "Kinshasa", "9Q2": "Kongo Central", "9Q3": "Bandundu", "9Q4": "Équateur", "9Q5": "Orientale", "9Q6": "Kivu, Maniema", "9Q7": "Katanga",
              "9Q8": "Kasaï orientale", "9Q9": "Kasaï occidentale",
              "5H1": "Zanzibar, Pemba", "5H2": "Arusha, Kilimanjaro, Tanga, Manyara", "5H3": "Dar es Salaam, Pwani", "5H4": "Morogoro", "5H5": "Lindi, Mtwara, Ruvuma",
              "5H6": "Iringa, Njombe", "5H7": "Mbeya", "5H8": "Kigoma, Rukwa, Tabora, Katavi", "5H9": "Lago Vittoria (Mwanza, Kagera, Mara, Shinyanga)", "5H0": "Dodoma, Singida"})

# v1.2.4 (quarta parte)
MORE = {
    # Slovacchia: kraj (Telekomunikacny urad SR / hamradio.sk); OM3 = nominativi del periodo precedente, senza zona
    "OM": by_prop("SVK", "iso_3166_2", {"OM1": "BL", "OM2": "TA", "OM4": "TC", "OM5": "NI", "OM6": "ZI", "OM7": "BC", "OM8": "KI", "OM0": "PV"}, "SK-"),
    # Rep. Ceca: OK1 Boemia, OK2 Moravia e Slesia (aree storiche; altre cifre senza zona)
    "OK": by_prop("CZE", "iso_3166_2", {"OK1": "PR|ST|JC|PL|KA|US|LI|KR|PA", "OK2": "JM|OL|MO|ZL|VY"}, "CZ-"),
    # Taiwan: BV1..BV9 (CTARL)
    "BV": by_prop("TWN", "iso_3166_2", {"BV1": "KEE|ILA", "BV2": "TPE|TPQ", "BV3": "HSQ|HSZ|TAO", "BV4": "TXG|MIA", "BV5": "CHA|NAN|YUN",
                                        "BV6": "CYI|CYQ|TNN", "BV7": "KHH", "BV8": "HUA|PIF|TTT", "BV9": "PEN"}, "TW-"),
    # Cuba: province storiche (FRC / EcuRed); 9 stazioni collettive, 0 speciali
    "CM": by_prop("CUB", "iso_3166_2", {"CM1": "01", "CM2": "03", "CM3": "15|16", "CM4": "99", "CM5": "04", "CM6": "05|06|07", "CM7": "08|09",
                                        "CM8": "10|11|12|13|14"}, "CU-"),
    # Panama: zone HP1..HP9 (province)
    "HP": by_prop("PAN", "iso_3166_2", {"HP1": "8", "HP2": "3|KY", "HP3": "4|NB", "HP4": "1", "HP5": "6", "HP6": "9", "HP7": "5|EM", "HP8": "2", "HP9": "7"}, "PA-"),
    # Brasile: un prefisso per stato (Anatel, tabella LABRE): sostituisce le aree per cifra
    "PY": by_prop("BRA", "iso_3166_2", {"PP1": "ES", "PY1": "RJ", "PP2": "GO", "PT2": "DF", "PQ2": "TO", "PY2": "SP", "PY3": "RS", "PY4": "MG",
                                        "PP5": "SC", "PY5": "PR", "PP6": "SE", "PY6": "BA", "PP7": "AL", "PR7": "PB", "PS7": "RN", "PT7": "CE",
                                        "PY7": "PE", "PP8": "AM", "PQ8": "AP", "PR8": "MA", "PS8": "PI", "PT8": "AC", "PV8": "RR", "PW8": "RO",
                                        "PY8": "PA", "PT9": "MS", "PY9": "MT"}, "BR-"),
    # Ucraina: oblast dalla prima lettera del suffisso (UARL); la Crimea (J) non e' disegnata
    "UR": by_prop("UKR", "iso_3166_2", {"UR-A": "59", "UR-B": "61", "UR-C": "71", "UR-D": "21", "UR-E": "12", "UR-F": "51", "UR-G": "65", "UR-H": "53",
                                        "UR-I": "14", "UR-K": "56", "UR-L": "63", "UR-M": "09", "UR-N": "05", "UR-P": "07", "UR-Q": "23", "UR-R": "74",
                                        "UR-S": "26", "UR-T": "68", "UR-U": "30|32", "UR-V": "35", "UR-W": "46", "UR-X": "18", "UR-Y": "77", "UR-Z": "48"}, "UA-"),
    # Argentina: provincia dalla prima lettera (o due) del suffisso (Radio Club Argentino)
    "LU": by_prop("ARG", "iso_3166_2", {"LU-A": "C", "LU-D": "B", "LU-F": "S", "LU-G": "H", "LU-GP": "P", "LU-H": "X", "LU-I": "N", "LU-J": "E",
                                        "LU-K": "T", "LU-L": "W", "LU-M": "M", "LU-N": "G", "LU-O": "A", "LU-P": "J", "LU-Q": "D", "LU-R": "K",
                                        "LU-S": "F", "LU-T": "Y", "LU-U": "L", "LU-V": "R", "LU-W": "U", "LU-X": "Z", "LU-XP": "V", "LU-Y": "Q"}, "AR-"),
}
AREAS.update(MORE)
DEFAULT.update({"OM": "", "OK": "", "BV": "BV2", "CM": "", "HP": "HP1", "PY": "PY2", "UR": "UR-U", "LU": "LU-A"})
EXTRA_DIGIT.update({"PY": {"1": "PY1", "2": "PY2", "3": "PY3", "4": "PY4", "5": "PY5", "6": "PY6", "7": "PY7", "8": "PY8", "9": "PY9"}})
PFX = {"PY": True}        # il prefisso intero sceglie lo stato (PW8 -> Rondonia); se non e' in tabella vale la cifra
LETTER = {   # prima lettera (o intervallo di due lettere) del suffisso -> area
    "UR": {k: "UR-" + k for k in "ABCDEFGHIKLMNPQRSTUVWXYZ"},
    "LU": dict({"A": "LU-A", "B": "LU-A", "C": "LU-A", "D": "LU-D", "E": "LU-D", "GA-GO": "LU-G", "GP-GZ": "LU-GP", "XA-XO": "LU-X", "XP-XZ": "LU-XP"},
               **{k: "LU-" + k for k in "FHIJKLMNOPQRSTUVWY"}),
}
NAMES.update({"OM1": "Bratislavský kraj", "OM2": "Trnavský kraj", "OM4": "Trenčiansky kraj", "OM5": "Nitriansky kraj", "OM6": "Žilinský kraj",
              "OM7": "Banskobystrický kraj", "OM8": "Košický kraj", "OM0": "Prešovský kraj",
              "OK1": "Boemia (OK1, area storica)", "OK2": "Moravia e Slesia (OK2, area storica)",
              "BV1": "Keelung, Yilan", "BV2": "Taipei, New Taipei", "BV3": "Hsinchu, Taoyuan", "BV4": "Taichung, Miaoli", "BV5": "Changhua, Nantou, Yunlin",
              "BV6": "Chiayi, Tainan", "BV7": "Kaohsiung", "BV8": "Hualien, Pingtung, Taitung", "BV9": "Penghu",
              "CM1": "Pinar del Río", "CM2": "La Habana", "CM3": "Artemisa, Mayabeque", "CM4": "Isla de la Juventud", "CM5": "Matanzas",
              "CM6": "Villa Clara, Cienfuegos, Sancti Spíritus", "CM7": "Ciego de Ávila, Camagüey", "CM8": "Oriente (Las Tunas, Holguín, Granma, Santiago, Guantánamo)",
              "HP1": "Panamá", "HP2": "Colón, Guna Yala", "HP3": "Chiriquí", "HP4": "Bocas del Toro", "HP5": "Herrera", "HP6": "Veraguas", "HP7": "Darién",
              "HP8": "Coclé", "HP9": "Los Santos",
              "PP1": "Espírito Santo", "PY1": "Rio de Janeiro", "PP2": "Goiás", "PT2": "Distrito Federal", "PQ2": "Tocantins", "PY2": "São Paulo",
              "PY3": "Rio Grande do Sul", "PY4": "Minas Gerais", "PP5": "Santa Catarina", "PY5": "Paraná", "PP6": "Sergipe", "PY6": "Bahia",
              "PP7": "Alagoas", "PR7": "Paraíba", "PS7": "Rio Grande do Norte", "PT7": "Ceará", "PY7": "Pernambuco", "PP8": "Amazonas", "PQ8": "Amapá",
              "PR8": "Maranhão", "PS8": "Piauí", "PT8": "Acre", "PV8": "Roraima", "PW8": "Rondônia", "PY8": "Pará", "PT9": "Mato Grosso do Sul", "PY9": "Mato Grosso",
              "UR-A": "Sumy", "UR-B": "Ternopil", "UR-C": "Cherkasy", "UR-D": "Zakarpattia", "UR-E": "Dnipro", "UR-F": "Odesa", "UR-G": "Kherson",
              "UR-H": "Poltava", "UR-I": "Donetsk", "UR-K": "Rivne", "UR-L": "Kharkiv", "UR-M": "Luhansk", "UR-N": "Vinnytsia", "UR-P": "Volyn",
              "UR-Q": "Zaporizhzhia", "UR-R": "Chernihiv", "UR-S": "Ivano-Frankivsk", "UR-T": "Khmelnytskyi", "UR-U": "Kyiv (città e oblast)",
              "UR-V": "Kirovohrad", "UR-W": "Lviv", "UR-X": "Zhytomyr", "UR-Y": "Chernivtsi", "UR-Z": "Mykolaiv",
              "LU-A": "Ciudad de Buenos Aires", "LU-D": "Buenos Aires", "LU-F": "Santa Fe", "LU-G": "Chaco", "LU-GP": "Formosa", "LU-H": "Córdoba",
              "LU-I": "Misiones", "LU-J": "Entre Ríos", "LU-K": "Tucumán", "LU-L": "Corrientes", "LU-M": "Mendoza", "LU-N": "Santiago del Estero",
              "LU-O": "Salta", "LU-P": "San Juan", "LU-Q": "San Luis", "LU-R": "Catamarca", "LU-S": "La Rioja", "LU-T": "Jujuy", "LU-U": "La Pampa",
              "LU-V": "Río Negro", "LU-W": "Chubut", "LU-X": "Santa Cruz", "LU-XP": "Tierra del Fuego", "LU-Y": "Neuquén"})

# v1.2.4 (quinta parte): Mongolia per cifra (centri delle aree); Kazakhstan e Uzbekistan dalla prima lettera del suffisso (RW3FO)
MORE2 = {
    "JT": by_prop("MNG", "iso_3166_2", {"JT1": "1", "JT2": "061", "JT3": "053"}, "MN-"),
    # Islanda: aree storiche (fino al 22/12/2017 la cifra indicava il distretto; i nominativi rilasciati dopo valgono ovunque)
    "TF": by_prop("ISL", "iso_3166_2", {"TF1": "8", "TF2": "3", "TF3": "0|1", "TF4": "4", "TF5": "5|6", "TF6": "7", "TF8": "2"}, "IS-"),
    "UN": by_prop("KAZ", "iso_3166_2", {"UN-A": "KZ-MAN", "UN-B": "KZ-AKM|KZ-AST", "UN-C": "KZ-SEV", "UN-F": "KZ-PAV", "UN-G": "name=Almaty City",
                                        "UN-I": "KZ-AKT", "UN-J": "KZ-VOS", "UN-K": "KZ-KZY", "UN-L": "KZ-KUS", "UN-M": "KZ-ZAP", "UN-N": "KZ-YUZ",
                                        "UN-O": "KZ-ATY", "UN-P": "KZ-KAR", "UN-Q": "name=Almaty", "UN-T": "KZ-ZHA"}),
    "UK": by_prop("UZB", "iso_3166_2", {"UK-B": "TK|TO", "UK-C": "QA", "UK-D": "SI", "UK-F": "AN", "UK-G": "FA", "UK-I": "SA", "UK-L": "BU",
                                        "UK-O": "NG", "UK-Q": "NW", "UK-T": "SU", "UK-U": "XO", "UK-V": "JI", "UK-Z": "QR"}, "UZ-"),
}
AREAS.update(MORE2)
DEFAULT.update({"JT": "", "TF": ""})
LETTER.update({
    # Kazakhstan: lettere delle vecchie oblast; D Semipalatinsk -> Kazakhstan Orientale, E Kokchetav -> Nord, R Zhezkazgan -> Karaganda,
    # V Taldykorgan -> regione di Almaty, Y Turgay -> Kostanay (le oblast di allora sono confluite in queste)
    "UN": dict({k: "UN-" + k for k in "ABCFGIJKLMNOPQT"}, D="UN-J", E="UN-C", R="UN-P", V="UN-Q", Y="UN-L", Z="UN-B", S="UN-K"),
    "UK": dict({k: "UK-" + k for k in "BCDFGILOQTUVZ"}, A="UK-B"),
})
NAMES.update({"JT1": "Ulaanbaatar", "JT2": "Est (Dornod)", "JT3": "Sud (Ömnögovi, Dalanzadgad)",
              "TF1": "Suðurland (area storica)", "TF2": "Vesturland (area storica)", "TF3": "Reykjavík e dintorni (area storica)", "TF4": "Vestfirðir (area storica)",
              "TF5": "Norðurland (area storica)", "TF6": "Austurland (area storica)", "TF8": "Suðurnes, Keflavík (area storica)",
              "UN-A": "Mangystau", "UN-B": "Akmola, Astana", "UN-C": "Kazakhstan Settentrionale (Petropavl, ex Kokchetav)", "UN-F": "Pavlodar", "UN-G": "Almaty (città)",
              "UN-I": "Aktobe", "UN-J": "Kazakhstan Orientale (ex Semipalatinsk)", "UN-K": "Kyzylorda, Baikonur", "UN-L": "Kostanay (ex Turgay)", "UN-M": "Kazakhstan Occidentale (Oral)",
              "UN-N": "Kazakhstan Meridionale (Shymkent)", "UN-O": "Atyrau", "UN-P": "Karaganda (ex Zhezkazgan)", "UN-Q": "Almaty (regione, ex Taldykorgan)", "UN-T": "Zhambyl",
              "UK-B": "Tashkent (città e regione)", "UK-C": "Qashqadaryo", "UK-D": "Sirdaryo", "UK-F": "Andijon", "UK-G": "Fergana", "UK-I": "Samarcanda",
              "UK-L": "Bukhara", "UK-O": "Namangan", "UK-Q": "Navoiy", "UK-T": "Surxondaryo", "UK-U": "Khorezm", "UK-V": "Jizzakh", "UK-Z": "Karakalpakstan"})


def main(ne1, maps):
    d = json.load(open(f"{maps}/dxcc.json", encoding="utf-8"))
    a1 = json.load(open(ne1, encoding="utf-8"))["features"]
    shapes, names, cont = dict(d["shapes"]), dict(d["names"]), dict(d.get("cont", {}))
    areas, groups, pfx, letters = {}, {}, {}, {}
    GEO = {}
    for ent, (a3, key, gs) in AREAS.items():
        if ent not in shapes:
            print("manca l'entita'", ent); continue
        made = {}
        for code, vals in gs.items():
            def hit(p):
                if (p.get("name") or "") == "Cotabato" and code == "DU8":   # Natural Earth: Cotabato in due regioni, entrambe area 8
                    return True
                return p.get(key) in vals or ("name=" + (p.get("name") or "")) in vals
            parts = [shape(f["geometry"]).buffer(0) for f in a1 if f["properties"].get("adm0_a3") == a3
                     and hit(f["properties"]) and "Lord Howe" not in (f["properties"].get("name") or "")]
            if not parts:
                print("nessuna regione per", code); continue
            g = unary_union(parts).buffer(0)
            if code in CUT:
                from shapely.geometry import box
                g = g.difference(box(*CUT[code]))
            g = BW.wrap(g)
            if g.is_empty:
                continue
            c = g.representative_point(); lx, ly = BW.px(c.x, c.y)
            made[code] = {"d": "", "label": [round(lx / 4, 1), round(ly / 4, 1)]}
            GEO[code] = BW.proj_float(g)   # v1.2.4: contorno pulito dopo, insieme ai paesi vicini
        if not made:
            continue
        shapes.pop(ent); names.pop(ent, None); ec = cont.pop(ent, "")
        for code, s in made.items():
            shapes[code] = s; names[code] = NAMES.get(code, code); cont[code] = ec
        groups[ent] = sorted(made)
        if ent in LETTER:   # Ucraina, Argentina: la zona e' nella lettera del suffisso, non nella cifra
            letters[ent] = LETTER[ent]
            continue
        dig = {}
        for code in made:
            k = code.replace("/e", "")
            if k[-1].isdigit():
                dig[k[-1]] = code
        if ent in PFX:
            pfx[ent] = {c: c for c in made}
        dig.update(EXTRA_DIGIT.get(ent, {}))
        dig["*"] = DEFAULT.get(ent, sorted(made)[0])
        areas[ent] = dig
    # v1.2.4: paesi e aree in una copertura unica: confini comuni identici (vedi coverage.py)
    import coverage as CV
    keys = list(shapes)
    geoms = [GEO[k] if k in GEO else CV.rings_to_geom(CV.decode_d(shapes[k]["d"])) for k in keys]
    G = CV.simplify(CV.repair(geoms, 0.5), 0.5)
    for k, g in zip(keys, G):
        dd = CV.path_d(g, 1, 0.4 if k in GEO else 0)
        if dd:
            shapes[k] = dict(shapes[k], d=dd)
        elif not shapes[k]["d"]:
            shapes.pop(k)
    out = dict(d, shapes=shapes, names=names, cont=cont, areas=areas, areaGroups=groups, areaPfx=pfx, areaLetter=letters,
               source=d.get("source", "") + "; call areas by prefix digit (indicative): Natural Earth 10m admin_1")
    json.dump(out, open(f"{maps}/wpx.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("wpx", len(shapes), "forme,", sum(len(v) for v in groups.values()), "aree in", len(groups), "paesi")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
