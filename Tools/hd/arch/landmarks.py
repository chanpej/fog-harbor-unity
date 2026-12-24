# 地标：教堂、钟楼、庄园、工厂、市场、码头、灯塔、墓园小礼拜堂、街拱、城墙。由 build.py 用 exec 载入，共用它的函数
R = random.Random(77); C.R = random.Random(78); Z0 = np.eye(3)
def gp(a, h, n=6, x=0, y=0): c = (h * h - a * a) / (2 * a); r = a + c; t = math.atan2(h, c); L = [(x + c - r * math.cos(t * k / n), y + r * math.sin(t * k / n)) for k in range(n + 1)]; return L + [(2 * x - p, q) for p, q in L[-2::-1]]   # 尖拱
def seg(a, h, n=8, x=0, y=0): r = (a * a + h * h) / (2 * h); t = math.asin(a / r); return [(x + r * math.sin(-t + 2 * t * k / n), y + r * math.cos(-t + 2 * t * k / n) - r + h) for k in range(n + 1)]   # 平圆拱
def band(f, path, prof, close=False):
    """沿平面曲线（xy，从左到右越过拱顶）扫一条线脚：prof=[(外偏移,z), 条带, …]，从内侧根部绕到外侧根部"""
    P = np.array(path, float); T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if close else np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); O = np.stack([-T[:, 1], T[:, 0]], 1); m = len(P); k_ = 1.0
    if not close:   # 尖顶处按平分线放宽，避免变窄
        d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); kk = [1.] + [1 / max(.5, float(np.dot(np.array([-a[1], a[0]]), o))) for a, o in zip(d, O[1:-1])] + [1.]; O = O * np.array(kk)[:, None]
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([P, P[:1]]), axis=0), axis=1))]); idx = list(range(m)) + ([0] if close else []); u = C.R.random() * 4; pts = prof[::2]; st = prof[1::2]
    for (d0, z0), n, (d1, z1) in zip(pts, st, pts[1:]):
        if n is None: continue
        n, va, vb = C.st(n); V = []; U = []
        for q, i in enumerate(idx): V += [(*(P[i] + O[i] * d0), z0), (*(P[i] + O[i] * d1), z1)]; U += [((u + L[q]) / 4, va), ((u + L[q]) / 4, vb)]
        C.emit(WHERE[n], f, V, U, [t for q in range(len(idx) - 1) for t in ((2 * q, 2 * q + 2, 2 * q + 3), (2 * q, 2 * q + 3, 2 * q + 1))])
def fillup(f, path, top, z, n):   # 拱线以上填到 y=top，按 .56 米一层的石块纹理投影
    nm, va, vb = C.st(n); rows = 1 if n != 'ash' else max(1, round((top - min(y for _, y in path)) / .56)); lo = min(y for _, y in path); h = (top - lo) / rows
    for r in range(rows):
        a, b = lo + r * h, lo + (r + 1) * h; P = [(x, max(a, min(b, y))) for x, y in path]; m = len(P); V = [(x, y, z) for x, y in P] + [(x, b, z) for x, _ in P]; C.emit(WHERE[nm], f, V, [((x + r * .4) / 4, va + (vb - va) * (y - a) / h) for x, y, _ in V], [t for i in range(m - 1) for t in ((i, i + 1, m + i + 1), (i, m + i + 1, m + i))], face=(0, 0, 1))
def spike(f, w, h, n='smooth', crock=0, k=4):   # 小尖塔：方座 + 尖锥 + 卷叶
    C.box(f, -w / 2, w / 2, 0, h * .32, -w / 2, w / 2, n, faces='fblr'); C.mold4(f, w / 2, w / 2, [(h * .3, 0), n, (h * .31, .06), n, (h * .35, .06), n, (h * .37, 0)]); r = w / 2 * 1.41; g = f.turn('y', 45); C.lathe(g, [(r * .95, h * .36), (r * .06, h * .95)], n, 4); C.lathe(f, [(.02, h * .93), (w * .16, h * .97), (.02, h)], n, 5)
    for c in range(crock):
        t = (c + .6) / (crock + .4); y = h * (.36 + .56 * t); q = r * (.95 - .89 * t)
        for a in range(4): C.lathe(g.turn('y', a * 90).at(0, y, q + .01), [(.0, -.05), (.055, 0), (.0, .06)], n, 4)
def mold4(s, f, hx, hz, segs): [s.mold(f.turn('y', a * 90).at(0, 0, hz if a % 2 == 0 else hx), segs, -(hx if a % 2 == 0 else hz), hx if a % 2 == 0 else hz, 1, 1) for a in range(4)]
City.mold4 = mold4
def crockets(f, p, q, n, r=.1): p, q = np.array(p, float), np.array(q, float); [C.lathe(f.at(*(p + (q - p) * (k + .7) / n)), [(.0, -r * .9), (r, -.1 * r), (r * .7, r * .5), (0, r)], 'smooth', 5) for k in range(n)]
def cross(f, h, n='iron'): C.box(f, -.05, .05, 0, h, -.05, .05, n, faces='fblru'); C.box(f, -h * .28, h * .28, h * .62, h * .62 + .1, -.05, .05, n, faces='fblrud'); C.lathe(f.at(0, h * .62 + .05, 0).turn('x', 90), [(h * .17, -.03), (h * .2, 0), (h * .17, .03)], n, 12)
def lancet(f, y0, ys, a, h, zg, tier='M', out=.18, sill=True):   # 尖拱窗套；玻璃在 zg
    tag(tier, '尖拱窗套'); p = [(-a, y0)] + gp(a, h, 6, 0, ys) + [(a, y0)]; band(f, p, [(0, zg), 'smooth', (.0, zg + .1), ('mould', 0, 1), (out, zg + .16), 'smooth', (out + .02, 0)]); band(f, [(-a - out, ys)] + gp(a + out + .02, h * (a + out) / a, 6, 0, ys) + [(a + out, ys)], [(.0, zg + .13), 'smooth', (.02, zg + .24), 'smooth', (.1, zg + .24), 'smooth', (.12, 0)])
    if sill: C.mold(f, [(y0 - .3, .02), 'smooth', (y0 - .28, zg + .2), 'smooth', (y0 - .08, zg + .24), 'smooth', (y0 + .06, zg)], -a - .35, a + .35, caps='lr')
