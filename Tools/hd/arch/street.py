# 第二轮：街面、教堂内、工厂里平视就能撞见的方块。做法是在原网格外 5 毫米~8 厘米套一层外壳，碰撞不变。由 build.py 用 exec 载入
R = random.Random(505); C.R = random.Random(506); TH = {}
for t in D['things']: TH.setdefault(t['k'], []).append(t)
parts = lambda t: D['parts'][t['p'][0]:t['p'][1]]
def loc(x, z, ry=0): c, s = math.cos(ry), math.sin(ry); return F((x, 0, z), [(c, 0, -s), (0, 1, 0), (s, 0, c)])
def four(f, hx, hz): return [(f.at(0, 0, hz), hx), (f.at(hx).side(1), hz), (f.at(0, 0, -hz).turn('y', 180), hx), (f.at(-hx).side(-1), hz)]   # 四个侧面的坐标架和半宽
def planks(g, x0, x1, y0, y1, z, n, name='plank', gap=.006, t=.02, R=R):   # 一排横木板，厚薄不一
    h = (y1 - y0) / n; [C.box(g, x0 + R.uniform(0, .012), x1 - R.uniform(0, .012), y0 + k * h + gap / 2, y0 + (k + 1) * h - gap / 2, z, z + t + R.uniform(-.004, .006), name, faces='flrud', v=(0, .5) if R.random() < .5 else (.5, 1)) for k in range(n)]
def under(f, x0, x1, y0, y1, z0, z1, faces='flrb', n='soot'): C.box(f, x0, x1, y0, y1, z0, z1, n, faces=faces)
def wheel(f, r, both, n=10):   # both=±1 是朝外的方向。 辐条木轮：原来的实心圆盘涂黑当镂空，辐条、轮辋、铁箍做在外面。轴沿局部 x
    for e in (-1, 1):   # 朝外的一面做足，朝里的一面从简
        g = f.side(e); q = g.turn('x', 90); full = e == both; disc3(g, r * .95, .057, 'soot', 12); C.lathe(q, [(r * .81, .056), (r * .84, .086), (r * 1.075, .078)] if full else [(r * .82, .078), (r * 1.075, .074)], 'bare', 18); k0 = R.random() * 36
        for k in range(n): C.box(g.turn('z', k0 + k * 360 / n), -.024, .024, r * .16, r * .84, .056, .08, 'bare', faces='flr' if full else 'f')
        if full: C.lathe(q, [(r * .27, .05), (r * .2, .11), (r * .15, .165), (0, .175)], 'iron', 8)
    C.lathe(f.turn('z', 90), [(r * 1.085, -.075), (r * 1.085, .08)], 'rust', 18)
def disc3(g, r, z, name, n): nm, va, vb = C.st(name); P = [(0, 0, z)] + [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * PI, n, endpoint=False)]; C.emit(WHERE[nm], g, P, [(.3 + p[0] / 8, (va + vb) / 2 + p[1] / r * (vb - va) * .45) for p in P], [(0, 1 + a, 1 + (a + 1) % n) for a in range(n)], [(0, 0, 1)] * len(P))
def vault(f, hw, y0, rise, z0, z1, name, n=6):   # 沿 z 的浅拱面
    p = [(-hw + 2 * hw * k / n) for k in range(n + 1)]; h = lambda x: y0 + rise * (1 - (x / hw) ** 2); nm, va, vb = C.st(name); V = [(x, h(x), z) for x in p for z in (z1, z0)]; C.emit(WHERE[nm], f, V, [(z / 4 + x * .13, va + (vb - va) * k / n) for k, x in enumerate(p) for z in (z1, z0)], [t for k in range(n) for t in ((2 * k, 2 * k + 2, 2 * k + 3), (2 * k, 2 * k + 3, 2 * k + 1))], [(2 * rise * x / hw ** 2, 1, 0) for x in p for _ in (0, 1)], face=(0, 1, 0))
    for z, s in ((z1, 1), (z0, -1)): C.emit(WHERE[nm], f, [(x, h(x), z) for x in p] + [(x, y0 - .001, z) for x in p], [(x / 4, va + (vb - va) * (.1 + .8 * t)) for t in (1, 0) for x in p], [t for k in range(n) for t in ((k, k + 1, n + 2 + k), (k, n + 2 + k, n + 1 + k))], face=(0, 0, s))
def rope(f, pts, r=.014, n=5): C.tube(f, pts, r, 'rope', n)
def coil(f, r=.13, k=3, z=.03): [C.tube(f, [(r * math.cos(a), r * 1.25 * math.sin(a), z + i * .022) for a in np.linspace(0, 2 * PI, 13)], .013, 'rope', 5) for i in range(k)]
def pillow(g, x, y, w, h, name, dep=.075, n=5, m=4):   # 鼓起来的麻袋：中间外凸、四边贴住
    r = RECT[name]; f_ = lambda u, v: dep * max(0, 1 - abs(u) ** 2.6) ** .6 * max(0, 1 - abs(v) ** 2.4) ** .6 + .006; V = []; N = []; U = []
    for b in range(m + 1):
        for a in range(n + 1): u, v = a / n * 2 - 1, b / m * 2 - 1; V.append((x + w * a / n, y + h * b / m, f_(u, v))); e = .08; N.append((-(f_(u + e, v) - f_(u - e, v)) / (e * w), -(f_(u, v + e) - f_(u, v - e)) / (e * h), 1)); U.append((r[0] + (r[2] - r[0]) * (.02 + .96 * a / n), r[1] + (r[3] - r[1]) * (.02 + .96 * b / m)))
    W_ = n + 1; C.emit(WHERE[name], g, V, U, [t for b in range(m) for a in range(n) for t in ((b * W_ + a, b * W_ + a + 1, (b + 1) * W_ + a + 1), (b * W_ + a, (b + 1) * W_ + a + 1, (b + 1) * W_ + a))], N)
def sacks(g, x0, x1, y0, y1, nx, ny): w, h = (x1 - x0) / nx, (y1 - y0) / ny; C.quad(g, (x0, y0, .008), (x1, y0, .008), (x1, y1, .008), (x0, y1, .008), 'burlap', 0, x1 - x0); [pillow(g, x0 + w * i - .012 + (.03 if j % 2 else 0) * (nx > 1) * (1 if i < nx - 1 else -1), y0 + h * j - .008, w + .024, h + .016, R.choice(('sack1', 'sack1', 'sack2'))) for i in range(nx) for j in range(ny)]
def heap(f, r, h, name, n=10):   # 筐里冒尖的货
    q = RECT[name]; k = (q[2] - q[0]) * .42 / r * 1.0; kv = (q[3] - q[1]) * .48 / r; cu, cv = (q[0] + q[2]) / 2, (q[1] + q[3]) / 2; V = [(0, h, 0)] + [(r * t * math.cos(a), h * (1 - t * t), r * t * math.sin(a)) for t in (.55, 1) for a in np.linspace(0, 2 * PI, n, endpoint=False)]; C.emit(WHERE[name], f, V, [(cu + p[0] * k, cv + p[2] * kv) for p in V], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [t for i in range(n) for t in ((1 + i, n + 1 + i, n + 1 + (i + 1) % n), (1 + i, n + 1 + (i + 1) % n, 1 + (i + 1) % n))], [(p[0] * 2 * h / r / r, 1, p[2] * 2 * h / r / r) for p in V], face=(0, 1, 0))
def basket(f, r=.2, h=.2, what='vegtray'): C.lathe(f, [(r * .8, 0), (r * .96, h * .55), (r, h)], 'wicker', 12); C.lathe(f, [(r, h - .012), (r + .02, h), (r + .012, h + .02), (r - .02, h + .012)], 'wicker', 12, v=(0, .25)); heap(f.at(0, h - .02, 0), r * .97, .07, what)
def tray(f, w=.9, h=.6, what='fishtray', tilt=-72):   # 斜搁在台面上的浅木盘；f 朝向顾客
    g = f.turn('x', tilt); C.box(g, -w / 2, w / 2, 0, h, -.05, .025, 'bare', faces='lrud'); C.card(g, -w / 2, 0, w / 2, h, .025, what); s = h * math.sin(math.radians(90 + tilt)); [C.emit(WHERE['bare'], f, [(e * w / 2 * .92, 0, -.02), (e * w / 2 * .92, 0, -h * .9), (e * w / 2 * .92, s, -h * .9)], [(0, RECT['bare'][1] + IV), (.1, RECT['bare'][1] + IV), (.1, RECT['bare'][1] + .03)], [(0, 1, 2)], face=(e, 0, 0)) for e in (-1, 1)]
def scales(f):   # 黄铜天平
    C.lathe(f, [(.1, 0), (.1, .02), (.05, .035), (.018, .05), (.016, .3), (.03, .32), (.012, .34), (0, .37)], 'brass', 9); a = R.uniform(-.05, .05); C.tube(f, [(-.2, .31 + a, 0), (0, .325, 0), (.2, .31 - a, 0)], .008, 'brass', 5)
    for e in (-1, 1): y = .13 - e * a; C.lathe(f.at(e * .2, y, 0), [(.0, 0), (.06, .008), (.09, .03), (.086, .032), (0, .012)], 'brass', 10); [C.tube(f, [(e * .2, .31 - e * a, 0), (e * .2 + .085 * math.cos(t), y + .03, .085 * math.sin(t))], .0025, 'brass', 3) for t in (0, 2.1, 4.2)]
