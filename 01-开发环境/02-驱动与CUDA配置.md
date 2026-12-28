# 驱动与 CUDA 配置
| 名称              | 例子                      | 作用                                        |
| ----------------- | ------------------------- | ------------------------------------------- |
| [NVIDIA 驱动](https://www.nvidia.cn/drivers/)       | `nvidia-smi` 显示的版本 | 操作系统与 GPU 的桥梁   |
| [CUDA Toolkit](https://developer.nvidia.com/cuda-toolkit-archive)      | `nvcc -V`     | 编译器/库| 
| PyTorch CUDA  | `torch-...+cu128`   | 运行模型主要靠它         |

**`nvidia-smi` 里的 "CUDA Version" 是驱动最高支持的 CUDA 版本**

在终端输入以下命令一键检查：
```bash
nvidia-smi
nvcc -V
python - <<'PY'
import torch
print(torch.__version__, torch.version.cuda, torch.cuda.is_available())
if torch.cuda.is_available():
    print(torch.cuda.get_device_name(0), torch.cuda.get_device_capability(0))
PY
```

