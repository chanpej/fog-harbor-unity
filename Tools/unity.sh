#!/bin/bash
# 一条命令完成编译、打包和自动试玩（用官方 Unity CLI）：
#   bash Tools/unity.sh check            离线检查脚本和着色器，几秒钟，不需要许可证
#   bash Tools/unity.sh setup | build    初始化工程 / 打包 Windows 版（先关掉编辑器）
#   bash Tools/unity.sh web              打包浏览器版到 Build/web（房主发链接给朋友用）
#   bash Tools/unity.sh test shots|raid [参数]   运行打好的包，结果在 Build/test/<名字>
#   bash Tools/unity.sh lan [参数]       同时开两个窗口，测开房和加入
#   bash Tools/unity.sh all              check → build → shots → raid → lan
cd "$(dirname "$0")/.." || exit 1; ROOT=$(cygpath -m "$PWD"); CLI=${UNITY_CLI:-$(cygpath "$LOCALAPPDATA")/Unity/bin/unity.exe}; EXE=Build/FogHarbor.exe; OUT=Build/test
die() { echo "$*" >&2; exit 1; }
licensed() { # 只用 Unity 官方授权；有冒充许可证服务的程序在运行时直接停下
  local n; n=$(powershell -NoProfile -Command "@(Get-CimInstance Win32_Process | Where-Object { \$_.Name -in 'node.exe','wscript.exe' -and \$_.CommandLine -match 'licensing-client|UnityCrack' }).Count" | tr -d '\r'); [ "$n" = 0 ] || die "检测到冒充 Unity 许可证服务的程序，已停止。请换成官方的免费个人版许可证。"; }
errors() { grep -aE "error CS|Shader error|Exception|Error building|打包结果|BuildFailed|No valid Unity" "$1" | sort | uniq -c | sort -rn | cut -c1-260 | head -40; }
editor() { licensed; [ -e Temp/UnityLockfile ] && ! rm -f Temp/UnityLockfile 2>/dev/null && die "编辑器还开着这个工程，请先关掉"; mkdir -p Logs; local t=$SECONDS; "$CLI" --no-banner --non-interactive run "$ROOT" --no-tail --timeout 2400 -l "$ROOT/Logs/$1.log" -- -executeMethod "Fog.Setup.$2" >/dev/null 2>&1; local c=$?; echo "$1 用时 $((SECONDS-t)) 秒，退出码 $c"; errors "Logs/$1.log"; return $c; }
play() { # 名字 测试 参数…
  local n=$1 k=$2; shift 2; [ -f $EXE ] || die "还没有打包"; mkdir -p "$OUT/$n" "$OUT/save-$n"; find "$OUT/$n" -maxdepth 1 -type f \( -name '*.png' -o -name report.json \) -delete
  [ -n "$SHARE" ] || for i in $(seq 120); do mkdir /d/Unity/_work/.lock 2>/dev/null && break; sleep 2; done
  timeout 900 ./$EXE -autotest "$k" -out "$ROOT/$OUT/$n" -save "$ROOT/$OUT/save-$n" -logFile "$ROOT/$OUT/$n/player.log" -screen-fullscreen 0 -screen-width ${W:-1280} -screen-height ${H:-720} "$@" > /dev/null 2>&1; local c=$?; [ -n "$SHARE" ] || rmdir /d/Unity/_work/.lock 2>/dev/null; echo "== $n 退出码 $c"; cat "$OUT/$n/report.json" 2>/dev/null || errors "$OUT/$n/player.log"; return $c; }
case $1 in
  check) bash Tools/check.sh; bash Tools/check.sh editor; powershell -NoProfile -ExecutionPolicy Bypass -File Tools/shaders.ps1 | tail -5 ;;
  setup) editor setup Run ;; build) editor build Build ;; web) editor web BuildWeb ;;
  test) k=$2; shift 2; play "$k" "$k" "$@" ;;
  lan) shift; export SHARE=1; for i in $(seq 120); do mkdir /d/Unity/_work/.lock 2>/dev/null && break; sleep 2; done; trap "rmdir /d/Unity/_work/.lock 2>/dev/null" EXIT; play host host -secs 90 "$@" & a=$!; sleep 6; play join join -secs 80 "$@"; b=$?; wait $a; a=$?; [ $a = 0 ] && [ $b = 0 ] ;;
  all) bash "$0" check; bash "$0" build && bash "$0" test shots && bash "$0" test raid; bash "$0" lan ;;
  *) sed -n 2,7p "$0" ;;
esac
