"""深潜者祭司 mon_brute：黄金与珊瑚冠冕、烂渔网和帆布裙、藤壶、裂开的卵囊"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from fish import *; from prop import *
GOLD = (.8, .58, .24)
def canvas(P):
    """逐像素帆布纹"""
    th = np.arctan2(P[:, 0], -(P[:, 1] - .015)); u = th * (.155 + np.clip(1.05 - P[:, 2], 0, 1) * .2); v = P[:, 2]; q = np.stack([u, v, 0 * u], -1).astype(F); u, v = u + .001 * noise(q, 50, 5), v + .001 * noise(q, 50, 6); a, b = np.sin(u * 2 * np.pi / .0054), np.sin(v * 2 * np.pi / .0054); return (.5 * a * b + .25 * (np.abs(a) + np.abs(b)) - .3 + .35 * noise(np.stack([u * 180, v * 14, 0 * u], -1), 1, 7) + .35 * noise(np.stack([u * 14, v * 180, 0 * u], -1), 1, 8)).astype(F)
def net_relief(s, g, Z):
    """渔网：两组斜绳贴在肩背和胸前，勒进肉里"""
    V, N = g.V, g.normals(); ax = np.abs(V[:, 0]); W = warp(V, 6, .035, 40); a = np.arctan2(W[:, 0], -(W[:, 1] - .04)) * .16; b = W[:, 2]; q = .036; u, v = (a + b * .8) / q, (a - b * .8) / q; du, dv = np.abs(u - np.round(u)) * q * .78, np.abs(v - np.round(v)) * q * .78; m = sm(1.05, 1.12, V[:, 2] + .06 * fbm(V, 5, 3, 44)) * sm(1.60, 1.55, V[:, 2]) * sm(.25, .21, ax); m = m * sm(-.18, .02, fbm(V, 6.5, 3, 47) + .25 * sm(.0, .1, V[:, 1]) - .5 * s.wound(V)); m *= (1 - Z['fin'])
    r = .0026; k = np.maximum(np.sqrt(np.maximum(r * r - du * du, 0)), np.sqrt(np.maximum(r * r - dv * dv, 0))) / r; knot = sm(.0072, .003, np.hypot(du, dv)); k = np.maximum(k, knot) * m; press = np.exp(-(np.minimum(du, dv) / .006) ** 2) * m; g.push(k * .0042 + knot * m * .0018 - press * .0012); t = np.sin((u + v) * 40) * .5 + .5; C = mix((.30, .25, .16), (.12, .13, .07), sm(-.1, .4, fbm(V, 30, 3, 48))); i = sm(.05, .4, k); g.C = mix(g.C, C * (.65 + .55 * t)[:, None], i); g.C = g.C * (1 - .45 * press * (1 - i))[:, None]; g.M[:, 0] = mix(g.M[:, 0], .8, i)
def paint(s, g, Z): net_relief(s, g, Z); w = s.wound(g.V); n = fbm(g.V, 40, 3, 61); g.C = mix(g.C, V3((.30, .045, .05)) * 1., w * (.8 + .3 * n)); g.M[:, 0] = mix(g.M[:, 0], .15, w)
def make():
    s = Fish(seed=21, ref='brute', chest=1.24, waist=1.42, belly=1.12, arm=1.42, leg=1.32, muscle=1.22, head=1.13, hoff=(0, -.022, .012), eye=.95, frill=1.05, crest=.0, dorsal=1.35, elbow=1.3, calf=1.1, teeth=19, gape=1.15, claw=1.15, target=15300, bk=dict(tex=canvas, micro=1.6), scale=.88, amp=1.25, paint=paint, late=[barnacles], pal=dict(back=(.075, .105, .10), olive=(.13, .15, .085), belly=(.36, .33, .24), blush=(.33, .17, .15), fin=(.115, .042, .046), eye=(.45, 1., .85)))
    S, r = s.S, s.r
    # 裂开的卵囊：腹部一道竖口，里面塞满发光的卵
    c0 = V3((.012, -.150, 1.165)); wr = V3((.062, .045, .098)); rot = (0, .12, 0); S.ball(c0 - V3((0, .012, 0)), wr, .012, False, '-', rot)
    A = np.linspace(0, 2 * np.pi, 19); lip = [(c0[0] + math.cos(a) * (wr[0] + .003) * (1 + .1 * math.sin(3 * a)) + math.sin(a) * .010, -.158 - .020 * (1 - abs(math.sin(a)) ** 2) * 0, c0[2] + math.sin(a) * (wr[2] + .003), .008) for a in A]
    def snap(p):   # 让伤口边缘贴在肚皮上
        q = V3(p[:3]); ys = np.linspace(-.3, 0, 200); d = S.at(np.stack([np.full(200, q[0]), ys, np.full(200, q[2])], -1), .3); i = np.argmax(d < 0); return (q[0], float(ys[i]) + .001, q[2], p[3])
    lip = [snap((c0[0] + math.cos(a) * (wr[0] + .012), 0, c0[2] + math.sin(a) * (wr[2] + .012), .009)) for a in A]; S.tube(lip, .012, False, n=37); LP = Sculpt().tube(lip, .001, False, n=37); in_ = Sculpt().ball(c0 - V3((0, .012, 0)), wr * 1.04, .01, False, '+', rot); s.wound = lambda V: np.maximum(sm(.004, -.002, in_.at(V)), sm(.006, .0, LP.at(V)) * .55) * (V[:, 1] < 0)
    eggs = []; 
    for _ in range(4000):
        p = c0 + V3(r.uniform(-1, 1, 3)) * wr * .95; e = p - c0; q = ((e / wr) ** 2).sum(); R = r.uniform(.0125, .0235) * (1.15 - .45 * q)
        if q < .92 and all(np.linalg.norm(p - a) > (R + b) * .93 for a, b in eggs): eggs.append((p + V3((0, -.012 - .03 * (1 - q), 0)), R))
    log('卵', len(eggs)); s.eggs = eggs
    for i, (p, R) in enumerate(eggs):   # 半透明的卵，里面蜷着胚胎的黑影
        S.ball(p, R * .97, .002, False); g = ellip(p, R, 13); d = g.d; em = fbm(d * .8 + i * 3.1, 2.2, 3, i); yolk = sm(.35, .75, -d[:, 1] + .35 * em); curl = sm(.12, .0, np.abs(np.hypot(d[:, 0] + .1, d[:, 2] - .05) - .33 - .1 * em)) * (d[:, 1] < 0) * (d[:, 0] + d[:, 2] * .5 < .3); hot = .5 + .5 * math.sin(i * 2.4); g.C = mix((.10, .085, .045), (.36, .25, .08), yolk); g.C = mix(g.C, (.03, .03, .03), curl * .8); g.E = (V3((.62, .60, .13))[None] * ((.05 + .95 * yolk ** 1.6) * (1 - curl * .9) * (.25 + 1.0 * hot))[:, None]).astype(F); g.M = np.tile(V3((.10, 0, .1)), (len(g.V), 1)); s.extraH.append(g)
    for i in range(7):   # 卵囊边缘垂下的小触须
        a = -math.pi / 2 + (i - 3) * .36; b = V3(lip[int(((a % (2 * np.pi)) / (2 * np.pi)) * 18)][:3]); L = r.uniform(.10, .19); q = [b + V3((0, .008, 0)), b + V3((r.normal(0, .01), -.022, -L * .25)), b + V3((r.normal(0, .025), -.012, -L * .62)), b + V3((r.normal(0, .04), -.028 - r.uniform(0, .02), -L))]; P = [(*p, x) for p, x in zip(q, (.0105, .0085, .0055, .0016))]; g = sweep(P, 14, 44); u = noise(g.V, 90, i); g.push((.0007 * np.sin(g.t * L * 900) - .0005 * u) * (1 - g.t)); tint(g, mix((.24, .06, .065), (.34, .17, .15), sm(-.3, .6, u) * g.t), .2, 0, .4); s.extraH.append(g); s.extraL.append((low_sweep(P, 5, 5), bone_w(s, {'Hips': .5, 'Spine': .5})))
    crown(s); skirt(s); bling(s); return s
def crown(s):
    h, r = s.h, s.r; k = s.c['head']; HB = bone_w(s, 'Head'); c = V3(h(0, -.008, 1.783)); H_ = s.hr(); ax = H_ @ unit((0, .16, 1)); R = V3((.103, .080)) * k; fw = H_ @ V3((0, -1, 0))
    add = lambda t: (s.extraH.append(t[0]), s.extraL.append((t[1], HB)))
    def rel(a, b): out = np.maximum(np.cos(b), 0); return out * (.0016 * sm(.3, .7, np.abs(np.sin(a * 11))) - .0012 * sm(.75, .95, np.abs(np.sin(b * 1.0))) + .0012 * np.sin(a * 22) * (np.abs(np.sin(b)) < .5))
    g, o = ring(c, ax, R, .0068, up=fw, flat=2.6, hi=(260, 22), lo=(20, 6), relief=rel); add((gold(g, 3), o))
    u = unit(fw - (fw @ ax) * ax); v = V3((1, 0, 0)); rim = lambda a: c + ax * .014 + u * math.cos(a) * R[0] + v * math.sin(a) * R[1]; from_c = lambda a: unit(u * math.cos(a) * R[1] + v * math.sin(a) * R[0])
    n = 13
    for i in range(n):   # 冠齿：正面最高，扭曲如海浪，几根已折断
        a = (i - n // 2) / n * 2 * np.pi; H = (.135 * math.exp(-(a / 1.0) ** 2) + .05) * k * r.uniform(.85, 1.1); brk = i in (3, 10); p = rim(a); d = from_c(a); s1 = r.normal(0, .010); q = [(*(p - ax * .012), .0078), (*(p + ax * H * .3 + d * .010 + v * s1), .0072), (*(p + ax * H * .62 + d * .006 - v * s1), .0052), (*(p + ax * H * (.7 if brk else 1) + d * .024), .0040 if brk else .0008)]
        g = sweep(q, 22, 60, flat=.55, up=d); g.push(.0008 * np.sin(g.a * 3 + g.t * 14) + .0004 * noise(g.V, 200, i)); add((gold(g, i), low_sweep(q, 5, 4, flat=.55, up=d)))
        if i % 2 == 0: g = ellip(p + ax * H * .28 + d * .015 + v * s1 * .8, .0066 * k, 10); w = noise(g.V, 200, i); tint(g, mix((.62, .58, .50), (.40, .46, .44), sm(-.3, .5, w)), .12, 0, .1); s.extraH.append(g); l = ellip(p + ax * H * .28 + d * .015 + v * s1 * .8, .0066 * k, 4).obj('pearl'); unseam(l); s.extraL.append((l, HB))
    br = []   # 红珊瑚从金冠里长出来
    for a, L in ((.62, .085), (-.72, .095), (1.55, .07), (-1.7, .075), (2.7, .06)): br += coral(rim(a) - ax * .008, from_c(a) * .5 + ax + V3(r.normal(0, .15, 3)), L * k, .0082, r, 2, .62)
    for q in br: g = sweep(q, 12, 18); w = noise(g.V, 160, 3); pore = cells(g.V, 420, .8, 2)[0]; g.push(-.0009 * sm(.35, .1, pore) + .0007 * w); tint(g, mix(mix((.42, .055, .045), (.52, .17, .12), sm(-.2, .5, w)), (.62, .50, .42), g.t ** 3 * .7), .55, 0, 1.); s.extraH.append(g); s.extraL.append((low_sweep(q, 4, 2), HB))
def unseam(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    for e in bm.edges: e.seam = e.calc_face_angle(0) > .9 or len(e.link_faces) < 2
    bm.to_mesh(o.data); bm.free(); uv = o.data.uv_layers
def skirt(s):
    """烂帆布裙：下缘撕裂，褶皱深，外面再压几条海草和绳子；权重取自原模型的裙子"""
    ref = body('brute'); W = get_w(ref, s.bones); Vr = verts(ref); bpy.data.objects.remove(ref); m = (Vr[:, 2] < 1.10) & (Vr[:, 2] > .4) & (np.abs(Vr[:, 0]) < .4); sw = lambda V: smooth_k(V, Vr[m], W[m], 40); r = s.r; s.skw = sw
    def surf(a, t, inner=0):   # a 绕腰角度（0 在正面），t 0~1 向下
        P0 = np.stack([np.sin(a), -np.cos(a), 0 * a], -1); hem = .56 + .10 * _n1(a, 3.1, 1) + .055 * _n1(a, 9, 2) + .03 * _n1(a, 27, 3); z = 1.055 + .012 * np.sin(a * 2) - t * (1.055 - hem); d = 1.055 - z; fold = np.sin(a * 9 + 2.2 * _n1(a, 2.2, 4) + .5 * np.sin(d * 7)); amp = .003 + d * .052; rad = .152 + d * .20 + fold * amp + .012 * d * np.sin(a * 21 + d * 5); front = np.clip(np.cos(a), 0, 1); V = P0 * (rad * (1 - inner * .0))[:, None] * V3((1.0, .95, 1)); V[:, 1] += .015 + front * -.035 * (1 - d); V[:, 2] = z; return V, fold, d
    def grid(n, m, th, name=None):
        a = np.repeat(np.arange(n) / n * 2 * np.pi, m); t = np.tile(np.linspace(0, 1, m) ** .9, n); V, f, d = surf(a, t); g = Geo(V, [(i * m + j, (i + 1) % n * m + j, (i + 1) % n * m + j + 1, i * m + j + 1) for i in range(n) for j in range(m - 1)]); N = g.normals(); N = N * np.sign((N[:, :2] * V[:, :2]).sum(-1).mean()); 
        p = g.V[g.Q[0]]; flip = np.cross(p[1] - p[0], p[2] - p[0]) @ (g.V[g.Q[0][0]] * V3((1, 1, 0))) < 0; g.Q = g.Q[:, ::-1] if flip else g.Q; N = g.normals(); k = len(V); Q = np.concatenate([g.Q, g.Q[:, ::-1] + k, np.array([(i * m + m - 1, (i + 1) % n * m + m - 1, (i + 1) % n * m + m - 1 + k, i * m + m - 1 + k) for i in range(n)])[:, ::(1 if flip else -1)]]); G = Geo(np.concatenate([V, V - N * th]), Q); G.a, G.t, G.d, G.f = (np.concatenate([x, x]) for x in (a, t, d, f)); G.inn = np.repeat([0., 1.], k).astype(F); G.k = k; G.m = m; return G
    g = grid(480, 190, .004); V = g.V; aa, dd = g.a * .22, g.d; we = np.sin(aa * 2 * np.pi / .0042) * np.sin(dd * 2 * np.pi / .0042); n1 = fbm(V, 24, 4, 5); n2 = fbm(V, 7, 3, 6); wr = 1 - np.abs(fbm(V * V3((1, 1, .4)), 16, 3, 7)); edge = sm(.93, 1., g.t + .03 * n1); g.push((1 - 2 * 0) * (n1 * .003 + sm(.85, 1, wr) * .0035 + we * .0)); cv = g.curv(8, 2)
    C = mix((.23, .185, .125), (.13, .12, .085), sm(-.2, .5, n2)); C = mix(C, (.07, .10, .05), sm(.0, .5, n2 * .6 + n1 * .5 + g.t * .5 - .15) * .75); C = mix(C, (.05, .042, .032), sm(.45, 1., g.t + n1 * .4) * .7); C = mix(C, (.36, .32, .24), sm(.35, .6, fbm(V, 11, 4, 9)) * .5); C = C * (1 + .3 * cv + .0 * we)[:, None] * (1 - .55 * g.inn)[:, None]; C = mix(C, C * .5, edge); tint(g, np.clip(C, .015, .6), np.clip(.82 - .35 * sm(.3, 1, g.t + n2 * .3), .4, .95), 0, 1.4); s.extraH.append(g)
    l = grid(40, 8, .004); K, M = l.k, l.m; o = l.obj('skirt'); bm = bmesh.new(); bm.from_mesh(o.data)
    for e in bm.edges: a, b = sorted(x.index for x in e.verts); col = lambda i: (i % K) // M; e.seam = len(e.link_faces) < 2 or (a < K) != (b < K) or (col(a) == col(b) and col(a) % 20 == 10)
    bm.to_mesh(o.data); bm.free(); s.extraL.append((o, sw))
    for i in range(9):   # 海草与布条
        a = -2.9 + i * .72 + r.uniform(-.2, .2); L = r.uniform(.30, .56); T = np.linspace(0, 1, 6); P = []
        for t in T: d = t * L; q, _, _ = surf(V3([a + .10 * math.sin(t * 4 + i)]), V3([min(d / .5, .97)])); q = q[0]; q[2] = 1.05 - d; o_ = unit(q * V3((1, 1, 0))); P.append(q + o_ * (.010 + .022 * (i % 2) * t))
        side = unit(np.cross((0, 0, 1), unit(P[0] * V3((1, 1, 0))))); kelp = i % 3 != 0; wd = r.uniform(.028, .05)
        def rel(g, kelp=kelp, i=i):
            n = noise(g.V, 60, i); g.V = g.V + g.nr * ((.005 * np.sin(g.t * 26 + i) * np.abs(g.u) ** 2 * kelp) + .0015 * n)[:, None]; g.push(.0016 * np.exp(-(g.u / .1) ** 2) * kelp - .0009 * sm(.7, .95, 1 - np.abs(noise(g.V * V3((1, 1, .3)), 190, 4))) + (.0004 * np.sin(g.t * 900) * (not kelp)))
            if kelp: C = mix((.085, .115, .035), (.17, .15, .05), sm(-.3, .5, n)); C = mix(C, (.05, .035, .02), sm(.6, 1, np.abs(g.u) + .3 * n) * .7)
            else: C = mix((.26, .20, .15), (.10, .09, .06), sm(-.3, .5, n + g.t * .4))
            tint(g, C, .22 if kelp else .85, 0, .8)
        g, l = strip(P, wd, side, .002, relief=rel, taper=(lambda t: (.55 + .75 * np.sin(np.clip(t * 1.15, 0, 1) * np.pi) ** .6) * (1 - .8 * t ** 5)) if kelp else (lambda t: 1 - .3 * t ** 3)); s.extraH.append(g); s.extraL.append((l, sw))
    # 腰间粗绳两道，挂着骨饰
    for z, R_, rr in ((1.052, .163, .0105), (1.078, .160, .009)):
        A = np.linspace(0, 2 * np.pi, 17); P = [(math.sin(a) * R_, .012 - math.cos(a) * R_ * .98 - .030 * max(0, math.cos(a)), z + .010 * math.sin(a * 3 + z * 90)) for a in A]; g, l = rope(P, rr, lo=(5, 20), seed=int(z * 100)); s.extraH.append(g); s.extraL.append((l, sw))
def _n1(a, f, s): return fbm(np.stack([np.cos(a) * f * .33, np.sin(a) * f * .33, np.full(len(a), s * 3.7)], -1).astype(F), 1, 2, s) * 1.6
def smooth_k(V, Vr, W, k=10):
    t = KDTree(len(Vr)); [t.insert(v, i) for i, v in enumerate(Vr)]; t.balance(); o = np.zeros((len(V), W.shape[1]), F)
    for i, v in enumerate(V): h = t.find_n(v, k); w = V3([1 / (d + .01) for _, _, d in h]); o[i] = (W[[j for _, j, _ in h]] * w[:, None]).sum(0) / w.sum()
    return o
def bling(s):
    """金臂环、金胸饰、骨坠"""
    B = s.bones; a = s.c['arm']; r = s.r; eng = lambda x, b: np.maximum(np.cos(b), 0) * (.0013 * np.sin(x * 16) * (np.abs(np.sin(b)) < .7) + .0012 * (np.abs(np.sin(b)) > .8))
    for sx, sd in ((1, 'Left'), (-1, 'Right')):
        for x, R, w, bn in ((.275, .049, 2.6, 'Arm'), (.655, .0335, 3.2, 'ForeArm')) if sx > 0 else ((.29, .048, 1.8, 'Arm'), (.32, .046, 1.8, 'Arm'), (.655, .0335, 2.4, 'ForeArm')): g, o = ring((x * sx, .0585, 1.479), (sx, 0, 0), (R * a / 1.12, R * a / 1.12), .0042, flat=w, hi=(170, 18), lo=(12, 5), relief=eng); s.extraH.append(gold(g, int(x * 100))); s.extraL.append((o, bone_w(s, {sd + bn: 1.})))
    # 颈上的重金项圈：一圈椭圆牌
    P = [];
    for t in np.linspace(-1.35, 1.35, 11): x = math.sin(t) * .135; z = 1.500 - .085 * math.cos(t) * .9 + .01; P.append((x, z))
    ys = np.linspace(-.35, .05, 240)
    for i, (x, z) in enumerate(P):
        d = s.S.at(np.stack([np.full(240, x), ys, np.full(240, z)], -1), .4); y = float(ys[np.argmax(d < 0)]); sz = .021 - abs(i - 5) * .0011; n = unit((x * 1.8, -.12, .03)); R = look(n); g = ellip((x, y - .003, z), (sz * .82, .0062, sz * 1.1), 26, R); d_ = g.d; rr = np.hypot(d_[:, 0], d_[:, 2]); th = np.arctan2(d_[:, 2], d_[:, 0]); g.push((.0011 * np.sin(rr * 26) + .0011 * np.sin(th * 8) * sm(.35, .6, rr) - .002 * sm(.3, .15, rr)) * (d_[:, 1] < 0)); s.extraH.append(gold(g, i)); l = ellip((x, y - .003, z), (sz * .84, .0066, sz * 1.12), 4, R).obj('plate'); unseam(l); s.extraL.append((l, 'body'))
def barnacles(s, low):
    """藤壶成簇长在肩、背、头侧；大的进低模，小的只进法线"""
    V = verts(low); N = np.array([v.normal for v in low.data.vertices]); r = s.r; ax = np.abs(V[:, 0]); w = np.clip(fbm(V, 7, 3, 88) * 2.2 - .25, 0, 1) * (sm(-.05, .06, V[:, 1]) * sm(1.0, 1.2, V[:, 2]) + .5 * (V[:, 2] > 1.44) * (ax > .12)) * (ax < .30) * (ax > .02) * sm(.02, .03, s.sheets.at(V)) * (V[:, 2] < 1.80) + 1e-6; big = scatter(V, N, w, 30, r, .013, .026, 1.7, 1.5); w2 = np.zeros(len(V)); 
    for p, _, R in big: w2 += np.exp(-((V - p) ** 2).sum(1) / .03 ** 2)
    small = scatter(V, N, w2 * w + 1e-7, 90, r, .004, .0075, 1.9)
    for i, (p, n, R) in enumerate(big): g, l = barnacle(p, n, R, i); s.extraH.append(g); s.extraL.append((l, nearest_w(V3([p]), s.lowV, s.lowW)[0]))
    for i, (p, n, R) in enumerate(small): g, _ = barnacle(p - V3(n) * R * .25, n, R, 100 + i, False); s.extraH.append(g)
    i = 0
    for k, (o, w) in enumerate(s.extraL):
        if isinstance(w, str): s.extraL[k] = (o, nearest_w(V3([verts(o).mean(0)]), s.lowV, s.lowW)[0])
if __name__ == '__main__': run('mon_brute', make, 'brute')
