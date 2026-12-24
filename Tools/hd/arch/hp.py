"""高模小工具：往一张 4×4 单位（2048 像素）的图版上摆高模，正交渲染出高度和材质编号。局部坐标：x 右，y 上，z 朝外，单位米。"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from fog import *
import random
N = 2048; S = 4.0
class Sheet:
    def __init__(s, name, seed=1): s.name = name; s.v = []; s.f = []; s.i = []; s.n = 0; s.rect = {}; s.top = S; s.R = random.Random(seed); s.o = (0, 0, 1); s.crv = []
    # ----- 版面 -----
    def strip(s, name, h, fn):   # 横向可平铺的一条，512 像素/米
        s.top -= h; s.o = (0, s.top, 1); s.rect[name] = [0, s.top / S, 1, (s.top + h) / S, S, h]; fn(s, h)
    def piece(s, name, px, py, w, h, k, fn):   # 单件：左下角像素坐标，尺寸（米），k 像素/米
        q = k / 512; s.o = (px / 512, py / 512, q); s.rect[name] = [px / N, py / N, (px + w * k) / N, (py + h * k) / N, w, h]; fn(s, w, h)
    # ----- 几何 -----
    def add(s, v, f, i): ox, oy, q = s.o; v = np.asarray(v, float) * q + (ox, oy, 0); s.v.append(v); s.f += [tuple(a + s.n for a in q_) for q_ in f]; s.i += [i] * len(f); s.n += len(v)
    def bm(s, bm, i): bm.verts.index_update(); s.add([v.co[:] for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], i); bm.free()
    def box(s, x0, y0, x1, y1, z0, z1, i, b=.006, tilt=0, seg=2, rot=0):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); w, h, d = x1 - x0, y1 - y0, z1 - z0
        for v in bm.verts: v.co = Vector((v.co.x * w, v.co.y * h, v.co.z * d))
        if b: b = min(b, w * .45, h * .45, d * .9); bmesh.ops.bevel(bm, geom=[e for e in bm.edges if max(v.co.z for v in e.verts) > 0], offset=b, segments=seg, profile=.5, affect='EDGES')
        c, t = math.cos(rot), math.sin(rot)
        for v in bm.verts: x, y, z = v.co; z += tilt * (y / h) ; v.co = Vector((x * c - y * t + (x0 + x1) / 2, x * t + y * c + (y0 + y1) / 2, z + (z0 + z1) / 2))
        s.bm(bm, i)
    def prof(s, x0, x1, pts, i, n=1):   # 剖面 (y,z) 沿 x 拉伸
        v = [(x0 + (x1 - x0) * a / n, y, z) for a in range(n + 1) for y, z in pts]; m = len(pts); s.add(v, [(a * m + k, a * m + k + 1, a * m + m + k + 1, a * m + m + k) for a in range(n) for k in range(m - 1)], i)
    def ring(s, x0, y0, x1, y1, pts, i):   # 矩形线脚：剖面 (向内偏移, z)
        v = []; m = len(pts)
        for cx, cy in ((0, 0), (1, 0), (1, 1), (0, 1)):
            for d, z in pts: v.append(((x1 - d) if cx else (x0 + d), (y1 - d) if cy else (y0 + d), z))
        s.add(v, [(c * m + k, c * m + k + 1, (c + 1) % 4 * m + k + 1, (c + 1) % 4 * m + k) for c in range(4) for k in range(m - 1)], i)
    def dome(s, x, y, z, rx, h, i, ry=None, n=16, m=6, p=1.):
        ry = ry or rx; v = [(x, y, z + h)]; f = []
        for a in range(1, m + 1): t = a / m * math.pi / 2; v += [(x + rx * math.sin(t) * math.cos(b / n * 2 * math.pi), y + ry * math.sin(t) * math.sin(b / n * 2 * math.pi), z + h * math.cos(t) ** p) for b in range(n)]
        f += [(0, 1 + b, 1 + (b + 1) % n) for b in range(n)]; f += [(1 + (a - 1) * n + b, 1 + a * n + b, 1 + a * n + (b + 1) % n, 1 + (a - 1) * n + (b + 1) % n) for a in range(1, m) for b in range(n)]; s.add(v, f, i)
    def rev(s, x, y, pts, i, n=32, arc=(0, 2 * math.pi), sy=1):   # 绕 (x,y) 旋转的圆形线脚：剖面 (半径, z)
        full = arc[1] - arc[0] > 6.28; c = n if full else n + 1; m = len(pts); v = [(x + r * math.cos(arc[0] + (arc[1] - arc[0]) * a / n), y + sy * r * math.sin(arc[0] + (arc[1] - arc[0]) * a / n), z) for a in range(c) for r, z in pts]; s.add(v, [(a * m + k, a * m + k + 1, (a + 1) % c * m + k + 1, (a + 1) % c * m + k) for a in range(n) for k in range(m - 1)], i)
    def _curve(s, splines, i, dim, ext, bev, z, cyc, res=3):
        cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = dim; cu.bevel_depth = bev; cu.bevel_resolution = res; cu.extrude = ext
        if dim == '2D': cu.fill_mode = 'BOTH'
        for pts in splines:
            sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = cyc
            for p, q in zip(sp.points, pts): p.co = (q[0], q[1], q[2] if len(q) > 2 else 0, 1); p.radius = q[3] if len(q) > 3 else 1
        o = bpy.data.objects.new('c', cu); bpy.context.collection.objects.link(o); d = bpy.context.evaluated_depsgraph_get(); m = o.evaluated_get(d).to_mesh(); s.add([(v.co.x, v.co.y, v.co.z + z) for v in m.vertices], [tuple(p.vertices) for p in m.polygons], i); bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    def shape(s, outs, z0, z1, i, b=.006):   # 闭合轮廓的浮雕（第一条是外框，后面的可以是洞）
        if not hasattr(outs[0][0], '__len__'): outs = [outs]
        h = (z1 - z0) / 2; b = min(b, h * .95); s._curve([inset(o, b) if k == 0 else o for k, o in enumerate(outs)], i, '2D', h - b, b, (z0 + z1) / 2, True)
    def tube(s, pts, r, i, cyc=False, z=0): s._curve([pts], i, '3D', 0, r, z, cyc)
    # ----- 渲染 -----
    def render(s, tmp):
        ids = sorted(set(s.i)); m = bpy.data.meshes.new(s.name); m.from_pydata(np.concatenate(s.v).tolist(), [], s.f); m.polygons.foreach_set('material_index', [ids.index(k) for k in s.i]); o = bpy.data.objects.new(s.name, m); bpy.context.collection.objects.link(o); m.transform(Matrix.Translation((-2, -2, 0)))
        for k in ids: q = bpy.data.materials.new(f'id{k}'); q.pass_index = k; m.materials.append(q)
        sc = bpy.context.scene; c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); c.location = (0, 0, 10); c.data.type = 'ORTHO'; c.data.ortho_scale = S; sc.camera = c; r = sc.render; r.resolution_x = r.resolution_y = N; r.resolution_percentage = 100; sc.cycles.samples = 1; sc.cycles.pixel_filter_type = 'BOX'; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False; sc.cycles.max_bounces = 0
        vl = bpy.context.view_layer; vl.use_pass_z = True; vl.use_pass_material_index = True; sc.use_nodes = True; t = sc.node_tree; t.nodes.clear(); rl = t.nodes.new('CompositorNodeRLayers'); fo = t.nodes.new('CompositorNodeOutputFile'); fo.base_path = tmp; fo.format.file_format = 'OPEN_EXR'; fo.format.color_depth = '32'; fo.file_slots.clear()
        for k, p in (('z', 'Depth'), ('i', 'IndexMA')): fo.file_slots.new(s.name + '_' + k); t.links.new(rl.outputs[p], fo.inputs[-1])
        r.filepath = os.path.join(tmp, s.name + '_beauty.png'); bpy.ops.render.render(write_still=False); g = lambda k: load_image(os.path.join(tmp, f'{s.name}_{k}0001.exr'))[..., 0]; z = 10 - g('z'); i = np.rint(g('i')).astype(int); z[i == 0] = 0; print(s.name, '高模三角形约', sum(len(f) - 2 for f in s.f)); bpy.data.objects.remove(o); return z.astype(np.float32), i
def inset(p, d):   # 轮廓整体内缩，抵消曲线倒角的外扩
    p = [Vector(q[:2]) for q in p]; n = len(p); A = sum(p[k].x * p[(k + 1) % n].y - p[(k + 1) % n].x * p[k].y for k in range(n)); sg = 1 if A > 0 else -1; o = []
    for k in range(n):
        a, b = (p[k] - p[k - 1]), (p[(k + 1) % n] - p[k])
        if a.length < 1e-6 or b.length < 1e-6: o.append(p[k]); continue
        a.normalize(); b.normalize(); m = Vector((-(a.y + b.y), a.x + b.x)) * sg; l = m.length; m = m / l if l > 1e-6 else Vector((0, 0)); o.append(p[k] + m * d / max(.5, l / 2))
    return [tuple(q) for q in o]
def smooth(p, n=6, cyc=True):   # Catmull-Rom
    o = []; m = len(p); g = (lambda k: p[k % m]) if cyc else (lambda k: p[max(0, min(m - 1, k))])
    for k in range(m if cyc else m - 1):
        a, b, c, d = (np.array(g(k + j), float) for j in (-1, 0, 1, 2)); o += [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for t in np.arange(n) / n]
    return o if cyc else o + [tuple(p[-1])]
def circ(x, y, r, n=32, a0=0, a1=2 * math.pi, ry=None): return [(x + r * math.cos(a0 + (a1 - a0) * k / n), y + (ry or r) * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n if a1 - a0 > 6.28 else n + 1)]
def arcp(cy, cz, r, a0, a1, n=8): return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
