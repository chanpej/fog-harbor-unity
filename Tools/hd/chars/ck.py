"""角色制作工具：人体、布料模拟、网格片、皮带扣子、材质、烘焙、拆分权重。所有衣服都在“建模姿势”（双臂举在身前）上做，导出前反算回绑定姿势。"""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'), os.path.dirname(os.path.abspath(__file__))]
from fog import *
import fog, anim, mh
from mathutils.bvhtree import BVHTree
WORK = 'D:/Unity/_work/chars'; PH = WORK + '/dl/ph'; RIG = anim.Rig(); GUARD = RIG.guard(); BN = {b: i for i, b in enumerate(anim.BONES)}; PJ = {b: (GUARD[b] @ np.append(anim.JOINT[b], 1))[:3] for b in anim.BONES}
import builtins, functools; print = functools.partial(builtins.print, flush=True)
rng = np.random.default_rng(7); A = lambda *a: np.array(a, float)
def sst(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def unit(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

# ---------- 网格存取 ----------
def getP(o): a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3).astype(float)
def setP(o, P): o.data.vertices.foreach_set('co', np.asarray(P, np.float32).ravel()); o.data.update()
def getN(o): a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('normal', a); return a.reshape(-1, 3).astype(float)
def edges(o): a = np.empty(len(o.data.edges) * 2, np.int32); o.data.edges.foreach_get('vertices', a); return a.reshape(-1, 2)
def make(name, P, F, smooth=True):
    m = bpy.data.meshes.new(name); m.from_pydata(np.asarray(P, float).tolist(), [], [list(map(int, f)) for f in F]); m.polygons.foreach_set('use_smooth', [smooth] * len(m.polygons)); m.update(); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); return o
def lap(X, E, it=1, k=.5, mask=None):
    """沿边平滑任意顶点数据"""
    if E is None: return np.asarray(X, float)
    X = np.asarray(X, float); s = X.shape; X = X.reshape(s[0], -1).copy(); d = np.bincount(E.ravel(), minlength=s[0]).clip(1)[:, None]; mk = 1 if mask is None else np.asarray(mask, float)[:, None]
    for _ in range(it):
        a = np.stack([np.bincount(E[:, 0], X[E[:, 1], c], s[0]) + np.bincount(E[:, 1], X[E[:, 0], c], s[0]) for c in range(X.shape[1])], 1); X += (a / d - X) * k * mk
    return X.reshape(s)
def border(o):
    """边界顶点（布片的边）"""
    bm = bmesh.new(); bm.from_mesh(o.data); r = np.array([v.index for v in bm.verts if v.is_boundary], int); bm.free(); return r
def noise(P, f, seed=0, oct=3):
    from mathutils import noise as N
    o = Vector((seed * 13.7, seed * 5.1, seed * 9.3)); return np.array([N.fractal(Vector(p) * f + o, 1, 2, oct) for p in np.asarray(P, float)])
class Surf:
    """最近点查询：若干物体合成一个曲面"""
    def __init__(s, *obs):
        V_, F_ = [], []; n = 0; s.sig = ''.join(str(o.get('sig', '')) for o in obs)
        for o in obs: V_ += [v.co[:] for v in o.data.vertices]; F_ += [[i + n for i in p.vertices] for p in o.data.polygons]; n = len(V_)
        s.F = F_; s.t = BVHTree.FromPolygons(V_, F_); s.V = np.array(V_)
    def near(s, P):
        r = [s.t.find_nearest(Vector(p)) for p in np.asarray(P, float)]; return np.array([x[0] for x in r]), np.array([x[1] for x in r]), np.array([x[2] for x in r])
    def cast(s, O, D, d=9.):
        """从 O 沿 D 打射线，返回命中点和法线；没打中就是原点最近点"""
        P, N = [], []
        for o, k in zip(np.asarray(O, float), np.broadcast_to(np.asarray(D, float), np.shape(O))):
            h = s.t.ray_cast(Vector(o), Vector(k), d)
            if h[0] is None: h = s.t.find_nearest(Vector(o))
            P.append(h[0][:]); N.append(h[1][:])
        return np.array(P), np.array(N)
    def signed(s, P): c, n, _ = s.near(P); return ((np.asarray(P) - c) * n).sum(1)

# ---------- 人体 ----------
class Human:
    def __init__(s, targets, fat=None):
        s.sig = repr(targets) + repr(fat); s.b = mh.fit(targets, GUARD, fat); s.o = s.sub('body', s.b['G']['body']); s.o.name = '人体'
        s.surf = Surf(s.o); s.Wv = s.b['W'][s.o['ids']]
    def sub(s, name, faces, uv=False):
        """取底模的一部分面做成新物体，保存原顶点号；uv=True 时沿用 MakeHuman 的 UV（换算成米）"""
        b = s.b; F = [b['F'][k] for k in faces]; ids = np.unique(np.concatenate([np.array(f) for f in F])); mp = {int(j): i for i, j in enumerate(ids)}; o = make(name, b['P'][ids], [[mp[i] for i in f] for f in F]); o['ids'] = ids.tolist(); o['faces'] = list(map(int, faces)); o['sig'] = s.sig + str(len(faces))
        if uv: u = o.data.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', b['vt'][np.concatenate([b['FT'][k] for k in faces])].astype(np.float32).ravel()); select(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); import parts; parts.uvreal(o)
        return o
    def facew(s, *bones): return np.array([s.b['W'][f][:, [BN[x] for x in bones]].sum(1).mean() for f in s.b['F']])
    def weights(s, P):
        """最近人体表面的骨骼权重"""
        c, n, fi = s.surf.near(P); W = np.zeros((len(P), len(BN)))
        for i, f in enumerate(fi): v = s.surf.F[f]; d = 1 / (np.linalg.norm(s.surf.V[v] - c[i], axis=1) + 1e-4); W[i] = (s.Wv[v] * d[:, None]).sum(0) / d.sum()
        return W

