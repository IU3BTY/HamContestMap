package main

// v1.2.3: DXLog.net come alternativa a N1MM+.
// DXLog trasmette via UDP gli stessi tipi di messaggi XML di N1MM+ (contactinfo, RadioInfo, spot):
// formato "N1MM" (Options|Broadcast|Use N1MM QSO format) oppure il suo formato nativo
// (exch1..exch4, qsoid/guid, frequenze in unita' da verificare). Qui: riconoscimento della fonte,
// frequenze in qualunque unita' e ricerca del file di configurazione di DXLog.net.

import (
	"bytes"
	"encoding/json"
	"errors"
	"log"
	"net"
	"net/http"
	"os"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
	"sync"
	"sync/atomic"
	"time"
	"unicode/utf16"
)

// ultimo logger da cui sono arrivati dati ("N1MM+" o "DXLog.net")
var loggerSeen struct {
	sync.Mutex
	name string
	at   int64
}

func noteLogger(b []byte) { noteLoggerFrom(b, false) }

// quale logger ha mandato il pacchetto: DXLog.net se lo dice (<app>/<logger>/<StationName> DXLog...) o se arriva
// sulla porta 13063; altrimenti, se il pacchetto non dice nulla, vale il logger scelto nella procedura guidata
func noteLoggerFrom(b []byte, dxPort bool) {
	s := strings.ToLower(string(b))
	if !strings.Contains(s, "<contactinfo") && !strings.Contains(s, "<radioinfo") && !strings.Contains(s, "<spot") &&
		!strings.Contains(s, "<contactreplace") && !strings.Contains(s, "<contactdelete") && !strings.Contains(s, "<dynamicresults") && !strings.Contains(s, "<appinfo") {
		return
	}
	name := "N1MM+"
	n1, dx := procAlive()
	switch {
	case dxPort || strings.Contains(s, "<logger>dxlog") || strings.Contains(s, "<app>dxlog"):
		name = "DXLog.net"
	case n1 && !dx: // v1.2.3: su questo PC e' aperto solo N1MM+
		name = "N1MM+"
	case dx && !n1: // ... oppure solo DXLog.net
		name = "DXLog.net"
	case strings.Contains(s, "<app>n1mm") && !strings.Contains(s, "dxlog"):
		name = "N1MM+"
	case selectedLogger() == "dxlog":
		name = "DXLog.net"
	}
	loggerSeen.Lock()
	loggerSeen.name, loggerSeen.at = name, time.Now().UnixMilli()
	loggerSeen.Unlock()
}

// logger scelto nella procedura (in memoria: si legge il file una volta sola)
var selLogger atomic.Value

func selectedLogger() string {
	if v, ok := selLogger.Load().(string); ok {
		return v
	}
	l := savedLogger()
	selLogger.Store(l)
	return l
}

func loggerNow() string {
	loggerSeen.Lock()
	defer loggerSeen.Unlock()
	return loggerSeen.name
}

func isDXLog(logger, app string) bool {
	return strings.Contains(strings.ToLower(logger+" "+app), "dxlog")
}

// freqKHz converte una frequenza scritta in kHz, decine di Hz (N1MM+) o Hz:
// sceglie l'unita' che cade in una banda radioamatoriale da contest
func freqKHz(s string) float64 {
	s = strings.TrimSpace(strings.ReplaceAll(s, ",", "."))
	f, err := strconv.ParseFloat(s, 64)
	if err != nil || f <= 0 {
		return 0
	}
	order := []float64{100, 1, 1000} // N1MM+: decine di Hz
	if strings.Contains(s, ".") {
		order = []float64{1, 100, 1000} // con decimali e' quasi sempre kHz
	}
	for _, d := range order {
		if bandFromKHz(f/d) != 0 {
			return f / d
		}
	}
	return 0
}

// ---------- file di configurazione di DXLog.net (%APPDATA%\DXLog.net\DXLog.net.config) ----------
// <appSettings> con righe <add key="..." value="..." />. Si leggono e si scrivono SOLO le chiavi qui sotto:
// le altre (comprese eventuali password del cluster o del punteggio online) non si leggono e restano com'erano.

