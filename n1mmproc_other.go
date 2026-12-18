//go:build !windows

package main

import "os"

// fuori da Windows N1MM+ non c'e': per le prove "N1MM+ aperto" si simula con un file segnaposto
// indicato da HCM_N1MMRUNNING_FILE (aperto finche' il file esiste)
func n1mmRunning() bool {
	f := os.Getenv("HCM_N1MMRUNNING_FILE")
	if f == "" {
		return false
	}
	_, err := os.Stat(f)
	return err == nil
}
