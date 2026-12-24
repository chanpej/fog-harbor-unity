# 雾港（Unity 版）

第一人称、克苏鲁题材的搜打撤：带着装备进雾里的港城，搜刮、近战或施法、保住理智，活着走到撤离点。可以单人和 AI 打，也可以在局域网里和朋友一起打。用 Unity 2022.3.62f3 内置渲染管线制作，着色器、动作骨架和合成器音效都是自己写的。

| | |
|---|---|
| ![事务所](Docs/shots/menu.jpg) | ![街道](Docs/shots/street.jpg) |
| ![铆钉](Docs/shots/rivet.jpg) | ![缚咒师](Docs/shots/binder.jpg) |
| ![声纹](Docs/shots/ears.jpg) | ![地图](Docs/shots/map.jpg) |

## 下载
到 [Releases](https://github.com/chanpej/fog-harbor-unity/releases/latest) 下载 `FogHarbor-Windows-x64.zip`（约 1 GB），完整解压后双击 `FogHarbor.exe`，不用安装。需要 64 位 Windows 10 / 11。

程序没有数字签名，Windows 可能提示“已保护你的电脑”，点“更多信息”→“仍要运行”。

### 和朋友一起玩（同一个局域网）
1. 一个人打开安装版，进“联机”页点“创建房间”。Windows 第一次会弹出防火墙提示，要点“允许访问”。
2. **朋友没装游戏**：房主点“复制邀请链接”发给他，用电脑上的 Chrome 或 Edge 打开（形如 `http://192.168.x.x:7777`）就会进到同一个房间。第一次要下载几百兆。手机和平板不支持。
3. **朋友也装了**：在“联机”页的列表里直接点“加入”，看不到时输入房主的地址。

房主电脑既是游戏服务器也是网页服务器，关掉游戏，链接就失效。浏览器版只能加入房间，不能开房。

## 开发
自己打包：用 Unity 2022.3.62f3 打开后点菜单“雾港”，或者关掉编辑器运行：

```
bash Tools/unity.sh build    # Windows 版，生成 Build/FogHarbor.exe
bash Tools/unity.sh web      # 浏览器版，生成 Build/web（需要在 Unity Hub 里装 WebGL Build Support）
```

- 编辑器：打开 `Assets/Main.unity` 点播放。
- 自动测试：`bash Tools/unity.sh all`，依次离线检查、打包、截图、自动打一局、开两个窗口测联机，结果在 `Build/test/`。
- 单项：`bash Tools/unity.sh test shots|views|cast|raid|perf|gpu|ui|model`，可加 `-hero rivet -diff 2 -secs 420 -giveup 25`；`W=1920 H=1080` 指定分辨率。
- 只查编译错误：`bash Tools/unity.sh check`，不启动 Unity，几秒钟。

| 位置 | 内容 |
|---|---|
| `Assets/Scripts/Sim` | 规则与房间裁判，不依赖画面 |
| `Assets/Scripts/Client` | 画面、预测、特效、声音 |
| `Assets/Scripts/UI` | 界面（UI Toolkit） |
| `Assets/Scripts/Net` | 存档、局域网联机（TCP 7777 起，发现用 UDP 7778）、给浏览器用的网页服务器和 WebSocket |
| `Assets/Scripts/Auto.cs` | 自动试玩，用模拟按键走真实的输入流程 |
| `Assets/Shaders` | 体积雾、全局光照、时域超分、材质 |
| `Assets/StreamingAssets` | 模型、城市、光照等运行时数据 |
| `Tools/rig/make.py` | 生成人物骨架和待机、行走、奔跑动作 |
| `Tools/hd`、`Tools/ui` | 制作模型和界面素材的脚本 |

画质“自动”会按显卡实际耗时调整三维画面的分辨率，界面始终是屏幕分辨率。Intel UHD 核显、1080p 下实测约 60 帧。

`Tools/hd` 的脚本依赖本机下载的素材和一份没有随仓库提供的旧参考模型（用来对比例和骨骼位置），主要作为制作记录保留。

## 素材与署名
- 图标：Icons by Lorc, Delapouite and Caro Asercion, from [game-icons.net](https://game-icons.net), licensed under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/), modified. 详见 [Docs/ui-credits.md](Docs/ui-credits.md)
- 角色、武器、道具、建筑：[Poly Haven](https://polyhaven.com)、[ambientCG](https://ambientcg.com)、[MakeHuman](http://www.makehumancommunity.org) 的 CC0 素材，加上自己的脚本生成。详见 [角色](Tools/hd/chars/CREDITS.md)、[武器与双臂](Tools/hd/arms/CREDITS.md)、[道具](Tools/hd/props/CREDITS.md)、[建筑](Tools/hd/arch/CREDITS.md)
- 街面材质、部分家具和夜空 HDR：Poly Haven，CC0
- 怪物、触手、彩窗、特效、动作、音效与配乐：本项目的代码生成
- 界面版画：公有领域扫描件，见 [Docs/ui-credits.md](Docs/ui-credits.md)
- 字体：Noto Sans SC、Noto Serif SC、站酷小薇、Old Standard TT，SIL OFL 1.1，全文见 `Tools/OFL.txt` 和 `Tools/ui/OFL-fonts.txt`
