package main

// v1.2.3: "Riprendi Log" da DXLog.net. Il log di DXLog.net e' un file .dxn (database SQLite dalla 2.1.1):
// tabella qsodata (i QSO), qsodatacalc (moltiplicatori, DXCC e zone calcolati da DXLog) e headerinfo (nome del contest).
// Un file .dxn contiene un solo contest.

import (
	"fmt"
	"log"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"
	"time"
)

var reDXRecent = regexp.MustCompile(`<add\s+key="(RecentFile\d+)"\s+value="([^"]*)"\s*/>`)

// ultimi log aperti in DXLog.net (solo le chiavi RecentFileN del suo file di configurazione)
func dxnRecent() []string {
	_, b := dxlogFind()
	if b == nil {
		return nil
	}
	b = sanitizeXML(b)
	type rf struct {
		k, v string
	}
	var l []rf
	for _, m := range reDXRecent.FindAllSubmatch(b, -1) {
		if v := strings.TrimSpace(string(m[2])); strings.HasSuffix(strings.ToLower(v), ".dxn") {
			l = append(l, rf{string(m[1]), v})
		}
	}
	sort.SliceStable(l, func(i, j int) bool {
		if len(l[i].k) != len(l[j].k) {
			return len(l[i].k) < len(l[j].k)
		}
		return l[i].k < l[j].k
	})
	var out []string
	for _, x := range l {
		out = append(out, expandWin(x.v))
	}
	return out
}

func dxnDirs() []string {
	var out []string
	for _, d := range documentsDirs() {
		out = append(out, d, filepath.Join(d, "DXLog.net"), filepath.Join(d, "DXLog"))
	}
	for _, f := range dxnRecent() {
		if filepath.IsAbs(f) {
			out = append(out, filepath.Dir(f))
		}
	}
	return out
}

func listDXN() []dbFile {
	out := []dbFile{}
	seen := map[string]int{}
	add := func(f, src string, inUse bool) {
		abs, _ := filepath.Abs(f)
		k := strings.ToLower(abs)
		if _, ok := seen[k]; ok {
			return
		}
		fi, err := os.Stat(abs)
		if err != nil || fi.IsDir() {
			return
		}
		mt := fi.ModTime()
		for _, ext := range []string{"-wal", "-journal"} {
			if x, err := os.Stat(abs + ext); err == nil && x.ModTime().After(mt) {
				mt = x.ModTime()
			}
		}
		seen[k] = len(out)
		out = append(out, dbFile{Path: abs, Name: filepath.Base(abs), Mod: mt.Format("2006-01-02 15:04"), InUse: inUse, Source: src, mt: mt})
	}
	for i, f := range dxnRecent() {
		add(f, "recenti", i == 0) // RecentFile1 = l'ultimo aperto in DXLog.net
	}
	var rest []dbFile
	n := len(out)
	for _, d := range dxnDirs() {
		m, _ := filepath.Glob(filepath.Join(d, "*.dxn"))
		for _, f := range m {
			add(f, "cartella", false)
		}
	}
	rest = out[n:]
	sort.SliceStable(rest, func(i, j int) bool { return rest[i].mt.After(rest[j].mt) })
	return out
}

func isDXN(tabs map[string]sqlTable) bool {
	_, ok := tabs["qsodata"]
	return ok
}

func dxnHeader(db *sqliteDB, tabs map[string]sqlTable) map[string]string {
	h := map[string]string{}
	if t, ok := tabs["headerinfo"]; ok { // si tengono solo i campi del contest (non indirizzo, email...)
		db.rows(t, func(m map[string]any) {
			switch k := asString(m["hdrname"]); k {
			case "ContestName", "ContestMode", "Callsign", "ContestCategory", "ContestClass", "ContestPower", "ContestOverlay", "ContestBand", "Exchange":
				h[k] = asString(m["hdrvalue"])
			}
		})
	}
	return h
}

func dxnContests(db *sqliteDB, tabs map[string]sqlTable) ([]contestInfo, error) {
	h := dxnHeader(db, tabs)
	n, first := 0, ""
	err := db.rows(tabs["qsodata"], func(m map[string]any) {
		n++
		if t := asString(m["qsotime"]); first == "" || t < first {
			first = t
		}
	})
	if err != nil {
		return nil, err
	}
	if n == 0 {
		return nil, nil
	}
	name := h["ContestName"]
	if name == "" {
		name = "DXLog.net"
	}
	return []contestInfo{{Nr: "1", Name: name, Start: first, Count: n}}, nil
}

