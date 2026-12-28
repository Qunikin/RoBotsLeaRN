#!/usr/bin/env python3
"""超车决策树（示例场景：makeDecisionOvertake）。

自包含文件：只依赖标准库 + numpy，可整段粘进平台/自己的仿真。

场景：本车道前方有慢车；判断左侧车道是否空闲，空则变道提速超过，
有来车则退回原车道。

输出（5 个值）：speed_control, steer, bbox_car, score_car, label_car
steer ∈ [-1, 1]：-1 左转，0 直行，+1 右转；速度只能 0 / 30 / 40 / 60。

决策树（带一维状态 phase：cruise -> overtaking -> cruise）：

    本车道有前车?
    ├── 否
    │   ├── 正在超车 ────────────────────→ 60，回正（完成）
    │   └── 未在超车 ───────────────────→ 40，直行
    └── 是
        正在超车中?
        ├── 是：左前方有来车?
        │   ├── 是 ─────────────────────→ 30，右转 +0.5（退回原车道）
        │   └── 否 ─────────────────────→ 60，保持 -0.3（继续并线）
        └── 否
            前车很近（框高 > 90px）?
            ├── 否（还远）────────────────→ 40，直行（跟住）
            └── 是：左侧车道空闲?
                ├── 是 ───────────────────→ 记 phase=超车，60，左转 -1
                └── 否 ───────────────────→ 0，直行（停住等空档）
"""

from __future__ import annotations

import numpy as np

IMG_W, IMG_H = 522, 326
CENTER_X = IMG_W / 2.0       # 画面中心 ≈ 261
CAR_NEAR_HEIGHT = 90.0        # 前车框高 > 90px：很近
LANE_HALF_WIDTH = 120.0       # 框中心偏离 > 120px：已越出本车道
LEFT_LANE_MAX_X = CENTER_X - LANE_HALF_WIDTH  # 141：中心在此左侧 = 左车道目标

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
        self.phase = "cruise"  # cruise / overtaking

        def has_lead(ctx): return ctx["lead"] is not None
        def overtaking(ctx): return self.phase == "overtaking"
        def lead_near(ctx): return ctx["height"] > CAR_NEAR_HEIGHT
        def left_clear(ctx): return not ctx["left_car"]
        def oncoming(ctx): return ctx["left_car"]

        self.tree = Node(
            "本车道有前车?", has_lead,
            left=Node(
                "正在超车?", overtaking,
                left=Node(
                    "左前方有来车?", oncoming,
                    left=(SPEED_30, 0.5),     # 有来车 -> 退回原车道
                    right=(SPEED_60, -0.3),  # 无来车 -> 继续并线通过
                ),
                right=Node(
                    "前车很近?", lead_near,
                    left=Node(
                        "左侧车道空闲?", left_clear,
                        left=(SPEED_60, -1.0),    # 空 -> 起步变道提速
                        right=(SPEED_STOP, 0.0),  # 不空 -> 停住等空档
                    ),
                    right=(SPEED_40, 0.0),        # 还远 -> 跟住巡航
                ),
            ),
            right=Node(
                "正在超车?", overtaking,
                left=(SPEED_60, 0.0),   # 超车完成，回正
                right=(SPEED_40, 0.0),  # 正常巡航
            ),
        )

    def makeDecisionOvertake(self, bboxes, scores, labels, det_labels):
        bboxes = np.asarray(bboxes, dtype=float).reshape(-1, 4)
        scores = np.asarray(scores, dtype=float).reshape(-1)
        labels = np.asarray(labels).reshape(-1)

        # 本车道最近前车
        lead, best_y2 = None, -1.0
        for i, name in enumerate(det_labels):
            if name != "car":
                continue
            x1, y1, x2, y2 = bboxes[i]
            if abs((x1 + x2) / 2.0 - CENTER_X) > LANE_HALF_WIDTH:
                continue
            if y2 > best_y2:
                best_y2, lead = float(y2), i
        # 左车道是否有车（含对向来车）
        left_car = any(
            (bboxes[i][0] + bboxes[i][2]) / 2.0 < LEFT_LANE_MAX_X and i != lead
            for i, name in enumerate(det_labels) if name == "car"
        )

        ctx = {
            "lead": True if lead is not None else None,
            "height": float(bboxes[lead][3] - bboxes[lead][1]) if lead is not None else 0.0,
            "left_car": left_car,
        }
        speed_control, steer = self.tree.decide(ctx)
        speed_control, steer = int(speed_control), float(steer)

        # 阶段迁移：超车中本车道无前车 -> 完成；近距且左空且决策提速 -> 开始
        if self.phase == "overtaking" and lead is None:
            self.phase = "cruise"
        elif (lead is not None and ctx["height"] > CAR_NEAR_HEIGHT
              and not left_car and speed_control == SPEED_60):
            self.phase = "overtaking"

        if lead is None:
            return speed_control, steer, [], [], []
        return (
            speed_control,
            steer,
            [bboxes[lead].tolist()],
            [float(scores[lead])],
            [int(labels[lead])],
        )
