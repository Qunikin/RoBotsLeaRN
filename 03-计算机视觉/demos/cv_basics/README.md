# OpenCV 视觉基础演示

<a id="toc"></a>
## 目录
- [运行](#run)
- [内容](#content)
- [输出](#output)

<a id="run"></a>
## 运行
```bash
cd 03-计算机视觉/demos/cv_basics
jupyter notebook cv_basics.ipynb
```

<a id="content"></a>
## 内容
- 读取 AutoDrivingVR 仿真场景图，认识 HWC/RGB/BGR/灰度
- 解析 YOLO 标签并画框
- resize、翻转、旋转、Otsu 阈值、Canny
- HWC→CHW、归一化
- BBox 格式、IoU、NMS

<a id="output"></a>
## 输出
已执行 notebook，图像保存在 [outputs/](outputs/)：

| 图 | 内容 |
| --- | --- |
| [gray.png](outputs/gray.png) | 灰度图 |
| [boxes.png](outputs/boxes.png) | 3 个目标框（红绿灯/限速牌/路障） |
| [transforms.png](outputs/transforms.png) | resize/flip/rotate |
| [threshold_edges.png](outputs/threshold_edges.png) | 阈值与 Canny |
