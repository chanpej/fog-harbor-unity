"""手臂和武器共用的小工具：节点表达式、向量化噪声、细分取点、绑定空间反算、装配导出。"""
from grip import *
WORK = 'D:/Unity/_work/arms/'; TEX = WORK + 'dl/tex/'

# ---------- 节点表达式：S 对象之间直接加减乘除 ----------
class S:
    def __init__(s, nt, sock): s.t, s.k = nt, sock
    def _m(s, op, *a, clamp=False):
        n = s.t.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, x in enumerate((s, *a)):
            if isinstance(x, S): s.t.links.new(x.k, n.inputs[i])
            else: n.inputs[i].default_value = x
        return S(s.t, n.outputs[0])
    def __add__(s, o): return s._m('ADD', o)
    __radd__ = __add__
    def __sub__(s, o): return s._m('SUBTRACT', o)
    def __rsub__(s, o): return (s * -1) + o
    def __mul__(s, o): return s._m('MULTIPLY', o)
    __rmul__ = __mul__
    def __truediv__(s, o): return s._m('DIVIDE', o)
    def __neg__(s): return s * -1
    def abs(s): return s._m('ABSOLUTE')
    def min(s, o): return s._m('MINIMUM', o)
    def max(s, o): return s._m('MAXIMUM', o)
    def pow(s, o): return s._m('POWER', o)
    def sin(s): return s._m('SINE')
    def frac(s): return s._m('FRACT')
    def sat(s): return s._m('ADD', 0., clamp=True)
    def step(s, a, b):
        """平滑阶梯：a 处为 0，b 处为 1（a 可以大于 b）"""
        n = s.t.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; s.t.links.new(s.k, n.inputs[0]); lo, hi = min(a, b), max(a, b); n.inputs[1].default_value = lo; n.inputs[2].default_value = hi; n.inputs[3].default_value = 0 if a < b else 1; n.inputs[4].default_value = 1 if a < b else 0; return S(s.t, n.outputs[0])
