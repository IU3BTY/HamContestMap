package main

// Stato "dal vivo" ricevuto da N1MM+: contest in uso, nominativo, ruolo (DX o locale),
// banda della radio e cambi di banda (per le regole QSY dei regolamenti).

import (
	"encoding/json"
	"net/http"
	"strings"
	"sync"
	"time"
)

type liveState struct {
	mu          sync.Mutex
	ContestName string  `json:"contestName"` // nome del contest in N1MM+
	MyCall      string  `json:"myCall"`
	RadioBand   int     `json:"radioBand"` // banda della radio (RadioInfo)
	RadioFreq   float64 `json:"radioFreq"` // kHz
	QSOBand     int     `json:"qsoBand"`   // banda dell'ultimo QSO a log
	BandSince   int64   `json:"bandSince"` // ms: primo QSO sulla banda attuale
	PrevBand    int     `json:"prevBand"`
}

var live = &liveState{}

// sceglie il profilo attivo: manuale dalle impostazioni, altrimenti dal contest di N1MM+
var selMu sync.Mutex
var selProfile = "auto" // "auto" o id del profilo
var selRole = "auto"    // auto | dx | local
var lastAuto = defaultProfile

func activeProfile() *Profile {
	selMu.Lock()
	sel := selProfile
	selMu.Unlock()
	if sel != "auto" {
		return getProfile(sel)
	}
	live.mu.Lock()
	cn := live.ContestName
	live.mu.Unlock()
	liveMode.Lock()
	lm := liveMode.m
	liveMode.Unlock()
	if p := waeByMode(pickByMode(cn, profileForContest(cn), lm)); p != nil {
		selMu.Lock()
		lastAuto = p.ID
		selMu.Unlock()
		return p
	}
	catMu.Lock()
	cc, cm := curCat.Contest, curCat.Mode
	catMu.Unlock()
	if p := waeByMode(pickByMode(cc, profileForContest(cc), cm)); p != nil {
		return p
	}
	selMu.Lock()
	defer selMu.Unlock()
	return getProfile(lastAuto)
}

// ruolo della stazione per il profilo: "dx" o "local"
func roleFor(p *Profile) (role string, auto bool) {
	selMu.Lock()
	r := selRole
	selMu.Unlock()
	if r == "dx" || r == "local" {
		return r, false
	}
	live.mu.Lock()
	mc := live.MyCall
	live.mu.Unlock()
	if mc == "" {
		catMu.Lock()
		mc = curCat.MyCall
		catMu.Unlock()
	}
	if p.QSOParty { // stazione nello stato del party se lo scambio inviato e' una sua contea
		catMu.Lock()
		se := curCat.SentExchange
		catMu.Unlock()
		if se != "" && p.findCode(se) != "" {
			return "local", true
		}
		return "dx", true
	}
	if p.LocalCont != "" || len(p.LocalEnts) > 0 { // v1.2.1: WAE (Europa), SAC (Scandinavia), EU DX (paesi UE)
		if mc != "" && p.isLocalStation(mc) {
			return "local", true
		}
		return "dx", true
	}
	if p.World != "" || p.Grid > 0 || p.WPX { // mappe mondiali, locator, prefissi: nessuna differenza tra stazione locale e DX
		return "dx", true
	}
	if mc != "" && p.inCountry(mc) {
		return "local", true
	}
	if mc == "" {
		catMu.Lock()
		se := curCat.SentExchange
		catMu.Unlock()
		if se != "" && p.findCode(se) != "" {
			return "local", true
		}
	}
	return "dx", true
}

func liveContest(name, mycall string) {
	name, mycall = strings.TrimSpace(name), strings.ToUpper(strings.TrimSpace(mycall))
	live.mu.Lock()
	if name != "" {
		live.ContestName = name
	}
	if mycall != "" {
		live.MyCall = mycall
	}
	live.mu.Unlock()
}

// QSO a log dalla stazione: tiene traccia dei cambi di banda
func liveQSOBand(band int) {
	if band == 0 {
		return
	}
	live.mu.Lock()
	if band != live.QSOBand {
		live.PrevBand = live.QSOBand
		live.QSOBand = band
		live.BandSince = time.Now().UnixMilli()
	}
	live.mu.Unlock()
}

type n1mmRadio struct {
	Freq       string `xml:"Freq"`
	TXFreq     string `xml:"TXFreq"`
	RadioNr    string `xml:"RadioNr"`
	ActiveNr   string `xml:"ActiveRadioNr"`
	IsTransmit string `xml:"IsTransmitting"`
	Mode       string `xml:"Mode"`
}

