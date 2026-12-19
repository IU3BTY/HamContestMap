package main

// Profili dei contest (web/profiles.json): quale mappa, quali codici sono moltiplicatori,
// per chi (stazione DX o locale), regole di conteggio e di cambio banda.

import (
	"encoding/json"
	"log"
	"regexp"
	"sort"
	"strings"
)

type BandChange struct {
	Minutes int    `json:"minutes"`
	Who     string `json:"who"`  // MULTI-ONE | MULTI | ALL
	Role    string `json:"role"` // any | dx | local
	Note    string `json:"note"`
}

type CHSource struct {
	URL  string `json:"url"`
	Name string `json:"name"`
}

type Profile struct {
	ID            string                       `json:"id"`
	Title         string                       `json:"title"`
	Full          string                       `json:"full"`
	N1MM          []string                     `json:"n1mm"`
	Map           string                       `json:"map"`
	Unit          string                       `json:"unit"`
	UnitOne       string                       `json:"unitOne"`
	Prefixes      []string                     `json:"prefixes"`
	Exclude       []string                     `json:"exclude"`
	Bands         []int                        `json:"bands"`
	Modes         []string                     `json:"modes"`
	Count         map[string]string            `json:"count"`
	LocalNote     string                       `json:"localNote,omitempty"`
	Aliases       map[string]string            `json:"aliases,omitempty"`
	CallAliases   map[string]map[string]string `json:"callAliases,omitempty"` // v1.2: alias validi solo per certi prefissi (es. XE: BC = Baja California)
	Rare          string                       `json:"rare,omitempty"`
	Extras        map[string]string            `json:"extras,omitempty"`
	ExtraPrefixes []string                     `json:"extraPrefixes,omitempty"`
	PadNumeric    int                          `json:"padNumeric,omitempty"`
	BandChange    *BandChange                  `json:"bandChange,omitempty"`
	CallHistory   *CHSource                    `json:"callHistory,omitempty"`
	CHMatch       []string                     `json:"chMatch,omitempty"` // nomi dei file nell'archivio N1MM+ (regex sullo slug)
	Rules         string                       `json:"rules,omitempty"`
	Setup         bool                         `json:"setup,omitempty"`
	Groups        map[string]string            `json:"groups,omitempty"`   // UBA: sezione -> provincia (la mappa colora la provincia)
	DOK           bool                         `json:"dok,omitempty"`      // WAG: il moltiplicatore e' la prima lettera del DOK
	QSOParty      bool                         `json:"qsoParty,omitempty"` // QSO Party USA: vale lo scambio (contea), non il prefisso
	World         string                       `json:"world,omitempty"`    // v1.2: "cq" / "itu" = zone, "dxcc" = entita' DXCC (mappe mondiali), vale ogni nominativo

	codes map[string]bool // suddivisioni della mappa + extra
}

var profiles []*Profile
var profByID = map[string]*Profile{}
var mapCodes = map[string]map[string]bool{} // mappa -> codici con contorno
var profilesJSON []byte

const defaultProfile = "ari4080"

func loadProfiles() {
	b, err := webFS.ReadFile("web/profiles.json")
	if err != nil {
		log.Fatalf("profiles.json mancante: %v", err)
	}
	var f struct {
		Profiles []*Profile `json:"profiles"`
	}
	if err := json.Unmarshal(b, &f); err != nil {
		log.Fatalf("profiles.json non valido: %v", err)
	}
	profilesJSON = b
	for _, p := range f.Profiles {
		if _, ok := mapCodes[p.Map]; !ok {
			var m struct {
				Shapes map[string]json.RawMessage `json:"shapes"`
			}
			mb, err := webFS.ReadFile("web/maps/" + p.Map + ".json")
			if err != nil {
				log.Printf("Mappa %s mancante per il profilo %s", p.Map, p.ID)
				continue
			}
			json.Unmarshal(mb, &m)
			set := map[string]bool{}
			for k := range m.Shapes {
				set[k] = true
			}
			mapCodes[p.Map] = set
		}
		p.codes = map[string]bool{}
		if len(p.Groups) == 0 { // con i gruppi i moltiplicatori sono solo le sezioni (extra)
			for k := range mapCodes[p.Map] {
				p.codes[k] = true
				if u := strings.ToUpper(k); u != k { // DXCC: "3Y/b" arriva come "3Y/B"
					if p.Aliases == nil {
						p.Aliases = map[string]string{}
					}
					if _, ok := p.Aliases[u]; !ok {
						p.Aliases[u] = k
					}
				}
			}
		}
		for k := range p.Extras {
			p.codes[k] = true
		}
		profiles = append(profiles, p)
		profByID[p.ID] = p
	}
	log.Printf("Profili contest caricati: %d", len(profiles))
}

// profili della prima v1.1 (CW e SSB insieme), ora separati per modo
var legacyPid = map[string]string{"kingea": "kingeacw", "ref": "refcw"}

func splitPid(pid, mode string) string {
	if pid != "kingea" && pid != "ref" {
		return pid
	}
	if strings.EqualFold(mode, "CW") {
		return pid + "cw"
	}
	return pid + "ssb"
}

func getProfile(id string) *Profile {
	if n, ok := legacyPid[id]; ok {
		id = n
	}
	if p := profByID[id]; p != nil {
		return p
	}
	return profByID[defaultProfile]
}

