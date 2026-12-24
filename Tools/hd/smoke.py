# 链路自检：把现有守夜人的顶点色烘成贴图，重新导出
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from fog import *
reset(); out = sys.argv[-1]; h = body('warden', 0); m = material('v'); t = m.node_tree; a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; t.links.new(a.outputs[0], t.nodes['Principled BSDF'].inputs['Base Color']); h.data.materials.append(m)
L = [decimate(h, n, f'l{i}') for i, n in enumerate((9000, 3000, 1200))]; unwrap(L[0]); L[1:] = [decimate(L[0], n) for n in (3000, 1200)]
mat = bake(L[0], [h], out, 'body', size=1024, samples=8); mat['sheen'] = .6; export(out, [('body', 0, L)], [mat], skel='body', bind='warden')
for x in L: x.hide_render = True
preview(os.path.join(out, 'preview.png'), samples=8)