def lamplet(f, w=.085, h=.27):   # 小提灯：玻璃四面发光，原来的发光方块包在里面
    for a in range(4): g = f.turn('y', a * 90); C.card(g, -w, -h / 2, w, h / 2, w, 'lampside'); C.quad(g, (-w - .015, h / 2, w + .015), (w + .015, h / 2, w + .015), (.03, h / 2 + .08, .03), (-.03, h / 2 + .08, .03), 'copper', 0, .2, 0, .4)
    C.box(f, -w - .01, w + .01, -h / 2 - .025, -h / 2, -w - .01, w + .01, 'brass'); C.lathe(f, [(.03, h / 2 + .07), (.035, h / 2 + .1), (.0, h / 2 + .13)], 'brass', 6)
def anchor_(x, z): C.anchor = np.array((x, 0, z), float)
# ---------- 载客马车 ----------
def carriage(t):
    x, z, ry = t['a']; f = loc(x, z, ry); anchor_(x, z); P = parts(t); A = P[0]['c'] != 0x3a2420; v, pt = ('A', 'green') if A else ('B', 'ox'); lit = any(p['m'] == 'glow' for p in P); tag('P', '马车')
    for e in (-1, 1): g = f.at(e * .75).side(e); C.card(g, -1.1, .62, 1.1, 2.12, .055, 'coach' + v, mir=e < 0); C.box(g, -1.12, 1.12, .60, .66, 0, .062, 'iron', faces='fd'); C.tube(f, [(e * .62, .52, -.3), (e * .9, .36, -.3), (e * .9, .36, .5), (e * .62, .52, .5)], .013, 'iron', 4); C.box(f, *((.74, .98) if e > 0 else (-.98, -.74)), .345, .365, -.18, .38, 'iron')
    for zz, g in ((1.1, f.at(0, 0, 1.1)), (-1.1, f.at(0, 0, -1.1).turn('y', 180))): C.card(g, -.8, .62, .8, 2.12, .045, 'back' + v); C.box(g, -.81, .81, .6, 2.12, .0, .044, pt, faces='lrd'); [C.box(g, e * .8 - .022, e * .8 + .022, .64, 2.1, -.03, .058, 'brass', faces='flr') for e in (-1, 1)]
    C.box(f, -.89, .89, 2.105, 2.165, -1.29, 1.29, pt, faces='flrbd'); C.mold4(f, .87, 1.27, [(2.14, .02), pt + '_m', (2.24, .05), 'brass', (2.25, -.02)]); vault(f, .89, 2.245, .06, -1.29, 1.29, 'leather', 6)
    for e in (-1, 1): C.tube(f, [(e * .66, 2.25, 1.1), (e * .66, 2.37, 1.08), (e * .66, 2.37, -1.0), (e * .66, 2.25, -1.02)], .013, 'brass', 5)
    C.tube(f, [(-.66, 2.37, 1.08), (.66, 2.37, 1.08)], .013, 'brass', 5); q = R.random()
    if q < .4: g = f.at(0, 2.42, .55).turn('y', 90); C.tube(g, [(0, 0, -.56), (0, 0, .56)], .11, 'tarp', 9, cap=True); [C.lathe(g.at(0, 0, k).turn('x', 90), [(.112, -.02), (.12, 0), (.112, .02)], 'leather', 9, v=(0, .5)) for k in (-.3, .3)]
    # 车夫座
    under(f, -.61, .61, .74, 1.26, -2.01, -1.1, 'lrbd', pt); [C.box(g, -hw - .012, hw + .012, .76, 1.24, 0, .025, 'oakpan', 'oak', faces='flrud') for g, hw in (four(f.at(0, 0, -1.56), .61, .45)[k] for k in (1, 2, 3))]; vault(f, .6, 1.27, .07, -1.98, -1.14, 'leather', 5); C.tube(f, [(-.6, 1.3, -1.2), (-.6, 1.52, -1.17), (.6, 1.52, -1.17), (.6, 1.3, -1.2)], .015, 'iron', 5)
    b = f.at(0, .82, -2.02).turn('y', 180).turn('x', -58); C.box(b, -.56, .56, 0, .42, -.02, .02, 'plank', faces='fblru')
    # 轮、轴、弹簧
    for p in P:
        if p['s'] == 'cyl' and p['m'] == 'plank':
            o = np.array(p['p']); l = (o - f.o) @ f.R.T; r = p['d'][0]; wheel(F(o, f.R), r, 1 if l[0] > 0 else -1, 12 if r > .5 else 10); e = 1 if l[0] > 0 else -1; n = 7; g = f.at(l[0] - e * .02, r, l[2]).side(e); A_ = [((r + .1) * math.cos(a), (r + .1) * math.sin(a)) for a in np.linspace(PI * .92, PI * .12, n)]
            for (a, b_), (c, d) in zip(A_, A_[1:]): C.quad(g, (a, b_, .1), (c, d, .1), (c, d, -.09), (a, b_, -.09), 'leather', 0, .2, 0, .5); C.quad(g, (a, b_ - .008, -.09), (c, d - .008, -.09), (c, d - .008, .1), (a, b_ - .008, .1), 'leather', 0, .2, 0, .5)
            if e > 0: C.tube(f, [(-.82, r, l[2]), (.82, r, l[2])], .032, 'iron', 6)
            S_ = [(l[0] - e * .24, r + .02 + .17 * math.sin(a), l[2] + .42 * math.cos(a)) for a in np.linspace(0, PI, 7)]; C.tube(f, S_, .016, 'iron', 4); C.tube(f, [(l[0] - e * .24, r + .02 - .05 * math.sin(a), l[2] + .42 * math.cos(a)) for a in np.linspace(0, PI, 5)], .016, 'iron', 4)
    C.tube(f, [(0, .5, 1.0), (0, .47, 0), (0, .5, -1.1)], .04, 'bare', 5)
    for e in (-1, 1): C.tube(f, [(e * .4, .66, -1.2), (e * .4, .66, -3.5)], .063, 'bare', 7, cap=True); C.tube(f, [(e * .4, .66, -3.34), (e * .4, .66, -3.56)], .07, 'brass', 7, cap=True); C.lathe(f.at(e * .4, .66, -2.6).turn('x', 90), [(.064, -.04), (.075, 0), (.064, .04)], 'leather', 7, v=(0, .5))
    rope(f, [(-.4, .6, -3.0), (-.2, .44, -3.02), (.1, .42, -3.0), (.4, .6, -3.0)], .013)
    if lit: g = f.at(.92, 1.665, -1.05); lamplet(g); C.tube(f, [(.78, 1.5, -1.05), (.92, 1.46, -1.05), (.92, 1.52, -1.05)], .014, 'brass', 5)
