当前 huawei 昇腾 200I dk A2 开发开发板 ros2 humble 获取节点如下

```bash

yuoek in 📟 davinci-mini in ~/.yu/route took 2s
HW ros2 run web_video_server web_video_server

[INFO] [1796304683.420539882] [web_video_server]: Loading streamer plugin: web_video_server/stream/h264
[INFO] [1796304684.449072959] [web_video_server]: Loading streamer plugin: web_video_server/stream/mjpeg
[INFO] [1796304684.449270429] [web_video_server]: Loading streamer plugin: web_video_server/stream/png
[INFO] [1796304684.449384144] [web_video_server]: Loading streamer plugin: web_video_server/stream/ros_compressed
[INFO] [1796304684.449481629] [web_video_server]: Loading streamer plugin: web_video_server/stream/vp8
[INFO] [1796304684.449536195] [web_video_server]: Loading streamer plugin: web_video_server/stream/vp9
[INFO] [1796304684.449619721] [web_video_server]: Loading streamer plugin: web_video_server/snapshot/jpeg
[INFO] [1796304684.449834130] [web_video_server]: Loading streamer plugin: web_video_server/snapshot/png
[INFO] [1796304684.449899529] [web_video_server]: Loading streamer plugin: web_video_server/snapshot/ros_compressed
[INFO] [1796304684.450152399] [web_video_server]: Waiting For connections on 0.0.0.0:8080
[INFO] [1796305172.527259661] [web_video_server]: Handling Request: /
[INFO] [1796305487.370665898] [web_video_server]: Handling Request: /
[INFO] [1796305487.815730187] [web_video_server]: Handling Request: /favicon.ico
[INFO] [1796305490.538946687] [web_video_server]: Handling Request: /stream_viewer?topic=/image_raw
[INFO] [1796305490.604314319] [web_video_server]: Handling Request: /stream?topic=/image_raw
[INFO] [1796305490.604714451] [web_video_server.mjpeg_streamer]: Streaming topic /image_raw with QoS profile default

```

开发板 npu 型号如下，

npu-smi 23.0.rc3                           Version: 23.0.rc3

+-------+-------+----------------+---------+-----------+--------+----------------+------------------+
| NPU   | Name  | Health         | Power(W)| Temp(C)   |        | Hugepages-Usage(page) |
| Chip  | Device| Bus-Id         | AICore(%)| Memory-Usage(MB) |
+-------+-------+----------------+---------+-----------+--------+----------------+------------------+
| 0     | 310B4 | OK             | 6.8     | 58        | 15 / 79|
| 0     | 0     | NA             | 0       | 1499 / 3513 |
+-------+-------+----------------+---------+-----------+--------+----------------+------------------+


开发板 samples/notebooks/01-yolo5 导入的库如下：
```python
# 导入代码依赖
import cv2
import numpy as np
import ipywidgets as widgets
from IPython.display import display
import torch
from skvideo.io import vreader, FFmpegWriter
import IPython.display
from ais_bench.infer.interface import InferSession

from det_utils import letterbox, scale_coords, nms

```


用 go 语言写一个网页对该节点获取的图像使用开发板的 npu 进行 yolo 检测
