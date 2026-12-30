package main

// v1.2.3: riquadro Propagazione.
// Conta quante stazioni DX diverse sono state spottate (RBN / cluster, dagli spot che manda il Logger)
// per banda e continente negli ultimi minuti. Con il filtro "mio continente" contano solo gli spot
// messi da spotter (skimmer o OM) del tuo continente: dicono cosa si sente dalle tue parti.
// Indici solari (SFI, Kp, A) da NOAA SWPC, solo se il riquadro e' acceso e l'opzione NOAA e' attiva.

import (
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"regexp"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"
)

// v1.2.4: anche WARC, 6 m e 2 m (la tabella mostra solo le bande del contest scelto)
var propBands = []int{160, 80, 40, 30, 20, 17, 15, 12, 10, 50, 144}
var propConts = []string{"EU", "NA", "SA", "AS", "AF", "OC"}

type propSpot struct {
	Call   string
	Band   int
	Cont   string  // continente della stazione spottata
	SpCont string  // continente dello spotter ("" = sconosciuto)
	DB     float64 // segnale in dB riportato dallo skimmer RBN (0 = non indicato)
	HasDB  bool
	T      time.Time
}

var propMu sync.Mutex
var propSpots []propSpot // tutti gli spot delle ultime ore, in ordine di arrivo

const propKeep = 3*time.Hour + 10*time.Minute // storico: fino a 3 ore
const propSlot = 10 * time.Minute             // un quadretto dello storico

var reDB = regexp.MustCompile(`(?i)(-?\d{1,2})\s*dB`)

// spotterCall: "DK8NE-#" -> "DK8NE", "IK4VYX-2" -> "IK4VYX"
func spotterCall(s string) string {
	s = strings.ToUpper(strings.TrimSpace(s))
	if i := strings.IndexAny(s, "-# "); i > 0 {
		s = s[:i]
	}
	return s
}

// propAdd: chiamata per ogni spot ricevuto dal Logger, prima dei filtri del contest
func propAdd(call string, khz float64, spotter, comment string) {
	band := bandFromKHz(khz)
	if band == 0 || call == "" {
		return
	}
	cont, _, _, ok := ctyPos(call)
	if !ok || cont == "" {
		return
	}
	sc := ""
	if sp := spotterCall(spotter); sp != "" {
		sc, _, _, _ = ctyPos(sp)
	}
	e := propSpot{Call: call, Band: band, Cont: cont, SpCont: sc, T: time.Now()}
	if m := reDB.FindStringSubmatch(comment); m != nil {
		if v, err := strconv.ParseFloat(m[1], 64); err == nil {
			e.DB, e.HasDB = v, true
		}
	}
	propMu.Lock()
	propSpots = append(propSpots, e)
	if len(propSpots)%500 == 0 || len(propSpots) > 200000 {
		propPrune(e.T)
	}
	propMu.Unlock()
}

// propPrune: toglie gli spot piu' vecchi dello storico (con il lucchetto preso)
func propPrune(now time.Time) {
	i := 0
	for i < len(propSpots) && now.Sub(propSpots[i].T) > propKeep {
		i++
	}
	if len(propSpots)-i > 200000 {
		i = len(propSpots) - 200000
	}
	if i > 0 {
		propSpots = append([]propSpot(nil), propSpots[i:]...)
	}
}

// ---------- indici solari NOAA ----------

type noaaIdx struct {
	SFI   float64 `json:"sfi"`
	Kp    float64 `json:"kp"`
	A     float64 `json:"a"`
	KpAt  string  `json:"kpAt,omitempty"`  // ora UTC della misura del Kp
	SfiAt string  `json:"sfiAt,omitempty"` // ora UTC della misura del flusso
	Got   int64   `json:"got"`             // ms dell'ultima lettura riuscita (0 = mai)
	Err   string  `json:"err,omitempty"`
}

var noaaMu sync.Mutex
var noaa noaaIdx
var noaaTry time.Time
var noaaBusy bool

const noaaEvery = 30 * time.Minute

var noaaHTTP = &http.Client{Timeout: 15 * time.Second}

func noaaGet(url string) (any, error) {
	req, _ := http.NewRequest("GET", url, nil)
	req.Header.Set("User-Agent", "HamContestMap/"+appVersion)
	r, err := noaaHTTP.Do(req)
	if err != nil {
		return nil, err
	}
	defer r.Body.Close()
	if r.StatusCode != 200 {
		return nil, fmt.Errorf("HTTP %d", r.StatusCode)
	}
	b, err := io.ReadAll(io.LimitReader(r.Body, 4<<20))
	if err != nil {
		return nil, err
	}
	var v any
	if err := json.Unmarshal(b, &v); err != nil {
		return nil, err
	}
	return v, nil
}

