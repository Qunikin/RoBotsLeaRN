# 动作块调度演示

<a id="toc"></a>
## 目录
- [运行](#run)
- [结果](#result)
- [玩具环境做了什么](#toy)
- [与真实 SmolVLA 的关系](#real)
- [文件](#files)

<a id="run"></a>
## 运行
```bash
cd 04-LeRobot与VLA/demos/action_chunk
python -m pytest -q
jupyter notebook action_chunk.ipynb
```

<a id="result"></a>
## 结果
| n_action_steps | RMSE | 策略调用次数 | 平均动作块年龄（步） |
| ---: | ---: | ---: | ---: |
| 1 | 0.0449 | 600 | 0.0 |
| 2 | 0.0528 | 300 | 0.5 |
| 5 | 0.0749 | 120 | 2.0 |
| 10 | 0.1134 | 60 | 4.5 |
| 25 | 0.2317 | 24 | 12.0 |
| 50 | 0.4275 | 12 | 24.5 |

![误差与轨迹](outputs/tracking_and_rmse.png)

<a id="toy"></a>
## 玩具环境做了什么
- 目标是半径 0.6 的圆上运动，20 Hz，共 600 步。
- 策略每次只观察当前目标，输出“当前目标重复 50 次”的动作块；执行器按 n_action_steps 消耗。
- 环境位置低通跟随，模拟执行器非瞬时到位。
- 因此 n 越大，旧目标使用越久，误差越大；n 越小，调用次数越多。

<a id="real"></a>
## 与真实 SmolVLA 的关系
真实 base 配置：`chunk_size=50`、`n_action_steps=50`、`num_steps=10`、动作 6 维。
本 demo 只验证**输出形状、队列语义、重规划频率的权衡**；真实策略还会输出未来轨迹、受延迟/数据/语言影响。论文/issue 中的真实结果见 [优化方案](../../理论/03-优化方案.md)。

<a id="files"></a>
## 文件
| 文件 | 用途 |
| --- | --- |
| [action_chunk.ipynb](action_chunk.ipynb) | 已执行 Jupyter |
| [action_chunk.py](action_chunk.py) | 队列与玩具环境实现 |
| [test_action_chunk.py](test_action_chunk.py) | 3 个单元测试 |
| [smolvla_base_config.json](smolvla_base_config.json) | 从中抽取的 base 配置 |
| [outputs/](outputs/) | 两张图 |
