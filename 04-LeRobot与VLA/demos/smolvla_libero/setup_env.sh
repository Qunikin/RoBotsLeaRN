#!/usr/bin/env bash
# 当前官方路径：conda 建环境 + uv 装 LeRobot（Python 3.12，lerobot>=0.7）
# 用法：bash setup_env.sh [环境名]
set -eo pipefail

ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
ENV_NAME="smolvla"
if [ -n "$1" ]; then ENV_NAME="$1"; fi

command -v conda >/dev/null || { echo "conda not found"; exit 1; }
source "$(conda info --base)/etc/profile.d/conda.sh"
if ! conda env list | awk '{print $1}' | grep -qx "$ENV_NAME"; then
  conda create -n "$ENV_NAME" -c conda-forge python=3.12 -y
fi
conda activate "$ENV_NAME"
if [ -z "$CONDA_PREFIX" ]; then
  echo "conda activate failed"; exit 1
fi
PYTHON="$(command -v python)"
if [ -z "$HF_ENDPOINT" ]; then
  export HF_ENDPOINT=https://hf-mirror.com
fi

command -v uv >/dev/null || "$PYTHON" -m pip install -U uv
uv pip install --python "$PYTHON" "lerobot[smolvla,libero,training,evaluation]>=0.7"
"$PYTHON" -c "import torch, importlib.metadata as m; print('lerobot', m.version('lerobot'), 'torch', torch.__version__, 'cuda', torch.cuda.is_available())"
echo "environment ready: $ENV_NAME"
echo "训练前先运行：source \"$(conda info --base)/etc/profile.d/conda.sh\" && conda activate $ENV_NAME"