def grid(f, w, y0, y1, nx, ny, z, n='iron', t=.03, dep=.05): [C.box(f, -w / 2 + w * k / nx - t, -w / 2 + w * k / nx + t, y0, y1, z - dep, z, n, faces='flrb') for k in range(nx + 1)]; [C.box(f, -w / 2, w / 2, y0 + (y1 - y0) * k / ny - t, y0 + (y1 - y0) * k / ny + t, z - dep, z - .004, n, faces='fudb') for k in range(ny + 1)]
def ladder(f, y0, y1): [C.tube(f, [(e * .22, y0, .16), (e * .22, y1, .16)], .02, 'iron', 4) for e in (-1, 1)]; [C.box(f, -.22, .22, y0 + .3 + k * .32 - .012, y0 + .3 + k * .32 + .012, .148, .172, 'iron', faces='fud') for k in range(int((y1 - y0 - .3) / .32))]; [C.box(f, e * .22 - .02, e * .22 + .02, y, y + .03, 0, .16, 'iron', faces='lrud') for y in np.arange(y0 + .5, y1, 2.4) for e in (-1, 1)]
def rail3(f, L, y, z=0): tag('S', '栏杆'); n = max(1, round(L / 1.3)); [C.card(f, -L / 2 + L * k / n, y, -L / 2 + L * (k + 1) / n, y + .95, z, 'guard') for k in range(n)]
def rib(f, path, w=.22, h=.3): band(f, path, [(h, -w - .06), 'smooth', (.0, -w * .5), 'smooth', (0, w * .5), 'smooth', (h, w + .06)])
# ---------- 教堂 ----------
def cathedral():
    X, Z = 0, -60; f = wall(X, 0, Z + 15.5, 0, 1); cl = [(-2.9, 0), (-2.9, 3.7)]
    tag('M', '教堂大门'); base = gp(2.62, 3.05, 8, 0, 3.75)
    fillup(f, [p for p in base if abs(p[0]) <= 2.63], 6.9, .1, 'ash')
    for k, (o, z) in enumerate(((0, .18), (.3, .34), (.6, .5))): p = [(-2.62 - o, 3.75)] + gp(2.62 + o, 3.05 + o * 1.05, 8, 0, 3.75)[1:-1] + [(2.62 + o, 3.75)]; band(f, p, [(0, -.3 if k == 0 else z - .16), 'smooth', (.02, z), 'mould', (.24, z + .02), 'smooth', (.31, z - .02)])
    band(f, [(-3.55, 3.75)] + gp(3.55, 4.05, 8, 0, 3.75)[1:-1] + [(3.55, 3.75)], [(0, .3), 'smooth', (.03, .72), 'egg', (.2, .74), 'smooth', (.24, .0)])
    for e in (-1, 1):
        for o, z in ((.13, .16), (.43, .32), (.73, .48)): g = f.at(e * (2.62 + o), 0, z - .02); C.tube(g, [(0, .7, 0), (0, 3.4, 0)], .11, 'smooth', 7); C.lathe(g, [(.17, .5), (.18, .58), (.13, .64), (.15, .69), (.11, .74)], 'smooth', 8); C.lathe(g, [(.11, 3.36), (.14, 3.4), (.12, 3.44), (.2, 3.7)], 'egg', 8)
        C.ash(f, e * 3.1 - .56, e * 3.1 + .56, 0, .5, 0, .72, faces='flru'); C.box(f, e * 3.1 - .58, e * 3.1 + .58, 3.68, 3.84, 0, .74, 'smooth', faces='flrud'); C.ash(f, *((2.55, 3.65) if e > 0 else (-3.65, -2.55)), .5, 3.7, -.02, .1, faces='flr')
        tag('S', '教堂门扇'); q = f.at(e * 3.95, .05, .2); [leaf(q, *((0, 1.9) if e > 0 else (-1.9, 1.9)), 4.1, 3, .1, mir=e > 0)]; tag('M', '教堂大门')
    C.box(f, -3.6, 3.6, 0, .07, 0, 1.5, 'smooth', faces='flru')
    # 立面：墙裙、腰线、盲拱
    for e in (-1, 1):
        a, b = (3.9, 9.9) if e > 0 else (-9.9, -3.9); C.mold(f, [(0, .2), 'ash', (.9, .22), 'smooth', (1.05, .04)], a, b); C.mold(f, [(6.75, .02), 'smooth', (6.78, .16), 'mould', (6.95, .2), 'smooth', (7.1, .02)], a, b)
        for k in range(3): g = f.at(e * (5.3 + k * 1.75)); C.quad(g, (-.55, 1.5, .02), (.55, 1.5, .02), (.55, 4.4, .02), (-.55, 4.4, .02), 'ash', 0, 2.9); fillup(g, gp(.55, .95, 4, 0, 4.4), 6.6, .1, 'ash'); C.quad(g, (-.56, 4.4, .03), (.56, 4.4, .03), (.3, 5.2, .03), (-.3, 5.2, .03), 'smooth', 0, 1); band(g, [(-.55, 1.5)] + gp(.55, .95, 5, 0, 4.4) + [(.55, 1.5)], [(0, .03), 'smooth', (0, .16), 'mould', (.2, .2), 'smooth', (.22, .0)]); C.tube(g, [(.86, 1.55, .12), (.86, 4.3, .12)], .08, 'smooth', 6); C.mold(g, [(1.3, .02), 'smooth', (1.3, .26), 'smooth', (1.5, .27), 'smooth', (1.55, .02)], -.87, .87)
    C.mold(f, [(13.45, .02), 'smooth', (13.5, .25), 'dentil', (13.75, .27), 'smooth', (13.78, .5), 'mould', (14.1, .6), 'smooth', (14.3, .3)], -9.9, 9.9)
    # 玫瑰窗石花格：玻璃在 z=.12
    tag('L', '玫瑰窗'); g = f.at(0, 10.1, 0); ring_ = lambda r, n: [(-r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * PI, n, endpoint=False)]; bar = lambda w, z0=.12, z1=.27: [(-w, z0), 'smooth', (-w * .5, z1), 'smooth', (w * .5, z1), 'smooth', (w, z0)]
    band(g, ring_(2.5, 32), [(0, .12), 'smooth', (0, .3), 'mould', (.3, .42), 'egg', (.48, .4), 'smooth', (.52, .0)], True); band(g, ring_(1.62, 24), bar(.08), True); band(g, ring_(.62, 16), bar(.08, .12, .3), True)
    for k in range(12): a = k / 12 * 2 * PI; c, s_ = math.cos(a), math.sin(a); C.tube(g, [(c * .66, s_ * .66, .17), (c * 1.58, s_ * 1.58, .17)], .055, 'smooth', 5); b = a + PI / 12; band(g.at(math.cos(b) * 2.04, math.sin(b) * 2.04), ring_(.4, 9), bar(.05, .12, .24), True)
    # 山花：正面三角
    tag('L', '教堂山花'); half, rh, y0 = 15, 11, 14.3; n = 12; zz = .33
    for i in range(n):
        a, b = min(9.9, half * (1 - i / n)), min(9.9, half * (1 - (i + 1) / n)); P = [(-a, y0 + rh * i / n, zz), (a, y0 + rh * i / n, zz), (b, y0 + rh * (i + 1) / n, zz), (-b, y0 + rh * (i + 1) / n, zz)]; nm, va, vb = C.st('ash'); C.emit(0, f, P, [((i * 1.7 + p[0]) / 4, va if j < 2 else vb) for j, p in enumerate(P)], [(0, 1, 2), (0, 2, 3)])
    ang = math.degrees(math.atan2(rh, half)); L = math.hypot(half, rh)
    for e in (-1, 1): C.mold(f.at(-e * half, y0).turn('z', e * ang), [(-.35, .3), 'smooth', (-.33, .55), 'mould', (0, .62), 'smooth', (.22, .6), 'smooth', (.24, -.1)], 5.5 if e > 0 else -L, L if e > 0 else -5.5); crockets(f, (-e * 9, y0 + rh * .4, .5), (0, y0 + rh + .1, .5), 9, .17)
    cross(f.at(0, y0 + rh + .1, .3), 2.0, 'smooth')
    for x, h_ in ((-2.2, 0), (0, .8), (2.2, 0)): g = f.at(x, 15.4, zz); C.quad(g, (-.5, 0, .02), (.5, 0, .02), (.5, 2.6 + h_, .02), (-.5, 2.6 + h_, .02), 'soot', 0, 2); [C.box(g, -.5, .5, .2 + k * .36, .24 + k * .36, .02, .12, 'plank', faces='fu') for k in range(7 + (h_ > 0) * 2)]; fillup(g, gp(.5, .85, 4, 0, 1.75 + h_), 2.65 + h_, .13, 'ash'); band(g, [(-.5, 0)] + gp(.5, .85, 5, 0, 1.75 + h_) + [(.5, 0)], [(0, .02), 'smooth', (0, .2), 'mould', (.22, .25), 'smooth', (.24, 0)])
    # 双塔
    for sx in (-1, 1):
        c = F((sx * 12.6, 0, Z + 17.4), Z0)
        for a in range(4):
            g = c.turn('y', a * 90).at(0, 0, 2.7); tag('L', '教堂塔楼'); hid = (a == 2)
            for y in (6.9, 13.5, 19.4): C.mold(g, [(y, .02), 'smooth', (y + .03, .2), 'mould', (y + .22, .24), 'smooth', (y + .4, .02)], -2.7, 2.7, 1, 1)
            C.mold(g, [(23.6, .02), 'egg', (23.75, .2), 'smooth', (23.95, .24), 'smooth', (24.0, .44), 'mould', (24.3, .55), 'smooth', (24.95, .55), 'smooth', (25.0, .3)], -2.7, 2.7, 1, 1); [C.box(g, x - .3, x + .3, 24.95, 25.5, .28, .56, 'smooth', faces='flru') for x in (-1.7, -.57, .57, 1.7)]
            if hid: continue
            C.mold(g, [(0, .24), 'ash', (.95, .26), 'smooth', (1.12, .04)], -2.7, 2.7, 1, 1)
            for e in (-1, 1):   # 角扶壁：三级收分
                x0, x1 = (1.75, 2.72) if e > 0 else (-2.72, -1.75)
                for y0_, y1_, dp in ((0, 7.0, .85), (7.0, 13.6, .62), (13.6, 19.6, .4)): C.ash(g, x0, x1, y0_, y1_ - .45, 0, dp, faces='flr', row=.84); C.quad(g, (x0 - .04, y1_ - .45, dp + .05), (x1 + .04, y1_ - .45, dp + .05), (x1, y1_ + .15, .1), (x0, y1_ + .15, .1), 'smooth', 0, 1); C.box(g, x0 - .04, x1 + .04, y1_ - .56, y1_ - .45, 0, dp + .05, 'smooth', faces='flrd')
            for yb in ((8.0, 14.6) if a % 2 else (14.6,) if a else ()):   # 百叶尖窗（正面用原有的窗）
                q = g.at(0, yb); C.quad(q, (-.72, 0, .02), (.72, 0, .02), (.72, 3.3, .02), (-.72, 3.3, .02), 'soot', 0, 2); [C.quad(q, (-.72, .1 + k * .34, .14), (.72, .1 + k * .34, .14), (.72, .34 + k * .34, .03), (-.72, .34 + k * .34, .03), 'plank', 0, 1.4, 0, .5) for k in range(9)]; fillup(q, gp(.72, 1.15, 5, 0, 2.3), 3.5, .16, 'ash'); band(q, [(-.72, 0)] + gp(.72, 1.15, 5, 0, 2.3) + [(.72, 0)], [(0, .03), 'smooth', (0, .22), 'mould', (.24, .28), 'smooth', (.26, 0)]); C.mold(q, [(-.25, .02), 'smooth', (-.25, .3), 'smooth', (-.05, .32), 'smooth', (.05, .05)], -1.0, 1.0, caps='lr')
        tag('L', '教堂尖顶')
        for ex in (-1, 1):
            for ez in (-1, 1): spike(c.at(ex * 2.85, 23.3, ez * 2.85), .85, 5.2, 'smooth', 3); C.tube(c, [(ex * 3.2, 25.0, ez * 3.2), (0, 36, 0)], .09, 'lead', 4); crockets(c, (ex * 2.86, 26.3, ez * 2.86), (ex * .05, 36, ez * .05), 9, .15)
        cross(c.at(0, 35.8, 0), 1.9)
        for a in range(4):   # 尖顶上的小山窗
            g = c.turn('y', a * 90).at(0, 27, 2.45); C.quad(g, (-.4, 0, .1), (.4, 0, .1), (.4, 1.0, .1), (-.4, 1.0, .1), 'soot'); C.poly(g, [(-.5, 1.0, .12), (.5, 1.0, .12), (0, 1.8, .12)], 'smooth'); [C.box(g, e * .45 - .07, e * .45 + .07, -.1, 1.02, -.6, .14, 'smooth', faces='flr') for e in (-1, 1)]; [C.box(g, -.4, .4, .12 + k * .26, .16 + k * .26, .1, .14, 'plank', faces='fu') for k in range(4)]; [roofq(g, [(e * .6, .9, .22), (0, 1.9, .22), (0, 1.9, -1.0), (e * .6, .9, -1.0)]) for e in (-1, 1)]
    # 侧墙：扶壁、飞扶壁、尖窗
    for s in (-1, 1):
        C.pale = s > 0   # 背月的一侧换成浅色石料，不然扶壁全陷在黑里
        g = wall(X + s * 14, 0, Z, s, 0); loc = lambda wz: -(wz - Z) * s; tag('M', '教堂侧墙'); dz = loc(Z + s * 6); gaps = [dz - 1.75, dz + 1.75]; a0, a1 = sorted((loc(Z - 15.5), loc(Z + 14.6)))
        for p, q in ((a0, gaps[0]), (gaps[1], a1)): C.mold(g, [(0, .18), 'ash', (.95, .2), 'smooth', (1.1, .04)], p, q)
        C.mold(g, [(4.05, .02), 'smooth', (4.08, .14), 'smooth', (4.2, .16), 'smooth', (4.32, .02)], a0, a1); tag('L', '教堂檐口'); C.mold(g, [(13.0, .02), 'smooth', (13.05, .14), 'dentil', (13.3, .16), 'smooth', (13.32, .5), 'mould', (13.6, .62), 'smooth', (14.28, .62)], a0, a1); gutter(g, 14.28, .98, a0, a1, R); tag('M', '教堂侧墙')
        opening(g, dz, 2.6, 3.4, 'rich', R, leaves=False, sp=False)
        for i in range(5):
            wz = Z - 12 + i * 6; x = loc(wz)
            if abs(wz - (Z + s * 6)) > 2: lancet(g.at(x), 5.02, 9.24, .82, 1.7, .275); q = wall(X + s * 13.55, 0, wz, -s, 0); C.pale = False; lancet(q, 5.02, 9.24, .82, 1.7, .265); C.pale = s > 0
            bz = wz + 3; b = g.at(loc(bz)); tag('L', '飞扶壁')
            if not any(p['m'] == 'castle' and p['d'] == [1.8, 9, 1.1] and abs(p['p'][0] - s * 15.1) < .1 and abs(p['p'][2] - bz) < .1 for p in D['parts']): continue
            C.ash(b, -.6, .6, 0, 1.0, .1, 2.08, faces='flr'); C.quad(b, (-.6, 1.0, 2.08), (.6, 1.0, 2.08), (.55, 1.2, 2.0), (-.55, 1.2, 2.0), 'smooth'); C.ash(b, -.575, .575, 1.15, 8.92, .1, 2.03, 'flr'); C.box(b, -.62, .62, 5.2, 5.34, .1, 2.08, 'smooth', faces='flrud'); C.box(b, -.62, .62, 8.9, 9.06, .1, 2.1, 'smooth', faces='flrd'); spike(b.at(0, 9.05, 1.5), .95, 4.6, 'smooth', 3)
            C.quad(b, (-.55, 9.06, 1.1), (.55, 9.06, 1.1), (.55, 9.06, .1), (-.55, 9.06, .1), 'smooth')
            # 从外侧斜跨到墙顶的弧形撑臂
            A = [(1.15 - 1.15 * (1 - math.cos(k / 6 * PI / 2)), 9.4 + 2.6 * math.sin(k / 6 * PI / 2)) for k in range(7)]
            for e in (-1, 1): P = [(e * .26, y, z) for z, y in A] + [(e * .26, y, z) for z, y in ((.02, 13.0), (1.2, 10.9))]; C.emit(0, b, P, [(p[2] / 4 + .2, C.st('smooth')[1] + (p[1] - 9.4) / 4 * .12) for p in P], [(8, i, i + 1) for i in range(6)] + [(8, 6, 7)], face=(e, 0, 0))
            [C.quad(b, (-.26, y0_, z0_), (.26, y0_, z0_), (.26, y1_, z1_), (-.26, y1_, z1_), 'smooth') for (z0_, y0_), (z1_, y1_) in zip(A, A[1:])]; C.quad(b, (-.34, 10.85, 1.35), (.34, 10.85, 1.35), (.34, 13.12, .02), (-.34, 13.12, .02), 'smooth', 0, 1); C.quad(b, (-.34, 10.75, 1.35), (.34, 10.75, 1.35), (.34, 10.85, 1.35), (-.34, 10.85, 1.35), 'smooth')
    C.pale = True; bk = wall(X, 0, Z - 15.5, 0, -1); tag('M', '教堂背面'); [C.mold(bk, [(0, .18), 'ash', (.95, .2), 'smooth', (1.1, .04)], p, q) for p, q in ((-14, -8.75), (-5.25, 14))]; C.mold(bk, [(6.4, .02), 'smooth', (6.43, .16), 'mould', (6.6, .2), 'smooth', (6.75, .02)], -14, 14); C.mold(bk, [(13.3, .02), 'smooth', (13.35, .2), 'dentil', (13.6, .22), 'smooth', (13.62, .4), 'mould', (13.9, .5), 'smooth', (14.28, .5)], -14, 14); opening(bk, -7, 2.6, 3.2, 'rich', R, leaves=False)
    for x in (-10.5, -3.5, 3.5, 10.5): tag('M', '教堂背面'); C.ash(bk, x - .5, x + .5, 0, 9.5, 0, .7, faces='flr'); C.quad(bk, (x - .54, 9.5, .74), (x + .54, 9.5, .74), (x + .5, 10.6, .02), (x - .5, 10.6, .02), 'smooth'); [C.quad(bk, *((x + e * .5, 9.5, .7), (x + e * .5, 9.5, 0), (x + e * .5, 10.6, 0), (x + e * .5, 9.6, .7))[::e], 'smooth') for e in (-1, 1)]
    C.pale = False; tag('L', '教堂屋脊'); r = F((X, 0, Z), Z0).turn('y', 90); ridge(r, 25.3, 31.6, R, 'mid'); tag('R', '石板屋面'); C.slopes(r, 14.3, 15, 11, 31.6); tag('L', '教堂屋脊'); [C.card(r, -15.2 + k * 2.5, 25.36, -12.7 + k * 2.5, 25.9, 0, 'crest') for k in range(12)]
    # 内部：柱身附柱、柱头柱础、尖拱肋
    for s in (-1, 1):
        for i in range(5):
            wz = Z - 12 + i * 6; p = F((X + s * 7, 0, wz), Z0); C.anchor = p.o; tag('M', '教堂内柱'); C.lathe(p, [(1.02, .6), (1.04, .72), (.9, .78), (.92, .88), (.78, .96)], 'smooth', 12); C.lathe(p, [(.76, 11.4), (.86, 11.5), (.78, 11.58), (.84, 11.9), (1.12, 12.6)], 'egg', 12); [C.tube(p, [(.78 * math.sin(a), .9, .78 * math.cos(a)), (.78 * math.sin(a), 11.6, .78 * math.cos(a))], .15, 'smooth', 6) for a in np.arange(4) * PI / 2 + PI / 4]
            C.anchor = None; tag('M', '教堂拱肋'); w_ = wall(X, 0, wz, 0, 1); rib(w_, gp(3.0, 3.3, 6, s * 10.4, 10.65))
            if s > 0: rib(w_, gp(6.1, 2.9, 8, 0, 11.05), .3, .4)
            if i < 4: rib(wall(X + s * 7, 0, wz + 3, 1, 0), gp(2.15, 2.6, 6, 0, 11.3), .28, .35)
