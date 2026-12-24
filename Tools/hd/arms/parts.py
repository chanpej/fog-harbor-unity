"""机械零件：旋转体、管子、倒角盒、螺栓。每个零件一次生成低模和高模，低模带按真实尺寸展开的 UV。"""
from sleeve import *
from pack import pack_uv, drop_uv, smart, fuse
class Bin:
    def __init__(s): s.lo, s.hi = [], []
    def add(s, lo, hi, T=None, mat=None):
        for o in (lo, hi):
            if o is None: continue
            if T is not None:
                o.data.transform(T)
                if T.determinant() < 0: o.data.flip_normals()
        if mat is not None and hi is not None: hi.data.materials.clear(); hi.data.materials.append(mat)
        if lo is not None: lo.data.materials.clear(); s.lo.append(lo)
        if hi is not None: s.hi.append(hi)
_uvx = [0.]
def rev(profile, n, name='rev'):
    """旋转体（绕 Z），profile 从下到上 [(r, z)…]，首尾 r=0 就封口。UV：侧面展开成带，封口单独成圆"""
    P = []; F = []; U = []; a = np.linspace(0, 2 * np.pi, n, endpoint=False); rows = []; l = np.r_[0, np.cumsum([math.hypot(b[0] - q[0], b[1] - q[1]) for q, b in zip(profile, profile[1:])])]; rm = max(r for r, _ in profile)
    for r, z in profile:
        if r < 1e-6: rows.append([len(P)]); P.append((0, 0, z))
        else: rows.append(list(range(len(P), len(P) + n))); P += [(r * math.cos(x), r * math.sin(x), z) for x in a]
    for j, (A, B) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            k = (i + 1) % n; u0, u1 = i / n * 2 * math.pi * rm, (i + 1) / n * 2 * math.pi * rm
            if len(A) == 1 or len(B) == 1: r = profile[j + 1][0] if len(A) == 1 else profile[j][0]; c = np.array([rm * (1.2 if len(A) == 1 else 3.6), -rm * 1.3]); p = lambda q: tuple(c + r * np.array([math.cos(a[q]), math.sin(a[q]) * (-1 if len(A) == 1 else 1)])); (F.append((A[0], B[k], B[i])), U.append([tuple(c), p(k), p(i)])) if len(A) == 1 else (F.append((A[i], A[k], B[0])), U.append([p(i), p(k), tuple(c)]))
            else: F.append((A[i], A[k], B[k], B[i])); U.append([(u0, l[j]), (u1, l[j]), (u1, l[j + 1]), (u0, l[j + 1])])
    o = make(P, F, name); o.data.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array([c for f in U for c in f], np.float32).reshape(-1)); return o
def hard(profile, w=.0006):
    """给折角两侧各补一圈，细分后棱角仍然利落"""
    O = [profile[0]]
    for p, q, r in zip(profile, profile[1:], profile[2:]):
        a, b, c = np.array(p), np.array(q), np.array(r); l1, l2 = np.linalg.norm(a - b), np.linalg.norm(c - b); u, v = (a - b) / max(l1, 1e-9), (c - b) / max(l2, 1e-9)
        if u @ v > -.92: O += [tuple(b + u * min(w, l1 * .4)), tuple(b + v * min(w, l2 * .4))]
        else: O.append(q)
    return O + [profile[-1]]
def revs(b, prof, n, mat, T=None, nh=72, w=.0007, lv=2, sculpt=None, low=None):
    h = subdiv(rev(hard(prof, w), nh), lv)
    if sculpt: P = verts(h); setv(h, sculpt(P, normals(h)))
    b.add(rev(low or prof, n), h, T, mat)
def tube(pts, r, n, name='tube', r2=None):
    """沿折线/曲线的圆管；法向沿途平移，不扭"""
    C = np.asarray(pts, float); T = nrm_rows(np.gradient(C, axis=0)); N = np.zeros_like(C); q = np.cross(T[0], [0, 0, 1.]); q = q if np.linalg.norm(q) > .1 else np.cross(T[0], [1., 0, 0]); N[0] = nrm(q)
    for i in range(1, len(C)): v = N[i - 1] - T[i] * (N[i - 1] @ T[i]); N[i] = nrm(v)
    B = np.cross(T, N); a = np.linspace(0, 2 * np.pi, n, endpoint=False); R = np.full(len(C), r) if np.isscalar(r) else np.asarray(r); P = (C[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * N[:, None] + np.sin(a)[None, :, None] * B[:, None])).reshape(-1, 3); o = make(P, grid(n, len(C)), name); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; tube_uv(o, n, len(C), (0, 2 * np.pi * float(np.max(R))), l); return o
