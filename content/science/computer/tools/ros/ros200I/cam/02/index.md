---
title: go 网站
date: 2026-12-04
---


<!-- mtoc-start -->

* [前言](#前言)
* [go 页面示例](#go-页面示例)

<!-- mtoc-end -->

## 前言

为了将检测到的画面部署到网站了，使用 go 进行网站开发，方便后面拓展。

## go 页面示例

先使用单个网页进行测试，看能否正常接入 http://192.168.1.101:8080
```go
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
```
