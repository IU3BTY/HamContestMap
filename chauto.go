package main

// Call history automatico: quando in N1MM+ si apre un contest (escluso ARI 40/80),
// v1.2.5: cerca prima il file N1MM del contest su Super Check History
// (https://supercheckhistory.com/downloads/N1MM/NOME.txt, generato dai log Cabrillo inviati),
// poi il file piu' recente nell'archivio Call History del sito di N1MM+,
// lo scarica e lo importa in Ham Contest Map (spot riconosciuti, suggeritore, rarita').
// Archivio: https://n1mmwp.hamdocs.com/mmfiles/categories/callhistory/

import (
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"net/http/cookiejar"
	"net/url"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"sync"
	"time"
)

var chSite = envOr("HCM_CHSITE", "https://n1mmwp.hamdocs.com") // variabile solo per le prove
var chListURL = chSite + "/mmfiles/categories/callhistory/"
var schSite = envOr("HCM_SCHSITE", "https://supercheckhistory.com") // v1.2.5: prima fonte; variabile solo per le prove

func envOr(k, d string) string {
	if v := os.Getenv(k); v != "" {
		return v
	}
	return d
}

const chMaxPages = 40
const chRefresh = 7 * 24 * time.Hour // ricontrolla l'archivio una volta a settimana per contest
const chRetry = 30 * time.Minute     // dopo un errore riprova tra 30 minuti

type chAutoEntry struct {
	Slug  string `json:"slug"`  // pagina del file sul sito
	File  string `json:"file"`  // nome mostrato
	Added int    `json:"added"` // nominativi importati
	Total int    `json:"total"` // nominativi in uso dopo l'import
	Time  int64  `json:"time"`  // ms ultimo download riuscito
	Error string `json:"error"` // ultimo errore
	ErrAt int64  `json:"errAt"` // ms ultimo errore
	Src   string `json:"src"`   // v1.2.5: fonte del file: "sch" (Super Check History) o "n1mm"
	Miss  int64  `json:"miss"`  // v1.2.5: ms dell'ultima ricerca senza file in nessuna delle due fonti (si riprova dopo una settimana)
}

type chAutoState struct {
	mu      sync.Mutex
	On      bool                    `json:"on"`
	Entries map[string]*chAutoEntry `json:"entries"` // per profilo
	Slugs   []string                `json:"slugs"`   // elenco archivio (piu' recenti prima)
	SlugsAt int64                   `json:"slugsAt"`
	busy    string
}

var chAuto = &chAutoState{On: true, Entries: map[string]*chAutoEntry{}}

func chAutoFile() string { return filepath.Join(appDir, appFile+"_chauto.json") }

