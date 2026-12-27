# 驱动与 CUDA 配置
| 名称              | 例子                      | 作用                                        |
| ----------------- | ------------------------- | ------------------------------------------- |
| NVIDIA 驱动       | `nvidia-smi` 显示的版本 | 操作系统与 GPU 的桥梁   |
| CUDA Toolkit      | `nvcc -V`     | 编译器/库| 
| PyTorch CUDA  | `torch-...+cu128`   | 运行模型主要靠它         |
**`nvidia-smi` 里的 "CUDA Version" 是驱动最高支持的 CUDA 版本**
<a id="toc"></a>

## 目录

- [一键检查](#check)
- [安装驱动](#driver)
- [CUDA Toolkit 与 cuDNN](#toolkit)
- [PyTorch 与 CUDA 轮子](#torch)
- [兼容性](#compat)
- [多卡与环境变量](#gpu)
- [常见错误](#errors)
- [演示](#demo)

<a id="check"></a>

## 一键检查

```bash
nvidia-smi
nvcc --version          # 没有则为 not found
python - <<'PY'
import torch
print(torch.__version__, torch.version.cuda, torch.cuda.is_available())
if torch.cuda.is_available():
    print(torch.cuda.get_device_name(0), torch.cuda.get_device_capability(0))
PY
```

<a id="driver"></a>

## 安装驱动

Ubuntu 常见做法：

```bash
ubuntu-drivers devices
sudo apt update
sudo apt install -y nvidia-driver-<推荐版本>
sudo reboot
nvidia-smi
```

- AutoDL 等云镜像通常已装驱动；先在镜像里验证，不要重复装。
- 驱动和 CUDA Toolkit 是两件事；只跑 PyTorch 时不需要为了 `nvcc` 去装 Toolkit。
- 使用 `.run` 安装器时严格按 NVIDIA 文档，避免与 apt 版本混装。

<a id="toolkit"></a>

## CUDA Toolkit 与 cuDNN

什么时候需要系统 Toolkit：

- 编译 `flash-attn`、FlashInfer、Kaolin、自定义 CUDA 扩展；
- 需要 `nvcc` 的设备端编译。

安装后配置（系统级放 `/etc/profile.d`，见 [06-Linux环境配置](06-Linux环境配置.md)）：

```bash
export CUDA_HOME=/usr/local/cuda-12.8
export PATH="$CUDA_HOME/bin:$PATH"
export LD_LIBRARY_PATH="$CUDA_HOME/lib64:$LD_LIBRARY_PATH"
```

cuDNN 尽量用与 PyTorch/CUDA 匹配的包，不要随意复制多个版本的 `libcudnn*.so`。

<a id="torch"></a>

## PyTorch 与 CUDA 轮子

先确定目标 CUDA 版本，再选 PyTorch 官网给出的安装命令。CPU/GPU 两种示例：

```bash
# CPU
uv pip install --python "$CONDA_PREFIX/bin/python" torch torchvision --index-url https://download.pytorch.org/whl/cpu
# CUDA 12.8（按官网最新命令替换）
uv pip install --python "$CONDA_PREFIX/bin/python" torch torchvision --index-url https://download.pytorch.org/whl/cu128
```

装完一定检查 `torch.cuda.is_available()`、`device_name`、`capability`，以及 `torch.backends.cudnn.version()`。

<a id="compat"></a>

## 兼容性

| 关系                    | 规则                                                                      |
| ----------------------- | ------------------------------------------------------------------------- |
| 驱动 ↔ CUDA runtime    | 驱动版本必须足够新；具体对照 NVIDIA/cuDNN 官方表                          |
| PyTorch ↔ CUDA 轮子    | 用官网匹配的 `cuXXX`；不要手改库路径硬凑                                |
| PyTorch ↔ 系统 Toolkit | 系统 Toolkit 版本不影响普通推理；编译扩展时要匹配                         |
| GPU 架构 ↔ CUDA        | 新架构（如 Blackwell）需要更新的 CUDA/PyTorch；旧轮子可能无 kernel        |
| 多版本共存              | 用 `CUDA_HOME`/`PATH` 明确选一个，避免 `LD_LIBRARY_PATH` 指到另一版 |

<a id="gpu"></a>

## 多卡与环境变量

```bash
CUDA_VISIBLE_DEVICES=0 python train.py       # 只看第 0 张卡
CUDA_VISIBLE_DEVICES=0,1 python train.py     # 看 0、1 号卡
```

- `torch.cuda.device_count()` 看当前进程可见卡数。
- 多卡训练脚本通常要设置 `CUDA_VISIBLE_DEVICES` 并使用 DDP/DeepSpeed/Accelerate。
- 编译 CUDA 扩展可临时设 `TORCH_CUDA_ARCH_LIST`；不确定时先查看 GPU capability。

<a id="errors"></a>

## 常见错误

| 现象                                 | 可能原因/处理                           |
| ------------------------------------ | --------------------------------------- |
| `nvidia-smi` 失败                  | 驱动没装/容器没挂 GPU/驱动损坏          |
| `torch.cuda.is_available()==False` | 装了 CPU wheel、或驱动/容器不可见 GPU   |
| CUDA out of memory                   | 减小 batch/imgsz，检查残留进程与缓存    |
| "no kernel image"                    | GPU 架构太新/太旧，换匹配 CUDA 的轮子   |
| `libcudart.so` 找不到              | `LD_LIBRARY_PATH` 指向错误或库缺失    |
| 驱动版本太旧                         | 升级驱动；不要只升级 Toolkit            |
| nvcc 正常但 torch 不可用             | 两者是不同东西；检查 torch 的 CUDA 版本 |

<a id="demo"></a>

## 演示

- [cuda_check.py](../demos/scripts/cuda_check.py)
- [CUDA 环境变量示例](../demos/scripts/config_examples/profile.d/10-cuda.sh)
