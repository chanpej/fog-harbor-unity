# 生成界面图标图集：python Tools/ui/icons.py <game-icons 仓库目录>
# 读取 icons.txt 里的对照表，把 game-icons.net 的剪影统一加工成“錾刻金属”质感的灰度图，
# 写到 Assets/Resources/Tex/UI/icons.png（每行 16 个，每格 128），同时更新 Assets/Resources/icons.txt 索引。
# 灰度是有意的：界面里用染色决定颜色（暗底用黄铜，纸面用墨色，流派用各自的颜色）。
import sys, re, os, numpy as np, skia
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as blur
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..', 'Assets', 'Resources'); S, C, N = 512, 128, 16
rows = [l.rstrip('\n').split('=') for l in open(os.path.join(here, 'icons.txt'), encoding='utf8') if '=' in l and l[0] != '#']

def mask(path):
    t = open(path, encoding='utf8').read(); t = t.replace('<path d="M0 0h512v512H0z"/>', '')
    s = skia.Surface(S, S); s.getCanvas().clear(0); s.getCanvas().translate(22, 22); s.getCanvas().scale(468 / 512, 468 / 512)
    d = skia.SVGDOM.MakeFromStream(skia.MemoryStream(t.encode())); d.setContainerSize(skia.Size(512, 512)); d.render(s.getCanvas())
    return s.toarray()[..., 3] / 255.

yy, xx = np.mgrid[0:S, 0:S]; hatch = .5 + .5 * np.sin((xx + yy) * 2 * np.pi / 15)
def engrave(a):
    d = edt(a > .5); h = np.minimum(d, 15.) ** .8; h = blur(h, 1.6); gy, gx = np.gradient(h); k = 1.5
    nz = 1 / np.sqrt(1 + (gx * k) ** 2 + (gy * k) ** 2); nx, ny = -gx * k * nz, -gy * k * nz
    lit = np.clip(-nx * .52 - ny * .68 + nz * .52, 0, 1)                       # 左上方的煤气灯
    flat = .80 + .13 * (1 - yy / S)                                            # 面上由亮到暗
    v = flat + (lit - .52) * .62; shade = np.clip((yy + xx) / (2 * S) - .42, 0, 1) * 1.5
    v -= hatch * shade * .22 * np.clip((d - 9) / 8, 0, 1)                      # 右下的排线，像铜版画
    return np.clip(v, .3, 1)

h = -(-len(rows) // N); out = np.zeros((h * C, N * C, 4), np.uint8)
for i, (key, src) in enumerate(rows):
    a = mask(os.path.join(sys.argv[1], src + '.svg')); v = engrave(a); im = np.dstack([v * a] * 3 + [a]); im = im.reshape(C, S // C, C, S // C, 4).mean((1, 3))
    al = im[..., 3:]; rgb = np.where(al > 0, im[..., :3] / np.maximum(al, 1e-4), .85); y, x = i // N * C, i % N * C
    out[y:y + C, x:x + C] = np.round(np.concatenate([rgb, al], 2) * 255)
Image.fromarray(out).save(os.path.join(root, 'Tex/UI/icons.png'), optimize=True); open(os.path.join(root, 'icons.txt'), 'w', encoding='utf8', newline='\n').write('\n'.join(k for k, _ in rows)); print(len(rows), '个图标', out.shape)