# ---------- 网格片 ----------
def grid(name, P, cu=False, cv=False, cuts=(), flip=False):
    """P：nu×nv×3 的点阵；cu/cv 首尾相接；cuts：在这些 u 列把 UV 切开。UV 用实际弧长（米）"""
    P = np.asarray(P, float); nu, nv = P.shape[:2]; F, UVs = [], []; mu, mv = nu + cu, nv + cv; Q = P[np.arange(mu) % nu][:, np.arange(mv) % nv]; du = np.linalg.norm(np.diff(Q, axis=0), axis=2); dv = np.linalg.norm(np.diff(Q, axis=1), axis=2); U = np.concatenate([np.zeros((1, mv)), np.cumsum(du, 0)]); VV = np.concatenate([np.zeros((mu, 1)), np.cumsum(dv, 1)], 1); VV = np.repeat(VV.mean(0)[None], mu, 0); b = [0, *cuts, mu - 1]; seg = np.zeros((mu - 1), int); off = []
    x = 0.
    for k in range(len(b) - 1): c = (U[b[k]] + U[b[k + 1]]) / 2; w = (U[b[k + 1]] - U[b[k]]).max() / 2; seg[b[k]:b[k + 1]] = k; off.append((c, x + w)); x += 2 * w + .03
    for i in range(mu - 1):
        c, o_ = off[seg[i]]
        for j in range(mv - 1):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; q = q[::-1] if flip else q; F.append([(a % nu) * nv + (c_ % nv) for a, c_ in q]); UVs += [(U[a, c_] - c[c_] + o_[c_] if o_.ndim else U[a, c_] - c[c_] + o_, VV[a, c_]) for a, c_ in q]
    o = make(name, P.reshape(-1, 3), F); u = o.data.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array(UVs, np.float32).ravel()); return o
def subdiv(L, n=2, name=None, simple=False):
    """细分；原顶点保持在最前面，所以 高模[:低模点数] 就是低模的点"""
    H = copy(L, name or L.name + '_h'); m = H.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = n; m.subdivision_type = 'SIMPLE' if simple else 'CATMULL_CLARK'; m.boundary_smooth = 'PRESERVE_CORNERS'; m.use_limit_surface = False; return apply_mods(H)
def fit_low(L, H): setP(L, getP(H)[:len(L.data.vertices)])
def drape(H, pin, cols, frames=50, grow=0., g=1., mass=.35, tension=15, bend=1., shear=8, thick=.004, fric=8, quality=6, air=1, damp=5, selfc=False, goal=None, cq=3):
    """布料模拟并把结果写回 H。pin：每点 0~1 的固定程度；grow：布料比初始形状大多少（产生褶皱）"""
    s = bpy.context.scene; s.gravity = (0, 0, -9.81 * g); s.frame_start = 1; s.frame_end = frames; v = H.vertex_groups.new(name='pin'); pin = np.asarray(pin, float)
    for w in np.unique(np.round(pin, 2)):
        if w > 0: v.add(np.nonzero(np.abs(pin - w) < .0051)[0].tolist(), float(w), 'REPLACE')
    for c in cols:
        if not any(m.type == 'COLLISION' for m in c.modifiers): c.modifiers.new('c', 'COLLISION')
        c.collision.thickness_outer = thick; c.collision.thickness_inner = .02; c.collision.cloth_friction = fric; c.collision.use_culling = False
    m = H.modifiers.new('cloth', 'CLOTH'); c = m.settings; c.quality = quality; c.mass = mass; c.tension_stiffness = c.compression_stiffness = tension; c.shear_stiffness = shear; c.bending_stiffness = bend; c.air_damping = air; c.tension_damping = c.compression_damping = damp; c.shear_damping = damp; c.vertex_group_mass = 'pin'; c.shrink_min = -grow; c.pin_stiffness = 1; m.collision_settings.use_collision = bool(cols); m.collision_settings.distance_min = thick; m.collision_settings.collision_quality = cq; m.collision_settings.use_self_collision = selfc; m.collision_settings.self_distance_min = .004; m.point_cache.frame_start = 1; m.point_cache.frame_end = frames
    for f in range(1, frames + 1): s.frame_set(f)
    d = bpy.context.evaluated_depsgraph_get(); e = H.evaluated_get(d); P = np.empty(len(H.data.vertices) * 3, np.float32); e.data.vertices.foreach_get('co', P); H.modifiers.remove(m); H.vertex_groups.remove(H.vertex_groups['pin'])
    for c in cols: [c.modifiers.remove(x) for x in list(c.modifiers) if x.type == 'COLLISION']
    s.frame_set(1); setP(H, P.reshape(-1, 3)); return H
def push_out(o, surf, d, it=1):
    """把陷进曲面的点推到表面外 d"""
    for _ in range(it):
        P = getP(o); c, n, _f = surf.near(P); s = ((P - c) * n).sum(1); k = np.clip(d - s, 0, None) * (np.linalg.norm(P - c, axis=1) < .12); setP(o, P + n * k[:, None])
