#!/usr/bin/env python3
"""演示：从 Hugging Face（或镜像）下载模型，并可选加载生成。

先按 01-开发环境/理论/01-Python虚拟环境.md 用 conda 建环境，
再用 uv 安装 01-开发环境/requirements.txt 中的依赖。
"""
import argparse
import os
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default="hf-internal-testing/tiny-random-gpt2", help="模型仓库 id")
    parser.add_argument("--local-dir", default="models/hf-tiny-gpt2", help="本地保存目录")
    parser.add_argument("--endpoint", default=None, help="HF 镜像，例如 https://hf-mirror.com")
    parser.add_argument("--no-generate", action="store_true", help="只下载，不加载模型")
    args = parser.parse_args()

    if args.endpoint:
        os.environ["HF_ENDPOINT"] = args.endpoint
    os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

    from huggingface_hub import snapshot_download

    local_dir = Path(args.local_dir).expanduser().resolve()
    local_dir.mkdir(parents=True, exist_ok=True)
    path = snapshot_download(repo_id=args.repo, local_dir=str(local_dir))
    files = sorted(p.name for p in Path(path).iterdir())
    print(f"HF_ENDPOINT={os.environ.get('HF_ENDPOINT')}")
    print(f"snapshot: {path}")
    print(f"files: {', '.join(files)}")

    if args.no_generate:
        return
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError as exc:
        print(f"跳过加载：{exc}")
        return

    tokenizer = AutoTokenizer.from_pretrained(str(local_dir))
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(str(local_dir))
    model.eval()
    inputs = tokenizer("Hello, robot", return_tensors="pt")
    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_new_tokens=20,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id,
        )
    print("generated:", tokenizer.decode(output[0], skip_special_tokens=True))


if __name__ == "__main__":
    main()
