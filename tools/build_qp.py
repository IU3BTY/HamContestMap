"""QSO Party USA: mappe delle contee (Natural Earth 10m admin_2, pubblico dominio) e profili.

Uso:  python build_qp.py <parties_dir> <ne_counties.geojson> <ne1.geojson> <ne0.geojson> <web_dir>
<parties_dir> = elenchi contee/regole per party (JSON per party, ricavati dai regolamenti degli sponsor).
Scrive web/maps/qp_<id>.json, tools/qp_parties.json e aggiorna i profili qp_* in web/profiles.json.
"""
import json, glob, math, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_maps import dp, path_d, label_point, clip, area, rings, relabel, SPACE  # noqa: E402

# party -> nome N1MM+ (QSOP_xx) ; i party senza contorni di contea (HI, BC, ON, QC) sono esclusi
N1MM = {"alqp": "AL", "arqp": "AR", "azqp": "AZ", "coqp": "CO", "cqp": "CA", "deqp": "DE", "fqp": "FL", "gaqp": "GA",
        "iaqp": "IA", "idqp": "ID", "ilqp": "IL", "in7qpne": "IN7QPE", "inqp": "IN", "ksqp": "KS", "kyqp": "KY",
        "laqp": "LA", "mdc": "MD", "meqp": "ME", "miqp": "MI", "mnqp": "MN", "moqp": "MO", "msqp": "MS", "ncqp": "NC",
        "ndqp": "ND", "neqp": "NE", "newenglandqp": "NEWE", "nhqp": "NH", "njqp": "NJ", "nmqp": "NM", "nyqp": "NY",
        "ohqp": "OH", "okqp": "OK", "paqp": "PA", "scqp": "SC", "sdqp": "SD", "sevenqp": "7QP", "tnqp": "TN",
        "tqp": "TX", "vaqp": "VA", "vtqp": "VT", "warun": "WA", "wiqp": "WI"}
FIX = {"Francis": "St. Francis", "St. John Baptist": "St. John the Baptist", "St. Genevieve": "Sainte Genevieve",
       "Chowen": "Chowan", "Cumming": "Cuming", "Lewis & Clark": "Lewis and Clark", "King Queen": "King and Queen",
       "Washington DC": "District of Columbia"}
SCOPE = {"once": "contest", "perBand": "band", "perMode": "mode", "perBandMode": "bandmode"}
MODES = {"cw": "CW", "phone": "SSB", "digital": "RTTY"}
HF = {"160m": 160, "80m": 80, "40m": 40, "20m": 20, "15m": 15, "10m": 10}
STATE_NAMES = {}


