"""守灯人的提灯：黄铜船用风灯。原点是提手握点，灯焰由游戏放在 (0,0,-.2)。玻璃罩单独一个部件、一种材质。"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from parts import *
def glass_tex(out, n=512):
    """玻璃：带烟熏和水渍。u 绕一圈，v 从下到上"""
    v, u = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n), indexing='ij'); q = np.stack([np.cos(u * 2 * np.pi), np.sin(u * 2 * np.pi), v * 3], -1).reshape(-1, 3); f = lambda k, o: fbm(q * k, o).reshape(n, n); soot = np.clip(sstep(.55, 1.02, v + .16 * f(2, 3)) + .35 * sstep(.12, -.02, v + .06 * f(3, 2)), 0, 1); drip = np.clip(pnoise(q * [9, 9, .8]).reshape(n, n) - .30, 0, 1) * 1.2; sm = np.clip(f(1.6, 4) * .7 + .15, 0, 1); c = np.array([.40, .30, .17])[None, None] * (1 - soot[..., None] * .88) * (1 - drip[..., None] * .4) * (1 - .35 * sm[..., None]); r = np.clip(.10 + .30 * sm + .45 * soot + .15 * drip, .08, 1); save_dds(c, os.path.join(out, 'glass_c.dds'), srgb=True, linear=True); save_dds(np.stack([1 - soot * .3, r, 0 * r], -1), os.path.join(out, 'glass_m.dds')); g = -np.gradient(f(3.5, 3) * .8, axis=1) * 6, -np.gradient(f(3.5, 3) * .8, axis=0) * 6; save_dds(np.stack([.5 + np.clip(g[0], -.3, .3) * .5, .5 + np.clip(g[1], -.3, .3) * .5, np.ones((n, n))], -1), os.path.join(out, 'glass_n.dds'), normal=True); return dict(name='glass', c='glass_c.dds', n='glass_n.dds', m='glass_m.dds', rough=1, metal=0, alpha=.35)
def build(out, size, samples):
    os.makedirs(out, exist_ok=True); b = Bin(); br = brass(); br2 = brass('brass2', tint=(.37, .180, .075), rough=.46); fe = iron(); cu = copper(); wood = Mat('wood'); R = wood.obj(); g = wood.noise(wood.scale(R, (.12, 1, 1)), 420, 6, .65, .8); g2 = wood.noise(R, 60, 4, .6); pt = wood.geo('Pointiness'); c = wood.mix(g.step(.3, .7), (.045, .022, .012), (.16, .085, .042)); c = wood.mix(g2.step(.45, .7) * .5, c, (.05, .028, .016)); c = wood.mix(pt.step(.505, .55) * .6, c, (.23, .135, .07)); wood.done(c, (.46 + (g - .5) * .25).sat(), 0., g * .00035)
    X = lambda p=(0, 0, 0): at(p, (1, 0, 0), (0, 0, 1))
    # 木握把与提梁
    revs(b, [(.0050, -.0520), (.0098, -.0505), (.0108, -.0470), (.0106, -.0440), (.0116, -.0300), (.0121, 0), (.0116, .0300), (.0106, .0440), (.0108, .0470), (.0098, .0505), (.0050, .0520)], 16, wood.m, X(), nh=60)
    for s in (-1, 1):
        revs(b, [(.0030, -.004), (.0090, -.0038), (.0098, -.002), (.0092, .001), (.0055, .003), (.0040, .008), (.003, .0085)], 12, br, at((s * .053, 0, 0), (s, 0, 0)), nh=48)
        C = smooth_path([(s * .056, 0, 0), (s * .068, 0, -.001), (s * .0745, 0, -.030), (s * .0745, 0, -.100), (s * .0735, 0, -.1335)], 6, .014); b.add(tube(C, .0026, 6), tube(dense(C, 120), .0026, 18), None, fe)
        revs(b, [(0, -.0045), (.0058, -.004), (.0068, -.002), (.0068, .002), (.0058, .004), (0, .0045)], 10, br, at((s * .0735, 0, -.1355), (s, 0, 0)), nh=40)
        boxes(b, (.012, .010, .013), .0015, br2, Matrix.Translation((s * .0665, 0, -.137)))
    # 底座油壶
    def emb(P, N):
        r = np.hypot(P[:, 0], P[:, 1]); a = np.arctan2(P[:, 1], P[:, 0]); z = P[:, 2]; m = sstep(-.337, -.332, z) * sstep(-.296, -.300, z) * (r > .05); h = .0011 * m * np.clip(1.4 * np.cos(a * 16) , -.4, 1) * np.exp(-((z + .316) / .010) ** 2); h -= .0012 * np.clip(pnoise(np.stack([np.cos(a), np.sin(a), z * 22], 1) * 2.2 + 3) - .45, 0, 1); return P + N * h[:, None]
    revs(b, [(0, -.3520), (.046, -.3520), (.050, -.3560), (.0590, -.3560), (.0605, -.3545), (.0605, -.3490), (.0585, -.3465), (.0565, -.3440), (.0590, -.3380), (.0600, -.3300), (.0600, -.3020), (.0585, -.2950), (.0520, -.2880), (.0400, -.2840), (.0360, -.2830), (.0360, -.2790), (.0375, -.2780), (.0375, -.2735), (.0340, -.2720)], 28, br, nh=120, lv=2, sculpt=emb)
    revs(b, [(.0070, -.002), (.0085, .000), (.0085, .0065), (.0098, .0070), (.0098, .0110), (.0060, .0125), (0, .0128)], 10, br, at((.026, .034, -.2865), (.18, .24, 1)), nh=40)   # 注油口
    revs(b, [(.0024, -.004), (.0024, .019), (.0065, .0195), (.0078, .0208), (.0078, .0238), (.0065, .0250), (0, .0252)], 10, br, at((.030, .018, -.276), (.85, .50, .05)), nh=40)   # 调芯旋钮
    # 灯头：带孔的托圈和灯芯罩
    def perf(P, N):
        a = np.arctan2(P[:, 1], P[:, 0]); r = np.hypot(P[:, 0], P[:, 1]); z = P[:, 2]; u = (a * 14 / np.pi) % 1 - .5; m = (np.abs(z + .2645) < .004) & (r > .031); return P - N * (np.where(m, .0022, 0) * sstep(.34, .26, np.hypot(u, (z + .2645) / .0085)))[:, None]
    revs(b, [(.0340, -.2725), (.0365, -.2720), (.0372, -.2700), (.0372, -.2590), (.0365, -.2570), (.0400, -.2550), (.0405, -.2530), (.0395, -.2515), (.0345, -.2510)], 24, br2, nh=140, sculpt=perf)
    em = Mat('hot'); q = em.obj(); z = em.xyz(q)[2]; k = z.step(-.246, -.229); em.done(em.mix(k, (.22, .12, .05), (.05, .03, .02)), .55, .6, None, emit=em.mix(k, (.10, .030, .004), (1., .42, .08))); revs(b, [(.0350, -.2520), (.0300, -.2500), (.0220, -.2440), (.0130, -.2360), (.0090, -.2330), (.0085, -.2320), (.0070, -.2325), (0, -.2330)], 16, em.m, nh=48); boxes(b, (.0095, .0026, .012), .0005, em.m, Matrix.Translation((0, 0, -.2290)))
    # 护栏：四根竖条、两道圈
    prof = [(.0360, -.2560), (.0445, -.2450), (.0500, -.2250), (.0510, -.2020), (.0490, -.1800), (.0430, -.1620), (.0370, -.1540)]
    for i in range(4): a = math.pi / 4 + i * math.pi / 2; C = smooth_path([(r * math.cos(a), r * math.sin(a), z_) for r, z_ in prof], 3); b.add(tube(C, .0017, 5), tube(dense(C, 90), .0017, 16), None, br)
    for z_, r in ((-.2240, .0508), (-.1790, .0496)): a = np.linspace(0, 2 * np.pi, 49)[:-1]; T_ = lambda n, rr, m: rev([(rr * 0 + r + m * math.cos(t), z_ + m * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)], 28 if n < 8 else 90); b.add(T_(5, 0, .0017), T_(14, 0, .0017), None, br)
    # 两侧风管
    for s in (-1, 1): C = smooth_path([(s * .050, 0, -.3000), (s * .0655, 0, -.2950), (s * .0665, 0, -.2650), (s * .0665, 0, -.1500), (s * .0640, 0, -.1200), (s * .0420, 0, -.1120)], 6, .016); b.add(tube(C, .0062, 9), tube(dense(C, 200), .0062, 28), None, br2); [revs(b, [(.0060, -.004), (.0080, -.0035), (.0080, .0035), (.0060, .004)], 10, br, Matrix.Translation((s * .0665, 0, z_)), nh=36) for z_ in (-.268, -.158)]
    # 烟囱顶盖
    def vents(P, N):
        a = np.arctan2(P[:, 1], P[:, 0]); r = np.hypot(P[:, 0], P[:, 1]); z = P[:, 2]; u = (a * 10 / np.pi) % 1 - .5; m = (z > -.1325) & (z < -.1130) & (r > .026) & (r < .036); return P - N * (np.where(m, .0035, 0) * sstep(1.05, .85, np.maximum(np.abs(u) / .30, np.abs(z + .1228) / .0068)))[:, None]
    revs(b, [(.0330, -.1530), (.0410, -.1535), (.0425, -.1520), (.0425, -.1470), (.0405, -.1450), (.0340, -.1400), (.0330, -.1370), (.0330, -.1090), (.0345, -.1070), (.0500, -.1035), (.0520, -.1020), (.0520, -.0995), (.0495, -.0975), (.0400, -.0915), (.0290, -.0850), (.0250, -.0800), (.0245, -.0745), (.0265, -.0730), (.0265, -.0705), (.0220, -.0670), (.0120, -.0635), (.0070, -.0620), (0, -.0618)], 28, br, nh=150, sculpt=vents)
    T_ = at((0, 0, -.0540), (0, 1, 0)); b.add(rev([(.0085 + .0016 * math.cos(t), .0016 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 6)], 14), rev([(.0085 + .0016 * math.cos(t), .0016 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 15)], 60), T_, fe)
    for i in range(8): a = i * math.pi / 4 + .2; bolt(b, (.0408 * math.cos(a), .0408 * math.sin(a), -.1452), (0, 0, 1), .0020, fe, .0016, hexa=False)
    # 铭牌（朝玩家 +Y）
    def plq(P, N): e = np.maximum(np.abs(P[:, 0]) / .0190, np.abs(P[:, 1]) / .0085); a = np.arctan2(P[:, 1], P[:, 0]); r = np.hypot(P[:, 0], P[:, 1]); h = (P[:, 2] > 0) * (.0007 * (e > .86) + .0008 * ((r < .0052) & (np.cos(a * 8) > .1)) + .0010 * (r < .0026) + .0006 * ((np.abs(P[:, 1]) < .0011) & (np.abs(P[:, 0]) > .007) & (np.abs(P[:, 0]) < .0145))); return P + np.array([0, 0, 1.]) * h[:, None]
    boxes(b, (.0400, .0180, .0022), .0006, br2, at((0, .0597, -.3170), (0, 1, 0), (-1, 0, 0)), cuts=110, sculpt=plq)
    for x in (-.0165, .0165): bolt(b, (x, .0606, -.3170), (0, 1, 0), .0015, br, .0012, hexa=False)
    low = join(b.lo, 'lantern'); drop_uv(low); low.data.polygons.foreach_set('use_smooth', [True] * len(low.data.polygons)); clean_attrs(low); pack_uv(low); mt = bake(low, fuse(b.hi), out, 'lantern', size=size, samples=samples, extrude=.0025, ray=.006, margin=8, emit=True); mt['emissive'] = [x * 1.6 for x in mt['emissive']]
    gp = [(.0335, -.2520), (.0375, -.2470), (.0430, -.2330), (.0462, -.2150), (.0465, -.2010), (.0445, -.1840), (.0395, -.1650), (.0350, -.1540), (.0335, -.1500)]; gl = rev(gp, 28, 'glass'); U = gl.data.uv_layers['UVMap'].data; q = np.empty(len(gl.data.loops) * 2, np.float32); U.foreach_get('uv', q); q = q.reshape(-1, 2); q /= q.max(0); U.foreach_set('uv', q.reshape(-1)); gm = glass_tex(out); print('提灯', tris(low), '玻璃', tris(gl)); export(out, [('lantern', 0, [low]), ('glass', 1, [gl])], [mt, gm]); bpy.ops.wm.save_as_mainfile(filepath=WORK + 'tmp/wpn_lantern.blend')
if __name__ == '__main__': reset(3); q = 'fast' in sys.argv; build(os.path.join(sys.argv[sys.argv.index('--') + 1], 'wpn_lantern'), *((1024, 6) if q else (2048, 8)))
