package main

import (
	"crypto/sha256"
	"embed"
	"encoding/json"
	"encoding/xml"
	"flag"
	"fmt"
	"io"
	"log"
	"net"
	"net/http"
	"os"
	"os/exec"
	"path"
	"path/filepath"
	"regexp"
	"runtime"
	"strconv"
	"strings"
	"sync"
	"sync/atomic"
	"time"
)

const appName = "Ham Contest Map v1.2.5 by IU3BTY"
const appFile = "HamContestMap"

// impronta della versione: interfaccia incorporata + programma stesso (v1.2.3: prima solo l'interfaccia,
// cosi' una correzione solo nel programma lasciava aperta la copia vecchia invece di sostituirla)
var buildID = func() string {
	h := sha256.New()
	b, _ := webFS.ReadFile("web/index.html")
	h.Write(b)
	h.Write([]byte(appVersion))
	if exe, err := os.Executable(); err == nil {
		if f, err := os.Open(exe); err == nil {
			io.Copy(h, f)
			f.Close()
		}
	}
	return fmt.Sprintf("%x", h.Sum(nil))[:12]
}()

// un'altra copia del programma occupa la porta: se e' una versione diversa la chiude
func takeOverOldInstance(base string, port int) (net.Listener, bool) {
	cl := &http.Client{Timeout: 2 * time.Second}
	if r, err := cl.Get(base + "api/ver"); err == nil {
		var v struct {
			Build string `json:"build"`
		}
		json.NewDecoder(r.Body).Decode(&v)
		r.Body.Close()
		if v.Build == buildID {
			return nil, false // stessa versione: basta riaprire la finestra
		}
		log.Printf("Trovata una versione diversa gia' aperta (%q): la chiudo", v.Build)
	}
	if r, err := cl.Post(base+"api/quit", "text/plain", nil); err == nil {
		r.Body.Close()
	}
	for i := 0; i < 30; i++ {
		time.Sleep(200 * time.Millisecond)
		if ln, err := net.Listen("tcp", fmt.Sprintf("127.0.0.1:%d", port)); err == nil {
			return ln, true
		}
	}
	return nil, false
}

var appWin *exec.Cmd

// ora dell'ultima richiesta della pagina: la mappa aperta interroga il programma ogni secondo
var lastPageReq atomic.Int64

func trackPage(h http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		lastPageReq.Store(time.Now().UnixMilli())
		h.ServeHTTP(w, r)
	})
}

// Edge/Chrome possono passare la finestra a un altro loro processo e chiudere subito quello avviato:
// la finestra e' ancora aperta, quindi si resta attivi finche' la pagina continua a fare richieste.
// (90 s: una finestra ridotta a icona fa una richiesta al minuto)
func waitPageClosed() {
	log.Printf("Finestra passata a un altro processo del browser: resto attivo finche' la pagina e' aperta")
	lastPageReq.Store(time.Now().UnixMilli())
	for time.Since(time.UnixMilli(lastPageReq.Load())) < 90*time.Second {
		time.Sleep(time.Second)
	}
}

func fileExists(p string) bool { _, err := os.Stat(p); return err == nil }

//go:embed web/*
var webFS embed.FS

type QSO struct {
	ID     string `json:"id"`
	Pid    string `json:"pid"` // profilo del contest (ari4080, aridx, spdx...)
	Call   string `json:"call"`
	Band   int    `json:"band"`           // 160, 80, 40, 20, 15, 10, 0 = altra
	Mode   string `json:"mode"`           // CW, RTTY, SSB, OTHER
	Prov   string `json:"prov"`           // codice della suddivisione (provincia, voivodato, cantone...)
	Ctry   string `json:"ctry,omitempty"` // v1.2.1: paese DXCC (solo nei contest che lo contano)
	Zone   string `json:"zone,omitempty"` // v1.2.1: zona CQ (solo nei contest con le zone come scheda)
	Time   string `json:"time"`
	Src    string `json:"src"`
	MyCall string `json:"my,omitempty"`
	ChNew  bool   `json:"chnew,omitempty"` // v1.2.2: nominativo appena aggiunto alla call history locale
}