// GUID .NET (primi tre gruppi little-endian) come lo manda DXLog.net via UDP
func dotnetGUID(b []byte) string {
	if len(b) != 16 {
		return ""
	}
	o := []byte{b[3], b[2], b[1], b[0], b[5], b[4], b[7], b[6]}
	o = append(o, b[8:]...)
	return fmt.Sprintf("%x", o)
}

// scambio ricevuto senza il rapporto (DXLog salva "599 08", "59 TV")
func dxnExch(rcvd string) string {
	t := strings.Fields(strings.ToUpper(rcvd))
	if len(t) > 1 && reRST.MatchString(t[0]) {
		t = t[1:]
	}
	return strings.Join(t, " ")
}

func dxnMerge(db *sqliteDB, tabs map[string]sqlTable, p *Profile) (added, already, skipped int, err error) {
	calc := map[int64]map[string]any{}
	if t, ok := tabs["qsodatacalc"]; ok {
		db.rows(t, func(m map[string]any) {
			id, _ := m["idqso"].(int64)
			calc[id] = m
		})
	}
	st.mu.Lock()
	defer st.mu.Unlock()
	have := map[string]bool{}
	haveID := map[string]string{}
	for id, q := range st.qsos {
		have[dupKey(q)] = true
		if q.Prov == "" {
			haveID[q.Pid+"|"+q.Call+"|"+q.Time] = id
			haveID["dup|"+dupKey(q)] = id
		}
	}
	err = db.rows(tabs["qsodata"], func(m map[string]any) {
		call := strings.ToUpper(strings.TrimSpace(asString(m["callsign"])))
		if call == "" || asFloat(m["xqso"]) != 0 { // X-QSO: escluso dal punteggio
			skipped++
			return
		}
		rid, _ := m["_rowid"].(int64)
		c := calc[rid]
		if c == nil {
			c = map[string]any{}
		}
		exch := dxnExch(asString(m["rcvd"]))
		zone := asString(c["cqzone"])
		if p.Zones != nil && p.Zones.Kind == "itu" || p.World == "itu" {
			zone = asString(c["ituzone"])
		}
		ctry := p.ctryOf(call, asString(c["dxcc"]))
		local := p.inCountry(call) || p.prefixExtra(call) != ""
		if !local && ctry == "" {
			skipped++
			return
		}
		var cands []string
		if local {
			cands = []string{exch, asString(m["recinfo"]), asString(m["recinfo2"]), asString(m["recinfo3"]), asString(c["mult1"]), asString(c["mult2"]), asString(c["mult3"])}
		}
		if p.World != "" { // come per i QSO in diretta: prima la zona ricevuta, poi quella calcolata
			cands = []string{exch, zone}
			if strings.IndexFunc(exch, func(r rune) bool { return r >= 'A' && r <= 'Z' }) >= 0 {
				cands = []string{exch}
			}
			if p.World == "dxcc" {
				cands = []string{asString(c["dxcc"])}
			}
		}
		code := p.codeFor(call, cands...)
		if code == "" && p.World != "" && !(p.World == "itu" && exch != "" && strings.Trim(exch, "0123456789") != "") {
			code = p.worldCodeFromCall(call)
		}
		if code == "" && ctry == "" {
			skipped++
			return
		}
		band := bandFromKHz(asFloat(m["frequency"]))
		if band == 0 {
			band = normBand(asString(m["band"]) + "M")
		}
		ts := strings.TrimSuffix(asString(m["qsotime"]), "Z")
		if len(ts) > 19 {
			ts = ts[:19]
		}
		q := QSO{Pid: p.ID, Call: call, Band: band, Mode: normMode(asString(m["mode"])), Prov: code, Ctry: ctry, Zone: p.zoneOf(call, zone), Time: ts, Src: "DXLog-DB"}
		if g, ok := m["qsoguid"].([]byte); ok && len(g) == 16 {
			q.ID = "dxlog-" + dotnetGUID(g)
		} else if g := normID(asString(m["qsoguid"])); g != "" && len(g) < 64 {
			q.ID = "dxlog-" + g
		} else {
			q.ID = fmt.Sprintf("dxn-%s-%d", p.ID, rid)
		}
		lid, ok := haveID[q.Pid+"|"+q.Call+"|"+q.Time]
		if !ok {
			lid, ok = haveID["dup|"+dupKey(q)] // stesso nominativo, banda e modo (orario scritto in altro modo)
		}
		if ok && q.Prov != "" && st.qsos[lid].Prov == "" { // stesso QSO arrivato in diretta senza suddivisione
			old := st.qsos[lid]
			old.Prov = q.Prov
			st.qsos[lid] = old
			delete(haveID, q.Pid+"|"+q.Call+"|"+q.Time)
			added++
			return
		}
		if old, ok := st.qsos[q.ID]; ok || have[dupKey(q)] {
			if ok && old.Prov == "" && q.Prov != "" { // arrivato in diretta senza suddivisione: la si completa
				old.Prov = q.Prov
				st.qsos[q.ID] = old
				added++
				return
			}
			already++
			return
		}
		st.qsos[q.ID] = q
		have[dupKey(q)] = true
		added++
	})
	st.saveLocked()
	return
}

