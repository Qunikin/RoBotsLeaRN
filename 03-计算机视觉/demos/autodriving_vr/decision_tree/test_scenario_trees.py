"""超车/红绿灯/行人/限速/路障五个单场景决策树的单元测试。"""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from overtake_tree import Decision as Overtake  # noqa: E402
from pedestrian_tree import Decision as Pedestrian  # noqa: E402
from roadblock_tree import Decision as Roadblock  # noqa: E402
from speed_limit_tree import Decision as SpeedLimit  # noqa: E402
from traffic_light_tree import Decision as TrafficLight  # noqa: E402


def _frames(pairs):
    """[(bbox, label), ...] -> (bboxes, scores, labels, det_labels)"""
    bboxes = np.array([p[0] for p in pairs], dtype=float).reshape(-1, 4)
    scores = np.full(len(pairs), 0.9)
    labels = np.zeros(len(pairs), dtype=int)
    return bboxes, scores, labels, [p[1] for p in pairs]


# ---- 礼让行人 ---------------------------------------------------------
def test_pedestrian_far_side_walk():
    d = Pedestrian()
    out = d.makeDecisionPerson(*_frames([((460, 130, 478, 168), "person")]))
    assert out[0] == 40  # 还在人行道


def test_pedestrian_in_road_far():
    d = Pedestrian()
    out = d.makeDecisionPerson(*_frames([((300, 120, 318, 178), "person")]))
    assert out[0] == 40  # 进车道但框高 58 < 60


def test_pedestrian_near_stop():
    d = Pedestrian()
    out = d.makeDecisionPerson(*_frames([((296, 108, 318, 176), "person")]))
    assert out[0] == 0   # 框高 68 > 60
    assert out[1] != []  # 写回目标框


def test_pedestrian_none():
    d = Pedestrian()
    out = d.makeDecisionPerson(np.zeros((0, 4)), np.zeros(0), np.zeros(0), [])
    assert out[0] == 40


# ---- 红绿灯 -----------------------------------------------------------
def test_traffic_light_far_red():
    d = TrafficLight()
    out = d.makeDecisionTrafficLight(*_frames([((250, 30, 258, 38), "red_light")]))
    assert out[0] == 40  # 远处红灯继续走


def test_traffic_light_near_red_stop():
    d = TrafficLight()
    out = d.makeDecisionTrafficLight(*_frames([((246, 90, 262, 160), "red_light")]))
    assert out[0] == 0


def test_traffic_light_green():
    d = TrafficLight()
    out = d.makeDecisionTrafficLight(*_frames([((246, 90, 262, 160), "green_light")]))
    assert out[0] == 40


def test_traffic_light_yellow_near_pass():
    d = TrafficLight()
    out = d.makeDecisionTrafficLight(*_frames([((246, 92, 262, 158), "yellow_light")]))
    assert out[0] == 40  # 已越线 -> 通过


def test_traffic_light_yellow_far_stop():
    d = TrafficLight()
    out = d.makeDecisionTrafficLight(*_frames([((250, 40, 258, 48), "yellow_light")]))
    assert out[0] == 0


def test_traffic_light_background_ignored():
    d = TrafficLight()
    out = d.makeDecisionTrafficLight(*_frames([((100, 30, 110, 40), "red_light")]))
    assert out[0] == 40  # x<140 的背景灯忽略


# ---- 限速 -------------------------------------------------------------
def test_speed_limit_initial():
    d = SpeedLimit()
    out = d.makeDecisionSpeedLimit(np.zeros((0, 4)), np.zeros(0), np.zeros(0), [])
    assert out[0] == 40


def test_speed_limit_sees_60_then_keeps():
    d = SpeedLimit()
    out = d.makeDecisionSpeedLimit(*_frames([((420, 100, 436, 130), "speed_limit_60")]))
    assert out[0] == 60
    out = d.makeDecisionSpeedLimit(np.zeros((0, 4)), np.zeros(0), np.zeros(0), [])
    assert out[0] == 60  # 牌子消失仍保持


def test_speed_limit_sees_30_then_keeps():
    d = SpeedLimit()
    d.makeDecisionSpeedLimit(*_frames([((420, 100, 436, 130), "speed_limit_60")]))
    out = d.makeDecisionSpeedLimit(*_frames([((420, 100, 436, 130), "speed_limit_30")]))
    assert out[0] == 30
    out = d.makeDecisionSpeedLimit(np.zeros((0, 4)), np.zeros(0), np.zeros(0), [])
    assert out[0] == 30  # 不回到 40


# ---- 路障 -------------------------------------------------------------
def test_roadblock_none():
    d = Roadblock()
    out = d.makeDecisionRoadblock(np.zeros((0, 4)), np.zeros(0), np.zeros(0), [])
    assert out[0] == 40 and out[1] == 0.0


def test_roadblock_left_side():
    d = Roadblock()
    out = d.makeDecisionRoadblock(*_frames([((120, 150, 160, 190), "roadblock")]))
    assert out[0] == 30 and out[1] > 0  # 堵本车道 -> 右转


def test_roadblock_right_side():
    d = Roadblock()
    out = d.makeDecisionRoadblock(*_frames([((380, 150, 420, 190), "roadblock")]))
    assert out[0] == 30 and out[1] == 0.0  # 堵右车道 -> 直行


def test_roadblock_returns_five_values():
    d = Roadblock()
    out = d.makeDecisionRoadblock(*_frames([((120, 150, 160, 190), "roadblock")]))
    assert len(out) == 5
    assert out[2] != []  # bbox 写回


# ---- 超车 -------------------------------------------------------------
def test_overtake_far_lead():
    d = Overtake()
    out = d.makeDecisionOvertake(*_frames([((240, 150, 280, 185), "car")]))
    assert out[0] == 40 and out[1] == 0.0  # 还远 -> 跟住


def test_overtake_near_lead_left_clear():
    d = Overtake()
    out = d.makeDecisionOvertake(*_frames([((220, 100, 300, 210), "car")]))
    assert out[0] == 60 and out[1] < 0  # 左空 -> 变道提速
    assert d.phase == "overtaking"


def test_overtake_near_lead_left_blocked():
    d = Overtake()
    frames = [((100, 120, 150, 170), "car"), ((220, 100, 300, 210), "car")]
    out = d.makeDecisionOvertake(*_frames(frames))
    assert out[0] == 0 and out[1] == 0.0  # 不空 -> 停住等空档


def test_overtake_oncoming_returns_to_lane():
    d = Overtake()
    d.makeDecisionOvertake(*_frames([((220, 100, 300, 210), "car")]))  # 先变道
    frames = [((100, 120, 150, 170), "car"), ((200, 90, 320, 210), "car")]
    out = d.makeDecisionOvertake(*_frames(frames))
    assert out[0] == 30 and out[1] > 0  # 来车 -> 退回原车道


def test_overtake_finish_back_to_cruise():
    d = Overtake()
    d.makeDecisionOvertake(*_frames([((220, 100, 300, 210), "car")]))  # 变道
    out = d.makeDecisionOvertake(np.zeros((0, 4)), np.zeros(0), np.zeros(0), [])
    assert out[0] == 60 and out[1] == 0.0  # 超完回正
    out = d.makeDecisionOvertake(np.zeros((0, 4)), np.zeros(0), np.zeros(0), [])
    assert out[0] == 40 and d.phase == "cruise"  # 之后恢复巡航
