package main

// v1.2: tabella dei prefissi DXCC (file CTY di AD1C, web/cty.json) per riconoscere entita' e zone
// dal nominativo: serve alle mappe mondiali (DXCC, zone CQ/ITU) per gli spot e quando lo scambio manca.

import (
	"encoding/json"
	"strconv"
	"strings"
	"sync"
)

type ctyEntity struct {
	Name string  `json:"name"`
	CQ   int     `json:"cq"`
	ITU  int     `json:"itu"`
	Cont string  `json:"cont"`
	Lat  float64 `json:"lat"`
	Lon  float64 `json:"lon"` // est positivo
}

// v1.2.2: continente e posizione (centro dell'entita' DXCC) dal nominativo: filtri Continente e Direzione degli spot
func ctyPos(call string) (cont string, lat, lon float64, ok bool) {
	ent, _, _ := ctyLookup(call)
	if ent == "" {
		return "", 0, 0, false
	}
	e, found := ctyEnt(ent)
	if !found {
		return "", 0, 0, false
	}
	return e.Cont, e.Lat, e.Lon, true
}

// ctyEnt: dati dell'entita' DXCC (con il lucchetto: la tabella puo' essere aggiornata mentre il programma gira)
func ctyEnt(ent string) (ctyEntity, bool) {
	ctyLoad()
	cty.mu.RLock()
	defer cty.mu.RUnlock()
	e, ok := cty.ents[ent]
	return e, ok
}

var cty struct {
	once   sync.Once
	mu     sync.RWMutex // v1.2.3: la tabella si aggiorna dal file CTY nuovo senza riavviare
	ents   map[string]ctyEntity
	pfx    map[string][3]any
	maxLen int
}

func ctyLoad() {
	cty.once.Do(func() {
		var raw struct {
			Entities map[string]ctyEntity `json:"entities"`
			Prefixes map[string][]any     `json:"prefixes"`
		}
		b, err := webFS.ReadFile("web/cty.json")
		if err == nil {
			json.Unmarshal(b, &raw)
		}
		cty.ents = raw.Entities
		cty.pfx = map[string][3]any{}
		for k, v := range raw.Prefixes {
			if len(v) == 3 {
				cty.pfx[k] = [3]any{v[0], v[1], v[2]}
				if len(k) > cty.maxLen && !strings.HasPrefix(k, "=") {
					cty.maxLen = len(k)
				}
			}
		}
		ctyLoadLocal() // v1.2.3: file CTY piu' recente accanto al programma, se c'e'
	})
}

// ctyLookup: entita' (prefisso principale, come <countryprefix> di N1MM+), zona CQ e ITU del nominativo
func ctyLookup(call string) (ent string, cq, itu int) {
	ctyLoad()
	c := strings.ToUpper(strings.TrimSpace(call))
	num := func(x any) int {
		switch v := x.(type) {
		case float64:
			return int(v)
		case string:
			n, _ := strconv.Atoi(v)
			return n
		}
		return 0
	}
	cty.mu.RLock()
	defer cty.mu.RUnlock()
	if v, ok := cty.pfx["="+c]; ok { // nominativo esatto
		return v[0].(string), num(v[1]), num(v[2])
	}
	e := effectiveCall(c)
	if strings.HasSuffix(c, "/MM") || strings.HasSuffix(c, "/AM") {
		return "", 0, 0
	}
	for n := min(len(e), cty.maxLen); n > 0; n-- {
		if v, ok := cty.pfx[e[:n]]; ok {
			return v[0].(string), num(v[1]), num(v[2])
		}
	}
	return "", 0, 0
}

// codice per le mappe mondiali ricavato dal solo nominativo
func (p *Profile) worldCodeFromCall(call string) string {
	ent, cq, itu := ctyLookup(call)
	var c string
	switch p.World {
	case "dxcc":
		c = ent
	case "wae": // v1.2.1: aree di nominativo (W1..W0, VE1..VE0, JA0..JA9 ...) oppure entita'
		if a := p.areaCode(call); a != "" {
			return a
		}
		c = ent
	case "cq":
		if cq > 0 {
			c = strconv.Itoa(cq)
		}
	case "itu":
		if itu > 0 {
			c = strconv.Itoa(itu)
		}
	}
	if c != "" && p.codes[p.norm(c)] {
		return p.norm(c)
	}
	return ""
}

// v1.2.1: WAE -> entita' DXCC (N1MM+ nei contest WAE manda IT9, GM/S...)
var waeToDxcc = map[string]string{"IT9": "I", "IG9": "I", "GM/S": "GM", "JW/B": "JW", "TA1": "TA", "4U1V": "OE"}

// paese DXCC del QSO per i contest che contano anche i paesi: quello di N1MM+ (countryprefix) o dal prefisso
func (p *Profile) ctryOf(call, countryPrefix string) string {
	if p.Dxcc == nil {
		return ""
	}
	ctyLoad()
	if cp := strings.ToUpper(strings.TrimSpace(countryPrefix)); cp != "" {
		if d, ok := waeToDxcc[cp]; ok {
			cp = d
		}
		cty.mu.RLock()
		for k := range cty.ents {
			if strings.ToUpper(k) == cp {
				cty.mu.RUnlock()
				return k
			}
		}
		cty.mu.RUnlock()
	}
	ent, _, _ := ctyLookup(call)
	return ent
}

// v1.2.1: zona CQ del QSO per i contest con la scheda delle zone: quella di N1MM+ o dal prefisso
func (p *Profile) zoneOf(call, n1mmZone string) string {
	if p.Zones == nil || p.Zones.Kind == "none" { // "none": altra vista degli stessi moltiplicatori (ARI Sezioni: province)
		return ""
	}
	z := strings.TrimLeft(strings.TrimSpace(n1mmZone), "0")
	if n, err := strconv.Atoi(z); err == nil && n >= 1 && n <= 40 && p.Zones.Kind != "itu" { // N1MM+ manda la zona CQ
		return z
	}
	_, cq, itu := ctyLookup(call)
	if p.Zones.Kind == "itu" {
		cq = itu
	}
	if cq > 0 {
		return strconv.Itoa(cq)
	}
	return ""
}

// v1.2.1: QSO salvati con le versioni precedenti
var mergedPid = map[string]string{"cqwwcwc": "cqwwcw", "cqwwssbc": "cqwwssb", "cqwwrttyz": "cqwwrtty"}

func migrateQSO(q QSO) QSO {
	if n, ok := mergedPid[q.Pid]; ok {
		_, cq, _ := ctyLookup(q.Call)
		switch q.Pid {
		case "cqwwcwc", "cqwwssbc": // mappa DXCC: il codice era il paese
			q.Ctry = q.Prov
			q.Prov = ""
			if cq > 0 {
				q.Prov = strconv.Itoa(cq)
			}
		case "cqwwrttyz": // mappa delle zone: il codice era la zona
			q.Zone = q.Prov
			q.Prov = ""
		}
		q.Pid = n
	}
	p := profByID[q.Pid]
	if p == nil {
		return q
	}
	if q.Ctry == "" && p.Dxcc != nil {
		q.Ctry = p.ctryOf(q.Call, "")
	}
	if q.Zone == "" && p.Zones != nil {
		q.Zone = p.zoneOf(q.Call, "")
	}
	return q
}
