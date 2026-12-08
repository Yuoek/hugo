---
title: 内网穿透
date: 2026-12-06
---


<!-- mtoc-start -->

* [frp](#frp)
* [cloudflare](#cloudflare)
  * [方法一(在 pc 配置，目前没有成功)](#方法一在-pc-配置目前没有成功)
  * [方法二(在 termux 配置)](#方法二在-termux-配置)

<!-- mtoc-end -->

## frp


## cloudflare

前提条件：注册登录 cloudflare，并在域名里添加自己的域名。
[教程示例:https://blog.csdn.net/2201_75737040/article/details/139777679](https://blog.csdn.net/2201_75737040/article/details/139777679)

[cloudflare 官网:https://dash.cloudflare.com/5ae829a306ad4b06dc81877ad572e5ea/domains/overview](https://dash.cloudflare.com/)


### 方法一(在 pc 配置，目前没有成功)
在 zero Trust 新建一个隧道，并在本地电脑安装环境，由于本地电脑为 ubuntu26.04，故这里选择 docker 安装，windows 可以选择 windows 安装。
```bash
docker run cloudflare/cloudflared:latest tunnel --no-autoupdate run --token eyJhIjoiNWFlODI5YTMwNmFkNGIwNmRjODE4NzdhZDU3MmU1ZWEiLCJ0IjoiYjc0Y2I0ZDktYzJmYS00NGI1LWJlN2MtYmVlMGQxNzk4NjQ1IiwicyI6IlkyWXdNemMxTUdNdE1XWXhOUzAwTkRJMUxUa3lPVGN0TURGa01qWTNNell5Wm1GaiJ9
```

下次启动
```bash
 docker start boring_hugle
 docker exec -it boring_hugle cloudflared tunnel diag
```

### 方法二(在 termux 配置)

下载 cloudflared
```bash
pkg install cloudflared
```

登录 cloudflared，输入命令行后会打开 cloudflare 网页授权域名
```bash
cloudflared tunnel login
```

创建隧道，其中 `farmhome` 是隧道名
```bash
cloudflared tunnel create farmhome
```

路由解析
```bash
cloudflared tunnel route dns farmhome farmhome.yuoek.icu
```

配置文件 config.yml，我这里将配置文件写在 ~/.cloudflared/config.yml 里
```yaml

tunnel: farmhome
credentials-file: ~/.cloudflared/bb3dfbd4-f1c9-4389-a4f6-3a723350ae8d.json
ingress:
  - hostname: farmhome.yuoek.icu
    path: /api
    service: http://localhost:8090
  - hostname: farmhome.yuoek.icu
    path: /
    service: http://localhost:8091
  - service: http_status:404


```

启动
```bash
cloudflared tunnel --config ~/.cloudflared/config.yml run farmhome
```

在浏览器打开
```bash

```

将局域网 pc 地址映射到 termux localhost

```bash
pkg install socat
socat TCP-LISTEN:8090,fork,reuseaddr TCP:192.168.1.101:8090
```
