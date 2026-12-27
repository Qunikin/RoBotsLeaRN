# Linux 基础命令

<a id="toc"></a>
## 目录
- [安装软件](#install)
- [路径与查看](#path)
- [文件操作](#files)
- [文本与搜索](#text)
- [权限](#perm)
- [进程](#process)
- [磁盘与内存](#disk)
- [网络与远程](#net)
- [归档与包管理](#archive)

<a id="install"></a>
## 安装软件
apt install packagename
dpkg -i package.deb

<a id="path"></a>
## 路径与查看
| 命令 | 含义 |
| --- | --- |
| `pwd` | 当前目录 |
| `ls -la` | 含隐藏文件的详细列表 |
| `cd path` | 切换目录；`cd -` 回到上一个目录 |
| `~`、`.`、`..` | 家目录、当前目录、上级目录 |
| `tree -L 2` | 看两层目录结构（若已安装） |

<a id="files"></a>
## 文件操作
```bash
mkdir -p a/b
cp src dst
mv old new
rm -rf path        # 危险：确认绝对路径，不能手滑
find . -name "*.py"
ln -s target link_name
```

<a id="text"></a>
## 文本与搜索
| 命令 | 用途 |
| --- | --- |
| `cat / head / tail` | 查看文件；`tail -f log` 跟踪日志 |
| `less file` | 分页查看，`/keyword` 搜索 |
| `grep -rn "pattern" .` | 递归搜内容 |
| `wc -l file` | 统计行数 |
| `sort` / `uniq` | 排序/去重 |
| `sed -n` / `awk` | 文本抽取与处理 |
| `vim file` | `i` 进入编辑，`Esc` 后 `:wq` 保存退出，`:q!` 不保存退出 |

<a id="perm"></a>
## 权限
| 命令 | 示例 |
| --- | --- |
| `chmod +x run.sh` | 加执行权限 |
| `chmod 644 file` | 所有者读写，其他人只读 |
| `ls -l` | 查看权限/所有者 |
| `sudo ...` | 以 root 执行；不要给普通脚本随意加 sudo |

<a id="process"></a>
## 进程
| 目的 | 命令 |
| --- | --- |
| 查看进程 | `ps aux`，或 `pgrep -af python` |
| 实时监控 | `top` / `htop` |
| 结束进程 | `kill PID`；`kill -9 PID` 最后手段 |
| 后台运行 | `python x.py &`、`nohup python x.py > x.log 2>&1 &` |
| 会话保持 | `tmux new -s train`、`tmux attach -t train` |
| 任务调度 | `jobs`、`bg`、`fg` |

<a id="disk"></a>
## 磁盘与内存
```bash
df -h          # 磁盘剩余
du -sh *       # 当前目录各文件/目录大小
free -h        # 内存
nvidia-smi     # GPU
```

<a id="net"></a>
## 网络与远程
| 场景 | 命令 |
| --- | --- |
| 测试 HTTP | `curl -I https://example.com` |
| 下载 | `wget URL` |
| SSH | `ssh user@host`（AutoDL 用控制台给的端口） |
| 传文件 | `scp -P 端口 file user@host:/path` |
| 同步目录 | `rsync -avP src/ host:/path/` |
| 监听端口 | `ss -tlnp` |

<a id="archive"></a>
## 归档与包管理
```bash
tar -czf data.tar.gz data/
tar -xzf data.tar.gz
zip -r data.zip data/
unzip data.zip
```

