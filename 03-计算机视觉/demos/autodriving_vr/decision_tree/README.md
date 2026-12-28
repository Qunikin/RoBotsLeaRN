# 自动驾驶决策树：一个场景一棵树

<a id="toc"></a>
## 目录
- [任务与约定](#task)
- [场景与文件对照](#files)
- [示例场景：行车跟随](#example)
- [其余场景代码](#others)
- [怎么接到真实检测](#real)
- [怎么粘进平台](#platform)

<a id="task"></a>
## 任务与约定
- **每个决策树只处理一个场景**：行车跟随、超车、等红绿灯、礼让行人、限速、路障绕行各写一棵独立的树，不要写一棵"什么都会"的大树。
- 树是显式结构：非叶节点 = 一个特征判断（框高？中心偏移？灯色？），叶节点 = 动作（速度档位，必要时加转向）。
- **每个场景文件自包含**（只依赖标准库 + numpy）：单文件即可粘进平台代码框，无需本地模块。
- 速度只能是离散档位 **0 / 30 / 40 / 60**；需要转向的场景再返回 `steer ∈ [-1, 1]`（-1 左转，0 直行，+1 右转）。
- 允许标准库和 numpy（平台约束）；每步决策限时 2 秒。

<a id="files"></a>
## 场景与文件对照
| 场景 | 决策树 | 平台方法 | 返回 |
| --- | --- | --- | --- |
| 行车跟随（**示例**） | [car_follow_tree.py](car_follow_tree.py) | `makeDecisionCar` | speed + 目标框 |
| 超车 | [overtake_tree.py](overtake_tree.py) | `makeDecisionOvertake` | speed, steer + 目标框 |
| 等红绿灯 | [traffic_light_tree.py](traffic_light_tree.py) | `makeDecisionTrafficLight` | speed + 灯框 |
| 礼让行人 | [pedestrian_tree.py](pedestrian_tree.py) | `makeDecisionPerson` | speed + 人框 |
| 限速识别 | [speed_limit_tree.py](speed_limit_tree.py) | `makeDecisionSpeedLimit` | speed + 牌框 |
| 路障绕行 | [roadblock_tree.py](roadblock_tree.py) | `makeDecisionRoadblock` | speed, steer + 障碍框 |

> 六个场景正好对应 AutoDrivingVR 平台的六道场景题；超车树是按同一套
> 约定扩展的示例场景。混合场景不单独写树——按优先级组合上面六棵即可。

<a id="example"></a>
## 示例场景：行车跟随
完整文档化的示例，带物理仿真演示（前车走走停停、13 秒变道让开）：

```bash
cd 03-计算机视觉/demos/autodriving_vr/decision_tree
python demo_follow.py        # 仿真驱动示例树，输出时间线 + 曲线图
python -m pytest -q          # 全部场景树的单元测试
```

树的逻辑（框高 = 距离的单目线索；框中心偏移 = 是否还挡在本车道）：

```text
前车存在?
├─ 否 → 巡航 40
└─ 是
   ├─ 框高 > 90px（很近）
   │  ├─ 中心偏移 > 120px（正在变道让开）→ 40 通过
   │  └─ 仍在本车道 → 0 停车
   └─ 框高 ≤ 90px
      ├─ > 50px（中距离）→ 30 跟行
      └─ 否（还远）→ 40 巡航
```

<a id="others"></a>
## 其余场景代码
每个场景一份对应代码：决策树 + 按时间推进的检测帧脚本。

```bash
python demo_scenarios.py                  # 依次跑超车/红绿灯/行人/限速/路障
python demo_scenarios.py traffic_light    # 只跑某一个
```

| 场景 | 关键特征 | 关键阈值 |
| --- | --- | --- |
| 超车 | 前车距离、左道是否有车、超车阶段 | 前车框高 > 90px 且左道空才变道 |
| 等红绿灯 | 灯色、灯框高（近似停止线距离） | 灯框高 > 60px 才停车；x 在 140~382 内才算路口的灯 |
| 礼让行人 | 行人框高、框中心是否进入车道 | 框高 > 60px 且中心 x 在路面范围 → 停 |
| 限速识别 | 看到的牌子类别 + 记忆最近一次限速 | 牌子消失后保持 `self.limit`，不重置回 40 |
| 路障绕行 | 障碍框中心在画面左半 / 右半 | 左半（本车道）→ 右转；右半 → 直行保持 |

<a id="real"></a>
## 怎么接到真实检测
上面的树都吃"单步检测结果"。接上 YOLO 权重后即可在真实图片上跑：

```bash
# 1) 训练好检测器（见上一级 README）
# 2) predict.py --json 输出平台格式的检测结果
python ../predict.py --weights ../weights/autodriving_yolo_best.pt --json --limit 1
# detections.json 里的 bboxes/scores/labels/det_labels 可直接喂给各 Decision 方法
```

<a id="platform"></a>
## 怎么粘进平台
AutoDrivingVR 平台"场景题"页面要求提交一个 `Decision` 类：

1. 打开项目根目录 `AutoDrivingVR.zip` 里的便携版（Windows，双击 exe）；
2. 进入"场景"页，选对应场景题；
3. 把单个场景文件**整段**粘进代码框——文件自包含（只依赖 numpy），
   无需任何改动；
4. 运行评分：程序运行 4 分 + 目标识别 4 分（写回框 IoU）+ 场景效果 6 分 + 稳定性 6 分。

> 平台六道场景题与本目录六棵树一一对应；超车树是按同一套约定扩展的
> 示例场景。混合场景不单独写树——按优先级组合六棵即可。
