# LeRobot 与 SmolVLA

<a id="toc"></a>
## 目录
- [LeRobot 是什么](#lerobot)
- [数据与策略](#data)
- [SmolVLA 结构](#arch)
- [动作生成](#action)
- [训练目标](#loss)
- [资源](#resources)

![VLA 闭环](../assets/vla-loop.svg)

<a id="lerobot"></a>
## LeRobot 是什么
Hugging Face 开源的机器人学习库：统一数据集格式、策略接口、真实机器人/仿真环境接入与训练/评估脚本。

| 模块 | 作用 | 常用入口 |
| --- | --- | --- |
| Dataset | 读 LeRobotDataset（parquet + 视频） | `LeRobotDataset` |
| Policy | 策略模型与预处理/后处理 | `SmolVLAPolicy` |
| Env | 真实机器人/仿真环境适配 | `lerobot-env`/LIBERO |
| Scripts | 录制、训练、评估 | `lerobot-record`、`lerobot-train`、`lerobot-eval` |

<a id="data"></a>
## 数据与策略
一个 episode 通常包含：
- 观测：`observation.images.*`、`observation.state`（关节/末端状态）、任务语言。
- 动作：`action`，可以是关节位置、末端增量或夹爪指令；维度由具体机器人定义。
- 时间索引：帧频率 `fps`、episode 切分、任务描述。

策略接口：输入当前帧观测（必要时拼历史），输出动作（单步或动作块）。训练目标由 policy 配置决定。

<a id="arch"></a>
## SmolVLA 结构
| 组件 | 说明 |
| --- | --- |
| VLM backbone | SmolVLM2-500M，提供视觉/语言条件特征；base 配置冻结视觉编码器 |
| 动作专家 | 小型动作生成头，通过 flow matching 生成连续动作块 |
| 输入 | 多相机 RGB、本体状态、语言指令 |
| 输出 | 连续动作块 `(B, chunk_size, action_dim)` |
| 关键配置 | `chunk_size=50`、`num_steps=10`（去噪步数）、`max_action_dim=32` |

base config 的实际值（`lerobot/smolvla_base/config.json`）：

```text
input: observation.state [6], 3 images [3,256,256]
output: action [6]
chunk_size: 50
n_action_steps: 50
num_steps: 10
vlm_model_name: HuggingFaceTB/SmolVLM2-500M-Video-Instruct
```

> LIBERO 的动作通常是 7 维（末端增量 xyz + 旋转增量 + 夹爪），所以具体 checkpoint 的 action 维度可能不同；以它自己的 config.json 为准。

<a id="action"></a>
## 动作生成
flow matching 把“生成动作块”当作从噪声到数据的连续流：

1. 从噪声动作序列出发。
2. 模型以视觉、状态、语言为条件，预测速度场。
3. 用 `num_steps` 步（base=10）积分得到动作序列。
4. 一次前向得到一个动作块；执行器按 `n_action_steps` 逐步消耗。

这比“一次只生成一步动作”更适合高频控制，但也带来“动作块执行的 2.5 秒内世界变了”的问题，见 [优化方案](03-优化方案.md)。

<a id="loss"></a>
## 训练目标
- 专家示范：当前观测 + 未来动作块；用 flow-matching 损失训练动作专家。
- 通常冻结视觉/语言骨干，只训练动作相关层；数据更多时才考虑解冻/全量微调。
- 数据归一化：state/action 用数据集统计量（MEAN_STD）；评估时按后处理反归一化。

<a id="resources"></a>
## 资源
- [SmolVLA 论文](https://arxiv.org/abs/2506.01844)
- [SmolVLA base 模型卡](https://huggingface.co/lerobot/smolvla_base)
- [LeRobot 仓库](https://github.com/huggingface/lerobot)
- [LIBERO](https://github.com/Lifelong-Robot-Learning/LIBERO)
- [every-embodied 06](https://github.com/datawhalechina/every-embodied/tree/main/06-策略抓取或抓取VLA)
