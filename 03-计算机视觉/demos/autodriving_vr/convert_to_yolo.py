#!/usr/bin/env python3
"""把 AutoDrivingVR 的 JSON 像素框标注转换成 YOLO txt 数据集。

输入（平台内置，采集自 AutoDrivingVR 仿真）：
    data/images/img_XXXXX.jpg        522x326 场景图
    data/annotations/img_XXXXX.json   {"boxes": [[x1, y1, x2, y2, class_id], ...]}
    data/project.json                "classes": [...]，类别顺序即 class_id

输出（Ultralytics YOLO 布局）：
    dataset/images/{train,val}/img_XXXXX.jpg   符号链接/复制
    dataset/labels/{train,val}/img_XXXXX.txt  "cls cx cy w h"（归一化）

划分与平台一致：img_00001..img_00400 为 train，img_00401..img_00500 为 val。
重复运行安全：输出目录会先清理。
"""
import argparse
import json
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "dataset"
TRAIN_END = 400  # img_00001..400 训练，401..500 验证（平台内置划分）


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--copy", action="store_true",
                        help="复制图片而不是符号链接（跨文件系统/上传时用）")
    return parser.parse_args()


def convert_image(img_path: Path, ann_path: Path, label_dir: Path) -> tuple[int, int]:
    """转换单张图：返回 (框数, 被丢弃的越界框数)。"""
    with Image.open(img_path) as im:
        w, h = im.size
    boxes = json.loads(ann_path.read_text(encoding="utf-8"))["boxes"]
    lines = []
    dropped = 0
    for x1, y1, x2, y2, cls in boxes:
        if x2 <= x1 or y2 <= y1:
            dropped += 1
            continue
        cx, cy = (x1 + x2) / 2.0 / w, (y1 + y2) / 2.0 / h
        bw, bh = (x2 - x1) / w, (y2 - y1) / h
        if not (0.0 <= cx < 1.0 and 0.0 <= cy < 1.0):
            dropped += 1
            continue
        lines.append(f"{cls} {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}")
    (label_dir / f"{img_path.stem}.txt").write_text(
        "\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return len(lines), dropped


def main() -> None:
    args = parse_args()
    project = json.loads((DATA / "project.json").read_text(encoding="utf-8"))
    classes = project["classes"]
    images = sorted((DATA / "images").glob("*.jpg"))
    if not images:
        raise FileNotFoundError(f"no images under {DATA / 'images'}")

    if OUT.exists():
        shutil.rmtree(OUT)
    stats = {"train": [0, 0, 0], "val": [0, 0, 0]}  # 图、框、丢弃
    for img_path in images:
        split = "train" if int(img_path.stem.split("_")[1]) <= TRAIN_END else "val"
        img_dir = OUT / "images" / split
        label_dir = OUT / "labels" / split
        img_dir.mkdir(parents=True, exist_ok=True)
        label_dir.mkdir(parents=True, exist_ok=True)
        ann_path = DATA / "annotations" / f"{img_path.stem}.json"
        if not ann_path.exists():
            raise FileNotFoundError(f"missing annotation: {ann_path}")
        n_boxes, dropped = convert_image(img_path, ann_path, label_dir)
        if args.copy:
            shutil.copy2(img_path, img_dir / img_path.name)
        else:
            link = img_dir / img_path.name
            if link.exists() or link.is_symlink():
                link.unlink()
            link.symlink_to(img_path.resolve())
        s = stats[split]
        s[0] += 1
        s[1] += n_boxes
        s[2] += dropped

    yaml = ROOT / "autodriving_vr.yaml"
    yaml.write_text(
        "# AutoDrivingVR 数据集：由 convert_to_yolo.py 从平台 JSON 标注生成\n"
        "train: ../dataset/images/train\n"
        "val: ../dataset/images/val\n"
        f"nc: {len(classes)}\n"
        "names:\n" + "\n".join(
            f"  {i}: {name}" for i, name in enumerate(classes)) + "\n",
        encoding="utf-8")

    print(f"classes ({len(classes)}): {classes}")
    for split, (n_img, n_box, n_drop) in stats.items():
        print(f"{split}: {n_img} images, {n_box} boxes, dropped {n_drop}")
    print(f"dataset -> {OUT}")
    print(f"config  -> {yaml}")


if __name__ == "__main__":
    main()
