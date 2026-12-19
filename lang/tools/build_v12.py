"""
Ham Contest Map v1.2 - nuove mappe del Nord America.

  nax.json  USA (48 stati + DC) + 13 province/territori VE + 32 stati XE con le sigle ARRL (ARRL 10 m)
  sec.json  sezioni ARRL/RAC 2023 (Sweepstakes, ARRL 160 m, Field Day): stati divisi per contea secondo
            https://www.arrl.org/section-boundaries ; Ontario (GH, ONE, ONN, ONS) colorato sulla provincia;
            TER = YT + NT + NU; MDC = MD + DC.  AK, PAC (KH6), PR, VI senza contorno (elenco extra).
Fonti: Natural Earth 10m admin_1 / admin_2 counties / admin_0 (pubblico dominio).
Uso:  python build_v12.py ne_admin1.geojson ne_admin0.geojson ne_admin2_counties.geojson ../web/maps
"""
import json, sys, re, unicodedata
from build_maps import build_custom, lcc, VE, XE

XE_ARRL = {"AGS": "AGS", "BC": "BAC", "BCS": "BCS", "CAM": "CAM", "CHH": "CHH", "CHS": "CHI", "COA": "COA", "COL": "COL",
           "DF": "CMX", "DGO": "DGO", "EMX": "EMX", "GRO": "GRO", "GTO": "GTO", "HGO": "HGO", "JAL": "JAL", "MIC": "MIC",
           "MOR": "MOR", "NAY": "NAY", "NL": "NLE", "OAX": "OAX", "PUE": "PUE", "QRO": "QRO", "QTR": "QUI", "SIN": "SIN",
           "SLP": "SLP", "SON": "SON", "TAB": "TAB", "TMS": "TAM", "TLX": "TLX", "VER": "VER", "YUC": "YUC", "ZAC": "ZAC"}
XE_NAMES = {"AGS": "Aguascalientes", "BAC": "Baja California", "BCS": "Baja California Sur", "CAM": "Campeche", "CHI": "Chiapas",
            "CHH": "Chihuahua", "CMX": "Ciudad de México", "COA": "Coahuila", "COL": "Colima", "DGO": "Durango",
            "EMX": "Estado de México", "GTO": "Guanajuato", "GRO": "Guerrero", "HGO": "Hidalgo", "JAL": "Jalisco",
            "MIC": "Michoacán", "MOR": "Morelos", "NAY": "Nayarit", "NLE": "Nuevo León", "OAX": "Oaxaca", "PUE": "Puebla",
            "QRO": "Querétaro", "QUI": "Quintana Roo", "SLP": "San Luis Potosí", "SIN": "Sinaloa", "SON": "Sonora",
            "TAB": "Tabasco", "TAM": "Tamaulipas", "TLX": "Tlaxcala", "VER": "Veracruz", "YUC": "Yucatán", "ZAC": "Zacatecas"}

