# Python 虚拟环境

为了防止依赖冲突、环境污染、项目不可复现等各种情况，Python的做法是按项目建独立环境进行隔离。<a id="toc"></a>

## 目录

- [Conda ](#create)
- [UV](#install)
- [可编辑安装](#editable)
- [定位](#role)
  <a id="create"></a>

## 用 conda 创建环境

虚拟环境有很多方式，为了方便管理以及使用服务器，还是最推荐使用conda。
在这里[下载conda](https://www.anaconda.com/docs/getting-started/installation)（使用miniconda即可，硬盘占用更小）：

安装完成后建议关闭base环境：

```bash
conda config --set auto_activate_base false
```

然后采用以下命令创建并激活环境：

```bash
conda create -n embodied python=3.12 -y
conda activate embodied
python --version
```

| 操作      | 命令                                               |
| --------- | -------------------------------------------------- |
| 查看环境  | `conda env list`                                 |
| 进入/退出 | `conda activate embodied` / `conda deactivate` |
| 删除      | `conda remove -n embodied --all`                 |

<a id="install"></a>

## 用 uv 安装依赖

uv拥有并发能力，比原生的pip下载速度高上百倍，使用以下命令即可安装uv。

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

在激活的conda环境中，可以直接把依赖装入conda环境：

```bash
conda activate embodied
uv pip install -r requirements.txt
```

uv本身也可以创建虚拟环境，uv的虚拟环境使用对新手更加友好，如果环境出现错误，删除项目根目录下的.venv即可。

```bash
uv venv --python 3.12
```
| 命令                                      | 作用                                     |
| ----------------------------------------- | ---------------------------------------- |
| `uv pip install numpy`                  | 装一个包                                 |
| `uv pip install -r requirements.txt`    | 按文件装                                 |
| `uv pip install -e .`                   | 可编辑安装当前项目                       |
| `uv pip uninstall numpy`                | 卸载                                     |
| `uv pip list`                           | 列已安装包                               |
| `uv pip freeze > requirements.lock.txt` | 导出精确版本                             |
| `uv pip sync requirements.txt`          | 让环境严格对齐文件 |

<a id="editable"></a>

## 可编辑安装

把项目作为依赖放入环境，修改源码后立即生效，相当于添加一个链接。

```
uv pip install -e .
```

<a id="role"></a>

## 定位

| 工具  | 职责                                                                            |
| ----- | ------------------------------------------------------------------------------- |
| conda | 创建/删除环境，管理 Python 版本与二进制包                                       |
| uv    | **快速安装 Python 依赖**；也有虚拟环境/project 能力，但本教程不用它建环境 |
| pip   | 经典安装器；需要装 uv 工具本身时可用                                            |
