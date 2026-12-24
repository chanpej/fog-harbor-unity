"""四个角色共用的服装部件：大衣上身、下摆、披肩、靴子、手套、裤子、头壳等。都返回 Piece 或 (低模, 高模)"""
from ck import *
def ring(surf, z, n=64, off=0., a0=-math.pi / 2, a1=1.5 * math.pi, c=(0, .02), closed=True):
    """在高度 z 处绕身体一圈的表面点；角度从正前方（-Y）开始，朝 +X（角色左侧）走"""
    a = np.linspace(a0, a1, n, endpoint=not closed); z = np.broadcast_to(np.asarray(z, float), n); D = np.stack([np.cos(a), np.sin(a), 0 * a], 1); O = np.stack([np.full(n, c[0]), np.full(n, c[1]), z], 1); P = []
    for o, d in zip(O, D):   # 从外往里打，取最外层
        h = surf.t.ray_cast(Vector(o + d * .6), Vector(-d), .6); P.append(np.array(h[0]) if h[0] else o + d * .1)
    return np.array(P) + D * off, D
def upper(h, off=.016, smooth_=4, zlo=1.0, wrist=.93, grow=.05, frames=36, bend=.6, sleeve=1., g=.25, cols=None, tight=.010, sleeve_off=0.):
    """大衣上身连袖：取底模的贴身层放大、抹平肌肉、模拟出褶皱"""
    b = h.b; ctr = np.array([b['P'][f].mean(0) for f in b['F']]); wa = h.facew('LeftForeArm', 'RightForeArm', 'LeftArm', 'RightArm', 'LeftHand', 'RightHand'); F = [k for k in b['G']['helper-tights'] if ctr[k][2] > zlo or wa[k] > .3]; L = h.sub('上衣', F); W = b['W'][np.array(L['ids'])]; arm = W[:, [BN[x] for x in ('LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm', 'LeftHand', 'RightHand')]].sum(1); E = edges(L); P = getP(L); bd = np.zeros(len(P)); bd[border(L)] = 1
    P = P + getN(L) * (off + sleeve_off * arm)[:, None]; P = lap(P, E, smooth_, .5, 1 - bd * .7); setP(L, P); push_out(L, h.surf, tight, 2); seams_by(L, h); H = subdiv(L, 2); PH_ = getP(H); bh = bdist(H); pin = np.clip(1 - bh / .012, 0, 1); drape(H, pin, cols or [h.o], frames, grow, g, bend=bend, thick=.004); setP(H, lap(getP(H), edges(H), 2, .4)); return L, H
def seams_by(L, h, unwrap_=True):
    """按前片/后片/袖上/袖下分区切开展 UV"""
    ids = np.array(L['ids']); W = h.b['W'][ids]; P = getP(L); arms = {s: W[:, [BN[s + x] for x in ('Arm', 'ForeArm', 'Hand')]].sum(1) for s in ('Left', 'Right')}; T, _ = anim.unskin_points(P, W / W.sum(1, keepdims=True), GUARD); lab = []
    for p in L.data.polygons:
        v = list(p.vertices); c = T[v].mean(0); a = 1 if arms['Left'][v].mean() > .55 else 2 if arms['Right'][v].mean() > .55 else 0
        lab.append((a, c[2] > 1.479 if a else c[1] > .035))
    bm = bmesh.new(); bm.from_mesh(L.data); bm.faces.ensure_lookup_table()
    for e in bm.edges: e.seam = len(e.link_faces) == 2 and lab[e.link_faces[0].index] != lab[e.link_faces[1].index]
    bm.to_mesh(L.data); bm.free()
    if unwrap_: uvwrap(L)
def uvwrap(L):
    """按已标记的接缝展开并换算成实际尺寸（米）"""
    if not L.data.uv_layers: L.data.uv_layers.new(name='UVMap')
    select(L); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.01); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); uvreal(L)
def uvreal(L):
    P = getP(L); L.data.calc_loop_triangles(); t = L.data.loop_triangles; u = np.empty(len(L.data.loops) * 2, np.float32); ul = L.data.uv_layers.active; ul.data.foreach_get('uv', u); u = u.reshape(-1, 2); q = u[np.array([x.loops[:] for x in t])]; v = P[np.array([x.vertices[:] for x in t])]; a = np.abs(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])).sum(); w = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1).sum(); u *= math.sqrt(w / max(a, 1e-9)); ul.data.foreach_set('uv', u.ravel())
def autouv(o, ang=60):
    """硬表面小件：自动切面展开"""
    if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
    select(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(ang), island_margin=.01, correct_aspect=True); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); uvreal(o); return o
