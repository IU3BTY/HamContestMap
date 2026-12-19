package main

import (
	"strings"
	"syscall"
	"unsafe"
)

// N1MM+ e' aperto su questo PC? (processo N1MMLogger.net.exe)
func n1mmRunning() bool {
	h, err := syscall.CreateToolhelp32Snapshot(syscall.TH32CS_SNAPPROCESS, 0)
	if err != nil {
		return false
	}
	defer syscall.CloseHandle(h)
	var pe syscall.ProcessEntry32
	pe.Size = uint32(unsafe.Sizeof(pe))
	for err = syscall.Process32First(h, &pe); err == nil; err = syscall.Process32Next(h, &pe) {
		if strings.HasPrefix(strings.ToLower(syscall.UTF16ToString(pe.ExeFile[:])), "n1mmlogger") {
			return true
		}
	}
	return false
}
