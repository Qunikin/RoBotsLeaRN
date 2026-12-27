#!/usr/bin/env python3
"""用 YOLO 权重对单张图像或目录做推理，并保存可视化结果。"""
import argparse
from pathlib import Path

import cv2
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parent
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", default="yolo26n.pt")
    parser.add_argument(
        "--source",
        default=str(ROOT / "medical-pills" / "images" / "val" / "gv_plate_029.jpg"),
    )
    parser.add_argument("--conf", type=float, default=0.25)
    parser.add_argument("--device", default="")
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--save-dir", default=str(ROOT / "outputs" / "predictions"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    is_dir = Path(args.source).is_dir()
    if is_dir:
        sources = sorted(
            p for p in Path(args.source).iterdir() if p.suffix.lower() in IMAGE_SUFFIXES
        )[: args.limit]
    else:
        sources = [Path(args.source)]

    save_dir = Path(args.save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)
    model = YOLO(args.weights)
    predict_args = dict(conf=args.conf, save=False, verbose=False)
    if args.device:
        predict_args["device"] = args.device

    for source in sources:
        result = model.predict(str(source), **predict_args)[0]
        annotated = result.plot()
        save_path = save_dir / f"{source.stem}_pred.jpg"
        cv2.imwrite(str(save_path), annotated)
        boxes = result.boxes
        count = 0 if boxes is None else len(boxes)
        print(f"{source.name}: {count} boxes, max_conf={0 if count == 0 else float(boxes.conf.max()):.3f} -> {save_path}")


if __name__ == "__main__":
    main()