// ---------- v1.2.3: scambio dei QSO in diretta da DXLog.net ----------

var reXMLLeaf = regexp.MustCompile(`<([A-Za-z_][\w.-]*)>([^<>]{1,60})</([A-Za-z_][\w.-]*)>`)

// campi che non sono mai lo scambio ricevuto
var dxlogNoExch = map[string]bool{"app": true, "logger": true, "contestname": true, "contestnr": true, "timestamp": true,
	"mycall": true, "band": true, "rxfreq": true, "txfreq": true, "freq": true, "frequency": true, "operator": true, "mode": true,
	"call": true, "callsign": true, "countryprefix": true, "wpxprefix": true, "stationprefix": true, "continent": true, "snt": true,
	"sntnr": true, "sent": true, "nr": true, "points": true, "radionr": true, "stationname": true, "id": true, "guid": true,
	"qsoid": true, "ismultiplier1": true, "ismultiplier2": true, "ismultiplier3": true, "isrunqso": true, "isoriginal": true,
	"netbiosname": true, "name": true, "power": true, "oldcall": true, "oldtimestamp": true, "run1run2": true, "gridsquare": true,
	"zone": true, "dxcc": true, "cqzone": true, "ituzone": true, "comment": true, "contactreplace": true, "contactinfo": true}

// tutti gli altri campi del pacchetto, senza il rapporto davanti ("59  NG" -> "NG")
func dxlogExchCands(b []byte) []string {
	var out []string
	for _, m := range reXMLLeaf.FindAllSubmatch(sanitizeXML(b), -1) {
		k := strings.ToLower(string(m[1]))
		if k != strings.ToLower(string(m[3])) || dxlogNoExch[k] {
			continue
		}
		if v := strings.TrimSpace(string(m[2])); v != "" {
			out = append(out, dxnExch(v))
		}
	}
	return out
}

// codice dalla riga del log .dxn (scambio, campi extra, moltiplicatori calcolati da DXLog)
func dxnRowCode(p *Profile, call string, m, c map[string]any) string {
	return p.codeFor(call, dxnExch(asString(m["rcvd"])), asString(m["recinfo"]), asString(m["recinfo2"]), asString(m["recinfo3"]),
		asString(c["mult1"]), asString(c["mult2"]), asString(c["mult3"]))
}

// il log che DXLog.net sta scrivendo: quello dei recenti modificato per ultimo
func dxnCurrent() string {
	best, bt := "", int64(0)
	for _, f := range listDXN() {
		if f.Source == "recenti" && f.mt.UnixNano() > bt {
			best, bt = f.Path, f.mt.UnixNano()
		}
	}
	return best
}

// QSO arrivato da DXLog senza la suddivisione: la cerca nel log .dxn (per GUID, se no l'ultimo QSO con quel nominativo e banda)
func dxnLiveFix(p *Profile, id, call, guid string, band int, mode string) {
	call = strings.ToUpper(strings.TrimSpace(call))
	g := normID(guid)
	for _, wait := range []time.Duration{700 * time.Millisecond, 2 * time.Second, 5 * time.Second} {
		time.Sleep(wait)
		path := dxnCurrent()
		if path == "" {
			return
		}
		db, err := openSQLite(path)
		if err != nil {
			continue
		}
		tabs, err := db.tables()
		if err != nil || !isDXN(tabs) {
			return
		}
		var hit map[string]any
		var hitID int64 = -1
		db.rows(tabs["qsodata"], func(m map[string]any) {
			if strings.ToUpper(strings.TrimSpace(asString(m["callsign"]))) != call {
				return
			}
			rid, _ := m["_rowid"].(int64)
			if gb, ok := m["qsoguid"].([]byte); ok && g != "" && (dotnetGUID(gb) == g || fmt.Sprintf("%x", gb) == g) {
				hit, hitID = m, 1<<62
				return
			}
			if hitID == 1<<62 {
				return
			}
			b := bandFromKHz(asFloat(m["frequency"]))
			if b == 0 {
				b = normBand(asString(m["band"]) + "M")
			}
			if (band == 0 || b == band) && rid > hitID {
				hit, hitID = m, rid
			}
		})
		if hit == nil {
			continue
		}
		rid, _ := hit["_rowid"].(int64)
		calc := map[string]any{}
		if t, ok := tabs["qsodatacalc"]; ok {
			db.rows(t, func(m map[string]any) {
				if x, _ := m["idqso"].(int64); x == rid {
					calc = m
				}
			})
		}
		code := dxnRowCode(p, call, hit, calc)
		if code == "" {
			return // nel log non c'e' (ancora) uno scambio valido
		}
		st.mu.Lock()
		q, ok := st.qsos[id]
		if ok && q.Prov == "" {
			q.Prov = code
			st.qsos[id] = q
			st.saveLocked()
		}
		st.mu.Unlock()
		if ok && q.Prov == code {
			learnCallHistory(p, call, code)
			log.Printf("QSO %s: %s %s letta dal log DXLog.net (%s)", call, p.UnitOne, code, filepath.Base(path))
		}
		return
	}
}

