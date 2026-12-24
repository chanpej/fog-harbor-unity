"""鱼人一族（深潜者、幼体、祭司、诱灯者）的共同躯体。每个怪物只改 cfg 里的比例，再加自己的零件。"""
from mlib import *
BASE = dict(seed=1, arm=1., leg=1., chest=1., waist=1., belly=0., head=1., hoff=(0, 0, 0), jaw=1., eye=1., frill=1., crest=1., dorsal=1., rib=1., claw=1., elbow=1., calf=1., teeth=17, gape=.85, lip=1., lid=1., up=.26, muscle=1., target=21500)
class Fish:
    def __init__(s, **kw):
        s.c = {**BASE, **kw}; s.r = np.random.default_rng(s.c['seed']); s.S = Sculpt(); s.horns = []; s.balls = []; s.mark = {}; s.sheets = Sculpt(); s.J, s.bones = joints(); s.extraH = []; s.extraL = []; s.late = s.c.get('late', []); s.torso(); s.arm(); s.hand(); s.leg(); s.foot(); s.head()
    # ---- 工具 ----
    def horn(s, pts, kind='spine', m=True, jit=.06, sides=5, segs=3, **k):
        """角、牙、爪、鳍条：高低模各一份；m=True 左右都有，各自随机抖一点"""
        for sx in ((1, -1) if m else (1,)):
            p = V3(pts).copy(); p[:, 0] *= sx; L = np.linalg.norm(p[-1, :3] - p[0, :3]); p[1:, :3] += s.r.normal(0, jit * L * .5, (len(p) - 1, 3)) * np.linspace(.3, 1, len(p) - 1)[:, None]; s.horns.append(dict(pts=p, kind=kind, sides=sides, segs=segs, seed=int(s.r.integers(1e6)), **k))
    def fin(s, bases, tips, r=.004, reach=.8, sag=.35, m=True, k=.006, th=.0018, bend=(0, 0, 0)):
        """鳍：一排鳍条加中间的蹼；reach 是蹼长到鳍条的几成"""
        B, T = V3(bases), V3(tips); bend = V3(bend); C = []
        for b, t in zip(B, T): c = (b + t) / 2 + bend * np.linalg.norm(t - b); C.append(spline([b, c, t], 7)); s.horn([(*b, r), (*((b + c) / 2), r * .85), (*c, r * .65), (*((c + t) / 2), r * .4), (*t, r * .1)], 'ray', m, .0, sides=4)
        for a, b in zip(C[:-1], C[1:]): n = 2 + int(5 * reach + .5); a, b = spline(a, 21)[:int(20 * reach) + 1], spline(b, 21)[:int(20 * reach) + 1]; s.S.web(a[::4], b[::4], sag, 6, th, k, m); s.sheets.web(a[::4], b[::4], sag, 6, th, k, m)
    # ---- 躯干 ----
    def back(s, z): return float(np.interp(z, [.95, 1.05, 1.16, 1.27, 1.38, 1.47, 1.55, 1.63], [.085, .095, .082, .112, .158, .168, .135, .075])) + .02 * (s.c['chest'] - 1) * 4
    def torso(s):
        S, c = s.S, s.c; q, w, M = c['chest'], c['waist'], c['muscle']
        S.ball((0, .005, 1.035), (.112 * w ** .5, .08 * w ** .5, .085), .01, False); S.ball((0, .012, 1.16), (.082 * w, .064 * w, .13), .05, False)   # 骨盆、塌瘪的腰腹
        S.ball((0, .035, 1.35), (.142 * q, .112 * q, .165), .05, False); S.ball((0, .085, 1.455), (.13 * q, .085, .1), .05, False); S.ball((.075, .05, 1.42), (.09 * q, .09, .09), .04)   # 桶状胸廓和驼背
        S.tube([(.062, -.066, 1.015, .008), (.1 * w ** .5, -.046, 1.065, .012), (.11 * w ** .5, -.008, 1.095, .013), (.09 * w ** .5, .05, 1.105, .012)], .03)   # 髂骨
        R = lambda f, z, e=0: ((.142 * q + e) * math.sin(f), .035 - (.112 * q + e) * math.cos(f), z)   # 肋骨沿胸廓椭圆走
        for i in range(8):
            z0 = 1.475 - i * .036; top = 1 - ((z0 - .06 - 1.35) / .185) ** 2; k = math.sqrt(max(top, .12)); end = .32 + max(0, i - 4) * .22; pts = []
            for f in np.linspace(math.pi - .22, end, 8): z = z0 - .062 * (1 - (f / math.pi)) ** 1.0 - .02 * math.sin(f); kk = math.sqrt(max(1 - ((z - 1.35) / .172) ** 2, .1)); pts.append((.143 * q * kk * math.sin(f), .035 - .113 * q * kk * math.cos(f), z, .0068 * c['rib']))
            S.tube(pts, .010)
        S.tube([(0, -.062 * q, 1.468, .012), (0, -.076 * q, 1.40, .014), (0, -.078 * q, 1.32, .012), (0, -.07 * q, 1.27, .006)], .02, False)   # 胸骨
        S.tube([(.015, -.052, 1.476, .012), (.07, -.056, 1.488, .0095), (.13, -.03, 1.505, .0085), (.195, .03, 1.505, .010)], .022)   # 锁骨
        S.limb((.02, .005, 1.478), (.18, .035, 1.488), .046, .040, .03); S.ball((.09, -.005, 1.455), (.085, .055, .05), .03)
        S.ball((.075, -.052 * q, 1.415), (.07, .026 * M, .048), .02, rot=(0, .35, -.25)); S.tube([(.03, -.07 * q, 1.40, .012), (.11, -.05, 1.43, .017 * M), (.2, .03, 1.47, .02 * M)], .02)   # 胸肌
        for i, z in enumerate((1.235, 1.185, 1.135, 1.085)): S.ball((.026, -.048 * w - c['belly'] * .05, z), (.024, .014, .021), .012)   # 腹肌
        S.tube([(.09 * q, -.02, 1.27, .014), (.082 * w, -.02, 1.18, .016), (.085, -.03, 1.08, .012)], .025)   # 腹外斜肌
        S.ball((.095, .125, 1.415), (.055, .02, .078), .018, rot=(0, -.18, .35)); S.tube([(.035, .145, 1.455, .009), (.1, .138, 1.475, .011), (.185, .085, 1.507, .013)], .014)   # 肩胛骨和肩胛冈
        S.tube([(.012, .085, 1.60, .03), (.07, .08, 1.555, .036 * M), (.15, .07, 1.525, .03 * M), (.21, .06, 1.505, .022)], .03)   # 斜方肌
        S.tube([(.05, .1, 1.18, .02), (.1, .085, 1.28, .03 * M), (.135, .07, 1.38, .032 * M), (.2, .062, 1.455, .022)], .03)   # 背阔肌
        S.tube([(.032, .085, 1.02, .022), (.034, .075, 1.15, .024), (.04, .115, 1.3, .022), (.04, .14, 1.44, .016)], .02)   # 竖脊肌
        for i, z in enumerate(np.linspace(1.0, 1.6, 17)): S.ball((0, s.back(z) + .006, z), (.013, .017, .0125), .012, False)   # 棘突
        if c['belly']: b = c['belly']; S.ball((0, -.045 * b, 1.135), (.118 * b, .115 * b, .135), .05, False); S.ball((0, -.06 * b, 1.09), (.1 * b, .1 * b, .09), .04, False)
        n = 12; Z = np.linspace(1.63, 1.06, n); L = np.interp(np.linspace(0, 1, n), [0, .15, .45, .8, 1], [.05, .10, .15, .09, .035]) * c['dorsal'] * (1 + s.r.uniform(-.16, .16, n))
        s.fin([(0, s.back(z) - .012, z) for z in Z], [(s.r.normal(0, .006), s.back(z) + l, z + l * .12) for z, l in zip(Z, L)], .0058, .62, .42, False, .012, .0022, (0, .02, .1))
    # ---- 手臂 ----
    def arm(s):
        S, a, M = s.S, s.c['arm'], s.c['muscle']
        S.limb((.175, .055, 1.488), (.44, .057, 1.479), .040 * a, .024 * a, .03); S.ball((.222, .055, 1.492), (.066, .052 * a, .047 * a), .025)   # 上臂、三角肌
        S.tube([(.17, .015, 1.50, .012), (.23, .012, 1.492, .018 * M), (.29, .028, 1.482, .010)], .012); S.tube([(.17, .1, 1.505, .012), (.235, .104, 1.492, .018 * M), (.295, .085, 1.482, .010)], .012)   # 三角肌前后束
        S.ball((.335, .032, 1.474), (.075, .022 * a * M, .025 * a * M), .012); S.ball((.32, .083, 1.478), (.085, .022 * a * M, .028 * a * M), .012); S.tube([(.36, .095, 1.488, .009), (.41, .092, 1.486, .009), (.445, .088, 1.483, .011)], .01)   # 二头、三头、肱三头肌腱
        S.ball((.44, .063, 1.479), (.027 * a, .026 * a, .025 * a), .012); S.ball((.447, .092, 1.482), (.014, .013, .012), .01)   # 肘、鹰嘴
        S.limb((.44, .057, 1.479), (.69, .055, 1.476), .025 * a, .0185, .02); S.ball((.51, .036, 1.49), (.075, .019 * a * M, .02 * a * M), .012, rot=(0, .06, .1)); S.ball((.51, .062, 1.462), (.08, .023 * a * M, .017 * a * M), .012); S.ball((.505, .08, 1.488), (.07, .015 * a * M, .017 * a * M), .01)   # 前臂各肌群
        S.tube([(.46, .09, 1.48, .008), (.56, .083, 1.478, .007), (.67, .074, 1.481, .008)], .009); S.ball((.683, .076, 1.486), (.011, .009, .009), .008)   # 尺骨嵴
        for y, z in ((.046, 1.493), (.056, 1.496), (.066, 1.494)): S.tube([(.6, y, z - .003, .0035), (.68, y, z, .0035), (.76, y + (y - .056) * 1.4, z - .001, .003)], .005)   # 伸肌腱
        for y in (.045, .058): S.tube([(.6, y, 1.462, .004), (.69, y, 1.459, .004)], .006)
        n = 6; X = np.linspace(.455, .625, n); L = np.array([.05, .1, .115, .09, .06, .03]) * s.c['elbow'] * (1 + s.r.uniform(-.12, .12, n)); s.fin([(x, .078, 1.482) for x in X], [(x - l * .55, .082 + l, 1.485 + l * .06) for x, l in zip(X, L)], .0042, .8, .4, True, .008, .0018, (.05, 0, 0))
    # ---- 手 ----
    def hand(s):
        S = s.S; S.limb((.675, .056, 1.476), (.72, .056, 1.474), .021, .024, .014, flat=((0, 0, 1), 1.35)); S.ball((.763, .064, 1.474), (.066, .05, .0165), .018); S.ball((.738, .036, 1.462), (.035, .018, .017), .012, rot=(0, .3, .5)); S.ball((.742, .09, 1.468), (.045, .015, .014), .012)   # 腕、掌、大小鱼际
        F = [((.826, .026, 1.476), (.868, .017, 1.478), (.902, .010, 1.474), (.930, .006, 1.465)), ((.828, .057, 1.480), (.873, .057, 1.483), (.910, .057, 1.478), (.940, .057, 1.468)), ((.815, .089, 1.479), (.856, .096, 1.482), (.890, .102, 1.477), (.917, .106, 1.467)), ((.797, .114, 1.474), (.830, .126, 1.476), (.857, .135, 1.471), (.880, .141, 1.462))]; s.fing = F
        for i, f in enumerate(F):
            r = .0098 - (i == 3) * .0015; w = (.70, .043 + i * .010, 1.480); S.tube([(*w, .005), (*((V3(w) + V3(f[0])) / 2 + V3((0, 0, .004))), .0055), (*f[0], .0075)], .008); S.tube([(f[0][0] - .012, f[0][1], f[0][2] - .001, r * 1.05), (*f[0], r), (*((V3(f[0]) + V3(f[1])) / 2), r * .8), (*f[1], r * .92), (*((V3(f[1]) + V3(f[2])) / 2), r * .72), (*f[2], r * .82), (*f[3], r * .62)], .005, n=13)
            for j, k in ((0, 1.12), (1, 1.0), (2, .88)): S.ball(V3(f[j]) + V3((0, 0, .0022)), (r * k * .95, r * k * .92, r * k * .92), .004)
            for j in (0, 1): m = (V3(f[j]) + V3(f[j + 1])) / 2 - V3((0, 0, .004)); S.ball(m, (.014, r * .75, r * .62), .004)   # 指腹
            d = unit(V3(f[3]) - V3(f[2])); s.claw(V3(f[3]) - d * .008, d, .068 * (1 - .12 * (i == 3)), r * .78)
        T = [(.722, .036, 1.460), (.755, .012, 1.447), (.782, -.006, 1.436), (.800, -.018, 1.424)]; S.tube([(*T[0], .013), (*T[1], .0108), (*((V3(T[1]) + V3(T[2])) / 2), .009), (*T[2], .0098), (*T[3], .0072)], .008); d = unit(V3(T[3]) - V3(T[2])); s.claw(V3(T[3]) - d * .008, d, .055, .0072); s.thumb = T
        for a, b in zip(F[:-1], F[1:]): e = lambda f: [V3(f[0]) - V3((.012, 0, 0)), V3(f[0]) * .5 + V3(f[1]) * .5, V3(f[1]), V3(f[1]) * .4 + V3(f[2]) * .6]; S.web(e(a), e(b), .42, 6, .0016, .006); s.sheets.web(e(a), e(b), .42, 6, .0016)
        S.web([(.735, .030, 1.462), (.755, .014, 1.449), (.775, 0, 1.44)], [(.775, .028, 1.470), (.80, .025, 1.474), (.83, .024, 1.476)], .5, 6, .0018, .006); s.sheets.web([(.735, .030, 1.462), (.755, .014, 1.449), (.775, 0, 1.44)], [(.775, .028, 1.470), (.80, .025, 1.474), (.83, .024, 1.476)], .5, 6, .0018)
    def claw(s, p, d, L, r, down=(0, 0, -1), m=True): L *= s.c['claw']; n = V3(down); s.horn([(*p, r * .9), (*(p + d * L * .3 + n * L * .0), r * 1.02), (*(p + d * L * .62 - n * -L * .06), r * .7), (*(p + d * L * .88 + n * L * .2), r * .33), (*(p + d * L * 1.0 + n * L * .36), r * .06)], 'claw', m, .02, sides=6, segs=4)
    # ---- 腿 ----
    def leg(s):
        S, a, M = s.S, s.c['leg'], s.c['muscle']
        S.limb((.095, 0, 1.0), (.099, -.018, .575), .058 * a, .034 * a, .035); S.ball((.074, .056, .985), (.056 * a ** .7, .044 * a, .068), .035)   # 大腿、臀
        S.ball((.118, -.028, .82), (.034 * a * M, .034 * a * M, .15), .015); S.ball((.088, -.042, .8), (.028 * a * M, .026 * a * M, .15), .012); S.ball((.076, -.035, .67), (.022 * a, .024 * a, .06), .012); S.ball((.127, -.03, .69), (.018 * a, .022 * a, .07), .012)   # 股四头肌
        S.ball((.084, .036 * a, .79), (.026 * a * M, .03 * a * M, .15), .02); S.ball((.116, .034 * a, .78), (.024 * a * M, .028 * a * M, .15), .02); S.ball((.062, .005, .9), (.03, .04, .1), .025)   # 腘绳肌、内收肌
        S.tube([(.085, .030 * a, .64, .007), (.080, .018 * a, .55, .006)], .016); S.tube([(.117, .028 * a, .64, .007), (.120, .015 * a, .55, .006)], .016)
        S.ball((.099, -.05, .578), (.024 * a, .017, .028), .010); S.ball((.075, -.015, .568), (.017, .026, .028), .012); S.ball((.122, -.015, .568), (.016, .026, .028), .012); S.tube([(.099, -.052, .55, .009), (.099, -.046, .525, .01)], .008)   # 髌骨、髁、髌韧带
        S.limb((.099, -.012, .56), (.098, .024, .13), .032 * a, .0195, .02); S.tube([(.097, -.043, .52, .009), (.095, -.032, .4, .0075), (.094, -.008, .25, .007), (.093, .002, .14, .008)], .01)   # 小腿、胫骨嵴
        S.ball((.099 - .017 * a, .032 * a, .415), (.024 * a * M, .032 * a * M, .105), .022); S.ball((.099 + .016 * a, .030 * a, .425), (.023 * a * M, .03 * a * M, .10), .022); S.tube([(.099, .055, .33, .011), (.098, .062, .22, .0075), (.098, .066, .1, .009)], .012); S.ball((.127, .0, .38), (.014, .02, .1), .012)   # 腓肠肌、跟腱
        S.ball((.076, .02, .118), (.013, .014, .016), .01); S.ball((.122, .03, .108), (.013, .014, .016), .01)
        n = 5; Z = np.linspace(.5, .27, n); L = np.array([.045, .085, .095, .07, .035]) * s.c['calf'] * (1 + s.r.uniform(-.12, .12, n)); s.fin([(.103, .055 - .004 * i, z) for i, z in enumerate(Z)], [(.112, .06 + l, z + l * .5) for z, l in zip(Z, L)], .004, .8, .4, True, .008, .0018, (0, .0, -.05))
    def foot(s):
        S = s.S; S.tube([(.098, .03, .11, .024), (.1, -.0, .072, .025), (.106, -.05, .048, .022), (.112, -.09, .032, .016)], .02); S.tube([(.098, .035, .16, .020), (.098, .048, .085, .024), (.097, .058, .038, .027)], .02); S.tube([(.099, .03, .36, .020), (.098, .042, .24, .016), (.098, .048, .12, .018)], .02); S.ball((.108, -.06, .025), (.036, .05, .02), .02)
        T = [((.075, -.09, .026), (.062, -.145, .022), (.052, -.19, .014)), ((.1, -.105, .029), (.099, -.17, .025), (.098, -.225, .014)), ((.124, -.1, .027), (.136, -.165, .023), (.146, -.215, .014)), ((.143, -.08, .023), (.166, -.135, .020), (.183, -.178, .013))]
        for i, (a, b, c) in enumerate(T):
            S.tube([(.09 + i * .008, -.02, .06 - i * .005, .008), (*((V3(a) + V3((.095 + i * .006, -.02, .05))) / 2 + V3((0, 0, .008))), .0075), (*a, .0105), (*((V3(a) + V3(b)) / 2), .0085), (*b, .0095), (*c, .0072)], .008, n=15); S.ball(V3(b) + V3((0, 0, .003)), (.0088, .010, .008), .004); S.ball(V3(c) + V3((0, .004, -.002)), (.0085, .013, .0075), .005); d = unit(V3(c) - V3(b)); d[2] = .05; s.claw(V3(c) - d * .008, unit(d), .045, .0066)
        for (a, b, c), (e, f, g) in zip(T[:-1], T[1:]): S.web([V3(a) + V3((0, .02, 0)), a, b, c], [V3(e) + V3((0, .02, 0)), e, f, g], .3, 6, .0018, .006); s.sheets.web([V3(a) + V3((0, .02, 0)), a, b, c], [V3(e) + V3((0, .02, 0)), e, f, g], .3, 6, .0018)
        S.tube([(.09, .06, .045, .009), (.088, .088, .03, .007), (.087, .105, .014, .006)], .008); s.claw(V3((.087, .1, .018)), unit((0, .8, -.4)), .03, .0055); S.custom(lambda P: P[..., 2] - .002, .004, '-')
    # ---- 头 ----
    def h(s, *p):
        """头部局部坐标 → 世界：以颈根为轴缩放再平移"""
        k = s.c['head']; o = V3(s.c['hoff']); q = V3(p[:3]); q = s.hr() @ ((q - V3((0, .02, 1.63))) * k) + V3((0, .02, 1.63)) + o; return (*q, *(x * k for x in p[3:]))
    def hr(s): a = -s.c['up']; return V3(((1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a))))   # 整个头往上抬一点，抵消游戏里的低头
    def hrot(s, e=(0, 0, 0)): from mathutils import Euler; return (s.hr() @ V3(Euler(e).to_matrix())).T
    def head(s):
        S, c, h = s.S, s.c, s.h; k = c['head']; B = lambda p, r, kk=.02, m=True, op='+', rot=None: S.ball(h(*p), V3(r) * k, kk * k, m, op, s.hrot(rot or (0, 0, 0))); T = lambda pts, kk=.01, m=True, op='+', **q: S.tube([h(*p) for p in pts], kk * k, m, op, **q); g = c['gape']
        S.tube([(0, .055, 1.49, .07), (0, .03, 1.58, .066), (*h(0, -.005, 1.68), .06 * k)], .035, False)   # 颈
        T([(.062, .0, 1.66, .013), (.05, -.02, 1.58, .012)], .012); S.tube([(*h(.05, -.02, 1.59), .012), (.035, -.03, 1.53, .011), (.018, -.045, 1.482, .011)], .012)   # 胸锁乳突肌
        B((0, -.03, 1.735), (.076, .102, .066), .03, False); B((0, .02, 1.70), (.068, .07, .068), .03, False)   # 颅
        B((0, -.125, 1.708), (.073, .09, .036), .025, False); B((0, -.19, 1.706), (.046, .04, .024), .02, False)   # 上颌、吻
        B((.062, -.035, 1.668), (.03, .05, .042), .02); B((.066, -.075, 1.69), (.022, .045, .018), .015)   # 咬肌、颧弓
        lo = 1.66 - .042 * g; s.up = [(.080, -.040, 1.637), (.085, -.095, 1.668), (.066, -.170, 1.690), (.030, -.212, 1.694), (0, -.219, 1.694)]; s.dn = [(.080, -.040, 1.630), (.087, -.110, 1.655 - .030 * g), (.068, -.185, lo + .006), (.032, -.231, lo + .016), (0, -.243, lo + .019)]; s.up, s.dn = V3(s.up), V3(s.dn)
        J = [(*(p + V3((0, .004, (-.017 - .004 * i) * c['lip'] ** .7))), (.017 + .002 * i) * c['lip'] ** .7) for i, p in enumerate(s.dn)]; T(J, .012); B((0, -.12, lo - .012), (.058, .1, .022), .02, False); B((0, -.05, 1.612), (.05, .07, .04), .03, False)   # 下颌、喉囊
        B((0, -.228, lo - .012), (.026, .014, .018), .012, False); T([(.055, -.06, 1.60, .008), (.045, -.13, 1.592, .007), (.02, -.19, 1.594, .006)], .012)   # 颏
        cav = lambda e=0: (h(0, -.145, 1.680 - .024 * g), V3((.078 + e, .105 + e, .024 * g + .004 + e)) * k)
        S.ball(*cav(), .008 * k, False, '-', s.hrot((-.05, 0, 0))); B((0, -.07, 1.655), (.045, .06, .02), .01, False, '-'); T([(.079, -.046, 1.635, .006), (.083, -.1, 1.65, .011), (.066, -.17, 1.664, .016)], .006, True, '-'); s.mark['mouth'] = Sculpt().ball(*cav(.004 / k), .01, False, '+', s.hrot((-.05, 0, 0))).ball(h(0, -.07, 1.655), V3((.05, .066, .026)) * k, .01, False, '+', s.hrot())
        T([(*p, .0046 * c['lip']) for p in s.up], .007); T([(*p, .0054 * c['lip']) for p in s.dn], .007); s.mark['lip'] = Sculpt().tube([h(*p, .0052) for p in s.up], .001).tube([h(*p, .006) for p in s.dn], .001)   # 唇
        B((0, -.115, 1.645 - .014 * g), (.024, .055, .009), .008, False); s.mark['tongue'] = Sculpt().ball(h(0, -.115, 1.645 - .014 * g), V3((.027, .058, .012)) * k, .001, False, '+', s.hrot())
        # 眼：凸出的鱼眼，眼眶一圈褶
        e = .0245 * c['eye']; E = V3((.0635, -.112, 1.751)); D = unit((.66, -.68, .30)); s.eyes = [(h(*(E * V3((sx, 1, 1)))), e * k, s.hr() @ (D * V3((sx, 1, 1)))) for sx in (1, -1)]; B(E - D * .012, (e * 1.12,) * 3, .012); S.ball(h(*E), e * k * 1.0, .001, True, '-'); u = unit(np.cross(D, (0, 0, 1))); v = np.cross(D, u); ring = lambda R, o, r: [(*(E + D * o + (u * math.cos(a) + v * math.sin(a)) * R), r) for a in np.linspace(0, 2 * np.pi, 13)]
        T(ring(e * .97, e * .34, .0062), .005, n=25); T([(*(E + D * e * (.60 + .42 * math.sin(b)) + u * math.cos(b) * e * 1.02 - v * e * (.10 + .52 * math.sin(b) - .30 * math.cos(b))), .0085 * c['lid']) for b in np.linspace(-.1, math.pi + .1, 9)], .006 * c['eye'] ** 2 + .003); T([(*(E + D * e * (.52 + .40 * math.sin(b)) + u * math.cos(b) * e * 1.05 + v * e * (.36 + .46 * math.sin(b))), .0062 * c['lid']) for b in np.linspace(-.1, math.pi + .1, 9)], .005 * c['eye'] ** 2 + .003); T(ring(e * 1.22, e * .0, .005), .006, n=25); T([(.013, -.168, 1.735, .009), (.032, -.142, 1.765, .012 * c['lid']), (.056, -.105, 1.790, .013 * c['lid']), (.084, -.055, 1.788, .009 * c['lid']), (.092, -.02, 1.775, .004)], .012); T([(.03, -.19, 1.712, .006), (.055, -.172, 1.706, .006), (.085, -.13, 1.706, .006), (.092, -.085, 1.708, .005)], .007); s.mark['eye'] = Sculpt().ball(h(*E), e * k * 1.05, .001)
        B((.016, -.224, 1.713), (.0045, .008, .006), .003, True, '-', (0, 0, .5)); T([(.009, -.2, 1.725, .005), (.012, -.15, 1.745, .006), (.016, -.09, 1.78, .007), (.018, -.02, 1.795, .006)], .009)   # 鼻孔、颅顶纵嵴
        # 鳃裂：四道深缝，中间夹着外翻的鳃片
        G = Sculpt(); 
        for i in range(4): y = .003 + i * .021; P = [h(.066 - i * .003, y - .008, 1.668 - i * .006, .0042), h(.076 - i * .003, y + .002, 1.632 - i * .008, .0058), h(.070, y + .0, 1.596 - i * .006, .005), h(.054, y - .012, 1.566, .003)]; S.tube([(p[0] * 1.0, p[1] + .0105 * k, p[2], .0062 * k) for p in P], .006); S.tube(P, .004, True, '-'); G.tube(P, .001)
        s.mark['gill'] = G
        # 侧鳍（耳的位置）、头顶棘刺
        f = c['frill']; L = [(.115, .035, 1.815), (.162, .055, 1.785), (.182, .068, 1.73), (.172, .07, 1.672), (.138, .06, 1.628)]; O = [(.058, .0, 1.752), (.068, .006, 1.735), (.072, .01, 1.715), (.071, .013, 1.695), (.066, .016, 1.676)]
        if f: s.fin([h(*p) for p in O], [h(*(V3(o) + (V3(l) - V3(o)) * f * (1 + s.r.uniform(-.1, .12)))) for o, l in zip(O, L)], .0042 * k, .78, .5, True, .006, .0017, (.0, -.03, .03))
        n = 6; Y = np.linspace(-.105, .062, n); Zt = [1.787, 1.797, 1.8, 1.795, 1.78, 1.752]; Ln = np.array([.03, .062, .085, .092, .078, .05]) * c['crest'] * (1 + s.r.uniform(-.15, .15, n))
        if c['crest']: s.fin([h(0, y, z - .012) for y, z in zip(Y, Zt)], [h(s.r.normal(0, .004), y + l * .62 + .01, z + l * .8) for y, z, l in zip(Y, Zt, Ln)], .0046 * k, .55, .45, False, .008, .0019, (0, -.05, .06))
        for p, d, l in (((.045, -.02, 1.785), (.35, .55, .75), .055), ((.055, .03, 1.76), (.55, .7, .45), .048), ((.088, -.075, 1.765), (.6, .35, .7), .032), ((.07, -.055, 1.625), (.7, .4, -.45), .03))[c.get('brow', 3):]:
            d = unit(d); a = V3(h(*(V3(p) - d * .01))); d = s.hr() @ d; s.horn([(*a, .0065 * k), (*(a + d * l * k * .5), .0045 * k), (*(a + d * l * k * .85 + V3((0, .006, .0)) * k), .002 * k), (*(a + d * l * k * 1.1 + V3((0, .014, 0)) * k), .0004)], 'spine', sides=5)
        s.jaws()
    def jaws(s):
        """满口细牙：沿上下唇内侧排，长短不一，个别特别长"""
        c, r, h, k = s.c, s.r, s.h, s.c['head']
        for curve, sg, n in ((s.up, -1, c['teeth']), (s.dn, 1, c['teeth'])):
            q = spline(curve, 60); q = np.vstack([q, q[-2::-1] * V3((-1, 1, 1))]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); N = n * 2 - 1
            for row, (inn, lk, m) in enumerate(((.0055, 1, N), (.013, .6, N - 6))):
                for i in range(m):
                    u = (i + .5 + r.uniform(-.3, .3)) / m; x = L[-1] * (.07 + .86 * u); p = V3([np.interp(x, L, q[:, j]) for j in range(3)]); ctr = V3((0, -.09, p[2])); inw = unit(ctr - p) ; mid = 1 - abs(u - .5) * 2; l = (.011 + .017 * mid) * r.uniform(.55, 1.4) * lk * c['jaw'] * (1.15 if sg > 0 else 1)
                    if row == 0 and r.random() < .16: l *= 1.45
                    a = p + inw * (inn - r.uniform(0, .004)) - V3((0, 0, sg * .003)); d = unit(V3((0, 0, sg)) + inw * r.uniform(-.25, .25) + V3(r.normal(0, .17, 3)) - inw * r.uniform(0, .35)); b = a + d * l * .55 - inw * .0012; e = a + d * l + inw * l * .22; R = .0020 + l * .038; s.horns.append(dict(pts=V3([h(*a, R), h(*b, R * .72), h(*(b * .4 + e * .6), R * .42), h(*e, .0003)]), kind='tooth', sides=4 if row == 0 else 3, segs=2, seed=0))

