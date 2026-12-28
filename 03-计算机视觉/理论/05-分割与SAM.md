# 分割与 SAM

<a id="toc"></a>
## 目录
- [分割任务](#tasks)
- [指标](#metrics)
- [SAM](#sam)
- [SAM2 与视频](#sam2)
- [和检测/深度组合](#combine)
- [演示](#demo)

![SAM 结构](../assets/sam-arch.svg)

<a id="tasks"></a>
## 分割任务
| 类型 | 输出 | 例子 |
| --- | --- | --- |
| 语义分割 | 每像素类别 | 道路/背景 |
| 实例分割 | 每个物体一个 mask + id | 数目标 |
| 全景分割 | 语义 + 实例 | 完整场景解析 |

常见模型：UNet（医学/分割）、Mask R-CNN（实例）、DeepLab（语义）、SAM（提示式通用分割）。

<a id="metrics"></a>
## 指标
- Dice = 2TP / (2TP + FP + FN)，适合类别不平衡的分割。
- Pixel Accuracy：逐像素正确率；在背景占多数时会虚高。
- mIoU：各类 IoU 的平均，检测/分割常用。

<a id="sam"></a>
## SAM
- 三块：图像编码器（ViT，重）、提示编码器、掩码解码器（轻）。
- 提示：点、框、粗糙 mask（文本扩展由其他模块实现）。
- 支持零样本：不需要为新物体重新训练，但输出的是 mask，不是类别。
- 输出多个候选 mask 及 IoU 预测，通常选分数最高的。
- 推理中图像编码只做一次，之后换提示很快；注：CPU 上 ViT 编码仍可能数秒到十几秒。

<a id="sam2"></a>
## SAM2 与视频
SAM2 在图像分割基础上增加记忆机制，支持视频中跨帧传播 mask，适合机器人持续感知同一物体。部署时看显存、帧率和 mask 质量。

<a id="combine"></a>
## 和检测/深度组合
| 步骤 | 作用 |
| --- | --- |
| YOLO 检测框 | 给出"哪里有什么物体"和类别 |
| SAM 用检测框作 prompt | 得到精细 mask 和轮廓 |
| 框内/掩码内深度统计 | 得到相对远近 |
| mask PCA | 得到中心、长短轴、夹取方向 |

本仓库的 [pipeline.py](../demos/sam_depth_pipeline/pipeline.py) 实现这一组合。

<a id="demo"></a>
## 演示
- [sam_depth_pipeline](../demos/sam_depth_pipeline/README.md)：YOLO+SAM+Depth，含输出数组。
- [decision](../demos/decision/README.md)：mask 的 PCA 抓取几何。
- 参考：[every-embodied 04](https://github.com/datawhalechina/every-embodied/tree/main/04-具身场景的计算机视觉、3D重建)、[SAM](https://github.com/facebookresearch/segment-anything)、[SAM2](https://github.com/facebookresearch/sam2)
