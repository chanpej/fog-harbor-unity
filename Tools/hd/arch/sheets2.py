"""第二轮的两张图版：street（马车、货物、墓碑、祭坛等单件，带自发光）和 soft（树皮、麻布、油布、藤编、橡木等可平铺条带）"""
from sheets import *
BRKB, BUR, TRP, CNB, CNG, WIC, OAK, OAKV, LEA, HAY, CCA, CCB, FSH, STD, RUN, FIR, VEG, STDV, STL = range(71, 90)
def soft():
    s = Sheet('soft', 21); R = s.R; jit = lambda a: R.uniform(-a, a); flat = lambda i, d=.01: lambda s, h: s.box(0, .001, 4, h - .001, -.05, d, i, .004)
    s.strip('bark', 1.0, lambda s, h: s.box(0, 0, 4, h, -.05, .01, BRKB, 0))
    def burlap(s, h):   # 麻布，中间一道缝线
        s.box(0, 0, 4, h, -.05, .01, BUR, 0); s.prof(0, 4, [(h / 2 - .012, .01), (h / 2 - .004, .016), (h / 2 + .004, .016), (h / 2 + .012, .01)], BUR); [s.tube([(k * .05, h / 2 - .014, .012), (k * .05 + .02, h / 2 + .014, .014)], .0025, ROP) for k in range(80)]
    s.strip('burlap', .34, burlap)
    def tarp(s, h):
        s.box(0, 0, 4, h, -.05, .008, TRP, 0); [s.prof(0, 4, [(y, .008), (y + .003, .012), (y + .016, .012), (y + .019, .008)], TRP) for y in (.004, h - .024)]; [s.rev(k * .25 + .125, h - .045, [(.007, .008), (.009, .013), (.015, .013), (.017, .008)], BRS, 14) for k in range(16)]; s.box(1.99, 0, 2.012, h, 0, .012, TRP, .002)
    s.strip('tarp', .46, tarp); s.strip('canvasB', .2, flat(CNB, .01)); s.strip('canvasG', .2, flat(CNG, .01))
    s.strip('ashL', .28, lambda s, h: [s.box(k * .8 + .003, .004, k * .8 + .797, h - .004, -.05, .03 + jit(.003), STL, .012, seg=3) for k in range(5)])
    def wick(s, h):   # 藤编：经纬交错
        s.box(0, 0, 4, h, -.05, -.004, SOOT, 0); n = 80
        for k in range(n): s.tube([((k + .5) * .05, 0, .006), ((k + .5) * .05, h, .006)], .006, WIC)
        m = 13
        for r in range(m): y = (r + .5) * h / m; s.tube([(k * .025, y, .006 + .012 * math.sin(k * math.pi / 2 + (r % 2) * math.pi) * 1) for k in range(161)], .0105, WIC)
    s.strip('wicker', .3, wick); s.strip('oak', .18, flat(OAK, .02))
    s.strip('oak_m', .12, lambda s, h: s.prof(0, 4, [(0, 0), (.003, .012), (.012, .016), (.02, .016), (.024, .008)] + arcp(.044, .008, .02, 180, 0, 8) + [(.068, .006)] + [(.068 + .034 * t, .006 + .02 * t * t) for t in np.linspace(0, 1, 6)] + [(.106, .03), (.116, .03), (.12, .02)], OAK))
    def pan(s, h):   # 橡木护墙板，每格 .5
        s.box(0, 0, 4, h, -.05, .004, OAKV, 0); [s.box(0, a, 4, b, 0, .026, OAK, .002) for a, b in ((0, .09), (h - .08, h))]
        for k in range(8): x = k * .5; [s.box(o + x - .04, 0, o + x + .04, h, 0, .0265, OAKV, .002) for o in ((0, 4) if k == 0 else (0,))]; s.ring(x + .04, .09, x + .46, h - .08, [(0, .026), (.004, .036), (.014, .038), (.024, .03), (.034, .012), (.04, .004)], OAKV); s.box(x + .095, .145, x + .405, h - .135, 0, .022, OAKV, .02, seg=3)
    s.strip('oakpan', .62, pan)
    s.strip('leather', .16, lambda s, h: ([s.prof(0, 4, [(y0, .004), (y0 + .01, .016), (y0 + .04, .024), (y0 + .07, .016), (y0 + .08, .004)], LEA) for y0 in (0, .08)], [s.dome(k * .1 + .05, y, .01, .008, .006, BRS, n=8, m=3) for k in range(40) for y in (.004, .08, .156)]))
    def hay(s, h): s.box(0, 0, 4, h, -.05, .0, HAY, 0); [(lambda x, y, a, l: s.tube([(x, y, R.uniform(.0, .02)), (x + math.cos(a) * l, min(h - .006, max(.004, y + math.sin(a) * l)), R.uniform(.004, .03))], .0035, HAY))(R.uniform(0, 3.9), R.uniform(.004, h - .006), jit(.7), R.uniform(.05, .14)) for _ in range(2200)]
    s.strip('hay', .14, hay); return s
