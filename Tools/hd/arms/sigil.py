# 抄录者手上的刺青：python sigil.py 输出目录。手背、手掌各一张，坐标与 bare.py 里一致（横轴 -6~6 厘米，纵轴 -8~21 厘米）
import sys, math, os, random
from PIL import Image, ImageDraw, ImageFilter
random.seed(11); K = 170; W, H = 12 * K, 29 * K; P = lambda x, y: ((x + 6) * K, (21 - y) * K)
def glyph(D, x, y, s, a, w):
    """随机的棱角符文"""
    pts = [(0, -1), (0, 1), (.6, .5), (.6, -.4), (-.6, .3), (-.55, -.6), (0, 0), (.5, 1), (-.5, 1)]; n = random.randint(3, 5); c, q = math.cos(a), math.sin(a); L = random.sample(pts, n); f = lambda p: P(x + (p[0] * c - p[1] * q) * s, y + (p[0] * q + p[1] * c) * s); D.line([f((0, -1)), f((0, 1))], fill=255, width=w)
    for u, v in zip(L, L[1:]): D.line([f(u), f(v)], fill=255, width=w)
    if random.random() < .4: u = f(random.choice(pts)); D.ellipse((u[0] - w * 1.6, u[1] - w * 1.6, u[0] + w * 1.6, u[1] + w * 1.6), fill=255)
def ring(D, x, y, r, w, a0=0, a1=360): c = P(x, y); D.arc((c[0] - r * K, c[1] - r * K, c[0] + r * K, c[1] + r * K), a0, a1, fill=255, width=w)
def runes(D, x, y, r, n, s, w): [glyph(D, x + r * math.cos(t), y + r * math.sin(t), s, t - math.pi / 2, w) for t in [i * 2 * math.pi / n for i in range(n)]]
def curve(D, pts, w): D.line([P(*p) for p in pts], fill=255, width=w, joint='curve')
def tentacle(D, x, y, a, l, bend, w):
    Q = [(x, y)]
    for i in range(60): a += bend * (i / 60) ** 1.5 / 12; x += math.cos(a) * l / 60; y += math.sin(a) * l / 60; Q.append((x, y))
    for i in range(60): D.line([P(*Q[i]), P(*Q[i + 1])], fill=255, width=max(3, int(w * (1 - i / 66))))
for name, cx, cy, big in (('back', .1, 6.6, 1), ('palm', .1, 6.2, 0)):
    im = Image.new('L', (W, H), 0); D = ImageDraw.Draw(im)
    for r, w in ((2.05, 7), (1.92, 4), (1.32, 5)): ring(D, cx, cy, r, w)
    runes(D, cx, cy, 1.62, 14, .15, 6)
    if big:
        for k in range(7): t = k * 2 * math.pi / 7 + math.pi / 2; q = (k + 3) * 2 * math.pi / 7 + math.pi / 2; curve(D, [(cx + 1.3 * math.cos(t), cy + 1.3 * math.sin(t)), (cx + 1.3 * math.cos(q), cy + 1.3 * math.sin(q))], 5)
    else:
        E = [(cx + 1.15 * math.cos(math.pi * i / 40), cy + .62 * math.sin(math.pi * i / 40)) for i in range(41)]; curve(D, E, 7); curve(D, [(a, 2 * cy - b) for a, b in E], 7); ring(D, cx, cy, .42, 7); c = P(cx, cy); D.ellipse((c[0] - 8, c[1] - .34 * K, c[0] + 8, c[1] + .34 * K), fill=255)
        for i in range(9): t = math.radians(20 + i * 17.5); curve(D, [(cx + .8 * math.cos(t), cy + .55 * math.sin(t) + .18), (cx + 1.12 * math.cos(t), cy + .85 * math.sin(t) + .18)], 4)
    # 沿每根手指的符文链（静止姿势的手指走向）
    for (x0, y0), (x1, y1) in (((-3.7, 11.1), (-5.0, 18.4)), ((-.9, 11.3), (-.5, 20.)), ((1.3, 10.8), (3.1, 18.7)), ((3.4, 9.9), (5.3, 15.1))):
        a = math.atan2(y1 - y0, x1 - x0); l = math.hypot(x1 - x0, y1 - y0); n = int(l / .52)
        for i in range(n): t = (i + .6) / n; glyph(D, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, .15 - .04 * t, a - math.pi / 2, 6)
        tx, ty = cx + 2.05 * math.cos(math.atan2(y0 - cy, x0 - cx)), cy + 2.05 * math.sin(math.atan2(y0 - cy, x0 - cx)); curve(D, [(tx, ty), (x0, y0)], 5)
    # 腕上的环带与往小臂爬的触手
    for y, w in ((2.6, 6), (2.35, 3), (1.25, 3), (1.0, 6)): curve(D, [(x / 10, y + .12 * math.sin(x / 9)) for x in range(-45, 46)], w)
    for i in range(16): glyph(D, -4.2 + i * .56, 1.8, .22, 0, 6)
    for i in range(6): tentacle(D, -2.6 + i * 1.05, .8, -math.pi / 2 + (i - 2.5) * .08, 6.5, (-1) ** i * 2.4, 15)
    for i in range(5): tentacle(D, cx + (i - 2) * .55, cy - 2.05, -math.pi / 2 + (i - 2) * .15, 1.9, (-1) ** i * 2., 11)
    im.filter(ImageFilter.GaussianBlur(1.5)).resize((W // 1, H // 1)).save(os.path.join(sys.argv[1], f'sigil_{name}.png')); im.resize((W // 4, H // 4)).save(os.path.join(sys.argv[1], f'sigil_{name}_s.png'))
