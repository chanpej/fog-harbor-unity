#!/bin/bash
# 不打开 Unity，直接用自带的编译器检查脚本：bash Tools/check.sh [editor|web]
U=/d/Unity/2022.3.62f3/Editor/Data; cd "$(dirname "$0")/.."; R=Temp/check.rsp; mkdir -p Temp
{ echo "-nologo -target:library -langversion:9 -nowarn:0649,0169,0414,1701,1702 -nostdlib+ -out:Temp/check.dll -define:UNITY_2022_3_OR_NEWER;$([ "$1" = web ] && echo UNITY_WEBGL || echo UNITY_STANDALONE_WIN);ENABLE_LEGACY_INPUT_MANAGER"; for d in $U/Managed/UnityEngine/*.dll; do [ "$1" = editor ] || case $d in *UnityEditor*) continue;; esac; echo "-r:$(cygpath -m $d)"; done
for d in $U/UnityReferenceAssemblies/unity-4.8-api/{mscorlib,System,System.Core,System.Runtime.Serialization,System.Xml,System.Numerics}.dll $U/UnityReferenceAssemblies/unity-4.8-api/Facades/{netstandard,System.Runtime,System.Collections,System.Linq,System.IO,System.Threading.Tasks,System.Text.Encoding,System.Reflection,System.Runtime.Extensions}.dll; do echo "-r:$(cygpath -m $d)"; done
find Assets/Scripts -name '*.cs'; [ "$1" = editor ] && find Assets/Editor -name '*.cs'; } > $R
$U/NetCoreRuntime/dotnet.exe $U/DotNetSdkRoslyn/csc.dll @$R 2>&1 | grep -E "error" | sort -u | head -${2:-40}; echo "检查完毕"
