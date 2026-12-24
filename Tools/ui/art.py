# 生成界面贴图：python Tools/ui/art.py <素材目录> [名字…]
# 素材目录里要有 acg/（ambientCG 的 CC0 材质）和 wm/（维基共享资源的公有领域版画），清单见 Docs/ui-credits.md。
# 所有金属、皮革、纸张都用同一盏“左上方的煤气灯”打光，保证不同来源的素材看起来是一套东西。
import sys, os, glob, numpy as np, skia
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter, map_coordinates
from PIL import Image
D = sys.argv[1]; only = sys.argv[2:]; here = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(here, '../../Assets/Resources/Tex/UI/'); FONT = os.path.join(here, '../../Assets/Resources/Fonts/')
SS = 1  # 贴图按参考分辨率的 2 倍画，界面里用 -unity-slice-scale: 0.5px 缩回来
def hexc(c): return np.array([c >> 16 & 255, c >> 8 & 255, c & 255]) / 255.
def blur(a, s, wrap=False): return gaussian_filter(a, (s, s) + (0,) * (a.ndim - 2), mode='wrap' if wrap else 'nearest')
def load(p, size=None, gray=False):
    im = Image.open(glob.glob(os.path.join(D, p))[0]).convert('L' if gray else 'RGB')
    if size: im = im.resize(size if isinstance(size, tuple) else (size, size), Image.LANCZOS)
    return np.asarray(im) / 255.
def tile(a, h, w, dy=0, dx=0): return a[np.ix_((np.arange(h) + dy) % a.shape[0], (np.arange(w) + dx) % a.shape[1])]
def noise(h, w, s, seed=0):
    n = blur(np.random.default_rng(seed).random((h, w)), s, True); return (n - n.min()) / (n.max() - n.min())
def fbm(h, w, s, seed=0): return sum(noise(h, w, s / 2 ** i, seed + i) * .5 ** i for i in range(4)) / 1.875
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, k): k = k if np.isscalar(k) or k.ndim == 3 else k[..., None]; return a * (1 - k) + b * k
def lum(a): return a @ np.array([.3, .59, .11])
def ramp(t, stops): xs = [s[0] for s in stops]; return np.dstack([np.interp(t, xs, [hexc(s[1])[i] for s in stops]) for i in range(3)])
def save(name, rgb, a=None, down=SS, jpg=False):
    if a is None: a = np.ones(rgb.shape[:2])
    a = np.clip(a, 0, 1); p = np.dstack([np.clip(rgb, 0, 1) * a[..., None], a]); h, w = p.shape[0] // down * down, p.shape[1] // down * down
    p = p[:h, :w].reshape(h // down, down, w // down, down, 4).mean((1, 3)); al = p[..., 3:]; fill = p[..., :3].sum((0, 1)) / max(al.sum(), 1e-6)
    c = np.where(al > .002, p[..., :3] / np.maximum(al, .002), fill); o = np.round(np.concatenate([c, al], 2) * 255).clip(0, 255).astype(np.uint8); im = Image.fromarray(o)
    if al.min() > .999: im = im.convert('RGB')
    im.save(OUT + name + ('.jpg' if jpg else '.png'), **(dict(quality=93) if jpg else dict(optimize=True))); print(name, im.size, im.mode)
def draw(h, w, f):
    s = skia.Surface(w, h); c = s.getCanvas(); c.clear(0); f(c); return s.toarray()[..., 3] / 255.
P = lambda w=None: skia.Paint(AntiAlias=True, Color=0xffffffff, **({} if w is None else dict(Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeJoin=skia.Paint.kMiter_Join)))
def chamfer(w, h, i, k):  # 切角矩形
    p = skia.Path(); p.moveTo(i + k, i); [p.lineTo(*q) for q in ((w - i - k, i), (w - i, i + k), (w - i, h - i - k), (w - i - k, h - i), (i + k, h - i), (i, h - i - k), (i, i + k))]; p.close(); return p
def notch(w, h, i, k):  # 向内凹的圆角，票券与铭牌常见
    p = skia.Path(); p.moveTo(i + k, i); p.lineTo(w - i - k, i); p.arcTo(skia.Rect(w - i - k, i - k, w - i + k, i + k), 180, -90, False); p.lineTo(w - i, h - i - k); p.arcTo(skia.Rect(w - i - k, h - i - k, w - i + k, h - i + k), 270, -90, False); p.lineTo(i + k, h - i); p.arcTo(skia.Rect(i - k, h - i - k, i + k, h - i + k), 0, -90, False); p.lineTo(i, i + k); p.arcTo(skia.Rect(i - k, i - k, i + k, i + k), 90, -90, False); p.close(); return p
def rr(w, h, i, r): return skia.RRect.MakeRectXY(skia.Rect(i, i, w - i, h - i), r, r)

L = np.array([-.46, -.62, .64]); L /= np.linalg.norm(L)
BRASS = [(0, 0x140c05), (.2, 0x3a260f), (.42, 0x76562a), (.62, 0xa98247), (.8, 0xd6b272), (.93, 0xf3dfa8), (1, 0xfff6da)]
def normals(h, k=1.): gy, gx = np.gradient(h); z = 1 / np.sqrt(1 + (gx * k) ** 2 + (gy * k) ** 2); return -gx * k * z, -gy * k * z, z
def bevel(m, w, s=1.2, dome=.7): d = edt(m > .5); return blur(np.minimum(d, w) ** dome * w ** (1 - dome), s)
_met = {}
def metal(h, w):
    if (h, w) not in _met: c = lum(load('acg/Metal048A/*Color.jpg')); r = load('acg/Metal048A/*Roughness.jpg', gray=True); _met[h, w] = tile(c, h, w, 100, 60) - c.mean(), tile(r, h, w, 100, 60) - r.mean()
    return _met[h, w]
def brass(m, w=8, k=1.6, wear=1., base=.5, stops=BRASS, patina=.35, seed=3, soft=1.2):
    """把蒙版做成倒了角的旧黄铜：法线查一张假的室内环境，再叠磨损和铜绿"""
    h = bevel(m, w, soft); nx, ny, nz = normals(h, k); H, W = m.shape; c, r = metal(H, W); f = fbm(H, W, 40, seed)
    env = base + .34 * np.clip(nx * L[0] + ny * L[1], -1, 1) * 1.5 + .10 * np.sin((ny * 2.2 + nx * .8) * 3.1) * (1 - nz) * 3
    t = env + (.12 * (.5 - np.mgrid[0:H, 0:W][0] / H)) + wear * (c * .55 - r * .25 + (f - .5) * .16)
    col = ramp(np.clip(t, 0, 1), stops); d = edt(m > .5); rec = np.clip(1 - np.abs(nz), 0, 1) * 1.6 + (d < 2.5) * .4
    return mix(col, np.array([.23, .40, .34]) * (.5 + t[..., None] * .8), np.clip(rec * ss(.52, .8, fbm(H, W, 22, seed + 7)), 0, 1) * patina)
def shadow(m, dx, dy, s): return blur(np.roll(np.roll(m, dy, 0), dx, 1), s)
def over(rgb, a, rgb2, a2): o = a2 + a * (1 - a2); k = a2 / np.maximum(o, 1e-5); return mix(rgb, rgb2, k), o
def leather(h, w, tone, src='Leather037', k=2.2, lift=.0, off=0):
    d = load(f'acg/{src}/*Displacement.jpg', gray=True); d = tile(d, h, w, off, off); nx, ny, nz = normals(d * 14, k); lit = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1.2) / L[2]; return np.clip(hexc(tone) * (.55 + .45 * lit[..., None]) + lift, 0, 1)
