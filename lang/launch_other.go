//go:build !windows

package main

import "os/exec"

func openAppWindow(url string) *exec.Cmd {
	openBrowser(url)
	return nil
}
