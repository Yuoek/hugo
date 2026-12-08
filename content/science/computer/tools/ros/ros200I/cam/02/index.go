package main

import (
    "fmt"
	"net/http"
	"net/http/httputil"
	"net/url"
)

func main() {
	pythonURL, _ := url.Parse("http://192.168.1.101:8080")
	proxy := httputil.NewSingleHostReverseProxy(pythonURL)

	http.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		html := `
<html>
<body style="margin:0;background:#000;">
    <img src="/stream" style="width:100%;">
</body>
</html>
`
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		fmt.Fprint(w, html)
	})

	http.HandleFunc("/stream", func(w http.ResponseWriter, r *http.Request) {
		proxy.ServeHTTP(w, r)
	})

	println("Go server on :8081")
	_ = http.ListenAndServe("0.0.0.0:8081", nil)
}
