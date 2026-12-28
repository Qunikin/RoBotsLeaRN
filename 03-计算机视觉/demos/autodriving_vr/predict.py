#!/usr/bin/env python3
"""用训练好的 YOLO 权重对 AutoDrivingVR 场景图做推理，并保存可视化结果。

--json 输出平台风格检测结果（bboxes/scores/labels/det_labels），
可直接喂给 decision_tree/car_follow_tree.py 的 Decision.makeDecisionCar。
"""
import argparse
import json
from pathlib import Path

import cv2
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parent
DEFAULT_SOURCE = ROOT / "data" / "images"
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", default=str(ROOT / "weights" / "autodriving_yolo_best.pt"))
    parser.add_argument("--source", default=str(DEFAULT_SOURCE))
    parser.add_argument("--conf", type=float, default=0.25)
    parser.add_argument("--device", default="")
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--save-dir", default=str(ROOT / "outputs" / "predictions"))
    parser.add_argument("--json", action="store_true", help="额外输出 decision_tree 兼容的 JSON")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    source_path = Path(args.source)
    if source_path.is_dir():
        sources = sorted(
            p for p in source_path.iterdir() if p.suffix.lower() in IMAGE_SUFFIXES
        )[: args.limit]
    else:
        sources = [source_path]

    save_dir = Path(args.save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)
    model = YOLO(args.weights)
    predict_args = dict(conf=args.conf, save=False, verbose=False)
    if args.device:
        predict_args["device"] = args.device

    det_json = []
    for source in sources:
        result = model.predict(str(source), **predict_args)[0]
        annotated = result.plot()
        save_path = save_dir / f"{source.stem}_pred.jpg"
        cv2.imwrite(str(save_path), annotated)
        boxes = result.boxes
        count = 0 if boxes is None else len(boxes)
        max_conf = 0 if count == 0 else float(boxes.conf.max())
        print(f"{source.name}: {count} boxes, max_conf={max_conf:.3f} -> {save_path}")
        if args.json:
            det_json.append({
                "image": source.name,
                "bboxes": [] if count == 0 else boxes.xyxy.tolist(),
                "scores": [] if count == 0 else boxes.conf.tolist(),
                "labels": [] if count == 0 else boxes.cls.tolist(),
                "det_labels": [model.names[int(c)] for c in boxes.cls.tolist()],
            })
    if args.json and det_json:
        out = save_dir / "detections.json"
        out.write_text(json.dumps(det_json, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"detections json -> {out}")


if __name__ == "__main__":
    main()
