---
title: "摄像头节点推理"
date: 2026-11-27
summary: "ros & npu"
series: ["ros 学习"]
series_order: 2
type: "posts"
---

<!-- mtoc-start -->

* [pc 端](#pc-端)
* [昇腾端](#昇腾端)
* [平板端](#平板端)
* [yuoek 用户](#yuoek-用户)
* [Npu 文件](#npu-文件)
* [总结](#总结)

<!-- mtoc-end -->


前一周都在把通过 ros2 通讯，将树莓派的数据（如摄像头）， 在华为昇腾 200I DK A2 使用 NPU 进行小模型推理，以实现物体检测等功能，花了一个星期都在配置环境，由于各自系统安装的 ubuntu 版本不同，pc 端为 ubuntu 26，昇腾为 ubuntu 22，树莓派则为 debian 的另一个系统，并且还是 noetic(ros1)，因此采用 docker 镜像，不过在通过 docker 获取机器人摄像头节点信息时没有获取到，然后使用视频流的方式基本实现了昇腾对树莓派摄像头的图像进行物体检测，都是使用系统自带案例，然后通过豆包修改代码。   

说起这一周，一言难尽，为了让机器人的树莓派持续动作，自己把 usb 插在 boot usb 口进行供电，后面出问题了，树莓派启动不了了，连续拿两台验证是不是这个问题导致，结果最后四台都用不了了，答案不証自明。

现在还是用 pc 的 docker 运行 ros2 humble 镜头来先实践一下。今中午吃好饭就开始了，现在是 14:47:01，先记录一下，成功的步骤，不然后面又忘了。  


## pc 端

usb 连接 pc 分配 ipv4 配置问题连了又断开，AI 分析后是 NetworkManager 和 systemd-networkd 互相冲突造成，因此这里选择在 NetworkManager 关闭 usb0
新建  10-usb0.link
```bash
suod vim /etc/systemd/network/10-usb0.link
[Match]
PermanentMACAddress=3e:ea:c1:77:4e:f0
[Link]
Name=usb0
```

新建 20-usb0.network
```bash
sudo vim /etc/systemd/network/20-usb0.network

[Match]
Name=usb0
[Network]
DHCP=no
Address=192.168.0.101/24
```

修改 networkManager
```bash
sudo mkdir -p /etc/NetworkManager/conf.d
sudo tee /etc/NetworkManager/conf.d/99-unmanaged-usb0.conf <<'EOF'
[keyfile]
unmanaged-devices=interface-name:usb0
EOF

```

重启 NetworkManager、systemd-networkd
```bash
sudo systemctl restart NetworkManager
sudo systemctl restart systemd-networkd
```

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

方法一
将网卡固定为 usb0
创建
```bash
sudo vim /etc/systemd/network/10-usb-eth.link
```

写入
```bash
[Match]
PermanentMACAddress=1e:ac:65:14:d8:ec

[Link]
Name=usb0
```

持久化 ipv4
创建
```bash
sudo vim /etc/systemd/network/20-usb0.network
```

写入
```bash
[Match]
Name=usb0

[Network]
DHCP=no
Address=192.168.0.101/24
```

启动
```bash
sudo systemctl enable --now systemd-networkd
sudo systemctl restart systemd-networkd
```


路由设置并转发脚本
```bash

#!/bin/bash
# route.sh PC侧转发脚本
set -e

echo "1" > /proc/sys/net/ipv4/ip_forward

iptables -t nat -F
iptables -F

iptables -t nat -A POSTROUTING -o wlp2s0 -j MASQUERADE
iptables -A FORWARD -i usb0 -o wlp2s0 -j ACCEPT
iptables -A FORWARD -i wlp2s0 -o usb0 -m state --state RELATED,ESTABLISHED -j ACCEPT

iptables -t nat -L POSTROUTING -v -n
iptables -L FORWARD -v -n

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
route.sh
```bash
sudo ip route del default
sudo ip route add default via 192.168.0.101 dev usb0

sudo echo "nameserver 223.5.5.5" | sudo tee /etc/resolv.conf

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


## yuoek 用户

安装 uv

创建 ~/.yu/uv/yu 虚拟环境
```bash
uv venv yu --python 3.10.12
cd yu
uv init 
```

添加 mirror
打开 pyproject.toml
```bash
nvim pyproject.toml
```

在末尾加上
```bash
[[tool.uv.index]]
name = "tuna"
url = "https://pypi.tuna.tsinghua.edu.cn/simple/"
```

使用 uv 安装相应的库，`注 numpy <= 2.0`
```bash
source ~/.yu/uv/yu/bin/activate

```

版本对应如下:
```markdown
| Package | Version |
| ---- | ---- |
| aclruntime | 0.0.2 |
| ais-bench | 0.0.2 |
| attrs | 26.1.0 |
| blinker | 1.9.0 |
| certifi | 2026.11.20 |
| charset-normalizer | 3.5.3 |
| click | 8.5.1 |
| decorator | 5.3.2 |
| filelock | 4.1.0 |
| flask | 3.1.3 |
| fsspec | 2026.9.0 |
| idna | 3.20 |
| itsdangerous | 2.2.0 |
| jinja2 | 3.1.6 |
| markupsafe | 3.0.4 |
| mpmath | 1.3.0 |
| networkx | 3.4.2 |
| numpy | 1.26.4 |
| opencv-python | 5.1.0.95 |
| pillow | 12.3.0 |
| requests | 2.34.2 |
| sympy | 1.14.0 |
| torch | 2.2.0 |
| torch-npu | 2.2.0.post2 |
| torchvision | 0.17.0 |
| tqdm | 4.70.1 |
| typing-extensions | 4.16.0 |
| urllib3 | 2.8.0 |
| werkzeug | 3.1.9 |
```

其中 aclruntime 和 ais-bench 离线安装
下载页面 [https://gitee.com/ascend/tools/tree/master/ais-bench_workload/tool/ais_bench](https://gitee.com/ascend/tools/tree/master/ais-bench_workload/tool/ais_bench)

aclruntime 选择当前 Python 环境对应的版本，这里为 python 3.10，且为 aamrch 故下载 [aclruntime-0.0.2-cp310-cp310-linux_aarch64.whl](https://aisbench.obs.myhuaweicloud.com/packet/ais_bench_infer/0.0.2/ait/aclruntime-0.0.2-cp310-cp310-linux_aarch64.whl)

ais-bench 下载 [ais_bench-0.0.2-py3-none-any.whl](https://aisbench.obs.myhuaweicloud.com/packet/ais_bench_infer/0.0.2/ait/ais_bench-0.0.2-py3-none-any.whl)

下载后安装如下
```bash
# 安装aclruntime
uv pip install ./aclruntime-{version}-{python_version}-linux_{arch}.whl
# 安装ais_bench推理程序
uv pip install ./ais_bench-{version}-py3-none-any.whl
```



## Npu 文件

最终在 yuoek 用户使用 npu 的办法，则是使用sudo 运行
```bash
 sudo bash -c 'cd /home/yuoek/Yuoek/npu && source /usr/local/Ascend/ascend-toolkit/set_env.sh && source /opt/ros/humble/setup.bash && /home/yuoek/.yu/uv/yu/bin/python rosYolo.py'
```

## 总结

为在新建用户 yuoek 使用 atc 调用 npu 对 om 模型进行推理，实现流程大体如：

新建用户 `yuoek`

安装使用 zsh 

安装 starship 主题


创建项目目录并复制文件
```bash
mkdir -p /home/yuoek/Yuoek/npu
cd /home/yuoek/Yuoek/npu
sudo cp /home/HwHiAiUser/samples/notebooks/01-yolo/coco_names.txt .
sudo cp /home/HwHiAiUser/samples/notebooks/01-yolo/det_utils.py .
sudo cp /home/HwHiAiUser/samples/notebooks/01-yolo/yolo.om .
```

新建 rosYolo.py，目的是获取 ros2 cam 节点然后通过 npu 推理

将项目目录赋予组属
```bash
sudo chown -R $(whoami):$(whoami) /home/yuoek/Yuoek/npu/
```

将 yuoek 用户添加 HwHiAiUser 用户组
```bash
sudo usermod -aG HwHiAiUser $USER
```

最后在 yuoek 的 zsh 环境下运行
```bash
 sudo bash -c 'cd /home/yuoek/Yuoek/npu && source /usr/local/Ascend/ascend-toolkit/set_env.sh && source /opt/ros/humble/setup.bash && /home/yuoek/.yu/uv/yu/bin/python rosYolo.py'
```


rosYolo.py 代码如下:
```python
import cv2
import numpy as np
import threading
from flask import Flask, Response
from ais_bench.infer.interface import InferSession
import torch
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from det_utils import letterbox, scale_coords, nms

app = Flask(__name__)
latest_frame = None
lock = threading.Lock()

cfg = {
    'conf_thres': 0.4,
    'iou_thres': 0.5,
    'input_shape': [640, 640],
}
model_path = "yolo.om"
label_path = "./coco_names.txt"

# 加载标签
labels_dict = {}
with open(label_path, "r") as f:
    for cid, line in enumerate(f.readlines()):
        labels_dict[cid] = line.strip()

# 模型初始化（沿用你原来的传参方式）
model = InferSession(0, model_path)


def preprocess_image(image, cfg, bgr2rgb=True):
    img, scale_ratio, pad_size = letterbox(image, new_shape=cfg['input_shape'])
    if bgr2rgb:
        img = img[:, :, ::-1]
    img = img.transpose(2, 0, 1)
    img = np.ascontiguousarray(img, dtype=np.float32)
    return img, scale_ratio, pad_size


def draw_bbox(bbox, img0, color, wt, names):
    for idx, class_id in enumerate(bbox[:, 5]):
        if float(bbox[idx][4] < float(0.05)):
            continue
        img0 = cv2.rectangle(img0,
                             (int(bbox[idx][0]), int(bbox[idx][1])),
                             (int(bbox[idx][2]), int(bbox[idx][3])),
                             color, wt)
        img0 = cv2.putText(img0, f"{names[int(class_id)]} {bbox[idx][4]:.2f}",
                           (int(bbox[idx][0]), int(bbox[idx][1] + 16)),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
    return img0


def infer_frame_with_vis(image, model, labels_dict, cfg, bgr2rgb=True):
    img, scale_ratio, pad_size = preprocess_image(image, cfg, bgr2rgb)
    output = model.infer([img])[0]
    output = torch.tensor(output)
    boxout = nms(output, conf_thres=cfg["conf_thres"], iou_thres=cfg["iou_thres"])
    pred_all = boxout[0].numpy()
    scale_coords(cfg['input_shape'], pred_all[:, :4], image.shape, ratio_pad=(scale_ratio, pad_size))
    img_vis = draw_bbox(pred_all, image, (0, 255, 0), 2, labels_dict)
    return img_vis


class ImageSubNode(Node):
    def __init__(self):
        super().__init__("ros_yolo_cann_sub")
        self.sub = self.create_subscription(
            Image,
            "/image_raw",
            self.callback,
            10
        )

    def callback(self, msg: Image):
        global latest_frame
        try:
            h, w = msg.height, msg.width
            enc = msg.encoding
            data = np.frombuffer(msg.data, np.uint8)

            # 编码适配分支
            if enc == "yuv422_yuy2":
                data = data.reshape(h, w, 2)
                bgr_img = cv2.cvtColor(data, cv2.COLOR_YUV2BGR_YUY2)
            elif enc == "rgb8":
                data = data.reshape(h, w, 3)
                bgr_img = cv2.cvtColor(data, cv2.COLOR_RGB2BGR)
            elif enc == "bgr8":
                bgr_img = data.reshape(h, w, 3)
            else:
                self.get_logger().error(f"unsupported encoding: {enc}")
                return

            out_img = infer_frame_with_vis(bgr_img, model, labels_dict, cfg, bgr2rgb=True)
            ret, buf = cv2.imencode(".jpg", out_img, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
            if ret:
                with lock:
                    latest_frame = buf.tobytes()
        except Exception as e:
            self.get_logger().error(f"infer err: {e}")


def ros_thread():
    rclpy.init()
    node = ImageSubNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


def mjpeg_stream():
    global latest_frame
    while True:
        with lock:
            if latest_frame is None:
                continue
            f = latest_frame
        yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + f + b'\r\n')


@app.route("/")
def index():
    return "<html><body><img src='/stream' style='width:100%'></body></html>"

@app.route("/stream")
def stream():
    return Response(mjpeg_stream(), mimetype="multipart/x-mixed-replace; boundary=frame")


if __name__ == "__main__":
    threading.Thread(target=ros_thread, daemon=True).start()
    app.run(host="0.0.0.0", port=8080, debug=False)

```