def paper(h, w, tone=0xcfbd95, seed=11, stain=1., fold=.07):
    c = load('acg/Paper005/*Color.jpg'); c = tile(c, h, w); v = lum(c); v = v / v.mean(); d = tile(load('acg/Paper003/*Displacement.jpg', gray=True), h, w); nx, ny, nz = normals(blur(d, 2.) * 60, .8); lit = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1.3) / L[2]
    f, g = fbm(h, w, 120, seed), fbm(h, w, 26, seed + 9); t = 1 + (v - 1) * .8 + (lit - 1) * fold; col = hexc(tone) * t[..., None]; col = mix(col, col * np.array([.86, .74, .56]), ss(.5, .85, f)[..., None] * .55 * stain); return mix(col, col * np.array([.80, .68, .50]), ss(.66, .8, g)[..., None] * .35 * stain)
def torn(h, w, i, amp=3., seed=5, r=8):  # 磨毛的纸边
    m = draw(h, w, lambda c: c.drawRRect(rr(w, h, i, r), P())); d = edt(m > .5) - edt(m <= .5); return ss(-1.2, 1.2, d - amp * (fbm(h, w, 14, seed) * 1.6 + noise(h, w, 2.2, seed + 3) * .5) + amp * .2), d
def yx(h, w): return np.mgrid[0:h, 0:w].astype(float)
def art(f): J[f.__name__] = f; return f
J = {}

# ---------- 大面积材质 ----------
@art
def leather_():
    a = leather(1024, 1024, 0x241d18, k=2.4); f = noise(1024, 1024, 60, 2); save('leather', a * (.86 + .28 * f[..., None]), down=2)
@art
def desk():
    H, W = 1152, 2048; w = load('acg/Wood067/*Color.jpg'); wood = np.tile(w, (1, 1, 1))[300:300 + H, :W] if w.shape[1] >= W else tile(w, H, W, 300); wood = wood * np.array([.42, .36, .33])
    y, x = yx(H, W); pad = draw(H, W, lambda c: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-60, 92, W + 60, H + 60), 26, 26), P())); lea = leather(H, W, 0x1c2a25, 'Leather026', 1.6); lea *= (.8 + .4 * fbm(H, W, 90, 4))[..., None]
    c = mix(wood, wood * .25, shadow(pad, 0, 8, 16)); c = mix(c, lea, pad); d = edt(pad > .5); ed = ss(3, 0, np.abs(d - 5)) * .5; c = c + (ed * .10)[..., None] * hexc(0xb08d52)
    st = ss(1.6, .6, np.abs(d - 15)) * (np.sin(x / 4.2) > -.25) * (y < 140); c = mix(c, hexc(0x8a6d3e) * .8, st * .7)
    gl = np.exp(-(((x - 520) / 900) ** 2 + ((y - 60) / 560) ** 2)); vg = ss(1.25, .25, np.hypot((x - W * .42) / W, (y - H * .3) / H * .8)); c = c * (.34 + .55 * vg + .75 * gl)[..., None] * mix(np.array([.86, .95, 1.]), np.array([1.12, 1., .82]), np.clip(gl * 1.3, 0, 1)[..., None]); save('desk', c * .92, down=1, jpg=True)