def skirt(h, surf, z0, z1, flare, cols, nu=88, nv=20, lap_=.35, folds=11, amp=.03, off=.006, frames=55, levels=2, bend=.8, back=0., front=0., grow=.0, g=1., mass=.4, cuts=4, jag=0., open_=True, phase=.5, gap=0.):
    """下摆：腰线贴着上衣，往下放开成波浪，再让布料落下来。lap_：前襟重叠的弧度"""
    a0, a1 = (-math.pi / 2 - lap_ * .5, 1.5 * math.pi + lap_ * .5) if open_ else (-math.pi / 2, 1.5 * math.pi); a = np.linspace(a0, a1, nu, endpoint=open_); top, _ = ring(surf, z0, nu, off, a0, a1, closed=not open_); top = np.stack([lap(top[:, k], np.stack([np.arange(nu - 1), np.arange(1, nu)], 1), 4, .5) for k in range(3)], 1); P = np.zeros((nu, nv, 3)); D = np.stack([np.cos(a), np.sin(a)], 1)
    ov = sst(a1 - lap_ * 1.3, a1 - lap_ * .8, a) * .008 if open_ else 0 * a; rr = np.random.default_rng(3); ph = np.cumsum(rr.normal(1, .22, nu)); ph = ph / ph[-1] * folds * 2 * np.pi
    for j in range(nv):
        t = j / (nv - 1); aj = math.pi / 2 + (a - math.pi / 2) * (1 - gap * t ** 1.2); D = np.stack([np.cos(aj), np.sin(aj)], 1); w = amp * t ** 1.1 * np.cos(ph + phase); r = flare * t ** .85 * (1 + back * np.clip(D[:, 1], 0, 1) + front * np.clip(-D[:, 1], 0, 1)) + w - ov; tj = np.stack([np.interp(aj, a, top[:, k]) for k in (0, 1)], 1); P[:, j, :2] = tj + D * r[:, None]; P[:, j, 2] = z0 + (z1 - z0) * t + (jag * np.sin(ph * .37) * t if jag else 0)
    c = [int(round(nu * (k + 1) / cuts)) for k in range(cuts - 1)]; L = grid('下摆', P, cu=not open_, cuts=c); H = subdiv(L, levels); pin = np.clip(1 - (z0 - getP(H)[:, 2]) / .025, 0, 1); drape(H, pin, cols, frames, grow, g, mass=mass, bend=bend, thick=.005); setP(H, lap(getP(H), edges(H), 3, .5)); return L, H
def wskirt(zh=1.02, zk=.62, share=.95, shin=(.62, .30), shin_k=.0, wide=.10, base='Hips', back_k=0., zspine=None):
    """下摆权重：越往下越跟大腿走，前后中线两腿各半；后侧下段分一点给小腿"""
    def f(P, E):
        z = P[:, 2]; leg = sst(zh, zk, z) * share; s = sst(-wide, wide, P[:, 0]); sh = sst(shin[0], shin[1], z) * (shin_k + back_k * sst(-.03, .085, P[:, 1])); W = np.zeros((len(P), len(BN))); W[:, BN[base]] = 1 - leg
        for n, k in (('Left', s), ('Right', 1 - s)): W[:, BN[n + 'UpLeg']] = leg * k * (1 - sh); W[:, BN[n + 'Leg']] = leg * k * sh
        if zspine: q = sst(zspine[0], zspine[1], z)[:, None]; W = W * (1 - q); W[:, BN['Spine']] += q[:, 0]
        return W
    return f