def street():
    s = Sheet('street', 31); R = s.R; jit = lambda a: R.uniform(-a, a); BD = [(0, .02), (.004, .032), (.012, .036), (.02, .032), (.024, .02)]
    def side(v):   # 马车侧面：车门、车窗、压条、徽章
        def f(s, w, h):
            s.box(0, 0, w, h, -.05, .02, v, .008); s.prof(0, w, [(.0, .02), (.004, .036), (.03, .038), (.036, .02)], v); s.prof(0, w, [(h - .05, .02), (h - .046, .04), (h - .008, .042), (h, .02)], v); s.prof(0, w, [(.70, .02), (.704, .034), (.716, .034), (.72, .02)], BRS)
            s.box(.565, .05, .585, h - .06, .0, .012, SOOT, .001); s.box(1.415, .05, 1.435, h - .06, .0, .012, SOOT, .001); s.ring(.595, .06, 1.405, .68, BD, v); s.ring(.63, .1, 1.37, .64, [(0, .02), (.003, .026), (.01, .026), (.013, .02)], BRS); s.box(.65, .78, 1.35, 1.36, .0, .0205, GLD, 0); s.ring(.60, .73, 1.40, 1.41, [(0, .02), (.004, .04), (.03, .044), (.045, .036), (.052, .02)], v); s.box(.994, .78, 1.006, 1.36, .02, .032, v, .003)
            for a, b in ((.05, .54), (1.46, 2.15)):
                s.ring(a, .06, b, .68, BD, v); s.ring(a, .75, b, 1.41, BD, v); n = 9; [s.box(a + .05, .8 + k * .062, b - .05, .8 + k * .062 + .058, .018, .024, v, .003, tilt=-.02) for k in range(n)]
            s.dome(1.0, .37, .02, .1, .012, BRS, .12, n=28); s.tube([(1.0 + .07 * math.sin(t * 2) * math.cos(t), .37 + .09 * math.sin(t), .034) for t in np.linspace(0, 6.28, 40)], .006, v); s.box(1.34, .56, 1.38, .66, .02, .028, BRS, .003); s.tube([(1.36, .63, .03), (1.36, .63, .05), (1.27, .62, .052)], .009, BRS); [s.box(.545, y, .575, y + .09, .02, .032, IRN, .003) for y in (.15, 1.2)]; s.box(.87, .0, 1.13, .04, .03, .05, IRN, .004)
        return f
    def back(v):
        def f(s, w, h):
            s.box(0, 0, w, h, -.05, .02, v, .008); s.prof(0, w, [(.0, .02), (.004, .036), (.03, .038), (.036, .02)], v); s.prof(0, w, [(h - .05, .02), (h - .046, .04), (h - .008, .042), (h, .02)], v); s.prof(0, w, [(.70, .02), (.704, .034), (.716, .034), (.72, .02)], BRS); s.ring(.05, .06, w - .05, .68, BD, v); s.ring(.05, .75, w - .05, 1.41, BD, v)
            s.rev(w / 2, 1.08, [(0, .0205), (.19, .0205)], GLD, 32, sy=.72); s.rev(w / 2, 1.08, [(.185, .02), (.19, .034), (.205, .038), (.225, .032), (.232, .02)], BRS, 32, sy=.74); [s.box(x, .04, x + .05, .7, .02, .03, LEA, .004) for x in (.3, w - .35)]; [s.box(x - .01, .4, x + .06, .47, .03, .04, BRS, .004) for x in (.3, w - .35)]
        return f
    s.piece('coachA', 4, 4, 2.2, 1.5, 400, side(CCA)); s.piece('coachB', 888, 4, 2.2, 1.5, 400, side(CCB)); s.piece('backA', 4, 612, 1.6, 1.5, 400, back(CCA)); s.piece('backB', 648, 612, 1.6, 1.5, 400, back(CCB))
    def pew(s, w, h):   # 长椅端板：尖拱浮雕
        out = [(0, 0), (w, 0), (w, h * .62)] + smooth([(w, h * .62), (w * .92, h * .72), (w * .72, h * .8), (w * .62, h * .88), (w * .66, h * .95), (w * .5, h), (w * .34, h * .95), (w * .38, h * .88), (w * .28, h * .8), (w * .08, h * .72), (0, h * .62)], 4, False)[1:]; s.shape(out, -.02, .03, OAKV, .008); c = w / 2
        ar = lambda a, y0, y1, rise: [(c - a, y0), (c + a, y0), (c + a, y1)] + [(c + a - a * t, y1 + rise * math.sin(t * math.pi / 2)) for t in np.linspace(.1, 1, 7)] + [(c - a + a * t, y1 + rise * math.sin(t * math.pi / 2)) for t in np.linspace(.9, .1, 7)] + [(c - a, y1)]
        s.shape(ar(w * .36, .1, h * .44, h * .16), .0, .012 + .03, OAKV, .012); s.shape(ar(w * .3, .14, h * .43, h * .13), .03, .05, SOOT, .002); [s.tube([(x, y, .045) for x, y in ar(a, y0, y1, r)] + [(c - a, y0, .045)], .009, OAK) for a, y0, y1, r in ((w * .31, .13, h * .43, h * .135),)]; s.tube([(c, .14, .05), (c, h * .44, .05)], .012, OAK); [s.rev(c, h * .5, [(.03, .03), (.034, .056), (.048, .056), (.052, .03)], OAK, 20)]; s.dome(c, h * .9, .03, .03, .02, OAK)
    s.piece('pewend', 1776, 4, .62, 1.12, 430, pew)
    def altar(s, w, h):   # 祭坛正面：群像与触须
        s.box(0, 0, w, h, -.05, .02, STD, .01); s.prof(0, w, [(0, .02), (.004, .06), (.07, .065), (.1, .03), (.11, .02)], STD); s.prof(0, w, [(h - .12, .02), (h - .1, .05), (h - .02, .075), (h, .06)], STD); c = w / 2; s.dome(c, h * .6, .02, .17, .08, STD, .24, n=32, m=10); [s.dome(c + q * .07, h * .6, .085, .035, .02, RUN, .018, n=16) for q in (-1, 1)]
        for q in (-1, 1):
            for k in range(6): L = 1.45 - k * .2; s.tube([(c + q * (.05 + k * .015 + L * t), h * .47 - .16 * math.sin(t * 1.5 + k * .3) + .1 * math.sin(t * 9 + k * 1.3) * t + .06 * k * t, .035 + .02 * math.sin(t * 7 + k), 1.5 - 1.2 * t) for t in np.linspace(0, 1, 34)], .028, STD)
            for k in range(3): x = c + q * (.62 + k * .38); s.dome(x, .62, .02, .06, .04, STD, .075, n=16); s.shape(smooth([(x - .11, .14), (x + .11, .14), (x + .09, .42), (x + .05, .55), (x - .05, .55), (x - .09, .42)], 4), .02, .055, STD, .02)
        [s.tube([(c + math.cos(a) * .3, h * .6 + math.sin(a) * .34, .03), (c + math.cos(a) * .42, h * .6 + math.sin(a) * .42, .03)], .008, RUN) for a in np.linspace(.3, 2.84, 7)]
    s.piece('altar', 1292, 612, 3.4, 1.1, 218, altar)
    def relief(s, w, h):   # 纪念碑面板：锚与花环
        s.box(0, 0, w, h, -.05, .01, ST, .004); s.ring(.03, .03, w - .03, h - .03, [(0, .01), (.004, .035), (.02, .04), (.035, .03), (.05, .005)], ST); c = w / 2; y = h * .52; [s.dome(c + .33 * math.cos(a), y + .36 * math.sin(a), .01, .055, .03, ST, .034, n=12, m=4) for a in np.linspace(0, 6.28, 26)]; s.tube([(c, y + .2, .03), (c, y - .22, .03)], .025, ST); s.tube([(c - .11, y + .12, .03), (c + .11, y + .12, .03)], .02, ST); s.tube(smooth([(c - .19, y - .06), (c - .13, y - .18), (c, y - .23), (c + .13, y - .18), (c + .19, y - .06)], 6, False), .025, ST, z=.03); s.rev(c, y + .24, [(.025, .01), (.03, .045), (.045, .045), (.05, .01)], ST, 18)
    s.piece('relief', 1292, 860, 1.1, 1.2, 330, relief)
    def jars(s, w, h):   # 货架：瓶罐、纸包
        s.box(0, 0, w, h, -.06, -.05, SOOT, 0); [s.box(x, 0, x + .03, h, -.05, .03, BAR, .004) for x in (0, w - .03)]
        for y in (0, .26, .52, h - .03): s.box(0, y, w, y + .028, -.05, .034, BAR, .004)
        for y in (.03, .29, .55):
            a = .05
            while a < w - .13:
                g = R.uniform(.05, .11); t = R.uniform(.11, .2); i = R.choice((GRN, GLD, CLA, CRM, CLA, OXB))
                if R.random() < .65: s.shape([(a, y), (a + g, y), (a + g, y + t * .66), (a + g * .68, y + t * .78), (a + g * .68, y + t), (a + g * .32, y + t), (a + g * .32, y + t * .78), (a, y + t * .66)], -.04, .02, i, .018)
                else: s.box(a, y, a + g, y + t * .7, -.04, .015, i, .008)
                a += g + R.uniform(.01, .04)
    s.piece('jars', 1660, 860, 1.2, .76, 300, jars)
    def cell(fn): return fn
    def crate(s, w, h):
        s.box(0, 0, w, h, -.06, -.03, SOOT, 0); n = 4; [s.box(.0, k * h / n + .006, w, (k + 1) * h / n - .006, -.05, .0 + jit(.004), BAR, .005) for k in range(n)]; [s.box(x, 0, x + .09, h, -.01, .028, BARV, .006) for x in (0, w - .09)]; [s.box(.09, y, w - .09, y + .08, -.01, .026, BAR, .006) for y in (0, h - .08)]; s.box(w / 2 - .6 * w / 2, h / 2 - .04, w / 2 + .6 * w / 2, h / 2 + .04, -.01, .022, BAR, .006, rot=math.atan2(h, w) * .8); [s.dome(x, y, .028, .008, .006, RST, n=8, m=3) for x in (.045, w - .045) for y in (.04, h * .37, h * .63, h - .04)]
    s.piece('crate', 1292, 1262, 1.0, .72, 360, crate)
    def sack(i):
        def f(s, w, h):
            P = []; n, m = 40, 26
            for b in range(m + 1):
                for a in range(n + 1): u, v = a / n * 2 - 1, b / m * 2 - 1; e = max(0, 1 - abs(u) ** 4) ** .5 * max(0, 1 - abs(v) ** 3) ** .5; P.append((w * a / n, h * b / m, .09 * e + .006 * math.sin(u * 9 + v * 5) * e + .004 * math.sin(v * 17 - u * 3)))
            W = n + 1; s.add(P, [(b * W + a, b * W + a + 1, (b + 1) * W + a + 1, (b + 1) * W + a) for b in range(m) for a in range(n)], BUR); [s.tube([(w * .045, h * (.12 + .076 * k), .035), (w * .08, h * (.15 + .076 * k), .045)], .004, ROP) for k in range(10)]
            if i: s.rev(w * .55, h * .5, [(.075, .0955), (.075, .097), (.088, .097), (.088, .0955)], INK, 28); s.shape([(w * .55 - .05, h * .5 - .02), (w * .55 + .05, h * .5 - .02), (w * .55, h * .5 + .05)], .09, .0975, INK, .0005)
        return f
    s.piece('sack1', 1660, 1096, .66, .4, 280, sack(0)); s.piece('sack2', 1850, 1096, .66, .4, 280, sack(1))
    def tray(kind):
        def f(s, w, h):
            s.box(0, 0, w, h, -.06, -.04, SOOT, 0); s.ring(0, 0, w, h, [(0, 0), (.002, .03), (.02, .032), (.022, -.04)], BAR)
            if kind == 'fish':
                for k in range(34):   # 一层层码的鱼：椭球身子加尾巴
                    a = jit(.3) + (math.pi if R.random() < .5 else 0); L = R.uniform(.15, .22); y = R.uniform(.05, h - .05); x = R.uniform(.13, w - .13); c_, t_ = math.cos(a), math.sin(a); rt = lambda p, q: (min(w - .025, max(.025, x + p * c_ - q * t_)), min(h - .025, max(.025, y + p * t_ + q * c_))); z = -.045 + k * .0016; n = 18; V = [(*rt(0, 0), z + .03)]
                    for t in (.5, .8, 1.): V += [(*rt(-math.cos(b) * L * .42 * t, math.sin(b) * .03 * t * (1 + .25 * math.cos(b))), z + .03 * (1 - t * t) ** .5) for b in np.linspace(0, 2 * math.pi, n, endpoint=False)]
                    s.add(V, [(0, 1 + (q + 1) % n, 1 + q) for q in range(n)] + [(1 + m * n + q, 1 + m * n + (q + 1) % n, 1 + (m + 1) * n + (q + 1) % n, 1 + (m + 1) * n + q) for m in (0, 1) for q in range(n)], FSH); s.add([(*rt(L * .34, .004), z + .014), (*rt(L * .34, -.004), z + .014), (*rt(L * .56, -.03), z + .01), (*rt(L * .5, 0), z + .012), (*rt(L * .56, .03), z + .01)], [(0, 1, 3), (1, 2, 3), (3, 4, 0)], FSH); e = rt(-L * .33, .006); s.dome(e[0], e[1], z + .017, .0055, .004, SOOT, n=8, m=3)
            else: [s.dome(R.uniform(.06, w - .06), R.uniform(.06, h - .06), -.05 + k * .0004, R.uniform(.034, .048), R.uniform(.03, .05), VEG, n=14, m=5) for k in range(150)]
        return f
    s.piece('fishtray', 4, 1220, .9, .6, 400, tray('fish')); s.piece('vegtray', 372, 1220, .9, .6, 400, tray('veg'))
    def door(s, w, h):   # 锅炉炉门
        c = w / 2; s.box(0, 0, w, h, -.05, .02, PLT, .01); s.shape([(.12, .1), (w - .12, .1), (w - .12, h * .55)] + circ(c, h * .55, w / 2 - .12, 14, 0, math.pi)[1:], .02, .05, IRN, .008); [s.box(.2, .22 + k * .09, w - .2, .26 + k * .09, .04, .056, FIR, .002) for k in range(4)]; s.rev(c, h * .68, [(.05, .05), (.054, .07), (.07, .07), (.074, .05)], IRN, 20); [s.tube([(.02, y, .05), (.3, y, .062)], .016, IRN) for y in (.22, .52)]; s.tube([(w - .14, h * .3, .07), (w - .14, h * .48, .07)], .014, BRS); [s.dome(x, y, .02, .013, .01, PLT, n=10, m=4) for x in np.linspace(.04, w - .04, 8) for y in (.035, h - .035)]
    s.piece('firedoor', 740, 1220, 1.0, .9, 270, door)
    def man(s, w, h): c = w / 2; s.rev(c, c, [(0, .06), (c * .6, .055), (c * .66, .04), (c * .7, .03), (c * .95, .028), (c, 0)], PLT, 36); [s.dome(c + math.cos(a) * c * .83, c + math.sin(a) * c * .83, .028, .016, .014, PLT, n=10, m=4) for a in np.linspace(0, 6.28, 13)[:-1]]; s.tube([(c - .1, c, .06), (c - .1, c, .09), (c + .1, c, .09), (c + .1, c, .06)], .014, IRN)
    s.piece('manhole', 1016, 1220, .6, .6, 400, man)
    def grave(k):
        def f(s, w, h):
            top = [(w, h * .72)] + [(w / 2 + w / 2 * math.cos(a), h * .72 + h * .28 * math.sin(a)) for a in np.linspace(.15, math.pi - .15, 13)] + [(0, h * .72)] if k == 1 else [(w, h * .66), (w * .9, h * .74), (w * .5, h), (w * .1, h * .74), (0, h * .66)]
            s.shape([(0, 0), (w, 0)] + top, -.03, .03, ST, .012); c = w / 2; s.ring(.1, .12, w - .1, h * .58, [(0, .03), (.006, .024), (.012, .016), (.02, .016)], ST); [s.box(.2, h * .5 - i * .055, w - .2 - jit(.06) - .04, h * .5 - i * .055 + .014, .012, .022, SOOT, .001) for i in range(6)]
            if k == 1: s.dome(c, h * .76, .03, .085, .04, ST, .1, n=22, m=7); [s.dome(c + q * .032, h * .765, .058, .02, .012, SOOT, .024, n=12) for q in (-1, 1)]; [s.tube(smooth([(c + q * .06, h * .76), (c + q * .2, h * .86), (c + q * .34, h * .78), (c + q * .2, h * .76)], 5, True), .02, ST, z=.035) for q in (-1, 1)]
            else: s.box(c - .022, h * .64, c + .022, h * .92, .02, .055, ST, .008); s.box(c - .1, h * .78, c + .1, h * .82, .02, .054, ST, .008); [s.tube([(c + q * .06 + q * .05 * math.sin(t * 5), h * (.62 + .22 * t), .04, 1.3 - t) for t in np.linspace(0, 1, 14)], .016, ST) for q in (-1, 1)]
        return f
    s.piece('grave1', 4, 1470, .95, 1.3, 330, grave(1)); s.piece('grave2', 324, 1470, .95, 1.3, 330, grave(2))
    def rune(j):   # 巨石上的发光符文
        def f(s, w, h):
            s.box(0, 0, w, h, -.05, .02, STDV, .002); R.seed(90 + j)
            for r in range(5): y = h * (r + .5) / 5; a = R.uniform(.05, .12) * w; pts = [(w * .5 + math.cos(t) * a * R.uniform(.6, 2.2), y + math.sin(t) * h * .07, .022) for t in np.linspace(R.uniform(0, 3), R.uniform(4, 7.5), 9)]; s.tube(smooth(pts, 4, False), .011, RUN); s.dome(w * .5 + jit(.1) * w, y, .02, .02, .008, RUN); s.tube([(w * .5 - .12, y + jit(.04), .022), (w * .5 + .12, y + jit(.04), .022)], .009, RUN)
        return f
    s.piece('rune1', 640, 1470, .6, 1.8, 300, rune(1)); s.piece('rune2', 826, 1470, .6, 1.8, 300, rune(2))
    def slate_(s, w, h):   # 价目黑板，只画鱼和刻痕
        s.box(0, 0, w, h, -.02, .01, SOOT, .003); s.ring(0, 0, w, h, [(0, .0), (.004, .03), (.03, .032), (.036, .01)], BAR); s.tube(smooth([(.12, h * .74), (.25, h * .82), (.4, h * .74), (.48, h * .8), (.48, h * .68), (.4, h * .74), (.25, h * .66)], 5), .004, CRM, True, z=.011); [s.tube([(.1 + k * .045, y, .011), (.1 + k * .045 + jit(.01), y + .08, .011)], .0035, CRM) for y in (h * .4, h * .2) for k in range(5 if y > h * .3 else 3)]; [s.tube([(.36, y + .05, .011), (.36 + .12, y + .05 + jit(.01), .011)], .004, CRM) for y in (h * .4, h * .2)]
    s.piece('board', 1016, 1470, .58, .7, 330, slate_)
    def cloth(s, w, h):   # 祭坛布垂边：流苏和星形
        s.box(0, .09, w, h, -.01, .01, OXB, .002); s.prof(0, w, [(.09, .01), (.094, .02), (.12, .02), (.124, .01)], BRS); s.prof(0, w, [(h - .1, .01), (h - .096, .016), (h - .086, .016), (h - .082, .01)], BRS); [s.tube([(x, .1, .006), (x + jit(.004), .0, .004)], .0055, BRS) for x in np.arange(.008, w, .017)]; [s.tube([(x + .06 * math.cos(a * 2.513 + 1.57), h * .52 + .06 * math.sin(a * 2.513 + 1.57), .012) for a in range(6)], .006, BRS) for x in np.arange(.15, w, .3)]
    s.piece('altcloth', 1016, 1740, 1.8, .45, 150, cloth)
    def seam(s, w, h):   # 集装铁箱侧面
        s.box(0, 0, w, h, -.05, .01, PLT, .004); [s.box(x - .03, 0, x + .03, h, .0, .026, PLT, .004) for x in (.03, w / 3, w * 2 / 3, w - .03)]; [s.box(0, y - .03, w, y + .03, .0, .024, PLT, .004) for y in (.03, h - .03)]; [s.dome(x, y, .026, .011, .009, PLT, n=8, m=3) for x in (.03, w / 3, w * 2 / 3, w - .03) for y in np.linspace(.03, h - .03, 12)]; [s.tube([(w * (.5 + q * .34) - .05, h * .6, .02), (w * (.5 + q * .34) - .05, h * .5, .05), (w * (.5 + q * .34) + .05, h * .5, .05), (w * (.5 + q * .34) + .05, h * .6, .02)], .011, IRN) for q in (-1, 1)]; c = w / 2; s.tube([(c, h * .68, .014), (c, h * .4, .014)], .014, CRM); s.tube(smooth([(c - .13, h * .5), (c, h * .38), (c + .13, h * .5)], 6, False), .014, CRM, z=.014); s.rev(c, h * .72, [(.025, .01), (.025, .02), (.045, .02), (.045, .01)], CRM, 18)
    s.piece('ironbox', 1290, 1530, 1.65, 1.15, 440, seam); return s