@art
def paperSheet():
    H, W = 1024, 1024; m, d = torn(H, W, 22, 5, 5, 6); c = paper(H, W); e = ss(70, 0, d); c = mix(c, c * np.array([.62, .48, .32]), (e * (.35 + .65 * fbm(H, W, 30, 8)))[..., None] * .75); c += (ss(5, 1, d) * .10)[..., None]
    sh = shadow(m, 4, 9, 11) * .62; rgb, a = over(np.zeros((H, W, 3)), sh, c * .97, m); save('paper', rgb, a)

# ---------- 边框 ----------
def corner_lines(c, w, h, p2=None):
    c.drawPath(chamfer(w, h, 9, 26), P(3.2)); c.drawPath(chamfer(w, h, 19, 26), P(1.6))
@art
def frame():  # 大面板：外粗内细两道黄铜线，四角切角加铆钉；外圈 24px 是投影，贴的时候向外多铺 12
    N, B = 432, 24; T = lambda f: draw(N, N, lambda c: (c.translate(B, B), f(c))); I = N - 2 * B; m = T(lambda c: corner_lines(c, I, I)); rgb = brass(m, 2, 1.2, .8, .58, patina=.5); a = m * .92
    r = T(lambda c: [c.drawCircle(x, y, 7, P()) for x in (25, I - 25) for y in (25, I - 25)]); sh = shadow(r, 1, 3, 2.5) * .8; rgb, a = over(rgb, a, np.zeros((N, N, 3)), sh * (1 - m * .5)); rgb, a = over(rgb, a, brass(r, 7, 1.5, .7, .5, patina=.5), r)
    box = np.zeros((N, N)); box[B:-B, B:-B] = 1; out = shadow(box, 0, 5, 8) * .8 * (1 - box); e = edt(box > .5); a2 = a + out; a2 = np.maximum(a2, (box * ss(2.5, .5, e)) * .8); rgb = np.where((box > .5)[..., None] & (e > 2.5)[..., None], rgb, 0); save('frame', rgb, a2)

@art
def line():  # 单道细线，九宫格，灰度可染色
    N = 96; m = draw(N, N, lambda c: c.drawPath(chamfer(N, N, 3, 12), P(3))); save('line', np.ones((N, N, 3)), m)
@art
def chip():  # 切角底片，纯白可染色：已点亮的学识、选中的一行
    N = 96; save('chip', np.ones((N, N, 3)), draw(N, N, lambda c: c.drawPath(chamfer(N, N, 5, 10), P())))
@art
def divider():  # 标题下的分隔：中间一颗菱形，两边渐隐
    H, W = 32, 1024; y, x = yx(H, W); m = draw(H, W, lambda c: (c.drawRect(skia.Rect(0, 15, W, 17), P()), [c.drawPath(chamfer(1, 1, 0, 0), P())]))
    q = np.abs(x - 30) + np.abs(y - 15.5) * 1.0; m = np.maximum(m * (x > 46), ss(11, 9, q) * ss(4, 6, q)); m = np.maximum(m, ss(4, 2.5, q)); a = m * ss(W, W * .25, x); save('divider', np.ones((H, W, 3)), a)

# ---------- 按钮、键帽、标签 ----------
def plate(name, w, h, i, k, tone, rim=.5, lea=True, grad=.35, brassy=False, shape=chamfer, edge=5):
    m = draw(h, w, lambda c: c.drawPath(shape(w, h, i, k), P())); y, x = yx(h, w)
    if brassy: body = brass(m, 10, .9, .9, .60, patina=.12); body *= (1.10 - .26 * (y / h))[..., None]
    else: body = leather(h, w, tone, 'Leather037', .22) * (1.18 - grad * y / h)[..., None]
    ring = draw(h, w, lambda c: c.drawPath(shape(w, h, i + 1.5, k), P(3))); inn = draw(h, w, lambda c: c.drawPath(shape(w, h, i + edge + 3, k - 1), P(1.4)))
    if brassy: body = mix(body, hexc(0x3a240c), inn * .62); body = mix(body, hexc(0xfff0c4), np.roll(inn, 2, 0) * .28)
    rgb, a = over(np.zeros((h, w, 3)), shadow(m, 0, 4, 4) * .7, body, m); b = brass(ring, 2, 1.2, .7, .56 + rim * .2); rgb = mix(rgb, b, ring * (.95 if rim > .3 else .6)); 
    if not brassy: rgb = mix(rgb, hexc(0xc9a565), (inn * .22)[..., None])
    save(name, rgb, a)
@art
def btn(): plate('btn', 288, 112, 6, 14, 0x3b2f25, .35)
@art
def btnMain(): plate('btnMain', 384, 160, 8, 20, 0, .8, brassy=True)
@art
def btnRed(): plate('btnRed', 288, 112, 6, 14, 0x6a2018, .35)
@art
def btnPaper():  # 纸面上的按钮：墨线框加压印
    w, h = 288, 112; m = draw(h, w, lambda c: c.drawPath(chamfer(w, h, 5, 14), P())); l = draw(h, w, lambda c: (c.drawPath(chamfer(w, h, 6, 14), P(3)), c.drawPath(chamfer(w, h, 13, 13), P(1.2)))); rgb = mix(np.ones((h, w, 3)) * hexc(0xe6d6b0), hexc(0x3a2818), l * .9); save('btnPaper', rgb, m * .42 + l * .55)