cathedral()
for q in D['wins']:   # 教堂塔窗与庄园上层窗
    s = 1; tower = q['z'] > -41 and q['z'] < -39 and abs(q['x']) < 13; big_ = [(20, -100), (-20, -20)]
    if tower: g = wall(q['x'], q['y'], -39.9, 0, 1); st_ = dict(cls='rich', win='stone', ped=0, arch=True, pane=True, shut=0, sk=1, hood=0)
    else: c = min(big_, key=lambda b: abs(b[0] - q['x']) + abs(b[1] - q['z'])); s = 1 if q['z'] > c[1] else -1; g = wall(q['x'], q['y'], c[1] + s * 11, 0, s); st_ = dict(cls='rich', win='stone', ped=1, arch=False, pane=True, shut=0, sk=1, hood=0)
    window(g, q, q['w'], q['h'], 'rich', R, 'cream', st_, True, 1 if not tower else 3)
# ---------- 钟楼 ----------
def clocktower():
    c = F((-20, 0, 16), Z0)
    for a in range(4):
        g = c.turn('y', a * 90).at(0, 0, 3.5); tag('L', '钟楼')
        door = a == 0
        for p, q in ((-3.5, -1.3), (1.3, 3.5)) if door else ((-3.5, 3.5),): C.mold(g, [(0, .22), 'ash', (1.0, .24), 'smooth', (1.18, .05)], p, q, 1 if p < -3 else 0, 1 if q > 3 else 0)
        [C.ash(g, *((2.55, 3.62) if e > 0 else (-3.62, -2.55)), y0, y1, 0, .12, faces='f' + ('l' if e > 0 else 'r'), row=.84) for e in (-1, 1) for y0, y1 in ((1.1, 5.7), (6.8, 13.4), (14.2, 20.8))]
        C.mold(g, [(5.65, .02), 'smooth', (5.68, .16), 'dentil', (5.88, .18), 'smooth', (5.9, .32), 'mould', (6.2, .4), 'smooth', (6.55, .42), 'smooth', (6.75, .02)], -3.5, 3.5, 1, 1); C.mold(g, [(13.4, .02), 'smooth', (13.43, .16), 'mould', (13.65, .28), 'smooth', (13.85, .3), 'smooth', (14.05, .02)], -3.5, 3.5, 1, 1); C.mold(g, [(20.7, .02), 'smooth', (20.75, .15), 'dentil', (21.0, .17), 'egg', (21.2, .28), 'smooth', (21.25, .56), 'mould', (21.6, .7), 'smooth', (22.3, .72), 'smooth', (22.4, .4)], -3.5, 3.5, 1, 1)
        q = g.at(0, 17.8); ci = lambda r, n=36: [(-r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * PI, n, endpoint=False)]; band(q, ci(1.74), [(0, .11), 'brass', (.02, .2), 'brass', (.12, .24), 'brass', (.2, .17), 'smooth', (.24, .26), 'mould', (.52, .36), 'smooth', (.58, .02)], True)
        for k in range(12): t = k / 12 * 2 * PI; C.lathe(q.at(1.94 * math.sin(t), 1.94 * math.cos(t), .17).turn('x', 90), [(.05, 0), (.04, .04), (0, .05)], 'brass', 6)
        C.frame(q, -2.5, -2.5, 2.5, 2.5, [(0, 0), 'smooth', (0, .2), 'mould', (.2, .22), 'smooth', (.22, .02)]); [C.lathe(q.at(ex * 1.98, ey * 1.98, 0).turn('x', 90), [(.3, .01), (.3, .1), (.2, .06), (.12, .14), (0, .16)], 'smooth', 10) for ex in (-1, 1) for ey in (-1, 1)]
        for x in (-1.05, 1.05):   # 钟室百叶
            q = g.at(x, 8.2); C.quad(q, (-.62, 0, .02), (.62, 0, .02), (.62, 4.2, .02), (-.62, 4.2, .02), 'soot', 0, 2); [C.quad(q, (-.62, .1 + k * .36, .15), (.62, .1 + k * .36, .15), (.62, .36 + k * .36, .03), (-.62, .36 + k * .36, .03), 'plank', 0, 1.3, 0, .5) for k in range(11)]; A = [(-.62 * math.cos(t), 3.55 + .62 * math.sin(t)) for t in np.linspace(0, PI, 11)]; fillup(q, A, 4.35, .17, 'ash'); band(q, [(-.62, 0)] + A + [(.62, 0)], [(0, .03), 'smooth', (0, .22), 'mould', (.2, .28), 'smooth', (.22, 0)]); C.mold(q, [(-.25, .02), 'smooth', (-.25, .28), 'smooth', (-.05, .3), 'smooth', (.05, .05)], -.86, .86, caps='lr')
        if door:
            tag('M', '钟楼大门'); [leaf(g, x, .84, 2.55, 2, .19, y=.12, mir=x < -.5) for x in (-.85, .01)]; C.box(g, -.95, .95, 2.67, 3.02, .02, .2, 'cream', faces='fd'); A = [(-1.0 * math.cos(t), 3.02 + 1.0 * math.sin(t)) for t in np.linspace(0, PI, 13)]; C.quad(g, (-1, 3.02, .1), (1, 3.02, .1), (.7, 3.75, .1), (-.7, 3.75, .1), 'glass'); C.card(g, -.95, 3.04, .95, 3.98, .12, 'dormL', crop=(.03, .34, .97, .99)); fillup(g, A, 4.3, .16, 'ash'); band(g, [(-1.0, 0)] + A + [(1.0, 0)], [(0, .02), 'smooth', (0, .3), 'mould', (.26, .38), 'smooth', (.4, .34), 'smooth', (.42, .0)]); keystone(g, 3.9, .55, .4, .1, .48, True); [C.tube(g, [(0, 3.02, .16), (.92 * math.cos(t), 3.02 + .92 * math.sin(t), .16)], .025, 'cream', 4) for t in (PI / 4, PI / 2, PI * 3 / 4)]; C.box(g, -1.5, 1.5, 0, .07, .02, .95, 'smooth', faces='flru'); C.box(g, -1.3, 1.3, .07, .13, .02, .6, 'smooth', faces='flru'); [lantern(g.at(e * 1.95), 2.9, .4) for e in (-1, 1)]
    tag('L', '钟楼尖顶')
    for ex in (-1, 1):
        for ez in (-1, 1): spike(c.at(ex * 3.55, 22.3, ez * 3.55), .9, 3.6, 'smooth', 0); C.tube(c, [(ex * 4, 22.35, ez * 4), (0, 31.3, 0)], .1, 'lead', 4)
    C.lathe(c, [(.5, 30.4), (.55, 30.7), (.2, 30.9), (.3, 31.4), (.06, 31.8)], 'lead', 8); C.tube(c, [(0, 31.6, 0), (0, 33.8, 0)], .04, 'iron', 5); C.ball(c.at(0, 32.6, 0), .16, 'brass', 8, 5); C.box(c, -.9, .9, 33.2, 33.26, -.02, .02, 'iron', faces='fbud'); C.emit(1, c, [(.5, 33.0, 0), (1.0, 33.23, 0), (.5, 33.46, 0)] * 2, [(.1, C.st('iron')[1] + .01)] * 6, [(0, 1, 2), (3, 5, 4)])
    for a in range(4): g = c.turn('y', a * 90).at(0, 22.75, 3.72); C.card(g, -.4, .1, .4, 1.1, .05, 'dormD'); C.frame(g, -.52, 0, .52, 1.2, [(0, 0), 'smooth', (0, .1), 'smooth', (.12, .1), 'smooth', (.12, .04)]); C.poly(g, [(-.56, 1.2, .08), (.56, 1.2, .08), (0, 1.75, .08)], 'smooth'); [C.box(g, *((.5, .56) if e > 0 else (-.56, -.5)), 0, 1.2, -.7, .08, 'smooth', faces='lr') for e in (-1, 1)]; [roofq(g, [(e * .68, 1.12, .2), (0, 1.85, .2), (0, 1.85, -1.2), (e * .68, 1.12, -1.0)]) for e in (-1, 1)]
