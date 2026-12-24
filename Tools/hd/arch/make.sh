#!/bin/bash
# 一条命令重做全部建筑细部：bash Tools/hd/arch/make.sh [工作目录] [网页版目录]；做完用 look.sh 看过，再加 install 参数复制进工程
W=${1:-D:/Unity/_work/arch}; S=${2:-D:/搜打撤demo}; H=$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd); export PYTHONIOENCODING=utf-8; set -e
B=D:/Unity/_tools/blender/blender-4.5.18-windows-x64/blender.exe; mkdir -p "$W/dl" "$W/tmp" "$W/hd/arch"
if [ "$3" = install ]; then D="$H/../../../Assets/StreamingAssets/hd/arch"; mkdir -p "$D"; cp "$W"/hd/arch/{mesh.json,mesh.bin} "$W"/hd/arch/*.dds "$D/"; echo "已复制到 $D"; exit; fi
[ -e "$W/dl/sandstone_cracks/c.jpg" ] || (cd "$W/dl" && python -I "$H/fetch.py")
node "$H/extract.mjs" "$S" "$W"
for s in stone wm panel cut street soft; do "$B" -b --factory-startup -noaudio -t 3 -P "$H/comp.py" -- "$W" $s re; done   # 一张一张来，省内存
python "$H/build.py" "$W"; python "$H/check.py" "$W"
