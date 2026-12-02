---
title: 安装
date: 2026-09-01
---

## sprint cli 安装

sdk 安装
```bash
curl -s "https://get.sdkman.io" | bash
```


写入 .zshrc
```bash
source "$HOME/.sdkman/bin/sdkman-init.sh"

echo 'source "$HOME/.sdkman/bin/sdkman-init.sh"' >> ~/.zshrc
```

验证
```bash
sdk version
```

sdk 安装 java-17
```bash
sdk install java 17.0.13-tem
```

使用
```bash
sdk use java 17.0.13‑tem
```

设为默认
```bash
sdk default java 17.0.13‑tem
```

安装 springboot
```bash
sdk install springboot
```

验证
```bash
spring --version
```

查看 springboot
```bash
sdk ls springboot
```


## Termux

安装好 sdk 后，创建
```bash
mkdir -p ~/.sdkman/candidates/java
```


将 pkg 安装的 java 软链接
```bash
ln -s /data/data/com.termux/files/usr/lib/jvm/java-21-openjdk ~/.sdkman/candidates/java/current
```

校验
```bash
ls -l ~/.sdkman/candidates/java/
~/.sdkman/candidates/java/current/bin/java -version
```

创建 spring-boot 项目
```bash
spring init --build=maven --dependencies=web example
```

测试代码, ExampleApplication.java
```java

package com.example.example;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@SpringBootApplication
@RestController
public class ExampleApplication {

    public static void main(String[] args) {
        // 这里！！必须写 ExampleApplication.class
        SpringApplication.run(ExampleApplication.class, args);
    }

    @GetMapping("/")
    public String hello(){
        return "Hello SpringBoot! Termux running successfully!";
    }
}
```

启动
```bash
mvn spring-boot:run
```
