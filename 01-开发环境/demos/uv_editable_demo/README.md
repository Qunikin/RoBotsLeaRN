# uv 可编辑安装演示

<a id="toc"></a>
## 目录
- [目标](#goal)
- [步骤](#steps)
- [验证可编辑](#verify)
- [核心原理](#how)

<a id="goal"></a>
## 目标
演示 `conda` 建环境、`uv pip` 装依赖、`uv pip install -e .` 可编辑安装。

<a id="steps"></a>
## 步骤
```bash
conda create -n uv-demo -c conda-forge python=3.12 -y
conda activate uv-demo
python -m pip install -U uv          # 装 uv 工具本身
cd 01-开发环境/demos/uv_editable_demo
uv pip install --python "$CONDA_PREFIX/bin/python" -e ".[test]"
python -c "from robotslearn_demo import greet; print(greet('Embodied AI'))"
pytest -q
```

<a id="verify"></a>
## 验证可编辑
1. 修改 `src/robotslearn_demo/greet.py` 的返回字符串。
2. 直接重跑 `python -c "from robotslearn_demo import greet; print(greet('Embodied AI'))"`。
3. 输出立即变化，说明源码目录被链接，而不是复制进 site-packages。

<a id="how"></a>
## 核心原理
| 安装方式 | 包代码位置 | 改源码是否生效 | 用途 |
| --- | --- | --- | --- |
| `uv pip install .` | site-packages 中复制 | 否，需重装 | 发布、冻结版本 |
| `uv pip install -e .` | 指向源码目录 | 是，立即生效 | 开发当前项目 |
