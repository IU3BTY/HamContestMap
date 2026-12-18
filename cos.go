package main

// Classifica online da contestonlinescore.com (COS).
// Il sito non offre un'API: si legge la pagina pubblica della classifica, come farebbe il browser,
// al massimo una volta ogni 90 secondi per contest, identificandosi con lo User-Agent del programma.

import (
	"encoding/xml"
	"fmt"
	"html"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
	"sync"
	"time"

	"encoding/json"
)

var cosDebugDir string

func cosBase() string {
	if b := os.Getenv("HCM_COS_BASE"); b != "" { // solo per le prove
		return strings.TrimRight(b, "/")
	}
	return "https://contestonlinescore.com"
}

var cosHTTP = &http.Client{Timeout: 15 * time.Second}

type cosContest struct {
	ID     int    `json:"id"`
	Name   string `json:"name"`
	Status string `json:"status"` // Closed, Coming, ... come scritto dal sito
}

type cosRow struct {
	Rank   int      `json:"rank"`
	Call   string   `json:"call"`
	Op     string   `json:"op,omitempty"` // operatore tra parentesi, es. HB2T (HB9EMP)
	Score  string   `json:"score"`
	QSO    string   `json:"qso"`
	Mults  []string `json:"mults"`
	Last   string   `json:"last,omitempty"`
	Club   string   `json:"club,omitempty"`
	Logger string   `json:"logger,omitempty"`
}

type cosSection struct {
	Label string   `json:"label"` // es. "SO-ALL HP MIXED"
	Cols  []string `json:"cols"`  // nomi delle colonne dei moltiplicatori, es. Mult, ITU, 9A/DXCC
	Rows  []cosRow `json:"rows"`
}

type cosBoard struct {
	ID       int          `json:"id"`
	URL      string       `json:"url"`
	Fetched  int64        `json:"fetched"`
	Sections []cosSection `json:"sections"`
}

var cosCache = struct {
	sync.Mutex
	contests   []cosContest
	contestsAt time.Time
	failErr    error // ultimo errore sull'elenco: si riprova al massimo ogni 2 minuti
	failAt     time.Time
	boards     map[int]*cosBoard
	boardsAt   map[int]time.Time
}{boards: map[int]*cosBoard{}, boardsAt: map[int]time.Time{}}

func cosGet(path string) (string, error) {
	req, err := http.NewRequest("GET", cosBase()+path, nil)
	if err != nil {
		return "", err
	}
	ua := "Mozilla/5.0 (compatible; " + appName + "; contest map for N1MM+)"
	if githubRepo != "" {
		ua = "Mozilla/5.0 (compatible; " + appName + "; +https://github.com/" + githubRepo + ")"
	}
	req.Header.Set("User-Agent", ua)
	req.Header.Set("Accept", "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8")
	req.Header.Set("Accept-Language", "en-US,en;q=0.9")
	r, err := cosHTTP.Do(req)
	if err != nil {
		return "", err
	}
	defer r.Body.Close()
	if r.StatusCode != 200 {
		return "", fmt.Errorf("HTTP %d", r.StatusCode)
	}
	b, err := io.ReadAll(io.LimitReader(r.Body, 8<<20))
	return string(b), err
}

