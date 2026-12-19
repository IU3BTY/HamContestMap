//go:build !windows

package main

import "os/exec"

func setConsoleTitle(string) {}

func hideCmd(*exec.Cmd) {}
