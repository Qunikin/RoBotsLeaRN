#!/usr/bin/env python3
"""其余五个场景的对应场景代码：用脚本化检测帧驱动各自的单场景决策树。

行车跟随（示例场景）的完整物理仿真见 demo_follow.py；
这里给超车/红绿灯/行人/限速/路障各配一段"按时间推进的检测帧脚本"，
逐帧调用决策树并打印决策，验证每个分支都会被触发。

运行：python demo_scenarios.py [场景名]
不传参数则依次跑全部场景。
"""

from __future__ import annotations

import sys

import numpy as np

from car_follow_tree import Decision as _  # noqa: F401  确保示例树可导入
from overtake_tree import Decision as OvertakeDecision
from pedestrian_tree import Decision as PedestrianDecision
from roadblock_tree import Decision as RoadblockDecision
from speed_limit_tree import Decision as SpeedLimitDecision
from traffic_light_tree import Decision as TrafficLightDecision


def frames_to_arrays(frames):
    """把 [(bbox, label), ...] 帧列表转成平台输入四元组。"""
    bboxes = np.array([f[0] for f in frames], dtype=float).reshape(-1, 4)
    scores = np.full(len(frames), 0.9)
    labels = np.array([6 if f[1] == "person" else
                       (7 if f[1] == "car" else
                        (0 if f[1] == "roadblock" else 8)) for f in frames])
    det_labels = [f[1] for f in frames]
    return bboxes, scores, labels, det_labels


# ---- 超车 -------------------------------------------------------------
def demo_overtake():
    print("== 超车 makeDecisionOvertake ==")
    d = OvertakeDecision()
    script = [
        # (帧内容, 预期说明)
        ([((240, 150, 280, 185), "car")], "远处慢车 -> 跟住巡航"),
        ([((220, 100, 300, 210), "car")], "前车很近、左道空 -> 变道提速"),
        ([((100, 120, 150, 170), "car"), ((200, 90, 320, 210), "car")],
         "超车中来车出现 -> 退回原车道"),
        ([((60, 140, 110, 195), "car"), ((180, 90, 340, 220), "car")],
         "来车逼近 -> 已回车道减速跟"),
        ([], "本车道无前车 -> 巡航回正"),
    ]
    for frames, note in script:
        out = d.makeDecisionOvertake(*frames_to_arrays(frames))
        print(f"  lead={len(frames)} -> speed={out[0]:2d} steer={out[1]:+.1f}  # {note}")


# ---- 礼让行人 ---------------------------------------------------------
def demo_pedestrian():
    print("== 礼让行人 makeDecisionPerson ==")
    d = PedestrianDecision()
    script = [
        ([((460, 130, 478, 168), "person")], "行人还在人行道右侧 -> 正常行驶"),
        ([((300, 120, 318, 178), "person")], "行人进入车道且框高 58 -> 继续接近"),
        ([((296, 108, 318, 176), "person")], "框高 68 已近 -> 停车让行"),
        ([], "行人已通过 -> 恢复行驶"),
    ]
    for frames, note in script:
        out = d.makeDecisionPerson(*frames_to_arrays(frames))
        print(f"  speed={out[0]:2d}  # {note}")


# ---- 等红绿灯 ---------------------------------------------------------
def demo_traffic_light():
    print("== 等红绿灯 makeDecisionTrafficLight ==")
    d = TrafficLightDecision()
    script = [
        ([((250, 30, 258, 38), "red_light")], "远处红灯（框高 8）-> 继续行驶"),
        ([((248, 60, 260, 90), "red_light")], "红灯框高 30 -> 继续接近"),
        ([((246, 90, 262, 160), "red_light")], "红灯框高 70 接近停止线 -> 停车"),
        ([((246, 90, 262, 160), "green_light")], "变绿灯 -> 通过"),
        ([((246, 92, 262, 158), "yellow_light")], "黄灯且框高 66（已越线）-> 通过"),
        ([((250, 40, 258, 48), "yellow_light")], "远处黄灯 -> 停车等待"),
        ([((100, 30, 110, 40), "red_light")], "路边背景里的灯（x<140）-> 忽略，行驶"),
    ]
    for frames, note in script:
        out = d.makeDecisionTrafficLight(*frames_to_arrays(frames))
        print(f"  speed={out[0]:2d}  # {note}")


# ---- 限速 -------------------------------------------------------------
def demo_speed_limit():
    print("== 限速 makeDecisionSpeedLimit ==")
    d = SpeedLimitDecision()
    script = [
        ([], "初始 -> 40"),
        ([((420, 100, 436, 130), "speed_limit_60")], "看到 60 牌 -> 60"),
        ([], "牌子开过去了 -> 保持 60"),
        ([((420, 100, 436, 130), "speed_limit_30")], "看到 30 牌 -> 30"),
        ([], "牌子开过去了 -> 保持 30（不要回到 40）"),
    ]
    for frames, note in script:
        out = d.makeDecisionSpeedLimit(*frames_to_arrays(frames))
        print(f"  speed={out[0]:2d}  # {note}")


# ---- 路障绕行 ---------------------------------------------------------
def demo_roadblock():
    print("== 路障绕行 makeDecisionRoadblock ==")
    d = RoadblockDecision()
    script = [
        ([], "无路障 -> 巡航直行"),
        ([((120, 150, 160, 190), "roadblock")], "路障在左半边（本车道）-> 减速右转"),
        ([((380, 150, 420, 190), "roadblock")], "路障在右半边 -> 保持直行"),
    ]
    for frames, note in script:
        out = d.makeDecisionRoadblock(*frames_to_arrays(frames))
        print(f"  speed={out[0]:2d} steer={out[1]:+.1f}  # {note}")


DEMOS = {
    "overtake": demo_overtake,
    "pedestrian": demo_pedestrian,
    "traffic_light": demo_traffic_light,
    "speed_limit": demo_speed_limit,
    "roadblock": demo_roadblock,
}


def main() -> None:
    names = sys.argv[1:] or list(DEMOS)
    for name in names:
        if name not in DEMOS:
            print(f"未知场景: {name}（可选: {', '.join(DEMOS)}）")
            continue
        DEMOS[name]()
        print()


if __name__ == "__main__":
    main()
