# Hugging Face 使用

<a id="toc"></a>
## 目录
- [Hub 对象](#objects)
- [环境变量](#env)
- [登录与令牌](#auth)
- [命令行下载](#cli)
- [Python 下载](#python)
- [加载模型](#load)
- [缓存、镜像与离线](#cache)
- [常见错误](#errors)
- [演示](#demo)

<a id="objects"></a>
## Hub 对象
| 对象 | 例子 | 用途 |
| --- | --- | --- |
| Model | `lerobot/smolvla_base` | 权重 + config |
| Dataset | `lerobot/libero` | 训练数据，可能启用 LFS |
| Space | `robbyant/lingbot-v2-space` | 在线 demo |
| 文件 | `model.safetensors`、`tokenizer.json` | 具体下载单元 |

<a id="env"></a>
## 环境变量
| 变量 | 建议值 | 作用 |
| --- | --- | --- |
| `HF_ENDPOINT` | `https://hf-mirror.com`（国内） | 替换 Hub 域名；镜像可用性会变化 |
| `HF_HOME` | `/root/autodl-tmp/hf` 或项目 `.cache/huggingface` | 缓存根目录 |
| `HF_TOKEN` | 不写进仓库 | 私有权重/数据集令牌 |
| `HF_HUB_OFFLINE=1` | 离线时 | 禁止访问 Hub，只用本地文件 |
| `TRANSFORMERS_OFFLINE=1` | 离线时 | Transformers 不联网 |
| `TOKENIZERS_PARALLELISM=false` | 多进程前 | 避免 tokenizer 死锁/警告 |

示例（写入 `~/.bashrc` 或 `/etc/profile.d`）：

```bash
export HF_ENDPOINT=https://hf-mirror.com
export HF_HOME=/root/autodl-tmp/hf
export TOKENIZERS_PARALLELISM=false
```

<a id="auth"></a>
## 登录与令牌
```bash
hf auth login          # 浏览器或手动粘贴 token
hf auth whoami
hf auth logout
```

- 令牌在 `huggingface.co/settings/tokens` 创建；公开模型通常不需要登录。
- 不要把 token 写进代码/README；用环境变量或 `hf auth login` 的本地存储。

<a id="cli"></a>
## 命令行下载
```bash
hf download hf-internal-testing/tiny-random-gpt2 --local-dir models/hf-tiny-gpt2
hf download lerobot/smolvla_base --local-dir models/smolvla_base
hf download <dataset_id> --repo-type dataset --local-dir data/<name>
hf cache list
```

<a id="python"></a>
## Python 下载
```python
from huggingface_hub import hf_hub_download, snapshot_download

one_file = hf_hub_download(
    repo_id="lerobot/smolvla_base",
    filename="config.json",
    local_dir="models/smolvla_base",
)

repo_dir = snapshot_download(
    repo_id="depth-anything/Depth-Anything-V2-Small-hf",
    local_dir="models/Depth-Anything-V2-Small-hf",
    allow_patterns=["*.json", "*.safetensors"],  # 只下必需文件
)
print(one_file, repo_dir)
```

<a id="load"></a>
## 加载模型
```python
from transformers import AutoTokenizer, AutoModelForCausalLM

path = "models/hf-tiny-gpt2"
tok = AutoTokenizer.from_pretrained(path)
model = AutoModelForCausalLM.from_pretrained(path)
print(tok.decode(model.generate(**tok("Hello", return_tensors="pt"), max_new_tokens=8)[0]))
```

加载本地目录时不会重新请求 Hub；`local_files_only=True` 可强制离线。

> 演示默认用 `hf-internal-testing/tiny-random-gpt2`：它是随机权重测试模型，生成内容没有语义，只用来验证“下载 → 加载 → 生成”链路。要真实文本，换 `HuggingFaceTB/SmolLM2-135M-Instruct` 等正常模型。

<a id="cache"></a>
## 缓存、镜像与离线
| 方式 | 位置 | 特点 |
| --- | --- | --- |
| 默认缓存 | `$HF_HOME/hub/models--org--name/snapshots/` | 同一模型复用 |
| `local_dir` | 指定目录 | 文件真实拷贝，方便带走/共享 |
| 离线 | `HF_HUB_OFFLINE=1` | 只能使用已下载的文件 |
| 镜像 | `HF_ENDPOINT` | 国内网络通常更快；遇到 429 就稍后重试 |

大文件优先放数据盘；数据集常用 `--repo-type dataset`；下载中断可重试续传。

<a id="errors"></a>
## 常见错误
| 错误 | 处理 |
| --- | --- |
| 401/403 | 检查 `hf auth whoami`、`HF_TOKEN`、仓库权限 |
| 404 | 仓库 id/文件名/分支写错，或需要登录后可见 |
| 429 Too Many Requests | 镜像频率限制，等待后重试，避免并发狂下 |
| 连接超时/SSL | 切换 `HF_ENDPOINT`，或检查代理/网络 |
| 离线找不到文件 | 先联网完成 `snapshot_download`，再带 `local_files_only=True` |

<a id="demo"></a>
## 演示
- [hf_download_demo.py](../demos/scripts/hf_download_demo.py)（默认使用 `hf-internal-testing/tiny-random-gpt2`）
- [uv_conda_hf_demo.sh](../demos/scripts/uv_conda_hf_demo.sh)