# ---------- 位移与上色 ----------
def flow(V):
    """鳞片朝向：头向后、手臂向手、躯干和腿向下"""
    ax = np.abs(V[:, 0]); d = np.zeros_like(V); a = sm(.17, .24, ax) * (V[:, 2] > 1.3); hd = sm(1.58, 1.66, V[:, 2]); d[:, 2] = -(1 - hd); d[:, 1] = hd; d[:, 2] -= .2 * hd; d = d * (1 - a[:, None]); d[:, 0] += a * np.sign(V[:, 0]); return unit(d)
PAL = dict(back=(.046, .088, .082), dark=(.016, .030, .031), olive=(.105, .125, .062), belly=(.33, .33, .235), blush=(.27, .16, .135), fin=(.115, .062, .052), gill=(.25, .032, .032), lip=(.105, .06, .058), mouth=(.085, .018, .022), vein=(.075, .115, .12), scar=(.36, .24, .21), eye=(.40, 1.0, .72), glow=3.4)
def zones(s, V, N):
    """各区域遮罩：腹面、关节、手足末端、鳍等"""
    ax = np.abs(V[:, 0]); y, z = V[:, 1], V[:, 2]; k = s.c['head']; w = fbm(V, 9, 3, 5) * .35; tor = (1 - sm(.15, .2, ax)) * sm(.92, 1.0, z); arm = sm(.17, .24, ax) * (z > 1.3); leg = 1 - sm(.92, 1.0, z); hd = sm(1.57, 1.63, z) * (1 - arm)
    b = tor * (1 - hd) * sm(.05, .65, -N[:, 1] + w) * sm(.09, .03, y) + arm * sm(.35, .9, -N[:, 2] + w) * .7 + leg * sm(.3, .95, -N[:, 0] * np.sign(V[:, 0]) + w) * .55 + hd * sm(.35, .8, -N[:, 2] + w) * .85
    J = s.J; near = lambda p, r: np.exp(-(((np.stack([ax, y, z], -1) - V3(p)) ** 2).sum(-1)) / r ** 2); jt = near((.44, .057, 1.479), .045) + near((.099, -.02, .575), .055) + near((.69, .057, 1.476), .03) + near((.098, .03, .12), .04) + near((.1, -.03, 1.0), .06)
    sheet = sm(.0035, .0012, s.sheets.at(V)); end = np.maximum(sm(.66, .82, ax), sm(.18, .06, z)); g = lambda n, a, b_: sm(b_, a, s.mark[n].at(V)) if n in s.mark else np.zeros(len(V), F)
    return dict(belly=np.clip(b, 0, 1), joint=np.clip(jt, 0, 1), fin=sheet, end=end, head=hd, torso=tor, arm=arm, leg=leg, gill=g('gill', .0, .006), lip=g('lip', .001, .005), mouth=g('mouth', .0, .003), tongue=g('tongue', 0, .003), eye=g('eye', .001, .008), ax=ax)
