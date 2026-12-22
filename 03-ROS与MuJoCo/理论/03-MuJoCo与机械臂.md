# MuJoCo 与机械臂

<a id="toc"></a>
## 目录
- [MuJoCo 是什么](#what)
- [MJCF 模型](#mjcf)
- [仿真循环](#loop)
- [2 自由度运动学](#kinematics)
- [执行器与渲染](#actuator)
- [和 ROS 2 连接](#ros)
- [演示](#demo)

![2-DoF 平面机械臂运动学](../assets/arm-kinematics.svg)

<a id="what"></a>
## MuJoCo 是什么
面向机器人/强化学习的物理引擎：用 MJCF 描述刚体、关节、碰撞、执行器、相机与传感器，支持快速接触仿真和无头渲染。

<a id="mjcf"></a>
## MJCF 模型
| 元素 | 作用 |
| --- | --- |
| `<compiler angle="radian"/>` | 关节范围/控制用弧度 |
| `<option timestep` | 物理步长 |
| `<worldbody>` | 世界、地面、灯光、机器人 body |
| `<joint type="hinge">` | 转动关节与范围 |
| `<geom>` | 碰撞/视觉几何 |
| `<actuator><position>` | 位置伺服，`ctrl` 为目标 |
| `<keyframe>` | 初始姿态/控制 |

<a id="loop"></a>
## 仿真循环
```python
import mujoco

model = mujoco.MjModel.from_xml_path("arm_2dof.xml")
data = mujoco.MjData(model)
mujoco.mj_resetDataKeyframe(model, data, 0)

for _ in range(1000):
    data.ctrl[:] = target_qpos       # 目标关节角
    mujoco.mj_step(model, data)      # 推进物理
    q = data.qpos.copy()             # 当前关节角
    mujoco.mj_forward(model, data)   # 更新派生量（site/xpos）
```

- 控制频率通常低于物理频率（本仓库 200 Hz 控制 / 500 Hz 物理）。
- 位置伺服：`force ≈ kp × (ctrl - qpos) - damping×qvel`，受 `forcerange` 限制。

<a id="kinematics"></a>
## 2 自由度运动学
平面两连杆，q 从竖直向上量起：

```text
x = L1 sin(q1) + L2 sin(q1 + q2)
z = L1 cos(q1) + L2 cos(q1 + q2)
```

- 正运动学：关节角 → 末端位置；逆运动学：末端位置 → 关节角（可能有多个解）。
- 做抓取时通常要 IK + 轨迹插值 + 速度/加速度限制。

<a id="actuator"></a>
## 执行器与渲染
- `--viewer`：需要显示环境，可交互看模型；适合本地调试。
- 无头渲染：`MUJOCO_GL=egl`（或无 OSMesa），用 `mujoco.Renderer` 抓帧，再用 imageio 存 GIF/MP4。
- 角度单位很容易踩坑：MJCF 默认角单位是**度**；本仓库显式 `angle="radian"`。

<a id="ros"></a>
## 和 ROS 2 连接
典型桥接：

```text
ROS 2 节点（控制） --/joint_targets--> MuJoCo 步进 --/joint_states--> ROS 2 节点（策略/记录）
```

需要：固定控制频率、时间戳、动作限幅、状态发布；仿真步进不要阻塞订阅回调。可参考 [04-LeRobot与VLA/理论/04-ROS2与LeRobot联调](../../04-LeRobot与VLA/理论/04-ROS2与LeRobot联调.md) 的接口设计。

<a id="demo"></a>
## 演示
[MuJoCo demo](../demos/mujoco_arm/README.md)：

![机械臂运动](../demos/mujoco_arm/outputs/arm_motion.gif)

- 关节目标：`q1 = 0.4 + 0.55 sin(2π·0.5t)`，`q2 = -0.65 + 0.45 sin(2π·0.5t)`
- 输出：GIF + 关节跟踪图；本次 RMSE ≈ 0.04/0.03 rad
- 参考：[MuJoCo 文档](https://mujoco.readthedocs.io/)、[MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie)
