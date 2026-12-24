"""四张图版的高模。材质编号见 comp.py"""
from hp import *
ST, STR, BRK, MOR, SLA, CLA, LEAD, SOOT = 1, 2, 3, 4, 5, 6, 7, 8
CRM, GRN, OXB, NVY, BAR, BARV, TAR, OCH, BLU = 11, 12, 13, 14, 15, 16, 17, 18, 19   # V 结尾是竖纹
CRMV, GRNV, OXBV, NVYV, BLUV, OCHV = 21, 22, 23, 24, 25, 26
IRN, COP, RIP, BRS, RST, PLT, ROP, GLD, CAN, ZNC = 31, 32, 33, 34, 35, 36, 37, 38, 39, 40
LF1, LF2, STM, PAP, INK, LIN, CRT, CRTL, SIL, PAN, PANL, FLM, MOS, NET, LAC, RED, PAPB = 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67
def stone():
    s = Sheet('stone', 3); R = s.R; jit = lambda a: R.uniform(-a, a)
    def ash(s, h):
        for r in range(2):
            for k in range(5): x = k * .8 + r * .4; [s.box(o + x + .003, r * .28 + .004, o + x + .797, r * .28 + .276, 0, .05 + jit(.004), ST, .012, seg=3) for o in ((0, -4) if x + .8 > 4 else (0,))]
        s.box(0, 0, 4, h, -.05, .012, MOR, 0)
    def smo(s, h):
        x = 0
        for l in (1.35, 1.2, 1.45): s.box(x + .0015, .002, x + l - .0015, h - .002, -.05, .03 + jit(.002), ST, .011, seg=3); x += l
    def mould(s, h): a = [(0, .0), (.012, .02), (.03, .024), (.034, .03)] + [(.034 + .11 * t, .03 + .05 * (t - math.sin(2 * math.pi * t) / 6.28 * 1.5)) for t in np.linspace(.02, 1, 14)] + [(.146, .083), (.15, .09)] + arcp(.17, .09, .02, 180, 0, 8)[1:] + [(.192, .088), (.196, .098), (.23, .1), (.24, .085)]; s.prof(0, 4, a, ST)
    def dent(s, h):
        s.prof(0, 4, [(0, .0), (.006, .012), (.022, .014), (.026, .004), (h - .036, .004), (h - .034, .05), (h - .006, .052), (h, .04)], ST)
        for k in range(28): s.box(k / 7 + .026, .036, k / 7 + .117, h - .034, 0, .042 + jit(.003), ST, .007)
    def egg(s, h):
        s.prof(0, 4, [(0, 0), (.004, .014), (.018, .016), (.022, .0), (h - .026, .0), (h - .022, .02), (h - .004, .022), (h, .01)], ST)
        for k in range(32): x = k / 8 + .0625; s.dome(x, .078, 0, .034, .03, ST, .05); s.rev(x, .078, [(.04, 0), (.043, .012), (.049, .012), (.052, 0)], ST, 20, sy=1.35); s.shape([(x + .0625 - .008, .13), (x + .0625, .03), (x + .0625 + .008, .13)], 0, .02, ST, .004)
    def rough(s, h):
        s.box(0, 0, 4, h, -.05, .004, MOR, 0)
        for k in range(8):
            x0, x1 = k * .5 + .005, k * .5 + .495; nx, ny = 26, 22; P = []; amp = [.03, .012, .034, .02, .006, .03, .014, .026][k]
            cs = [(R.uniform(x0, x1), R.uniform(0, h), R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(.3, 1)) for _ in range(9)]
            for b in range(ny + 1):
                for a in range(nx + 1):
                    x, y = x0 + (x1 - x0) * a / nx, .005 + (h - .01) * b / ny; e = min(x - x0, x1 - x, y - .005, h - .005 - y); f = max(-9, min(((x - c[0]) * c[2] + (y - c[1]) * c[3]) * .35 + c[4] * .05 for c in cs)); P.append((x, y, .02 + (0 if e < .001 else min(1, e / .035) ** .5 * (.012 + amp * (.6 + f * 9)) if e > .02 else .012 * min(1, e / .01))))
            W = nx + 1; s.add(P, [(b * W + a, b * W + a + 1, (b + 1) * W + a + 1, (b + 1) * W + a) for b in range(ny) for a in range(nx)], STR)
    def brick(s, h):
        s.box(0, 0, 4, h, -.05, .006, MOR, 0); L = 4 / 17
        for r in range(8):
            for k in range(17): x = (k + (r % 2) * .5) * L; [s.box(x + o + .006, r * .075 + .006, x + o + L - .006, r * .075 + .069, -.02, .017 + jit(.005), BRK, .007, rot=jit(.012)) for o in ((0, -4) if x + L > 4 else (0,))]
    def slate(s, h):
        s.box(0, 0, 4, h, -.1, -.03, SOOT, 0)
        for r in range(4):
            for k in range(17):
                x = (k + (r % 2) * .5 - .5) * .25; y = (r - 1) * .22 + jit(.007); s.box(x + .003, y, x + .247, y + .3, -.004, .012 + jit(.003), SLA, .003, tilt=-.028, rot=jit(.012), seg=1)
    def ridge(s, h):
        for k in range(12):
            x = k / 3; s.prof(x + .002, x + .331, [(0, 0), (.004, .02)] + [(.13 - .118 * math.cos(math.radians(a)), .1 * math.sin(math.radians(a)) + .02) for a in range(0, 181, 12)] + [(.256, .02), (.26, 0)], CLA)
            s.prof(x + .29, x + .331, [(.002, .0)] + [(.13 - .127 * math.cos(math.radians(a)), .112 * math.sin(math.radians(a)) + .022) for a in range(0, 181, 12)] + [(.258, 0)], CLA)
    def clay(s, h): s.prof(0, 4, [(0, .0), (.004, .012), (.022, .013), (.028, .004), (.09, .003), (.094, .01), (.106, .01), (.11, .003), (h - .034, .003), (h - .028, .018), (h - .006, .019), (h, .006)], CLA)
    def lead(s, h):
        s.box(0, 0, 4, h, -.05, .004, LEAD, .002)
        for k in range(8): s.prof(k * .5 + .001, k * .5 + .024, [(0, .004), (.003, .012), (h - .003, .012), (h, .004)], LEAD)
    def soot(s, h): s.box(0, 0, 4, h, -.05, .02, SOOT, .008)
    for n, h, f in (('ash', .56, ash), ('smooth', .36, smo), ('mould', .24, mould), ('dentil', .2, dent), ('egg', .16, egg), ('rough', .44, rough), ('brick', .6, brick), ('slate', .66, slate), ('ridge', .26, ridge), ('clay', .18, clay), ('lead', .16, lead), ('soot', .18, soot)): s.strip(n, h, f)
    return s