type dxlogItem struct {
	ID   string `json:"id"`   // qso, n1mm, radio, spot, qsy
	OK   bool   `json:"ok"`   // gia' a posto
	Opt  bool   `json:"opt"`  // consigliata, non indispensabile
	Addr string `json:"addr"` // indirizzo attuale (IP:porta), se c'e'
}

type dxlogInfo struct {
	Found   bool        `json:"found"`
	Path    string      `json:"path,omitempty"`
	Running bool        `json:"running"`
	PortRef string      `json:"portRef"` // "yes" se i QSO vanno alla porta in ascolto
	Items   []dxlogItem `json:"items"`
}

var reDXAdd = regexp.MustCompile(`<add\s+key="([^"]+)"\s+value="([^"]*)"\s*/>`)

var dxKeysRead = map[string]bool{"QSOsBroadcast": true, "QSOsBroadcastN1MMformat": true, "RadioInformation": true,
	"SendSpotsToSmartSDR": true, "ReceiveRadioFrequencies": true, "DXClusterReconnectAtStart": true, "DontSendIneligibleSpotsToSmartSDR": true,
	"Network_QSOsBroadcastIP": true, "Network_QSOsBroadcastPort": true, "Network_RadioBroadcastIP": true, "Network_RadioBroadcastPort": true,
	"Network_SpotBroadcastIP": true, "Network_SpotBroadcastPort": true, "Network_BroadcastListenIP": true, "Network_BroadcastListenPort": true}

func dxlogConfigPaths() []string {
	var out []string
	if a := os.Getenv("APPDATA"); a != "" {
		out = append(out, filepath.Join(a, "DXLog.net", "DXLog.net.config"))
	}
	if h, err := os.UserHomeDir(); err == nil {
		out = append(out, filepath.Join(h, "AppData", "Roaming", "DXLog.net", "DXLog.net.config"))
	}
	return out
}

func dxlogFind() (string, []byte) {
	for _, p := range dxlogConfigPaths() {
		if b, err := os.ReadFile(p); err == nil {
			return p, b
		}
	}
	return "", nil
}

func dxlogValues(b []byte) map[string]string {
	v := map[string]string{}
	for _, m := range reDXAdd.FindAllSubmatch(b, -1) {
		if k := string(m[1]); dxKeysRead[k] {
			v[k] = string(m[2])
		}
	}
	return v
}

// l'indirizzo arriva a questo PC? (127.x, IP di questo PC o indirizzo di broadcast)
func dxAddrLocal(ip string) bool {
	ip = strings.TrimSpace(ip)
	if ip == "" {
		return false
	}
	if strings.HasPrefix(ip, "127.") || strings.HasSuffix(ip, ".255") || strings.EqualFold(ip, "localhost") {
		return true
	}
	for _, l := range localIPs() {
		if l == ip {
			return true
		}
	}
	return false
}

func dxPortIn(s string, ports ...int) bool {
	for _, f := range strings.FieldsFunc(s, func(r rune) bool { return r == ' ' || r == ',' || r == ';' }) {
		n, _ := strconv.Atoi(f)
		for _, p := range ports {
			if n == p {
				return true
			}
		}
	}
	return false
}

func dxlogStatus(v map[string]string, port int) []dxlogItem {
	addr := func(k string) string { return v["Network_"+k+"BroadcastIP"] + ":" + v["Network_"+k+"BroadcastPort"] }
	return []dxlogItem{
		{ID: "qso", OK: v["QSOsBroadcast"] == "1" && dxAddrLocal(v["Network_QSOsBroadcastIP"]) && dxPortIn(v["Network_QSOsBroadcastPort"], port), Addr: addr("QSOs")},
		{ID: "n1mm", OK: v["QSOsBroadcastN1MMformat"] == "1"},
		{ID: "radio", OK: v["RadioInformation"] == "1" && dxAddrLocal(v["Network_RadioBroadcastIP"]) && dxPortIn(v["Network_RadioBroadcastPort"], port, dxSpotPort), Addr: addr("Radio")},
		{ID: "spot", OK: v["SendSpotsToSmartSDR"] == "1" && dxAddrLocal(v["Network_SpotBroadcastIP"]) && dxPortIn(v["Network_SpotBroadcastPort"], port, dxSpotPort), Addr: addr("Spot")},
		{ID: "clusterauto", OK: v["DXClusterReconnectAtStart"] == "1", Opt: true},        // senza collegamento al cluster non arriva nessuno spot
		{ID: "ineligible", OK: v["DontSendIneligibleSpotsToSmartSDR"] != "1", Opt: true}, // solo informativa: non si cambia
		{ID: "qsy", OK: v["ReceiveRadioFrequencies"] == "1" && dxPortIn(v["Network_BroadcastListenPort"], n1mmCmdPort), Addr: v["Network_BroadcastListenIP"] + ":" + v["Network_BroadcastListenPort"]},
	}
}

