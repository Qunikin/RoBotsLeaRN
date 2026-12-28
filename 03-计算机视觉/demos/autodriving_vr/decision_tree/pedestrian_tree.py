#!/usr/bin/env python3
"""礼让行人决策树（AutoDrivingVR 场景：makeDecisionPerson）。

自包含文件：只依赖标准库 + numpy，可整段粘进平台代码框。

场景：行人从右侧穿越斑马线；本车接近时需在碰撞前停车，行人通过后恢复。

决策树（行人 = 车道附近最近的 person 框）：

    车道附近有行人?
    ├── 否 ────────────────────────────────→ 巡航 40
    └── 是
        行人已进入车道（框中心 x 在 140~382）?
        ├── 否（还在人行道上）─────────────→ 巡航 40
        └── 是
            框高 > 60px（已经比较近）?
            ├── 否 ───────────────────────→ 巡航 40（继续接近）
            └── 是 ───────────────────────→ 停车 0（让行）
"""

from __future__ import annotations

import numpy as np

PERSON_NEAR_HEIGHT = 60.0       # 行人框高 > 60px：已接近斑马线
ROAD_X_RANGE = (140.0, 382.0)   # 框中心在此范围内 = 已进入车道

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
        def has_person(ctx): return ctx["person"] is not None
        def in_road(ctx): return ctx["in_road"]
        def is_near(ctx): return ctx["height"] > PERSON_NEAR_HEIGHT

        self.tree = Node(
            "有行人?", has_person,
            left=Node(
                "行人已进入车道?", in_road,
                left=Node(
                    "框高>60px 已接近?", is_near,
                    left=SPEED_STOP,  # 近 -> 停车让行
                    right=SPEED_40,   # 远 -> 继续接近
                ),
                right=SPEED_40,      # 还在人行道 -> 正常行驶
            ),
            right=SPEED_40,          # 没有行人 -> 巡航
        )

    def makeDecisionPerson(self, bboxes, scores, labels, det_labels):
        bboxes = np.asarray(bboxes, dtype=float).reshape(-1, 4)
        scores = np.asarray(scores, dtype=float).reshape(-1)
        labels = np.asarray(labels).reshape(-1)

        # 最近的行人（底边 y2 最大）
        best, best_y2 = None, -1.0
        for i, name in enumerate(det_labels):
            if name != "person":
                continue
            if bboxes[i][3] > best_y2:
                best_y2, best = float(bboxes[i][3]), i

        if best is None:
            ctx = {"person": None, "in_road": False, "height": 0.0}
        else:
            cx = (bboxes[best][0] + bboxes[best][2]) / 2.0
            ctx = {
                "person": True,
                "in_road": ROAD_X_RANGE[0] <= cx <= ROAD_X_RANGE[1],
                "height": float(bboxes[best][3] - bboxes[best][1]),
            }
        speed_control = int(self.tree.decide(ctx))
        if best is None:
            return speed_control, [], [], []
        return (
            speed_control,
            [bboxes[best].tolist()],
            [float(scores[best])],
            [int(labels[best])],
        )
