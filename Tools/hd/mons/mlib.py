"""怪物雕刻库：用有符号距离场（SDF）堆肌肉骨骼 → OpenVDB 抽高模 → 顶点级位移和上色 → 干净低模、分片展开、蒙皮、烘焙、导出。
全部是程序生成，没有外部素材。单位米，Blender 坐标（面朝 -Y，头顶 +Z）。"""
import os, sys, time, threading; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from fog import *; from fog import _mat4; import fog
try: import openvdb as vdb
except ImportError: import pyopenvdb as vdb
from mathutils.kdtree import KDTree
WORK = 'D:/Unity/_work/mons'; F = np.float32; _t0 = time.time()
def log(*a): print(f'[{time.time() - _t0:6.1f}s]', *a, flush=True)
def V3(x): return np.asarray(x, F)
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t):
    """a、b 可以是颜色 (3,)、逐点颜色 (n,3) 或标量；t 是逐点权重"""
    a, b, t = V3(a), V3(b), V3(t); return a + (b - a) * (t[:, None] if t.ndim == 1 and max(a.ndim, b.ndim) and (a.ndim == 2 or b.ndim == 2 or a.shape == (3,) or b.shape == (3,)) else t)
def unit(v): v = V3(v); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def spline(pts, n):
    """Catmull-Rom 细分折线；pts 可以带半径等附加列"""
    p = np.asarray(pts, np.float64); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); m = len(p) - 3; o = []
    for t in np.linspace(0, m, n): i = min(int(t), m - 1); u = t - i; a, b, c, d = p[i:i + 4]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o, F)

# ---------- 噪声 ----------
_T = np.random.default_rng(5).random(1 << 21, np.float32); from concurrent.futures import ThreadPoolExecutor; _EX = ThreadPoolExecutor(3)
def _hash(i, s=0): i = i.astype(np.int32); return _T[((((i[..., 0] & 127) << 14) | ((i[..., 1] & 127) << 7) | (i[..., 2] & 127)) + s * 40503 % 2097152) & 2097151]   # 查表随机数，周期 128 格
def par(f, P, *a, n=40000):
    """切块并行：numpy 会放开锁，块小还能吃到缓存"""
    if len(P) <= n or threading.current_thread() is not threading.main_thread(): return f(P, *a)   # 工作线程里再开并行会死锁
    r = list(_EX.map(lambda i: f(P[i:i + n], *a), range(0, len(P), n))); return tuple(np.concatenate(x) for x in zip(*r)) if isinstance(r[0], tuple) else np.concatenate(r)
def _noise(P, f, s):
    p = (P * F(f)).astype(F); i = np.floor(p); u = p - i; u = u * u * u * (u * (u * 6 - 15) + 10); i = i.astype(np.int32); x0, y0, z0 = ((i[:, k] & 127) for k in range(3)); x1, y1, z1 = ((i[:, k] + 1 & 127) for k in range(3)); k0 = s * 40503 % 2097152; g = lambda x, y, z: _T[((x << 14 | y << 7 | z) + k0) & 2097151]; X, Y, Z = u[:, 0], u[:, 1], u[:, 2]
    l = lambda a, b, t: a + (b - a) * t; return 2 * l(l(l(g(x0, y0, z0), g(x1, y0, z0), X), l(g(x0, y1, z0), g(x1, y1, z0), X), Y), l(l(g(x0, y0, z1), g(x1, y0, z1), X), l(g(x0, y1, z1), g(x1, y1, z1), X), Y), Z) - 1
def noise(P, f=1, s=0):
    """值噪声，-1~1"""
    return par(_noise, P, f, s)
def _fbm(P, f, n, s, g):
    o = 0; a = 1; t = 0
    for k in range(n): o = o + F(a) * _noise(P + F(k * 7.13), f, s + k); t += a; a *= g; f *= 2.03
    return (o / F(t)).astype(F)
