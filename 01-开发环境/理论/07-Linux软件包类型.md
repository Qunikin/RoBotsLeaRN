# Linux 软件包类型

<a id="toc"></a>
## 目录
- [总览](#overview)
- [Debian/Ubuntu 包](#apt)
- [源码编译](#source)
- [run 安装包与 AppImage](#run)
- [conda 环境包](#conda)
- [Python wheel](#wheel)
- [怎么选](#choose)
- [验证](#verify)

<a id="overview"></a>
## 总览
| 类型 | 典型后缀/工具 | 安装命令 | 适用 |
| --- | --- | --- | --- |
| Debian 包 | .deb / apt | `sudo apt install pkg` | 系统库、驱动、工具 |
| RPM 包 | .rpm / dnf,yum | `sudo dnf install pkg` | CentOS/RHEL 系 |
| 源码包 | .tar.gz + Makefile/CMake | `./configure && make && make install` | 需要定制编译 |
| .run/.bin | 厂商安装器 | `sh xxx.run` | NVIDIA 驱动/CUDA 等 |
| AppImage | 单文件可执行 | `chmod +x && ./app` | 桌面应用，免安装 |
| conda 包 | conda | `conda install` | 环境、Python、二进制库 |
| Python wheel | .whl | `uv pip install` | Python 依赖 |

<a id="apt"></a>
## Debian/Ubuntu 包
```bash
sudo apt update
sudo apt search nvidia-driver
sudo apt install -y build-essential cmake git
dpkg -l | grep nvidia
apt show nvidia-driver-550
```

- `dpkg -i xxx.deb` 只装本地包，不自动解决依赖；依赖问题优先用 `apt install ./xxx.deb`。
- 系统包装在 `/usr` 等全局位置；conda/uv 装在环境里。不要 `sudo pip install`。

<a id="source"></a>
## 源码编译
```bash
tar -xzf pkg.tar.gz && cd pkg
./configure --prefix="$HOME/.local"
make -j"$(nproc)"
make install
```

- 需要 `gcc/g++`、`make`、`cmake`、开发头文件（`-dev` 包）。
- 卸载困难；给系统装库时记录 `--prefix` 与编译选项。
- CMake 项目常见形式：`cmake -S . -B build -DCMAKE_INSTALL_PREFIX=... && cmake --build build -j`。

<a id="run"></a>
## run 安装包与 AppImage
- NVIDIA 驱动/CUDA Toolkit 常见 `.run`：先看官方说明，注意与 `apt` 驱动二选一，别重复装。
- AppImage：`chmod +x app.AppImage` 直接运行；依赖系统 FUSE/GL。
- 安装到系统后，记得检查 `nvidia-smi`、`nvcc -V` 和 `ldconfig -p`。

<a id="conda"></a>
## conda 环境包
| 场景 | 包 |
| --- | --- |
| Python 运行环境 | `conda create -n name python=3.12` |
| CUDA 编译器/运行时 | `conda install -c conda-forge cudatoolkit` 或 `cuda-toolkit` |
| ffmpeg、opencv 依赖 | 可走 conda-forge |
| 纯 Python 包 | 优先 uv pip（更快，版本更新） |

环境里的包只在激活该环境时可见；不要用 `/usr/bin/python` 去跑本应属于 conda 的脚本。

<a id="wheel"></a>
## Python wheel
wheel 文件名包含平台信息，例如：

```text
torch-2.16.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl
```

- `cp312`：Python 3.12；`manylinux`：x86_64 Linux；`+cpu`：CPU 版。
- PyTorch 的 CUDA 版一般来自 PyTorch 官方 index（如 `cu128`），与 `pip install torch` 默认拿到的版本可能不同。
- 装错平台会报 `No matching distribution` 或运行时报 `ImportError`。

<a id="choose"></a>
## 怎么选
| 要装的东西 | 首选 |
| --- | --- |
| 系统驱动、系统库、编译器 | apt/dnf |
| CUDA Toolkit、cuDNN、大型二进制依赖 | 项目文档或 conda-forge |
| Python 包、PyTorch 轮子 | conda 环境内的 uv pip |
| 临时命令行工具 | `uv tool install` / `uvx` |
| 厂商提供的安装器 | .run，严格按官方文档 |

<a id="verify"></a>
## 验证
| 目的 | 命令 |
| --- | --- |
| 命令来自哪里 | `which` / `type -a` |
| 动态库能否找到 | `ldd binary`、`ldconfig -p` |
| 包是否安装 | `dpkg -l`、`uv pip list` |
| 包版本 | `cmd --version`、`python -c "import pkg; print(pkg.__version__)"` |
