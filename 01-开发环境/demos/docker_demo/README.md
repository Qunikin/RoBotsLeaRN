# docker_demo

把「装依赖 → 跑一个 Python 脚本」整个环境打进镜像，配套 [09-Docker使用教程](../../理论/09-Docker使用教程.md)。

## 内容

| 文件 | 说明 |
| --- | --- |
| `Dockerfile` | python:3.12-slim + uv 装依赖；依赖层在前利用缓存 |
| `requirements.txt` | 仅 numpy，构建快 |
| `hello_docker.py` | 容器自检：Python 版本、依赖、环境变量 |
| `compose.yaml` | 服务 + 命名卷（HF 缓存）+ 可选 GPU |

## 快速开始

```bash
cd 01-开发环境/demos/docker_demo

# 1) 构建镜像（首次约 1-2 分钟）
docker build -t robotslearn-hello:0.1 .

# 2) 运行：应打印 python/numpy 版本
docker run --rm robotslearn-hello:0.1

# 3) 运行时覆盖环境变量
docker run --rm -e WHO=roboy robotslearn-hello:0.1

# 4) 用 compose 起服务（会创建 hf-cache 命名卷）
docker compose up --build
docker compose down

# 5) 进容器排查
docker run -it --rm robotslearn-hello:0.1 bash
```

## 层缓存实验

1. 改 `hello_docker.py` 最后一行 → `docker build ...` 只重跑最后两层，秒级完成。
2. 改 `requirements.txt` 加一行 → 依赖层重建，回到分钟级。
这正是教程里「依赖拷贝放代码之前」的原因。

## 去哪扩展

- GPU 训练容器：基础镜像换 `pytorch/pytorch:<版本>-cuda<cudnn>-runtime`，加 `--gpus all`。
- ROS 2：基础镜像换 `ros:humble`，见 [04 ROS 与 MuJoCo](../../../04-ROS与MuJoCo/README.md)。
- 把 03 模块的 YOLO 训练写成 Dockerfile：代码挂载 `-v "$PWD":/app`，权重输出到命名卷。