@art
def key():  # 老式打字机的圆键帽
    w, h = 176, 112; m = draw(h, w, lambda c: c.drawRRect(rr(w, h, 6, 50), P())); ring = m - draw(h, w, lambda c: c.drawRRect(rr(w, h, 15, 41), P())); y, x = yx(h, w)
    inn = draw(h, w, lambda c: c.drawRRect(rr(w, h, 15, 41), P())); face = hexc(0x14110f) * np.ones((h, w, 3)); face += (ss(.55, 0, y / h) * .09 + ss(12, 2, np.abs(y - 24)) * .06)[..., None]; rgb, a = over(np.zeros((h, w, 3)), shadow(m, 0, 5, 4) * .85, brass(ring, 5, 1.8, .6, .55), m); rgb = mix(rgb, face, inn); save('key', rgb, a)
@art
def tabOn():  # 选中的页签：抽出来的卷宗标签纸
    w, h = 288, 128; m = draw(h, w, lambda c: c.drawPath((lambda p: (p.moveTo(4, h + 9), p.lineTo(26, 22), p.quadTo(30, 8, 46, 8), p.lineTo(w - 46, 8), p.quadTo(w - 30, 8, w - 26, 22), p.lineTo(w - 4, h + 9), p.close(), p)[-1])(skia.Path()), P())); d = edt(np.pad(m, ((0, 60), (0, 0)), mode='edge') > .5)[:h]
    c = paper(h, w, 0xd2bf96, 40, .5); c = mix(c, c * np.array([.7, .55, .38]), (ss(14, 0, d) * .5)[..., None]) + (ss(4, 1, d) * .12)[..., None]; l = ss(1.3, .3, np.abs(d - 11)); c = mix(c, hexc(0x6b2a1c), l * .5); rgb, a = over(np.zeros((h, w, 3)), shadow(m, 0, -2, 6) * .6, c, m); save('tabOn', rgb, a)
@art
def well():  # 凹槽：输入框、进度槽、空栏位
    N = 96; m = draw(N, N, lambda c: c.drawPath(chamfer(N, N, 3, 10), P())); d = edt(m > .5); y, x = yx(N, N); rgb = np.ones((N, N, 3)) * hexc(0x0d0b09); rgb += (ss(6, 0, d) * (y > N * .5) * .16)[..., None] * hexc(0xc9a565); l = draw(N, N, lambda c: c.drawPath(chamfer(N, N, 4, 10), P(2))); rgb = mix(rgb, hexc(0x6d5836) * (.6 + .6 * y / N)[..., None], l * .85); save('well', rgb, m * .93)

# ---------- 物品格：三类三种外形 ----------
def cellpart(name, shape, tone, tex):
    N = 208; m = draw(N, N, shape); d = edt(m > .5); y, x = yx(N, N)
    if tex == 'paper': c = paper(N, N, tone, 60, .8)
    elif tex == 'steel': n = tile(lum(load('acg/Metal048A/*Color.jpg')), N, N, 300, 200); c = hexc(tone) * (1 + (n - n.mean()) * 1.1 + .22 * (.5 - y / N))[..., None]
    else: c = leather(N, N, tone, 'Leather026', .4) * (1.15 - .3 * y / N)[..., None]
    c = mix(c, c * .42, (ss(24, 0, d) * .75)[..., None]); rgb, a = over(np.zeros((N, N, 3)), shadow(m, 0, 4, 4) * .65, c, m); save(name, rgb, a); return m
def tag(i): 
    def f(c, N=208): p = skia.Path(); p.moveTo(i + 34, i); p.lineTo(N - i - 34, i); p.lineTo(N - i, i + 34); p.lineTo(N - i, N - i - 8); p.quadTo(N - i, N - i, N - i - 8, N - i); p.lineTo(i + 8, N - i); p.quadTo(i, N - i, i, N - i - 8); p.lineTo(i, i + 34); p.close(); return p
    return f(None)
GEAR = lambda i: chamfer(208, 208, i, 16)
@art
def cells():
    def ln(name, f):
        m = draw(208, 208, f); save(name, np.ones((208, 208, 3)) * (.78 + .22 * (1 - yx(208, 208)[0] / 208))[..., None], m)
    cellpart('cellGear', lambda c: c.drawPath(GEAR(6), P()), 0x26323b, 'steel'); ln('cellGearLine', lambda c: (c.drawPath(GEAR(7), P(3.4)), [c.drawCircle(x, y, 3.6, P()) for x in (18, 190) for y in (18, 190)]))
    cellpart('cellUse', lambda c: c.drawRRect(rr(208, 208, 6, 38), P()), 0x22382d, 'leather'); ln('cellUseLine', lambda c: (c.drawRRect(rr(208, 208, 7, 37), P(3.4)), c.drawRRect(rr(208, 208, 14, 31), P(1.4))))
    hole = lambda c: c.drawCircle(104, 21, 7, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear)); cellpart('cellLoot', lambda c: (c.drawPath(tag(6), P()), hole(c)), 0x5c4622, 'paper'); ln('cellLootLine', lambda c: (c.drawPath(tag(7), P(3.4)), c.drawCircle(104, 21, 9, P(3))))
