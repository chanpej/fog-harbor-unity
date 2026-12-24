# 魔典的两页：python pages.py 输出目录。墨迹 ink_l/ink_r（白=墨），发光 glow_l/glow_r。左右按读者看到的方向，书页 13.3×19 厘米
import sys, math, os, random
from PIL import Image, ImageDraw, ImageFilter
random.seed(5); K = 110; W, H = int(13.3 * K), 19 * K; S = (12, 9)
STROKES = [((0, -1), (0, 1)), ((0, -1), (.55, -.4)), ((.55, -.4), (0, .1)), ((0, .1), (.6, 1)), ((-.5, -.6), (.5, .2)), ((-.5, .5), (.5, -.3)), ((-.45, -1), (-.45, 1)), ((.45, -1), (.45, 1)), ((-.45, 0), (.45, 0)), ((-.5, 1), (0, .2)), ((0, .2), (.5, 1)), ((-.5, -1), (.5, -1))]; AL = [random.sample(STROKES, random.randint(2, 4)) for _ in range(22)]
def rune(D, x, y, s, w, k=None, j=.05):
    for a, b in AL[random.randrange(22) if k is None else k]: q = lambda p: (x + (p[0] * .7 + random.uniform(-j, j)) * s, y + (p[1] + random.uniform(-j, j)) * s); a, b = q(a), q(b); D.line([a, b], fill=255, width=w); [D.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=255) for p in (a, b)]
    if random.random() < .15: D.ellipse((x + s * .7, y - s * 1.2, x + s * .7 + w * 1.6, y - s * 1.2 + w * 1.6), fill=255)
def lines(D, G, x0, x1, y0, y1, s, w, lead, glow=.0):
    y = y0; big = True
    while y < y1:
        x = x0 + random.uniform(-3, 3); hot = random.random() < glow
        while x < x1 - s:
            n = random.randint(2, 7)
            for _ in range(n):
                if x > x1 - s: break
                rune(G if hot else D, x, y + random.uniform(-2, 2), s, w); x += s * 1.65
            x += s * 1.1
        y += lead
def ring(D, x, y, r, w): D.ellipse((x - r, y - r, x + r, y + r), outline=255, width=w)
def star(D, x, y, r, n, k, w):
    P = [(x + r * math.cos(-math.pi / 2 + i * 2 * math.pi / n), y + r * math.sin(-math.pi / 2 + i * 2 * math.pi / n)) for i in range(n)]; [D.line([P[i], P[(i + k) % n]], fill=255, width=w) for i in range(n)]
def tent(D, x, y, a, l, b, w):
    for i in range(90): t = i / 90; nx, ny = x + math.cos(a) * l / 90, y + math.sin(a) * l / 90; ww = max(2, w * (1 - t)); D.ellipse((x - ww, y - ww, x + ww, y + ww), fill=255); x, y = nx, ny; a += b * t ** 1.3 / 16
new = lambda: Image.new('L', (W, H), 0)
def finish(i, g, n):
    i.filter(ImageFilter.GaussianBlur(1.1)).save(os.path.join(sys.argv[1], f'ink_{n}.png')); g.filter(ImageFilter.GaussianBlur(1.3)).save(os.path.join(sys.argv[1], f'glow_{n}.png')); a = Image.merge('RGB', (i, i, g)); a.resize((W // 2, H // 2)).save(os.path.join(sys.argv[1], f'page_{n}.png'))
i, g = new(), new(); D, G = ImageDraw.Draw(i), ImageDraw.Draw(g); cx, cy, R = W / 2, 6.5 * K, 4.3 * K   # 左页：大法阵
for r, w in ((R, 9), (R * .955, 4), (R * .74, 7), (R * .715, 3), (R * .36, 6)): ring(G, cx, cy, r, w)
for k in range(28): t = k * 2 * math.pi / 28; rune(G, cx + R * .848 * math.cos(t), cy + R * .848 * math.sin(t), .21 * K, 7)
star(G, cx, cy, R * .71, 7, 3, 6)
for k in range(7): t = -math.pi / 2 + (k + .5) * 2 * math.pi / 7; ring(G, cx + R * .57 * math.cos(t), cy + R * .57 * math.sin(t), .3 * K, 5); rune(G, cx + R * .57 * math.cos(t), cy + R * .57 * math.sin(t), .15 * K, 6)
for s in (-1, 1): G.line([(cx + R * .30 * math.cos(u), cy + s * R * .17 * math.sin(u)) for u in [math.pi * q / 40 for q in range(41)]], fill=255, width=7)
ring(G, cx, cy, R * .13, 7); G.ellipse((cx - 9, cy - R * .11, cx + 9, cy + R * .11), fill=255)
for k in range(10): tent(D, cx + (k - 4.5) * .55 * K, cy + R * 1.0, math.pi / 2 + (k - 4.5) * .13, 3.1 * K, (-1) ** k * 3.2, 15)
lines(D, G, 1.2 * K, W - 1.2 * K, 14.6 * K, 17.6 * K, .15 * K, 6, .60 * K, .0); lines(D, G, 3.5 * K, W - 3.5 * K, 1.25 * K, 1.5 * K, .19 * K, 8, K, 0); finish(i, g, 'l')
i, g = new(), new(); D, G = ImageDraw.Draw(i), ImageDraw.Draw(g)   # 右页：正文、首字、边栏图
G.rectangle((1.2 * K, 1.4 * K, 3.9 * K, 4.4 * K), outline=255, width=8); G.rectangle((1.35 * K, 1.55 * K, 3.75 * K, 4.25 * K), outline=255, width=3); rune(G, 2.55 * K, 2.9 * K, .95 * K, 26, 3, .02)
lines(D, G, 4.3 * K, W - 1.1 * K, 1.75 * K, 4.4 * K, .16 * K, 7, .62 * K, .15); lines(D, G, 1.2 * K, W - 1.1 * K, 5.1 * K, 10.6 * K, .16 * K, 7, .62 * K, .22); ex, ey = 3.9 * K, 13.9 * K
for k in range(9): tent(D, ex + (k - 4) * .22 * K, ey + .8 * K, math.pi / 2 + (k - 4) * .22, 3.0 * K, (-1) ** k * 3.6, 17)
D.ellipse((ex - 1.15 * K, ey - 1.7 * K, ex + 1.15 * K, ey + 1.0 * K), fill=255)
for s in (-1, 1): D.polygon([(ex + s * .8 * K, ey - .9 * K), (ex + s * 2.4 * K, ey - 2.3 * K), (ex + s * 2.1 * K, ey - .6 * K), (ex + s * 1.7 * K, ey - .1 * K), (ex + s * .8 * K, ey + .3 * K)], outline=255, fill=120); G.ellipse((ex + s * .45 * K - 15, ey - .4 * K - 24, ex + s * .45 * K + 15, ey - .4 * K + 24), fill=255); [D.line([(ex + s * .8 * K, ey - .5 * K), (ex + s * (1.6 + q * .25) * K, ey - (1.9 - q * .75) * K)], fill=255, width=6) for q in range(3)]
lines(D, G, 7.2 * K, W - 1.1 * K, 11.8 * K, 17.4 * K, .15 * K, 6, .60 * K, .2); ring(G, 9.9 * K, 17.9 * K, .35 * K, 4)
finish(i, g, 'r')
