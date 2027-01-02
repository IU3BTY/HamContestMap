package main

// Aiuti per la configurazione: porta UDP modificabile, diagnosi automatica,
// lettura delle impostazioni di N1MM+, testo di diagnostica da copiare,
// avviso di nuova versione (GitHub Releases) e traduzioni da file JSON.

import (
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net"
	"net/http"
	"os"
	"path/filepath"
	"runtime"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"
)

// versione e repository GitHub: la compilazione automatica di GitHub li imposta con -ldflags
var appVersion = "1.2.5"
var githubRepo = "iu3bty/HamContestMap" // repository GitHub per l'avviso di nuova versione (vuoto = spento)

// ---------- ascolto UDP riavviabile ----------

type udpPkt struct {
	T    int64  `json:"t"`
	Type string `json:"type"`
	From string `json:"from"`
}

var (
	udpMu    sync.Mutex
	udpConn  *net.UDPConn
	udpGen   int
	lastFrom string
	recent   []udpPkt
	portFile string
)

func savedUDPPort(dir string) int {
	portFile = filepath.Join(dir, appFile+"_udpport.txt")
	cosDebugDir = dir
	if b, err := os.ReadFile(portFile); err == nil {
		if p, err := strconv.Atoi(strings.TrimSpace(string(b))); err == nil && p > 0 && p < 65536 {
			return p
		}
	}
	return 12060
}

// apre (o riapre) la porta UDP di ascolto.
// Stessa porta gia' in ascolto: non fa nulla (nessun pacchetto perso durante il contest).
// Porta nuova: apre prima la nuova e solo se riesce chiude la vecchia, cosi' un errore non lascia senza ascolto.
func startUDP(port int) error {
	udpMu.Lock()
	same := udpConn != nil && udpConn.LocalAddr().(*net.UDPAddr).Port == port
	udpMu.Unlock()
	if same {
		return nil
	}
	conn, err := net.ListenUDP("udp4", &net.UDPAddr{IP: net.IPv4zero, Port: port})
	if err != nil {
		udpMu.Lock()
		still := udpConn != nil
		udpMu.Unlock()
		if !still { // nessun ascolto attivo: mostra l'errore sulla porta richiesta
			us.mu.Lock()
			us.Port, us.Listening, us.Err = port, false, err.Error()
			us.mu.Unlock()
		}
		return err
	}
	conn.SetReadBuffer(8 << 20) // coda grande: N1MM+ puo' rimandare tutto il log a raffica
	udpMu.Lock()
	if udpConn != nil {
		udpConn.Close()
	}
	udpGen++
	gen := udpGen
	us.mu.Lock()
	us.Port, us.Err = port, ""
	us.mu.Unlock()
	udpConn = conn
	udpMu.Unlock()
	us.mu.Lock()
	us.Listening = true
	us.mu.Unlock()
	log.Printf("In ascolto UDP sulla porta %d (N1MM+ Broadcast Data -> Contacts)", port)
	go func() {
		buf := make([]byte, 65535)
		for {
			n, from, err := conn.ReadFromUDP(buf)
			if err != nil {
				udpMu.Lock()
				stop := gen != udpGen
				udpMu.Unlock()
				if stop {
					return
				}
				continue
			}
			b := sanitizeXML(append([]byte(nil), buf[:n]...)) // v1.2.3: anche pacchetti .NET (DXLog.net)
			noteSender(b, from)
			handleUDP(b)
		}
	}()
	return nil
}

// porta scelta dall'utente ma non ancora confermata da N1MM+: si memorizza solo quando
// su quella porta arriva davvero un dato (connessione UDP stabilita); altrimenti al
// prossimo avvio resta la porta di prima (12060 se non e' mai stata cambiata)
var pendingPort int

func confirmPendingPort() {
	us.mu.Lock()
	cur := us.Port
	us.mu.Unlock()
	udpMu.Lock()
	p := pendingPort
	if p != 0 && p == cur {
		pendingPort = 0
	}
	udpMu.Unlock()
	if p != 0 && p == cur && portFile != "" {
		if writeFileAtomic(portFile, []byte(strconv.Itoa(p))) == nil {
			log.Printf("Porta UDP %d confermata (dati ricevuti da N1MM+): memorizzata", p)
		}
	}
}

func noteSender(b []byte, from *net.UDPAddr) {
	confirmPendingPort()
	noteLogger(b)
	kind := "?"
	s := string(b)
	if i := strings.Index(s, "<"); i >= 0 {
		s = s[i:]
		if strings.HasPrefix(s, "<?xml") {
			if j := strings.Index(s, "?>"); j >= 0 {
				s = strings.TrimLeft(s[j+2:], " \r\n\t")
			}
		}
		if strings.HasPrefix(s, "<") {
			e := strings.IndexAny(s, " >/\r\n")
			if e > 1 {
				kind = strings.ToLower(s[1:e])
			}
		}
	}
	f := ""
	if from != nil {
		f = from.IP.String()
	}
	noteSample(kind, b)
	udpMu.Lock()
	lastFrom = f
	recent = append(recent, udpPkt{T: time.Now().UnixMilli(), Type: kind, From: f})
	if len(recent) > 12 {
		recent = recent[len(recent)-12:]
	}
	udpMu.Unlock()
}