def fbm(P, f=1, n=4, s=0, g=.5): return par(_fbm, np.asarray(P, F), f, n, s, g)
def warp(P, f, a, s=0): return P + a * np.stack([fbm(P, f, 2, s + 11), fbm(P, f, 2, s + 23), fbm(P, f, 2, s + 37)], -1)
def cells(P, f, jit=.75, s=0): return par(_cells, np.asarray(P, F), f, jit, s)
def _cells(P, f, jit, s):
    """沃罗诺伊：返回 (到最近点距离, 次近距离, 指向最近点中心的向量, 单元随机数)；距离以单元为单位"""
    n = len(P); f1 = np.full(n, 9., F); f2 = f1.copy(); vec = np.zeros((n, 3), F); rid = np.zeros(n, F); p = (P * f).astype(F); i = np.floor(p).astype(np.int32)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                j = i + np.array([a, b, c], np.int32); q = j.astype(F) + F(.5 - jit * .5) + F(jit) * np.stack([_hash(j, s + 1), _hash(j, s + 2), _hash(j, s + 3)], -1); d = p - q; r = np.sqrt((d * d).sum(-1)).astype(F); m = r < f1
                f2 = np.where(m, f1, np.minimum(f2, r)); vec[m] = d[m]; rid = np.where(m, _hash(j, s + 4), rid); f1 = np.minimum(f1, r)
    return f1, f2, vec, rid

# ---------- 距离场 ----------
def _tri(P, a, b, c):
    """点到三角形的无符号距离"""
    ba, cb, ac = b - a, c - b, a - c; pa, pb, pc = P - a, P - b, P - c; n = np.cross(ba, ac); d2 = lambda v: (v * v).sum(-1)
    e = lambda q, v: d2(v * np.clip((q @ v) / max(v @ v, 1e-12), 0, 1)[..., None] - q); ins = np.sign(pa @ np.cross(ba, n)) + np.sign(pb @ np.cross(cb, n)) + np.sign(pc @ np.cross(ac, n)) < 2
    return np.sqrt(np.where(ins, np.minimum(np.minimum(e(pa, ba), e(pb, cb)), e(pc, ac)), (pa @ n) ** 2 / max(n @ n, 1e-18))).astype(F)