def wm():
    s = Sheet('wm', 5); R = s.R; jit = lambda a: R.uniform(-a, a)
    flat = lambda i: lambda s, h: s.box(0, .001, 4, h - .001, -.05, .02, i, .006, seg=3)
    mou = lambda i: lambda s, h: s.prof(0, 4, [(0, 0), (.003, .012), (.012, .016), (.02, .016), (.024, .008)] + arcp(.044, .008, .02, 180, 0, 8) + [(.068, .006)] + [(.068 + .034 * t, .006 + .02 * t * t) for t in np.linspace(0, 1, 6)] + [(.106, .03), (.116, .03), (.12, .02)], i)
    for n, i in (('cream', CRM), ('green', GRN), ('ox', OXB), ('bare', BAR)): s.strip(n, .14, flat(i)); s.strip(n + '_m', .12, mou(i))
    def wb(s, h):
        for k in range(4):
            x = 0
            for l in ((1.7, 2.3), (4,), (2.6, 1.4), (1.1, 2.9))[k]: s.box(x + .001, k * .15 - .03, x + l - .001, k * .15 + .149, -.01, .014, TAR, .003, tilt=-.02); x += l
    s.strip('wboard', .6, wb)
    def pl(s, h):
        s.box(0, 0, 4, h, -.06, -.02, SOOT, 0)
        for k in range(2):
            x = 0
            for l in ((1.6, 2.4), (2.7, 1.3))[k]:
                s.box(x + .002, k * .2 + .003, x + l - .002, k * .2 + .197, -.05, .016 + jit(.004), BAR, .005)
                for a in (.05, l - .05, l * .5):
                    for b in (.05, .15): s.dome(x + a, k * .2 + b, .015, .007, .004, RST, n=8, m=3)
                x += l
    s.strip('plank', .4, pl); s.strip('iron', .22, flat(IRN))
    def cop(s, h):
        s.box(0, 0, 4, h, -.05, .01, COP, 0)
        for k in range(4): s.box(k + .02, -.01, k + .07, h + .01, 0, .017, BRS, .004); s.box(k + .5, -.01, k + .506, h + .01, 0, .013, COP, .002)
    def rip(s, h):
        s.box(0, 0, 4, h, -.05, .01, RIP, 0)
        for k in range(4):
            s.box(k + .0, -.01, k + .06, h + .01, 0, .016, RIP, .003)
            for y in range(6): s.dome(k + .03, .025 + y * .05, .016, .011, .009, RIP, n=10, m=4)
    s.strip('copper', .3, cop); s.strip('pipe', .3, rip); s.strip('brass', .16, flat(BRS)); s.strip('rust', .22, flat(RST))
    def plt(s, h):
        for k in range(4):
            s.box(k + .002, .002, k + .998, h - .002, -.05, .012, PLT, .004)
            for a in range(12): x = k + .04 + a * .0836; [s.dome(x, y, .012, .012, .009, PLT, n=10, m=4) for y in (.035, h - .035)]
            for a in range(1, 4): [s.dome(x, a * h / 4, .012, .012, .009, PLT, n=10, m=4) for x in (k + .04, k + .96)]
    s.strip('plate', .36, plt)
    def rope(s, h):
        for k in range(-3, 60): x = k / 14; s.tube([(x + t * .1, .002 + t * .076, .02 + .02 * math.sin(t * math.pi)) for t in np.linspace(0, 1, 6)], .024, ROP)
        s.box(0, 0, 4, h, -.05, 0, ROP, 0)
    s.strip('rope', .08, rope); s.strip('glass', .1, lambda s, h: s.box(0, 0, 4, h, -.05, .01, GLD, 0))
    def can(s, h): s.box(0, 0, 4, h, -.05, .01, CAN, 0); [s.prof(k * .5 - .01, k * .5 + .01, [(0, .013), (h, .013)], CAN) for k in range(1, 8)]
    s.strip('canvas', .22, can); return s
