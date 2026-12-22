#!/usr/bin/env bash
# Linux 基础命令小练习：只读/临时目录操作，可放心运行。
set -euo pipefail

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
cd "$WORK"

echo "== 文件与目录 =="
mkdir -p demo/src
touch demo/src/a.txt demo/src/b.txt
cp demo/src/a.txt demo/src/a.bak.txt
mv demo/src/b.txt demo/src/b.txt.renamed
find . -maxdepth 4 -type f | sort

echo "== 文本处理 =="
printf 'b 2\na 1\nc 3\n' > demo/items.txt
grep 'a' demo/items.txt | wc -l
sort demo/items.txt
head -n 2 demo/items.txt

echo "== 权限与归档 =="
printf '#!/usr/bin/env bash\necho demo-script\n' > run.sh
chmod +x run.sh
./run.sh
tar -czf demo.tar.gz demo
tar -tzf demo.tar.gz | head -n 3

echo "== 环境变量与环境信息 =="
export DEMO_VAR=hello
echo "$DEMO_VAR"
uname -s
date '+%F %T'