// una porta UDP e' libera? (la porta in uso da questo programma conta come libera)
func udpFree(port int) bool {
	us.mu.Lock()
	mine := us.Listening && us.Port == port
	us.mu.Unlock()
	if mine {
		return true
	}
	c, err := net.ListenUDP("udp4", &net.UDPAddr{IP: net.IPv4zero, Port: port})
	if err != nil {
		return false
	}
	c.Close()
	return true
}

func suggestPort(from int) int {
	for p := from + 1; p < from+40; p++ {
		if udpFree(p) {
			return p
		}
	}
	return 0
}

func localIPs() []string {
	out := []string{"127.0.0.1"}
	addrs, _ := net.InterfaceAddrs()
	for _, a := range addrs {
		if n, ok := a.(*net.IPNet); ok && n.IP.To4() != nil && !n.IP.IsLoopback() {
			out = append(out, n.IP.String())
		}
	}
	return out
}

// ---------- impostazioni di N1MM+ (N1MM Logger.ini) ----------
// [ExternalBroadcast]: IsBroadcastContact=True, BroadcastContactAddr=127.0.0.1:12060 (uno o piu' indirizzi
// separati da spazi), idem Radio, Spots, AppInfo (indirizzo BroadcastAppAddr).
// [Configurer]: Call History Lookup=True.

type n1mmType struct {
	Name string `json:"name"` // Contacts | Radio | Spots
	On   string `json:"on"`   // on | off | ?
	Addr string `json:"addr"`
	Ours string `json:"ours"` // ok | no | ?
}

type n1mmIni struct {
	Found    bool              `json:"found"`
	Path     string            `json:"path"`
	Flags    map[string]bool   `json:"flags"`
	Addrs    map[string]string `json:"addrs"`
	Types    []n1mmType        `json:"types"`
	CHLookup string            `json:"chLookup"` // on | off | ?
	Running  bool              `json:"running"`  // N1MM+ aperto su questo PC
	Contact  string            `json:"contact"`  // "on" | "off" | "?"
	Targets  []string          `json:"targets"`  // indirizzi del broadcast Contacts
	PortOK   string            `json:"portOK"`   // "ok" | "no" | "?"
	IPOK     string            `json:"ipOK"`     // "ok" | "no" | "?"
}

// tipi di broadcast che servono a questo programma: nome, flag, chiave dell'indirizzo
var n1mmBroadcasts = []struct{ Name, Flag, Addr string }{
	{"Contacts", "IsBroadcastContact", "BroadcastContactAddr"},
	{"Radio", "IsBroadcastRadio", "BroadcastRadioAddr"},
	{"Spots", "IsBroadcastSpots", "BroadcastSpotsAddr"},
	{"Score", "IsBroadcastScore", "BroadcastScoreAddr"}, // il tuo punteggio, per la Classifica online
	{"AppInfo", "IsBroadcastAppInfo", "BroadcastAppAddr"},
}

func n1mmIniPath() string {
	if d := n1mmUserFolder(); d != "" {
		if p := filepath.Join(d, "N1MM Logger.ini"); fileExists(p) {
			return p
		}
	}
	for _, d := range n1mmUserDirs() {
		if p := filepath.Join(d, "N1MM Logger.ini"); fileExists(p) {
			return p
		}
	}
	return ""
}

// l'indirizzo (uno o piu') arriva a questo programma sulla porta indicata?
func addrHasOurs(v string, port int, mine map[string]bool) bool {
	for _, t := range strings.Fields(strings.ReplaceAll(v, ",", " ")) {
		host, p, err := net.SplitHostPort(t)
		if err != nil {
			continue
		}
		pn, _ := strconv.Atoi(p)
		if pn == port && (mine[host] || host == "255.255.255.255" || strings.HasSuffix(host, ".255") || strings.EqualFold(host, "localhost")) {
			return true
		}
	}
	return false
}