var (
	reCosSelect   = regexp.MustCompile(`(?is)<select[^>]*name=["']?contest_id\b[^>]*>(.*?)</select>`)
	reCosOption   = regexp.MustCompile(`(?is)<option[^>]*value=["']?(\d+)[^>]*>(.*?)</option>`)
	reCosRadio    = regexp.MustCompile(`(?is)<input([^>]*)>\s*(?:</td>\s*<td[^>]*>)?(.*?)</td>`)
	reCosRadioID  = regexp.MustCompile(`(?i)value=["']?(\d+)`)
	reCosLink     = regexp.MustCompile(`(?is)<a[^>]*href=["'][^"']*contest_id=(\d+)[^"']*["'][^>]*>(.*?)</a>`)
	reCosTags     = regexp.MustCompile(`(?s)<[^>]+>`)
	reCosSpaces   = regexp.MustCompile(`\s+`)
	reCosTD       = regexp.MustCompile(`(?s)<td[^>]*>(.*?)</td>`)
	reCosRank     = regexp.MustCompile(`(?s)^[^>]*>\s*<td[^>]*>\s*(\d+)\s*</td>`)
	reCosCall     = regexp.MustCompile(`(?s)<strong>([^<]+)</strong>\s*</a>`)
	reCosScoreQSO = regexp.MustCompile(`(?s)</a>.*?</td>\s*<td[^>]*>(.*?)</td>\s*<td[^>]*>(.*?)</td>`)
	reCosTable    = regexp.MustCompile(`(?s)<table.*?</table>`)
	reCosOp       = regexp.MustCompile(`^(\S+)\s*\(([^)]*)\)$`)
)

func cosText(s string) string {
	s = reCosTags.ReplaceAllString(s, " ")
	s = html.UnescapeString(s)
	s = strings.ReplaceAll(s, "\u00a0", " ")
	return strings.TrimSpace(reCosSpaces.ReplaceAllString(s, " "))
}

// elenco dei contest dal menu a tendina presente in ogni pagina del sito
// (tre forme possibili: menu a tendina, elenco "Choose your contest" con pulsanti radio, link)
func parseCosContests(page string) []cosContest {
	var out []cosContest
	seen := map[int]bool{}
	add := func(idS, text string, needStatus bool) {
		id, _ := strconv.Atoi(idS)
		t := cosText(text)
		if id <= 0 || t == "" || seen[id] {
			return
		}
		st, name := "", t
		if i := strings.Index(t, ":"); i > 0 && i < 16 {
			st, name = strings.TrimSpace(t[:i]), strings.TrimSpace(t[i+1:])
		}
		if needStatus && st == "" {
			return
		}
		seen[id] = true
		out = append(out, cosContest{ID: id, Name: name, Status: st})
	}
	if m := reCosSelect.FindStringSubmatch(page); m != nil {
		for _, o := range reCosOption.FindAllStringSubmatch(m[1], -1) {
			add(o[1], o[2], false)
		}
	}
	for _, r := range reCosRadio.FindAllStringSubmatch(page, -1) {
		a := strings.ToLower(r[1])
		if !strings.Contains(a, "radio") || !strings.Contains(a, "contest_id") {
			continue
		}
		if id := reCosRadioID.FindStringSubmatch(r[1]); id != nil {
			add(id[1], r[2], false)
		}
	}
	for _, l := range reCosLink.FindAllStringSubmatch(page, -1) {
		add(l[1], l[2], true) // solo link con testo "Stato: Nome"
	}
	return out
}

// classifica: una sezione per categoria (riga di intestazione class="title5"), righe class="tbl1/tbl2"
func parseCosBoard(page string) []cosSection {
	if i := strings.Index(page, "<board>"); i >= 0 {
		page = page[i:]
		if j := strings.Index(page, "</board>"); j >= 0 {
			page = page[:j]
		}
	}
	var out []cosSection
	parts := strings.Split(page, `<tr class="title5"`)
	for _, part := range parts[1:] {
		rows := strings.Split(part, `<tr class="tbl`)
		head := rows[0]
		sec := cosSection{}
		if tds := reCosTD.FindAllStringSubmatch(head, 1); len(tds) > 0 {
			sec.Label = strings.ReplaceAll(cosText(tds[0][1]), " - ", "-")
		}
		if t := reCosTable.FindString(head); t != "" {
			for _, td := range reCosTD.FindAllStringSubmatch(t, -1) {
				sec.Cols = append(sec.Cols, cosText(td[1]))
			}
		}
		for _, rw := range rows[1:] {
			r := cosRow{}
			if m := reCosRank.FindStringSubmatch(rw); m != nil {
				r.Rank, _ = strconv.Atoi(m[1])
			}
			m := reCosCall.FindStringSubmatch(rw)
			if m == nil {
				continue
			}
			call := cosText(m[1])
			if p := reCosOp.FindStringSubmatch(call); p != nil {
				call, r.Op = p[1], strings.TrimSpace(p[2])
			}
			r.Call = call
			if sq := reCosScoreQSO.FindStringSubmatch(rw); sq != nil {
				r.Score, r.QSO = cosText(sq[1]), cosText(sq[2])
			}
			loc := reCosTable.FindStringIndex(rw)
			if loc != nil {
				for _, td := range reCosTD.FindAllStringSubmatch(rw[loc[0]:loc[1]], -1) {
					r.Mults = append(r.Mults, cosText(td[1]))
				}
				tail := reCosTD.FindAllStringSubmatch(rw[loc[1]:], -1)
				get := func(i int) string {
					if i < len(tail) {
						return cosText(tail[i][1])
					}
					return ""
				}
				r.Last, r.Club, r.Logger = get(1), get(3), get(5)
			}
			sec.Rows = append(sec.Rows, r)
		}
		if sec.Label != "" {
			out = append(out, sec)
		}
	}
	return out
}

