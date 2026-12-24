# 剑身蚀刻图：R=线条深度，G=鎏金。普通 python + PIL 运行：python etch.py 输出目录
import sys, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
out = sys.argv[1]; K = 2; W, H = 4096 * K, 384 * K   # 长边对应剑身 0.36 米，短边 0.034 米
d = Image.new('L', (W, H), 0); g = Image.new('L', (W, H), 0); D = ImageDraw.Draw(d); G = ImageDraw.Draw(g); c = H / 2
def line(p, w, im=(D,)): [x.line(p, fill=255, width=int(w * K), joint='curve') for x in im]
def spiral(x, y, r, a0, turn, s, n=60): return [(x + math.cos(a0 + s * turn * t / n * 2 * math.pi) * r * (1 - t / n) ** .8, y + math.sin(a0 + s * turn * t / n * 2 * math.pi) * r * (1 - t / n) ** .8) for t in range(n)]
def leaf(x, y, a, l, w, im=(D,)):
    P = []
    for i in range(21): t = i / 20; P.append((x + math.cos(a) * l * t - math.sin(a) * w * math.sin(math.pi * t) * (1 - t * .4), y + math.sin(a) * l * t + math.cos(a) * w * math.sin(math.pi * t) * (1 - t * .4)))
    for i in range(20, -1, -1): t = i / 20; P.append((x + math.cos(a) * l * t + math.sin(a) * w * .5 * math.sin(math.pi * t), y + math.sin(a) * l * t - math.cos(a) * w * .5 * math.sin(math.pi * t)))
    [i.polygon(P, fill=255) for i in im]
hw = 78 * K
for y in (c - hw, c + hw): line([(120 * K, y), (W - 420 * K, y)], 5); line([(120 * K, y + (9 * K if y < c else -9 * K)), (W - 440 * K, y + (9 * K if y < c else -9 * K))], 2.5)
line([(W - 420 * K, c - hw), (W - 180 * K, c), (W - 420 * K, c + hw)], 5)
f = ImageFont.truetype('C:/Windows/Fonts/' + next(n for n in ('OLDENGL.TTF', 'GARA.TTF', 'georgia.ttf') if os.path.exists('C:/Windows/Fonts/' + n)), 122 * K)
def text(s, x0): b = D.textbbox((0, 0), s, font=f); D.text((x0, c - (b[1] + b[3]) / 2), s, font=f, fill=255); G.text((x0, c - (b[1] + b[3]) / 2), s, font=f, fill=255); return x0 + b[2]
def vine(x0, x1, amp=44):
    amp *= K; n = max(2, round((x1 - x0) / (190 * K))); L = (x1 - x0) / n; line([(x, c + amp * .75 * math.sin((x - x0) / L * math.pi)) for x in range(int(x0), int(x1), 6)], 6)
    for i in range(n):
        xm = x0 + (i + .5) * L; s = 1 if i % 2 == 0 else -1; y = c - s * amp * .25; line(spiral(xm, y, amp * .85, s * math.pi / 2, 1.6, -s), 5)
        for k in range(4): a = s * (math.pi / 2 - .9 + k * .6); leaf(xm + math.cos(a) * amp * .8, y + math.sin(a) * amp * .8 * 1, a + .5 * s, 34 * K, 9 * K)
        leaf(x0 + i * L, c, s * 1.1, 46 * K, 10 * K); leaf(x0 + i * L, c, -s * 2.2, 40 * K, 9 * K); D.ellipse((xm - 6 * K, y - 6 * K, xm + 6 * K, y + 6 * K), fill=255); G.ellipse((xm - 7 * K, y - 7 * K, xm + 7 * K, y + 7 * K), fill=255)
def eye(x, r=62):
    r *= K
    for i in range(24): a = i * math.pi / 12; q = r * (1.12 if i % 2 else 1.3); [im.line([(x + math.cos(a) * r * .72, c + math.sin(a) * r * .72), (x + math.cos(a) * q * .95, c + math.sin(a) * q * .95)], fill=255, width=4 * K) for im in (D, G)]
    P = [(x - r * .62 + i * r * 1.24 / 30, c - r * .36 * math.sin(math.pi * i / 30)) for i in range(31)]; Q = [(a, 2 * c - b) for a, b in P]; [im.line(z, fill=255, width=5 * K) for im in (D, G) for z in (P, Q)]; [im.ellipse((x - r * .2, c - r * .2, x + r * .2, c + r * .2), fill=255) for im in (D, G)]
x = 150 * K; vine(x, x + 780 * K); eye(x + 890 * K); x = text('Lux in Nebula', x + 1000 * K); eye(x + 110 * K); vine(x + 220 * K, W - 470 * K)
for i in range(3): leaf(W - 440 * K + i * 60 * K, c, 0, 90 * K, 12 * K)
r = Image.merge('RGB', [m.resize((W // K, H // K), Image.LANCZOS) for m in (d, g, d)]); os.makedirs(out, exist_ok=True); r.save(os.path.join(out, 'etch.png')); r.resize((2048, 192)).save(os.path.join(out, 'etch_view.png'))
