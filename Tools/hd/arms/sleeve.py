"""袖子：在绑定空间里做右臂（沿 X 轴伸直），左臂用镜像、共用贴图。衣褶来自布料模拟，结果存成 npz。
圆柱坐标：s 从腕关节往肩膀量（米），th 绕手臂，th=0 朝待机时的上方。"""
from kit import *
WR = V(-.6816, .059, 1.4792); LEN = .2415
def frame():
    """待机时“上”方在绑定空间前臂上的方向"""
    r = Rig(); M = to_blender(r.pose(stance('warden'))['RightForeArm']); up = M[:3, :3].T @ V(0, 0, 1); up[0] = 0; up = nrm(up); return up, np.cross(V(1, 0, 0), up)
UP, SIDE = frame()
def cyl(s, th, r): return WR + np.stack([s, 0 * s, 0 * s], -1) + (np.cos(th) * r)[..., None] * UP + (np.sin(th) * r)[..., None] * SIDE
def grid(nu, nv, closed=True):
    F = []
    for j in range(nv - 1):
        for i in range(nu if closed else nu - 1): k = (i + 1) % nu; F.append((j * nu + i, j * nu + k, (j + 1) * nu + k, (j + 1) * nu + i))
    return F
def simulate(name, rad, arm, s0=.012, s1=.37, slack=1.2, nu=96, nv=130, frames=60, bend=6., tens=30., grav=1., twist=0., seed=1, mass=.35, damp=8., press=0., density=None):
    """rad(s)：袖筒半径；arm(s)：里面手臂的半径；slack：布比手臂长多少。袖口从远处推回来，挤出褶子"""
    fn = WORK + f'tmp/cloth_{name}.npz'; key = str((name, [round(float(rad(s)), 4) for s in np.linspace(s0, s1, 9)], [round(float(arm(s)), 4) for s in np.linspace(s0, s1, 9)], s0, s1, slack, nu, nv, frames, bend, tens, grav, twist, seed, mass, damp, press, 'x10'))
    if os.path.exists(fn):
        z = np.load(fn)
        if str(z['key']) == key: return z['P'], z['R'], nu, nv
    th = np.linspace(0, 2 * np.pi, nu, endpoint=False); v = np.linspace(0, 1, nv); S_, T_ = np.meshgrid(v, th, indexing='ij'); s = s1 - (s1 - s0) * slack * (1 - S_); r = np.vectorize(rad)(s0 + (s1 - s0) * S_); rng = np.random.default_rng(seed); P0 = cyl(s, T_, r).reshape(-1, 3); R = np.stack([np.cos(T_) * .055, np.sin(T_) * .055, s1 - (s1 - s0) * slack * (1 - S_)], -1).reshape(-1, 3); jit = fbm(R * 30 + seed, 3); C = cyl(s, T_, 0 * s).reshape(-1, 3); P0 = P0 + nrm_rows(P0 - C) * jit[:, None] * .004
    K = 10.; o = make(P0 * K, grid(nu, nv), 'cloth'); P1 = P0.copy(); s2 = s0 + (s1 - s0) * S_; P1 = cyl(s2, T_ + twist * (1 - S_), r).reshape(-1, 3); g = o.vertex_groups.new(name='pin'); g.add([int(i) for i in range(nu * 2)] + [int(i) for i in range(nu * (nv - 2), nu * nv)], 1., 'REPLACE')
    o.shape_key_add(name='b'); k = o.shape_key_add(name='push'); k.data.foreach_set('co', (P1 * K).astype(np.float32).reshape(-1)); k.value = 0; k.keyframe_insert('value', frame=1); k.value = 1; k.keyframe_insert('value', frame=int(frames * .6))
    ss = np.linspace(-.10, .5, 40); A = make(K * cyl(np.repeat(ss, 48), np.tile(np.linspace(0, 2 * np.pi, 48, endpoint=False), 40), np.repeat(np.vectorize(arm)(ss), 48)), grid(48, 40), 'arm'); cm = A.modifiers.new('c', 'COLLISION'); A.collision.thickness_outer = .01; A.collision.cloth_friction = 12
    c = o.modifiers.new('cl', 'CLOTH'); q = c.settings; q.quality = 6; q.mass = mass; q.tension_stiffness = q.compression_stiffness = tens; q.shear_stiffness = tens * .5; q.bending_model = 'ANGULAR'; q.bending_stiffness = bend; q.tension_damping = q.compression_damping = q.shear_damping = damp; q.bending_damping = .5; q.air_damping = 2; q.vertex_group_mass = 'pin'; q.pin_stiffness = 1
    if press: q.use_pressure = True; q.uniform_pressure_force = press
    c.collision_settings.use_collision = True; c.collision_settings.distance_min = .01; c.collision_settings.use_self_collision = False; c.point_cache.frame_start = 1; c.point_cache.frame_end = frames; sc = bpy.context.scene; dn = -UP * 9.8 * grav; sc.use_gravity = True; sc.gravity = dn.tolist(); sc.frame_start = 1; sc.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a = np.empty(nu * nv * 3, np.float32); e.data.vertices.foreach_get('co', a); P = a.reshape(-1, 3).astype(float) / K; np.savez_compressed(fn, P=P, R=R, key=key); bpy.data.objects.remove(o); bpy.data.objects.remove(A); sc.frame_set(1); return P, R, nu, nv
