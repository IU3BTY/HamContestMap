package main

// v1.2.4: contest a locator (campi e quadrati Maidenhead) e contest a prefissi (CQ WPX, All Asian).

import (
	"encoding/json"
	"fmt"
	"math"
	"regexp"
	"strings"
	"sync"
)

var reGrid = regexp.MustCompile(`^[A-R]{2}[0-9]{2}([A-X]{2})?$`)

// locator dallo scambio: "JN65", "jn65bu", "599 JN65" -> "JN65" (n = 4) oppure "JN" (n = 2)
func gridOf(s string, n int) string {
	for _, t := range strings.FieldsFunc(strings.ToUpper(s), func(r rune) bool { return r == ' ' || r == ',' || r == ';' || r == '/' }) {
		if reGrid.MatchString(t) {
			if n == 2 {
				return t[:2]
			}
			return t[:4]
		}
	}
	return ""
}

// ---------- prefissi WPX (regolamento CQ WPX) ----------

var wpxIgnore = map[string]bool{"P": true, "M": true, "MM": true, "AM": true, "A": true, "E": true, "J": true, "R": true, "QRP": true, "QRPP": true, "LH": true, "B": true, "T": true, "PM": true}

func hasDigit(s string) bool {
	return strings.IndexFunc(s, func(r rune) bool { return r >= '0' && r <= '9' }) >= 0
}

// prefisso di un nominativo senza barre: tutto fino all'ultima cifra prima delle lettere finali (IU3BTY -> IU3, 4X4AA -> 4X4);
// senza cifre: le prime due lettere + 0 (XEFTJW -> XE0)
func wpxOfCall(c string) string {
	if !hasDigit(c) {
		if len(c) >= 2 {
			return c[:2] + "0"
		}
		return ""
	}
	i := len(c)
	for i > 0 && c[i-1] >= 'A' && c[i-1] <= 'Z' {
		i--
	}
	if i == 0 {
		return ""
	}
	return c[:i]
}

func wpxPrefix(call string) string {
	c := strings.ToUpper(strings.TrimSpace(call))
	if c == "" {
		return ""
	}
	parts := strings.Split(c, "/")
	home := ""
	for _, x := range parts { // nominativo "di casa": la parte piu' lunga con una cifra
		if hasDigit(x) && len(x) > len(home) && !(len(x) == 1) {
			home = x
		}
	}
	if home == "" {
		home = parts[0]
	}
	digit, port := "", ""
	for _, x := range parts {
		if x == home || x == "" || wpxIgnore[x] {
			continue
		}
		if len(x) == 1 && x[0] >= '0' && x[0] <= '9' { // K1ABC/4 -> K4
			digit = x
			continue
		}
		port = x // PA/N8BJQ, VP2V/K1ABC
	}
	pre := ""
	if port != "" {
		if hasDigit(port) {
			pre = wpxOfCall(port)
			if pre == "" {
				pre = port
			}
		} else {
			pre = port + "0" // PA/N8BJQ -> PA0
		}
	} else {
		pre = wpxOfCall(home)
	}
	if digit != "" && pre != "" { // la cifra dopo la barra sostituisce l'ultima cifra del prefisso
		j := strings.LastIndexFunc(pre, func(r rune) bool { return r >= '0' && r <= '9' })
		if j >= 0 {
			pre = pre[:j] + digit + pre[j+1:]
		}
	}
	return pre
}

func liveMyCall() string {
	live.mu.Lock()
	mc := live.MyCall
	live.mu.Unlock()
	if mc == "" {
		catMu.Lock()
		mc = curCat.MyCall
		catMu.Unlock()
	}
	return mc
}

// moltiplicatore del QSO: prefisso WPX; All Asian: per le stazioni asiatiche (ruolo "local") il paese DXCC,
// per le altre solo i prefissi asiatici
func (p *Profile) wpxCode(call string) string {
	ent, _, _ := ctyLookup(call)
	if p.LocalCont != "" {
		if mc := liveMyCall(); mc != "" && p.isLocalStation(mc) {
			return ent
		}
	}
	if len(p.WPXEnts) > 0 { // v1.2.4: YB DX: le stazioni indonesiane contano tutti i prefissi, le altre solo quelli indonesiani
		if mc := liveMyCall(); mc != "" && p.isLocalStation(mc) {
			return wpxPrefix(call)
		}
		for _, x := range p.WPXEnts {
			if x == ent {
				return wpxPrefix(call)
			}
		}
		return ""
	}
	if p.WPXCont != "" {
		e, ok := ctyEnt(ent)
		if !ok || e.Cont != p.WPXCont {
			return ""
		}
	}
	return wpxPrefix(call)
}

// ---------- mappa dei quadrati di locator attorno alla stazione ----------

const gMSC = 2400.0 / 360

func gMillerY(lat float64) float64 {
	lat = math.Max(-84, math.Min(84, lat))
	return -1.25 / (math.Pi / 180) * math.Log(math.Tan(math.Pi/4+0.4*lat*math.Pi/180))
}

var gMY0 = gMillerY(84)

func gProj(lon, lat float64) (float64, float64) {
	return (lon+180)*gMSC + 40, (gMillerY(lat)-gMY0)*gMSC + 40
}

var coastOnce sync.Once
var coastRings [][][2]float64 // contorni dei continenti (mappa delle zone CQ), in unita' della mappa mondiale