clocktower()
# ---------- 庄园 ----------
def manor(cx, cz, books):
    cls = 'rich'; H = 9.8; fs = {'s': wall(cx, 0, cz + 11, 0, 1), 'n': wall(cx, 0, cz - 11, 0, -1), 'e': wall(cx + 14, 0, cz, 1, 0), 'w': wall(cx - 14, 0, cz, -1, 0)}; b = next(b for b in D['halls'] if b['house'] < 0 and b['x'] == cx and b['z'] == cz)
    for k, g in fs.items():
        hw = 14 if k in 'ns' else 11; sg = 1 if k in 'se' else -1; sg = sg if k in 'ns' else -sg; dr = [(d[1] * sg, d[2] if len(d) > 2 else 2.3, d[3] if len(d) > 3 else 2.7) for d in b['doors'] if d[0] == k]; a = -hw
        for x, w, h in dr: opening(g, x, w, h, cls, R, leaves=True, dk=2 if books else 1, paint='cream')
        for x, w, y0, y1 in [(d[1] * sg, *d[2:]) for d in b['wins'] if d[0] == k]: opening(g, x, w, y1, cls, R, door=False, y0=y0, sp=False, paint='cream')
        tag('M', '庄园墙裙'); m0 = 1
        for x, w, _ in dr + [(hw, 0, 0)]: q = x - w / 2 - .34 if w else hw; C.mold(g, [(0, .12), 'ash', (.62, .13), 'smooth', (.72, .03)], a, q, m0, 0 if w else 1); a = x + w / 2 + .34; m0 = 0
        C.mold(g, [(4.42, .02), 'smooth', (4.45, .14), 'dentil', (4.65, .15), 'smooth', (4.67, .26), 'mould', (4.9, .34), 'lead', (5.02, .02)], -hw, hw, 1, 1); tag('L', '庄园檐口'); C.mold(g, [(H - .6, .02), 'smooth', (H - .58, .1), 'egg', (H - .4, .12), 'smooth', (H - .38, .16), 'dentil', (H - .17, .17), 'smooth', (H - .165, .36), 'smooth', (H - .02, .37), 'mould', (H + .2, .49), 'smooth', (H + .42, .3)], -hw, hw, 1, 1)
        if k in 'ns':
            tag('M', '庄园壁柱')
            for x in (-9.2, -4.6, 0, 4.6, 9.2): C.ash(g, x - .34, x + .34, 5.35, 9.0, 0, .13, faces='flr'); C.box(g, x - .42, x + .42, 5.0, 5.36, 0, .2, 'smooth', faces='flru'); C.mold(g, [(8.95, .1), 'smooth', (9.0, .2), 'egg', (9.18, .26), 'smooth', (9.24, .1)], x - .42, x + .42, caps='lr')
            gutter(g, 10.0, .52, -14.1, 14.1, R, 13.3, H, .26)
        for _ in range(3): tag('S', '苔藓'); x = R.uniform(-hw + 1, hw - 3); C.card(g, x, -.01, x + 1.8, R.uniform(.15, .3), .14, 'moss') if not any(abs(x + .9 - q[0]) < 3 for q in dr) else None
        x = -hw + 1.0; ivy(g, x, .1, 1.4, R.uniform(4, 8), R); ivy(g, x + 1.1, .1, 1.2, R.uniform(3, 6), R)
        if k in 'ew': gable(g, H - .05, 11.5, 7, R, 'rich', 'cream', .2)
    [quoins(cx + ex * 14, cz + ez * 11, ex, ez, H, cls, R) for ex in (-1, 1) for ez in (-1, 1)]; ridge(F((cx, 0, cz), Z0), 17, 28.4, R, 'rich'); tag('R', '石板屋面'); C.slopes(F((cx, 0, cz), Z0), 10, 11.5, 7, 28.4)
    for x in (-11, 11): chimney(cx + x, cz - 3, 10, 18.5, 1.3, 1, R, cls, 1)
    tx = 10 if cx > 0 else -10; sl = 7 / 11.5; [dormer(fs['s'], x, -1.6, H - .05, sl, R.random() < .4, R, cls, 'cream') for x in (-tx * .45, 0) if abs(x - tx) > 6]; [dormer(fs['n'], x, -1.6, H - .05, sl, R.random() < .4, R, cls, 'cream') for x in (-6.9, 0, 6.9)]
    [lantern(fs['s'].at(e * 2.6), 2.85, .42) for e in (-1, 1)]
    pipes(fs['n'], -13, 4, 4.15, R, True, 'copper', .07)
