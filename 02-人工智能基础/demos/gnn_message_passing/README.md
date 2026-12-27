# GNN 消息传递演示

<a id="toc"></a>
## 目录
- [运行](#run)
- [看什么](#look)
- [公式](#formula)

<a id="run"></a>
## 运行
```bash
cd 02-人工智能基础/demos/gnn_message_passing
python gnn_message_passing.py
```
只需 NumPy，不依赖 PyTorch Geometric。

<a id="look"></a>
## 看什么
- 输入`X`形状 `(4, 3)`：4 个节点，每个节点 3 维特征。
- 每层输出 `(N, out_dim)`：邻居信息聚合到每个节点。
- 节点 1 聚合 0、1、2 的信息；节点 3 只聚合 2、3 的信息。

<a id="formula"></a>
## 公式
```text
H = ReLU(D^{-1/2} (A + I) D^{-1/2} X W)
D = diag(row_sum(A + I))
```
其中 `A` 是邻接矩阵，`I` 是自环，`W` 是可学习权重；两层堆叠扩大感受野。