class Sculpt:
    """按顺序叠加的基本体。k 是融合半径；m=True 时左右各来一份；op：'+' 融合，'-' 挖掉"""
    def __init__(s): s.P = []; s.grow = 0
    def _add(s, f, k, m, op='+', bb=None):
        bb = bb or (V3((-9, -9, -9)), V3((9, 9, 9))); s.P.append((f, k, op, bb))
        if m: lo, hi = bb; s.P.append((lambda P, f=f: f(P * V3((-1, 1, 1))), k, op, (V3((-hi[0], lo[1], lo[2])), V3((-lo[0], hi[1], hi[2])))))
        return s
    def ball(s, c, r, k=.02, m=True, op='+', rot=None):
        """椭球；rot：3×3 旋转矩阵（行向量是局部轴）或欧拉角（弧度）"""
        c = V3(c); r = V3(r if np.ndim(r) else (r, r, r)); R = None
        if rot is not None: from mathutils import Euler; R = V3(Euler(rot).to_matrix()) if np.ndim(rot) == 1 else V3(rot).T
        def f(P): q = P - c; q = q @ R if R is not None else q; k0 = np.sqrt(((q / r) ** 2).sum(-1)); k1 = np.sqrt(((q / r / r) ** 2).sum(-1)); return np.where(k0 < 1e-3, -r.min(), k0 * (k0 - 1) / np.maximum(k1, 1e-6))
        R_ = float(r.max()) if rot is not None else r; return s._add(f, k, m, op, (c - R_, c + R_))
    def limb(s, a, b, ra, rb, k=.02, m=True, op='+', flat=None):
        """两端半径不同的胶囊；flat=(方向, 倍数) 沿该方向压扁"""
        return s.tube([(*a, ra), (*b, rb)], k, m, op, flat, n=2)
    def tube(s, pts, k=.01, m=True, op='+', flat=None, n=None):
        """曲线管；pts 每行 x y z 半径"""
        q = V3(pts) if n == 2 else spline(pts, n or (len(pts) - 1) * 4 + 1); u = None if flat is None else (unit(flat[0]), flat[1])
        def f(P):
            o = None
            for a, b in zip(q[:-1], q[1:]):
                ab = b[:3] - a[:3]; t = np.clip(((P - a[:3]) @ ab) / max(ab @ ab, 1e-12), 0, 1); v = P - a[:3] - t[..., None] * ab
                if u: h = v @ u[0]; r = np.sqrt((v * v).sum(-1) + h * h * (u[1] ** 2 - 1)); d = (r - (a[3] + t * (b[3] - a[3]))) / max(1, u[1] * .7)
                else: d = np.sqrt((v * v).sum(-1)) - (a[3] + t * (b[3] - a[3]))
                o = d if o is None else np.minimum(o, d)
            return o
        return s._add(f, k, m, op, ((q[:, :3] - q[:, 3:]).min(0), (q[:, :3] + q[:, 3:]).max(0)))
    def sheet(s, tris_, th=.0022, k=.004, m=True):
        """薄膜：一组三角形；抽低模时会自动加厚"""
        T = [[V3(p) for p in t] for t in tris_]
        def f(P):
            o = _tri(P, *T[0])
            for t in T[1:]: o = np.minimum(o, _tri(P, *t))
            return o - th - s.grow
        A = np.array(T).reshape(-1, 3); return s._add(f, k, m, '+', (A.min(0) - .004, A.max(0) + .004))
    def web(s, A, B, sag=.35, n=6, th=.002, k=.004, m=True):
        """两根鳍条之间的蹼：A、B 是两条折线（同向），外缘向内凹"""
        A, B = spline(A, n), spline(B, n); T = []
        for j in range(n - 1):
            for u0, u1 in ((0, .5), (.5, 1)):
                def q(u, j): e = 1 - sag * 4 * u * (1 - u); x = min(j * e, n - 1.0001); i = int(x); f = x - i; return (1 - u) * (A[i] * (1 - f) + A[i + 1] * f) + u * (B[i] * (1 - f) + B[i + 1] * f)
                a, b, c, d = q(u0, j), q(u1, j), q(u1, j + 1), q(u0, j + 1); T += [(a, b, c), (a, c, d)]
        return s.sheet(T, th, k, m)
    def custom(s, f, k=.01, op='+'): return s._add(f, k, False, op)
    def at(s, P, far=.012):
        """各点的距离；离得远（超过 far）的只保证为正"""
        return par(s._at, np.asarray(P, F), far)
    def _at(s, P, far):
        d = np.full(len(P), 1., F); lo, hi = P.min(0), P.max(0)
        for f, k, op, (a, b) in s.P:
            r = far + k
            if (lo > b + r).any() or (hi < a - r).any(): continue
            i = np.nonzero(((P > a - r) & (P < b + r)).all(1))[0]
            if len(i): d[i] = s._op(d[i], f(P[i]), k, op)
        return d
    @staticmethod
    def _op(d, e, k, op):
        if op == '-': e = -e; h = np.maximum(k - np.abs(d - e), 0) / k; return (np.maximum(d, e) + h * h * k * .25).astype(F)
        h = np.maximum(k - np.abs(d - e), 0) / k; return (np.minimum(d, e) - h * h * k * .25).astype(F)
    def mesh(s, box, vox, skip=()):
        """在 box=(最小,最大) 里抽网格，去掉落在 skip 盒子里的部分；返回 (顶点, 四边形)"""
        lo, hi = V3(box[0]) - vox * 4, V3(box[1]) + vox * 4; B = 8; bs = B * vox; n = np.ceil((hi - lo) / bs).astype(int); g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3); C = lo + (g + .5) * bs - vox * .5; H = .87 * bs; hit = []; d = np.full(len(C), 1., F)
        for f, k, op, (a, b) in s.P: r = H * 1.3 + k + 3 * vox; i = np.nonzero(((C > a - r) & (C < b + r)).all(1))[0]; h = np.zeros(len(C), bool); hit.append(h); e = f(C[i]); h[i] = e < r; d[i] = s._op(d[i], e, k, op)
        act = np.abs(d) < H * 1.35 + .008; idx = np.nonzero(act)[0]; back = np.full(len(C), -1); back[idx] = np.arange(len(idx)); off = np.stack(np.meshgrid(*[np.arange(B)] * 3, indexing='ij'), -1).reshape(-1, 3) * F(vox); D = np.full((len(idx), B ** 3), 1., F)
        org = (lo + g[idx] * bs).astype(F); H_ = [h[idx] for h in hit]
        def work(a):
            for (f, k, op, _), h in zip(s.P, H_):
                q = np.nonzero(h[a:a + 100])[0] + a
                if len(q): D[q] = s._op(D[q], f(org[q][:, None] + off), k, op)
        list(_EX.map(work, range(0, len(idx), 100)))
        G = vdb.FloatGrid(float(vox * 3)); G.transform = vdb.createLinearTransform(voxelSize=float(vox)); D = np.clip(D, -vox * 3, vox * 3).reshape(-1, B, B, B)
        for j in np.nonzero(~act & (d < 0))[0]: q = (g[j] * B).tolist(); G.fill(q, [x + B - 1 for x in q], -float(vox * 3))
        for j, a in zip(idx, D): G.copyFromArray(a, ijk=(g[j] * B).tolist())
        p, q = G.convertToQuads(isovalue=0); p = p.astype(F) + lo; q = q.astype(np.int64); c = p[q].mean(1); keep = np.all((c > V3(box[0])) & (c < V3(box[1])), 1)
        for a, b in skip: keep &= ~np.all((c > V3(a) + vox * 3) & (c < V3(b) - vox * 3), 1)
        q = q[keep]; u, inv = np.unique(q, return_inverse=True); return p[u], inv.reshape(-1, 4)