@art
def slot():  # 空栏位
    N = 208; m = draw(N, N, lambda c: c.drawPath(chamfer(N, N, 6, 16), P())); d = edt(m > .5); a = m * .55 + ss(16, 0, d) * m * .25; q = skia.Paint(AntiAlias=True, Color=0xffffffff, Style=skia.Paint.kStroke_Style, StrokeWidth=2.4, PathEffect=skia.DashPathEffect.Make([9, 7], 0)); l = draw(N, N, lambda c: c.drawPath(chamfer(N, N, 8, 16), q)); save('slot', mix(np.zeros((N, N, 3)), hexc(0xa88b5a), l), np.maximum(a, l * .62))

# ---------- 契约卡 ----------
def engraved(p, crop, size, lo=.12, hi=.95, inv=False):
    im = Image.open(glob.glob(os.path.join(D, p))[0]).convert('L').crop(crop).resize(size, Image.LANCZOS); a = np.asarray(im) / 255.; lo, hi = np.quantile(a, .02), np.quantile(a, .97); a = np.clip((a - lo) / (hi - lo), 0, 1); return 1 - a if inv else a
def rosette_mask(N):
    a = np.asarray(Image.open(os.path.join(D, 'wm/Haeckel_Discomedusae_28.jpg')).convert('RGB').resize((1920, int(1920 * 3253 / 2300)))) / 255.; cy, cx, R = 1700, 958, 830; a = a[cy - R:cy + R, cx - R:cx + R]; a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((N, N), Image.LANCZOS)) / 255.
    v = lum(a); warm = a[..., 0] - a[..., 2]; k = ss(-.02, .14, warm + (v - .5) * .12); return v, k  # 紫灰底去掉，只留黄色的水母纹样
def card(name, tone, line, seed, dark=False, extra=None):
    W, H = 568, 860; W *= 1; m, d = torn(H, W, 16, 4 if name != 'cardGold' else 2.4, seed, 10); c = paper(H, W, tone, seed, .9 if not dark else .5); e = ss(60, 0, d); c = mix(c, c * (np.array([.55, .42, .28]) if not dark else np.array([.3, .25, .35])), (e * (.4 + .6 * fbm(H, W, 26, seed + 3)))[..., None] * .8); c += (ss(4, 1, d) * .10)[..., None]
    ink = hexc(line)
    fr = draw(H, W, lambda q: (q.drawPath(notch(W, H, 34, 30), P(3.4)), q.drawPath(notch(W, H, 45, 30), P(1.4)), [q.drawCircle(a, b, 5, P()) for a in (40, W - 40) for b in (40, H - 40)]))
    if name == 'cardSilver': c = mix(c, ink, (fr * .8)[..., None])
    else: b = brass(fr, 2, 1.1, .8, .60 if not dark else .55, stops=BRASS if not dark else [(0, 0x160a26), (.3, 0x3d2766), (.55, 0x7d57c0), (.8, 0xbfa0f2), (1, 0xf4eaff)], patina=.1); sh = np.roll(fr, 2, 0) * .45; c = mix(c, c * .3, sh[..., None]); c = mix(c, b, fr)
    rgb, a = over(np.zeros((H, W, 3)), shadow(m, 4, 10, 12) * .7, c, m); save(name, rgb, a, down=1)
@art
def cards(): card('cardSilver', 0xc6b999, 0x4a3a2a, 71); card('cardGold', 0xc4a566, 0x4e3310, 83); card('cardPrism', 0x2a2036, 0x9a78dc, 97, True)
@art
def rosette():  # 契约卡图标背后的圆形纹章，灰度，纸上染墨色、禁忌卡染紫；和标题分开放，不会压到字
    v, k = rosette_mask(512); y, x = yx(512, 512); r = np.hypot(x - 256, y - 256); save('rosette', np.ones((512, 512, 3)) * (.72 + .28 * v)[..., None], k * ss(252, 214, r) * np.clip(1.18 - v, .10, 1) * (.42 + .58 * ss(62, 128, r)))
@art
def seal():  # 火漆印，灰度，按流派染色
    N = 256; y, x = yx(N, N); th = np.arctan2(y - 128, x - 128); r = np.hypot(x - 128, y - 128); R = 96 + 7 * np.sin(th * 3 + .6) + 5 * np.sin(th * 5 + 2) + 3 * np.sin(th * 9); m = ss(1.5, -1.5, r - R); h = 16 * ss(0, 26, R - r) - 9 * ss(74, 66, r) + 2.4 * ss(3, 0, np.abs(r - 62)); h += (noise(N, N, 9, 5) - .5) * 5
    nx, ny, nz = normals(blur(h, 1.4), .9); lit = nx * L[0] + ny * L[1] + nz * L[2]; hx = L + np.array([0, 0, 1]); hx /= np.linalg.norm(hx); sp = np.clip(nx * hx[0] + ny * hx[1] + nz * hx[2], 0, 1) ** 40; v = .30 + .50 * np.clip(lit, 0, 1) + sp * .45; rgb, a = over(np.zeros((N, N, 3)), shadow(m, 3, 7, 6) * .7, np.repeat(np.clip(v, 0, 1)[..., None], 3, 2), m); save('seal', rgb, a)

