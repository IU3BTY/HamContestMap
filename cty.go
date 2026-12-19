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
	Name string `json:"name"`
	CQ   int    `json:"cq"`
	ITU  int    `json:"itu"`
	Cont string `json:"cont"`
}

var cty struct {
	once   sync.Once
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