def rim(L, th=.004, w=.014, sel=None):
    """给布片的边做出厚度：向里折一圈。UV 折回布片内侧，不占贴图"""
    bm = bmesh.new(); bm.from_mesh(L.data); uv = bm.loops.layers.uv.active; rl = bm.faces.layers.int.get('rim') or bm.faces.layers.int.new('rim'); bm.normal_update(); be = [e for e in bm.edges if e.is_boundary and (sel is None or sel(np.array(e.verts[0].co) * .5 + np.array(e.verts[1].co) * .5))]; bv = {v for e in be for v in e.verts}; R1, R2, new = {}, {}, []; info = {}
    for v in bv:
        inn = [e.other_vert(v).co for e in v.link_edges if not e.is_boundary]
        if not inn: inn = [f.calc_center_median() for f in v.link_faces]
        t = (sum(inn, Vector()) / len(inn) - v.co); l = max(t.length, 1e-5); a = v.co - v.normal * th + t * (.1 * th / l); info[v] = (a, a + t * min(w / l, .9) - v.normal * th * .3)
    jobs = []
    for e in be:
        f = e.link_faces[0]; lp = next(l for l in f.loops if l.edge == e); a, b = lp.vert, lp.link_loop_next.vert; ua, ub = lp[uv].uv.copy(), lp.link_loop_next[uv].uv.copy(); uc, ud = lp.link_loop_next.link_loop_next[uv].uv.copy(), lp.link_loop_prev[uv].uv.copy(); jobs.append((a, b, ua, ub, uc, ud, f.material_index, f.smooth))
    for v, (p1, p2) in info.items(): R1[v] = bm.verts.new(p1); R2[v] = bm.verts.new(p2)
    for a, b, ua, ub, uc, ud, mi, sm in jobs:
        for q, us in (((b, a, R1[a], R1[b]), (ub, ua, ua.lerp(ud, .25), ub.lerp(uc, .25))), ((R1[b], R1[a], R2[a], R2[b]), (ub.lerp(uc, .25), ua.lerp(ud, .25), ua.lerp(ud, .8), ub.lerp(uc, .8)))):
            f = bm.faces.new(q); f.material_index = mi; f.smooth = sm; f[rl] = 1
            for l, u in zip(f.loops, us): l[uv].uv = u
    for e in be: e.smooth = False   # 折边处硬边，不影响布面法线
    bm.to_mesh(L.data); bm.free(); L.data.update()

# ---------- 小件 ----------
def lathe(name, prof, n=24, M=None, cap=False, flip=False):
    """prof：[(半径, 高)…]，绕 z 轴旋转"""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); p = np.array(prof, float); P = np.stack([np.cos(a)[:, None] * p[:, 0], np.sin(a)[:, None] * p[:, 0], np.repeat(p[None, :, 1], n, 0)], 2); o = grid(name, P, cu=True, flip=flip)
    faceout(o)
    if M is not None: setP(o, (np.asarray(M)[:3, :3] @ getP(o).T).T + np.asarray(M)[:3, 3])
    return o
def faceout(o, c=None):
    """法线统一朝外（以形心或给定点为准）"""
    n = len(o.data.polygons); a = np.empty(n * 3, np.float32); b = np.empty(n * 3, np.float32); w = np.empty(n, np.float32); o.data.polygons.foreach_get('center', a); o.data.polygons.foreach_get('normal', b); o.data.polygons.foreach_get('area', w); a, b = a.reshape(-1, 3), b.reshape(-1, 3); c = (a * w[:, None]).sum(0) / w.sum() if c is None else c
    if (((a - c) * b).sum(1) * w).sum() < 0: o.data.flip_normals()
    return o
def basis(p, z, x=None, s=1.):
    """以 z 为法线的局部坐标系矩阵"""
    z = unit(z); x = unit(np.cross(A(0, 1, 0) if abs(z[1]) < .9 else A(1, 0, 0), z)) if x is None else unit(np.asarray(x) - z * (np.asarray(x) @ z)); M = np.eye(4); M[:3, 0] = x * s; M[:3, 1] = np.cross(z, x) * s; M[:3, 2] = z * s; M[:3, 3] = p; return M
def place(o, M): c = copy(o); setP(c, (np.asarray(M)[:3, :3] @ getP(o).T).T + np.asarray(M)[:3, 3]); return c
def scatter(name, proto, Ms):
    """把一个小物体复制多份合成一个网格（铆钉、线脚）"""
    P = getP(proto); F = [list(p.vertices) for p in proto.data.polygons]; n = len(P); X = np.concatenate([(M[:3, :3] @ P.T).T + M[:3, 3] for M in Ms]); return make(name, X, [[i + n * k for i in f] for k in range(len(Ms)) for f in F])
def resample(P, step=None, n=None, closed=False):
    P = np.asarray(P, float); P = np.concatenate([P, P[:1]]) if closed else P; l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = n or max(2, int(round(l[-1] / step)) + 1); t = np.linspace(0, l[-1], n + (1 if closed else 0)); t = t[:-1] if closed else t; return np.stack([np.interp(t, l, P[:, k]) for k in range(3)], 1)
def spline(P, n=40, closed=False):
    """过点的 Catmull-Rom 曲线，再等距重采样"""
    P = np.asarray(P, float); Q = np.concatenate([P[-1:], P, P[:2]]) if closed else np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]]); o = []
    for i in range(1, len(Q) - 2):
        t = np.linspace(0, 1, 24, endpoint=False)[:, None]; a, b, c, d = Q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    o = np.concatenate(o + ([] if closed else [P[-1:]])); return resample(o, n=n, closed=closed)
def sweep(name, path, N, sec, closed=False, taper=None, open_sec=True, caps=False):
    """沿 path 扫掠截面 sec[(横向, 法向)…]；N：每点的法线"""
    P = np.asarray(path, float); n = len(P); T = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else unit(np.gradient(P, axis=0)); N = unit(np.asarray(N, float) - T * (np.asarray(N) * T).sum(1, keepdims=True)); S = np.cross(T, N); sec = np.array(sec, float); k = np.ones(n) if taper is None else np.asarray(taper, float); Q = P[:, None] + S[:, None] * (sec[None, :, :1] * k[:, None, None]) + N[:, None] * (sec[None, :, 1:] * k[:, None, None]); o = grid(name, Q, cu=closed, cv=not open_sec, flip=True); ref = np.repeat(N[:, None], len(sec), 1) if open_sec else Q - Q.mean(1, keepdims=True)
    if (getN(o) * ref.reshape(-1, 3)).sum() < 0: o.data.flip_normals()
    if caps: bm = bmesh.new(); bm.from_mesh(o.data); m = len(sec); bm.verts.ensure_lookup_table(); uv = bm.loops.layers.uv.active; [cap_face(bm, uv, [bm.verts[i] for i in r]) for r in (list(range(m)), list(range((n - 1) * m, n * m))[::-1])]; bm.to_mesh(o.data); bm.free()
    return o