manor(20, -100, False); manor(-20, -20, True)
# ---------- 工厂 ----------
def works(cx, cz, gas):
    z0 = cz + (6 if gas else 0); X = cx - 4; dd = 16 if gas else 26; b = next(b for b in D['halls'] if b['house'] < 0 and b['x'] == X and b['z'] == z0); fs = {'s': (wall(X, 0, z0 + dd / 2, 0, 1), 11, 1), 'n': (wall(X, 0, z0 - dd / 2, 0, -1), 11, -1), 'e': (wall(X + 11, 0, z0, 1, 0), dd / 2, -1), 'w': (wall(X - 11, 0, z0, -1, 0), dd / 2, 1)}
    for k, (g, hw, sg) in fs.items():
        dr = [(d[1] * sg, d[2], d[3] if len(d) > 3 else 2.7) for d in b['doors'] if d[0] == k]; wn = [(d[1] * sg, *d[2:]) for d in b['wins'] if d[0] == k]; [opening(g, x, w, h, 'poor', R, leaves=w < 3.2, dk=3) for x, w, h in dr]
        for x, w, y0, y1 in wn: tag('M', '厂房铁窗'); q = g.at(x); grid(q, w - .04, y0 + .02, y1 - .02, 8, 4, -.12); C.frame(q, -w / 2 - .14, y0, w / 2 + .14, y1, [(0, -.02), 'rust', (0, .06), 'iron', (.15, .07), 'iron', (.16, -.2)], 'rl'); C.mold(q, [(y0 - .2, 0), 'smooth', (y0 - .2, .2), 'smooth', (y0 - .02, .21), 'smooth', (y0 + .02, -.1)], -w / 2 - .25, w / 2 + .25, caps='lr'); C.mold(q, [(y1 - .012, 0), 'smooth', (y1 - .012, .14), ('brick', 0, .5), (y1 + .3, .14), 'smooth', (y1 + .31, 0)], -w / 2 - .25, w / 2 + .25, caps='lr')
        tag('M', '厂房砖墩'); a = -hw
        for x, w in [(q[0], q[1]) for q in sorted(dr)] + [(hw, 0)]: q = x - w / 2 - .26 if w else hw; C.mold(g, [(0, .12), 'ash', (.52, .13), 'smooth', (.62, .02)], a, q, 1 if a == -hw else 0, 0 if w else 1); a = x + w / 2 + .26
        C.mold(g, [(6.3, .02), 'brick', (6.32, .08), ('brick', 0, .35), (6.55, .085), 'brick', (6.57, .16), ('brick', .35, .75), (6.85, .165), 'smooth', (6.87, .24), 'smooth', (7.02, .25), 'lead', (7.28, .1)], -hw, hw, 1, 1)
        for x in np.linspace(-hw + .35, hw - .35, 6 if hw > 9 else 5):
            if any(abs(x - q[0]) < q[1] / 2 + .75 for q in dr) or any(abs(x - q[0]) < q[1] / 2 + .6 for q in wn): continue
            [C.box(g, x - .34, x + .34, y, min(y + .6, 6.4), 0, .17, 'brick', faces='flr') for y in np.arange(.6, 6.3, .6)]; C.ash(g, x - .42, x + .42, 0, .62, 0, .24, faces='flru')
        if k in 'ns': gable(g, 7.05, 11.5, 4.6, R, 'poor', 'bare', .2)
        else: gutter(g, 7.3, .53, -hw, hw, R, hw - .9, 7, .26)
        if k == 'e': pipes(g, -hw + .7, hw - .7, 5.4, R, True, 'copper', .11, .22); pipes(g, -hw + 1.2, hw - .7, 5.05, R, False, 'pipe', .08, .2)
        if k == 'w': pipes(g, -hw + .5, -2.9, 4.3, R, True, 'pipe', .1, .2); pipes(g, 3.1, hw - .5, 4.3, R, True, 'copper', .08, .2)
        if k == 'n' : pipes(g, -hw + .6, -7.2, 2.2, R, True, 'copper', .09, .2)
    ridge(F((X, 0, z0), Z0).turn('y', 90), 11.9, dd + .4, R, 'poor'); tag('R', '石板屋面'); C.slopes(F((X, 0, z0), Z0).turn('y', 90), 7.3, 11.5, 4.6, dd + .4)
    for t in (-dd * .25, dd * .25): g = F((X, 11.4, z0 + t), Z0); tag('L', '屋顶风帽'); C.lathe(g, [(.55, -.3), (.55, .7), (.8, .8), (.8, .95), (.3, 1.4), (.3, 1.6), (0, 1.75)], 'plate', 10, us=.5)
    s = F((cx + 10, 0, cz - 10), Z0); tag('L', '大烟囱'); C.lathe(s, [(2.05, 0), (2.05, 1.1), (1.75, 1.35)], 'ash', 16)
    for y in (5, 9, 13, 17, 21): C.lathe(s, [(1.71, y - .14), (1.76, y - .13), (1.76, y + .13), (1.71, y + .14)], 'rust', 16)
    C.lathe(s, [(1.72, 23.6), (1.86, 23.8), (1.86, 24.3), (2.05, 24.5), (2.05, 25.3), (2.2, 25.6), (2.2, 26.0)], 'brick', 16, us=1.0); tag('M', '爬梯'); ladder(s.turn('y', 225).at(0, 0, 1.72), 1.6, 25)
    if gas:
        for x in (-9, 3):
            c = F((cx + x, 0, cz - 9.5), Z0); tag('M', '储气罐'); C.anchor = c.o; [C.lathe(c, [(5.03, y + .02), (5.05, y + .98)], 'plate', 24, us=.5) for y in range(8)]; [C.lathe(c, [(5.02, y - .06), (5.12, y - .05), (5.12, y + .05), (5.02, y + .06)], 'rust', 24) for y in (.1, 2, 4, 6, 7.9)]; P = [(5.5 * math.cos(i * 1.047), 5.5 * math.sin(i * 1.047)) for i in range(6)]; tag('L', '储气罐框架'); C.anchor = c.o
            for i in range(6):
                (xa, za), (xb, zb) = P[i], P[(i + 1) % 6]; L = math.hypot(xb - xa, zb - za); d = np.array(((xb - xa) / L, 0, (zb - za) / L)); g = F(c.w((xa, 0, za)), [d, (0, 1, 0), np.cross(d, (0, 1, 0))])
                for y in (8.5, 10.6): C.box(g, 0, L, y, y + .12, -.08, .08, 'iron', faces='fbud'); C.box(g, 0, L, y - .5, y - .4, -.05, .05, 'iron', faces='fbud'); n = 5; [C.tube(g, [(L * k / n, y - .45, 0), (L * (k + .5) / n, y + .04, 0), (L * (k + 1) / n, y - .45, 0)], .03, 'iron', 3) for k in range(n)]
                C.lathe(F(c.w((xa, 0, za)), Z0), [(.34, 0), (.34, .3), (.22, .4)], 'iron', 6); C.lathe(F(c.w((xa, 11, za)), Z0), [(.3, -.1), (.3, .06), (.14, .12), (.2, .3), (0, .48)], 'iron', 6)
            C.anchor = None
