# 重绘城区图：python Tools/ui/map.py <素材目录>
# 数据取自 Assets/StreamingAssets/world.json（碰撞盒、地标、烟囱），画成铜版海图的样子。
#   mapSheet.png  大地图：整张图纸，含图框、标题、罗盘、比例尺；街区部分是图纸左侧的正方形
#   mapSmall.png  小地图：同一套线稿的简化版，整张就是 240×240 米，色调压暗，不晃眼
# 图纸与界面的对应关系（参考分辨率像素）写在 SHEET 里，改了要同步 Hud.cs 的 MiniMap。
import sys, os, json, math, runpy, numpy as np, skia
from scipy.ndimage import distance_transform_edt as edt
here = os.path.dirname(os.path.abspath(__file__)); argv, sys.argv = sys.argv, [sys.argv[0], sys.argv[1], '-']; A = runpy.run_path(os.path.join(here, 'art.py')); sys.argv = argv
D, FONT, hexc, blur, ss, mix, fbm, noise, paper, torn, over, shadow, save, yx = (A[k] for k in 'D FONT hexc blur ss mix fbm noise paper torn over shadow save yx'.split())
W = json.load(open(os.path.join(here, '../../Assets/StreamingAssets/world.json'), encoding='utf8')); K = 2048 / 1060; SHEET = dict(w=1060, h=776, x=38, y=38, map=700); INK = hexc(0x2a1d11)
F = lambda f, s: skia.Font(skia.Typeface.MakeFromFile(FONT + f), s); pen = lambda w: skia.Paint(AntiAlias=True, Color=0xffffffff, Style=skia.Paint.kStroke_Style, StrokeWidth=w); fill = lambda: skia.Paint(AntiAlias=True, Color=0xffffffff)
def layer(h, w, f): s = skia.Surface(w, h); c = s.getCanvas(); c.clear(0); f(c); return s.toarray()[..., 3] / 255.

# ---------- 数据 ----------
box = [(c['p'][0], c['p'][2], c['d'][0], c['d'][2], c['p'][1] - c['d'][1], c['p'][1] + c['d'][1]) for c in W['cols'] if c['t'] == 1 and abs(c['q'][0]) + abs(c['q'][2]) < .01 and abs(c['q'][1]) < .01]
house = sorted({(round(x, 1), round(z, 1)) for x, z, a, b, lo, hi in box if 5 < a < 5.4 and 5 < b < 5.3 and hi > 5}); HW, HD = 5.17, 5.13
land = [(0, 60, 14, 15.5), (20, 100, 14, 11), (-20, 20, 14, 11), (96, 60, 11, 13), (96, 94, 11, 8), (60, -60, 13.5, 10.5), (-100, 91, 4, 3.5), (-20, -16, 3.5, 3.5), (12.6, 42.6, 2.7, 2.7), (-12.6, 42.6, 2.7, 2.7)]
disc = [(91, 110, 5), (103, 110, 5), (110, 110, 1.7), (110, 70, 1.7), (-20, -29, 2.8), (-100, 20, 4), (108, -86, 4.6)]
pier = [(x, z, a, b) for x, z, a, b, lo, hi in box if z - b < -96 and a * b > 20 and hi < 1.2 and a < 20]; ship = [(-79, -110), (-18, -111), (42.8, -110), (78, -111)]
STREET = [-80, -40, 0, 40, 80]; QUAY = -94
print(len(house), '栋房子', len(pier), '座栈桥')