# ---------- 货运手推车 ----------
def cart(t):
    x, z, ry = t['a']; f = loc(x, z, ry); anchor_(x, z); P = parts(t); kind = R.choice(('tarp', 'tarp', 'sack', 'sack', 'crate', 'hay')); tag('P', '手推车'); tb = F(f.w((.15, 0, .35)), loc(0, 0, ry + .3).R)
    under(f, -.508, .508, .0, .5, -.86, .86); [C.box(f, e * .5 - .03, e * .5 + .03, 0, .5, zz - .04, zz + .04, 'bare', faces='flrb') for e in (-1, 1) for zz in (-.84, .84)]; [C.box(g, -hw, hw, .36, .47, .01, .035, 'bare', faces='fud') for g, hw in four(f, .5, .85)]
    under(f, -.71, .71, .49, .67, -1.16, 1.16, 'd', 'plank'); [C.box(g, -hw - .02, hw + .02, .485, .675, .0, .03, 'bare', faces='fudlr') for g, hw in four(f, .7, 1.15)]; [C.box(f, e * .72 - .02, e * .72 + .02, .49, .68, zz - .03, zz + .03, 'iron', faces='frlb') for e in (-1, 1) for zz in (-.7, .75)]
    S4 = four(f, .625, 1.0); top4 = four(tb, .4, .45)
    if kind in ('tarp', 'hay'):
        for g, hw in S4: C.quad(g, (-hw, .67, .008), (hw, .67, .008), (hw, 1.38, .008), (-hw, 1.38, .008), 'soot', 0, 2); planks(g, -hw - .04, hw + .04, .69, 1.3 if kind == 'hay' else 1.22, .012, 3, t=.022); [C.box(g, u - .03, u + .03, .5, 1.34, .034, .068, 'bare', faces='flru') for u in np.linspace(-hw + .06, hw - .06, 2 if hw < .8 else 3)]
        def h(X, Z):   # 盖住上面那只斜放的箱子
            l = (f.w((X, 0, Z)) - tb.o) @ tb.R.T; d = max(abs(l[0]) - .43, abs(l[2]) - .48); k = min(1, max(0, 1 - d / .3)); k = k * k * (3 - 2 * k); b = 1.425 + .02 * math.sin(X * 7 + Z * 3 + x) * math.cos(Z * 5 - X * 2); e = max(abs(X) / .68, abs(Z) / 1.05)
            if kind == 'hay': return max(b + .05, 1.77 * (k > .92)) + .05 * math.sin(X * 9 + z) * math.sin(Z * 8) + (.36 * k if k <= .92 else .02)
            return max(b, b + (1.765 - b) * k) - .02 * max(0, e - .9) * 10
        xs = np.linspace(-.67, .67, 14)
        if kind == 'tarp': C.terrain(f, xs, np.linspace(-1.04, 1.04, 17), h, 'tarp', None, .075)
        else:
            C.terrain(f, xs, np.linspace(-1.04, 1.04, 17), h, 'hay', .1299, .05); nm, va, vb = C.st('hay')
            for g, hw in S4:   # 草堆四边垂到车帮里
                X = np.linspace(-hw - .045, hw + .045, 13); T_ = [h(max(-.67, min(.67, w_[0])), max(-1.04, min(1.04, w_[2]))) for w_ in ((g.w((u, 0, .045)) - f.o) @ f.R.T for u in X)]
                for k in (0, 1): V = [(u, t_ + (1.27 - t_) * (k + m) / 2, .045 + .02 * math.sin((k + m) * 1.57) * (1 + math.sin(u * 13))) for m in (1, 0) for u, t_ in zip(X, T_)]; C.emit(WHERE[nm], g, V, [((u + 2 + k * .37) / 4, v_) for v_ in (va, vb) for u in X], [t_ for q in range(12) for t_ in ((q, q + 1, 14 + q), (q, 14 + q, 13 + q))], [(.2 * math.cos(u * 13), .5, 1) for _ in (0, 1) for u in X], face=(0, 0, 1))
        if kind == 'tarp':   # 四边垂下来，压绳
            for g, hw in S4:
                n = 9; X = np.linspace(-hw - .045, hw + .045, n); nm, va, vb = C.st('tarp'); T_ = [(u, 1.0 + .035 * math.sin(u * 8 + x) + .02 * math.sin(u * 19), .062 + .012 * math.sin(u * 11 + z)) for u in X]; tp = []
                for u in X: w_ = (g.w((u, 0, .045)) - f.o) @ f.R.T; tp.append((u, h(max(-.67, min(.67, w_[0])), max(-1.04, min(1.04, w_[2]))) , .045))
                C.emit(WHERE[nm], g, T_ + tp, [((u + 2) / 4, va + (vb - va) * k) for k in (1, .1) for u in X], [t_ for i in range(n - 1) for t_ in ((i, i + 1, n + i + 1), (i, n + i + 1, n + i))], [(0, .15, 1)] * n + [(0, .7, .7)] * n, face=(0, 0, 1))
            for zz in (-.62, .72): pr = [(-.72, .78, zz), (-.715, 1.02, zz), (-.69, 1.4, zz)] + [(u, h(u, zz) + .014, zz) for u in np.linspace(-.6, .6, 9)] + [(.69, 1.4, zz), (.715, 1.02, zz), (.72, .78, zz)]; rope(f, pr, .013)
            rope(f, [(.05, 1.0, 1.09), (.05, 1.38, 1.075)] + [(.05, h(.05, zz) + .016, zz) for zz in np.linspace(1.0, -1.0, 11)] + [(.05, 1.38, -1.075), (.05, 1.0, -1.09)], .013)
        else: [C.box(f.at(R.uniform(-.2, .3), 1.72, -.75).turn('y', 20).turn('z', 60), -.02, .02, -.6, .5, -.02, .02, 'bare', faces='fblr')]; [C.tube(f, [(R.uniform(-.68, .68), 1.45, zz), (R.uniform(-.75, .75), 1.3, zz + R.uniform(-.1, .1))], .004, 'hay', 3) for zz in np.linspace(-1, 1, 6)]
    elif kind == 'sack':
        for (g, hw), n in zip(S4, (2, 3, 2, 3)): sacks(g, -hw, hw, .67, 1.39, n, 2)
        sacks(f.at(0, 1.38, 0).turn('x', -90), -.625, .625, -1.0, 1.0, 2, 4); [sacks(g, -hw, hw, 1.4, 1.73, 1, 1) for g, hw in top4]; sacks(tb.at(0, 1.72, 0).turn('x', -90), -.4, .4, -.45, .45, 1, 2)
        for zz in (-.5,): rope(f, [(-.7, .66, zz), (-.735, 1.0, zz), (-.7, 1.4, zz), (-.35, 1.475, zz), (0, 1.46, zz), (.35, 1.475, zz), (.7, 1.4, zz), (.735, 1.0, zz), (.7, .66, zz)], .013)
    else:
        for (g, hw), n in zip(S4, (1, 2, 1, 2)): [C.card(g, -hw + 2 * hw * k / n + .004, .672, -hw + 2 * hw * (k + 1) / n - .004, 1.39, .035, 'crate', mir=k % 2 > 0) for k in range(n)]; C.box(g, -hw - .035, hw + .035, .67, 1.39, .0, .034, 'bare', faces='lr'); C.box(g, -.012, .012, .67, 1.39, .02, .04, 'soot', faces='f') if n > 1 else None
        C.quad(f, (-.66, 1.392, 1.035), (.66, 1.392, 1.035), (.66, 1.392, -1.035), (-.66, 1.392, -1.035), 'plank', 0, 1.3); [C.card(g, -hw - .03, 1.4, hw + .03, 1.745, .032, 'crate', crop=(0, 0, 1, .52)) for g, hw in top4]; g = tb; C.quad(g, (-.43, 1.745, .48), (.43, 1.745, .48), (.43, 1.745, -.48), (-.43, 1.745, -.48), 'plank', 0, .9); basket(f.at(-.32, 1.392, -.62), .24, .24, R.choice(('vegtray', 'fishtray'))); (R.random() < .6) and basket(f.at(.3, 1.392, -.68), .2, .2, 'vegtray'); rope(f, [(-.675, .8, -.3), (-.675, 1.41, -.3), (.675, 1.41, -.3), (.675, .8, -.3)], .012)
    for p in P:
        if p['s'] == 'cyl' and p['m'] == 'plank': o = np.array(p['p']); l = (o - f.o) @ f.R.T; wheel(F(o, f.R), p['d'][0], 1 if l[0] > 0 else -1, 10); (l[0] > 0) and C.tube(f, [(-.84, .5, l[2]), (.84, .5, l[2])], .034, 'iron', 6)
    for e in (-1, 1): C.tube(f, [(e * .5, .6, -1.1), (e * .5, .6, -2.05), (e * .5, .6, -2.37)], .052, 'bare', 7, cap=True); C.tube(f, [(e * .5, .6, -2.1), (e * .5, .6, -2.34)], .06, 'leather', 7, v=(0, .5), cap=True); C.box(f, e * .5 - .03, e * .5 + .03, .0, .56, -1.12, -1.06, 'bare', faces='flrb') if e > 0 else None
    if R.random() < .5: coil(f.at(.755, .95, -.5).side(1), .12, 3, .0) if kind != 'sack' else coil(f.at(-.76, .55, .4).side(-1), .11, 2, .0)