func numOf(v any) (float64, bool) {
	switch x := v.(type) {
	case float64:
		return x, true
	case string:
		f, err := strconv.ParseFloat(strings.TrimSpace(x), 64)
		return f, err == nil
	}
	return 0, false
}

// lastRow: ultima riga di una tabella NOAA, come mappa chiave (minuscola) -> valore.
// Accetta sia il formato a oggetti [{"time_tag":..,"Kp":..}] sia quello vecchio a righe con intestazione.
func lastRow(v any) map[string]any {
	switch x := v.(type) {
	case map[string]any:
		return lower(x)
	case []any:
		if len(x) == 0 {
			return nil
		}
		if hdr, ok := x[0].([]any); ok && len(x) > 1 {
			last, _ := x[len(x)-1].([]any)
			out := map[string]any{}
			for i, h := range hdr {
				if hs, ok := h.(string); ok && i < len(last) {
					out[strings.ToLower(hs)] = last[i]
				}
			}
			return out
		}
		for i := len(x) - 1; i >= 0; i-- {
			if m, ok := x[i].(map[string]any); ok {
				return lower(m)
			}
		}
	}
	return nil
}

func lower(m map[string]any) map[string]any {
	out := map[string]any{}
	for k, v := range m {
		out[strings.ToLower(k)] = v
	}
	return out
}

func noaaFetch() {
	n := noaaIdx{}
	var errs []string
	if v, err := noaaGet("https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json"); err != nil {
		errs = append(errs, "Kp: "+err.Error())
	} else if row := lastRow(v); row != nil {
		if f, ok := numOf(row["kp"]); ok {
			n.Kp = f
		}
		if f, ok := numOf(row["a_running"]); ok {
			n.A = f
		}
		n.KpAt, _ = row["time_tag"].(string)
	}
	if v, err := noaaGet("https://services.swpc.noaa.gov/products/summary/10cm-flux.json"); err != nil {
		errs = append(errs, "SFI: "+err.Error())
	} else if row := lastRow(v); row != nil {
		if f, ok := numOf(row["flux"]); ok {
			n.SFI = f
		}
		n.SfiAt, _ = row["time_tag"].(string)
		if n.SfiAt == "" {
			n.SfiAt, _ = row["timestamp"].(string)
		}
	}
	noaaMu.Lock()
	defer noaaMu.Unlock()
	noaaBusy = false
	if n.SFI == 0 && n.KpAt == "" {
		noaa.Err = strings.Join(errs, " · ")
		if noaa.Err == "" {
			noaa.Err = "dati non riconosciuti"
		}
		log.Printf("NOAA: indici solari non letti (%s)", noaa.Err)
		return
	}
	n.Got = time.Now().UnixMilli()
	n.Err = strings.Join(errs, " · ")
	noaa = n
}

// noaaNow: valori attuali; se sono vecchi avvia (in sottofondo) una nuova lettura
func noaaNow(want bool) noaaIdx {
	noaaMu.Lock()
	defer noaaMu.Unlock()
	if want && !noaaBusy {
		old := noaa.Got == 0 || time.Since(time.UnixMilli(noaa.Got)) > noaaEvery
		retry := noaaTry.IsZero() || time.Since(noaaTry) > 5*time.Minute
		if old && (retry || noaa.Got == 0 && time.Since(noaaTry) > time.Minute) {
			noaaTry = time.Now()
			noaaBusy = true
			go noaaFetch()
		}
	}
	return noaa
}

// ---------- API ----------

type propCell struct {
	N     int      `json:"n"`
	Prev  int      `json:"prev"`            // stazioni nella finestra precedente (tendenza)
	DB    *float64 `json:"db,omitempty"`    // segnale medio RBN
	Codes []string `json:"codes,omitempty"` // zone/paesi della mappa del contest con stazioni spottate
	// v1.2.4: anche per le schede Paesi DXCC e Zone (prima i messaggi di Prop Msg mancavano su quelle schede)
	Ents []string `json:"ents,omitempty"`
	CQ   []string `json:"cq,omitempty"`
	ITU  []string `json:"itu,omitempty"`
}