def relief(s, g, vox):
    """给高模加鳞片、褶皱、血管，再上色"""
    V, N = g.V, g.normals(); c = s.c; p = {**PAL, **c.get('pal', {})}; Z = zones(s, V, N); soft = np.maximum.reduce([Z['mouth'], Z['lip'] * .85, Z['fin'], Z['gill'], Z['eye'] * .6]); hard = np.clip(1 - soft, 0, 1)
    D = flow(V); W = warp(V, 14, .012, 3); f = c.get('scale', 1.); big = Z['belly'] < .5
    def scales(fr, st, seed):
        q = W - D * ((W * D).sum(-1, keepdims=True) * (1 - st)); f1, f2, v, r = cells(q, fr / f, .62, seed); e = sm(0, .32, f2 - f1); t = (v * D).sum(-1); return e, t, r
    eb, tb, rb = scales(74, .62, 1); em, tm, rm = scales(135, .7, 2); es, ts, rs = scales(230, .9, 4)
    size = np.clip(.5 + .5 * fbm(V, 7, 2, 9) + .55 * Z['torso'] * sm(.0, .1, V[:, 1]) - .30 * Z['head'] + .25 * Z['head'] * sm(-.12, .02, V[:, 1]) + .22 * Z['head'] * (1 - Z['belly']) - .8 * Z['end'] - .5 * Z['joint'], 0, 1); wb = sm(.45, .7, size); ws = sm(.32, .08, size); wm = np.clip(1 - wb - ws, 0, 1)
    arm = (1 - Z['belly'] * .82) * hard * (1 - .5 * Z['joint']); amp = c.get('amp', 1.)
    hs = wb * (.0021 * eb + .0013 * (tb + .3) * eb + .0006 * rb) + wm * (.0015 * em + .0010 * (tm + .3) * em) + ws * .0010 * es; edge = wb * eb + wm * em + ws * es
    n1 = fbm(V, 26, 4, 1); n2 = fbm(V, 90, 3, 2); rid = 1 - np.abs(fbm(W, 17, 3, 21)); vein = sm(.955, .99, 1 - np.abs(fbm(W, 12, 2, 31))) * hard   # 血管
    al = (V * D).sum(-1) + .006 * fbm(V, 30, 2, 8); wr = np.sin(al * 2 * np.pi / .0085 + 3 * fbm(V, 22, 2, 7)); wrinkle = np.clip(Z['joint'] * 1.1 + Z['belly'] * Z['torso'] * .35 + Z['head'] * (1 - Z['mouth']) * .15, 0, 1) * hard; fold = sm(.80, .97, 1 - np.abs(fbm(W * V3((1, 1, 1.7)), 22, 3, 41))) * hard * np.clip(Z['belly'] + Z['head'] * .7 + .2, 0, 1)
    wart = np.zeros(len(V), F); f1, _, _, r = cells(V, 42, .8, 6); wart = sm(.34, .05, f1) * (r > .72) * hard * (1 - Z['belly'] * .6) * (1 - .6 * Z['end'])
    ray = np.sin(np.arctan2(V[:, 2] - 1.4, V[:, 1] + .02) * 160 + n1 * 3) * Z['fin']; tongue = Z['tongue'] * .0008 * noise(V, 420, 3)
    h = amp * hs * arm + n1 * .0026 * (1 - .7 * soft) - Z['head'] * hard * .0022 * sm(.72, .95, 1 - np.abs(fbm(W, 34, 3, 43))) + n2 * .0004 + wrinkle * wr * .0011 - fold * .0015 + vein * .0012 * (1 - .6 * arm) + wart * .0034 - .0011 * sm(.30, .12, cells(V, 210, .85, 12)[0]) * Z['head'] * hard + ray * .0003 + tongue + Z['gill'] * n2 * .0012 - Z['lip'] * (.0016 * sm(.1, .6, fbm(V, 120, 3, 77)) + .0006 * np.sin(np.arctan2(V[:, 0], V[:, 1] + .1) * 90 + n1 * 14))
    h *= c.get('relief', 1.); g.push(h); cav = g.curv(3, 1); wide = g.curv(30, 4)
    # 颜色
    n3 = fbm(V, 5.5, 4, 51); n4 = fbm(W, 15, 4, 61); band = sm(.05, .45, np.sin(al * 2 * np.pi / .13 + n3 * 5) * .5 + n4 * .7)
    C = mix(p['back'], p['olive'], sm(-.15, .4, n3)); C = mix(C, p['dark'], np.clip(band * .85 * (1 - Z['belly']) + Z['end'] * .45 * (1 - Z['belly'] * .5), 0, .9)); C = C * (.72 + .56 * (wb * rb + wm * rm + ws * rs))[:, None]   # 每片鳞深浅不同
    tip = arm * sm(.05, .5, wb * tb + wm * tm) * .5; C = mix(C, C * 1.7 + .03, tip)
    B = mix(p['belly'], p['blush'], sm(-.1, .5, n4 + .3 * Z['joint'])); B = mix(B, p['vein'], vein * .75); B = mix(B, V3(p['belly']) * .5, sm(.1, .5, fbm(V, 40, 3, 71)) * .5); B = mix(B, (.12, .14, .075), sm(-.05, .45, fbm(V * V3((1, 1, .5)), 17, 4, 73) + .25 * Z['joint']) * .6); C = mix(C, B, Z['belly'] * (.85 - .35 * band)); C = mix(C, p['scar'], sm(.42, .6, fbm(V * V3((1, 1, .45)), 13, 3, 81)) * .55 * hard)
    C = mix(C, p['fin'], Z['fin'] * .85); C = mix(C, V3(p['fin']) * .45, Z['fin'] * sm(0, .8, ray) * .6); C = mix(C, p['lip'], Z['lip'] * .75); C = mix(C, p['mouth'], Z['mouth']); C = mix(C, (.17, .075, .078), Z['tongue']); C = mix(C, p['gill'], Z['gill'] * .95); C = mix(C, V3(p['dark']) * 1.2, Z['eye'] * .7 * (1 - Z['mouth'])); C = mix(C, (.26, .24, .17), wart * .6)
    C = C * (1 + .60 * np.clip(cav, -1, .8) + .32 * np.clip(wide, -1, 1))[:, None] * (.40 + .60 * np.where(arm > .3, sm(.0, .5, edge), 1))[:, None]; g.C = np.clip(C, .012, .62)
    wet = sm(-.1, .5, fbm(V * V3((1, 1, .35)), 9, 3, 91)); R = .35 + .11 * n4 + .10 * (1 - edge) * arm - .12 * wet - .06 * np.clip(cav, 0, 1) + .06 * Z['belly']; R = mix(R, .16, np.maximum(Z['mouth'], Z['gill'])); R = mix(R, .24, Z['fin']); g.M = np.stack([np.clip(R, .13, .5), np.zeros(len(V)), .8 + .5 * Z['belly'] - .5 * Z['mouth']], -1).astype(F)
    if 'paint' in c: c['paint'](s, g, Z)
    return g
