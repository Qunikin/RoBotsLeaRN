#!/usr/bin/env bash
# 流程：conda 创建环境 -> 在环境中安装/使用 uv -> uv 安装依赖 -> HF 下载模型。
# 用法：bash 01-开发环境/demos/scripts/uv_conda_hf_demo.sh
set -euo pipefail

cd "$(dirname "$0")/../../.."
ENV_NAME="${ENV_NAME:-robotslearn-env}"
CONDA_CHANNEL="${CONDA_CHANNEL:-conda-forge}"
HF_MODEL="${HF_MODEL:-hf-internal-testing/tiny-random-gpt2}"
LOCAL_DIR="${LOCAL_DIR:-models/hf-tiny-gpt2}"

command -v conda >/dev/null || { echo "conda not found"; exit 1; }
source "$(conda info --base)/etc/profile.d/conda.sh"

if ! conda env list | awk '{print $1}' | grep -qx "$ENV_NAME"; then
  conda create -n "$ENV_NAME" --override-channels -c "$CONDA_CHANNEL" python=3.12 -y
fi
conda activate "$ENV_NAME"
if [ -z "$CONDA_PREFIX" ]; then echo "conda activate failed"; exit 1; fi
PYTHON="$(command -v python)"
echo "python: $PYTHON"

# 环境由 conda 管理；uv 只负责装包。
if ! command -v uv >/dev/null; then
  "$PYTHON" -m pip install -U uv
fi
uv pip install --python "$PYTHON" -r 01-开发环境/requirements.txt
(cd 01-开发环境/demos/uv_editable_demo && uv pip install --python "$PYTHON" -e ".[test]")

"$PYTHON" -c "from robotslearn_demo import greet; print(greet('Embodied AI'))"
"$PYTHON" -m pytest -q 01-开发环境/demos/uv_editable_demo/tests

export HF_ENDPOINT="${HF_ENDPOINT:-https://hf-mirror.com}"
"$PYTHON" 01-开发环境/demos/scripts/hf_download_demo.py \
  --repo "$HF_MODEL" --local-dir "$LOCAL_DIR"
