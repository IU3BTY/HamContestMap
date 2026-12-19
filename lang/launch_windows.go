package main

import (
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
)

func findAppBrowser() string {
	var cands []string
	for _, env := range []string{"ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"} {
		base := os.Getenv(env)
		if base == "" {
			continue
		}
		cands = append(cands,
			filepath.Join(base, "Microsoft", "Edge", "Application", "msedge.exe"),
			filepath.Join(base, "Google", "Chrome", "Application", "chrome.exe"))
	}
	for _, c := range cands {
		if fileExists(c) {
			return c
		}
	}
	return ""
}

// apre la mappa in una finestra propria (Edge/Chrome in modalita' app).
// Restituisce il processo da attendere, oppure nil se e' stato usato il browser normale.
func openAppWindow(url string) *exec.Cmd {
	br := findAppBrowser()
	if br == "" {
		openBrowser(url)
		return nil
	}
	prof := filepath.Join(os.Getenv("LOCALAPPDATA"), "HamContestMap", "Window")
	os.MkdirAll(prof, 0755)
	args := []string{
		"--app=" + url,
		"--user-data-dir=" + prof,
		"--no-first-run",
		"--no-default-browser-check",
		"--disable-features=Translate,msEdgeSidebarV2,msHubApps,msEdgeTranslate",
	}
	// dimensioni e posizione salvate alla chiusura precedente
	if g, ok := savedWindow(); ok {
		if g.Max {
			args = append(args, "--start-maximized")
		}
		args = append(args, fmt.Sprintf("--window-size=%d,%d", g.W, g.H), fmt.Sprintf("--window-position=%d,%d", g.X, g.Y))
	} else {
		args = append(args, "--window-size=1400,900")
	}
	cmd := exec.Command(br, args...)
	if err := cmd.Start(); err != nil {
		openBrowser(url)
		return nil
	}
	return cmd
}
