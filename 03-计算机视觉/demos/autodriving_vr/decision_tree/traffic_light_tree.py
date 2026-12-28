#!/usr/bin/env python3
"""等红绿灯决策树（AutoDrivingVR 场景：makeDecisionTrafficLight）。

自包含文件：只依赖标准库 + numpy，可整段粘进平台代码框。

场景：路口红绿灯按 红→绿→黄 循环（黄灯只有 3 秒）；停止线在灯前。
- 红灯：只有灯框足够大（> 60px，接近停止线）才停车；远处红灯继续行驶
- 绿灯：正常通过
- 黄灯：已经越过停止线（灯框高 > 60px）就继续，否则停车等待

决策树（灯 = 横向 140~382 内置信度最高的红/绿/黄灯框）：

    视野内有红绿灯?
    ├── 否 ───────────────────────────────────→ 巡航 40
    └── 是
        灯色是红?
        ├── 是：灯框高 > 60px（接近停止线）?
        │   ├── 是 ───────────────────────────→ 停车 0
        │   └── 否（远处红灯）────────────────→ 巡航 40
        └── 否
            灯色是黄?
            ├── 是：灯框高 > 60px（已越线/贴近）?
            │   ├── 是 ───────────────────────→ 巡航 40（通过）
            │   └── 否（还没越线）────────────→ 停车 0
            └── 否（绿灯）────────────────────→ 巡航 40
"""

from __future__ import annotations

import numpy as np

LIGHT_NEAR_HEIGHT = 60.0         # 灯框高 > 60px：接近路口/停止线
LIGHT_X_RANGE = (140.0, 382.0)   # 路口灯的合法横向范围（路边树/背景灯忽略）
LIGHT_NAMES = ("red_light", "green_light", "yellow_light")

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
        def has_light(ctx): return ctx["light"] is not None
        def is_red(ctx): return ctx["light"] == "red_light"
        def is_yellow(ctx): return ctx["light"] == "yellow_light"
        def is_near(ctx): return ctx["height"] > LIGHT_NEAR_HEIGHT

        self.tree = Node(
            "有红绿灯?", has_light,
            left=Node(
                "红灯?", is_red,
                left=Node("灯框高>60px 接近?", is_near,
                          left=SPEED_STOP,   # 近处红灯 -> 停
                          right=SPEED_40),   # 远处红灯 -> 继续行驶
                right=Node(
                    "黄灯?", is_yellow,
                    left=Node("灯框高>60px 已越线?", is_near,
                              left=SPEED_40,      # 已贴近/越线 -> 通过
                              right=SPEED_STOP),  # 还没越线 -> 停车等待
                    right=SPEED_40,  # 绿灯 -> 通过
                ),
            ),
            right=SPEED_40,  # 没看到灯 -> 巡航
        )

    def makeDecisionTrafficLight(self, bboxes, scores, labels, det_labels):
        bboxes = np.asarray(bboxes, dtype=float).reshape(-1, 4)
        scores = np.asarray(scores, dtype=float).reshape(-1)
        labels = np.asarray(labels).reshape(-1)

        # 横向范围内置信度最高的灯框
        best, best_score = None, -1.0
        for i, name in enumerate(det_labels):
            if name not in LIGHT_NAMES:
                continue
            cx = (bboxes[i][0] + bboxes[i][2]) / 2.0
            if not (LIGHT_X_RANGE[0] <= cx <= LIGHT_X_RANGE[1]):
                continue
            if scores[i] > best_score:
                best_score, best = float(scores[i]), i

        if best is None:
            ctx = {"light": None, "height": 0.0}
        else:
            ctx = {"light": det_labels[best],
                   "height": float(bboxes[best][3] - bboxes[best][1])}
        speed_control = int(self.tree.decide(ctx))
        if best is None:
            return speed_control, [], [], []
        return (
            speed_control,
            [bboxes[best].tolist()],
            [float(scores[best])],
            [int(labels[best])],
        )
