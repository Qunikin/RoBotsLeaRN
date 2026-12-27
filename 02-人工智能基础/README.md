# 02 人工智能基础

<a id="toc"></a>
## 目录
- [文档](#docs)
- [演示](#demos)
- [快速开始](#quickstart)
- [学习顺序](#order)

<a id="docs"></a>
## 文档
| 文档 | 核心问题 |
| --- | --- |
| [01-神经网络与训练流程](理论/01-神经网络与训练流程.md) | 前向传播、损失、优化器、训练循环 |
| [02-反向传播与梯度](理论/02-反向传播与梯度.md) | 梯度怎么算、autograd、梯度检查 |
| [03-网络与学习范式](理论/03-网络与学习范式.md) | 监督/自监督/强化/模仿；CNN/GNN/ViT |

<a id="demos"></a>
## 演示
| 演示 | 输出 |
| --- | --- |
| [反向传播拟合二次函数](demos/quadratic_fit/README.md) | Jupyter notebook，拟合 \\(y=2x^2-3x+1\\) |
| [GNN 消息传递](demos/gnn_message_passing/README.md) | 纯 NumPy 的 4 节点图卷积 |

![拟合结果](demos/quadratic_fit/assets/fit_and_loss.png)

<a id="quickstart"></a>
## 快速开始
```bash
conda create -n embodied-ai -c conda-forge python=3.12 -y
conda activate embodied-ai
python -m pip install -U uv
uv pip install --python "$CONDA_PREFIX/bin/python" -r 02-人工智能基础/requirements.txt
cd 02-人工智能基础/demos/quadratic_fit
python quadratic_fit.py
jupyter notebook quadratic_fit.ipynb
```

<a id="order"></a>
## 学习顺序
1. 先看 [神经网络与训练流程](理论/01-神经网络与训练流程.md)，跑通 quadratic notebook。
2. 再看 [反向传播与梯度](理论/02-反向传播与梯度.md)，改学习率/激活函数做实验。
3. 最后看 [网络与学习范式](理论/03-网络与学习范式.md)，为视觉/VLA 章节建立概念地图。
