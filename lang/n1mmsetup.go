package main

// Configurazione di N1MM+ per il Contest ARI 40/80: i file (UDC, SEC, call history)
// sono incorporati nel programma; si possono scaricare o installare nella cartella
// utente di N1MM+ (con copia di sicurezza dei file già presenti e diversi).

import (
	"bytes"
	"embed"
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"net/url"
	"os"
	"path/filepath"
	"strings"
	"time"
)

type setupFile struct {
	Name   string `json:"name"`   // nome del file
	Sub    string `json:"sub"`    // sottocartella di N1MM+
	Desc   string `json:"desc"`   // descrizione
	State  string `json:"state"`  // assente | uguale | diverso | ?
	Result string `json:"result"` // esito dell'installazione
}

var setupFiles = []setupFile{
	{Name: "ARI-80-40.udc", Sub: "UserDefinedContests", Desc: "contest ARI 80/40 (User Defined Contest)"},
	{Name: "ARI.sec", Sub: "SupportFiles", Desc: "elenco delle province (moltiplicatori)"},
	{Name: "ARI-40-80 call history.txt", Sub: "CallHistoryFiles", Desc: "call history nominativo → provincia"},
}

// file di configurazione N1MM+: cartella visibile nel repository, incorporata nell'exe
//
//go:embed "N1MM+ configurazione ARI 40-80"
var n1mmCfgFS embed.FS

const n1mmCfgDir = "N1MM+ configurazione ARI 40-80"

func setupData(name string) ([]byte, error) { return n1mmCfgFS.ReadFile(n1mmCfgDir + "/" + name) }

// cartella utente di N1MM+: quella del database in uso, altrimenti la prima trovata
func n1mmUserFolder() string {
	for _, d := range listDBs() {
		if d.InUse && strings.EqualFold(filepath.Base(filepath.Dir(d.Path)), "Databases") {
			return filepath.Dir(filepath.Dir(d.Path))
		}
	}
	for _, d := range n1mmUserDirs() {
		for _, s := range []string{"UserDefinedContests", "SupportFiles", "Databases", "CallHistoryFiles"} {
			if st, err := os.Stat(filepath.Join(d, s)); err == nil && st.IsDir() {
				return d
			}
		}
	}
	return ""
}

func setupStatus(dir string) []setupFile {
	out := make([]setupFile, len(setupFiles))
	copy(out, setupFiles)
	for i := range out {
		if dir == "" {
			out[i].State = "?"
			continue
		}
		want, _ := setupData(out[i].Name)
		have, err := os.ReadFile(filepath.Join(dir, out[i].Sub, out[i].Name))
		switch {
		case err != nil:
			out[i].State = "assente"
		case bytes.Equal(have, want):
			out[i].State = "uguale"
		default:
			out[i].State = "diverso"
		}
	}
	return out
}

func setupInstall(dir string) ([]setupFile, error) {
	if st, err := os.Stat(dir); err != nil || !st.IsDir() {
		return nil, fmt.Errorf("cartella non trovata: %s", dir)
	}
	out := setupStatus(dir)
	stamp := time.Now().Format("20060102-150405")
	for i, f := range out {
		data, err := setupData(f.Name)
		if err != nil {
			out[i].Result = "errore: " + err.Error()
			continue
		}
		sub := filepath.Join(dir, f.Sub)
		if err := os.MkdirAll(sub, 0755); err != nil {
			out[i].Result = "errore: " + err.Error()
			continue
		}
		dst := filepath.Join(sub, f.Name)
		switch f.State {
		case "uguale":
			out[i].Result = "già aggiornato"
			continue
		case "diverso":
			bak := dst + ".bak-" + stamp
			if err := os.Rename(dst, bak); err != nil {
				out[i].Result = "errore copia di sicurezza: " + err.Error()
				continue
			}
			out[i].Result = "aggiornato (vecchio salvato come " + filepath.Base(bak) + ")"
		default:
			out[i].Result = "installato"
		}
		if err := os.WriteFile(dst, data, 0644); err != nil {
			out[i].Result = "errore: " + err.Error()
			continue
		}
		out[i].State = "uguale"
		log.Printf("Configurazione N1MM+: %s -> %s (%s)", f.Name, sub, out[i].Result)
	}
	return out, nil
}

func registerSetupHandlers(mux *http.ServeMux) {
	mux.HandleFunc("/api/n1mm/setup", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		dir := strings.TrimSpace(r.URL.Query().Get("dir"))
		auto := n1mmUserFolder()
		if dir == "" {
			dir = auto
		}
		if r.Method == http.MethodPost {
			files, err := setupInstall(dir)
			if err != nil {
				w.WriteHeader(400)
				json.NewEncoder(w).Encode(map[string]any{"error": err.Error(), "dir": dir})
				return
			}
			json.NewEncoder(w).Encode(map[string]any{"dir": dir, "auto": auto, "files": files})
			return
		}
		json.NewEncoder(w).Encode(map[string]any{"dir": dir, "auto": auto, "files": setupStatus(dir)})
	})
	mux.HandleFunc("/n1mm/file", func(w http.ResponseWriter, r *http.Request) {
		name := r.URL.Query().Get("name")
		for _, f := range setupFiles {
			if f.Name == name {
				b, err := setupData(name)
				if err != nil {
					http.Error(w, err.Error(), 500)
					return
				}
				w.Header().Set("Content-Type", "application/octet-stream")
				w.Header().Set("Content-Disposition", "attachment; filename*=UTF-8''"+url.PathEscape(name))
				w.Write(b)
				return
			}
		}
		http.NotFound(w, r)
	})
}
