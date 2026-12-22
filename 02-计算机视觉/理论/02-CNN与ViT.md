# CNN 与 ViT

<a id="toc"></a>
## 目录
- [卷积层](#conv)
- [CNN 结构](#cnn)
- [ViT 结构](#vit)
- [对比与选型](#compare)
- [延伸](#next)

![CNN 与 ViT](../assets/cnn-vit.svg)

<a id="conv"></a>
## 卷积层
| 超参数 | 作用 |
| --- | --- |
| kernel size | 感受野大小，如 3×3 |
| stride | 下采样步长 |
| padding | 保持尺寸/边缘信息 |
| channels | 特征图数量 |
| groups | 分组卷积，降低计算量 |

- 权重在空间上共享，因此参数量不随图像大小增长。
- 多层卷积叠加扩大感受野；池化/步长卷积降低分辨率。
- 归一化（BatchNorm/LayerNorm）和残差连接让深层网络可训练。

<a id="cnn"></a>
## CNN 结构
典型骨干：Stem → Stage 1..4（通道↑、分辨率↓）→ 全局池化/FPN → 任务头。

| 任务 | Head |
| --- | --- |
| 分类 | 全连接/线性层 |
| 检测 | 多尺度框回归 + 类别 + 置信度 |
| 分割 | 上采样/掩码解码器 |
| 深度 | 编码器-解码器/DPT |

<a id="vit"></a>
## ViT 结构
1. 图像切成 P×P patch（如 16×16）。
2. patch 展平后线性映射为 token，加位置编码。
3. 经过多层自注意力（Multi-Head Self-Attention）+ FFN。
4. 用 CLS token 或全局池化接任务头。

```text
Attention(Q,K,V) = softmax(Q K^T / sqrt(d)) V
```

- 自注意力让任意两个 patch 直接交互；适合大数据/预训练。
- 数据少时 CNN 的局部归纳偏置通常更省样本。
- 现代视觉系统常组合使用：CNN 检测头、ViT/SAM 编码器、VLM 视觉塔。

<a id="compare"></a>
## 对比与选型
| 维度 | CNN | ViT |
| --- | --- | --- |
| 归纳偏置 | 局部、平移等变 | 弱，靠数据学习 |
| 长程关系 | 需加深/空洞卷积 | 自注意力直接建模 |
| 小数据 | 通常更友好 | 依赖大规模预训练 |
| 计算特点 | 卷积，边缘友好 | 注意力矩阵，显存较高 |
| 代表 | ResNet、ConvNeXt | ViT、Swin、DINOv2 |

具身场景建议：检测/分割先在 CNN（YOLO）上跑通；需要开放词汇、掩码或大模型特征时用 ViT/SAM/VLM；部署时同时看 mAP 与延迟。

<a id="next"></a>
## 延伸
- [YOLO 检测](04-目标检测与YOLO.md)：CNN backbone + 多尺度 head。
- [分割与 SAM](05-分割与SAM.md)：ViT 编码器 + mask decoder。
