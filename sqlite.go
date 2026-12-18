package main

// Lettore SQLite minimale, sola lettura, senza dipendenze esterne.
// Supporta: tabelle rowid (b-tree interni/foglia), pagine di overflow,
// modalita' WAL (legge anche il file -wal), testo UTF-8.

import (
	"encoding/binary"
	"errors"
	"fmt"
	"math"
	"os"
	"regexp"
	"strings"
)

type sqliteDB struct {
	data     []byte
	pageSize int
	usable   int
	wal      map[uint32][]byte
}

func openSQLite(path string) (*sqliteDB, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return nil, err
	}
	if len(data) < 100 || string(data[:16]) != "SQLite format 3\x00" {
		return nil, errors.New("non e' un database SQLite")
	}
	ps := int(binary.BigEndian.Uint16(data[16:18]))
	if ps == 1 {
		ps = 65536
	}
	db := &sqliteDB{data: data, pageSize: ps, usable: ps - int(data[20])}
	if enc := binary.BigEndian.Uint32(data[56:60]); enc != 0 && enc != 1 {
		return nil, errors.New("codifica testo UTF-16 non supportata")
	}
	if w, err := os.ReadFile(path + "-wal"); err == nil {
		db.loadWAL(w)
	}
	return db, nil
}

func (db *sqliteDB) loadWAL(w []byte) {
	if len(w) < 32 {
		return
	}
	magic := binary.BigEndian.Uint32(w[0:4])
	if magic != 0x377f0682 && magic != 0x377f0683 {
		return
	}
	ps := int(binary.BigEndian.Uint32(w[8:12]))
	if ps != db.pageSize {
		return
	}
	s1, s2 := binary.BigEndian.Uint32(w[16:20]), binary.BigEndian.Uint32(w[20:24])
	committed := map[uint32][]byte{}
	pending := map[uint32][]byte{}
	for off := 32; off+24+ps <= len(w); off += 24 + ps {
		fh := w[off : off+24]
		if binary.BigEndian.Uint32(fh[8:12]) != s1 || binary.BigEndian.Uint32(fh[12:16]) != s2 {
			break
		}
		pg := binary.BigEndian.Uint32(fh[0:4])
		pending[pg] = w[off+24 : off+24+ps]
		if binary.BigEndian.Uint32(fh[4:8]) != 0 { // commit frame
			for k, v := range pending {
				committed[k] = v
			}
			pending = map[uint32][]byte{}
		}
	}
	if len(committed) > 0 {
		db.wal = committed
	}
}

func (db *sqliteDB) page(n uint32) ([]byte, error) {
	if p, ok := db.wal[n]; ok {
		return p, nil
	}
	start := int(n-1) * db.pageSize
	if n == 0 || start+db.pageSize > len(db.data) {
		return nil, fmt.Errorf("pagina %d fuori dal file", n)
	}
	return db.data[start : start+db.pageSize], nil
}

func varint(b []byte) (uint64, int) {
	var v uint64
	for i := 0; i < 8 && i < len(b); i++ {
		v = v<<7 | uint64(b[i]&0x7f)
		if b[i] < 0x80 {
			return v, i + 1
		}
	}
	if len(b) >= 9 {
		return v<<8 | uint64(b[8]), 9
	}
	return v, len(b)
}

// payload completo di una cella foglia di tabella (gestisce overflow)
func (db *sqliteDB) payload(pg []byte, cellOff int) (rowid int64, rec []byte, err error) {
	plen, n := varint(pg[cellOff:])
	p := cellOff + n
	rid, n2 := varint(pg[p:])
	p += n2
	U := db.usable
	X := U - 35
	if int(plen) <= X {
		return int64(rid), pg[p : p+int(plen)], nil
	}
	M := ((U - 12) * 32 / 255) - 23
	K := M + ((int(plen) - M) % (U - 4))
	local := K
	if K > X {
		local = M
	}
	out := make([]byte, 0, plen)
	out = append(out, pg[p:p+local]...)
	next := binary.BigEndian.Uint32(pg[p+local : p+local+4])
	for next != 0 && len(out) < int(plen) {
		op, err := db.page(next)
		if err != nil {
			return 0, nil, err
		}
		next = binary.BigEndian.Uint32(op[0:4])
		take := U - 4
		if rem := int(plen) - len(out); rem < take {
			take = rem
		}
		out = append(out, op[4:4+take]...)
	}
	return int64(rid), out, nil
}

func decodeRecord(rec []byte) []any {
	hlen, n := varint(rec)
	types := []uint64{}
	for p := n; p < int(hlen); {
		t, k := varint(rec[p:])
		types = append(types, t)
		p += k
	}
	vals := make([]any, len(types))
	p := int(hlen)
	be := func(sz int) int64 {
		var v int64
		for i := 0; i < sz; i++ {
			v = v<<8 | int64(rec[p+i])
		}
		if sz > 0 && sz < 8 && rec[p]&0x80 != 0 { // segno
			v -= 1 << (8 * uint(sz))
		}
		return v
	}
	for i, t := range types {
		switch {
		case t == 0:
			vals[i] = nil
		case t >= 1 && t <= 6:
			sz := []int{0, 1, 2, 3, 4, 6, 8}[t]
			vals[i] = be(sz)
			p += sz
		case t == 7:
			vals[i] = math.Float64frombits(binary.BigEndian.Uint64(rec[p : p+8]))
			p += 8
		case t == 8:
			vals[i] = int64(0)
		case t == 9:
			vals[i] = int64(1)
		case t >= 12 && t%2 == 0:
			sz := int(t-12) / 2
			vals[i] = append([]byte(nil), rec[p:p+sz]...)
			p += sz
		case t >= 13:
			sz := int(t-13) / 2
			vals[i] = string(rec[p : p+sz])
			p += sz
		}
	}
	return vals
}

