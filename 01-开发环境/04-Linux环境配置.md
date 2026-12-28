# Linux 环境配置

| 内容             | 建议位置                              |
| ---------------- | ------------------------------------- |
| 个人 PATH        | `~/.bashrc`                         |
| 个人登录环境变量 | `~/.profile`                        |
| 系统级PATH       | `/etc/profile.d/`                   |
| 项目临时变量     | 运行命令前 `export`<a id="toc"></a> |

## 目录
- [写法](#write)
- [环境变量](#vars)
- [conda 初始化](#conda)
- [CUDA 环境](#cuda)
- [生效与排查](#check)


<a id="write"></a>
## 写法
使用cuda的环境变量作为示例：
```bash
export CUDA_HOME=/usr/local/cuda-x
export PATH="$CUDA_HOME/bin:$PATH"
export LD_LIBRARY_PATH="$CUDA_HOME/lib64:$LD_LIBRARY_PATH"
```
- 首先设置一个HOME，通常是某个软件的根目录，需要指定到具体的文件名，文件名通常会根据版本变化，这里的 `cuda-x` 是一个代指，之后`$CUDA_HOME`就是一个变量了。
- 然后将bin目录添加进PATH，也可以写成`$PATH:$CUDA_HOME/bin`，PATH写在前面和后面有不同的含义这个时候就可以在终端里输入`which cuda`验证了，本质上是链接到`/usr/local/cuda-x/bin/cuda`这个程序而已。
- 在需要时，要把其他的目录也添加到对应的PATH，如`LD_LIBRARY_PATH`.


<a id="vars"></a>
## 环境变量

| 变量                       | 作用                | 常见位置                        |
| -------------------------- | ------------------- | ------------------------------- |
| `PATH`                   | 命令搜索路径        | `~/.bashrc` / `profile.d`   |
| `HF_ENDPOINT`            | HF 镜像             | `~/.bashrc`                   |
| `HF_HOME`                | 模型缓存            | `~/.bashrc` / AutoDL 数据盘   |
| `CUDA_HOME`              | CUDA Toolkit 根     | `profile.d/10-cuda.sh`        |
| `LD_LIBRARY_PATH`        | 动态库搜索          | `profile.d`（慎改，可能冲突） |
| `CUDA_VISIBLE_DEVICES`   | 对进程隐藏/指定 GPU | 启动命令前                      |
| `TOKENIZERS_PARALLELISM` | 避免 tokenizer 死锁 | `~/.bashrc`                   |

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

| 现象                      | 排查                                                    |
| ------------------------- | ------------------------------------------------------- |
| 命令找不到                | `echo $PATH`、`type -a command`，看是否在当前 shell |
| Python 还是系统的         | `which python`、`conda info --envs`                 |
| HF 仍在官方站下载         | `echo $HF_ENDPOINT`，确认新终端是否加载               |
| nvcc 与 nvidia-smi 不一致 | 看 `nvcc -V` 与 `nvidia-smi` 的 CUDA 版本含义区别   |

