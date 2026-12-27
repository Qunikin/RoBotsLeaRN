"""容器自检脚本：验证 Python 版本、依赖与镜像内环境变量。

本地直接运行：python hello_docker.py（报告"宿主机"）
容器内运行：  docker run --rm robotslearn-hello:0.1（报告"容器"）
"""

import os
import platform
import sys

import numpy as np


def running_in_container() -> bool:
    return os.path.exists("/.dockerenv")


def main() -> None:
    who = os.environ.get("WHO", "unknown")
    where = "容器" if running_in_container() else "宿主机"
    print(f"hello from {who}")
    print(f"where   : {where}")
    print(f"python  : {sys.version.split()[0]} ({platform.machine()})")
    print(f"system  : {platform.platform()}")
    print(f"numpy   : {np.__version__}")
    print("自检通过：当前 Python 环境工作正常")


if __name__ == "__main__":
    main()