def eye_geo(s, n=40):
    """发光鱼眼：竖瞳、虹膜放射纹；巩膜边缘带血丝"""
    p = {**PAL, **s.c.get('pal', {})}; o = []
    for c, r, d in s.eyes:
        g = ellip(c, r, n, look(d)); e = g.d; a = np.arccos(np.clip(-e[:, 1], -1, 1)); ph = np.arctan2(e[:, 2], e[:, 0]); x, z = e[:, 0], e[:, 2]; pu = sm(-.12, .22, np.sqrt((x / .13) ** 2 + (z / .62) ** 2) - 1 + .10 * noise(np.stack([np.cos(ph), np.sin(ph), a * 0], -1), 4, 3)) ; pu = np.where(e[:, 1] < 0, pu, 1); st = .5 + .5 * noise(np.stack([np.cos(ph) * 3, np.sin(ph) * 3, a * .8], -1), 5, 3); iris = sm(1.02, .80, a); ringd = sm(.12, .0, np.abs(a - .94)); cl = .62 + .38 * fbm(e, 2.6, 4, 9); G = V3(p['eye']) * p['glow']
        g.E = (G[None] * (iris * pu * cl * (.22 + .9 * st ** 1.8) * (.35 + .80 * sm(.95, .30, a)) * (1 - ringd * .75))[:, None] + G[None] * .05 * (1 - iris)[:, None] * pu[:, None]).astype(F); g.C = mix(mix((.055, .06, .045), V3(p['eye']) * .22, iris), (.008, .008, .008), 1 - pu).astype(F); g.M = np.tile(V3((.09, 0, .05)), (len(g.V), 1)); g.push(np.where(e[:, 1] < 0, sm(1.0, .3, a), 0) * r * .10); o.append(g)
    return o
