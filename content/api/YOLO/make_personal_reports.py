#!/usr/bin/env python3
"""Generate and build the four personal reports and the group final report."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT_SRC = ROOT / "reports_src"
REQUESTS = ROOT / ".report_build/requests"
VALIDATION = ROOT / ".report_build/validation"
DELIVERABLES = ROOT / "deliverables"
ASSETS = ROOT / "report_assets"
SKILL_SCRIPT = Path("/data/data/com.termux/files/home/.agents/skills/academic-word/artifact-template-academic-word/scripts/academic_word.py")

DELIVERABLES.mkdir(exist_ok=True)
REPORT_SRC.mkdir(exist_ok=True)
REQUESTS.mkdir(parents=True, exist_ok=True)
VALIDATION.mkdir(parents=True, exist_ok=True)

summary = json.loads((DELIVERABLES / "model_tests/test_summary.json").read_text(encoding="utf-8"))
models = {item["model"]: item for item in summary["models"]}
DISPLAY = {"yolo26": "YOLO26n", "yolo8": "YOLOv8n", "yolo5": "YOLOv5n"}

CITATIONS = [
    {
        "id": "yolo26", "type": "web", "authors": ["Ultralytics"], "title": "Ultralytics YOLO26",
        "year": "2026", "accessed": "2026-12-09", "url": "https://docs.ultralytics.com/models/yolo26/",
    },
    {
        "id": "yolov8", "type": "web", "authors": ["Ultralytics"], "title": "Explore Ultralytics YOLOv8",
        "year": "2023", "accessed": "2026-12-09", "url": "https://docs.ultralytics.com/models/yolov8/",
    },
    {
        "id": "yolov5", "type": "web", "authors": ["Ultralytics"], "title": "Ultralytics YOLOv5",
        "year": "2020", "accessed": "2026-12-09", "url": "https://docs.ultralytics.com/models/yolov5/",
    },
    {
        "id": "opencv", "type": "web", "authors": ["OpenCV"], "title": "OpenCV: cv::VideoCapture Class Reference",
        "year": "2025", "accessed": "2026-12-09", "url": "https://docs.opencv.org/4.12.0/d8/dfe/classcv_1_1VideoCapture.html",
    },
    {
        "id": "mqtt", "type": "web", "authors": ["Andrew Banks", "Ed Briggs", "Ken Borgendale", "Rahul Gupta"],
        "title": "MQTT Version 5.0", "year": "2019", "accessed": "2026-12-09",
        "url": "https://docs.oasis-open.org/mqtt/mqtt/v5.0/os/mqtt-v5.0-os.html",
    },
    {
        "id": "fastapi", "type": "web", "authors": ["Sebastián Ramírez"], "title": "FastAPI",
        "year": "2026", "accessed": "2026-12-09", "url": "https://fastapi.tiangolo.com/",
    },
    {
        "id": "iso14040", "type": "web", "authors": ["International Organization for Standardization"],
        "title": "ISO 14040:2006 Environmental management — Life cycle assessment — Principles and framework",
        "year": "2006", "accessed": "2026-12-09", "url": "https://www.iso.org/standard/37456.html",
    },
    {
        "id": "ghgprotocol", "type": "web", "authors": ["World Resources Institute", "World Business Council for Sustainable Development"],
        "title": "The Greenhouse Gas Protocol: A Corporate Accounting and Reporting Standard, Revised Edition",
        "year": "2004", "accessed": "2026-12-09", "url": "https://ghgprotocol.org/corporate-standard",
    },
]


def asset(asset_id: str, filename: str, caption: str, width_mm: int = 142) -> dict:
    return {
        "id": asset_id,
        "kind": "figure",
        "path": str(ASSETS / filename),
        "caption": caption,
        "width_mm": width_mm,
    }


COMMON_ASSETS = [
    asset("sensor_trend", "sensor_trend.png", "环境传感器模拟采样趋势"),
    asset("video_pipeline", "personal_video_pipeline.png", "视频采集与检测调用链路"),
    asset("metrics", "personal_metrics_comparison.png", "导出模型在固定验证集上的总体指标"),
    asset("class_metrics", "personal_class_metrics.png", "五类动物检测结果对比"),
    asset("speed", "personal_inference_speed.png", "验证阶段单张图像耗时"),
    asset("detection_counts", "personal_detection_counts.png", "50 张验证图的分类检测数量"),
    asset("architecture", "system_architecture.png", "智能监测原型系统组成"),
    asset("distribution", "data_distribution.png", "训练集与验证集类别分布"),
    asset("yolo8_contact", "../deliverables/model_tests/yolo8_contact_sheet.jpg", "YOLOv8 在 6 张验证图上的识别结果", 148),
    asset("yolo26_contact", "../deliverables/model_tests/yolo26_contact_sheet.jpg", "YOLO26 在 6 张验证图上的识别结果", 148),
    asset("yolo5_contact", "../deliverables/model_tests/yolo5_contact_sheet.jpg", "YOLOv5 在 6 张验证图上的识别结果", 148),
]


student1 = """# 个人任务与完成边界