works(100, -100, True); works(100, -60, False)
# ---------- 市场 ----------
def market(cx, cz):
    for x in (-12, -4, 4, 12):
        for z in (-9, 0, 9):
            c = F((cx + x, 0, cz + z), Z0); C.anchor = c.o; tag('M', '市场铁柱'); C.lathe(c, [(.36, 0), (.36, .16), (.27, .24), (.29, .5), (.25, .56)], 'iron', 8); C.lathe(c, [(.25, 3.5), (.31, 3.56), (.26, 3.64), (.3, 4.1), (.42, 4.35), (.42, 4.58)], 'iron', 8)
            for a in range(4):
                g = c.turn('y', a * 90 + 90 * 0); ex, ez = g.R[0][0], g.R[0][2]
                if abs(x + ex * 8) > 12.1 or abs(z + ez * 9) > 9.1: continue
                C.card(g, .17, 3.3, 1.75, 4.58, 0, 'scroll')
    C.anchor = None; f = F((cx, 0, cz), Z0)
    for a in range(4): g = f.turn('y', a * 90).at(0, 0, 10.5 if a % 2 == 0 else 13.5); hw = 13.5 if a % 2 == 0 else 10.5; tag('M', '市场檐口'); C.mold(g, [(4.42, .01), 'green', (4.42, .06), 'green_m', (4.6, .1), 'green', (4.86, .12), 'lead', (4.9, -.1)], -hw, hw, 1, 1); n = round(hw * 2 / 1.9); [C.card(g, -hw + 2 * hw * (k + 1) / n, 4.44, -hw + 2 * hw * k / n, 4.08, .05, 'crest') for k in range(n)]
    for e in (-1, 1): gable(wall(cx + e * 13.5, 0, cz, e, 0), 4.6, 11, 3.6, R, 'mid', 'green', .2); gutter(wall(cx, 0, cz + e * 10.5, 0, e), 4.86, .52, -13.7, 13.7, R)
    ridge(f, 8.45, 27.4, R, 'poor'); tag('R', '石板屋面'); C.slopes(f, 4.85, 11, 3.6, 27.4); tag('S', '市场挂件')
    for z in (-9, 0, 9):
        for x in (-8, 0, 8):
            g = wall(cx + x, 0, cz + z, 0, 1); q = R.random()
            if q < .6: C.tube(g, [(-3.8, 3.45, 0), (0, 3.36, 0), (3.8, 3.45, 0)], .012, 'rope', 4); [C.card(g, u - .42, 2.72, u + .42, 3.38, .0, 'fishline') for u in (-2.2, -.9, .7, 2.3) if R.random() < .7]
            elif q < .8: C.card(g, -1.6, 2.5, 1.6, 4.45, .05, 'net')
    for x, n in ((-8, 'fish'), (0, 'anchor'), (8, 'kraken')): sg_ = wall(cx + x, 0, cz - 10.5, 0, -1); tag('S', '招牌'); [disc(sg_.at(0, 3.75, .14 if s > 0 else .06).turn('y', 0 if s > 0 else 180), .36, .02, 'sign_' + n, 16) for s in (1, -1)]; C.lathe(sg_.at(0, 3.75, .1).turn('x', 90), [(.36, -.06), (.375, 0), (.36, .06)], 'iron', 16); [C.tube(sg_, [(e * .2, 4.05, .1), (e * .2, 4.45, .1)], .01, 'iron', 4) for e in (-1, 1)]
market(60, 60)
# ---------- 公园凉亭、墓园礼拜堂 ----------
c = F((-100, 0, -20), Z0); tag('M', '凉亭')
for i in range(6): a = i * 1.047; p = c.at(math.cos(a) * 3.6, 0, math.sin(a) * 3.6); C.lathe(p, [(.24, .35), (.24, .5), (.15, .6), (.17, .85), (.13, .9)], 'iron', 7); C.lathe(p, [(.13, 2.7), (.18, 2.76), (.14, 2.84), (.26, 3.4)], 'iron', 7); g = p.turn('y', -math.degrees(a)); C.card(g, -.12, 2.6, -1.4, 3.5, 0, 'scroll')
for a in range(4): g = c.turn('y', a * 90).at(0, 0, 4.5); C.mold(g, [(3.38, -.06), 'green', (3.38, .03), 'green_m', (3.6, .08), 'lead', (3.66, -.05)], -4.5, 4.5, 1, 1); [C.card(g, -4.5 + 9 * (k + 1) / 5, 3.42, -4.5 + 9 * k / 5, 3.06, .0, 'crest') for k in range(5)]
[C.tube(c, [(ex * 4.5, 3.6, ez * 4.5), (0, 6.35, 0)], .07, 'lead', 4) for ex in (-1, 1) for ez in (-1, 1)]; C.lathe(c, [(.4, 6.0), (.45, 6.25), (.15, 6.4), (.25, 6.7), (0, 7.3)], 'lead', 8); C.lathe(c, [(4.02, 0), (4.06, .3), (4.0, .36)], 'smooth', 24)
def crypt():
    x, z = -100, -91; f = wall(x, 0, z - 3.5, 0, -1); opening(f, 0, 2.4, 2.7, 'rich', R, leaves=False); tag('M', '墓园礼拜堂'); band(f, [(-1.62, 2.2)] + gp(1.62, 1.75, 6, 0, 2.7) + [(1.62, 2.2)], [(0, .1), 'smooth', (0, .3), 'mould', (.2, .34), 'smooth', (.24, 0)])
    for g, hw in ((f, 4), (wall(x, 0, z + 3.5, 0, 1), 4), (wall(x + 4, 0, z, 1, 0), 3.5), (wall(x - 4, 0, z, -1, 0), 3.5)):
        for e in (-1, 1): C.ash(g, *((hw - .75, hw + .02) if e > 0 else (-hw - .02, -hw + .75)), 0, 3.3, 0, .42, faces='flr'); q = (hw - .75, hw + .02) if e > 0 else (-hw - .02, -hw + .75); C.quad(g, (q[0], 3.3, .45), (q[1], 3.3, .45), (q[1], 3.95, .03), (q[0], 3.95, .03), 'smooth')
        C.mold(g, [(4.0, .02), 'smooth', (4.02, .12), 'dentil', (4.2, .14), 'mould', (4.46, .4)], -hw, hw, 1, 1)
        if g is not f: C.mold(g, [(0, .1), 'ash', (.5, .11), 'smooth', (.6, .02)], -hw, hw, 1, 1)
    for e in (-1, 1): gable(wall(x, 0, z + e * 3.5, 0, e), 4.25, 4.5, 3, R, 'rich', 'cream', .3); cross(F((x, 7.45, z + e * 3.6), Z0), 1.1, 'smooth'); lancet(wall(x + e * 4, 0, z, e, 0), 1.3, 2.6, .5, .85, .05); C.quad(wall(x + e * 4, 0, z, e, 0), (-.5, 1.3, .06), (.5, 1.3, .06), (.5, 2.6, .06), (-.5, 2.6, .06), 'glass', 0, 1.3)
    ridge(F((x, 0, z), Z0).turn('y', 90), 7.5, 7.6, R, 'rich'); tag('R', '石板屋面'); C.slopes(F((x, 0, z), Z0).turn('y', 90), 4.5, 4.5, 3, 7.6); ivy(wall(x + 4, 0, z, 1, 0), 2.0, 0, 1.4, 3.4, R); ivy(f, -2.9, 0, 1.2, 2.6, R)
