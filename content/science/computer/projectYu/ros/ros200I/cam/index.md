---
title: "摄像头节点推理"
date: 2026-11-27
summary: "ros & npu"
series: ["ros 学习"]
series_order: 2
type: "posts"
---


前一周都在把通过 ros2 通讯，将树莓派的数据（如摄像头）， 在华为昇腾 200I DK A2 使用 NPU 进行小模型推理，以实现物体检测等功能，花了一个星期都在配置环境，由于各自系统安装的 ubuntu 版本不同，pc 端为 ubuntu 26，昇腾为 ubuntu 22，树莓派则为 debian 的另一个系统，并且还是 noetic(ros1)，因此采用 docker 镜像，不过在通过 docker 获取机器人摄像头节点信息时没有获取到，然后使用视频流的方式基本实现了昇腾对树莓派摄像头的图像进行物体检测，都是使用系统自带案例，然后通过豆包修改代码。   

说起这一周，一言难尽，为了让机器人的树莓派持续动作，自己把 usb 插在 boot usb 口进行供电，后面出问题了，树莓派启动不了了，连续拿两台验证是不是这个问题导致，结果最后四台都用不了了，答案不証自明。

现在还是用 pc 的 docker 运行 ros2 humble 镜头来先实践一下。今中午吃好饭就开始了，现在是 14:47:01，先记录一下，成功的步骤，不然后面又忘了。  


## pc 端

前提条件：已装 docker，并且下载了 ros2 humble 镜像。

在 pc ubuntu 26.04 运行容器 脚本 humble_cam.sh

```bash
#!/bin/bash
# humble_create.sh
# ROS2 Humble docker 容器创建脚本
docker run -it \
--name humble-cam \
--net=host \
--device=/dev/video0:/dev/video0 \
--group-add video \
-v /tmp/.X11-unix:/tmp/.X11-unix \
-e DISPLAY=$DISPLAY \
-v $HOME/.yu/docker/share/humble/ros_ws:/root/ros_ws \
osrf/ros:humble-desktop-full
```


启动并运行
```bash
docker start humble-cam
docker exec -it humble-cam bash
```

由于使用昇腾 type-c 插入 pc usb 以进行网络通讯，因此还要进行如下步骤

获取昇腾设备名
```bash
ip a
```
```bash
sudo ip addr add 192.168.0.101/24 dev enx82fc50575cd0
sudo ip link set enx82fc50575cd0 up
```

ssh，yuoek 是自己创建的用户，默认用户为 root，密码：Mind@123
```bash
ssh yuoek@192.168.0.2
```

由于之前添加过 iptables，因此重新进行设置
```bash
sudo iptables -F
sudo iptables -t nat -F
sudo sysctl -w net.ipv4.ip_forward=1
sudo iptables -t nat -A POSTROUTING -o wlp2s0 -j MASQUERADE
sudo iptables -A FORWARD -i enx82fc50575cd0 -o wlp2s0 -j ACCEPT
sudo iptables -A FORWARD -i wlp2s0 -o enx82fc50575cd0 -m state --state RELATED,ESTABLISHED -j ACCEPT
```


由于昇腾通过 type-c 连接到 pc，而 pc 又是 wifi 连接平板的热点，因此还要在 pc 进行路由转发
```bash
# 开启转发（前面那条共享脚本已经开过就不用重复）
sudo sysctl -w net.ipv4.ip_forward=1

# iptables 端口转发：访问 Ubuntu 的 8080 → 转到开发板 192.168.0.2:8080
sudo iptables -t nat -A PREROUTING -i wlp2s0 -p tcp --dport 8080 -j DNAT --to-destination 192.168.0.2:8080
sudo iptables -A FORWARD -p tcp -d 192.168.0.2 --dport 8080 -j ACCEPT
```

在 docker humble-cam 容器下载 cam 节点，两样也在昇腾进行下载 
```bash
sudo apt install ros-humble-usb-cam
sudo apt install ros-humble-web-video-server
```

运行节点
```bash
ros2 run usb_cam usb_cam_node_exe
ros2 run web_video_server web_video_server
```

## 昇腾端

ip路由配置
```bash
# 先删掉旧默认路由
sudo ip route del default
# 重新添加
sudo ip route add default via 192.168.0.101 dev usb0
```

设置 DNS
```bash
sudo echo "nameserver 223.5.5.5" | sudo tee /etc/resolv.conf
```

ping 测试
```bash
ping baidu.com
ping 192.168.0.101
```


在昇腾进行下载 cam 节点
```bash
sudo apt install ros-humble-usb-cam
sudo apt install ros-humble-web-video-server
```

运行节点
```bash
ros2 run web_video_server web_video_server
```

## 平板端
在浏览器打开如下地址即可访问图像
```babsh
http://192.168.217.120:8080/
```


> [!TODO]:2026-11-27 15:21: 使用 npu 对图像进行检测


> [!info]

