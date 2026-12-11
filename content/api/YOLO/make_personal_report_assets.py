#!/usr/bin/env python3
"""Build report figures from the exported-model validation summary."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "report_assets"
SUMMARY_PATH = ROOT / "deliverables/model_tests/test_summary.json"

plt.rcParams["font.sans-serif"] = [
    "Noto Sans CJK SC",
    "Source Han Sans SC",
    "WenQuanYi Micro Hei",
    "DejaVu Sans",
]
plt.rcParams["axes.unicode_minus"] = False

LABELS = {"yolo26": "YOLO26n", "yolo8": "YOLOv8n", "yolo5": "YOLOv5n"}
COLORS = {"yolo26": "#2563EB", "yolo8": "#16A34A", "yolo5": "#EA580C"}


def load_models() -> list[dict]:
    return json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))["models"]


def validation_metrics(models: list[dict]) -> None:
    metrics = [
        ("Precision", "precision"),
        ("Recall", "recall"),
        ("mAP50", "mAP50"),
        ("mAP50-95", "mAP50-95"),
    ]
    x = list(range(len(metrics)))
    width = 0.24
    fig, ax = plt.subplots(figsize=(10, 5.2))
    for offset, model in zip((-width, 0, width), models):
        values = [model["validation"][key] for _, key in metrics]
        bars = ax.bar([v + offset for v in x], values, width, label=LABELS[model["model"]], color=COLORS[model["model"]])
        for bar, value in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2, value + 0.012, f"{value:.3f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x, [name for name, _ in metrics])
    ax.set_ylim(0, 0.82)
    ax.set_ylabel("指标值")
    ax.set_title("导出模型在固定验证集上的总体指标", fontsize=14, weight="bold")
    ax.grid(axis="y", linestyle="--", alpha=0.28)
    ax.legend(ncol=3, frameon=False, loc="upper center")
    fig.tight_layout()
    fig.savefig(ASSETS / "personal_metrics_comparison.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def class_metrics(models: list[dict]) -> None:
    classes = ["chicken", "duck", "pig", "cow", "horse"]
    x = list(range(len(classes)))
    width = 0.24
    fig, ax = plt.subplots(figsize=(10, 5.2))
    for offset, model in zip((-width, 0, width), models):
        values = [model["per_class"][name]["validation_mAP50-95"] for name in classes]
        bars = ax.bar([v + offset for v in x], values, width, label=LABELS[model["model"]], color=COLORS[model["model"]])
        for bar, value in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2, value + 0.008, f"{value:.2f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x, classes)
    ax.set_ylim(0, 0.58)
    ax.set_ylabel("mAP50-95")
    ax.set_title("五类动物检测结果对比", fontsize=14, weight="bold")
    ax.grid(axis="y", linestyle="--", alpha=0.28)
    ax.legend(ncol=3, frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(ASSETS / "personal_class_metrics.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def inference_speed(models: list[dict]) -> None:
    stages = ["preprocess", "inference", "postprocess"]
    x = list(range(len(stages)))
    width = 0.24
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    for offset, model in zip((-width, 0, width), models):
        values = [model["validation"]["speed_ms"][stage] for stage in stages]
        bars = ax.bar([v + offset for v in x], values, width, label=LABELS[model["model"]], color=COLORS[model["model"]])
        for bar, value in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2, value + 0.035, f"{value:.2f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x, ["预处理", "推理", "后处理"])
    ax.set_ylabel("每张图像耗时 / ms")
    ax.set_title("RTX 4070 Laptop 上的验证阶段耗时", fontsize=14, weight="bold")
    ax.grid(axis="y", linestyle="--", alpha=0.28)
    ax.legend(ncol=3, frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(ASSETS / "personal_inference_speed.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def detection_counts(models: list[dict]) -> None:
    classes = ["chicken", "duck", "pig", "cow", "horse"]
    x = list(range(len(classes)))
    width = 0.24
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    for offset, model in zip((-width, 0, width), models):
        values = [model["prediction"]["class_counts"].get(name, 0) for name in classes]
        bars = ax.bar([v + offset for v in x], values, width, label=LABELS[model["model"]], color=COLORS[model["model"]])
        for bar, value in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2, value + 0.35, str(value), ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x, classes)
    ax.set_ylabel("置信度 0.25 以上的检测框数")
    ax.set_title("50 张验证图的逐图预测数量", fontsize=14, weight="bold")
    ax.grid(axis="y", linestyle="--", alpha=0.28)
    ax.legend(ncol=3, frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(ASSETS / "personal_detection_counts.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def add_box(ax, x, y, title, body, color):
    ax.add_patch(FancyBboxPatch((x, y), 2.1, 0.78, boxstyle="round,pad=0.03,rounding_size=0.08", linewidth=1.1, edgecolor="#334155", facecolor=color))
    ax.text(x + 1.05, y + 0.53, title, ha="center", va="center", fontsize=10.5, weight="bold")
    ax.text(x + 1.05, y + 0.23, body, ha="center", va="center", fontsize=8.7)


def video_pipeline() -> None:
    fig, ax = plt.subplots(figsize=(11.2, 3.9))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 3.5)
    ax.axis("off")
    ax.text(5.5, 3.18, "视频采集与检测调用链路", ha="center", va="center", fontsize=15, weight="bold")
    add_box(ax, 0.25, 1.35, "视频源", "RTSP / USB / 文件", "#DBEAFE")
    add_box(ax, 2.9, 1.35, "后台采集线程", "重连 / 最新帧 / FPS", "#E0F2FE")
    add_box(ax, 5.55, 1.35, "导出模型", "YOLO26 / YOLOv8 / YOLOv5", "#DCFCE7")
    add_box(ax, 8.2, 1.35, "预览与记录", "标注图 / txt / 测试指标", "#FEF3C7")
    for start, end in [((2.35, 1.74), (2.9, 1.74)), ((5.0, 1.74), (5.55, 1.74)), ((7.65, 1.74), (8.2, 1.74))]:
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=13, linewidth=1.3, color="#475569"))
    ax.text(5.5, 0.45, "当前仓库完成离线的权重导出与逐图测试；统一 Web 主入口属于后续集成工作。", ha="center", fontsize=9.2, color="#475569")
    fig.tight_layout()
    fig.savefig(ASSETS / "personal_video_pipeline.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    models = load_models()
    validation_metrics(models)
    class_metrics(models)
    inference_speed(models)
    detection_counts(models)
    video_pipeline()
    for path in sorted(ASSETS.glob("personal_*.png")):
        print(f"{path.name}: {path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
