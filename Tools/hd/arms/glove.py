"""守夜人的黑皮手套：缝线、手背护片、护腕扣带、皮褶。"""
from hands import *
def wrap(d, x): return (x + 180) % 360 - 180
BAND = [1.]   # 前臂那一截不要护腕带
def glove_shape(h, R, fl, k):
    """静止坐标 R 上的皮革起伏（米，沿法线）与若干着色用的属性"""
    f, t, a, r, Js = finger_coords(h, R); n = len(R); H = np.zeros(n); x, y, z = R.T; dors = sstep(-.004, .006, z); fing = (f > 1) & (t > -.004); A = {}
    # 接缝：四指两侧各一道（背侧 58 度），指尖合拢；拇指一圈；虎口与小指外侧长缝；手背三道装饰筋
    sd = np.full(n, .05); st = np.zeros(n)
    for k_ in range(2, 6):
        m = (f == k_) & (t > -.012); L = Js[k_][3]
        for s in (-1, 1):
            ang = np.where(t < L, 58, 58); d = np.radians(np.abs(wrap(0, a - s * ang))) * np.clip(r, .004, .012); d = np.where(m, d + np.maximum(0, t - L + .009) * 1.5, .05); q = d < sd; sd[q] = d[q]; st[q] = t[q]
    m = (f == 1) & (t > .004); d = np.where(m, np.maximum(0, .012 - t) * .5 + np.radians(np.abs(wrap(0, a - 95))) * np.clip(r, .004, .013), .05); q = d < sd; sd[q] = d[q]; st[q] = t[q]
    rib = np.full(n, .05); rt = np.zeros(n)
    for i, j, w in ((2, 3, .5), (3, 4, .5), (4, 5, .5)):
        A0 = h.head[f'finger{i}-1'] * w + h.head[f'finger{j}-1'] * w; A0 = A0[:2] - V(0, .004); B0 = V(A0[0] * .55 + .001, .042); d, s = seg2(R[:, :2], A0, B0); d = np.where(z > -.004, d, .05); q = d < rib; rib[q] = d[q]; rt[q] = s[q]
    A['sd'] = sd; A['st'] = st; A['rib'] = rib; A['rt'] = rt
    H += -.0007 * np.exp(-(sd / .0007) ** 2) + .00035 * np.exp(-((sd - .0018) / .0011) ** 2)
    H += .0011 * np.exp(-(rib / .0011) ** 2) - .0003 * np.exp(-((rib - .0028) / .0012) ** 2)
    # 关节处的横褶：背面伸直时松、弯时绷；掌面弯时挤出深褶
    for k_ in range(1, 6):
        m = f == k_; fx = fl.get(k_, (25, 20, 15)) if k_ > 1 else (18, 12, 12); L = Js[k_]
        for j in range(3):
            c = L[j] + (.0 if j else .002); w = np.exp(-((t - c) / (.0075 if j else .010)) ** 2) * m; warp = pnoise(R * 90 + k_ * 7 + j) * .9 + pnoise(R * 230) * .35; bend = min(1, fx[j] / 60); back = sstep(-.35, .5, np.cos(np.radians(a)))
            H += -w * back * (.00034 * (1 - .55 * bend)) * (ridge(np.c_[t * 300 + warp, a * .012, np.full(n, k_ * 3.)], 2)) - w * (1 - back) * (.0003 + .0006 * bend) * ridge(np.c_[t * 210 + warp, a * .010, np.full(n, k_ * 5.)], 2)
            if j: H += w * back * .0009 * bend * np.exp(-((a) / 45) ** 2)   # 指节顶起来
    # 手背和虎口的长褶：从拇指根放射、横过腕背
    hand = (f <= 1) | (t < .002); w = (y > -.03) * hand * (1 - np.exp(-(rib / .004) ** 2)); u = np.arctan2(y - .045, x + .055); rr = np.hypot(y - .045, x + .055); rad = np.exp(-((rr - .022) / .022) ** 2) * sstep(-.02, .0, z + .012); H += -.0011 * w * rad * np.clip(ridge(np.c_[u * 5.2 + pnoise(R * 30) * .5, rr * 14, z * 12], 2) - .25, 0, 1)
    wr = np.exp(-((y - .026) / .014) ** 2); H += -.0012 * wr * np.clip(ridge(np.c_[x * 26, y * 150 + pnoise(R * 28) * 1.1, z * 26], 2) - .2, 0, 1)
    H += -.0005 * (y > -.01) * hand * np.clip(ridge(np.c_[x * 55, y * 38, z * 55] + pnoise(R * 40)[:, None] * .5, 3) - .35, 0, 1) + .0004 * fbm(R * 45, 2)
    # 掌根与鱼际的皮垫
    pad = np.minimum(1, np.maximum(sstep(.0, .003, .0175 - np.hypot(x + .020, (y - .043) * .72)), sstep(0, .003, .0155 - np.hypot(x - .022, (y - .045) * .62)))) * (z < -.006); H += .0014 * pad; A['pad'] = pad
    # 护腕扣带与喇叭形护口
    bd = np.abs(y - .001 - .10 * x) - .0085; A['band'] = bd; bd = bd + (1 - BAND[0]) * .05; H += .0021 * sstep(.0007, -.0005, bd) - .0010 * np.exp(-((bd - .0022) / .0022) ** 2) * (bd > 0)
    tl = (np.abs(bd + .0085) < .0088) * (z > 0); xe = x + .024; tail = tl * sstep(-.0006, .0006, xe + .006 - np.maximum(0, np.abs(bd + .0085) - .003) * .9) * (x < -.010); H += .0012 * tail
    for hx in (-.0225, -.0175): H -= .0016 * (z > 0) * sstep(.0013, .0007, np.hypot(x - hx, bd + .0085))
    c = sstep(-.012, -.07, y); H += .0075 * c + c * .0014 * np.sin(np.arctan2(z, x) * 5 + y * 60 + pnoise(R * 22) * 2) + .0012 * sstep(-.075, -.078, y)
    A['hem'] = np.abs(y + .0745); return H, A
