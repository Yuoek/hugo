---
title: 示例
date: 2026-10-14
---


<!-- mtoc-start -->

* [修改密码](#修改密码)

<!-- mtoc-end -->

## 修改密码

启动 mariadb
```bash
mariadbd-safe --datadir="$HOME/Yu/db/mariadb" &
```

登陆 mariadb
```bash
mariadb -u u0_a122
```

使用 mysql，创建和修改用户密码
```bash
```bash
USE mysql;
CREATE USER 'yuoek'@'localhost' IDENTIFIED BY '010324';
GRANT ALL PRIVILEGES ON *.* TO 'yuoek'@'localhost' WITH GRANT OPTION;
FLUSH PRIVILEGES;

CREATE DATABASE IF NOT EXISTS ecommjava CHARACTER SET utf8mb4;
```