本人负责学生 1 的“数据接入”模块，工作范围包括环境传感器模拟、MQTT/HTTP 通信、数据字段清洗、CSV 导出和 SQLite 存储结构核验。交付证据为 `sensor_service.py`、`export_by_api.py`、`poultry_monitor.db`、`sensor_result.csv` 以及 26 条模拟采样记录。该模块面向课程原型，验证的是接口与数据契约，不代表真实养殖场的现场测量结果。

# 数据接入设计

## 环境数据模拟

服务端使用 FastAPI 组织 HTTP 接口，可在启动和停止模拟器、查询最新值、按时间区间查询历史之间切换[@fastapi]。模拟线程每次生成温度、湿度、氨气、二氧化碳和光照五项读数，并写入格式化时间与 Unix 时间戳。原始代码每 3 秒生成一条记录，取值范围分别为 24–29 ℃、60%–78%、5–20、600–1200 和 100–500。

MQTT 入口连接本机 1883 端口并订阅 `poultry/sensor` 主题[@mqtt]。当前消息处理函数只完成 UTF-8 解码和日志打印，尚未把 MQTT 负载送入统一校验与存储函数。因此，HTTP 模拟链路已有数据证据，MQTT 链路属于“连接与订阅代码已具备、消息入库待完善”的状态。

## 数据清洗与存储

采集记录先统一为固定字段名，再通过 CSV 以 `utf-8-sig` 编码导出，避免电子表格软件读取中文表头时乱码。数据库表 `poultry_env_data` 包含自增主键、设备编号、采集时间、五个环境量、照度字段和有效标志，并建立采集时间索引。现有服务仍将记录追加到内存列表，数据库表没有写入记录，这是下一阶段必须接通的环节。

| 字段 | 格式或单位 | 校验要求 | 当前状态 |
|---|---|---|---|
| temperature | 摄氏度 | 有限数，需按品种和日龄配置阈值 | 模拟器生成并通过范围检查 |
| humidity | 百分比 | 0–100，异常值不得进入统计 | 采样值位于 61.23–77.76 |
| nh3 | 代码未固定物理单位 | 上线前需依据传感器协议核准 | 当前仅作相对读数 |
| co2 | 代码未固定物理单位 | 上线前需核准量程与单位 | 当前仅作相对读数 |
| light | 代码未固定物理单位 | 标记为相对照度 | 当前仅用于趋势展示 |
| create_time | `YYYY-MM-DD HH:MM:SS` | 可解析、时间单调、与 ts 一致 | 26 条均可解析 |
| device_id | 文本 | 多设备时全局唯一 | 表结构已有，服务未写入 |
| data_valid | 整数 | 0 表示无效、1 表示有效 | 表结构已有，约束尚未设置 |

# 数据测试与核查

26 条 CSV 记录的覆盖时间为 2026-11-29 16:17:31 至 16:20:18。温度均值为 26.311 ℃，标准差 1.337；湿度均值 68.921%，标准差 4.908；氨气、二氧化碳和光照均值分别为 12.710、894.273 和 302.647。所有记录字段完整，数值均为有限数，字段顺序与导出脚本一致。

相邻记录的设计间隔为 3 秒。本次 26 条记录中最小间隔为 3 秒、最大间隔为 95 秒，平均间隔 6.68 秒，说明短时记录中存在采样缺口，不能把它解释为连续 3 秒无中断运行。后续应加入采集端序号和断点检测，并在导出时输出缺失区间。

{{figure:sensor_trend}}

| 测试项 | 方法 | 结果 | 证据 |
|---|---|---|---|
| CSV 字段完整性 | 读取表头与 26 行记录 | 通过 | 七列字段均存在 |
| 数值合法性 | 对五个环境量执行有限数检查 | 通过 | 无空值、NaN 或无穷值 |
| 时间可解析性 | 解析 create_time 并比较 ts | 通过 | 首尾时间与 167 秒跨度一致 |
| 数据库结构 | 查询 sqlite_master 与 table_info | 通过 | 表含 9 个字段及时间索引 |
| 数据库写入 | 统计表内记录 | 未完成 | 当前 0 条，服务仍使用内存列表 |
| MQTT 入库 | 核查消息处理逻辑 | 未完成 | 仅有解码与日志打印 |

# 问题分析与改进

第一，服务运行依赖尚未在当前解释器中锁定，FastAPI、Uvicorn 和 Paho MQTT 需要用项目虚拟环境安装并记录版本。第二，消息入口应共用同一个 `validate_and_store` 函数，避免 HTTP 与 MQTT 使用不同字段规则。第三，SQLite 写入应采用事务，并增加设备白名单、时间顺序检查和失败重试。第四，CSV 导出应优先读取数据库，确保导出文件与服务查询来自同一事实源。

# 个人协作记录与结论

