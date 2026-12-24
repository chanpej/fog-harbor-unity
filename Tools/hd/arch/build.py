"""按清单给全城摆细部：python build.py <工作目录>（要先跑 extract.mjs 和 comp.py）"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from geo import *
W = sys.argv[1]; load(os.path.join(W, 'tmp')); D = json.load(open(os.path.join(W, 'city.json'))); C = City(); PI = math.pi
def tag(t, k): C.tier = t; C.tag = f'{t} {k}'; C.fresh = True
S = lambda *z: [q for p in zip(z[::2], z[1::2]) for q in p] + ([z[-1]] if len(z) % 2 else [])
PAINTS = {'rich': ['cream', 'green', 'cream'], 'mid': ['green', 'ox', 'cream', 'bare'], 'poor': ['bare', 'bare', 'ox', 'green']}
arch_near = lambda p, r=2.6: any((abs(p[0] - a['x']) < 6.5 and abs(p[2] - a['z']) < r) if not a['alongX'] else (abs(p[2] - a['z']) < 6.5 and abs(p[0] - a['x']) < r) for a in D['arches'])
def klass(x, z):
    if z > 50 or math.hypot(x - 100, z + 80) < 48: return 'poor'
    if min(math.hypot(x - a, z - b) for a, b in ((-20, 0), (0, -60), (20, -100))) < 44: return 'rich'
    return 'mid'
# ---------- 窗 ----------
def keystone(f, y, h, w=.22, z0=.02, z1=.24, face=False):
    if face: C.card(f, -w / 2 - .05, y - .06, w / 2 + .05, y + h + .02, z1, 'mask'); C.box(f, -w / 2 - .04, w / 2 + .04, y - .05, y + h + .01, z0, z1 - .002, 'smooth', faces='lrud'); return
    a, b = w * .36, w * .56; P = [(-a, y), (a, y), (b, y + h), (-b, y + h)]; C.poly(f, [(*p, z1) for p in P], 'smooth'); [C.quad(f, (*p, z1), (*p, z0), (*q, z0), (*q, z1), 'smooth', 0, h) for p, q in ((P[1], P[2]), (P[3], P[0]))]; C.quad(f, (*P[0], z0), (*P[1], z0), (*P[1], z1), (*P[0], z1), 'smooth', 0, w); C.quad(f, (*P[3], z1), (*P[2], z1), (*P[2], z0), (*P[3], z0), 'smooth', 0, w)
def corbel(f, x, y, w, h, z0, z1, n='smooth'):   # 牛腿：上大下小，正面叶饰
    pr = [(y, z0 + .02), (y + h * .35, z0 + (z1 - z0) * .3), (y + h * .62, z0 + (z1 - z0) * .72), (y + h * .8, z1), (y + h, z1)]; g = f.at(x)
    for (a, p), (b, q) in zip(pr, pr[1:]): C.card(g, -w / 2, a, w / 2, b, p, 'leaf', crop=(0, (a - y) / h, 1, (b - y) / h), z1=q)
    for e in (-1, 1): P = [(e * w / 2, a, p) for a, p in pr] + [(e * w / 2, y + h, z0)] + [(e * w / 2, y, z0)]; r = RECT[n]; C.emit(WHERE[n], g, P, [(.1 + p[2] / 4, r[1] + IV + (p[1] - y) / 4) for p in P], [(0, a, a + 1) for a in range(1, len(P) - 1)], face=(e, 0, 0))
def arched(f, w, h, rise, z, n='smooth', k=5):   # 拱肩：把方窗上角补成拱形
    for e in (-1, 1):
        A = [(e * w / 2 * math.cos(a), h - rise + rise * math.sin(a), z) for a in np.linspace(0, PI / 2, k + 1)]; q = (e * w / 2, h, z); P = [q] + A; r = RECT[n]; C.emit(WHERE[n], f, P, [((p[0] + 2) / 4, r[1] + IV + (p[1] - h + rise) / 4) for p in P], [(0, a, a + 1) for a in range(1, k + 1)], face=(0, 0, 1))
        for a, b in zip(A, A[1:]): p = [(*a[:2], z), (*b[:2], z), (*b[:2], .066), (*a[:2], .066)]; C.emit(WHERE[n], f, p, [(0, r[1] + IV), (.02, r[1] + IV), (.02, r[1] + .02), (0, r[1] + .02)], [(0, 1, 2), (0, 2, 3)], face=(-(a[0] + b[0]), -1, 0))
def shutter(f, x, y, h, kind, ang=0, e=1, w=.5):   # 铰链在 (x,y)，向 e 方向展开，ang 是离墙角度
    g = f.at(x, y, .05).turn('y', -ang * e); a, b = (0, w) if e > 0 else (-w, 0); C.box(g, a, b, 0, h, 0, .04, 'bare', faces='lrud'); C.card(g, a, 0, b, h, .04, f'shut{kind}', mir=e < 0)
    if ang > 25: C.card(g.turn('y', 180), -b, 0, -a, h, .002, f'shut{kind}')
def drapes(f, w, h, lit, R):
    s = 'L' if lit else 'D'; q = R.random(); cw = min(.5, w * .46); k = 1 if q < .5 else 2
    if q < .8: C.card(f, -w / 2, 0, -w / 2 + cw, h, .078, f'curt{s}{k}'); C.card(f, w / 2 - cw, 0, w / 2, h, .078, f'curt{s}{k}', mir=True)
    if q > .7: C.card(f, -w / 2, h * .02, w / 2, h * .02 + .55, .074, f'lace{s}')
    elif q < .45: C.card(f, -w / 2, h - .3, w / 2, h, .081, f'lace{s}')
    if lit and R.random() < .42: n = R.choice(['silPot', 'silCat', 'silMan', 'silHood', 'silShip', 'silTent']); r = RECT[n]; x = R.uniform(-.12, .12) * w; C.card(f, x - r[4] / 2, 0, x + r[4] / 2, r[5] * 1.15, .071, n)
def boards(f, w, h, R):
    for y in (h * .2, h * .5, h * .78)[:R.choice((2, 3, 3))]: a = R.uniform(-9, 9); C.box(f.at(0, y + R.uniform(-.08, .08), 0).turn('z', a), -w / 2 - .22, w / 2 + .22 + R.uniform(-.1, .1), -.1, .1, .125, .155, 'plank', v=(.0, .5) if R.random() < .5 else (.5, 1))
HOOD = [(-.012, .02), 'smooth', (-.012, .185), 'smooth', (.15, .19), 'mould', (.22, .285), 'smooth', (.29, .29), 'smooth', (.325, .02)]
def window(f, q, w, h, cl, R, paint, sty, main=True, fl=1, goods=False):
    """f 原点在窗洞底边中点、墙面上。玻璃面在 z=.065，原有窗棂 .095"""
    lit = q['lit']; tag('M', '窗框'); st = sty['win']; big = w > 1.6
    # 石窗套
    if st == 'stone': C.frame(f, -w / 2 - .15, -.02, w / 2 + .15, h + .1, [(0, 0), ('smooth', .4, .85), (0, .155), 'mould', (.15, .17), ('smooth', 0, .3), (.15, .065)], 'rl')
    elif st == 'brick': C.frame(f, -w / 2 - .1, 0, w / 2 + .1, h, [(0, 0), paint, (0, .14), paint + '_m', (.1, .15), paint, (.1, .065)], 'rl')
    else: C.frame(f, -w / 2 - .12, 0, w / 2 + .12, h, [(0, 0), 'bare', (0, .13), 'bare', (.12, .14), 'bare', (.12, .065)], 'rl')
    # 窗扇：边框 + 窗棂（把原来的方棍包进去）
    C.frame(f, -w / 2, 0, w / 2, h, [(0, .118), paint, (.055, .12), paint, (.062, .067)]); mid = h * .48 + .035; C.box(f, -w / 2 + .05, w / 2 - .05, mid - .05, mid + .05, .066, .135, paint, faces='fud'); C.box(f, -.042, .042, .05, h - .05, .066, .112, paint, faces='flr')
    if big:   # 大窗：两根中梃加横档
        for x in (-w / 6 * 1.55, w / 6 * 1.55): C.box(f, x - .05, x + .05, .04, h - .04, .066, .145, paint + '_m', paint, faces='flr')
    # 窗台
    sw = w / 2 + .23; C.mold(f, [(-.165, .02), 'smooth', (-.165, .235), ('smooth', 0, .5), (-.05, .25), ('smooth', .5, 1), (-.02, .245), 'smooth', (.014, .06)], -sw, sw, caps='lr')
    # 窗楣
    y = h
    if st == 'stone' or big:
        g = f.at(0, y); hw = w / 2 + .25; C.mold(g, HOOD, -hw, hw, caps='lr')
        if fl == 1 and main and not big and sty['ped'] == 1:   # 三角山花
            a = math.degrees(math.atan2(.38, hw)); C.poly(g, [(-hw + .05, .3, .12), (hw - .05, .3, .12), (0, .66, .12)], 'smooth')
            for e in (-1, 1): L = hw / math.cos(math.radians(a)) + .02; C.mold(g.at(-e * hw, .3).turn('z', e * a) if e > 0 else g.at(hw, .3).turn('z', -a), [(0, .1), 'smooth', (0, .27), 'mould', (.1, .3), 'lead', (.115, .02)], 0 if e > 0 else -L, L if e > 0 else 0)
        elif fl == 1 and main and not big and sty['ped'] == 2: keystone(g, .0, .34, .26, .02, .31, True)
    elif st == 'brick':
        g = f.at(0, y); n = max(3, round((w + .44) / .3)); hw = w / 2 + .22
        C.poly(g, [(-hw, 0, .18), (hw, 0, .18), (hw + .08, .29, .18), (-hw - .08, .29, .18)], 'smooth'); C.mold(g, [(-.004, .02), 'smooth', (-.004, .18)], -hw, hw); C.mold(g, [(.29, .18), 'smooth', (.292, .02)], -hw - .08, hw + .08); [C.quad(g, *((e * hw, 0, .18), (e * hw, 0, .02), (e * (hw + .08), .29, .02), (e * (hw + .08), .29, .18))[::e], 'smooth', 0, .3) for e in (-1, 1)]; keystone(g, -.03, .37, .24, .05, .225)
    else: C.box(f.at(0, h), -w / 2 - .27, w / 2 + .27, -.02, .275, .0, .18, 'plank', 'bare', v=(.0, .5))
    if sty['arch'] and not big: arched(f, w - .1, h - .05, .32, .127, 'smooth' if st == 'stone' else paint)
    tag('S', '窗内外小件')
    if not big: [C.box(f, -w / 2 + .05, w / 2 - .05, t - .017, t + .017, .066, .102, paint, faces='fud') for t in ((h * .25, h * .75) if sty['pane'] else (h * .75,))]
    else: [C.box(f, -w / 2 + .05, w / 2 - .05, t - .02, t + .02, .066, .104, paint, faces='fud') for t in (h * .74,)]
    if goods and lit: C.card(f, -w / 2, .02, w / 2, 1.24, .072, 'silShelf'); C.card(f, -w / 2, h - .32, w / 2, h, .081, 'laceL')
    elif lit or R.random() < .5: drapes(f, w, h, lit, R)
    if st == 'stone' and not big: [corbel(f, x, -.42, .13, .26, .0, .19) for x in (-w / 2 - .02, w / 2 + .02)]
    if big: [corbel(f, x, -.44, .15, .28, .0, .2) for x in (-w / 2 + .05, w / 2 - .05)] if st == 'stone' else None
    if not big:
        q_ = R.random()
        if not lit and sty['cls'] == 'poor' and q_ < .28: boards(f, w, h, R)
        elif q_ < sty['shut']: k = sty['sk']; [shutter(f, e * (w / 2 + .13), 0, h, k, R.choice((3, 4, 6, 9, 32 if sty['cls'] != 'rich' else 5)), e) for e in ((-1, 1) if R.random() < .85 or sty['cls'] == 'rich' else (R.choice((-1, 1)),))]
        elif q_ > .8 and sty['cls'] != 'poor' and fl <= 2:   # 窗栏花槽
            C.card(f, -.68, -.02, .68, .46, .42, 'guard'); [C.card(f.at(e * .68, 0, .21).side(e), -.21, -.02, .21, .46, 0, 'guard', crop=(0, 0, .32, 1)) for e in (-1, 1)]; C.box(f, -.66, .66, -.05, -.02, .2, .42, 'iron', faces='fud'); C.box(f, -.55, .55, -.01, .17, .25, .39, 'bare', faces='flru'); C.card(f.at(0, .12, .3), -.55, 0, .55, .5, 0, 'ivy2', crop=(0, 0, 1, .5), z1=.06)
        elif q_ > .7: C.card(f.at(0, .0, .2), -w / 2, -.02, w / 2, .1, .03, 'moss', crop=(R.random() * .4, 0, .6, .8), z1=-.05)
# ---------- 门 ----------
def leaf(f, x0, w, h, k, z, t=.05, mir=False, knob=True, y=0):
    C.box(f, x0, x0 + w, y, y + h, z - t, z, 'bare', faces='lrud'); C.card(f, x0, y, x0 + w, y + h, z, f'door{k}', mir=mir); xs = {1: .975, 2: .99, 3: .92, 4: .99}[k] / 1.05; ky = {1: .98, 2: 1.0, 3: 1.02, 4: .84}[k] * h / 2.12
    if not knob: return
    x = x0 + w * (1 - xs if mir else xs); g = f.at(x, y + ky, z).turn('x', 90)
    if k != 3: C.lathe(g, [(.026, .004), (.012, .014), (.012, .035), (.03, .05), (.032, .066), (.018, .078), (0, .08)], 'brass', 8)
    else: C.tube(f, [(x + .055 * math.sin(a), y + ky - .045 + .055 * math.cos(a), z + .022) for a in np.linspace(0, 2 * PI, 11)], .009, 'iron', 5)
    if k in (1, 2):   # 门环
        c = x0 + w / 2; yy = y + h * .68; C.lathe(f.at(c, yy + .05, z).turn('x', 90), [(.034, .002), (.03, .018), (0, .03)], 'brass', 8); C.tube(f, [(c + .055 * math.sin(a), yy + .055 * math.cos(a), z + .03) for a in np.linspace(0, 2 * PI, 13)], .0095, 'brass', 5)
def lantern(f, y, reach=.42):   # 壁挂煤气灯：铸铁支架 + 四面玻璃灯罩（自发光）
    tag('S', '壁灯'); C.lathe(f.at(0, y + .1, 0).turn('x', 90), [(.075, 0), (.075, .012), (.05, .025), (.02, .04)], 'iron', 10); C.tube(f, [(0, y + .1, .02), (0, y + .2, .1), (0, y + .33, reach * .55), (0, y + .34, reach * .85), (0, y + .27, reach)], .014, 'iron', 6); C.tube(f, [(.0, y + .02, .02), (0, y + .06, .12), (0, y + .14, .16), (0, y + .2, .12), (0, y + .17, .07)], .009, 'iron', 5); g = f.at(0, y, reach)
    for a in range(4): t = g.turn('y', a * 90 + 45); C.card(t, -.085, -.17, .085, .1, .065, 'lampside', z1=.09); C.quad(t, (-.1, .1, .1), (.1, .1, .1), (.035, .2, .035), (-.035, .2, .035), 'copper', 0, .2, 0, .4)
    C.lathe(g, [(.05, -.215), (.095, -.19), (.095, -.17)], 'iron', 4); C.lathe(g, [(.05, .195), (.055, .22), (.025, .235), (.03, .26), (0, .29)], 'brass', 6); C.lathe(g, [(0, -.25), (.02, -.235), (.012, -.215)], 'brass', 6)
def doorset(f, sty, R, k, paint, lamp, w=1.05):
    """封闭的正门：原来的门板 1.25×2.55 前面在 .09，石过梁到 .20"""
    tag('M', '门'); cls = sty['cls']; leaf(f, -w / 2, w, 2.12, k, .102, y=.12, knob=False); stone = cls != 'poor'
    C.box(f, -.74, .74, 0, .06, .02, .62, 'smooth', faces='flru'); C.box(f, -.62, .62, .06, .125, .02, .36, 'smooth', faces='flru')
    [C.box(f, e * .625 - .1, e * .625 + .1, .1, 2.56, .06, .17, paint + '_m', paint, faces='flr') for e in (-1, 1)]; C.box(f, -.53, .53, 2.24, 2.31, .06, .16, paint, faces='fud'); C.box(f, -.53, .53, 2.5, 2.57, .06, .16, paint, faces='fd')
    C.card(f, -.525, 2.3, .525, 2.52, .098, 'dormL' if lamp else 'dormD', crop=(.05, .37, .95, .63))
    for e in (-1, 1):
        g = f.at(e * .86)
        if stone: C.box(g, -.13, .13, .3, 2.36, .0, .2, 'mould', 'smooth', faces='flr'); C.box(g, -.16, .16, .0, .34, .0, .24, 'smooth', faces='flru'); C.box(g, -.16, .16, 2.36, 2.55, .0, .24, 'smooth', faces='flrd')
        else: C.box(g, -.12, .12, .0, 2.55, .0, .16, 'bare', faces='flr')
    y = 2.53; hd = sty['hood']
    if stone:
        C.mold(f, [(y, .02), 'smooth', (y, .235), ('dentil' if cls == 'rich' else 'smooth'), (y + .2, .24), 'smooth', (y + .205, .34), 'mould', (y + .33, .42), 'lead', (y + .37, .02)], -1.08, 1.08, caps='lr')
        if hd == 1 and not lamp: g = f.at(0, y + .36); C.poly(g, [(-.98, 0, .16), (.98, 0, .16), (0, .46, .16)], 'smooth'); [C.mold(g.at(-e * 1.06, -.01).turn('z', e * 25), [(0, .12), 'smooth', (0, .36), 'mould', (.11, .42), 'lead', (.13, .02)], 0 if e > 0 else -1.17, 1.17 if e > 0 else 0) for e in (-1, 1)]
        elif hd == 2: [corbel(f, e * .86, y - .28, .18, .44, .05, .5) for e in (-1, 1)]; C.mold(f, [(y + .16, .1), 'smooth', (y + .16, .74), 'mould', (y + .3, .8), 'lead', (y + .37, .02)], -1.12, 1.12, caps='lr')
        else: keystone(f, y - .03, .4, .3, .1, .45, True)
    else:   # 木板小雨棚
        g = f.at(0, y + .06); [C.tube(f, [(e * .9, y - .5, .1), (e * .9, y - .02, .66)], .035, 'bare', 4) for e in (-1, 1)]; [C.box(f, e * .9 - .035, e * .9 + .035, y - .03, y + .05, .02, .78, 'bare', faces='flrd') for e in (-1, 1)]
        g = f.at(0, y + .38, .02); C.quad(g, (-1.12, -.34, .86), (1.12, -.34, .86), (1.12, .04, 0), (-1.12, .04, 0), 'slate', 0, 2.24, .0, 1); C.quad(g, (-1.12, -.4, .84), (-1.12, -.02, 0), (1.12, -.02, 0), (1.12, -.4, .84), 'plank', 0, 2.24); C.box(g, -1.13, 1.13, -.42, -.33, .82, .865, 'bare', faces='flrud'); [C.quad(g, *((e * 1.12, -.4, .84), (e * 1.12, -.4, 0), (e * 1.12, .04, 0), (e * 1.12, -.34, .86))[::e], 'bare', 0, .8) for e in (-1, 1)]
    tag('S', '门小件'); x0 = -w / 2; g = f.at(0, .12)
    if k in (1, 2): c = 0; C.lathe(f.at(0, 1.62, .102).turn('x', 90), [(.036, .002), (.03, .02), (0, .032)], 'brass', 8); C.tube(f, [(.058 * math.sin(a), 1.57 + .058 * math.cos(a), .136) for a in np.linspace(0, 2 * PI, 13)], .0095, 'brass', 5)
    xs = {1: .975, 2: .99, 3: .92, 4: .99}[k]; ky = {1: .98, 2: 1.0, 3: .98, 4: .84}[k] + .12; q = f.at(x0 + xs, ky, .102)
    if k != 3: C.lathe(q.turn('x', 90), [(.026, .006), (.012, .016), (.012, .036), (.03, .05), (.032, .066), (.018, .078), (0, .08)], 'brass', 8)
    else: C.tube(q, [(.055 * math.sin(a), .055 * math.cos(a) - .04, .024) for a in np.linspace(0, 2 * PI, 11)], .009, 'iron', 5)
    C.box(f, -.4, .4, .125, .14, .14, .5, 'rope', faces='flru') if cls != 'poor' and R.random() < .5 else None   # 门垫
    [C.tube(f, [(e * .95, 0.02, .5), (e * .95, .16, .5), (e * .95 - .06, .2, .5), (e * .95 + .06, .2, .5)], .012, 'iron', 4) for e in (-1,)] if cls == 'rich' else None
def opening(f, x, w, h, cls, R, door=True, y0=0, leaves=True, sp=True, dk=None, paint='bare', lw=1.08):
    """真正的洞口（可通行或可射击）：只包边，不占洞。原有石边：两侧各宽 .22、凸出 .06"""
    g = f.at(x); tag('M', '洞口包边'); st = cls != 'poor'; a = w / 2
    if door:
        for e in (-1, 1):
            q = g.at(e * (a + .14))
            if st: C.box(q, -.12, .16, 0, h - .1, -.02, .13, 'ash', 'smooth', faces='flr') if e > 0 else C.box(q, -.16, .12, 0, h - .1, -.02, .13, 'ash', 'smooth', faces='flr'); C.box(q, -.19 + (e > 0) * .06, .19 - (e < 0) * .06, 0, .32, -.02, .17, 'smooth', faces='flru'); C.box(q, -.17 + (e > 0) * .05, .2 - (e < 0) * .05, h - .16, h + .02, -.02, .18, 'smooth', faces='flrd')
            else: C.box(q, -.11, .12, 0, h, -.02, .12, 'bare', faces='flr')
        if st: C.mold(g, [(h + .0, .0), 'smooth', (h + .0, .17), 'egg' if cls == 'rich' else 'smooth', (h + .2, .18), 'smooth', (h + .2, .27), 'mould', (h + .33, .36), 'lead', (h + .38, .0)], -a - .36, a + .36, caps='lr'); keystone(g, h + .07, .36, .36, .0, .37, True) if w < 4 else None
        else: C.box(g, -a - .3, a + .3, h - .01, h + .3, -.02, .15, 'plank', 'bare', v=(0, .5)); C.box(g, -a - .36, a + .36, h + .3, h + .35, -.02, .22, 'lead', faces='flrud')
        if leaves:   # 两扇大门贴墙敞开：一眼看出这栋能进
            k = dk or R.choice((1, 2, 3)); lw = min(lw, a - .05); lh = h - .12; tag('S', '敞开的门扇')
            for e in (-1, 1): q = g.at(e * (a + .32), .06, .16).turn('y', -4 * e); leaf(q, 0 if e > 0 else -lw, lw, lh, k, .05, mir=e > 0)
    else:
        n = paint; C.frame(g, -a - .12, y0 - .02, a + .12, h + .13, [(0, -.02), n, (0, .11), n + '_m', (.12, .12), n, (.125, -.3)], 'rtl'); C.mold(g, [(y0 - .16, -.02), 'smooth', (y0 - .16, .2), ('smooth', .3, .8), (y0 - .02, .21), 'smooth', (y0 + .012, -.05)], -a - .24, a + .24, caps='lr'); C.mold(g.at(0, h), [(.0, 0), 'smooth', (.0, .13), 'smooth', (.15, .14), 'mould', (.24, .23), 'lead', (.3, 0)], -a - .28, a + .28, caps='lr')
        if sp and w < 2.6: tag('S', '百叶'); k = R.choice((1, 3, 4, 5)); [shutter(g, e * (a + .15), y0, h - y0, k, R.choice((4, 7, 14)), e, w=.62) for e in ((-1, 1) if sp is True else (sp,))]
# ---------- 屋顶 ----------
def chimney(x, z, y0, y1, w, d, R, cls, f1):
    tag('L', '烟囱'); f = F((x, 0, z), np.eye(3)); C.anchor = (x, 0, z)
    for a in range(4):
        g = f.turn('y', a * 90); hw, hd = (w / 2, d / 2) if a % 2 == 0 else (d / 2, w / 2); C.mold(g.at(0, 0, hd), [(y1 - .42, .0), 'brick', (y1 - .4, .05), ('brick', 0, .16), (y1 - .3, .055), ('brick', .2, .25), (y1 - .295, .11), ('brick', .25, .5), (y1 - .12, .115), 'smooth', (y1 - .115, .15), 'smooth', (y1 - .02, .16)], -hw, hw, 1, 1)
    C.box(f, -w / 2 - .16, w / 2 + .16, y1 - .03, y1 + .0, -d / 2 - .16, d / 2 + .16, 'soot', faces='u'); n = 3 if w > .9 else 2
    for k in range(n):
        u = (k - (n - 1) / 2) * w / n * (1 if n == 3 else 1.1); hh = (.62 if k == 1 or n == 2 else R.uniform(.38, .72)); q = f.at(u, y1, 0); C.lathe(q, [(.2 if k == 1 else .15, 0), (.175 if k == 1 else .12, hh - .09), (.205 if k == 1 else .155, hh - .06), (.2 if k == 1 else .155, hh)], 'clay' if R.random() < .8 else 'rust', 6); C.lathe(q, [(.17, hh), (.0, hh - .04)], 'soot', 6)
    C.anchor = None
def dormer(f, x, zf, H, slope, lit, R, cls, paint):
    """老虎窗：f 是正面墙的坐标架；zf<0 是窗面在墙内的深度"""
    tag('L', '老虎窗'); yb = H + .25 + slope * (.45 - zf); g = f.at(x, yb - .08, zf); w, h, r = 1.05, 1.12, .42; back = (h + .06) / slope; rb = (h + r + .06) / slope
    C.card(g, -.44, .1, .44, h - .04, .02, 'dormL' if lit else 'dormD'); C.frame(g, -w / 2 - .02, .0, w / 2 + .02, h + .02, [(0, 0), paint, (0, .07), paint + '_m', (.11, .08), paint, (.11, .02)]); C.box(g, -w / 2 - .1, w / 2 + .1, -.06, .05, .0, .16, 'lead', faces='flru')
    [C.emit(WHERE['slate'], g, [(e * w / 2, 0, 0), (e * w / 2, h, 0), (e * w / 2, h, -back)], [(0, RECT['slate'][1] + IV), (0, RECT['slate'][3] - IV), (back / 4, RECT['slate'][3] - IV)], [(0, 1, 2)], face=(e, 0, 0)) for e in (-1, 1)]
    if cls == 'poor':   # 单坡披檐
        bb = (h + .3) / max(slope - .22, .2); C.quad(g, (-w / 2 - .12, h - .05, .24), (w / 2 + .12, h - .05, .24), (w / 2 + .12, h - .05 + (bb + .2) * .22, -bb), (-w / 2 - .12, h - .05 + (bb + .2) * .22, -bb), 'slate', 0, 1.3); C.box(g, -w / 2 - .13, w / 2 + .13, h - .11, h - .03, .19, .245, 'bare', faces='flrd'); C.quad(g, (-w / 2 - .12, h - .08, .22), (-w / 2 - .12, h + .1, -.6), (w / 2 + .12, h + .1, -.6), (w / 2 + .12, h - .08, .22), 'plank', 0, 1.3)
        return
    C.poly(g, [(-w / 2 - .05, h, .05), (w / 2 + .05, h, .05), (0, h + r, .05)], 'wboard' if cls == 'mid' else 'smooth'); o = .1; k = r / (w / 2)
    for e in (-1, 1): a = [(e * (w / 2 + o), h - o * k + .03, .17), (0, h + r + .03, .17), (0, h + r + .03, -rb), (e * (w / 2 + o), h - o * k + .03, -back)]; roofq(g, a)
    for e in (-1, 1): L = math.hypot(w / 2 + o, r + o * k); t = math.degrees(math.atan2(r + o * k, w / 2 + o)); q = g.at(-(w / 2 + o), h - o * k + .03).turn('z', t) if e > 0 else g.at(w / 2 + o, h - o * k + .03).turn('z', -t); C.mold(q, [(-.12, .1), paint, (-.12, .175), paint + '_m', (.012, .185), paint, (.02, .1)], 0 if e > 0 else -L, L if e > 0 else 0)
    C.lathe(g.at(0, h + r - .02, .14), [(.03, -.1), (.03, .06), (.05, .1), (.03, .15), (0, .3)], 'lead', 5)
def roofq(g, a):   # 坡面：a=[檐前, 脊前, 脊后, 檐后]；石板纹理沿坡向上
    r = RECT['slate']; va, vb = r[1] + IV, r[3] - IV; k = min(1, math.dist(a[0], a[1]) / .66); vt = va + (vb - va) * k; C.emit(WHERE['slate'], g, a, [(a[i][2] / 4, v) for i, v in enumerate((va, vt, vt, va))], [(0, 1, 2), (0, 2, 3)], face=(0, 1, 0))
def gable(f, H, half, rh, R, cls, paint, over=.05):
    """暴露的山墙：原来是石板贴图的三角面，盖上雨淋板或木构架，加封檐板。f 原点在侧墙面中点"""
    tag('L', '山墙'); y0 = H + .25; z = over + .03; k = rh / half; n = max(1, round(rh / .6)); t = rh / n; kind = R.choice(('wb', 'wb', 'tim')) if cls != 'rich' else 'stone'
    st = {'wb': 'wboard', 'tim': 'smooth', 'stone': 'ash'}[kind]
    for i in range(n):
        a, b = half * (1 - i / n), half * (1 - (i + 1) / n); P = [(-a, y0 + i * t, z), (a, y0 + i * t, z), (b, y0 + (i + 1) * t, z), (-b, y0 + (i + 1) * t, z)]; r = RECT[st]; o = i * 1.7; C.emit(WHERE[st], f, P, [((o + p[0]) / 4, r[1] + IV + (r[3] - r[1] - 2 * IV) * (j > 1)) for j, p in enumerate(P)], [(0, 1, 2), (0, 2, 3)][:1 if b < 1e-6 else 2])
    if kind == 'tim':
        for u, v in ((-half * .5, half * .5), (-half * .72, half * .72)): yy = y0 + rh * (1 - abs(u) / half); C.box(f, u, v, yy - .2, yy, z, z + .05, 'bare', faces='fud')
        for x in (-half * .5, -half * .22, half * .22, half * .5): C.box(f, x - .09, x + .09, y0 + .1, y0 + rh * (1 - (abs(x) + .09) / half), z, z + .045, 'bare', faces='flr')
        C.box(f, -half + .3, half - .3, y0, y0 + .2, z, z + .05, 'bare', faces='fu')
    a = math.degrees(math.atan2(rh, half)); L = math.hypot(rh, half) + .06
    for e in (-1, 1): q = f.at(-half - .03, y0 - .03).turn('z', a) if e > 0 else f.at(half + .03, y0 - .03).turn('z', -a); C.mold(q, [(-.24, z), 'plank', (-.24, z + .16), (paint if cls != 'rich' else 'smooth'), (.03, z + .17), 'lead', (.07, z + .15), 'lead', (.075, -.12)], 0 if e > 0 else -L, L if e > 0 else 0)
    wy = y0 + rh * .2; ww, wh = .8, 1.0; g = f.at(0, wy, z); C.card(g, -ww / 2, 0, ww / 2, wh, .02, 'dormL' if R.random() < .3 else 'dormD'); C.frame(g, -ww / 2 - .1, -.1, ww / 2 + .1, wh + .1, [(0, 0), paint, (0, .09), paint + '_m', (.12, .1), paint, (.12, .02)]); C.box(g, -ww / 2 - .2, ww / 2 + .2, -.16, -.08, 0, .17, 'smooth', faces='flrud')
def ridge(f, y, L, R, cls):   # f 在屋脊中点，右方向沿屋脊
    tag('L', '屋脊'); r = RECT['ridge']; P = [(-.17, -.13), (-.1, .03), (0, .075), (.1, .03), (.17, -.13)]; va, vb = r[1] + IV, r[3] - IV
    for (a, ya), (b, yb), j in zip(P, P[1:], range(4)): C.emit(WHERE['ridge'], f, [(-L / 2, y + ya, -a), (-L / 2, y + yb, -b), (L / 2, y + yb, -b), (L / 2, y + ya, -a)], [(0, va + (vb - va) * j / 4), (0, va + (vb - va) * (j + 1) / 4), (L / 4, va + (vb - va) * (j + 1) / 4), (L / 4, va + (vb - va) * j / 4)], [(0, 3, 2), (0, 2, 1)], face=(0, 1, 0))
    if cls == 'rich': [C.card(f, -L / 2 + k * L / 5, y + .05, -L / 2 + (k + 1) * L / 5, y + .43, 0, 'crest') for k in range(5)]
    for e in (-1, 1): C.lathe(f.at(e * (L / 2 - .06), y, 0), [(.12, -.05), (.05, .13), (.1, .2), (0, .46)], 'clay' if cls != 'rich' else 'lead', 6)
def gutter(f, y, z, x0, x1, R, down=None, H=0, zz=.2):
    tag('M', '檐沟落水管'); r = .068; A = [(z + r + r * math.cos(a), y + r * math.sin(a) * 1.0) for a in np.linspace(-PI, 0, 5)]; q = RECT['iron']; a_, b_ = q[1] + IV, q[3] - IV
    C.mold(f, [(A[0][1], A[0][0]), ('iron', 0, .25), (A[1][1], A[1][0]), ('iron', .25, .5), (A[2][1], A[2][0]), ('iron', .5, .75), (A[3][1], A[3][0]), ('iron', .75, 1), (A[4][1], A[4][0]), 'soot', (y - .01, z)], x0, x1, caps='lr', cap='iron')
    if down is None: return
    zc = z + r; P = [(down, y - .05, zc), (down, y - .2, zc), (down, y - .62, zz + .02), (down, y - .8, zz), (down, .42, zz), (down, .25, zz + .06), (down, .2, zz + .16)]; C.tube(f, P, .052, 'pipe', 8, cap=True); C.box(f, down - .1, down + .1, y - .3, y - .06, zc - .09, zc + .09, 'iron', faces='flrd')
    k = y - 1.1
    while k > .6: C.lathe(f.at(down, k, zz), [(.072, -.045), (.066, .045)], 'iron', 6); C.box(f, down - .095, down + .095, k - .02, k + .02, .01, zz - .03, 'iron', faces='flrud'); k -= 1.75
# ---------- 街道小件 ----------
def sign(f, y, name, R):
    tag('S', '招牌'); C.tube(f, [(0, y, .02), (0, y, .98)], .02, 'iron', 6); C.ball(f.at(0, y, 1.0), .035, 'brass', 6, 4); C.box(f, -.05, .05, y - .52, y + .1, .0, .025, 'iron', faces='flrud'); g = f.at(0, y - .5, 0).turn('y', -90); C.card(g, .02, 0, .64, .5, 0, 'scroll')
    r = .3; c = g.at(.64, .5 - .1 - r, 0).turn('z', R.uniform(-3, 3)); [C.tube(c, [(e * .16, r * .84, 0), (e * .16, r + .1, 0)], .008, 'iron', 4) for e in (-1, 1)]; n = 16
    for sd in (0, 180):
        t = c.turn('y', sd); q = RECT['sign_' + name]; P = [(0, 0, .03)] + [(r * math.cos(a), r * math.sin(a), .03) for a in np.linspace(0, 2 * PI, n, endpoint=False)]; cu, cv, k = (q[0] + q[2]) / 2, (q[1] + q[3]) / 2, (q[2] - q[0]) / 2 * .98 / r; C.emit(WHERE['sign_' + name], t, P, [(cu + p[0] * k, cv + p[1] * k) for p in P], [(0, 1 + a, 1 + (a + 1) % n) for a in range(n)])
    C.lathe(c.turn('x', 90), [(r + .001, -.03), (r + .012, -.012), (r + .012, .012), (r + .001, .03)], 'iron', n)
def ivy(f, x, y, w, h, R):   # 层叠的常春藤片，底部密、往上疏
    tag('S', '常春藤'); k = 0; yy = y
    while yy < y + h: s = R.uniform(.95, 1.35); [C.card(f, x + R.uniform(-.12, .12) - s * w / 2, yy - .05, x + s * w / 2, yy + s, .03 + .03 * i + R.uniform(0, .015), R.choice(('ivy1', 'ivy2') if yy < y + h * .6 else ('ivy2', 'ivy3')), mir=R.random() < .5, z1=.045 + .03 * i) for i in range(2)]; yy += s * .82
def pipes(f, x0, x1, y, R, drop, mat='copper', r=.06, z=.15, wheel=True, y_end=.1):
    tag('S', '蒸汽管'); b = .12; C.tube(f, [(x0, y_end, z), (x0, y - b * 1.6, z), (x0 + b * .4, y - b * .5, z), (x0 + b * 1.5, y, z), (x1 - .02, y, z), (x1, y, z)] if drop else [(x0, y, z), (x1, y, z)], r, mat, 14, cap=True); L = x1 - x0; n = max(2, int(L / 1.6))
    for k in range(n): t = x0 + .35 + (L - .5) * k / max(n - 1, 1); q = f.at(t, y, z).turn('z', 90); C.lathe(q, [(r, -.03), (r * 1.6, -.028), (r * 1.6, .028), (r, .03)], 'brass' if mat == 'copper' else 'iron', 12); C.box(f, t - .02, t + .02, y - .1, y + .02, .0, z, 'iron', faces='flrud')
    if drop:
        q = f.at(x0, 1.25, z); C.lathe(q, [(r, -.12), (r * 1.7, -.1), (r * 1.9, 0), (r * 1.7, .1), (r, .12)], 'brass', 12); [C.lathe(f.at(x0, yy, z), [(r, -.03), (r * 1.6, -.028), (r * 1.6, .028), (r, .03)], 'iron', 12) for yy in (.5, 2.1)]
        if wheel: C.tube(q, [(0, 0, r), (0, 0, .2)], .014, 'iron', 5); g = q.at(0, 0, .2); wh = .15; wheel3(g, wh)
        g = f.at(x0, 1.62, z + r + .05); disc(g, .09, .03, 'gauge', 20); C.lathe(g.turn('x', 90), [(.09, -.03), (.095, .0), (.09, .03)], 'brass', 20); C.tube(f, [(x0, 1.62, z + r - .01), (x0, 1.62, z + r + .03)], .015, 'brass', 5)
def disc(g, r, z, name, n):
    q = RECT[name]; P = [(0, 0, z)] + [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * PI, n, endpoint=False)]; cu, cv, k = (q[0] + q[2]) / 2, (q[1] + q[3]) / 2, (q[2] - q[0]) / 2 * .97 / r; C.emit(WHERE[name], g, P, [(cu + p[0] * k, cv + p[1] * k) for p in P], [(0, 1 + a, 1 + (a + 1) % n) for a in range(n)])
def wheel3(g, r):
    C.tube(g, [(r * math.cos(a), r * math.sin(a), 0) for a in np.linspace(0, 2 * PI, 21)], .014, 'ox', 6); [C.tube(g, [(0, 0, 0), (r * math.cos(a), r * math.sin(a), 0)], .009, 'ox', 4) for a in np.linspace(0, 2 * PI, 5, endpoint=False)]; C.lathe(g.turn('x', 90), [(.03, -.02), (.03, .02), (0, .03)], 'brass', 6)
def laundry(p, q, R):   # 横跨后巷的晾衣绳
    tag('S', '晾衣绳'); p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); d = (q - p) / L; f = F(p, [d, (0, 1, 0), np.cross(d, (0, 1, 0))]); sag = lambda x: -.35 * 4 * x / L * (1 - x / L); C.tube(f, [(x, sag(x), 0) for x in np.linspace(0, L, 9)], .009, 'rope', 3); x = R.uniform(.9, 1.5)
    while x < L - 1.6: k = R.choice((1, 2, 3, 4, 4)); w = R.uniform(.62, .72) * (1.25 if k == 4 else 1); h = w * 1.29; r = RECT[f'wash{k}']; wind = R.uniform(-.1, .1); A = [(x + w * i / 2, sag(x + w * i / 2) - h * j / 2, wind * j * j / 2 + .05 * math.sin(i * 2 + j) * j) for j in range(3) for i in range(3)]; C.emit(3, f, A, [(r[0] + (r[2] - r[0]) * i / 2, r[3] - (r[3] - r[1]) * j / 2) for j in range(3) for i in range(3)], [t for j in range(2) for i in range(2) for t in ((j * 3 + i, j * 3 + i + 3, j * 3 + i + 4), (j * 3 + i, j * 3 + i + 4, j * 3 + i + 1))]); x += w + R.uniform(.08, .5)
def awning(f, y, w, d, R):
    tag('S', '雨棚'); C.quad(f, (-w / 2, y - .42, d), (w / 2, y - .42, d), (w / 2, y, .03), (-w / 2, y, .03), 'canvas', 0, w); C.quad(f, (-w / 2, y - .44, d), (-w / 2, y - .02, .03), (w / 2, y - .02, .03), (w / 2, y - .44, d), 'canvas', 0, w); n = max(1, round(w / .75)); [C.card(f, -w / 2 + w * k / n, y - .64, -w / 2 + w * (k + 1) / n, y - .41, d, 'awn', crop=(0, 0, 1, .8)) for k in range(n)]
    for e in (-1, 1): C.tube(f, [(e * w / 2, y - .42, d), (e * w / 2, y - .75, .03)], .013, 'iron', 4); C.tube(f, [(e * w / 2, y - .02, .03), (e * w / 2, y - .43, d)], .013, 'iron', 4)
    C.tube(f, [(-w / 2, y - .43, d), (w / 2, y - .43, d)], .014, 'iron', 4)
def shop(f, q, R, k, name):
    """店面：把底层大窗包成木店面"""
    p = R.choice(('green', 'ox', 'cream')); w = q['w'] / 2 + .3; tag('M', '店面'); [C.box(f, e * w - .13, e * w + .13, .0, 3.0, .0, .2, p + '_m', p, faces='flr') for e in (-1, 1)]; [C.box(f, e * w - .16, e * w + .16, .0, .3, .0, .24, p, faces='flru') for e in (-1, 1)]; C.box(f, -w + .13, w - .13, .12, .78, .02, .15, p, faces='fu'); [C.frame(f, a, .2, b, .72, [(0, .15), p + '_m', (.07, .175), p, (.09, .152)]) for a, b in ((-w + .2, -.05), (.05, w - .2))]
    C.mold(f, [(3.0, .02), p, (3.0, .24), None, (3.0, .24), None, (3.42, .3), 'mould', (3.52, .4), 'lead', (3.56, .02)], -w - .2, w + .2, caps='lr'); C.quad(f, (-w - .2, 3.0, .24), (w + .2, 3.0, .24), (w + .2, 3.42, .3), (-w - .2, 3.42, .3), p, 0, 2 * w); r = RECT[f'board{k}']; C.card(f, -1.0, 3.02, 1.0, 3.4, .275, f'board{k}', z1=.315); [corbel(f, e * (w + .06), 2.96, .16, .46, .1, .42) for e in (-1, 1)]
# ---------- 一栋联排房 ----------
H_ = {(round(h['x'], 1), round(h['z'], 1)): h for h in D['houses']}; LAMPS = D['lamps']; halls = {b['house']: b for b in D['halls'] if b['house'] >= 0}
def courses(f, H, floors, x0, x1, m0, m1, cls, R, G=3.8):
    tag('M', '腰线'); n = 'mould' if cls != 'poor' else 'smooth'
    for k in range(1, floors): y = G + (k - 1) * 3.3 - .05; C.mold(f, [(y - .05, .02), 'smooth', (y - .04, .105), n, (y + .1, .15), 'smooth', (y + .2, .155), 'smooth', (y + .245, .02)], x0, x1, m0, m1)
def cornice(f, H, x0, x1, cls, R, caps):
    tag('M', '檐口'); y = H
    if cls == 'rich': C.mold(f, [(y - .56, .02), 'smooth', (y - .55, .07), 'egg', (y - .38, .1), 'smooth', (y - .375, .13), 'dentil', (y - .17, .135), 'smooth', (y - .165, .3), 'smooth', (y - .02, .305), 'mould', (y + .235, .43)], x0, x1, caps=caps)
    elif cls == 'mid': C.mold(f, [(y - .4, .02), 'smooth', (y - .39, .07), 'dentil', (y - .19, .08), 'smooth', (y - .185, .27), 'smooth', (y - .02, .275), 'mould', (y + .235, .41)], x0, x1, caps=caps)
    else: C.mold(f, [(y - .42, .02), ('brick', 0, .02), (y - .42, .06), ('brick', 0, .25), (y - .27, .062), ('brick', 0, .02), (y - .27, .12), ('brick', .25, .5), (y - .16, .122), 'bare', (y - .16, .27), 'plank', (y + .235, .29)], x0, x1, caps=caps)
def quoins(x, z, ex, ez, H, cls, R):
    """转角隅石：ex、ez 是两个墙面的朝向（±1）。长短交错，包住两面"""
    tag('M', '隅石'); h = .405; n = int((H - .56 - .56) / h); f = F((x, .56, z), [(ex, 0, 0), (0, 1, 0), (0, 0, ez)]); flip = ex * ez < 0
    for k in range(n):
        a, b = (.5, .3) if k % 2 else (.3, .5); y0, y1 = k * h, (k + 1) * h; t = .04; c = R.randrange(8) * .5
        # 用两个朝外的坐标架各画一面，再补上下
        for nx, nz, L in ((0, ez, a), (ex, 0, b)):
            g = wall(x, .56, z, nx, nz); e = 1 if np.dot(g.R[0], (ex, 0, ez)) > 0 else -1; x0, x1 = (-L, t) if e > 0 else (-t, L); C.quad(g, (x0, y0, t), (x1, y0, t), (x1, y1, t), (x0, y1, t), 'rough', c + .01, c + min(L, .49)); s_ = -L if e > 0 else L; C.quad(g, *((s_, y0, 0), (s_, y0, t), (s_, y1, t), (s_, y1, 0))[::e], 'smooth', 0, .3); L > .4 and [C.quad(g, *((x0, yy, t if o > 0 else 0), (x1, yy, t if o > 0 else 0), (x1, yy, 0 if o > 0 else t), (x0, yy, 0 if o > 0 else t)), 'smooth', 0, L, .8 if o > 0 else 0, 1 if o > 0 else .2) for yy, o in ((y1, 1), (y0, -1))]
def house(h):
    R = random.Random(h['id'] * 7919 + 13); C.R = random.Random(h['id'] + 5); x, z, w, d, f, H, G, fl = (h[k] for k in ('x', 'z', 'w', 'd', 'f', 'H', 'G', 'floors')); cls = klass(x, z); paint = R.choice(PAINTS[cls]); C.anchor = None
    sty = dict(cls=cls, win={'rich': 'stone', 'mid': R.choice(('stone', 'brick', 'brick')), 'poor': R.choice(('wood', 'wood', 'brick'))}[cls], ped=R.choice((0, 1, 1, 2)) if cls == 'rich' else R.choice((0, 0, 1, 2)), arch=R.random() < (.35 if cls != 'poor' else .15), pane=R.random() < .6, shut={'rich': .35, 'mid': .5, 'poor': .4}[cls] if R.random() < .75 else 0, sk=R.choice({'rich': (1, 2, 6), 'mid': (1, 2, 3, 4), 'poor': (3, 4, 5, 5)}[cls]), hood=R.choice((0, 1, 2)))
    fr, bk = wall(x, 0, z + f * d / 2, 0, f), wall(x, 0, z - f * d / 2, 0, -f); loc = lambda wx: (wx - x) * f; nb = {e: H_.get((round(x + e * 10.6, 1), round(z, 1))) for e in (-1, 1)}; exp = {e: (nb[e] is None) for e in (-1, 1)}
    # 檐口、腰线、墙裙
    for g, s in ((fr, f), (bk, -f)):
        el, er = exp[-s], exp[s]; x0, x1 = -w / 2 - (.0 if el else .1), w / 2 + (.0 if er else .1); m0, m1 = int(el), int(er); front = g is fr
        cornice(g, H, x0 - .22 * el, x1 + .22 * er, cls if front else ('mid' if cls == 'rich' else 'poor'), R, ('l' if el or nb[-s]['H'] < H else '') + ('r' if er or nb[s]['H'] < H else '')); courses(g, H, fl, x0, x1, m0, m1, cls if front else 'poor', R)
        tag('M', '檐沟落水管'); C.box(g, -w / 2 - .05, w / 2 + .05, H + .1, H + .285, .43, .475, paint if cls != 'poor' else 'bare', faces='fud'); gutter(g, H + .24, .475, -w / 2 - .02, w / 2 + .02, R, (w / 2 - .22) if front or R.random() < .6 else None, H, .235)
        # 墙裙：避开门
        tag('M', '墙裙'); gaps = []
        if front: gaps = [(-.24 * w * f - 1.04, -.24 * w * f + 1.04)] if not h['open'] else [(-2.4 * f - 1.46, -2.4 * f + 1.46)]
        elif h['open']: gaps = [(-1.46, 1.46)]
        a = x0
        for p, q in gaps + [(x1, x1)]:
            if p - a > .1: C.mold(g, [(0, .1 if front else .07), 'ash', (.5, .105 if front else .075), 'smooth', (.565, .02)], a, p, m0 if a == x0 else 0, m1 if q == x1 else 0)
            a = q
        # 邻屋之间的 20 厘米缝：立一道壁柱
    for e in (-1, 1):
        if nb[e] and e > 0:   # 每条缝只做一次
            hh = min(H, nb[e]['H'])
            for sz in (1, -1): g = wall(x + e * 5.3, 0, z + sz * d / 2, 0, sz); tag('M', '壁柱'); C.box(g, -.17, .17, 0, hh - .3, .0, .075, 'mould' if cls == 'rich' else 'brick' if cls == 'poor' else 'smooth', 'smooth', faces='flr'); C.box(g, -.21, .21, 0, .62, 0, .13, 'smooth', faces='flru')
        if exp[e] or nb[e]['H'] < H - 1:
            yb = 0 if exp[e] else nb[e]['H']; g = wall(x + e * w / 2, 0, z, e, 0)
            if exp[e]:
                if cls != 'poor': [quoins(x + e * w / 2, z + s * d / 2, e, s, H, cls, R) for s in (-1, 1)]
                courses(g, H, fl, -d / 2, d / 2, 1, 1, 'poor', R); tag('M', '墙裙'); C.mold(g, [(0, .07), 'ash', (.5, .075), 'smooth', (.565, .02)], -d / 2, d / 2, 1, 1); tag('M', '檐口'); C.mold(g, [(H - .2, .02), 'smooth', (H - .19, .17), 'smooth', (H + .2, .175), 'smooth', (H + .27, .02)], -d / 2 - .1, d / 2 + .1)
            gable(g, H, d / 2 + .45, h['rh'], R, cls, paint)
    # 窗
    isshop = not h['open'] and R.random() < {'rich': .3, 'mid': .5, 'poor': .42}[cls]
    for q in h['wins']:
        if q['side']: e = 1 if q['x'] > x else -1; g = wall(x + e * w / 2, q['y'], z, e, 0)
        else: s = 1 if q['z'] > z else -1; g = wall(q['x'], q['y'], z + s * d / 2, 0, s)
        main = not q['side'] and (q['z'] > z) == (f > 0); lv = 0 if q['w'] > 1.6 else round((q['y'] - .75 - G) / 3.3) + 1; window(g, q, q['w'], q['h'], cls, R, paint, sty, main, lv, isshop and q['w'] > 1.6)
    # 门
    lamp = None
    if not h['open']:
        dx = loc(h['door'][0]); lamp = next((l for l in LAMPS if abs(l['x'] - h['door'][0]) < .05 and abs(l['y'] - 3.1) < .01 and abs(l['z'] - h['door'][1]) < .8), None); doorset(fr.at(dx), sty, R, R.choice({'rich': (1, 2, 1), 'mid': (1, 2, 4), 'poor': (3, 3, 4)}[cls]), paint, lamp)
        if lamp: lantern(fr.at(dx), 3.18 - .02, .43)
        gw = next(q for q in h['wins'] if q['w'] > 1.6); gx = loc(gw['x']); nm = R.choice({'rich': ('clock', 'mortar', 'key', 'boot'), 'mid': ('mug', 'boot', 'key', 'mortar', 'clock'), 'poor': ('fish', 'mug', 'anchor', 'kraken', 'fish')}[cls])
        if isshop:
            shop(fr.at(gx), gw, R, R.choice((1, 2)), nm)
            if R.random() < .4 and not arch_near(fr.w((gx, 0, 0)), 3.4): awning(fr.at(gx, 0, .1), 2.98, 2.7, .95, R)
            if not arch_near(fr.w((0, 0, 0))): sign(fr.at((dx + gx) / 2), 3.35, nm, R)
        elif cls != 'poor' and R.random() < .3 and not arch_near(fr.w((0, 0, 0))): sign(fr.at((dx + gx) / 2), 3.35, nm, R)
        mids = [(dx + gx) / 2 - .1]
    else:
        b = halls[h['id']]
        for sd, at, ww, *o in [(*q, None, None)[:4] for q in b['doors']]: g, s = (fr, f) if (sd == 'n') == (f < 0) else (bk, -f); ww = ww or 2.3; opening(g, (at) * s, ww, 2.7, cls, R, dk=R.choice({'rich': (1, 2), 'mid': (1, 2, 3), 'poor': (3,)}[cls]), leaves=True, lw=1.08 if g is fr else .84)
        for sd, at, ww, y0, y1 in b['wins']: g, s = (fr, f) if (sd == 'n') == (f < 0) else (bk, -f); opening(g, at * s, ww, y1, cls, R, door=False, y0=y0, paint=paint, sp=(1 if at * s > 0 else -1) if g is fr else (-1 if at * s < 0 else 1))
        lx = -2.4 * f; mids = []
        if R.random() < .5 and not arch_near(fr.w((lx, 0, 0)), 3): sign(fr.at(lx + (1.9 if lx < 0 else -1.9)), 3.42, R.choice({'rich': ('mug', 'key'), 'mid': ('mug', 'boot'), 'poor': ('mug', 'kraken', 'anchor')}[cls]), R)
    # 墙面小件
    for m in mids:
        q = R.random(); tag('S', '墙面小件')
        if q < .4: n = R.choice((1, 2, 2, 3)); ps = R.sample((1, 2, 3, 4), 3); [C.card(fr.at(m + (i - (n - 1) / 2) * .5, 1.25 + R.uniform(-.12, .25), .012 + .004 * i).turn('z', R.uniform(-5, 5)), -.22, 0, .22, .6, 0, f'post{ps[i]}', z1=.004) for i in range(n)]
        elif q < .6 and cls == 'poor': C.card(fr, m - .6, .75, m + .6, 1.95, .02, 'net') if R.random() < .5 else [C.card(fr, m - .4, 1.5, m + .4, 2.1, .05, 'fishline'), C.box(fr, m - .45, m + .45, 2.09, 2.13, 0, .07, 'bare')]
        elif q < .75: C.box(fr, m - .3, m + .3, .66, .98, 0, .03, 'iron', faces='lrud'); C.card(fr, m - .3, .66, m + .3, .98, .03, 'grille')
        else: ivy(fr, m, .5, .9, R.uniform(1.4, 3), R)
    if R.random() < .5: tag('S', '墙面小件'); a = 4.35 if R.random() < .5 else -4.6; C.box(fr, a - .25, a + .25, .14, .4, .08, .125, 'iron', faces='lrud'); C.card(fr, a - .25, .14, a + .25, .4, .125, 'grille')
    for g in (fr, bk):
        tag('S', '苔藓')
        for _ in range(R.randint(1, 3)): a = R.uniform(-4.6, 2.8); o = R.random() * .5; C.card(g, a, -.01, a + R.uniform(1, 1.8), R.uniform(.12, .26), .115 if g is fr else .085, 'moss', crop=(o, 0, o + .5, 1)) if not any(p - 1.2 < a < q for p, q in ([(-.24 * w * f - 1.9, -.24 * w * f + 1.1), (-2.4 * f - 3, -2.4 * f + 1.5), (-1.9, 1.5)])) else None
    if R.random() < {'rich': .3, 'mid': .35, 'poor': .1}[cls]: ivy(fr, -4.4 if R.random() < .5 else 4.35, .1, 1.1, R.uniform(3, H - 1.5), R)
    for e in (-1, 1):
        if exp[e]:
            g = wall(x + e * w / 2, 0, z, e, 0); q = R.random()
            if q < .35: ivy(g, R.uniform(-3.4, -1.8), .1, 1.6, R.uniform(3, H - 1), R); ivy(g, R.uniform(1.9, 3.4), .1, 1.3, R.uniform(2, H - 2), R)
            elif q < .8: a = R.choice((-1, 1)); pipes(g, -4.4, 4.7, 3.2, R, True, R.choice(('copper', 'pipe')), R.choice((.055, .07)))
            if R.random() < .5: tag('S', '墙面小件'); n = R.randint(1, 3); ps = R.sample((1, 2, 3, 4), 3); a = R.uniform(-2.2, 1.6); [C.card(g.at(a + i * .5, 1.3 + R.uniform(-.15, .2), .012 + i * .004).turn('z', R.uniform(-5, 5)), -.22, 0, .22, .6, 0, f'post{ps[i]}', z1=.004) for i in range(n)]
            if cls == 'poor' and R.random() < .6: tag('S', '木板补丁'); a, b_ = R.uniform(-3.5, 2), R.uniform(1.2, 2.4); [C.box(g.at(a, b_ + i * .21).turn('z', R.uniform(-3, 3)), -.7 - R.random() * .2, .7 + R.random() * .2, 0, .2, .005, .035, 'plank', v=(0, .5)) for i in range(4)]
    if R.random() < .4: pipes(bk, -4.7, R.choice((-1.5, 1.6, 4.5)), 3.25 if not h['open'] else 3.4, R, True, R.choice(('pipe', 'copper')), .06, wheel=R.random() < .7)
    # 屋顶
    sl = h['rh'] / (d / 2 + .45); rg = F((x, 0, z), np.eye(3)); ridge(rg, H + .25 + h['rh'], w + .1, R, cls)
    tag('R', '石板屋面'); C.slopes(rg, H + .25, d / 2 + .45, h['rh'], w + .1)
    for cx, cz in h['chim']: chimney(cx, cz, H, H + h['rh'] + 1.5, 1, .75, R, cls, f)
    n = R.choice({'rich': (1, 2, 2), 'mid': (0, 1, 2), 'poor': (0, 0, 1)}[cls])
    for k in range(n): dormer(fr, (0 if n == 1 else (-1 if k == 0 else 1) * w * .235), -1.0, H, sl, R.random() < .3, R, cls, paint)
for h in D['houses']: house(h)
C.anchor = None; 
for LM in [os.path.join(os.path.dirname(os.path.abspath(__file__)), n) for n in ('landmarks.py', 'street.py')]: exec(compile(open(LM, encoding='utf-8').read(), LM, 'exec'))
M = [dict(name=s, c=s + '_c.dds', n=s + '_n.dds', m=s + '_m.dds', rough=1, metal=1) for s in SHEETS]; M[3].update(e='cut_e.dds', emissive=[1.0, 1.0, 1.0], cut=.4, two=True); M[4].update(e='street_e.dds', emissive=[1.0, 1.0, 1.0])
C.save(os.path.join(W, 'hd', 'arch'), M); json.dump(C.poi, open(os.path.join(W, 'tmp', 'poi.json'), 'w'))
