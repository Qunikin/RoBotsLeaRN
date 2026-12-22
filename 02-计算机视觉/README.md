# 02 计算机视觉

<a id="toc"></a>
## 目录
- [文档](#docs)
- [演示](#demos)
- [数据集](#dataset)
- [快速开始](#quickstart)
- [模型下载](#models)

<a id="docs"></a>
## 文档
| 文档 | 内容 |
| --- | --- |
| [01-视觉基础与工具](理论/01-视觉基础与工具.md) | 图像数组、BBox、IoU、NMS、OpenCV/PIL |
| [02-CNN与ViT](理论/02-CNN与ViT.md) | 卷积、CNN、ViT、视觉骨干选型 |
| [03-GNN与点云](理论/03-GNN与点云.md) | 图消息传递、点云、PointNet/PointNet++ |
| [04-目标检测与YOLO](理论/04-目标检测与YOLO.md) | 检测框架、YOLO 结构/损失/指标/训练 |
| [05-分割与SAM](理论/05-分割与SAM.md) | 语义/实例分割、SAM、SAM2、提示 |
| [06-深度估计](理论/06-深度估计.md) | 单目/双目、相对深度、反投影、指标 |
| [07-三维重建与LingBot](理论/07-三维重建与LingBot.md) | 点云/3DGS、流式重建、LingBot-Map |
| [08-从检测到抓取决策](理论/08-从检测到抓取决策.md) | 检测→分割→深度→候选排序→抓取几何 |

<a id="demos"></a>
## 演示
| 演示 | 说明 |
| --- | --- |
| [cv_basics](demos/cv_basics/cv_basics.ipynb) | OpenCV 基础 Jupyter，读图/画框/张量/IoU/NMS |
| [pill_detection](demos/pill_detection/README.md) | 药片检测数据集、YOLO26n 训练与推理 |
| [sam_depth_pipeline](demos/sam_depth_pipeline/README.md) | YOLO → SAM → 深度三联图，含 LingBot 启动脚本 |
| [decision](demos/decision/README.md) | 从掩码与深度选目标、算抓取朝向/宽度 |

![YOLO + SAM + Depth](demos/sam_depth_pipeline/outputs/yolo_sam_depth.png)

<a id="dataset"></a>
## 数据集
| 项 | 值 |
| --- | --- |
| 路径 | `demos/pill_detection/medical-pills/`（原始 zip 在项目根） |
| 类别 | 1 类：`pill` |
| 训练/验证 | 395 / 112 张图 |
| 标注框 | 5594 个（train 4704 + val 890） |
| 格式 | YOLO txt：`class cx cy w h`（归一化） |
| 来源 | [Ultralytics medical-pills](https://docs.ultralytics.com/datasets/detect/medical-pills) |

<a id="quickstart"></a>
## 快速开始
命令默认在项目根目录执行：

```bash
conda create -n embodied-cv -c conda-forge python=3.12 -y
conda activate embodied-cv
python -m pip install -U uv
# 无 GPU 时用 CPU 轮子；有 GPU 时换成 PyTorch 官网的 cuXXX 命令
uv pip install --python "$CONDA_PREFIX/bin/python" torch torchvision --index-url https://download.pytorch.org/whl/cpu
uv pip install --python "$CONDA_PREFIX/bin/python" -r 02-计算机视觉/requirements.txt

python 02-计算机视觉/demos/pill_detection/train.py --model models/yolo26/yolo26n.pt --epochs 40 --imgsz 416 --batch 16 --device cpu --name pill_yolo_cpu
python 02-计算机视觉/demos/pill_detection/predict.py --weights 02-计算机视觉/demos/pill_detection/weights/pill_yolo26n_best.pt --limit 4
cd 02-计算机视觉/demos/sam_depth_pipeline && python pipeline.py
cd ../decision && python -m pytest -q
```

本仓库 CPU 训练结果（40 epochs，imgsz 416）：precision 0.980、recall 0.989、mAP50 0.988、mAP50-95 0.842。完整 640 分辨率/更长训练建议用 GPU。

<a id="models"></a>
## 模型下载
```bash
export HF_ENDPOINT=https://hf-mirror.com
hf download Ultralytics/YOLO26 yolo26n.pt --local-dir models/yolo26
hf download facebook/sam-vit-base --local-dir models/sam-vit-base
hf download depth-anything/Depth-Anything-V2-Small-hf --local-dir models/Depth-Anything-V2-Small-hf
```

- 仓库内已带 CPU 训练的 `pill_yolo26n_best.pt`（约 5.2 MB）。
- SAM/Depth 权重约 460 MB，已被 `.gitignore` 忽略，需要本地下载。
