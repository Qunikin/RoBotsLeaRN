# Linux 环境配置

<a id="toc"></a>
## 目录
- [启动文件加载顺序](#order)
- [配置放哪里](#where)
- [环境变量](#vars)
- [conda 初始化](#conda)
- [CUDA 环境](#cuda)
- [生效与排查](#check)
- [示例文件](#examples)

<a id="order"></a>
## 启动文件加载顺序
| Shell 类型 | 典型加载顺序 |
| --- | --- |
| 登录 shell（SSH 登录、`bash -l`） | `/etc/profile` → `/etc/profile.d/*.sh` → `~/.bash_profile`（没有则 `~/.profile`） |
| 交互非登录 shell（新开终端窗口） | `/etc/bash.bashrc` → `~/.bashrc` |
| 非交互 shell（脚本、`ssh host command`） | 通常不读 `.bashrc`，需显式 source 或用 `conda run` |

- `~/.profile` 常会 source `~/.bashrc`；不要重复写同一段 export。
- `/etc/profile.d/*.sh` 对所有用户生效，通常需要 root 权限。
- 已经运行的 shell 不会自动重读配置；要 `source` 或新开终端。

<a id="where"></a>
## 配置放哪里
| 内容 | 建议位置 |
| --- | --- |
| 个人 PATH、别名、HF 镜像 | `~/.bashrc` |
| 个人登录环境变量 | `~/.profile` |
| 系统级 CUDA/PATH | `/etc/profile.d/` |
| 项目临时变量 | 运行命令前 `export`，或项目脚本里设置 |

<a id="vars"></a>
## 环境变量
| 变量 | 作用 | 常见位置 |
| --- | --- | --- |
| `PATH` | 命令搜索路径 | `~/.bashrc` / `profile.d` |
| `HF_ENDPOINT` | HF 镜像 | `~/.bashrc` |
| `HF_HOME` | 模型缓存 | `~/.bashrc` / AutoDL 数据盘 |
| `CUDA_HOME` | CUDA Toolkit 根 | `profile.d/10-cuda.sh` |
| `LD_LIBRARY_PATH` | 动态库搜索 | `profile.d`（慎改，可能冲突） |
| `CUDA_VISIBLE_DEVICES` | 对进程隐藏/指定 GPU | 启动命令前 |
| `TOKENIZERS_PARALLELISM` | 避免 tokenizer 死锁 | `~/.bashrc` |

常用写法：

```bash
export HF_ENDPOINT="https://hf-mirror.com"
export TOKENIZERS_PARALLELISM="false"
export PATH="$HOME/.local/bin:$PATH"
export LD_LIBRARY_PATH="/usr/local/cuda/lib64:$LD_LIBRARY_PATH"
```

<a id="conda"></a>
## conda 初始化
`conda init bash` 会往 `~/.bashrc` 写入一段 conda 初始化逻辑，不要手动删掉/改坏。非交互脚本里可以：

```bash
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate embodied
```

或直接用 `conda run -n embodied python script.py`。

<a id="cuda"></a>
## CUDA 环境
一般 PyTorch 轮子已经自带 CUDA runtime，**不需要**为了跑 `torch` 配 `CUDA_HOME`。只有在编译 CUDA 扩展、使用 `nvcc` 时才配置：

```bash
export CUDA_HOME=/usr/local/cuda
export PATH="$CUDA_HOME/bin:$PATH"
export LD_LIBRARY_PATH="$CUDA_HOME/lib64:$LD_LIBRARY_PATH"
```

同时存在多个 CUDA 时用 `ls -l /usr/local/cuda` 看软链接指向，避免 Toolkit 版本与 PyTorch 期望不一致。

<a id="check"></a>
## 生效与排查
```bash
source ~/.bashrc
source /etc/profile.d/10-cuda.sh
echo "$PATH"
echo "$HF_ENDPOINT"
type -a python
which nvcc
env | grep -E "HF_|CUDA"
```

| 现象 | 排查 |
| --- | --- |
| 命令找不到 | `echo $PATH`、`type -a command`，看是否在当前 shell |
| Python 还是系统的 | `which python`、`conda info --envs` |
| HF 仍在官方站下载 | `echo $HF_ENDPOINT`，确认新终端是否加载 |
| nvcc 与 nvidia-smi 不一致 | 看 `nvcc -V` 与 `nvidia-smi` 的 CUDA 版本含义区别 |

<a id="examples"></a>
## 示例文件
- [bashrc.example](../demos/scripts/config_examples/bashrc.example)
- [profile.d/10-cuda.sh](../demos/scripts/config_examples/profile.d/10-cuda.sh)
- [配置示例说明](../demos/scripts/config_examples/README.md)