# ---------- 局内仪表 ----------
def ringed(name, N, r1, r2, teeth=0, face=0x0f0c0a, ticks=0, glass=True, w=8, base=.43):
    y, x = yx(N, N); o = N / 2 - .5; r = np.hypot(x - o, y - o); th = np.arctan2(y - o, x - o); R = r1 + (np.clip(np.sin(th * teeth) * 2.2, -1, 1) * 5 if teeth else 0); m = ss(1, -1, r - R); inn = ss(1, -1, r - r2); ring = m * (1 - inn); b = brass((ring > .5) * 1., w, 1.5, .7, base, soft=2.6)
    f = np.ones((N, N, 3)) * hexc(face); f += (ss(r2, 0, np.hypot(x - o * .75, y - o * .5)) * .05)[..., None]; f = mix(f, f * .25, ss(r2 - N * .07, r2, r)[..., None] * .8); rgb, a = over(np.zeros((N, N, 3)), shadow(m, 0, 5, 7) * .75, b, m); rgb = mix(rgb, f, inn)
    if ticks:
        for i in range(ticks): t = i * 2 * np.pi / ticks; big = i % (ticks // 4) == 0; q = (r1 + r2) / 2; hw = 3.2 if big else 1.6; al = np.abs((x - o) * np.sin(t) - (y - o) * np.cos(t)); on = ((x - o) * np.cos(t) + (y - o) * np.sin(t)) > 0; rgb = mix(rgb, hexc(0x20140a), (ss(hw + .8, hw - .8, al) * on * ss(r1 - 4, r1 - 6, r) * ss(r2 + 3, r2 + 5, r) * .85)[..., None])
    save(name, rgb, a if face is not None else a); return a
@art
def gauges():
    ringed('gauge', 320, 146, 122, ticks=32, w=10); ringed('bezelUlt', 352, 156, 128, teeth=16, w=9, base=.47)
    N = 256; f = lambda i, k: chamfer(N, N, i, k); m = draw(N, N, lambda c: c.drawPath(f(12, 40), P())); inn = draw(N, N, lambda c: c.drawPath(f(29, 34), P())); y, x = yx(N, N); d = edt(inn > .5); face = np.ones((N, N, 3)) * hexc(0x110e0c); face += (ss(120, 0, np.hypot(x - 96, y - 70)) * .06)[..., None]; face = mix(face, face * .2, (ss(20, 0, d) * .8)[..., None])
    rgb, a = over(np.zeros((N, N, 3)), shadow(m, 0, 6, 6) * .75, brass(((m - inn) > .5) * 1., 8, 1.4, .7, .43, soft=1.8), m); rgb = mix(rgb, face, inn); riv = draw(N, N, lambda c: [c.drawCircle(a, b, 5, P()) for a in (47, N - 47) for b in (47, N - 47)]); save('bezel', rgb, a)
    ringed('bezelSm', 192, 86, 70, w=7)
@art
def mapRing():  # 小地图外圈：罗盘刻度，中间镂空
    N = 448; y, x = yx(N, N); o = N / 2 - .5; r = np.hypot(x - o, y - o); m = ss(1, -1, r - 214) * ss(-1, 1, r - 188); b = brass((m > .5) * 1., 9, 1.4, .7, .43, soft=2.6)
    for i in range(72): t = i * 2 * np.pi / 72; big = i % 6 == 0; hw = 2.6 if big else 1.2; al = np.abs((x - o) * np.sin(t) - (y - o) * np.cos(t)); on = ((x - o) * np.cos(t) + (y - o) * np.sin(t)) > 0; b = mix(b, hexc(0x1c1209), (ss(hw + .7, hw - .7, al) * on * ss(208, 206, r) * ss(194 if big else 200, 196 if big else 202, r) * .9)[..., None])
    inner = ss(189, 160, r) ; sh = ss(1, -1, r - 189) * ss(150, 189, r) * .75; rgb, a = over(np.zeros((N, N, 3)), np.maximum(shadow(m, 0, 5, 7) * .7 * (r > 188), sh), b, m); save('mapRing', rgb, a)
@art
def hudShade():  # 垫在血条、弹药后面的墨渍，亮处也看得清字
    H, W = 128, 256; y, x = yx(H, W); u, v = np.abs(x / (W - 1) * 2 - 1), np.abs(y / (H - 1) * 2 - 1); d = 1 - (u ** 2.6 + v ** 2.6) ** (1 / 2.6) + (fbm(H, W, 15, 3) - .5) * .10; save('hudShade', np.ones((H, W, 3)) * hexc(0x070605), ss(0, .62, d) * ss(1, .94, np.maximum(u, v)) * .62)
@art
def tube():  # 玻璃管高光，盖在血条上面
    H, W = 48, 192; y, x = yx(H, W); a = ss(.42, .12, y / H) * .26 + ss(.62, 1, y / H) * .45; c = np.where((y / H < .5)[..., None], 1., 0.) * np.ones((H, W, 3)); save('tube', c, a)
@art
def exitMark():
    N = 160; y, x = yx(N, N); o = 79.5; q = np.abs(x - o) + np.abs(y - o); m = ss(1, -1, q - 74); inn = ss(1, -1, q - 60); f = np.ones((N, N, 3)) * hexc(0x0d3a2a); f += (ss(60, 0, q) * .14)[..., None]; rgb, a = over(np.zeros((N, N, 3)), shadow(m, 0, 3, 6) * .8, np.ones((N, N, 3)) * hexc(0x9ff0c4) * (1.05 - .3 * y / N)[..., None], m); save('exitMark', mix(rgb, f, inn), a)

# ---------- 插图与氛围 ----------
def nightprint(p, crop, size, lo=0x05080a, mid=0x4d5f55, hi=0xd8c08a):
    v = engraved(p, crop, size); return ramp(v ** 1.25, [(0, lo), (.35, 0x18221f), (.65, mid), (1, hi)])
@art
def kraken():  # 载入画面：蒙特福特的巨型章鱼，1801
    im = Image.open(glob.glob(os.path.join(D, 'wm/Histoire*'))[0]); s = im.width / 420; box = [int(v * s) for v in (14, 92, 307, 556)]; W, H = 1920, 1080; h = int((box[3] - box[1]) * W * .47 / (box[2] - box[0])); w = int(W * .47)
    c = nightprint('wm/Histoire*', box, (w, h)); y, x = yx(H, W); o = np.ones((H, W, 3)) * hexc(0x070a0b); oy = -int((h - H) * .72); part = c[-oy:-oy + H]; o[:, W - w:] = part; k = ss(W - w, W - w * .45, x) * (1 - .55 * ss(H * .75, H, y)) * (1 - .5 * ss(H * .2, 0, y)) * (1 - .3 * ss(W - 160, W, x)); f = fbm(H, W, 150, 6); k = k * (1 - .5 * ss(.5, .8, f) * ss(W * .85, W * .5, x)); base = hexc(0x0a0e0f) * (.7 + .8 * f[..., None]); save('kraken', mix(base, o * .92, k[..., None]) + (np.random.default_rng(7).random((H, W, 1)) - .5) * .012, down=1, jpg=True)  # 掺一点噪点，暗部不起色带
@art
def vigs():  # 全屏氛围层都只占四边，画面中间 70% 完全透明
    H, W = 540, 960; y, x = yx(H, W); u, v = np.abs(x / (W - 1) * 2 - 1), np.abs(y / (H - 1) * 2 - 1); e = np.maximum(u ** 1.0, 1 - (1 - v) * H / W); f = fbm(H, W, 34, 21); r = 1 - np.abs(fbm(H, W, 24, 33) * 2 - 1); vein = ss(.945, .995, r)
    save('vigBlood', ramp(np.clip(f, 0, 1), [(0, 0x3a0605), (1, 0x8c1a12)]), np.clip(ss(.80, 1.06, e + (f - .5) * .22) * .85 + vein * ss(.74, .97, e) * .6, 0, 1), down=1)
    im = engraved('wm/Haeckel_Crinoidea.jpg', (60, 20, 1860, 1240), (W, int(W * 1220 / 1800)), inv=True)[60:60 + H]; im = np.maximum(im, im[:, ::-1]); save('vigMad', np.ones((H, W, 3)) * hexc(0x0a1f18) + (im * .5)[..., None] * hexc(0x7fd8b4), np.clip(ss(.86, 1.08, e + (f - .5) * .2) * .8 + im * ss(.70, .97, e) * .62, 0, 1), down=1)
    save('vigEdge', np.ones((H, W, 3)), ss(.88, 1.03, e + (f - .5) * .16) ** 1.4, down=1)
@art
def stamps():  # 橡皮图章
    T = skia.Typeface.MakeFromFile(FONT + 'ZCOOLXiaoWei-Regular.ttf')
    for n, t, c in (('stampWin', '生还', 0x2f6b52), ('stampLose', '失踪', 0x9a2a1c)):
        N = 420
        def f(q): q.rotate(-11, N / 2, N / 2); q.drawRect(skia.Rect(40, 110, 380, 310), P(9)); q.drawRect(skia.Rect(56, 126, 364, 294), P(3)); F = skia.Font(T, 128); w = F.measureText(t); q.drawString(t, N / 2 - w / 2, 257, F, P(3)); q.drawString(t, N / 2 - w / 2, 257, F, P())
        m = draw(N, N, f); k = ss(.34, .5, fbm(N, N, 10, 9)) * ss(.25, .4, noise(N, N, 1.4, 3)); save(n, np.ones((N, N, 3)) * hexc(c), m * (.25 + .7 * k), down=1)
@art
def logo():  # 标题字：錾刻黄铜
    T = skia.Typeface.MakeFromFile(FONT + 'ZCOOLXiaoWei-Regular.ttf'); F = skia.Font(T, 420); W, H = 1000, 480
    m = draw(H, W, lambda c: (c.drawString('雾', 50, 390, F, P(9)), c.drawString('港', 525, 390, F, P(9)), c.drawString('雾', 50, 390, F, P()), c.drawString('港', 525, 390, F, P()))); rgb = brass(m, 5, 1.1, .9, .74, patina=.25); yy, xx = yx(H, W); rgb = rgb * (1.12 - .42 * ss(110, 430, yy))[..., None] * (1 - .16 * (np.sin((xx + yy) * .9) > .2) * ss(260, 430, yy))[..., None]; a = m; rgb, a = over(np.zeros((H, W, 3)), shadow(m, 0, 8, 12) * .8, rgb, m); save('logo', rgb, a)
def icon(name, ring, size, top):
    N = 1024; y, x = yx(N, N); o = N / 2 - .5; r = np.hypot(x - o, y - o); sq = draw(N, N, lambda c: c.drawRRect(rr(N, N, 14, 190), P())); f = fbm(N, N, 150, 12); g = np.exp(-((x - o) ** 2 + (y - 520) ** 2) / (2 * 150 ** 2)); c = mix(hexc(0x0b1516) * np.ones((N, N, 3)), hexc(0x1d3534), ss(1000, 100, y) * .5 + f * .3); c = np.clip(c + (g ** .8)[..., None] * np.array([1.05, .62, .22]) * (.75 + .5 * f)[..., None], 0, 1)
    c = mix(c, leather(N, N, 0x2a211a, 'Leather037', .8) * (1.2 - .5 * y / N)[..., None], ss(ring - 18, ring - 12, r)); m = ss(1.5, -1.5, r - ring) * ss(-1.5, 1.5, r - ring + 84); b = brass((m > .5) * 1., 30, 1.4, .8, .50, soft=5)
    for i in range(60 if ring < 480 else 0): t = i * np.pi / 30; big = i % 5 == 0; hw = 7 if big else 3; al = np.abs((x - o) * np.sin(t) - (y - o) * np.cos(t)); on = ((x - o) * np.cos(t) + (y - o) * np.sin(t)) > 0; b = mix(b, hexc(0x20140a), (ss(hw + 1, hw - 1, al) * on * ss(438, 434, r) * ss(388 if big else 402, 392 if big else 406, r) * .9)[..., None])
    c = mix(c, c * .2, (np.clip(shadow(m, 0, 14, 20), 0, 1) * (1 - m) * .8)[..., None]); c = mix(c, b, m)
    s = skia.Surface(N, N); s.getCanvas().clear(0); s.getCanvas().translate(o - size / 2, top); s.getCanvas().scale(size / 512, size / 512); t = open(os.path.join(D, 'icons/repo/delapouite/old-lantern.svg'), encoding='utf8').read().replace('<path d="M0 0h512v512H0z"/>', ''); d = skia.SVGDOM.MakeFromStream(skia.MemoryStream(t.encode())); d.setContainerSize(skia.Size(512, 512)); d.render(s.getCanvas()); l = s.toarray()[..., 3] / 255.
    c = mix(c, c * .12, np.clip(shadow(l, 0, 10, 14) * 1.1, 0, 1)[..., None] * (1 - l)[..., None]); c = mix(c, np.clip(brass(l, 16, 1.5, .6, .72, patina=.12, soft=2.5) + (g * .22)[..., None] * np.array([1, .8, .4]), 0, 1), l); fog = fbm(N, N, 90, 40) * ss(560, 860, y) * ss(ring - 82, ring - 90, r) * .4; c = mix(c, hexc(0xb9b49e), fog); rim = np.abs(edt(sq > .5) - 9); c = mix(c, brass(((rim < 7) & (sq > .5)) * 1., 5, 1.3, .6, .5), ss(7, 5, rim) * sq); save(name, c, sq, down=1024 // (1024 if name == 'appicon' else 256))
@art
def appicon(): icon('appicon', 456, 570, 212); icon('appiconSmall', 506, 800, 100)  # 应用图标：黄铜表圈里一盏雾中的提灯；小图标去掉刻度，灯放大
@art
def cursor():
    N = 96; p = skia.Path(); [p.lineTo(*q) if i else p.moveTo(*q) for i, q in enumerate(((8, 6), (8, 76), (27, 59), (40, 88), (53, 82), (40, 54), (66, 52)))]; p.close(); m = draw(N, N, lambda c: c.drawPath(p, P())); out = draw(N, N, lambda c: (c.drawPath(p, P(9)), c.drawPath(p, P()))); rgb = mix(np.zeros((N, N, 3)) + .05, brass(m, 7, 1.3, .4, .68), m); save('cursor', rgb, np.maximum(out, m), down=3)
@art
def bline():  # 居中的分隔线，中间菱形、两头渐隐
    H, W = 24, 840; y, x = yx(H, W); q = np.abs(x - W / 2) + np.abs(y - 11.5); l = ss(1.6, .6, np.abs(y - 11.5)) * (np.abs(x - W / 2) > 22); m = np.maximum(l, np.maximum(ss(10, 8.5, q) * ss(5, 6.5, q), ss(3.5, 2, q))); m = np.maximum(m, ss(5, 3.5, np.abs(np.abs(x - W / 2) - 26) + np.abs(y - 11.5))); save('bline', np.ones((H, W, 3)), m * ss(W / 2, W * .12, np.abs(x - W / 2)))
@art
def knob():  # 滑杆的旋钮
    N = 64; y, x = yx(N, N); r = np.hypot(x - 31.5, y - 31.5); m = ss(1, -1, r - 25); b = brass((m > .5) * 1., 12, 1.5, .6, .52, soft=2); dot = ss(1, -1, r - 6); b = mix(b, hexc(0x2a1a0a), dot * .85); rgb, a = over(np.zeros((N, N, 3)), shadow(m, 0, 3, 3) * .8, b, m); save('knob', rgb, a)
@art
def fades():
    y, x = yx(128, 8); save('fadeD', np.ones((128, 8, 3)), (1 - y / 127) ** 1.6)
for n, f in J.items():
    if not only or n in only or n.rstrip('_') in only: f()