type store struct {
	lastUDP int64 // ms dell'ultimo QSO ricevuto via UDP
	mu      sync.Mutex
	qsos    map[string]QSO
	file    string
	ver     int64
}

var st = &store{qsos: map[string]QSO{}}

func (s *store) load() {
	b, err := os.ReadFile(s.file)
	if err != nil {
		return
	}
	var list []QSO
	if json.Unmarshal(b, &list) == nil {
		for _, q := range list {
			if q.Pid == "" { // QSO della v1.0: Contest ARI 40/80
				q.Pid = defaultProfile
			}
			q.Pid = splitPid(q.Pid, q.Mode) // v1.1.0: King of Spain e REF separati per modo
			q = migrateQSO(q)               // v1.2.1: CQ WW uniti (zone + paesi), paese/zona mancanti
			s.qsos[q.ID] = q
		}
	}
}

func (s *store) saveLocked() {
	list := make([]QSO, 0, len(s.qsos))
	for _, q := range s.qsos {
		list = append(list, q)
	}
	b, _ := json.MarshalIndent(list, "", " ")
	tmp := s.file + ".tmp"
	if os.WriteFile(tmp, b, 0644) == nil {
		os.Rename(tmp, s.file)
	}
	s.ver = time.Now().UnixNano()
}

func (s *store) put(q QSO) {
	s.mu.Lock()
	s.qsos[q.ID] = q
	s.saveLocked()
	s.mu.Unlock()
}

func (s *store) del(id string) {
	s.mu.Lock()
	if _, ok := s.qsos[id]; ok {
		delete(s.qsos, id)
		s.saveLocked()
	}
	s.mu.Unlock()
}

// ---------- normalisation ----------

func normMode(m string) string {
	m = strings.ToUpper(strings.TrimSpace(m))
	switch {
	case m == "CW":
		return "CW"
	case m == "RTTY" || m == "FSK" || m == "AFSK" || m == "RY":
		return "RTTY"
	case m == "USB" || m == "LSB" || m == "SSB" || m == "PH":
		return "SSB"
	case strings.HasPrefix(m, "PSK") || m == "BPSK" || m == "QPSK":
		return "PSK"
	case m == "FM": // v1.2.4: contest VHF
		return "FM"
	case strings.HasPrefix(m, "FT") || strings.HasPrefix(m, "JT") || strings.HasPrefix(m, "MSK") || strings.HasPrefix(m, "Q65") ||
		m == "DIGI" || m == "DG" || m == "DATA" || m == "MFSK" || m == "OLIVIA" || m == "JS8": // v1.2.4: FT8/FT4 (WW Digi, ARRL Digital, VHF)
		return "DIGI"
	}
	return "OTHER"
}

// banda dal valore in MHz (N1MM invia 3.5 / 7 / 14) o dal testo ADIF ("40M")
func normBand(s string) int {
	s = strings.ToUpper(strings.TrimSpace(s))
	if strings.HasSuffix(s, "M") {
		n, _ := strconv.Atoi(strings.TrimSuffix(s, "M"))
		switch n {
		case 160, 80, 40, 30, 20, 17, 15, 12, 10:
			return n
		case 6: // v1.2.4: VHF/UHF
			return 50
		case 4:
			return 70
		case 2:
			return 144
		}
		return 0
	}
	if strings.HasSuffix(s, "CM") { // 70CM, 23CM ...
		switch s {
		case "125CM":
			return 222
		case "70CM":
			return 432
		case "33CM":
			return 902
		case "23CM":
			return 1296
		case "13CM":
			return 2304
		}
		return 0
	}
	f, err := strconv.ParseFloat(s, 64)
	if err != nil {
		return 0
	}
	return bandFromKHz(f * 1000)
}

