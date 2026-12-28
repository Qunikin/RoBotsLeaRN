# YOLO + SAM + Depth 流水线

<a id="toc"></a>
## 目录
- [流程](#flow)
- [准备](#prepare)
- [运行](#run)
- [输出](#output)
- [下游](#next)
- [LingBot](#lingbot)

<a id="flow"></a>
## 流程
`YOLO 检测框 → SAM（框 prompt）→ Depth Anything V2 → 每个 mask 的 relative proximity → 三联图/数组`

<a id="prepare"></a>
## 准备
需要 3 份权重：
- 驾驶场景检测权重：[../autodriving_vr/weights/autodriving_yolo_best.pt](../autodriving_vr/weights/autodriving_yolo_best.pt)
- SAM：[facebook/sam-vit-base](https://huggingface.co/facebook/sam-vit-base)
- Depth：[depth-anything/Depth-Anything-V2-Small-hf](https://huggingface.co/depth-anything/Depth-Anything-V2-Small-hf)

```bash
export HF_ENDPOINT=https://hf-mirror.com
hf download facebook/sam-vit-base --local-dir models/sam-vit-base
hf download depth-anything/Depth-Anything-V2-Small-hf --local-dir models/Depth-Anything-V2-Small-hf
```

<a id="run"></a>
## 运行
```bash
cd 03-计算机视觉/demos/sam_depth_pipeline
python pipeline.py
# 等价 CLI 参数
python pipeline.py --weights ../autodriving_vr/weights/autodriving_yolo_best.pt \
  --conf 0.25 --max-boxes 80 --top-k 5
```

Jupyter 演示：[yolo_sam_depth.ipynb](yolo_sam_depth.ipynb)（已执行）。

<a id="output"></a>
## 输出
| 文件 | 内容 |
| --- | --- |
| [yolo_sam_depth.png](outputs/yolo_sam_depth.png) | 检测框 / SAM 掩码 / 深度三联图 |
| [results.json](outputs/results.json) | 候选表（框、置信度、mask 面积、SAM IoU、proximity） |
| [artifacts.npz](outputs/artifacts.npz) | 供下游使用：image_rgb、boxes、conf、masks、depth、sam_iou |

注意：`depth`/`proximity` 是相对逆深度，**越大通常越近**，不是米；顺序依赖具体模型/版本，使用前可视化确认。

<a id="next"></a>
## 下游
[../decision/decision_demo.ipynb](../decision/decision_demo.ipynb) 读取 `artifacts.npz` 与 `results.json`，做候选过滤、排序和抓取几何估计。

<a id="lingbot"></a>
## LingBot
[lingbot_map_demo.sh](lingbot_map_demo.sh) 是 GPU 环境可运行的 LingBot-Map 2.0 启动脚本（本次 CPU 环境未执行）。参考：[every-embodied 04](https://github.com/datawhalechina/every-embodied/tree/main/04-具身场景的计算机视觉、3D重建)。