本模块为视频检测组提供统一的采集时间与环境字段，为系统集成组提供 HTTP 查询、CSV 与 SQLite 接口。现阶段可交付的是可复现的模拟数据和结构设计，不能宣称已经完成生产级设备接入。验收时应同时提交依赖锁定文件、服务启动日志、MQTT 实发消息、数据库记录和 CSV 一致性对比。

本人负责部分已经形成完整的数据字段说明、26 条测试数据、导出文件和数据库模式；剩余工作集中在运行依赖安装、消息入库和持久化闭环。上述边界已写入系统测试记录，供集成组继续联调。
"""

student2 = """# 个人任务与完成边界

本人负责学生 2 的“视频处理”模块，主要实现摄像头、RTSP 和本地视频文件接入，使用 OpenCV 读取帧，在后台线程维护最新画面，并提供 FPS、丢帧、重连次数和 MJPEG 预览接口。交付代码为 `video_capture_module.py`。本报告同时使用三种导出模型对验证集图像进行离线识别，作为视觉链路的算法侧证据。

# 视频采集实现

`PoultryCoopVideoCapture` 将视频打开、读取和业务消费解耦。RTSP 输入优先使用 FFMPEG 后端，并设置 TCP 传输、缓冲区 1 和 3000 ms 超时；USB 设备号和本地文件路径使用普通 `VideoCapture` 打开[@opencv]。后台线程连续读取画面，在锁保护下替换 `latest_frame`，消费者只取得最新帧，避免旧帧无限积压。

读取失败时模块释放句柄、累加丢帧计数并在下一循环尝试重连；连续打开失败达到最大次数后退出。状态接口返回连接状态、30 帧滑动窗口平均 FPS、累计帧数、丢帧数和重连次数。MJPEG 生成器按 JPEG 质量 70 编码画面，适合浏览器实时预览。

{{figure:video_pipeline}}

| 方法或属性 | 输入与输出 | 作用 |
|---|---|---|
| `_open_stream` | 视频源字符串或设备号，返回打开结果 | 选择 RTSP 或普通来源 |
| `_capture_thread` | 无输入，持续更新 latest_frame | 后台采集与断线重连 |
| `get_frame` | 返回图像副本与成功标志 | 向检测模块提供线程安全帧 |
| `get_status` | 返回连接、FPS、总量、丢帧、重连 | 运行状态观测 |
| `generate_mjpeg` | 逐帧生成 JPEG 数据块 | Web 预览数据流 |
| `stop` | 停止循环并释放句柄 | 资源回收 |

# 视频质量与算法侧测试

当前环境没有配置真实摄像头地址，因此本次不能报告物理断网恢复时延。已完成静态代码审查与语法检查；断线分支、最大重连次数、句柄释放和状态统计均能在代码路径中找到。真实验收应分别断开网络 5 秒、30 秒和 60 秒，记录首次恢复时间、丢帧量和重建次数。

模型测试使用固定的 50 张验证图，统一输入尺寸 640、置信度阈值 0.25、IoU 0.7。三份导出权重均被重新加载，说明视频模块后续可以调用 Ultralytics 模型对象处理 `get_frame` 返回的图像。仍需注意，当前 `video_capture_module.py` 的主循环没有直接调用检测器，因此“取帧到检测再到预览”的在线闭环尚未集成。

{{figure:yolo8_contact}}

在 6 张抽样图中，YOLOv8 对 5 张至少产生一个检测框，能够识别鸡、鸭和部分多目标画面；067 图中的鸭未被检出，079 图中的鸭也未达到检测阈值。YOLO26 在 002 和 067 上漏检，并把 079 的鸭误判为猪；YOLOv5 把 002 的鸡误判为牛，079 仍然漏检。这些结果说明画面接入完成不等于检测稳定，应保留人工复核并继续扩充困难样本。

# 接口数据约定

检测模块应接受 BGR 三通道数组，返回类别、置信度和归一化边界框；视频模块只负责取帧与状态，不承接业务告警。若后续需要逐帧保存或跟踪，必须增加有界队列和持久化策略，不能继续依赖“只保留最新帧”的语义。出图分辨率建议按模型输入需求缩放，但不得改变标注框与原图坐标的映射关系。

# 个人协作记录与结论

本人向模型组提供可读取的图像接口，向集成组提供状态查询和 MJPEG 生成器，并使用统一的验证图完成算法侧抽检。当前交付证明视频类代码结构完整、模型可处理数据集中图片；未完成项是真实视频源联调、检测器嵌入主循环和长时间稳定性测试。

下一阶段应加入一个统一循环：采集线程取帧、检测器推理、在副本上绘制结果、编码为 MJPEG，同时把状态与检测统计写入同一日志。只有完成该循环并通过连续运行测试，才能把“视频接入模块”升级为“实时视觉监测功能”。
"""

student3 = """# 个人任务与数据基础

本人负责学生 3 的“智能分析”模块，包括五类动物数据的训练/验证组织、YOLO26n、YOLOv8n、YOLOv5n 三种模型训练、评价指标对比、权重导出和数据集图像识别测试。原训练使用 250 张图像，按 8:2 划分为 200 张训练图和 50 张验证图。标签类别为 chicken、duck、pig、cow、horse，验证集含 64 个标注框。