# ---------- 网格 ----------
class Geo:
    """numpy 网格：顶点 V、面 Q（四边形，三角形时末两点相同不允许，用 -1 占位）、颜色 C、参数 M=(粗糙,金属,微凹凸)、自发光 E、UV 标签"""
    def __init__(s, V, Q): s.V = np.asarray(V, F); s.Q = np.asarray(Q, np.int64); n = len(s.V); s.C = np.full((n, 3), .3, F); s.M = np.tile(V3((.5, 0, 1)), (n, 1)); s.E = np.zeros((n, 3), F)
    def normals(s):
        v = s.V[s.Q]; n = np.cross(v[:, 2] - v[:, 0], v[:, 3] - v[:, 1]); N = np.zeros_like(s.V)
        for k in range(3): N[:, k] = sum(np.bincount(s.Q[:, j], n[:, k], len(s.V)) for j in range(4))
        return unit(N)
    def _edges(s):
        if not hasattr(s, '_e'): e = np.concatenate([s.Q[:, [0, 1]], s.Q[:, [1, 2]], s.Q[:, [2, 3]], s.Q[:, [3, 0]]]); s._e = np.concatenate([e, e[:, ::-1]]); s._d = np.maximum(np.bincount(s._e[:, 0], minlength=len(s.V)), 1).astype(F)
        return s._e, s._d
    def blur(s, x, n=1):
        e, d = s._edges(); x = np.asarray(x, F)
        for _ in range(n): x = (np.bincount(e[:, 0], x[e[:, 1]], len(d)) / d).astype(F) if x.ndim == 1 else np.stack([np.bincount(e[:, 0], x[e[:, 1], k], len(d)) / d for k in range(x.shape[1])], -1).astype(F)
        return x
    def curv(s, n=6, k=1):
        """凹凸度：正为凸，负为凹，约在 -1~1"""
        L = ((s.V - s.blur(s.V, n)) * s.normals()).sum(-1); return np.clip(s.blur(L, k) / (np.std(L) * 2.5 + 1e-9), -1, 1)
    def push(s, h): s.V = s.V + s.normals() * np.asarray(h, F)[:, None]; return s
    def smooth(s, n, lam=.5):
        for _ in range(n): s.V = s.V + (s.blur(s.V) - s.V) * lam
        return s
    def obj(s, name, mat=None):
        m = bpy.data.meshes.new(name); m.vertices.add(len(s.V)); m.vertices.foreach_set('co', s.V.reshape(-1)); m.loops.add(s.Q.size); m.loops.foreach_set('vertex_index', s.Q.astype(np.int32).reshape(-1)); m.polygons.add(len(s.Q)); m.polygons.foreach_set('loop_start', np.arange(0, s.Q.size, 4, dtype=np.int32)); m.polygons.foreach_set('use_smooth', np.ones(len(s.Q), bool)); m.update(calc_edges=True); m.validate()
        for k, a in (('Col', s.C), ('Msk', s.M), ('Emi', s.E)): m.color_attributes.new(k, 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.concatenate([a, np.ones((len(a), 1), F)], 1).astype(F).reshape(-1))
        o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); m.materials.append(mat) if mat else None; return o
