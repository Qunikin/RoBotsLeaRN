# 目标检测与 YOLO

<a id="toc"></a>
## 目录
- [检测任务](#task)
- [YOLO 结构](#arch)
- [损失与标签分配](#loss)
- [评测指标](#metrics)
- [数据集与训练](#train)
- [本仓库结果](#result)
- [演示](#demo)

![YOLO 流程](../assets/yolo-pipeline.svg)

<a id="task"></a>
## 检测任务
| 框架 | 流程 | 特点 |
| --- | --- | --- |
| 两阶段 | 候选区域 → 分类/回归 | 精度高、速度较慢 |
| 单阶段 | 一次前向直接出框 | 实时，YOLO 属于此类 |

输出：每个目标的类别、置信度、边界框；后处理常用 conf 阈值 + NMS。

<a id="arch"></a>
## YOLO 结构
- **Backbone**：提取多尺度特征（CNN/ViT）。
- **Neck**：FPN/PAN 融合浅层细节与深层语义。
- **Head**：在每个尺度预测中心/框 + 类别 + 置信度。
- YOLOv8 起默认 anchor-free；不同版本在标签分配、损失、是否 NMS 上迭代。

<a id="loss"></a>
## 损失与标签分配
| 项 | 作用 |
| --- | --- |
| box loss | 框位置回归（IoU/DFL 等） |
| cls loss | 类别预测 |
| dfl loss | 边框分布建模（v8+ 常见） |
| 标签分配 | 决定哪个预测框负责哪个 GT |
| 数据增强 | mosaic、缩放、翻转、颜色扰动 |

训练时对每个 GT 分配正样本；推理时对大量候选做阈值和 NMS。

<a id="metrics"></a>
## 评测指标
| 指标 | 含义 |
| --- | --- |
| Precision | 检出的框里有多少是对的 |
| Recall | 真实框里有多少被找到 |
| AP@50 | IoU≥0.5 时各类别 AP 的平均 |
| mAP@50-95 | IoU 从 0.5 到 0.95 多阈值平均，更严格 |
| latency/FPS | 推理速度，部署关键 |

<a id="train"></a>
## 数据集与训练
本仓库使用 AutoDrivingVR 仿真采集的自动驾驶场景数据：

```text
images/train: 400    labels/train: 400    框: 762
images/val:   100    labels/val:   100    框: 180
类别: 8 -> roadblock/red_light/green_light/yellow_light/
        speed_limit_30/speed_limit_60/person/car
格式: class cx cy w h (归一化为 [0,1])
```

原始标注是平台导出的 JSON 像素框 `[x1, y1, x2, y2, class_id]`，先用 [convert_to_yolo.py](../demos/autodriving_vr/convert_to_yolo.py) 转成上面的 YOLO 布局；训练配置：[autodriving_vr.yaml](../demos/autodriving_vr/autodriving_vr.yaml) 不写 `path`，默认以 yaml 所在目录为数据根。

```bash
# 从项目根目录
python 03-计算机视觉/demos/autodriving_vr/convert_to_yolo.py
python 03-计算机视觉/demos/autodriving_vr/train.py \
  --model models/yolo26/yolo26n.pt --epochs 60 --imgsz 416 --batch 16 --device cpu
python 03-计算机视觉/demos/autodriving_vr/predict.py \
  --weights 03-计算机视觉/demos/autodriving_vr/weights/autodriving_yolo_best.pt --limit 4
```

- 想更快只做冒烟：加 `--fraction 0.2 --epochs 2 --imgsz 320`。
- 正式训练建议 GPU + `imgsz 640` + 更多 epochs；本仓库 CPU 演示是为了先跑通全链路，不追求 SOTA。
- 新增图片：用项目根的 AutoDrivingVR.zip 便携版采集/标注（见 autodriving_vr README），导出的 JSON 放进 `data/` 后重跑转换即可。
- 权重默认从 HF/Ultralytics 下载；国内可在 [README](../README.md) 找镜像下载命令。

<a id="result"></a>
## 本仓库结果
CPU 训练（60 epochs，imgsz 416，batch 16）的 best 权重（epoch 41）在验证集上 precision 0.888、recall 0.953、mAP50 0.947、mAP50-95 0.799，已保存为 [autodriving_yolo_best.pt](../demos/autodriving_vr/weights/autodriving_yolo_best.pt)。训练曲线/验证样例：

![训练曲线](../demos/autodriving_vr/assets/train_results.png)

（完整指标见 [assets/metrics.json](../demos/autodriving_vr/assets/metrics.json)，数据检查见 [check_dataset.py](../demos/autodriving_vr/check_dataset.py)。）

<a id="demo"></a>
## 演示
- [autodriving_vr](../demos/autodriving_vr/README.md)：数据转换、训练、推理、行车跟随决策树（最终任务）。
- [sam_depth_pipeline](../demos/sam_depth_pipeline/README.md)：用检测框继续做分割和深度。
