#!/bin/bash
# 一条命令重做武器和第一人称双臂：bash Tools/hd/arms/build.sh <hd 目录> [名字…]（名字省略就全做）；FAST=fast 时出 1024 的快速版
# 素材要先放好：D:/Unity/_work/arms/dl（见同目录 CREDITS.md）。做好、看过再把 <hd 目录>/<id> 复制到 Assets/StreamingAssets/hd/
H=$(cygpath -m "${1:-D:/Unity/_work/arms/hd}"); shift; D=$(cygpath -m "$(cd "$(dirname "$0")" && pwd)"); W=D:/Unity/_work/arms; I=$W/tmp/img; mkdir -p "$I" "$H"
B=D:/Unity/_tools/blender/blender-4.5.18-windows-x64/blender.exe
for s in etch dial sigil pages; do python "$D/$s.py" "$I"; done
for n in ${@:-wpn_warden fp_warden wpn_rivet fp_rivet wpn_binder fp_binder wpn_lantern fp_lantern}; do
  s=$n; a=; case $n in fp_binder) s=fp_magic a=binder;; fp_lantern) s=fp_magic a=lantern;; esac
  echo "== $n"; $B -b --factory-startup -noaudio -t 3 -P "$D/$s.py" -- "$H" $a $FAST 2>&1 | grep -E "Error|Traceback|三角形|低模" 
done
