#!/usr/bin/env python3
"""一键检查 NVIDIA 驱动、CUDA Toolkit 与 PyTorch 的 CUDA 状态。"""
import platform
import shutil
import subprocess
import sys


def run(cmd: list[str]) -> str:
    if shutil.which(cmd[0]) is None:
        return f"{cmd[0]}: not found"
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return (proc.stdout + proc.stderr).strip()


def main() -> None:
    print("== system ==")
    print(platform.platform(), f"python={sys.version.split()[0]}")
    print("== nvidia-smi ==")
    print(run(["nvidia-smi"]))
    print("== nvcc ==")
    print(run(["nvcc", "--version"]))
    try:
        import torch

        print("== torch ==")
        print("torch:", torch.__version__, "cuda:", torch.version.cuda)
        print("cuda available:", torch.cuda.is_available())
        if torch.cuda.is_available():
            print("device:", torch.cuda.get_device_name(0))
            print("capability:", torch.cuda.get_device_capability(0))
            print("cudnn:", torch.backends.cudnn.version())
    except ImportError:
        print("torch: not installed")


if __name__ == "__main__":
    main()
