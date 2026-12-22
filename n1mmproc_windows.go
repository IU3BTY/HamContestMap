package main

import (
	"strings"
	"syscall"
	"unsafe"
)

// N1MM+ e' aperto su questo PC? (processo N1MMLogger.net.exe)
func n1mmRunning() bool { return procRunning("n1mmlogger") }

// v1.2.3: DXLog.net e' aperto? Solo il programma principale DXLog.net.exe: gli altri programmi
// della suite (es. DXLog.net.DXC, il cluster) possono restare aperti anche con DXLog chiuso
func dxlogRunning() bool { return procExact("dxlog.net.exe") }

func procExact(name string) bool {
	found := false
	procEach(func(n string) bool {
		if n == name {
			found = true
			return false
		}
		return true
	})
	return found
}

func procEach(fn func(name string) bool) {
	h, err := syscall.CreateToolhelp32Snapshot(syscall.TH32CS_SNAPPROCESS, 0)
	if err != nil {
		return
	}
	defer syscall.CloseHandle(h)
	var pe syscall.ProcessEntry32
	pe.Size = uint32(unsafe.Sizeof(pe))
	for err = syscall.Process32First(h, &pe); err == nil; err = syscall.Process32Next(h, &pe) {
		if !fn(strings.ToLower(syscall.UTF16ToString(pe.ExeFile[:]))) {
			return
		}
	}
}

func procRunning(prefix string) bool {
	h, err := syscall.CreateToolhelp32Snapshot(syscall.TH32CS_SNAPPROCESS, 0)
	if err != nil {
		return false
	}
	defer syscall.CloseHandle(h)
	var pe syscall.ProcessEntry32
	pe.Size = uint32(unsafe.Sizeof(pe))
	for err = syscall.Process32First(h, &pe); err == nil; err = syscall.Process32Next(h, &pe) {
		if strings.HasPrefix(strings.ToLower(syscall.UTF16ToString(pe.ExeFile[:])), prefix) {
			return true
		}
	}
	return false
}
