"""car_follow_tree 决策树的单元测试（pytest）。

覆盖：无前车、远处巡航、中距跟行、近距停车、近距让行恢复、
返回值格式与写回框的正确性。
"""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from car_follow_tree import Decision  # noqa: E402


def _det(bbox, name="car", score=0.9, label=7):
    return (
        np.array([bbox], dtype=float),
        np.array([score], dtype=float),
        np.array([label]),
        [name],
    )


def test_no_car_cruise():
    d = Decision()
    cmd, bbox, score, label = d.makeDecisionCar(
        np.zeros((0, 4)), np.zeros(0), np.zeros(0), [])
    assert cmd == 40
    assert bbox == [] and score == [] and label == []


def test_far_car_cruise():
    # 远处前车：框高 ~30px
    d = Decision()
    h = 30
    bbox = [246, 200, 276, 200 + h]
    cmd, *_ = d.makeDecisionCar(*_det(bbox))
    assert cmd == 40


def test_mid_car_follow():
    # 中距离：框高 70px -> 跟行 30
    d = Decision()
    h = 70
    bbox = [236, 150, 286, 150 + h]
    cmd, *_ = d.makeDecisionCar(*_det(bbox))
    assert cmd == 30


def test_near_car_stop():
    # 很近且还在本车道：框高 110px，中心 x=261 -> 停车
    d = Decision()
    h = 110
    bbox = [216, 100, 306, 100 + h]
    cmd, bbox_out, score_out, label_out = d.makeDecisionCar(*_det(bbox))
    assert cmd == 0
    assert bbox_out == [bbox]  # 写回的前车框
    assert score_out == [pytest.approx(0.9)]
    assert label_out == [7]


def test_near_car_leaving_cruise():
    # 很近但已在变道：中心 x = 261+140 > LANE 半宽 -> 通过
    d = Decision()
    h = 110
    cx = 261 + 140
    bbox = [cx - 45, 100, cx + 45, 100 + h]
    cmd, *_ = d.makeDecisionCar(*_det(bbox))
    assert cmd == 40


def test_offlane_car_ignored():
    # 唯一的 car 在别的车道（中心偏 200px）：不算前车 -> 巡航
    d = Decision()
    cx = 261 + 200
    bbox = [cx - 45, 100, cx + 45, 210]
    cmd, bbox_out, _, _ = d.makeDecisionCar(*_det(bbox))
    assert cmd == 40
    assert bbox_out == []


def test_pick_nearest_among_two_cars():
    # 两辆同车道前车：底边更靠下（更近）的应被选中
    d = Decision()
    far = [240, 120, 280, 160]     # 远
    near = [236, 180, 286, 260]     # 近
    bboxes = np.array([far, near], dtype=float)
    scores = np.array([0.8, 0.9])
    labels = np.array([7, 7])
    det_labels = ["car", "car"]
    cmd, bbox_out, score_out, _ = d.makeDecisionCar(bboxes, scores, labels, det_labels)
    assert cmd == 30                       # 近车框高 80px：中距离 -> 跟行
    assert bbox_out == [near]              # 选中的是近车
    assert score_out == [pytest.approx(0.9)]


def test_tree_is_explicit():
    # 教学要求：决策树由显式 Node 组成
    from car_follow_tree import Node
    d = Decision()
    assert isinstance(d.tree, Node)
    assert isinstance(d.tree.left, Node)
    # 手动构造上下文走一遍各分支
    assert d.tree.decide({"lead": None, "height": 0, "lateral": 0}) == 40
    assert d.tree.decide({"lead": 1, "height": 30, "lateral": 0}) == 40
    assert d.tree.decide({"lead": 1, "height": 70, "lateral": 0}) == 30
    assert d.tree.decide({"lead": 1, "height": 110, "lateral": 140}) == 40
    assert d.tree.decide({"lead": 1, "height": 110, "lateral": 10}) == 0