# ---------- 货摊 ----------
def stall(f, w, h, d, post, can, color, back, R, posth=2.45):
    """顾客站在局部 -z 一侧。can=(半宽, z0, z1, 棚底高)"""
    tag('P', '货摊'); g = f.turn('y', 180).at(0, 0, d / 2); hw = w / 2; cl = {0x7a3f38: 'canvas', 0x47586a: 'canvasB', 0x6a6a48: 'canvasG'}.get(color, 'tarp'); under(f, -hw - .006, hw + .006, 0, h - .01, -d / 2 - .006, d / 2 + .006, 'flrb')
    n = max(2, round((w) / .62)); planks(g, -hw, hw, .05, h - .04, .008, 5); [C.box(g, u - .045, u + .045, 0, h - .02, .012, .05, 'bare', faces='flr') for u in np.linspace(-hw + .03, hw - .03, 3)]
    for g2, h2 in (four(f, hw, d / 2)[k] for k in (0, 1, 3)): planks(g2, -h2, h2, .05, h - .04, .008, 4)
    [C.box(f, -hw - .06, hw + .06, h + .004, h + .042, -d / 2 - .07 + k * (d + .12) / 4 + .003, -d / 2 - .07 + (k + 1) * (d + .12) / 4 - .003, 'plank', faces='flrbud' if k in (0, 3) else 'lru', v=(0, .5) if k % 2 else (.5, 1)) for k in range(4)]
    if R.random() < .55:   # 台前挂布
        m = 17; X = np.linspace(-hw + .02, hw - .02, m); nm, va, vb = C.st(cl); z_ = lambda u, k: .07 + (.012 + .02 * k) * math.sin(u * 17 + w); V = [(u, y, z_(u, k)) for y, k in ((h - .0, 0), (h * .5, .6), (.14, 1)) for u in X]; C.emit(WHERE[nm], g, V, [((u + 2) / 4, va + (vb - va) * k) for k in (1, .5, 0) for u in X], [t for j in range(2) for i in range(m - 1) for t in (((j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1), ((j + 1) * m + i, j * m + i + 1, j * m + i))], [(-math.cos(u * 17 + w) * 17 * (.012 + .02 * k), 0, 1) for k in (0, .6, 1) for u in X], face=(0, 0, 1))
    for px, pz in post: q = f.at(px, 0, pz); C.box(q, -.072, .072, 0, posth, -.072, .072, 'bare', faces='flrb'); C.box(q, -.09, .09, 0, .12, -.09, .09, 'iron', faces='flrbu'); C.tube(q, [(0, posth - .5, 0), (-math.copysign(.45, px), posth - .04, 0)], .03, 'bare', 5)
    # 棚顶：木条之间下垂的粗布
    cw, z0, z1, y = can; nb = 4; ln = z1 - z0; H_ = lambda X, Z: y + .112 + .055 * abs(math.cos((X + cw) / (2 * cw) * math.pi * nb)) ** .7 - .02 * math.sin((Z - z0) / ln * math.pi) + .03 * (1 - ((Z - (z0 + z1) / 2) / (ln / 2)) ** 2); xs = np.linspace(-cw - .02, cw + .02, nb * 4 + 1); C.terrain(f, xs, np.linspace(z0 - .02, z1 + .02, 5), H_, cl, rep=ln + .05)
    C.quad(f, (-cw - .02, y - .008, z0 - .02), (cw + .02, y - .008, z0 - .02), (cw + .02, y - .008, z1 + .02), (-cw - .02, y - .008, z1 + .02), cl, 0, 2 * cw)
    for g2, h2 in four(f.at(0, 0, (z0 + z1) / 2), cw, ln / 2):
        m = max(4, round(2 * h2 / .28)); X = np.linspace(-h2 - .02, h2 + .02, m * 2 + 1); nm, va, vb = C.st(cl); tp = [(u, H_(*(lambda l: (max(-cw, min(cw, l[0])), max(z0, min(z1, l[2]))))((g2.w((u, 0, .02)) - f.o) @ f.R.T)), .02) for u in X]; bt = [(u, y - (.13 if i % 2 else .2) - .02 * math.sin(u * 5), .03 + .018 * math.sin(u * 13)) for i, u in enumerate(X)]; k = len(X); C.emit(WHERE[nm], g2, bt + tp, [((u + 3) / 4, v) for v in (va + .003, vb) for u in X], [t for i in range(k - 1) for t in ((i, i + 1, k + i + 1), (i, k + i + 1, k + i))], [(0, 0, 1)] * k + [(0, .5, .8)] * k, face=(0, 0, 1))
    C.tube(f, [(-cw + .1, y - .07, z0 + .35), (cw - .1, y - .07, z0 + .35)], .018, 'iron', 5)
    kind = R.choice(('fish', 'fish', 'veg', 'veg', 'jar')); tag('P', '摊上货物'); top = g.at(0, h + .045, -.12)
    if kind == 'fish': [tray(top.at(u, 0, 0), .86, .58, 'fishtray') for u in (-hw + .5, hw - .5)]; [C.card(f.turn('y', 180).at(0, 0, -z0 - .35), u - .34, y - .6, u + .34, y - .07, 0, 'fishline') for u in (-cw * .55, cw * .45)]
    elif kind == 'veg': tray(top.at(-hw + .5, 0, 0), .86, .58, 'vegtray'); basket(f.at(hw - .32, h + .044, .0), .21, .22); basket(f.at(hw - .8, h + .044, -.12), .18, .18)
    else: [C.lathe(f.at(u, h + .044, R.uniform(-.15, .15)), [(.06, 0), (.075, .05), (.075, .16), (.03, .2), (.034, .24), (0, .245)], R.choice(('clay', 'copper', 'glass', 'green')), 9) for u in (-hw + .25, -hw + .45, -hw + .62, hw - .5, hw - .25)]
    if R.random() < .5: scales(f.at(-hw + (1.12 if kind == 'fish' else 1.03), h + .044, .12))
    if R.random() < .6: q = g.at(R.choice((-1, 1)) * (hw - .5), .18, .055); C.card(q.turn('x', 4), -.29, 0, .29, .7, .02, 'board'); C.box(q.turn('x', 4), -.29, .29, 0, .7, 0, .019, 'bare', faces='lru')
    if back:   # 后墙：z .89~1.01，高 2
        for sd, g2 in ((0, f.at(0, 0, 1.01)), (1, f.at(0, 0, .89).turn('y', 180))): C.quad(g2, (-hw, 0, .006), (hw, 0, .006), (hw, 2, .006), (-hw, 2, .006), 'soot', 0, 3); planks(g2, -hw, hw, .02, 2.0, .008, 9); [C.box(g2, u - .04, u + .04, 0, 2.03, .02, .055, 'bare', faces='flr') for u in (-hw + .04, 0, hw - .04)]
        C.box(f, -hw - .04, hw + .04, 2.0, 2.05, .86, 1.04, 'bare', faces='flrbu'); [C.box(f, e * hw - .02 * (e < 0), e * hw + .02 * (e > 0), 0, 2, .88, 1.02, 'bare', faces='lr') for e in (-1, 1)]; [C.tube(f, [(e * (hw - .08), 1.95, .95), (e * (hw - .08), y, .95)], .04, 'bare', 5) for e in (-1, 1)]
        g2 = f.at(0, 0, .89).turn('y', 180); C.card(g2, -1.3, 1.08, -.1, 1.84, .075, 'jars'); C.box(g2, -1.3, -.1, 1.08, 1.84, 0, .074, 'bare', faces='lrud'); [C.lathe(g2.at(.25 + k * .3, 1.62, .06).turn('x', 90), [(.012, -.03), (.012, .05), (.02, .055), (0, .06)], 'iron', 5) for k in range(4)]; coil(g2.at(.55, 1.45, .05), .1, 2); C.tube(g2, [(.85, 1.6, .09), (.85, 1.2, .08)], .02, 'bare', 5); C.lathe(g2.at(.25, 1.36, .13), [(.07, 0), (.09, .16), (.092, .17)], 'copper', 9); C.tube(g2, [(.16, 1.52, .13), (.25, 1.61, .11), (.34, 1.52, .13)], .006, 'iron', 3)
        if R.random() < .5: g3 = f.at(0, 0, 1.01); [C.card(g3.at(u, 1.1 + R.uniform(-.1, .1), .062).turn('z', R.uniform(-4, 4)), -.22, 0, .22, .6, 0, f'post{R.randint(1, 4)}') for u in R.sample((-1.0, -.5, .5, 1.0), 2)]
# ---------- 广告柱、纪念碑、货堆、矮墙 ----------
def column(t):
    x, z = t['a']; f = loc(x, z); anchor_(x, z); tag('P', '广告柱'); C.lathe(f, [(.84, 0), (.84, .1), (.8, .14), (.8, .38), (.83, .42), (.83, .47), (.7, .5)], 'smooth', 20); C.lathe(f, [(.71, .46), (.71, .56), (.695, .6)], 'green', 20); C.lathe(f, [(.695, .58), (.695, 2.6)], 'green', 20, v=(0, 1)); C.lathe(f, [(.7, 2.58), (.72, 2.62), (.72, 2.72), (.8, 2.75), (.92, 2.77), (.93, 2.9), (.86, 2.93), (.67, 2.99), (.66, 3.17), (.6, 3.2), (.42, 3.24), (.41, 3.42), (.36, 3.45), (.16, 3.48), (.13, 3.62), (.16, 3.7), (.12, 3.8), (.0, 3.95)], 'green_m', 20)
    [C.card(f.turn('y', k * 45), -.36, 2.88, .36, 3.12, .86, 'crest', crop=(0, 0, .5, .95)) for k in range(8)]; [C.box(f.turn('y', k * 45), -.03, .03, .6, 2.6, .69, .715, 'brass', faces='flr') for k in range(0, 8)]
    for k in range(8):
        for y in (R.uniform(.68, .85), R.uniform(1.5, 1.75)):
            if R.random() < .15: continue
            g = f.turn('y', k * 45 + 22.5 + R.uniform(-5, 5)).at(0, y, 0).turn('z', R.uniform(-3, 3)); r = RECT[f'post{R.randint(1, 4)}']; w, h = .52, .72; n = 3; V = [(.7 * math.sin(a), yy, .7 * math.cos(a) + .004) for yy in (0, h) for a in np.linspace(-w / 1.4, w / 1.4, n + 1)]; C.emit(3, g, V, [(r[0] + (r[2] - r[0]) * i / n, r[1 + 2 * j]) for j in (0, 1) for i in range(n + 1)], [t_ for i in range(n) for t_ in ((i, i + 1, n + 2 + i), (i, n + 2 + i, n + 1 + i))], [(p[0], 0, p[2]) for p in V])
def monument(t):
    x, z = t['a']; f = loc(x, z); anchor_(x, z); tag('P', '纪念碑')
    for g, hw in four(f, 1.15, 1.15): C.mold(g, [(0, .06), 'ash', (.16, .065), 'smooth', (.18, .02), 'smooth', (.33, .025), 'smooth', (.36, .0), 'smooth', (.362, -.4)], -hw, hw, 1, 1)
    for g, hw in four(f, .7, .7): C.mold(g, [(.35, .3), 'smooth', (.42, .29), 'mould', (.55, .06), 'smooth', (.58, .008)], -hw, hw, 1, 1); C.card(g, -.62, .58, .62, 1.66, .03, 'relief'); C.frame(g, -.71, .56, .71, 1.7, [(0, 0), 'smooth', (0, .05), 'mould', (.09, .06), 'smooth', (.1, .03)]); C.mold(g, [(1.62, .02), 'smooth', (1.66, .06), 'egg', (1.84, .1), 'smooth', (1.85, .16), 'mould', (2.02, .19), 'smooth', (2.055, .1), 'smooth', (2.06, -.4)], -hw, hw, 1, 1)
    [C.lathe(f.at(ex * 1.0, .36, ez * 1.0), [(.05, 0), (.05, .06), (.03, .1), (.03, .38), (.055, .4), (0, .5)], 'iron', 7) for ex in (-1, 1) for ez in (-1, 1)]; [C.tube(g, [(-1.0, .72, -.15), (-.5, .58, -.15), (0, .54, -.15), (.5, .58, -.15), (1.0, .72, -.15)], .014, 'iron', 4) for g, _ in four(f, 1.15, 1.15)]
def cargo(t):
    x, z, ry = t['a']; f = loc(x, z, ry); anchor_(x, z); P = parts(t); H = P[0]['d'][1]; iron = R.random() < .4; tag('P', '码头货堆'); hx, hz = 1.05, 1.65
    if iron:   # 铆接铁箱
        for g, hw in four(f, hx, hz): n = 2 if hw > 1.2 else 1; [C.card(g, -hw - .05 + (2 * hw + .1) * k / n, .1 + (H - .06) * j / 2, -hw - .05 + (2 * hw + .1) * (k + 1) / n, .1 + (H - .06) * (j + 1) / 2, .06, 'ironbox', mir=(k + j) % 2 > 0) for k in range(n) for j in (0, 1)]; C.box(g, -hw - .065, hw + .065, 0, .12, 0, .07, 'plate', 'iron', faces='flr')
        C.quad(f, (-hx - .06, H + .045, hz + .06), (hx + .06, H + .045, hz + .06), (hx + .06, H + .045, -hz - .06), (-hx - .06, H + .045, -hz - .06), 'plate', 0, 2.1); C.mold4(f, hx, hz, [(H - .02, .06), 'rust', (H - .02, .085), 'rust', (H + .07, .085), 'rust', (H + .07, -.04)])
    else:
        for g, hw in four(f, hx, hz):
            C.quad(g, (-hw, 0, .006), (hw, 0, .006), (hw, H, .006), (-hw, H, .006), 'soot', 0, 2); planks(g, -hw - .02, hw + .02, .06, H, .008, 8); [C.box(g, u - .06, u + .06, 0, H + .02, .03, .062, 'bare', faces='flr') for u in ((-hw + .04, hw - .04) if hw < 1.2 else (-hw + .04, -.6, .6, hw - .04))]
            if hw < 1.2: C.box(g.at(0, H / 2).turn('z', math.degrees(math.atan2(H, 2 * hw)) * .9), -hw * 1.15, hw * 1.15, -.06, .06, .026, .056, 'bare', faces='fud')
        [C.box(f, -hx - .02, hx + .02, H + .004, H + .03, -hz - .02 + k * .555, -hz + .52 + k * .555, 'plank', faces='flrbu', v=(0, .5)) for k in range(6)]
        for dz in (-1.2, 0, 1.2): [C.box(f.at(e * 1.09, 0, dz).side(e), -.075, .075, 0, H + .045, 0, .012, 'rust', faces='flr') for e in (-1, 1)]; C.box(f, -1.1, 1.1, H + .03, H + .046, dz - .075, dz + .075, 'rust', faces='fbu')
    q = R.random()
    if q < .45: coil(f.at(R.uniform(-.4, .4), H + .09, R.uniform(-1, 1)).turn('x', -90), .3, 4, 0); 
    elif q < .8: C.terrain(f.at(0, 0, .5), np.linspace(-.8, .8, 9), np.linspace(-.7, .7, 5), lambda X, Z: H + .07 + max(0, .3 - .38 * abs(X) ** 2 - .4 * Z * Z) + .02 * math.sin(X * 9 + Z * 7), 'tarp')
def lowwall(t):
    x, z, ry, *o = t['a']; L = o[0] if o else 3.2; f = loc(x, z, ry); anchor_(x, z); brick = parts(t)[0]['m'] == 'brick'; tag('P', '矮石墙'); u = -L / 2 + .25
    while u < L / 2 - .26:   # 压顶石：一块块的，略有错位
        w = min(R.uniform(.5, .78), L / 2 - .25 - u); w = L / 2 - .25 - u if L / 2 - .25 - u - w < .25 else w; g = f.at(u + w / 2, 0, R.uniform(-.008, .008)).turn('y', R.uniform(-1.0, 1.0)); y = R.uniform(-.005, .008)
        for s in (0, 180): q = g.turn('y', s); C.mold(q, [(1.045, .2), 'smooth', (1.045, .325), ('smooth', .0, .5), (1.14 + y, .325), ('smooth', .5, .7), (1.2 + y, .29), 'smooth', (1.225 + y, 0)], -w / 2 + .004, w / 2 - .004, caps='lr')
        u += w
    for g, hw in ((f.at(0, 0, .21), L / 2 - .25), (f.at(0, 0, -.21).turn('y', 180), L / 2 - .25)):
        C.mold(g, [(0, .06), 'ash', (.2, .065), 'smooth', (.25, .012)], -hw, hw)
        if R.random() < .8: k = R.uniform(-hw, hw - 1.2); C.card(g, k, .0, k + 1.2, R.uniform(.12, .3), .075, 'moss', crop=(R.random() * .4, 0, .6 + R.random() * .4, 1), z1=.03)
        if R.random() < .35: k = R.uniform(-hw, hw - .9); C.card(g, k, .1, k + .9, 1.15, .03, 'ivy2', z1=.13)
        if brick:   # 缺角处露出来的砖
            for _ in range(3): k = R.uniform(-hw, hw - .3); yy = .3 + .075 * R.randint(0, 9); C.box(g, k, k + .22, yy + .006, yy + .07, 0, R.uniform(.015, .035), 'brick', faces='flrud', v=(0, .125))
    for e in (-1, 1):
        p = f.at(e * L / 2)
        for g, hw in four(p, .25, .3): C.ash(g, -hw - .03, hw + .03, .2, 1.3, 0, .03, 'f', 'ash', .37); C.mold(g, [(0, .075), 'smooth', (.17, .08), 'smooth', (.22, .03)], -hw, hw, 1, 1); C.mold(g, [(1.26, .03), 'smooth', (1.27, .08), 'smooth', (1.37, .085), 'smooth', (1.4, .06), 'smooth', (1.5, -hw)], -hw, hw, 1, 1)
# ---------- 喷泉 ----------
def fountain(cx, cz):
    f = loc(cx, cz); anchor_(cx, cz); tag('P', '喷泉'); n = 32; C.lathe(f, [(2.88, 0), (2.88, .1), (2.82, .15), (2.82, .5), (2.87, .54), (2.88, .62)], 'smooth', n); C.lathe(f, [(2.88, .62), (2.9, .7), (2.86, .77), (2.6, .79), (2.42, .775), (2.38, .72)], 'mould', n)
    for k in range(16): g = f.turn('y', k * 22.5); C.box(g, -.1, .1, .1, .62, 2.76, 2.88, 'smooth', faces='flr'); q = f.turn('y', k * 22.5 + 11.25); C.lathe(q.at(0, .33, 2.8).turn('x', 90), [(.16, 0), (.16, .05), (.12, .03), (.07, .065), (0, .07)], 'smooth', 10)
    C.lathe(f, [(.75, .68), (.75, .84), (.6, .9), (.545, .98), (.53, 1.5), (.56, 1.95), (.6, 2.02), (.55, 2.1), (.62, 2.25), (.98, 2.42), (1.05, 2.5), (1.03, 2.56), (.9, 2.55), (.3, 2.5)], 'smooth', 18); C.lathe(f, [(.3, 2.48), (.2, 2.6), (.16, 2.9), (.24, 3.0), (.14, 3.1), (.2, 3.25), (0, 3.42)], 'mould', 10)
    for k in range(6): a0 = k * PI / 3; C.tube(f, [((.57 + .05 * math.sin(t * 9) + (.32 * t ** 4)) * math.cos(a0 + 2.4 * t), .8 + 1.55 * t, (.57 + .05 * math.sin(t * 9) + (.32 * t ** 4)) * math.sin(a0 + 2.4 * t), 1.25 - .75 * t) for t in np.linspace(0, 1, 15)], .085, 'smooth', 7, cap=True)
    [C.lathe(f.turn('y', k * 90 + 45).at(0, 2.42, .98).turn('x', 90), [(.06, -.05), (.05, .08), (.065, .1), (.03, .1)], 'brass', 8) for k in range(4)]
# ---------- 枯树 ----------
def trees():
    s = [7]
    def rnd(): s[0] = s[0] * 16807 % 2147483647; return s[0] / 2147483647
    nz = lambda v: v / np.linalg.norm(v); out = []
    def grow(p, d, L, r, dep, seg_):
        a = p
        for i in range(2): b = a + d * L / 2; seg_.append((dep, a, b, r * (1 - i * .16), r * (.84 - i * .16))); a = b; v = np.array((rnd() - .5, rnd() * .25 - .08, rnd() - .5)); d = nz(d + v * .6)
        if dep <= 0: return
        for _ in range(3 if dep > 2 else 2): side = nz(np.array((rnd() - .5, rnd() * .5 - .1, rnd() - .5))); dd = nz(d + side * .95); ll = L * (.62 + rnd() * .2); grow(a, dd, ll, r * .62, dep - 1, seg_)
    for t in D['trees']: d = np.array(((rnd() - .5) * .25, 1, 0)); d[2] = (rnd() - .5) * .25; g = []; grow(np.array((t['x'], -.1, t['z'])), nz(d), 2.3 * t['s'], .24 * t['s'], 4, g); out.append((t, g))
    f = F((0, 0, 0), np.eye(3))
    for t, g in out:
        anchor_(t['x'], t['z']); tag('P', '枯树'); r0 = .24 * t['s']; tr = [q for q in g if q[0] == 4]; ph = R.random() * 9
        def limb(sg, n, k, amp):   # 粗糙的树干：同一段折线上加密，半径带起伏
            pts = [(sg[0][1], sg[0][3])]; [pts.append((a + (b - a) * j / k, ra + (rb - ra) * j / k)) for _, a, b, ra, rb in sg for j in range(1, k + 1)]; m = len(pts); V, U, u, I = [], [], 0, []; up = np.array((1., 0, 0)); nm, va, vb = C.st('bark')
            for i, (p, r) in enumerate(pts):
                d = nz(pts[min(i + 1, m - 1)][0] - pts[max(i - 1, 0)][0]); up = nz(up - d * (up @ d)); w = np.cross(d, up); u += np.linalg.norm(p - pts[i - 1][0]) if i else 0; fl = 1 + (.55 * max(0, 1 - i / 2.2) ** 1.6 if sg[0][0] == 4 else 0)
                for j in range(n + 1): a = j / n * 2 * PI; rr = r * 1.1 * fl + .014 + amp * r * (math.sin(a * 3 + ph + i * .4) * .5 + math.sin(a * 5 - i * .9 + ph) * .3 + .4 * (fl - 1) * math.cos(a * 5 + ph)); V.append(p + (up * math.cos(a) + w * math.sin(a)) * rr); U.append(((u + ph) / 4, va + (vb - va) * j / n * (1 if r > .12 else .6)))
            I = [q for i in range(m - 1) for j in range(n) for q in ((i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1), (i * (n + 1) + j, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j))]; V = np.array(V); Nn = np.zeros_like(V); T = np.array(I); fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); [np.add.at(Nn, T[:, q], fn) for q in range(3)]
            for i in range(m): Nn[i * (n + 1)] = Nn[i * (n + 1) + n] = Nn[i * (n + 1)] + Nn[i * (n + 1) + n]
            C.emit(WHERE['bark'], f, V, U, I, Nn)
        limb(tr, 12, 5, .12); b3 = [q for q in g if q[0] == 3]; [limb(b3[i:i + 2], 8, 2, .1) for i in range(0, len(b3), 2)]; b2 = [q for q in g if q[0] == 2]; [limb(b2[i:i + 2], 5, 1, .06) for i in range(0, len(b2), 2)]
        c = F((t['x'], 0, t['z']), np.eye(3))
        for k in range(5): a = ph + k * 1.2566 + R.uniform(-.2, .2); q = c.turn('y', math.degrees(a)); l = R.uniform(.45, .75) * (r0 / .3); b_ = R.uniform(-.25, .25); C.tube(q, [(0, .5, r0 * .85, .6), (b_ * .1, .24, r0 * 1.45, 1), (b_ * .4, .07, r0 * 1.9 + l * .3, .85), (b_, .0, r0 * 1.9 + l * .75, .55), (b_ * 1.6, -.06, r0 * 1.9 + l * 1.15, .3)], r0 * .42, 'bark', 7, v=(0, .5))
        for _ in range(3): y = R.uniform(.7, 2.0); (lambda q: C.lathe(q, [(r0 * .42, -.05), (r0 * .4, .03), (r0 * .24, .07), (r0 * .16, .03), (0, .02)], 'bark', 9, v=(.1, .5)))(F(tr[0][1] + (tr[0][2] - tr[0][1]) * min(.95, y / 1.4 / t['s']), np.eye(3)).turn('y', R.uniform(0, 360)).at(0, 0, r0 * 1.0).turn('x', 90))
