"""道具组公用：读 Poly Haven 源模型、节点小语言（做旧、锈、盐渍）、去掉看不见的面、低模、烘焙、出成品"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from fog import *
from fog import _pix, _img
import time, functools; print = functools.partial(print, flush=True)
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
WORK = 'D:/Unity/_work/props'; SRC = WORK + '/src'; HD = WORK + '/hd'; NOBAKE = bool(os.environ.get('NOBAKE')); DRAFT = bool(os.environ.get('DRAFT'))   # 环境变量：DRAFT=1 先出半尺寸草稿；NOBAKE=1 沿用已有贴图，只重做网格和 mesh.json

# ---------- 源模型 ----------
def flat(o):   # 把物体变换写进网格
    if o.data.users > 1: o.data = o.data.copy()
    o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix.Identity(4); return o
def load(asset, turn=True):
    """读 gltf；turn：绕竖轴转 180 度，和 fog.herd 的坐标一致。返回 {物体名: 物体}"""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{SRC}/{asset}/{asset}.gltf', import_shading='NORMALS'); new = [o for o in bpy.data.objects if o not in old]; ms = [o for o in new if o.type == 'MESH']; R = Matrix.Rotation(math.pi, 4, 'Z')
    for o in ms: flat(o); (o.data.transform(R) if turn else None)
    for o in new:
        if o.type != 'MESH': bpy.data.objects.remove(o)
    return {o.name: o for o in ms}
def split(o):   # 按材质拆开，返回 {材质名: 物体}
    select(o); old = set(bpy.data.objects); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT'); L = [o] + [x for x in bpy.data.objects if x not in old]; return {x.data.materials[0].name if len(x.data.materials) == 1 else x.data.materials[x.data.polygons[0].material_index].name: x for x in L if len(x.data.polygons)}
def bbox(*obs): P = np.concatenate([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in obs]); return P.min(0), P.max(0)
def one_mat(o, m): o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); return o

# ---------- 节点小语言 ----------
class G:
    """g = G('名字')；所有函数返回插口，可以和数字、颜色元组混用。最后 g.out(颜色, 粗糙, 金属, 法线, 自发光)"""
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = s.t.nodes['Principled BSDF']; s.geo = s.t.nodes.new('ShaderNodeNewGeometry'); sp = s.t.nodes.new('ShaderNodeSeparateXYZ'); s.t.links.new(s.geo.outputs['Position'], sp.inputs[0]); s.x, s.y, s.z = sp.outputs; sn = s.t.nodes.new('ShaderNodeSeparateXYZ'); s.t.links.new(s.geo.outputs['Normal'], sn.inputs[0]); s.nx, s.ny, s.nz = sn.outputs; s.P = s.geo.outputs['Position']; s.N = s.geo.outputs['Normal']
    def put(s, i, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
        elif hasattr(i.default_value, '__len__'): i.default_value = (list(v) + [1])[:len(i.default_value)] if hasattr(v, '__len__') else [v] * len(i.default_value)
        else: i.default_value = v
    def math(s, op, *a):
        n = s.t.nodes.new('ShaderNodeMath'); n.operation = op
        for i, v in zip(n.inputs, a): s.put(i, v)
        return n.outputs[0]
    def add(s, a, b): return s.math('ADD', a, b)
    def sub(s, a, b): return s.math('SUBTRACT', a, b)
    def mul(s, *a):
        r = a[0]
        for b in a[1:]: r = s.math('MULTIPLY', r, b)
        return r
    def max(s, *a):
        r = a[0]
        for b in a[1:]: r = s.math('MAXIMUM', r, b)
        return r
    def min(s, a, b): return s.math('MINIMUM', a, b)
    def inv(s, a): return s.math('SUBTRACT', 1., a)
    def ss(s, x, lo, hi, a=0., b=1., soft=True):   # lo→hi 平滑映射到 a→b，可以 lo>hi
        n = s.t.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP' if soft else 'LINEAR'; n.clamp = True
        if lo > hi: lo, hi, a, b = hi, lo, b, a
        for i, v in zip(n.inputs, (x, lo, hi, a, b)): s.put(i, v)
        return n.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        n = s.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode; n.clamp_factor = True; s.put(n.inputs[0], f); s.put(n.inputs[6], a); s.put(n.inputs[7], b); return n.outputs[2]
    def lerp(s, f, a, b):
        n = s.t.nodes.new('ShaderNodeMix'); n.data_type = 'FLOAT'; s.put(n.inputs[0], f); s.put(n.inputs[2], a); s.put(n.inputs[3], b); return n.outputs[0]
    def tint(s, c, k): return s.mix(1., c, k, 'MULTIPLY')   # 颜色乘；k 可以是数字
    def scale(s, v, k): n = s.t.nodes.new('ShaderNodeVectorMath'); n.operation = 'MULTIPLY'; s.put(n.inputs[0], v); s.put(n.inputs[1], k); return n.outputs[0]
    def shift(s, v, k): n = s.t.nodes.new('ShaderNodeVectorMath'); n.operation = 'ADD'; s.put(n.inputs[0], v); s.put(n.inputs[1], k); return n.outputs[0]
    def noise(s, k, detail=4, rough=.6, vec=None, warp=0.):
        n = s.t.nodes.new('ShaderNodeTexNoise'); s.put(n.inputs['Vector'], vec if vec is not None else s.P); n.inputs['Scale'].default_value = k; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = warp; return n.outputs[0]
    def cells(s, k, vec=None, feature='F1', rand=1.): n = s.t.nodes.new('ShaderNodeTexVoronoi'); n.feature = feature; s.put(n.inputs['Vector'], vec if vec is not None else s.P); n.inputs['Scale'].default_value = k; n.inputs['Randomness'].default_value = rand; return n
    def tex(s, f, data=False, vec=None, box=0.):
        n = s.t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f, check_existing=True); n.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
        if vec is not None: s.put(n.inputs[0], vec)
        if box: n.projection = 'BOX'; n.projection_blend = box
        return n.outputs[0]
    def sep(s, c): n = s.t.nodes.new('ShaderNodeSeparateColor'); s.put(n.inputs[0], c); return n.outputs[0], n.outputs[1], n.outputs[2]
    def lum(s, c): n = s.t.nodes.new('ShaderNodeRGBToBW'); s.put(n.inputs[0], c); return n.outputs[0]
    def hsv(s, c, h=.5, sat=1., v=1.): n = s.t.nodes.new('ShaderNodeHueSaturation'); s.put(n.inputs['Color'], c); s.put(n.inputs['Hue'], h); s.put(n.inputs['Saturation'], sat); s.put(n.inputs['Value'], v); return n.outputs[0]
    def attr(s, name): n = s.t.nodes.new('ShaderNodeAttribute'); n.attribute_name = name; return n.outputs['Fac']
    def attrc(s, name): n = s.t.nodes.new('ShaderNodeAttribute'); n.attribute_name = name; return n.outputs['Color']
    def ao(s, d, inside=False, local=False): n = s.t.nodes.new('ShaderNodeAmbientOcclusion'); n.samples = 2; n.inside = inside; n.only_local = local; n.inputs['Distance'].default_value = d; return n.outputs['AO']
    def edge(s, d=.006): return s.ss(s.inv(s.ao(d, True, True)), .12, .5)   # 凸边：磨损
    def cavity(s, d=.02): return s.ss(s.inv(s.ao(d)), .15, .6)               # 凹缝：积垢
    def nmap(s, c, k=1., uv=None): n = s.t.nodes.new('ShaderNodeNormalMap'); s.put(n.inputs['Strength'], k); s.put(n.inputs['Color'], c); (setattr(n, 'uv_map', uv) if uv else None); return n.outputs[0]
    def bump(s, h, d=.001, k=1., nor=None):
        n = s.t.nodes.new('ShaderNodeBump'); s.put(n.inputs['Height'], h); n.inputs['Distance'].default_value = d; s.put(n.inputs['Strength'], k); (s.put(n.inputs['Normal'], nor) if nor is not None else None); return n.outputs[0]
    def out(s, c, r, m, n=None, e=None):
        s.put(s.b.inputs['Base Color'], c); s.put(s.b.inputs['Roughness'], r); s.put(s.b.inputs['Metallic'], m); (s.put(s.b.inputs['Normal'], n) if n is not None else None)
        s.put(s.b.inputs['Emission Color'], e if e is not None else (0, 0, 0))
        s.b.inputs['Emission Strength'].default_value = 1; return s.m
    def ph(s, asset, stem, res='2k', nk=1.):   # Poly Haven 一套贴图：颜色、粗糙、金属、法线、自带遮蔽
        d = f'{SRC}/{asset}/textures/{stem}'; a = s.sep(s.tex(f'{d}_arm_{res}.jpg', True)) if os.path.exists(f'{d}_arm_{res}.jpg') else (1., s.lum(s.tex(f'{d}_rough_{res}.jpg', True)), 0.); return s.tex(f'{d}_diff_{res}.jpg'), a[1], a[2], s.nmap(s.tex(f'{d}_nor_gl_{res}.jpg', True), nk), a[0]
    # 常用做旧
    def rusty(s, c, r, m, f, k=60):   # f：锈的程度 0~1
        n = s.noise(k, 6, .7); q = s.ss(s.add(s.mul(f, 1.5), s.mul(s.sub(n, .5), 1.4)), .35, .8); q = s.mul(q, s.ss(f, 0, .12)); rc = s.mix(s.noise(k * 2.7, 5, .7), (.034, .018, .012), (.125, .058, .027)); return s.mix(q, c, rc), s.lerp(q, r, s.ss(n, .3, .7, .78, .95)), s.lerp(q, m, .08), q
def attr_set(o, name, a): (o.data.attributes.get(name) and o.data.attributes.remove(o.data.attributes[name])); o.data.attributes.new(name, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(a, np.float32))
def verts(o): a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def norms(o): a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('normal', a); return a.reshape(-1, 3)
def streaks(o, src, long=.14, wide=.008, name='drip'):
    """从 src（锈源点，N×3）往下淌的痕迹写成顶点属性；o 要足够密"""
    k = KDTree(len(src)); q = long / wide
    for i, p in enumerate(src): k.insert((p[0], p[1], p[2] / q), i)
    k.balance(); V = verts(o); out = np.zeros(len(V), np.float32)
    for i, v in enumerate(V):
        for up in (.15, .5, .85):   # 在上方几个高度找最近的锈源
            p, j, d = k.find((v[0], v[1], (v[2] + long * up) / q)); s = src[j]; h = s[2] - v[2]
            if h < -wide: continue
            a = max(0, 1 - math.hypot(s[0] - v[0], s[1] - v[1]) / wide) * max(0, 1 - max(h, 0) / long); out[i] = max(out[i], a)
    attr_set(o, name, out)

# ---------- 网格 ----------
def dense(o, size):   # 细分到边长约 size，形状不变（给顶点属性用）
    bm = bmesh.new(); bm.from_mesh(o.data)
    for _ in range(9):
        E = [e for e in bm.edges if e.calc_length() > size * 1.5]
        if not E or len(bm.faces) > 900000: break
        bmesh.ops.subdivide_edges(bm, edges=E, cuts=1, use_grid_fill=False); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(o.data); bm.free(); return o
def weld(o, d=1e-5): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=d); bm.to_mesh(o.data); bm.free(); return o
def cull_hidden(o, others=(), rays=96, floor=None):
    """删掉从外面怎么都看不到的面。floor：低于这个高度且朝下的面也删（贴地看不见）"""
    T = [BVHTree.FromPolygons([x.matrix_world @ v.co for v in x.data.vertices], [p.vertices[:] for p in x.data.polygons]) for x in (o, *others)]; rng = np.random.default_rng(1); D = rng.normal(size=(rays, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; D = [Vector(d) for d in D]; bm = bmesh.new(); bm.from_mesh(o.data); kill = []
    for f in bm.faces:
        n = f.normal; c0 = f.calc_center_median(); ok = False
        if floor is not None and n.z < -.9 and c0.z < floor: kill.append(f); continue
        P = [c0] + [c0.lerp(v.co, k) for k in (.8, .97, .5) for v in f.verts] + [c0.lerp((e.verts[0].co + e.verts[1].co) / 2, .96) for e in f.edges]
        for i, d in enumerate(D):
            if d.dot(n) <= .05: d = -d
            if d.dot(n) <= .05: continue
            p = P[i % len(P)] + n * 2e-4
            if all(t.ray_cast(p, d)[0] is None for t in T): ok = True; break
        if not ok: kill.append(f)
    k = len(kill); bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free(); print('  看不见的面', k); return o
def lowpoly(o, target, angle=40, name='low', keep_uv=True, flatten=0., sharp=True):
    """塌边简化；先合并接缝处重复点。flatten>0：先把共面的小面并掉（度）"""
    n = copy(o, name); weld(n)
    if n.data.has_custom_normals: select(n); bpy.ops.mesh.customdata_custom_splitnormals_clear()
    if flatten: m = n.modifiers.new('p', 'DECIMATE'); m.decimate_type = 'DISSOLVE'; m.angle_limit = math.radians(flatten); m.delimit = {'UV', 'MATERIAL', 'SHARP'} if keep_uv else {'SHARP'}; n = apply_mods(n)
    k = target / max(tris(n), 1)
    if k < 1: m = n.modifiers.new('d', 'DECIMATE'); m.ratio = k; m.use_collapse_triangulate = True; n = apply_mods(n)
    shade(n, angle); n.name = name; print('  低模', name, tris(n)); return n
def shade(o, angle=40):
    select(o); bpy.ops.object.shade_smooth()
    if angle < 180: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle), keep_sharp_edges=False)
def repack(o, margin=.002, rotate=True, scale=True):
    """重新摆放现有 UV 岛：互不重叠，密度一致"""
    select(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); (bpy.ops.uv.average_islands_scale() if scale else None); bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=rotate, rotate_method='CARDINAL', scale=True, merge_overlap=False, margin_method='FRACTION', margin=margin, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    if scale and uv_use(o) < .28: print('  原 UV 摆不下，改用自动展开', round(uv_use(o), 3)); unwrap(o, 60, .001); return repack(o, margin, rotate, False)   # 有退化面时岛会被放得极大
    return o
def uv_use(o): uv = np.array([l.uv[:] for l in o.data.uv_layers.active.data]); o.data.calc_loop_triangles(); T = np.array([uv[list(t.loops)] for t in o.data.loop_triangles]); e, f = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; return float(np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]).sum() / 2)
def tubeline(pts, r, n=7, name='tube'):   # 沿折线的管子，转角处取平分面；远景外形用
    P = [Vector(p) for p in pts]; bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); R = []; u = None
    for i, p in enumerate(P):
        a = (p - P[i - 1]).normalized() if i else (P[1] - p).normalized(); b = (P[i + 1] - p).normalized() if i < len(P) - 1 else a; t = (a + b).normalized(); k = 1 / max(.5, t.dot(a)); u = (u or (Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((1, 0, 0)))); u = (u - t * u.dot(t)).normalized(); v = t.cross(u); R.append([bm.verts.new(p + (u * math.cos(2 * math.pi * j / n) + v * math.sin(2 * math.pi * j / n) * k) * r) for j in range(n)])
    for i in range(len(P) - 1): [bm.faces.new((R[i][j], R[i][(j + 1) % n], R[i + 1][(j + 1) % n], R[i + 1][j])) for j in range(n)]
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); return o
def plug(p, d, r, h, n=7):   # 法兰盘：p 是外端面中心，d 朝外
    d = Vector(d); o = lathe([(r, -h), (r, 0)], n)[0]; c = disc(r, 0, n); o = join([o, c], 'plug'); weld(o); o.data.transform(Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); return o
def tiny(o):   # 占位的极小三角形：让某个部件在另一级里看不见
    c = np.mean(bbox(o), 0); bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); f = bm.faces.new([bm.verts.new((c[0] + a * 1e-4, c[1], c[2] + b * 1e-4)) for a, b in ((0, 0), (1, 0), (0, 1))])
    for l, q in zip(f.loops, ((0, 0), (1, 0), (0, 1))): l[uv].uv = q
    m = bpy.data.meshes.new('tiny'); bm.to_mesh(m); bm.free(); t = bpy.data.objects.new('tiny', m); bpy.context.collection.objects.link(t); return t
def lod1(low, target, angle=55):
    """简化到 target；碎件太多塌不动时先丢掉最小的几块"""
    n = decimate(low, target, 'lod1')
    for _ in range(12):
        if tris(n) <= target * 1.02: break
        bm = bmesh.new(); bm.from_mesh(n.data); seen, L = set(), []
        for f in bm.faces:
            if f in seen: continue
            st, g = [f], []; seen.add(f)
            while st: a = st.pop(); g.append(a); [(seen.add(b), st.append(b)) for e in a.edges for b in e.link_faces if b not in seen]
            L.append((sum(x.calc_area() for x in g) / len(g) ** .3, g))
        L.sort(key=lambda x: x[0]); over = tris(n) - target; kill = []
        for _, g in L[:-1]:
            if over <= 0: break
            kill += g; over -= len(g)
            if len(kill) > (tris(n) - target) * .5 + 12: break
        bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(n.data); bm.free(); k = decimate(n, target, 'lod1'); bpy.data.objects.remove(n); n = k
    shade(n, angle); print('  简化模型', tris(n)); return n
def density(o, size):
    uv = np.array([l.uv[:] for l in o.data.uv_layers.active.data]); o.data.calc_loop_triangles(); a = b = 0
    for t in o.data.loop_triangles: u = uv[list(t.loops)]; e, f = u[1] - u[0], u[2] - u[0]; a += abs(e[0] * f[1] - e[1] * f[0]) / 2; b += t.area
    print(f'  UV 利用 {a:.2f}，{size * math.sqrt(a / b) / 100:.1f} 像素/厘米')

def lathe(prof, segs, name='lathe', turn=0., stretch=1.25, gap=.03, arc=None, bend=None):
    """旋转体：prof=[(半径, 高度)] 从下到上。展开成左右两半两条，UV 单位是米（之后 repack 或自己摆）。arc：每个剖面点的 v 坐标（不同细分共用贴图时给同一套），bend(角度)→半径微调"""
    P = np.array(prof, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) if arc is None else np.array(arc, float); W = math.pi * P[:, 0].max() * stretch; bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); A = [turn + 2 * math.pi * i / segs for i in range(segs)]
    R = [[bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for a in A] for r, z in prof]
    for j in range(len(P) - 1):
        for i in range(segs):
            k = (i + 1) % segs; f = bm.faces.new((R[j][i], R[j][k], R[j + 1][k], R[j + 1][i])); h = i * 2 // segs; u = (i * 2 / segs - h) * W, ((i + 1) * 2 / segs - h) * W
            for l, q in zip(f.loops, ((u[0], L[j]), (u[1], L[j]), (u[1], L[j + 1]), (u[0], L[j + 1]))): l[uv].uv = (q[0], q[1] + h * (L[-1] + gap))
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); return o, W, 2 * L[-1] + gap, L
def disc(r, z, segs, name='disc', turn=0., c=(0, 0), uvat=(0, 0), k=1., rings=0):
    """朝上的圆盘，UV 放在 uvat 为圆心、k 倍米"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); V = [bm.verts.new((c[0] + r * math.cos(turn + 2 * math.pi * i / segs), c[1] + r * math.sin(turn + 2 * math.pi * i / segs), z)) for i in range(segs)]; f = bm.faces.new(V)
    for l in f.loops: l[uv].uv = (uvat[0] + (l.vert.co.x - c[0]) * k, uvat[1] + (l.vert.co.y - c[1]) * k)
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); return o
def uv_fit(o, W): a = np.empty(len(o.data.loops) * 2, np.float32); u = o.data.uv_layers.active.data; u.foreach_get('uv', a); u.foreach_set('uv', a / W)

