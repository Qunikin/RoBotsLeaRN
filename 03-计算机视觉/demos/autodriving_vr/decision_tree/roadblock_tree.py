#!/usr/bin/env python3
"""路障绕行决策树（AutoDrivingVR 场景：makeDecisionRoadblock）。

自包含文件：只依赖标准库 + numpy，可整段粘进平台代码框。

场景：本车在左侧车道；前方左右车道随机出现路障，每次只堵一条车道。
- 路障在画面左半边（本车道）→ steer > 0，向右并到空车道
- 路障在画面右半边 → steer = 0，保持左车道直行
- 以 30 km/h 通过

输出（5 个值）：speed_control, steer, bbox_car, score_car, label_car
steer ∈ [-1, 1]：-1 左转，0 直行，+1 右转。

决策树：

    视野内有路障?
    ├── 否 ─────────────────────────────────→ 速度 40，直行
    └── 是
        路障在画面左半边（中心 x < 261）?
        ├── 是（堵本车道）──────────────────→ 速度 30，右转 +1
        └── 否（在右车道）──────────────────→ 速度 30，直行 0
"""

from __future__ import annotations

import numpy as np

IMG_W, IMG_H = 522, 326
CENTER_X = IMG_W / 2.0   # 画面中心 ≈ 261：左半边=本车道，右半边=右车道

SPEED_STOP, SPEED_30, SPEED_40, SPEED_60 = 0, 30, 40, 60


class Node:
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


class Decision:
    def __init__(self):
        def has_block(ctx): return ctx["block"] is not None
        def on_left(ctx): return ctx["cx"] < CENTER_X

        self.tree = Node(
            "有路障?", has_block,
            left=Node(
                "路障在左半边?", on_left,
                left=(SPEED_30, 1.0),    # 堵本车道 -> 减速向右并线
                right=(SPEED_30, 0.0),  # 堵右车道 -> 保持直行
            ),
            right=(SPEED_40, 0.0),       # 没有路障 -> 巡航直行
        )

    def makeDecisionRoadblock(self, bboxes, scores, labels, det_labels):
        bboxes = np.asarray(bboxes, dtype=float).reshape(-1, 4)
        scores = np.asarray(scores, dtype=float).reshape(-1)
        labels = np.asarray(labels).reshape(-1)

        # 最近的 roadblock（底边 y2 最大）
        ids = [i for i, name in enumerate(det_labels) if name == "roadblock"]
        if not ids:
            ctx = {"block": None, "cx": 0.0}
        else:
            i = max(ids, key=lambda k: bboxes[k][3])
            ctx = {"block": True, "cx": (bboxes[i][0] + bboxes[i][2]) / 2.0}

        speed_control, steer = self.tree.decide(ctx)
        speed_control, steer = int(speed_control), float(steer)
        if not ids:
            return speed_control, steer, [], [], []
        i = max(ids, key=lambda k: bboxes[k][3])
        return (
            speed_control,
            steer,
            [bboxes[i].tolist()],
            [float(scores[i])],
            [int(labels[i])],
        )
