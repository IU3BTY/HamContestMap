package main

import (
	"fmt"
	"regexp"
	"strconv"
	"strings"
)

var reCall = regexp.MustCompile(`^([A-Z0-9]{1,4}/)?[A-Z0-9]{0,3}[0-9][A-Z0-9]*[A-Z](/[A-Z0-9]{1,4})?$`)

func looksCabrillo(s string) bool {
	head := strings.ToUpper(s)
	if len(head) > 20000 {
		head = head[:20000]
	}
	return strings.Contains(head, "START-OF-LOG") || regexp.MustCompile(`(?m)^QSO:\s`).MatchString(head)
}

// QSO: freq mo date time mycall sent... call rcvd... [t]
func importCabrillo(data string, p *Profile) (int, int) {
	added, skipped := 0, 0
	st.mu.Lock()
	defer st.mu.Unlock()
	lastImportDup = 0
	for _, line := range strings.Split(data, "\n") {
		line = strings.TrimSpace(line)
		if !strings.HasPrefix(strings.ToUpper(line), "QSO:") {
			continue
		}
		t := strings.Fields(strings.ToUpper(line[4:]))
		if len(t) < 6 {
			skipped++
			continue
		}
		freq, mode, date, tm, mycall := t[0], t[1], t[2], t[3], t[4]
		ci := -1
		for i := 5; i < len(t); i++ {
			if t[i] != mycall && reCall.MatchString(t[i]) {
				ci = i
				break
			}
		}
		if ci < 0 {
			skipped++
			continue
		}
		call := t[ci]
		ctry := p.ctryOf(call, "")
		local := p.inCountry(call) || p.prefixExtra(call) != ""
		if !local && ctry == "" {
			skipped++
			continue
		}
		code := ""
		if local {
			code = p.codeFor(call, strings.Join(t[ci+1:], " "))
		}
		if code == "" && ctry == "" {
			skipped++
			continue
		}
		band := 0
		if f, err := strconv.ParseFloat(freq, 64); err == nil {
			if f > 1000 { // kHz
				band = bandFromKHz(f)
			} else {
				band = normBand(freq)
			}
		}
		md := normMode(mode)
		if mode == "DG" {
			md = "RTTY"
		}
		id := fmt.Sprintf("cbr-%s-%s-%s-%s-%d-%s", p.ID, call, date, tm, band, md)
		if _, ok := st.qsos[id]; !ok {
			added++
		} else {
			lastImportDup++
		}
		st.qsos[id] = QSO{ID: id, Pid: p.ID, Call: call, Band: band, Mode: md, Prov: code, Ctry: ctry, Zone: p.zoneOf(call, ""), MyCall: mycall, Time: date + " " + tm[:min(2, len(tm))] + ":" + tm[min(2, len(tm)):], Src: "CBR"}
	}
	st.saveLocked()
	return added, skipped
}