// sola lettura, per la procedura guidata e la diagnostica
func readDXLogCfg(port int) dxlogInfo {
	p, b := dxlogFind()
	if p == "" {
		return dxlogInfo{}
	}
	v := dxlogValues(b)
	in := dxlogInfo{Found: true, Path: p, Running: dxlogRunning(), PortRef: "no", Items: dxlogStatus(v, port)}
	if in.Items[0].OK {
		in.PortRef = "yes"
	}
	return in
}

// configureDXLog: "Configura DXLog.net per me". DXLog.net deve essere chiuso (alla chiusura riscrive il file).
// Copia di sicurezza accanto al file, poi cambia solo le chiavi necessarie.
func configureDXLog(port int) (backup string, changed []string, err error) {
	if dxlogRunning() {
		return "", nil, errors.New("running")
	}
	p, b := dxlogFind()
	if p == "" {
		return "", nil, errors.New("notfound")
	}
	v := dxlogValues(b)
	want := [][2]string{{"QSOsBroadcast", "1"}, {"QSOsBroadcastN1MMformat", "1"}, {"RadioInformation", "1"}, {"SendSpotsToSmartSDR", "1"}, {"ReceiveRadioFrequencies", "1"}, {"DXClusterReconnectAtStart", "1"}}
	if !(dxAddrLocal(v["Network_QSOsBroadcastIP"]) && dxPortIn(v["Network_QSOsBroadcastPort"], port)) {
		want = append(want, [2]string{"Network_QSOsBroadcastIP", "127.0.0.1"}, [2]string{"Network_QSOsBroadcastPort", strconv.Itoa(port)})
	}
	for _, k := range []string{"Radio", "Spot"} { // 13063 va bene: Ham Contest Map ascolta anche li'
		if !(dxAddrLocal(v["Network_"+k+"BroadcastIP"]) && dxPortIn(v["Network_"+k+"BroadcastPort"], port, dxSpotPort)) {
			want = append(want, [2]string{"Network_" + k + "BroadcastIP", "127.0.0.1"}, [2]string{"Network_" + k + "BroadcastPort", strconv.Itoa(port)})
		}
	}
	if !dxPortIn(v["Network_BroadcastListenPort"], n1mmCmdPort) {
		want = append(want, [2]string{"Network_BroadcastListenIP", "127.0.0.1"}, [2]string{"Network_BroadcastListenPort", strconv.Itoa(n1mmCmdPort)})
	}
	out := b
	for _, kv := range want {
		k, val := kv[0], kv[1]
		if cur, ok := v[k]; ok && cur == val {
			continue
		}
		re := regexp.MustCompile(`(<add\s+key="` + regexp.QuoteMeta(k) + `"\s+value=")[^"]*("\s*/>)`)
		if re.Match(out) {
			out = re.ReplaceAll(out, []byte("${1}"+val+"${2}"))
		} else if i := bytes.LastIndex(out, []byte("</appSettings>")); i >= 0 {
			line := []byte(`  <add key="` + k + `" value="` + val + `" />` + "\r\n  ")
			out = append(append(append([]byte(nil), out[:i]...), line...), out[i:]...)
		} else {
			return "", nil, errors.New("appSettings non trovato")
		}
		changed = append(changed, k)
	}
	if len(changed) == 0 {
		return "", nil, nil
	}
	backup = p + ".bak-" + time.Now().Format("20060102-150405")
	if err := os.WriteFile(backup, b, 0644); err != nil {
		return "", nil, err
	}
	if err := writeFileAtomic(p, out); err != nil {
		return "", nil, err
	}
	log.Printf("DXLog.net configurato (%s), copia di sicurezza %s", strings.Join(changed, ", "), filepath.Base(backup))
	return backup, changed, nil
}

