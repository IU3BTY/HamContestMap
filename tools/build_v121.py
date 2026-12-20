"""
Ham Contest Map v1.2.1 - mappe nuove.

  eudx.json  EU DX Contest: 275 regioni UE (codici AT01 ... SE21, regolamento www.eudx-contest.com, punto 7).
             Le regioni oltremare senza contorno sulla mappa europea (FR14-FR20, NL13) sono nell'elenco extra
             del profilo; Azzorre, Madeira e Canarie sono spostate vicino alla costa (riquadri), Pantelleria/
             Lampedusa/Linosa (IT17) e' un cerchio. I confini delle regioni che non coincidono con le province di
             Natural Earth (Selija LV06, regioni di Malta, Slovenia) sono indicativi.
  sac.json   Scandinavian Activity Contest: aree di nominativo SM0-SM7 (contee svedesi) e OH1-OH9 (regioni
             finlandesi), OH0 Aland, OJ0 Market Reef (cerchio); Norvegia, Danimarca, Islanda, Faroe, Groenlandia,
             Svalbard e Jan Mayen interi; la Groenlandia e' un cerchio (Tasiilaq) (le cifre dei loro nominativi non indicano una zona).
La mappa WAE (wae.json) e' fatta da build_dxcc.py (entita' DXCC con le aree di nominativo W, VE, VK, ZL, ZS, JA,
PY, RA).
Fonti: Natural Earth 10m admin_1, 50m admin_0 (pubblico dominio).
Uso:  python build_v121.py ne_10m_admin_1.geojson ne_50m_admin_0.geojson ../web/maps [--sac]   (--sac: solo sac.json)
"""
import json, sys, math
from shapely.geometry import shape, mapping, Point
from shapely.ops import unary_union
from build_maps import build_custom, lcc, shift_geom

