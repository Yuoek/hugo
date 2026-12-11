#!/usr/bin/env python3
"""Export trained detectors and run a fixed validation/prediction test."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import time
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps
from ultralytics import YOLO


MODEL_SPECS = (
    ("yolo26", "yolo26n_animals", "yolo26Exp.pt"),
    ("yolo8", "yolov8n_animals", "yolo8Exp.pt"),
    ("yolo5", "yolov5n_animals", "yolo5Exp.pt"),
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def flt(value: object) -> float:
    return round(float(value), 6)


def make_contact_sheet(paths: list[Path], output: Path, columns: int = 3) -> None:
    if not paths:
        return
    thumb_width = 520
    thumb_height = 360
    margin = 18
    label_height = 34
    rows = (len(paths) + columns - 1) // columns
    sheet = Image.new(
        "RGB",
        (
            columns * thumb_width + (columns + 1) * margin,
            rows * (thumb_height + label_height) + (rows + 1) * margin,
        ),
        "white",
    )
    draw = ImageDraw.Draw(sheet)
    for index, path in enumerate(paths):
        image = Image.open(path).convert("RGB")
        image = ImageOps.contain(image, (thumb_width, thumb_height))
        x = margin + (index % columns) * (thumb_width + margin)
        y = margin + (index // columns) * (thumb_height + label_height + margin)
        offset_x = x + (thumb_width - image.width) // 2
        offset_y = y + (thumb_height - image.height) // 2
        sheet.paste(image, (offset_x, offset_y))
        draw.text((x + 4, y + thumb_height + 8), path.name, fill="black")
    sheet.save(output, quality=92)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("/home/yang/Yuoek/Yolo"))
    parser.add_argument("--device", default="0")
    args = parser.parse_args()

    root = args.root.resolve()
    data = root / "training/datasets/animals/animal.yaml"
    runs = root / "training/runs"
    export_dir = root / "deliverables/models"
    test_dir = root / "deliverables/model_tests"
    export_dir.mkdir(parents=True, exist_ok=True)
    test_dir.mkdir(parents=True, exist_ok=True)

    summary: dict[str, object] = {
        "dataset": str(data),
        "split": "val",
        "imgsz": 640,
        "confidence": 0.25,
        "iou": 0.7,
        "models": [],
    }
    csv_rows: list[dict[str, object]] = []

    for slug, run_name, delivery_name in MODEL_SPECS:
        source_weight = runs / run_name / "weights/best.pt"
        if not source_weight.is_file():
            raise FileNotFoundError(source_weight)
        delivery_weight = export_dir / delivery_name
        shutil.copy2(source_weight, delivery_weight)

        test_start = time.perf_counter()
        model = YOLO(str(delivery_weight))
        load_seconds = time.perf_counter() - test_start

        validation = model.val(
            data=str(data),
            split="val",
            imgsz=640,
            batch=16,
            device=args.device,
            plots=True,
            project=str(test_dir),
            name=f"{slug}_val",
            exist_ok=True,
            verbose=False,
        )
        result_dict = validation.results_dict
        speed = validation.speed
        names = model.names
        class_maps = list(validation.box.maps)

        prediction = model.predict(
            source=str(root / "training/datasets/animals/images/val"),
            imgsz=640,
            conf=0.25,
            iou=0.7,
            device=args.device,
            save=True,
            save_txt=True,
            save_conf=True,
            project=str(test_dir),
            name=f"{slug}_predict",
            exist_ok=True,
            verbose=False,
        )

        detected_classes: Counter[str] = Counter()
        confidence_by_class: dict[str, list[float]] = {}
        image_detection_counts: list[dict[str, object]] = []
        for result in prediction:
            classes = result.boxes.cls.tolist() if result.boxes is not None else []
            confidences = result.boxes.conf.tolist() if result.boxes is not None else []
            image_counts: Counter[str] = Counter()
            for class_id, confidence in zip(classes, confidences):
                label = str(names[int(class_id)])
                image_counts[label] += 1
                detected_classes[label] += 1
                confidence_by_class.setdefault(label, []).append(float(confidence))
            image_detection_counts.append(
                {
                    "image": Path(result.path).name,
                    "detections": sum(image_counts.values()),
                    "classes": dict(sorted(image_counts.items())),
                }
            )

        prediction_dir = test_dir / f"{slug}_predict"
        sample_names = ("002.jpg", "005.jpg", "024.jpg", "036.jpg", "067.jpg", "079.jpg")
        sample_paths = [prediction_dir / name for name in sample_names if (prediction_dir / name).is_file()]
        contact_sheet = test_dir / f"{slug}_contact_sheet.jpg"
        make_contact_sheet(sample_paths, contact_sheet)

        per_class = {}
        for class_id, class_map in enumerate(class_maps):
            label = str(names[class_id])
            confs = confidence_by_class.get(label, [])
            per_class[label] = {
                "validation_mAP50-95": flt(class_map),
                "predicted_instances_at_conf_0.25": detected_classes.get(label, 0),
                "mean_prediction_confidence": flt(sum(confs) / len(confs)) if confs else None,
            }

        model_summary = {
            "model": slug,
            "source_weight": str(source_weight),
            "exported_weight": str(delivery_weight),
            "sha256": sha256(delivery_weight),
            "size_bytes": delivery_weight.stat().st_size,
            "load_seconds": round(load_seconds, 6),
            "validation": {
                "precision": flt(result_dict["metrics/precision(B)"]),
                "recall": flt(result_dict["metrics/recall(B)"]),
                "mAP50": flt(result_dict["metrics/mAP50(B)"]),
                "mAP50-95": flt(result_dict["metrics/mAP50-95(B)"]),
                "speed_ms": {key: round(float(value), 6) for key, value in speed.items()},
            },
            "per_class": per_class,
            "prediction": {
                "images": len(prediction),
                "total_detections": sum(detected_classes.values()),
                "class_counts": dict(sorted(detected_classes.items())),
                "per_image": image_detection_counts,
                "contact_sheet": str(contact_sheet),
            },
        }
        summary["models"].append(model_summary)
        csv_rows.append(
            {
                "model": slug,
                "exported_weight": delivery_name,
                "size_mb": f"{delivery_weight.stat().st_size / 1024 / 1024:.3f}",
                "precision": f"{model_summary['validation']['precision']:.6f}",
                "recall": f"{model_summary['validation']['recall']:.6f}",
                "mAP50": f"{model_summary['validation']['mAP50']:.6f}",
                "mAP50-95": f"{model_summary['validation']['mAP50-95']:.6f}",
                "predicted_images": len(prediction),
                "detections_conf_0.25": sum(detected_classes.values()),
                "load_seconds": f"{load_seconds:.6f}",
            }
        )

    with (test_dir / "test_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    with (test_dir / "test_summary.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(csv_rows[0]))
        writer.writeheader()
        writer.writerows(csv_rows)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
