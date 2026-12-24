"""下载 Poly Haven（CC0）原始模型 gltf 与贴图到 D:/Unity/_work/props/src/<资产>/，逐个校验 MD5。用法：python -I fetch.py"""
import json, os, hashlib, urllib.request
from concurrent.futures import ThreadPoolExecutor
SRC = 'D:/Unity/_work/props/src'
# 资产: 贴图分辨率（数量多、要近看的取 4k 再缩到 2k 烘焙）
WANT = {'wooden_crate_02': '4k', 'wine_barrel_01': '4k', 'street_lamp_01': '4k', 'old_military_crate': '4k', 'treasure_chest': '4k', 'Lantern_01': '2k', 'brass_candleholders': '2k', 'Chandelier_01': '2k', 'marble_bust_01': '2k', 'lantern_chandelier_01': '2k', 'brass_goblets': '2k', 'ArmChair_01': '2k', 'horse_statue_01': '2k', 'GothicCabinet_01': '2k', 'fancy_picture_frame_01': '2k', 'GothicBed_01': '2k', 'vintage_grandfather_clock_01': '2k', 'ornate_mirror_01': '2k', 'GothicCommode_01': '2k', 'modular_industrial_pipes_01': '2k'}
TEX = ['rough_wood', 'fine_grained_wood', 'weathered_planks', 'black_walnut_veneer_01', 'brown_leather', 'hessian_230', 'rough_linen', 'dark_rock', 'rock_pitted_mossy']   # 平铺材质，2k：颜色、OpenGL 法线、三合一
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'asset-fetch/1.0'}), timeout=120).read()
def one(j):
    p, u, md5 = j
    if os.path.exists(p) and hashlib.md5(open(p, 'rb').read()).hexdigest() == md5: return 0
    assert u.startswith('https://dl.polyhaven.org/'), u; b = get(u); assert hashlib.md5(b).hexdigest() == md5, u; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b); return len(b)
jobs = []
for a, r in WANT.items():
    g = json.loads(get(f'https://api.polyhaven.com/files/{a}'))['gltf'][r]['gltf']; root = os.path.join(SRC, a)
    for k, f in [(f'{a}.gltf', g), *g.get('include', {}).items()]:
        p = os.path.normpath(os.path.join(root, k)); assert p.startswith(os.path.normpath(root) + os.sep), p; jobs.append((p, f['url'], f['md5']))
for t in TEX:
    d = json.loads(get(f'https://api.polyhaven.com/files/{t}'))
    for k, n in (('Diffuse', 'diff'), ('nor_gl', 'nor_gl'), ('arm', 'arm')):
        f = d.get(k, {}).get('2k', {}).get('jpg')
        if f: jobs.append((os.path.normpath(f'{SRC}/{t}/textures/{t}_{n}_2k.jpg'), f['url'], f['md5']))
        else: print('缺', t, k, list(d))
with ThreadPoolExecutor(6) as ex: n = list(ex.map(one, jobs))
print(len(jobs), '个文件，新下载', round(sum(n) / 1e6, 1), 'MB')
