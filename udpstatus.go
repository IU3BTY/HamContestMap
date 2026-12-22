package main

import (
	"encoding/json"
	"net/http"
	"sync"
	"time"
)

type udpStat struct {
	mu        sync.Mutex
	Port      int              `json:"port"`
	CmdPort   int              `json:"cmdPort"`
	Listening bool             `json:"listening"`
	Err       string           `json:"err"`
	LastMs    int64            `json:"lastMs"`
	LastType  string           `json:"lastType"`
	Counts    map[string]int   `json:"counts"`
	LastBy    map[string]int64 `json:"lastBy"`
}

var us = &udpStat{Counts: map[string]int{}, LastBy: map[string]int64{}}

func udpSeen(kind string) {
	now := time.Now().UnixMilli()
	us.mu.Lock()
	us.LastMs, us.LastType = now, kind
	us.Counts[kind]++
	us.LastBy[kind] = now
	us.mu.Unlock()
}

func registerUDPStatus(mux *http.ServeMux) {
	mux.HandleFunc("/api/udpstatus", func(w http.ResponseWriter, r *http.Request) {
		lg := loggerNow() // v1.2.3: "N1MM+" o "DXLog.net"
		udpMu.Lock()
		from := lastFrom
		udpMu.Unlock()
		closed := lg != "" && loggerClosed(lg, from) // v1.2.3: logger chiuso su questo PC: non piu' "Collegato"
		us.mu.Lock()
		b, _ := json.Marshal(map[string]any{
			"port": us.Port, "cmdPort": n1mmCmdPort, "listening": us.Listening, "err": us.Err,
			"lastMs": us.LastMs, "lastType": us.LastType, "counts": us.Counts, "lastBy": us.LastBy,
			"now": time.Now().UnixMilli(), "logger": lg, "closed": closed,
		})
		us.mu.Unlock()
		w.Header().Set("Content-Type", "application/json")
		w.Write(b)
	})
}