func readN1MMIni(port int) n1mmIni {
	r := n1mmIni{Flags: map[string]bool{}, Addrs: map[string]string{}, Contact: "?", PortOK: "?", IPOK: "?", CHLookup: "?", Running: n1mmRunning()}
	path := n1mmIniPath()
	if path == "" {
		return r
	}
	b, err := os.ReadFile(path)
	if err != nil {
		return r
	}
	r.Found, r.Path = true, path
	sec := ""
	vals := map[string]string{} // chiave minuscola -> valore, sezione ExternalBroadcast
	for _, ln := range strings.Split(strings.TrimPrefix(string(b), "\ufeff"), "\n") {
		ln = strings.TrimSpace(ln)
		if strings.HasPrefix(ln, "[") && strings.HasSuffix(ln, "]") {
			sec = strings.ToLower(strings.Trim(ln, "[]"))
			continue
		}
		k, v, ok := strings.Cut(ln, "=")
		if !ok {
			continue
		}
		k, v = strings.TrimSpace(k), strings.TrimSpace(v)
		switch sec {
		case "externalbroadcast":
			vals[strings.ToLower(k)] = v
			if strings.HasPrefix(strings.ToLower(k), "isbroadcast") {
				r.Flags[k[len("IsBroadcast"):]] = strings.EqualFold(v, "true")
			} else if strings.Contains(v, ":") {
				r.Addrs[k] = v
			}
		case "configurer":
			if strings.EqualFold(k, "Call History Lookup") {
				if strings.EqualFold(v, "true") {
					r.CHLookup = "on"
				} else {
					r.CHLookup = "off"
				}
			}
		}
	}
	if r.CHLookup == "?" { // v1.2.3: N1MM+ non scrive la riga quando l'opzione e' spenta
		r.CHLookup = "off"
	}
	mine := map[string]bool{}
	for _, ip := range localIPs() {
		mine[ip] = true
	}
	for _, bt := range n1mmBroadcasts {
		t := n1mmType{Name: bt.Name, On: "?", Ours: "?"}
		if v, ok := vals[strings.ToLower(bt.Flag)]; ok {
			t.On = map[bool]string{true: "on", false: "off"}[strings.EqualFold(v, "true")]
		} else if len(vals) > 0 {
			t.On = "off" // sezione presente ma opzione mai attivata
		}
		if v, ok := vals[strings.ToLower(bt.Addr)]; ok {
			t.Addr = v
			t.Ours = map[bool]string{true: "ok", false: "no"}[addrHasOurs(v, port, mine)]
		} else if len(vals) > 0 {
			t.Ours = "no"
		}
		if bt.Name == "AppInfo" {
			r.Types = append(r.Types, t) // facoltativo: non entra nei controlli principali
			continue
		}
		r.Types = append(r.Types, t)
	}
	// campi riassuntivi sul broadcast dei QSO (Contacts)
	c := r.Types[0]
	if len(vals) > 0 {
		r.Contact = c.On
		if r.Contact == "?" {
			r.Contact = "off"
		}
	}
	for _, t := range strings.Fields(strings.ReplaceAll(c.Addr, ",", " ")) {
		r.Targets = append(r.Targets, t)
	}
	if len(r.Targets) > 0 {
		r.PortOK, r.IPOK = "no", "?"
		for _, t := range r.Targets {
			if _, p, err := net.SplitHostPort(t); err == nil && p == strconv.Itoa(port) {
				r.PortOK = "ok"
			}
		}
		if r.PortOK == "ok" {
			r.IPOK = map[bool]string{true: "ok", false: "no"}[c.Ours == "ok"]
		}
	}
	return r
}

// ---------- "Configura N1MM+ per me": scrive le impostazioni giuste in N1MM Logger.ini ----------
// Solo con N1MM+ chiuso (N1MM+ riscrive il file quando si chiude). Copia di sicurezza accanto al file,
// tutte le altre righe restano identiche (stessi a capo, stessa codifica).

type iniEdit struct {
	sec, key, val string
	addr          bool // val e' un indirizzo da aggiungere a quelli esistenti
}