{{figure:distribution}}

训练集现有 198 个 txt 标签文件、329 个框，其中 327 个类别合法，另有 2 个类别值为 `-1` 的无效框；图片 019jpg.jpg、029jpg.jpg 对应的标签文件名为 019.txt、029.txt，与图像 stem 不一致。训练流程能够完成，但这些质量问题会降低可复现性。正式数据版本应先删除或重标负类别框，并统一文件命名。

# 训练配置与方法

三组模型使用相同的输入尺寸、批量、轮次、随机种子和硬件环境，使用 Ultralytics 8.4.216、Python 3.14.4、PyTorch 2.15.0+cu132 和 NVIDIA GeForce RTX 4070 Laptop GPU。YOLO26 使用去除 NMS 的设计思路，YOLOv8 使用解耦检测头，YOLOv5 使用成熟的轻量检测流程[@yolo26][@yolov8][@yolov5]。

| 参数 | 设置 |
|---|---|
| 输入尺寸 | 640 × 640 |
| 批量 | 16 |
| 训练轮次 | 100 |
| 初始学习率 | 0.01 |
| 随机种子 | 0 |
| 早停耐心 | 30 |
| 优化器 | auto |
| GPU 设备 | 0 |

| 模型 | 配置 | 融合后参数量 | GFLOPs | 原训练累计耗时 |
|---|---|---:|---:|---:|
| YOLO26n | yolo26n.yaml | 2,375,811 | 5.3 | 129.689 s |
| YOLOv8n | yolov8n.yaml | 3,006,623 | 8.1 | 100.256 s |
| YOLOv5n | yolov5n.yaml | 2,503,919 | 7.1 | 102.073 s |

# 导出与复验

训练完成后，将三份 `best.pt` 分别复制为 `yolo26Exp.pt`、`yolo8Exp.pt`、`yolo5Exp.pt`，再使用 Ultralytics 重新加载导出文件。复验没有只读取原训练日志，而是对固定验证集重新执行验证，并对全部 50 张验证图逐图预测。三份文件均可加载并产生结果，文件大小分别为 5.147 MB、5.968 MB 和 5.035 MB。

| 模型 | Precision | Recall | mAP50 | mAP50-95 | 50 图检测框数 |
|---|---:|---:|---:|---:|---:|
| YOLO26n | 0.5500 | 0.5472 | 0.6085 | 0.3016 | 56 |
| YOLOv8n | 0.6504 | 0.5727 | 0.6571 | 0.3333 | 63 |
| YOLOv5n | 0.6794 | 0.6333 | 0.6334 | 0.3290 | 64 |

{{figure:metrics}}

YOLOv8n 的 mAP50 与 mAP50-95 均为最高，说明在本数据与参数下综合定位和分类效果最好。YOLOv5n 的精确率和召回率最高，漏检相对较少，但 mAP50-95 比 YOLOv8n 低 0.0042。YOLO26n 参数量和 GFLOPs 最小，却没有取得最高精度，不能仅凭架构更新推断其在本数据上必然占优。

# 分类别结果与识别样例

| 类别 | YOLO26n mAP50-95 | YOLOv8n mAP50-95 | YOLOv5n mAP50-95 |
|---|---:|---:|---:|
| chicken | 0.4210 | 0.4655 | 0.4888 |
| duck | 0.2633 | 0.3380 | 0.2671 |
| pig | 0.2680 | 0.2613 | 0.2750 |
| cow | 0.2120 | 0.2059 | 0.2346 |
| horse | 0.3438 | 0.3957 | 0.3796 |

{{figure:class_metrics}}

鸡和马的指标相对较好，牛和猪在三种模型中的 mAP50-95 均低于 0.28。验证集每类只有 11–14 个实例，单个框的位置变化会明显影响类别指标；同时，数据中存在相似背景、遮挡和小目标。应优先补充牛、猪在不同姿态、尺度和光照下的样本，并复核边界框一致性。

{{figure:yolo8_contact}}

抽样结果显示，YOLOv8 能稳定识别多数鸡目标，并在 024 图中同时检出鸡和鸭；067 的鸭未检出，079 的鸭未通过阈值。不同模型的错误并不完全相同，说明单一总指标不足以描述部署风险。实际系统应保留置信度展示、人工复核和按类别配置告警阈值的能力。

{{figure:speed}}

复验阶段单张图像平均推理耗时约为：YOLO26n 2.21 ms、YOLOv8n 1.95 ms、YOLOv5n 1.77 ms。该数值来自 RTX 4070 Laptop GPU 的批量验证，只用于同机相对比较，不代表 CPU、手机或现场工控机性能。端侧部署前还需比较 ONNX、TensorRT 或量化格式的延迟、功耗和精度损失。

# 个人协作记录与结论

