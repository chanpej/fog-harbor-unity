"""用系统 Python（PIL）画喷漆字样等遮罩：python masks.py → D:/Unity/_work/props/masks/*.png"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os; O = 'D:/Unity/_work/props/masks'; os.makedirs(O, exist_ok=True)
F = lambda s, f='BOOKOSB.TTF': ImageFont.truetype(('C:/Windows/Fonts/' + f) if os.path.exists('C:/Windows/Fonts/' + f) else 'C:/Windows/Fonts/timesbd.ttf', s)
# 木箱正面 1.12×0.30 米
W, H = 2240, 600; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
def mid(t, y, f, x=W // 2): b = d.textbbox((0, 0), t, font=f); d.text((x - (b[2] - b[0]) / 2 - b[0], y), t, 255, font=f)
mid('FOG  HARBOUR', 105, F(108)); mid('DOCK  &  WAREHOUSE  CO.', 255, F(54)); d.rectangle((W // 2 - 420, 338, W // 2 + 420, 345), fill=255); mid('No. 1887', 375, F(84))
im.filter(ImageFilter.GaussianBlur(1.2)).save(O + '/stencil.png')
# 宝箱的金属区域：原贴图的金属通道里有锈斑空洞，做一次闭运算补上
src = 'D:/Unity/_work/props/src/treasure_chest/textures/treasure_chest_arm_4k.jpg'
if os.path.exists(src): Image.open(src).resize((1024, 1024), 3).split()[2].point(lambda x: 255 if x > 90 else 0).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.MinFilter(13)).resize((2048, 2048), 3).save(O + '/chest_metal.png')
