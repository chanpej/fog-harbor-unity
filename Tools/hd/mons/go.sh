#!/bin/bash
# 重新生成：bash Tools/hd/mons/go.sh deep [clay]   （clay 只渲染高模预览到 _work/mons/clay）
"D:/Unity/_tools/blender/blender-4.5.18-windows-x64/blender.exe" -b --factory-startup -noaudio -t 3 -P D:/FogHarborUnity/Tools/hd/mons/$1.py -- ${@:2} 2>&1 | grep --line-buffered -E '^\[|导出|Error|Traceback|^  File|assert|Exception' 
