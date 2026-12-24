# 把测试截图拼成一张大图：python Tools/sheet.py 输出.jpg 每行几张 宽度 图片…
import sys
from PIL import Image, ImageDraw
import os
out, n, w, fs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
ims = [Image.open(f).convert('RGB') for f in fs]; h = max(int(i.height * w / i.width) for i in ims)
s = Image.new('RGB', (n * w, -(-len(ims) // n) * h))
for k, i in enumerate(ims):
    x, y = k % n * w, k // n * h; s.paste(i.resize((w, int(i.height * w / i.width)), Image.LANCZOS), (x, y)); ImageDraw.Draw(s).text((x + 6, y + 4), os.path.basename(fs[k]), fill=(255, 255, 0))
s.save(out, quality=88)
