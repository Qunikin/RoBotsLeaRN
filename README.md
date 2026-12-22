# RoBotsLeaRN · 具身智能学习项目

<a id="toc"></a>
## 目录
- [入口](#entry)
- [五个模块](#modules)
- [已验证内容](#verified)
- [快速使用](#start)
- [目录结构](#tree)
- [数据与许可](#data)
- [参考](#refs)

<a id="entry"></a>
## 入口
- **学习路径与全部跳转链接**：[学习大纲](学习大纲.md)
- 5 个文件夹、26 篇理论文档、10+ 个演示（含 5 个 Jupyter）
- 约定：**conda 创建环境，uv 安装依赖**；不要求再用 uv 建第二套环境

<a id="modules"></a>
## 五个模块
| 编号 | 主题 | 文件夹 | 入口 |
| --- | --- | --- | --- |
| 0 | 开发环境：Python/uv/HF/AutoDL/Linux/CUDA | `00-开发环境/` | [README](00-开发环境/README.md) |
| 1 | 人工智能基础：网络、反向传播、梯度、网络种类 | `01-人工智能基础/` | [README](01-人工智能基础/README.md) |
| 2 | 计算机视觉：CNN/ViT/GNN、YOLO、SAM、Depth、LingBot、抓取决策 | `02-计算机视觉/` | [README](02-计算机视觉/README.md) |
| 3 | ROS 2 通信与 MuJoCo 机械臂运动 | `03-ROS与MuJoCo/` | [README](03-ROS与MuJoCo/README.md) |
| 4 | LeRobot / SmolVLA：动作块、训练评估与优化 | `04-LeRobot与VLA/` | [README](04-LeRobot与VLA/README.md) |

> 编号说明：原需求列出了 0/1/2/4 与 ROS，但要求 5 个文件夹；为了让目录连续，03 承载 **ROS + MuJoCo** 基础（含终端消息与机械臂演示），04 聚焦 LeRobot/SmolVLA，另有 [ROS 2 联调文档](04-LeRobot与VLA/理论/04-ROS2与LeRobot联调.md) 承接两者。

<a id="verified"></a>
## 已验证内容
| 模块 | 已执行 | 未执行/需外部条件 |
| --- | --- | --- |
| 00 | uv 可编辑安装、Linux 命令 demo、CUDA 自检、HF 小模型下载与加载 | AutoDL 为文档说明 |
| 01 | quadratic_fit.ipynb（已执行，带输出）；GNN 脚本 | — |
| 02 | YOLO26n 在 medical-pills 上训练 40 epochs（CPU）：mAP50 0.988、mAP50-95 0.842；YOLO+SAM+Depth+决策 notebook（已执行） | LingBot-Map 需 CUDA GPU |
| 03 | MuJoCo 2-DoF 机械臂（无头渲染 GIF + 轨迹），RMSE ≈0.04/0.03 rad | ROS 2 终端演示需安装 ROS 2（本机未装） |
| 04 | action_chunk.ipynb（已执行）；单元测试 | 真实 SmolVLA/LIBERO 训练需 GPU（脚本未执行） |

<a id="start"></a>
## 快速使用
```bash
# 1) 每个模块读 README 的 Quick Start，或从 00 开始
conda create -n embodied -c conda-forge python=3.12 -y
conda activate embodied
python -m pip install -U uv
uv pip install --python "$CONDA_PREFIX/bin/python" -r 00-开发环境/requirements.txt

# 2) 先打开学习大纲，按链接跳转
# 3) 运行 Jupyter 选对应模块
```

真实的 GPU 任务（YOLO 长训练、SAM/Depth、LingBot、SmolVLA）建议在 AutoDL 等 GPU 机器上按各 README 的环境命令执行。

<a id="tree"></a>
## 目录结构
```text
.
├── README.md
├── 学习大纲.md
├── medical-pills.zip                  # 原始数据（已解压到 02-.../medical-pills）
├── 00-开发环境/
│   ├── README.md
│   ├── requirements.txt
│   ├── 理论/                           # 8 篇：环境/uv/HF/AutoDL/Linux/CUDA
│   └── demos/                          # uv 可编辑包、脚本、配置示例
├── 01-人工智能基础/
│   ├── 理论/                           # 3 篇
│   └── demos/quadratic_fit/            # Jupyter 已执行
│       └── assets/                     # 拟合图
├── 02-计算机视觉/
│   ├── 理论/                           # 8 篇
│   └── demos/
│       ├── cv_basics/                   # Jupyter 已执行
│       ├── pill_detection/              # 训练脚本 + 权重 + 数据
│       ├── sam_depth_pipeline/          # YOLO+SAM+Depth + 三联图 + LingBot 脚本
│       └── decision/                    # 抓取候选与几何
├── 03-ROS与MuJoCo/
│   ├── 理论/                           # 3 篇
│   └── demos/
│       ├── ros2_talk/                   # ROS 2 包
│       └── mujoco_arm/                  # 2-DoF 机械臂 + GIF
├── 04-LeRobot与VLA/
│   ├── 理论/                           # 4 篇
│   └── demos/
│       ├── action_chunk/                # Jupyter 已执行
│       └── smolvla_libero/              # GPU 环境/训练脚本 + 参考说明
```

<a id="data"></a>
## 数据与许可
- 药片检测数据：[Ultralytics Medical Pills](https://docs.ultralytics.com/datasets/detect/medical-pills)，1 类 pill，507 图 / 5594 框；部分背景图无目标。数据与标注受 Ultralytics / 原始图片许可约束，仅作学习使用。
- 本仓库中的 YOLO 权重由该数据集在 CPU 上训练得到（[pill_yolo26n_best.pt](02-计算机视觉/demos/pill_detection/weights/pill_yolo26n_best.pt)）。
- SAM、Depth Anything、SmolVLA、LingBot 等模型按各自仓库/模型卡许可使用；本仓库只提供调用代码与链接。

<a id="refs"></a>
## 参考
- [every-embodied](https://github.com/datawhalechina/every-embodied)（本项目的 04/06 参考）
- [Ultralytics](https://github.com/ultralytics/ultralytics)
- [LeRobot](https://github.com/huggingface/lerobot) · [SmolVLA](https://huggingface.co/lerobot/smolvla_base) · [LIBERO](https://github.com/Lifelong-Robot-Learning/LIBERO)
- [SAM](https://github.com/facebookresearch/segment-anything) · [SAM2](https://github.com/facebookresearch/sam2) · [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2)
- [LingBot-Map](https://github.com/Robbyant/lingbot-map) · [MuJoCo](https://mujoco.readthedocs.io/) · [ROS 2](https://docs.ros.org/)