MOL = [(0, 0), (.003, .016), (.014, .02)] + arcp(.024, .016, .01, 160, 0, 6) + [(.036, .012), (.05, .002), (.052, -.004)]   # 门板外圈压条
def panel_():
    s = Sheet('panel', 7); R = s.R; W, H, K = 1.05, 2.12, 480
    def pane(x0, y0, x1, y1, v, up=.012, m=MOL):   # 一块凸起的门芯板
        s.ring(x0, y0, x1, y1, [(d, .03 + z) for d, z in m], v); s.box(x0 + .05, y0 + .05, x1 - .05, y1 - .05, -.02, .02 + up, v, .018, seg=3)
    def stiles(w, h, v, hz, xs, ys, z=.03):   # xs 竖梃区间，ys 横档区间
        s.box(0, 0, w, h, -.05, .004, v, 0)
        for a, b in ys: s.box(xs[0][1] + .001, a, xs[-1][0] - .001, b, -.02, z, hz, .002)
        for a, b in xs: s.box(a, 0, b, h, -.02, z + .0005, v, .002)
    def furniture(x, y): s.box(x - .03, y - .11, x + .03, y + .11, .03, .036, BRS, .003); s.dome(x, y + .04, .036, .012, .006, BRS)
    def d1(s, w, h):   # 四芯板
        stiles(w, h, GRNV, GRN, [(0, .13), (.475, .575), (.92, w)], [(0, .24), (.88, 1.06), (h - .14, h)])
        for a, b in ((.13, .475), (.575, .92)): pane(a, .24, b, .88, GRNV); pane(a, 1.06, b, h - .14, GRNV)
        s.box(.36, .945, .69, 1.0, .03, .036, BRS, .004); s.box(.39, .962, .66, .984, .034, .04, SOOT, .002); furniture(.975, 1.0)
    def d2(s, w, h):   # 上部拱形芯板，铁踢脚板
        stiles(w, h, OXBV, OXB, [(0, .12), (.485, .565), (.93, w)], [(0, .26), (.78, .92), (1.22, 1.3), (h - .12, h)])
        for a, b in ((.12, .485), (.565, .93)):
            pane(a, .26, b, .78, OXBV, .02); pane(a, .92, b, 1.22, OXBV); c, r = (a + b) / 2, (b - a) / 2 - .006; out = [(a + .006, 1.3), (b - .006, 1.3)] + circ(c, h - .13 - r, r, 24, 0, math.pi); s.box(a, 1.6, b, h - .12, -.02, .029, OXB, 0)
            s.shape(out, .0, .044, OXBV, .012); q = [(c + (x - c) * .82, 1.33 + (y - 1.3) * .93) for x, y in out]; s.shape(q, .03, .05, SOOT, .001); s.shape([(c + (x - c) * .8, 1.336 + (y - 1.3) * .925) for x, y in out], .03, .058, OXBV, .014)
        s.box(.03, .03, w - .03, .22, .03, .034, BRS, .003); [s.dome(x, y, .034, .007, .005, BRS, n=10, m=3) for x in np.linspace(.05, w - .05, 7) for y in (.045, .205)]; furniture(.99, 1.06)
    def d3(s, w, h):   # 木板门，铁铰链带和铆钉
        s.box(0, 0, w, h, -.05, -.01, SOOT, 0); x = 0
        for l in (.19, .23, .2, .22, .21): s.box(x + .003, 0, x + l - .003, h, -.03, .02 + jit(.004), BARV, .008); x += l
        for y in (.3, 1.75):
            s.shape(smooth([(-.01, y - .035), (.6, y - .022), (.72, y - .05), (.8, y - .02), (.88, y), (.8, y + .02), (.72, y + .05), (.6, y + .022), (-.01, y + .035)], 5), .02, .034, IRN, .004); [s.dome(q, y, .034, .013, .01, RST) for q in (.06, .24, .42, .6)]
        for y in (.12, .55, 1.0, 1.45, 1.98): [s.dome(q, y, .022, .012, .009, IRN) for q in np.linspace(.09, .95, 6)]
        s.rev(.92, 1.02, [(.05, .02), (.05, .03), (.03, .036), (0, .036)], IRN, 20); s.box(.4, 1.5, .65, 1.72, .02, .034, IRN, .005); [s.box(.43 + k * .055, 1.52, .445 + k * .055, 1.7, .03, .044, IRN, .004) for k in range(4)]
    def d4(s, w, h):   # 上半玻璃的店门
        stiles(w, h, BLUV, BLU, [(0, .12), (.93, w)], [(0, .24), (.8, .96), (h - .12, h)]); pane(.12, .24, .93, .8, BLUV, .018); s.ring(.12, .96, .93, h - .12, [(d, .03 + z) for d, z in MOL], BLUV); s.box(.15, .99, .9, h - .15, -.02, .006, GLD, 0)
        for k in (1, 2): s.box(.12 + .81 * k / 3 - .012, .98, .12 + .81 * k / 3 + .012, h - .14, 0, .026, BLUV, .006)
        for k in (1, 2, 3): y = .96 + (h - 1.08) * k / 4; s.box(.15, y - .012, .9, y + .012, 0, .027, BLU, .006)
        furniture(.99, .88)
    jit = lambda a: R.uniform(-a, a)
    for k, f in enumerate((d1, d2, d3, d4)): s.piece(f'door{k + 1}', 4 + k * 512, 4, W, H, K, f)
    y0 = 1028
    def louv(v, hz):
        def f(s, w, h):
            stiles(w, h, v, hz, [(0, .055), (w - .055, w)], [(0, .1), (h * .47, h * .47 + .07), (h - .07, h)])
            for a, b in ((.1, h * .47), (h * .47 + .07, h - .07)): n = int((b - a) / .042); [s.box(.055, a + (b - a) * k / n - .004, w - .055, a + (b - a) * (k + 1) / n + .006, .0, .006, hz, .003, tilt=-.034) for k in range(n)]
        return f
    def heart(v, hz):
        def f(s, w, h):
            stiles(w, h, v, hz, [(0, .07), (w - .07, w)], [(0, .1), (h * .45, h * .45 + .08), (h - .08, h)]); pane(.07, .1, w - .07, h * .45, v); pane(.07, h * .45 + .08, w - .07, h - .08, v); c, y = w / 2, h * .74
            s.shape(smooth([(c, y - .07), (c + .055, y), (c + .045, y + .05), (c + .015, y + .05), (c, y + .03), (c - .015, y + .05), (c - .045, y + .05), (c - .055, y)], 4), .02, .034, SOOT, .001)
        return f
    def ledge(s, w, h):
        s.box(0, 0, w, h, -.05, -.02, SOOT, 0); [s.box(a + .003, jit(.01), b - .003, h - abs(jit(.015)), -.03, .008 + jit(.003), BARV, .006) for a, b in ((0, .17), (.17, .31), (.31, w))]
        for y in (.25, h - .3): s.box(.01, y, w - .01, y + .12, .0, .034, BAR, .006); [s.dome(x, y + .06, .034, .008, .006, RST, n=8, m=3) for x in (.08, .24, .42)]
        s.box(.2, .3, .3, h - .3, .0, .026, BAR, .006, rot=.16)
    for k, f in enumerate((louv(GRNV, GRN), louv(CRMV, CRM), heart(OXBV, OXB), heart(BLUV, BLU), ledge, louv(NVYV, NVY))): s.piece(f'shut{k + 1}', 4 + k * 204, y0 + 200, .5, 1.95, 392, f)
    # 招牌：圆形木牌上的浮雕图案
    def sign(bg, art, sq=False):
        def f(s, w, h):
            c = w / 2
            if sq: s.box(.01, .01, w - .01, h - .01, -.03, .02, bg, .008); s.ring(.01, .01, w - .01, h - .01, [(0, .02), (.004, .034), (.026, .036), (.032, .02)], BRS)
            else: s.rev(c, c, [(0, .02), (c - .05, .02), (c - .046, .034), (c - .03, .04), (c - .014, .036), (c - .008, .0)], bg, 48); s.rev(c, c, [(c - .056, .02), (c - .052, .03), (c - .044, .03), (c - .04, .02)], BRS, 48)
            art(s, c)
        return f
    def fish(s, c):
        s.shape(smooth([(c - .22, c + .01), (c - .12, c + .085), (c + .02, c + .09), (c + .12, c + .03), (c + .2, c + .1), (c + .18, c), (c + .2, c - .09), (c + .12, c - .02), (c + .02, c - .08), (c - .12, c - .07)], 6), .02, .046, BRS, .014); s.shape(smooth([(c - .05, c + .08), (c + .03, c + .14), (c + .06, c + .07)], 4), .02, .036, BRS, .006); s.shape(smooth([(c - .06, c - .07), (c, c - .13), (c + .03, c - .07)], 4), .02, .036, BRS, .006)
        s.dome(c - .15, c + .025, .045, .012, .008, SOOT, n=12); [s.tube([(c + x + .015 * math.cos(a), c + y + .028 * math.sin(a), .047) for a in np.linspace(1.9, 4.4, 6)], .003, SOOT) for x in (-.07, -.03, .01, .05) for y in (-.03, .025)]; s.tube([(c - .1, c + .06, .046), (c - .115, c, .049), (c - .1, c - .045, .046)], .004, SOOT)
    def mug(s, c):
        s.shape([(c - .13, c - .16), (c + .07, c - .16), (c + .09, c + .09), (c - .15, c + .09)], .02, .05, BAR, .012); [s.box(c - .145, c + y, c + .085, c + y + .026, .04, .058, BRS, .005) for y in (-.13, .04)]; s.tube(smooth([(c + .08, c + .05), (c + .17, c + .04), (c + .17, c - .09), (c + .075, c - .11)], 6, False), .017, BRS, z=.035)
        [s.dome(c + x, c + y, .03, r, .026, CRM, n=14) for x, y, r in ((-.12, .1, .045), (-.05, .13, .055), (.03, .115, .05), (.08, .085, .035), (-.15, .06, .025))]
    def mort(s, c):
        s.shape(smooth([(c - .15, c + .04), (c - .11, c - .08), (c - .04, c - .12), (c - .07, c - .17), (c + .07, c - .17), (c + .04, c - .12), (c + .11, c - .08), (c + .15, c + .04)], 5), .02, .056, BRS, .016); s.box(c - .17, c + .02, c + .17, c + .055, .03, .064, BRS, .01); s.tube([(c - .02, c + .02, .04, 1), (c + .1, c + .15, .045, 1), (c + .13, c + .185, .045, 1.8)], .016, BRS)
        s.tube(smooth([(c - .11, c + .06), (c - .16, c + .12), (c - .06, c + .15), (c - .1, c + .2), (c - .05, c + .22)], 6, False), .013, GRN, z=.034); s.dome(c - .05, c + .22, .034, .02, .014, GRN)
    def clk(s, c):
        s.rev(c, c, [(0, .026), (.17, .026), (.175, .04), (.195, .042), (.2, .02)], BRS, 40); s.rev(c, c, [(0, .03), (.165, .03)], CRM, 40)
        for k in range(12): a = k / 12 * 6.283; s.box(c + math.cos(a) * .14 - .018, c + math.sin(a) * .14 - .005, c + math.cos(a) * .14 + .018, c + math.sin(a) * .14 + .005, .03, .036, SOOT, .001, rot=a)
        s.shape([(c - .008, c - .03), (c + .008, c - .03), (c + .004, c + .11), (c - .004, c + .11)], .03, .04, IRN, .002); s.shape([(c - .02, c - .015), (c - .012, c - .025), (c + .085, c + .04), (c + .08, c + .05)], .03, .04, IRN, .002); s.dome(c, c, .038, .014, .008, BRS)
    def anc(s, c):
        s.tube([(c, c + .15), (c, c - .15)], .02, IRN, z=.035); s.tube([(c - .09, c + .09), (c + .09, c + .09)], .016, IRN, z=.036); s.rev(c, c + .18, [(.022, .02), (.026, .04), (.036, .044), (.042, .036), (.044, .02)], IRN, 20); s.tube(smooth([(c - .16, c - .03), (c - .12, c - .12), (c, c - .165), (c + .12, c - .12), (c + .16, c - .03)], 6, False), .021, IRN, z=.036)
        for q in (-1, 1): s.shape([(c + q * .16, c + .02), (c + q * .2, c - .055), (c + q * .115, c - .045)][::q], .02, .05, IRN, .006)
        s.tube(smooth([(c + .02, c + .2), (c + .1, c + .12), (c - .06, c + .04), (c + .09, c - .04), (c - .05, c - .1), (c + .05, c - .19)], 7, False), .011, ROP, z=.052)
    def oct_(s, c):
        s.dome(c, c + .06, .02, .085, .05, OXB, .115, n=28, m=9); [s.dome(c + q * .042, c + .02, .06, .02, .014, OCH, n=14) for q in (-1, 1)]; [s.dome(c + q * .042, c + .02, .07, .006, .008, SOOT, .013, n=8) for q in (-1, 1)]
        for k in range(8): a = math.pi + (k + .5) / 8 * math.pi; q = 1 if k > 3 else -1; L = .15 + (k % 2) * .035; p = [(c + math.cos(a) * r + q * .035 * math.sin(r * 26 + k), c - .03 + math.sin(a) * r * .95, .035, 1.35 - r * 5) for r in np.linspace(.02, L + .03, 22)]; s.tube(p, .022, OXB)
    def key(s, c):
        s.rev(c, c + .12, [(.035, .02), (.04, .042), (.055, .048), (.068, .042), (.072, .02)], BRS, 28); s.tube([(c, c + .06), (c, c - .18)], .017, BRS, z=.036); s.box(c + .005, c - .18, c + .085, c - .145, .02, .05, BRS, .006); s.box(c + .005, c - .125, c + .065, c - .095, .02, .05, BRS, .006); s.rev(c, c + .045, [(0, .06), (.026, .056), (.03, .02)], BRS, 20)
    def boot(s, c): s.shape(smooth([(c - .09, c + .17), (c + .05, c + .17), (c + .045, c - .02), (c + .1, c - .07), (c + .18, c - .1), (c + .185, c - .145), (c - .02, c - .14), (c - .1, c - .145), (c - .085, c)], 5), .02, .055, TAR, .018); s.box(c - .1, c - .175, c + .19, c - .145, .02, .05, SOOT, .006); s.box(c - .1, c + .13, c + .055, c + .175, .03, .064, BRS, .008); [s.tube([(c + .0, c + y, .056), (c + .046, c + y + .012, .054)], .004, OCH) for y in (.09, .05, .01, -.03)]
    for k, (n, b, a) in enumerate((('fish', NVY, fish), ('mug', OXB, mug), ('mortar', CRM, mort), ('clock', GRN, clk), ('anchor', CRM, anc), ('kraken', NVY, oct_), ('key', OXB, key), ('boot', OCH, boot))): s.piece('sign_' + n, 1230 + (k % 3) * 268, y0 + 4 + (k // 3) * 268, .52, .52, 504, sign(b, a))
    # 拱心石面具、通风格栅、阀轮、店招横板
    def mask(s, w, h):
        c = w / 2; s.shape([(.03, .0), (w - .03, 0), (w - .002, h), (.002, h)], -.02, .03, ST, .01); s.dome(c, h * .6, .02, .085, .06, ST, .12, n=28, m=10)
        for q in (-1, 1): s.dome(c + q * .038, h * .62, .058, .022, .014, SOOT, .014, n=14); s.tube(smooth([(c + q * .01, h * .66), (c + q * .04, h * .7), (c + q * .075, h * .64)], 5, False), .012, ST, z=.068); [s.tube([(c + q * (.012 + k * .02) + .012 * math.sin(t * 7 + k), h * .48 - t * .17, .07 - t * .03, 1.1 - t * 2.4) for t in np.linspace(0, .36, 14)], .015, ST) for k in range(3)]
        s.dome(c, h * .55, .066, .016, .022, ST, .034, n=12)
    s.piece('mask', 1230 + 2 * 268 + 4, y0 + 4 + 2 * 268, .34, .42, 504, mask)
    def grille(s, w, h):
        s.box(0, 0, w, h, -.05, -.02, SOOT, 0); s.ring(0, 0, w, h, [(0, 0), (.003, .018), (.03, .02), (.034, 0), (.036, -.02)], IRN)
        for k in range(6):
            for j in range(3): s.rev(.03 + (k + .5) * (w - .06) / 6, .03 + (j + .5) * (h - .06) / 3, [(.026, -.015), (.029, .008), (.036, .01), (.041, .006), (.042, -.015)], IRN, 18)
        [s.dome(x, y, .02, .008, .006, RST, n=8, m=3) for x in (.016, w - .016) for y in (.016, h - .016)]
    s.piece('grille', 4, y0 + 4, .56, .32, 500, grille)
    def wheel(s, w, h):
        c = w / 2; s.rev(c, c, [(c - .05, .02), (c - .046, .044), (c - .028, .056), (c - .01, .044), (c - .004, .02)], RED, 40); s.rev(c, c, [(0, .06), (.03, .056), (.045, .03), (.047, 0)], RED, 24); [s.tube([(c, c, .03), (c + math.cos(k * 1.2566) * (c - .03), c + math.sin(k * 1.2566) * (c - .03), .03)], .013, RED) for k in range(5)]; s.dome(c, c, .058, .015, .012, BRS)
    s.piece('wheel', 296, y0 + 4, .36, .36, 500, wheel)
    def board(v, hz):
        def f(s, w, h): s.box(0, 0, w, h, -.05, .01, v, .004); s.ring(.01, .01, w - .01, h - .01, [(0, .01), (.004, .03), (.02, .034), (.03, .024), (.042, .022), (.048, .01)], hz); [s.shape(smooth([(w / 2 + q * (.62 * t0 + .0), h / 2 + y) for t0, y in ((.15, 0), (.4, .05), (.8, .03), (1, 0), (.8, -.03), (.4, -.05))], 5), .01, .026, BRS, .006) for q in (-1, 1)]; s.dome(w / 2, h / 2, .01, .06, .024, BRS, .06, n=24)
        return f
    s.piece('board1', 484, y0 + 4, 1.72, .4, 212, board(GRN, GRN)); s.piece('board2', 484, y0 + 96, 1.72, .4, 212, board(NVY, NVY))
    def gauge(s, w, h): c = w / 2; s.rev(c, c, [(0, .03), (c - .03, .03), (c - .026, .05), (c - .012, .054), (c - .002, .04), (c, 0)], BRS, 32); s.rev(c, c, [(0, .034), (c - .032, .034)], CRM, 32); [s.box(c + math.cos(a) * (c * .66) - .01, c + math.sin(a) * (c * .66) - .003, c + math.cos(a) * (c * .66) + .01, c + math.sin(a) * (c * .66) + .003, .034, .037, SOOT, .0005, rot=a) for a in np.linspace(-.6, 3.74, 11)]; s.shape([(c - .006, c - .02), (c + .006, c - .02), (c + .05, c + .06)], .034, .042, RED, .001)
    s.piece('gauge', 856, y0 + 4, .22, .22, 500, gauge)
    def cap(s, w, h):   # 牛腿正面的叶饰
        s.box(0, 0, w, h, -.05, .01, ST, .006); c = w / 2; [s.tube([(c + q * (.012 + .03 * k) * (.4 + t), .03 + t * (h - .07 - k * .05), .015 + .02 * math.sin(t * 3), 1.3 - t * .7) for t in np.linspace(0, 1, 12)], .016, ST) for k in range(3) for q in (-1, 1)]; [s.rev(c + q * w * .25, h - .05, [(0, .034), (.012, .034), (.016, .022), (.022, .022), (.026, .036), (.036, .036), (.042, .01)], ST, 18) for q in (-1, 1)]
    s.piece('leaf', 976, y0 + 4, .2, .36, 500, cap)
    return s
def cut():
    s = Sheet('cut', 11); R = s.R; jit = lambda a: R.uniform(-a, a)
    LEAF = [(0, 0), (.1, -.13), (.34, -.2), (.3, -.02), (.52, .1), (.3, .18), (.24, .36), (.12, .36), (0, .78), (-.12, .36), (-.24, .36), (-.3, .18), (-.52, .1), (-.3, -.02), (-.34, -.2), (-.1, -.13)]; LF = smooth(LEAF, 2)
    def leaf(x, y, z, r, a, i):   # 五裂常春藤叶：中脉下凹，边缘微翘
        c, t = math.cos(a), math.sin(a); tx, ty = jit(.35), jit(.35); P = []
        for k, q in [(0, (0, .12))] + [(1, p) for p in LF]: px, py = q[0] * r, q[1] * r; P.append((x + px * c - py * t, y + px * t + py * c, z + (px * tx + py * ty) + (abs(q[0]) * .22 - (q[1] - .1) ** 2 * .3) * r))
        n = len(LF); s.add(P, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], i)
    def ivy(n, seed, dens, shape_):
        def f(s, w, h):
            R.seed(seed)
            for k in range(n):
                x = R.uniform(.1, .9) * w; y = .02; p = [(x, y, .01)]; a = math.pi / 2
                while y < h * .97 and .04 * w < x < .96 * w and len(p) < 60: a += jit(.35); a = max(.5, min(2.64, a)); x += math.cos(a) * .035; y += math.sin(a) * .035; p.append((x, y, .012 + .008 * math.sin(len(p))))
                s.tube(p, .0055, STM)
                for (x, y, z) in p:
                    for _ in range(dens):
                        X, Y = x + jit(.06), y + jit(.05)
                        if shape_(X / w, Y / h) < R.random() * .8 or not (.05 < X < w - .05 and .05 < Y < h - .05): continue
                        leaf(X, Y, .02 + R.random() * .05, R.uniform(.04, .075), math.pi + jit(1.1), R.choice((LF1, LF1, LF2)))
        return f
    s.piece('ivy1', 4, 4, 1.0, 1.0, 504, ivy(9, 1, 3, lambda u, v: min(1, 1.5 * (1 - abs(2 * u - 1) ** 3)))); s.piece('ivy2', 516, 4, 1.0, 1.0, 504, ivy(6, 2, 2, lambda u, v: 1.6 * (1 - v) * (1 - abs(2 * u - 1) ** 2) + .1)); s.piece('ivy3', 1028, 4, .5, 1.0, 504, ivy(3, 5, 3, lambda u, v: 1.2 - v * .5))
    # 海报：图案不用文字，只有装饰线
    def poster(i, art):
        def f(s, w, h):
            n = 22; e = lambda q: q + jit(.004); out = [(e(w * k / n), jit(.003) + .006) for k in range(n)] + [(w - .006 + jit(.003), e(h * k / n)) for k in range(n)] + [(w - w * k / n, h - .006 + jit(.003)) for k in range(n)] + [(.006 + jit(.003), h - h * k / n) for k in range(n)]
            if R.random() < .7: q = R.uniform(.05, .13); out = [p for p in out if p[0] + p[1] > q]
            s.shape(out, 0, .004, i, .001); s.ring(.02, .02, w - .02, h - .02, [(0, .004), (.0, .0055), (.007, .0055), (.007, .004)], INK); art(s, w, h)
        return f
    ln = lambda s, y, a, b, t=.006: s.box(a, y, b, y + t, .003, .0056, INK, 0)
    def eye(s, w, h):
        c, y = w / 2, h * .6; s.rev(c, y, [(.14, .004), (.14, .006), (.15, .006), (.15, .004)], INK, 40); s.shape(smooth([(c - .13, y), (c - .06, y + .055), (c + .06, y + .055), (c + .13, y), (c + .06, y - .055), (c - .06, y - .055)], 5), .003, .0056, INK, .0005); s.rev(c, y, [(0, .0065), (.048, .0065), (.048, .004)], PAPB, 28); s.shape([(c, y - .045), (c + .012, y), (c, y + .045), (c - .012, y)], .004, .0075, INK, .0005); [s.box(c + math.cos(a) * .165 - .012, y + math.sin(a) * .165 - .002, c + math.cos(a) * .165 + .012, y + math.sin(a) * .165 + .002, .003, .0056, INK, 0, rot=a) for a in np.linspace(0, 6.02, 18)]; [ln(s, h * .1 + k * .026, w * .16 + (k % 3) * .02, w * .84 - (k % 2) * .03, .01 if k == 5 else .005) for k in range(6)]
    def ship(s, w, h):
        c, y = w / 2, h * .42; s.shape([(c - .15, y + .05), (c + .15, y + .05), (c + .12, y), (c - .12, y)], .003, .0056, INK, .0005); [s.shape([(c + x, y + .07), (c + x, y + .07 + k), (c + x + k * .5, y + .08)], .003, .0056, INK, .0005) for x, k in ((-.11, .16), (-.02, .2), (.07, .13))]; [s.tube([(c - .17 + t * .34, y - .02 - j * .02 + .005 * math.sin(t * 25 + j), .005) for t in np.linspace(0, 1, 24)], .003, INK) for j in range(3)]; [ln(s, h * .08 + k * .026, w * .2, w * .8, .012 if k == 3 else .005) for k in range(4)]; ln(s, h * .86, w * .14, w * .86, .03)
    def hand(s, w, h):
        c, y = w / 2, h * .55
        for a, l in ((.45, .1), (1.2, .14), (1.52, .155), (1.84, .14), (2.15, .11)): s.tube([(c, y, .003), (c + math.cos(a) * l, y + math.sin(a) * l, .003)], .013, INK)
        s.dome(c, y - .02, .001, .05, .005, INK, .062); s.dome(c, y - .015, .004, .02, .003, PAPB); s.dome(c, y - .015, .006, .008, .002, INK); [ln(s, h * .09 + k * .03, w * .14, w * .86 - k * .02, .014 if k == 4 else .006) for k in range(5)]
    def squid(s, w, h):
        c, y = w / 2, h * .66; s.dome(c, y, .001, .06, .005, INK, .085); [s.tube([(c + q * (.012 + j * .014) + .016 * math.sin(t * 9 + j), y - .05 - t * .2, .004, 1.2 - t) for t in np.linspace(0, 1, 16)], .008, INK) for j in range(4) for q in (-1, 1)]; [s.dome(c + q * .024, y - .03, .005, .01, .003, PAPB) for q in (-1, 1)]; ln(s, h * .1, w * .14, w * .86, .034); ln(s, h * .2, w * .2, w * .8)
    for k, (i, a) in enumerate(((PAP, eye), (PAPB, ship), (PAP, hand), (PAPB, squid))): s.piece(f'post{k + 1}', 1290 + (k % 2) * 190, 4 + (k // 2) * 256, .44, .6, 416, poster(i, a))
    # 晾晒的衣物（布料起伏由合成阶段加）
    def cloth(outl, i, seams=()):
        def f(s, w, h): s.shape([(x * w, y * h) for x, y in smooth(outl, 5)], 0, .012, i, .004); [s.tube([(x * w, y * h, .012) for x, y in q], .003, i) for q in seams]
        return f
    shirt = [(.24, 1), (.4, .97), (.6, .97), (.76, 1), (.98, .5), (.84, .43), (.75, .64), (.77, .02), (.5, .04), (.23, .02), (.25, .64), (.16, .43), (.02, .5)]; pants = [(.12, .99), (.88, .99), (.93, .5), (.92, .02), (.62, .02), (.53, .62), (.47, .62), (.38, .03), (.08, .02), (.07, .5)]
    dress = [(.32, 1), (.42, .94), (.58, .94), (.68, 1), (.74, .86), (.64, .66), (.95, .04), (.5, .01), (.05, .04), (.36, .66), (.26, .86)]; sheet = [(.02, .99), (.35, .98), (.7, .985), (.98, .99), (.97, .5), (.99, .03), (.66, .05), (.33, .02), (.02, .04), (.03, .5)]
    for k, (o, i, q) in enumerate(((shirt, LIN, [[(.5, .95), (.5, .06)]]), (pants, CRT, [[(.5, .95), (.5, .64)]]), (dress, LIN, [[(.36, .66), (.64, .66)]]), (sheet, LIN, []))): s.piece(f'wash{k + 1}', 4 + k * 256, 516, .62, .8, 400, cloth(o, i, q))
    # 窗帘：束起的半幅（左侧；右侧镜像）、垂直帘、蕾丝短帘。亮、暗两套
    def drape(i, tied):
        def f(s, w, h):
            m, n = 90, 60; P = []
            for b in range(n + 1):
                v = b / n; y = v * h; e = (.34 + .66 * (abs(v - .42) / (.58 if v > .42 else .42)) ** 1.3) if tied else .82 + .06 * math.sin(v * 5)
                for a in range(m + 1): u = a / m; P.append((u * w * e * .98 + .002, y, .03 + .022 * math.sin(u * 40 + math.sin(v * 3 + u * 4)) * (.5 + .5 * v) + .008 * math.sin(u * 93 + v * 2)))
            W = m + 1; s.add(P, [(b * W + a, b * W + a + 1, (b + 1) * W + a + 1, (b + 1) * W + a) for b in range(n) for a in range(m)], i)
            if tied: y = .42 * h; s.tube([(0, y + .02, .05), (.17 * w, y - .01, .07), (.35 * w, y + .02, .05)], .016, RED if i == CRT else i)
        return f
    s.piece('curtL1', 1028, 516, .5, 1.9, 260, drape(CRTL, True)); s.piece('curtL2', 1164, 516, .5, 1.9, 260, drape(CRTL, False)); s.piece('curtD1', 1300, 516, .5, 1.9, 260, drape(CRT, True)); s.piece('curtD2', 1436, 516, .5, 1.9, 260, drape(LIN, False))
    def lace(i):
        def f(s, w, h):
            s.box(0, h - .03, w, h, 0, .012, i, 0); n = 9
            for k in range(n): c = (k + .5) * w / n; s.shape([(c - w / n / 2, h - .02), (c - w / n / 2, .08)] + circ(c, .08, w / n / 2, 10, math.pi, 2 * math.pi) + [(c + w / n / 2, h - .02)], 0, .008 + .004 * (k % 2), i, .001)
        return f
    s.piece('laceL', 1572, 516, 1.1, .6, 260, lace(CRTL)); s.piece('laceD', 1572, 680, 1.1, .6, 260, lace(LAC))
    # 剪影：花盆、猫、站着的人、不该在那里的东西
    def pot(s, w, h): s.shape([(.1, 0), (.24, 0), (.27, .13), (.07, .13)], 0, .02, SIL, .002); [s.tube(smooth([(.17, .12), (.17 + q * .5, .22 + (k % 3) * .03), (.17 + q, .3 - (k % 2) * .14)], 5, False), .009, SIL) for k, q in enumerate((-.13, -.09, -.05, 0, .05, .09, .13))]; [s.dome(.17 + q, y, 0, .03, .02, SIL, .02, n=10) for q, y in ((-.12, .29), (.12, .17), (.0, .3), (-.06, .27), (.07, .28))]
    def cat(s, w, h): s.shape(smooth([(.06, 0), (.3, 0), (.31, .12), (.25, .22), (.25, .3), (.262, .36), (.225, .335), (.19, .335), (.155, .36), (.165, .3), (.15, .24), (.09, .14)], 4), 0, .02, SIL, .002); s.tube(smooth([(.08, .02), (.02, .05), (.03, .16), (.0, .2)], 5, False), .014, SIL)
    def man(s, w, h): s.shape(smooth([(0, 0), (.44, 0), (.43, .34), (.33, .46), (.27, .49), (.27, .54), (.31, .6), (.3, .7), (.36, .71), (.29, .74), (.28, .86), (.16, .86), (.15, .74), (.08, .71), (.14, .7), (.13, .6), (.17, .54), (.17, .49), (.11, .46), (.01, .34)], 4), 0, .02, SIL, .002)
    def tent(s, w, h): [s.tube([(.06 + k * .085 + .05 * math.sin(t * 5 + k * 1.7) * (.3 + t), t * (h - .06) * (.6 + .4 * ((k * 7) % 5) / 4), 0, 1.5 - t * 1.25) for t in np.linspace(0, 1, 30)], .02, SIL) for k in range(5)]
    s.piece('silPot', 1864, 516, .34, .36, 260, pot); s.piece('silCat', 1864, 620, .34, .38, 260, cat); s.piece('silMan', 1864, 730, .46, .88, 260, man); s.piece('silTent', 1572, 850, .46, .7, 260, tent)
    # 老虎窗玻璃（亮/暗）、灯焰、蒸汽
    def dpane(i):
        def f(s, w, h): s.box(0, 0, w, h, -.02, .004, i, 0); [s.box(w * k / 3 - .012, 0, w * k / 3 + .012, h, 0, .02, CRMV, .005) for k in (1, 2)]; [s.box(0, h * k / 3 - .012, w, h * k / 3 + .012, 0, .0205, CRMV, .005) for k in (1, 2)]; s.ring(0, 0, w, h, [(0, .02), (.028, .02), (.032, .0)], CRMV)
        return f
    s.piece('dormL', 4, 850, .8, 1.0, 300, dpane(PANL)); s.piece('dormD', 252, 850, .8, 1.0, 300, dpane(PAN)); s.piece('flame', 500, 850, .2, .3, 400, lambda s, w, h: s.box(0, 0, w, h, 0, .01, FLM, 0))
    def bars(s, w, h):   # 玻璃提灯侧面
        s.box(0, 0, w, h, 0, .004, FLM, 0); s.ring(0, 0, w, h, [(0, .02), (.018, .02), (.02, .004)], IRN); s.box(w / 2 - .006, 0, w / 2 + .006, h, 0, .016, IRN, .003)
    s.piece('lampside', 590, 850, .24, .34, 400, bars)
    # 铁艺：屋脊饰、窗栏、拐角卷草（远处用镂空面片）
    def crest(s, w, h):
        [s.box(0, y, w, y + .022, 0, .02, IRN, .005) for y in (0, .1)]; n = 8
        for k in range(n):
            c = (k + .5) * w / n; q = w / n; s.tube([(c, 0, .01), (c, h * .82, .01)], .009, IRN); s.shape([(c - .02, h * .8), (c, h - .004), (c + .02, h * .8), (c, h * .72)], 0, .022, IRN, .005); [s.tube([(c + m * (q * .24 + q * .2 * math.cos(a)), h * .42 + q * .2 * math.sin(a) * 1.3, .01) for a in np.linspace(-3, 2.6, 16)], .008, IRN) for m in (-1, 1)]; s.rev(c - q / 2, .06, [(.016, 0), (.018, .016), (.027, .016), (.029, 0)], IRN, 16) if k else None
    s.piece('crest', 4, 1160, 2.0, .36, 500, crest)
    def guard(s, w, h):
        [s.box(0, y, w, y + .024, 0, .024, IRN, .006) for y in (.0, .07, h - .1, h - .024)]; n = 9
        for k in range(n + 1): x = .012 + (w - .024) * k / n; s.tube([(x, 0, .012), (x, h, .012)], .009, IRN)
        for k in range(n): c = .012 + (w - .024) * (k + .5) / n; s.rev(c, h - .05, [(.02, 0), (.022, .018), (.03, .018), (.032, 0)], IRN, 16); [s.tube([(c + m * .028 * math.cos(a), h * .4 + v * .05 + .034 * math.sin(a) * v, .012) for a in np.linspace(-1.9, 2.4, 14)], .007, IRN) for m in (-1, 1) for v in (-1, 1)]
    s.piece('guard', 1012, 1160, 1.3, .5, 500, guard)
    def scroll(s, w, h):
        sp = lambda cx, cy, r0, r1, a0, a1, n=40: [(cx + (r0 + (r1 - r0) * t) * math.cos(a0 + (a1 - a0) * t), cy + (r0 + (r1 - r0) * t) * math.sin(a0 + (a1 - a0) * t), .02, 1.2 - .4 * t) for t in np.linspace(0, 1, n)]
        s.box(0, h - .03, w, h, 0, .034, IRN, .006); s.box(0, 0, .03, h, 0, .034, IRN, .006); s.tube([(.02, .03, .018), (.2, .1, .018), (.38, .28, .018), (w - .05, h - .02, .018)], .014, IRN); s.tube(sp(.16, h - .16, .12, .02, 1.57, 9.6), .011, IRN); s.tube(sp(.38, h - .1, .065, .012, 1.57, 9), .009, IRN); s.tube(sp(.09, .16, .065, .012, 3.14, -5), .009, IRN)
    s.piece('scroll', 1668, 1160, .62, .5, 500, scroll)
    # 苔藓、渔网、蛛网状枯藤
    def moss(s, w, h):
        for k in range(1500):
            x = R.uniform(.02, w - .02); t = R.random() ** 2.2; y = .012 + t * (h - .03) * (.35 + .65 * abs(math.sin(x * 5.1 + 1) * math.sin(x * 2.3))); s.dome(x, y, -.005, R.uniform(.006, .02), R.uniform(.01, .024), MOS, n=7, m=3)
    s.piece('moss', 4, 1420, 2.0, .3, 500, moss)
    def net(s, w, h):
        n, m = 14, 12; q = lambda a, b: (w * a / n + .012 * math.sin(b * 1.3 + a), h - (h * b / m) * (.9 + .08 * math.sin(a * .8)) - .06 * math.sin(math.pi * a / n) * (1 - b / m) - .01, .02 + .01 * math.sin(a + b))
        for a in range(n + 1):
            for d in (-1, 1): p = [q(a + d * b, b) for b in range(m + 1) if 0 <= a + d * b <= n]; s.tube(p, .0042, NET) if len(p) > 1 else None
        for d in (-1, 1):
            for b0 in range(1, m): a0 = 0 if d > 0 else n; p = [q(a0 + d * k, b0 + k) for k in range(m - b0 + 1) if 0 <= a0 + d * k <= n]; s.tube(p, .0042, NET) if len(p) > 1 else None
        s.tube([q(a, 0) for a in range(n + 1)], .01, ROP); [s.dome(q(a, 0)[0], q(a, 0)[1] - .015, .01, .028, .025, OCH, .04) for a in range(1, n, 3)]
    s.piece('net', 1012, 1420, 1.2, 1.2, 500, net)
    def dead(s, w, h):
        def br(x, y, a, r, d):
            p = [(x, y, .01, r / .008)]
            for _ in range(R.randint(5, 10)): a += jit(.4); x += math.cos(a) * .04; y += math.sin(a) * .04; r *= .93; p.append((x, y, .01, r / .008)); (R.random() < .34 and d < 4) and br(x, y, a + R.choice((-.8, .8)), r * .75, d + 1)
            p = [q for q in p if .01 < q[0] < w - .01 and .0 <= q[1] < h - .01]; len(p) > 1 and s.tube(p, .008, STM); r > .003 and d < 5 and br(x, y, a, r, d + 1)
        for x in (.25, .5, .8): br(x * w, .0, 1.57, .011, 0)
    s.piece('vine', 4, 1580, 1.0, .9, 500, dead)
    def chain(s, w, h):
        for k in range(16):
            y = (k + .5) * h / 16
            if k % 2: s.tube([(w / 2 + .018 * math.cos(a), y + .044 * math.sin(a), .012) for a in np.linspace(0, 6.28, 20)], .007, RST)
            else: s.tube([(w / 2, y - .04, .018), (w / 2, y + .04, .018)], .008, RST)
    s.piece('chain', 1640, 1420, .08, 1.2, 500, chain)
    def fishd(s, w, h):   # 挂着的鱼干
        s.box(0, h - .02, w, h, 0, .02, ROP, .006)
        for k in range(6):
            c = (k + .5) * w / 6 + jit(.01); L = R.uniform(.36, .48); s.tube([(c, h - .02, .01), (c, h - .08, .01)], .003, ROP); s.shape(smooth([(c - .03, h - .06), (c + .03, h - .06), (c + .008, h - .13), (c + .036, h - .24), (c + .03, h - L + .06), (c, h - L), (c - .03, h - L + .06), (c - .036, h - .24), (c - .008, h - .13)], 4), 0, .03, ZNC, .012); s.dome(c + .008, h - L + .05, .022, .007, .006, SOOT, n=8)
    s.piece('fishline', 1690, 1420, .68, .52, 500, fishd)
    def shelf(s, w, h):   # 橱窗货架剪影：瓶罐、钟、提灯
        for j, y in enumerate((.0, .4, .78)):
            s.box(0, y, w, y + .03, 0, .03, SIL, .002); a = .04
            while a < w - .16:
                q = R.random(); g = R.uniform(.05, .1); t = R.uniform(.14, .27); y1 = y + .03
                if q < .5: s.shape([(a, y1), (a + g, y1), (a + g, y1 + t * .62), (a + g * .66, y1 + t * .74), (a + g * .66, y1 + t), (a + g * .34, y1 + t), (a + g * .34, y1 + t * .74), (a, y1 + t * .62)], 0, .02, SIL, .002)
                elif q < .7: g = .13; s.dome(a + .065, y1 + .065, 0, .065, .02, SIL, n=14); s.box(a + .03, y1 + .1, a + .1, y1 + .16, 0, .02, SIL, .002)
                elif q < .85: g = .16; s.box(a, y1, a + g, y1 + t * .7, 0, .02, SIL, .002); s.shape([(a - .01, y1 + t * .7), (a + g + .01, y1 + t * .7), (a + g / 2, y1 + t)], 0, .02, SIL, .002)
                a += g + R.uniform(.015, .07)
    s.piece('silShelf', 512, 1600, 1.8, 1.08, 260, shelf)
    def hood(s, w, h): s.shape(smooth([(0, 0), (.5, 0), (.47, .4), (.4, .58), (.33, .64), (.36, .76), (.31, .9), (.25, .97), (.19, .9), (.14, .76), (.17, .64), (.1, .58), (.03, .4)], 4), 0, .02, SIL, .002); [s.tube([(.25 + q * .2, .42, 0), (.25 + q * .22, .62, 0), (.25 + q * .15, .8, 0)], .025, SIL) for q in (1,)]
    s.piece('silHood', 720, 880, .5, 1.0, 260, hood)
    def ship(s, w, h): s.shape([(.02, .14), (.44, .14), (.38, .05), (.08, .05)], 0, .02, SIL, .002); s.box(.1, 0, .36, .03, 0, .02, SIL, .002); [s.tube([(x, .12, 0), (x, t, 0)], .005, SIL) for x, t in ((.13, .36), (.23, .42), (.33, .34))]; [s.shape([(x, .17), (x + .075, .17), (x, t - .02)], 0, .015, SIL, .001) for x, t in ((.135, .36), (.235, .42), (.335, .34))]
    s.piece('silShip', 870, 880, .46, .44, 260, ship)
    s.piece('awn', 1690, 1690, .68, .3, 500, lambda s, w, h: [s.shape([(k * w / 6 + .001, h), (k * w / 6 + .001, .09)] + circ((k + .5) * w / 6, .09, w / 12 - .001, 10, math.pi, 2 * math.pi) + [((k + 1) * w / 6 - .001, h)], 0, .01, CAN, .003) for k in range(6)])
    return s