本人向视频组提供可以处理单帧图像的模型接口，向集成组提供三份命名统一的权重文件、逐图结果、验证指标和测试摘要。数据集小、标签异常和模型误判均已保留在测试记录中，没有用训练日志的理想值替代复验结果。

在本数据集上，YOLOv8n 适合作为精度优先的默认模型；若业务更重视召回且可接受略低 mAP，YOLOv5n 具有竞争力；YOLO26n 适合继续研究其轻量优势。正式发布前应修复标签、固定数据清单并至少重复训练三次，以均值与标准差报告稳定性。
"""

student4 = """# 个人任务与系统边界

本人负责学生 4 的“系统集成”部分，工作是把短视频采集、环境数据服务、模型文件、测试证据和提交文档组织成统一交付包，核对模块接口、运行依赖、数据来源和验收证据。当前系统定位为课程原型：模块代码和训练结果齐全，模型已导出并完成离线测试；统一 Web 主入口、实时告警推送、用户权限和现场部署尚未完成。

{{figure:architecture}}

# 集成对象与接口对照

| 模块 | 主要文件或产物 | 输入 | 输出 | 当前状态 |
|---|---|---|---|---|
| 视频处理 | video_capture_module.py | RTSP、USB 或视频文件 | 最新帧、FPS、MJPEG | 代码与语法检查通过，未接真实摄像头 |
| 环境数据 | sensor_service.py、export_by_api.py | 模拟器或 MQTT | HTTP 查询、CSV | 模拟数据与导出验证通过 |
| 智能分析 | yolo26Exp.pt、yolo8Exp.pt、yolo5Exp.pt | 图像或视频帧 | 类别、置信度、边界框 | 三份权重可加载并通过固定验证集测试 |
| 数据存储 | poultry_monitor.db | 环境记录 | SQLite 表 | 表与索引存在，当前无业务记录 |
| 测试交付 | test_summary.json、CSV、逐图预测目录 | 固定验证集 | 指标、日志、标注图 | 已生成并可复核 |

环境侧 HTTP 服务采用 FastAPI 形式，MQTT 客户端订阅 `poultry/sensor`[@fastapi][@mqtt]。视频侧由 OpenCV 后台线程维护最新帧[@opencv]。视觉分析当前通过导出模型对数据图片执行离线推理，尚未在视频主循环中自动调用。因此，接口对照表用于说明集成边界，不把离线测试结果等同于实时系统验收。

# 集成测试矩阵

| 编号 | 测试项 | 方法 | 结果 | 证据 |
|---|---|---|---|---|
| S01 | 脚本语法 | 对训练、导出、视频和传感脚本执行语法检查 | 通过 | py_compile 无错误 |
| S02 | 权重可加载 | 重新加载三个 `*Exp.pt` | 通过 | 三份文件均产生预测结果 |
| S03 | 固定验证集 | 50 张验证图重新验证 | 通过 | Precision、Recall、mAP 完整输出 |
| S04 | 逐图识别 | 对 50 张图保存标注图与 txt | 通过 | 每模型生成 50 张标注图 |
| S05 | 模型命名与完整性 | 检查文件名、大小和 SHA-256 | 通过 | 最终摘要保存三份文件校验值 |
| S06 | 环境 CSV | 检查字段、数值和时间 | 通过 | 26 条记录、七列字段完整 |
| S07 | SQLite 结构 | 查询表与索引 | 通过 | 9 个字段，含采集时间索引 |
| S08 | 传感服务运行 | 安装依赖并启动 8000 端口 | 未通过 | 当前环境缺少 FastAPI、Uvicorn、Paho |
| S09 | 数据库写入 | 查询记录数 | 未通过 | 当前 0 条，服务仍写内存 |
| S10 | 视频与模型闭环 | 检查视频主循环是否调用检测器 | 未完成 | 仅有离线图像测试，无实时主入口 |

# 综合测试结果

三份导出模型在固定验证集上的结果为：YOLO26n 的 mAP50-95 为 0.3016，YOLOv8n 为 0.3333，YOLOv5n 为 0.3290。YOLOv8n 综合精度最高；YOLOv5n 的 Precision 和 Recall 分别为 0.6794 和 0.6333，召回表现最好；YOLO26n 参数量最低，但本次没有取得最高精度。

{{figure:metrics}}

{{figure:detection_counts}}

每份权重均在 50 张验证图上完成逐图预测。置信度阈值 0.25 时，YOLO26n、YOLOv8n、YOLOv5n 分别输出 56、63、64 个检测框。该数量只描述预测输出，不等同于真实实例数或准确率；准确评价仍以标注框计算出的 Precision、Recall 和 mAP 为准。

{{figure:yolo8_contact}}

# 联调记录与问题清单

第一轮联调确认模型文件可以由 ultralytics 环境重新加载，三份权重名称与用户要求一致。第二轮对同一固定验证集执行验证和逐图预测，生成 `test_summary.json`、`test_summary.csv`、每类曲线、混淆矩阵和标注图。第三轮核对环境 CSV 与 SQLite 模式，发现环境服务仍使用内存数据且数据库记录为 0，因此没有把 CSV 写成数据库导出结果。第四轮核对视频模块，确认断线重连代码存在，但视频循环中没有模型推理调用。

