#!/usr/bin/env python3
"""把 YOLO+SAM+Depth 的结果变成抓取候选：筛选、排序、求图像平面抓取几何。"""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import numpy as np


@dataclass
class GraspCandidate:
    id: int
    proximity_rank: int
    proximity: float
    sam_iou: float
    mask_area_px: int
    center_xy: list[float]
    major_axis_px: float
    minor_axis_px: float
    major_yaw_deg: float
    grasp_yaw_deg: float
    gripper_width_px: float
    aspect_ratio: float
    valid: bool
    reject_reasons: list[str] = field(default_factory=list)


def image_moments_geometry(mask: np.ndarray) -> dict[str, Any]:
    ys, xs = np.nonzero(mask)
    if len(xs) < 20:
        raise ValueError("mask 太小，无法估计几何")
    pts = np.column_stack([xs, ys]).astype(float)
    center = pts.mean(axis=0)
    cov = np.cov(pts - center, rowvar=False)
    eigvals, eigvecs = np.linalg.eigh(cov)
    # eigh 升序：[短轴, 长轴]；均匀填充椭圆的半轴 a 满足 var=a^2/4，故全轴 ≈ 4*sqrt(var)
    minor_px = 4.0 * math.sqrt(max(eigvals[0], 0.0))
    major_px = 4.0 * math.sqrt(max(eigvals[1], 0.0))
    major_vec = eigvecs[:, 1]
    major_yaw = math.degrees(math.atan2(major_vec[1], major_vec[0])) % 180.0
    return {
        "center_xy": [float(center[0]), float(center[1])],
        "major_axis_px": float(major_px),
        "minor_axis_px": float(minor_px),
        "major_yaw_deg": float(major_yaw),
        # 平行夹爪张开方向最好沿药片短轴，即长轴方向旋转 90°
        "grasp_yaw_deg": float((major_yaw + 90.0) % 180.0),
    }


def evaluate_candidates(
    rows: list[dict[str, Any]],
    masks: np.ndarray,
    image_shape: tuple[int, int],
    *,
    min_sam_iou: float = 0.75,
    min_mask_area: int = 100,
    aspect_range: tuple[float, float] = (0.15, 6.0),
    border_px: int = 2,
) -> list[GraspCandidate]:
    h, w = image_shape
    candidates: list[GraspCandidate] = []
    for row in rows:
        if row.get("proximity") is None:
            continue
        mask = masks[int(row["id"]) - 1].astype(bool)
        geom = image_moments_geometry(mask)
        major = geom["major_axis_px"]
        minor = geom["minor_axis_px"]
        aspect = major / max(minor, 1e-6)
        center = geom["center_xy"]
        reasons = []
        if float(row["sam_iou"]) < min_sam_iou:
            reasons.append("low_sam_iou")
        if int(row["mask_area_px"]) < min_mask_area:
            reasons.append("small_mask")
        if not (aspect_range[0] <= aspect <= aspect_range[1]):
            reasons.append("bad_aspect_ratio")
        if not (border_px <= center[0] <= w - border_px and border_px <= center[1] <= h - border_px):
            reasons.append("near_border")
        candidates.append(
            GraspCandidate(
                id=int(row["id"]),
                proximity_rank=int(row["proximity_rank"]),
                proximity=float(row["proximity"]),
                sam_iou=float(row["sam_iou"]),
                mask_area_px=int(row["mask_area_px"]),
                center_xy=geom["center_xy"],
                major_axis_px=geom["major_axis_px"],
                minor_axis_px=geom["minor_axis_px"],
                major_yaw_deg=geom["major_yaw_deg"],
                grasp_yaw_deg=geom["grasp_yaw_deg"],
                # 留 20% 裕量：夹爪张开宽度应略大于短轴
                gripper_width_px=geom["minor_axis_px"] * 1.2,
                aspect_ratio=aspect,
                valid=len(reasons) == 0,
                reject_reasons=reasons,
            )
        )
    return candidates


def select_target(candidates: list[GraspCandidate]) -> GraspCandidate:
    valid = [c for c in candidates if c.valid]
    if not valid:
        raise ValueError("没有通过筛选的抓取候选")
    # 规则：离相机最近（proximity 最大）优先；同分时尽量取 SAM 置信度更高的
    return max(valid, key=lambda c: (c.proximity, c.sam_iou))


def backproject(u: float, v: float, z: float, fx: float, fy: float, cx: float, cy: float) -> np.ndarray:
    """像素 + 米制深度 -> 相机坐标系 3D 点。需真实标定，不可直接套相对深度。"""
    return np.array([(u - cx) * z / fx, (v - cy) * z / fy, z], dtype=float)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--result-dir", default=str(Path(__file__).resolve().parent.parent / "sam_depth_pipeline" / "outputs"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = Path(args.result_dir)
    artifacts = np.load(root / "artifacts.npz")
    payload = json.loads((root / "results.json").read_text(encoding="utf-8"))
    h, w = artifacts["image_rgb"].shape[:2]
    candidates = evaluate_candidates(
        payload["candidates"], artifacts["masks"], (h, w)
    )
    target = select_target(candidates)
    print(json.dumps({"target": asdict(target), "num_valid": sum(c.valid for c in candidates)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