EUDX_NAMES = {
 "AT01": "Vienna", "AT02": "Salzburg", "AT03": "Lower Austria", "AT04": "Burgenland", "AT05": "Upper Austria", "AT06": "Styria",
 "AT07": "Tyrol", "AT08": "Carinthia", "AT09": "Vorarlberg",
 "BE01": "Bruxelles-Capital Region", "BE02": "Walloon Brabant", "BE03": "Flemish Brabant", "BE04": "Antwerp", "BE05": "Limburg",
 "BE06": "Liège", "BE07": "Namur", "BE08": "Hainaut", "BE09": "Luxemburg", "BE10": "West Flanders", "BE11": "East Flanders",
 "BG01": "Severozapaden", "BG02": "Severen tsentralen", "BG03": "Severoiztochen", "BG04": "Yugoiztochen", "BG05": "Yugozapaden",
 "BG06": "Yuzhen tsentralen",
 "HR01": "Central Croatia", "HR02": "Central and Southern Adriatic (Dalmatia)", "HR03": "East Croatia (Slavonia)",
 "HR04": "North Adria & Lika", "HR05": "North-West Croatia",
 "CY01": "Nicosia", "CY02": "Famagusta", "CY03": "Limassol", "CY04": "Larnaca", "CY05": "Paphos",
 "CZ01": "Prague", "CZ02": "South Bohemia", "CZ03": "South Moravia", "CZ04": "Karlovy Vary", "CZ05": "Hradec Králové",
 "CZ06": "Liberec", "CZ07": "Moravia-Silesia", "CZ08": "Olomouc", "CZ09": "Pardubice", "CZ10": "Plzeň", "CZ11": "Central Bohemia",
 "CZ12": "Ústí nad Labem", "CZ13": "Zlín", "CZ14": "Vysočina",
 "DK01": "Hovedstaden", "DK02": "Midtjylland", "DK03": "Nordjylland", "DK04": "Sjælland", "DK05": "Syddanmark",
 "EE01": "Northern Estonia", "EE02": "Western Estonia", "EE03": "Central Estonia", "EE04": "Northeastern Estonia",
 "EE05": "Southern Estonia",
 "FI01": "Lapland", "FI02": "North Ostrobothnia", "FI03": "Kainuu", "FI04": "North Karelia", "FI05": "North Savo",
 "FI06": "South Savo", "FI07": "South Karelia", "FI08": "Central Finland", "FI09": "South Ostrobothnia", "FI10": "Ostrobothnia",
 "FI11": "Central Ostrobothnia", "FI12": "Pirkanmaa", "FI13": "Satakunta", "FI14": "Päijät-Häme", "FI15": "Kanta-Häme",
 "FI16": "Kymenlaakso", "FI17": "Uusimaa", "FI18": "Southwest Finland", "FI19": "Åland",
 "FR01": "Auvergne-Rhône-Alpes", "FR02": "Bourgogne-Franche-Comté", "FR03": "Bretagne", "FR04": "Centre-Val de Loire",
 "FR05": "Corse", "FR06": "Grand Est", "FR07": "Hauts-de-France", "FR08": "Île-de-France", "FR09": "Normandie",
 "FR10": "Nouvelle-Aquitaine", "FR11": "Occitanie", "FR12": "Pays de la Loire", "FR13": "Provence-Alpes-Côte d'Azur",
 "DE01": "Baden-Württemberg", "DE02": "Bavaria", "DE03": "Berlin", "DE04": "Brandenburg", "DE05": "Bremen", "DE06": "Hamburg",
 "DE07": "Hesse", "DE08": "Lower Saxony", "DE09": "Mecklenburg-Vorpommern", "DE10": "North Rhine-Westphalia",
 "DE11": "Rhineland-Palatinate", "DE12": "Saarland", "DE13": "Saxony", "DE14": "Saxony-Anhalt", "DE15": "Schleswig-Holstein",
 "DE16": "Thuringia",
 "GR01": "Attica", "GR02": "Central Greece", "GR03": "Central Macedonia", "GR04": "Crete", "GR05": "Eastern Macedonia and Thrace",
 "GR06": "Epirus", "GR07": "Ionian Islands", "GR08": "North Aegean", "GR09": "Peloponnese", "GR10": "South Aegean",
 "GR11": "Thessaly", "GR12": "Western Greece", "GR13": "Western Macedonia",
 "HU01": "Northern Hungary", "HU02": "Northern Great Plain", "HU03": "Southern Great Plain", "HU04": "Central Hungary",
 "HU05": "Central Transdanubia", "HU06": "Western Transdanubia", "HU07": "Southern Transdanubia",
 "IE01": "Leinster", "IE02": "Ulster", "IE03": "Munster", "IE04": "Connacht",
 "IT01": "Abruzzo", "IT02": "Valle d'Aosta", "IT03": "Puglia", "IT04": "Basilicata", "IT05": "Calabria", "IT06": "Campania",
 "IT07": "Emilia-Romagna", "IT08": "Friuli-Venezia Giulia", "IT09": "Lazio", "IT10": "Liguria", "IT11": "Lombardia",
 "IT12": "Marche", "IT13": "Molise", "IT14": "Piemonte", "IT15": "Sardegna", "IT16": "Sicilia",
 "IT17": "Pantelleria, Lampedusa, Linosa", "IT18": "Trentino-Alto Adige", "IT19": "Toscana", "IT20": "Umbria", "IT21": "Veneto",
 "LV01": "Riga", "LV02": "Kurzeme", "LV03": "Latgale", "LV04": "Zemgale", "LV05": "Vidzeme", "LV06": "Selija",
 "LT01": "North", "LT02": "East", "LT03": "Central", "LT04": "West", "LT05": "South", "LX01": "Luxembourg",
 "MT01": "San Ġwann (Central)", "MT02": "Gozo", "MT03": "Northern", "MT04": "South Eastern", "MT05": "Southern",
 "NL01": "Drenthe", "NL02": "Flevoland", "NL03": "Friesland", "NL04": "Gelderland", "NL05": "Groningen", "NL06": "Limburg",
 "NL07": "North Brabant", "NL08": "North Holland", "NL09": "Overijssel", "NL10": "South Holland", "NL11": "Utrecht",
 "NL12": "Zeeland",
 "PL01": "Greater Poland", "PL02": "Kuyavia-Pomerania", "PL03": "Lesser Poland", "PL04": "Łódź", "PL05": "Lower Silesia",
 "PL06": "Lublin", "PL07": "Lubusz", "PL08": "Masovia", "PL09": "Opole", "PL10": "Podlaskie", "PL11": "Pomerania",
 "PL12": "Silesia", "PL13": "Subcarpathia", "PL14": "Holy Cross", "PL15": "Warmia-Masuria", "PL16": "West Pomerania",
 "PT01": "Açores", "PT02": "Alentejo", "PT03": "Algarve", "PT04": "Centro", "PT05": "Lisboa e Vale do Tejo", "PT06": "Madeira",
 "PT07": "Norte",
 "RO01": "Nord-Est", "RO02": "Sud-Est", "RO03": "Sud - Muntenia", "RO04": "Sud-Vest Oltenia", "RO05": "Vest", "RO06": "Nord-Vest",
 "RO07": "Centru", "RO08": "București - Ilfov",
 "SK01": "Bratislava", "SK02": "Trnava", "SK03": "Trenčín", "SK04": "Nitra", "SK05": "Žilina", "SK06": "Banská Bystrica",
 "SK07": "Prešov", "SK08": "Košice",
 "SI01": "Primorska", "SI02": "Osrednja Slovenija", "SI03": "Koroška", "SI04": "Štajerska", "SI05": "Prekmurje",
 "SI06": "Ljubljana mesto",
 "ES01": "Andalusia", "ES02": "Catalonia", "ES03": "Madrid", "ES04": "Valencian Community", "ES05": "Galicia",
 "ES06": "Castile and León", "ES07": "Basque Country", "ES08": "Castilla-La Mancha", "ES09": "Canary Islands", "ES10": "Murcia",
 "ES11": "Aragon", "ES12": "Extremadura", "ES13": "Balearic Islands", "ES14": "Asturias", "ES15": "Navarre", "ES16": "Cantabria",
 "ES17": "La Rioja", "ES18": "Ceuta", "ES19": "Melilla",
 "SE01": "Stockholm", "SE02": "Uppsala", "SE03": "Södermanland", "SE04": "Östergötland", "SE05": "Jönköping", "SE06": "Kronoberg",
 "SE07": "Kalmar", "SE08": "Gotland", "SE09": "Blekinge", "SE10": "Skåne", "SE11": "Halland", "SE12": "Västra Götaland",
 "SE13": "Värmland", "SE14": "Örebro", "SE15": "Västmanland", "SE16": "Dalarna", "SE17": "Gävleborg", "SE18": "Västernorrland",
 "SE19": "Jämtland", "SE20": "Västerbotten", "SE21": "Norrbotten",
}
# regioni senza contorno sulla mappa europea (elenco extra del profilo)
EUDX_EXTRA = {"FR14": "French Guiana", "FR15": "Guadeloupe", "FR16": "Martinique", "FR17": "Mayotte", "FR18": "La Réunion",
              "FR19": "Saint Martin", "FR20": "France d'outre-mer (FO, FP)", "NL13": "Overseas Countries and Territories (PJ, P4)"}