def shape(o, h, fl, inflate=.0014, k=1., nail=8, fn=glove_shape, attrs=True, soft=2):
    """对已经细分好的手做隆起；法线取自平滑后的表面"""
    R = getattr_(o, 'rest'); H, A = fn(h, R, fl, k); P = verts(o); N = normals(o); sg = [-1, 1, 1] if o.get('side') == 'l' else [1, 1, 1]
    if attrs: setv(o, R * sg); A['rn'] = normals(o) * sg
    setv(o, P + N * (inflate + H)[:, None])
    if attrs: [attr(o, n, v) for n, v in A.items()]
    return o
def pieces(hero, s, cut, fn, inflate, mat, lv, ntri, soft=True, thin=.0012):
    """按配置做整只手，或“手 + 前臂”两截。返回 ([(低模, 哪一截)], [(高模, 哪一截)], 手的高模, h, 手骨名)"""
    from pack import unwrap_hand, decimate
    L, H, top = [], [], None; split = CFG[hero][s].get('split')
    for part, share in ((('hand', .90), ('arm', .10)) if split else ((None, 1.),)):
        o, h, fl, W = base(hero, s, cut=cut, part=part)
        if soft: soften(o, h)
        O, n = game_weights(h, W, s, hero, part); set_weights(o, O, n); unwrap_hand(o); BAND[0] = 0. if part == 'arm' else 1.; inf = inflate - (thin if part == 'arm' else 0); hi = subdiv(copy(o, 'hi'), lv); shape(hi, h, fl, inflate=inf, fn=fn); hi.data.materials.append(mat); l = subdiv(o, 1); shape(l, h, fl, inflate=inf, fn=fn, attrs=False); l = decimate(l, int(ntri * share)); k = s + ('a' if part == 'arm' else ''); L.append((l, k)); H.append((hi, k)); top = top or hi
    BAND[0] = 1.; return L, H, top, h, n
def soften(o, h):
    """皮革盖住指甲和指缝的小细节"""
    R = getattr_(o, 'rest'); f, t, a, r, Js = finger_coords(h, R); w = np.zeros(len(R))
    for k in range(1, 6): w = np.maximum(w, (f == k) * sstep(Js[k][2] + .004, Js[k][2] + .010, t))
    E = edges(o); P = verts(o); N0 = normals(o); Q = relax(P, E, 10, np.clip(w * .8 + .08, 0, 1)); d = ((P - Q) * N0).sum(1); Q += N0 * np.clip(d, 0, .0025)[:, None] * .75 * w[:, None]; setv(o, Q); return o
