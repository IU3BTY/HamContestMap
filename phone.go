package main

// v1.2: vista da smartphone/tablet. Su richiesta (Impostazioni -> Smartphone) il programma apre una
// seconda porta sulla rete locale (Wi-Fi di casa) che mostra la mappa in SOLA LETTURA: niente
// impostazioni, QSY, import, cancellazioni o configurazione di N1MM+. Serve una chiave casuale
// (nel QR code); la pagina sul PC resta solo su 127.0.0.1.

import (
	"crypto/rand"
	"crypto/subtle"
	"encoding/base32"
	"encoding/json"
	"fmt"
	"log"
	"net"
	"net/http"
	"os"
	"path/filepath"
	"sort"
	"strings"
	"sync"
	"time"
)

type phoneConf struct {
	Enabled bool   `json:"enabled"`
	Token   string `json:"token"`
}

var phone struct {
	mu   sync.Mutex
	conf phoneConf
	srv  *http.Server
	port int
	err  string
	mux  *http.ServeMux
	file string
}

const phonePort0 = 8075

// percorsi permessi dal telefono: solo lettura (GET)
var phoneAllowed = map[string]bool{
	"/": true, "/icon.png": true, "/profiles.json": true, "/api/state": true, "/api/qsos": true,
	"/api/ver": true, "/api/spots": true, "/api/rarity": true, "/api/langs": true, "/api/lang": true,
	"/api/udpstatus": true, "/api/category": true, "/api/cos/contests": true, "/api/cos/board": true,
	"/api/cos/mine": true,
}

func newPhoneToken() string {
	b := make([]byte, 15)
	rand.Read(b)
	return strings.ToLower(base32.StdEncoding.EncodeToString(b))
}

// indirizzi IPv4 privati del PC (Wi-Fi / rete di casa)
func lanIPs() []string {
	var out []string
	ifs, _ := net.Interfaces()
	for _, in := range ifs {
		if in.Flags&net.FlagUp == 0 || in.Flags&net.FlagLoopback != 0 {
			continue
		}
		low := strings.ToLower(in.Name)
		if strings.Contains(low, "vmware") || strings.Contains(low, "virtualbox") || strings.Contains(low, "vethernet") || strings.Contains(low, "docker") {
			continue
		}
		addrs, _ := in.Addrs()
		for _, a := range addrs {
			ipn, ok := a.(*net.IPNet)
			if !ok {
				continue
			}
			ip := ipn.IP.To4()
			if ip == nil || !ip.IsPrivate() {
				continue
			}
			out = append(out, ip.String())
		}
	}
	sort.SliceStable(out, func(i, j int) bool { // prima le reti di casa 192.168.x.x
		return strings.HasPrefix(out[i], "192.168.") && !strings.HasPrefix(out[j], "192.168.")
	})
	return out
}

func phoneHandler(w http.ResponseWriter, r *http.Request) {
	phone.mu.Lock()
	tok, mux := phone.conf.Token, phone.mux
	phone.mu.Unlock()
	h := w.Header()
	h.Set("X-Frame-Options", "DENY")
	h.Set("Referrer-Policy", "no-referrer")
	h.Set("Cache-Control", "no-store")
	if r.Method != http.MethodGet && r.Method != http.MethodHead {
		http.Error(w, "sola lettura", http.StatusForbidden)
		return
	}
	ok := func(s string) bool { return s != "" && subtle.ConstantTimeCompare([]byte(s), []byte(tok)) == 1 }
	p := r.URL.Path
	// pagina, mappe, caratteri e lingue non sono dati: si aprono sempre (la pagina chiede poi la chiave);
	// i dati (/api/...) vogliono la chiave del QR code: nell'indirizzo (?k=), nell'intestazione
	// X-HCM-Key (la pagina la tiene nel telefono, cosi' non dipende dai cookie) o nel cookie.
	public := p == "/" || p == "/icon.png" || p == "/profiles.json" || p == "/qrcode.js" || p == "/api/langs" || p == "/api/lang" ||
		strings.HasPrefix(p, "/maps/") || strings.HasPrefix(p, "/fonts/")
	if !public && !phoneAllowed[p] {
		http.Error(w, "sola lettura", http.StatusForbidden)
		return
	}
	k := r.URL.Query().Get("k")
	if k == "" {
		k = r.Header.Get("X-HCM-Key")
	}
	if k == "" {
		if c, err := r.Cookie("hcmk"); err == nil {
			k = c.Value
		}
	}
	if ok(k) && r.URL.Query().Get("k") != "" {
		http.SetCookie(w, &http.Cookie{Name: "hcmk", Value: k, Path: "/", HttpOnly: true, SameSite: http.SameSiteLaxMode, MaxAge: 86400 * 30})
	}
	if !public && !ok(k) {
		phoneDenied(r, k)
		http.Error(w, "chiave mancante o sbagliata: inquadra di nuovo il QR code", http.StatusUnauthorized)
		return
	}
	if p == "/" {
		b, _ := webFS.ReadFile("web/index.html")
		s := strings.Replace(string(b), "<head>", "<head><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"+phoneHeadScript, 1)
		h.Set("Content-Type", "text/html; charset=utf-8")
		fmt.Fprint(w, s)
		return
	}
	mux.ServeHTTP(w, r)
}

