# 04 LeRobot 与 VLA

<a id="toc"></a>
## 目录
- [文档](#docs)
- [演示](#demos)
- [快速开始](#quickstart)
- [真实训练](#training)
- [说明](#note)

<a id="docs"></a>
## 文档
| 文档 | 内容 |
| --- | --- |
| [01-LeRobot与SmolVLA](理论/01-LeRobot与SmolVLA.md) | 数据/策略/仿真，SmolVLA 结构与 flow matching |
| [02-动作序列输出与训练](理论/02-动作序列输出与训练.md) | 张量形状、队列、归一化、LIBERO 训练/评估 |
| [03-优化方案](理论/03-优化方案.md) | n_action_steps、数据、推理延迟、实验设计 |
| [04-ROS2与LeRobot联调](理论/04-ROS2与LeRobot联调.md) | ROS 2 话题接口、时序、安全 |

<a id="demos"></a>
## 演示
| 演示 | 说明 |
| --- | --- |
| [action_chunk](demos/action_chunk/action_chunk.ipynb) | 已执行。用 2D 追踪玩具环境理解动作块队列和重规划（CPU） |
| [smolvla_libero](demos/smolvla_libero/README.md) | 真实 SmolVLA 仿真训练/评估命令与环境脚本（需要 GPU，本仓库未执行） |
| [03 ROS + MuJoCo](../03-ROS与MuJoCo/README.md) | ROS 2 终端通信 + MuJoCo 机械臂（基础演示）；与 LeRobot 的联调设计见本目录 04 文档 |

![动作块对比](demos/action_chunk/outputs/tracking_and_rmse.png)

<a id="quickstart"></a>
## 快速开始
```bash
conda create -n embodied-vla -c conda-forge python=3.12 -y
conda activate embodied-vla
python -m pip install -U uv
uv pip install --python "$CONDA_PREFIX/bin/python" -r 04-LeRobot与VLA/requirements.txt
cd 04-LeRobot与VLA/demos/action_chunk
python -m pytest -q
jupyter notebook action_chunk.ipynb
```

<a id="training"></a>
## 真实训练
```bash
cd 04-LeRobot与VLA/demos/smolvla_libero
bash setup_env.sh        # conda 环境 + uv 安装 lerobot[...]
bash train.sh            # 需要 NVIDIA GPU 与已下载数据
```
配置、数据、LIBERO 评估见 [smolvla_libero README](demos/smolvla_libero/README.md)。

<a id="note"></a>
## 说明
- 本仓库验证的是**动作块调度**这个结构与数学关系；不是 SmolVLA 权重在真实机器人上的成功率。
- 当前环境是 CPU，未运行 SmolVLA 训练/LIBERO 仿真；脚本按官方与 every-embodied 06 的公开命令编写，需在有 GPU 的机器上核对当前版本参数。
- 参考：[every-embodied 06](https://github.com/datawhalechina/every-embodied/tree/main/06-策略抓取或抓取VLA)、[LeRobot](https://github.com/huggingface/lerobot)、[SmolVLA 论文](https://arxiv.org/abs/2506.01844)
