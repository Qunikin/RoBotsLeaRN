#!/usr/bin/env bash
# LingBot-Map 2.0 streaming 3D reconstruction demo（需要 CUDA GPU + 显卡驱动）
# 用法：IMAGES=/path/to/rgb_frames bash lingbot_map_demo.sh
# 可选环境变量：ENV_NAME、REPO_DIR、OUT_DIR、HF_ENDPOINT
set -eo pipefail

ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
if [ -z "$ENV_NAME" ]; then ENV_NAME=lingbot-map2; fi
if [ -z "$REPO_DIR" ]; then REPO_DIR="$ROOT/external/lingbot-map-v2"; fi
if [ -z "$OUT_DIR" ]; then OUT_DIR="$ROOT/external/lingbot-map2-output"; fi
if [ -z "$HF_ENDPOINT" ]; then HF_ENDPOINT=https://hf-mirror.com; fi

if [ -z "$IMAGES" ]; then
  echo "需要 IMAGES 指向连续 RGB 帧目录；例如：IMAGES=/data/room_frames bash $0"
  exit 1
fi
if ! command -v nvidia-smi >/dev/null || ! nvidia-smi >/dev/null 2>&1; then
  echo "没有可用 NVIDIA GPU，停止。也可直接用在线 demo：https://huggingface.co/spaces/robbyant/lingbot-v2-space"
  exit 1
fi

eval "$(conda shell.bash hook)"
if ! conda env list | awk '{print $1}' | grep -qx "$ENV_NAME"; then
  conda create -n "$ENV_NAME" -c conda-forge python=3.11 -y
fi
conda activate "$ENV_NAME"
if [ -z "$CONDA_PREFIX" ]; then echo "conda activate failed"; exit 1; fi
PYTHON="$(command -v python)"
export HF_ENDPOINT

command -v uv >/dev/null || "$PYTHON" -m pip install -U uv
# 官方 v2 README 推荐 PyTorch 2.8.0 + CUDA 12.8
uv pip install --python "$PYTHON" torch==2.8.0 --index-url https://download.pytorch.org/whl/cu128
if [ ! -d "$REPO_DIR/.git" ]; then
  git clone --depth 1 https://github.com/Robbyant/lingbot-map-v2.git "$REPO_DIR"
fi
(cd "$REPO_DIR" && uv pip install --python "$PYTHON" -e ".[vis]")

mkdir -p "$OUT_DIR"
cd "$REPO_DIR"
"$PYTHON" infer.py --images "$IMAGES" --output "$OUT_DIR"
echo "完成：$OUT_DIR"
echo "交互式查看按官方 README 的 demo.py 继续。"
