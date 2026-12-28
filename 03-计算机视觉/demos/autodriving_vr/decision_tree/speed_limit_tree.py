#!/usr/bin/env python3
"""限速识别决策树（AutoDrivingVR 场景：makeDecisionSpeedLimit）。

自包含文件：只依赖标准库 + numpy，可整段粘进平台代码框。

场景：初始目标速度 40；右侧依次出现 60/30 限速牌；牌子开过去后检测
框就消失，必须记住最近一次限速（self.limit），不要回到 40。

决策树（带一维状态 limit 的记忆型决策树；叶子是"动作函数"）：

    视野内有限速牌?
    ├── 是：是 60 牌? ──→ 记 limit=60
    │   └── 否（30 牌）→ 记 limit=30
    └── 否 ───────────→ 保持最近一次 limit（不重置成 40）

    输出 = limit（0/30/40/60 档位之一）
"""

from __future__ import annotations

import numpy as np

SPEED_STOP, SPEED_30, SPEED_40, SPEED_60 = 0, 30, 40, 60


class Node:
    """叶子可以是动作值，也可以是 callable(ctx) -> 动作（带记忆的动作）。"""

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
        return node(ctx) if callable(node) else node


class Decision:
    def __init__(self):
        self.limit = SPEED_40  # 初始限速 40

        def sees_sign(ctx): return ctx["sign"] is not None
        def is_60(ctx): return ctx["sign"] == "speed_limit_60"

        self.tree = Node(
            "有限速牌?", sees_sign,
            left=Node(
                "是 60 牌?", is_60,
                left=self._set_limit_60,   # 看到 60 -> limit=60
                right=self._set_limit_30,  # 否则是 30 -> limit=30
            ),
            right=self._keep_limit,        # 没看到 -> 保持记忆
        )

    # ---- 叶子动作：决策树叶子也可以是"带记忆的动作" -------------------
    def _set_limit_60(self, ctx):
        self.limit = 60
        return self.limit

    def _set_limit_30(self, ctx):
        self.limit = 30
        return self.limit

    def _keep_limit(self, ctx):
        return self.limit

    def makeDecisionSpeedLimit(self, bboxes, scores, labels, det_labels):
        bboxes = np.asarray(bboxes, dtype=float).reshape(-1, 4)
        scores = np.asarray(scores, dtype=float).reshape(-1)
        labels = np.asarray(labels).reshape(-1)

        sign, sign_i = None, None
        for name in ("speed_limit_60", "speed_limit_30"):
            for i, lab in enumerate(det_labels):
                if lab == name:
                    sign, sign_i = name, i
                    break
            if sign:
                break
        speed_control = int(self.tree.decide({"sign": sign}))
        if sign_i is None:
            return speed_control, [], [], []
        return (
            speed_control,
            [bboxes[sign_i].tolist()],
            [float(scores[sign_i])],
            [int(labels[sign_i])],
        )
