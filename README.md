# 具身智能学习大纲

<a id="toc"></a>

## 目录

- [模块 0：论文查询](#m0)
- [模块 1：开发环境](#m1)
- [模块 2：人工智能基础](#m2)
- [模块 3：计算机视觉](#m3)
- [模块 4：ROS 2 与 MuJoCo](#m4)
- [模块 5：LeRobot 与 VLA](#m5)
- [模块 6：智能体开发](#m6)
- [验收清单](#check)

<a id="m0"></a>

## 模块 0：论文查询

| 文档                                 | 关键内容                                                                                                                                        | 演示 | 完成标志                                    |
| ------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------- | ---- | ------------------------------------------- |
| [论文查询指南](00-论文查询/README.md) | Scopus / Web of Science / ACM / IEEE 覆盖与入口；关键词拆解生成检索式；按引用排序；摘要三层筛选；精读重点（图与流程）；用 AI 读摘要、图片、流程 | —   | 能独立检索出 A/B/C 分层文献表并写出方向判断 |

<a id="m1"></a>

## 模块 1：开发环境

| 文档                                                      | 关键内容                            | 演示                                                                      | 完成标志                    |
| --------------------------------------------------------- | ----------------------------------- | ------------------------------------------------------------------------- | --------------------------- |
| [01 Python虚拟环境](01-开发环境/理论/01-Python虚拟环境.md) | conda 建环境、uv 装依赖、可编辑安装 | [uv_editable_demo](01-开发环境/demos/uv_editable_demo/README.md)           | 能独立建/删环境             |
| [02 uv工具](01-开发环境/理论/02-uv工具.md)                 | uv pip/tool、缓存                   | [uv_conda_hf_demo.sh](01-开发环境/demos/scripts/uv_conda_hf_demo.sh)       | 会用 --python 绑定环境      |
| [03 HuggingFace](01-开发环境/理论/03-HuggingFace使用.md)   | 镜像/登录/下载/缓存                 | [hf_download_demo.py](01-开发环境/demos/scripts/hf_download_demo.py)       | 能下载并加载本地模型        |
| [04 AutoDL](01-开发环境/理论/04-AutoDL使用.md)             | 租卡/数据盘/端口/tmux               | —                                                                        | 能上传数据并跑长任务        |
| [05 Linux基础](01-开发环境/理论/05-Linux基础命令.md)       | 文件/权限/进程/网络/归档            | [linux_commands_demo.sh](01-开发环境/demos/scripts/linux_commands_demo.sh) | 不看教程能完成常用操作      |
| [06 Linux环境配置](01-开发环境/理论/06-Linux环境配置.md)   | .bashrc/profile.d/PATH/conda        | [config_examples](01-开发环境/demos/scripts/config_examples/README.md)     | 能定位环境变量来源          |
| [07 软件包类型](01-开发环境/理论/07-Linux软件包类型.md)    | apt/deb/源码/run/conda/wheel        | —                                                                        | 知道该用 apt、conda 还是 uv |
| [08 驱动与CUDA](01-开发环境/理论/08-驱动与CUDA配置.md)     | 驱动/Toolkit/cuDNN/PyTorch 轮子     | [cuda_check.py](01-开发环境/demos/scripts/cuda_check.py)                   | 能判断 torch 为什么不用 GPU |
| [09 Docker使用教程](01-开发环境/理论/09-Docker使用教程.md) | 镜像/容器/卷、Dockerfile、GPU 容器  | [docker_demo](01-开发环境/demos/docker_demo/README.md)                     | 能构建镜像并运行容器        |

<a id="m2"></a>

## 模块 2：人工智能基础

| 文档                                                                  | 关键内容                         | 演示                                                                          | 完成标志              |
| --------------------------------------------------------------------- | -------------------------------- | ----------------------------------------------------------------------------- | --------------------- |
| [01 神经网络与训练流程](02-人工智能基础/理论/01-神经网络与训练流程.md) | 前向、损失、优化器、训练循环     | [quadratic_fit.ipynb](02-人工智能基础/demos/quadratic_fit/quadratic_fit.ipynb) | 解释训练四步顺序      |
| [02 反向传播与梯度](02-人工智能基础/理论/02-反向传播与梯度.md)         | 链式法则、autograd、梯度检查     | [quadratic_fit](02-人工智能基础/demos/quadratic_fit/README.md)                 | 能手算 \\(w,b\\) 梯度 |
| [03 网络与学习范式](02-人工智能基础/理论/03-网络与学习范式.md)         | 监督/自监督/RL/模仿；CNN/GNN/ViT | [GNN 消息传递](02-人工智能基础/demos/gnn_message_passing/README.md)            | 能按任务选网络        |

<a id="m3"></a>

## 模块 3：计算机视觉

| 文档                                                              | 关键内容                     | 演示                                                                             | 完成标志                |
| ----------------------------------------------------------------- | ---------------------------- | -------------------------------------------------------------------------------- | ----------------------- |
| [01 视觉基础与工具](03-计算机视觉/理论/01-视觉基础与工具.md)       | 图像数组、BBox、IoU、NMS     | [cv_basics.ipynb](03-计算机视觉/demos/cv_basics/cv_basics.ipynb)                  | 能处理框格式与坐标      |
| [02 CNN与ViT](03-计算机视觉/理论/02-CNN与ViT.md)                   | 卷积/池化/骨干、patch 注意力 | —                                                                               | 能解释两者差别          |
| [03 GNN与点云](03-计算机视觉/理论/03-GNN与点云.md)                 | 消息传递、PointNet、场景图   | [GNN 演示](02-人工智能基础/demos/gnn_message_passing/README.md)                   | 能写出 GCN 一层         |
| [04 目标检测与YOLO](03-计算机视觉/理论/04-目标检测与YOLO.md)       | 检测 head/loss/mAP/训练      | [pill_detection](03-计算机视觉/demos/pill_detection/README.md)                    | 能训练并读 mAP          |
| [05 分割与SAM](03-计算机视觉/理论/05-分割与SAM.md)                 | 语义/实例/全景、SAM/SAM2     | [sam_depth_pipeline](03-计算机视觉/demos/sam_depth_pipeline/README.md)            | 能用框 prompt 得到 mask |
| [06 深度估计](03-计算机视觉/理论/06-深度估计.md)                   | 相对深度、相机内参、反投影   | [sam_depth_pipeline](03-计算机视觉/demos/sam_depth_pipeline/README.md)            | 能判断近远与尺度        |
| [07 三维重建与LingBot](03-计算机视觉/理论/07-三维重建与LingBot.md) | 点云/3DGS、流式重建          | [lingbot_map_demo.sh](03-计算机视觉/demos/sam_depth_pipeline/lingbot_map_demo.sh) | 能说明 GPU 启动条件     |
| [08 从检测到抓取决策](03-计算机视觉/理论/08-从检测到抓取决策.md)   | 过滤/排序/PCA/坐标系         | [decision_demo.ipynb](03-计算机视觉/demos/decision/decision_demo.ipynb)           | 能算抓取中心/朝向/宽度  |

<a id="m4"></a>

## 模块 4：ROS 2 与 MuJoCo

| 文档                                                         | 关键内容                       | 演示                                                   | 完成标志               |
| ------------------------------------------------------------ | ------------------------------ | ------------------------------------------------------ | ---------------------- |
| [01 ROS2基础](04-ROS与MuJoCo/理论/01-ROS2基础.md)             | 节点/话题/服务/动作/工作空间   | [ros2_talk](04-ROS与MuJoCo/demos/ros2_talk/README.md)   | 能编译并启动节点       |
| [02 ROS2通信](04-ROS与MuJoCo/理论/02-ROS2通信.md)             | pub/sub、QoS、launch           | [ros2_talk](04-ROS与MuJoCo/demos/ros2_talk/README.md)   | 两终端能收发 /chatter  |
| [03 MuJoCo与机械臂](04-ROS与MuJoCo/理论/03-MuJoCo与机械臂.md) | MJCF、步进、2-DoF 运动学、渲染 | [mujoco_arm](04-ROS与MuJoCo/demos/mujoco_arm/README.md) | 能改关节目标并看到运动 |

<a id="m5"></a>

## 模块 5：LeRobot 与 VLA

| 文档                                                                  | 关键内容                               | 演示                                                                       | 完成标志                  |
| --------------------------------------------------------------------- | -------------------------------------- | -------------------------------------------------------------------------- | ------------------------- |
| [01 LeRobot与SmolVLA](05-LeRobot与VLA/理论/01-LeRobot与SmolVLA.md)     | 数据/策略、SmolVLA 结构、flow matching | [action_chunk](05-LeRobot与VLA/demos/action_chunk/README.md)                | 能画 VLA 闭环             |
| [02 动作序列输出与训练](05-LeRobot与VLA/理论/02-动作序列输出与训练.md) | (B, 50, d) 形状、队列、LIBERO 命令     | [action_chunk.ipynb](05-LeRobot与VLA/demos/action_chunk/action_chunk.ipynb) | 能解释 select_action 队列 |
| [03 优化方案](05-LeRobot与VLA/理论/03-优化方案.md)                     | n_action_steps、数据、延迟、实验设计   | [smolvla_libero](05-LeRobot与VLA/demos/smolvla_libero/README.md)            | 能写出自己的实验表        |
| [04 ROS2与LeRobot联调](05-LeRobot与VLA/理论/04-ROS2与LeRobot联调.md)   | 话题接口、时序、安全                   | [ROS 基础](04-ROS与MuJoCo/README.md)                                        | 能画出至少 5 个话题的拓扑 |

<a id="m6"></a>

## 模块 6：智能体开发

| 文档                                                                    | 关键内容                                            | 演示 / 例子                                                           | 完成标志                         |
| ----------------------------------------------------------------------- | --------------------------------------------------- | --------------------------------------------------------------------- | -------------------------------- |
| [01 LangChain核心概念](06-智能体开发/理论/01-LangChain核心概念.md)       | 消息/模型/工具、`create_agent`、中间件、v1 迁移   | [langchain_agent](06-智能体开发/demos/langchain_agent/README.md)       | 能建一个带工具的智能体           |
| [02 LangGraph状态与图](06-智能体开发/理论/02-LangGraph状态与图.md)       | State/reducer、节点、条件边、检查点、人在环路       | [langgraph_workflow](06-智能体开发/demos/langgraph_workflow/README.md) | 能画出并解释状态图与循环终止条件 |
| [03 工具调用与智能体模式](06-智能体开发/理论/03-工具调用与智能体模式.md) | 工具调用循环、工具设计、ReAct/Plan-Execute/多智能体 | [例子索引](06-智能体开发/examples/README.md)                           | 能设计带校验与超时的工具         |
| [04 记忆与持久化](06-智能体开发/理论/04-记忆与持久化.md)                 | 短期/长期记忆、thread_id、消息裁剪、后端选型        | [tool_and_memory](06-智能体开发/demos/tool_and_memory/README.md)       | 能实现暂停审批与断点恢复         |
| [05 智能体与具身智能](06-智能体开发/理论/05-智能体与具身智能.md)         | 分层架构、工具化感知/ROS/VLA、安全边界与评测        | [具身任务规划例子](06-智能体开发/examples/04-具身任务规划智能体.md)    | 能说明智能体与动作块层的接口     |

<a id="check"></a>

## 验收清单

- [ ] 01：独立创建 conda 环境、用 uv 安装依赖、下载并加载 HF 模型
- [ ] 01：写 Dockerfile 构建镜像并运行容器，然后打包成 tar.gz 文件
- [ ] 02：不查资料说清 loss.backward/optimizer.step；手推一次梯度
- [ ] 03：在药片数据集上完成一次训练到推理；读出 mAP50/mAP50-95
- [ ] 03：用 SAM+Depth 得到 mask、相对远近与抓取朝向
- [ ] 04：两个终端完成一次 ROS 2 收发；能读 `ros2 topic hz`
- [ ] 04：改 MuJoCo 关节目标，解释位置伺服与重力影响
- [ ] 05：从配置说出 chunk_size、n_action_steps、num_steps 的含义
- [ ] 05：设计并跑一个 n_action_steps 对比实验，写出结论
- [ ] 06：用 `create_agent` 建一个带 `@tool` 的智能体，解释工具调用闭环
- [ ] 06：手写 `StateGraph`，说明 reducer、条件边与 `recursion_limit` 的作用
- [ ] 06：用 `interrupt` + `Command(resume=...)` 完成一次人工审批与恢复
- [ ] 06：说清智能体层与 05 章动作块层的频率/职责划分与安全边界

## 参考

- [every-embodied](https://github.com/datawhalechina/every-embodied)
- [Ultralytics](https://github.com/ultralytics/ultralytics)
- [LeRobot](https://github.com/huggingface/lerobot) · [SmolVLA](https://huggingface.co/lerobot/smolvla_base) · [LIBERO](https://github.com/Lifelong-Robot-Learning/LIBERO)
- [SAM](https://github.com/facebookresearch/segment-anything) · [SAM2](https://github.com/facebookresearch/sam2) · [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2)
- [LingBot-Map](https://github.com/Robbyant/lingbot-map) · [MuJoCo](https://mujoco.readthedocs.io/) · [ROS 2](https://docs.ros.org/)