func cosContests(force bool) ([]cosContest, error) {
	cosCache.Lock()
	if !force && cosCache.contests != nil && time.Since(cosCache.contestsAt) < 15*time.Minute {
		c := cosCache.contests
		cosCache.Unlock()
		return c, nil
	}
	if cosCache.contests == nil && cosCache.failErr != nil && time.Since(cosCache.failAt) < 2*time.Minute {
		e := cosCache.failErr
		cosCache.Unlock()
		return nil, e
	}
	cosCache.Unlock()
	c, err := cosFetchContests()
	cosCache.Lock()
	if err != nil {
		cosCache.failErr, cosCache.failAt = err, time.Now()
	} else {
		cosCache.failErr = nil
	}
	cosCache.Unlock()
	return c, err
}

func cosFetchContests() ([]cosContest, error) {
	var c []cosContest
	var lastErr error
	var pages []string
	for _, path := range []string{"/contest/", "/scoreboard/", "/"} {
		page, err := cosGet(path)
		if err != nil {
			lastErr = err
			continue
		}
		pages = append(pages, "<!-- "+path+" -->\n"+page)
		if c = parseCosContests(page); len(c) > 0 {
			break
		}
	}
	if len(c) == 0 {
		if len(pages) > 0 && cosDebugDir != "" { // per capire cosa risponde il sito: da allegare alla segnalazione
			os.WriteFile(filepath.Join(cosDebugDir, appFile+"_cos_debug.html"), []byte(strings.Join(pages, "\n\n")), 0644)
		}
		if lastErr != nil && len(pages) == 0 {
			return nil, lastErr
		}
		return nil, fmt.Errorf("nolist")
	}
	cosCache.Lock()
	cosCache.contests, cosCache.contestsAt = c, time.Now()
	cosCache.Unlock()
	return c, nil
}

func cosScoreboard(id int) (*cosBoard, error) {
	cosCache.Lock()
	if b := cosCache.boards[id]; b != nil && time.Since(cosCache.boardsAt[id]) < 90*time.Second {
		cosCache.Unlock()
		return b, nil
	}
	cosCache.Unlock()
	path := fmt.Sprintf("/scoreboard/?contest_id=%d", id)
	page, err := cosGet(path)
	if err != nil {
		return nil, err
	}
	b := &cosBoard{ID: id, URL: "https://contestonlinescore.com" + path, Fetched: time.Now().UnixMilli(), Sections: parseCosBoard(page)}
	if b.Sections == nil {
		b.Sections = []cosSection{}
		if cosDebugDir != "" { // pagina senza classifica: salvata per capire cosa risponde il sito
			os.WriteFile(filepath.Join(cosDebugDir, appFile+"_cos_debug.html"), []byte("<!-- "+path+" -->\n"+page), 0644)
		}
	}
	cosCache.Lock()
	cosCache.boards[id], cosCache.boardsAt[id] = b, time.Now()
	cosCache.Unlock()
	return b, nil
}

