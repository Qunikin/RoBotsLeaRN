#!/usr/bin/env python3
"""检查 YOLO 数据集：图片/标签配对、类别、bbox 数量和尺寸。"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "medical-pills"


def main() -> None:
    total_images = 0
    total_boxes = 0
    for split in ("train", "val"):
        images = sorted((DATA / "images" / split).glob("*"))
        labels = sorted((DATA / "labels" / split).glob("*.txt"))
        image_stems = {p.stem for p in images}
        label_stems = {p.stem for p in labels}
        missing_labels = image_stems - label_stems
        boxes = 0
        classes = set()
        for label in labels:
            for line in label.read_text().strip().splitlines():
                parts = line.split()
                if not parts:
                    continue
                classes.add(parts[0])
                boxes += 1
        total_images += len(images)
        total_boxes += boxes
        sizes = {Image.open(p).size for p in images[:5]}
        print(f"{split}: {len(images)} images, {len(labels)} labels, {boxes} boxes")
        print(f"  class ids: {sorted(classes)}; missing labels: {len(missing_labels)}")
        print(f"  sample sizes: {sizes}")
    print(f"total: {total_images} images, {total_boxes} boxes")


if __name__ == "__main__":
    main()
