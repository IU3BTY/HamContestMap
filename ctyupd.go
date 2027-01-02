package main

// v1.2.3: aggiornamento del file CTY (prefissi e paesi DXCC, di AD1C - country-files.com) con un clic.
// I prefissi cambiano durante l'anno (nuove licenze, spedizioni DX): il file nuovo viene salvato come
// HamContestMap_cty.dat accanto al programma e usato al posto della tabella inclusa.
// Fonti, in ordine: country-files.com, poi la copia che N1MM+ tiene aggiornata (SupportFiles\wl_cty.dat),
// oppure un file cty.dat scelto a mano.

import (
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
	"sync"
	"time"
)

const ctyLocalName = "HamContestMap_cty.dat"

var ctyURLs = []string{ // file CTY per i programmi da contest (stesso formato di N1MM+)
	"https://www.country-files.com/cty/cty_wt_mod.dat",
	"https://www.country-files.com/cty/cty.dat",
}

// stato mostrato in Impostazioni
var ctyInfo struct {
	Source   string `json:"source"`  // "builtin" oppure "file"
	Version  string `json:"version"` // es. "2026-12-15" (voce VERaaaammgg del file)
	Updated  int64  `json:"updated"` // quando e' stato salvato il file locale (ms)
	Entities int    `json:"entities"`
	Prefixes int    `json:"prefixes"`
}

// entita' che nel file CTY sono solo per il WAE: si contano come il paese DXCC
var ctyWAE = map[string]string{"IT9": "I", "IG9": "I", "GM/S": "GM", "JW/B": "JW", "TA1": "TA", "4U1V": "OE"}

// version and size of the CTY table embedded in the program: an older or smaller file must not replace it
var ctyBuiltVer string
var ctyBuiltPfx int

// "#   K: K0(4)[7],...": comment that carries prefixes; every other '#' line is plain text
var reCtyCmt = regexp.MustCompile(`^#\s*[A-Za-z0-9/]{1,7}:`)

var reCtyVer = regexp.MustCompile(`=VER(\d{4})(\d{2})(\d{2})\b`)
var reCtyMod = regexp.MustCompile(`\((\d+)\)|\[(\d+)\]|<[^>]*>|\{[^}]*\}|~[^~]*~`)