func registerCOSHandlers(mux *http.ServeMux) {
	mux.HandleFunc("/api/cos/contests", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		c, err := cosContests(r.URL.Query().Get("force") == "1")
		if err != nil {
			json.NewEncoder(w).Encode(map[string]any{"ok": false, "error": err.Error()})
			return
		}
		json.NewEncoder(w).Encode(map[string]any{"ok": true, "contests": c})
	})
	mux.HandleFunc("/api/cos/mine", cosMineHandler)
	mux.HandleFunc("/api/cos/board", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		id, err := strconv.Atoi(r.URL.Query().Get("id"))
		if err != nil || id <= 0 {
			json.NewEncoder(w).Encode(map[string]any{"ok": false, "error": "id"})
			return
		}
		b, err := cosScoreboard(id)
		if err != nil {
			json.NewEncoder(w).Encode(map[string]any{"ok": false, "error": err.Error()})
			return
		}
		json.NewEncoder(w).Encode(map[string]any{"ok": true, "board": b})
	})
}

// ---------- il tuo punteggio, dal broadcast "Score" di N1MM+ (<dynamicresults>) ----------

type n1mmScoreVal struct {
	Band string `xml:"band,attr"`
	Mode string `xml:"mode,attr"`
	Type string `xml:"type,attr"`
	V    string `xml:",chardata"`
}

type n1mmScore struct {
	Contest   string `xml:"contest"`
	Call      string `xml:"call"`
	Ops       string `xml:"ops"`
	Score     string `xml:"score"`
	Timestamp string `xml:"timestamp"`
	Breakdown struct {
		Qso  []n1mmScoreVal `xml:"qso"`
		Mult []n1mmScoreVal `xml:"mult"`
	} `xml:"breakdown"`
}

type cosMine struct {
	Call    string `json:"call"`
	Contest string `json:"contest"`
	Score   int    `json:"score"`
	QSO     int    `json:"qso"`
	Mults   []int  `json:"mults"`
	At      int64  `json:"at"`
}

var cosMy struct {
	sync.Mutex
	v *cosMine
}

func cosNum(s string) int {
	s = strings.NewReplacer(",", "", ".", "", " ", "").Replace(strings.TrimSpace(s))
	n, _ := strconv.Atoi(s)
	return n
}

func isTotal(v n1mmScoreVal) bool {
	return strings.EqualFold(v.Band, "total") && (v.Mode == "" || strings.EqualFold(v.Mode, "ALL"))
}

func handleScore(b []byte) {
	var d n1mmScore
	if xml.Unmarshal(b, &d) != nil || d.Call == "" {
		return
	}
	m := &cosMine{Call: strings.ToUpper(strings.TrimSpace(d.Call)), Contest: d.Contest, Score: cosNum(d.Score), At: time.Now().UnixMilli()}
	for _, q := range d.Breakdown.Qso {
		if isTotal(q) {
			m.QSO = cosNum(q.V)
		}
	}
	if m.QSO == 0 { // nessun totale: somma per banda
		for _, q := range d.Breakdown.Qso {
			if !strings.EqualFold(q.Band, "total") && (q.Mode == "" || strings.EqualFold(q.Mode, "ALL")) {
				m.QSO += cosNum(q.V)
			}
		}
	}
	for _, x := range d.Breakdown.Mult {
		if isTotal(x) {
			m.Mults = append(m.Mults, cosNum(x.V))
		}
	}
	cosMy.Lock()
	cosMy.v = m
	cosMy.Unlock()
}

func cosMineHandler(w http.ResponseWriter, r *http.Request) {
	cosMy.Lock()
	m := cosMy.v
	cosMy.Unlock()
	if m != nil && time.Since(time.UnixMilli(m.At)) > 6*time.Hour { // vecchio: non piu' valido
		m = nil
	}
	w.Header().Set("Content-Type", "application/json")
	w.Header().Set("Cache-Control", "no-store")
	json.NewEncoder(w).Encode(map[string]any{"ok": true, "mine": m})
}
