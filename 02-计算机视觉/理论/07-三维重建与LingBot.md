# 三维重建与 LingBot

<a id="toc"></a>
## 目录
- [三维表示](#rep)
- [重建流程](#flow)
- [LingBot-Map](#lingbot)
- [运行条件与用法](#run)
- [演示与延伸](#demo)

![LingBot-Map 点云关键帧（来源：every-embodied 04）](../assets/lingbot-map-contact.jpg)

<a id="rep"></a>
## 三维表示
| 表示 | 优点 | 局限 |
| --- | --- | --- |
| 点云 | 直接、易可视化、几何明确 | 无表面/纹理，量大 |
| 体素 | 规则网格，便于卷积 | 分辨率与内存矛盾 |
| Mesh | 有表面，适合仿真/渲染 | 重建拓扑难 |
| NeRF | 视角合成质量高 | 训练/渲染慢 |
| 3DGS | 渲染快、质量好 | 需优化，显存/数据量大 |

<a id="flow"></a>
## 重建流程
连续视频帧 → 特征提取/时序聚合 → 相机位姿 + 深度 + 内参 → 点云/场景 → 渲染/导航输入。

| 对比 | 离线重建 | 流式重建 |
| --- | --- | --- |
| 输入 | 全部视频 | 边来帧边处理 |
| 延迟 | 高 | 低 |
| 漂移 | 可用全局优化缓解 | 需要记忆/闭环 |
| 用途 | 3DGS、离线地图 | SLAM、机器人实时感知 |

<a id="lingbot"></a>
## LingBot-Map
- 官方定位：**Geometric Context Transformer for Streaming 3D Reconstruction**，前馈流式 3D 重建基础模型。
- 输出：相机位姿、内参、深度/置信度、点云/渲染结果。
- V1 强调流式 KV cache 推理；2.0 v2 进一步降低长轨迹漂移，并支持在线流式 API。
- 不是离线完整 3DGS 训练管线；可作为导航/检查/建图前端的几何输入。
- 适用：手持相机/机载相机环绕走廊、房间、室外场景；需要连续视频和足够视差。

<a id="run"></a>
## 运行条件与用法
| 项 | 要求 |
| --- | --- |
| GPU | 需要 CUDA GPU；v2 要求 BF16 支持 |
| 环境 | 独立 conda 环境，PyTorch 2.8+cu128（官方推荐） |
| 依赖 | FlashInfer/Kaolin/viser 等，按官方仓库安装 |
| 数据 | 连续 RGB 帧或视频，避免剪辑、纯旋转、大量天空 |
| 权重 | HF/ModelScope 的 LingBot-Map checkpoint |

仓库提供 [LingBot-Map 启动脚本](../demos/sam_depth_pipeline/lingbot_map_demo.sh)。在本地 GPU 环境：

```bash
conda create -n lingbot-map2 -c conda-forge python=3.11 -y
conda activate lingbot-map2
python -m pip install -U uv
# 具体命令与 CUDA 版本以官方 README 为准
```

- 官方在线 demo（免本地显存）：[HF Space](https://huggingface.co/spaces/robbyant/lingbot-v2-space)
- 代码：[LingBot-Map v1](https://github.com/Robbyant/lingbot-map)、[v2](https://github.com/Robbyant/lingbot-map-v2)
- 本仓库未在 CPU 环境执行此推理；脚本给出可复制的 GPU 启动路径。

官方 v2 Python API（流式，需要支持 BF16 的 CUDA GPU）：

```python
from lingbot_map2 import GCRStream
from lingbot_map2.utils.load_fn import image_paths, uniform_keyframe_ids

model = GCRStream.from_pretrained("robbyant/lingbot-map-v2-base-streaming").to("cuda").eval()
paths = image_paths("path/to/rgb", None)
keyframes = set(uniform_keyframe_ids(len(paths), prefix=model.config.scale_frames))

with model.create_stream() as stream:
    for index, path in enumerate(paths):
        prediction = stream.online(path, persistent=index in keyframes)
        if prediction is None:
            continue  # 前 7 帧缓冲，第 8 帧开始返回
        print(prediction["poses_c2w"].shape, prediction["depth"].shape)
```

> 例子来自官方 README：接口/权重名可能随版本变化，以 [lingbot-map-v2](https://github.com/Robbyant/lingbot-map-v2) 当前文档为准。

<a id="demo"></a>
## 演示与延伸
- [LingBot-Map 脚本](../demos/sam_depth_pipeline/lingbot_map_demo.sh)
- 参考：[every-embodied 04](https://github.com/datawhalechina/every-embodied/tree/main/04-具身场景的计算机视觉、3D重建) 的 LingBot-Map 章节
- [深度估计](06-深度估计.md)、[三角/点云决策](08-从检测到抓取决策.md)
