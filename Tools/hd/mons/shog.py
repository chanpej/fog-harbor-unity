"""修格斯 mon_shog：静态网格。游戏里沿顶点法线蠕动，所以低模用“整团肉的平滑法线”当自定义法线：眼、牙、骨头跟着肉一起动，不会各自胀缩开裂；细节全交给法线贴图。
空间与 body('shog') 相同：正面朝 +Y，底在 z≈-0.2。"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mlib import *; from prop import *; from fish import show
R_ = np.random.default_rng(90)
def macro():
    """整体轮廓：歪斜的肉山，下面摊开"""
    M = Sculpt(); B = lambda c, r, k=.22: M.ball(c, r, k, False)
    B((0, .02, .55), (1.00, .98, .80)); B((.04, .03, 1.10), (.92, .88, .70)); B((.06, .02, 1.62), (.66, .64, .50)); B((.02, .10, 1.92), (.34, .34, .24), .2); B((-.55, .30, 1.05), (.50, .48, .46)); B((.62, .22, 1.20), (.44, .46, .42)); B((.42, -.45, .95), (.55, .52, .52)); B((-.42, -.42, .85), (.62, .58, .60)); B((.0, .62, .78), (.60, .50, .56)); B((-.60, .55, .45), (.46, .44, .40)); B((.66, .60, .38), (.46, .44, .36)); B((-.30, .20, 1.72), (.36, .36, .34), .15)
    B((0, .05, .02), (1.26, 1.24, .20), .2)
    for i in range(11): a = i / 11 * 2 * np.pi + R_.uniform(-.2, .2); L = R_.uniform(1.22, 1.40); w = R_.uniform(.09, .15); M.tube([(math.sin(a) * .7, math.cos(a) * .7, .42, w * 1.5), (math.sin(a + .05) * 1.02, math.cos(a + .05) * 1.02, .14, w * 1.1), (math.sin(a + .14) * L, math.cos(a + .14) * L, -.02, w * .5)], .14, False, n=9)
    M.custom(lambda P: P[..., 2] + .195, .03, '-'); return M
class Shog:
    def __init__(s):
        s.M = macro(); s.S = Sculpt(); s.S.P = list(s.M.P); s.eyes = []; s.mouths = []; s.items = []; s.teeth = []; s.used = []; s.L = Sculpt(); s.lid = Sculpt(); s.lip = Sculpt(); s.cav = Sculpt(); s.skip = {}; s.rolls()
        # 口：正面一张斜裂的大嘴，其余散布
        for az, z, tilt, a, b, dp in ((.05, .98, .55, .46, .175, .34), (-1.05, .60, -.4, .27, .10, .2), (1.15, .72, 1.2, .25, .095, .2), (.62, 1.62, .15, .20, .075, .15), (2.6, .95, .7, .33, .12, .24), (-2.35, 1.25, -.6, .22, .085, .16), (-.62, 1.50, 1.45, .17, .07, .13)): s.mouth(az, z, tilt, a, b, dp)
        s.debris()
        big = [(-.48, 1.20, .150), (.52, 1.22, .125), (.20, 1.62, .115), (-.10, .50, .10), (.72, .42, .105), (-.95, 1.05, .11), (1.75, 1.15, .135), (-1.75, .85, .13), (3.0, 1.45, .12), (-2.75, .55, .12), (2.1, .55, .095), (-.25, 1.86, .085), (.95, 1.45, .10), (-.20, .72, .075), (.28, .52, .12), (-.80, 1.45, .095), (.02, 1.36, .105), (-.62, .80, .125), (2.6, 1.6, .10), (-2.0, 1.4, .115)]
        for az, z, r in big: s.eye(az, z, r)
        n = 0
        for _ in range(900):
            if n >= 46: break
            front = R_.random() < .62; az = R_.normal(0, .75) if front else R_.uniform(-3.14, 3.14); n += bool(s.eye(az, R_.uniform(.18, 2.0), .024 + .062 * R_.random() ** 1.8))
        log('眼', len(s.eyes), '牙', len(s.teeth), '杂物', len(s.items)); s.L.P = [q for q in (s.skip.get(i, p) for i, p in enumerate(s.S.P)) if q is not None] + [p for i in s.items for p in i[0].P]
        for p, d, r in s.eyes: pass
    def hit(s, az, z, S=None):
        """从中轴往外找到肉团表面"""
        d = V3((math.sin(az), math.cos(az), 0)); t = np.linspace(1.75, 0, 500); D = (S or s.M).at((V3((0, .03, z)) + d * t[:, None]).astype(F), .4); p = V3((0, .03, z)) + d * t[np.argmax(D < 0)]; return p, s.nrm(p[None])[0]
    def nrm(s, P, e=.02):
        P = np.asarray(P, F); g = np.stack([s.M.at(P + V3(o) * e, .9) - s.M.at(P - V3(o) * e, .9) for o in np.eye(3)], -1); return unit(g + 1e-6 * P)
    def free(s, p, r, gap=1.): return all(np.linalg.norm(p - q) > (r + t) * gap for q, t in s.used)
    def rolls(s):   # 下坠的肉褶
        for i in range(26):
            a0 = R_.uniform(-3.14, 3.14); z0 = R_.uniform(.15, 1.75); w = R_.uniform(.35, .9); pts = []
            for t in np.linspace(-1, 1, 6): p, n = s.hit(a0 + t * w * .5, z0 - .14 * (1 - t * t) + R_.normal(0, .02)); pts.append((*(p - n * .02), R_.uniform(.030, .062) * (1.05 - abs(t) ** 3)))
            s.S.tube(pts, .07, False, n=13)
        for i in range(34): p, n = s.hit(R_.uniform(-3.14, 3.14), R_.uniform(.1, 1.95)); r = R_.uniform(.04, .13); s.S.ball(p - n * r * .3, r, .07, False)
    def eye(s, az, z, r):
        p, n = s.hit(az, z, s.S)
        if not s.free(p, r * 1.45): return False
        s.used.append((p, r * 1.45)); d = unit(n + V3((0, .35, .02)) * (n[1] > -.2) + R_.normal(0, .16, 3)); c = p - n * r * .12; u = unit(np.cross(d, (0, 0, 1))); v = np.cross(d, u); i0 = len(s.S.P); s.S.ball(p - n * r * .55, r * 1.42, r * .7, False); s.S.ball(c, r * .985, .003, False, '-'); op = R_.uniform(.62, .95); lid = []
        for a in np.linspace(0, 2 * np.pi, 15): q = u * math.cos(a) + v * math.sin(a) * (op if r > .03 else 1); h = math.sqrt(max(0, 1 - (q @ q) * .93)); lid.append((*(c + (q * .965 + d * h * .62) * r * 1.05), r * .155))
        s.S.tube(lid, r * .16, False, n=43); s.lid.tube(lid, .001, False, n=29); s.S.tube([(*(c + V3(q[:3]) * 0 + (V3(q[:3]) - c) * 1.17 - d * r * .22), r * .13) for q in lid], r * .2, False, n=29); s.eyes.append((c, d, r))
        s.skip.update({i: None for i in range(i0, len(s.S.P))}); s.skip[i0] = Sculpt().ball(p - n * r * .55, r * 1.22, r * .7, False).P[0]   # 低模里只留鼓包，眼球是干净的球冠，眼睑交给法线
        return True
    def mouth(s, az, z, tilt, a, b, dp):
        p, n = s.hit(az, z); h = unit(np.cross((0, 0, 1), n)); w = np.cross(n, h); u = h * math.cos(tilt) + w * math.sin(tilt); v = np.cross(n, u); s.used.append((p, a * .95)); s.used += [(p + u * a * k, b * 1.4) for k in (-.8, .8)]
        def on(q):   # 投到肉面上
            t = np.linspace(.35, -.35, 260); D = s.M.at((q + n * t[:, None]).astype(F), .5); return q + n * t[np.argmax(D < 0)]
        T = np.linspace(0, 2 * np.pi, 29); wob = 1 + .10 * np.sin(T * 3 + az) + .06 * np.sin(T * 5 + z); ringp = [on(p + u * a * math.cos(t) * k + v * b * math.sin(t) * k) for t, k in zip(T, wob)]; ringp[-1] = ringp[0]; lr = b * .22
        s.S.tube([(*(q + n * lr * .15 + (q - p) * .10), lr) for q in ringp], lr * .9, False, n=57); rot = np.stack([u, v, n]); s.S.ball(p - n * dp * .20, (a * .98, b * .98, dp), .02, False, '-', rot); s.cav.ball(p - n * dp * .20, (a * .99, b * .99, dp * 1.02), .01, False, '+', rot); s.lip.tube([(*(q + n * lr * .2 + (q - p) * .06), lr * .9) for q in ringp], .001, False, n=43)
        for k in (.72, .48): s.S.tube([(*(p + (q - p) * k * 1.0 - n * dp * (.95 - k * .75)), lr * .55) for q in ringp], lr * .5, False, n=29)   # 喉环
        q = spline(ringp, 240); per = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); N = int(per / (b * .30)); s.mouths.append((p, n, a, b))
        for row, (k, sc) in enumerate(((.97, 1.), (.80, .72))):
            for i in range(N if not row else N // 2):
                t = (i + R_.uniform(.2, .8)) / (N if not row else N // 2); g = q[int(t * 239)]; inw = p - g; rad = np.linalg.norm(inw); inw = unit(inw); base = p + (g - p) * k - n * (.02 + row * dp * .22); e = abs(math.cos(t * 2 * np.pi)); L = b * R_.uniform(.45, 1.25) * sc * (1.5 if R_.random() < .16 else 1) * (1 - .35 * e ** 4); d = unit(inw * .62 + n * (.75 - .5 * row) + R_.normal(0, .14, 3)); s.teeth.append(dict(pts=V3([(*(base - d * L * .15), L * .172), (*(base + d * L * .4 + n * L * .06), L * .138), (*(base + d * L * .75 + inw * L * .08), L * .080), (*(base + d * L * 1.02 + inw * L * .20), .0012)]), kind='tooth', sides=5 if L > .15 else 4 if L > .08 else 3, segs=3 if L > .13 else 2, seed=i))
    # ---- 半消化的东西 ----
    def item(s, S, kind, p, r, film=.6): s.items.append((S, kind)); s.used.append((p, r))
    def frame(s, az, z, sink, spin):
        p, n = s.hit(az, z, s.S); h = unit(np.cross((0, 0, 1), n)); w = np.cross(n, h); u = h * math.cos(spin) + w * math.sin(spin); v = np.cross(n, u); return p - n * sink, u, v, n
    def debris(s):
        X = lambda f, *q: tuple(f[0] + f[1] * q[0] + f[2] * q[1] + f[3] * q[2])
        for az, z, sp in ((-.55, .26, .4), (.95, 1.02, -.3), (-1.4, 1.38, .9), (2.35, 1.35, .2), (.30, .28, -.6)):   # 头骨
            f = s.frame(az, z, .02, sp); rot = np.stack([f[1], f[2], f[3]]); S = Sculpt(); q = 1.12; b = lambda c, r, k=.01, op='+': S.ball(X(f, *(V3(c) * q)), V3(r) * q, k, False, op, rot)
            b((0, .045, -.01), (.070, .078, .092), .02); b((0, -.02, .045), (.052, .06, .045), .025); b((0, -.062, .055), (.034, .030, .034), .015); b((.030, .003, .088), (.019, .017, .03), .006, '-'); b((-.030, .003, .088), (.019, .017, .03), .006, '-'); b((0, -.026, .092), (.0095, .015, .02), .004, '-'); b((.05, -.018, .055), (.016, .012, .02), .012); b((-.05, -.018, .055), (.016, .012, .02), .012); b((0, -.082, .07), (.026, .004, .02), .003, '-')
            s.item(S, 'bone', f[0], .12); s.S.tube([(*X(f, .09 * math.cos(a), .03 + .10 * math.sin(a), .0), .022) for a in np.linspace(2.4, 7.0, 9)], .04, False, n=17)
        for az, z, sp, n in ((-.05, .18, .1, 5), (-2.0, .5, .3, 6), (1.5, .45, -.2, 5)):   # 肋骨
            f = s.frame(az, z + .12, .06, sp); S = Sculpt()
            for i in range(n):
                y = (i - n / 2) * .062; k = 1 - .1 * abs(i - n / 2)
                for sx in (1, -1): S.tube([(*X(f, sx * .02, y, .02), .011), (*X(f, sx * .10 * k, y - .01, .085), .0105), (*X(f, sx * .155 * k, y - .03, .06), .0095), (*X(f, sx * .165 * k, y - .055, -.03), .008)], .004, False, n=9)
                S.ball(X(f, 0, y, .02), .021, .008, False)
            s.item(S, 'bone', f[0], .20)
        for i in range(15):   # 长骨
            az, z = (R_.normal(0, 1.0) if i < 8 else R_.uniform(-3.1, 3.1)), R_.uniform(.12, 1.7); f = s.frame(az, z, .015, R_.uniform(-1.6, 1.6)); L = R_.uniform(.10, .17)
            if not s.free(f[0], .07): continue
            S = Sculpt(); t = R_.uniform(.1, .7); e = lambda k: X(f, k * L, 0, t * k * L); S.tube([(*e(-1), .015), (*e(-.4), .0115), (*e(.5), .0115), (*e(.95), .016)], .008, False, n=9); S.ball(V3(e(1)) + f[2] * .011, .017, .008, False); S.ball(V3(e(1)) - f[2] * .011, .017, .008, False); s.item(S, 'bone', f[0], .08)
        for az, z, sp in ((.42, .72, -.3), (-1.25, .28, .5), (2.9, .75, 0.)):   # 伸出来的手骨
            f = s.frame(az, z, .03, sp); S = Sculpt(); q = 1.25; S.tube([(*X(f, 0, 0, -.05), .012), (*X(f, .0, .01, .10 * q), .010)], .004, False); 
            for i in range(5):
                a = (i - 2) * .24; l = (.055, .075, .08, .074, .06)[i] * q; p0 = V3((math.sin(a) * .03, .01, .10 * q + .012)); d1 = V3((math.sin(a * 1.4), .25, math.cos(a * 1.4))); p1 = p0 + unit(d1) * l * .75; p2 = p1 + unit(d1 + V3((0, 1.1, -.2))) * l * .6; p3 = p2 + unit(d1 + V3((0, 2.4, -1.))) * l * .5; S.tube([(*X(f, *p0), .0075), (*X(f, *p1), .0062)], .003, False, n=2); S.tube([(*X(f, *p1), .0068), (*X(f, *p2), .0055)], .003, False, n=2); S.tube([(*X(f, *p2), .006), (*X(f, *p3), .003)], .003, False, n=2)
            s.item(S, 'bone', f[0], .11)
        f = s.frame(-.98, .93, .06, .35); S = Sculpt(); b = lambda c, r, k=.01, op='+': S.ball(X(f, *c), r, k, False, op); rg = lambda c, ax, R, r, k=.004: S.tube([(*(V3(X(f, *c)) + (f[1 + ax[0]] * math.cos(a) + f[1 + ax[1]] * math.sin(a)) * R), r) for a in np.linspace(0, 2 * np.pi, 17)], k, False, n=33)   # 潜水铜盔
        b((0, .02, .03), .165); rg((0, -.125, .02), (0, 2), .135, .020); rg((0, -.150, .02), (0, 2), .165, .014); b((0, .03, .165), (.066,) * 3, .003, '-'); rg((0, .03, .172), (0, 1), .068, .014); [b((.085 * math.cos(a), .03 + .085 * math.sin(a), .165), .009, .003) for a in np.arange(8) * np.pi / 4]; [S.tube([(*X(f, x, -.035, .178), .005), (*X(f, x, .095, .178), .005)], .002, False, n=2) for x in (-.022, .022)]; S.tube([(*X(f, .10, .13, .02), .022), (*X(f, .15, .20, .03), .022)], .006, False, n=2); rg((0, .03, .10), (0, 1), .150, .006); s.item(S, 'brass', f[0], .21); s.S.tube([(*X(f, .185 * math.cos(a), .02 + .19 * math.sin(a), .01), .035) for a in np.linspace(3.3, 8.6, 11)], .05, False, n=21)
        f = s.frame(1.30, .30, .02, .5); S = Sculpt(); rg((0, 0, .05), (0, 1), .165, .016); rg((0, 0, .05), (0, 1), .045, .018); [S.tube([(*X(f, .02 * math.cos(a), .02 * math.sin(a), .05), .012), (*X(f, .10 * math.cos(a), .10 * math.sin(a), .05), .0095), (*X(f, .17 * math.cos(a), .17 * math.sin(a), .05), .012), (*X(f, .205 * math.cos(a), .205 * math.sin(a), .05), .015), (*X(f, .24 * math.cos(a), .24 * math.sin(a), .05), .009)], .003, False, n=13) for a in np.arange(8) * np.pi / 4 if abs(a - 3.93) > .1]; s.item(S, 'wood', f[0], .22)   # 舵轮
        for az, z, sp, L in ((-.32, .16, .25, .26), (.60, .13, -.4, .22), (-2.6, .95, 1.1, .27), (1.95, .85, -.7, .24)):   # 破木板
            f = s.frame(az, z, -.004, sp); S = Sculpt(); lift = R_.uniform(.15, .5); ax = unit(f[1] + f[3] * lift); nn = unit(np.cross(ax, f[2])); c = f[0]; M_ = np.stack([ax, f[2], nn])
            def plank(P, c=c, M_=M_, L=L): q = (P - c) @ M_.T; e = L + .03 * np.sin(q[..., 1] * 90) + .018 * np.sin(q[..., 1] * 210); d = np.stack([np.abs(q[..., 0]) - e, np.abs(q[..., 1]) - .052, np.abs(q[..., 2]) - .013], -1); return (np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - .003).astype(F)
            S.custom(plank, .002); S.P[-1] = (*S.P[-1][:3], (c - .36, c + .36)); s.item(S, 'wood', f[0], .16)
        P = [];
        for t in np.linspace(0, 1, 13): p, n = s.hit(.25 + t * 1.5, .62 - .30 * math.sin(t * 3.1) - .1 * t, s.S); P.append(p + n * .012)   # 锚链
        P = spline(P, 25); S = Sculpt()
        for i in range(24): c = (P[i] + P[i + 1]) / 2; d = unit(P[i + 1] - P[i]); n = s.nrm(c[None])[0]; w = unit(np.cross(d, n)) if i % 2 else n; l = np.linalg.norm(P[i + 1] - P[i]) * .72; S.tube([(*(c + d * math.cos(a) * l + w * math.sin(a) * .020), .0072) for a in np.linspace(0, 2 * np.pi, 9)], .001, False, n=17)
        s.item(S, 'iron', P[12], .02)
# ---------- 上色 ----------
def flesh(s, g):
    V, N = g.V, g.normals(); lid = s.lid.at(V, .05); lip = s.lip.at(V, .10); cav = sm(.004, -.006, s.cav.at(V)); el = sm(.022, .0, lid); ml = sm(.06, .0, lip); near = sm(.10, .01, np.minimum(lid, lip * .8)); W = warp(V, 3.2, .10, 5); sg = V * V3((1, 1, .42))
    r1 = 1 - np.abs(fbm(W, 3.4, 3, 11)); r2 = 1 - np.abs(fbm(W, 8.5, 3, 12)); vein = sm(.90, .985, 1 - np.abs(fbm(W, 5.2, 2, 13))) * (1 - cav); vein2 = sm(.93, .985, 1 - np.abs(fbm(W, 12, 2, 14))) * (1 - cav); n1 = fbm(V, 9, 4, 1); n2 = fbm(V, 32, 3, 2); zone = fbm(V, 1.7, 3, 15); f1, f2, vv, rr = cells(V, 11, .85, 3); pus = sm(.36, .10, f1) * (rr > .66) * (1 - cav) * (1 - near); a1, a2, _, ra = cells(warp(V, 12, .02, 8), 27, .7, 4); peb = sm(0, .3, a2 - a1); wr = np.sin((lip if False else np.minimum(lid, 9)) * 2 * np.pi / .011) * sm(.05, .015, lid) * (1 - cav)
    drip = sm(.72, .98, 1 - np.abs(fbm(V * V3((1, 1, .16)), 7, 3, 16))) * (1 - cav)
    h = -.022 * sm(.80, .99, r1) * (1 - near) - .009 * sm(.78, .99, r2) + .0105 * vein + .0042 * vein2 + n1 * .010 + n2 * .0022 + pus * .024 + (peb - .5) * .0046 * sm(-.15, .25, zone) * (1 - near * .6) + wr * .0018 + drip * .0075 + ml * .004 * np.sin(np.arctan2(V[:, 2] - 1, V[:, 0]) * 60 + n1 * 6) + cav * .006 * n1; h = h * (1 - .93 * sm(.050, .006, lid)) + wr * .0016 * sm(.05, .02, lid); g.push(h); cv = g.curv(4, 1); wide = g.curv(40, 4)
    C = mix((.060, .086, .058), (.074, .068, .070), sm(-.18, .22, zone)); C = mix(C, (.030, .042, .040), sm(-.05, .4, fbm(V, 3.1, 4, 17)) * .75); C = mix(C, (.18, .19, .10), sm(.12, .5, fbm(V, 6, 4, 18)) * .65); C = mix(C, (.105, .086, .066), np.clip(near * .7 + sm(.2, .55, fbm(V, 2.4, 3, 19)) * .40, 0, 1)); C = mix(C, (.055, .105, .125), vein * .75 * (zone > -.05)); C = mix(C, (.12, .030, .036), np.maximum(vein * (zone <= -.05), vein2 * .8) * .7); C = mix(C, (.42, .38, .17), sm(.35, .9, pus)); C = mix(C, (.30, .07, .06), sm(.05, .4, pus) * sm(.75, .4, pus) * .7)
    C = mix(C, (.135, .058, .055), ml * .85); C = mix(C, (.20, .022, .028), cav); C = mix(C, (.045, .008, .012), cav * sm(-.02, -.12, s.cav.at(V, .3))); C = mix(C, (.10, .055, .055), el * .7); C = C * (1 + .55 * np.clip(cv, -1, .8) + .28 * np.clip(wide, -1, 1))[:, None] * (.85 + .3 * ra)[:, None]; C = mix(C, (.045, .040, .032), sm(.12, -.12, V[:, 2] + .1 * n1) * .6); g.C = np.clip(C * .88, .012, .5)
    wet = sm(-.2, .3, fbm(sg, 4, 4, 21)); R = .40 + .08 * n2 - .20 * wet - .16 * np.maximum(cav, ml) - .10 * drip - .08 * pus; g.M = np.stack([np.clip(R, .13, .5), 0 * R, .9 - .4 * cav], -1).astype(F); g.E = (V3((.30, .42, .06))[None] * (sm(.5, 1., pus) * .30)[:, None]).astype(F); return g
def solid(s, g, kind):
    V = g.V; n = fbm(V, 30, 4, 3); nz = noise(V, 110, 4)
    if kind == 'wood': gr = fbm(V * V3((1, 1, 1)), 60, 3, 5); g.push(.003 * n + .0012 * gr)
    else: g.push((.0022 if kind == 'bone' else .0009) * n + .0006 * nz)
    cv = g.curv(4, 1); d = -s.S.at(V, .06); slime = np.clip(sm(-.035, .004, d) + sm(.15, .5, fbm(V, 14, 3, 6)) * .7, 0, 1)
    if kind == 'bone': C = mix((.46, .40, .27), (.25, .19, .09), sm(-.2, .5, n)); C = mix(C, (.05, .035, .025), sm(-.1, -.9, cv) * .85); R, me = .42 + .1 * n, 0
    elif kind == 'brass': C = mix((.52, .33, .12), (.70, .47, .20), sm(.1, .8, cv)); gr = np.clip(sm(.1, -.7, cv) + sm(-.02, .35, n), 0, 1); C = mix(C, (.09, .20, .15), gr * .8); R, me = .30 + .3 * gr, 1 - .85 * gr
    elif kind == 'iron': C = mix((.10, .075, .06), (.22, .09, .035), sm(-.1, .4, n)); R, me = .6 + .1 * n, .35
    else: C = mix((.17, .11, .065), (.075, .055, .04), sm(-.3, .4, n)); R, me = .62 + .1 * n, 0
    C = C * (1 + .4 * np.clip(cv, -1, .8))[:, None]; C = mix(C, (.10, .115, .06), slime * .55); tint(g, np.clip(C, .012, .7), np.clip(R - .32 * slime, .14, .9), me * (1 - .5 * slime), .8); return g
def eyeball(c, d, r, i):
    """每只眼的瞳孔形状、颜色、充血程度都不同"""
    n = 110 if r > .09 else 74 if r > .05 else 42; g = ellip(c, r, n, look(d)); fr = g.d[g.Q].mean(1)[:, 1] < .4; u_, i_ = np.unique(g.Q[fr], return_inverse=True); dd = g.d[u_]; g = Geo(g.V[u_], i_.reshape(-1, 4)); g.d = dd; e = g.d; a = np.arccos(np.clip(-e[:, 1], -1, 1)); ph = np.arctan2(e[:, 2], e[:, 0]); x, z = e[:, 0], e[:, 2]; rn = np.random.default_rng(i); k = (0, 0, 1, 0, 2, 0, 1, 3)[i % 8]; tl = rn.uniform(-.5, .5); X = x * math.cos(tl) + z * math.sin(tl); Z = z * math.cos(tl) - x * math.sin(tl); q = {0: np.abs(X) / (.17 * np.sqrt(np.clip(1 - (Z / .66) ** 2, 1e-4, 1))), 1: np.hypot(X / .30, Z / .30), 2: np.hypot(X / .50, Z / .14), 3: np.minimum(np.hypot((X - .2) / .16, Z / .22), np.minimum(np.hypot((X + .16) / .17, (Z - .15) / .2), np.hypot((X + .1) / .14, (Z + .22) / .15)))}[k]; pu = sm(-.10, .16, q - 1); pu = np.where(e[:, 1] < 0, pu, 1); st = .5 + .5 * noise(np.stack([np.cos(ph) * 4, np.sin(ph) * 4, a], -1), 5, i); iris = sm(1.05, .78, a); rg = sm(.11, 0, np.abs(a - .92)); vs = sm(.90, .985, 1 - np.abs(fbm(e, 4, 3, i))) * sm(.8, 1.4, a); cl = .65 + .35 * fbm(e, 2.4, 3, i + 50)
    # 亮度：贴着瞳孔最亮，往外渐暗，到角膜缘一圈近黑；放射纤维和同心褶都画出来
    col, col2 = (V3(x) for x in (((.72, 1., .16), (.20, .55, .10)), ((1., .74, .12), (.55, .24, .03)), ((.55, 1., .30), (.08, .42, .20)))[i % 3]); fz = np.stack([np.cos(ph), np.sin(ph), a * .22], -1).astype(F); fib = .5 + .5 * fbm(fz, 11, 3, i); fib2 = .5 + .5 * noise(fz, 34, i + 7); rel = np.clip(a / .98, 0, 1.3); crypt = sm(.52, .30, fib) * sm(.35, .6, rel) * sm(.95, .8, rel); coll = np.exp(-((rel - .48 - .05 * (fib - .5)) / .07) ** 2); fade = np.clip(1.15 - rel, 0, 1) ** 1.15; limb = sm(.80, .97, rel); br = (fade * (.25 + 1.0 * fib) * (.65 + .7 * fib2) + .45 * coll) * (1 - .7 * crypt) * (1 - limb) * pu; tone = mix(col2, col, np.clip(1.25 - rel + .5 * (fib - .5), 0, 1)); iris = 1 - sm(.97, 1.06, rel); glow = 1.55 if r > .05 else 1.7
    g.E = (tone * (glow * br * iris)[:, None] + col2[None] * (.10 * (1 - iris) * (1 - .8 * vs) * sm(1.9, 1.1, a))[:, None]).astype(F); S_ = mix(mix((.34, .33, .19), (.07, .045, .03), sm(1.02, 1.30, a)), (.30, .045, .03), vs); C = mix(S_, tone * (.10 + .32 * fib)[:, None], iris); C = mix(C, (.012, .014, .008), limb * iris * .9); C = mix(C, (.004, .004, .003), 1 - pu); g.C = C.astype(F); g.M = np.tile(V3((.08, 0, .1)), (len(g.V), 1)); g.push(np.where(e[:, 1] < 0, sm(.98, .3, a), 0) * r * .09); return g
def tooth(h):
    g = sweep(h['pts'], 12, 14); t = g.t; n = noise(g.V, 50, h['seed']); L = np.linalg.norm(h['pts'][-1, :3] - h['pts'][0, :3]); g.push(L * .012 * (np.sin(g.a * 5 + n) * (1 - t) + n)); C = mix((.20, .115, .045), (.52, .46, .30), sm(.12, .6, t + .15 * n)); g.C = np.clip(C * (1 + .3 * n)[:, None], .015, .7); g.M = np.tile(V3((.24, 0, .4)), (len(g.V), 1)); return g
BOX = (V3((-1.65, -1.65, -.22)), V3((1.65, 1.65, 2.35)))
def highs(s, k=1.):
    L = []; V, Q = s.S.mesh(BOX, .0066 * k); log('肉', len(Q)); L.append(flesh(s, Geo(V, Q)))
    for S, kind in s.items: lo = np.min([b[0] for *_, b in S.P], 0) - .02; hi = np.max([b[1] for *_, b in S.P], 0) + .02; V, Q = S.mesh((lo, hi), .0042 * k); L.append(solid(s, Geo(V, Q), kind))
    L.append(grp(fuse([tooth(h) for h in s.teeth]), 2)); L.append(grp(fuse([eyeball(c, d, r, i) for i, (c, d, r) in enumerate(s.eyes)]), 1)); log('高模合计', sum(len(g.Q) for g in L) * 2); return L
def tree_d(V, teeth):
    P = np.concatenate([spline(h['pts'], 7)[:, :3] for h in teeth]); t = KDTree(len(P)); [t.insert(p, i) for i, p in enumerate(P)]; t.balance(); return V3([t.find(v)[2] for v in V])
def set_n(s, o):
    # 牙、眼、骨附近一律用整体方向，掺了真实法线就会被蠕动撑宽
    """自定义法线：整团肉的平滑方向；与真实法线夹角太大的地方才往回掺一点，免得法线贴图表示不了"""
    # 必须先三角化：自定义法线按扇区相对编码，导出时再拆四边形会解出乱的方向，蠕动就把眼和牙撕成尖片
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); V = verts(o); o.data.update(); T = np.array([v.normal for v in o.data.vertices], F); N = s.nrm(V, .05); d = (N * T).sum(1); k = sm(.30, -.35, d) * .75; near = np.minimum.reduce([sm(.01, .06, np.min([np.linalg.norm(V - c, axis=1) - r for c, _, r in s.eyes], 0)), *[sm(.004, .03, S.at(V, .05)) for S, _ in s.items], sm(.045, .10, tree_d(V, s.teeth))]); n = unit(N + T * (np.maximum(k, .55) * near)[:, None]); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.normals_split_custom_set_from_vertices(n.tolist()); return o
def lods3(low):
    """分组简化：肉、眼、牙各有预算，否则几百颗牙会把远档的面数吃光，肉团塌成锥子"""
    def part(k, n, size=0):
        o = copy(low, f'g{k}'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != k], context='FACES'); bm.to_mesh(o.data); bm.free()
        if size: drop_small(o, size)
        q = decimate(o, n, f'g{k}_'); bpy.data.objects.remove(o); return q
    L = [low]
    for name, B, E, T, cut in (('l1', 5400, 1500, 1900, .07), ('l2', 1560, 640, 500, .17)): o = join([part(0, B), part(1, E), part(2, T, cut)], name); log(name, tris(o)); L.append(o)
    return L
def main():
    reset(3); s = Shog(); clay = 'clay' in sys.argv; draft = 'draft' in sys.argv
    if clay: show(highs(s, 1.35), .55, 260); return shots(f'{WORK}/clay', 'mon_shog', [dict(target=(0, 0, .95), dist=5.6, angle=a, size=(900, 900), height=.15) for a in (180, 215, 90, 0)] + [dict(target=(0, .8, 1.0), dist=2.1, angle=180, size=(900, 900), height=.05), dict(target=(-.5, .7, .7), dist=2.0, angle=215, size=(900, 900), height=.1)])
    s.L.grow = 0; low = low_body(s.L, BOX, .0105, 15500, 0, None, 'low', 1); me = low.data; P = np.array([p.center for p in me.polygons]); N = np.array([p.normal for p in me.polygons]); az = np.arctan2(P[:, 0], P[:, 1]); lab = ((az + np.pi) / (2 * np.pi) * 7).astype(int) % 7 * 3 + np.where(P[:, 2] < .52, 0, np.where(P[:, 2] < 1.45, 1, 2)); lab[P[:, 2] > 1.72] = 60; lab[(P[:, 2] < -.10) & (N[:, 2] < -.5)] = 61; c = s.cav.at(P) < -.008; lab[c] = 70 + np.argmin(np.stack([np.linalg.norm(P[c] - m[0], axis=1) for m in s.mouths], 1), 1); ed = np.stack([np.linalg.norm(P - c_, axis=1) - r_ * 1.10 for c_, _, r_ in s.eyes], 1); i_ = ed.argmin(1); e_ = np.zeros(len(P), bool); lab[e_] = 200 + i_[e_]; chart_seams(low, lab, 4, 4); L = [tag(low, 0)]
    for c_, d_, r_ in s.eyes:   # 眼：单独的低模球冠
        g = ellip(c_, r_ * 1.0, 8 if r_ > .09 else 7 if r_ > .06 else 5, look(d_)); g.push(np.where(g.d[:, 1] < 0, sm(.98, .3, np.arccos(np.clip(-g.d[:, 1], -1, 1))), 0) * r_ * .09); g.Q = g.Q[g.d[g.Q].mean(1)[:, 1] < .12]; u_, i_ = np.unique(g.Q, return_inverse=True); e = Geo(g.V[u_], i_.reshape(-1, 4)); o = e.obj('eye'); L.append(tag(o, 1))
    for h in s.teeth: L.append(tag(low_sweep(h['pts'], h['sides'], h['segs']), 2))
    low = join(L, 'low'); log('低模', tris(low)); unwrap_charts(low, lambda C: 1 + .25 * (C[:, 1] > .2) - .45 * (C[:, 2] < -.08) + 2.4 * (np.min([np.linalg.norm(C - c_, axis=1) - r_ * 1.12 for c_, _, r_ in s.eyes], 0) < 0)); Ls = [set_n(s, o) for o in lods3(low)]; H = highs(s, 1.35 if draft else 1.); finish('mon_shog', Ls, H, '', wet=1, skel='', extrude=.032, ray=.05, samples=8 if draft else 14, bk=dict(grain=260., reach=.6, flat=.6)); verify(s); log('完成')
def verify(s):
    """读回导出的文件，确认眼和牙的顶点法线与肉团方向一致"""
    d = f'{WORK}/hd/mon_shog'; h = json.load(open(d + '/mesh.json', encoding='utf-8')); raw = open(d + '/mesh.bin', 'rb').read()
    for k, l in enumerate(h['parts'][0]['lods']): n, at = l['n'], l['at']; p = u2b(np.frombuffer(raw, '<f4', n * 3, at).reshape(-1, 3)); q = u2b(np.frombuffer(raw, '<f4', n * 3, at + 12 * n).reshape(-1, 3)); e = np.min([np.abs(np.linalg.norm(p - c, axis=1) - r) for c, _, r in s.eyes], 0) < .003; c = (q * s.nrm(p, .05)).sum(1); log(f'核对 lod{k}：眼部顶点 {int(e.sum())}，法线与肉团方向余弦 最小 {c[e].min():.2f} 平均 {c[e].mean():.2f}；全体平均 {c.mean():.2f}')
if __name__ == '__main__': main()