# sezioni che dividono uno stato: contee (ARRL Section Boundaries)
SPLIT = {
 "MA": {"EMA": "Barnstable Bristol Dukes Essex Middlesex Nantucket Norfolk Plymouth Suffolk",
        "WMA": "Berkshire Franklin Hampden Hampshire Worcester"},
 "NY": {"ENY": "Albany Columbia Dutchess Greene Orange Putnam Rensselaer Rockland Saratoga Schenectady Sullivan Ulster Warren Washington Westchester",
        "NLI": "Bronx Kings Nassau New_York Queens Richmond Suffolk",
        "NNY": "Clinton Essex Franklin Fulton Hamilton Jefferson Lewis Montgomery St._Lawrence Schoharie",
        "WNY": "Allegany Broome Cattaraugus Cayuga Chautauqua Chemung Chenango Cortland Delaware Erie Genesee Herkimer Livingston Madison Monroe Niagara Oneida Onondaga Ontario Orleans Oswego Otsego Schuyler Seneca Steuben Tioga Tompkins Wayne Wyoming Yates"},
 "NJ": {"NNJ": "Bergen Essex Hudson Hunterdon Middlesex Monmouth Morris Passaic Somerset Sussex Union Warren",
        "SNJ": "Atlantic Burlington Camden Cape_May Cumberland Gloucester Mercer Ocean Salem"},
 "PA": {"EPA": "Adams Berks Bradford Bucks Carbon Chester Columbia Cumberland Dauphin Delaware Juniata Lackawanna Lancaster Lebanon Lehigh Luzerne Lycoming Monroe Montgomery Montour Northampton Northumberland Perry Philadelphia Pike Schuylkill Snyder Sullivan Susquehanna Tioga Union Wayne Wyoming York",
        "WPA": "Allegheny Armstrong Beaver Bedford Blair Butler Cambria Cameron Centre Clarion Clearfield Clinton Crawford Elk Erie Fayette Forest Franklin Fulton Greene Huntingdon Indiana Jefferson Lawrence McKean Mercer Mifflin Potter Somerset Venango Warren Washington Westmoreland"},
 "FL": {"NFL": "Alachua Baker Bay Bradford Calhoun Citrus Clay Columbia Dixie Duval Escambia Flagler Franklin Gadsden Gilchrist Gulf Hamilton Hernando Holmes Jackson Jefferson Lafayette Lake Leon Levy Liberty Madison Marion Nassau Okaloosa Orange Putnam Santa_Rosa Seminole St._Johns Sumter Suwannee Taylor Union Volusia Wakulla Walton Washington",
        "SFL": "Brevard Broward Collier Glades Hendry Indian_River Lee Martin Miami-Dade Monroe Okeechobee Osceola Palm_Beach St._Lucie",
        "WCF": "Charlotte DeSoto Hardee Highlands Hillsborough Manatee Pasco Pinellas Polk Sarasota"},
 "TX": {"NTX": "Anderson Archer Baylor Bell Bosque Bowie Brown Camp Cass Cherokee Clay Collin Comanche Cooke Coryell Dallas Delta Denton Eastland Ellis Erath Falls Fannin Franklin Freestone Grayson Gregg Hamilton Harrison Henderson Hill Hood Hopkins Hunt Jack Johnson Kaufman Lamar Lampasas Limestone McLennan Marion Mills Montague Morris Nacogdoches Navarro Palo_Pinto Panola Parker Rains Red_River Rockwall Rusk Shelby Smith Somervell Stephens Tarrant Throckmorton Titus Upshur Van_Zandt Wichita Wilbarger Wise Wood Young",
        "STX": "Angelina Aransas Atascosa Austin Bandera Bastrop Bee Bexar Blanco Brazoria Brazos Brooks Burleson Burnet Caldwell Calhoun Cameron Chambers Colorado Comal Concho DeWitt Dimmit Duval Edwards Fayette Fort_Bend Frio Galveston Gillespie Goliad Gonzales Grimes Guadalupe Hardin Harris Hays Hidalgo Houston Jackson Jasper Jefferson Jim_Hogg Jim_Wells Karnes Kendall Kenedy Kerr Kimble Kinney Kleberg La_Salle Lavaca Lee Leon Liberty Live_Oak Llano Madison Mason Matagorda Maverick McCulloch McMullen Medina Menard Milam Montgomery Newton Nueces Orange Polk Real Refugio Robertson Sabine San_Augustine San_Jacinto San_Patricio San_Saba Starr Travis Trinity Tyler Uvalde Val_Verde Victoria Walker Waller Washington Webb Wharton Willacy Williamson Wilson Zapata Zavala",
        "WTX": "Andrews Armstrong Bailey Borden Brewster Briscoe Callahan Carson Castro Childress Cochran Coke Coleman Collingsworth Cottle Crane Crockett Crosby Culberson Dallam Dawson Deaf_Smith Dickens Donley Ector El_Paso Fisher Floyd Foard Gaines Garza Glasscock Gray Hale Hall Hansford Hardeman Hartley Haskell Hemphill Hockley Howard Hudspeth Hutchinson Irion Jeff_Davis Jones Kent King Knox Lamb Lipscomb Loving Lubbock Lynn Martin Midland Mitchell Moore Motley Nolan Ochiltree Oldham Parmer Pecos Potter Presidio Randall Reagan Reeves Roberts Runnels Schleicher Scurry Shackelford Sherman Sterling Stonewall Sutton Swisher Taylor Terrell Terry Tom_Green Upton Ward Wheeler Winkler Yoakum"},
 "CA": {"EB": "Alameda Contra_Costa Napa Solano", "LAX": "Los_Angeles", "ORG": "Inyo Orange Riverside San_Bernardino",
        "SB": "San_Luis_Obispo Santa_Barbara Ventura", "SCV": "Monterey San_Benito San_Mateo Santa_Clara Santa_Cruz",
        "SDG": "Imperial San_Diego", "SF": "Del_Norte Humboldt Lake Marin Mendocino San_Francisco Sonoma",
        "SJV": "Calaveras Fresno Kern Kings Madera Mariposa Merced Mono San_Joaquin Stanislaus Tulare Tuolumne",
        "SV": "Alpine Amador Butte Colusa El_Dorado Glenn Lassen Modoc Nevada Placer Plumas Sacramento Shasta Sierra Siskiyou Sutter Tehama Trinity Yolo Yuba"},
 "WA": {"EWA": "Adams Asotin Benton Chelan Columbia Douglas Ferry Franklin Garfield Grant Kittitas Klickitat Lincoln Okanogan Pend_Oreille Spokane Stevens Walla_Walla Whitman Yakima",
        "WWA": "Clallam Clark Cowlitz Grays_Harbor Island Jefferson King Kitsap Lewis Mason Pacific Pierce San_Juan Skagit Skamania Snohomish Thurston Wahkiakum Whatcom"},
}
SEC_NAMES = {"EMA": "Eastern Massachusetts", "WMA": "Western Massachusetts", "ENY": "Eastern New York", "NLI": "NYC-Long Island",
             "NNY": "Northern New York", "WNY": "Western New York", "NNJ": "Northern New Jersey", "SNJ": "Southern New Jersey",
             "EPA": "Eastern Pennsylvania", "WPA": "Western Pennsylvania", "NFL": "Northern Florida", "SFL": "Southern Florida",
             "WCF": "West Central Florida", "NTX": "North Texas", "STX": "South Texas", "WTX": "West Texas", "EB": "East Bay",
             "LAX": "Los Angeles", "ORG": "Orange", "SB": "Santa Barbara", "SCV": "Santa Clara Valley", "SDG": "San Diego",
             "SF": "San Francisco", "SJV": "San Joaquin Valley", "SV": "Sacramento Valley", "EWA": "Eastern Washington",
             "WWA": "Western Washington", "MDC": "Maryland-DC", "TER": "Territories (YT, NT, NU)", "ON": "Ontario (GH, ONE, ONN, ONS)"}


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = s.replace("saint ", "st ").replace("st. ", "st ").replace(".", "").replace("-", " ")
    return re.sub(r"\s+", " ", s).strip()