def cap_face(bm, uv, vs):
    try: f = bm.faces.new(vs)
    except ValueError: return
    f.smooth = True; c = sum((v.co for v in vs), Vector()) / len(vs); f.normal_update(); n = f.normal; x = (vs[0].co - c).normalized(); y = n.cross(x)
    for l in f.loops: d = l.vert.co - c; l[uv].uv = (d.dot(x) - 1, d.dot(y) - 1)
def pipe(name, path, r, n=8, closed=False, taper=None, caps=False):
    P = np.asarray(path, float); T = unit(np.gradient(P, axis=0)); N = np.zeros_like(P); u = unit(np.cross(T[0], A(.3, .5, .8)))
    for i in range(len(P)): u = unit(u - T[i] * (u @ T[i])); N[i] = u
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); return sweep(name, P, N, np.stack([np.cos(a), np.sin(a)], 1) * r, closed, taper, open_sec=False, caps=caps)
STRAP = lambda w, t: [(-w / 2, -t * .3), (-w / 2 + t * .35, t), (w / 2 - t * .35, t), (w / 2, -t * .3)]
def STRAPH(w, t):   # 高模截面：圆边，靠边有压线槽
    x = np.linspace(-1, 1, 25) * w / 2; e = w / 2 - np.abs(x); y = t * np.sqrt(np.clip(1 - np.clip(1 - e / (t * .9), 0, 1) ** 2, 0, 1)); y -= t * .28 * np.exp(-((e - w * .13) / (w * .035)) ** 2); return [(-w / 2, -t * .3), *zip(x, y), (w / 2, -t * .3)]
def stitches(path, N, step=.007, l=.0045, r=.0009, lift=.0003):
    """沿路径缝一行线脚"""
    P = resample(path, step=step); t = np.linspace(0, 1, len(path)); N = unit(np.stack([np.interp(np.linspace(0, 1, len(P)), t, np.asarray(N)[:, k]) for k in range(3)], 1)); T = unit(np.gradient(P, axis=0)); a = np.linspace(-1, 1, 5); s = make('线', np.array([[x * l / 2, r * c * math.sqrt(max(1 - x * x * .8, 0)), r * d * math.sqrt(max(1 - x * x * .8, 0))] for x in a for c, d in ((1, 0), (0, 1), (-1, 0), (0, -1))]), [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(4) for j in range(4)]); Ms = []
    for p, n, d in zip(P, N, T): M = np.eye(4); x = unit(d + rng.normal(0, .08, 3)); z = unit(n - x * (n @ x)); M[:3, 0] = x; M[:3, 2] = z; M[:3, 1] = np.cross(z, x); M[:3, 3] = p + n * lift; Ms.append(M)
    o = scatter('线脚', s, Ms); bpy.data.objects.remove(s); return o
def rivets(P, N, r=.004, h=.5, seg=12):
    s = lathe('钉', [(r * 1.02, -r * .3), (r, r * .12), (r * .93, r * h * .55), (r * .7, r * h * .85), (r * .36, r * h), (0, r * h * 1.03)], seg); o = scatter('铆钉', s, [basis(p, n) for p, n in zip(P, N)]); bpy.data.objects.remove(s); return o

# ---------- 高模细节 ----------
def dist_path(P, path, chunk=20000):
    """点到折线的距离"""
    a = np.asarray(path, float); p, d = a[:-1], np.diff(a, axis=0); L2 = (d * d).sum(1).clip(1e-12); o = np.empty(len(P))
    for i in range(0, len(P), chunk): q = P[i:i + chunk, None] - p[None]; t = np.clip((q * d).sum(2) / L2, 0, 1); o[i:i + chunk] = np.sqrt(((q - d * t[..., None]) ** 2).sum(2)).min(1)
    return o
def groove(H, path, w=.004, d=.0025, puff=.0012, pw=.014):
    """缝线凹槽，两侧微微鼓起"""
    P = getP(H); N = getN(H); x = dist_path(P, path); setP(H, P + N * (-d * np.exp(-(x / w) ** 2) + puff * np.exp(-((x - pw * .6) / (pw * .5)) ** 2))[:, None])
def bdist(H, sel=None):
    """每个点到布边的距离"""
    P = getP(H); b = border(H); b = b[[sel(p) for p in P[b]]] if sel is not None else b
    if not len(b): return np.full(len(P), 9.)
    from mathutils.kdtree import KDTree
    k = KDTree(len(b)); [k.insert(P[i], j) for j, i in enumerate(b)]; k.balance(); return np.array([k.find(p)[2] for p in P])
def hem(H, w=.018, t=.0016, sel=None): x = bdist(H, sel); setP(H, getP(H) + getN(H) * (t * sst(w * 1.15, w * .9, x) - t * .9 * np.exp(-((x - w) / (w * .14)) ** 2))[:, None])
def fx(H, mud=None, tint=None, gain=1., r=6, edge=0.):
    """计算磨损、积垢、泥污、调色四个通道，存成顶点色 fx"""
    P = getP(H); N = getN(H); E = edges(H); c = ((lap(P, E, r, .5) - P) * N).sum(1); c2 = ((lap(P, E, r * 8, .5) - P) * N).sum(1); s = np.percentile(np.abs(c), 92) + 1e-7; s2 = np.percentile(np.abs(c2), 92) + 1e-7; q = np.clip(-c / s, -1, 1) * .55 + np.clip(-c2 / s2, -1, 1) * .45; wear = np.clip((q * gain - .22) / .78, 0, 1); cav = np.clip(-q * gain, 0, 1)
    if edge: wear = np.maximum(wear, edge * np.exp(-bdist(H) / .006))
    m = np.zeros(len(P)) if mud is None else np.clip(mud(P) if callable(mud) else np.full(len(P), mud), 0, 1); t = np.zeros(len(P)) if tint is None else np.clip(np.broadcast_to(tint(P) if callable(tint) else tint, len(P)), 0, 1); a = H.data.color_attributes.get('fx') or H.data.color_attributes.new('fx', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.stack([wear, cav, m, t], 1).astype(np.float32).ravel()); return H

