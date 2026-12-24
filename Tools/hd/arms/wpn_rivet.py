"""铆工的蒸汽战锤：锻铁锤头（一头平锤面、一头蒸汽缸）、柄上主汽缸、活塞杆、铜管、压力表、缠皮握柄。先跑 dial.py 画表盘。"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from parts import *
def build(out, size, samples):
    b = Bin(); fe = iron(); pol = iron('polish', (.22, .215, .205), (.40, .395, .385), .36); br = brass(); cu = copper(); lea = hide('wrapm', (.095, .05, .03), (.24, .14, .08), (.3, .2, .1), k=8., rough=.58, flat=False); rng = np.random.default_rng(4)
    # 柄：尾帽、钢芯、两段缠皮
    revs(b, [(0, -.281), (.010, -.280), (.0175, -.274), (.0195, -.264), (.0195, -.250), (.0215, -.248), (.0215, -.240), (.0165, -.236), (.0165, -.228)], 18, fe)
    bolt(b, (0, 0, -.279), (0, 0, -1), .0075, br, hexa=True)
    revs(b, [(.0150, -.232), (.0150, .45)], 14, fe, lv=1, low=[(.0150, -.232), (.0150, -.10), (.0150, .1), (.0150, .45)])
    def wrap(z0, z1, r, sg):
        nz = int((z1 - z0) / .0002); zs = np.linspace(z0, z1, nz); a = np.linspace(0, 2 * np.pi, 160, endpoint=False); Z, A = np.meshgrid(zs, a, indexing='ij'); t = (Z - z0) / (z1 - z0); q = (Z / .0185 - sg * A / (2 * np.pi)) % 1; h = .0022 * (1 - q) ** .7 - .0010 * np.exp(-(np.minimum(q, 1 - q) / .035) ** 2) + .00035 * fbm(np.stack([np.cos(A), np.sin(A), Z * 60], -1).reshape(-1, 3), 3).reshape(A.shape) - .0005 * np.clip(ridge(np.stack([np.cos(A) * 1.4, np.sin(A) * 1.4, Z * 110], -1).reshape(-1, 3), 2).reshape(A.shape) - .5, 0, 1); R_ = r + h; o = make(np.stack([R_ * np.cos(A), R_ * np.sin(A), Z], -1).reshape(-1, 3), grid(160, nz), 'wrap'); attr(o, 'rest', np.stack([A * .02, Z, 0 * Z], -1).reshape(-1, 3)); b.add(rev([(r + .0012, z) for z in np.linspace(z0, z1, 6)], 18), o, None, lea)
    wrap(-.225, .100, .0168, 1); wrap(.185, .395, .0168, -1)
    ringp = lambda z, k=1.: [(.0150, z - .010), (.0205 * k, z - .010), (.0215 * k, z - .008), (.0205 * k, z - .005), (.0205 * k, z + .005), (.0215 * k, z + .008), (.0205 * k, z + .010), (.0150, z + .010)]
    for z in (.108, .177, .402): revs(b, ringp(z), 18, br)
    for z in (.128, .143, .158): revs(b, [(.0150, z - .005), (.0185, z - .0045), (.0185, z + .0045), (.0150, z + .005)], 16, fe)
    # 主汽缸
    def barrel(P, N):
        r = np.hypot(P[:, 0], P[:, 1]); a = np.arctan2(P[:, 1], P[:, 0]); z = P[:, 2]; m = (np.abs(r - .0345) < .0006); h = .00035 * fbm(np.stack([np.cos(a), np.sin(a), z * 30], 1) * 2.5, 2) - .0016 * np.clip(pnoise(np.stack([np.cos(a), np.sin(a), z * 30], 1) * 1.7 + 8) - .40, 0, 1)
        for c in (.4685, .4715, .5570, .5600, .5785, .5815, .6790, .6820): h = h - .0009 * np.exp(-((z - c) / .0006) ** 2)
        b = np.abs(z - .5145) - .0150; d = (a - math.radians(90) + np.pi) % (2 * np.pi) - np.pi; u = d * .0345; pl = np.maximum(np.abs(u) - .0215, b); h = h + .0014 * sstep(.0004, -.0004, pl) - .0008 * np.exp(-((pl + .0020) / .0004) ** 2); return P + N * (h * m)[:, None]
    revs(b, [(.014, .418), (.030, .420), (.0425, .426), (.0435, .428), (.0435, .437), (.0425, .439), (.0345, .440), (.0345, .455), (.0365, .456), (.0365, .462), (.0345, .463), (.0345, .565), (.0365, .566), (.0365, .572), (.0345, .573), (.0345, .690), (.0425, .691), (.0435, .693), (.0435, .702), (.0425, .704), (.028, .706), (.019, .712), (.019, .726), (.0125, .728)], 22, br, sculpt=barrel)
    for z, s in ((.4395, 1), (.6905, -1)):
        for i in range(8): a = i * math.pi / 4 + .39; bolt(b, (.0388 * math.cos(a), .0388 * math.sin(a), z), (0, 0, s), .0038, fe, turn=rng.random())
    for x in (-1, 1):   # 纵向加固铁条与铆钉
        a = math.radians(90 + 90 * x + (28 if x < 0 else -28)); T = Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((.0357, 0, .515)); boxes(b, (.0035, .013, .100), .0008, fe, T, cuts=20)
        for z in np.linspace(.472, .558, 5): p = Matrix.Rotation(a, 3, 'Z') @ Vector((.0374, 0, z)); bolt(b, p, (math.cos(a), math.sin(a), 0), .0030, br, .0020, hexa=False)
    for u in (-.018, .018):
        for z in (.5025, .5265): t = math.radians(90) + u / .0345; bolt(b, (.0356 * math.cos(t), .0356 * math.sin(t), z), (math.cos(t), math.sin(t), 0), .0019, fe, .0014, hexa=False)
    revs(b, [(.0100, .72), (.0100, .85)], 14, pol, lv=1)
    for a in (45, 135, 225, 315): x, y = .030 * math.cos(math.radians(a)), .030 * math.sin(math.radians(a)); revs(b, [(.0042, .70), (.0042, .85)], 8, pol, Matrix.Translation((x, y, 0)), lv=1); bolt(b, (x, y, .7035), (0, 0, 1), .0062, fe)
    # 压力表，朝玩家（+Y）
    T = at((0, .034, .632), (0, 1, 0), (1, 0, 0)); revs(b, [(.008, -.004), (.008, .010), (.0115, .011), (.0115, .015), (.008, .016), (.008, .020)], 10, br, T)
    revs(b, [(.010, .018), (.0245, .019), (.0268, .022), (.0268, .036), (.0290, .0375), (.0295, .0400), (.0280, .0425), (.0252, .0425), (.0248, .0405)], 24, br, T)
    dial(b, T @ Matrix.Translation((0, 0, .0400)), .0252)
    # 铜管：汽缸到锤头，另一根绕到尾部阀门
    for s in (-1, 1):
        P = [(s * .034, .010, .475), (s * .056, .014, .475), (s * .056, .014, .66), (s * .047, .020, .74), (s * .047, .020, .86)]; C = smooth_path(P, 7, .018); b.add(tube(C, .0056, 9), tube(dense(C, 260), .0056, 28), None, cu)
        for p, z in (((s * .040, .0112, .475), (s, .15, 0)), ((s * .056, .014, .560), (0, 0, 1)), ((s * .047, .020, .845), (0, 0, 1))): revs(b, [(.0055, -.006), (.0088, -.006), (.0094, -.0045), (.0094, .0045), (.0088, .006), (.0055, .006)], 6, br, at(p, z), nh=6, lv=1, w=.0004)
    boxes(b, (.118, .006, .010), .0012, fe, Matrix.Translation((0, .012, .600)), cuts=10) if 0 else None
    C = smooth_path([(-.010, .032, .69), (-.010, .046, .72), (-.020, .050, .78), (-.020, .046, .86)], 7, .02); b.add(tube(C, .0036, 7), tube(dense(C, 200), .0036, 20), None, cu)
    # 锤头：铆接铁箱
    def cast(P, N): return P + N * (.0009 * fbm(P * 45, 3) - .0011 * np.clip(pnoise(P * 85 + 4) - .45, 0, 1) * 2)[:, None]
    zc = .915; boxes(b, (.118, .092, .130), .007, fe, Matrix.Translation((0, 0, zc)), cuts=70, sculpt=cast)
    for x in (-.046, .046):   # 两道黄铜箍
        for (sx, sy, sz), p in (((.016, .0035, .132), (x, .0470, zc)), ((.016, .0035, .132), (x, -.0470, zc)), ((.016, .0975, .0035), (x, 0, zc + .0660)), ((.016, .0975, .0035), (x, 0, zc - .0660))): boxes(b, (sx, sy, sz), .0008, br, Matrix.Translation(p), cuts=24)
        for y in (-1, 1):
            for z in np.linspace(-.052, .052, 5): bolt(b, (x, y * .0488, zc + z), (0, y, 0), .0036, fe, .0024, hexa=False)
    # 铭牌
    for y in (-1, 1):
        def plate(P, N, y=y): r = np.hypot(P[:, 0], P[:, 1] * 1.0); k = np.abs(P[:, 2]) > 0; a = np.arctan2(P[:, 1], P[:, 0]); g = ((r > .0150) & (r < .0205)) * np.sign(np.sin(a * 12)); return P + np.array([0, 0, 1.]) * ((P[:, 2] > 0) * (.0011 * (g > 0) + .0013 * (r < .0150) - .0022 * (r < .0065) + .0010 * (np.maximum(np.abs(P[:, 0]) / .0265, np.abs(P[:, 1]) / .0375) > .93)))[:, None]
        boxes(b, (.056, .078, .003), .001, br, at((0, y * .0472, zc), (0, y, 0), (1, 0, 0)), cuts=170, sculpt=plate)
        for x in (-.0235, .0235):
            for z in (-.0345, .0345): bolt(b, (x, y * .0488, zc + z), (0, y, 0), .0026, fe, .0018, hexa=False)
    # 平锤面（-X）：砸出来的凹坑和卷边
    cr = [(rng.normal(0, .017), rng.normal(0, .017), rng.uniform(.004, .010), rng.uniform(.0010, .0030)) for _ in range(30)]; ed = [(rng.uniform(0, 6.28), rng.uniform(.08, .2), rng.uniform(.0022, .0055)) for _ in range(16)]
    def smash(P, N):
        P = P.copy(); f = P[:, 2] > .0905; r = np.hypot(P[:, 0], P[:, 1]); a = np.arctan2(P[:, 1], P[:, 0]); h = np.zeros(len(P))
        for x, y, w, d_ in cr: q = np.hypot(P[:, 0] - x, P[:, 1] - y) / w; h -= d_ * np.exp(-q ** 4) - d_ * .3 * np.exp(-((q - 1.15) / .2) ** 2)
        P[:, 2] += np.where(f, h * sstep(.047, .040, r) - .0006 * np.clip(ridge(P * [60, 60, 0] + 3, 3) - .5, 0, 1), 0)
        for t, w, d_ in ed: e = np.exp(-(((a - t + np.pi) % (2 * np.pi) - np.pi) / w) ** 2) * sstep(.060, .0905, P[:, 2]) * sstep(.030, .046, r); P[:, 2] -= e * d_; P[:, :2] *= (1 - e * d_ * 8)[:, None]
        return cast(P, N)
    prof = [(.030, -.004), (.036, .000), (.036, .016), (.040, .020), (.040, .026), (.034, .031), (.034, .040), (.0455, .056), (.0490, .062), (.0495, .080), (.0480, .0885), (.0455, .0920), (.030, .0926), (0, .0930)]; hp = hard(prof[:-2], .0009) + [(r, .0922 + (.0455 - r) * .018) for r in np.linspace(.043, .002, 26)] + [(0, .0930)]; h = subdiv(rev(hp, 110), 1); setv(h, smash(verts(h), normals(h))); l_ = rev(prof, 44); setv(l_, smash(verts(l_), normals(l_))); b.add(l_, h, at((-.058, 0, zc), (-1, 0, 0)), pol)
    # 另一头（+X）：蒸汽推进缸，螺栓端盖、泄汽嘴
    revs(b, [(.030, -.002), (.044, .000), (.045, .002), (.045, .009), (.044, .011), (.037, .012), (.037, .022), (.0395, .023), (.0395, .028), (.037, .029), (.037, .038), (.0395, .039), (.0395, .044), (.037, .045), (.037, .058), (.0445, .059), (.0455, .061), (.0455, .069), (.0445, .071), (.034, .073), (.026, .080), (.014, .084), (0, .085)], 26, br, at((.058, 0, zc), (1, 0, 0)))
    for i in range(8): a = i * math.pi / 4; bolt(b, (.058 + .0705, .0398 * math.cos(a), zc + .0398 * math.sin(a)), (1, 0, 0), .0042, fe)
    bolt(b, (.058 + .083, 0, zc), (1, 0, 0), .0095, fe, .008)
    for s in (-1, 1): revs(b, [(.0058, -.01), (.0058, .012), (.0075, .013), (.0085, .022), (.0070, .022), (.0055, .014), (0, .013)], 10, cu, at((.095, s * .034, zc + .034), (.35, s * .8, .75)))
    # 顶上的安全阀
    revs(b, [(.016, -.004), (.016, .004), (.010, .006), (.010, .014), (.013, .016), (.013, .020), (.0075, .022), (.0055, .034), (.0035, .038), (0, .039)], 14, br, Matrix.Translation((0, 0, .981)))
    return finish(b, out, 'hammer', 'wpn_rivet', size, samples, extrude=.0035, ray=.009)
if __name__ == '__main__': reset(3); q = 'fast' in sys.argv; build(os.path.join(sys.argv[sys.argv.index('--') + 1], 'wpn_rivet'), *((1024, 6) if q else (2048, 8)))