// parseCtyDat legge il formato CTY.DAT: una riga di intestazione per entita'
// (nome: CQ: ITU: continente: lat: lon(+ovest): fuso: prefisso:) e poi i prefissi separati da virgole fino al ';'.
func parseCtyDat(text string) (ents map[string]ctyEntity, pfx map[string][3]any, ver string, err error) {
	ents, pfx = map[string]ctyEntity{}, map[string][3]any{}
	if m := reCtyVer.FindStringSubmatch(text); m != nil {
		ver = m[1] + "-" + m[2] + "-" + m[3]
	}
	text = strings.ReplaceAll(text, "\r", "")
	// v1.2.3: righe con '#' (file di N1MM+, wl_cty.dat): "#   K: K0(4)[7],K6(3)[6]...;" elenca i prefissi con
	// zone proprie e finisce con un ';' che troncava l'elenco (USA solo K0..K9, niente VK, N, W...).
	// I prefissi del commento si tengono (servono le zone), il ';' diventa una virgola.
	var kept []string
	inCmt := false
	for _, ln := range strings.Split(text, "\n") {
		t := strings.TrimSpace(ln)
		if !inCmt && strings.HasPrefix(t, "#") && !reCtyCmt.MatchString(t) {
			continue // plain comment ("# RELEASE ...", "# ADIF 246"): it has no closing ';' and hid the whole file
		}
		if !inCmt && strings.HasPrefix(t, "#") {
			inCmt = true
			t = strings.TrimSpace(strings.TrimPrefix(t, "#"))
			if i := strings.Index(t, ":"); i >= 0 && i < 8 { // etichetta "K:"
				t = t[i+1:]
			}
		}
		if inCmt {
			if strings.Contains(t, ";") {
				inCmt = false
				t = strings.Replace(t, ";", ",", 1)
			}
			kept = append(kept, "    "+t)
			continue
		}
		kept = append(kept, ln)
	}
	text = strings.Join(kept, "\n")
	for _, block := range strings.Split(text, ";") {
		block = strings.TrimSpace(block)
		if block == "" {
			continue
		}
		nl := strings.IndexByte(block, '\n')
		if nl < 0 {
			continue
		}
		head, list := strings.Split(block[:nl], ":"), block[nl+1:]
		if len(head) < 8 {
			continue
		}
		f := func(i int) string { return strings.TrimSpace(head[i]) }
		cq, e1 := strconv.Atoi(f(1))
		itu, e2 := strconv.Atoi(f(2))
		lat, e3 := strconv.ParseFloat(f(4), 64)
		lon, e4 := strconv.ParseFloat(f(5), 64)
		if e1 != nil || e2 != nil || e3 != nil || e4 != nil {
			continue
		}
		prim := strings.TrimPrefix(f(7), "*")
		ent := prim
		if d, ok := ctyWAE[strings.ToUpper(prim)]; ok {
			ent = d
		} else if _, ok := ents[ent]; !ok {
			ents[ent] = ctyEntity{Name: f(0), CQ: cq, ITU: itu, Cont: f(3), Lat: lat, Lon: -lon}
		}
		for _, tok := range strings.Split(list, ",") {
			tok = strings.TrimSpace(tok)
			if tok == "" {
				continue
			}
			c, i := cq, itu
			for _, m := range reCtyMod.FindAllStringSubmatch(tok, -1) {
				if m[1] != "" {
					c, _ = strconv.Atoi(m[1])
				}
				if m[2] != "" {
					i, _ = strconv.Atoi(m[2])
				}
			}
			key := strings.ToUpper(strings.TrimSpace(reCtyMod.ReplaceAllString(tok, "")))
			if key == "" || key == "=" || strings.HasPrefix(key, "=VER") {
				continue
			}
			pfx[key] = [3]any{ent, float64(c), float64(i)}
		}
	}
	if len(ents) < 200 || len(pfx) < 1000 {
		return nil, nil, "", errors.New("non sembra un file CTY.DAT valido")
	}
	if bad := ctyCheck(pfx); bad != "" { // v1.2.3: prova di nominativi noti prima di usare il file
		return nil, nil, "", errors.New("file CTY non valido: " + bad + " non riconosciuto")
	}
	return ents, pfx, ver, nil
}

// a piu' nuova di b di almeno days giorni (versioni "aaaa-mm-gg")
func verNewerBy(a, b string, days int) bool {
	ta, e1 := time.Parse("2006-01-02", a)
	tb, e2 := time.Parse("2006-01-02", b)
	return e1 == nil && e2 == nil && ta.Sub(tb) >= time.Duration(days)*24*time.Hour
}

// nominativi di prova: tutti devono dare l'entita' giusta
var ctyProbe = [][2]string{{"K5NC", "K"}, {"N7PRQ", "K"}, {"W1AW", "K"}, {"AD4HB", "K"}, {"VA7QB", "VE"}, {"VE4QP", "VE"},
	{"VK2ABC", "VK"}, {"ZL1ABC", "ZL"}, {"JA1ABC", "JA"}, {"DL1ABC", "DL"}, {"G3ABC", "G"}, {"IU3BTY", "I"},
	{"UA3ABC", "UA"}, {"PY2ABC", "PY"}, {"LU1ABC", "LU"}, {"ZS6ABC", "ZS"}, {"EA1ABC", "EA"}, {"F5ABC", "F"}}

func ctyCheck(pfx map[string][3]any) string {
	max := 0
	for k := range pfx {
		if !strings.HasPrefix(k, "=") && len(k) > max {
			max = len(k)
		}
	}
	for _, pr := range ctyProbe {
		got := ""
		for n := min(len(pr[0]), max); n > 0 && got == ""; n-- {
			if v, ok := pfx[pr[0][:n]]; ok {
				got, _ = v[0].(string)
			}
		}
		if got != pr[1] {
			return pr[0]
		}
	}
	return ""
}