def smooth_path(P, k=6, r=None):
    """圆角折线"""
    P = [np.array(p, float) for p in P]; O = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        d = min(r or 1e9, np.linalg.norm(a - b) * .5, np.linalg.norm(c - b) * .5); s, e = b + nrm(a - b) * d, b + nrm(c - b) * d; O += [(1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e for t in np.linspace(0, 1, k)]
    return np.array(O + [P[-1]])
def dense(C, m): l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; t = np.linspace(0, l[-1], m); return np.stack([np.interp(t, l, C[:, j]) for j in range(3)], 1)
def box(size, bev, seg=1, name='box'):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name; o.data.transform(Matrix.Diagonal((*size, 1))); drop_uv(o, 'none'); m = o.modifiers.new('b', 'BEVEL'); m.width = bev; m.segments = seg; m.limit_method = 'NONE'; o = apply_mods(o); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
def boxes(b, size, bev, mat, T=None, cuts=60, sculpt=None):
    l = box(size, bev, 1); w = l.modifiers.new('w', 'WEIGHTED_NORMAL'); l = apply_mods(l); smart(l, 50); h = box(size, bev, 3)
    if sculpt:
        bm = bmesh.new(); bm.from_mesh(h.data); e = [x for x in bm.edges if x.calc_length() > min(size) * .4]; bmesh.ops.subdivide_edges(bm, edges=e, cuts=cuts, use_grid_fill=True); bm.to_mesh(h.data); bm.free(); h.data.polygons.foreach_set('use_smooth', [True] * len(h.data.polygons))
        if sculpt: setv(h, sculpt(verts(h), normals(h)))
    b.add(l, h, T, mat)
def at(p, z=(0, 0, 1), x=None):
    """把零件的 +Z 转到 z 方向，放到 p"""
    z = nrm(V(*z)); x = V(*x) if x is not None else (V(1, 0, 0) if abs(z[0]) < .9 else V(0, 1, 0)); x = nrm(x - z * (x @ z)); M = np.eye(4); M[:3, 0] = x; M[:3, 1] = np.cross(z, x); M[:3, 2] = z; M[:3, 3] = p; return Matrix(M.tolist())
def bolt(b, p, z, r, mat, h=None, hexa=True, turn=0.):
    h = h or r * .75; T = at(p, z) @ Matrix.Rotation(turn, 4, 'Z')
    if hexa: P = [(r * 1.35, 0), (r * 1.35, h * .18), (r, h * .22), (r, h * .85), (r * .85, h), (0, h)]; hi = rev(hard(P, r * .06), 6); m = hi.modifiers.new('b', 'BEVEL'); m.width = r * .08; m.segments = 2; m.limit_method = 'ANGLE'; m.angle_limit = .8; hi = apply_mods(hi); lo = rev([(r * 1.2, 0), (r * 1.1, h * .85), (r * .8, h), (0, h)], 6)
    else: P = [(r * math.cos(t), h * math.sin(t)) for t in np.linspace(0, math.pi / 2, 7)]; P[-1] = (0, h); hi = subdiv(rev([(r * 1.02, -h * .2)] + P, 16), 1); lo = rev([(r, 0), (r * .75, h * .7), (0, h)], 7)
    b.add(lo, hi, T, mat)
def finish(b, out, name, id_, size=2048, samples=24, extrude=.003, ray=.007, margin=8, emit=False, post=None, sharp=None):
    low = join(b.lo, name); drop_uv(low); low.data.polygons.foreach_set('use_smooth', [True] * len(low.data.polygons)); w = low.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = True; low = apply_mods(low) if sharp else low
    if not sharp and 'w' in low.modifiers: low.modifiers.clear()
    clean_attrs(low); pack_uv(low); print(id_, '低模', tris(low), '高模', sum(tris(h) for h in b.hi)); mt = bake(low, fuse(b.hi), out, name, size=size, samples=samples, extrude=extrude, ray=ray, margin=margin, emit=emit)
    if post: post(low, mt)
    export(out, [(name, 0, [low])], [mt]); bpy.ops.wm.save_as_mainfile(filepath=WORK + f'tmp/{id_}.blend'); return low
def clean_attrs(o):
    for n in [a.name for a in o.data.attributes if a.name in ('rest', 'pl', 'cth', 'sth', 's', 'al', 'along', 'rn', 'pu', 'duv')]: o.data.attributes.remove(o.data.attributes[n])
def iron(name='iron', c=(.105, .100, .098), worn=(.33, .32, .31), rough=.50):
    """发黑的铸铁/钢，棱角磨白、有划痕和锈"""
    m = Mat(name); R = m.obj(); big = m.noise(R, 24, 6, .62); mid = m.noise(R, 150, 5, .62); fine = m.noise(R, 900, 3, .6); pt = m.geo('Pointiness'); edge = (pt.step(.506, .56) * (mid * 1.7 - .1).sat()).sat(); cav = (pt.step(.49, .43) + m.ao(.008).step(.75, .3)).sat(); rust = (big.step(.52, .72) * mid.step(.42, .62) + cav * mid.step(.45, .6) * .6).sat(); scr = m.noise(m.scale(R, (1, .2, .5)), 380, 2, .6, .5).step(.655, .70); wear = (edge + scr * .5).sat()
    col = m.mix(big.step(.3, .7), tuple(x * .7 for x in c), tuple(x * 1.3 for x in c)); col = m.mix(wear * .8, col, worn); col = m.mix(rust * .55, col, (.115, .055, .028)); col = m.mix(cav * .7, col, (.03, .024, .02)); r = (rough + (big - .5) * .3 - wear * .12 + rust * .3 + cav * .2 + (fine - .5) * .15).sat().max(.2); return m.done(col, r, (.92 - rust * .6 - cav * .4).sat(), mid * .00012 + fine * .00005 - scr * .00005 + rust * fine * .00015)
def copper(name='copper'): return brass(name, tint=(.42, .185, .10), dirt=(.05, .027, .02), rough=.42, patina=.55)

def dial(b, T, r, n=24):
    """压力表盘：贴 dial.png"""
    m = Mat('dial'); X, Y, _ = m.xyz(m.attr('duv', True)); q = m.vec(X, Y, 0.); im = m.img(WORK + 'tmp/img/dial.png', q, data=False, box=False); n1 = m.noise(q, 4.5, 5, .6); m.done(m.mix(n1.step(.45, .75) * .55, im, (.16, .10, .05), 'MULTIPLY'), n1 * .25 + .10, 0.); h = rev([(r, 0), (0, 0)], 48); attr(h, 'duv', verts(h) * [.5 / r * .995, .5 / r * .995, 0] + [.5, .5, 0]); b.add(rev([(r, 0), (0, 0)], n), h, T, m.m)
