# docker_demo：把一条 Python 命令容器化
# 构建：docker build -t robotslearn-hello:0.1 .
# 运行：docker run --rm robotslearn-hello:0.1
FROM python:3.12-slim

WORKDIR /app

# 依赖层在前：requirements 不变时改代码不重装（层缓存）
COPY requirements.txt .
RUN pip install --no-cache-dir -U uv \
 && uv pip install --system --no-cache -r requirements.txt

# 代码层在后
COPY hello_docker.py .

# 镜像默认值，运行时可用 -e 覆盖
ENV WHO=robotslearn
CMD ["python", "hello_docker.py"]