func registerPropHandlers(mux *http.ServeMux) {
	// v1.2.3: finestra sempre in primo piano (solo dal PC: la vista da smartphone non arriva qui)
	mux.HandleFunc("/api/ontop", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			http.Error(w, "POST", 405)
			return
		}
		n := setOnTop(r.URL.Query().Get("on") == "1")
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]int{"windows": n})
	})
	mux.HandleFunc("/api/prop", func(w http.ResponseWriter, r *http.Request) {
		q := r.URL.Query()
		win, _ := strconv.Atoi(q.Get("win"))
		if win < 1 || win > 60 {
			win = 15
		}
		hours, _ := strconv.Atoi(q.Get("hist"))
		if hours < 0 || hours > 3 {
			hours = 3
		}
		// continente della tua stazione: dal Logger, altrimenti dal nominativo che conosce la pagina
		my := ""
		live.mu.Lock()
		my = live.MyCall
		live.mu.Unlock()
		if my == "" {
			my = q.Get("my")
		}
		myCont := ""
		if my != "" {
			myCont, _, _, _ = ctyPos(my)
		}
		filter := q.Get("spot") // "cont" (predefinito) o "all"
		if filter != "all" {
			filter = "cont"
		}
		useCont := filter == "cont" && myCont != ""
		p := getProfile(q.Get("pid"))
		now := time.Now()
		W := time.Duration(win) * time.Minute
		type agg struct {
			cur, prev map[string]bool
			dbSum     float64
			dbN       int
		}
		cells := map[string]*agg{}
		nSlots := hours * 6
		slot0 := now.Truncate(propSlot).Add(-time.Duration(nSlots-1) * propSlot) // inizio del primo quadretto
		hist := map[string]map[int][]map[string]bool{}                           // continente -> banda -> quadretti -> nominativi
		total := 0
		propMu.Lock()
		propPrune(now)
		for _, s := range propSpots {
			if useCont && s.SpCont != "" && s.SpCont != myCont {
				continue
			}
			age := now.Sub(s.T)
			key := fmt.Sprintf("%d|%s", s.Band, s.Cont)
			if age <= 2*W {
				a := cells[key]
				if a == nil {
					a = &agg{cur: map[string]bool{}, prev: map[string]bool{}}
					cells[key] = a
				}
				if age <= W {
					if !a.cur[s.Call] {
						total++
					}
					a.cur[s.Call] = true
					if s.HasDB {
						a.dbSum += s.DB
						a.dbN++
					}
				} else {
					a.prev[s.Call] = true
				}
			}
			if nSlots > 0 && !s.T.Before(slot0) {
				i := int(s.T.Sub(slot0) / propSlot)
				if i >= 0 && i < nSlots {
					hc := hist[s.Cont]
					if hc == nil {
						hc = map[int][]map[string]bool{}
						hist[s.Cont] = hc
					}
					if hc[s.Band] == nil {
						hc[s.Band] = make([]map[string]bool, nSlots)
					}
					if hc[s.Band][i] == nil {
						hc[s.Band][i] = map[string]bool{}
					}
					hc[s.Band][i][s.Call] = true
				}
			}
		}
		propMu.Unlock()
		out := map[string]propCell{}
		for key, a := range cells {
			c := propCell{N: len(a.cur), Prev: len(a.prev)}
			if a.dbN > 0 {
				v := float64(int(a.dbSum/float64(a.dbN) + 0.5))
				c.DB = &v
			}
			codes := map[string]bool{}
			ents, cqs, itus := map[string]bool{}, map[string]bool{}, map[string]bool{}
			for call := range a.cur {
				if ent, cq, itu := ctyLookup(call); ent != "" {
					ents[ent] = true
					if cq > 0 {
						cqs[strconv.Itoa(cq)] = true
					}
					if itu > 0 {
						itus[strconv.Itoa(itu)] = true
					}
				}
				code := ""
				if p != nil && p.WPX { // v1.2.4: prefisso WPX
					code = p.wpxCode(call)
				}
				if code == "" {
					code = p.prefixExtra(call)
				}
				if code == "" && p.World != "" {
					code = p.worldCodeFromCall(call)
				}
				if code == "" && p.inCountry(call) {
					code = ch.lookup(p, call)
				}
				if code != "" {
					codes[code] = true
				}
			}
			for code := range codes {
				c.Codes = append(c.Codes, code)
			}
			sort.Strings(c.Codes)
			for _, x := range []struct {
				m   map[string]bool
				dst *[]string
			}{{ents, &c.Ents}, {cqs, &c.CQ}, {itus, &c.ITU}} {
				for k := range x.m {
					*x.dst = append(*x.dst, k)
				}
				sort.Strings(*x.dst)
			}
			out[key] = c
		}
		hOut := map[string]map[string][]int{}
		for cont, hb := range hist {
			hOut[cont] = map[string][]int{}
			for band, sl := range hb {
				v := make([]int, nSlots)
				for i, m := range sl {
					v[i] = len(m)
				}
				hOut[cont][strconv.Itoa(band)] = v
			}
		}
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]any{
			"bands": propBands, "conts": propConts, "cells": out, "total": total,
			"win": win, "myCont": myCont, "filter": filter, "useCont": useCont,
			"hist": hOut, "histStart": slot0.UnixMilli(), "histSlot": propSlot.Milliseconds(), "histN": nSlots,
			"noaa": noaaNow(q.Get("noaa") == "1"), "now": now.UnixMilli(),
		})
	})
}
