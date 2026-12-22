#!/usr/bin/env bash
# 在 smolvla 环境中训练 LIBERO（需要 NVIDIA GPU）
# 冒烟：STEPS=1000 BATCH_SIZE=8 bash train.sh
# 默认 200000 步参考 every-embodied 06；按显存/时间调整。
set -eo pipefail

if [ -z "$STEPS" ]; then STEPS=200000; fi
if [ -z "$BATCH_SIZE" ]; then BATCH_SIZE=64; fi
if [ -z "$OUTPUT_DIR" ]; then OUTPUT_DIR=/root/autodl-tmp/smolvla-libero; fi
if [ -z "$HF_ENDPOINT" ]; then export HF_ENDPOINT=https://hf-mirror.com; fi
if [ -z "$HF_HOME" ]; then export HF_HOME=/root/autodl-tmp/hf; fi
export TOKENIZERS_PARALLELISM=false

if ! command -v nvidia-smi >/dev/null || ! nvidia-smi >/dev/null 2>&1; then
  echo "没有可用 NVIDIA GPU，停止。"; exit 1
fi

source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate smolvla
if [ -z "$CONDA_PREFIX" ]; then echo "conda activate failed"; exit 1; fi
mkdir -p "$OUTPUT_DIR"

lerobot-train \
  --dataset.repo_id=lerobot/libero \
  --policy.path=lerobot/smolvla_base \
  --policy.device=cuda \
  --policy.dtype=bfloat16 \
  --policy.chunk_size=50 \
  --policy.n_action_steps=10 \
  --batch_size="$BATCH_SIZE" \
  --steps="$STEPS" \
  --save_freq=10000 \
  --output_dir="$OUTPUT_DIR" \
  --job_name=smolvla_libero