HC = dict(tooth=((.24, .15, .06), (.62, .56, .40), .24), claw=((.10, .085, .055), (.030, .026, .022), .22), spine=((.085, .095, .065), (.33, .29, .19), .34), ray=((.10, .085, .06), (.30, .22, .15), .32))
def horn_geo(h, pal=None):
    k = h['kind']; a, b, r = (pal or {}).get(k, HC[k]); L = np.linalg.norm(h['pts'][-1, :3] - h['pts'][0, :3]); hi = {'tooth': (8, 7), 'claw': (18, 22), 'spine': (14, 20), 'ray': (10, 20)}[k]; g = sweep(h['pts'], *hi); t = g.t; n = noise(g.V, 260, h['seed'] % 97)
    if k != 'tooth': rad = np.repeat(np.maximum(spline(h['pts'], hi[1] + 1)[:, 3], 1e-4), hi[0]); g.push(rad * (.09 * np.sin(g.a * 5 + n * 1.5) * (1 - t * .5) + .07 * np.sin(t * L / .0042 * 2 * np.pi + n * 2) * (1 - t) + .06 * n))
    q = t ** 1.3 if k != 'tooth' else sm(.0, .5, t); g.C = mix(a, b, q) * (1 + .28 * n + .15 * np.sin(g.a * 5))[:, None]; g.C = np.clip(g.C, .012, .7); g.M = np.tile(V3((r, 0, .4)), (len(g.V), 1)); g.M[:, 0] += .08 * n; return g

