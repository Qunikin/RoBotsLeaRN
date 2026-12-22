#!/usr/bin/env python3
"""在 medical-pills 数据集上训练 YOLO 检测器。"""
import argparse
from pathlib import Path

from ultralytics import YOLO

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "medical-pills" / "pill-local.yaml"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="yolo26n.pt", help="预训练权重或模型名")
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--device", default="", help="0、0,1 或 cpu；留空自动选择")
    parser.add_argument("--name", default="pill_yolo")
    parser.add_argument("--patience", type=int, default=20)
    parser.add_argument("--fraction", type=float, default=1.0, help="只使用部分训练集（冒烟测试）")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not DATA.exists():
        raise FileNotFoundError(DATA)
    model = YOLO(args.model)
    train_args = dict(
        data=str(DATA),
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        workers=args.workers,
        project=str(ROOT / "runs"),
        name=args.name,
        exist_ok=True,
        patience=args.patience,
        fraction=args.fraction,
        seed=0,
        plots=True,
    )
    if args.device:
        train_args["device"] = args.device
    results = model.train(**train_args)
    print("save_dir:", results.save_dir)


if __name__ == "__main__":
    main()