# ---------- 墓碑 ----------
def graves():
    t = TH['graveyard'][0]
    for p in parts(t):
        if p['s'] != 'box' or p['d'][0] != .95 or p['d'][2] != .24: continue
        x, cy, z = p['p']; ry = 2 * math.atan2(p['q'][1], p['q'][3]); top = cy + p['d'][1] / 2; f = loc(x, z, ry); anchor_(x, z); tag('P', '墓碑'); k = R.choice((1, 2)); H = top + .05
        for g in (f.at(0, 0, .12), f.at(0, 0, -.12).turn('y', 180)): C.box(g, -.49, .49, 0, H, .002, .02, 'smooth', faces='fu'); C.card(g, -.485, .02, .485, H * .985, .026, f'grave{k}')
        C.box(f, -.5, .5, 0, H, -.14, .14, 'smooth', faces='lru'); C.mold4(f, .475, .12, [(0, .1), 'smooth', (.14, .105), 'smooth', (.17, .03)]); C.mold4(f, .475, .12, [(H - .1, .02), 'smooth', (H - .09, .055), 'smooth', (H, .06), 'smooth', (H + .035, .02)])
        if R.random() < .5: C.card(f, -.55, .0, .55, R.uniform(.2, .32), .235, 'moss', crop=(R.random() * .4, 0, .95, 1), z1=.16)
        if R.random() < .25: C.card(f, -.5, .1, .4, 1.0, .165, R.choice(('ivy2', 'vine')))
