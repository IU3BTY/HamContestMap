package main

import (
	"encoding/json"
	"log"
	"net/http"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"sync"
	"time"
)

// categoria del contest in uso, letta dalla tabella ContestInstance di N1MM+
type Category struct {
	Nr           string `json:"nr"`
	Contest      string `json:"contest"`
	Operator     string `json:"operator"`
	Band         string `json:"band"` // ALL, 80M, 40M ...
	Mode         string `json:"mode"` // CW, SSB, RTTY, MIXED ...
	Power        string `json:"power"`
	Transmitter  string `json:"transmitter"`
	MyCall       string `json:"myCall"`
	SentExchange string `json:"sentExchange"`
	Profile      string `json:"profile"` // profilo che corrisponde al contest
	Source       string `json:"source"`  // "udp" (contest dell'ultimo QSO) o "db" (log piu' recente)
}

var catMu sync.Mutex
var curCat Category
var udpContestNr string
var catDBKey string
var catInstances []map[string]any

func setUDPContestNr(nr string) {
	nr = strings.TrimSpace(nr)
	if nr == "" || nr == "0" || nr == "-1" {
		return
	}
	catMu.Lock()
	changed := nr != udpContestNr
	udpContestNr = nr
	catMu.Unlock()
	if changed {
		refreshCategory(true)
	}
}

func refreshCategory(force bool) {
	if selectedLogger() == "dxlog" { // v1.2.3: con DXLog.net la categoria e' quella del log .dxn aperto
		if !dxlogActive() {
			return
		}
		path := dxnCurrent()
		if path == "" {
			return
		}
		c, ok := dxnCategory(path)
		if !ok {
			return
		}
		catMu.Lock()
		if c != curCat {
			curCat = c
			log.Printf("Categoria DXLog.net: %s %s %s %s %s (contest %s, %s)", c.Operator, c.Transmitter, c.Band, c.Mode, c.Power, c.Contest, filepath.Base(path))
		}
		catMu.Unlock()
		return
	}
	dbs := listDBs()
	if len(dbs) == 0 {
		return
	}
	path := dbs[0].Path
	key := path + "|" + dbs[0].Mod
	catMu.Lock()
	need := force || key != catDBKey || catInstances == nil
	catMu.Unlock()
	if key != catDBKey || catInstances == nil {
		db, err := openSQLite(path)
		if err != nil {
			return
		}
		tabs, err := db.tables()
		if err != nil {
			return
		}
		t, ok := tabs["contestinstance"]
		if !ok {
			return
		}
		var rows []map[string]any
		db.rows(t, func(m map[string]any) { rows = append(rows, m) })
		catMu.Lock()
		catInstances, catDBKey = rows, key
		catMu.Unlock()
		need = true
	}
	if !need {
		return
	}
	catMu.Lock()
	defer catMu.Unlock()
	var pickRow map[string]any
	src := "db"
	if udpContestNr != "" {
		for _, r := range catInstances {
			if asString(pick(r, "contestnr")) == udpContestNr {
				pickRow, src = r, "udp"
			}
		}
	}
	if pickRow == nil { // log creato piu' di recente
		best := -1 << 62
		for _, r := range catInstances {
			id, _ := strconv.Atoi(asString(pick(r, "contestid", "_rowid")))
			if id > best {
				best, pickRow = id, r
			}
		}
	}
	if pickRow == nil {
		return
	}
	c := Category{
		Nr:           asString(pick(pickRow, "contestnr")),
		Contest:      asString(pick(pickRow, "contestname")),
		Operator:     strings.ToUpper(asString(pick(pickRow, "operatorcategory"))),
		Band:         strings.ToUpper(asString(pick(pickRow, "bandcategory"))),
		Mode:         strings.ToUpper(asString(pick(pickRow, "modecategory"))),
		Power:        strings.ToUpper(asString(pick(pickRow, "powercategory"))),
		Transmitter:  strings.ToUpper(asString(pick(pickRow, "transmittercategory"))),
		MyCall:       strings.ToUpper(asString(pick(pickRow, "mycall", "stationcall", "call"))),
		SentExchange: strings.ToUpper(asString(pick(pickRow, "sentexchange", "sentexch", "exchange"))),
		Source:       src,
	}
	if p := profileByMode(pickByMode(c.Contest, profileForContest(c.Contest), c.Mode), c.Mode); p != nil {
		c.Profile = p.ID
	}
	if c != curCat {
		curCat = c
		log.Printf("Categoria N1MM+: %s %s %s %s (contest %s n.%s, da %s)", c.Operator, c.Band, c.Mode, c.Power, c.Contest, c.Nr, src)
	}
}

func categoryLoop() {
	for {
		refreshCategory(false)
		if selectedLogger() == "dxlog" { // DXLog.net: si rilegge l'intestazione del log (pochi byte)
			time.Sleep(10 * time.Second)
		} else {
			time.Sleep(30 * time.Second)
		}
	}
}

func registerCategoryHandlers(mux *http.ServeMux) {
	mux.HandleFunc("/api/category", func(w http.ResponseWriter, r *http.Request) {
		catMu.Lock()
		c := curCat
		catMu.Unlock()
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(c)
	})
}

var _ = os.Getenv