def fuse(L):
    """合并多个 Geo"""
    o = Geo(np.concatenate([g.V for g in L]), np.concatenate([g.Q + k for g, k in zip(L, np.cumsum([0] + [len(g.V) for g in L[:-1]]))])); o.C, o.M, o.E = (np.concatenate([getattr(g, a) for g in L]) for a in 'CME'); return o
def sweep(pts, sides=12, segs=14, flat=None, up=(0, 0, 1), tip=True, twist=0):
    """沿曲线扫出管/角：pts 每行 x y z 半径。返回 Geo，另带 .t（沿长度 0~1）和 .a（绕圈角度）。末端收成小圆头"""
    q = spline(pts, segs + 1); c, r = q[:, :3], np.maximum(q[:, 3], 1e-4); T = unit(np.gradient(c, axis=0)); u = V3(up); u = u - (u @ T[0]) * T[0]; u = unit(u if np.linalg.norm(u) > .05 else np.cross(T[0], (1, .3, 0))); V = []; ts = []; an = []
    for i in range(segs + 1):
        u = unit(u - (u @ T[i]) * T[i]); w = np.cross(T[i], u); a = np.arange(sides) / sides * 2 * np.pi + twist * i / segs; fx = 1 if flat is None else flat; V.append(c[i] + (np.cos(a)[:, None] * u * fx + np.sin(a)[:, None] * w) * r[i]); ts += [i / segs] * sides; an += a.tolist()
    V = np.concatenate(V); Q = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(segs) for j in range(sides)]; g = Geo(V, Q); g.t = V3(ts); g.a = V3(an); g.seg = segs; g.sides = sides; return g