crypt()
# ---------- 灯塔 ----------
c = F((108, 0, 86), Z0); tag('L', '灯塔'); C.lathe(c, [(4.75, 0), (4.75, 1.2), (4.45, 1.5)], 'ash', 24); [C.lathe(c, [(4.41, y - .2), (4.56, y - .15), (4.58, y + .15), (4.41, y + .25)], 'mould', 24) for y in (6.2, 12.2)]; C.lathe(c, [(4.41, 17.4), (4.55, 17.6), (4.55, 18.0), (4.9, 18.5), (5.1, 19.0), (5.12, 19.55), (4.9, 19.56)], 'smooth', 24)
[C.tube(c, [(2.28 * math.cos(a), 19.5, 2.28 * math.sin(a)), (2.28 * math.cos(a), 22.1, 2.28 * math.sin(a))], .05, 'brass', 4) for a in np.linspace(0, 2 * PI, 10, endpoint=False)]; [C.lathe(c, [(2.24, y - .05), (2.34, y), (2.24, y + .05)], 'brass', 20) for y in (19.6, 20.8, 22.05)]; C.lathe(c, [(2.9, 22.1), (2.95, 22.5), (2.8, 22.56)], 'copper', 20); C.lathe(c, [(.4, 24.7), (.45, 25.0), (.2, 25.2), (.35, 25.6), (0, 26.2)], 'copper', 8)
for k in range(24): g = c.turn('y', k * 15); C.card(g, -.65, 19.55, .65, 20.55, 4.95, 'guard'); (k % 2) or corbel(g.at(0, 0, 4.36), 0, 17.7, .3, .9, 0, .55)
for a, y in ((200, 4.2), (250, 9), (200, 14)): g = c.turn('y', a).at(0, y, 4.36); C.card(g, -.4, 0, .4, 1.1, .06, 'dormL'); C.frame(g, -.58, -.05, .58, 1.2, [(0, -.1), 'smooth', (0, .2), 'smooth', (.18, .2), 'smooth', (.18, .05)]); C.box(g, -.7, .7, -.18, -.05, -.1, .28, 'smooth', faces='flrud')
doorset(c.turn('y', 225).at(0, 0, 4.3), dict(cls='mid', hood=0), R, 3, 'bare', None)
# ---------- 码头：吊机、栈桥、系船柱 ----------
for x in (-50, 12):
    p = F((x, 0, 89), Z0); tag('L', '吊机')
    for a in range(4):
        g = p.turn('y', a * 90).at(0, 0, .7)
        [C.box(g, *((.56, .74) if e > 0 else (-.74, -.56)), 0, 9, 0, .035, 'plate', faces='f' + ('l' if e > 0 else 'r')) for e in (-1, 1)]
        for y in (.9, 2.7, 4.5, 6.3, 8.1): C.box(g, -.74, .74, y - .1, y + .1, 0, .045, 'plate', 'iron', faces='fud')
        for k, y in enumerate((1.0, 2.8, 4.6, 6.4)): [C.box(g.at(0, y + .8, 0).turn('z', e * 50), -.95, .95, -.05, .05, .005, .03 + .008 * (e > 0), 'iron', faces='fud') for e in (-1, 1)]
    C.mold4(p, .7, .7, [(0, .5), 'plate', (.35, .5), 'iron', (.42, .42), 'iron', (.5, .05)]); [C.lathe(p.at(ex * 1.05, .38, ez * 1.05), [(.07, 0), (.07, .09), (0, .1)], 'rust', 6) for ex in (-1, 1) for ez in (-1, 1)]
    b = F((x, 9.0, 92), Z0)
    for e in (-1, 1):
        g = b.side(e).at(0, 0, .5); C.box(g, -5.5, 5.5, -.02, .16, 0, .05, 'plate', 'iron', faces='fudlr'); C.box(g, -5.5, 5.5, .74, .92, 0, .05, 'plate', 'iron', faces='fudlr'); [C.box(g.at(-5.0 + k * 1.0, .45, 0).turn('z', 45 if k % 2 else -45), -.42, .42, -.05, .05, .0, .03, 'iron', faces='fud') for k in range(11)]
        [C.tube(p, [(e * .4, 5.6, .7), (e * .4, 8.98, 4.2)], .09, 'plate', 5)]
    C.box(b, -.56, .56, -.03, .95, -5.62, -5.5, 'plate', faces='blrud'); C.box(b, -.56, .56, -.03, .95, 5.5, 5.6, 'plate', faces='flrud'); C.box(b, -.6, .6, -.5, .2, -5.3, -4.2, 'rust', faces='fblrd')   # 配重
    w = F((x, 0, 97), Z0); [C.lathe(w.at(e * .16, 9.0, 0).turn('z', 90), [(.1, -.04), (.36, -.05), (.32, 0), (.36, .05), (.1, .04)], 'iron', 14) for e in (-1, 1)]; C.box(w, -.3, .3, 8.8, 9.2, -.06, .06, 'iron', faces='fblrd'); tag('M', '吊钩'); C.tube(w, [(.09, 4.4, 0), (.09, 9, 0)], .02, 'rope', 4); C.tube(w, [(-.09, 4.4, 0), (-.09, 9, 0)], .02, 'rope', 4); C.box(w, -.17, .17, 3.85, 4.5, -.12, .12, 'rust', faces='fblrud'); C.tube(w, [(0, 3.9, 0), (0, 3.6, 0), (.17, 3.45, 0), (.2, 3.25, 0), (.06, 3.08, 0), (-.13, 3.14, 0), (-.18, 3.3, 0)], .05, 'iron', 6, cap=True)
    tag('M', '绞盘'); g = p.side(1).at(0, 1.35, .75); [C.lathe(g.at(0, 0, .1).turn('x', 90), [(.1, -.02), (.5, 0), (.52, .03), (.5, .07), (.1, .09)], 'rust', 18)]; C.lathe(g.at(0, 0, .2).turn('x', 90), [(.22, 0), (.22, .42)], 'rope', 10); C.lathe(g.at(0, 0, .6).turn('x', 90), [(.3, 0), (.3, .04), (0, .06)], 'iron', 12); [C.box(g.at(0, 0, .1).turn('z', k * 22.5), .49, .56, -.03, .03, 0, .06, 'rust', faces='frud') for k in range(16)]; C.tube(p, [(1.05, 1.55, .1), (.75, 8.8, .3)], .015, 'rope', 3)
P_ = [p for p in D['parts'] if p['s'] == 'cyl' and p['m'] == 'plank' and p['d'][0] == .22]
for p in P_:   # 栈桥木桩：铁箍、缆绳
    c = F((p['p'][0], .8, p['p'][2]), Z0); tag('M', '木桩'); C.lathe(c, [(.225, -.2), (.245, -.19), (.245, -.09), (.225, -.08)], 'rust', 9); C.lathe(c, [(.25, .0), (.25, .03), (0, .09)], 'lead', 9)
    if R.random() < .55: tag('S', '缆绳'); [C.tube(c, [(.245 * math.cos(a), -.36 - k * .075 + .02 * math.sin(a + k), .245 * math.sin(a)) for a in np.linspace(0, 2 * PI, 10)], .036, 'rope', 5) for k in range(3)]