// ctyApply sostituisce la tabella in uso (le entita' che il file nuovo non ha restano quelle incluse)
func ctyApply(ents map[string]ctyEntity, pfx map[string][3]any) {
	max := 0
	for k := range pfx {
		if !strings.HasPrefix(k, "=") && len(k) > max {
			max = len(k)
		}
	}
	cty.mu.Lock()
	for k, v := range ents {
		cty.ents[k] = v
	}
	cty.pfx, cty.maxLen = pfx, max
	ctyInfo.Entities, ctyInfo.Prefixes = len(cty.ents), len(cty.pfx)
	cty.mu.Unlock()
}

func ctyLocalPath() string {
	if appDir == "" {
		return ""
	}
	return filepath.Join(appDir, ctyLocalName)
}

// all'avvio (dentro ctyLoad): usa il file salvato, se c'e' ed e' valido
func ctyLoadLocal() {
	ctyInfo.Source, ctyInfo.Entities, ctyInfo.Prefixes = "builtin", len(cty.ents), len(cty.pfx)
	ctyBuiltPfx = len(cty.pfx)
	for k := range cty.pfx {
		if m := reCtyVer.FindStringSubmatch(k); m != nil {
			ctyBuiltVer = m[1] + "-" + m[2] + "-" + m[3]
		}
	}
	p := ctyLocalPath()
	if p == "" {
		return
	}
	b, err := os.ReadFile(p)
	if err != nil {
		return
	}
	ents, pfx, ver, err := parseCtyDat(string(b))
	if err != nil {
		log.Printf("File CTY %s ignorato: %v", p, err)
		return
	}
	if ver != "" && ver < ctyBuiltVer && len(pfx) < ctyBuiltPfx { // saved by an earlier version from an old N1MM+ copy
		log.Printf("File CTY %s ignorato: versione %s piu' vecchia di quella inclusa (%s)", p, ver, ctyBuiltVer)
		return
	}
	max := 0
	for k := range pfx {
		if !strings.HasPrefix(k, "=") && len(k) > max {
			max = len(k)
		}
	}
	for k, v := range ents {
		cty.ents[k] = v
	}
	cty.pfx, cty.maxLen = pfx, max
	ctyInfo.Source, ctyInfo.Version, ctyInfo.Entities, ctyInfo.Prefixes = "file", ver, len(cty.ents), len(cty.pfx)
	if st, err := os.Stat(p); err == nil {
		ctyInfo.Updated = st.ModTime().UnixMilli()
	}
}

// file CTY di N1MM+ su questo PC (N1MM+ lo aggiorna da solo con "Check for latest country file")
func ctyFromN1MM() (string, error) {
	var best string
	var bt time.Time
	for _, d := range n1mmUserDirs() {
		for _, n := range []string{"wl_cty.dat", "cty.dat"} {
			p := filepath.Join(d, "SupportFiles", n)
			if st, err := os.Stat(p); err == nil && st.ModTime().After(bt) {
				best, bt = p, st.ModTime()
			}
		}
	}
	if best == "" {
		return "", errors.New("file CTY di N1MM+ non trovato")
	}
	b, err := os.ReadFile(best)
	return string(b), err
}

func ctyFromWeb() (string, error) {
	cl := &http.Client{Timeout: 20 * time.Second}
	var last error
	for _, u := range ctyURLs {
		req, _ := http.NewRequest("GET", u, nil)
		req.Header.Set("User-Agent", "HamContestMap/"+appVersion+" (+https://github.com/"+githubRepo+")")
		resp, err := cl.Do(req)
		if err != nil {
			last = err
			continue
		}
		b, err := io.ReadAll(io.LimitReader(resp.Body, 8<<20))
		resp.Body.Close()
		if resp.StatusCode != 200 || err != nil {
			last = fmt.Errorf("%s: %s", u, resp.Status)
			continue
		}
		if _, _, _, err := parseCtyDat(string(b)); err != nil { // unreadable: try the next address
			last = err
			continue
		}
		return string(b), nil
	}
	return "", last
}

