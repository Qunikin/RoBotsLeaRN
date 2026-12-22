# 环境配置示例

<a id="toc"></a>
## 目录
- [文件](#files)
- [放置位置](#where)
- [生效](#reload)

<a id="files"></a>
## 文件
| 文件 | 用途 |
| --- | --- |
| [bashrc.example](bashrc.example) | 个人环境变量、别名，写入 `~/.bashrc` |
| [profile.d/10-cuda.sh](profile.d/10-cuda.sh) | 系统级 CUDA PATH，放到 `/etc/profile.d/` |

<a id="where"></a>
## 放置位置
```bash
cp 00-开发环境/demos/scripts/config_examples/bashrc.example ~/.bashrc.example
# 按需把内容追加到 ~/.bashrc，而不是直接覆盖整个文件
sudo cp 00-开发环境/demos/scripts/config_examples/profile.d/10-cuda.sh /etc/profile.d/10-cuda.sh
sudo chmod 644 /etc/profile.d/10-cuda.sh
```

<a id="reload"></a>
## 生效
```bash
source ~/.bashrc
source /etc/profile.d/10-cuda.sh
```
已有终端不会自动更新，新开终端或重新 `source` 后才生效。
