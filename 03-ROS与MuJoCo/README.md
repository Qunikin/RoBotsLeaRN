# 03 ROS 与 MuJoCo

<a id="toc"></a>
## 目录
- [文档](#docs)
- [演示](#demos)
- [快速开始](#quickstart)
- [说明](#note)

<a id="docs"></a>
## 文档
| 文档 | 内容 |
| --- | --- |
| [01-ROS2基础](理论/01-ROS2基础.md) | 节点/话题/服务/动作、工作空间、CLI |
| [02-ROS2通信](理论/02-ROS2通信.md) | 发布订阅、QoS、launch、调试 |
| [03-MuJoCo与机械臂](理论/03-MuJoCo与机械臂.md) | MJCF、仿真循环、2-DoF 运动学 |

<a id="demos"></a>
## 演示
| 演示 | 前置 | 说明 |
| --- | --- | --- |
| [ros2_talk](demos/ros2_talk/README.md) | 已安装 ROS 2 | 两个终端收发 `/chatter` |
| [mujoco_arm](demos/mujoco_arm/README.md) | 只需 conda 环境 | 2-DoF 机械臂正弦运动，输出 GIF/轨迹 |

![关节跟踪](demos/mujoco_arm/outputs/joint_tracking.png)

<a id="quickstart"></a>
## 快速开始
```bash
conda create -n embodied-ros -c conda-forge python=3.12 -y
conda activate embodied-ros
python -m pip install -U uv
uv pip install --python "$CONDA_PREFIX/bin/python" -r 03-ROS与MuJoCo/requirements.txt
cd 03-ROS与MuJoCo/demos/mujoco_arm
MUJOCO_GL=egl python arm_demo.py
```

ROS 2 演示另需系统安装 ROS 2（见 [01-ROS2基础](理论/01-ROS2基础.md)），再按 [ros2_talk README](demos/ros2_talk/README.md) 编译。

<a id="note"></a>
## 说明
- 本仓库环境有 MuJoCo 并可无头渲染；已验证 demo 输出 RMSE 约 0.04/0.03 rad。
- 本仓库环境未安装 ROS 2，所以 `ros2_talk` 只做了 Python 语法检查；装上 ROS 2 后即可运行。
- ROS 2 版本（Humble/Jazzy/Kilted 等）与 Ubuntu 发行版要匹配，详见官方安装页。
