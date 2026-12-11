#!/usr/bin/env python3
"""Generate deterministic figures used by the course report deliverables."""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source_materials"
OUT = ROOT / "report_assets"


def setup_font() -> None:
    plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "Source Han Sans SC", "WenQuanYi Micro Hei", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False


def add_box(ax, xy, title, body, color):
    x, y = xy
    box = FancyBboxPatch((x, y), 2.15, 0.78, boxstyle="round,pad=0.04,rounding_size=0.08", linewidth=1.2, edgecolor="#334155", facecolor=color)
    ax.add_patch(box)
    ax.text(x + 1.075, y + 0.57, title, ha="center", va="center", fontsize=11, weight="bold")
    ax.text(x + 1.075, y + 0.25, body, ha="center", va="center", fontsize=9)


def add_arrow(ax, start, end):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=12, linewidth=1.3, color="#475569"))


def architecture() -> None:
    fig, ax = plt.subplots(figsize=(12, 6.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.text(6, 5.72, "家禽棚智能监测原型系统架构", ha="center", va="center", fontsize=16, weight="bold")
    add_box(ax, (0.30, 4.25), "视频源", "RTSP / USB / 本地文件", "#DBEAFE")
    add_box(ax, (3.05, 4.25), "视频接入", "后台线程 / 重连 / 最新帧", "#E0F2FE")
    add_box(ax, (5.80, 4.25), "视觉检测", "YOLO26 / YOLOv8 / YOLOv5", "#DCFCE7")
    add_box(ax, (8.55, 4.25), "预览与结果", "MJPEG / 检测统计", "#FEF3C7")
    add_box(ax, (0.30, 2.55), "环境传感源", "温度 / 湿度 / NH3 / CO2 / 光照", "#FCE7F3")
    add_box(ax, (3.05, 2.55), "接入与校验", "MQTT / 模拟器 / 时间校验", "#F3E8FF")
    add_box(ax, (5.80, 2.55), "服务层", "FastAPI HTTP 接口", "#E0E7FF")
    add_box(ax, (8.55, 2.55), "持久化与导出", "SQLite / CSV", "#FFE4E6")
    add_box(ax, (3.05, 0.65), "采集数据目录", "200 训练 / 50 验证", "#ECFCCB")
    add_box(ax, (5.80, 0.65), "训练与评估", "100 轮 / 同口径指标", "#DCFCE7")
    add_box(ax, (8.55, 0.65), "质量门禁", "标签 / 时间 / 指标 / 依赖", "#E2E8F0")
    for start, end in [
        ((2.45, 4.64), (3.05, 4.64)), ((5.20, 4.64), (5.80, 4.64)), ((7.95, 4.64), (8.55, 4.64)),
        ((2.45, 2.94), (3.05, 2.94)), ((5.20, 2.94), (5.80, 2.94)), ((7.95, 2.94), (8.55, 2.94)),
        ((9.62, 4.25), (9.62, 3.33)), ((4.12, 4.25), (4.12, 3.33)), ((4.12, 1.43), (4.12, 2.55)),
        ((5.20, 1.04), (5.80, 1.04)), ((7.95, 1.04), (8.55, 1.04)),
    ]:
        add_arrow(ax, start, end)
    ax.text(6, 0.12, "实线表示已具备模块或数据链路；运行部署仍需安装 FastAPI、MQTT 客户端并完成统一入口集成。", ha="center", fontsize=9.2, color="#475569")
    fig.tight_layout()
    fig.savefig(OUT / "system_architecture.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def metrics_comparison() -> None:
    models = ["YOLO26n", "YOLOv8n", "YOLOv5n"]
    metrics = {"Box(P)": [0.555, 0.664, 0.678], "Box(R)": [0.546, 0.551, 0.634], "mAP50": [0.615, 0.654, 0.636], "mAP50-95": [0.304, 0.332, 0.329]}
    colors = ["#2563EB", "#16A34A", "#EA580C", "#7C3AED"]
    x = list(range(len(models)))
    width = 0.18
    fig, ax = plt.subplots(figsize=(10, 5.2))
    for i, ((name, values), color) in enumerate(zip(metrics.items(), colors)):
        offsets = [value + (i - 1.5) * width for value in x]
        bars = ax.bar(offsets, values, width, label=name, color=color, alpha=0.9)
        for bar, value in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2, value + 0.012, f"{value:.3f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x, models)
    ax.set_ylim(0, 0.78)
    ax.set_ylabel("指标值")
    ax.set_title("三种轻量模型的同集验证结果", fontsize=14, weight="bold")
    ax.grid(axis="y", linestyle="--", alpha=0.28)
    ax.legend(ncol=4, frameon=False, loc="upper center")
    fig.tight_layout()
    fig.savefig(OUT / "metrics_comparison.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def validation_curves() -> None:
    directories = {"YOLO26n": "yolo26n_animals", "YOLOv8n": "yolov8n_animals", "YOLOv5n": "yolov5n_animals"}
    styles = {"YOLO26n": ("#2563EB", "-"), "YOLOv8n": ("#16A34A", "--"), "YOLOv5n": ("#EA580C", "-.")}
    fig, ax = plt.subplots(figsize=(9, 4.8))
    for label, directory in directories.items():
        path = SOURCE / "training" / "runs" / directory / "results.csv"
        with path.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        epochs = [int(row["epoch"]) for row in rows]
        values = [float(row["metrics/mAP50-95(B)"]) for row in rows]
        color, linestyle = styles[label]
        ax.plot(epochs, values, label=label, linewidth=1.7, color=color, linestyle=linestyle)
    ax.set_xlabel("训练轮次")
    ax.set_ylabel("mAP50-95")
    ax.set_title("验证集 mAP50-95 随训练轮次变化", fontsize=14, weight="bold")
    ax.set_xlim(1, 100)
    ax.set_ylim(0, 0.38)
    ax.grid(linestyle="--", alpha=0.3)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "validation_curves.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def data_distribution() -> None:
    classes = ["chicken", "duck", "pig", "cow", "horse"]
    train = [76, 64, 64, 68, 55]
    val = [13, 11, 12, 14, 14]
    x = list(range(len(classes)))
    width = 0.36
    fig, ax = plt.subplots(figsize=(9, 4.8))
    train_bars = ax.bar([value - width / 2 for value in x], train, width, label="训练集", color="#2563EB")
    val_bars = ax.bar([value + width / 2 for value in x], val, width, label="验证集", color="#F59E0B")
    for bars in (train_bars, val_bars):
        for bar in bars:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.2, str(int(bar.get_height())), ha="center", va="bottom", fontsize=9)
    ax.set_xticks(x, classes)
    ax.set_ylabel("标注框数量")
    ax.set_title("五类目标的训练集与验证集类别分布", fontsize=14, weight="bold")
    ax.set_ylim(0, 88)
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "data_distribution.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def sensor_trend() -> None:
    path = SOURCE / "exp" / "student1" / "sensor_result.csv"
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    indexes = list(range(1, len(rows) + 1))
    series = [("温度/℃", "temperature", "#DC2626"), ("湿度/%", "humidity", "#2563EB"), ("NH3/(相对读数)", "nh3", "#7C3AED"), ("光照/(相对读数)", "light", "#D97706")]
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.5), sharex=True)
    for ax, (title, key, color) in zip(axes.flat, series):
        values = [float(row[key]) for row in rows]
        ax.plot(indexes, values, color=color, linewidth=1.5)
        ax.set_title(title, fontsize=11)
        ax.grid(linestyle="--", alpha=0.3)
    for ax in axes[-1]:
        ax.set_xlabel("采样序号")
    fig.suptitle("环境传感器模拟采样趋势（26 条）", fontsize=14, weight="bold")
    fig.tight_layout()
    fig.savefig(OUT / "sensor_trend.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    setup_font()
    architecture()
    metrics_comparison()
    validation_curves()
    data_distribution()
    sensor_trend()
    for path in sorted(OUT.glob("*.png")):
        print(f"{path.name}: {path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
