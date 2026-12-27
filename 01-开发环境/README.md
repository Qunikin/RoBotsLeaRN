# 01 开发环境

<a id="toc"></a>
## 目录
- [文档](#docs)
- [演示](#demos)
- [快速开始](#quickstart)
- [依赖版本](#versions)
- [约定](#rules)

<a id="docs"></a>
## 文档
| 文档 | 内容 |
| --- | --- |
| [01-Python虚拟环境](理论/01-Python虚拟环境.md) | conda 建环境、uv 装依赖、可编辑安装 |
| [02-uv工具](理论/02-uv工具.md) | uv pip / uv tool / 缓存 |
| [03-HuggingFace使用](理论/03-HuggingFace使用.md) | 镜像、登录、下载模型/数据集 |
| [04-AutoDL使用](理论/04-AutoDL使用.md) | 租卡、数据盘、Jupyter、训练习惯 |
| [05-Linux基础命令](理论/05-Linux基础命令.md) | 文件、权限、进程、网络、归档 |
| [06-Linux环境配置](理论/06-Linux环境配置.md) | .bashrc、profile.d、PATH、conda 初始化 |
| [07-Linux软件包类型](理论/07-Linux软件包类型.md) | apt/deb、rpm、源码包、run、conda、wheel |
| [08-驱动与CUDA配置](理论/08-驱动与CUDA配置.md) | 驱动、CUDA Toolkit、cuDNN、PyTorch CUDA |
| [09-Docker使用教程](理论/09-Docker使用教程.md) | 镜像/容器/卷、Dockerfile、compose、GPU 容器 |

<a id="demos"></a>
## 演示
| 演示 | 命令/入口 |
| --- | --- |
| uv 可编辑安装 | [uv_editable_demo](demos/uv_editable_demo/README.md) |
| conda + uv + HF 一条龙 | [uv_conda_hf_demo.sh](demos/scripts/uv_conda_hf_demo.sh) |
| 镜像下载并加载小模型 | [hf_download_demo.py](demos/scripts/hf_download_demo.py) |
| 驱动/CUDA 自检 | [cuda_check.py](demos/scripts/cuda_check.py) |
| Linux 命令练习 | [linux_commands_demo.sh](demos/scripts/linux_commands_demo.sh) |
| 环境配置示例 | [config_examples/README.md](demos/scripts/config_examples/README.md) |
| Docker 容器化 | [docker_demo](demos/docker_demo/README.md) |

<a id="quickstart"></a>
## 快速开始
在项目根目录：

```bash
conda create -n embodied -c conda-forge python=3.12 -y
conda activate embodied
python -m pip install -U uv
uv pip install --python "$CONDA_PREFIX/bin/python" -r 01-开发环境/requirements.txt
(cd 01-开发环境/demos/uv_editable_demo && uv pip install --python "$CONDA_PREFIX/bin/python" -e ".[test]")
python 01-开发环境/demos/scripts/hf_download_demo.py
```

<a id="versions"></a>
## 依赖版本
| 组件 | 验证版本 | 说明 |
| --- | --- | --- |
| Python | 3.12 | conda 创建 |
| uv | 0.13 | uv pip 接口 |
| torch | 2.16 CPU | 有 NVIDIA 卡时换 CUDA 轮子 |
| transformers | 5.27 | 加载 HF 模型 |
| huggingface_hub | 2.8 | hf CLI / snapshot_download |

<a id="rules"></a>
## 约定
- 环境由 **conda** 创建；依赖用 **uv** 安装。
- 不要再用 `uv venv` 建第二套环境，避免 PATH/Python 冲突。
- 模型、缓存、数据盘优先放到项目内或 `/root/autodl-tmp`，不要塞满系统盘。
- 本文所有命令默认在项目根目录执行。