def by(d):
    """{codice: "a b c"} -> {a: codice, ...}"""
    out = {}
    for code, keys in d.items():
        for k in keys.split("|"):
            out[k] = code
    return out


ISO = by({
 # Bulgaria NUTS2
 "BG01": "BG-05|BG-06|BG-11|BG-12|BG-15", "BG02": "BG-04|BG-07|BG-17|BG-18|BG-19", "BG03": "BG-03|BG-08|BG-25|BG-27",
 "BG04": "BG-02|BG-20|BG-24|BG-28", "BG05": "BG-01|BG-10|BG-14|BG-22|BG-23", "BG06": "BG-09|BG-13|BG-16|BG-21|BG-26",
 # Croazia (contee)
 "HR01": "HR-03|HR-04|HR-07", "HR02": "HR-13|HR-15|HR-17|HR-19", "HR03": "HR-10|HR-11|HR-12|HR-14|HR-16",
 "HR04": "HR-08|HR-09|HR-18", "HR05": "HR-01|HR-02|HR-05|HR-06|HR-20|HR-21",
 "CY01": "CY-01", "CY02": "CY-04", "CY03": "CY-02", "CY04": "CY-03", "CY05": "CY-05",
 "CZ01": "CZ-PR", "CZ02": "CZ-JC", "CZ03": "CZ-JM", "CZ04": "CZ-KA", "CZ05": "CZ-KR", "CZ06": "CZ-LI", "CZ07": "CZ-MO",
 "CZ08": "CZ-OL", "CZ09": "CZ-PA", "CZ10": "CZ-PL", "CZ11": "CZ-ST", "CZ12": "CZ-US", "CZ13": "CZ-ZL", "CZ14": "CZ-VY",
 "DK01": "DK-84", "DK02": "DK-82", "DK03": "DK-81", "DK04": "DK-85", "DK05": "DK-83",
 "EE01": "EE-37", "EE02": "EE-39|EE-57|EE-67|EE-74", "EE03": "EE-51|EE-59|EE-70", "EE04": "EE-44",
 "EE05": "EE-49|EE-65|EE-78|EE-82|EE-84|EE-86",
 "FI01": "FI-10", "FI02": "FI-14", "FI03": "FI-05", "FI04": "FI-13", "FI05": "FI-15", "FI06": "FI-04", "FI07": "FI-02",
 "FI08": "FI-08", "FI09": "FI-03", "FI10": "FI-12", "FI11": "FI-07", "FI12": "FI-11", "FI13": "FI-17", "FI14": "FI-16",
 "FI15": "FI-06", "FI16": "FI-09", "FI17": "FI-18", "FI18": "FI-19",
 "DE01": "DE-BW", "DE02": "DE-BY", "DE03": "DE-BE", "DE04": "DE-BB", "DE05": "DE-HB", "DE06": "DE-HH", "DE07": "DE-HE",
 "DE08": "DE-NI", "DE09": "DE-MV", "DE10": "DE-NW", "DE11": "DE-RP", "DE12": "DE-SL", "DE13": "DE-SN", "DE14": "DE-ST",
 "DE15": "DE-SH", "DE16": "DE-TH",
 "GR01": "GR-A1", "GR02": "GR-H", "GR03": "GR-B|GR-69", "GR04": "GR-M", "GR05": "GR-A", "GR06": "GR-D", "GR07": "GR-F",
 "GR08": "GR-K", "GR09": "GR-J", "GR10": "GR-L", "GR11": "GR-E", "GR12": "GR-G", "GR13": "GR-C",
 "IE01": "IE-D|IE-WW|IE-WX|IE-KK|IE-MH|IE-KE|IE-CW|IE-LS|IE-OY|IE-WH|IE-LD|IE-LH", "IE02": "IE-DL|IE-CN|IE-MN",
 "IE03": "IE-CO|IE-KY|IE-LK|IE-CE|IE-TA|IE-WD", "IE04": "IE-G|IE-MO|IE-SO|IE-RN|IE-LM",
 "LT01": "LT-PN|LT-SA", "LT02": "LT-UT|LT-VL", "LT03": "LT-TA|LT-KU", "LT04": "LT-KL|LT-TE", "LT05": "LT-MR|LT-AL",
 "LX01": "LU-D|LU-G|LU-L",
 "NL01": "NL-DR", "NL02": "NL-FL", "NL03": "NL-FR", "NL04": "NL-GE", "NL05": "NL-GR", "NL06": "NL-LI", "NL07": "NL-NB",
 "NL08": "NL-NH", "NL09": "NL-OV", "NL10": "NL-ZH", "NL11": "NL-UT", "NL12": "NL-ZE",
 "PL01": "PL-WP", "PL02": "PL-KP", "PL03": "PL-MA", "PL04": "PL-LD", "PL05": "PL-DS", "PL06": "PL-LU", "PL07": "PL-LB",
 "PL08": "PL-MZ", "PL09": "PL-OP", "PL10": "PL-PD", "PL11": "PL-PM", "PL12": "PL-SL", "PL13": "PL-PK", "PL14": "PL-SK",
 "PL15": "PL-WN", "PL16": "PL-ZP",
 "PT01": "PT-20", "PT02": "PT-07|PT-12|PT-02", "PT03": "PT-08", "PT04": "PT-05|PT-09|PT-10|PT-06|PT-01|PT-18",
 "PT05": "PT-11|PT-15|PT-14", "PT06": "PT-30", "PT07": "PT-16|PT-04|PT-17|PT-03|PT-13",
 "RO01": "RO-BC|RO-BT|RO-IS|RO-NT|RO-SV|RO-VS", "RO02": "RO-BR|RO-BZ|RO-CT|RO-GL|RO-TL|RO-VN",
 "RO03": "RO-AG|RO-CL|RO-DB|RO-GR|RO-IL|RO-PH|RO-TR", "RO04": "RO-DJ|RO-GJ|RO-MH|RO-OT|RO-VL", "RO05": "RO-AR|RO-CS|RO-HD|RO-TM",
 "RO06": "RO-BH|RO-BN|RO-CJ|RO-MM|RO-SJ|RO-SM", "RO07": "RO-AB|RO-BV|RO-CV|RO-HR|RO-MS|RO-SB", "RO08": "RO-B|RO-IF",
 "SK01": "SK-BL", "SK02": "SK-TA", "SK03": "SK-TC", "SK04": "SK-NI", "SK05": "SK-ZI", "SK06": "SK-BC", "SK07": "SK-PV",
 "SK08": "SK-KI",
 "SE01": "SE-AB", "SE02": "SE-C", "SE03": "SE-D", "SE04": "SE-E", "SE05": "SE-F", "SE06": "SE-G", "SE07": "SE-H", "SE08": "SE-I",
 "SE09": "SE-K", "SE10": "SE-M", "SE11": "SE-N", "SE12": "SE-O", "SE13": "SE-S", "SE14": "SE-T", "SE15": "SE-U", "SE16": "SE-W",
 "SE17": "SE-X", "SE18": "SE-Y", "SE19": "SE-Z", "SE20": "SE-AC", "SE21": "SE-BD",
})
NAME = {
 "AT": by({"AT01": "Wien", "AT02": "Salzburg", "AT03": "Niederösterreich", "AT04": "Burgenland", "AT05": "Oberösterreich",
           "AT06": "Steiermark", "AT07": "Tirol", "AT08": "Kärnten", "AT09": "Vorarlberg"}),
 "BE": by({"BE01": "Brussels", "BE02": "Walloon Brabant", "BE03": "Flemish Brabant", "BE04": "Antwerp", "BE05": "Limburg",
           "BE06": "Liege", "BE07": "Namur", "BE08": "Hainaut", "BE09": "Luxembourg", "BE10": "West Flanders", "BE11": "East Flanders"}),
}
REGION = {
 "FR": by({"FR01": "Auvergne-Rhône-Alpes", "FR02": "Bourgogne-Franche-Comté", "FR03": "Bretagne", "FR04": "Centre-Val de Loire",
           "FR05": "Corse", "FR06": "Grand Est", "FR07": "Hauts-de-France", "FR08": "Île-de-France", "FR09": "Normandie",
           "FR10": "Nouvelle-Aquitaine", "FR11": "Occitanie", "FR12": "Pays de la Loire", "FR13": "Provence-Alpes-Côte-d'Azur"}),
 "HU": by({"HU01": "Northern Hungary", "HU02": "Northern Great Plain", "HU03": "Great Southern Plain", "HU04": "Central Hungary",
           "HU05": "Central Transdanubia", "HU06": "Western Transdanubia", "HU07": "Southern Transdanubia"}),
 "IT": by({"IT01": "Abruzzo", "IT02": "Valle d'Aosta", "IT03": "Apulia", "IT04": "Basilicata", "IT05": "Calabria", "IT06": "Campania",
           "IT07": "Emilia-Romagna", "IT08": "Friuli-Venezia Giulia", "IT09": "Lazio", "IT10": "Liguria", "IT11": "Lombardia",
           "IT12": "Marche", "IT13": "Molise", "IT14": "Piemonte", "IT15": "Sardegna", "IT16": "Sicily", "IT18": "Trentino-Alto Adige",
           "IT19": "Toscana", "IT20": "Umbria", "IT21": "Veneto"}),
 "LV": by({"LV01": "Riga", "LV02": "Kurzeme", "LV03": "Latgale", "LV04": "Zemgale", "LV05": "Vidzeme"}),
 "SI": by({"SI01": "Goriška|Obalno-kraška|Notranjsko-kraška", "SI02": "Osrednjeslovenska|Gorenjska|Zasavska|Jugovzhodna Slovenija",
           "SI03": "Koroška", "SI04": "Podravska|Savinjska|Spodnjeposavska", "SI05": "Pomurska"}),
 "ES": by({"ES01": "Andalucía", "ES02": "Cataluña", "ES03": "Madrid", "ES04": "Valenciana", "ES05": "Galicia", "ES06": "Castilla y León",
           "ES07": "País Vasco", "ES08": "Castilla-La Mancha", "ES09": "Canary Is.", "ES10": "Murcia", "ES11": "Aragón",
           "ES12": "Extremadura", "ES13": "Islas Baleares", "ES14": "Asturias", "ES15": "Foral de Navarra", "ES16": "Cantabria",
           "ES17": "La Rioja", "ES18": "Ceuta", "ES19": "Melilla"}),
}
# Selija (LV06): comuni a sud della Daugava tra Zemgale e Latgale (indicativo)
SELIJA = {"Neretas", "Viesites", "Aknistes", "Jaunjelgavas", "Salas", "Jekabpils", "Ilukstes"}
# Malta: regioni 2009-2021 per consiglio locale (indicativo)
MALTA = by({
 "MT01": "Attard|Balzan|Birkirkara|Gżira|Iklin|Lija|Msida|Pembroke|San Ġwann|Santa Venera|San Giljan|Swieqi|Ta' Xbiex|Sliema|Pietà|Ħamrun",
 "MT03": "Dingli|Għargħur|Mellieħa|Mġarr|Mosta|Mtarfa|Naxxar|Rabat|San Pawl il-Bahar|Mdina",
 "MT04": "Birgu|Birżebbuġa|Għaxaq|Gudja|Kalkara|Marsaskala|Marsaxlokk|Isla|Żabbar|Żejtun|Cospicua|Xgħajra|Fgura|Tarxien|Santa Luċija",
 "MT05": "Valletta|Floriana|Marsa|Paola|Qormi|Siġġiewi|Żebbuġ|Żurrieq|Qrendi|Mqabba|Kirkop|Luqa|Safi",
})
SHIFT = {"PT-20": (12, 3), "PT-30": (4, 5), "ES09": (3, 7)}   # Azzorre, Madeira, Canarie vicino alla costa


