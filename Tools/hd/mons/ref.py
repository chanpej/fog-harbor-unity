# 参考：把现有怪物逐个渲染出来，并打印关节位置、尺寸
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..')); from fog import *
reset(3); out = 'D:/Unity/_work/mons/ref'
r = skeleton('body')
for b in r.data.bones: print('J', b.name, '|', b.parent.name if b.parent else '-', '|', *[round(float(x), 3) for x in b.head_local], '->', *[round(float(x), 3) for x in b.tail_local])
for n in ('deep', 'brute', 'lure', 'cult', 'shog', 'under0', 'warden'):
    o = body(n); c = np.array([v.co for v in o.data.vertices]); print('SIZE', n, tris(o), c.min(0).round(3), c.max(0).round(3))
    m = material('v' + n); t = m.node_tree; a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; t.links.new(a.outputs[0], t.nodes['Principled BSDF'].inputs['Base Color']); o.data.materials.append(m)
    h = float(c[:, 2].max())
    for a_, k in ((0, 'f'), (90, 's')): preview(f'{out}/{n}_{k}.png', target=(0, 0, float(c[:, 2].min() + h) / 2), dist=max(h, 1.5) * 2.1, angle=a_, height=.1, size=(500, 700), samples=8)
    bpy.data.objects.remove(o)
