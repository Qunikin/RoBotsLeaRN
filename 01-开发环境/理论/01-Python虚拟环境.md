# Python 虚拟环境

<a id="toc"></a>
## 目录
- [为什么隔离](#why)
- [用 conda 创建环境](#create)
- [用 uv 安装依赖](#install)
- [可编辑安装](#editable)
- [依赖导出与复现](#reproduce)
- [常见问题](#faq)
- [演示](#demo)

<a id="why"></a>
## 为什么隔离
| 问题 | 不隔离的后果 | 隔离后的做法 |
| --- | --- | --- |
| 依赖版本冲突 | 一个项目升级 torch 把另一个项目弄坏 | 每个项目一个 conda 环境 |
| 权限污染 | `sudo pip install` 写进系统 Python | 只装在自己的环境里 |
| 难复现 | 不知道当时装了哪些包 | requirements.txt / lock 文件 |
| GPU 库冲突 | 系统 CUDA 与 wheel 自带 CUDA 混在一起 | 每套框架用匹配的轮子 |

**本项目约定：conda 创建环境，uv 下载/安装依赖。**

<a id="create"></a>
## 用 conda 创建环境
```bash
conda create -n embodied -c conda-forge python=3.12 -y
conda activate embodied
python --version
```

| 操作 | 命令 |
| --- | --- |
| 查看环境 | `conda env list` |
| 进入/退出 | `conda activate embodied` / `conda deactivate` |
| 删除 | `conda remove -n embodied --all` |
| 在非交互脚本中运行 | `conda run -n embodied python x.py` |
| 记录 conda 层依赖 | `conda env export --no-builds > environment.yml` |

> 遇到 Anaconda 默认频道 ToS 报错：按提示 `conda tos accept ...`，或加 `-c conda-forge`。

<a id="install"></a>
## 用 uv 安装依赖
在 conda 环境中装好 uv 工具本身，再用它装项目依赖：

```bash
python -m pip install -U uv
uv pip install --python "$CONDA_PREFIX/bin/python" numpy
uv pip install --python "$CONDA_PREFIX/bin/python" -r requirements.txt
uv pip install --python "$CONDA_PREFIX/bin/python" -e .
```

- `--python` 显式绑定当前 conda 环境，最稳；激活环境后有时也可以省略。
- `-r` 安装 requirements.txt；`-e .` 安装当前项目为可编辑模式。
- 不要在一个环境里混用 `conda install numpy` 和 `uv pip install numpy`；二选一。
- 二进制依赖多的包（CUDA toolkit、ffmpeg、mkl）可以走 conda；纯 Python/普通 wheel 走 uv。

<a id="editable"></a>
## 可编辑安装
| 安装方式 | 代码位置 | 改源码是否立即生效 | 场景 |
| --- | --- | --- | --- |
| `uv pip install .` | site-packages 副本 | 否，需重装 | 发布 |
| `uv pip install -e .` | 指向源码目录 | 是 | 开发 |

目录必须有 `pyproject.toml` / `setup.py`；演示见 [uv_editable_demo](../demos/uv_editable_demo/README.md)。

<a id="reproduce"></a>
## 依赖导出与复现
```bash
uv pip freeze --python "$CONDA_PREFIX/bin/python" > requirements.lock.txt
# 新机器：
conda create -n embodied2 -c conda-forge python=3.12 -y
conda activate embodied2
python -m pip install -U uv
uv pip install --python "$CONDA_PREFIX/bin/python" -r requirements.lock.txt
```

- `conda env export` 记录 conda 包；`uv pip freeze` 记录 Python 包，两者可以一起保存。
- 不要把 `.venv`、`.conda`、`models` 或 `.cache` 提交进仓库。

<a id="faq"></a>
## 常见问题
| 现象 | 处理 |
| --- | --- |
| uv 提示找不到环境，或装到了系统 Python | 加 `--python "$CONDA_PREFIX/bin/python"` |
| 非交互 shell 中 `conda activate` 无效 | 用 `conda run -n embodied ...`，或先 `source $(conda info --base)/etc/profile.d/conda.sh` |
| 修改源码后不生效 | 确认是 `-e` 安装，且 import 的不是另一份同名包 |
| GPU 不可用 | 看本目录 [08-驱动与CUDA配置](08-驱动与CUDA配置.md) |

<a id="demo"></a>
## 演示
- [uv 可编辑安装](../demos/uv_editable_demo/README.md)
- [uv_conda_hf_demo.sh](../demos/scripts/uv_conda_hf_demo.sh)：conda 建环境 → uv 装依赖 → 下载 HF 模型