发布前高优先级工作包括：安装并锁定 FastAPI、Uvicorn、Paho MQTT 和 OpenCV；建立统一主入口，协调视频线程、模型推理、API 和数据库；把环境记录写入 SQLite；将检测结果叠加到视频帧并暴露统一状态接口。中优先级工作包括日志轮转、接口鉴权、设备身份、告警确认和异常事件留存。

# 工程影响与部署建议

持续视频推理会增加电力、网络和存储开销，模型文件本身只有约 5–6 MB，主要成本来自视频解码和连续运行。建议采用抽帧或运动触发，只在需要时调用目标模型；对无事件画面循环覆盖，对异常前后保留短片段。环境数据量较小，应设置保留周期和访问审计，避免长期无限累积。

评价应采用 ISO 14040 的目标与范围、清单分析、影响评价和解释四阶段组织[@iso14040]；若进行排放核算，应遵循温室气体核算的完整性与透明性原则[@ghgprotocol]。当前只有训练时长和模型大小，没有整机功率、电能和电网排放因子，因此不能把训练秒数直接换算为碳排放。

# 协作记录与验收结论

四位成员按数据接入、视频处理、智能分析和系统集成分工。数据组交付 26 条模拟记录与字段规则；视频组交付后台采集类和接口说明；模型组交付三份导出权重、指标与逐图结果；本人完成接口对照、测试矩阵、问题清单和最终交付目录组织。

本次交付可以验收的内容是四人实验报告、三份可加载模型、固定验证集指标、50 张逐图预测结果、环境数据核查和系统集成记录。不能宣称完成的内容是实时 Web 闭环、真实 RTSP 断线恢复、数据库写入和现场告警。把未通过项明确保留，比用未运行功能填充验收结论更符合工程交付要求。
"""

final_report = """# 项目概述

本项目设计一个家禽养殖棚智能监测原型，将动物图像检测、环境传感数据、视频采集和结果查询组织在同一工程目录中。目标是为巡检人员提供“画面中有什么、环境读数是否变化、模型是否可信”的可查证据，辅助人工复核，而不是替代现场决策。

本期实际完成的内容包括：250 张五类动物图像的训练与验证、YOLO26n/YOLOv8n/YOLOv5n 三模型统一训练、三份权重导出、固定验证集复验、三模型逐图识别、OpenCV 视频采集类、FastAPI 环境数据接口草案、CSV 样例和 SQLite 表结构。当前系统仍属于模块级集成原型，尚未提供统一 Web 主入口和实时告警闭环。

{{figure:architecture}}

# 需求与总体设计

## 使用角色

饲养或巡检人员需要快速查看画面和环境状态；算法人员需要比较模型精度、速度和误判；数据维护人员需要核查标签、采样记录与数据库；课程评审人员需要依据代码、日志和测试结果判断系统是否可复现。

## 功能范围

视觉侧应支持图像或视频帧输入，输出 chicken、duck、pig、cow、horse 五类目标的类别、置信度和边界框。环境侧应接收温度、湿度、氨气、二氧化碳和光照，提供最新值、历史区间和 CSV 导出。集成侧应记录各模块状态，暴露失败原因，并为后续告警和人工确认保留接口。

## 非功能要求

视频线程与接口请求应解耦，避免查询阻塞取帧；训练和测试应固定随机种子、数据清单和输入尺寸；数据应区分真实实验产物、模拟读数和来源未随包提供的图像材料；接口和数据库应可追溯、可校验，生产部署还需鉴权与访问边界。

# 数据集与质量核查

图像数据共 250 张，训练集 200 张、验证集 50 张。验证集包含 64 个标注框，类别分布为 chicken 13、duck 11、pig 12、cow 14、horse 14。训练标签目录有 198 个 txt 文件，共 329 个框，其中 327 个类别合法，另有 2 个 `-1` 类别框。图片 019jpg.jpg 与 029jpg.jpg 的标签 stem 不匹配，分别以 019.txt 和 029.txt 存在。

{{figure:distribution}}

这些缺陷不阻止训练流程执行，但会影响数据一致性和复现解释。正式数据版本应先删除或重标负类别框，统一文件命名，并保存固定 split 清单。本文中的指标来自现有训练与导出复验结果，保留缺陷说明，不把清洗前的模型描述为最终生产版本。

# 模型训练与导出

三组模型使用相同参数：输入 640、批量 16、100 轮、初始学习率 0.01、随机种子 0、早停耐心 30、GPU 设备 0。环境为 Ultralytics 8.4.216、Python 3.14.4、PyTorch 2.15.0+cu132 与 RTX 4070 Laptop GPU 8 GB。