def main(ne1, ne0, ne2, out):
    from shapely.geometry import shape, mapping
    from shapely.ops import unary_union
    a1 = json.load(open(ne1, encoding="utf-8"))["features"]
    a0 = {f["properties"]["ADM0_A3"]: f for f in json.load(open(ne0, encoding="utf-8"))["features"]}
    us = {f["properties"]["iso_3166_2"]: f["properties"]["iso_3166_2"][3:] for f in a1
          if f["properties"]["adm0_a3"] == "USA" and f["properties"]["iso_3166_2"] not in ("US-AK", "US-HI")}
    xe = {k: XE_ARRL[v] for k, v in XE.items()}
    proj = lcc(-100, 20, 55, 40, False)
    build_custom(a1, a0, "nax", {**us, **VE, **xe}, XE_NAMES, proj, ["GRL", "CUB", "BHS", "GTM", "BLZ", "HND", "SLV"],
                 0.04, 0.06, out)
    # ---- sezioni ARRL/RAC
    cnty = [f for f in json.load(open(ne2, encoding="utf-8"))["features"] if f["properties"]["ADM0_A3"] == "USA"]
    groups, miss = {}, []
    for st, secs in SPLIT.items():
        look = {}
        for sec, names in secs.items():
            for n in names.split():
                look[norm(n.replace("_", " "))] = sec
        for f in cnty:
            if f["properties"]["REGION"] != st:
                continue
            n = norm(f["properties"]["NAME"])
            sec = look.get(n) or look.get(n.replace(" county", ""))
            if not sec:
                miss.append((st, f["properties"]["NAME"]))
                continue
            groups.setdefault(sec, []).append(f["geometry"])
    if miss:
        print("CONTEE NON ASSEGNATE:", miss)
    feats = []
    for sec, gs in groups.items():
        u = unary_union([shape(g).buffer(0) for g in gs]).buffer(0)
        feats.append({"properties": {"iso_3166_2": "X-" + sec, "name": SEC_NAMES.get(sec, sec)}, "geometry": mapping(u)})
    md = [f["geometry"] for f in a1 if f["properties"]["iso_3166_2"] in ("US-MD", "US-DC")]
    feats.append({"properties": {"iso_3166_2": "X-MDC", "name": "Maryland-DC"},
                  "geometry": mapping(unary_union([shape(g).buffer(0) for g in md]).buffer(0))})
    ter = [f["geometry"] for f in a1 if f["properties"]["iso_3166_2"] in ("CA-YT", "CA-NT", "CA-NU")]
    feats.append({"properties": {"iso_3166_2": "X-TER", "name": "Territories"},
                  "geometry": mapping(unary_union([shape(g).buffer(0) for g in ter]).buffer(0))})
    mp = {"X-" + f["properties"]["iso_3166_2"][2:]: f["properties"]["iso_3166_2"][2:] for f in feats}
    whole = {k: v for k, v in us.items() if v not in SPLIT and v not in ("MD", "DC")}
    ve = {k: v for k, v in VE.items() if v not in ("YT", "NT", "NU")}
    for f in a1:
        iso = f["properties"]["iso_3166_2"]
        if iso in whole or iso in ve:
            feats.append(f)
    mp.update(whole)
    mp.update(ve)
    build_custom(feats, a0, "sec", mp, SEC_NAMES, lcc(-96, 38, 60, 50, False), ["MEX", "GRL", "CUB", "BHS"], 0.04, 0.08, out)


if __name__ == "__main__":
    main(*sys.argv[1:5])