func bandFromKHz(k float64) int {
	switch {
	case k >= 1800 && k <= 2000:
		return 160
	case k >= 3400 && k <= 4000:
		return 80
	case k >= 6900 && k <= 7400:
		return 40
	case k >= 10100 && k <= 10150:
		return 30
	case k >= 14000 && k <= 14350:
		return 20
	case k >= 18068 && k <= 18168:
		return 17
	case k >= 21000 && k <= 21450:
		return 15
	case k >= 24890 && k <= 24990:
		return 12
	case k >= 28000 && k <= 29700:
		return 10
	// v1.2.4: bande VHF/UHF/microonde (contest VHF e a locator); il numero e' la frequenza in MHz
	case k >= 50000 && k <= 54000:
		return 50
	case k >= 69900 && k <= 71000:
		return 70
	case k >= 144000 && k <= 148000:
		return 144
	case k >= 219000 && k <= 225000:
		return 222
	case k >= 420000 && k <= 450000:
		return 432
	case k >= 902000 && k <= 928000:
		return 902
	case k >= 1240000 && k <= 1300000:
		return 1296
	case k >= 2300000 && k <= 2450000:
		return 2304
	case k >= 3300000 && k <= 3500000:
		return 3456
	case k >= 5650000 && k <= 5925000:
		return 5760
	case k >= 10000000 && k <= 10500000:
		return 10368
	}
	return 0
}

func bandFromFreq10Hz(s string) int { // N1MM rxfreq in decine di Hz
	n, err := strconv.ParseFloat(strings.TrimSpace(s), 64)
	if err != nil || n == 0 {
		return 0
	}
	return bandFromKHz(n / 100)
}

// ---------- N1MM UDP ----------

type n1mmContact struct {
	XMLName       xml.Name
	ID            string `xml:"ID"`
	Call          string `xml:"call"`
	Band          string `xml:"band"`
	RxFreq        string `xml:"rxfreq"`
	Mode          string `xml:"mode"`
	Rcv           string `xml:"rcv"`
	Exchange1     string `xml:"exchange1"`
	Section       string `xml:"section"`
	Qth           string `xml:"qth"`
	Misc          string `xml:"misctext"`
	Comment       string `xml:"comment"`
	Timestamp     string `xml:"timestamp"`
	ContestNr     string `xml:"contestnr"`
	ContestName   string `xml:"contestname"`
	MyCall        string `xml:"mycall"`
	Zone          string `xml:"zone"`          // v1.2: zona CQ/ITU calcolata da N1MM+ (contest mondiali)
	CountryPrefix string `xml:"countryprefix"` // v1.2: entita' DXCC calcolata da N1MM+
	GridSquare    string `xml:"gridsquare"`    // v1.2.4: locator ricevuto (contest VHF e a locator)
	// v1.2.3: DXLog.net (formato nativo: exch1..exch4, qsoid/guid, txfreq)
	Logger string `xml:"logger"`
	App    string `xml:"app"`
	Exch1  string `xml:"exch1"`
	Exch2  string `xml:"exch2"`
	Nr     string `xml:"nr"`
	QsoID  string `xml:"qsoid"`
	GUID   string `xml:"guid"`
	TxFreq string `xml:"txfreq"`
}

