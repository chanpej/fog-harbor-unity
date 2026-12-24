"""怪物身上的零件：金环、藤壶、珊瑚、绳网、布片。都返回 (高模 Geo 列表, 低模物体列表)"""
from mlib import *
def tint(g, col, rough, metal=0, micro=.6): g.C = np.broadcast_to(V3(col), g.V.shape).copy() if np.ndim(col) == 1 else V3(col); g.M = np.stack([np.broadcast_to(V3(rough), (len(g.V),)), np.broadcast_to(V3(metal), (len(g.V),)), np.full(len(g.V), micro, F)], -1).astype(F); return g
def gold(g, seed=0, dirt=.6):
    """旧黄金：高处磨亮，凹处发黑带铜绿"""
    cv = g.curv(2, 1); n = fbm(g.V, 60, 4, seed); n2 = fbm(g.V, 14, 3, seed + 5); C = mix((.62, .40, .12), (.80, .58, .24), sm(0, .8, cv)); grime = np.clip(sm(.1, -.7, cv) + sm(.05, .5, n2 + n * .4) * dirt, 0, 1); C = mix(C, (.045, .05, .032), grime * .85); C = mix(C, (.07, .19, .14), sm(.25, .6, n - .2 * cv) * .6); tint(g, C, np.clip(.28 + .12 * n + .35 * grime, .15, .8), np.clip(1 - grime * .8, 0, 1), .5); return g
def ring(c, ax, R, r, up=None, flat=1., hi=(96, 14), lo=(18, 5), relief=None, arc=None):
    """环：c 圆心，ax 轴向，R 可以是 (长,短) 半径，flat>1 沿轴拉成带子；relief(角度,截面角)->凸起；arc=(起,止) 开口环。返回 (Geo, 低模)"""
    ax = unit(ax); u = V3(up if up is not None else ((0, -1, 0) if abs(ax[1]) < .9 else (1, 0, 0))); u = unit(u - (u @ ax) * ax); v = np.cross(ax, u); R = V3(R if np.ndim(R) else (R, R)); c = V3(c)
    def make(n, m, rel):
        A = np.arange(n) / n * 2 * np.pi if arc is None else np.linspace(*arc, n); B = np.arange(m) / m * 2 * np.pi; a, b = np.repeat(A, m), np.tile(B, n); d = np.cos(a)[:, None] * u * R[0] + np.sin(a)[:, None] * v * R[1]; o = unit(np.cos(a)[:, None] * u / R[0] + np.sin(a)[:, None] * v / R[1]); rr = r + (relief(a, b) if rel and relief else 0); V = c + d + o * (np.cos(b) * rr)[:, None] + ax * (np.sin(b) * rr * flat)[:, None]; N = n if arc is None else n - 1
        g = Geo(V, [(i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j) for i in range(N) for j in range(m)]); p = g.V[g.Q[0]]; nn = np.cross(p[1] - p[0], p[2] - p[0]); g.Q = g.Q[:, ::-1] if nn @ (p[0] - (c + d[0])) < 0 else g.Q; g.a, g.b = a, b; return g
    g = make(*hi, True); o = make(*lo, False).obj('ring'); m = lo[1]; bm = bmesh.new(); bm.from_mesh(o.data)
    for e in bm.edges: a, b = sorted(x.index for x in e.verts); inner = m // 2; e.seam = len(e.link_faces) < 2 or (a % m == inner and b % m == inner) or (a < m and b < m)
    bm.to_mesh(o.data); bm.free(); return g, o
def barnacle(p, n, r, seed=0, low=True):
    """一只藤壶：带棱的锥台、火山口、口里两瓣"""
    n = unit(n); p = V3(p); h = r * (1.0 + .5 * (seed * .37 % 1)); pts = [(-.35, 1.12), (.0, 1.08), (.35, .92), (.7, .80), (.95, .70), (1.0, .60), (.8, .50), (.40, .44), (.35, .05)]; rnd = np.random.default_rng(seed); tilt = unit(n + rnd.normal(0, .16, 3)); q = [(*(p + tilt * h * a), r * b) for a, b in pts]
    g = sweep(q, 30, 18, up=(.3, .2, 1)); ph = rnd.random() * 6; k = 6; rib = np.abs(np.sin(g.a * k / 2 + ph)); fine = np.sin(g.a * 21 + ph); out = sm(.72, .55, g.t); g.push(r * ((.20 * rib ** .5 - .12 + .045 * fine) * out + .05 * noise(g.V, 1 / r * 1.5, seed) + .035 * np.sin(g.t * 40) * out)); cr = sm(.60, .75, g.t)
    C = mix((.12, .11, .085), (.34, .32, .265), rib); C = mix(C, (.20, .20, .14), sm(.0, .5, noise(g.V, 1 / r, seed + 3)) * .7); C = mix(C, (.13, .15, .08), sm(.3, .0, g.t) * .7); C = mix(C, (.035, .03, .032), cr); C = C * (1 - .45 * sm(.25, .0, rib) * (g.t < .7))[:, None]; tint(g, C, np.clip(.68 + .1 * fine - .3 * cr, .2, .9), 0, 1.2); L = None
    if low: L = low_sweep([(*(p + tilt * h * a), r * b) for a, b in ((-.3, 1.12), (.5, .92), (1.0, .72), (.30, .36))], 7, 3)
    return g, L