func loadCoast() {
	// v1.2.4: confini e coste dettagliati (Natural Earth 10m semplificato), solo per la mappa dei quadrati
	b, err := webFS.ReadFile("web/maps/gridland.json")
	if err != nil {
		return
	}
	var m struct {
		Rings [][]float64 `json:"rings"`
	}
	if json.Unmarshal(b, &m) != nil {
		return
	}
	for _, r := range m.Rings {
		ring := make([][2]float64, 0, len(r)/2)
		for i := 0; i+1 < len(r); i += 2 {
			ring = append(ring, [2]float64{r[i] / 10, r[i+1] / 10})
		}
		coastRings = append(coastRings, ring)
	}
}

// campo del locator (o del nominativo, se manca): indici di longitudine e latitudine 0..17
func locField(loc string) (int, int, bool) {
	l := strings.ToUpper(strings.TrimSpace(loc))
	if len(l) < 2 || l[0] < 'A' || l[0] > 'R' || l[1] < 'A' || l[1] > 'R' {
		return 0, 0, false
	}
	return int(l[0] - 'A'), int(l[1] - 'A'), true
}

func gridsMap(loc string) []byte {
	coastOnce.Do(loadCoast)
	// v1.2.4: finestra di 25 x 19 quadrati centrata sul tuo (circa +-2400 km est-ovest e +-1000 km nord-sud a 45 gradi):
	// copre tropo, sporadico E e meteor scatter; i quadrati piu' lontani contano lo stesso ma non sono disegnati
	cx, cy := 9*10+6, 13*10+5 // senza locator: JN65 (Europa centrale)
	if fx, fy, ok := locField(loc); ok {
		cx, cy = fx*10+4, fy*10+5
		if l := strings.ToUpper(strings.TrimSpace(loc)); len(l) >= 4 && l[2] >= '0' && l[2] <= '9' && l[3] >= '0' && l[3] <= '9' {
			cx, cy = fx*10+int(l[2]-'0'), fy*10+int(l[3]-'0')
		}
	}
	const HW, HH = 12, 9
	ry0, ry1 := cy-HH, cy+HH
	if ry0 < 6 {
		ry0, ry1 = 6, 6+2*HH
	}
	if ry1 > 173 {
		ry0, ry1 = 173-2*HH, 173
	}
	lon0, lon1 := float64((cx-HW)*2-180), float64((cx+HW+1)*2-180)
	lat0, lat1 := float64(ry0-90), float64(ry1+1-90)
	X0, Y1 := gProj(lon0, lat0)
	X1, Y0 := gProj(lon1, lat1)
	sc := 2400 / math.Max(X1-X0, Y1-Y0)
	px := func(x, y float64) (int, int) { return int(math.Round((x-X0)*sc)) + 40, int(math.Round((y-Y0)*sc)) + 40 }
	shapes := map[string]any{}
	names := map[string]string{}
	for gxs := cx - HW; gxs <= cx+HW; gxs++ {
		for gys := ry0; gys <= ry1; gys++ {
			w := ((gxs % 180) + 180) % 180
			code := fmt.Sprintf("%c%c%d%d", 'A'+w/10, 'A'+gys/10, w%10, gys%10)
			lo, la := float64(gxs*2-180), float64(gys-90)
			ax, ay := gProj(lo, la+1)
			bx, by := gProj(lo+2, la)
			x0, y0 := px(ax, ay)
			x1, y1 := px(bx, by)
			shapes[code] = map[string]any{
				"d":     fmt.Sprintf("M%d %dH%dV%dH%dZ", x0, y0, x1, y1, x0),
				"label": []float64{math.Round(float64(x0+x1)/8*10) / 10, math.Round(float64(y0+y1)/8*10) / 10},
			}
			names[code] = code
		}
	}
	// coste ritagliate attorno alla zona
	var sb strings.Builder
	mx, my := (X1-X0)*0.05, (Y1-Y0)*0.05
	inside := func(q [2]float64) bool { return q[0] >= X0-mx && q[0] <= X1+mx && q[1] >= Y0-my && q[1] <= Y1+my }
	for _, r := range coastRings {
		// solo i tratti dentro la zona (piu' un punto prima e uno dopo), come linee aperte
		pen := false
		for i, q := range r {
			in := inside(q) || (i+1 < len(r) && inside(r[i+1]))
			if !in && !(pen && i > 0 && inside(r[i-1])) {
				pen = false
				continue
			}
			x, y := px(q[0], q[1])
			if !pen {
				fmt.Fprintf(&sb, "M%d %d", x, y)
				pen = true
			} else {
				fmt.Fprintf(&sb, "L%d %d", x, y)
			}
		}
	}
	W, H := (X1-X0)*sc+80, (Y1-Y0)*sc+80
	out := map[string]any{
		"shapes": shapes, "names": names, "foreign": map[string]any{},
		"overlay":  map[string]any{"coast": map[string]string{"d": sb.String()}},
		"viewBox":  []int{-10, -10, int(math.Round(W/4 + 20)), int(math.Round(H/4 + 20))},
		"nolabels": false, "grid": 4, "labelScale": 0.6,
		"source": "Quadrati Maidenhead calcolati; confini e coste: Natural Earth 10m (pubblico dominio)",
	}
	b, _ := json.Marshal(out)
	return b
}
