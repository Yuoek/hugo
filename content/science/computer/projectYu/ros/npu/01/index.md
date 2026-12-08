---
title: 01
date: 2026-12-03
---


go 换源
```bash
# 启用 Go Modules 功能
go env -w GO111MODULE=on

# 配置 GOPROXY 环境变量，以下三选一

# 1. 七牛 CDN
go env -w  GOPROXY=https://goproxy.cn,direct

# 2. 阿里云
go env -w GOPROXY=https://mirrors.aliyun.com/goproxy/,direct

# 3. 官方
go env -w  GOPROXY=https://goproxy.io,direct

# 4. 确认
go env | grep GOPROXY
GOPROXY="https://goproxy.cn"
```


go 运行
```bash
go build -o yolo-web . && ./yolo-web
```


添加
```bash
go get yolo-web-server
```
