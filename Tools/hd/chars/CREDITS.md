# 角色组素材来源与许可（全部 CC0）

| 素材 | 用途 | 来源 | 许可 |
|---|---|---|---|
| MakeHuman 底模 `base.obj`、形态目标、mixamo 命名的骨架权重 | 人体底模（身体、手、脸）、蒙皮权重 | MPFB 2.0.18，https://extensions.blender.org/add-ons/mpfb/ （只取数据文件，没有运行插件；插件代码是 GPL-3.0，数据资产 CC0） | CC0 |
| `old_caucasian_male` 皮肤贴图 | 提灯人的脸和手指 | MakeHuman system assets，https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html | CC0 |
| brown_leather、fabric_leather_01、fabric_leather_02、leather_white、caban、rough_linen、scuba_suede、rusty_metal_02、wool_boucle、velour_velvet、terlenka、poly_wool_herringbone | 皮革、呢子、亚麻、丝绒、人字呢、铁锈的纹理细节（去色后叠在程序化材质上） | Poly Haven，https://polyhaven.com/textures | CC0 |

其余网格、衣褶（布料模拟）、金属件、贴图都是本目录脚本生成的。原有 `warden/rivet/binder/lantern` 只用来对比例，`under0` 没有用到。

下载位置：`D:/Unity/_work/chars/dl/`。重新生成（线程必须是 3，细分后的顶点顺序会随线程数变）：
`blender -b --factory-startup -noaudio -t 3 -P Tools/hd/chars/<角色>.py -- full`。