class Mat:
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = s.t.nodes['Principled BSDF']
    def attr(s, n, vec=False): a = s.t.nodes.new('ShaderNodeAttribute'); a.attribute_name = n; return S(s.t, a.outputs['Vector' if vec else 'Fac'])
    def xyz(s, v): n = s.t.nodes.new('ShaderNodeSeparateXYZ'); s.t.links.new(v.k, n.inputs[0]); return [S(s.t, n.outputs[i]) for i in range(3)]
    def vec(s, x, y, z):
        n = s.t.nodes.new('ShaderNodeCombineXYZ')
        for i, c in enumerate((x, y, z)):
            if isinstance(c, S): s.t.links.new(c.k, n.inputs[i])
            else: n.inputs[i].default_value = c
        return S(s.t, n.outputs[0])
    def scale(s, v, k): n = s.t.nodes.new('ShaderNodeVectorMath'); n.operation = 'MULTIPLY'; s.t.links.new(v.k, n.inputs[0]); n.inputs[1].default_value = k if hasattr(k, '__len__') else (k, k, k); return S(s.t, n.outputs[0])
    def noise(s, v, scale, detail=4, rough=.55, dist=0): n = s.t.nodes.new('ShaderNodeTexNoise'); s.t.links.new(v.k, n.inputs['Vector']); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = dist; return S(s.t, n.outputs[0])
    def voro(s, v, scale, feature='F1', rnd=1.): n = s.t.nodes.new('ShaderNodeTexVoronoi'); n.feature = feature; s.t.links.new(v.k, n.inputs['Vector']); n.inputs['Scale'].default_value = scale; n.inputs['Randomness'].default_value = rnd; return S(s.t, n.outputs[0])
    def img(s, path, v, scale=1., data=True, blend=.25, channel=None, box=True):
        n = s.t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(path, check_existing=True); n.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
        if box: n.projection = 'BOX'; n.projection_blend = blend
        s.t.links.new((s.scale(v, scale) if scale != 1. else v).k, n.inputs[0]); o = S(s.t, n.outputs[0]); return o if channel is None else s.rgb(o)[channel]
    def uvimg(s, path, uv, data=False): n = s.t.nodes.new('ShaderNodeUVMap'); n.uv_map = uv; return s.img(path, S(s.t, n.outputs[0]), data=data, box=False)
    def tri(s, path, v, n, scale, sharp=4., channel=0, data=True, up=False):
        """按静止坐标和静止法线做三面投影（物体自身的法线已经被姿势转走了，不能用自带的 BOX）"""
        x, y, z = s.xyz(s.scale(v, scale)); w = [k.abs().pow(sharp) for k in s.xyz(n)]; t = w[0] + w[1] + w[2] + 1e-5; r = 0
        for a, b, k in ((z if up else y, y if up else z, w[0]), (x, z, w[1]), (x, y, w[2])): r = s.img(path, s.vec(a, b, 0.), box=False, channel=channel, data=data) * k + r
        return r / t
    def rgb(s, c): n = s.t.nodes.new('ShaderNodeSeparateColor'); s.t.links.new(c.k, n.inputs[0]); return [S(s.t, n.outputs[i]) for i in range(3)]
    def mix(s, f, a, b, mode='MIX'):
        n = s.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode; n.clamp_factor = True
        for i, x in ((0, f), (6, a), (7, b)):
            if isinstance(x, S): s.t.links.new(x.k, n.inputs[i])
            else: n.inputs[i].default_value = x if i == 0 else (*x, 1)
        return S(s.t, n.outputs[2])
    def mf(s, f, a, b): return f * b + (1 - f) * a
    def geo(s, o): n = s.t.nodes.new('ShaderNodeNewGeometry'); return S(s.t, n.outputs[o])
    def ao(s, d=.01, inside=False, samples=3): n = s.t.nodes.new('ShaderNodeAmbientOcclusion'); n.samples = samples; n.inside = inside; n.inputs['Distance'].default_value = d; return S(s.t, n.outputs['AO'])
    def obj(s): n = s.t.nodes.new('ShaderNodeTexCoord'); return S(s.t, n.outputs['Object'])
    def done(s, color=None, rough=None, metal=None, height=None, emit=None, dist=1.):
        """height 单位米"""
        for k, v in (('Base Color', color), ('Roughness', rough), ('Metallic', metal), ('Emission Color', emit)):
            if v is None: continue
            if isinstance(v, S): s.t.links.new(v.k, s.b.inputs[k])
            else: s.b.inputs[k].default_value = (*v, 1) if hasattr(v, '__len__') else v
        if emit is not None: s.b.inputs['Emission Strength'].default_value = 1
        if height is not None: n = s.t.nodes.new('ShaderNodeBump'); n.inputs['Strength'].default_value = 1; n.inputs['Distance'].default_value = dist; s.t.links.new((height * (1 / dist)).k, n.inputs['Height']); s.t.links.new(n.outputs[0], s.b.inputs['Normal'])
        return s.m

# ---------- 噪声（numpy） ----------
_rng = np.random.default_rng(7); _pm = _rng.permutation(256); _pm = np.r_[_pm, _pm, _pm]; _gr = _rng.normal(size=(256, 3)); _gr /= np.linalg.norm(_gr, axis=1, keepdims=True)
def pnoise(p):
    p = np.asarray(p, float); i = np.floor(p).astype(int); f = p - i; i &= 255; u = f * f * f * (f * (f * 6 - 15) + 10); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): g = _gr[_pm[_pm[_pm[i[:, 0] + a] + i[:, 1] + b] + i[:, 2] + c]]; r = r + (g * (f - [a, b, c])).sum(1) * np.where(a, u[:, 0], 1 - u[:, 0]) * np.where(b, u[:, 1], 1 - u[:, 1]) * np.where(c, u[:, 2], 1 - u[:, 2])
    return r * 1.6
