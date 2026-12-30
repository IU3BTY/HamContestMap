package main

import (
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"runtime"
	"sort"
	"strings"
	"sync"
	"time"
)

type dbFile struct {
	Path   string `json:"path"`
	Name   string `json:"name"`
	Mod    string `json:"mod"`
	InUse  bool   `json:"inUse"`
	Source string `json:"source"`
	mt     time.Time
}

// cartella Documenti reale (anche se spostata su altro disco o su OneDrive)
var docDirsOnce sync.Once
var docDirsCache []string

func documentsDirs() []string {
	docDirsOnce.Do(func() { docDirsCache = documentsDirsCompute() })
	return docDirsCache
}

func documentsDirsCompute() []string {
	home := os.Getenv("USERPROFILE")
	if home == "" {
		home, _ = os.UserHomeDir()
	}
	var out []string
	if runtime.GOOS == "windows" {
		for _, key := range []string{
			`HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders`,
			`HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders`,
		} {
			rc := exec.Command("reg", "query", key, "/v", "Personal")
			hideCmd(rc)
			b, err := rc.Output()
			if err != nil {
				continue
			}
			for _, l := range strings.Split(string(b), "\n") {
				if i := strings.Index(l, "REG_"); i >= 0 && strings.Contains(l, "Personal") {
					f := strings.Fields(l[i:])
					if len(f) >= 2 {
						p := strings.TrimSpace(l[i+len(f[0]):])
						out = append(out, expandWin(p))
					}
				}
			}
		}
	}
	for _, d := range []string{"Documents", "Documenti", filepath.Join("OneDrive", "Documents"), filepath.Join("OneDrive", "Documenti")} {
		out = append(out, filepath.Join(home, d))
	}
	if od := os.Getenv("OneDrive"); od != "" {
		out = append(out, filepath.Join(od, "Documents"), filepath.Join(od, "Documenti"))
	}
	return out
}

// cartelle "N1MM Logger+" possibili: in Documenti e nella radice dei dischi
var reEnv = regexp.MustCompile(`%([^%]+)%`)

func expandWin(p string) string {
	return reEnv.ReplaceAllStringFunc(p, func(m string) string {
		if v := os.Getenv(strings.Trim(m, "%")); v != "" {
			return v
		}
		return m
	})
}

func n1mmUserDirs() []string {
	var out []string
	for _, d := range documentsDirs() {
		out = append(out, filepath.Join(d, "N1MM Logger+"))
	}
	if runtime.GOOS == "windows" {
		for c := 'C'; c <= 'Z'; c++ {
			root := string(c) + ":\\"
			if _, err := os.Stat(root); err != nil {
				continue
			}
			out = append(out, filepath.Join(root, "N1MM Logger+"))
			if m, _ := filepath.Glob(filepath.Join(root, "*", "N1MM Logger+")); m != nil {
				out = append(out, m...)
			}
		}
	}
	return out
}

func n1mmDBDirs() []string {
	var out []string
	for _, d := range n1mmUserDirs() {
		out = append(out, filepath.Join(d, "Databases"))
	}
	return out
}

// database indicati nei file .ini di N1MM+ (quello in uso)
func dbsFromIni() []string {
	var out []string
	for _, d := range n1mmUserDirs() {
		inis, _ := filepath.Glob(filepath.Join(d, "*.ini"))
		for _, ini := range inis {
			b, err := os.ReadFile(ini)
			if err != nil {
				continue
			}
			for _, l := range strings.Split(string(b), "\n") {
				l = strings.TrimSpace(l)
				if !strings.Contains(strings.ToLower(l), ".s3db") {
					continue
				}
				v := l
				if i := strings.Index(l, "="); i >= 0 {
					v = strings.TrimSpace(l[i+1:])
				}
				v = strings.Trim(v, "\"")
				if !filepath.IsAbs(v) {
					v = filepath.Join(d, "Databases", filepath.Base(v))
				}
				if _, err := os.Stat(v); err == nil {
					out = append(out, v)
				}
			}
		}
	}
	return out
}