def nrm_rows(a): return a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
def tube_uv(o, nu, nv, u, v):
    """按网格序号写 UV：u 绕一圈（最后一列接到 1），v 沿长度的数组"""
    me = o.data; U = np.empty((len(me.loops), 2), np.float32); L = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', L); i = L % nu; j = L // nu; ps = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', ps); wrapf = np.zeros(len(L), bool)
    for s in ps:
        k = i[s:s + 4]
        if k.max() == nu - 1 and k.min() == 0: wrapf[s:s + 4] = k == 0
    x = np.where(wrapf, 1., i / nu); U[:, 0] = u[0] + (u[1] - u[0]) * x; U[:, 1] = np.asarray(v)[j]; me.uv_layers.new(name='UVMap').data.foreach_set('uv', U.reshape(-1))
def lathe(profile, n, name, wob=None, close=False):
    """profile：[(s, r)…]，绕手臂轴转一圈；wob(th, j) 给半径加起伏，也可以改 s"""
    th = np.linspace(0, 2 * np.pi, n, endpoint=False); P = []; R = []; l = np.r_[0, np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(profile, profile[1:])])]
    for j, (s, r) in enumerate(profile):
        ds, dr = wob(th, j, s, r) if wob else (0 * th, 0 * th); P.append(cyl(s + ds, th, r + dr)); R.append(np.stack([th * .058, l[j] + 0 * th, 0 * th], 1))
    o = make(np.concatenate(P), grid(n, len(profile)), name); attr(o, 'rest', np.concatenate(R)); attr(o, 'pl', np.repeat(l, n)); attr(o, 'along', np.repeat(l, n)); attr(o, 'cth', np.tile(np.cos(th), len(profile))); attr(o, 'sth', np.tile(np.sin(th), len(profile))); return o, l
def knob(profile, n, name):
    """纽扣、铆钉：profile [(r, z)…] 绕 Z 转，首尾 r=0 收口"""
    V_ = []; F = []; a = np.linspace(0, 2 * np.pi, n, endpoint=False); rows = []
    for r, z in profile:
        if r < 1e-6: rows.append([len(V_)]); V_.append((0, 0, z))
        else: rows.append(list(range(len(V_), len(V_) + n))); V_ += [(r * math.cos(x), r * math.sin(x), z) for x in a]
    for A, B in zip(rows, rows[1:]):
        for i in range(n):
            k = (i + 1) % n
            if len(A) == 1: F.append((A[0], B[i], B[k]))
            elif len(B) == 1: F.append((A[i], B[0], A[k]))
            else: F.append((A[i], B[i], B[k], A[k]))
    o = make(V_, F, name); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def stick(o, tree, s, th, lift=0., r=.09):
    """把 o（+Z 朝外）贴到袖子表面 (s, th) 处"""
    e = cyl(np.array(s), np.array(th), np.array(r)); c = cyl(np.array(s), np.array(th), np.array(0.)); d = nrm(e - c); h, n, _, _ = tree.ray_cast(Vector(e), Vector(-d)); n = V(*n); n = n if n @ d > 0 else -n; n = nrm(n * .6 + d * .4); x = nrm(np.cross(V(1, 0, 0), n)) * 1.; y = np.cross(n, x); M = np.eye(4); M[:3, 0] = x; M[:3, 1] = y; M[:3, 2] = n; M[:3, 3] = V(*h) + n * lift; o.data.transform(Matrix(M.tolist())); return o