func configureN1MM(port int) (backup string, changed []string, err error) {
	path := n1mmIniPath()
	if path == "" {
		return "", nil, fmt.Errorf("notfound")
	}
	if n1mmRunning() {
		return "", nil, fmt.Errorf("running")
	}
	raw, err := os.ReadFile(path)
	if err != nil {
		return "", nil, err
	}
	text := string(raw)
	bom := strings.HasPrefix(text, "\ufeff")
	text = strings.TrimPrefix(text, "\ufeff")
	eol := "\n"
	if strings.Contains(text, "\r\n") {
		eol = "\r\n"
	}
	lines := strings.Split(strings.ReplaceAll(text, "\r\n", "\n"), "\n")
	addr := "127.0.0.1:" + strconv.Itoa(port)
	mine := map[string]bool{}
	for _, ip := range localIPs() {
		mine[ip] = true
	}
	edits := []iniEdit{}
	for _, bt := range n1mmBroadcasts {
		edits = append(edits, iniEdit{"ExternalBroadcast", bt.Flag, "True", false}, iniEdit{"ExternalBroadcast", bt.Addr, addr, true})
	}
	edits = append(edits, iniEdit{"Configurer", "Call History Lookup", "True", false})
	done := make([]bool, len(edits))
	sec := ""
	lastKey := map[string]int{} // sezione (minuscola) -> indice dell'ultima riga chiave=valore
	secLine := map[string]int{}
	for i, ln := range lines {
		t := strings.TrimSpace(ln)
		if strings.HasPrefix(t, "[") && strings.HasSuffix(t, "]") {
			sec = strings.ToLower(strings.Trim(t, "[]"))
			secLine[sec] = i
			continue
		}
		k, v, ok := strings.Cut(t, "=")
		if !ok {
			continue
		}
		lastKey[sec] = i
		k, v = strings.TrimSpace(k), strings.TrimSpace(v)
		for j, ed := range edits {
			if done[j] || sec != strings.ToLower(ed.sec) || !strings.EqualFold(k, ed.key) {
				continue
			}
			done[j] = true
			nv := v
			if ed.addr {
				if !addrHasOurs(v, port, mine) {
					if strings.TrimSpace(v) == "" {
						nv = ed.val
					} else {
						nv = v + " " + ed.val
					}
				}
			} else if !strings.EqualFold(v, ed.val) {
				nv = ed.val
			}
			if nv != v {
				lines[i] = k + "=" + nv
				changed = append(changed, ed.key)
			}
		}
	}
	// chiavi mancanti: in fondo alla loro sezione (o in una sezione nuova in fondo al file)
	type ins struct {
		at   int
		text string
	}
	var inserts []ins
	var newSecs []string
	newSecBody := map[string][]string{}
	for j, ed := range edits {
		if done[j] {
			continue
		}
		s := strings.ToLower(ed.sec)
		line := ed.key + "=" + ed.val
		changed = append(changed, ed.key)
		if at, ok := lastKey[s]; ok {
			inserts = append(inserts, ins{at, line})
		} else if at, ok := secLine[s]; ok {
			inserts = append(inserts, ins{at, line})
		} else {
			if _, ok := newSecBody[ed.sec]; !ok {
				newSecs = append(newSecs, ed.sec)
			}
			newSecBody[ed.sec] = append(newSecBody[ed.sec], line)
		}
	}
	if len(changed) == 0 {
		return "", nil, nil
	}
	sort.SliceStable(inserts, func(a, b int) bool { return inserts[a].at > inserts[b].at })
	for k := 0; k < len(inserts); {
		// stesse posizioni: mantieni l'ordine originale delle chiavi
		at := inserts[k].at
		var group []string
		for k < len(inserts) && inserts[k].at == at {
			group = append(group, inserts[k].text)
			k++
		}
		tail := append([]string{}, lines[at+1:]...)
		lines = append(append(lines[:at+1], group...), tail...)
	}
	for _, s := range newSecs {
		for len(lines) > 0 && strings.TrimSpace(lines[len(lines)-1]) == "" {
			lines = lines[:len(lines)-1]
		}
		lines = append(lines, "", "["+s+"]")
		lines = append(lines, newSecBody[s]...)
		lines = append(lines, "")
	}
	out := strings.Join(lines, eol)
	if bom {
		out = "\ufeff" + out
	}
	backup = path + ".hcm-" + time.Now().Format("20060102-150405") + ".bak"
	if err := os.WriteFile(backup, raw, 0644); err != nil {
		return "", nil, err
	}
	tmp := path + ".hcm-tmp"
	if err := os.WriteFile(tmp, []byte(out), 0644); err != nil {
		return "", nil, err
	}
	if err := os.Rename(tmp, path); err != nil {
		os.Remove(tmp)
		return "", nil, err
	}
	log.Printf("N1MM+ configurato: %s (copia di sicurezza %s), modificati: %s", path, filepath.Base(backup), strings.Join(changed, ", "))
	return backup, changed, nil
}

// ---------- cartella del programma e porta della pagina ----------

var (
	envTemp     bool   // avviato dall'interno di uno zip / cartella temporanea
	envFallback string // cartella dati alternativa (quella dell'exe non e' scrivibile)
	envExeDir   string
)