# ---------- 总装 ----------
def regions(s, fine=1.):
    """分区精度：头、手、脚细，身体稍粗"""
    k = s.c['head']; o = V3(s.c['hoff']); hb = (V3((-.21, -.31, 1.565)) + o * V3((1, 1, 0)), V3((.21, .2, 1.63)) + V3((0, 0, .29)) * k + o); hb[0][1] = .02 - .31 * k + o[1] if k > 1 else hb[0][1]; R = [(hb, .00135 * fine)]
    for a, b in (((.70, -.09, 1.38), (1.02, .20, 1.53)), ((-1.02, -.09, 1.38), (-.70, .20, 1.53))): R.append(((V3(a), V3(b)), .0014 * fine))
    R.append(((V3((-.23, -.29, -.01)), V3((.23, .16, .13))), .0017 * fine)); return R
def high_geo(s, fine=1.):
    R = regions(s, fine); L = []; box = (V3((-1.05, -.5, -.01)), V3((1.05, .55, 2.35)))
    for b, v in R: V, Q = s.S.mesh(b, v); L.append(relief(s, Geo(V, Q), v)); log('高模分区', len(Q))
    V, Q = s.S.mesh(box, .0023 * fine, [r[0] for r in R]); L.append(relief(s, Geo(V, Q), .0023)); log('高模身体', len(Q)); return L
