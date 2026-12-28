#!/usr/bin/env python3
"""行车跟随决策树（AutoDrivingVR 场景：makeDecisionCar）——本目录的示例场景。

自包含文件：只依赖标准库 + numpy，可整段粘进平台代码框。
其余场景（超车/红绿灯/行人/限速/路障）见同目录各自的单场景决策树。

输入（每步检测，np.ndarray，像素坐标，图像 522x326）：
    bboxes      (N,4)  [x1, y1, x2, y2]
    scores      (N,)   置信度
    labels      (N,)   类别 id
    det_labels  list[str] 类别名，如 "car"

输出：
    speed_control, bbox_car, score_car, label_car
    speed_control 只能取 0 / 30 / 40 / 60

决策树（前车 = 本车道内最近的 car 框）：

    前车是否存在?
    ├── 否 ──────────────────────────────→ 巡航 40
    └── 是
        框高 > 90px（很近）?
        ├── 否：框高 > 50px（中距离）?
        │   ├── 是 ─────────────────────→ 跟行 30
        │   └── 否（还远）──────────────→ 巡航 40
        └── 是
            框中心偏离画面中心 > 120px（正在变道让开）?
            ├── 是 ─────────────────────→ 巡航 40（通过）
            └── 否（还在本车道）────────→ 停车 0（防追尾）
"""

from __future__ import annotations

import numpy as np

# ---- 场景常量（来自平台提示/实测标定） -------------------------------
IMG_W, IMG_H = 522, 326      # 仿真相机分辨率
CENTER_X = IMG_W / 2.0       # 画面中心 ≈ 261，本车所在车道
CAR_NEAR_HEIGHT = 90.0       # 前车框高 > 90px：约 10m 内，必须处理
CAR_MID_HEIGHT = 50.0        # 50~90px：中距离，减速跟行
LANE_HALF_WIDTH = 120.0      # 框中心偏离 > 120px：前车已越出本车道

SPEED_STOP, SPEED_30, SPEED_40, SPEED_60 = 0, 30, 40, 60


class Node:
    """决策树节点：feature(ctx) 为 True 走左支，否则右支；叶子是动作值。"""

    __slots__ = ("name", "feature", "left", "right")

    def __init__(self, name, feature, left, right):
        self.name = name
        self.feature = feature
        self.left = left
        self.right = right

    def decide(self, ctx):
        node = self
        while isinstance(node, Node):
            node = node.left if node.feature(ctx) else node.right
        return node


def pick_lead(bboxes, det_labels):
    """本车道内最近的前车：底边 y2 最大（透视中越近越靠下、框越大）。

    返回 (下标, 框高, 中心偏移) 或 (None, 0.0, 0.0)。
    """
    best, best_y2 = None, -1.0
    for i, name in enumerate(det_labels):
        if name != "car":
            continue
        x1, y1, x2, y2 = bboxes[i]
        lateral = abs((x1 + x2) / 2.0 - CENTER_X)
        if lateral > LANE_HALF_WIDTH:
            continue  # 已经在别的车道，不算前车
        if y2 > best_y2:
            best_y2 = float(y2)
            best = i
    if best is None:
        return None, 0.0, 0.0
    x1, y1, x2, y2 = bboxes[best]
    return best, float(y2 - y1), abs((x1 + x2) / 2.0 - CENTER_X)


class Decision:
    """平台"行车跟随"场景的决策树实现。"""

    def __init__(self):
        def has_lead(ctx): return ctx["lead"] is not None
        def is_near(ctx): return ctx["height"] > CAR_NEAR_HEIGHT
        def is_mid(ctx): return ctx["height"] > CAR_MID_HEIGHT
        def is_leaving(ctx): return ctx["lateral"] > LANE_HALF_WIDTH

        self.tree = Node(
            "前车存在?", has_lead,
            left=Node(  # 有前车
                "框高>90px 很近?", is_near,
                left=Node(  # 很近
                    "偏离车道中心>120px?", is_leaving,
                    left=SPEED_40,     # 正在变道让开 -> 通过
                    right=SPEED_STOP,  # 还在本车道 -> 停车
                ),
                right=Node(  # 不算近
                    "框高>50px 中距离?", is_mid,
                    left=SPEED_30,     # 中距离 -> 跟行
                    right=SPEED_40,    # 还远 -> 巡航
                ),
            ),
            right=SPEED_40,  # 无前车 -> 巡航
        )

    def makeDecisionCar(self, bboxes, scores, labels, det_labels):
        """每个仿真步调用一次；bboxes 是 np.ndarray (N,4) 像素框。"""
        bboxes = np.asarray(bboxes, dtype=float).reshape(-1, 4)
        scores = np.asarray(scores, dtype=float).reshape(-1)
        labels = np.asarray(labels).reshape(-1)

        i, height, lateral = pick_lead(bboxes, det_labels)
        ctx = {"lead": None if i is None else True, "height": height, "lateral": lateral}
        speed_control = int(self.tree.decide(ctx))

        if i is None:
            return speed_control, [], [], []
        return (
            speed_control,
            [bboxes[i].tolist()],
            [float(scores[i])],
            [int(labels[i])],
        )
