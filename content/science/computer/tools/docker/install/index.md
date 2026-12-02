---
title: 安装
date: 2026-10-15
---

## Termux

pkg  
```bash
pkg install udocker
```


在 ~/.zshrc 或 ~/.bashrc 配置镜像
```bash
export UDOCKER_REGISTRY=docker.m.daocloud.io
```

测试
```bash
udocker pull hello-world
udocker run hello-world
```