def highs_of(s, fine=1.):
    L = high_geo(s, fine)
    if s.horns: L.append(grp(fuse([horn_geo(h, s.c.get('hornpal')) for h in s.horns]), 2))
    if s.eyes: L.append(grp(fuse(eye_geo(s)), 1))
    L += s.extraH; log('高模合计', sum(len(g.Q) for g in L) * 2); return L
def show(L, bump=.3, grain=900.): m = skin_mat('skin', bump, grain); return [g.obj(f'hi{i}', m) for i, g in enumerate(L)]
def fish_labels(s, V, N, W):
    """UV 分片：按骨骼部位和朝向"""
    B = s.bones; ax = np.abs(V[:, 0]); sx = (V[:, 0] > 0).astype(int); y, z = V[:, 1], V[:, 2]; lab = np.zeros(len(V), int); hand = ax > .70; arm = (ax > .19) & (z > 1.3) & ~hand; leg = (z < .97) & ~hand; foot = z < .13; hz = V3(s.h(0, 0, 1.62))[2]; head = (z > hz - .05 + np.clip(-y, -.05, .3) * -.15) & (ax < .28) & ~arm
    lab[:] = 10 + (N[:, 1] < 0) * 1 + sx * 2; i = arm; lab[i] = 20 + sx[i] * 2 + (N[i, 2] * .8 - N[i, 1] * .6 > 0); i = leg; lab[i] = 30 + sx[i] * 2 + (N[i, 1] < 0); i = foot; lab[i] = 40 + sx[i] * 2 + (N[i, 2] > .1)
    if hand.any(): fi = np.argmax(np.stack([W[:, [B.index(b) for b in B if f in b]].sum(1) for f in HAND] + [W[:, [B.index('LeftHand'), B.index('RightHand')]].sum(1) * .8], 1), 1); i = hand; lab[i] = 50 + sx[i] * 20 + fi[i] * 2 + (N[i, 2] > 0)
    i = head; hn = N[i] @ s.hr(); w6 = np.stack([hn[:, 0], -hn[:, 0], hn[:, 1] * .9, -hn[:, 1] * 1.05, hn[:, 2] * 1.05, -hn[:, 2]], 1); lab[i] = 100 + np.argmax(w6, 1); m = head & (s.mark['mouth'].at(V) < .002); lab[m] = 110 + (N[m, 2] > 0); sh = (s.sheets.at(V) < .0032) & ~hand & ~foot; lab[sh] = 200 + (N[sh] @ unit((.8, .3, .5)) > 0) + sx[sh] * 2 + arm[sh] * 4 + leg[sh] * 8 + head[sh] * 16; return lab
