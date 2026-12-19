package main

// Geometria della finestra (dimensioni, posizione, massimizzata) salvata dalla pagina
// nella chiave "hcmwin" delle impostazioni, riusata all'avvio successivo.

import (
	"encoding/json"
	"os"
	"path/filepath"
)

type winGeom struct {
	W   int  `json:"w"`
	H   int  `json:"h"`
	X   int  `json:"x"`
	Y   int  `json:"y"`
	Max bool `json:"max"`
}

func savedWindow() (winGeom, bool) {
	var g winGeom
	b, err := os.ReadFile(filepath.Join(appDir, appFile+"_settings.json"))
	if err != nil {
		return g, false
	}
	var set map[string]string
	if json.Unmarshal(b, &set) != nil || set["hcmwin"] == "" {
		return g, false
	}
	if json.Unmarshal([]byte(set["hcmwin"]), &g) != nil {
		return g, false
	}
	if g.W < 500 || g.H < 350 || g.W > 10000 || g.H > 8000 {
		return g, false
	}
	// finestra rimasta fuori da tutti gli schermi: riparte in alto a sinistra
	if g.X < -4000 || g.X > 12000 || g.Y < -200 || g.Y > 8000 {
		g.X, g.Y = 40, 40
	}
	return g, true
}