# ---------- 教堂里：长椅、祭坛、柱础柱头、巨石 ----------
def church():
    t = TH['cathedral'][0]; X, Z = 0, -60
    for s in (-1, 1):
        for i in range(4):
            z = Z + 2 + i * 2.7; f = loc(X + s * 3.6, z); anchor_(X + s * 3.6, z); tag('P', '教堂长椅'); bk = f.at(0, 0, .345)
            for e in (-1, 1):   # 端板按轮廓裁出卷头
                ol = [(-.31, 0), (.31, 0), (.31, .69), (.285, .8), (.14, .89), (.075, .98), (.1, 1.06), (0, 1.115), (-.1, 1.06), (-.075, .98), (-.14, .89), (-.285, .8), (-.31, .69)]; r = RECT['pewend']; g = f.at(e * 1.86, 0, -.005)
                for q, o in ((g.side(e), .068), (g.side(-e), .062)): C.emit(4, q, [(x_, y_, o) for x_, y_ in ol] + [(0, .6, o)], [(r[0] + (r[2] - r[0]) * (.5 + x_ / .62), r[1] + (r[3] - r[1]) * y_ / 1.12) for x_, y_ in ol + [(0, .6)]], [(13, a, (a + 1) % 13) for a in range(13)], [(0, 0, 1)] * 14)
                q = g.side(1); [C.quad(q, (*ol[a], .068), (*ol[a], -.068), (*ol[(a + 1) % 13], -.068), (*ol[(a + 1) % 13], .068), 'oak', 0, .14) for a in range(1, 13)]
            C.box(f, -1.8, 1.8, .345, .47, -.31, .28, 'oak', faces='bud'); C.box(f, -1.8, 1.8, .15, .345, -.2, -.17, 'oak', faces='fb')
            for g in (bk, f.at(0, 0, .255).turn('y', 180)): y0 = .47 if g is not bk else .02; C.quad(g, (-1.9, y0, .012), (1.9, y0, .012), (1.9, .92, .012), (-1.9, .92, .012), 'oakpan', 0, 4.0); C.mold(g, [(.9, .01), 'oak_m', (1.03, .035), 'oak', (1.05, -.05)], -1.93, 1.93, caps='lr', cap='oak')
            C.box(bk, -1.85, 1.85, .72, .745, .012, .08, 'oak', faces='fudlr'); C.box(bk, -1.85, 1.85, 0, .08, .0, .03, 'oak', faces='fu')
    f = loc(X, Z - 13); anchor_(X, Z - 13); tag('P', '祭坛')
    for g, hw in four(f, 1.7, .7):
        if hw > 1: C.card(g, -1.74, .3, 1.74, 1.38, .035, 'altar')
        else: C.card(g, -.74, .3, .74, 1.38, .035, 'altar', crop=(.29, 0, .71, 1))
        C.mold(g, [(.3, .035), 'soot', (.3, .07), 'soot', (.36, .072), 'soot', (.4, .035)], -hw, hw, 1, 1); C.mold(g, [(1.33, .035), 'soot', (1.34, .075), 'soot', (1.42, .08), 'soot', (1.425, -.4)], -hw, hw, 1, 1)
    for a, b_ in ((-1.62, -.62), (.62, 1.62)):   # 祭坛布分两幅，露出中间的浮雕
        C.quad(f, (a, 1.432, .79), (b_, 1.432, .79), (b_, 1.432, -.79), (a, 1.432, -.79), 'canvas', .27, .34); C.card(f, a, 1.0, b_, 1.434, .8, 'altcloth', crop=(.083, 0, .583, 1)); C.card(f.turn('y', 180), -b_, 1.0, -a, 1.434, .8, 'altcloth', crop=(.083, 0, .583, 1))
    for g, hw in four(loc(X, Z - 11.5), 5, 3): C.mold(g, [(0, .05), 'smooth', (.22, .055), 'mould', (.31, .075), 'smooth', (.315, -.25)], -hw, hw, 1, 1)
    m = loc(X, Z - 14.4); anchor_(X, Z - 14.4); tag('P', '巨石'); n = 13; pr = [(.98, .3), (.97, .9), (.95, 1.7), (.98, 2.5), (.94, 3.3), (.96, 4.1), (.93, 4.9), (.95, 5.6), (.72, 5.95), (.3, 6.12)]; nm, va, vb = C.st('soot'); V, U = [], []
    for i, (r, y) in enumerate(pr):
        for k in range(n + 1): a = k / n * 2 * PI; rr = r + .035 * math.sin(a * 4 + i * 1.3) * (r > .9) + .02 * math.sin(a * 7 - i * 2) * (r > .9); V.append((rr * math.sin(a), y, rr * math.cos(a))); U.append((.1 + k * .07, va + (vb - va) * (.1 + .8 * (i % 2))))
    C.emit(0, m, V, U, [t_ for i in range(len(pr) - 1) for k in range(n) for t_ in ((i * (n + 1) + k, i * (n + 1) + k + 1, (i + 1) * (n + 1) + k + 1), (i * (n + 1) + k, (i + 1) * (n + 1) + k + 1, (i + 1) * (n + 1) + k))])
    for k in range(8):   # 八个刻面，隔一面有符文，其余取石板的空白边
        g = m.turn('y', k * 45)
        for j, (y0, y1) in enumerate(((.3, 2.05), (2.05, 3.8), (3.8, 5.55))):
            rr = RECT[f'rune{1 + (k // 2 + j) % 2}']; u0, u1 = (.03, .97) if k % 2 == 0 else (.03, .2); V = [(1.035 * math.sin(b), y, 1.035 * math.cos(b)) for y in (y0, y1) for b in (-PI / 8, 0, PI / 8)]; C.emit(4, g, V, [(rr[0] + (rr[2] - rr[0]) * (u0 + (u1 - u0) * i / 2), rr[1] + (rr[3] - rr[1]) * (.02 + .96 * j_)) for j_ in (0, 1) for i in range(3)], [(0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4)], [(p[0], 0, p[2]) for p in V])
    for s in (-1, 1):
        for i in range(5):
            z = Z - 12 + i * 6; f = loc(X + s * 7, z); anchor_(X + s * 7, z); tag('P', '柱础柱头')
            for g, hw in four(f, 1.0, 1.0): C.mold(g, [(0, .06), 'smooth', (.2, .065), 'mould', (.32, .02), 'smooth', (.5, .02), 'smooth', (.52, .05), 'smooth', (.6, .055), 'smooth', (.61, -.3)], -hw, hw, 1, 1)
            tag('M', '柱头'); 
            for g, hw in four(f, 1.05, 1.05): C.mold(g, [(12.58, -.3), 'smooth', (12.58, .03), 'smooth', (12.68, .04), 'smooth', (12.7, .02), 'egg', (13.2, .035), 'smooth', (13.22, .06), 'mould', (13.6, .075), 'smooth', (14.0, .08)], -hw, hw, 1, 1); [C.card(g, u - .17, 12.72, u + .17, 13.2, .055, 'leaf') for u in (-.7, 0, .7)]