def leather(name, *a, **k): m = Mat(name); return m.done(*leather_n(m, *a, **k))
def leather_n(m, base_c, worn_c, stitch=(.17, .115, .06), rough=.60):
    R = m.attr('rest', True); grain = m.tri(TEX + 'Leather037/Leather037_2K-JPG_Displacement.jpg', R, m.attr('rn', True), 9.); fine = m.noise(R, 900, 3); big = m.noise(R, 38, 5, .6); sd, st, rib, rt, band, hem = (m.attr(k) for k in ('sd', 'st', 'rib', 'rt', 'band', 'hem'))
    def dash(d, s, off, pitch=.0027, w=.00042): u = (s / pitch).frac() - .5; return (((d - off).abs() / w).max((u.abs() / .36)).step(1.05, .75))
    S1 = (dash(sd, st, .0017, .0024, .00032) * st.step(-.006, .0)).max(dash(rib, rt, .0021, .0024, .00032)).max(dash((band + .0017).abs(), m.xyz(R)[0] + m.xyz(R)[2] * .7, 0, .0030)).max(dash(hem, m.xyz(R)[0] + m.xyz(R)[2] * .7, 0., .0032)); hole = (S1 * -1 + dash(sd, st, .0019, w=.0009).max(dash(rib, rt, .0021, w=.0009))).sat()
    pt = m.geo('Pointiness'); edge = pt.step(.505, .56) * (big * 1.3 + .1).sat(); scuff = m.noise(m.scale(R, (1, .35, 1)), 210, 6, .7).step(.56, .72) * big.step(.42, .62); wear = (edge * .85 + scuff * .35).sat(); cav = pt.step(.495, .44)
    c = m.mix(big.step(.3, .7), tuple(x * .75 for x in base_c), tuple(x * 1.2 for x in base_c)); c = m.mix((grain.step(.62, .35)) * .35, c, tuple(x * .45 for x in base_c)); c = m.mix(wear * .75, c, worn_c); c = m.mix(cav * .6, c, tuple(x * .35 for x in base_c)); c = m.mix(S1, c, stitch); c = m.mix(hole * .7, c, tuple(x * .25 for x in base_c))
    r = (rough + (grain - .5) * -.18 + (big - .5) * .22 + wear * .16 + cav * .15 + S1 * .35).sat()
    ht = grain * .00022 + fine * .00003 + big * .0003 + S1 * .00038 - hole * .00018 - m.noise(m.scale(R, (1, 1, .4)), 120, 4, .6, .6).step(.58, .66) * .00006
    return c, r, 0., ht
def buckle(o, h, side):
    """护腕上的黄铜方扣、扣针、皮带尾和皮襻；位置取自手套表面。返回高模件（可直接并入低模）"""
    R = getattr_(o, 'rest'); P = verts(o); N = normals(o); c0 = V(-.004, .001, .03); i = int(np.argmin(((R - c0) ** 2).sum(1))); up = P[np.argmin(((R - c0 - V(0, .008, 0)) ** 2).sum(1))] - P[i]; n = N[i]; y = nrm(up - n * (up @ n)); x = np.cross(y, n); M = np.eye(4); M[:3, 0] = x; M[:3, 1] = y; M[:3, 2] = n; M[:3, 3] = P[i] + n * .0006; L = []
    def tube(pts, r, seg=8, close=True):
        pts = np.array(pts, float); k = len(pts); V_ = []; F = []
        for j in range(k): a, b = pts[(j - 1) % k], pts[(j + 1) % k]; t = nrm(b - a); s = nrm(np.cross(t, V(0, 0, 1))); u = np.cross(s, t); V_ += [pts[j] + r * (math.cos(q) * s + math.sin(q) * u * .8) for q in np.linspace(0, 2 * np.pi, seg, endpoint=False)]
        for j in range(k if close else k - 1):
            for q in range(seg): e = (j + 1) % k; F.append((j * seg + q, j * seg + (q + 1) % seg, e * seg + (q + 1) % seg, e * seg + q))
        return V_, F
    def rrect(w, hh, r, n=5): return [(sx * (w - r) + r * math.cos(q), sy * (hh - r) + r * math.sin(q), 0) for sx, sy, q0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for q in np.radians(np.linspace(q0, q0 + 90, n))]
    a = make(*tube([(p[0], p[1], .0024 - 26 * p[0] ** 2) for p in rrect(.0095, .0115, .003)], .00125), 'frame'); b = make(*tube([(-.0095, 0, .0024), (-.003, 0, .0042), (.004, 0, .0042), (.0108, 0, .0026)], .0008, 7, False), 'pin'); L += [a, b]
    return L, Matrix(M.tolist())
