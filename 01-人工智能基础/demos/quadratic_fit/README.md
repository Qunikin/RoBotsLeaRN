# 用反向传播拟合二次函数

<a id="toc"></a>
## 目录
- [运行](#run)
- [看什么](#look)
- [结果](#result)
- [文件](#files)

<a id="run"></a>
## 运行
在项目根目录装好依赖后：

```bash
cd 01-人工智能基础/demos/quadratic_fit
jupyter notebook quadratic_fit.ipynb
# 或不开浏览器：
python quadratic_fit.py
```

<a id="look"></a>
## 看什么
1. 手写梯度公式 \\(\\partial L/\\partial w, \\partial L/\\partial b\\) 与 `autograd` 的结果一致。
2. `optimizer.zero_grad() → forward → loss.backward() → step` 的顺序。
3. loss 下降，红线拟合出二次曲线（带噪声）。

<a id="result"></a>
## 结果
![loss 与拟合结果](assets/fit_and_loss.png)

数据：\\(y = 2x^2 - 3x + 1 + 0.4\\varepsilon\\)，200 点；模型：1 → 32(Tanh) → 1；Adam。
最终 MSE ≈ 0.16（约等于噪声方差 \\(0.4^2\\)）。

<a id="files"></a>
## 文件
| 文件 | 说明 |
| --- | --- |
| [quadratic_fit.ipynb](quadratic_fit.ipynb) | 已执行、带输出的 Jupyter 演示 |
| [quadratic_fit.py](quadratic_fit.py) | 命令行脚本 |
| [assets/fit_and_loss.png](assets/fit_and_loss.png) | 结果图 |
