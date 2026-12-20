package main

import (
	"bufio"
	"encoding/json"
	"encoding/xml"
	"fmt"
	"log"
	"net"
	"net/http"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"
)

// ---------- call history (una per paese/mappa: "it", "pl", "ro"...) ----------

type chRow struct{ call, sect, exch1, state, loc1, misc, user string }

type callHist struct {
	mu     sync.RWMutex
	file   map[string]map[string]string // mappa -> nominativo -> codice (file dell'utente)
	db     map[string]map[string]string // mappa -> nominativo -> codice (tabella CallHistory di N1MM+)
	dbRows []chRow
	dbPath string
	dbTime time.Time
}

var ch = &callHist{file: map[string]map[string]string{}, db: map[string]map[string]string{}}

func chFileFor(mapID string) string {
	return filepath.Join(appDir, fmt.Sprintf("%s_callhistory_%s.txt", appFile, mapID))
}

// profilo di riferimento per una mappa (stessi codici e stesso paese)
func profileForMap(mapID string) *Profile {
	for _, p := range profiles {
		if p.Map == mapID {
			return p
		}
	}
	return nil
}

func (c *callHist) lookup(p *Profile, call string) string {
	call = strings.ToUpper(strings.TrimSpace(call))
	c.mu.RLock()
	defer c.mu.RUnlock()
	try := []string{call}
	if parts := strings.Split(call, "/"); len(parts) > 1 {
		longest := ""
		for _, x := range parts {
			if len(x) > len(longest) {
				longest = x
			}
		}
		try = append(try, longest)
	}
	for _, k := range try {
		if v, ok := c.file[p.Map][k]; ok {
			return v
		}
		if v, ok := c.db[p.Map][k]; ok {
			return v
		}
	}
	return ""
}

func (c *callHist) count(mapID string) (int, int) {
	c.mu.RLock()
	defer c.mu.RUnlock()
	return len(c.file[mapID]), len(c.db[mapID])
}

// quanti nominativi noti per ogni codice (file + database N1MM+): base della rarita'
func (c *callHist) perCode(mapID string) map[string]int {
	c.mu.RLock()
	defer c.mu.RUnlock()
	seen := map[string]string{}
	for k, v := range c.db[mapID] {
		seen[k] = v
	}
	for k, v := range c.file[mapID] {
		seen[k] = v
	}
	out := map[string]int{}
	for _, v := range seen {
		out[v]++
	}
	return out
}

// file call history N1MM+ (!!Order!!,Call,Sect ...) o semplice "CALL,CODICE"
func parseCallHistory(text string, p *Profile) map[string]string {
	out := map[string]string{}
	callIdx := 0
	codeIdx := []int{}
	sc := bufio.NewScanner(strings.NewReader(text))
	sc.Buffer(make([]byte, 1<<20), 1<<20)
	for sc.Scan() {
		l := strings.TrimSpace(strings.TrimPrefix(sc.Text(), "\uFEFF"))
		if l == "" || strings.HasPrefix(l, "#") {
			continue
		}
		f := strings.Split(l, ",")
		for i := range f {
			f[i] = strings.TrimSpace(f[i])
		}
		if strings.EqualFold(f[0], "!!Order!!") {
			codeIdx = nil
			for i, n := range f[1:] {
				switch strings.ToLower(n) {
				case "call":
					callIdx = i
				case "sect", "exch1", "state", "loc1", "loc2", "misc", "usertext":
					codeIdx = append(codeIdx, i)
				}
			}
			continue
		}
		if callIdx >= len(f) {
			continue
		}
		call := strings.ToUpper(f[callIdx])
		if call == "" || (!p.inCountry(call) && p.prefixExtra(call) == "") {
			continue
		}
		var cands []string
		if len(codeIdx) > 0 {
			for _, i := range codeIdx {
				if i < len(f) {
					cands = append(cands, f[i])
				}
			}
		} else {
			cands = f[1:]
		}
		if v := p.codeFor(call, cands...); v != "" {
			out[call] = v
		}
	}
	return out
}

func (c *callHist) loadFile(mapID string) int {
	p := profileForMap(mapID)
	if p == nil {
		return 0
	}
	b, err := os.ReadFile(chFileFor(mapID))
	if err != nil {
		return 0
	}
	m := parseCallHistory(string(b), p)
	c.mu.Lock()
	c.file[mapID] = m
	c.mu.Unlock()
	log.Printf("Call history %s da file: %d nominativi", mapID, len(m))
	return len(m)
}