def scatter(V, N, w, n, rnd, rmin, rmax, gap=1.7, bias=2.):
    """按权重 w 在表面撒点，成簇、不重叠；返回 [(点, 法线, 半径)]"""
    o = []; pr = w / w.sum(); C = rnd.choice(len(V), n * 14, p=pr)
    for i in C:
        r = rmin + (rmax - rmin) * rnd.random() ** bias; p = V[i]
        if all(np.linalg.norm(p - q) > (r + s) * gap * .5 for q, _, s in o): o.append((p, N[i], r))
        if len(o) >= n: break
    return o
def coral(p, d, L, r, rnd, depth=3, spread=.7, up=None):
    """珊瑚枝：递归分叉，返回折线列表"""
    o = []; d = unit(d); q = [V3(p)]; rr = [r]; n = 3
    for i in range(n): d = unit(d + rnd.normal(0, .22, 3)); q.append(q[-1] + d * L / n); rr.append(r * (1 - .3 * (i + 1) / n))
    o.append(np.concatenate([np.array(q), np.array(rr)[:, None]], 1))
    if depth > 0:
        for j in range(2 + (rnd.random() < .35)): i = int(rnd.integers(1, n + 1)) if j else n; o += coral(q[i], d + rnd.normal(0, spread, 3), L * rnd.uniform(.5, .8), rr[i] * .82, rnd, depth - 1, spread)
    return o
def strip(path, wide, side, th=.0022, hi=(60, 14), lo=(7, 2), relief=None, taper=None):
    """垂下来的布条/海草：path 是折线，side 是宽度方向（可逐点）；返回 (Geo, 低模)，双面有厚度"""
    path = V3(path)
    def make(n, m):
        c = spline(path, n + 1); T = unit(np.gradient(c, axis=0)); sd = V3(side); sd = unit(sd - (T @ sd)[:, None] * T if sd.ndim == 1 else spline(sd, n + 1)); nr = np.cross(sd, T); t = np.linspace(0, 1, n + 1); w = wide * (taper(t) if taper else 1 - .35 * t); prof = [(u, 1) for u in np.linspace(-1, 1, m + 1)] + [(u, -1) for u in np.linspace(1, -1, m + 1)]; M = len(prof); V = np.concatenate([c[i] + np.array([sd[i] * u * w[i] * .5 + nr[i] * s * th * (1 - .7 * abs(u) ** 3) for u, s in prof]) for i in range(n + 1)]); g = Geo(V, [(i * M + j, (i + 1) * M + j, (i + 1) * M + (j + 1) % M, i * M + (j + 1) % M) for i in range(n) for j in range(M)]); g.t = np.repeat(t, M).astype(F); g.u = np.tile(V3([u for u, _ in prof]), n + 1); g.s = np.tile(V3([s for _, s in prof]), n + 1); g.nr = np.repeat(nr, M, 0).astype(F); p = g.V[g.Q[1]]; nn = np.cross(p[1] - p[0], p[2] - p[0]); g.Q = g.Q[:, ::-1] if nn @ g.nr[g.Q[1][0]] * g.s[g.Q[1][0]] < 0 else g.Q; g.M_ = M; return g
    g = make(*hi)
    if relief: relief(g)
    l = make(*lo); M = l.M_; o = l.obj('strip'); bm = bmesh.new(); bm.from_mesh(o.data)
    for e in bm.edges: a, b = sorted(x.index for x in e.verts); e.seam = len(e.link_faces) < 2 or (a % M == 0 and b - a == M) or (a % M == M // 2 and b - a == M)
    bm.to_mesh(o.data); bm.free(); return g, o
def rope(pts, r, hi=None, lo=(4, 6), twist=1., col=(.24, .19, .12), seed=0):
    """麻绳：三股拧成"""
    pts = [(*V3(p)[:3], r) for p in pts]; q = spline(pts, 40)[:, :3]; L = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); segs = int(np.clip(L / (r * .55), 24, 420)); g = sweep(pts, 18, segs); ph = g.t * L / (r * 5.5) * 2 * np.pi * twist; s = np.abs(np.sin((g.a + ph) * 1.5)); fib = np.sin((g.a + ph) * 1.5 + g.a * 9 + noise(g.V, .5 / r, seed) * 3); g.push(r * (.38 * s ** .7 - .26 + .04 * fib)); C = mix(V3(col) * .35, V3(col) * 1.25, s ** .8) * (1 + .22 * fib + .25 * noise(g.V, 25, seed + 2))[:, None]; tint(g, np.clip(C, .012, .6), .88, 0, 1.3); l = low_sweep([(*p[:3], r * 1.04) for p in pts], lo[0], lo[1]); return g, l