func handleUDP(b []byte) {
	var c n1mmContact
	if err := xml.Unmarshal(b, &c); err != nil {
		return
	}
	root := strings.ToLower(c.XMLName.Local)
	udpSeen(root)
	if root == "appinfo" || root == "contactinfo" || root == "contactreplace" {
		go setUDPContestNr(c.ContestNr)
		liveContest(c.ContestName, c.MyCall)
	}
	switch root {
	case "dynamicresults": // punteggio inviato da N1MM+ (Score): il tuo, per la Classifica online
		handleScore(b)
		return
	case "spot":
		handleSpot(b)
		return
	case "radioinfo":
		var r n1mmRadio
		if xml.Unmarshal(b, &r) == nil {
			liveRadio(r)
		}
		return
	}
	switch root {
	case "contactdelete":
		if c.ID != "" {
			st.del("n1mm-" + normID(c.ID))
			log.Printf("QSO cancellato: %s", c.Call)
		}
	case "contactinfo", "contactreplace":
		dx := isDXLog(c.Logger, c.App)
		if c.ID == "" { // DXLog.net, formato nativo
			c.ID = firstNonEmpty(c.GUID, c.QsoID)
		}
		if c.Exchange1 == "" {
			c.Exchange1 = c.Exch1
		}
		if c.Misc == "" {
			c.Misc = c.Exch2
		}
		if c.ID == "" || c.Call == "" {
			return
		}
		id := "n1mm-" + normID(c.ID)
		src := "N1MM"
		if dx {
			id, src = "dxlog-"+normID(c.ID), "DXLog"
		}
		p := pickByMode(c.ContestName, profileForContest(c.ContestName), c.Mode) // v1.2.3: DXLog.net, stesso nome per CW e SSB
		if p == nil {
			p = activeProfile()
		}
		if modeSplit(p.ID) { // v1.2.1: WAE CW, SSB e RTTY sono contest separati (N1MM+: WAEDC); v1.2.3: anche Oceania DX
			setLiveMode(c.Mode)
			p = waeByMode(p)
		}
		band := normBand(c.Band)
		if dx || band == 0 { // DXLog.net: la banda si ricava dalla frequenza (unita' riconosciuta da sola)
			if b := bandFromKHz(freqKHz(firstNonEmpty(c.RxFreq, c.TxFreq))); b != 0 {
				band = b
			}
		}
		if band == 0 {
			band = bandFromFreq10Hz(c.RxFreq)
		}
		if root == "contactinfo" {
			liveQSOBand(band)
		}
		ctry := p.ctryOf(c.Call, c.CountryPrefix)
		local := p.inCountry(c.Call) || p.prefixExtra(c.Call) != ""
		if !local && ctry == "" {
			st.del(id)
			return
		}
		cands := []string{c.Exchange1, c.Section, c.Rcv, c.Qth, c.Misc}
		if !local { // stazione di un altro paese: vale solo come paese DXCC
			cands = nil
		}
		if p.World != "" { // contest mondiali: prima la zona ricevuta (scambio), poi quella calcolata da N1MM+
			cands = append([]string{c.Exchange1, c.Zone}, c.Rcv, c.Misc)
			if strings.IndexFunc(c.Exchange1, func(r rune) bool { return r >= 'A' && r <= 'Z' || r >= 'a' && r <= 'z' }) >= 0 {
				cands = []string{c.Exchange1} // IARU: stazione HQ (ARI, DARC...): non e' una zona
			}
			if p.World == "dxcc" { // mappa DXCC: l'entita' calcolata da N1MM+
				cands = []string{c.CountryPrefix}
			}
		}
		if p.Grid > 0 { // v1.2.4: contest a locator: il locator ricevuto (campo GridSquare o scambio)
			cands = []string{c.GridSquare, c.Exchange1, c.Section, c.Rcv, c.Misc, c.Qth}
		}
		code := p.codeFor(c.Call, cands...)
		if p.WPX && ctry == "" { // v1.2.4: WPX / All Asian: la mappa colora il paese del prefisso
			ctry, _, _ = ctyLookup(c.Call)
		}
		if code == "" && p.World != "" && !(p.World == "itu" && c.Exchange1 != "" && strings.Trim(strings.ToUpper(c.Exchange1), "0123456789") != "") {
			code = p.worldCodeFromCall(c.Call) // tabella CTY
		}
		dxl := dx || dxlogActive()                       // v1.2.3: solo con DXLog.net in funzione
		if code == "" && local && dxl && p.World == "" { // v1.2.3: DXLog.net puo' mettere lo scambio in altri campi
			code = p.codeFor(c.Call, dxlogExchCands(b)...)
		}
		if code == "" && local && dxl && p.World == "" { // ... oppure non mandarlo: si legge dal log .dxn che DXLog sta scrivendo
			go dxnLiveFix(p, id, c.Call, firstNonEmpty(c.GUID, c.QsoID, c.ID), band, normMode(c.Mode))
		}
		if code == "" && ctry == "" {
			log.Printf("QSO %s (%s) senza %s riconosciuta (exch1=%q sect=%q rcv=%q)", c.Call, p.Title, p.UnitOne, c.Exchange1, c.Section, c.Rcv)
			st.del(id)
			return
		}
		chNew := local && code != "" && learnCallHistory(p, c.Call, code)
		st.put(QSO{ID: id, Pid: p.ID, Call: strings.ToUpper(c.Call), Band: band, Mode: normMode(c.Mode), Prov: code, Ctry: ctry, Zone: p.zoneOf(c.Call, c.Zone), Time: c.Timestamp, Src: src, MyCall: strings.ToUpper(c.MyCall), ChNew: chNew})
		st.mu.Lock()
		st.lastUDP = time.Now().UnixMilli()
		st.mu.Unlock()
		log.Printf("QSO %s [%s] %s %dm %s -> %s%s", root, p.ID, c.Call, band, normMode(c.Mode), code, map[bool]string{true: " · DXCC " + ctry, false: ""}[ctry != ""])
	}
}

