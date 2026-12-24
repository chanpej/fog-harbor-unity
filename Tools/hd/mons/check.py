# 核对成品：面数、贴图、骨骼；并把三档 LOD 并排渲染（用真实贴图），看轮廓是否一致。用法：check.py -- <hd目录> 名字…
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mlib import *
a = sys.argv[sys.argv.index('--') + 1:]; HD = a[0]; tmp = f'{WORK}/tex'
def load(id, lod):
    d = f'{HD}/{id}'; h = json.load(open(d + '/mesh.json', encoding='utf-8')); raw = open(d + '/mesh.bin', 'rb').read(); l = h['parts'][0]['lods'][lod]; n, at = l['n'], l['at']; p = np.frombuffer(raw, '<f4', n * 3, at).reshape(-1, 3); nr = np.frombuffer(raw, '<f4', n * 3, at + 12 * n).reshape(-1, 3); uv = np.frombuffer(raw, '<f4', n * 2, at + 40 * n).reshape(-1, 2); o = at + 48 * n + (20 * n if l['skin'] else 0); I = np.frombuffer(raw, '<i4', l['t'], o).reshape(-1, 3); print(id, 'lod', lod, '顶点', n, '三角形', len(I), '法线长度', np.linalg.norm(nr, axis=1).min().round(3), 'UV', uv.min().round(3), uv.max().round(3), flush=True)
    if l['skin']: W = np.frombuffer(raw, '<f4', n * 4, at + 52 * n).reshape(-1, 4); print('  权重和', W.sum(1).min().round(3), W.sum(1).max().round(3), '骨骼', len(h['bones']))
    m = bpy.data.meshes.new(id); m.from_pydata(u2b(p).tolist(), [], I[:, [0, 2, 1]].tolist()); u = m.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', uv[I[:, [0, 2, 1]]].reshape(-1)); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); ob = bpy.data.objects.new(id, m); bpy.context.collection.objects.link(ob); return ob
reset(3)
for id in a[1:]:
    print({k: v for k, v in json.load(open(f'{HD}/{id}/mesh.json', encoding='utf-8'))['mats'][0].items()}, sorted((f, os.path.getsize(f'{HD}/{id}/{f}') // 1024) for f in os.listdir(f'{HD}/{id}'))); os.makedirs(f'{tmp}/{id}', exist_ok=True); subprocess.run([TEXCONV, '-nologo', '-y', '-ft', 'png', '-f', 'R8G8B8A8_UNORM', '-srgbi', '-srgbo', '-o', f'{tmp}/{id}', f'{HD}/{id}/body_c.dds'], capture_output=True); mt = material(id, rough=.5); t = mt.node_tree; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{tmp}/{id}/body_c.png'); t.links.new(i.outputs[0], t.nodes['Principled BSDF'].inputs['Base Color']); obs = []; big = id == 'mon_shog'
    # dds 第一行在最下面，读回来是上下颠倒的，把 V 翻过来
    mp = t.nodes.new('ShaderNodeUVMap'); s1 = t.nodes.new('ShaderNodeSeparateXYZ'); s2 = t.nodes.new('ShaderNodeCombineXYZ'); mm = t.nodes.new('ShaderNodeMath'); mm.operation = 'SUBTRACT'; mm.inputs[0].default_value = 1; t.links.new(mp.outputs[0], s1.inputs[0]); t.links.new(s1.outputs[0], s2.inputs[0]); t.links.new(s1.outputs[1], mm.inputs[1]); t.links.new(mm.outputs[0], s2.inputs[1]); t.links.new(s2.outputs[0], i.inputs[0])
    for k in range(3): o = load(id, k); o.data.materials.append(mt); o.location.x = (k - 1) * (3.2 if big else 2.1); o.rotation_euler.z = math.pi * .85 if big else -.35; obs.append(o)
    preview(f'{WORK}/clay/lod_{id}.png', target=(0, 0, 1), dist=17 if big else 10.5, angle=0, height=.1, size=(1500, 620), samples=10)
    for o in obs: bpy.data.objects.remove(o)