def body_w(s, o):
    """先从现有模型传权重，再重做手指，关节处抹匀"""
    ref = body(s.c.get('ref', 'deep')); transfer_weights(o, ref); W = get_w(o, s.bones); bpy.data.objects.remove(ref); V = verts(o); W = finger_w(V, W, s.bones, s.J); k = s.S  # 头部整块归 Head，免得下巴和鳍跟着脖子扭
    hz = s.h(0, 0, 1.62)[2]; ax = np.abs(V[:, 0]); hd = sm(hz - .03, hz + .03, V[:, 2] + np.clip(-V[:, 1] - .03, -.05, .2) * .45) * (ax < .28) * (1 - sm(.12, .2, V[:, 1]) * (V[:, 2] < hz + .02)); W *= (1 - hd)[:, None]; W[:, s.bones.index('Head')] += hd; hand = ax > .7; W = blur_w(o, W, 5, np.where(hand, .35, 1.)); return W, V
def build_fish(id, s, bind, wet=1, sheen=0, extrude=.006, ray=.014, samples=14):
    c = s.c; box = (V3((-1.05, -.5, -.01)), V3((1.05, .55, 2.35))); low = low_body(s.S, box, .0042, c['target'], .0010, lambda g: fbm(g.V, 26, 4, 1) * .0022); W, V = body_w(s, low); s.lowV, s.lowW = V, W
    me = low.data; P = np.array([p.center for p in me.polygons]); N = np.array([p.normal for p in me.polygons]); fw = W[np.array([p.vertices[0] for p in me.polygons])]; chart_seams(low, fish_labels(s, P, N, fw)); set_w(low, W, s.bones); L = [tag(low, 0)]; kd = KDTree(len(V)); [kd.insert(v, i) for i, v in enumerate(V)]; kd.balance()
    for h in s.horns: o = low_sweep(h['pts'], h['sides'], h['segs']); w = W[kd.find(h['pts'][0, :3] * .4 + h['pts'][1, :3] * .6)[1]]; set_w(o, np.tile(w, (len(o.data.vertices), 1)), s.bones); L.append(tag(o, 2))
    for c_, r_, d_ in s.eyes: g = ellip(c_, r_, 9, look(d_)); g.push(np.where(g.d[:, 1] < 0, sm(1.0, .3, np.arccos(np.clip(-g.d[:, 1], -1, 1))), 0) * r_ * .10); o = g.obj('eye'); bm = bmesh.new(); bm.from_mesh(o.data); [setattr(e, 'seam', len(e.link_faces) < 2 or {v.index // 18 for v in e.verts} == {4} or (sorted(v.index for v in e.verts)[1] - sorted(v.index for v in e.verts)[0] == 18 and min(v.index for v in e.verts) % 18 == 0 and min(v.index for v in e.verts) >= 72)) for e in bm.edges]; bm.to_mesh(o.data); bm.free(); set_w(o, np.tile(bone_w(s, 'Head'), (len(o.data.vertices), 1)), s.bones); L.append(tag(o, 1))
    for f in s.late: f(s, low)   # 需要知道体表位置和权重的零件
    for o, w in s.extraL: set_w(o, w(verts(o)) if callable(w) else np.tile(w, (len(o.data.vertices), 1)), s.bones); L.append(o)
    low = join(L, 'low'); log('低模', tris(low)); boost = c.get('boost') or (lambda C: 1 + 1.0 * (C[:, 2] > 1.6) * (np.abs(C[:, 0]) < .3) + .25 * (np.abs(C[:, 0]) > .7)); unwrap_charts(low, boost); highs = highs_of(s, 1.4 if 'draft' in sys.argv else 1.); Ls = lods(low); mat = finish(id, Ls, highs, bind, wet=wet, extrude=extrude, ray=ray, samples=8 if 'draft' in sys.argv else samples, sheen=sheen, bk=c.get('bk', {})); return low, highs
CLAY = [dict(target=(0, 0, .95), dist=3.6, angle=25, size=(900, 900)), dict(target=(0, 0, .95), dist=3.6, angle=160, size=(900, 900)), dict(target=(0, -.05, 1.68), dist=.95, angle=30, size=(900, 900), height=.12), dict(target=(0, -.02, 1.6), dist=1.1, angle=88, size=(900, 900), height=.05), dict(target=(0, .02, 1.3), dist=1.5, angle=15, size=(900, 900)), dict(target=(.8, .05, 1.47), dist=.8, angle=20, size=(900, 900), height=.9)]
def bone_w(s, b):
    w = np.zeros(len(s.bones), F)
    for k, v in ({b: 1.} if isinstance(b, str) else b).items(): w[s.bones.index(k)] = v
    return w
def run(id, make, bind, views=CLAY, **k):
    """blender -P <脚本> -- clay|full；clay 只出高模预览"""
    reset(3); s = make(); log('基本体', len(s.S.P), '角', len(s.horns))
    if 'clay' in sys.argv:
        if s.late: V, Q = s.S.mesh((V3((-1.05, -.5, -.01)), V3((1.05, .55, 2.35))), .008); o = Geo(V, Q).obj('tmp'); s.lowV, s.lowW = V, np.zeros((len(V), len(s.bones)), F); [f(s, o) for f in s.late]; [bpy.data.objects.remove(x) for x in [o] + [a for a, _ in s.extraL]]
        show(highs_of(s, 1.3)); shots(f'{WORK}/clay', id, views)
    else: build_fish(id, s, bind, **k)
    log('完成')
