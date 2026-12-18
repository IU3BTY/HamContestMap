package main

import (
	"net"
	"net/http"
	"net/url"
	"os"
	"strings"
)

// writeFileAtomic scrive prima un file temporaneo e poi lo sostituisce:
// se il PC si spegne a meta' scrittura resta il file vecchio, mai uno a meta'.
func writeFileAtomic(path string, b []byte) error {
	tmp := path + ".tmp"
	if err := os.WriteFile(tmp, b, 0644); err != nil {
		return err
	}
	if err := os.Rename(tmp, path); err != nil {
		os.Remove(tmp)
		return err
	}
	return nil
}

func isLoopbackHost(h string) bool {
	if host, _, err := net.SplitHostPort(h); err == nil {
		h = host
	}
	h = strings.Trim(strings.ToLower(h), "[]")
	return h == "127.0.0.1" || h == "localhost" || h == "::1"
}

// localOnly accetta solo richieste fatte dalla pagina del programma (o da programmi locali senza browser):
//   - Host deve essere 127.0.0.1/localhost (blocca il "DNS rebinding" da siti esterni)
//   - per i comandi (POST...) l'eventuale Origin deve essere la pagina del programma stesso,
//     cosi' un sito aperto nel browser non puo' chiudere il programma, azzerare la mappa, ecc.
func localOnly(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if !isLoopbackHost(r.Host) {
			http.Error(w, "forbidden", http.StatusForbidden)
			return
		}
		if r.Method != http.MethodGet && r.Method != http.MethodHead {
			if o := r.Header.Get("Origin"); o != "" {
				u, err := url.Parse(o)
				if err != nil || !isLoopbackHost(u.Host) || u.Port() != portOf(r.Host) {
					http.Error(w, "forbidden", http.StatusForbidden)
					return
				}
			} else if s := r.Header.Get("Sec-Fetch-Site"); s != "" && s != "same-origin" && s != "none" {
				http.Error(w, "forbidden", http.StatusForbidden)
				return
			}
		}
		next.ServeHTTP(w, r)
	})
}

func portOf(hostport string) string {
	if _, p, err := net.SplitHostPort(hostport); err == nil {
		return p
	}
	return "80"
}
