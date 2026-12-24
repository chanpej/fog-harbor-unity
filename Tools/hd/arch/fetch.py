# 下载 CC0 素材到当前目录（Poly Haven），python -I fetch.py
import json,urllib.request,os,sys
ids='sandstone_cracks concrete_wall_008 wood_table_worn weathered_brown_planks wood_peeling_paint_weathered rusty_metal_02 green_metal_rust metal_plate_02 worn_brick_wall castle_brick_02_red roof_slates_02 grey_roof_01 rough_linen mossy_rock blue_painted_planks rust_coarse_01 bark_brown_02 hessian_230 fabric_leather_02'.split()
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'asset-fetch/1.0'}),timeout=60).read()
for i in ids:
    try: f=json.loads(get(f'https://api.polyhaven.com/files/{i}'))
    except Exception as e: print(i,e); continue
    os.makedirs(i,exist_ok=True)
    for k,s in (('Diffuse','c'),('Rough','r'),('Displacement','h'),('nor_gl','n')):
        if k not in f: print(i,'无',k,list(f)); continue
        r=f[k]['1k' if k in('Rough',) else '2k']['jpg']; open(f'{i}/{s}.jpg','wb').write(get(r['url']))
    print(i)
