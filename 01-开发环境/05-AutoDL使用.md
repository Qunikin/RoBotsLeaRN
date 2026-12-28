# AutoDL 使用

<a id="toc"></a>
## 目录
- [租实例](#rent)
- [登录](#login)
- [存储与路径](#storage)
- [环境配置](#env)
- [上传下载](#transfer)
- [训练习惯](#train)
- [省钱与安全](#cost)
- [检查清单](#checklist)

<a id="rent"></a>
## 租实例
| 步骤 | 要点 |
| --- | --- |
| 选 GPU | 先看显存：7B 模型推理/训练、VLA、视频重建需求不同；RTX 4090/3090 性价比高 |
| 选镜像 | PyTorch/CUDA 版本匹配；看 `nvidia-smi` 与 `torch.cuda.is_available()` |
| 选盘 | 系统盘 + 数据盘；大模型/数据集放数据盘 |
| 计费 | 训练完关机/释放；不要长时间空转 |

<a id="login"></a>
## 登录
- SSH：使用控制台给出的 `ssh -p 端口 root@主机` 命令；可用 VS Code Remote-SSH。
- JupyterLab：控制台直接打开；自己起的服务用“自定义服务”映射端口。
- 常见端口：JupyterLab/TensorBoard 常用 6006；示例服务按控制台实际端口映射。
- `tmux` 或 `nohup` 里的进程不会因关闭网页而停止。

<a id="storage"></a>
## 存储与路径
| 路径 | 说明 |
| --- | --- |
| `/root` | 系统盘；镜像/环境/缓存，空间可能较小 |
| `/root/autodl-tmp` | 数据盘，优先放大模型、数据集、checkpoint、HF 缓存 |
| `/root/autodl-nas`、`/root/autodl-fs` 等 | 平台提供的其他挂载路径，按需使用 |
| `/root/autodl-pub` | 平台公开数据集/工具，具体以文档为准 |

平台的重置镜像、关机、释放对数据的影响不同；释放前下载结果，重要数据做备份。

<a id="env"></a>
## 环境配置
在 AutoDL 终端里仍按本教程的 conda + uv 方式：

```bash
conda create -n embodied -c conda-forge python=3.12 -y
conda activate embodied
python -m pip install -U uv
export HF_HOME=/root/autodl-tmp/hf
export HF_ENDPOINT=https://hf-mirror.com
# 按你要跑的模块选 requirements，例如 03-计算机视觉：
uv pip install --python "$CONDA_PREFIX/bin/python" -r 03-计算机视觉/requirements.txt
```

- 首次进环境确认：`nvidia-smi`、`python -c "import torch; print(torch.cuda.is_available())"`。
- 环境依赖、代码、数据放数据盘或持久化路径；临时试错才用系统盘。

<a id="transfer"></a>
## 上传下载
| 工具 | 适用 | 提示 |
| --- | --- | --- |
| AutoPanel/JupyterLab | 小文件 | 大文件慢，注意中断 |
| `scp -P 端口 file root@host:/root/autodl-tmp/` | 单文件/少量 | 端口是 SSH 端口，不是 Jupyter 端口 |
| `rsync -avP` | 大目录、断点续传 | 保留目录结构 |
| `tar -czf` + scp | 大量小文件 | 先打包再传，通常更快 |
| HF/镜像直接下载 | 公开模型/数据集 | 配合 `HF_HOME` 与镜像 |

<a id="train"></a>
## 训练习惯
```bash
tmux new -s train
python train.py 2>&1 | tee -a train.log
# 断开终端：Ctrl-b 然后按 d；回来：tmux attach -t train
```

- 长训练保存到 `/root/autodl-tmp/.../checkpoints`，并设置 `save_freq`。
- 先跑 `1 个 batch / 1 epoch / 小图` 冒烟，再开长跑。
- 把日志、配置、随机种子一起保存；评估集不要参与调参。

<a id="cost"></a>
## 省钱与安全
- 训练脚本里加“提前停止”和“保存最佳”机制。
- 释放前：导出结果、训练日志、指标表；删除临时大文件。
- 不要 24 小时占卡跑 Jupyter；用完关机/释放。
- 私有数据/令牌不要放进公开仓库。

<a id="checklist"></a>
## 检查清单
- [ ] `nvidia-smi` 正常
- [ ] `torch.cuda.is_available()==True`
- [ ] 数据/输出在 `/root/autodl-tmp`
- [ ] `tmux` 中跑长任务
- [ ] checkpoint 会定时落盘
- [ ] 有 README 记录环境、数据、命令