def bvh(*obs):
    from mathutils.bvhtree import BVHTree
    P = []; F = []
    for o in obs: k = len(P); P += [tuple(v.co) for v in o.data.vertices]; F += [[i + k for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(P, F)
def brass(name='brass', space=None, **k): m = Mat(name); return m.done(*brass_n(m, m.attr(space, True) if space else m.obj(), **k))
def brass_n(m, R, tint=(.48, .245, .098), dirt=(.055, .034, .017), rough=.40, scale=1., patina=.25):
    """旧黄铜：棱角磨亮、凹处发黑、零星铜绿"""
    big = m.noise(R, 60 * scale, 5, .6); fine = m.noise(R, 700 * scale, 4, .6); pt = m.geo('Pointiness'); ao = m.ao(.006); edge = pt.step(.51, .58); cav = (pt.step(.49, .42) + ao.step(.75, .35) * .9).sat(); gr = (cav * big.step(.45, .6)).sat()
    scr = m.noise(m.scale(R, (1, 7, 1)), 260 * scale, 3, .7, .3).step(.60, .68)
    c = m.mix(big.step(.3, .7), tuple(x * .72 for x in tint), tint); m2 = m.noise(R, 170 * scale, 5, .65); tar = (big.step(.46, .66) * m2.step(.34, .58)).sat(); spk = m.noise(R, 420 * scale, 3, .6).step(.62, .70); c = m.mix(tar * .72, c, tuple(x * k for x, k in zip(tint, (.36, .30, .30)))); c = m.mix(spk * .5, c, tuple(x * .25 for x in tint)); c = m.mix(scr * .55, c, tuple(min(1, x * 1.3 + .04) for x in tint)); c = m.mix(edge * .8, c, tuple(min(1, x * 1.35 + .05) for x in tint)); c = m.mix(cav * .85, c, dirt); c = m.mix(gr * patina, c, (.10, .20, .15)); r = (rough + (big - .5) * .30 + tar * .17 + spk * .12 - edge * .12 + cav * .35 + (fine - .5) * .12 + scr * .08).sat().max(.16); return c, r, (1. - cav * .55).sat(), (fine * .00004 + big * .00015 - scr * .00006 - spk * .00006 + m2 * .00008)
def hide(name, c, worn, stitch, tex='Leather026/Leather026_2K-JPG_Displacement.jpg', k=5., rough=.62, amp=.0003, lines=(), flat=True):
    """大衣皮革。lines：[(属性名, 偏移)…] 沿线缝纫；st 属性是沿线长度"""
    m = Mat(name); R = m.vec(m.attr('al'), m.attr('along'), 0.) if flat else m.attr('rest', True); g = m.img(TEX + tex, R, k, channel=0, box=False); g2 = m.img(TEX + 'Leather037/Leather037_2K-JPG_Displacement.jpg', R, 10., channel=0, box=False); big = m.noise(R, 26, 5, .6); mid = m.noise(R, 120, 5, .65); pt = m.geo('Pointiness'); edge = (pt.step(.503, .545) * (mid * 1.6 - .15).sat()).sat(); cav = pt.step(.497, .45); rub = (mid.step(.55, .75) * big.step(.45, .65)).sat(); S1 = None; H_ = None
    for a, off, along in lines:
        d = (m.attr(a) - off).abs(); u = ((m.attr(along) / .0040).frac() - .5).abs() / .34; q = ((d / .00062).max(u)).step(1.1, .75); w = ((d / .0015).max(u * .8)).step(1.1, .6); S1 = q if S1 is None else S1.max(q); H_ = w if H_ is None else H_.max(w)
    col = m.mix(big.step(.3, .7), tuple(x * .7 for x in c), tuple(x * 1.25 for x in c)); col = m.mix(g.step(.55, .3) * .4, col, tuple(x * .4 for x in c)); wear = (edge * .8 + rub * .4).sat(); col = m.mix(wear * .8, col, worn); col = m.mix(cav * .65, col, tuple(x * .3 for x in c)); r = (rough + (g - .5) * -.3 + (big - .5) * .25 + wear * .14 + cav * .12).sat(); ht = g * amp + g2 * .00012 + mid * .0002
    if S1 is not None: ditch = (H_ - S1).sat(); col = m.mix(ditch * .7, col, tuple(x * .25 for x in c)); col = m.mix(S1, col, stitch); r = (r + S1 * .3).sat(); ht = ht + S1 * .0005 - ditch * .0004
    return m.done(col, r, 0., ht)
def cloth_low(P, R, nu, nv, ku, rows, name):
    """从模拟网格里抽稀出低模：每 ku 列取一列，rows 是保留的行号"""
    G = P.reshape(nv, nu, 3); r = R.reshape(nv, nu, 3); cols = np.arange(0, nu, ku); o = make(G[rows][:, cols].reshape(-1, 3), grid(len(cols), len(rows)), name); attr(o, 'rest', r[rows][:, cols].reshape(-1, 3)); y = r[rows][:, 0, 2]; sx = -(WR[0] - G[rows][:, :, 0]).mean(1); attr(o, 'se', np.repeat(np.interp(y, [y[0], y[-1]], [max(sx[0], .002), sx[-1]]), len(cols))); return o, len(cols), len(rows)   # se：布料行号对应的 s，权重按行取，拉长时褶子不会撕开
def cloth_high(P, R, nu, nv, name, level=2):
    o = make(P, grid(nu, nv), name); th = np.tile(np.arange(nu) / nu * 2 * np.pi, nv); attr(o, 'rest', R); attr(o, 'cth', np.cos(th)); attr(o, 'sth', np.sin(th)); attr(o, 's', R[:, 2]); attr(o, 'along', R[:, 2]); return subdiv(o, level)

def seam(o, at, r=.055, name='sd'):
    """离纵缝 th=at 的距离（弧长，米）；al 是绕圈方向的弧长"""
    th = np.arctan2(getattr_(o, 'sth'), getattr_(o, 'cth')); attr(o, name, (th - at + np.pi) % (2 * np.pi) * r - np.pi * r); attr(o, 'al', th * r) if 'al' not in o.data.attributes else None; return th
def disc_uv(o, box, r):
    """小件：正面投影进 box（u0,v0,边长），侧面往外推一点"""
    me = o.data; P = verts(o); q = P[:, :2] * (1 + np.clip(-P[:, 2:3], 0, .004) * 60) / r * .5 / 1.25 + .5; vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', (np.clip(q[vi], 0, 1) * box[2] + [box[0], box[1]]).astype(np.float32).reshape(-1)); return o
def cam_angle(hero='warden', s=.08):
    """待机时从镜头看过去，袖子正对镜头的那条线的角度"""
    M = to_blender(Rig().pose(stance(hero))['RightForeArm']); e = np.linalg.inv(M) @ V(0, 0, 0, 1); d = e[:3] - (WR + V(s, 0, 0)); return math.atan2(d @ SIDE, d @ UP)

def lining(rim, depth, name, pleat=0., rings=(1., .72, .4)):
    """封住袖筒深处的内衬：rim 是一圈点（绑定空间，按 th 顺序），中心朝手的方向鼓出 depth 米。法线朝手"""
    rim = np.asarray(rim, float); n = len(rim); c = rim.mean(0); P = []; F = []; a = np.arange(n) / n * 2 * np.pi
    for q in rings: P += list(c + (rim - c) * q * (1 + pleat * np.cos(a * 24) * (q > .3))[:, None] + V(-depth * (1 - q * q), 0, 0))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(n)]; P.append(c + V(-depth, 0, 0)); F += [((len(rings) - 1) * n + i, (len(rings) - 1) * n + (i + 1) % n, len(P) - 1) for i in range(n)]; o = make(P, F, name)
    if np.mean([p.normal.x for p in o.data.polygons]) > 0: o.data.flip_normals()
    return o
def planar_uv(o, box):
    """沿袖子轴向投影进 box（u0, v0, 边长）"""
    P = verts(o); q = np.stack([P @ UP, P @ SIDE], 1); q = (q - q.min(0)) / np.ptp(q, axis=0).max(); vi = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', vi); o.data.uv_layers.new(name='UVMap').data.foreach_set('uv', (q[vi] * box[2] + [box[0], box[1]]).astype(np.float32).reshape(-1)); return o
def plug(s, r, depth, box, mat, n=40, pleat=.05):
    """圆形内衬的高低模一对"""
    ring = lambda k: cyl(np.full(k, s), np.linspace(0, 2 * np.pi, k, endpoint=False), np.full(k, r)); lo = planar_uv(lining(ring(n // 2), depth, 'plug'), box); hi = subdiv(lining(ring(144), depth, 'plugh', pleat, (1., .86, .72, .56, .4, .2)), 1); hi.data.materials.append(mat); return lo, hi
def dark(name='lining', c=(.040, .032, .027), rough=.85): m = Mat(name); R = m.obj(); n = m.noise(R, 180, 5, .65); return m.done(m.mix(n.step(.3, .7), tuple(x * .6 for x in c), tuple(x * 1.5 for x in c)), rough, 0., n * .0004)