func udpLoop(port int) {
	if err := startUDP(port); err != nil {
		log.Printf("ERRORE: non riesco ad ascoltare la porta UDP %d: %v", port, err)
	}
}

// ---------- ADIF import ----------

var reTag = regexp.MustCompile(`(?i)<(\w+):(\d+)(?::\w)?>`)

// QSO del file gia' presenti nella mappa durante l'ultimo import (protetto da st.mu)
var lastImportDup int

func importADIF(data string, p *Profile) (int, int) {
	if i := strings.Index(strings.ToLower(data), "<eoh>"); i >= 0 {
		data = data[i+5:]
	}
	added, skipped := 0, 0
	recs := regexp.MustCompile(`(?i)<eor>`).Split(data, -1)
	st.mu.Lock()
	defer st.mu.Unlock()
	lastImportDup = 0
	for _, rec := range recs {
		f := map[string]string{}
		for _, m := range reTag.FindAllStringSubmatchIndex(rec, -1) {
			name := strings.ToUpper(rec[m[2]:m[3]])
			ln, _ := strconv.Atoi(rec[m[4]:m[5]])
			end := m[1] + ln
			if end > len(rec) {
				end = len(rec)
			}
			f[name] = rec[m[1]:end]
		}
		call := strings.ToUpper(strings.TrimSpace(f["CALL"]))
		if call == "" {
			continue
		}
		ctry := p.ctryOf(call, "")
		local := p.inCountry(call) || p.prefixExtra(call) != ""
		if !local && ctry == "" {
			skipped++
			continue
		}
		code := ""
		if local {
			code = p.codeFor(call, f["SRX_STRING"], f["APP_N1MM_EXCHANGE1"], f["SRX"], f["STATE"], f["ARRL_SECT"], f["CNTY"])
		}
		if p.Grid > 0 { // v1.2.4: locator
			code = p.codeFor(call, f["GRIDSQUARE"], f["SRX_STRING"], f["APP_N1MM_EXCHANGE1"])
		}
		if p.WPX && ctry == "" {
			ctry, _, _ = ctyLookup(call)
		}
		if p.World == "cq" {
			code = p.codeFor(call, f["SRX_STRING"], f["APP_N1MM_EXCHANGE1"], f["CQZ"])
		} else if p.World == "itu" {
			code = p.codeFor(call, f["SRX_STRING"], f["APP_N1MM_EXCHANGE1"], f["ITUZ"])
		} else if p.World == "dxcc" {
			code = ""
		}
		if code == "" && p.World != "" {
			code = p.worldCodeFromCall(call)
		}
		if code == "" && ctry == "" {
			skipped++
			continue
		}
		band := normBand(f["BAND"])
		if band == 0 {
			if fr, err := strconv.ParseFloat(f["FREQ"], 64); err == nil {
				band = normBand(fmt.Sprintf("%f", fr))
			}
		}
		mode := normMode(f["MODE"])
		if mode == "OTHER" && strings.ToUpper(f["SUBMODE"]) != "" {
			mode = normMode(f["SUBMODE"])
		}
		id := fmt.Sprintf("adif-%s-%s-%s-%s-%d-%s", p.ID, call, f["QSO_DATE"], f["TIME_ON"], band, mode)
		if _, ok := st.qsos[id]; !ok {
			added++
		} else {
			lastImportDup++
		}
		st.qsos[id] = QSO{ID: id, Pid: p.ID, Call: call, Band: band, Mode: mode, Prov: code, Ctry: ctry, Zone: p.zoneOf(call, f["CQZ"]), Time: adifTime(f["QSO_DATE"], f["TIME_ON"]), Src: "ADIF",
			MyCall: strings.ToUpper(strings.TrimSpace(firstNonEmpty(f["STATION_CALLSIGN"], f["OPERATOR"])))}
	}
	st.saveLocked()
	return added, skipped
}

