//go:build !windows

package main

func setOnTop(on bool) int { return 0 }
