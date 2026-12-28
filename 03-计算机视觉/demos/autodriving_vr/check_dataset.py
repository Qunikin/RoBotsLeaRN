#!/usr/bin/env python3
"""检查 AutoDrivingVR YOLO 数据集：配对、类别、框数与尺寸。

先运行 convert_to_yolo.py 生成 dataset/，再运行本脚本。
"""
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "dataset"
CLASSES = [
    "roadblock", "red_light", "green_light", "yellow_light",
    "speed_limit_30", "speed_limit_60", "person", "car",
]


def main() -> None:
    total_images = 0
    total_boxes = 0
    for split in ("train", "val"):
        images = sorted((DATA / "images" / split).glob("*"))
        labels = sorted((DATA / "labels" / split).glob("*.txt"))
        image_stems = {p.stem for p in images}
        label_stems = {p.stem for p in labels}
        missing_labels = image_stems - label_stems
        missing_images = label_stems - image_stems
        boxes = 0
        class_count: Counter[str] = Counter()
        for label in labels:
            for line in label.read_text().strip().splitlines():
                parts = line.split()
                if not parts:
                    continue
                class_count[CLASSES[int(parts[0])]] += 1
                boxes += 1
        total_images += len(images)
        total_boxes += boxes
        sizes = {Image.open(p).size for p in images[:5]}
        print(f"{split}: {len(images)} images, {len(labels)} labels, {boxes} boxes")
        print(f"  missing labels: {len(missing_labels)}, missing images: {len(missing_images)}")
        print(f"  per-class: {dict(class_count)}")
        print(f"  sample sizes: {sizes}")
    print(f"total: {total_images} images, {total_boxes} boxes")


if __name__ == "__main__":
    main()
