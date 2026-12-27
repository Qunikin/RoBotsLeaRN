# MuJoCo 2-DoF 机械臂运动演示

<a id="toc"></a>
## 目录
- [运行](#run)
- [模型](#model)
- [控制逻辑](#control)
- [输出](#output)
- [常见问题](#faq)

<a id="run"></a>
## 运行
```bash
cd 04-ROS与MuJoCo/demos/mujoco_arm
MUJOCO_GL=egl python arm_demo.py          # 无显示器/服务器
python arm_demo.py --viewer               # 本地有显示器时用交互 viewer
```

无 GPU 的机器上渲染需要 EGL/OSMesa；脚本默认在无 `--viewer` 时用 `MUJOCO_GL=egl`。

<a id="model"></a>
## 模型
`[arm_2dof.xml](arm_2dof.xml)`：固定底座 + 两个转动关节（axis=y）+ 两根胶囊连杆 + 两个位置执行器。

| XML 元素 | 作用 |
| --- | --- |
| `<compiler angle="radian"/>` | 角度范围/控制用弧度 |
| `<option timestep="0.002"/>` | 物理步长 2 ms |
| `<joint type="hinge">` | 转动关节，范围为弧度 |
| `<actuator><position ...>` | 目标关节角；`kp` 越大越硬 |
| `<keyframe><key qpos=...>` | 初始姿态 |

<a id="control"></a>
## 控制逻辑
1. 物理每步 2 ms；每 10 步（200 Hz）更新一次 `data.ctrl`。
2. 目标角为正弦：q1、q2 都跟随 0.5 Hz 摆动。
3. 位置执行器根据 `kp × (ctrl - qpos)` 产生力矩；关节有阻尼，因此实际角有轻微滞后。

<a id="output"></a>
## 输出
| 文件 | 说明 |
| --- | --- |
| [outputs/arm_motion.gif](outputs/arm_motion.gif) | 4 秒关节运动回放 |
| [outputs/joint_tracking.png](outputs/joint_tracking.png) | 目标/实际关节角与末端轨迹 |

![末端轨迹](outputs/joint_tracking.png)

本次运行跟踪 RMSE ≈ 0.04 / 0.03 rad（q1/q2），说明位置执行器能跟随。

<a id="faq"></a>
## 常见问题
| 现象 | 处理 |
| --- | --- |
| EGL 渲染失败 | 安装 mesa/EGL；或先用 `python arm_demo.py --viewer` 在本地桌面调试 |
| `viewer` 打不开 | Linux 桌面需有 DISPLAY；服务器用 GIF/离线渲染 |
| 跟踪误差大 | 增大 `kp` 或 `forcerange`；减小重力负载/目标频率 |
| 为什么角度控制值看起来不对 | XML 默认用**度**；本文件显式写了 `angle="radian"` |
