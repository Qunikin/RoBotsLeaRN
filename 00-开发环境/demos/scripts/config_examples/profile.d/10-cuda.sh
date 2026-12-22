#!/usr/bin/env sh
# 安装位置：/etc/profile.d/10-cuda.sh
# 适用于所有用户；个人机器不要随意改系统 CUDA 路径。
# 生效：source /etc/profile.d/10-cuda.sh（或重新登录）

if [ -d /usr/local/cuda ]; then
  export CUDA_HOME="/usr/local/cuda"
  export PATH="$CUDA_HOME/bin:$PATH"
  export LD_LIBRARY_PATH="$CUDA_HOME/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
fi