def fbm(p, n=3): return sum(pnoise(np.asarray(p) * 2 ** k + 17.3 * k) * .5 ** k for k in range(n))
def ridge(p, n=2): return sum((1 - np.abs(pnoise(np.asarray(p) * 2 ** k + 9.1 * k)) * 2) * .5 ** k for k in range(n)) / sum(.5 ** k for k in range(n))
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------- 网格 ----------
def verts(o): a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3).astype(float)
def setv(o, P): o.data.vertices.foreach_set('co', np.asarray(P, np.float32).reshape(-1)); o.data.update()
def normals(o): a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('normal', a); return a.reshape(-1, 3).astype(float)
def attr(o, name, v): v = np.asarray(v, np.float32); t = 'FLOAT_VECTOR' if v.ndim == 2 else 'FLOAT'; a = o.data.attributes.new(name, t, 'POINT'); a.data.foreach_set('vector' if v.ndim == 2 else 'value', v.reshape(-1))
def getattr_(o, name): d = o.data.attributes[name].data; k = 3 if o.data.attributes[name].data_type == 'FLOAT_VECTOR' else 1; a = np.empty(len(d) * k, np.float32); d.foreach_get('vector' if k == 3 else 'value', a); return a.reshape(-1, 3).astype(float) if k == 3 else a.astype(float)
def make(P, F, name, smooth=True): m = bpy.data.meshes.new(name); m.from_pydata(np.asarray(P).tolist(), [], [list(map(int, f)) for f in F]); m.update(); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); m.polygons.foreach_set('use_smooth', [smooth] * len(m.polygons)); return o
def subdiv(o, n):
    if n: m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = n; m.boundary_smooth = 'PRESERVE_CORNERS'; m.uv_smooth = 'NONE'; o = apply_mods(o)
    return o
def edges(o): a = np.empty(len(o.data.edges) * 2, np.int32); o.data.edges.foreach_get('vertices', a); return a.reshape(-1, 2)
def relax(P, E, k, w=1., lam=.5):
    n = len(P); c = np.bincount(E.reshape(-1), minlength=n)[:, None]; P = P.copy(); w = np.asarray(w); w = w[:, None] if w.ndim else w
    for _ in range(k): s = np.stack([np.bincount(E[:, 0], P[E[:, 1], j], n) + np.bincount(E[:, 1], P[E[:, 0], j], n) for j in range(3)], 1) / np.maximum(c, 1); P += (s - P) * lam * w
    return P
def weights(o): W = np.zeros((len(o.data.vertices), len(o.vertex_groups))); [W.__setitem__((v.index, g.group), g.weight) for v in o.data.vertices for g in v.groups]; return W, [g.name for g in o.vertex_groups]
def set_weights(o, W, names):
    o.vertex_groups.clear()
    for j, n in enumerate(names):
        i = np.nonzero(W[:, j] > 1e-3)[0]
        if len(i): g = o.vertex_groups.new(name=n); [g.add([int(k)], float(W[k, j]), 'REPLACE') for k in i]
def boxuv(o): pass
def unbind(o, mats, X=np.eye(4)):
    """o 现在是待机姿势下的样子（X 把它放进镜头空间，Blender 轴向）。换算回绑定空间，连同法线：游戏里摆到待机姿势时正好还原"""
    me = o.data; W, names = weights(o); W /= W.sum(1, keepdims=True); A = np.einsum('vb,bij->vij', W, np.array([to_blender(mats[n]) for n in names])); P = np.c_[verts(o), np.ones(len(W))] @ np.asarray(X).T
    nl = np.empty(len(me.loops) * 3, np.float32); me.loops.foreach_get('normal', nl); nl = nl.reshape(-1, 3).astype(float) @ np.linalg.inv(np.asarray(X)[:3, :3]); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)
    B = np.linalg.inv(A); Q = np.einsum('vij,vj->vi', B, P)[:, :3]; n = np.einsum('vij,vj->vi', B[vi][:, :3, :3], nl); n /= np.linalg.norm(n, axis=1, keepdims=True); setv(o, Q); me.normals_split_custom_set(n.tolist()); return o
def handspace(p, k): bl, _, _, _ = grip(p[k], k == 'l'); M = np.eye(4); M[:3, :3] = bl; M[:3, 3] = p[k][0]; return to_blender(M)   # 握持坐标 -> 镜头空间（Blender 轴向）