def cape(surf, cols, length=.42, neck=(.085, .1, 1.545), a_open=.5, nu=64, nv=18, full=.8, drop=.35, frames=70, levels=2, bend=.7, cy=.045, back=0., g=1., mass=.4, folds=9, amp=.012, slope=.25, front=0., fric=6, selfc=False):
    """披肩：从领口向外的扇形，落到肩膀和手臂上。a_open：正前方敞开的半角"""
    a = np.linspace(-math.pi / 2 + a_open, 1.5 * math.pi - a_open, nu); P = np.zeros((nu, nv, 3)); D = np.stack([np.cos(a), np.sin(a)], 1); ph = np.linspace(0, folds * 2 * np.pi, nu)
    for j in range(nv):
        t = j / (nv - 1); s = t * length * (1 + back * np.clip(D[:, 1], 0, 1) + front * np.clip(-D[:, 1], 0, 1)); r = s * full; P[:, j, 0] = D[:, 0] * (neck[0] + r); P[:, j, 1] = cy + D[:, 1] * (neck[1] + r); P[:, j, 2] = neck[2] - s * math.sqrt(max(1 - full * full, 0)) - slope * t * .1 + amp * t * np.cos(ph) + .02 * t
    L = grid('披肩', P, cuts=[nu // 3, 2 * nu // 3]); H = subdiv(L, levels); j = np.linalg.norm((getP(H) - A(0, cy, 0))[:, :2] / A(neck[0], neck[1]), axis=1); pin = np.clip(1 - (j - 1) / .12, 0, 1); drape(H, pin, cols, frames, 0, g, mass=mass, bend=bend, thick=.006, fric=fric, selfc=selfc); setP(H, lap(getP(H), edges(H), 3, .5)); return L, H
def near_w(human, extra=None, it=12, dist=None):
    """人体最近点权重，再沿布料平滑"""
    def f(P, E):
        W = human.weights(P); hd = [i for b, i in BN.items() if 'Hand' in b]; W[:, hd] = 0; W[:, BN['LeftForeArm']] *= 1; W /= np.maximum(W.sum(1, keepdims=True), 1e-6); W = lap(W, E, it, .6); return extra(P, W) if extra else W
    return f
def boot(h, top=.47, cuff=True, bulk=1., sole=.022, heel=.032, nu=20, toe=1., shaft=1., wrinkle=1.):
    """左靴：像袜子一样从靴筒扫到鞋尖。返回 靴面低模/高模、鞋底低模/高模"""
    P = h.b['P']; W = h.b['W']; ids = np.array(h.o['ids']); Q = P[ids]; ft = Q[(W[ids][:, [BN['LeftFoot'], BN['LeftToeBase']]].sum(1) > .5) & (Q[:, 2] < .1)]; y0, y1 = ft[:, 1].min(), ft[:, 1].max(); ay = PJ['LeftFoot'][1]; ax = PJ['LeftFoot'][0]; tx = ft[ft[:, 1] < y0 + .04][:, 0].mean(); surf = h.surf; R = []
    secs = []   # (中心, 横轴, 纵轴, 半宽, 前半长, 后半长)
    zs = np.linspace(top, .205, 7 if top > .3 else 3); up = A(0, 0, 1); fw = A(0, -1, 0); lt = A(1, 0, 0)
    for z in zs:   # 靴筒：按小腿截面加厚
        a = np.linspace(0, 2 * np.pi, 24, endpoint=False); c0 = PJ['LeftFoot'] + (PJ['LeftLeg'] - PJ['LeftFoot']) * (z - PJ['LeftFoot'][2]) / (PJ['LeftLeg'][2] - PJ['LeftFoot'][2]); pts = []
        for t in a:
            d = A(math.cos(t), math.sin(t), 0); hit = surf.t.ray_cast(Vector(A(c0[0], c0[1], z)), Vector(d), .15); pts.append(np.array(hit[0]) if hit[0] else A(c0[0], c0[1], z) + d * .05)
        pts = np.array(pts); lo, hi_ = pts.min(0), pts.max(0); c = (lo + hi_) / 2; k = z / top; secs.append((A(c[0], c[1], z), lt, fw, (hi_[0] - lo[0]) / 2 * shaft + .008 * bulk + .004 * sst(.75, 1, k), (hi_[1] - lo[1]) / 2 * shaft + .008 * bulk + .003 * sst(.75, 1, k)))
    bz = lambda u: heel + (.012 - heel) * sst(.32, .66, u); L_ = y1 - y0; W0 = .049 * bulk; m = [(.50, .115, .040, .062), (.62, .085, .043, .056), (.74, .067, .049, .046), (.85, .055, .049, .036), (.94, .046, .043, .028), (.99, .041, .030, .021)]
    n = nu; th = np.linspace(0, 2 * np.pi, n, endpoint=False); cs, sn = np.cos(th), np.sin(th)
    for c, x, f, rx, ry in secs: R.append(c + x * (np.sign(cs) * np.abs(cs) ** .95 * rx)[:, None] + f * (sn * ry)[:, None])
    # 脚踝到脚背：截面从水平转到竖直；脚跟在 θ=-90°，脚背在 θ=+90°
    hy = y1 + .010; foot = lambda u: hy - (hy - (y0 - .016 * toe)) * u; cx = lambda u: ax + (tx - ax) * sst(.2, 1, u)
    for ub, ut, zb, zt, rx in ((.0, .385, .150, .185, .0365 * bulk + .004), (.0, .43, .095, .168, .037 * bulk + .004), (.012, .47, .055, .150, .037 * bulk + .004), (.035, .54, bz(0) + .001, .128, .037 * bulk + .003)):
        B, Tt = A(cx(ub), foot(ub), zb), A(cx(ut), foot(ut), zt); c = (B + Tt) / 2; v = (Tt - B) / 2; R.append(c + lt * (cs * rx)[:, None] + v * sn[:, None])
    for u, zt, rx, rz in m:   # 前脚掌：底面压平
        zt = zt * (.9 + .1 * bulk) + .010; ub = u - .30 * sst(.96, .5, u); B, Tt = A(cx(ub), foot(ub), bz(ub)), A(cx(u), foot(u), zt); c = (B + Tt) / 2; v = (Tt - B) / 2; w = np.where(sn < 0, np.sign(sn) * np.abs(sn) ** .55, sn); R.append(c + lt * (np.sign(cs) * np.abs(cs) ** np.where(sn < 0, .6, .9) * rx * bulk)[:, None] + v * w[:, None])
    e = R[-1].mean(0) + A(0, -.006, -.002); R += [e + (R[-1] - e) * .55, e + (R[-1] - e) * .02]; G = np.array(R).transpose(1, 0, 2); G = G[np.roll(np.arange(n), n // 4)]; L = grid('靴', G, cu=True, flip=True); setP(L, lap(getP(L), edges(L), 1, .3))
    # 鞋底：靴面的平面轮廓向外扩一圈
    us = np.linspace(0, 1, 14); wd = np.interp(us, [0, .06, .2, .45, .62, .78, .9, .97, 1], [.016, .031, .037, .034, .043, .051, .046, .030, .012]) * bulk + .002; out_ = np.concatenate([np.stack([cx(us) + wd, foot(us)], 1), np.stack([cx(us) - wd, foot(us)], 1)[::-1]]); out_[:, 1] += np.where(np.arange(28) < 14, 0, 0); ol = resample(np.c_[out_, np.zeros(28)], n=36, closed=True)[:, :2]; ol = np.stack([lap(ol[:, k], np.stack([np.arange(36), (np.arange(36) + 1) % 36], 1), 2, .5) for k in (0, 1)], 1); cc = ol.mean(0); u_ = (hy - ol[:, 1]) / (hy - foot(1.)); S = []
    tp = bz(np.clip(u_, 0, 1)); arch = sst(.27, .30, u_) * (1 - sst(.46, .66, u_)); zb = arch * np.maximum(tp - .009, 0) + .012 * sst(.86, 1.02, u_) * toe; hl = sst(.29, .26, u_)
    for k, z in ((.90, zb), (.985 - .03 * hl, zb + .0015), (1.0, zb + (tp - zb) * .55), (1.01, tp - .002), (.985, tp + .003), (.90, tp + .006)): S.append(np.c_[cc + (ol - cc) * np.broadcast_to(k, 36)[:, None], z])
    S = [np.c_[np.stack([np.full(36, cc[0]) + (ol[:, 0] - cc[0]) * .05, ol[:, 1]], 1), zb]] + S; So = grid('鞋底', np.array(S).transpose(1, 0, 2), cu=True); return L, So
def leg_w(h, foot_only=False):
    def f(P, E):
        W = np.zeros((len(P), len(BN))); z, y = P[:, 2], P[:, 1]; f_ = sst(.20, .09, z); t = sst(PJ['LeftToeBase'][1] + .03, PJ['LeftToeBase'][1] - .03, y) * f_; k = sst(.60, .54, z); W[:, BN['LeftUpLeg']] = 1 - k; W[:, BN['LeftLeg']] = k * (1 - f_); W[:, BN['LeftFoot']] = f_ * (1 - t); W[:, BN['LeftToeBase']] = t; return W
    return f
def glove(h, off=.0022, cut=.0, fingers=True, bare=False):
    """左手：底模的手，稍稍加厚成手套"""
    b = h.b; w = h.facew(*[x for x in anim.BONES if x.startswith('LeftHand')]); F = [k for k in b['G']['body'] if w[k] > .35]; L = h.sub('手', F); return L

# ---------- 皮带、扣子、袖口、领子 ----------
def oblique(surf, c, d1, d2, n=80, off=.004, smooth_=6, a0=0., a1=2 * math.pi, closed=True):
    """斜着绕身体一圈：c 为中心，d1/d2 张成平面"""
    c = A(*c); d1 = unit(d1); d2 = unit(np.asarray(d2) - d1 * (np.asarray(d2) @ d1)); a = np.linspace(a0, a1, n, endpoint=not closed); P, N = [], []
    for t in a: d = d1 * math.cos(t) + d2 * math.sin(t); h = surf.t.ray_cast(Vector(c + d * .7), Vector(-d), .7); P.append(np.array(h[0]) if h[0] else c + d * .15); N.append(np.array(h[1]) if h[0] else d)
    P, N = np.array(P), np.array(N); N *= np.sign((N * (P - c)).sum(1))[:, None]; i = np.arange(n); E = np.stack([i, (i + 1) % n], 1) if closed else np.stack([i[:-1], i[1:]], 1); P = np.maximum if False else P; Q = lap(P, E, smooth_, .5); out = ((P - Q) * N).sum(1).clip(0); Q = Q + N * lap(out, E, 3, .5)[:, None]; N = unit(lap(N, E, smooth_, .5)); return Q + N * off, N
def strap(name, path, N, w, t, mat, closed=True, stitch=True, thread=None, lo_step=.026, hi_step=.0045, mud=None, ends=False):
    """皮带：低模 3 面截面，高模圆边、压线、线脚"""
    l = np.linalg.norm(np.diff(path, axis=0), axis=1).sum(); n = lambda s: max(4, int(l / s)); rs = lambda X, k: resample(X, n=k, closed=closed)
    def both(k): p = rs(path, k); s = np.linspace(0, 1, len(path) + closed)[:len(path)]; q = np.linspace(0, 1, k + closed)[:k]; NN = np.concatenate([N, N[:1]]) if closed else N; ss = np.linspace(0, 1, len(NN)); return p, unit(np.stack([np.interp(q, ss, NN[:, c]) for c in range(3)], 1))
    p, m = both(n(lo_step)); lo = sweep(name, p, m, STRAP(w, t), closed); p, m = both(n(hi_step)); hi_ = sweep(name + '高', p, m, STRAPH(w, t), closed); H = [give(fx(hi_, mud, edge=.6), mat)]
    if stitch:
        T = unit(np.gradient(p, axis=0)); S = np.cross(T, m)
        for sg in (-1, 1): q = p + S * (sg * w * .37) + m * t * .72; q = np.concatenate([q, q[:1]]) if closed else q; mm = np.concatenate([m, m[:1]]) if closed else m; H.append(give(fx(stitches(q, mm, step=.0085, l=.006, r=.0011)), thread or mat))
    return lo, H
def buckle(p, n, x, w, h_, r, mat, prong=True, seg=4):
    """方扣；x 为皮带走向"""
    M = basis(p, n, x); c = []; k = .22
    for sx, sy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for q in np.linspace(0, 90, seg): t = math.radians(a + q); rr = min(w, h_) * k; c.append((sx * (w / 2 - rr) + rr * math.cos(t), sy * (h_ / 2 - rr) + rr * math.sin(t), r * .6))
    c = np.array(c); X = lambda q: q @ M[:3, :3].T + M[:3, 3]; Nn = np.repeat(M[None, :3, 2], len(c), 0); a = np.linspace(0, 2 * np.pi, 4, endpoint=False) + math.pi / 4; lo = sweep('扣', X(c), Nn, np.stack([np.cos(a), np.sin(a)], 1) * r * 1.15, True, open_sec=False); cc = resample(c, n=72, closed=True); a = np.linspace(0, 2 * np.pi, 12, endpoint=False); s = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .7, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .7], 1) * r; hi_ = sweep('扣高', X(cc), np.repeat(M[None, :3, 2], 72, 0), s, True, open_sec=False); L, Hh = [lo], [hi_]
    if prong: pp = X(np.array([(-w / 2, 0, r), (0, 0, r * 2.0), (w / 2 + r, 0, r * 1.5)])); L.append(pipe('针', pp, r * .7, 4)); Hh.append(pipe('针高', spline(pp, 16), r * .6, 10))
    return join(L, '扣') if len(L) > 1 else lo, [give(fx(x_, edge=0), mat) for x_ in Hh]
def button(p, n, r, mat, h_=.4, seg=10):
    M = basis(p, n); lo = lathe('纽扣', [(r * .98, -r * .25), (r, r * h_ * .35), (r * .72, r * h_ * .95), (0, r * h_ * 1.1)], seg, M); hi_ = lathe('纽扣高', [(r * .9, -r * .25), (r, 0), (r, r * h_ * .3), (r * .94, r * h_ * .55), (r * .84, r * h_ * .6), (r * .78, r * h_ * .45), (r * .7, r * h_ * .5), (r * .5, r * h_ * .85), (r * .25, r * h_ * 1.05), (0, r * h_ * 1.1)], 40, M); return lo, [give(fx(hi_), mat)]
def limb(surf, a, b, s0, s1, r=None, off=.01, flare=0., n=20, rows=7, prof=None, name='袖口', side=(0, 0, 1), minr=0., cap=9.):
    """沿骨骼 a→b 的一段套筒，半径取表面外 off，再按 flare 张开；s0/s1 是离 a 的米数"""
    d = unit(b - a); u = unit(np.asarray(side, float) - d * (np.asarray(side) @ d)); v = np.cross(d, u); t = np.linspace(0, 2 * np.pi, n, endpoint=False); G = np.zeros((n, rows, 3)); D = np.cos(t)[:, None] * u + np.sin(t)[:, None] * v
    for j, k in enumerate(np.linspace(0, 1, rows)):
        c = a + d * (s0 + (s1 - s0) * k); rr = []
        for q in D: h = surf.t.ray_cast(Vector(c + q * .16), Vector(-q), .16); rr.append(np.linalg.norm(np.array(h[0]) - c) if h[0] else (r or .05))
        rr = np.array(rr); rr = np.minimum(rr, min(np.median(rr) * 1.35, cap)); i = np.arange(n); rr = np.maximum(lap(rr, np.stack([i, (i + 1) % n], 1), 4, .5), minr); G[:, j] = c + D * ((np.full(n, r) if r else rr) + off + flare * k ** 1.3 + (prof(k) if prof else 0))[:, None]
    return grid(name, G, cu=True, cuts=[n // 2])
def rigid(h, p, weights=None):
    """整件跟着某一点的权重走"""
    def f(P, E): W = (weights or (lambda q, e: h.weights(q)))(np.array([p], float), None); return np.repeat(W, len(P), 0)
    return f
def panel(surf, xs, zs, nu=9, nv=16, off=.006, d=(0, 1, 0), y0=-.6, name='前襟', ease=8):
    """从正前方投到衣服上的一块布片；xs(k)->(左,右)，k 从上到下 0..1"""
    G = np.zeros((nu, nv, 3))
    for j, k in enumerate(np.linspace(0, 1, nv)): a, b = xs(k); x = np.linspace(a, b, nu); G[:, j] = np.c_[x, np.full(nu, y0), np.full(nu, zs[0] + (zs[1] - zs[0]) * k)]
    p, n = surf.cast(G.reshape(-1, 3), d); L = grid(name, p.reshape(nu, nv, 3), flip=False); P = lap(getP(L), edges(L), ease, .5); setP(L, P); N = getN(L); s = -1 if (N[:, 1] > 0).mean() > .5 else 1
    if s < 0: L.data.flip_normals(); N = -N
    for _ in range(3): c, m, _f = surf.near(getP(L)); sd = ((getP(L) - c) * m).sum(1); setP(L, getP(L) + N * np.clip(off - sd, 0, None)[:, None])
    return L

# ---------- 更多部件 ----------
def trousers(h, off=.02, grow=.07, zlo=.28, zhi=1.10, frames=32, bend=.8, g=.4, levels=2, smooth_=3):
    """裤子：贴身层的腿放大后模拟，膝弯和裤脚堆出褶"""
    b = h.b; fw = h.facew('LeftForeArm', 'RightForeArm', 'LeftArm', 'RightArm'); ctr = lambda k: b['P'][b['F'][k]].mean(0); L = h.sub('裤', [k for k in b['G']['helper-tights'] if zlo < ctr(k)[2] < zhi and fw[k] < .1]); E = edges(L); P = getP(L); bd = np.zeros(len(P)); bd[border(L)] = 1; P = P + getN(L) * off; X0 = getP(L)[:, 0]; P = lap(P, E, smooth_, .5, 1 - bd * .7); P[:, 0] = np.where(X0 > .004, np.maximum(P[:, 0], .005), np.where(X0 < -.004, np.minimum(P[:, 0], -.005), P[:, 0])); setP(L, P)
    bm = bmesh.new(); bm.from_mesh(L.data)
    for e in bm.edges: m = (e.verts[0].co + e.verts[1].co) / 2; e.seam = len(e.link_faces) == 2 and abs(e.verts[0].co.z - e.verts[1].co.z) > .008 and False
    lab = {}
    for f in bm.faces: c = f.calc_center_median(); lab[f] = (c.x > 0, c.y > .012)
    for e in bm.edges: e.seam = len(e.link_faces) == 2 and lab[e.link_faces[0]] != lab[e.link_faces[1]]
    bm.to_mesh(L.data); bm.free(); uvwrap(L); H = subdiv(L, levels); X1 = getP(H)[:, 0]; pin = np.clip(1 - bdist(H) / .015, 0, 1); drape(H, pin, [h.o], frames, grow, g, bend=bend, thick=.005); setP(H, lap(getP(H), edges(H), 2, .4)); P = getP(H); s_ = np.sign(X1); P[:, 0] = np.where(np.abs(X1) > .004, s_ * np.maximum(P[:, 0] * s_, .003), P[:, 0]); setP(H, P); return L, H
def lofted(name, G, cu=False, n=3, cuts=(), flip=False, amp=.0, f=15, seed=1, simple=False):
    """点阵 -> 低模 + 细分高模（带一点手工起伏）"""
    L = grid(name, G, cu=cu, cuts=cuts, flip=flip); H = subdiv(L, n, simple=simple)
    if amp: P = getP(H); setP(H, P + getN(H) * (noise(P, f, seed) * amp)[:, None])
    return L, H
def bend_grid(G, c=None):
    """法线朝外检查：若多数法线指向 c 则需要翻面"""
    return G
def outward(o, c):
    P = getP(o); N = getN(o)
    if ((P - np.asarray(c)) * N).sum() < 0: o.data.flip_normals()
    return o
def thin(o, n):
    """减面（保留 UV），就地替换"""
    if tris(o) <= n: return o
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / tris(o); m.use_collapse_triangulate = True; return apply_mods(o)
def hands(h, add, mat, off=.0024, cut=.30, keep=2000, dens=1.25, amp=1., darts=True, tint=None, name='手套', levels=2):
    hw = h.weights; g = [k for k in h.b['G']['body'] if h.b['P'][h.b['F'][k]].mean(0)[0] > 0]; w = h.facew(*[x for x in anim.BONES if x.startswith('LeftHand')]); g = [k for k in g if w[k] > cut]; L = h.sub(name, g, uv=True); setP(L, lap(getP(L) + getN(L) * off, edges(L), 1, .25)); H = subdiv(L, levels); P = getP(H); N = getN(H); setP(H, P + N * (noise(P, 55, 3, 3) * .0011 + noise(P, 24, 5, 2) * .0013)[:, None] * amp); creases(H, darts); give(fx(H, None, r=4, tint=tint), mat); L = thin(L, keep); add(L, [H], mirror=True, w=lambda P, E: hw(P), dens=dens); return L, H
def mirror_show(pcs):
    """draft 预览用：高模加上镜像的另一半"""
    ob = [x for p in pcs for x in p.highs]
    for p in pcs:
        if p.mirror:
            for x in p.highs: c = copy(x); Q = getP(c); Q[:, 0] *= -1; setP(c, Q); c.data.flip_normals(); ob.append(c)
    return ob
def box(c, z, x, w, hh, d, name='包', bev=.24, seg=2):
    """圆角盒子"""
    M = basis(c, z, x); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); setP(o, getP(o) * A(w, hh, d)); s = o.modifiers.new('b', 'BEVEL'); s.width = min(d, w, hh) * bev; s.segments = seg; o = apply_mods(o); m = o.data; m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); P = getP(o); setP(o, P @ M[:3, :3].T + M[:3, 3]); return autouv(o), M
def pouch(h, pcs, c, z, leather, brass, w=.075, hh=.085, d=.036, weights=None):
    """带翻盖的皮包"""
    o, M = box(c, z, np.cross(A(0, 0, 1), z), w, hh, d); H_ = subdiv(o, 2); P = getP(H_); setP(H_, P + getN(H_) * (noise(P, 30, 21) * .0035)[:, None]); X = lambda q: np.asarray(q) @ M[:3, :3].T + M[:3, 3]; fl = np.zeros((7, 6, 3))
    for i_, x in enumerate(np.linspace(-1, 1, 7)):
        for j_, k in enumerate(np.linspace(0, 1, 6)): fl[i_, j_] = X((x * w * .52, hh * .5 + .003 - max(0, k - .3) / .7 * hh * .58 * (1 - .16 * x * x), -d * .4 + min(k / .3, 1) * d * .92 + .004 * math.sin(k * 3)))
    f_ = grid('翻盖', fl); f_.data.flip_normals() if (getN(f_)[21] @ np.asarray(z)) < 0 else 0; FH_ = subdiv(f_, 3); hem(FH_, .007, .0013); rim(f_, .004, .006); w_ = rigid(h, c, weights); lo, hi = button(X((0, -hh * .02, d * .5 + .006)), M[:3, 2], .0075, brass, .5, 8); pcs.extend([Piece(o, [give(fx(H_, .25), leather)], w=w_), Piece(f_, [give(fx(FH_, .15, edge=1.), leather)], w=w_), Piece(lo, hi, w=w_, dens=1.3)])

# ---------- 规则点阵上的细分与刺绣 ----------
def fine(H, nu, nv, levels, cu=False):
    """grid 生成的低模细分后，还原成规则点阵 (nu', nv', 3)，方便在任意参数处取点"""
    k = 2 ** levels; mu = nu + cu; q = grid('参', np.stack(np.meshgrid(np.arange(nu), np.arange(nv), [0.], indexing='ij'), -1)[:, :, 0], cu=False); t = subdiv(q, levels, simple=True); p = np.round(getP(t)[:, :2] * k).astype(int); a = np.full(((nu - 1) * k + 1, (nv - 1) * k + 1, 3), np.nan); a[p[:, 0], p[:, 1]] = getP(H)[:len(p)]; [bpy.data.objects.remove(x) for x in (q, t)]; assert not np.isnan(a).any() and not cu; return a
def samp2(a, U, V_):
    """双线性取点；U、V_ 为 0~1"""
    n, m = a.shape[:2]; x, y = np.clip(U, 0, 1) * (n - 1), np.clip(V_, 0, 1) * (m - 1); i, j = np.minimum(x.astype(int), n - 2), np.minimum(y.astype(int), m - 2); f, g = (x - i)[..., None], (y - j)[..., None]; return (a[i, j] * (1 - f) + a[i + 1, j] * f) * (1 - g) + (a[i, j + 1] * (1 - f) + a[i + 1, j + 1] * f) * g
def motif(s, t):
    """暗金纹样：上下边线、菱形之眼、之间的波浪。s 沿带子（一个单元为 1），t 横向 0~1"""
    f = np.abs(s % 1 - .5) * 2; y = np.abs(t - .5) * 2; ln = lambda x, a, b: sst(a - .035, a + .02, x) * sst(b + .035, b - .02, x); e = ln(y, .80, .93); r = f * 1.25 + y * 1.35; dm = ln(r, .62, .80); eye = sst(.30, .22, np.hypot(f * 1.5, y * 1.2)); w = np.abs(y - .55 * np.abs(np.cos(s * np.pi))); wv = sst(.13, .06, w) * sst(.62, .75, f); return np.clip(np.maximum.reduce([e, dm, eye, wv]), 0, 1)
def embroider(name, a, u, v, along='u', off=.0025, lo=(40, 2), cell=.052, relief=.0012, c0=None, inner=False):
    """在点阵 a 的 u/v 范围上铺一条绣带。返回低模、高模、纹样（用作调色通道）"""
    def pts(n, m): U, V_ = np.meshgrid(np.linspace(*u, n), np.linspace(*v, m), indexing='ij'); return samp2(a, U, V_)
    q = pts(200, 9); L = (np.linalg.norm(np.diff(q[:, 4], axis=0), axis=1).sum(), np.linalg.norm(np.diff(q[100], axis=0), axis=1).sum()); n = (max(8, int(L[0] / .0022)), max(8, int(L[1] / .0022))); G = pts(*n); nl = lo if along == 'u' else lo[::-1]; g0 = pts(nl[0] + 1, nl[1] + 1); low = grid(name, g0); hi = grid(name + '高', G); c = np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1).cumsum() / cell if along == 'u' else np.linalg.norm(np.diff(G, axis=1), axis=2).mean(0).cumsum() / cell; c = np.concatenate([[0], c]); c = c * max(1, round(c[-1])) / c[-1]
    S, T = (np.repeat(c[:, None], n[1], 1), np.repeat(np.linspace(0, 1, n[1])[None], n[0], 0)) if along == 'u' else (np.repeat(c[None], n[0], 0), np.repeat(np.linspace(0, 1, n[0])[:, None], n[1], 1)); m = motif(S, T).ravel(); s = 1 if c0 is None or ((getP(low) - np.asarray(c0, float)) * getN(low)).sum() > 0 else -1; s = -s if inner else s
    setP(low, getP(low) + getN(low) * off * s); setP(hi, getP(hi) + getN(hi) * (off * .8 + relief * m)[:, None] * s)
    if s < 0: low.data.flip_normals(); hi.data.flip_normals()
    return low, hi, m
def chain(path, n=None, w=.0115, l=.024, r=.0030, real=False, seed=0):
    """锁链：链节交错 90°。real=False 时低模只是一根管子"""
    step = l - 2.3 * r; p = resample(path, step=step); T = unit(np.gradient(p, axis=0)); up = unit(np.cross(T[0], A(.31, .52, .77))); a = lambda k: np.linspace(0, 2 * np.pi, k, endpoint=False)
    def link(k, m): t = a(k); c = np.c_[np.sign(np.cos(t)) * np.maximum(np.abs(np.cos(t)) - .0, 0) * l / 2, np.sin(t) * w / 2, 0 * t]; return sweep('链节', c, np.repeat([[0, 0, 1.]], k, 0), np.c_[np.cos(a(m)), np.sin(a(m))] * r, True, open_sec=False)
    h_, lw = link(20, 8), link(7, 3); Ms = []
    for i, (q, d) in enumerate(zip(p, T)): up = unit(up - d * (up @ d)); z = up if i % 2 == 0 else np.cross(d, up); M = np.eye(4); M[:3, 0] = d; M[:3, 2] = z; M[:3, 1] = np.cross(z, d); M[:3, 3] = q; Ms.append(M)
    hi = scatter('链高', h_, Ms); outs = []
    if real:   # 每个链节单独留低模，UV 共用同一块
        P = getP(lw); F = [list(f.vertices) for f in lw.data.polygons]; uv = np.empty(len(lw.data.loops) * 2, np.float32); lw.data.uv_layers.active.data.foreach_get('uv', uv); lo = make('链', np.concatenate([(M[:3, :3] @ P.T).T + M[:3, 3] for M in Ms]), [[i + len(P) * k for i in f] for k in range(len(Ms)) for f in F]); u = lo.data.uv_layers.new(name='UVMap'); U = np.concatenate([uv.reshape(-1, 2) + A(.02 * (k % 6), .09 * (k // 6)) for k in range(len(Ms))]).astype(np.float32); u.data.foreach_set('uv', U.ravel())
    else: lo = pipe('链', resample(path, step=.03), w * .62, 4)
    [bpy.data.objects.remove(x) for x in (h_, lw)]; return lo, hi
def paper(top, down, nrm, w, l, mat, ink=True, curl=.35, seed=0, nu=3, nv=7):
    """羊皮纸条：上端固定，向下微卷，墨字用调色通道"""
    down, nrm = unit(down), unit(nrm); sd_ = unit(np.cross(down, nrm)); rr = np.random.default_rng(seed); ph = rr.uniform(0, 6)
    def G(n, m): u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m), indexing='ij'); z = .010 * np.sin(v * 5 + ph) * v + curl * l * .35 * v ** 3 + .10 * w * u * u * np.sin(v * 3 + ph) + .003; return np.asarray(top) + sd_ * (u * w / 2 * (1 - .06 * np.sin(v * 9 + ph)))[..., None] + down * (v * l)[..., None] + nrm * z[..., None], u, v
    lo = grid('纸条', G(nu, nv)[0]); g, u, v = G(int(w / .0012), int(l / .0012)); hi = grid('纸条高', g); row = v * l / .0085; tx = (np.abs(row % 1 - .5) < .24) & (np.abs(u) < .78 - .3 * rr.random(200)[np.minimum(row.astype(int), 199)] * (u > 0)) & (v > .08) & (v < .93); sc = noise(np.c_[(u * w / 2).ravel(), row.astype(int).ravel() * 3.1, np.full(u.size, seed)], 330, seed, 2).reshape(u.shape) > -.12; P = getP(hi); setP(hi, P + getN(hi) * (noise(P, 60, seed) * .0012)[:, None]); give(fx(hi, tint=(tx & sc).ravel().astype(float) * .9 if ink else 0, edge=0), mat)
    if getN(lo)[len(lo.data.vertices) // 2] @ nrm < 0: lo.data.flip_normals(); hi.data.flip_normals()
    return lo, [hi]

def creases(H, darts=True):
    """指节褶皱；darts：手背三道缝线（皮手套）"""
    P = getP(H); N = getN(H); up = unit(GUARD['LeftHand'][:3, :3] @ A(0, 0, 1)); W_ = PJ['LeftHand']; o = np.zeros(len(P)); sf = Surf(H)
    for f in ('Index', 'Middle', 'Ring', 'Pinky'):
        js = [PJ[f'LeftHand{f}{i}'] for i in (1, 2, 3) if f'LeftHand{f}{i}' in PJ]; tip = js[-1] + (js[-1] - js[-2]) * .6; ch = js + [tip]
        for i in range(1, len(js)):
            c = js[i]; d = unit(ch[i + 1] - ch[i - 1]); t = (P - c) @ d; r = np.linalg.norm(P - c - t[:, None] * d, axis=1); k = np.exp(-(t / .0075) ** 2) * (r < .016); o += k * np.sin(t * 1500) * .0008
        t = (P - js[0]) @ unit(js[0] - W_); r = np.linalg.norm(P - js[0], axis=1); o += np.exp(-(r / .014) ** 2) * ((P - js[0]) @ up > 0) * .0022
    setP(H, P + N * o[:, None])
    if darts:
        for f in ('Index', 'Middle', 'Ring'):
            a = PJ[f'LeftHand{f}1']; k = np.linspace(.05, .62, 24)[:, None]; q = a + (W_ - a) * k; p, _ = sf.cast(q + up * .08, -up); groove(H, p, .0022, .0022, .0014, .008)