func listDBs() []dbFile {
	out := []dbFile{}
	seen := map[string]int{}
	add := func(f, src string, inUse bool) {
		abs, _ := filepath.Abs(f)
		k := strings.ToLower(abs)
		if i, ok := seen[k]; ok {
			if inUse {
				out[i].InUse, out[i].Source = true, src
			}
			return
		}
		fi, err := os.Stat(abs)
		if err != nil || fi.IsDir() {
			return
		}
		mt := fi.ModTime()
		for _, ext := range []string{"-wal", "-journal"} { // N1MM aperto: file accessori piu' recenti
			if x, err := os.Stat(abs + ext); err == nil && x.ModTime().After(mt) {
				mt = x.ModTime()
			}
		}
		seen[k] = len(out)
		out = append(out, dbFile{Path: abs, Name: filepath.Base(abs), Mod: mt.Format("2006-01-02 15:04"), InUse: inUse, Source: src, mt: mt})
	}
	for _, f := range dbsFromIni() {
		add(f, "ini", true)
	}
	for _, d := range n1mmDBDirs() {
		m, _ := filepath.Glob(filepath.Join(d, "*.s3db"))
		for _, f := range m {
			add(f, "cartella", false)
		}
	}
	sort.SliceStable(out, func(i, j int) bool {
		if out[i].InUse != out[j].InUse {
			return out[i].InUse
		}
		return out[i].mt.After(out[j].mt)
	})
	return out
}

type contestInfo struct {
	Nr    string `json:"nr"`
	Name  string `json:"name"`
	Start string `json:"start"`
	Count int    `json:"count"`
}

func pick(m map[string]any, keys ...string) any {
	for _, k := range keys {
		if v, ok := m[k]; ok && v != nil {
			return v
		}
	}
	return nil
}

func dxlogTable(db *sqliteDB) (sqlTable, map[string]sqlTable, error) {
	tabs, err := db.tables()
	if err != nil {
		return sqlTable{}, nil, err
	}
	t, ok := tabs["dxlog"]
	if !ok {
		return sqlTable{}, nil, fmt.Errorf("non e' un log di N1MM Logger+ (.s3db) ne' di DXLog.net (.dxn)")
	}
	return t, tabs, nil
}

func listContests(path string) ([]contestInfo, error) {
	db, err := openSQLite(path)
	if err != nil {
		return nil, err
	}
	if tabs, e := db.tables(); e == nil && isDXN(tabs) { // log di DXLog.net (.dxn)
		return dxnContests(db, tabs)
	}
	t, tabs, err := dxlogTable(db)
	if err != nil {
		return nil, err
	}
	counts := map[string]int{}
	if err := db.rows(t, func(m map[string]any) {
		counts[asString(pick(m, "contestnr"))]++
	}); err != nil {
		return nil, err
	}
	info := map[string]contestInfo{}
	if ci, ok := tabs["contestinstance"]; ok {
		db.rows(ci, func(m map[string]any) {
			nr := asString(pick(m, "contestnr", "contestid", "_rowid"))
			info[nr] = contestInfo{Nr: nr, Name: asString(pick(m, "contestname")), Start: asString(pick(m, "startdate", "start"))}
		})
	}
	var out []contestInfo
	for nr, c := range counts {
		i := info[nr]
		i.Nr, i.Count = nr, c
		if i.Name == "" {
			i.Name = "Contest n. " + nr
		}
		out = append(out, i)
	}
	sort.Slice(out, func(a, b int) bool {
		if out[a].Start != out[b].Start {
			return out[a].Start > out[b].Start
		}
		return out[a].Nr > out[b].Nr
	})
	return out, nil
}

func normID(s string) string {
	return strings.ToLower(strings.NewReplacer("-", "", "{", "", "}", "").Replace(strings.TrimSpace(s)))
}

func dupKey(q QSO) string { return fmt.Sprintf("%s|%s|%d|%s", q.Pid, q.Call, q.Band, q.Mode) }