func adifTime(d, t string) string {
	if len(d) != 8 {
		return d + " " + t
	}
	t = (t + "000000")[:6]
	return d[:4] + "-" + d[4:6] + "-" + d[6:] + " " + t[:2] + ":" + t[2:4] + ":" + t[4:]
}

// ---------- HTTP ----------

func openBrowser(url string) {
	var cmd *exec.Cmd
	switch runtime.GOOS {
	case "windows":
		cmd = exec.Command("rundll32", "url.dll,FileProtocolHandler", url)
	case "darwin":
		cmd = exec.Command("open", url)
	default:
		cmd = exec.Command("xdg-open", url)
	}
	cmd.Start()
}

func main() {
	udpPort := flag.Int("udp", 0, "porta UDP di N1MM+ (0 = quella salvata, predefinita 12060)")
	httpPort := flag.Int("http", 8073, "porta della pagina web locale")
	noBrowser := flag.Bool("nobrowser", false, "non aprire il browser")
	cmdPort := flag.Int("n1mmport", 13064, "porta UDP di N1MM+ per i comandi (QSY)")
	flag.Parse()
	n1mmCmdPort = *cmdPort

	exe, _ := os.Executable()
	dir := dataDir(filepath.Dir(exe)) // cartella dell'exe, oppure %LOCALAPPDATA%\\HamContestMap se non scrivibile
	appDir = dir
	migrateV10(dir)
	loadProfiles()
	st.file = filepath.Join(dir, appFile+"_qso.json")
	st.load()
	st.ver = time.Now().UnixNano()
	// all'avvio, senza dati da N1MM+, riprende il contest dell'ultimo QSO ricevuto
	lastT := ""
	for _, q := range st.qsos {
		if q.Time >= lastT && profByID[q.Pid] != nil {
			lastT, lastAuto = q.Time, q.Pid
		}
	}

	setConsoleTitle(appName)
	logPath := filepath.Join(dir, appFile+".log")
	if fi, err := os.Stat(logPath); err == nil && fi.Size() > 2<<20 {
		os.Remove(logPath)
	}
	if lf, err := os.OpenFile(logPath, os.O_CREATE|os.O_APPEND|os.O_WRONLY, 0644); err == nil {
		log.SetOutput(io.MultiWriter(lf, os.Stderr))
	}
	log.Printf("=== %s avviato === QSO in memoria: %d", appName, len(st.qsos))
	if *udpPort == 0 {
		*udpPort = savedUDPPort(dir)
	}

	mux := http.NewServeMux()
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		b, _ := webFS.ReadFile("web/index.html")
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		w.Header().Set("Cache-Control", "no-store")
		w.Write(b)
	})
	mux.HandleFunc("/icon.png", func(w http.ResponseWriter, r *http.Request) {
		b, _ := webFS.ReadFile("web/icon.png")
		w.Header().Set("Content-Type", "image/png")
		w.Write(b)
	})
	// caratteri dell'interfaccia (inclusi nel programma: funzionano anche senza internet)
	mux.HandleFunc("/fonts/", func(w http.ResponseWriter, r *http.Request) {
		name := path.Base(r.URL.Path)
		ctype := map[string]string{".woff2": "font/woff2", ".ttf": "font/ttf"}[path.Ext(name)]
		if ctype == "" {
			http.NotFound(w, r)
			return
		}
		b, err := webFS.ReadFile("web/fonts/" + name)
		if err != nil {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", ctype)
		w.Header().Set("Cache-Control", "max-age=31536000")
		w.Write(b)
	})
	mux.HandleFunc("/api/qsos", func(w http.ResponseWriter, r *http.Request) {
		st.mu.Lock()
		list := make([]QSO, 0, len(st.qsos))
		for _, q := range st.qsos {
			list = append(list, q)
		}
		v := st.ver
		st.mu.Unlock()
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]any{"ver": v, "qsos": list})
	})
	mux.HandleFunc("/api/ver", func(w http.ResponseWriter, r *http.Request) {
		st.mu.Lock()
		v, last := st.ver, st.lastUDP
		st.mu.Unlock()
		w.Header().Set("Content-Type", "application/json")
		w.Header().Set("Cache-Control", "no-store")
		fmt.Fprintf(w, `{"ver":"%d","last":%d,"now":%d,"build":"%s"}`, v, last, time.Now().UnixMilli(), buildID)
	})
	mux.HandleFunc("/api/adif", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			http.Error(w, "POST", 405)
			return
		}
		b, err := io.ReadAll(io.LimitReader(r.Body, 300<<20))
		if err != nil {
			http.Error(w, err.Error(), 400)
			return
		}
		var a, s int
		p := getProfile(r.URL.Query().Get("pid"))
		kind := "ADIF"
		if looksCabrillo(string(b)) {
			kind = "Cabrillo"
			a, s = importCabrillo(string(b), p)
		} else {
			a, s = importADIF(string(b), p)
		}
		st.mu.Lock()
		dup := lastImportDup
		st.mu.Unlock()
		log.Printf("Import "+kind+" [%s]: %d QSO aggiunti, %d gia' presenti, %d scartati (fuori paese o senza %s)", p.ID, a, dup, s, p.UnitOne)
		json.NewEncoder(w).Encode(map[string]any{"added": a, "skipped": s, "dup": dup, "kind": kind})
	})
	registerN1MMHandlers(mux)
	registerSetupHandlers(mux)
	setFile := filepath.Join(dir, appFile+"_settings.json")
	mux.HandleFunc("/api/settings", func(w http.ResponseWriter, r *http.Request) {
		if r.Method == http.MethodPost {
			b, err := io.ReadAll(io.LimitReader(r.Body, 1<<20))
			if err == nil && json.Valid(b) {
				writeFileAtomic(setFile, b)
			}
			fmt.Fprint(w, "ok")
			return
		}
		b, err := os.ReadFile(setFile)
		if err != nil || !json.Valid(b) {
			b = []byte("{}")
		}
		w.Header().Set("Content-Type", "application/json")
		w.Write(b)
	})
	mux.HandleFunc("/api/quit", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			http.Error(w, "POST", 405)
			return
		}
		fmt.Fprint(w, "ok")
		log.Printf("Uscita richiesta dal pulsante Esci")
		go func() {
			time.Sleep(300 * time.Millisecond)
			if appWin != nil && appWin.Process != nil {
				appWin.Process.Kill()
			}
			os.Exit(0)
		}()
	})
	registerSpotHandlers(mux)
	registerPropHandlers(mux)
	registerCategoryHandlers(mux)
	registerUDPStatus(mux)
	registerAssistHandlers(mux, dir)
	registerLiveHandlers(mux)
	registerCHAutoHandlers(mux)
	registerCOSHandlers(mux)
	registerPhoneHandlers(mux, dir)
	mux.HandleFunc("/api/clear", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			http.Error(w, "POST", 405)
			return
		}
		pid := r.URL.Query().Get("pid")
		st.mu.Lock()
		for k, q := range st.qsos {
			if pid == "" || q.Pid == pid {
				delete(st.qsos, k)
			}
		}
		st.saveLocked()
		st.mu.Unlock()
		log.Printf("Mappa azzerata (%s)", pid)
		fmt.Fprint(w, "ok")
	})

	// porta della pagina: se la 8073 e' di un altro programma usa la successiva libera
	var ln net.Listener
	var url string
	for p := *httpPort; p < *httpPort+20; p++ {
		url = fmt.Sprintf("http://127.0.0.1:%d/", p)
		l, err := net.Listen("tcp", fmt.Sprintf("127.0.0.1:%d", p))
		if err == nil {
			ln = l
			if p != *httpPort {
				log.Printf("Porta %d usata da un altro programma: uso la %d", *httpPort, p)
			}
			break
		}
		if !isOurApp(url) {
			continue
		}
		var took bool
		ln, took = takeOverOldInstance(url, p)
		if !took {
			log.Printf("Porta %d occupata: il programma e' gia' aperto, riapro la sua finestra.", p)
			openAppWindow(url)
			return
		}
		log.Printf("Versione precedente chiusa, avvio questa versione (%s)", buildID)
		break
	}
	if ln == nil {
		log.Fatalf("Nessuna porta libera tra %d e %d", *httpPort, *httpPort+19)
	}
	// solo la copia che resta aperta ascolta N1MM+ e lavora sulla call history
	go callHistLoop()
	phoneStart() // vista smartphone, se attivata
	go chAutoLoop()
	go categoryLoop()
	go udpLoop(*udpPort)
	if savedLogger() == "dxlog" { // v1.2.3: porta degli spot di DXLog.net
		go setLogger("dxlog")
	}
	go func() { log.Fatal(http.Serve(ln, trackPage(localOnly(mux)))) }()
	log.Printf("Mappa: %s", url)
	if *noBrowser {
		select {}
	}
	appWin = openAppWindow(url)
	if appWin == nil {
		select {} // browser normale: si chiude con il tasto Esci
	}
	started := time.Now()
	appWin.Wait()
	if time.Since(started) < 15*time.Second {
		waitPageClosed()
	}
	time.Sleep(800 * time.Millisecond) // lascia arrivare l'ultimo salvataggio di finestra e riquadri
	log.Printf("Finestra chiusa: programma terminato")
	os.Exit(0)
}

func readBody(r *http.Request) ([]byte, error) {
	return io.ReadAll(io.LimitReader(r.Body, 300<<20))
}

var appDir string

// primo avvio della v1.1 accanto alla v1.0: riprende QSO, impostazioni e call history
func migrateV10(dir string) {
	pairs := [][2]string{
		{"Contest4080Map_qso.json", appFile + "_qso.json"},
		{"Contest4080Map_settings.json", appFile + "_settings.json"},
		{"Contest4080Map_callhistory.txt", appFile + "_callhistory_it.txt"},
	}
	for _, p := range pairs {
		old, nw := filepath.Join(dir, p[0]), filepath.Join(dir, p[1])
		if fileExists(old) && !fileExists(nw) {
			if b, err := os.ReadFile(old); err == nil && os.WriteFile(nw, b, 0644) == nil {
				log.Printf("Ripreso dalla v1.0: %s -> %s", p[0], p[1])
			}
		}
	}
}

func firstNonEmpty(v ...string) string {
	for _, x := range v {
		if strings.TrimSpace(x) != "" {
			return x
		}
	}
	return ""
}