# ---------- 工厂里：锅炉、蒸汽机座 ----------
def machines():
    for (cx, cz, gas) in ((100, -100, True), (100, -60, False)):
        z0 = cz + (6 if gas else 0)
        for x in (-9, 1):
            f = loc(cx + x, z0 - 3); anchor_(cx + x, z0 - 3); tag('P', '锅炉'); [C.lathe(f, [(1.735, .4 + k * 1.05), (1.74, .4 + (k + 1) * 1.05)], 'plate', 22, us=.75) for k in range(3)]; C.lathe(f, [(1.78, 0), (1.78, .34), (1.735, .4)], 'brick', 22, us=1); [C.lathe(f, [(1.735, y - .06), (1.775, y - .05), (1.775, y + .05), (1.735, y + .06)], 'iron', 22) for y in (.42, 1.45, 2.5, 3.52)]; C.lathe(f, [(1.76, 3.55), (1.74, 3.64), (1.5, 3.72), (1.24, 3.75)], 'plate', 22, us=.6); C.lathe(f, [(1.23, 3.7), (1.23, 4.36), (1.27, 4.38), (1.25, 4.46), (.6, 4.52), (0, 4.54)], 'rust', 18)
            g = f.at(0, 0, 1.7); C.box(g, -.56, .56, .42, 1.62, -.35, .05, 'plate', 'iron', faces='flrud'); C.frame(g, -.58, .56, .58, 1.5, [(0, .05), 'iron', (0, .1), 'iron', (.12, .11), 'iron', (.13, .02)]); C.card(g, -.44, .62, .44, 1.44, .07, 'firedoor')
            disc(f.turn('y', 40).at(0, 2.0, 1.72), .3, .045, 'manhole', 16); q = f.turn('y', -34).at(0, 1.75, 1.76); disc(q, .13, .05, 'gauge', 16); C.lathe(q.turn('x', 90), [(.13, -.03), (.14, .03), (.128, .05)], 'brass', 16); C.tube(f, [(0, 4.5, 0), (0, 5.3, 0), (0, 5.6, -.3), (0, 5.6, -1.8), (0, 5.9, -2.2), (0, 6.9, -2.2)], .2, 'copper', 10); [C.lathe(f.at(0, y, 0), [(.2, -.04), (.28, -.035), (.28, .035), (.2, .04)], 'brass', 12) for y in (4.65, 5.25)]; C.tube(f, [(1.3, 3.6, .9), (1.45, 4.0, 1.0), (1.45, 4.4, 1.0)], .05, 'brass', 7, cap=True)
        f = loc(cx - 4, z0 + 4); anchor_(cx - 4, z0 + 4); tag('P', '蒸汽机座')
        for g, hw in four(f, 2.5, 1.0): n = 3 if hw > 2 else 1; [C.card(g, -hw - .03 + (2 * hw + .06) * k / n, .1, -hw - .03 + (2 * hw + .06) * (k + 1) / n, 1.12, .04, 'ironbox') for k in range(n)]; C.mold(g, [(0, .08), 'iron', (.1, .08), 'iron', (.12, .04)], -hw, hw, 1, 1); C.mold(g, [(1.06, .04), 'brass', (1.07, .07), 'brass', (1.13, .075), 'plate', (1.135, -.98)], -hw, hw, 1, 1)
        c = f.at(-1.3, 1.62, 0).turn('z', 90); C.lathe(c, [(.4, -.94), (.46, -.9), (.46, -.8), (.4, -.78), (.4, .78), (.46, .8), (.46, .9), (.4, .94)], 'copper', 18); [disc(f.at(-1.3 + e_ * .94, 1.62, 0).side(e_), .43, .012, 'manhole', 18) for e_ in (-1, 1)]; [C.box(f, u - .08, u + .08, 1.13, 1.5, -.4, .4, 'iron', faces='flrb') for u in (-1.95, -.65)]; C.tube(f, [(-.36, 1.62, 0), (.9, 1.62, 0)], .05, 'brass', 8); w_ = f.at(1.6, 1.75, .35); C.lathe(w_.turn('x', 90), [(.62, -.07), (.7, -.07), (.7, .07), (.62, .07), (.62, -.07)], 'iron', 22); [C.box(w_.turn('z', k * 60), -.035, .035, .06, .64, -.03, .03, 'iron', faces='fblr') for k in range(6)]; C.lathe(w_.turn('x', 90), [(0, -.12), (.1, -.12), (.1, .12), (0, .12)], 'brass', 10); C.tube(f, [(1.6, 1.75, .3), (1.6, 1.75, -.5)], .06, 'iron', 8, cap=True); [C.box(f, 1.52, 1.68, 1.13, 1.8, u - .06, u + .06, 'iron', faces='fblru') for u in (.1, -.42)]; C.tube(f, [(.9, 1.62, 0), (1.42, 1.98, 0)], .035, 'iron', 6)