// v1.2.1: modo attuale (radio o ultimo QSO): WAE CW, SSB e RTTY hanno lo stesso nome in N1MM+ (WAEDC)
var liveMode struct {
	sync.Mutex
	m string
}

func setLiveMode(m string) {
	if m = normMode(m); m == "CW" || m == "SSB" || m == "RTTY" {
		liveMode.Lock()
		liveMode.m = m
		liveMode.Unlock()
	}
}

// profilo WAE del modo attuale
// contest con un profilo per modo, scelto dal modo della radio (N1MM+ e DXLog.net a volte mandano un nome solo)
func modeSplit(id string) bool { return strings.HasPrefix(id, "wae") || strings.HasPrefix(id, "ocdx") }

// profilo del modo indicato (categoria del log: CW, SSB, RTTY); altrimenti quello dato
func profileByMode(p *Profile, mode string) *Profile {
	if p == nil || !modeSplit(p.ID) {
		return p
	}
	base := "wae"
	if strings.HasPrefix(p.ID, "ocdx") {
		base = "ocdx"
	}
	m := strings.ToLower(normMode(mode))
	if q := profByID[base+m]; q != nil {
		return q
	}
	return p
}

func waeByMode(p *Profile) *Profile {
	if p == nil || !modeSplit(p.ID) {
		return p
	}
	liveMode.Lock()
	m := liveMode.m
	liveMode.Unlock()
	ids := map[string]string{"CW": "waecw", "SSB": "waessb", "RTTY": "waertty"}
	if strings.HasPrefix(p.ID, "ocdx") { // v1.2.3: Oceania DX, CW e SSB in due fine settimana diversi
		ids = map[string]string{"CW": "ocdxcw", "SSB": "ocdxssb"}
	}
	if q := profByID[ids[m]]; q != nil {
		return q
	}
	return p
}

func liveRadio(r n1mmRadio) {
	if r.ActiveNr != "" && r.RadioNr != "" && r.ActiveNr != r.RadioNr {
		return
	}
	khz := freqKHz(r.Freq) // N1MM+: decine di Hz; DXLog.net: unita' riconosciuta da sola
	if khz <= 0 {
		return
	}
	setLiveMode(r.Mode)
	live.mu.Lock()
	live.RadioFreq = khz
	live.RadioBand = bandFromKHz(khz)
	live.mu.Unlock()
}

func registerLiveHandlers(mux *http.ServeMux) {
	mux.HandleFunc("/api/state", func(w http.ResponseWriter, r *http.Request) {
		if r.Method == http.MethodPost {
			q := r.URL.Query()
			selMu.Lock()
			if v := q.Get("profile"); v != "" && (v == "auto" || profByID[v] != nil) {
				selProfile = v
			}
			if v := q.Get("role"); v == "auto" || v == "dx" || v == "local" {
				selRole = v
			}
			selMu.Unlock()
		}
		p := activeProfile()
		role, auto := roleFor(p)
		live.mu.Lock()
		l := struct {
			ContestName, MyCall string
			RadioBand, QSOBand  int
			RadioFreq           float64
			BandSince           int64
		}{live.ContestName, live.MyCall, live.RadioBand, live.QSOBand, live.RadioFreq, live.BandSince}
		live.mu.Unlock()
		selMu.Lock()
		sp, sr := selProfile, selRole
		selMu.Unlock()
		known := profileForContest(l.ContestName) != nil
		w.Header().Set("Content-Type", "application/json")
		w.Header().Set("Cache-Control", "no-store")
		json.NewEncoder(w).Encode(map[string]any{
			"profile": p.ID, "selProfile": sp, "selRole": sr, "role": role, "roleAuto": auto,
			"contestName": l.ContestName, "contestKnown": known, "myCall": l.MyCall,
			"radioBand": l.RadioBand, "radioFreq": l.RadioFreq, "qsoBand": l.QSOBand,
			"bandSince": l.BandSince, "now": time.Now().UnixMilli(),
		})
	})
	mux.HandleFunc("/profiles.json", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		w.Write(profilesJSON)
	})
	mux.HandleFunc("/maps/", func(w http.ResponseWriter, r *http.Request) {
		id := strings.TrimSuffix(strings.TrimPrefix(r.URL.Path, "/maps/"), ".json")
		if strings.ContainsAny(id, "./\\") {
			http.NotFound(w, r)
			return
		}
		if id == "grids" { // v1.2.4: quadrati di locator attorno alla stazione
			w.Header().Set("Content-Type", "application/json")
			w.Write(gridsMap(r.URL.Query().Get("loc")))
			return
		}
		b, err := webFS.ReadFile("web/maps/" + id + ".json")
		if err != nil {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "application/json")
		w.Write(b)
	})
}