def eudx_code(p):
    c, iso, name, reg = p["iso_a2"], p["iso_3166_2"], p["name"], p.get("region")
    if c == "AX":
        return "FI19"
    if c in NAME:
        return NAME[c].get(name)
    if c == "LV":
        return "LV06" if name in SELIJA else REGION["LV"].get(reg)
    if c == "MT":
        return "MT02" if reg == "Gozo" else MALTA.get(name, "MT03" if reg == "Malta Majjistral" else "MT05")
    if c == "SI":
        return "SI06" if iso == "SI-061" else REGION["SI"].get(reg)
    if c in REGION:
        return REGION[c].get(reg)
    return ISO.get(iso)


def eudx(a1, a0, out):
    if "--sac" in sys.argv:
        return
    groups = {}
    for f in a1:
        p = f["properties"]
        if p["iso_a2"] not in ("AT BE BG HR CY CZ DK EE FI AX FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE").split():
            continue
        code = eudx_code(p)
        if not code:
            continue
        g = f["geometry"]
        sh = SHIFT.get(p["iso_3166_2"]) or SHIFT.get(code)
        if sh:
            g = shift_geom(g, *sh)
        groups.setdefault(code, []).append(shape(g).buffer(0))
    groups["IT17"] = [Point(12.6, 35.5).buffer(0.12, 12)]   # Pelagie + Pantelleria: cerchio
    miss = sorted(set(EUDX_NAMES) - set(groups))
    print("eudx: regioni", len(groups), "mancanti", miss)
    feats = [(c, EUDX_NAMES[c], mapping(unary_union(gs).buffer(0))) for c, gs in groups.items()]
    neigh = ["GBR", "NOR", "CHE", "SRB", "BIH", "MNE", "ALB", "MKD", "KOS", "UKR", "BLR", "RUS", "MDA", "TUR", "ISL", "MAR",
             "DZA", "TUN", "LBY", "AND", "LIE", "CYN", "SYR", "LBN", "ISR", "FRO", "IMN", "JEY", "GGY", "GEO"]
    build_custom(None, a0, "eudx", None, EUDX_NAMES, lcc(12, 40, 60, 50, False), neigh, 0.012, 0.0006, out, feats=feats,
                 extra={"labelScale": 0.62})