# ---------- 烘焙 ----------
def bakes(low, highs, out, name, size=2048, extrude=.01, ray=.03, emit=False, samples=(6, 5, 32), post=None, ao_k=1., margin=16):
    """烘成 _c/_n/_m[/_e]。post(dict) 可以在压缩前改数组：c n ao r m e（高×宽，线性）。samples：颜色类、法线、遮蔽"""
    if NOBAKE and os.path.exists(f'{out}/{name}_c.dds'): return next(dict(m) for m in json.load(open(f'{out}/mesh.json', encoding='utf-8'))['mats'] if m['name'] == name)
    t0 = time.time(); os.makedirs(out, exist_ok=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; own = list(highs) == [low]; keep = list(low.data.materials)
    if not own: one_mat(low, bpy.data.materials.new('bake')); low.data.materials[0].use_nodes = True
    b = s.render.bake; b.use_selected_to_active = not own; b.cage_extrusion = extrude; b.max_ray_distance = ray; b.margin = margin; b.margin_type = 'EXTEND'; b.use_clear = True; b.normal_space = 'TANGENT'; mats = {m for h in highs for m in h.data.materials if m}
    hide = [o for o in bpy.data.objects if o.type == 'MESH' and o is not low and o not in highs and not o.hide_render]
    for o in hide: o.hide_render = True
    def run(kind, data, n):
        s.cycles.samples = n; img = _img(kind, size, data); nodes = []
        for m in set(low.data.materials): k = m.node_tree.nodes.new('ShaderNodeTexImage'); k.image = img; m.node_tree.nodes.active = k; nodes.append((m, k))
        select(*(highs if own else [*highs, low]), active=low); bpy.ops.object.bake(type=kind); p = _pix(img); print(f'    {kind} {time.time() - t0:.0f}s')
        for m, k in nodes: m.node_tree.nodes.remove(k)
        bpy.data.images.remove(img); return p
    def channel(sock):   # 'rm'：粗糙和金属一次烘；'nor'：只留法线，跳过颜色节点，快很多
        undo = []
        for m in mats:
            t = m.node_tree; p = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); new = []
            def wire(src, dst):
                if src.links: t.links.new(src.links[0].from_socket, dst)
                elif hasattr(dst.default_value, '__len__'): v = src.default_value; dst.default_value = (tuple(v) + (1,))[:4] if hasattr(v, '__len__') else (v, v, v, 1)
                else: dst.default_value = src.default_value
            if sock == 'nor':
                e = t.nodes.new('ShaderNodeBsdfDiffuse'); new.append(e)
                if p.inputs['Normal'].links: t.links.new(p.inputs['Normal'].links[0].from_socket, e.inputs['Normal'])
            else:
                e = t.nodes.new('ShaderNodeEmission'); new.append(e)
                if sock == 'rm': k = t.nodes.new('ShaderNodeCombineColor'); new.append(k); wire(p.inputs['Roughness'], k.inputs[0]); wire(p.inputs['Metallic'], k.inputs[1]); t.links.new(k.outputs[0], e.inputs['Color'])
                else: wire(p.inputs[sock], e.inputs['Color'])
            t.links.new(e.outputs[0], o.inputs['Surface']); undo.append((t, new, p, o))
        q = run('NORMAL', True, samples[1]) if sock == 'nor' else run('EMIT', sock != 'Base Color', samples[0])
        for t, new, p, o in undo: t.links.new(p.outputs[0], o.inputs['Surface']); [t.nodes.remove(e) for e in new]
        return q
    if DRAFT: size //= 2; samples = (4, 4, 16)
    rm = channel('rm'); A = dict(c=channel('Base Color')[..., :3], r=rm[..., 0], m=rm[..., 1], n=channel('nor')[..., :3])
    keep_h = [(h, list(h.data.materials)) for h in highs]   # 遮蔽只看形状，换成素材质，快很多
    if not own: plain = bpy.data.materials.new('plain'); [h.data.materials.__setitem__(i, plain) for h in highs for i in range(len(h.data.materials))]
    A['ao'] = run('AO', True, samples[2])[..., 0]
    if not own: [h.data.materials.__setitem__(i, m) for h, M in keep_h for i, m in enumerate(M)]
    A['ao'] = 1 - (1 - A['ao']) * ao_k
    if emit: A['e'] = channel('Emission Color')[..., :3]
    if post: post(A)
    res = dict(name=name, c=f'{name}_c.dds', n=f'{name}_n.dds', m=f'{name}_m.dds', rough=1, metal=1); save_dds(A['c'], f'{out}/{name}_c.dds', srgb=True, linear=True, alpha=A.get('a')); save_dds(A['n'], f'{out}/{name}_n.dds', normal=True); save_dds(np.stack([A['ao'], A['r'], A['m']], -1), f'{out}/{name}_m.dds')
    if emit: k = max(float(A['e'].max()), 1e-3); save_dds(np.clip(A['e'] / k, 0, 1), f'{out}/{name}_e.dds', srgb=True, linear=True); res.update(e=f'{name}_e.dds', emissive=[k] * 3)
    if not own: low.data.materials.clear(); [low.data.materials.append(x) for x in keep if x]
    for o in hide: o.hide_render = False
    print(f'  烘焙 {name} {size} 用时 {time.time() - t0:.0f} 秒，平均颜色 {A["c"].reshape(-1, 3).mean(0).round(3)}'); return res
def clean(out):   # 成品目录里只留规范允许的文件
    if os.path.isdir(out) and not NOBAKE: [os.remove(os.path.join(out, f)) for f in os.listdir(out)]
    os.makedirs(out, exist_ok=True); return out
def args(): return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
