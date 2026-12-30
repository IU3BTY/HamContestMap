package main

// v1.2.3: "Sempre in primo piano": la finestra di Ham Contest Map resta sopra le altre (anche sopra il Logger).

import (
	"strings"
	"syscall"
	"unsafe"
)

var (
	u32              = syscall.NewLazyDLL("user32.dll")
	pEnumWindows     = u32.NewProc("EnumWindows")
	pGetWindowTextW  = u32.NewProc("GetWindowTextW")
	pIsWindowVisible = u32.NewProc("IsWindowVisible")
	pSetWindowPos    = u32.NewProc("SetWindowPos")
)

// setOnTop: mette (o toglie) "sempre in primo piano" alle finestre il cui titolo e' quello della pagina
func setOnTop(on bool) int {
	after := ^uintptr(1) // HWND_NOTOPMOST (-2)
	if on {
		after = ^uintptr(0) // HWND_TOPMOST (-1)
	}
	n := 0
	cb := syscall.NewCallback(func(h uintptr, _ uintptr) uintptr {
		if v, _, _ := pIsWindowVisible.Call(h); v == 0 {
			return 1
		}
		buf := make([]uint16, 256)
		pGetWindowTextW.Call(h, uintptr(unsafe.Pointer(&buf[0])), 256)
		if strings.HasPrefix(syscall.UTF16ToString(buf), "Ham Contest Map v") {
			// SWP_NOSIZE|SWP_NOMOVE|SWP_NOACTIVATE
			pSetWindowPos.Call(h, after, 0, 0, 0, 0, 0x0001|0x0002|0x0010)
			n++
		}
		return 1
	})
	pEnumWindows.Call(cb, 0)
	return n
}
