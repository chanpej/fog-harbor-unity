# 道具组素材来源

全部外部素材来自 [Poly Haven](https://polyhaven.com)，许可 **CC0 1.0**（可商用、可修改、无需署名）。`fetch.py` 从官方 API 下载并逐个校验 MD5。

| 成品 | 原始模型 |
|---|---|
| herd_0 | Lantern_01 |
| herd_1 | wooden_crate_02 |
| herd_2 | wine_barrel_01（高模和贴图；低模是自己做的旋转体） |
| herd_3 | brass_candleholders |
| herd_4 | Chandelier_01 |
| herd_5 | marble_bust_01 |
| herd_6 | lantern_chandelier_01 |
| herd_7 | brass_goblets |
| herd_8 | ArmChair_01 |
| herd_9 | horse_statue_01 |
| herd_10 | GothicCabinet_01 |
| herd_11 | fancy_picture_frame_01 |
| herd_12 | GothicBed_01 |
| herd_13 | vintage_grandfather_clock_01 |
| herd_14 | ornate_mirror_01 |
| herd_15 | GothicCommode_01 |
| herd_16 | modular_industrial_pipes_01 |
| herd_17、herd_18 | street_lamp_01（玻璃、火苗、碎玻璃自己做） |
| loot_1 | treasure_chest（改尺寸、换成黄铜和红漆木） |
| loot_0、loot_2、loot_bag、loot_star | 自己建模；用到平铺材质 rough_wood、brown_leather、hessian_230、dark_rock |

箱子上的喷漆字样用系统字体（Bookman Old Style / Times New Roman）渲染成图片，没有分发字体文件。

## 重新生成
```
python -I Tools/hd/props/fetch.py        # 下载到 D:/Unity/_work/props/src
python Tools/hd/props/masks.py           # 喷漆字样
blender -b --factory-startup -noaudio -t 3 -P Tools/hd/props/harbor.py -- crate barrel lamp lampdead
blender … -P Tools/hd/props/loot.py -- box0 box1 box2 bag star
blender … -P Tools/hd/props/home.py -- 0 3 4 5 6 7 8 9 10 11 12 13 14 15 16
```
结果在 `D:/Unity/_work/props/hd/`，看过没问题再复制到 `Assets/StreamingAssets/hd/`。环境变量 `DRAFT=1` 出半尺寸草稿，`SHOT=1` 只渲染高模不烘焙。

`NOBAKE=1`：沿用已有贴图、只重做网格和 mesh.json。只有 UV 排布没动过时才能用（改过 `repack` 的间距、低模面数就必须整件重烘，否则贴图错位）。
herd_0 的远景外形、herd_4 和 herd_16 的远景外形是手工搭的（`far` 函数），后两件另带一张 512 的小图。