# ---------- SAC ----------
SAC_SE = by({"SM0": "SE-AB", "SM1": "SE-I", "SM2": "SE-BD|SE-AC", "SM3": "SE-Z|SE-Y|SE-X", "SM4": "SE-W|SE-S|SE-T",
             "SM5": "SE-C|SE-D|SE-E|SE-U", "SM6": "SE-O|SE-N", "SM7": "SE-M|SE-K|SE-H|SE-G|SE-F"})
SAC_FI = by({"OH1": "FI-17|FI-19", "OH2": "FI-18", "OH3": "FI-11|FI-06|FI-16", "OH4": "FI-04", "OH5": "FI-09|FI-02",
             "OH6": "FI-12|FI-03|FI-07|FI-08", "OH7": "FI-15|FI-13", "OH8": "FI-14|FI-05", "OH9": "FI-10"})
SAC_NAMES = {"SM0": "Stockholm", "SM1": "Gotland", "SM2": "Norrbotten, Västerbotten", "SM3": "Jämtland, Västernorrland, Gävleborg",
             "SM4": "Dalarna, Värmland, Örebro", "SM5": "Uppsala, Södermanland, Östergötland, Västmanland",
             "SM6": "Västra Götaland, Halland", "SM7": "Skåne, Blekinge, Kalmar, Kronoberg, Jönköping",
             "OH0": "Åland", "OJ0": "Market Reef", "OH1": "Satakunta, Varsinais-Suomi", "OH2": "Uusimaa",
             "OH3": "Pirkanmaa, Kanta-Häme, Päijät-Häme", "OH4": "Etelä-Savo", "OH5": "Kymenlaakso, Etelä-Karjala",
             "OH6": "Pohjanmaa, Etelä- e Keski-Pohjanmaa, Keski-Suomi", "OH7": "Pohjois-Savo, Pohjois-Karjala",
             "OH8": "Pohjois-Pohjanmaa, Kainuu", "OH9": "Lappi", "LA": "Norway", "OZ": "Denmark", "TF": "Iceland",
             "OY": "Faroe Islands", "OX": "Greenland", "JW": "Svalbard", "JX": "Jan Mayen"}