def key(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(county|parish|borough)\b", "", s)
    s = s.replace("saint ", "st ").replace("st. ", "st ").replace("ste. ", "ste ")
    return re.sub(r"[^a-z]", "", s)


def main(pdir, nec, ne1, ne0, web):
    cf = json.load(open(nec, encoding="utf-8"))["features"]
    a1 = [f for f in json.load(open(ne1, encoding="utf-8"))["features"] if f["properties"]["adm0_a3"] == "USA"]
    for f in a1:
        STATE_NAMES[f["properties"]["iso_3166_2"][3:]] = f["properties"]["name"]
    a0 = {f["properties"]["ADM0_A3"]: f for f in json.load(open(ne0, encoding="utf-8"))["features"]}
    bystate = {}
    for f in cf:
        bystate.setdefault(f["properties"]["REGION"], []).append(f)
    parties, profs = [], []
    for pid, n1 in sorted(N1MM.items()):
        d = json.load(open(f"{pdir}/{pid}.json", encoding="utf-8"))
        states = d.get("homeStates") or [d["homeState"]]
        feats, extras = [], {}
        for c in d["counties"]:
            st = c.get("state", d["homeState"])
            name = re.sub(r"^[A-Z ]{4,}\s{2,}", "", c["name"]).strip()   # residui di intestazioni nel PDF
            name = FIX.get(name, name)
            city = "(city)" in name.lower() or name.lower().endswith(" city")
            base = re.sub(r"\s*\((city)\)\s*", "", name, flags=re.I)
            reg = "DC" if name == "District of Columbia" else st
            cand = [f for f in bystate.get(reg, []) if key(f["properties"]["NAME"]) == key(base)
                    or key(f["properties"]["NAME_ALT"] or "") == key(base)]
            if not cand and base.lower().endswith(" city"):
                b2 = base[:-5]
                cand = [f for f in bystate.get(reg, []) if key(f["properties"]["NAME"]) == key(b2)]
            if len(cand) > 1:
                pref = [f for f in cand if (f["properties"]["TYPE"] == "City") == city]
                cand = pref or cand
            if cand:
                feats.append((c["abbr"], name, cand[0]["geometry"]))
            else:
                extras[c["abbr"]] = name + (f" ({st})" if len(states) > 1 else "")
        m = build(pid, feats, a1, a0, states, web)
        sc = d["multipliers"]["outState"].get("countScope", "once")
        bands = [HF[b] for b in d.get("validBands", []) if b in HF]
        modes = [MODES[x] for x in (d.get("allowedModes") or ["cw", "phone"])]
        name = d["name"]
        title = name.replace(" QSO Party", " QP")
        prof = {"id": "qp_" + n1.lower(), "title": title, "full": name, "fullEn": name, "n1mm": ["QSOP_" + n1, d["cabrilloContest"]],
                "map": m, "unit": "contee", "unitOne": "contea", "unitEn": "counties", "unitOneEn": "county",
                "prefixes": [], "exclude": [], "bands": bands or [80, 40, 20, 15, 10], "modes": modes,
                "count": {"dx": SCOPE.get(sc, "contest"), "local": "none"},
                "localNote": "Stazione nello stato del party: i moltiplicatori sono stati/province/DXCC; la mappa resta come promemoria.",
                "localNoteEn": "Station inside the party state: multipliers are states/provinces/DXCC; the map stays as a reminder.",
                "callHistory": {"url": "https://n1mmwp.hamdocs.com/mmfiles/categories/callhistory/", "name": f"QSOP_{n1}.txt"},
                "chMatch": ["^qsop_" + n1.lower()], "rare": "", "rareSource": "", "qsoParty": True}
        if pid == "laqp":
            prof.update(unit="parrocchie", unitOne="parrocchia", unitEn="parishes", unitOneEn="parish")
        if pid == "vaqp":
            prof.update(unit="contee/città", unitOne="contea/città", unitEn="counties/cities", unitOneEn="county/city")
        if extras:
            prof["extras"] = extras
        profs.append(prof)
        parties.append({"id": pid, "n1mm": "QSOP_" + n1, "name": name, "states": states,
                        "counties": [[c["abbr"], c["name"], c.get("state", d["homeState"])] for c in d["counties"]],
                        "countScope": sc, "bands": bands, "modes": modes})
        print(f"{pid:13} QSOP_{n1:7} {len(feats):3} contorni  extra {len(extras)}  {SCOPE.get(sc)}")
    json.dump(parties, open(os.path.join(os.path.dirname(__file__), "qp_parties.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=0)
    pf = os.path.join(web, "profiles.json")
    pj = json.load(open(pf, encoding="utf-8"))
    pj["profiles"] = [p for p in pj["profiles"] if not p.get("qsoParty")] + profs
    json.dump(pj, open(pf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def build(pid, feats, a1, a0, states, web):
    map_id = "qp_" + pid
    lats = [p[1] for _, _, g in feats for r in rings(g) for p in r]
    lons = [p[0] for _, _, g in feats for r in rings(g) for p in r]
    k = math.cos(math.radians((min(lats) + max(lats)) / 2))
    ext = max((max(lons) - min(lons)) * k, max(lats) - min(lats))
    tol, min_area = ext / 1600, (ext / 500) ** 2

    def P(r):
        return [(x * k, -y) for x, y in r]
    by_code, names, biggest = {}, {}, {}
    for code, name, g in feats:
        names[code] = name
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
    xs = [p[0] for rs in by_code.values() for r in rs for p in r]
    ys = [p[1] for rs in by_code.values() for r in rs for p in r]
    bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)
    sc = SPACE / max(bx1 - bx0, by1 - by0)

    def px(pt):
        return (round((pt[0] - bx0) * sc) + 40, round((pt[1] - by0) * sc) + 40)
    shapes = {}
    for code, rs in sorted(by_code.items(), key=lambda kv: -biggest[kv[0]][0]):  # i piu piccoli (enclavi) sopra
        lx, ly = px(label_point(biggest[code][1]))
        shapes[code] = {"d": path_d([[px(p) for p in r] for r in rs]), "label": [round(lx / 4, 1), round(ly / 4, 1)]}
    relabel(shapes, {c: [[px(p) for p in r] for r in rs] for c, rs in by_code.items()})
    W, H = (bx1 - bx0) * sc + 80, (by1 - by0) * sc + 80
    m = 0.08 * max(bx1 - bx0, by1 - by0)
    foreign = {}
    others = [(f["properties"]["iso_3166_2"][3:], f["geometry"]) for f in a1]
    others += [(c, a0[c]["geometry"]) for c in ("CAN", "MEX") if c in a0]
    for code, g in others:
        if code in states and code != "CT":
            continue
        rs = []
        for r in rings(g):
            pr = clip(P(r), bx0 - m, by0 - m, bx1 + m, by1 + m)
            if len(pr) < 4 or abs(area(pr)) < min_area:
                continue
            s = dp(pr, tol * 1.5)
            if len(s) >= 4:
                rs.append([px(p) for p in s])
        if rs:
            foreign[code] = {"d": path_d(rs)}
    out = {"shapes": shapes, "names": {c: names.get(c, c) for c in shapes}, "foreign": foreign,
           "viewBox": [-10, -10, round(W / 4 + 20), round(H / 4 + 20)], "source": "Natural Earth 10m (public domain)"}
    json.dump(out, open(f"{web}/maps/{map_id}.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    return map_id


if __name__ == "__main__":
    main(*sys.argv[1:6])