// profilo che corrisponde al nome del contest in N1MM+
func profileForContest(name string) *Profile {
	n := strings.ToUpper(strings.TrimSpace(name))
	if n == "" {
		return nil
	}
	for _, p := range profiles {
		for _, x := range p.N1MM {
			if strings.EqualFold(x, n) {
				return p
			}
		}
	}
	// UDC con nome simile (es. "UDC_ARI-80-40" o "ARI-80-40 2026")
	for _, p := range profiles {
		for _, x := range p.N1MM {
			if len(x) >= 4 && strings.Contains(n, strings.ToUpper(x)) {
				return p
			}
		}
	}
	return nil
}

// ---------- nominativi ----------

var reHasDigit = regexp.MustCompile(`[0-9]`)

// prefisso "effettivo" di un nominativo: IS0/I5ABC -> IS0 ; F/IU3BTY -> F ; IU3BTY/P -> IU3BTY
func effectiveCall(call string) string {
	c := strings.ToUpper(strings.TrimSpace(call))
	parts := strings.Split(c, "/")
	if len(parts) == 1 {
		return c
	}
	base := parts[0]
	for _, p := range parts {
		if len(p) >= len(base) { // a parita' vale l'ultimo: CE0Y/K1ZZ -> CE0Y
			base = p
		}
	}
	for _, p := range parts {
		if p == base {
			continue
		}
		switch p {
		case "P", "M", "MM", "AM", "QRP", "A", "B", "LH", "J":
			continue
		}
		if len(p) == 1 && reHasDigit.MatchString(p) { // IU3BTY/5 -> resta italiano
			continue
		}
		if len(p) <= 4 { // prefisso di un altro paese
			return p
		}
	}
	return base
}

func (p *Profile) inCountry(call string) bool {
	c := effectiveCall(call)
	if c == "" {
		return false
	}
	if p.QSOParty || p.World != "" { // QSO Party: decide la contea; mappe mondiali: vale ogni nominativo
		return true
	}
	for _, x := range p.Exclude {
		if strings.HasPrefix(c, x) {
			return false
		}
	}
	for _, x := range p.Prefixes {
		if strings.HasPrefix(c, x) {
			return true
		}
	}
	return false
}

// moltiplicatore extra legato al prefisso (es. Coupe du REF: FM, FG... per le stazioni d'oltremare)
func (p *Profile) prefixExtra(call string) string {
	c := effectiveCall(call)
	for _, x := range p.ExtraPrefixes {
		if strings.HasPrefix(c, x) {
			return x
		}
	}
	return ""
}

var reRST = regexp.MustCompile(`^[1-5][1-9N][1-9N]?$`)
var reDOK = regexp.MustCompile(`^[A-Z][0-9]{2}$`)

func (p *Profile) norm(c string) string {
	c = strings.ToUpper(strings.TrimSpace(c))
	if a, ok := p.Aliases[c]; ok {
		c = a
	}
	if p.World != "" && c != "" && strings.Trim(c, "0123456789") == "" { // zone: "05" = "5"
		if t := strings.TrimLeft(c, "0"); t != "" {
			c = t
		}
	}
	if p.PadNumeric > 0 && c != "" && len(c) < p.PadNumeric && strings.Trim(c, "0123456789") == "" {
		c = strings.Repeat("0", p.PadNumeric-len(c)) + c
	}
	return c
}

// codice della suddivisione dai campi dello scambio
func (p *Profile) findCode(cands ...string) string {
	for _, c := range cands {
		if v := p.norm(c); p.codes[v] {
			return v
		}
	}
	for _, c := range cands {
		toks := strings.FieldsFunc(strings.ToUpper(c), func(r rune) bool { return r == ' ' || r == '/' || r == ',' || r == ';' })
		var valid []string
		for _, t := range toks {
			if p.DOK && reDOK.MatchString(t) && p.codes[t[:1]] { // DOK "C12" -> distretto C
				valid = append(valid, t[:1])
			} else if v := p.norm(t); p.codes[v] && !p.DOK {
				valid = append(valid, v)
			} else if p.DOK && (t == "Z" || v == "Z") {
				valid = append(valid, "Z")
			}
		}
		if len(valid) == 1 {
			return valid[0]
		}
		if len(valid) > 1 { // es. "59 75": scarta il rapporto, tieni l'ultimo
			for i := len(valid) - 1; i >= 0; i-- {
				if !reRST.MatchString(valid[i]) {
					return valid[i]
				}
			}
			return valid[len(valid)-1]
		}
	}
	return ""
}

// codice del QSO: prefisso speciale oppure scambio
func (p *Profile) codeFor(call string, cands ...string) string {
	if x := p.prefixExtra(call); x != "" {
		return x
	}
	if len(p.CallAliases) > 0 { // alias che dipendono dal prefisso del nominativo
		c := effectiveCall(call)
		for pfx, m := range p.CallAliases {
			hit := false
			for _, x := range strings.Fields(pfx) {
				if strings.HasPrefix(c, x) {
					hit = true
					break
				}
			}
			if !hit {
				continue
			}
			out := make([]string, len(cands))
			for i, v := range cands {
				u := strings.ToUpper(strings.TrimSpace(v))
				if a, ok := m[u]; ok {
					u = a
				} else {
					toks := strings.Fields(u)
					for j, t := range toks {
						if a, ok := m[t]; ok {
							toks[j] = a
						}
					}
					u = strings.Join(toks, " ")
				}
				out[i] = u
			}
			cands = out
			break
		}
	}
	return p.findCode(cands...)
}

func (p *Profile) hasBand(b int) bool {
	for _, x := range p.Bands {
		if x == b {
			return true
		}
	}
	return false
}

func profileIDs() []string {
	var out []string
	for _, p := range profiles {
		out = append(out, p.ID)
	}
	sort.Strings(out)
	return out
}