// ---------- pacchetti scritti da programmi .NET (DXLog.net) ----------

var reXMLEnc = regexp.MustCompile(`^(\s*<\?xml[^>]*?)\s+encoding\s*=\s*["'][^"']*["']`)

// sanitizeXML: toglie BOM, converte l'UTF-16 vero e cancella la dichiarazione encoding
// (es. encoding="utf-16" scritto da .NET su testo che e' gia' UTF-8): il lettore XML di Go la rifiuterebbe
func sanitizeXML(b []byte) []byte {
	if len(b) >= 2 && ((b[0] == 0xFF && b[1] == 0xFE) || (b[0] == 0xFE && b[1] == 0xFF) || (b[0] == '<' && b[1] == 0) || (b[0] == 0 && b[1] == '<')) {
		be := b[0] == 0xFE || b[0] == 0
		if b[0] == 0xFF || b[0] == 0xFE {
			b = b[2:]
		}
		u := make([]uint16, 0, len(b)/2)
		for i := 0; i+1 < len(b); i += 2 {
			if be {
				u = append(u, uint16(b[i])<<8|uint16(b[i+1]))
			} else {
				u = append(u, uint16(b[i+1])<<8|uint16(b[i]))
			}
		}
		b = []byte(string(utf16.Decode(u)))
	}
	b = bytes.TrimPrefix(b, []byte("\xEF\xBB\xBF"))
	if loc := reXMLEnc.FindSubmatchIndex(b); loc != nil {
		b = append(append([]byte(nil), b[:loc[3]]...), b[loc[1]:]...)
	}
	return b
}

// un esempio (accorciato) per ogni tipo di pacchetto, per la diagnostica
var udpSamples = struct {
	sync.Mutex
	m map[string]string
}{m: map[string]string{}}

func noteSample(kind string, b []byte) {
	s := strings.Join(strings.Fields(string(b)), " ")
	max := 500
	if (kind == "contactinfo" || kind == "contactreplace") && selectedLogger() == "dxlog" { // v1.2.3: il QSO intero di DXLog, per vedere dove sta lo scambio
		max = 3000
	}
	if len(s) > max {
		s = s[:max] + "…"
	}
	udpSamples.Lock()
	udpSamples.m[kind] = s
	udpSamples.Unlock()
}

// ---------- porta degli spot di DXLog.net ----------
// DXLog manda radio e spot (Options|DX Cluster|Send spots to SmartSDR) di solito sulla porta 13063
// (quella di Waterfall Bandmap/SmartSDR). Con il logger DXLog.net scelto, Ham Contest Map ascolta anche li':
// gli spot arrivano senza cambiare l'indirizzo in DXLog.

const dxSpotPort = 13063

var dxSpot struct {
	sync.Mutex
	conn      *net.UDPConn
	listening bool
	err       string
	count     int
}

func loggerFile() string {
	if appDir == "" {
		return ""
	}
	return filepath.Join(appDir, appFile+"_logger.txt")
}

func savedLogger() string {
	if b, err := os.ReadFile(loggerFile()); err == nil && strings.TrimSpace(string(b)) == "dxlog" {
		return "dxlog"
	}
	return "n1mm"
}

// setLogger: "dxlog" apre la porta 13063, "n1mm" la chiude
func setLogger(name string) {
	if name != "dxlog" {
		name = "n1mm"
	}
	if p := loggerFile(); p != "" {
		writeFileAtomic(p, []byte(name))
	}
	selLogger.Store(name)
	dxSpot.Lock()
	defer dxSpot.Unlock()
	if name == "n1mm" {
		if dxSpot.conn != nil {
			dxSpot.conn.Close()
			dxSpot.conn = nil
		}
		dxSpot.listening, dxSpot.err = false, ""
		return
	}
	if dxSpot.conn != nil {
		return
	}
	us.mu.Lock()
	same := us.Port == dxSpotPort
	us.mu.Unlock()
	if same { // la porta principale e' gia' 13063
		dxSpot.listening, dxSpot.err = true, ""
		return
	}
	conn, err := net.ListenUDP("udp4", &net.UDPAddr{IP: net.IPv4zero, Port: dxSpotPort})
	if err != nil {
		dxSpot.listening, dxSpot.err = false, err.Error()
		log.Printf("DXLog.net: porta spot %d non disponibile: %v", dxSpotPort, err)
		return
	}
	conn.SetReadBuffer(1 << 20)
	dxSpot.conn, dxSpot.listening, dxSpot.err = conn, true, ""
	log.Printf("DXLog.net: in ascolto anche sulla porta %d (spot e radio)", dxSpotPort)
	go func(c *net.UDPConn) {
		buf := make([]byte, 65535)
		for {
			n, from, err := c.ReadFromUDP(buf)
			if err != nil {
				return // chiusa
			}
			b := sanitizeXML(append([]byte(nil), buf[:n]...))
			dxSpot.Lock()
			dxSpot.count++
			dxSpot.Unlock()
			noteSender(b, from)
			noteLoggerFrom(b, true)
			handleUDP(b)
		}
	}(conn)
}