type ctyCand struct {
	from, text, ver string
	ents            map[string]ctyEntity
	pfx             map[string][3]any
}

// ctyUpdate: prende il file piu' recente tra Internet e N1MM+ (o quello caricato a mano) e lo salva
func ctyUpdate(upload string) (map[string]any, error) {
	ctyLoad()
	var cands []ctyCand
	var errs []string
	try := func(from, text string, err error) {
		if err != nil {
			errs = append(errs, from+": "+err.Error())
			return
		}
		e, p, v, err := parseCtyDat(text)
		if err != nil {
			errs = append(errs, from+": "+err.Error())
			return
		}
		cands = append(cands, ctyCand{from, text, v, e, p})
	}
	if upload != "" {
		try("file", upload, nil)
	} else {
		t, err := ctyFromWeb()
		try("web", t, err)
		t, err = ctyFromN1MM()
		try("n1mm", t, err)
	}
	if len(cands) == 0 {
		return nil, errors.New(strings.Join(errs, "; "))
	}
	// v1.2.3: country-files.com ha il file completo (zone per area di nominativo, stazioni speciali);
	// quello di N1MM+ (wl_cty.dat) e' ridotto: si usa solo se Internet non risponde o se e' piu' nuovo di almeno 30 giorni
	best := cands[0]
	for _, c := range cands[1:] {
		if c.ver > best.ver {
			best = c
		}
	}
	for _, c := range cands {
		if c.from == "web" && (best.from != "n1mm" || !verNewerBy(best.ver, c.ver, 30)) {
			best = c
		}
	}
	cty.mu.RLock()
	cur, src, npfx := ctyInfo.Version, ctyInfo.Source, ctyInfo.Prefixes
	cty.mu.RUnlock()
	if src == "builtin" { // compare with the embedded table too, not only with a saved file
		cur = ctyBuiltVer
	}
	res := map[string]any{"from": best.from, "version": best.ver, "previous": cur, "errors": errs}
	fuller := best.from == "web" && len(best.pfx) > npfx+1000 // v1.2.3: stessa versione ma file completo (al posto di quello ridotto di N1MM+)
	if cur != "" && best.ver != "" && best.ver <= cur && upload == "" && !fuller {
		if best.from != "web" { // the site was not read: report it, so that the check is tried again later
			return nil, errors.New(strings.Join(errs, "; "))
		}
		res["newer"] = false // quello in uso e' gia' piu' recente
		return res, nil
	}
	if p := ctyLocalPath(); p != "" {
		if err := os.WriteFile(p, []byte(best.text), 0644); err != nil {
			return nil, err
		}
	}
	ctyApply(best.ents, best.pfx)
	cty.mu.Lock()
	ctyInfo.Source, ctyInfo.Version, ctyInfo.Updated = "file", best.ver, time.Now().UnixMilli()
	cty.mu.Unlock()
	res["newer"] = true
	res["entities"], res["prefixes"] = ctyInfo.Entities, ctyInfo.Prefixes
	log.Printf("File CTY aggiornato da %s (versione %s, %d prefissi)", best.from, best.ver, ctyInfo.Prefixes)
	return res, nil
}

// ---------- controllo automatico settimanale (HamContestMap_ctyauto.json accanto al programma) ----------

const ctyAutoName = "HamContestMap_ctyauto.json"
const ctyAutoEvery = 7 * 24 * time.Hour

type ctyAutoState struct {
	Auto   bool   `json:"auto"`
	Last   int64  `json:"last"`   // ultimo controllo riuscito (ms)
	Result string `json:"result"` // "newer", "same" oppure l'errore dell'ultimo tentativo
	Try    int64  `json:"try"`    // ultimo tentativo (ms)
}