// in testa alla pagina per il telefono: prende la chiave dall'indirizzo (QR code), la conserva nel
// telefono e la toglie dalla barra degli indirizzi
const phoneHeadScript = `<script>window.HCM_REMOTE=true;(function(){var k="";try{k=new URLSearchParams(location.search).get("k")||"";}catch(e){}
try{if(k)localStorage.setItem("hcmkey",k);else k=localStorage.getItem("hcmkey")||"";}catch(e){}
window.HCM_KEY=k;try{if(location.search.indexOf("k=")>=0)history.replaceState(null,"","/");}catch(e){}})();</script>`

var phoneDeniedAt time.Time

// registra (al massimo una volta al minuto) perche' un telefono e' stato rifiutato: aiuta la diagnosi
func phoneDenied(r *http.Request, k string) {
	phone.mu.Lock()
	defer phone.mu.Unlock()
	if time.Since(phoneDeniedAt) < time.Minute {
		return
	}
	phoneDeniedAt = time.Now()
	why := "nessuna chiave"
	if k != "" {
		why = "chiave diversa da quella del QR code attuale"
	}
	log.Printf("Vista smartphone: richiesta rifiutata da %s (%s, %s)", r.RemoteAddr, why, r.URL.Path)
}

func phoneSave() {
	if b, err := json.Marshal(phone.conf); err == nil {
		writeFileAtomic(phone.file, b)
	}
}

// avvia o ferma la porta per il telefono secondo phone.conf (con phone.mu preso)
func phoneApplyLocked() {
	if !phone.conf.Enabled {
		if phone.srv != nil {
			phone.srv.Close()
			phone.srv, phone.port = nil, 0
			log.Printf("Vista smartphone disattivata")
		}
		phone.err = ""
		return
	}
	if phone.srv != nil {
		return
	}
	var ln net.Listener
	var err error
	for p := phonePort0; p < phonePort0+20; p++ {
		if ln, err = net.Listen("tcp4", fmt.Sprintf(":%d", p)); err == nil {
			phone.port = p
			break
		}
	}
	if ln == nil {
		phone.err = fmt.Sprint(err)
		log.Printf("Vista smartphone: nessuna porta libera (%v)", err)
		return
	}
	phone.err = ""
	phone.srv = &http.Server{Handler: http.HandlerFunc(phoneHandler), ReadHeaderTimeout: 10 * time.Second}
	go phone.srv.Serve(ln)
	log.Printf("Vista smartphone attiva sulla porta %d (rete locale, sola lettura)", phone.port)
}

func phoneStatusLocked() map[string]any {
	urls := []string{}
	if phone.srv != nil {
		for _, ip := range lanIPs() {
			urls = append(urls, fmt.Sprintf("http://%s:%d/?k=%s", ip, phone.port, phone.conf.Token))
		}
	}
	return map[string]any{"enabled": phone.conf.Enabled, "port": phone.port, "urls": urls, "error": phone.err}
}

func registerPhoneHandlers(mux *http.ServeMux, dir string) {
	phone.mux = mux
	phone.file = filepath.Join(dir, appFile+"_phone.json")
	if b, err := os.ReadFile(phone.file); err == nil {
		json.Unmarshal(b, &phone.conf)
	}
	if phone.conf.Token == "" {
		phone.conf.Token = newPhoneToken()
	}
	mux.HandleFunc("/qrcode.js", func(w http.ResponseWriter, r *http.Request) {
		b, _ := webFS.ReadFile("web/qrcode.js")
		w.Header().Set("Content-Type", "text/javascript; charset=utf-8")
		w.Write(b)
	})
	// /api/phone        GET stato; POST ?on=1|0 attiva/disattiva; POST ?newkey=1 nuova chiave
	mux.HandleFunc("/api/phone", func(w http.ResponseWriter, r *http.Request) {
		phone.mu.Lock()
		defer phone.mu.Unlock()
		if r.Method == http.MethodPost {
			q := r.URL.Query()
			switch q.Get("on") {
			case "1":
				phone.conf.Enabled = true
			case "0":
				phone.conf.Enabled = false
			}
			if q.Get("newkey") == "1" { // i telefoni gia' collegati devono riscansionare il QR
				phone.conf.Token = newPhoneToken()
			}
			phoneSave()
			phoneApplyLocked()
		}
		w.Header().Set("Content-Type", "application/json")
		w.Header().Set("Cache-Control", "no-store")
		json.NewEncoder(w).Encode(phoneStatusLocked())
	})
}

// da chiamare quando la copia del programma resta aperta (dopo aver preso la porta della pagina)
func phoneStart() {
	phone.mu.Lock()
	phoneApplyLocked()
	phone.mu.Unlock()
}