// tabella CallHistory del database N1MM+ in uso: vale per tutte le mappe
func (c *callHist) loadDB() {
	dbs := listDBs()
	if len(dbs) == 0 {
		return
	}
	path := dbs[0].Path
	fi, err := os.Stat(path)
	if err != nil {
		return
	}
	mt := fi.ModTime()
	if x, err := os.Stat(path + "-wal"); err == nil && x.ModTime().After(mt) {
		mt = x.ModTime()
	}
	c.mu.RLock()
	same := path == c.dbPath && !mt.After(c.dbTime)
	c.mu.RUnlock()
	if same {
		return
	}
	db, err := openSQLite(path)
	if err != nil {
		return
	}
	tabs, err := db.tables()
	if err != nil {
		return
	}
	t, ok := tabs["callhistory"]
	if !ok {
		return
	}
	var rows []chRow
	db.rows(t, func(r map[string]any) {
		call := strings.ToUpper(strings.TrimSpace(asString(pick(r, "call"))))
		if call == "" {
			return
		}
		rows = append(rows, chRow{call, asString(pick(r, "sect")), asString(pick(r, "exch1")), asString(pick(r, "state")),
			asString(pick(r, "loc1")), asString(pick(r, "misc")), asString(pick(r, "usertext"))})
	})
	byMap := map[string]map[string]string{}
	for m := range mapCodes {
		p := profileForMap(m)
		if p == nil {
			continue
		}
		mm := map[string]string{}
		for _, r := range rows {
			if !p.inCountry(r.call) && p.prefixExtra(r.call) == "" {
				continue
			}
			if v := p.codeFor(r.call, r.sect, r.exch1, r.state, r.loc1, r.misc, r.user); v != "" {
				mm[r.call] = v
			}
		}
		byMap[m] = mm
	}
	c.mu.Lock()
	c.db, c.dbRows, c.dbPath, c.dbTime = byMap, rows, path, mt
	c.mu.Unlock()
	log.Printf("Call history dal database N1MM+ (%s): %d righe", filepath.Base(path), len(rows))
}

// alla prima apertura salva le call history incluse nel programma (italiana; v1.2.1: RDA)
func ensureDefaultCallHistory() {
	for mapID, src := range map[string]string{"it": "web/default_callhistory.txt", "rda": "web/default_callhistory_rda.txt"} {
		f := chFileFor(mapID)
		if _, err := os.Stat(f); err == nil {
			continue
		}
		b, err := webFS.ReadFile(src)
		if err != nil {
			continue
		}
		if writeFileAtomic(f, b) == nil {
			log.Printf("Creata la call history di default: %s", filepath.Base(f))
		}
	}
}

func callHistLoop() {
	ensureDefaultCallHistory()
	for m := range mapCodes {
		ch.loadFile(m)
	}
	for {
		ch.loadDB()
		time.Sleep(2 * time.Minute)
	}
}

// unisce nuovi nominativi al file della call history (i nuovi prevalgono)
func mergeIntoCallHistory(mapID string, add map[string]string) (int, error) {
	p := profileForMap(mapID)
	if p == nil {
		return 0, fmt.Errorf("mappa sconosciuta")
	}
	cur := map[string]string{}
	if b, err := os.ReadFile(chFileFor(mapID)); err == nil {
		cur = parseCallHistory(string(b), p)
	}
	for k, v := range add {
		cur[k] = v
	}
	calls := make([]string, 0, len(cur))
	for k := range cur {
		calls = append(calls, k)
	}
	sort.Strings(calls)
	var sb strings.Builder
	sb.WriteString("!!Order!!,Call,Sect\n")
	sb.WriteString(fmt.Sprintf("# %s - call history %s (%s) - aggiornata %s\n", appName, p.Unit, mapID, time.Now().Format("2006-01-02")))
	for _, k := range calls {
		sb.WriteString(k + "," + cur[k] + "\n")
	}
	if err := writeFileAtomic(chFileFor(mapID), []byte(sb.String())); err != nil {
		return 0, err
	}
	return ch.loadFile(mapID), nil
}

// genera la call history dai log N1MM+ degli anni passati (tutti i contest del database)
func generateCallHistory(dbPath string, p *Profile) (int, int, error) {
	db, err := openSQLite(dbPath)
	if err != nil {
		return 0, 0, err
	}
	t, _, err := dxlogTable(db)
	if err != nil {
		return 0, 0, err
	}
	type hit struct{ code, ts string }
	found := map[string]hit{}
	err = db.rows(t, func(m map[string]any) {
		call := strings.ToUpper(strings.TrimSpace(asString(pick(m, "call"))))
		if call == "" || (!p.inCountry(call) && p.prefixExtra(call) == "") {
			return
		}
		code := p.codeFor(call, asString(pick(m, "exchange1")), asString(pick(m, "sect", "section")), asString(pick(m, "qth")), asString(pick(m, "misctext")))
		if code == "" {
			return
		}
		ts := asString(pick(m, "ts"))
		if h, ok := found[call]; !ok || ts >= h.ts {
			found[call] = hit{code, ts}
		}
	})
	if err != nil {
		return 0, 0, err
	}
	add := map[string]string{}
	for k, h := range found {
		add[k] = h.code
	}
	tot, err := mergeIntoCallHistory(p.Map, add)
	return len(add), tot, err
}