// unisce i QSO del contest scelto; nr vuoto = tutti
func mergeContest(path, nr string, p *Profile) (added, already, skipped int, err error) {
	db, err := openSQLite(path)
	if err != nil {
		return
	}
	if tabs, e := db.tables(); e == nil && isDXN(tabs) { // log di DXLog.net (.dxn)
		return dxnMerge(db, tabs, p)
	}
	t, _, err := dxlogTable(db)
	if err != nil {
		return
	}
	st.mu.Lock()
	defer st.mu.Unlock()
	have := map[string]bool{}
	for _, q := range st.qsos {
		have[dupKey(q)] = true
	}
	err = db.rows(t, func(m map[string]any) {
		if nr != "" && asString(pick(m, "contestnr")) != nr {
			return
		}
		call := strings.ToUpper(strings.TrimSpace(asString(pick(m, "call"))))
		if call == "" {
			skipped++
			return
		}
		ctry := p.ctryOf(call, asString(pick(m, "countryprefix")))
		local := p.inCountry(call) || p.prefixExtra(call) != ""
		if !local && ctry == "" {
			skipped++
			return
		}
		code := ""
		if local {
			ex1 := asString(pick(m, "exchange1"))
			cands := []string{ex1, asString(pick(m, "sect", "section")), asString(pick(m, "rcv")), asString(pick(m, "qth")), asString(pick(m, "misctext")), asString(pick(m, "gridsquare"))}
			if p.World != "" && p.Grid == 0 && !p.WPX { // v1.2.4: mappe mondiali come per i QSO in diretta (prima mancava: DXCC scartava i QSO)
				cands = []string{ex1, asString(pick(m, "zn", "zone")), asString(pick(m, "rcv")), asString(pick(m, "misctext"))}
				if strings.IndexFunc(ex1, func(r rune) bool { return r >= 'A' && r <= 'Z' || r >= 'a' && r <= 'z' }) >= 0 {
					cands = []string{ex1} // IARU: stazione HQ
				}
				if p.World == "dxcc" { // l'entita' calcolata da N1MM+
					cands = []string{asString(pick(m, "countryprefix"))}
				}
			}
			code = p.codeFor(call, cands...)
			if code == "" && p.World != "" && !(p.World == "itu" && ex1 != "" && strings.Trim(strings.ToUpper(ex1), "0123456789") != "") {
				code = p.worldCodeFromCall(call)
			}
		}
		if p.WPX && ctry == "" { // v1.2.4: WPX / All Asian
			ctry, _, _ = ctyLookup(call)
		}
		if code == "" && ctry == "" {
			skipped++
			return
		}
		band := normBand(fmt.Sprint(asFloat(pick(m, "band"))))
		if band == 0 {
			band = bandFromFreq10Hz(asString(pick(m, "freq")))
		}
		q := QSO{Pid: p.ID, Call: call, Band: band, Mode: normMode(asString(pick(m, "mode"))), Prov: code, Ctry: ctry, Zone: p.zoneOf(call, asString(pick(m, "zn", "zone"))), Time: asString(pick(m, "ts")), Src: "N1MM-DB"}
		id := normID(asString(pick(m, "id")))
		if id != "" && len(id) < 64 {
			q.ID = "n1mm-" + id
		} else {
			q.ID = fmt.Sprintf("db-%s-%s-%v", p.ID, asString(pick(m, "contestnr")), m["_rowid"])
		}
		if _, ok := st.qsos[q.ID]; ok || have[dupKey(q)] {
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

func registerN1MMHandlers(mux *http.ServeMux) {
	mux.HandleFunc("/api/n1mm/dbs", func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Query().Get("logger") == "dxlog" {
			json.NewEncoder(w).Encode(map[string]any{"dbs": listDXN(), "dirs": dxnDirs()})
			return
		}
		json.NewEncoder(w).Encode(map[string]any{"dbs": listDBs(), "dirs": n1mmDBDirs()})
	})
	mux.HandleFunc("/api/n1mm/contests", func(w http.ResponseWriter, r *http.Request) {
		c, err := listContests(r.URL.Query().Get("db"))
		if err != nil {
			w.WriteHeader(400)
			json.NewEncoder(w).Encode(map[string]string{"error": err.Error()})
			return
		}
		json.NewEncoder(w).Encode(map[string]any{"contests": c})
	})
	mux.HandleFunc("/api/n1mm/merge", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			http.Error(w, "POST", 405)
			return
		}
		db, nr := r.URL.Query().Get("db"), r.URL.Query().Get("nr")
		p := getProfile(r.URL.Query().Get("pid"))
		a, al, s, err := mergeContest(db, nr, p)
		if err != nil {
			w.WriteHeader(400)
			json.NewEncoder(w).Encode(map[string]string{"error": err.Error()})
			return
		}
		log.Printf("Merge da log %s [%s] (%s, contest %s): %d aggiunti, %d gia' presenti, %d scartati", map[bool]string{true: "DXLog.net", false: "N1MM+"}[strings.HasSuffix(strings.ToLower(db), ".dxn")], p.ID, filepath.Base(db), nr, a, al, s)
		json.NewEncoder(w).Encode(map[string]int{"added": a, "already": al, "skipped": s})
	})
}
