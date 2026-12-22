# 抓取决策演示

<a id="toc"></a>
## 目录
- [规则](#rules)
- [运行](#run)
- [输出](#output)
- [限制](#limit)

<a id="rules"></a>
## 规则
1. 过滤：SAM IoU、mask 面积、长宽比、中心离边界的距离
2. 排序：`proximity` 越大越近；同分时看 SAM IoU
3. 几何：mask PCA → 中心、长轴/短轴、长轴 yaw；夹爪张开方向 = 短轴方向

<a id="run"></a>
## 运行
先完成 [sam_depth_pipeline](../sam_depth_pipeline/README.md)，得到 `artifacts.npz` 与 `results.json`：

```bash
cd 02-计算机视觉/demos/decision
python decision.py
python -m pytest -q
```

Notebook：[decision_demo.ipynb](decision_demo.ipynb)（已执行）。

<a id="output"></a>
## 输出
| 文件 | 内容 |
| --- | --- |
| [outputs/decision.json](outputs/decision.json) | 选中目标与抓取几何 |
| [outputs/grasp_target.png](outputs/grasp_target.png) | 目标 mask、长短轴、夹爪示意图 |

<a id="limit"></a>
## 限制
- 只用了 2D mask PCA，没有表面法向、抓取力闭合、碰撞/可达性检查。
- 相对深度不能直接当米；3D 抓取需要相机内参 + 米制深度/尺度对齐 + 手眼标定。
- `decision.py` 的 `backproject` 只演示公式，Notebook 中的参数是假设值。