var reHref = regexp.MustCompile(`(?i)href=["']([^"']+)["']`)

// ---------- spot ----------

type Spot struct {
	Pid  string  `json:"pid"`
	Call string  `json:"call"`
	Freq float64 `json:"freq"`
	Band int     `json:"band"`
	Mode string  `json:"mode"`
	Prov string  `json:"prov"`
	Ctry string  `json:"ctry,omitempty"` // v1.2.1: paese DXCC
	Zone string  `json:"zone,omitempty"` // v1.2.1: zona CQ
	T    int64   `json:"t"`              // ms
}

var spotMu sync.Mutex
var spots = map[string]Spot{}

const spotTTL = 240 * time.Minute // massimo; il timeout scelto nella pagina filtra quelli piu' vecchi

type n1mmSpot struct {
	DxCall string `xml:"dxcall"`
	Freq   string `xml:"frequency"`
	Mode   string `xml:"mode"`
	Action string `xml:"action"`
}

// modo dalla frequenza se lo spot non lo indica (kHz, band plan IARU Regione 1)
func modeFromFreq(f float64) string {
	seg := [][4]float64{ // inizio CW, inizio digi, inizio fonia, fine banda
		{1800, 1838, 1843, 2000},
		{3500, 3570, 3600, 3800},
		{7000, 7040, 7060, 7200},
		{14000, 14070, 14100, 14350},
		{21000, 21070, 21150, 21450},
		{28000, 28070, 28300, 29700},
	}
	for _, s := range seg {
		switch {
		case f >= s[0] && f < s[1]:
			return "CW"
		case f >= s[1] && f < s[2]:
			return "RTTY"
		case f >= s[2] && f <= s[3]:
			return "SSB"
		}
	}
	return "OTHER"
}

func handleSpot(b []byte) {
	var s n1mmSpot
	if xml.Unmarshal(b, &s) != nil || s.DxCall == "" {
		return
	}
	call := strings.ToUpper(strings.TrimSpace(s.DxCall))
	f, _ := strconv.ParseFloat(strings.TrimSpace(s.Freq), 64)
	if f > 0 && f < 100 { // MHz
		f *= 1000
	}
	band := bandFromKHz(f)
	key := fmt.Sprintf("%s|%d", call, band)
	if strings.EqualFold(s.Action, "delete") {
		spotMu.Lock()
		delete(spots, key)
		spotMu.Unlock()
		return
	}
	p := activeProfile()
	ctry := p.ctryOf(call, "")
	local := p.inCountry(call) || p.prefixExtra(call) != ""
	if band == 0 || !p.hasBand(band) || (!local && ctry == "") {
		return
	}
	code := p.prefixExtra(call)
	if code == "" && p.World != "" { // mappe mondiali: entita'/zona dal prefisso (CTY)
		code = p.worldCodeFromCall(call)
	}
	if code == "" && local {
		code = ch.lookup(p, call)
	}
	if code == "" && ctry == "" {
		log.Printf("Spot %s %.1f: %s sconosciuta (non in call history %s)", call, f, p.UnitOne, p.Map)
		return
	}
	mode := normMode(s.Mode)
	if s.Mode == "" || mode == "OTHER" {
		if m := modeFromFreq(f); m != "OTHER" {
			mode = m
		}
	}
	spotMu.Lock()
	spots[key] = Spot{Pid: p.ID, Call: call, Freq: f, Band: band, Mode: mode, Prov: code, Ctry: ctry, Zone: p.zoneOf(call, ""), T: time.Now().UnixMilli()}
	spotMu.Unlock()
	log.Printf("Spot [%s] %s %.1f %s -> %s", p.ID, call, f, mode, code)
}

var n1mmCmdPort = 13064

