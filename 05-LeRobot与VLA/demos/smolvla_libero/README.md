# SmolVLA × LIBERO 仿真训练与评估

<a id="toc"></a>
## 目录
- [结构](#layout)
- [当前官方路径](#current)
- [训练](#train)
- [评估](#eval)
- [every-embodied 06 固定版本](#reference)
- [数据与注意](#notes)

<a id="layout"></a>
## 结构
| 文件 | 作用 |
| --- | --- |
| [setup_env.sh](setup_env.sh) | conda 建 Python 3.12 环境，uv 安装 `lerobot[smolvla,libero,training,evaluation]` |
| [train.sh](train.sh) | 用 `lerobot-train` 在 `lerobot/libero` 上训练 |
| [../../理论/02-动作序列输出与训练.md](../../理论/02-动作序列输出与训练.md) | 输出形状、队列、命令 |
| [../../理论/03-优化方案.md](../../理论/03-优化方案.md) | 先调 `n_action_steps` 的证据与实验设计 |

> 当前环境无 GPU，本目录脚本**未实际执行**；命令根据 LeRobot 0.7.1 官方模型卡、issue #4614 与 every-embodied 06 整理。请在有 GPU 的机器上先用 `--help` 核对参数名。

<a id="current"></a>
## 当前官方路径
```bash
cd 05-LeRobot与VLA/demos/smolvla_libero
bash setup_env.sh
```

- 默认环境名 `smolvla`，Python 3.12；LeRobot 0.7.1 要求 Python ≥3.12。
- 环境内已有 `lerobot-train` / `lerobot-eval`；运行前先 `conda activate smolvla`。
- 需要系统 `ffmpeg`（视频解码）和足够的磁盘/显存放数据集与 checkpoint。

<a id="train"></a>
## 训练
```bash
# 先冒烟
STEPS=1000 BATCH_SIZE=8 bash train.sh
# 参考配置（200000 步、batch 64）
bash train.sh
```

关键点：`chunk_size=50`、`n_action_steps=10`、`output_dir=/root/autodl-tmp/...`。正式长训练先按显存降低 `BATCH_SIZE`，并把输出放数据盘。

<a id="eval"></a>
## 评估
```bash
conda activate smolvla
export MUJOCO_GL=egl          # 无显示器时渲染 MuJoCo/LIBERO
lerobot-eval \
  --policy.path=lerobot/smolvla_libero \
  --env.type=libero \
  --env.task=libero_object \
  --env.task_ids="[0]" \
  --eval.n_episodes=5 \
  --policy.n_action_steps=10 \
  --seed=1000 \
  --rename_map='{"observation.images.image":"observation.images.camera1","observation.images.image2":"observation.images.camera2"}'
```

- 上面用官方的 `smolvla_libero` checkpoint 验证环境；评估自己训练的结果时把 `--policy.path` 换成你的输出 checkpoint（相机的 rename_map 按模型训练时的特征名调整）。
- `--rename_map` 来自 issue #4614；如果当前版本已自动继承 checkpoint 的 rename map，可去掉，以 `lerobot-eval --help`/版本为准。
- LIBERO 是增量动作；保持训练/评估 `fps` 一致（该 issue 指出 10 Hz 与 20 Hz 会改变动作幅度）。
- 官方原始配置 `n_action_steps=50` 在该 checkpoint 上明显较差，所以这里显式设为 10。

<a id="reference"></a>
## every-embodied 06 固定版本
06 的复现固定了较老的 LeRobot commit，并使用 Python 3.10；与当前官方路径不同，但适合对照原教程结果。要点：

```bash
conda create -n smolvla-ref -c conda-forge python=3.10 -y
conda activate smolvla-ref
python -m pip install -U uv
uv pip install --python "$CONDA_PREFIX/bin/python" torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 \
  --index-url https://download.pytorch.org/whl/cu121

git clone https://github.com/huggingface/lerobot
cd lerobot && git checkout d602e816
git clone https://github.com/Lifelong-Robot-Learning/LIBERO
uv pip install --python "$CONDA_PREFIX/bin/python" -e ".[smolvla]"
uv pip install --python "$CONDA_PREFIX/bin/python" -e ../LIBERO \
  robosuite==1.4.0 bddl easydict gym matplotlib
```

- 该版本训练入口是 `python -m lerobot.scripts.train`（不是当前 `lerobot-train`）；数据用 `nikriz/aopoli-lv-libero_combined_no_noops_lerobot_v21`。
- 若遇到 `_pickle.UnpicklingError: Weights only load failed`，按 06 README 把 LIBERO 内部的 `torch.load(...)` 改为 `weights_only=False`。
- 完整细节与原命令：[every-embodied 06 -> SmolVLA-LIBERO](https://github.com/datawhalechina/every-embodied/tree/main/06-策略抓取或抓取VLA)。

<a id="notes"></a>
## 数据与注意
| 项 | 说明 |
| --- | --- |
| 当前数据 | `lerobot/libero`（官方模型卡使用；数据量大，放数据盘） |
| 06 数据 | `nikriz/aopoli-lv-libero_combined_no_noops_lerobot_v21` |
| 环境变量 | `HF_ENDPOINT`、`HF_HOME`；多进程前设 `TOKENIZERS_PARALLELISM=false` |
| 显存 | 24 GB 级别可参考 batch 64/bf16；更小则降 batch 或改用梯度累积 |
| 长度 | 先小步数冒烟，再推到 200k；定期保存 |
| 评估 | 固定 seed/任务/频率；至少多次初始状态；记录失败分类 |

参考：[LeRobot](https://github.com/huggingface/lerobot)、[SmolVLA](https://huggingface.co/lerobot/smolvla_base)、[LeRobot issue #4614](https://github.com/huggingface/lerobot/issues/4614)