func inTempDir(dir string) bool {
	if os.Getenv("HCM_TESTTEMP") == "1" {
		return true
	}
	if runtime.GOOS != "windows" {
		return false
	}
	d := strings.ToLower(filepath.Clean(dir)) + `\`
	t := strings.ToLower(filepath.Clean(os.TempDir())) + `\`
	return strings.HasPrefix(d, t) || strings.Contains(d, `\appdata\local\temp\`) || strings.Contains(d, `.zip\`)
}

func canWrite(dir string) bool {
	if os.Getenv("HCM_TESTRO") == "1" {
		return false
	}
	f, err := os.CreateTemp(dir, ".hcm-write-test-*")
	if err != nil {
		return false
	}
	name := f.Name()
	f.Close()
	os.Remove(name)
	return true
}

// sceglie la cartella dei dati: quella dell'exe, oppure (se non scrivibile) %LOCALAPPDATA%\HamContestMap
func dataDir(exeDir string) string {
	envExeDir = exeDir
	envTemp = inTempDir(exeDir)
	if canWrite(exeDir) {
		return exeDir
	}
	base := os.Getenv("LOCALAPPDATA")
	if base == "" {
		base, _ = os.UserConfigDir()
	}
	if base == "" {
		return exeDir
	}
	alt := filepath.Join(base, "HamContestMap")
	if err := os.MkdirAll(alt, 0755); err != nil {
		return exeDir
	}
	envFallback = alt
	return alt
}

// sulla porta risponde davvero Ham Contest Map (questa o un'altra versione)?
func isOurApp(base string) bool {
	cl := &http.Client{Timeout: 2 * time.Second}
	r, err := cl.Get(base + "api/ver")
	if err != nil {
		return false
	}
	defer r.Body.Close()
	if r.StatusCode != 200 {
		return false
	}
	var v struct {
		Build string `json:"build"`
	}
	if json.NewDecoder(io.LimitReader(r.Body, 1<<16)).Decode(&v) != nil {
		return false
	}
	return v.Build != ""
}

// ---------- diagnosi ----------

type diagIssue struct {
	Code string `json:"code"` // busy | iniOff | iniPort | iniIP | noContact | remote
	Arg  string `json:"arg"`
	Arg2 string `json:"arg2"`
}

func diagnose() map[string]any {
	us.mu.Lock()
	port, listening, uerr := us.Port, us.Listening, us.Err
	counts := map[string]int{}
	for k, v := range us.Counts {
		counts[k] = v
	}
	lastMs := us.LastMs
	us.mu.Unlock()
	udpMu.Lock()
	from := lastFrom
	rec := append([]udpPkt(nil), recent...)
	udpMu.Unlock()
	ini := readN1MMIni(port)
	loggerSeen.Lock()
	lg, lgAt := loggerSeen.name, loggerSeen.at
	loggerSeen.Unlock()
	var issues []diagIssue
	if envTemp {
		issues = append(issues, diagIssue{Code: "temp", Arg: envExeDir})
	}
	if !listening {
		issues = append(issues, diagIssue{Code: "busy", Arg: strconv.Itoa(port), Arg2: strconv.Itoa(suggestPort(port))})
	}
	if ini.Found {
		if ini.Contact == "off" {
			issues = append(issues, diagIssue{Code: "iniOff"})
		}
		if ini.PortOK == "no" {
			issues = append(issues, diagIssue{Code: "iniPort", Arg: strings.Join(ini.Targets, " "), Arg2: strconv.Itoa(port)})
		} else if ini.IPOK == "no" {
			issues = append(issues, diagIssue{Code: "iniIP", Arg: strings.Join(ini.Targets, " "), Arg2: strings.Join(localIPs(), " ")})
		}
		for _, t := range ini.Types[1:4] { // Radio, Spots, Score
			if t.On == "off" {
				issues = append(issues, diagIssue{Code: "typeOff", Arg: t.Name})
			} else if t.Ours == "no" {
				issues = append(issues, diagIssue{Code: "typeAddr", Arg: t.Name, Arg2: strconv.Itoa(port)})
			}
		}
		if ini.CHLookup == "off" {
			issues = append(issues, diagIssue{Code: "chOff"})
		}
	}
	if lastMs > 0 && counts["contactinfo"] == 0 && counts["contactreplace"] == 0 {
		issues = append(issues, diagIssue{Code: "noContact"})
	}
	if from != "" && from != "127.0.0.1" {
		issues = append(issues, diagIssue{Code: "remote", Arg: from})
	}
	return map[string]any{
		"version": appVersion, "build": buildID, "os": runtime.GOOS + "/" + runtime.GOARCH,
		"port": port, "listening": listening, "err": uerr, "counts": counts, "lastMs": lastMs,
		"now": time.Now().UnixMilli(), "from": from, "recent": rec, "ini": ini, "ips": localIPs(),
		"issues": issues, "repo": githubRepo, "temp": envTemp, "fallback": envFallback, "exeDir": envExeDir,
		"dxlog": readDXLogCfg(port), "logger": lg, "loggerAt": lgAt, "dxspot": dxSpotState(), "loggerSel": savedLogger(),
	}
}

func tailLog(dir string, n int) []string {
	b, err := os.ReadFile(filepath.Join(dir, appFile+".log"))
	if err != nil {
		return nil
	}
	if len(b) > 64<<10 {
		b = b[len(b)-64<<10:]
	}
	lines := strings.Split(strings.TrimRight(string(b), "\r\n"), "\n")
	if len(lines) > n {
		lines = lines[len(lines)-n:]
	}
	return lines
}

func diagText(dir string) string {
	d := diagnose()
	var sb strings.Builder
	fmt.Fprintf(&sb, "Ham Contest Map %s (build %s) - %s\n", appVersion, buildID, d["os"])
	fmt.Fprintf(&sb, "Time (UTC): %s\n", time.Now().UTC().Format("2006-01-02 15:04:05"))
	fmt.Fprintf(&sb, "Program folder: %s  temp/zip: %v  data folder fallback: %q\n", envExeDir, envTemp, envFallback)
	fmt.Fprintf(&sb, "UDP port: %v  listening: %v  error: %v\n", d["port"], d["listening"], d["err"])
	fmt.Fprintf(&sb, "Local IPs: %s\n", strings.Join(localIPs(), " "))
	cs := d["counts"].(map[string]int)
	keys := make([]string, 0, len(cs))
	for k := range cs {
		keys = append(keys, k)
	}
	sort.Strings(keys)
	fmt.Fprintf(&sb, "Packets received:")
	if len(keys) == 0 {
		sb.WriteString(" none")
	}
	for _, k := range keys {
		fmt.Fprintf(&sb, " %s=%d", k, cs[k])
	}
	sb.WriteString("\n")
	if lm := d["lastMs"].(int64); lm > 0 {
		fmt.Fprintf(&sb, "Last packet: %s UTC from %v\n", time.UnixMilli(lm).UTC().Format("15:04:05"), d["from"])
	}
	for _, p := range d["recent"].([]udpPkt) {
		fmt.Fprintf(&sb, "  %s %-15s %s\n", time.UnixMilli(p.T).UTC().Format("15:04:05"), p.Type, p.From)
	}
	ini := d["ini"].(n1mmIni)
	if ini.Found {
		fmt.Fprintf(&sb, "N1MM Logger.ini: %s  (N1MM+ running: %v)\n", ini.Path, ini.Running)
		for _, t := range ini.Types {
			fmt.Fprintf(&sb, "  %-8s on=%s addr=%q reaches this program=%s\n", t.Name, t.On, t.Addr, t.Ours)
		}
		fmt.Fprintf(&sb, "  Call History Lookup: %s\n", ini.CHLookup)
	} else {
		sb.WriteString("N1MM Logger.ini: not found\n")
	}
	{ // v1.2.3: file CTY in uso e prova di alcuni nominativi
		ctyLoad()
		cty.mu.RLock()
		ci := ctyInfo
		cty.mu.RUnlock()
		fmt.Fprintf(&sb, "CTY: source=%s version=%s entities=%d prefixes=%d\n", ci.Source, ci.Version, ci.Entities, ci.Prefixes)
		var tl []string
		for _, c := range []string{"K5NC", "N7PRQ", "W1AW/1", "KS5X", "VE4QP", "VA7QB", "VK2ABC", "JA1ABC"} {
			e, cq, itu := ctyLookup(c)
			tl = append(tl, fmt.Sprintf("%s=%s/%d/%d", c, e, cq, itu))
		}
		sb.WriteString("  " + strings.Join(tl, " ") + "\n")
	}
	if lg, _ := d["logger"].(string); lg != "" {
		fmt.Fprintf(&sb, "Last data from logger: %s\n", lg)
	}
	if dx := d["dxlog"].(dxlogInfo); dx.Found {
		fmt.Fprintf(&sb, "DXLog.net.config: %s  port in file: %s\n", dx.Path, dx.PortRef)
		for _, it := range dx.Items {
			fmt.Fprintf(&sb, "  %-6s ok=%v addr=%q\n", it.ID, it.OK, it.Addr)
		}
		fmt.Fprintf(&sb, "  DXLog.net running: %v  spot port 13063: %v\n", dx.Running, dxSpotState()["listening"])
	} else {
		sb.WriteString("DXLog.net.config: not found\n")
	}
	udpSamples.Lock()
	sk := make([]string, 0, len(udpSamples.m))
	for k := range udpSamples.m {
		sk = append(sk, k)
	}
	sort.Strings(sk)
	for _, k := range sk {
		fmt.Fprintf(&sb, "Sample %s: %s\n", k, udpSamples.m[k])
	}
	udpSamples.Unlock()
	for _, i := range d["issues"].([]diagIssue) {
		fmt.Fprintf(&sb, "Issue: %s %s %s\n", i.Code, i.Arg, i.Arg2)
	}
	if lp := activeProfile(); lp != nil {
		fmt.Fprintf(&sb, "Contest: %s\n", lp.ID)
	}
	sb.WriteString("--- log (last lines) ---\n")
	for _, l := range tailLog(dir, 25) {
		sb.WriteString(strings.TrimRight(l, "\r") + "\n")
	}
	return sb.String()
}

// ---------- nuova versione su GitHub ----------

type updInfo struct {
	Checked int64  `json:"checked"`
	Latest  string `json:"latest"`
	URL     string `json:"url"`
	Zip     string `json:"zip"` // v1.2.5: link diretto allo zip della release (asset HamContestMap_vX.Y.Z.zip)
	Newer   bool   `json:"newer"`
	Err     string `json:"err"`
	Repo    string `json:"repo"`
	Current string `json:"current"`
}

var (
	updMu sync.Mutex
	upd   updInfo
)

func verParts(v string) []int {
	v = strings.TrimPrefix(strings.TrimSpace(strings.ToLower(v)), "v")
	v = strings.TrimLeft(v, ". ") // accetta anche i tag scritti con il punto (es. "v.1.2.3")
	var out []int
	for _, s := range strings.Split(v, ".") {
		n := 0
		for _, c := range s {
			if c < '0' || c > '9' {
				break
			}
			n = n*10 + int(c-'0')
		}
		out = append(out, n)
	}
	return out
}

func verNewer(a, b string) bool { // a > b ?
	pa, pb := verParts(a), verParts(b)
	for i := 0; i < len(pa) || i < len(pb); i++ {
		x, y := 0, 0
		if i < len(pa) {
			x = pa[i]
		}
		if i < len(pb) {
			y = pb[i]
		}
		if x != y {
			return x > y
		}
	}
	return false
}

func checkUpdate(force bool) updInfo {
	updMu.Lock()
	defer updMu.Unlock()
	upd.Repo, upd.Current = githubRepo, appVersion
	if githubRepo == "" {
		return upd
	}
	if !force && upd.Checked > 0 && time.Since(time.UnixMilli(upd.Checked)) < 12*time.Hour {
		return upd
	}
	upd.Checked, upd.Err = time.Now().UnixMilli(), ""
	cl := &http.Client{Timeout: 8 * time.Second}
	req, _ := http.NewRequest("GET", "https://api.github.com/repos/"+githubRepo+"/releases/latest", nil)
	req.Header.Set("Accept", "application/vnd.github+json")
	req.Header.Set("User-Agent", "HamContestMap/"+appVersion)
	resp, err := cl.Do(req)
	if err != nil {
		upd.Err = err.Error()
		return upd
	}
	defer resp.Body.Close()
	if resp.StatusCode == 404 { // repository non ancora pubblicato o nessuna Release
		upd.Err = "norel"
		return upd
	}
	if resp.StatusCode != 200 {
		upd.Err = resp.Status
		return upd
	}
	var rel struct {
		Tag    string `json:"tag_name"`
		URL    string `json:"html_url"`
		Assets []struct {
			Name string `json:"name"`
			URL  string `json:"browser_download_url"`
		} `json:"assets"`
	}
	if err := json.NewDecoder(io.LimitReader(resp.Body, 1<<20)).Decode(&rel); err != nil {
		upd.Err = err.Error()
		return upd
	}
	upd.Latest, upd.URL, upd.Zip = rel.Tag, rel.URL, ""
	for _, a := range rel.Assets { // il pacchetto del programma (non SHA256SUMS.txt), solo da github.com
		n := strings.ToLower(a.Name)
		if strings.HasPrefix(n, "hamcontestmap") && strings.HasSuffix(n, ".zip") && strings.HasPrefix(a.URL, "https://github.com/") {
			upd.Zip = a.URL
			break
		}
	}
	upd.Newer = verNewer(rel.Tag, appVersion)
	if upd.Newer {
		log.Printf("Nuova versione disponibile su GitHub: %s (questa e' %s)", rel.Tag, appVersion)
	}
	return upd
}

// ---------- traduzioni da file JSON ----------
// File incorporati: web/lang/xx.json. File esterni: cartella "lang" accanto all'exe
// (stesso formato; un file esterno con lo stesso codice sostituisce quello incorporato).

type langFile struct {
	Code    string            `json:"code"`
	Name    string            `json:"name"`
	Author  string            `json:"author,omitempty"`
	Strings map[string]string `json:"strings"`
	HTML    map[string]string `json:"html,omitempty"`
	Units   map[string]string `json:"units,omitempty"` // nomi delle suddivisioni (inglese -> lingua): provinces, districts...
}

func loadLangs(dir string) map[string]langFile {
	out := map[string]langFile{}
	if ents, err := webFS.ReadDir("web/lang"); err == nil {
		for _, e := range ents {
			if b, err := webFS.ReadFile("web/lang/" + e.Name()); err == nil {
				var lf langFile
				if json.Unmarshal(b, &lf) == nil && lf.Code != "" {
					out[strings.ToLower(lf.Code)] = lf
				}
			}
		}
	}
	if m, _ := filepath.Glob(filepath.Join(dir, "lang", "*.json")); m != nil {
		for _, f := range m {
			b, err := os.ReadFile(f)
			if err != nil {
				continue
			}
			var lf langFile
			if err := json.Unmarshal(b, &lf); err != nil || lf.Code == "" {
				if err != nil {
					log.Printf("Traduzione %s non valida: %v", filepath.Base(f), err)
				}
				continue
			}
			c := strings.ToLower(lf.Code)
			if c == "it" || c == "en" || c == "template" {
				continue
			}
			out[c] = lf
		}
	}
	return out
}

func registerAssistHandlers(mux *http.ServeMux, dir string) {
	mux.HandleFunc("/api/diag", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		w.Header().Set("Cache-Control", "no-store")
		json.NewEncoder(w).Encode(diagnose())
	})
	mux.HandleFunc("/api/diag/text", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "text/plain; charset=utf-8")
		w.Header().Set("Cache-Control", "no-store")
		io.WriteString(w, diagText(dir))
	})
	// cambia la porta UDP di ascolto (e la ricorda)
	mux.HandleFunc("/api/udp/port", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		if r.Method != http.MethodPost {
			http.Error(w, "POST", 405)
			return
		}
		p, err := strconv.Atoi(r.URL.Query().Get("port"))
		if err != nil || p < 1024 || p > 65535 {
			w.WriteHeader(400)
			json.NewEncoder(w).Encode(map[string]any{"error": "porta non valida"})
			return
		}
		us.mu.Lock()
		same := us.Port == p && us.Listening
		us.mu.Unlock()
		if same { // gia' in ascolto su questa porta: nulla da cambiare
			json.NewEncoder(w).Encode(map[string]any{"ok": true, "port": p, "same": true})
			return
		}
		if err := startUDP(p); err != nil {
			json.NewEncoder(w).Encode(map[string]any{"ok": false, "error": err.Error(), "port": p})
			return
		}
		// non si salva subito: si memorizza al primo dato ricevuto su questa porta
		udpMu.Lock()
		pendingPort = p
		udpMu.Unlock()
		json.NewEncoder(w).Encode(map[string]any{"ok": true, "port": p, "saved": false})
	})
	mux.HandleFunc("/api/n1mm/autoconfig", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		if r.Method != http.MethodPost {
			http.Error(w, "POST", 405)
			return
		}
		us.mu.Lock()
		port := us.Port
		us.mu.Unlock()
		backup, changed, err := configureN1MM(port)
		if err != nil {
			json.NewEncoder(w).Encode(map[string]any{"ok": false, "error": err.Error()})
			return
		}
		b := ""
		if backup != "" {
			b = filepath.Base(backup)
		}
		if changed == nil {
			changed = []string{}
		}
		json.NewEncoder(w).Encode(map[string]any{"ok": true, "backup": b, "changed": changed})
	})
	ctyRoutes(mux)              // v1.2.3: aggiornamento del file CTY
	registerLoggerHandlers(mux) // v1.2.3: N1MM+ o DXLog.net (porta spot 13063)
	mux.HandleFunc("/api/env", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]any{"temp": envTemp, "fallback": envFallback, "exeDir": envExeDir})
	})
	mux.HandleFunc("/api/update", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		if r.URL.Query().Get("cached") == "1" { // v1.2.5: controllo automatico spento: niente rete, solo la versione
			updMu.Lock()
			upd.Repo, upd.Current = githubRepo, appVersion
			c := upd
			updMu.Unlock()
			json.NewEncoder(w).Encode(c)
			return
		}
		json.NewEncoder(w).Encode(checkUpdate(r.URL.Query().Get("force") == "1"))
	})
	// apre nel browser solo pagine di GitHub e di contestonlinescore.com
	mux.HandleFunc("/api/open", func(w http.ResponseWriter, r *http.Request) {
		u := r.URL.Query().Get("url")
		if r.Method != http.MethodPost || !(strings.HasPrefix(u, "https://github.com/") || strings.HasPrefix(u, "https://contestonlinescore.com/") || strings.HasPrefix(u, "https://www.paypal.com/paypalme/IU3BTY/") || strings.HasPrefix(u, "https://hfcontesthub.com/")) {
			http.Error(w, "no", 400)
			return
		}
		openBrowser(u)
		fmt.Fprint(w, "ok")
	})
	mux.HandleFunc("/api/langs", func(w http.ResponseWriter, r *http.Request) {
		type item struct {
			Code string `json:"code"`
			Name string `json:"name"`
		}
		list := []item{}
		for c, lf := range loadLangs(dir) {
			list = append(list, item{c, lf.Name})
		}
		sort.Slice(list, func(i, j int) bool { return list[i].Code < list[j].Code })
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(list)
	})
	mux.HandleFunc("/api/lang", func(w http.ResponseWriter, r *http.Request) {
		lf, ok := loadLangs(dir)[strings.ToLower(r.URL.Query().Get("code"))]
		if !ok {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(lf)
	})
	// v1.2.5: il controllo della nuova versione parte dalla pagina, solo se "Controllo automatico" e' acceso
}
