---
title: 安装配置
date: 2026-08-30
description: "Hive 教程"
categories: ["Tools", "Hive"]
series: ["Hive 学习记录"]
series_order: 1
---


<!-- mtoc-start -->

* [下载](#下载)

<!-- mtoc-end -->

## 下载

注：hive-4.2.0 报错了，因此下载 4.1.0
~~[https://dlcdn.apache.org/hive/hive-4.2.0/apache-hive-4.2.0-bin.tar.gz][https://dlcdn.apache.org/hive/hive-4.2.0/apache-hive-4.2.0-bin.tar.gz]~~

hive-4.1.0
```bash
wget -c https://archive.apache.org/dist/hive/hive-4.1.0/apache-hive-4.1.0-bin.tar.gz
wget -c https://archive.apache.org/dist/hive/hive-3.1.2/apache-hive-3.1.2-bin.tar.gz
```

解压
```bash
tar zxvf apache-hive-4-1.0-bin.tar.gz
```


移动文件目录
```bash
sudo cp -r apache-hive-4.1.0-bin /usr/local/hive
```

写入变量
```bash
export HIVE_HOME=/usr/local/hive
export PATH=$PATH:$HIVE_HOME/bin
export CLASSPATH=$CLASSPATH:/usr/local/Hadoop/lib/*:.
export CLASSPATH=$CLASSPATH:/usr/local/hive/lib/*:.
```

配置
```bash
cd $HIVE_HOME/conf
cp hive-env.sh.template hive-env.sh
```

写入变量, 之前已经写有
```bash
export HADOOP_HOME=/usr/local/hadoop
```

下载 derby
```bash
https://mirrors.aliyun.com/apache/db/derby/db-derby-10.14.2.0/db-derby-10.14.2.0-bin.tar.gz
```

解压
```bash
tar zxvf db-derby-10.14.2.0-bin.tar.gz
```

复制
```bash
sudo cp -r db-derby-10.14.2.0-bin /usr/local/derby
```

写入变量
```bash
export DERBY_HOME=/usr/local/derby
export PATH=$PATH:$DERBY_HOME/bin
Apache Hive
18
export CLASSPATH=$CLASSPATH:$DERBY_HOME/lib/derby.jar:$DERBY_HOME/lib/derbytools.jar
```
创建目录
```bash
mkdir $DERBY_HOME/data
```

配置 hive xml
```bash
cd $HIVE_HOME/conf
cp hive-default.xml.template hive-site.xml
```

编辑 hive-site.xml
```xml
<property>
    <name>javax.jdo.option.ConnectionURL</name>
    <value>jdbc:derby://localhost:1527/metastore_db;create=true </value>
    <description>JDBC connect string for a JDBC metastore </description>
</property>
```

新建 jpox.properties，写入
```properties
javax.jdo.PersistenceManagerFactoryClass =

org.jpox.PersistenceManagerFactoryImpl
org.jpox.autoCreateSchema = false
org.jpox.validateTables = false
org.jpox.validateColumns = false
org.jpox.validateConstraints = false
org.jpox.storeManagerType = rdbms
org.jpox.autoCreateSchema = true
org.jpox.autoStartMechanismMode = checked
org.jpox.transactionIsolation = read_committed
javax.jdo.option.DetachAllOnCommit = true
javax.jdo.option.NontransactionalRead = true
javax.jdo.option.ConnectionDriverName = org.apache.derby.jdbc.ClientDriver
javax.jdo.option.ConnectionURL = jdbc:derby://hadoop1:1527/metastore_db;create = true
javax.jdo.option.ConnectionUserName = APP
javax.jdo.option.ConnectionPassword = mine
```

确认 hive 安装
```bash
$HADOOP_HOME/bin/hadoop fs -mkdir /tmp 
$HADOOP_HOME/bin/hadoop fs -mkdir /user/hive/warehouse
$HADOOP_HOME/bin/hadoop fs -chmod g+w /tmp 
$HADOOP_HOME/bin/hadoop fs -chmod g+w /user/hive/warehouse
``` 

查看
```bash
cd $HIVE_HOME
bin/hive
```

连接 mariadb
下载 mariadb，放到 $HIVE_HOME/lib 目录
```bash
wget -c https://repo1.maven.org/maven2/org/mariadb/jdbc/mariadb-java-client/3.5.10/mariadb-java-client-3.5.10.jar
```

打开 $HIVE_HOME/conf 配置 hive-site.xml，加入
```xml

    <property>
        <name>javax.jdo.option.ConnectionURL</name>
        <value>jdbc:mariadb://localhost:3306/hive_meta?createDatabaseIfNotExist=false&amp;useSSL=false</value>
        <description>JDBC connection URL for the Metastore database.</description>
    </property>

    <property>
        <name>javax.jdo.option.ConnectionDriverName</name>
        <value>org.mariadb.jdbc.Driver</value>
        <description>The JDBC driver class name for MariaDB.</description>
    </property>

    <property>
        <name>javax.jdo.option.ConnectionUserName</name>
        <value>yuoek</value>
        <description>Username for the Metastore database connection.</description>
    </property>

    <property>
        <name>javax.jdo.option.ConnectionPassword</name>
        <value>010324</value>
        <description>Password for the Metastore database connection.</description>
    </property>
```

打开 mariadb
```bash
mariadb -uyuoek -p010324
```

新建 hive_meta 表
```sql
create database if not exists hive_meta default character set utf8mb4;
grant all privileges on hive_meta.* to yuoek@localhost;
flush privileges;
exit;
```

初始化
```bash
schematool -dbType mysql -initSchema
```