var ctyAuto = struct {
	sync.Mutex
	s      ctyAutoState
	loaded bool
}{}

func ctyAutoPath() string {
	if appDir == "" {
		return ""
	}
	return filepath.Join(appDir, ctyAutoName)
}

func ctyAutoGet() ctyAutoState {
	ctyAuto.Lock()
	defer ctyAuto.Unlock()
	if !ctyAuto.loaded {
		ctyAuto.s = ctyAutoState{Auto: true} // attivo di serie
		if p := ctyAutoPath(); p != "" {
			if b, err := os.ReadFile(p); err == nil {
				json.Unmarshal(b, &ctyAuto.s)
			}
		}
		ctyAuto.loaded = true
	}
	return ctyAuto.s
}

func ctyAutoSet(f func(*ctyAutoState)) {
	ctyAutoGet()
	ctyAuto.Lock()
	f(&ctyAuto.s)
	b, _ := json.Marshal(ctyAuto.s)
	ctyAuto.Unlock()
	if p := ctyAutoPath(); p != "" {
		os.WriteFile(p, b, 0644)
	}
}

// esito di un controllo (manuale o automatico)
func ctyAutoNote(res map[string]any, err error) {
	now := time.Now().UnixMilli()
	ctyAutoSet(func(s *ctyAutoState) {
		s.Try = now
		switch {
		case err != nil:
			s.Result = err.Error()
		case res["newer"] == true:
			s.Last, s.Result = now, "newer"
		default:
			s.Last, s.Result = now, "same"
		}
	})
}

// ogni 6 ore guarda se e' passata una settimana dall'ultimo controllo riuscito; se c'e' una versione nuova la installa
func ctyAutoLoop() {
	time.Sleep(45 * time.Second) // lascia partire il programma
	for {
		if s := ctyAutoGet(); s.Auto && time.Since(time.UnixMilli(s.Last)) >= ctyAutoEvery {
			res, err := ctyUpdate("")
			ctyAutoNote(res, err)
			if err != nil {
				log.Printf("Controllo automatico del file CTY non riuscito: %v", err)
			} else if res["newer"] != true {
				log.Printf("Controllo automatico del file CTY: gia' aggiornato (%v)", res["previous"])
			}
		}
		time.Sleep(6 * time.Hour)
	}
}

func ctyRoutes(mux *http.ServeMux) {
	go ctyAutoLoop()
	mux.HandleFunc("/api/cty", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		if r.Method == http.MethodGet {
			ctyLoad()
			cty.mu.RLock()
			b, _ := json.Marshal(ctyInfo)
			cty.mu.RUnlock()
			var m map[string]any
			json.Unmarshal(b, &m)
			a := ctyAutoGet()
			m["auto"], m["lastCheck"], m["lastResult"], m["lastTry"] = a.Auto, a.Last, a.Result, a.Try
			if a.Last > 0 {
				m["nextCheck"] = time.UnixMilli(a.Last).Add(ctyAutoEvery).UnixMilli()
			}
			json.NewEncoder(w).Encode(m)
			return
		}
		if v := r.URL.Query().Get("auto"); v != "" && r.Method == http.MethodPost { // attiva/disattiva il controllo settimanale
			ctyAutoSet(func(s *ctyAutoState) { s.Auto = v == "1" })
			json.NewEncoder(w).Encode(map[string]bool{"auto": v == "1"})
			return
		}
		if r.Method != http.MethodPost {
			http.Error(w, "GET/POST", 405)
			return
		}
		up := ""
		if r.URL.Query().Get("upload") == "1" {
			b, err := readBody(r)
			if err != nil {
				jsonErr(w, 400, err)
				return
			}
			up = string(b)
		}
		res, err := ctyUpdate(up)
		if up == "" {
			ctyAutoNote(res, err)
		}
		if err != nil {
			jsonErr(w, 502, err)
			return
		}
		json.NewEncoder(w).Encode(res)
	})
}