def ellip(c, r, n=24, rot=None, axis=1):
    """椭球网格（经纬网，极点朝 -Y 方向：眼珠瞳孔处不变形问题由上色处理）；.d 是单位方向"""
    th = np.linspace(.02, np.pi - .02, n); ph = np.arange(2 * n) / (2 * n) * 2 * np.pi; d = np.array([(np.sin(a) * np.cos(b), -np.cos(a), np.sin(a) * np.sin(b)) for a in th for b in ph], F); m = 2 * n; Q = [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n - 1) for j in range(m)]
    v = d * V3(r if np.ndim(r) else (r,) * 3)
    if rot is not None: from mathutils import Euler; R = V3(Euler(rot).to_matrix()) if np.ndim(rot) == 1 else V3(rot); v = v @ R.T
    g = Geo(v + V3(c), Q); g.d = d; a, b, c_, _ = g.V[g.Q[len(Q) // 2]]; g.Q = g.Q[:, ::-1] if np.cross(b - a, c_ - a) @ (a - V3(c)) < 0 else g.Q; return g
def look(d):
    """把 -Y 转到方向 d 的旋转矩阵（列向量形式）"""
    return V3(Vector((0, -1, 0)).rotation_difference(Vector([float(x) for x in d])).to_matrix())

# ---------- 材质：全部读顶点属性，再加一层微观凹凸 ----------
def skin_mat(name='skin', bump=.35, grain=900.):
    m = material(name); t = m.node_tree; b = t.nodes['Principled BSDF']; N, L = t.nodes.new, t.links.new; at = {}
    for k in ('Col', 'Msk', 'Emi'): at[k] = N('ShaderNodeVertexColor'); at[k].layer_name = k
    g = N('ShaderNodeNewGeometry'); n1 = N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = grain * .35; n1.inputs['Detail'].default_value = 4; n1.inputs['Roughness'].default_value = .65; L(g.outputs['Position'], n1.inputs['Vector']); vo = N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = grain * .5; L(g.outputs['Position'], vo.inputs['Vector'])
    s = N('ShaderNodeSeparateColor'); L(at['Msk'].outputs[0], s.inputs[0]); h = N('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'; L(vo.outputs['Distance'], h.inputs[0]); h.inputs[1].default_value = .35; L(n1.outputs['Fac'], h.inputs[2]); bp = N('ShaderNodeBump'); bp.inputs['Distance'].default_value = .0012; k = N('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = bump; L(s.outputs['Blue'], k.inputs[0]); L(k.outputs[0], bp.inputs['Strength']); L(h.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7; mr.inputs['To Min'].default_value = .8; mr.inputs['To Max'].default_value = 1.2; L(n1.outputs['Fac'], mr.inputs['Value']); mu = N('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs['Factor'].default_value = 1; L(at['Col'].outputs[0], mu.inputs['A']); L(mr.outputs[0], mu.inputs['B']); L(mu.outputs['Result'], b.inputs['Base Color'])
    mu.clamp_result = False; r = N('ShaderNodeMath'); r.operation = 'MULTIPLY'; L(s.outputs['Red'], r.inputs[0]); L(mr.outputs[0], r.inputs[1]); L(r.outputs[0], b.inputs['Roughness']); L(s.outputs['Green'], b.inputs['Metallic']); L(at['Emi'].outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1; return m

# ---------- 低模 ----------
def verts(o): a = np.empty(len(o.data.vertices) * 3, F); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def low_body(sc, box, vox, target, grow=.0012, push=None, name='low', relax=2):
    """低模：同一个距离场用粗体素抽取，再简化到目标面数"""
    sc.grow = grow; V, Q = sc.mesh(box, vox); sc.grow = 0; g = Geo(V, Q)
    if push: g.push(push(g))
    g.smooth(relax, .3); o = g.obj(name); n = tris(o); log(name, '体素', n); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, target / n); m.use_collapse_triangulate = True; o = apply_mods(o); return drop_bits(o)
def drop_bits(o, n=60):
    """删掉游离的小碎块"""
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); kill = []
    for v in bm.verts:
        if v in seen: continue
        st = [v]; seen.add(v); isl = []
        while st:
            a = st.pop(); isl.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen: seen.add(b); st.append(b)
        if len(isl) < n: kill += isl
    if kill: log('删碎块顶点', len(kill)); bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bm.to_mesh(o.data); bm.free(); return o
def chart_seams(o, lab, tidy=6, small=14):
    """按面标签切 UV：先抹平锯齿、并掉小块，再把标签交界标成缝"""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); lab = np.array(lab).copy(); nb = [[f2.index for e in f.edges for f2 in e.link_faces if f2 is not f] for f in bm.faces]
    from collections import Counter
    for _ in range(tidy):
        new = lab.copy()
        for i, n in enumerate(nb):
            c = Counter(lab[j] for j in n); k, v = c.most_common(1)[0] if c else (lab[i], 0)
            if v >= 2 and c.get(lab[i], 0) < v: new[i] = k
        lab = new
    for _ in range(3):
        seen = np.zeros(len(lab), bool)
        for i in range(len(lab)):
            if seen[i]: continue
            st = [i]; seen[i] = True; isl = []; rim = Counter()
            while st:
                a = st.pop(); isl.append(a)
                for j in nb[a]:
                    if lab[j] != lab[i]: rim[lab[j]] += 1
                    elif not seen[j]: seen[j] = True; st.append(j)
            if len(isl) < small and rim: lab[isl] = rim.most_common(1)[0][0]
    for e in bm.edges: e.seam = len(e.link_faces) != 2 or lab[e.link_faces[0].index] != lab[e.link_faces[1].index]
    bm.to_mesh(me); bm.free(); return lab
def unwrap_charts(o, boost=None, margin=.0025, method='ANGLE_BASED'):
    """按缝展开；boost(面中心数组)->倍率，让脸等部位多分到像素。返回利用率"""
    select(o); me = o.data
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method=method, margin=.001, correct_aspect=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); U = bm.loops.layers.uv.active; isl = np.full(len(bm.faces), -1); k = 0
    for f in bm.faces:
        if isl[f.index] >= 0: continue
        st = [f]; isl[f.index] = k
        while st:
            a = st.pop()
            for e in a.edges:
                if e.seam: continue
                for b in e.link_faces:
                    if isl[b.index] < 0: isl[b.index] = k; st.append(b)
        k += 1
    C = np.array([f.calc_center_median() for f in bm.faces]); Nf = np.array([f.normal for f in bm.faces]); s = (boost(C, Nf) if boost.__code__.co_argcount > 1 else boost(C)) if boost else np.ones(len(C)); m = np.bincount(isl, s, k) / np.bincount(isl, minlength=k)
    for f in bm.faces:
        for l in f.loops: l[U].uv *= float(m[isl[f.index]])
    bm.to_mesh(me); bm.free(); select(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, margin=margin, margin_method='FRACTION', shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    me.calc_loop_triangles(); u = np.empty(len(me.loops) * 2, F); me.uv_layers.active.data.foreach_get('uv', u); u = u.reshape(-1, 2); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', t); t = u[t.reshape(-1, 3)]; ar = float(np.abs(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])).sum() / 2); log('UV 片数', k, '利用率', round(ar, 3), '范围', u.min(0), u.max(0)); return ar
def low_sweep(pts, sides, segs, **k):
    """低模的角/牙/触须：单条缝，自带 UV 缝标记"""
    g = sweep(pts, sides, segs, **k); o = g.obj('h'); bm = bmesh.new(); bm.from_mesh(o.data); bm.edges.ensure_lookup_table()
    for e in bm.edges: a, b = sorted(v.index for v in e.verts); e.seam = b - a == sides and a % sides == 0 or len(e.link_faces) < 2
    bm.to_mesh(o.data); bm.free(); return o

# ---------- 权重 ----------
def get_w(o, bones): W = np.zeros((len(o.data.vertices), len(bones)), F); n = [bones.index(g.name) if g.name in bones else -1 for g in o.vertex_groups]; [W.__setitem__((v.index, n[g.group]), g.weight) for v in o.data.vertices for g in v.groups if n[g.group] >= 0]; return W
def set_w(o, W, bones):
    k = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, k, 1); w /= np.maximum(w.sum(1, keepdims=True), 1e-9); o.vertex_groups.clear(); G = [o.vertex_groups.new(name=b) for b in bones]
    for i in range(len(W)):
        for j in range(4):
            if w[i, j] > .002: G[k[i, j]].add([i], float(w[i, j]), 'REPLACE')
def blur_w(o, W, n, mask=None):
    e = np.array([x.vertices[:] for x in o.data.edges]); e = np.concatenate([e, e[:, ::-1]]); d = np.maximum(np.bincount(e[:, 0], minlength=len(W)), 1)
    for _ in range(n): B = np.stack([np.bincount(e[:, 0], W[e[:, 1], k], len(W)) / d for k in range(W.shape[1])], 1); B = .5 * W + .5 * B; W = B if mask is None else W + (B - W) * mask[:, None]
    return W.astype(F)
def nearest_w(V, Vs, Ws):
    t = KDTree(len(Vs)); [t.insert(v, i) for i, v in enumerate(Vs)]; t.balance(); return Ws[[t.find(v)[1] for v in V]]
def joints(skel='body'):
    h, _ = pack('bodies'); s = next(x for x in h['skels'] if x['name'] == skel); return {b: V3(_mat4(s['inv'], i * 16).inverted().translation) for i, b in enumerate(s['bones'])}, s['bones']
def chain_w(V, pts, names, bones, soft=.35):
    """沿骨链按投影弧长分配权重，关节附近平滑过渡；返回 (权重, 到链的距离)"""
    P = np.array(pts, F); L = np.linalg.norm(np.diff(P, axis=0), axis=1); S = np.concatenate([[0], np.cumsum(L)]); best = np.full(len(V), 9., F); s = np.zeros(len(V), F)
    for i in range(len(P) - 1): ab = P[i + 1] - P[i]; t = np.clip((V - P[i]) @ ab / (ab @ ab), 0, 1); d = np.linalg.norm(V - P[i] - t[:, None] * ab, axis=1); m = d < best; best = np.where(m, d, best); s = np.where(m, S[i] + t * L[i], s)
    W = np.zeros((len(V), len(bones)), F); c = np.zeros((len(V), len(names) + 1), F); c[:, 0] = 1
    for i in range(1, len(names)): r = soft * min(L[i - 1], L[i]) + .002; c[:, i] = sm(S[i] - r, S[i] + r, s)
    for i, n in enumerate(names): W[:, bones.index(n)] += c[:, i] - c[:, i + 1]
    return np.maximum(W, 0), best
HAND = {f: [f'Hand{f}{i}' for i in range(1, n + 1)] for f, n in (('Index', 3), ('Middle', 3), ('Ring', 3), ('Pinky', 2), ('Thumb', 2))}
def finger_w(V, W, bones, J, sharp=.006, start=.0):
    """手指权重：按到各指骨链的距离软分配，掌心归 Hand"""
    for sd, sx in (('Left', 1), ('Right', -1)):
        i = np.nonzero(V[:, 0] * sx > .645)[0]
        if not len(i): continue
        v = V[i]; D = []; WW = []
        for f, nm in HAND.items():
            if f == 'Thumb' and sd == 'Right': nm = nm + ['HandThumb3']
            p = [J[sd + n] for n in nm]; e = p[-1] - p[-2]; p = [J[sd + 'Hand'] if f != 'Thumb' else J[sd + 'Hand'] * .3 + p[0] * .7] + p + [p[-1] + unit(e) * (.14 if f != 'Thumb' else .09)]; w, d = chain_w(v, p, [sd + 'Hand'] + [sd + n for n in nm], bones, .3); D.append(d); WW.append(w)
        D = np.array(D); a = np.exp(-(D - D.min(0)) / sharp); a /= a.sum(0); w = sum(x[:, None] * y for x, y in zip(a, WW)); k = sm(.655, .712, np.abs(v[:, 0])); W[i] = W[i] * (1 - k[:, None]) + w * k[:, None]
    return W

# ---------- 出图 ----------
def shots(out, name, views, samples=7):
    os.makedirs(out, exist_ok=True); fs = []
    for i, v in enumerate(views): f = f'{out}/{name}_{i}.png'; preview(f, samples=samples, **v); fs.append(f)
    w = bpy.data.worlds.get('_w'); return fs
def finish(id, lows, highs, bind, wet=1, skel='body', emit=True, bump=1, extrude=.007, ray=.016, samples=14, size=2048, bk={}, **mk):
    """烘焙 + 三档 LOD + 导出到工作目录 hd/<id>"""
    out = f'{WORK}/hd/{id}'; os.makedirs(out, exist_ok=True); low = lows[0]; log('开始烘焙', tris(low), '高模', sum(len(h.Q) for h in highs) * 2); from baker import bake_own; mat = bake_own(low, highs, out, 'body', size, extrude, ray, samples, 12, emit, **bk); mat.update(wet=wet, bump=bump, **mk); log('烘焙完'); export(out, [('body', 0, lows)], [mat], skel=skel, bind=bind); log('导出', out); return mat
def drop_small(o, size):
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); kill = []
    for v in bm.verts:
        if v in seen: continue
        st = [v]; seen.add(v); isl = []
        while st:
            a = st.pop(); isl.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen: seen.add(b); st.append(b)
        c = np.array([x.co for x in isl]); kill += isl if np.linalg.norm(np.ptp(c, axis=0)) < size else []
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(o.data); bm.free(); return o
def tag(o, k):
    """烘焙分组：0 身体，1 眼，2 牙和角。低模某组只从同组的高模取样，不会互相串色（用材质序号记，导出时不用）"""
    o.data.materials.clear(); [o.data.materials.append(bpy.data.materials.get(f'grp{i}') or bpy.data.materials.new(f'grp{i}')) for i in range(3)]; o.data.polygons.foreach_set('material_index', np.full(len(o.data.polygons), k, np.int32)); return o
def grp(g, k): g.grp = k; return g
def lods(low, n1=8800, n2=2700):
    L = [low]
    for n in (n1, n2):
        o = decimate(low, n, f'l{n}'); cut = .02
        while tris(o) > n * 1.02 and cut < .2: q = copy(low, 'q'); drop_small(q, cut); bpy.data.objects.remove(o); o = decimate(q, n, f'l{n}'); bpy.data.objects.remove(q); cut *= 1.35   # 零件太多简化不动时，先扔掉远处看不见的小件
        drop_bits(o, 4) if n == n2 else None; L.append(o)
    return L
