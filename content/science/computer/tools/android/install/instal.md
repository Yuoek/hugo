---
title: 安装
date: 2026-10-24
---

## Termux 安装

安装 openjdk-17 (openjdk-17 目前遇到问题少点)
```bash
pkg install openjdk-17
```

安装 sdkman
```bash
curl -s "https://get.sdkman.io" | bash
```


安装 commandlinetools
```bash
curl -O https://googledownloads.cn/android/repository/commandlinetools-linux-11076708_latest.zip
ANDROID_HOME=~/android-sdk/
mkdir -p $ANDROID_HOME
unzip `ls |grep "commandlinetools-linux.*_latest.zip"` -d $ANDROID_HOME
mv $ANDROID_HOME/cmdline-tools/* $ANDROID_HOME/latest
mv $ANDROID_HOME/latest $ANDROID_HOME/cmdline-tools

echo 'export ANDROID_SDK_ROOT=${HOME}/android-sdk' >> ~/.zshrc
echo 'export ANDROID_HOME=${HOME}/android-sdk' >> ~/.zshrc
echo 'export PATH=${ANDROID_HOME}/cmdline-tools/latest/bin:${ANDROID_HOME}/platform-tools:${PATH}' >> ~/.zshrc
source ~/.zsrc
yes | sdkmanager --licenses
```

安装 platform-tools platforms built-tools
```bash
sdkmanager --install "platforms;android-34"
sdkmanager --install "build-tools;34.0.0"
```

下载 aarch64 的 platforms build-tools 内容替换掉 $ANDROID_HOME 路径下的 platform-tools build-tools 内容
34 版本
```bash
wget -c  https://github.tbap.top/https://github.com/lzhiyong/android-sdk-tools/releases/download/34.0.3/android-sdk-tools-static-aarch64.zip
```

35 版本
```bash
wget -c  https://github.tbap.top/https://github.com/lzhiyong/android-sdk-tools/releases/download/35.0.2/android-sdk-tools-static-aarch64.zip
```

注意: `aapt2 一定要下载的 aarch64 的 aapt2，在 ~/.gradle/caches/9.8.1/transforms 的构建缓存目录里也要替换(具体的目录，会在构建过程中报错给出)`

下载 aarch64 ndk


release 生成签名
```bash
keytool -genkeypair -v - keystore myapp.keystore - alias mykey - keyalg RSA - keysize 2048 - validity 10000
```

在 app/build.gradle.kts 的 getByName("release") 添加如下
```bash

    buildTypes {
        getByName("debug") {
            isMinifyEnabled = false
            isTestCoverageEnabled = true
            proguardFiles(getDefaultProguardFile("proguard-android.txt"), "proguard-rules.pro")
            testProguardFiles(getDefaultProguardFile("proguard-android.txt"), "proguardTest-rules.pro")
        }

        getByName("release") {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android.txt"), "proguard-rules.pro")
            testProguardFiles(getDefaultProguardFile("proguard-android.txt"), "proguardTest-rules.pro")
            // todo 2026-10-22
            signingConfig = signingConfigs.getByName("releaseSign")
        }

// todo 2026-10-22
   signingConfigs {
          create("releaseSign") {
              storeFile = file("../myapp.keystore")
              storePassword = "010324"
              keyAlias = "mykey"
              keyPassword = "010324"
          }
      }
```


使用 gradle/gradle 构建项目
```bash
gradle build
./gradele build
```

只构建 debug 版
```bash
./gradlew assembleDebug
```
