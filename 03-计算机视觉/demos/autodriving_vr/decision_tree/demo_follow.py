#!/usr/bin/env python3
"""行车跟随演示：用仿真场景驱动 car_follow_tree 决策树。

不依赖 YOLO：演示按针孔模型从仿真前车位置生成"检测框"，喂给
Decision.makeDecisionCar，用返回的档位控制本车速度。

场景脚本（对齐平台"行车跟随"题）：
    0-8s    前车在前方 ~18m 正常行驶
    8-12s   前车走走停停（减到 0 再起步）
    13s     前车变道到左侧车道（横向偏移增大），让出本车道
    13s+    前车横向越出 LANE 半宽后不再算"前车"，本车恢复 40 通过

输出：
    - 终端时间线（限流打印）：前车距离 / 框高 / 决策 / 本车速度
    - assets/follow_demo.png 速度-距离-决策曲线
    - 结果摘要：是否碰撞、是否在前车让开后恢复行驶、完成用时
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from car_follow_tree import Decision  # noqa: E402

# ---- 仿真参数 ---------------------------------------------------------
DT = 0.15                 # 仿真步长（秒），对齐平台
T_END = 30.0
EGO_MAX_ACCEL, EGO_MAX_DECEL = 3.0, 6.0  # m/s^2，速度平滑（平台同款"平滑加减速"）
SPEED_KMH = {0: 0.0, 30: 30 / 3.6, 40: 40 / 3.6, 60: 60 / 3.6}  # 档位 -> m/s
COLLIDE_DIST = 4.5       # 车头距前车尾部小于此值视为碰撞
LANE_HALF_METERS = 1.9   # 横向偏移超过此值，前车已越出本车道（米）

# ---- 针孔"检测器"标定 ---------------------------------------------------
# 平台提示：前车框高 ~95px 对应很近（约 10m）。取车高 1.6m：
#   h_px = f * 1.6 / depth  =>  f = 95 * 10 / 1.6 ≈ 594px
FOCAL = 594.0
CAR_H_M, CAR_W_M = 1.6, 1.8
CAM_H_M = 1.2            # 相机离地高度，决定框底边的纵向位置
HORIZON_Y = 130.0        # 地平线在画面中的 y（522x326 场景大致取 130）


def lead_script(t: float) -> tuple[float, float, float]:
    """前车脚本：返回 (纵向位置 m, 速度 m/s, 横向偏移 m)。"""
    x = 35.0
    lat = 0.0
    if t < 8.0:
        v = 40 / 3.6
    elif t < 10.0:
        v = max(0.0, 40 / 3.6 - (t - 8.0) * 8.0)     # 踩停
    elif t < 12.0:
        v = 0.0                                       # 停住
    elif t < 13.0:
        v = (t - 12.0) * 3.0                          # 起步
    else:
        v = (t - 12.0) * 3.0
        lat = min(3.5, (t - 13.0) * 1.2)              # 变道到左侧车道
    return x, v, lat


def render_bbox(ego_x: float, lead_x: float, lat: float) -> list[float]:
    """把前车投到 522x326 画面，返回 [x1,y1,x2,y2]（检测框近似）。"""
    depth = max(2.0, lead_x - ego_x - 4.0)  # 车头到前车尾的距离
    h_px = FOCAL * CAR_H_M / depth
    w_px = FOCAL * CAR_W_M / depth
    cx = 261.0 + FOCAL * lat / depth
    y2 = HORIZON_Y + FOCAL * CAM_H_M / depth  # 框底边落在地面
    y1 = y2 - h_px
    x1, x2 = cx - w_px / 2.0, cx + w_px / 2.0
    return [x1, y1, x2, y2]


def run(verbose: bool = True):
    decision = Decision()
    ego_x, ego_v = 0.0, 40 / 3.6
    lead_x = 35.0
    gap_history, v_history, cmd_history, tree_h = [], [], [], []
    collided = False
    resumed = False
    t = 0.0
    rows = []
    while t <= T_END:
        lx, lv, lat = lead_script(t)
        # 简化：前车按脚本速度推进位置
        if t > 0.0:
            lead_x += lv * DT

        bbox = render_bbox(ego_x, lead_x, lat)
        visible = abs(lat) < 3.0  # 变道完成后框已移出画面（检测器会看到偏移的框）
        if visible:
            bboxes = np.array([bbox], dtype=float)
            scores = np.array([0.92])
            labels = np.array([7])
            det_labels = ["car"]
        else:
            bboxes = np.zeros((0, 4))
            scores, labels = np.zeros(0), np.zeros(0)
            det_labels = []

        cmd, _, _, _ = decision.makeDecisionCar(bboxes, scores, labels, det_labels)
        target_v = SPEED_KMH[cmd]

        # 平滑加减速
        dv = target_v - ego_v
        if dv >= 0:
            ego_v += max(0.0, min(dv, EGO_MAX_ACCEL * DT))
        else:
            ego_v += min(0.0, max(dv, -EGO_MAX_DECEL * DT))
        ego_x += ego_v * DT

        depth = lead_x - ego_x - 4.0
        if depth < COLLIDE_DIST:
            collided = True
        if t > 13.0 and cmd == 40 and ego_v > 30 / 3.6:
            resumed = True

        gap_history.append(depth)
        v_history.append(ego_v * 3.6)
        cmd_history.append(cmd)
        tree_h.append(bbox[3] - bbox[1] if visible else 0.0)
        rows.append((t, depth, cmd, ego_v * 3.6))

        if verbose and (int(t / DT) % 20 == 0 or t > 13.5):
            print(f"t={t:5.1f}s gap={depth:6.1f}m h={tree_h[-1]:5.0f}px "
                  f"cmd={cmd:2d} v={ego_v * 3.6:4.1f}km/h")
        t = round(t + DT, 2)

    print("\n== 结果 ==")
    print(f"碰撞: {'是' if collided else '否'}")
    print(f"前车让开后恢复行驶: {'是' if resumed else '否'}")
    print(f"完成用时: {T_END:.0f}s（仿真），位移 {ego_x:.0f} m")
    verdict = "PASS"
    if collided or not resumed:
        verdict = "FAIL"
    print(f"结论: {verdict}")

    plot(gap_history, v_history, cmd_history, tree_h)
    return collided, resumed


def plot(gap, v, cmd, h_px) -> None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("(matplotlib 不可用，跳过曲线图)")
        return
    t = np.arange(len(gap)) * DT
    fig, axes = plt.subplots(3, 1, figsize=(8, 7), sharex=True)
    axes[0].plot(t, gap, label="gap to lead car (m)")
    axes[0].axhline(4.5, color="r", ls="--", lw=0.8, label="collision line")
    axes[0].set_ylabel("gap (m)"); axes[0].legend()
    axes[1].plot(t, v, color="tab:blue", label="ego speed (km/h)")
    axes[1].step(t, cmd, where="post", color="tab:orange", lw=0.8, label="speed_control (0/30/40)")
    axes[1].set_ylabel("speed / command"); axes[1].legend()
    axes[2].plot(t, h_px, color="tab:green", label="lead bbox height (px)")
    axes[2].axhline(90, color="r", ls=":", lw=0.8, label="NEAR=90px")
    axes[2].set_ylabel("bbox height (px)"); axes[2].set_xlabel("t (s)"); axes[2].legend()
    for ax in axes:
        ax.grid(alpha=0.3)
    out = ROOT / "assets" / "follow_demo.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out, dpi=120)
    print(f"曲线图 -> {out}")


if __name__ == "__main__":
    sys.exit(0 if run()[1] else 1)