for x in (-90, -30, 30, 90):
    for s in (-1, 1):
        zs = [z for z in np.arange(97, 117, 5)]; tag('S', '缆绳'); [C.tube(F((x + s * 4, 0, 0), Z0), [(0, .52 - .34 * math.sin(PI * t), a + 5 * t) for t in np.linspace(0, 1, 9)], .032, 'rope', 5) for a in zs[:-1]]; g = wall(x + s * 4, 0, 105, s, 0); tag('M', '栈桥边梁'); C.box(g, -11.6, 11.8, -.36, .04, 0, .09, 'plank', 'bare', faces='fud')
    g = wall(x, 0, 117.5, 0, 1); C.box(g, -4, 4, -.36, .04, 0, .09, 'plank', 'bare', faces='fudlr'); tag('S', '缆绳'); c = F((x - 2.9 * (1 if x > 0 else -1), .012, 107), Z0); [C.tube(c, [((.42 - k * .008) * math.cos(a), .035 + k * .06, (.42 - k * .008) * math.sin(a)) for a in np.linspace(0, 2 * PI, 15)], .036, 'rope', 5) for k in range(4)]
for x in np.arange(-108, 105, 12.0):   # 岸壁：铸铁系船柱、铁环
    if any(abs(x - q) < 5.5 for q in (-90, -30, 30, 90)) or any(abs(x - q) < 2 for q in (-50, 12)): continue
    c = F((x, .14, 94.35), Z0); tag('M', '系船柱'); C.lathe(c, [(.26, 0), (.26, .05), (.15, .12), (.13, .34), (.24, .44), (.24, .52), (.12, .6), (0, .62)], 'iron', 10); g = wall(x + 3, -.5, 94.7, 0, 1); C.tube(g, [(.16 * math.sin(a), -.16 + .16 * math.cos(a), .06) for a in np.linspace(0, 2 * PI, 11)], .022, 'rust', 5)
tag('M', '岸壁'); g = wall(0, 0, 93.9, 0, -1); [C.mold(F((x0_, 0, 94.3), Z0).at(0, 0, .4), [(-.1, .0), 'smooth', (-.1, .06), 'smooth', (.14, .06), 'smooth', (.165, .03), 'ash', (.165, -.8), 'smooth', (.02, -.83)], 0, 24) for x0_ in np.arange(-120, 119, 24)]
for x, z, s in ((-79, 107, 1), (-18, 108, 1.2), (43, 106, .9), (78, 108, 1.1)):   # 渔船
    d = 2.9 * s - 1.7; c = F((x, d, z), Z0); cab = F((x, d, z + 3.6 * s), Z0); hw, hd = 1.55 * s, 1.7 * s; tag('M', '渔船'); C.mold4(cab, hw, hd, [(1.72, .0), 'ox', (1.72, .06), 'ox_m', (1.86, .1)]); C.frame(cab.turn('y', 180).at(0, .7, hd), -.45, -.08, .45, .63, [(0, 0), 'cream', (0, .09), 'cream_m', (.1, .1), 'cream', (.1, .02)]); [(C.card(g_ := cab.side(e).at(0, .75, hw), -.4, 0, .4, .6, .02, 'dormL' if R.random() < .5 else 'dormD'), C.frame(g_, -.5, -.08, .5, .68, [(0, 0), 'cream', (0, .07), 'cream_m', (.1, .08), 'cream', (.1, .02)])) for e in (-1, 1)]; C.lathe(cab.at(hw * .55, 2.0, .5 * s), [(.16, 0), (.16, 1.0), (.2, 1.02), (.2, 1.12), (0, 1.14)], 'pipe', 9)
    m = c.at(0, 0, -1.4 * s); [C.lathe(m, [(.18, y - .06), (.215, y - .05), (.215, y + .05), (.18, y + .06)], 'iron', 8) for y in (1.0, 6.2, 7.1, 9)]; C.lathe(m, [(.2, 9.45), (.24, 9.55), (0, 9.8)], 'brass', 8); [C.tube(m, [(e * 2.6, 6.68, 0), (0, 9.3, 0)], .035, 'rope', 4) for e in (-1, 1)]; C.tube(m, [(0, 9.3, 0), (0, 1.6, -5.6 * s)], .035, 'rope', 4); [C.tube(m, [(-2.3 + k * .75, 5.85, .22), (-2.3 + k * .75, 6.3, .26), (-2.3 + k * .75, 6.72, 0)], .025, 'rope', 3) for k in range(7)]
# ---------- 街拱 ----------
for a in D['arches']:
    f0 = F((a['x'], 0, a['z']), Z0).turn('y', 90 if a['alongX'] else 0); A = seg(2.42, .93, 10, 0, 3.3); tag('M', '街拱')
    for s in (0, 180):
        g = f0.turn('y', s).at(0, 0, .85); fillup(g, A, 4.75, .03, 'ash'); band(g, A, [(0, -.86), 'smooth', (0, .09), ('rough', 0, 1), (.48, .1), 'smooth', (.5, .03)]); keystone(g, 4.29, .66, .5, .02, .26, True)
        C.mold(g, [(5.55, -.06), 'smooth', (5.55, .02), 'mould', (5.75, .08), 'smooth', (5.9, -.06)], -4.3, 4.3); C.mold(g, [(6.35, -.06), 'smooth', (6.36, .05), 'dentil', (6.55, .06), 'smooth', (6.57, .18), 'mould', (6.82, .26), 'smooth', (6.9, .0)], -4.3, 4.3)
        for e in (-1, 1): [C.quad(g, (e * 3.35 - .95, y, .03), (e * 3.35 + .95, y, .03), (e * 3.35 + .95, y + .5, .03), (e * 3.35 - .95, y + .5, .03), 'rough', k * .5, k * .5 + 1.9) for k, y in enumerate((.55, 1.05, 1.55, 2.05, 2.55, 3.05))]; C.mold(g, [(3.52, .0), 'smooth', (3.55, .1), 'mould', (3.75, .16), 'smooth', (3.88, .02)], e * 3.35 - .96, e * 3.35 + .96, caps='lr'); C.mold(g, [(0, .16), 'ash', (.48, .17), 'smooth', (.6, .02)], e * 3.35 - .97, e * 3.35 + .97, caps='lr')
        if R.random() < .6: ivy(g, R.choice((-3.3, 3.3)), .3, 1.3, 5.5, R)
    ridge(f0, 7.75, 8.6, R, 'poor'); tag('R', '石板屋面'); C.slopes(f0, 6.85, 1, .9, 8.6); tag('M', '街拱'); [spike(f0.at(e * 3.9, 6.85, 0), .7, 2.4, 'smooth', 2) for e in (-1, 1)]
# ---------- 城墙 ----------
W_ = [wall(0, 0, -118.4, 0, 1), wall(118.4, 0, -13, -1, 0), wall(-118.4, 0, -13, 1, 0)]
for g, hw in zip(W_, (118, 106, 106)):
    n = int(hw * 2 / 12); tag('L', '城墙')
    for k in range(n):
        a, b = -hw + 2 * hw * k / n, -hw + 2 * hw * (k + 1) / n; C.mold(g, [(8.4, .02), 'smooth', (8.42, .14), 'mould', (8.65, .22), 'smooth', (8.95, .24), 'smooth', (9.02, .0)], a, b); m = 5; [C.ash(g, a + (b - a) * (i + .2) / m, a + (b - a) * (i + .78) / m, 9.0, 9.95, -.45, .1, faces='flrub') for i in range(m)]
        C.mold(g, [(0, .22), 'ash', (1.0, .24), 'smooth', (1.2, .02)], a, b)
for p in D['parts']:
    if p['m'] == 'castle' and p['d'][1] == 10 and p['c'] == 0x57504a: c = F((p['p'][0], 0, p['p'][2]), Z0); hx, hz = p['d'][0] / 2, p['d'][2] / 2; tag('L', '城墙'); C.mold4(c, hx, hz, [(9.7, .0), 'smooth', (9.72, .12), 'smooth', (10.0, .13), 'smooth', (10.7, -.55)]); C.mold4(c, hx, hz, [(0, .26), 'ash', (1.05, .28), 'smooth', (1.3, .0)]); C.mold4(c, hx, hz, [(5.4, 0), 'smooth', (5.42, .07), 'smooth', (5.6, .08), 'smooth', (5.75, .0)])
# ---------- 后巷晾衣绳 ----------
ROW = {}
for h in D['houses']: ROW.setdefault((round(h['x'], 1), round((h['z'] - h['f'] * 10.6), 1)), {})[h['f']] = h
for (x, cz), q in sorted(ROW.items()):
    if len(q) < 2 or R.random() > {'poor': .85, 'mid': .55, 'rich': .2}[klass(x, cz)]: continue
    for t in range(R.choice((1, 1, 2))): y = R.choice((4.35, 7.3)); y = 4.35 if min(h['H'] for h in q.values()) < 8 else y; xx = x + R.uniform(-3.6, 3.6); laundry((xx, y, cz - 5.55), (xx + R.uniform(-.8, .8), y + R.uniform(-.1, .2), cz + 5.55), R)