// visita tutte le righe di una tabella rowid
func (db *sqliteDB) scan(root uint32, fn func(rowid int64, vals []any)) error {
	pg, err := db.page(root)
	if err != nil {
		return err
	}
	h := 0
	if root == 1 {
		h = 100
	}
	typ := pg[h]
	nc := int(binary.BigEndian.Uint16(pg[h+3 : h+5]))
	switch typ {
	case 0x0D:
		for i := 0; i < nc; i++ {
			off := int(binary.BigEndian.Uint16(pg[h+8+2*i:]))
			rid, rec, err := db.payload(pg, off)
			if err != nil {
				return err
			}
			fn(rid, decodeRecord(rec))
		}
	case 0x05:
		for i := 0; i < nc; i++ {
			off := int(binary.BigEndian.Uint16(pg[h+12+2*i:]))
			if err := db.scan(binary.BigEndian.Uint32(pg[off:off+4]), fn); err != nil {
				return err
			}
		}
		return db.scan(binary.BigEndian.Uint32(pg[h+8:h+12]), fn)
	default:
		return fmt.Errorf("tipo pagina %x non atteso", typ)
	}
	return nil
}

type sqlTable struct {
	Name string
	Root uint32
	Cols []string
	Pk   int // indice della colonna INTEGER PRIMARY KEY (alias rowid), -1 se assente
}

var reColDef = regexp.MustCompile(`(?is)^\s*["\[\x60]?([A-Za-z_][A-Za-z0-9_ ]*?)["\]\x60]?\s+(.*)$`)

func parseCreate(sql string) ([]string, int) {
	i, j := strings.Index(sql, "("), strings.LastIndex(sql, ")")
	if i < 0 || j < i {
		return nil, -1
	}
	body := sql[i+1 : j]
	// split su virgole fuori dalle parentesi
	var parts []string
	depth, last := 0, 0
	for k, c := range body {
		switch c {
		case '(':
			depth++
		case ')':
			depth--
		case ',':
			if depth == 0 {
				parts = append(parts, body[last:k])
				last = k + 1
			}
		}
	}
	parts = append(parts, body[last:])
	var cols []string
	pk := -1
	for _, p := range parts {
		t := strings.TrimSpace(p)
		up := strings.ToUpper(t)
		if strings.HasPrefix(up, "PRIMARY KEY") || strings.HasPrefix(up, "UNIQUE") || strings.HasPrefix(up, "CONSTRAINT") || strings.HasPrefix(up, "CHECK") || strings.HasPrefix(up, "FOREIGN KEY") {
			continue
		}
		m := reColDef.FindStringSubmatch(t)
		name := ""
		rest := ""
		if m != nil {
			name, rest = strings.TrimSpace(m[1]), strings.ToUpper(m[2])
		} else {
			name = strings.Trim(t, "\"[]`")
		}
		if strings.HasPrefix(rest, "INTEGER") && strings.Contains(rest, "PRIMARY KEY") {
			pk = len(cols)
		}
		cols = append(cols, name)
	}
	return cols, pk
}

func (db *sqliteDB) tables() (map[string]sqlTable, error) {
	out := map[string]sqlTable{}
	err := db.scan(1, func(_ int64, v []any) {
		if len(v) < 5 {
			return
		}
		typ, _ := v[0].(string)
		name, _ := v[1].(string)
		root, _ := v[3].(int64)
		sql, _ := v[4].(string)
		if typ != "table" || root == 0 {
			return
		}
		if strings.Contains(strings.ToUpper(sql), "WITHOUT ROWID") {
			return
		}
		cols, pk := parseCreate(sql)
		out[strings.ToLower(name)] = sqlTable{Name: name, Root: uint32(root), Cols: cols, Pk: pk}
	})
	return out, err
}

// legge tutte le righe come mappe colonna(minuscolo) -> valore
func (db *sqliteDB) rows(t sqlTable, fn func(map[string]any)) error {
	return db.scan(t.Root, func(rowid int64, vals []any) {
		m := make(map[string]any, len(t.Cols))
		for i, c := range t.Cols {
			var v any
			if i < len(vals) {
				v = vals[i]
			}
			if i == t.Pk {
				v = rowid
			}
			m[strings.ToLower(c)] = v
		}
		m["_rowid"] = rowid
		fn(m)
	})
}

func asString(v any) string {
	switch x := v.(type) {
	case nil:
		return ""
	case string:
		return x
	case []byte:
		return string(x)
	case int64:
		return fmt.Sprint(x)
	case float64:
		return fmt.Sprint(x)
	}
	return fmt.Sprint(v)
}

func asFloat(v any) float64 {
	switch x := v.(type) {
	case int64:
		return float64(x)
	case float64:
		return x
	case string:
		var f float64
		fmt.Sscan(x, &f)
		return f
	}
	return 0
}
