---
title: Maven 安装
date: 2026-08-31
series: ["Maven 教程"]
series_order: 1
---

<!-- mtoc-start -->

* [安装](#安装)
* [Termux Java 构建工具](#termux-java-构建工具)

<!-- mtoc-end -->


## 安装

ubuntu
```bash
sudo apt install maven
```

spring boot 创建项目
```bash
curl https://start.spring.io/starter.zip \
  -d dependencies=web \
  -d type=maven-project \
  -d baseDir=spring-app \
  -o spring-app.zip
unzip spring-app.zip
cd spring-app
```


## Termux Java 构建工具

maven
```bash
pkg install maven
```

gradle
```bash
pkg install gradle
```