| 模型 | 配置 | 参数量 | GFLOPs | 导出文件 |
|---|---|---:|---:|---|
| YOLO26n | yolo26n.yaml | 2,375,811 | 5.3 | yolo26Exp.pt |
| YOLOv8n | yolov8n.yaml | 3,006,623 | 8.1 | yolo8Exp.pt |
| YOLOv5n | yolov5n.yaml | 2,503,919 | 7.1 | yolo5Exp.pt |

YOLO26 延续端到端检测设计，YOLOv8 使用解耦检测头，YOLOv5 代表成熟的轻量检测流程[@yolo26][@yolov8][@yolov5]。训练完成后将三份 `best.pt` 分别复制为交付名称，并重新加载执行验证与逐图预测，避免只检查文件存在而不检查可用性。

# 对比实验结果

| 模型 | Precision | Recall | mAP50 | mAP50-95 | 检测框数 |
|---|---:|---:|---:|---:|---:|
| YOLO26n | 0.5500 | 0.5472 | 0.6085 | 0.3016 | 56 |
| YOLOv8n | 0.6504 | 0.5727 | 0.6571 | 0.3333 | 63 |
| YOLOv5n | 0.6794 | 0.6333 | 0.6334 | 0.3290 | 64 |

{{figure:metrics}}

YOLOv8n 的 mAP50 和 mAP50-95 最高，作为精度优先的默认选择更合理。YOLOv5n 的精确率和召回率最高，适合更重视漏检控制且能接受同类综合精度略低的场景。YOLO26n 的参数量和计算量最小，但本数据与配置下没有取得最高精度，不能仅依赖版本新旧作部署判断。

# 分类别表现与识别样例

| 类别 | YOLO26n | YOLOv8n | YOLOv5n |
|---|---:|---:|---:|
| chicken | 0.4210 | 0.4655 | 0.4888 |
| duck | 0.2633 | 0.3380 | 0.2671 |
| pig | 0.2680 | 0.2613 | 0.2750 |
| cow | 0.2120 | 0.2059 | 0.2346 |
| horse | 0.3438 | 0.3957 | 0.3796 |

{{figure:class_metrics}}

鸡和马的指标总体高于牛和猪。牛、猪在三模型中的 mAP50-95 均低于 0.28，可能与训练样本少、姿态差异、遮挡、背景相似和边界框标注不一致有关。验证集每类只有 11–14 个实例，单个框的变化就会显著影响类别均值。

{{figure:yolo8_contact}}

抽样识别证明模型能够处理数据集内图片：YOLOv8 在 6 张样例中的 5 张至少检出一个目标，并能识别鸡、鸭和多目标画面；但对 067 的鸭漏检，对 079 的鸭未产生框。YOLO26 和 YOLOv5 也在不同样例中出现漏检或跨类误判。系统界面应显示置信度、允许人工复核，并按场景单独配置阈值。

{{figure:speed}}

RTX 4070 Laptop 上单张验证推理约为 YOLO26n 2.21 ms、YOLOv8n 1.95 ms、YOLOv5n 1.77 ms。该数值包含验证器统计的预处理、推理和后处理阶段，只用于同机比较；端侧性能还需实际导出 ONNX/TensorRT 并在目标硬件测试。

# 系统集成与测试

视频模块使用 OpenCV 打开 RTSP、USB 或文件源，并通过后台线程维护最新帧和连接状态[@opencv]。环境模块使用 FastAPI 提供 HTTP 接口，并保留 MQTT 订阅入口[@fastapi][@mqtt]。当前环境依赖未全部安装，数据库表尚未被服务写入，视频循环也没有自动调用模型，因此系统测试将离线模型验证与在线服务测试分开报告。

| 测试类别 | 已完成的证据 | 仍缺失的闭环 |
|---|---|---|
| 模型 | 权重加载、固定验证、逐图预测、曲线与混淆矩阵 | 跨设备部署和量化精度复验 |
| 视频 | 采集类、重连逻辑、MJPEG 生成器和语法检查 | 真实 RTSP 断网恢复与实时检测 |
| 环境 | 模拟器、26 条 CSV、HTTP 字段与统计校验 | 服务启动、依赖锁定、MQTT 入库 |
| 存储 | SQLite 表结构和采集时间索引 | 记录写入、导出同源与数据生命周期 |
| 交付 | 三份模型、CSV/JSON 摘要、标注图和报告 | 统一入口、鉴权、告警和部署脚本 |

{{figure:detection_counts}}

置信度阈值 0.25 时，三模型分别对 50 张验证图输出 56、63 和 64 个检测框。检测数量只能说明模型输出规模，不能替代 Precision、Recall 和 mAP。真实部署还应增加按事件抽样的人工复核，统计误报、漏报和处置成本。

# 工程影响与可持续改进

主要资源消耗来自持续视频解码和推理，而不是 5–6 MB 的模型文件。建议使用抽帧、运动触发或背景差分作为门控，减少无变化画面的重复推理；视频只保留异常前后短片段；训练阶段记录功率积分和设备总能耗，部署阶段记录单位视频小时能耗。环境数据应设置保留周期、访问审计和备份策略。

