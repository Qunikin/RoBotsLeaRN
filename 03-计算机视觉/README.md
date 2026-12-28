# 03 计算机视觉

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
| [autodriving_vr](demos/autodriving_vr/README.md) | AutoDrivingVR 采集/标注 → YOLO26n 训练/推理；单场景决策树（行车跟随为示例） |
| [sam_depth_pipeline](demos/sam_depth_pipeline/README.md) | YOLO → SAM → 深度三联图，含 LingBot 启动脚本 |
| [decision](demos/decision/README.md) | 从掩码与深度选目标、算抓取朝向/宽度 |

![行车跟随演示](demos/autodriving_vr/decision_tree/assets/follow_demo.png)

<a id="dataset"></a>
## 数据集
| 项 | 值 |
| --- | --- |
| 路径 | `demos/autodriving_vr/data/`（内置 500 张，平台可继续采集） |
| 类别 | 8 类：`roadblock` / 三色灯 / 两档限速牌 / `person` / `car` |
| 训练/验证 | 400 / 100 张图，共 942 框 |
| 原始标注 | 平台 JSON：`[x1, y1, x2, y2, class_id]`（像素） |
| YOLO 格式 | 由 [convert_to_yolo.py](demos/autodriving_vr/convert_to_yolo.py) 生成 `class cx cy w h`（归一化） |
| 来源 | AutoDrivingVR 仿真平台（便携版 zip 在项目根） |

<a id="quickstart"></a>
## 快速开始
命令默认在项目根目录执行：

```bash
conda create -n embodied-cv -c conda-forge python=3.12 -y
conda activate embodied-cv
python -m pip install -U uv
# 无 GPU 时用 CPU 轮子；有 GPU 时换成 PyTorch 官网的 cuXXX 命令
uv pip install --python "$CONDA_PREFIX/bin/python" torch torchvision --index-url https://download.pytorch.org/whl/cpu
uv pip install --python "$CONDA_PREFIX/bin/python" -r 03-计算机视觉/requirements.txt

# AutoDrivingVR：转换标注 -> 训练 -> 推理 -> 决策树演示
python 03-计算机视觉/demos/autodriving_vr/convert_to_yolo.py
python 03-计算机视觉/demos/autodriving_vr/train.py --model models/yolo26/yolo26n.pt --epochs 60 --imgsz 416 --batch 16 --device cpu --name autodriving_yolo_cpu
python 03-计算机视觉/demos/autodriving_vr/predict.py --weights 03-计算机视觉/demos/autodriving_vr/weights/autodriving_yolo_best.pt --limit 4
python 03-计算机视觉/demos/autodriving_vr/decision_tree/demo_follow.py
cd 03-计算机视觉/demos/sam_depth_pipeline && python pipeline.py
cd ../decision && python -m pytest -q
```

本仓库 CPU 训练结果见 [autodriving_vr README](demos/autodriving_vr/README.md)。完整 640 分辨率/更长训练建议用 GPU。

<a id="models"></a>
## 模型下载
```bash
export HF_ENDPOINT=https://hf-mirror.com
hf download Ultralytics/YOLO26 yolo26n.pt --local-dir models/yolo26
hf download facebook/sam-vit-base --local-dir models/sam-vit-base
hf download depth-anything/Depth-Anything-V2-Small-hf --local-dir models/Depth-Anything-V2-Small-hf
```

- 仓库内已带 CPU 训练的 `autodriving_yolo_best.pt`（约 5 MB，见 autodriving_vr/weights/）。
- SAM/Depth 权重约 460 MB，已被 `.gitignore` 忽略，需要本地下载。
