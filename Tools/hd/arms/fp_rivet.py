"""铆工：厚重工业手套（背甲与指节黄铜片）+ 铆接黄铜护臂（铜管、螺栓、小压力表）+ 油布袖子。"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from parts import *; from pack import *
HERO = 'rivet'; LV = 4; LEA = ((.165, .086, .040), (.38, .235, .13)); CLOTH = ((.105, .083, .056), (.24, .19, .13))
def rrect(x, y, hx, hy, r): qx, qy = np.abs(x) - hx + r, np.abs(y) - hy + r; return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
def plates(h, R):
    """黄铜片：到边缘的距离（负在里面）和铆钉"""
    f, t, a, r, Js = finger_coords(h, R); x, y, z = R.T; n = len(R); d = np.full(n, .05); riv = np.full(n, .05); arc = np.radians(a) * np.clip(r, .006, .013)
    def put(sd, m, pts, u, v):
        nonlocal d, riv; sd = np.where(m, sd, .05); d = np.minimum(d, sd)
        for p, q in pts: riv = np.minimum(riv, np.where(m, np.hypot(u - p, v - q), .05))
    yy = y - .066; hw = .0265 + yy * .12; put(rrect(x - .001, yy, hw, .0265, .007), (z > -.004) & (f != 1), [(s * (.021 + v * .11) + .001, v) for s in (-1, 1) for v in (-.0205, 0, .0205)], x, yy)
    for k in range(2, 6):   # 拇指不加，试过像金指甲
        L = Js[k]; w = .0080 if k in (2, 3) else .0074 if k == 4 else .0064
        for lo, hi, g in (((.013, L[1] - .0055, 0), (L[1] + .0060, L[2] - .0025, 1)) if k > 1 else ((L[1] + .006, L[2] - .003, 0),)): c = (lo + hi) / 2; H_ = (hi - lo) / 2; put(rrect(arc, t - c, w - g * .0006, H_, .003), (f == k), [(0, H_ - .0032), (0, -H_ + .0032)] if g == 0 else [(0, 0)], arc, t - c)
    return d, riv
def shape2(h, R, fl, k):
    H, A = glove_shape(h, R, fl, k); d, riv = plates(h, R); m = sstep(.0005, -.0005, d); H = H * 1.35 - .0012 * np.exp(-(np.maximum(d, 0) / .0022) ** 2) * (d > 0); top = .0034 + .0007 * np.exp(-((d + .0016) / .0008) ** 2) + .00035 * fbm(R * 70, 2) - .0016 * np.clip(pnoise(R * 120 + 3) - .40, 0, 1) - .0005 * np.exp(-((d + .0042) / .0004) ** 2); H = H * (1 - m) + top * m; H += .0021 * np.sqrt(np.clip(1 - (riv / .0024) ** 2, 0, 1)) - .0004 * np.exp(-((riv - .0027) / .0004) ** 2) * m; A['pm'] = m; A['rib'] = np.where(d < .003, .05, A['rib']); A['sd'] = np.where(d < .001, .05, A['sd']); return H, A
def gmat():
    m = Mat('gaunt'); a = leather_n(m, *LEA, stitch=(.36, .27, .15), rough=.66); R = m.attr('rest', True); oil = (m.noise(R, 30, 5, .65).step(.50, .66)); c = m.mix(oil * .75, a[0], (.035, .026, .019)); r = a[1] - oil * .16; b = brass_n(m, R); k = m.attr('pm').step(.35, .65); return m.done(m.mix(k, c, b[0]), m.mf(k, r, b[1]), k * b[2], m.mf(k, a[3], b[3]))
def hands(out, size, samples):
    lo, hi = {}, {}; g = gmat(); br = brass()
    for s in 'rl':
        CFG[HERO][s]['split'] = 1; L, H_, top, h, n = pieces(HERO, s, -.070, shape2, .0030, g, LV, 9200); parts, M = buckle(top, h, s); put(lo, L); put(hi, H_)
        for b in parts: b.data.transform(M); hb = subdiv(copy(b), 1); hb.data.materials.append(br); hi[s].append(hb); lb = decimate(b, tris(b) * .45); smart(lb); set_weights(lb, np.ones((len(lb.data.vertices), 1)), [n[0]]); lo[s].append(lb)
    return finish_hands(HERO, lo, hi, out, size, samples, extrude=.005, ray=.012)
def left_angle(s=.09): M = to_blender(Rig().pose(stance(HERO))['LeftForeArm']); e = (np.linalg.inv(M) @ V(0, 0, 0, 1))[:3] * [-1, 1, 1]; d = e - (WR + V(s, 0, 0)); return math.atan2(d @ SIDE, d @ UP)
def sleeves(out, size, samples):
    a0, a1 = cam_angle(HERO), left_angle(); print('镜头角度 右', math.degrees(a0), '左', math.degrees(a1)); b = Bin(); br = brass(); fe = iron(); cu = copper(); T = at(WR, (1, 0, 0), UP); pt = lambda s, th, r: (r * math.cos(th), r * math.sin(th), s); rd = lambda th: (math.cos(th), math.sin(th), 0)
    R_ = lambda s: np.interp(s, [.041, .06, .10, .15, .19], [.0525, .053, .0555, .0585, .0615])
    prof = [(.0455, .066), (.0470, .036), (.0490, .0305), (.0520, .0295), (.0545, .0315), (.0550, .0345), (.0540, .0375), (.0525, .041), (.053, .060), (.0555, .100), (.0585, .150), (.0615, .190), (.0630, .1935), (.0655, .1955), (.0665, .1990), (.0655, .2025), (.0625, .2040), (.0590, .2020), (.0575, .186)]
    def beat(P, N):
        r = np.hypot(P[:, 0], P[:, 1]); a = np.arctan2(P[:, 1], P[:, 0]); s = P[:, 2]; q = np.stack([np.cos(a) * 1.0, np.sin(a) * 1.0, s * 18], 1); mid = sstep(.042, .046, s) * sstep(.190, .186, s) * (r > .0515); h = .0004 * fbm(q * 3.2, 2) - .0016 * np.clip(pnoise(q * 1.9 + 6) - .42, 0, 1); d = (a - (a1 + 2.3) + np.pi) % (2 * np.pi) - np.pi; h += mid * .0010 * (d > 0) * (d < 2.2); eng = sum(np.exp(-((s - c) / .0005) ** 2) for c in (.0495, .0520, .1795, .1820)); h -= mid * .0008 * eng; w = (s - .1160) / .017; ph = (a * 9) % (2 * np.pi); h -= mid * .0007 * np.exp(-((np.abs(w) - .55 - .35 * np.abs(np.sin(a * 6))) / .05) ** 2) * (np.abs(w) < 1.05); return P + N * h[:, None]
    revs(b, prof, 26, br, T, nh=150, lv=1, sculpt=beat); 
    for s, k in ((.068, 1), (.168, 1)):   # 两道铁箍
        r = float(R_(s)); revs(b, [(r - .001, s - .0065), (r + .0024, s - .0062), (r + .0028, s + .0062), (r - .001, s + .0065)], 26, fe, T, nh=96, lv=1)
        for i in range(12): th = i * math.pi / 6 + .2; bolt(b, T @ Vector(pt(s, th, r + .0022)), T.to_3x3() @ Vector(rd(th)), .0032, br, .0022, hexa=False)
    ad = lambda th, r, s: T @ at(pt(s, th, r), rd(th), (0, 0, 1))
    for th in (a1 - .95, a1 + 1.0, a1 + 2.6): boxes(b, (.092, .0105, .0040), .0010, fe, ad(th, float(R_(.118)) + .0006, .118) @ Matrix.Rotation(-.055, 4, 'Y'), cuts=16); [bolt(b, T @ Vector(pt(s, th, float(R_(s)) + .0028)), T.to_3x3() @ Vector(rd(th)), .0030, br, .0022, hexa=False) for s in (.080, .099, .137, .156)]
    # 两根铜管沿护臂走，端头有接头
    for j, th in enumerate((a1 - .42, a1 - .60)):
        P = [pt(s, th + w, float(R_(s)) + r) for s, w, r in ((.047, 0, -.002), (.047, 0, .0085), (.060, 0, .0085), (.110, 0, .0085), (.150, .0, .0085), (.186, 0, .0085), (.186, 0, -.002))]; C = smooth_path(P, 6, .009); C = (np.c_[C, np.ones(len(C))] @ np.array(T).T)[:, :3]; b.add(tube(C, .0040, 7), tube(dense(C, 220), .0040, 24), None, cu)
        for s in (.047, .186): revs(b, [(.0040, -.001), (.0068, -.001), (.0072, .0004), (.0072, .0040), (.0066, .0050), (.0040, .0050)], 6, br, ad(th, float(R_(s)), s), nh=6, lv=1, w=.0004)
        for s in (.090, .142): revs(b, [(.0042, -.003), (.0058, -.0026), (.0058, .0026), (.0042, .003)], 8, fe, T @ at(pt(s, th, float(R_(s)) + .0085), (0, 0, 1)), nh=20, lv=1)
    # 小压力表，左臂正对镜头
    D_ = ad(a1 + .28, float(R_(.112)) - .001, .112) @ Matrix.Rotation(math.pi, 4, 'Z'); revs(b, [(.0232, -.004), (.0232, .0012), (.0222, .0022), (.0165, .0026), (.0155, .0055), (.0155, .010), (.0172, .0110), (.0178, .0130), (.0168, .0148), (.0148, .0148), (.0144, .0135)], 20, br, D_, nh=60); dial(b, D_ @ Matrix.Translation((0, 0, .0136)), .0147, 20)
    for i in range(6): th = i * math.pi / 3; bolt(b, D_ @ Vector((.0195 * math.cos(th), .0195 * math.sin(th), .001)), D_.to_3x3() @ Vector((0, 0, 1)), .0026, fe)
    # 护臂口里的皱褶皮衬：把空腔封死
    def pleats(P, N): r = np.hypot(P[:, 0], P[:, 1]); a = np.arctan2(P[:, 1], P[:, 0]); return P + N * (.0016 * np.cos(a * 22 + 3 * pnoise(P * 40)) * sstep(.006, .022, r) - .0022 * np.exp(-((r - .0405) / .0014) ** 2))[:, None]
    revs(b, [(0, .0390), (.016, .0395), (.030, .0420), (.041, .0470), (.0478, .0560)], 24, dark('liner', (.085, .052, .032), .72), T, nh=176, lv=1, sculpt=pleats)
    metal = join(b.lo, 'metal'); w = V(0, 0, 0); sel = None
    # 袖子
    P, R, nu, nv = simulate(HERO, lambda s: .0545 + .014 * sstep(.17, .26, s), lambda s: .046 + .006 * max(0, min(1, s / .3)), s0=.182, s1=.38, slack=1.28, bend=18, tens=80, grav=.15, seed=5, nv=110); hi = cloth_high(P, R, nu, nv, 'cloth'); seam(hi, a0 + 1.6); hi.data.materials.append(hide('canvas', *CLOTH, (.05, .04, .03), tex='Fabric031/Fabric031_2K-JPG_Displacement.jpg', k=9., rough=.82, amp=.00035, lines=[('sd', .003, 's'), ('sd', -.003, 's')])); d = getattr_(hi, 'sd'); setv(hi, verts(hi) - normals(hi) * (.0012 * np.exp(-(d / .0009) ** 2))[:, None])
    rows = np.unique(np.r_[np.arange(0, nv, 6), nv - 1]); lo, cu_, cv = cloth_low(P, R, nu, nv, 4, rows, 'sleeve'); sv = R.reshape(nv, nu, 3)[rows, 0, 2]; tube_uv(lo, cu_, cv, (0, 1), (sv - sv[0]) / (sv[-1] - sv[0]) * .26 + .003)
    # 金属件排进上面的区域
    drop_uv(metal); metal.data.polygons.foreach_set('use_smooth', [True] * len(metal.data.polygons)); clean_attrs(metal); pack_uv(metal); u = np.empty(len(metal.data.loops) * 2, np.float32); L = metal.data.uv_layers['UVMap'].data; L.foreach_get('uv', u); u = u.reshape(-1, 2); k = min(1 / u[:, 0].max(), .725 / u[:, 1].max()); print('金属 UV 范围', u.max(0), '缩放', k); u = u * [1, .725 / max(.725, u[:, 1].max())] + [0, .27]; L.foreach_set('uv', u.reshape(-1).astype(np.float32))
    low = join([lo, metal], 'sleeve'); m = finish_sleeve(low, [hi, *b.hi], out, size, samples, extrude=.0035, ray=.009); sleeve_weights(low, (.215, .33)); return low, m
def run(fn_h, fn_s, id_):
    out = os.path.join(sys.argv[sys.argv.index('--') + 1], id_); reset(3); q = 'fast' in sys.argv; sz, sp = (1024, 6) if q else (2048, 8); keep = lambda *k: [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in (*k, *ALT)]; lh, mh = fn_h(out, sz, sp); keep(lh); ls, ms = fn_s(out, sz, sp); keep(lh, ls); ll = mirror_arm(ls); s = join([ls, ll], 'sleeves'); return out, lh, mh, s, ms
if __name__ == '__main__':
    if 'fast' in sys.argv: LV = 3
    out, lh, mh, s, ms = run(hands, sleeves, 'fp_rivet'); ship(out, os.path.basename(out), lh, mh, s, ms)
