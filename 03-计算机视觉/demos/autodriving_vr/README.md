# AutoDrivingVR：采集、标注、YOLO 训练与单场景决策树

<a id="toc"></a>
## 目录
- [平台与数据采集](#platform)
- [数据](#data)
- [训练](#train)
- [结果](#result)
- [推理](#predict)
- [决策树（最终任务）](#tree)
- [文件](#files)

<a id="platform"></a>
## 平台与数据采集
数据来自 **AutoDrivingVR** 便携版（项目根目录 `AutoDrivingVR.zip`，Windows）：

1. 解压整个文件夹后双击 `AutoDrivingVR.exe`，浏览器自动打开平台（详见 zip 内 README.txt）；
2. **数据采集**页：WASD 行驶，地图编辑放置路障/红绿灯/限速牌/行人/车，
   空格采集车顶相机图像（522×326）；
3. **标注**页：在采集图上画框（8 类调色板，支持自动 GT 辅助），导出 JSON
   像素标注 `[x1,y1,x2,y2,cls]`；
4. **模型开发/模型训练**页：配置并启动训练，实时曲线、断点与训练记录对比；
5. **场景题**页：提交一个 `Decision` 类，对行车跟随等六个场景评分
   （见 [decision_tree/README.md](decision_tree/README.md)）。

新采集的图放进本目录 `data/images/` + `data/annotations/`，重跑
[convert_to_yolo.py](convert_to_yolo.py) 即可进入训练集。

> 平台自带 500 张内置场景图（仿真渲染，522x326），本仓库直接使用；
> CPU 推理较慢（约 0.5~1.5 秒/帧），看仿真时可在模型下拉框切到"模拟检测"。

<a id="data"></a>
## 数据
| 项 | 值 |
| --- | --- |
| 根目录 | `data/`（images + annotations + project.json） |
| 类别 | 8 类：`roadblock`、`red/green/yellow_light`、`speed_limit_30/60`、`person`、`car` |
| 训练/验证 | 400 / 100 图，共 942 框（与平台内置划分一致） |
| 原始标注 | JSON 像素框；YOLO 格式由 `convert_to_yolo.py` 生成（归一化 `cx cy w h`） |
| 来源 | AutoDrivingVR 仿真平台 |

转换与检查：

```bash
python 03-计算机视觉/demos/autodriving_vr/convert_to_yolo.py   # 生成 dataset/ 与 autodriving_vr.yaml
python 03-计算机视觉/demos/autodriving_vr/check_dataset.py     # 配对/类别/框数统计
```

`dataset/` 是生成物（`.gitignore` 忽略），重建只需重跑转换脚本。

<a id="train"></a>
## 训练
```bash
# 快速冒烟：0.2 训练子集、2 epochs、320 输入
python 03-计算机视觉/demos/autodriving_vr/train.py \
  --model models/yolo26/yolo26n.pt --epochs 2 --imgsz 320 --batch 8 \
  --device cpu --fraction 0.2 --name autodriving_smoke

# 本仓库交付权重：60 epochs、416 输入、CPU
python 03-计算机视觉/demos/autodriving_vr/train.py \
  --model models/yolo26/yolo26n.pt --epochs 60 --imgsz 416 --batch 16 \
  --device cpu --name autodriving_yolo_cpu
```

- 正式训练：GPU、`--epochs 100+`、`--imgsz 640`；按显存调 `--batch`。
- 训练日志与曲线在 `runs/<name>/`；本目录的 `assets/` 保存交付用摘要图。
- 数据配置：[autodriving_vr.yaml](autodriving_vr.yaml)（由转换脚本生成）。

<a id="result"></a>
## 结果
交付权重：[weights/autodriving_yolo_best.pt](weights/autodriving_yolo_best.pt)（由上述 CPU 配置训练）。

![训练曲线](assets/train_results.png)

验证输出样例：

![验证样例](assets/val_pred.jpg)

指标摘要（见 `assets/metrics.json`）：

```text
precision: 0.888    recall: 0.953
mAP@50:   0.947     mAP@50-95: 0.799
最佳 epoch: 41（共 60）
验证集:   100 张图 / 180 个框
```

<a id="predict"></a>
## 推理
```bash
python 03-计算机视觉/demos/autodriving_vr/predict.py \
  --weights 03-计算机视觉/demos/autodriving_vr/weights/autodriving_yolo_best.pt \
  --source 03-计算机视觉/demos/autodriving_vr/data/images \
  --limit 4
```

输出图片保存在 `outputs/predictions/`；`--json` 额外输出平台格式的
检测结果（`bboxes/scores/labels/det_labels`），可直接喂给决策树。

<a id="tree"></a>
## 决策树（最终任务）
**一个场景一棵决策树**（行车跟随、超车、等红绿灯、礼让行人、限速、路障绕行），
行车跟作为示例场景带完整物理仿真演示：

```bash
cd 03-计算机视觉/demos/autodriving_vr/decision_tree
python demo_follow.py       # 示例：行车跟随仿真（前车走走停停 + 变道让开）
python demo_scenarios.py    # 其余五个场景的对应场景代码
python -m pytest -q         # 全部场景树的单元测试
```

任务说明、平台接口与各场景阈值见 [decision_tree/README.md](decision_tree/README.md)。

<a id="files"></a>
## 文件
| 文件/目录 | 作用 |
| --- | --- |
| [convert_to_yolo.py](convert_to_yolo.py) | 平台 JSON 标注 → YOLO 数据集 |
| [check_dataset.py](check_dataset.py) | 数据配对/类别/框数统计 |
| [train.py](train.py) | 训练入口（Ultralytics YOLO） |
| [predict.py](predict.py) | 单图/目录推理，`--json` 输出平台格式检测 |
| [data/](data/) | 平台内置 500 图 + JSON 标注 + project.json |
| [dataset/](dataset/) | 转换产物（gitignore，重跑脚本生成） |
| [decision_tree/](decision_tree/) | 六个单场景决策树 + 示例演示 + 测试 |
| [weights/](weights/) | 交付权重 |
| [assets/](assets/) | 训练曲线、验证图、指标 |
