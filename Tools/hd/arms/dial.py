# 压力表盘面：python dial.py 输出目录
import sys, math, os
from PIL import Image, ImageDraw, ImageFont
S = 2048; c = S / 2; i = Image.new('RGB', (S, S), (168, 148, 110)); D = ImageDraw.Draw(i); F = lambda n, s: ImageFont.truetype('C:/Windows/Fonts/' + n, s)
def pol(a, r): a = math.radians(a); return c + math.cos(a) * r, c - math.sin(a) * r
D.ellipse((30, 30, S - 30, S - 30), outline=(40, 30, 22), width=14)
D.arc((150, 150, S - 150, S - 150), -(-45), 0, fill=None); D.arc((165, 165, S - 165, S - 165), -30, 45, fill=(150, 28, 18), width=64)
for k in range(61):
    a = 225 - k * 4.5; b = k % 5 == 0; D.line([pol(a, 890), pol(a, 790 if b else 840)], fill=(28, 20, 16), width=34 if b else 14)
    if k % 10 == 0: s = str(k // 10 * 25); f = F('georgiab.ttf', 215); w = D.textbbox((0, 0), s, font=f); x, y = pol(a, 620); D.text((x - (w[0] + w[2]) / 2, y - (w[1] + w[3]) / 2), s, font=f, fill=(28, 20, 16))
def mid(s, y, n, sz, col=(28, 20, 16)): f = F(n, sz); w = D.textbbox((0, 0), s, font=f); D.text((c - w[2] / 2, y), s, font=f, fill=col)
mid('STEAM', 1240, 'georgiab.ttf', 120); mid('LBS PER SQ. INCH', 1390, 'georgia.ttf', 78); mid('FOG HARBOUR IRONWORKS', 1560, 'georgia.ttf', 62)
a = -8; D.polygon([pol(a, 830), pol(a + 90, 60), pol(a + 180, 240), pol(a - 90, 60)], fill=(24, 18, 16)); D.ellipse((c - 80, c - 80, c + 80, c + 80), fill=(120, 80, 32)); D.ellipse((c - 34, c - 34, c + 34, c + 34), fill=(60, 40, 18)); i.save(os.path.join(sys.argv[1], 'dial.png'))