def sac(a1, a0, out):
    groups = {}
    for f in a1:
        p = f["properties"]
        iso = p["iso_3166_2"]
        code = SAC_SE.get(iso) or SAC_FI.get(iso)
        if p["iso_a2"] == "AX":
            code = "OH0"
        if p["iso_a2"] == "NO":
            n = (p.get("name") or "").lower()
            if "bouvet" in n:
                continue
            code = "JW" if "svalbard" in n else "LA"
        if code:
            groups.setdefault(code, []).append(shape(f["geometry"]).buffer(0))
    for a3, code in (("DNK", "OZ"), ("ISL", "TF"), ("FRO", "OY")):
        g = a0.get(a3)
        if g:
            groups[code] = [shape(g["geometry"]).buffer(0)]
    from shapely.geometry import box
    if "JW" in groups:   # Natural Earth mette Jan Mayen con le Svalbard
        jw = unary_union(groups["JW"])
        groups["JW"] = [jw.intersection(box(0, 70, 40, 85))]
    groups["JX"] = [Point(-8.4, 71.0).buffer(0.35, 12)]       # Jan Mayen: cerchio
    groups["OJ0"] = [Point(19.13, 60.30).buffer(0.12, 12)]   # Market Reef: cerchio
    groups["OX"] = [Point(-37.6, 65.6).buffer(0.9, 16)]       # Groenlandia: cerchio sulla costa est (Tasiilaq)
    print("sac:", sorted(groups))
    feats = [(c, SAC_NAMES[c], mapping(unary_union(gs).buffer(0))) for c, gs in groups.items()]
    build_custom(None, a0, "sac", None, SAC_NAMES, lcc(0, 60, 75, 68, False), ["RUS", "EST", "LVA", "GBR", "DEU", "POL", "LTU", "CAN"],
                 0.02, 0.002, out, feats=feats, extra={"labelScale": 0.8})


def main(ne1, ne0, out):
    a1 = json.load(open(ne1, encoding="utf-8"))["features"]
    a0 = {f["properties"]["ADM0_A3"]: f for f in json.load(open(ne0, encoding="utf-8"))["features"]}
    eudx(a1, a0, out)
    sac(a1, a0, out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