func (s *chAutoState) load() {
	b, err := os.ReadFile(chAutoFile())
	if err != nil {
		return
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	json.Unmarshal(b, s)
	if s.Entries == nil {
		s.Entries = map[string]*chAutoEntry{}
	}
}

func (s *chAutoState) saveLocked() {
	b, _ := json.MarshalIndent(s, "", " ")
	writeFileAtomic(chAutoFile(), b)
}

var chJar, _ = cookiejar.New(nil)
var chHTTP = &http.Client{Timeout: 40 * time.Second, Jar: chJar}

func chGet(u string) ([]byte, string, error) {
	req, _ := http.NewRequest("GET", u, nil)
	req.Header.Set("User-Agent", "HamContestMap/1.1 (+N1MM+ call history)")
	r, err := chHTTP.Do(req)
	if err != nil {
		return nil, "", err
	}
	defer r.Body.Close()
	if r.StatusCode != 200 {
		return nil, "", fmt.Errorf("%s: HTTP %d", u, r.StatusCode)
	}
	b, err := io.ReadAll(io.LimitReader(r.Body, 50<<20))
	return b, r.Header.Get("Content-Type"), err
}

var reSlug = regexp.MustCompile(`/mmfiles/([a-z0-9][a-z0-9_\-]*)/`)

// legge l'archivio Call History (tutte le pagine, piu' recenti prima)
func chListSlugs() ([]string, error) {
	seen := map[string]bool{}
	var out []string
	for pg := 1; pg <= chMaxPages; pg++ {
		u := chListURL + "?view=list&sort=newest"
		if pg > 1 {
			u = fmt.Sprintf("%spage/%d/?view=list&sort=newest", chListURL, pg)
		}
		b, _, err := chGet(u)
		if err != nil {
			if pg == 1 {
				return nil, err
			}
			break
		}
		n := 0
		for _, m := range reSlug.FindAllSubmatch(b, -1) {
			s := string(m[1])
			if s == "categories" || strings.HasPrefix(s, "categories") || seen[s] {
				continue
			}
			seen[s] = true
			out = append(out, s)
			n++
		}
		if n == 0 {
			break
		}
	}
	if len(out) == 0 {
		return nil, fmt.Errorf("archivio call history vuoto o non leggibile")
	}
	return out, nil
}

// slug del file piu' adatto al profilo (e al nome del contest in N1MM+, es. REFSSB)
func chPickSlug(p *Profile, slugs []string, contest string) string {
	if len(p.CHMatch) == 0 {
		return ""
	}
	var res []*regexp.Regexp
	for _, x := range p.CHMatch {
		if re, err := regexp.Compile("(?i)" + x); err == nil {
			res = append(res, re)
		}
	}
	c := strings.ToLower(strings.TrimSpace(contest))
	first := ""
	for _, s := range slugs { // l'archivio e' ordinato dal piu' recente
		ok := false
		for _, re := range res {
			if re.MatchString(s) {
				ok = true
				break
			}
		}
		if !ok {
			continue
		}
		if c != "" && strings.HasPrefix(s, strings.ReplaceAll(c, "-", "")) {
			return s
		}
		if first == "" {
			first = s
		}
	}
	return first
}

var reWpdmdl = regexp.MustCompile(`wpdmdl=(\d+)`)
var reCMForm = regexp.MustCompile(`(?is)<form[^>]*action=["']([^"']*/mmfile/get/file/[^"']*)["'][^>]*>(.*?)</form>`)
var reInput = regexp.MustCompile(`(?is)<input[^>]*>`)
var reAttrName = regexp.MustCompile(`(?i)\sname=["']([^"']+)["']`)
var reAttrValue = regexp.MustCompile(`(?i)\svalue=["']([^"']*)["']`)
var rePkgID = regexp.MustCompile(`(?:postid-|wpdmpro-|data-pid=["']|data-id=["']|"package_id"\s*:\s*"?)(\d+)`)

// scarica il file dalla pagina WordPress Download Manager
func chFetchFile(slug string) ([]byte, string, error) {
	page := chSite + "/mmfiles/" + slug + "/"
	b, ct, err := chGet(page)
	if err != nil {
		return nil, "", err
	}
	if !strings.Contains(strings.ToLower(ct), "html") {
		return b, slug, nil
	}
	name := slug
	if m := regexp.MustCompile(`(?i)([A-Za-z0-9_\-\.]+\.txt)`).FindSubmatch(b); m != nil {
		name = string(m[1])
	}
	var cand []string
	for _, m := range reHref.FindAllSubmatch(b, -1) {
		h := strings.ReplaceAll(string(m[1]), "&amp;", "&")
		if strings.Contains(h, "wpdmdl=") {
			cand = append(cand, h)
		}
	}
	for _, m := range regexp.MustCompile(`data-downloadurl=["']([^"']+)["']`).FindAllSubmatch(b, -1) {
		cand = append(cand, strings.ReplaceAll(string(m[1]), "&amp;", "&"))
	}
	if m := reWpdmdl.FindSubmatch(b); m != nil {
		cand = append(cand, chSite+"/?wpdmdl="+string(m[1]))
	}
	if m := rePkgID.FindSubmatch(b); m != nil {
		cand = append(cand, chSite+"/?wpdmdl="+string(m[1]), page+"?wpdmdl="+string(m[1]))
	}
	base, _ := url.Parse(page)
	// CM Download Manager (usato dal sito N1MM+): il file si ottiene inviando il modulo
	// <form method="post" action="/mmfile/get/file/NOME.txt"> con i campi nascosti (cmdm_nonce, id...)
	if m := reCMForm.FindSubmatch(b); m != nil {
		action := strings.ReplaceAll(string(m[1]), "&amp;", "&")
		form := url.Values{}
		for _, in := range reInput.FindAll(m[2], -1) {
			nm := reAttrName.FindSubmatch(in)
			if nm == nil {
				continue
			}
			v := ""
			if vv := reAttrValue.FindSubmatch(in); vv != nil {
				v = strings.ReplaceAll(string(vv[1]), "&amp;", "&")
			}
			form.Set(string(nm[1]), v)
		}
		if u, err := base.Parse(action); err == nil {
			if nm := filepath.Base(u.Path); strings.HasSuffix(strings.ToLower(nm), ".txt") {
				if un, err := url.PathUnescape(nm); err == nil {
					name = un
				}
			}
			req, _ := http.NewRequest("POST", u.String(), strings.NewReader(form.Encode()))
			req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
			req.Header.Set("User-Agent", "HamContestMap/1.1 (+N1MM+ call history)")
			req.Header.Set("Referer", page)
			if r, err := chHTTP.Do(req); err == nil {
				fb, _ := io.ReadAll(io.LimitReader(r.Body, 50<<20))
				r.Body.Close()
				if r.StatusCode == 200 && !strings.HasPrefix(strings.TrimSpace(string(fb)), "<") {
					return fb, name, nil
				}
			}
		}
	}
	var lastErr error = fmt.Errorf("link di download non trovato in %s", page)
	for _, c := range cand {
		u, err := base.Parse(c)
		if err != nil {
			continue
		}
		fb, fct, err := chGet(u.String())
		if err != nil {
			lastErr = err
			continue
		}
		if strings.Contains(strings.ToLower(fct), "html") || strings.HasPrefix(strings.TrimSpace(string(fb)), "<") {
			lastErr = fmt.Errorf("il sito ha risposto con una pagina, non con il file (%s)", u.String())
			continue
		}
		return fb, name, nil
	}
	return nil, "", lastErr
}

// v1.2.5: nomi del file N1MM su Super Check History (campo "sch" del profilo, presi dall'elenco del sito:
// QSOP_GA, SP-DX, NAQP-CW, ARRL-10M...). Senza: il contest non c'e' sul sito e si usa solo l'archivio N1MM+
var reSchName = regexp.MustCompile(`^[A-Z0-9][A-Z0-9_\-]{1,40}$`)

func schCandidates(p *Profile) []string {
	var out []string
	for _, n := range p.SCH {
		n = strings.ToUpper(strings.TrimSpace(n))
		if reSchName.MatchString(n) {
			out = append(out, n)
		}
	}
	return out
}

func schLooksLikeCH(b []byte) bool {
	t := strings.TrimSpace(strings.TrimPrefix(string(b[:min(len(b), 4096)]), "\uFEFF"))
	return t != "" && !strings.HasPrefix(t, "<") && strings.Contains(strings.ToLower(t), "!!order!!")
}

// cerca il file su Super Check History: il primo nome che esiste
func schFetch(p *Profile) ([]byte, string, error) {
	var last error
	for _, n := range schCandidates(p) {
		b, _, err := chGet(schSite + "/downloads/N1MM/" + url.PathEscape(n) + ".txt")
		if err != nil {
			last = err
			continue
		}
		if !schLooksLikeCH(b) {
			last = fmt.Errorf("Super Check History: %s.txt non e' un file call history", n)
			continue
		}
		return b, n + ".txt", nil
	}
	if last == nil {
		last = fmt.Errorf("nessun nome di file per %s", p.Title)
	}
	return nil, "", last
}

// disponibile: c'e' almeno una delle due fonti da provare
func chAvailable(p *Profile) bool {
	if p.World == "dxcc" { // mappa dei paesi DXCC: il paese viene dal nominativo (file CTY), il call history non serve
		return false
	}
	return p.ID != "ari4080" && (len(p.CHMatch) > 0 || len(schCandidates(p)) > 0)
}

// scarica e importa il call history per il profilo; force = ignora la settimana di attesa
func chAutoRun(p *Profile, force bool) (*chAutoEntry, error) {
	if !chAvailable(p) {
		return nil, fmt.Errorf("nessun call history per %s", p.Title)
	}
	chAuto.mu.Lock()
	if chAuto.busy != "" {
		chAuto.mu.Unlock()
		return nil, fmt.Errorf("download gia' in corso (%s)", chAuto.busy)
	}
	chAuto.busy = p.ID
	slugs, slugsAt := chAuto.Slugs, chAuto.SlugsAt
	chAuto.mu.Unlock()
	defer func() { chAuto.mu.Lock(); chAuto.busy = ""; chAuto.mu.Unlock() }()

	fail := func(err error) (*chAutoEntry, error) {
		chAuto.mu.Lock()
		e := chAuto.Entries[p.ID]
		if e == nil {
			e = &chAutoEntry{}
			chAuto.Entries[p.ID] = e
		}
		e.Error, e.ErrAt = err.Error(), time.Now().UnixMilli()
		chAuto.saveLocked()
		chAuto.mu.Unlock()
		log.Printf("Call history automatico %s: %v", p.ID, err)
		return e, err
	}
	// 1) Super Check History
	var data []byte
	var name, slug, src string
	var schErr error
	if len(schCandidates(p)) > 0 {
		if b, n, err := schFetch(p); err == nil {
			if m := parseCallHistory(string(b), p); len(m) > 0 {
				data, name, slug, src = b, n, "sch:"+n, "sch"
			} else {
				schErr = fmt.Errorf("Super Check History: %s non contiene nominativi con %s valida", n, p.UnitOne)
			}
		} else {
			schErr = err
		}
	}
	// 2) archivio N1MM+
	if data == nil {
		if len(p.CHMatch) == 0 {
			e, err := fail(fmt.Errorf("nessun file per %s su Super Check History (%v)", p.Title, schErr))
			chAuto.mu.Lock()
			e.Miss = time.Now().UnixMilli()
			chAuto.saveLocked()
			chAuto.mu.Unlock()
			return e, err
		}
		d, n, sl, err := chFromN1MM(p, force, slugs, slugsAt)
		if err != nil {
			return fail(err)
		}
		data, name, slug, src = d, n, sl, "n1mm"
	}
	m := parseCallHistory(string(data), p)
	if len(m) == 0 {
		return fail(fmt.Errorf("%s non contiene nominativi con %s valida", name, p.UnitOne))
	}
	tot, err := mergeIntoCallHistory(p.Map, m)
	if err != nil {
		return fail(err)
	}
	e := &chAutoEntry{Slug: slug, File: name, Added: len(m), Total: tot, Time: time.Now().UnixMilli(), Src: src}
	chAuto.mu.Lock()
	chAuto.Entries[p.ID] = e
	chAuto.saveLocked()
	chAuto.mu.Unlock()
	log.Printf("Call history automatico %s (%s): %s, %d nominativi importati (totale %d)", p.ID, src, name, len(m), tot)
	return e, nil
}

// file dall'archivio Call History del sito di N1MM+ (seconda fonte)
func chFromN1MM(p *Profile, force bool, slugs []string, slugsAt int64) ([]byte, string, string, error) {
	if force || len(slugs) == 0 || time.Since(time.UnixMilli(slugsAt)) > 24*time.Hour {
		s, err := chListSlugs()
		if err != nil {
			return nil, "", "", err
		}
		slugs = s
		chAuto.mu.Lock()
		chAuto.Slugs, chAuto.SlugsAt = s, time.Now().UnixMilli()
		chAuto.mu.Unlock()
		log.Printf("Archivio call history N1MM+: %d file", len(s))
	}
	live.mu.Lock()
	cn := live.ContestName
	live.mu.Unlock()
	slug := chPickSlug(p, slugs, cn)
	if slug == "" {
		return nil, "", "", fmt.Errorf("nessun file per %s su Super Check History e nell'archivio call history di N1MM+", p.Title)
	}
	data, name, err := chFetchFile(slug)
	if err != nil {
		return nil, "", "", err
	}
	return data, name, slug, nil
}

// controlla ogni 30 s il contest attivo e scarica quando serve
func chAutoLoop() {
	chAuto.load()
	time.Sleep(5 * time.Second)
	for {
		chAuto.mu.Lock()
		on := chAuto.On
		chAuto.mu.Unlock()
		if on {
			p := activeProfile()
			if chAvailable(p) {
				chAuto.mu.Lock()
				e := chAuto.Entries[p.ID]
				due := e == nil
				if e != nil {
					errOld := e.ErrAt == 0 || time.Since(time.UnixMilli(e.ErrAt)) > chRetry
					missOld := e.Miss == 0 || time.Since(time.UnixMilli(e.Miss)) > chRefresh // nessuna fonte: riprova dopo una settimana
					due = errOld && missOld && (e.Time == 0 || time.Since(time.UnixMilli(e.Time)) > chRefresh)
				}
				chAuto.mu.Unlock()
				if due {
					chAutoRun(p, false)
				}
			}
		}
		time.Sleep(30 * time.Second)
	}
}

func registerCHAutoHandlers(mux *http.ServeMux) {
	mux.HandleFunc("/api/callhistory/auto", func(w http.ResponseWriter, r *http.Request) {
		q := r.URL.Query()
		p := getProfile(q.Get("pid"))
		if r.Method == http.MethodPost {
			if v := q.Get("on"); v == "0" || v == "1" {
				chAuto.mu.Lock()
				chAuto.On = v == "1"
				chAuto.saveLocked()
				chAuto.mu.Unlock()
			}
			if q.Get("run") == "1" {
				if _, err := chAutoRun(p, true); err != nil {
					jsonErr(w, 400, err)
					return
				}
			}
		}
		chAuto.mu.Lock()
		defer chAuto.mu.Unlock()
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]any{
			"on": chAuto.On, "busy": chAuto.busy, "entry": chAuto.Entries[p.ID],
			"available": chAvailable(p), "archive": len(chAuto.Slugs),
		})
	})
}
