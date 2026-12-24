package main

import (
	"bytes"
	_ "embed"
	webview "github.com/jchv/go-webview2"
	"github.com/jchv/go-webview2/webviewloader"
	"net/url"
	"os"
	"path/filepath"
	"runtime"
	"syscall"
	"unsafe"
)

//go:embed index.html
var page []byte

func notice(msg string) {
	title, _ := syscall.UTF16PtrFromString("NEXUS FLEET")
	text, _ := syscall.UTF16PtrFromString(msg)
	syscall.NewLazyDLL("user32.dll").NewProc("MessageBoxW").Call(0, uintptr(unsafe.Pointer(text)), uintptr(unsafe.Pointer(title)), 0x10)
}
func install(path string) error {
	if b, e := os.ReadFile(path); e == nil && bytes.Equal(b, page) {
		return nil
	}
	f, e := os.CreateTemp(filepath.Dir(path), "nf-*.tmp")
	if e != nil {
		return e
	}
	defer os.Remove(f.Name())
	_, e = f.Write(page)
	closeErr := f.Close()
	if e != nil {
		return e
	}
	if closeErr != nil {
		return closeErr
	}
	return os.Rename(f.Name(), path)
}
func main() {
	runtime.LockOSThread()
	base, err := os.UserCacheDir()
	if err != nil {
		notice("Priečinok používateľa nie je dostupný.")
		return
	}
	dir := filepath.Join(base, "NexusFleet", "Desktop")
	path := filepath.Join(dir, "index.html")
	if os.MkdirAll(dir, 0700) != nil || install(path) != nil {
		notice("Nepodarilo sa pripraviť aplikáciu v priečinku LocalAppData.")
		return
	}
	u := url.URL{Scheme: "file", Path: "/" + filepath.ToSlash(path)}
	if ver, e := webviewloader.GetInstalledVersion(); e != nil || ver == "" {
		notice("Nainštaluj Microsoft Edge WebView2 Runtime. Lokálnu verziu môžeš otvoriť aj v prehliadači zo súboru " + path)
		return
	}
	w := webview.NewWithOptions(webview.WebViewOptions{DataPath: filepath.Join(dir, "Profile"), AutoFocus: true, WindowOptions: webview.WindowOptions{Title: "NEXUS FLEET  |  0.3.0", Width: 1150, Height: 760, Center: true, IconId: 2}})
	if w == nil {
		notice("Nepodarilo sa spustiť WebView2.")
		return
	}
	defer w.Destroy()
	w.Navigate(u.String())
	w.Run()
}