# ---------- 庄园室内：木隔墙、长桌、书桌 ----------
def manor_in(cx, cz):
    H = 4.6
    for x, z, hx, hz in ((cx - 5, cz - 5.5, .15, 5), (cx + 5, cz + 5, .15, 4.5), (cx + 9.6, cz - 1.5, 3.8, .15)):
        f = loc(x, z); anchor_(x, z); tag('P', '木隔墙')
        for g, hw in four(f, hx, hz):
            if hw < .5: C.box(g, -hw - .05, hw + .05, 0, H - .3, 0, .05, 'oak', faces='flr'); C.box(g, -hw - .07, hw + .07, 0, .3, 0, .08, 'oak', faces='flru'); continue
            m = math.ceil(hw * 2 / 4) ; [C.quad(g, (-hw, a, .022), (hw, a, .022), (hw, b, .022), (-hw, b, .022), 'oakpan', 0, round(4 * hw) / 2) for a, b in ((.2, .98), (1.08, 2.06), (2.06, 3.04))]; C.mold(g, [(0, .045), 'oak', (.17, .05), 'oak_m', (.24, .022)], -hw, hw); C.mold(g, [(.96, .022), 'oak_m', (1.04, .06), 'oak', (1.09, .06), 'oak', (1.1, .022)], -hw, hw); C.mold(g, [(3.02, .022), 'oak_m', (3.12, .07), 'oak', (3.2, .075), 'oak', (3.21, .0)], -hw, hw); C.mold(g, [(4.2, .0), 'oak', (4.24, .03), 'oak_m', (4.4, .12), 'oak', (4.6, .14)], -hw, hw)
    f = loc(cx - 7.5, cz + 4.6); anchor_(cx - 7.5, cz + 4.6); tag('P', '长桌'); C.box(f, -2.74, 2.74, .845, .862, -.79, .79, 'oak', faces='u'); C.mold4(f, 2.7, .75, [(.7, .0), 'oak', (.7, .03), 'oak_m', (.86, .06), 'oak', (.863, -.05)]); [C.box(g, -hw + .2, hw - .2, .58, .72, -.18, -.15, 'oak', faces='f') for g, hw in four(f, 2.7, .75)]
    for lx, lz in ((-9.8, 4.1), (-9.8, 5.1), (-5.2, 4.1), (-5.2, 5.1)): C.lathe(loc(cx + lx, cz + lz), [(.125, 0), (.14, .08), (.12, .12), (.12, .2), (.15, .32), (.165, .42), (.13, .52), (.12, .56), (.145, .6), (.145, .72)], 'oak', 10)
    bk_ = next(p for p in D['parts'] if p['m'] == 'brick' and p['d'] == [2.1, 2.7, .8] and abs(p['p'][0] - cx) < 12 and abs(p['p'][2] - (cz - 10.3)) < .3); x = bk_['p'][0]; f = loc(x, cz - 10.2); anchor_(x, cz - 10.2); tag('P', '壁炉')
    for e in (-1, 1): q = f.at(e * 1.05); [C.ash(g, -hw - .03, hw + .03, .16, 1.6, 0, .03, 'f') for g, hw in four(q, .25, .5)]; C.mold4(q, .25, .5, [(0, .07), 'smooth', (.14, .075), 'smooth', (.18, .03)]); corbel(q.at(0, 0, .5), 0, 1.2, .3, .4, .0, .1)
    C.mold4(f, 1.45, .575, [(1.56, -.1), 'smooth', (1.57, .02), 'dentil', (1.72, .03), 'mould', (1.88, .08), 'smooth', (1.925, .08), 'smooth', (1.93, -.5)]); g = f.at(0, 0, .3); C.ash(g, -1.07, 1.07, 1.93, 4.55, -.4, .025, 'flr', 'ash'); C.frame(g, -.7, 2.3, .7, 3.9, [(0, .025), 'oak', (0, .07), 'oak_m', (.12, .08), 'brass', (.14, .035)]); C.card(g, -.56, 2.44, .56, 3.76, .034, 'relief'); C.box(f, -.8, .8, .0, .05, .3, .95, 'ash', faces='flru')
    f = loc(cx - 8.6, cz - 4.6); anchor_(cx - 8.6, cz - 4.6); tag('P', '书桌'); [C.quad(g, (-hw - .01, .08, .02), (hw + .01, .08, .02), (hw + .01, .76, .02), (-hw - .01, .76, .02), 'oakpan', 0, 2 if hw > .6 else 1) for g, hw in four(f, .95, .475)]; C.mold4(f, .95, .475, [(0, .04), 'oak', (.09, .04), 'oak', (.1, .02)]); C.mold4(f, .95, .475, [(.74, .02), 'oak_m', (.83, .06), 'leather', (.835, -.46)])
for t in TH['carriage']: carriage(t)
for t in TH['cart']: cart(t)
for t in TH['stall']: x, z, ry = t['a']; f = loc(x, z, ry); anchor_(x, z); P = parts(t); stall(f, 3, .98, 1, [(-1.42, -.4), (1.42, -.4)], (1.7, -.95, 1.35, 2.45), P[-1]['c'], True, R)
SQ = [p for p in parts(TH['square'][0])]
for i, p in enumerate(SQ):   # 广场上的四个摊位
    if p['m'] == 'plank' and p['d'] == [3.4, .95, 1.3]: ry = 2 * math.atan2(p['q'][1], p['q'][3]); x, _, z = p['p']; anchor_(x, z); toC = np.array((-20 - x, 0, 20 - z)); f = loc(x, z, ry); f = f if f.R[2] @ toC < 0 else f.turn('y', 180); stall(f, 3.4, .95, 1.3, [(-1.6, 0), (1.6, 0)], (1.95, -1.15, 1.15, 2.5), next(q['c'] for q in SQ[i:] if q['m'] == 'plaster'), False, R, 2.5)
def posts():   # 方铁杆灯柱：套成铸铁圆柱
    for p in D['parts']:
        if p['m'] != 'metal' or p['s'] != 'box' or p['d'][0] != .12 or p['d'][2] != .12 or p['d'][1] < 3: continue
        f = loc(p['p'][0], p['p'][2]); H = p['d'][1]; anchor_(*p['p'][::2]); tag('P', '灯柱'); C.lathe(f, [(.17, 0), (.17, .06), (.13, .1), (.12, .42), (.145, .46), (.105, .52), (.098, .6)], 'iron', 10); C.lathe(f, [(.096, .55), (.09, H - .5)], 'green', 10); C.lathe(f, [(.095, H - .52), (.13, H - .47), (.095, H - .42), (.09, H - .16), (.15, H - .06), (.15, H - .02), (.05, H + .01)], 'iron', 10); C.tube(f, [(-.34, H - .3, 0), (.34, H - .3, 0)], .014, 'iron', 5, cap=True); [C.ball(f.at(e * .35, H - .3, 0), .026, 'brass', 6, 4) for e in (-1, 1)]
def tables():   # 市场大棚里的六张台子
    for k, (x, z) in enumerate(((-8, -5), (0, -5), (8, -5), (-8, 5), (0, 5), (8, 5))):
        f = loc(60 + x, 60 + z); anchor_(60 + x, 60 + z); tag('P', '市场台子'); under(f, -2.006, 2.006, 0, .89, -.806, .806)
        for g, hw in four(f, 2, .8): planks(g, -hw, hw, .06, .86, .01, 4); [C.box(g, u - .05, u + .05, 0, .89, .02, .06, 'bare', faces='flr') for u in np.linspace(-hw + .04, hw - .04, 4 if hw > 1 else 2)]
        [C.box(f, -2.07, 2.07, .904, .945, -.87 + a * .348 + .003, -.87 + (a + 1) * .348 - .003, 'plank', faces='flrbu', v=(0, .5) if a % 2 else (.5, 1)) for a in range(5)]; tag('P', '摊上货物')
        for sd in (0, 180): g = f.turn('y', sd).at(0, .947, .74); w = R.sample(('fishtray', 'fishtray', 'vegtray', 'vegtray'), 3); [tray(g.at(-1.25 + a * 1.0 + R.uniform(-.05, .05), 0, 0), .86, .58, w[a]) for a in range(3)]; basket(g.at(1.6, 0, -.3), .22, .22, R.choice(('vegtray', 'fishtray')))
        if k % 2: scales(f.at(.32, .947, 0))
tables(); posts(); [column(t) for t in TH['column']]; [monument(t) for t in TH['monument']]; [cargo(t) for t in TH['cargo']]; [lowwall(t) for t in TH['lowWall']]; fountain(-20, 29); trees(); graves(); church(); machines(); manor_in(20, -100); manor_in(-20, -20); C.anchor = None