// QSY: chiede a N1MM+ di portare la radio sulla frequenza (kHz)
func sendQSY(freq float64) error {
	conn, err := net.Dial("udp", fmt.Sprintf("127.0.0.1:%d", n1mmCmdPort))
	if err != nil {
		return err
	}
	defer conn.Close()
	msg := fmt.Sprintf(`<?xml version="1.0" encoding="utf-8"?>
<radio_setfrequency>
  <app>HamContestMap</app>
  <radionr>1</radionr>
  <frequency>%.3f</frequency>
  <mousebutton>Left</mousebutton>
</radio_setfrequency>`, freq)
	_, err = conn.Write([]byte(msg))
	return err
}

func jsonErr(w http.ResponseWriter, code int, err error) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(code)
	json.NewEncoder(w).Encode(map[string]string{"error": err.Error()})
}

func registerSpotHandlers(mux *http.ServeMux) {
	mux.HandleFunc("/api/qsy", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			http.Error(w, "POST", 405)
			return
		}
		f, err := strconv.ParseFloat(r.URL.Query().Get("freq"), 64)
		if err != nil || f < 1000 || f > 500000 {
			http.Error(w, "frequenza non valida", 400)
			return
		}
		if err := sendQSY(f); err != nil {
			http.Error(w, err.Error(), 500)
			return
		}
		log.Printf("QSY inviato a N1MM+: %.3f kHz (%s)", f, r.URL.Query().Get("call"))
		fmt.Fprint(w, "ok")
	})
	mux.HandleFunc("/api/spots", func(w http.ResponseWriter, r *http.Request) {
		p := getProfile(r.URL.Query().Get("pid"))
		now := time.Now()
		spotMu.Lock()
		list := []Spot{}
		for k, s := range spots {
			if now.Sub(time.UnixMilli(s.T)) > spotTTL {
				delete(spots, k)
				continue
			}
			if s.Pid == p.ID {
				list = append(list, s)
			}
		}
		spotMu.Unlock()
		nf, nd := ch.count(p.Map)
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]any{"spots": list, "now": now.UnixMilli(), "chFile": nf, "chDB": nd})
	})
	// conteggi per codice dalla call history: rarita'
	mux.HandleFunc("/api/rarity", func(w http.ResponseWriter, r *http.Request) {
		p := getProfile(r.URL.Query().Get("pid"))
		nf, nd := ch.count(p.Map)
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]any{"counts": ch.perCode(p.Map), "chFile": nf, "chDB": nd, "map": p.Map})
	})
	mux.HandleFunc("/api/callhistory", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			http.Error(w, "POST", 405)
			return
		}
		p := getProfile(r.URL.Query().Get("pid"))
		b, err := readBody(r)
		if err != nil {
			jsonErr(w, 400, err)
			return
		}
		m := parseCallHistory(string(b), p)
		if len(m) == 0 {
			jsonErr(w, 400, fmt.Errorf("nessun nominativo con %s valida nel file", p.UnitOne))
			return
		}
		writeFileAtomic(chFileFor(p.Map), b)
		n := ch.loadFile(p.Map)
		json.NewEncoder(w).Encode(map[string]int{"count": n})
	})
	mux.HandleFunc("/api/callhistory/download", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			http.Error(w, "POST", 405)
			return
		}
		p := getProfile(r.URL.Query().Get("pid"))
		e, err := chAutoRun(p, true)
		if err != nil {
			jsonErr(w, 400, err)
			return
		}
		json.NewEncoder(w).Encode(map[string]any{"added": e.Added, "count": e.Total, "file": e.File})
	})
	mux.HandleFunc("/api/callhistory/generate", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			http.Error(w, "POST", 405)
			return
		}
		p := getProfile(r.URL.Query().Get("pid"))
		db := r.URL.Query().Get("db")
		if db == "" {
			if d := listDBs(); len(d) > 0 {
				db = d[0].Path
			}
		}
		if db == "" {
			jsonErr(w, 400, fmt.Errorf("database di N1MM+ non trovato"))
			return
		}
		n, tot, err := generateCallHistory(db, p)
		if err != nil {
			jsonErr(w, 400, err)
			return
		}
		log.Printf("Call history %s generata dal log %s: %d nominativi (totale %d)", p.Map, filepath.Base(db), n, tot)
		json.NewEncoder(w).Encode(map[string]any{"added": n, "count": tot, "db": filepath.Base(db)})
	})
	mux.HandleFunc("/api/callhistory/file", func(w http.ResponseWriter, r *http.Request) {
		p := getProfile(r.URL.Query().Get("pid"))
		b, err := os.ReadFile(chFileFor(p.Map))
		if err != nil {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "text/plain; charset=utf-8")
		w.Header().Set("Content-Disposition", fmt.Sprintf(`attachment; filename="%s"`, filepath.Base(chFileFor(p.Map))))
		w.Write(b)
	})
}