# ---------- 材质 ----------
_im = {}
def tex_mean(p):
    if p not in _im: i = bpy.data.images.load(p); a = fog._pix(i); _im[p] = (i, float((a[..., 0] * .3 + a[..., 1] * .59 + a[..., 2] * .11).mean()))
    return _im[p]
def surface(name, color, tex=None, size=.3, detail=.8, bump=.5, rough=(.5, .9), metal=0., wear=None, wear_k=1., grime=(.03, .024, .018), grime_k=.8, mud=(.13, .095, .06), vary=.25, tint=None, wear_rough=None, scratch=0., emit=None, estr=1., fine=0., spots=None, glow=False):
    """通用做旧材质。tex：Poly Haven 贴图名（方盒投影，size 为一张贴图对应的米数）；wear/cav/mud/tint 来自 fx 顶点色"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; nd, L = t.nodes, t.links; P = nd['Principled BSDF']; new = lambda k, **a: (lambda n: ([setattr(n, x, y) for x, y in a.items()], n)[1])(nd.new('ShaderNode' + k)); co = new('TexCoord').outputs['Object']; at = new('Attribute', attribute_name='fx'); sp = new('SeparateColor'); L.new(at.outputs['Color'], sp.inputs[0]); W_, C_, M_, T_ = sp.outputs[0], sp.outputs[1], sp.outputs[2], at.outputs['Alpha']
    def math_(op, a, b=None, c=None, clamp=False):
        n = new('Math', operation=op, use_clamp=clamp)
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L.new(x, n.inputs[i])
        return n.outputs[0]
    def mix(a, b, f):
        n = new('Mix', data_type='RGBA'); [L.new(x, n.inputs[i]) if not isinstance(x, tuple) else setattr(n.inputs[i], 'default_value', (*x, 1)) for i, x in ((6, a), (7, b))]; L.new(f, n.inputs[0]) if not isinstance(f, float) else setattr(n.inputs[0], 'default_value', f); return n.outputs[2]
    def nz_(s, d=4, r=.6, dist=0.): n = new('TexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = d; n.inputs['Roughness'].default_value = r; n.inputs['Distortion'].default_value = dist; L.new(co, n.inputs['Vector']); return n.outputs['Fac']
    big = nz_(4.5, 5, .65); mid = nz_(28, 5, .7); small = nz_(160, 3, .7); base = (*color,); h = None; gv = math_('SUBTRACT', 1., math_('MULTIPLY', math_('SUBTRACT', big, .5), -2 * vary)); gv = math_('ADD', gv, math_('MULTIPLY', math_('SUBTRACT', mid, .5), vary)); rr = nz_(12, 5, .7)
    if tex:
        mp = new('Mapping'); mp.inputs['Scale'].default_value = (1 / size,) * 3; L.new(co, mp.inputs['Vector'])
        def img(k):
            im, mean = tex_mean(f'{PH}/{tex}/{k}.jpg'); n = new('TexImage', projection='BOX', projection_blend=.25); n.image = im; im.colorspace_settings.name = 'Non-Color'; L.new(mp.outputs[0], n.inputs[0]); b = new('RGBToBW'); L.new(n.outputs[0], b.inputs[0]); return b.outputs[0], mean
        d, dm = img('diff'); d = math_('POWER', math_('DIVIDE', d, dm), detail * 2); gv = math_('MULTIPLY', gv, d); h, _ = img('disp'); rr, rm = img('rough'); rr = math_('ADD', math_('MULTIPLY', math_('SUBTRACT', rr, rm), 2.), math_('ADD', math_('MULTIPLY', math_('SUBTRACT', big, .5), .6), .5))
    c = base
    if tint: c = mix(base, tint, T_)
    vm = new('VectorMath', operation='SCALE'); (L.new(c, vm.inputs[0]) if not isinstance(c, tuple) else setattr(vm.inputs[0], 'default_value', c)); L.new(gv, vm.inputs['Scale']); c = vm.outputs[0]; ro = math_('ADD', math_('MULTIPLY', rr, rough[1] - rough[0]), rough[0], clamp=True); me = metal
    wf = math_('MULTIPLY', math_('MULTIPLY', W_, wear_k), math_('ADD', math_('MULTIPLY', math_('SUBTRACT', mid, .38), 3.2), .25, clamp=True), clamp=True)
    if scratch: v = nz_(55, 2, .5, 6.); wf = math_('MAXIMUM', wf, math_('MULTIPLY', math_('GREATER_THAN', math_('MULTIPLY', v, big), 1 - scratch), .7))
    if wear: c = mix(c, wear, wf); ro = math_('ADD', ro, math_('MULTIPLY', wf, (wear_rough if wear_rough is not None else rough[0] * .8) - (rough[0] + rough[1]) / 2), clamp=True)
    gf = math_('MULTIPLY', math_('MULTIPLY', C_, grime_k), math_('ADD', math_('MULTIPLY', math_('SUBTRACT', big, .35), 2.), .45, clamp=True), clamp=True); c = mix(c, grime, gf); ro = math_('ADD', ro, math_('MULTIPLY', gf, .2 if metal < .5 else .35), clamp=True)
    if spots: sf = math_('MULTIPLY', math_('SUBTRACT', math_('MULTIPLY', big, mid), .27), 14., clamp=True); sf = math_('MULTIPLY', sf, spots[1]); c = mix(c, spots[0], sf); ro = math_('ADD', ro, math_('MULTIPLY', sf, .3), clamp=True)
    mf = math_('MULTIPLY', M_, math_('ADD', math_('MULTIPLY', math_('SUBTRACT', math_('ADD', math_('MULTIPLY', mid, .5), math_('MULTIPLY', big, .5)), .42), 4.), M_, clamp=True), clamp=True); c = mix(c, mud, mf); ro = math_('ADD', ro, math_('MULTIPLY', mf, .3), clamp=True)
    if metal: me = math_('MULTIPLY', math_('SUBTRACT', 1., math_('MAXIMUM', math_('MULTIPLY', gf, .75), mf)), metal); me = math_('MULTIPLY', me, math_('SUBTRACT', 1., math_('MULTIPLY', sf, .9))) if spots else me; L.new(me, P.inputs['Metallic'])
    L.new(c, P.inputs['Base Color']); ro = math_('MAXIMUM', ro, .12); L.new(ro, P.inputs['Roughness']); bn = None
    for hh, dist in ((h, .0025 * bump), (small, .0012 * fine), (mid, .003 * fine)):
        if hh is None or not dist: continue
        b = new('Bump'); b.inputs['Distance'].default_value = dist; b.inputs['Strength'].default_value = 1; L.new(hh, b.inputs['Height']); L.new(bn, b.inputs['Normal']) if bn else None; bn = b.outputs[0]
    if bn: L.new(bn, P.inputs['Normal'])
    if emit: P.inputs['Emission Color'].default_value = (*emit, 1); P.inputs['Emission Strength'].default_value = estr
    if glow: q = new('VectorMath', operation='SCALE'); q.inputs[0].default_value = emit; L.new(T_, q.inputs['Scale']); L.new(q.outputs[0], P.inputs['Emission Color'])   # 亮度随 fx 的第四通道变化
    return m

# ---------- 部件与装配 ----------
class Piece:
    """low 低模（带 UV），highs 高模列表（各自带材质）。w：骨骼名 / 函数(P, 边)->权重 / None（用人体权重）；mirror：做完左边再镜像出右边，共用贴图；dens：贴图密度倍数"""
    def __init__(s, low, highs, w=None, mirror=False, dens=1., smooth_w=0, edge=None, ext=.010, ray=.03, spread=False): s.spread = spread; s.low, s.highs, s.w, s.mirror, s.dens, s.sw, s.edge = low, list(highs), w, mirror, dens, smooth_w, edge; s.ext, s.ray = ext, ray
def give(o, m): o.data.materials.clear(); o.data.materials.append(m); return o
def mirrorW(W): return W[:, [BN[b.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right')] if b.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right') in BN else BN['RightHandThumb2'] if 'Thumb' in b else i for i, b in enumerate(anim.BONES)]]
def assemble(name, pieces, human, out, size=2048, samples=12, ao_d=.35, budget=(28000, 9000, 2800), sheen=.5, two=True, emit=True, final=True, margin=.0035, normal_samples=4, pack=('CONVEX', 'AXIS_ALIGNED'), shade_black=False):
    """打包 UV、烘焙、算权重、反算绑定姿势、做三级细节并导出。返回 (材质字典, [lod0..2])（建模姿势下的低模留在 name_pose）"""
    lows, Ws = [], []
    for i, p in enumerate(pieces):
        o = p.low; P = getP(o); E = edges(o); W = human.weights(P) if p.w is None else np.eye(len(BN))[[BN[p.w]] * len(P)] if isinstance(p.w, str) else p.w(P, E)
        if p.sw: W = lap(W, E, p.sw, .6)
        W = np.maximum(W, 0); k = np.argsort(-W, 1)[:, :4]; Z = np.zeros_like(W); np.put_along_axis(Z, k, np.take_along_axis(W, k, 1), 1); W = Z / Z.sum(1, keepdims=True); Ws.append(W); lows.append(o); print(f'  {o.name}: {tris(o)} 面' + (' ×2' if p.mirror else ''), 'x', sum(tris(h) for h in p.highs))
        u = o.data.uv_layers.active; a = np.empty(len(u.data) * 2, np.float32); u.data.foreach_get('uv', a); a = a.reshape(-1, 2) * p.dens; a[:, 0] += 50 * i; u.data.foreach_set('uv', a.ravel()); keep = u.name
        for x in [x.name for x in o.data.uv_layers if x.name != keep]: o.data.uv_layers.remove(o.data.uv_layers[x])
        o.data.uv_layers[0].name = 'UVMap'
    # 合并、装箱
    J = join([copy(o) for o in lows], name + '_pose'); J.data.materials.clear(); select(J); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.context.scene.tool_settings.use_uv_select_sync = False; tp = __import__('time').time(); bpy.ops.uv.pack_islands(rotate=True, rotate_method=pack[1], scale=True, merge_overlap=False, margin_method='FRACTION', margin=margin, shape_method=pack[0]); print(f'  装箱 {__import__("time").time() - tp:.0f}s'); bpy.ops.object.mode_set(mode='OBJECT'); W = np.concatenate(Ws); cnt = [len(o.data.vertices) for o in lows]; off = np.repeat(np.arange(len(lows)), cnt); P0 = getP(J)
    ua = np.empty(len(J.data.loops) * 2, np.float32); J.data.uv_layers['UVMap'].data.foreach_get('uv', ua); ua = ua.reshape(-1, 2); J.data.calc_loop_triangles(); tl = np.array([t.loops[:] for t in J.data.loop_triangles]); q = ua[tl]; ar = np.abs(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])).sum() / 2; vi = np.array([t.vertices[:] for t in J.data.loop_triangles]); wr = np.linalg.norm(np.cross(P0[vi[:, 1]] - P0[vi[:, 0]], P0[vi[:, 2]] - P0[vi[:, 0]]), axis=1).sum() / 2; print(f'  UV 占用 {ar:.2f}，表面 {wr:.2f} 平方米，约 {1000 * math.sqrt(wr / max(ar, 1e-6)) / size:.2f} 毫米/像素')
    os.makedirs(out, exist_ok=True); full = copy(J, 'full'); bm = bmesh.new(); bm.from_mesh(J.data); rl = bm.faces.layers.int.get('rim'); bmesh.ops.delete(bm, geom=[f for f in bm.faces if rl and f[rl]], context='FACES_ONLY'); bm.to_mesh(J.data); bm.free()   # 折边和布面共用 UV，不参加烘焙
    mats = bake_set(name, J, pieces, off, P0, out, size, samples, ao_d, emit, normal_samples, shade_black); mats.update(sheen=sheen, two=two)
    bpy.data.objects.remove(J); J = full; J.name = name + '_pose'
    if not final: return mats, J, W
    # 镜像、权重、反算
    parts = [J]; WW = [W]; mi = [i for i, p in enumerate(pieces) if p.mirror]
    if mi:
        K = copy(J, 'mir'); bm = bmesh.new(); bm.from_mesh(K.data); bm.verts.ensure_lookup_table(); keep = np.isin(off, mi); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(~keep)[0]], context='VERTS'); bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(K.data); bm.free(); Q = getP(K); Q[:, 0] *= -1; setP(K, Q); parts.append(K); WW.append(mirrorW(W[keep]))
    W = np.concatenate(WW); J = join(parts, name + '_pose'); P = getP(J); L0 = copy(J, name); B_, _ = anim.unskin_points(P, W, GUARD); setP(L0, B_)
    for o in (L0, J):
        o.vertex_groups.clear()
        for b, i in BN.items():
            g = None; w = W[:, i]
            for x in np.unique(np.round(w[w > .002], 3)): g = g or o.vertex_groups.new(name=b); g.add(np.nonzero(np.abs(w - x) < 5.1e-4)[0].tolist(), float(x), 'REPLACE')
        if not o.data.materials: o.data.materials.append(bpy.data.materials.new('预览'))
    fix_weights(L0); n = tris(L0); print('  LOD0', n); L = [L0 if n <= budget[0] else decimate(L0, budget[0] - 50, name + '0')]
    for k in (1, 2): L.append(decimate(L[0], budget[k] - 20, name + str(k))); fix_weights(L[k])
    export(out, [('body', 0, L)], [mats], skel='body', bind='warden'); return mats, J, W, L
def fillin(maps, hole, it=60):
    """把空洞像素从边缘向里逐圈填满"""
    h = hole.copy()
    for _ in range(it):
        ok = ~h; n = sum(np.roll(ok, d, a).astype(np.float32) for d in (1, -1) for a in (0, 1)); f = h & (n > 0)
        if not f.any(): break
        for m in maps: q = np.where(ok[..., None], m, 0); m[f] = (sum(np.roll(q, d, a) for d in (1, -1) for a in (0, 1))[f] / n[f][:, None])
        h &= ~f
def bake_set(name, J, pieces, off, P0, out, size, samples, ao_d, emit, ns, shade_black=False):
    """每个部件单独拉开距离后烘焙，避免相邻部件互相串；最后再在原位烘一遍整体遮蔽"""
    s = bpy.context.scene; s.cycles.samples = samples; s.cycles.use_denoising = False; b = s.render.bake; b.margin = 10; b.margin_type = 'ADJACENT_FACES'; b.use_clear = True; GAP = lambda i: np.stack([np.asarray(i) % 5 - 2, np.asarray(i) // 5 % 5 - 2, np.asarray(i) // 25], -1) * 2.5; part = lambda Q: np.sign(Q[:, :1]) * sst(.002, .07, np.abs(Q[:, :1])) * A(.22, 0, 0)   # 左右腿拉开，内侧才不会互相挡住
    X1 = P0 + GAP(off)
    for i, p in enumerate(pieces):
        if p.spread: X1[off == i] += part(P0[off == i])
    setP(J, X1); hs = []; vis = []
    for o in bpy.data.objects:
        if o.type == 'MESH': vis.append((o.name, o.hide_render)); o.hide_render = True
    J.hide_render = False
    for i, p in enumerate(pieces):
        for h in p.highs: q = getP(h); setP(h, q + GAP(i) + (part(q) if p.spread else 0)); hs.append(h)
    big = join(hs, name + '_高模'); big.hide_render = False; hs = [big]   # 合成一个再烘：逐个物体打射线非常慢
    cage = copy(J, '笼'); setP(cage, getP(J) + getN(J) * np.array([p.ext for p in pieces])[off][:, None]); cage.hide_render = True   # 每个部件用自己的外扩距离
    bpy.context.view_layer.update(); bk = bpy.data.materials.new('bake'); bk.use_nodes = True; J.data.materials.clear(); J.data.materials.append(bk); mats = {m for h in hs for m in h.data.materials}
    def run(kind, own, data=True):
        t0_ = __import__('time').time(); img = fog._img(kind, size, data); n = bk.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; bk.node_tree.nodes.active = n; b.use_selected_to_active = not own; b.use_cage = not own; b.cage_object = None if own else cage; select(*([J] if own else [*hs, J]), active=J); bpy.ops.object.bake(type=kind); a = fog._pix(img); bk.node_tree.nodes.remove(n); bpy.data.images.remove(img); print(f'    {kind} {__import__("time").time() - t0_:.0f}s', flush=True); return a
    def chan(sock):
        undo = []
        for m in mats:
            t = m.node_tree; p = t.nodes['Principled BSDF']; o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); e = t.nodes.new('ShaderNodeEmission')
            if sock == 'AO': a = t.nodes.new('ShaderNodeAmbientOcclusion'); a.samples = 12; a.only_local = True; a.inputs['Distance'].default_value = .03; t.links.new(a.outputs['AO'], e.inputs['Color'])
            else:
                i = p.inputs[sock]
                if i.links: t.links.new(i.links[0].from_socket, e.inputs['Color'])
                else: v = i.default_value; e.inputs['Color'].default_value = tuple(v) if hasattr(v, '__len__') else (v, v, v, 1)
                if sock == 'Emission Color': e.inputs['Strength'].default_value = p.inputs['Emission Strength'].default_value if p.inputs['Emission Strength'].default_value != 1 or i.links or max(i.default_value[:3]) < .999 else 0
            t.links.new(e.outputs[0], o.inputs['Surface']); undo.append((t, e, o, p))
        a = run('EMIT', False, sock != 'Base Color')
        for t, e, o, p in undo: t.links.new(p.outputs[0], o.inputs['Surface']); t.nodes.remove(e)
        return a
    c = chan('Base Color'); r = chan('Roughness'); me = chan('Metallic'); a1 = chan('AO'); em = chan('Emission Color') if emit else None; hole = c[..., :3].sum(-1) <= 1e-7; s.cycles.samples = ns; b.normal_space = 'TANGENT'; n = run('NORMAL', False);
    if hole.any():   # 没打到高模的像素（重叠的褶缝）用周围的颜色补上
        a1[hole] = 1; bad = hole & (np.abs(n[..., :3]).sum(-1) < .02) if False else hole; n[bad] = (.5, .5, 1, 1); fillin((c, r, me), hole)
    v = n[..., :3] * 2 - 1; k = sst(.05, .40, v[..., 2]); a1[..., 0] = np.maximum(a1[..., 0], .55 * (1 - k)); v[..., :2] *= k[..., None]; v[..., 2] = np.maximum(v[..., 2], .15) * k + 1 - k; v /= np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6); n[..., :3] = v * .5 + .5   # 深褶和贴在一起的面会烘出朝里的法线，压回正面，否则受光发黑
    s.cycles.samples = samples
    bpy.data.meshes.remove(big.data); bpy.data.objects.remove(cage); b.use_cage = False
    setP(J, P0); K = None; mi = [i for i, p in enumerate(pieces) if p.mirror]   # 整体遮蔽：连镜像的另一半一起算
    if mi: K = copy(J, 'k'); q = P0.copy(); q[:, 0] *= -1; q[~np.isin(off, mi)] = (0, 0, -50); setP(K, q)
    t = bk.node_tree; a = t.nodes.new('ShaderNodeAmbientOcclusion'); a.samples = 16; a.inputs['Distance'].default_value = ao_d; e = t.nodes.new('ShaderNodeEmission'); t.links.new(a.outputs['AO'], e.inputs[0]); o = next(n_ for n_ in t.nodes if n_.type == 'OUTPUT_MATERIAL'); t.links.new(e.outputs[0], o.inputs[0]); a2 = run('EMIT', True)
    if K: bpy.data.objects.remove(K)
    for o_, v in vis:
        if o_ in bpy.data.objects: bpy.data.objects[o_].hide_render = v
    ao = np.clip(a1[..., 0], 0, 1) ** .8 * (.35 + .65 * np.clip(a2[..., 0] * 1.12, 0, 1) ** .8)   # 整体遮蔽留个底，腿张开时内侧不至于一片黑
    col = c[..., :3] * (.62 + .38 * ao[..., None]); np.savez_compressed(os.path.join(WORK, 'tmp', name + '_maps.npz'), c=col[::2, ::2].astype(np.float16), n=n[::2, ::2, :3].astype(np.float16), a=ao[::2, ::2].astype(np.float16))
    if shade_black: ao = ao * np.clip(c[..., :3].mean(-1) / .016, .06, 1)   # 近黑的面连环境光和绒光一起压掉，真正隐进阴影
    res = dict(name=name, c=f'{name}_c.dds', n=f'{name}_n.dds', m=f'{name}_m.dds', rough=1, metal=1); save_dds(col, f'{out}/{name}_c.dds', srgb=True, linear=True); save_dds(n[..., :3], f'{out}/{name}_n.dds', normal=True); save_dds(np.stack([ao, r[..., 0], me[..., 0]], -1), f'{out}/{name}_m.dds')
    if emit:
        k = float(em[..., :3].max())
        if k > .01: save_dds(np.clip(em[..., :3] / k, 0, 1), f'{out}/{name}_e.dds', srgb=True, linear=True); res.update(e=f'{name}_e.dds', emissive=[k] * 3)
    return res

# ---------- 检查 ----------
def shot(path, obs, target=(0, 0, 1), dist=3.2, angle=25, height=.12, size=(900, 1100), samples=12, fov=35):
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = o not in obs
    preview(f'{WORK}/prev/{path}', target, dist, angle, height, size, samples, fov)

# ---------- 缓存（布料模拟较慢，参数没变就直接读上次的结果） ----------
def memo(key, fn, *a, **k):
    """key：名字；参数（数字/字符串/元组）和 fn 源码变了才重算。fn 返回若干网格物体"""
    import hashlib, inspect, pickle
    def sg(x): return x.sig if isinstance(x, (Human, Surf)) else str(x.get('sig', '')) if isinstance(x, bpy.types.Object) else '[' + ','.join(map(sg, x)) + ']' if isinstance(x, list) else repr(x)
    sig = hashlib.md5((key + inspect.getsource(fn) + sg(list(a)) + ','.join(y + sg(z) for y, z in sorted(k.items()))).encode()).hexdigest()[:12]; f = f'{WORK}/tmp/memo_{key}_{sig}.pkl'
    if os.path.exists(f):
        o = []
        for n, P, F, U, S in pickle.load(open(f, 'rb')):
            x = make(n, P, F); x['sig'] = sig; o.append(x)
            if U is not None: u = x.data.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', U)
        return o
    r = fn(*a, **k); D = []
    for x in r:
        U = None
        if x.data.uv_layers: U = np.empty(len(x.data.loops) * 2, np.float32); x.data.uv_layers.active.data.foreach_get('uv', U)
        D.append((x.name, getP(x), [list(p.vertices) for p in x.data.polygons], U, None))
    for x in r: x['sig'] = sig
    pickle.dump(D, open(f, 'wb')); return list(r)