func dxSpotState() map[string]any {
	dxSpot.Lock()
	defer dxSpot.Unlock()
	return map[string]any{"port": dxSpotPort, "listening": dxSpot.listening, "err": dxSpot.err, "count": dxSpot.count}
}

func registerLoggerHandlers(mux *http.ServeMux) {
	mux.HandleFunc("/api/logger", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		if r.Method == http.MethodPost {
			setLogger(r.URL.Query().Get("name"))
		}
		json.NewEncoder(w).Encode(map[string]any{"logger": savedLogger(), "spot": dxSpotState()})
	})
	mux.HandleFunc("/api/dxlog/autoconfig", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		if r.Method != http.MethodPost {
			http.Error(w, "POST", 405)
			return
		}
		us.mu.Lock()
		port := us.Port
		us.mu.Unlock()
		backup, changed, err := configureDXLog(port)
		if err != nil {
			json.NewEncoder(w).Encode(map[string]any{"ok": false, "error": err.Error()})
			return
		}
		if changed == nil {
			changed = []string{}
		}
		b := ""
		if backup != "" {
			b = filepath.Base(backup)
		}
		json.NewEncoder(w).Encode(map[string]any{"ok": true, "backup": b, "changed": changed})
	})
}

// v1.2.3: DXLog.net in funzione: scelto come logger e aperto su questo PC (controllo del processo ogni 10 s al massimo).
// Le letture in piu' per DXLog (scambio da altri campi o dal log .dxn, nome lungo del contest) valgono solo cosi'.
var dxRun = struct {
	sync.Mutex
	at time.Time
	on bool
}{}

func dxlogActive() bool {
	if selectedLogger() != "dxlog" {
		return false
	}
	dxRun.Lock()
	defer dxRun.Unlock()
	if time.Since(dxRun.at) > 10*time.Second {
		dxRun.on, dxRun.at = dxlogRunning(), time.Now()
	}
	return dxRun.on
}

// v1.2.3: N1MM+ e DXLog.net sono aperti su questo PC? (controllo dei processi al massimo ogni 3 s)
var procSeen = struct {
	sync.Mutex
	at     time.Time
	n1, dx bool
	was    map[string]bool
}{was: map[string]bool{}}

func procAlive() (n1, dx bool) {
	procSeen.Lock()
	defer procSeen.Unlock()
	if time.Since(procSeen.at) > 3*time.Second {
		procSeen.n1, procSeen.dx, procSeen.at = n1mmRunning(), dxlogRunning(), time.Now()
	}
	return procSeen.n1, procSeen.dx
}

// il logger che mandava i dati e' stato chiuso? Solo se i dati arrivavano da questo PC
// (con il logger su un altro PC della rete non si puo' sapere: vale il tempo dall'ultimo dato)
func loggerClosed(name, from string) bool {
	if from != "" && !dxAddrLocal(from) {
		return false
	}
	n1, dx := procAlive()
	alive := n1
	if name == "DXLog.net" {
		alive = dx
	}
	procSeen.Lock()
	defer procSeen.Unlock()
	if alive {
		procSeen.was[name] = true
		return false
	}
	// chiuso solo se prima l'avevamo visto aperto: un altro programma che manda il formato N1MM
	// (o un logger con un nome di processo diverso) non risulta mai "chiuso"
	return procSeen.was[name]
}
