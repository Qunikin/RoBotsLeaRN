#!/usr/bin/env python3
"""YOLO -> SAM -> Depth Anything 推理流水线。

输出：
- outputs/yolo_sam_depth.png: 检测框 / SAM 掩码 / 相对深度三联图
- outputs/artifacts.npz: 下游决策用的数组
- outputs/results.json: 候选目标表
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
from transformers import AutoImageProcessor, AutoModelForDepthEstimation, SamModel, SamProcessor
from ultralytics import YOLO

BASE = Path(__file__).resolve().parent
REPO = BASE.parents[2]
DEFAULT_IMAGE = REPO / "03-计算机视觉/demos/pill_detection/medical-pills/images/val/gv_plate_029.jpg"
DEFAULT_WEIGHTS = REPO / "03-计算机视觉/demos/pill_detection/weights/pill_yolo26n_best.pt"
DEFAULT_SAM = REPO / "models/sam-vit-base"
DEFAULT_DEPTH = REPO / "models/Depth-Anything-V2-Small-hf"


def resolve_device(device: str | None = None) -> torch.device:
    if device:
        return torch.device(device)
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def load_depth(model_path: str | Path, device: torch.device):
    processor = AutoImageProcessor.from_pretrained(str(model_path))
    model = AutoModelForDepthEstimation.from_pretrained(str(model_path)).to(device).eval()
    return processor, model


def load_sam(model_path: str | Path, device: torch.device):
    processor = SamProcessor.from_pretrained(str(model_path))
    model = SamModel.from_pretrained(str(model_path)).to(device).eval()
    return processor, model


@torch.inference_mode()
def estimate_depth(image: Image.Image, processor, model, device: torch.device) -> np.ndarray:
    """返回 HxW 的相对深度；数值越大通常表示越近（Depth Anything 的 inverse depth）。"""
    inputs = processor(images=image, return_tensors="pt").to(device)
    predicted = model(**inputs).predicted_depth
    h, w = image.size[1], image.size[0]
    resized = F.interpolate(
        predicted.unsqueeze(1), size=(h, w), mode="bicubic", align_corners=False
    ).squeeze()
    return resized.detach().cpu().numpy()


@torch.inference_mode()
def segment(image: Image.Image, boxes: np.ndarray, processor, model, device: torch.device):
    """SAM 以检测框为提示，返回每个框的最佳 mask 与 IoU 分数。"""
    sam_inputs = processor(images=image, input_boxes=[boxes.tolist()], return_tensors="pt").to(device)
    outputs = model(**sam_inputs, multimask_output=False)
    masks = processor.image_processor.post_process_masks(
        outputs.pred_masks.cpu(),
        sam_inputs["original_sizes"].cpu(),
        sam_inputs["reshaped_input_sizes"].cpu(),
        binarize=True,
    )[0][:, 0]
    iou = outputs.iou_scores[0, :, 0].detach().cpu().numpy()
    return masks.numpy(), iou


def detect(weights_path: str | Path, image_path: str | Path, conf: float, device: torch.device):
    model = YOLO(str(weights_path))
    result = model.predict(str(image_path), conf=conf, verbose=False, device=str(device))[0]
    if result.boxes is None or len(result.boxes) == 0:
        return np.zeros((0, 4), dtype=float), np.zeros((0,), dtype=float)
    boxes = result.boxes.xyxy.detach().cpu().numpy()
    scores = result.boxes.conf.detach().cpu().numpy()
    return boxes, scores


def build_candidates(boxes, conf, depth, masks, sam_iou):
    rows = []
    for i in range(len(boxes)):
        mask = masks[i].astype(bool)
        values = depth[mask] if mask.any() else depth[int((boxes[i, 1] + boxes[i, 3]) / 2), int((boxes[i, 0] + boxes[i, 2]) / 2):][:1]
        proximity = float(np.median(values)) if values.size else float("nan")
        area = float((boxes[i, 2] - boxes[i, 0]) * (boxes[i, 3] - boxes[i, 1]))
        rows.append(
            {
                "id": i + 1,
                "bbox_xyxy": [round(float(v), 1) for v in boxes[i]],
                "confidence": round(float(conf[i]), 4),
                "box_area_px": round(area, 1),
                "sam_iou": round(float(sam_iou[i]), 4),
                "mask_area_px": int(mask.sum()),
                "proximity": None if np.isnan(proximity) else round(proximity, 4),
            }
        )
    order = sorted(
        [row for row in rows if row["proximity"] is not None],
        key=lambda row: row["proximity"],
        reverse=True,
    )
    for rank, row in enumerate(order, start=1):
        row["proximity_rank"] = rank
    for row in rows:
        row.setdefault("proximity_rank", None)
    return rows


def save_visualization(image, boxes, conf, masks, iou, depth, rows, out_path: Path, top_k: int = 5) -> None:
    image_np = np.asarray(image)
    top = sorted(
        [row for row in rows if row["proximity"] is not None],
        key=lambda row: row["proximity_rank"],
    )[:top_k]

    fig, axes = plt.subplots(1, 3, figsize=(17, 5), dpi=130)
    # 1) YOLO boxes
    axes[0].imshow(image_np)
    for row in rows:
        x1, y1, x2, y2 = row["bbox_xyxy"]
        axes[0].add_patch(plt.Rectangle((x1, y1), x2 - x1, y2 - y1, fill=False, edgecolor="cyan", linewidth=0.8))
    for row in top:
        x1, y1, x2, y2 = row["bbox_xyxy"]
        axes[0].add_patch(plt.Rectangle((x1, y1), x2 - x1, y2 - y1, fill=False, edgecolor="red", linewidth=2))
        axes[0].text(x1, max(0, y1 - 6), f"#{row['proximity_rank']}", color="red", fontsize=9)
    axes[0].set_title(f"YOLO detections ({len(rows)}) | red = top {len(top)} nearest")
    axes[0].axis("off")

    # 2) SAM masks for top-k nearest
    overlay = image_np.astype(float) / 255.0
    colors = plt.cm.tab10(np.linspace(0, 1, max(len(top), 1)))[:, :3]
    for color, row in zip(colors, top):
        mask = masks[row["id"] - 1].astype(bool)
        overlay[mask] = overlay[mask] * 0.45 + color * 0.55
        ys, xs = np.where(mask)
        if len(xs):
            axes[1].text(xs.mean(), ys.mean(), str(row["id"]), color="white", fontsize=8, ha="center")
    axes[1].imshow(overlay)
    axes[1].set_title("SAM masks (top nearest candidates)")
    axes[1].axis("off")

    # 3) relative depth/proximity
    im = axes[2].imshow(depth, cmap="inferno")
    fig.colorbar(im, ax=axes[2], fraction=0.035, pad=0.02)
    axes[2].set_title("Depth Anything V2 (higher = closer / relative)")
    axes[2].axis("off")

    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def run_pipeline(
    image_path: str | Path = DEFAULT_IMAGE,
    weights_path: str | Path = DEFAULT_WEIGHTS,
    sam_model: str | Path = DEFAULT_SAM,
    depth_model: str | Path = DEFAULT_DEPTH,
    out_dir: str | Path = BASE / "outputs",
    conf: float = 0.25,
    max_boxes: int = 80,
    device: str | None = None,
    top_k: int = 5,
) -> dict:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    image_path = Path(image_path)
    image = Image.open(image_path).convert("RGB")
    dev = resolve_device(device)
    t0 = time.time()

    depth_processor, depth_net = load_depth(depth_model, dev)
    sam_processor, sam_net = load_sam(sam_model, dev)
    print(f"models loaded on {dev}: {time.time() - t0:.1f}s")

    t0 = time.time()
    boxes, confs = detect(weights_path, image_path, conf, dev)
    print(f"YOLO: {len(boxes)} boxes ({time.time() - t0:.1f}s)")
    if len(boxes) == 0:
        raise RuntimeError("YOLO 没有检测到目标；降低 --conf 或确认权重是 pill 数据集训练的。")
    if len(boxes) > max_boxes:
        order = np.argsort(confs)[::-1][:max_boxes]
        order = np.sort(order)
        boxes, confs = boxes[order], confs[order]
        print(f"capped to {max_boxes} boxes")

    t0 = time.time()
    depth = estimate_depth(image, depth_processor, depth_net, dev)
    print(f"Depth: {depth.shape} ({time.time() - t0:.1f}s)")

    t0 = time.time()
    masks, sam_iou = segment(image, boxes, sam_processor, sam_net, dev)
    print(f"SAM: {masks.shape} ({time.time() - t0:.1f}s)")

    rows = build_candidates(boxes, confs, depth, masks, sam_iou)
    result = {
        "image": str(image_path),
        "weights": str(weights_path),
        "device": str(dev),
        "conf_threshold": conf,
        "note": "proximity 为相对逆深度，数值越大通常越近；没有相机内参标定，不能直接当作米。",
        "num_detections": int(len(boxes)),
        "candidates": rows,
    }
    (out_dir / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    np.savez_compressed(
        out_dir / "artifacts.npz",
        image_rgb=np.asarray(image),
        boxes=boxes,
        conf=confs,
        masks=masks,
        depth=depth.astype(np.float32),
        sam_iou=sam_iou,
    )
    save_visualization(image, boxes, confs, masks, sam_iou, depth, rows, out_dir / "yolo_sam_depth.png", top_k=top_k)
    print("saved:", out_dir / "yolo_sam_depth.png", out_dir / "artifacts.npz", out_dir / "results.json")
    return result


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", default=str(DEFAULT_IMAGE))
    parser.add_argument("--weights", default=str(DEFAULT_WEIGHTS))
    parser.add_argument("--sam-model", default=str(DEFAULT_SAM))
    parser.add_argument("--depth-model", default=str(DEFAULT_DEPTH))
    parser.add_argument("--out-dir", default=str(BASE / "outputs"))
    parser.add_argument("--conf", type=float, default=0.25)
    parser.add_argument("--max-boxes", type=int, default=80)
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--device", default="")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    run_pipeline(
        image_path=args.image,
        weights_path=args.weights,
        sam_model=args.sam_model,
        depth_model=args.depth_model,
        out_dir=args.out_dir,
        conf=args.conf,
        max_boxes=args.max_boxes,
        device=args.device or None,
        top_k=args.top_k,
    )


if __name__ == "__main__":
    main()
