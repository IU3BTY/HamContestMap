"""v1.2: QSO Party aggiunti dopo build_qp.py (stesso metodo, contee Natural Earth 10m admin_2).
West Virginia QSO Party: 55 contee, abbreviazioni ufficiali da qsl.net/wvqp ("counties list with abbreviations").
Uso:  python build_qp_extra.py <ne_counties.geojson> <ne1.geojson> <ne0.geojson> <web_dir>
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_qp as Q  # noqa: E402

WV = ("Barbour BAR,Berkeley BER,Boone BOO,Braxton BRA,Brooke BRO,Cabell CAB,Calhoun CAL,Clay CLA,Doddridge DOD,"
      "Fayette FAY,Gilmer GIL,Grant GRA,Greenbrier GRE,Hampshire HAM,Hancock HAN,Hardy HDY,Harrison HAR,Jackson JAC,"
      "Jefferson JEF,Kanawha KAN,Lewis LEW,Lincoln LIN,Logan LOG,Marion MRN,Marshall MAR,Mason MAS,McDowell MCD,"
      "Mercer MER,Mineral MIN,Mingo MGO,Monongalia MON,Monroe MRO,Morgan MOR,Nicholas NIC,Ohio OHI,Pendleton PEN,"
      "Pleasants PLE,Pocahontas POC,Preston PRE,Putnam PUT,Raleigh RAL,Randolph RAN,Ritchie RIT,Roane ROA,"
      "Summers SUM,Taylor TAY,Tucker TUC,Tyler TYL,Upshur UPS,Wayne WAY,Webster WEB,Wetzel WET,Wirt WIR,Wood WOO,"
      "Wyoming WYO")
PARTIES = [{"pid": "wvqp", "n1": "WV", "state": "WV", "name": "West Virginia QSO Party", "cab": "WV-QSO-PARTY",
            "counties": [c.rsplit(" ", 1) for c in WV.split(",")], "bands": [80, 40, 20, 15, 10],
            "modes": ["CW", "SSB", "RTTY"], "count": "contest", "rules": "https://www.qsl.net/wvqp/"}]


def main(nec, ne1, ne0, web):
    cf = json.load(open(nec, encoding="utf-8"))["features"]
    a1 = [f for f in json.load(open(ne1, encoding="utf-8"))["features"] if f["properties"]["adm0_a3"] == "USA"]
    a0 = {f["properties"]["ADM0_A3"]: f for f in json.load(open(ne0, encoding="utf-8"))["features"]}
    pf = os.path.join(web, "profiles.json")
    raw = open(pf, encoding="utf-8").read()
    pj = json.loads(raw)
    for d in PARTIES:
        feats = []
        for name, abbr in d["counties"]:
            cand = [f for f in cf if f["properties"]["REGION"] == d["state"] and Q.key(f["properties"]["NAME"]) == Q.key(name)]
            assert len(cand) == 1, (name, len(cand))
            feats.append((abbr, name, cand[0]["geometry"]))
        m = Q.build(d["pid"], feats, a1, a0, [d["state"]], web)
        n1 = d["n1"]
        prof = {"id": "qp_" + n1.lower(), "title": d["name"].replace(" QSO Party", " QP"), "full": d["name"], "fullEn": d["name"],
                "n1mm": ["QSOP_" + n1, d["cab"]], "map": m, "unit": "contee", "unitOne": "contea", "unitEn": "counties",
                "unitOneEn": "county", "prefixes": [], "exclude": [], "bands": d["bands"], "modes": d["modes"],
                "count": {"dx": d["count"], "local": "none"},
                "localNote": "Stazione nello stato del party: i moltiplicatori sono stati/province/DXCC; la mappa resta come promemoria.",
                "localNoteEn": "Station inside the party state: multipliers are states/provinces/DXCC; the map stays as a reminder.",
                "callHistory": {"url": "https://n1mmwp.hamdocs.com/mmfiles/categories/callhistory/", "name": f"QSOP_{n1}.txt"},
                "chMatch": ["^qsop_" + n1.lower()], "rules": d["rules"], "rare": "", "rareSource": "", "qsoParty": True}
        pj["profiles"] = [p for p in pj["profiles"] if p["id"] != prof["id"]]
        i = max(k for k, p in enumerate(pj["profiles"]) if p.get("qsoParty") and p["id"] < prof["id"]) + 1
        pj["profiles"].insert(i, prof)
        print(d["pid"], len(feats), "contee ->", m)
    open(pf, "w", encoding="utf-8").write(json.dumps(pj, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))


if __name__ == "__main__":
    main(*sys.argv[1:5])
