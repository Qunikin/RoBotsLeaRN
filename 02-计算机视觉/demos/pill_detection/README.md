# 药片检测：YOLO 训练与推理

<a id="toc"></a>
## 目录
- [数据](#data)
- [训练](#train)
- [结果](#result)
- [推理](#predict)
- [文件](#files)

<a id="data"></a>
## 数据
| 项 | 值 |
| --- | --- |
| 根目录 | `medical-pills/` |
| 类别 | `0: pill` |
| 训练/验证 | 395 / 112 图，共 5594 框 |
| 标签 | YOLO `cx cy w h`，归一化 |
| 来源 | Ultralytics medical-pills（AGPL-3.0 数据集） |

先检查配对与分布：

```bash
python 02-计算机视觉/demos/pill_detection/check_dataset.py
```

<a id="train"></a>
## 训练
```bash
# 快速冒烟：0.2 训练子集、2 epochs、320 输入
python 02-计算机视觉/demos/pill_detection/train.py \
  --model models/yolo26/yolo26n.pt --epochs 2 --imgsz 320 --batch 8 \
  --device cpu --fraction 0.2 --name pill_smoke

# 本仓库交付权重：40 epochs、416 输入、CPU
python 02-计算机视觉/demos/pill_detection/train.py \
  --model models/yolo26/yolo26n.pt --epochs 40 --imgsz 416 --batch 16 \
  --device cpu --name pill_yolo_cpu
```

- 正式训练：GPU、`--epochs 50~100`、`--device 0`；按显存调 `--batch`/`--imgsz`。
- 训练日志与曲线在 `runs/<name>/`；本目录的 `assets/` 保存了交付用摘要图。
- 数据配置：[medical-pills/pill-local.yaml](medical-pills/pill-local.yaml)。

<a id="result"></a>
## 结果
交付权重：[weights/pill_yolo26n_best.pt](weights/pill_yolo26n_best.pt)（由上述 CPU 配置训练）。

![训练曲线](assets/train_results.png)

验证输出样例：

![验证样例](assets/val_pred.jpg)

指标摘要（见 `assets/metrics.json`）：

```text
precision: 0.980    recall: 0.989
mAP@50:   0.988    mAP@50-95: 0.842
验证集:   112 张图 / 890 个框
```

<a id="predict"></a>
## 推理
```bash
python 02-计算机视觉/demos/pill_detection/predict.py \
  --weights 02-计算机视觉/demos/pill_detection/weights/pill_yolo26n_best.pt \
  --source 02-计算机视觉/demos/pill_detection/medical-pills/images/val \
  --limit 4
```

输出在图底部打印每张图的框数与最大置信度，图片保存在 `outputs/predictions/`。

<a id="files"></a>
## 文件
| 文件 | 作用 |
| --- | --- |
| [train.py](train.py) | 训练入口（Ultralytics YOLO） |
| [predict.py](predict.py) | 单图/目录推理并保存标注图 |
| [check_dataset.py](check_dataset.py) | 数据配对/类别/框数统计 |
| [medical-pills/](medical-pills/) | 数据集 |
| [weights/](weights/) | 交付权重（约 5.2 MB） |
| [assets/](assets/) | 训练曲线、验证图、指标 |
