# Docker 使用教程

<a id="toc"></a>
## 目录
- [为什么需要 Docker](#why)
- [安装与验证](#install)
- [核心概念](#concepts)
- [常用命令速查](#commands)
- [跑第一个容器](#first)
- [数据持久化：卷与挂载](#volume)
- [写 Dockerfile](#dockerfile)
- [docker compose](#compose)
- [GPU 与容器](#gpu)
- [与本项目模块的结合](#project)
- [常见坑](#pitfalls)
- [检查清单](#checklist)

<a id="why"></a>
## 为什么需要 Docker
conda/uv 解决的是 **Python 依赖**隔离；Docker 解决的是 **整个系统环境**隔离（Python、CUDA、系统库、驱动接口、文件布局）。

| 场景 | 用 conda + uv | 用 Docker |
| --- | --- | --- |
| 日常开发、跑 notebook | ✅ 首选 | 不必 |
| 复现别人论文环境（CUDA/系统库版本刁钻） | 配起来痛苦 | ✅ 拉镜像即用 |
| ROS 2（依赖大量系统包） | 不现实 | ✅ 官方 `ros:` 镜像 |
| 团队/服务器环境统一 | 每人配一遍 | ✅ 一次构建到处运行 |
| 在 AutoDL 等 GPU 机上快速换环境 | 可行 | ✅ 配合数据盘缓存 |

本项目约定不变：**本机开发仍用 conda 建 Python、uv 装依赖**；Docker 用于可复现实验、ROS 2 与 GPU 训练环境的搬运。

<a id="install"></a>
## 安装与验证
Ubuntu（推荐 apt 源方式；AutoDL 实例自带 Docker）：

```bash
# 官方便捷脚本（个人/测试机）
curl -fsSL https://get.docker.com | sudo sh
# 免 sudo（重新登录生效）
sudo usermod -aG docker $USER
# 验证
docker --version
docker run hello-world
```

国内网络拉镜像慢时，配置镜像加速（`/etc/docker/daemon.json`，改完 `sudo systemctl restart docker`）：

```json
{
  "registry-mirrors": ["https://docker.1ms.run", "https://docker.m.daocloud.io"]
}
```

> Windows 用 Docker Desktop + WSL2；macOS 用 Docker Desktop（无 GPU 直通）。服务器无 root 时可装 rootless 模式。

<a id="concepts"></a>
## 核心概念
| 概念 | 类比 | 说明 |
| --- | --- | --- |
| 镜像 image | 类/模板 | 只读分层文件系统，如 `python:3.12-slim`；用 tag 指定版本 |
| 容器 container | 实例 | 镜像 + 可写层的运行进程；删除即丢可写层 |
| 卷 volume | 外接硬盘 | 宿主机管理的持久化目录，容器删了数据还在 |
| 挂载 bind mount | 软链接 | 把宿主机目录直连进容器，适合挂代码 |
| Dockerfile | 构建脚本 | 描述镜像怎么一层层构建 |
| registry | 应用商店 | Docker Hub / GHCR / 私有仓库，`pull`/`push` 的来源 |

一条记忆线：**Dockerfile → build → 镜像 → run → 容器；容器产出数据 → 存卷**。

<a id="commands"></a>
## 常用命令速查
| 命令 | 作用 |
| --- | --- |
| `docker pull python:3.12-slim` | 拉镜像 |
| `docker run -it --rm python:3.12-slim bash` | 交互式跑一个临时容器 |
| `docker ps` / `docker ps -a` | 看运行中 / 全部容器 |
| `docker images` | 看本地镜像 |
| `docker exec -it <名> bash` | 进入运行中的容器 |
| `docker logs -f <名>` | 跟踪容器日志 |
| `docker rm <容器>` / `docker rmi <镜像>` | 删容器 / 删镜像 |
| `docker build -t 名:tag .` | 从 Dockerfile 构建镜像 |
| `docker compose up -d` / `down` | 按 compose 文件起停一组服务 |
| `docker system df` / `docker system prune` | 看磁盘占用 / 清理无用镜像层 |

> 别用 `latest` tag 做可复现实验：它会被覆盖。固定 `python:3.12-slim`、`ros:humble-2024xxxx` 这样的具体版本。

<a id="first"></a>
## 跑第一个容器
```bash
# -i 交互 -t 终端 --rm 退出即删 --name 起名
docker run -it --rm --name py python:3.12-slim bash
python -c "import sys; print(sys.version)"
exit   # 容器随之消失

# 后台 + 端口映射 + 环境变量（JupyterLab 场景）
docker run -d --name jlab -p 8888:8888 -e JUPYTER_TOKEN=dsh \
  quay.io/jupyter/scipy-notebook:latest

# 退出码检查：容器里命令是否成功
docker run --rm python:3.12-slim python -c "print('ok')"
```

`-p 宿主端口:容器端口` 把容器服务映射到本机；AutoDL 上同样用「自定义服务」把端口暴露到 SSH 映射。

<a id="volume"></a>
## 数据持久化：卷与挂载
容器可写层随容器删除而消失，两类持久化：

| 方式 | 命令示例 | 适用 |
| --- | --- | --- |
| **命名卷**（Docker 管理） | `docker volume create hf-cache` → `run -v hf-cache:/root/.cache/huggingface` | 模型/数据集缓存，权限由 Docker 处理 |
| **绑定挂载**（直连宿主目录） | `run -v $PWD:/app -w /app` | 挂代码、notebook，改了立即生效 |

本项目最典型的用法——HF 缓存放卷、代码用挂载：

```bash
docker volume create hf-cache
docker run -it --rm \
  -v hf-cache:/root/.cache/huggingface \
  -e HF_ENDPOINT=https://hf-mirror.com \
  -v "$PWD":/app -w /app \
  python:3.12-slim bash
# 容器内下载一次模型，换容器不用重下
```

绑定挂载注意权限：容器内默认 root 写出的文件宿主上也是 root，团队目录可用 `-u $(id -u):$(id -g)` 映射用户。

<a id="dockerfile"></a>
## 写 Dockerfile
配套演示：[docker_demo](../demos/docker_demo/README.md)。最小可用模板（延续本项目的 uv 习惯）：

```dockerfile
FROM python:3.12-slim
WORKDIR /app
# 先装依赖：requirements 不变时命中缓存，改代码不重装
COPY requirements.txt .
RUN pip install --no-cache-dir -U uv \
 && uv pip install --system --no-cache -r requirements.txt
# 再拷代码
COPY hello_docker.py .
CMD ["python", "hello_docker.py"]
```

构建与调试：

```bash
docker build -t robotslearn-hello:0.1 .
docker run --rm robotslearn-hello:0.1
# 构建失败看哪一层：逐层执行，定位 COPY/RUN
docker run -it --rm robotslearn-hello:0.1 bash   # 进容器手排查
```

要点：

| 要点 | 原因 |
| --- | --- |
| `COPY requirements.txt` 在代码之前 | 依赖不变时利用层缓存，秒级重建 |
| `.dockerignore` 排除 `models/`、`.cache/`、数据集 | 避免把几个 GB 塞进镜像 |
| 一个容器一个主进程（`CMD`） | 容器随主进程退出而停止；多服务用 compose |
| `ENV` 写死镜像内环境变量，`docker run -e` 覆盖 | 镜像默认值 + 运行时可调 |
| 固定基础镜像版本，别用 `latest` | 可复现 |

容器里**不需要 conda**：镜像自带确定版本的 Python；uv 只用来装依赖（`uv pip install --system`）。

<a id="compose"></a>
## docker compose
多容器/带卷/带环境变量的服务用一份 `compose.yaml` 描述（见 [docker_demo/compose.yaml](../demos/docker_demo/compose.yaml)）：

```yaml
services:
  hello:
    build: .
    environment:
      - HF_ENDPOINT=https://hf-mirror.com
    volumes:
      - hf-cache:/root/.cache/huggingface
volumes:
  hf-cache:
```

```bash
docker compose up -d      # 后台构建并启动
docker compose logs -f    # 看日志
docker compose down       # 停止并清理（命名卷保留）
```

ROS 2 联调、训练服务 + TensorBoard 等多进程场景，compose 比一长串 `docker run` 可维护得多。

<a id="gpu"></a>
## GPU 与容器
容器里看不到 GPU 是默认行为；要让 PyTorch 在容器内用 CUDA，宿主机只需 **NVIDIA 驱动**，CUDA/cuDNN 由镜像提供（呼应 [08-驱动与CUDA配置](08-驱动与CUDA配置.md) 的分层关系）：

```bash
# 1) 宿主机装 NVIDIA Container Toolkit
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker

# 2) --gpus all 跑容器
docker run --rm --gpus all pytorch/pytorch:2.5.1-cuda12.4-cudnn9-runtime \
  python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"

# 3) 训练容器 + 数据盘挂载（AutoDL 场景）
docker run --gpus all -it --rm \
  -v hf-cache:/root/.cache/huggingface \
  -v /root/autodl-tmp:/data -w /data \
  pytorch/pytorch:2.5.1-cuda12.4-cudnn9-runtime bash
```

| 选项 | 说明 |
| --- | --- |
| `--gpus all` / `--gpus '"device=0"'` | 暴露全部 / 指定卡 |
| `runtime` 镜像 vs `devel` 镜像 | 推理/训练用 runtime（小）；要编译 CUDA 扩展用 devel |
| 显存不够 | `--shm-size=8g`（DataLoader 多进程）；减 batch |

compose 中对应 `deploy.resources.reservations.devices`（或 service 级 `gpus: all`，取决于版本）。

<a id="project"></a>
## 与本项目模块的结合
| 模块 | Docker 用法 |
| --- | --- |
| 03 计算机视觉 | CPU 调试直接 conda；复现实验把 YOLO 训练写成 Dockerfile + 卷存权重 |
| 04 ROS 与 MuJoCo | ROS 2 官方镜像 `ros:humble`；MuJoCo 无头渲染用 `-e MUJOCO_GL=egl`，无需显示 |
| 05 LeRobot 与 VLA | GPU 镜像 + `hf-cache` 卷；`docker compose` 同时起训练与 TensorBoard |
| 06 智能体开发 | 纯 Python，本机 conda 即可；对外交付时容器化保证版本一致 |

ROS 2 容器最小示例：

```bash
docker run -it --rm ros:humble ros2 run demo_nodes_cpp talker
# 需要 GUI（rviz）时：x11 挂载
docker run -it --rm -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix ros:humble
```

<a id="pitfalls"></a>
## 常见坑
| 现象 | 原因与解法 |
| --- | --- |
| `permission denied` 连接 Docker socket | 没 `usermod -aG docker`，重新登录 |
| 容器里写挂载目录的文件宿主上成 root | 用 `-u $(id -u):$(id -g)` 或命名卷 |
| 磁盘被吃满 | `docker system df` 查，`docker system prune -a` 清理悬空镜像/停止容器 |
| 每次重建都重装依赖 | requirements 拷贝步骤放在代码之前，命中层缓存 |
| 容器内 GPU 不可见 | 未装 nvidia-container-toolkit 或没加 `--gpus all` |
| MuJoCo/GUI 报 no display | 无头用 `MUJOCO_GL=egl`；可视化用 X11 挂载 |
| 镜像拉取超时 | 配 registry-mirrors；或用 AutoDL 学术加速/私有仓库 |
| `docker run` 后容器立刻退出 | 主进程结束即退出；交互程序加 `-it`，服务加 `-d` 且前台运行 |

<a id="checklist"></a>
## 检查清单
- [ ] `docker run hello-world` 成功
- [ ] 会用 `-it`、`--rm`、`-p`、`-e`、`-v` 跑容器
- [ ] 能解释镜像 / 容器 / 卷的区别
- [ ] 写过一个 Dockerfile，且改代码不触发依赖重装
- [ ] HF 缓存放命名卷，换容器不重下模型
- [ ] GPU 容器内 `torch.cuda.is_available()==True`
- [ ] 会用 `docker compose up/down` 起一组服务
- [ ] 会 `docker system prune` 清理磁盘