// ---------- v1.2.3: categoria del log di DXLog.net (come la ContestInstance di N1MM+) ----------
// DXLog scrive la categoria come testo ("Single operator, assisted", "Multi operator, single transmitter"...),
// la potenza in ContestClass (High/Low/QRP) e il modo in ContestMode (CW, SSB, RTTY, MIXED = tutti i modi).

var reCatBand = regexp.MustCompile(`\b(160|80|40|20|15|10)\s*M\b`)

func dxnCategory(path string) (Category, bool) {
	db, err := openSQLite(path)
	if err != nil {
		return Category{}, false
	}
	tabs, err := db.tables()
	if err != nil || !isDXN(tabs) {
		return Category{}, false
	}
	h := dxnHeader(db, tabs)
	cat := strings.ToUpper(h["ContestCategory"])
	c := Category{Nr: "dxlog:" + strings.ToLower(filepath.Base(path)), Contest: h["ContestName"], MyCall: strings.ToUpper(h["Callsign"]),
		SentExchange: strings.ToUpper(h["Exchange"]), Source: "dxlog", Band: "ALL"}
	switch {
	case strings.Contains(cat, "CHECK"):
		c.Operator = "CHECKLOG"
	case strings.Contains(cat, "MULTI"):
		c.Operator = "MULTI-OP"
		switch {
		case strings.Contains(cat, "TWO"):
			c.Transmitter = "TWO"
		case strings.Contains(cat, "MULTI TRANSMITTER") || strings.Contains(cat, "MULTI-TRANSMITTER") || strings.Contains(cat, "UNLIMITED") || strings.Contains(cat, "MULTI-MULTI") || strings.Contains(cat, "DISTRIBUTED"):
			c.Transmitter = "UNLIMITED"
		default:
			c.Transmitter = "ONE"
		}
	case strings.Contains(cat, "SINGLE") || strings.Contains(cat, "SOAB") || strings.Contains(cat, "SOSB"):
		c.Operator = "SINGLE-OP"
		if strings.Contains(cat, "ASSISTED") && !strings.Contains(cat, "NON-ASSISTED") && !strings.Contains(cat, "UNASSISTED") {
			c.Operator = "SINGLE-OP ASSISTED"
		}
	}
	if b := strings.ToUpper(strings.TrimSpace(h["ContestBand"])); b != "" && b != "ALL" {
		if m := reCatBand.FindStringSubmatch(b + "M"); m != nil {
			c.Band = m[1] + "M"
		}
	} else if m := reCatBand.FindStringSubmatch(cat); m != nil {
		c.Band = m[1] + "M"
	}
	c.Power = strings.ToUpper(strings.TrimSpace(firstNonEmpty(h["ContestPower"], h["ContestClass"])))
	switch md := strings.ToUpper(strings.TrimSpace(h["ContestMode"])); {
	case md == "", strings.HasPrefix(md, "MIX"):
		c.Mode = "MIXED" // DXLog: MIXED = tutti i modi
	case md == "PH" || md == "PHONE" || md == "USB" || md == "LSB" || md == "FM":
		c.Mode = "SSB"
	case md == "RY" || md == "DIGI" || md == "DIG" || md == "PSK" || md == "FT8" || md == "FT4":
		c.Mode = "RTTY"
	default:
		c.Mode = md
	}
	if p := profileByMode(pickByMode(c.Contest, profileForContest(c.Contest), c.Mode), c.Mode); p != nil {
		c.Profile = p.ID
	}
	return c, true
}
