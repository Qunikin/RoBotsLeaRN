#!/usr/bin/env python3
"""动作块（action chunk）调度与一个 2D 追踪玩具环境。

这是对 SmolVLA 输出语义的结构演示，不是 SmolVLA 权重推理。
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Callable

import numpy as np


@dataclass
class ActionChunkRunner:
    """复刻 select_action 的队列语义：队列空时调用策略，只执行前 n_action_steps 个动作。"""

    chunk_size: int = 50
    n_action_steps: int = 50
    queue: deque = field(default_factory=deque)
    policy_calls: int = 0

    def __post_init__(self) -> None:
        if self.n_action_steps < 1:
            raise ValueError("n_action_steps must be >= 1")
        if self.n_action_steps > self.chunk_size:
            raise ValueError("n_action_steps cannot exceed chunk_size")

    def act(self, plan_fn: Callable[[], np.ndarray]) -> np.ndarray:
        if not self.queue:
            chunk = np.asarray(plan_fn(), dtype=float)
            if chunk.shape[0] != self.chunk_size:
                raise ValueError(f"chunk must have {self.chunk_size} steps, got {chunk.shape}")
            # 真实 SmolVLA 会用 n_action_steps 截断队列，然后逐条 popleft
            self.queue.extend(chunk[: self.n_action_steps])
            self.policy_calls += 1
        return self.queue.popleft()


def circle_target(t: float, radius: float = 0.6, omega: float = 0.5) -> np.ndarray:
    return np.array([radius * np.cos(omega * t), radius * np.sin(omega * t)])


def run_tracker(
    n_action_steps: int,
    *,
    chunk_size: int = 50,
    steps: int = 600,
    dt: float = 0.05,
    alpha: float = 0.25,
    seed: int = 0,
) -> dict:
    """策略每次只看到当前目标并输出常值目标序列；目标在变，所以不重规划会滞后。"""
    runner = ActionChunkRunner(chunk_size=chunk_size, n_action_steps=n_action_steps)
    pos = circle_target(0.0)
    rng = np.random.default_rng(seed)
    errors: list[float] = []
    positions: list[np.ndarray] = []

    for step in range(steps):
        t = step * dt
        goal = circle_target(t)
        # 观测噪声只影响策略对当前目标的估计
        observed_goal = goal + 0.01 * rng.normal(size=2)
        action = runner.act(lambda observed_goal=observed_goal: np.tile(observed_goal, (chunk_size, 1)))
        pos = pos + alpha * (action - pos)
        errors.append(float(np.linalg.norm(pos - goal)))
        positions.append(pos.copy())

    errors_array = np.asarray(errors)
    return {
        "n_action_steps": n_action_steps,
        "rmse": float(np.sqrt(np.mean(errors_array**2))),
        "mean_error": float(errors_array.mean()),
        "policy_calls": runner.policy_calls,
        "mean_chunk_age": (n_action_steps - 1) / 2.0,
        "positions": np.asarray(positions),
        "errors": errors_array,
    }