def plan(n, s, small=False):
    """画 240 米见方的城区，返回墨线浓度和几张分区蒙版。n 像素，s 像素/米"""
    X = lambda x: (x + 120) * s; Z = lambda z: (120 - z) * s; R = lambda x, z, a, b: skia.Rect(X(x - a), Z(z + b), X(x + a), Z(z - b)); lw = s / 5.6
    def rects(l): return layer(n, n, lambda c: [c.drawRect(R(*q), fill()) for q in l])
    hm = rects([(x, z, HW, HD) for x, z in house]); lm = np.maximum(rects(land), layer(n, n, lambda c: [c.drawCircle(X(x), Z(z), r * s, fill()) for x, z, r in disc])); y, x = yx(n, n); sea = (y > Z(QUAY)) * 1.; pm = rects(pier) if pier else sea * 0
    sm = layer(n, n, lambda c: [c.drawOval(R(a, b, 2.4, 6.6), fill()) for a, b in ship]); solid = np.maximum(np.maximum(hm, lm), 0); sea = sea * (1 - np.maximum(pm, sm)); green = rects([(-100, 100, 16, 16), (-100, 20, 16, 16)]) * (1 - solid)
    block = np.zeros((n, n))
    for i in range(6):
        for j in range(5): x0 = -116 if i == 0 else STREET[i - 1] + 4; x1 = 116 if i == 5 else STREET[i] - 4; z1 = 116 - 40 * j + (0 if j == 0 else 0); z0 = [84, 44, 4, -36, -76][j]; z1 = [116, 76, 36, -4, -44][j]; block = np.maximum(block, rects([((x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2)]))
    h1 = ss(.35, .65, .5 + .5 * np.sin((x + y) * 2 * np.pi / (6.2 * lw))); h2 = ss(.35, .65, .5 + .5 * np.sin((x - y) * 2 * np.pi / (6.2 * lw))); ink = np.zeros((n, n))
    ink = np.maximum(ink, hm * (.10 + .46 * h1)); ink = np.maximum(ink, lm * (.16 + .5 * np.maximum(h1, h2)))
    sh = np.clip(np.roll(np.roll(solid, int(3.4 * lw), 0), int(3.4 * lw), 1) - solid, 0, 1); ink = np.maximum(ink, sh * .9)                        # 东南侧的投影，粗墨边
    def lines(c):
        [c.drawRect(R(a, b, HW, HD), pen(1.7 * lw)) for a, b in house]; [c.drawRect(R(*q), pen(2.6 * lw)) for q in land]; [c.drawCircle(X(a), Z(b), r * s, pen(2.4 * lw)) for a, b, r in disc]; [c.drawCircle(X(a), Z(b), r * s * .55, pen(1.2 * lw)) for a, b, r in disc if r > 2]
        [c.drawLine(X(a - HW), Z(b), X(a + HW), Z(b), pen(1.3 * lw)) for a, b in house]                                                         # 屋脊
        for a, b, p, q in land[:7]: c.drawLine(X(a), Z(b + q), X(a), Z(b - q), pen(1.6 * lw)) if q > p or p == 11 else c.drawLine(X(a - p), Z(b), X(a + p), Z(b), pen(1.6 * lw))
        for i in range(5): z = 60 - 15.5 + 3 + i * 6.2; [c.drawRect(R(k * 14.8, z, .8, .8), fill()) for k in (-1, 1)]                             # 教堂扶壁
        [c.drawRect(R(*q), pen(1.6 * lw)) for q in pier]; [c.drawLine(X(a - p), Z(b + q - k * 1.2), X(a + p), Z(b + q - k * 1.2), pen(.8 * lw)) for a, b, p, q in pier for k in range(1, int(q * 2 / 1.2))]
        for a, b in ship: c.drawOval(R(a, b, 2.4, 6.6), pen(1.8 * lw)); c.drawLine(X(a), Z(b - 5), X(a), Z(b + 5), pen(1. * lw)); [c.drawCircle(X(a), Z(b + k), .5 * s, fill()) for k in (-2.6, 2.6)]
        c.drawLine(0, Z(QUAY), n, Z(QUAY), pen(3.2 * lw)); c.drawLine(0, Z(QUAY + 1.4), n, Z(QUAY + 1.4), pen(1. * lw))
        [c.drawRect(R(q['x'], q['z'], .8, .8), fill()) for q in W['smoke'] if q['s'] < 1]                                                        # 烟囱
        for k in (-60, 60): pass
        for a, b in ((80, 20), (40, 60), (0, -60), (-40, 60), (-80, -20)): [c.drawLine(X(a - 4.3), Z(b + d), X(a + 4.3), Z(b + d), pen(1.1 * lw)) for d in (-.8, .8)]   # 过街廊
        for a, b in ((60, 40), (60, -40), (20, 0), (-60, 80), (-60, 0), (-60, -40)): [c.drawLine(X(a + d), Z(b - 4.3), X(a + d), Z(b + 4.3), pen(1.1 * lw)) for d in (-.8, .8)]
        r = np.random.default_rng(5)
        for gx in range(8):                                                                                                                      # 墓碑
            for gz in range(4): a, b = -113 + gx * 3.7 + r.uniform(-.5, .5), 98 + gz * 4.6 + r.uniform(-.6, .6); c.drawLine(X(a), Z(b - 1.1), X(a), Z(b + 1.1), pen(1.5 * lw)); c.drawLine(X(a - .8), Z(b + .4), X(a + .8), Z(b + .4), pen(1.5 * lw))
        for k in range(26):                                                                                                                      # 公园的枯树
            a, b = r.uniform(-114, -86), r.uniform(6, 34)
            if math.hypot(a + 100, b - 20) < 6.5: continue
            q = r.uniform(1.0, 1.7); c.drawCircle(X(a), Z(b), q * s, pen(1.1 * lw)); [c.drawLine(X(a), Z(b), X(a + q * 1.1 * math.cos(t)), Z(b + q * 1.1 * math.sin(t)), pen(.9 * lw)) for t in np.arange(0, 6.2, 1.05)]
    ink = np.maximum(ink, layer(n, n, lines)); kerb = np.abs(edt(block > .5) - 1.2 * lw) < .8 * lw; ink = np.maximum(ink, kerb * (1 - solid) * .55)
    d = edt(sea > .5); q = 0; step = 2.6 * lw; k = 0
    while q < 95 * lw: q += step; step *= 1.13; k += 1; ink = np.maximum(ink, ss(.85 * lw, .25 * lw, np.abs(d - q)) * sea * (.85 * math.exp(-q / (62 * lw)) + .06) * (.55 + .45 * (fbm(n, n, 24 * lw, 8) > .38)))   # 海岸水纹：越远越疏越淡
    return ink, dict(sea=sea, green=green, block=block, solid=solid, land=lm, pier=np.maximum(pm, sm))

def rose(c, cx, cy, r):  # 罗盘：三十二方位，每个尖一半涂黑
    P = lambda a, q: (cx + math.sin(a) * q, cy - math.cos(a) * q)
    for q, w in ((1, 2.2), (.955, 1), (.80, 1), (.30, 1.4)): c.drawCircle(cx, cy, r * q, pen(w))
    for i in range(120): a = i * math.pi / 60; c.drawLine(*P(a, r * .955), *P(a, r * (1 if i % 5 else .90)), pen(1.6 if i % 5 == 0 else .8))
    for n, L, B in ((16, .62, .16), (8, .76, .20), (4, 1.12, .24)):
        for i in range(n):
            a = i * 2 * math.pi / n + (0 if n != 16 else 0)
            if n > 4 and i % 2 == 0: continue
            t, l, m = P(a, r * L), P(a - math.pi / (4 if n == 4 else 8 if n == 8 else 16), r * B), P(a + math.pi / (4 if n == 4 else 8 if n == 8 else 16), r * B)
            p = skia.Path(); p.moveTo(*t); p.lineTo(*m); p.lineTo(cx, cy); p.close(); c.drawPath(p, fill()); p = skia.Path(); p.moveTo(*t); p.lineTo(*l); p.lineTo(cx, cy); p.close(); c.drawPath(p, pen(1.4))
def etched(name, size):  # 地标小图：剪影改成轮廓加横排线
    t = open(os.path.join(D, 'icons/repo', name + '.svg'), encoding='utf8').read().replace('<path d="M0 0h512v512H0z"/>', ''); s = skia.Surface(size, size); s.getCanvas().clear(0); s.getCanvas().scale(size / 512, size / 512); d = skia.SVGDOM.MakeFromStream(skia.MemoryStream(t.encode())); d.setContainerSize(skia.Size(512, 512)); d.render(s.getCanvas()); m = s.toarray()[..., 3] / 255.
    e = edt(m > .5); y, x = yx(size, size); return np.maximum(m * ss(3.2, 1.8, e), m * (.30 + .62 * ss(.4, .6, .5 + .5 * np.sin((x * .35 + y) * 2 * np.pi / 4.6)) + .3 * (x > size * .5))).clip(0, 1), m
MARK = [('delapouite/church', 0, 68, 104), ('caro-asercion/clock-tower', -20, -12, 92), ('delapouite/graveyard', -100, 108.5, 72), ('delapouite/spooky-house', 20, 105.5, 84), ('delapouite/factory', 96, 96, 80), ('lorc/anvil', 96, 61, 80), ('lorc/dead-wood', -100, 27, 80), ('delapouite/greek-temple', -20, 26, 80), ('lorc/fish-corpse', 60, -53.5, 80), ('delapouite/lighthouse', 107, -80, 76), ('lorc/galleon', -48, -106, 74), ('lorc/galleon', 13, -107, 62)]

def sheet():
    w, h = 2048, 1500; n = int(SHEET['map'] * K); ox, oy = int(SHEET['x'] * K), int(SHEET['y'] * K); ink, z = plan(n, n / 240); m, d = torn(h, w, 14, 5, 51, 6); c = paper(h, w, 0xcdb98c, 52, .9, .06); c = mix(c, c * np.array([.62, .48, .32]), (ss(90, 0, d) * (.35 + .65 * fbm(h, w, 40, 8)) * .8)[..., None]); c += (ss(4, 1, d) * .1)[..., None]
    sub = lambda a: np.pad(a, ((oy, h - oy - n), (ox, w - ox - n))); c = mix(c, c * np.array([.80, .90, .88]), sub(z['sea'])[..., None] * .75); c = mix(c, c * np.array([.88, .92, .80]), sub(z['green'])[..., None] * .6); c = mix(c, c * np.array([.93, .90, .84]), sub(z['block'] * (1 - z['solid']))[..., None] * .8)
    sc = n / 240; I = sub(ink); vig = np.zeros((h, w)); halo = np.zeros((h, w))
    for name, x, zz, s in MARK: e, k = etched(name, s); px, py = int(ox + (x + 120) * sc - s / 2), int(oy + (120 - zz) * sc - s / 2); sl = np.s_[max(py, 0):py + s, px:px + s]; e, k = e[max(-py, 0):], k[max(-py, 0):]; vig[sl] = np.maximum(vig[sl], e[:vig[sl].shape[0], :vig[sl].shape[1]]); halo[sl] = np.maximum(halo[sl], k[:halo[sl].shape[0], :halo[sl].shape[1]])
    names = {'圣母沉眠教堂': (0, 55), '钟楼广场': (-20, -23.5), '无名墓园': (-100, 99.5), '黑木庄园': (20, 95), '煤气厂': (96, 80), '铸造厂': (96, 49.5), '枯树公园': (-100, 15), '密大分馆': (-20, 15), '鱼市': (60, -65), '码头': (0, -86)}; assert set(names) == {q['n'] for q in W['places']}; nf = F('NotoSerifSC-Bold.otf', 33)
    def txt(q, pad):
        for t, (a, b) in names.items(): tw = nf.measureText(t); X, Y = ox + (a + 120) * sc, oy + (120 - b) * sc; q.drawRect(skia.Rect(X - tw / 2 - 7, Y - 17, X + tw / 2 + 7, Y + 18), fill()) if pad else [q.drawString(t, X - tw / 2, Y + 12, nf, k) for k in (fill(), pen(1.3))]
    halo = np.maximum(halo, layer(h, w, lambda q: txt(q, True)) * .5); vig = np.maximum(vig, layer(h, w, lambda q: txt(q, False))); halo = np.clip(blur(halo, 7) * 3.2, 0, 1); I = I * (1 - halo * .94); I = np.maximum(I, vig)
    def deco(q):
        a, b, e = ox, oy, n
        for i, lw in ((0, 3.4), (-9, 1.2), (-26, 1.2), (-32, 3)): q.drawRect(skia.Rect(a + i, b + i, a + e - i, b + e - i), pen(lw))
        for i in range(24):                                                                                                                     # 图廓的分度尺，每 10 米一格
            if i % 2: continue
            t = i * e / 24; g = e / 24; [q.drawRect(r, fill()) for r in (skia.Rect(a + t, b - 24, a + t + g, b - 11), skia.Rect(a + t, b + e + 11, a + t + g, b + e + 24), skia.Rect(a - 24, b + t, a - 11, b + t + g), skia.Rect(a + e + 11, b + t, a + e + 24, b + t + g))]
        px = a + e + 60; pw = w - px - 62; mx = px + pw / 2; f = F('ZCOOLXiaoWei-Regular.ttf', 118); g = F('OldStandard-Bold.ttf', 24); s1 = F('OldStandard-Bold.ttf', 20)
        t = '雾港'; q.drawString(t, mx - f.measureText(t) / 2, b + 112, f, fill()); f2 = F('ZCOOLXiaoWei-Regular.ttf', 42); t = '城区与港口全图'; q.drawString(t, mx - f2.measureText(t) / 2, b + 172, f2, fill()); t = 'A PLAN OF THE TOWN AND PORT'; q.drawString(t, mx - s1.measureText(t) / 2, b + 210, s1, fill()); q.drawLine(px, b + 232, px + pw, b + 232, pen(2.6)); q.drawLine(px, b + 239, px + pw, b + 239, pen(1))
        r = 150; rose(q, mx, b + 452, r); f3 = F('NotoSerifSC-Bold.otf', 34); [q.drawString(t, mx + dx - f3.measureText(t) / 2, b + 452 + dy, f3, fill()) for t, dx, dy in (('北', 0, -r - 24), ('南', 0, r + 52), ('西', -r - 40, 12), ('东', r + 40, 12))]
        y0 = b + 706; u = sc * 10; L = u * 8; x0 = mx - L / 2 - 14                                                                                      # 比例尺：八格，每格 10 米
        for i in range(8): q.drawRect(skia.Rect(x0 + i * u, y0, x0 + (i + 1) * u, y0 + 14), fill() if i % 2 == 0 else pen(1.6))
        q.drawRect(skia.Rect(x0, y0, x0 + L, y0 + 14), pen(1.8)); [q.drawString(t, x0 + i * u - g.measureText(t) / 2, y0 - 12, g, fill()) for i, t in ((0, '0'), (2, '20'), (4, '40'), (6, '60'), (8, '80'))]; f4 = F('NotoSerifSC-Bold.otf', 24); q.drawString('米', x0 + L + 22, y0 - 11, f4, fill()); q.drawLine(px, y0 + 46, px + pw, y0 + 46, pen(1)); q.drawLine(px, y0 + 53, px + pw, y0 + 53, pen(2.6))
        rg = np.random.default_rng(3); f5 = F('OldStandard-Bold.ttf', 17)                                                                          # 水深
        for k in range(40):
            x, zz = rg.uniform(-117, 117), rg.uniform(-117.5, -99)
            if any(abs(x - p[0]) < p[2] + 4 for p in pier) or any(abs(x - p[0]) < 6 for p in ship) or any(abs(x - p[1]) < 9 for p in MARK[-2:]): continue
            q.drawString(str(rg.integers(2, 6 + int((-99 - zz) * .5) + 3)), a + (x + 120) * sc, b + (120 - zz) * sc, f5, skia.Paint(AntiAlias=True, Color=0xb0ffffff))
    I = np.maximum(I, layer(h, w, deco))
    from PIL import Image                                                                                                                        # 图纸右下角的章鱼（海克尔，1904）
    im = Image.open(os.path.join(D, 'wm/Haeckel_Gamochonia.jpg')).convert('L'); g = im.width / 420; s = 330; o = im.crop([int(v * g) for v in (12, 382, 205, 575)]).resize((s, s), Image.LANCZOS); v = np.asarray(o) / 255.; bg = np.quantile(v, .93); v = np.clip((bg - v - .03) / (bg - np.quantile(v, .04)), 0, 1); yy, xx = yx(s, s); v = v * ss(s * .5, s * .42, np.maximum(np.abs(xx - s / 2), np.abs(yy - s / 2))); v = np.clip(v * .55 + v * ss(.35, .65, .5 + .5 * np.sin((yy + xx * .3) * 2 * np.pi / 4.4)) * .6, 0, 1)
    px, py = w - 62 - (w - ox - n - 122) // 2 - s // 2, h - 70 - s; I[py:py + s, px:px + s] = np.maximum(I[py:py + s, px:px + s], v * .8)
    worn = .78 + .22 * ss(.25, .5, noise(h, w, 2.6, 4)); c = mix(c, INK, (I * worn * .93)[..., None]); rgb, al = over(np.zeros((h, w, 3)), shadow(m, 3, 8, 10) * .7, c, m); save('mapSheet', rgb, al)

def small():
    n = 1024; ink, z = plan(n, n / 240, True); y, x = yx(n, n); c = np.ones((n, n, 3)) * hexc(0x9c8a66); c *= (.92 + .16 * fbm(n, n, 60, 3))[..., None]; c = mix(c, hexc(0x776848), z['block'][..., None] * .85); c = mix(c, hexc(0x5f6a46), z['green'][..., None] * .85); c = mix(c, hexc(0x3f524e), z['sea'][..., None]); c = mix(c, hexc(0x86744f), z['pier'][..., None])
    c = mix(c, hexc(0x4a3c29), z['solid'][..., None] * .95); c = mix(c, hexc(0x6b4526), z['land'][..., None] * .95); c = mix(c, hexc(0x1c130b), (ink * np.where(z['sea'] > .5, .55, .8))[..., None]); e = np.minimum(np.minimum(x, n - 1 - x), np.minimum(y, n - 1 - y)); c = mix(hexc(0x14100b) * np.ones((n, n, 3)), c, ss(1, 9, e)[..., None]); save('mapSmall', c)
if __name__ == '__main__': small(); sheet()