工程影响评价按生命周期目标、清单、影响和解释组织[@iso14040]，排放核算应保持完整性、一致性与透明性[@ghgprotocol]。当前没有功率、电能和电网排放因子，不能把训练累计时间直接换算为碳排数值。现阶段能够确定的是模型较小、推理时间较短，但长期视频能耗和数据治理仍需实测。

# 协作记录与结论

四位成员按“数据接入、视频处理、智能分析、系统集成”分工。个人报告分别记录环境数据、视频采集、模型训练与集成测试；小组报告负责统一需求、指标和交付清单。姓名、学号、教师等身份字段未随材料提供，因此文档封面使用角色名称，不虚构个人身份信息。

本项目的可验收成果是四人实验报告、三份导出模型、统一验证集指标、50 张逐图预测、环境数据样例和系统集成测试记录。统一 Web 主入口、数据库写入、真实视频联调和生产告警尚未完成，应作为下一阶段任务。该结论与现有代码和测试输出一致：模型已经能识别数据集图片，但系统仍未达到连续运行的生产验收标准。
"""


REPORTS = [
    {
        "output_stem": "06_个人模块与协作记录_学生1_数据接入",
        "author": "学生 1（数据接入）",
        "title": "个人实验报告：传感器数据接入、清洗与存储",
        "markdown": student1,
        "asset_ids": {"sensor_trend"},
        "citation_ids": {"fastapi", "mqtt"},
    },
    {
        "output_stem": "06_个人模块与协作记录_学生2_视频处理",
        "author": "学生 2（视频处理）",
        "title": "个人实验报告：视频流接入、显示与识别测试",
        "markdown": student2,
        "asset_ids": {"video_pipeline", "yolo8_contact"},
        "citation_ids": {"opencv"},
    },
    {
        "output_stem": "06_个人模块与协作记录_学生3_智能分析",
        "author": "学生 3（智能分析）",
        "title": "个人实验报告：三模型训练、导出与评价",
        "markdown": student3,
        "asset_ids": {"distribution", "metrics", "class_metrics", "yolo8_contact", "speed"},
        "citation_ids": {"yolo26", "yolov8", "yolov5"},
    },
    {
        "output_stem": "06_个人模块与协作记录_学生4_系统集成",
        "author": "学生 4（系统集成）",
        "title": "个人实验报告：模块集成、测试与交付",
        "markdown": student4,
        "asset_ids": {"architecture", "metrics", "detection_counts", "yolo8_contact"},
        "citation_ids": {"fastapi", "mqtt", "opencv", "iso14040", "ghgprotocol"},
    },
    {
        "output_stem": "07_最终作品_自选智能监测软件系统设计与实现",
        "author": "课程实训项目组",
        "title": "自选智能监测软件系统设计与实现",
        "markdown": final_report,
        "asset_ids": {"architecture", "distribution", "metrics", "class_metrics", "yolo8_contact", "speed", "detection_counts"},
        "citation_ids": {"yolo26", "yolov8", "yolov5", "opencv", "mqtt", "fastapi", "iso14040", "ghgprotocol"},
    },
]


def make_request(item: dict) -> dict:
    warnings: list[str] = []
    citations = [citation for citation in CITATIONS if citation["id"] in item["citation_ids"]]
    assets = [entry for entry in COMMON_ASSETS if entry["id"] in item["asset_ids"]]
    return {
        "mode": "draft",
        "document_type": "course_report",
        "metadata": {
            "author": item["author"],
            "institution": "课程实训报告",
            "course": "智能监测软件系统设计与实现",
            "date": "2026年12月",
            "title": item["title"],
        },
        "requirements": {
            "citation_style": "GB/T 7714-2015 numeric",
            "include_toc": True,
            "cover_choice": "generic",
            "external_template": None,
            "conflict_resolution": None,
            "required_metadata": [],
        },
        "content": {
            "markdown": item["markdown"],
            "source_docx": None,
            "abstract_cn": "",
            "keywords_cn": [],
            "abstract_en": "",
            "keywords_en": [],
        },
        "citations": citations,
        "assets": assets,
        "output_name": f"{item['output_stem']}.docx",
    }


for item in REPORTS:
    request = make_request(item)
    md_path = REPORT_SRC / f"{item['output_stem']}.md"
    request_path = REQUESTS / f"{item['output_stem']}.json"
    output_path = DELIVERABLES / f"{item['output_stem']}.docx"
    validation_path = VALIDATION / f"{item['output_stem']}.json"
    md_path.write_text(item["markdown"].strip() + "\n", encoding="utf-8")
    request_path.write_text(json.dumps(request, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    subprocess.run(
        [sys.executable, str(SKILL_SCRIPT), "build", "--request", str(request_path), "--output", str(output_path)],
        check=True,
    )
    subprocess.run(
        [
            sys.executable, str(SKILL_SCRIPT), "validate", "--input", str(output_path),
            "--request", str(request_path), "--json-report", str(validation_path),
        ],
        check=True,
    )
    print(f"BUILT {output_path.name} ({output_path.stat().st_size} bytes)")
