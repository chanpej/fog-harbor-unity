#!/bin/bash
# 在真实游戏里检视高清模型：bash Tools/hd/look.sh <你的 hd 目录> <模型,模型…> [输出名]
#   例：bash Tools/hd/look.sh D:/Unity/_work/chars/hd char_warden,char_rivet
#   看任意机位：bash Tools/hd/look.sh <hd 目录> at "x,y,z,看向x,y,z;…"
# 结果：<hd 目录>/../look/<输出名>/*.png 和拼好的 <输出名>.jpg
H=$(cygpath -m "$1"); W="$H/../look"; N=${3:-look}; [ "$2" = at ] && N=at; mkdir -p "$W/$N" "$W/save"; find "$W/$N" -maxdepth 1 -name '*.png' -delete
G=; for i in $(seq 400); do mkdir /d/Unity/_work/.lock 2>/dev/null && G=1 && break; sleep 2; done; [ -n "$G" ] || { echo "等锁超时"; exit 1; }; trap 'rmdir /d/Unity/_work/.lock 2>/dev/null' EXIT   # 同一时间只开一个游戏
if [ "$2" = at ]; then A=(-autotest at -at "$3"); mkdir -p "$W/$N"; else A=(-autotest model -show "$2"); fi; [ -n "$FRAMES" ] && A+=(-frames 1)
timeout ${T:-240} /d/Unity/_work/player/FogHarbor.exe "${A[@]}" -hd "$H" -out "$W/$N" -save "$W/save" -logFile "$W/$N/player.log" -screen-fullscreen 0 -screen-width 1280 -screen-height 720 >/dev/null 2>&1
grep -A12 '"errors"' "$W/$N/report.json"; python "$(dirname "$0")/../sheet.py" "$W/$N.jpg" 3 860 "$W/$N"/*.png && echo "$W/$N.jpg"
