"""露出来的皮肤：筋、血管、指节皱纹、指甲；抄录者的发光刺青；守灯人的露指手套。"""
from glove import *
SKIN = WORK + 'dl/mh/skins/'
def veins(h):
    """手背静脉的走向（静止坐标 xy，米）"""
    m = {i: h.head[f'finger{i}-1'] for i in (2, 3, 4, 5)}; g = lambda i, j, t=.5: (m[i] * (1 - t) + m[j] * t)[:2]
    A, B, C = g(2, 3), g(3, 4), g(4, 5); return [[A, A * [.9, .86], V(-.012, .072), V(-.016, .050), V(-.020, .022), V(-.022, -.02), V(-.016, -.07)], [B, B * [1, .84], V(.006, .074), V(-.002, .056), V(-.014, .052)], [C, C * [1, .86], V(.016, .064), V(.010, .046), V(.012, .018), V(.006, -.02), V(.012, -.07)], [V(.006, .074), V(.016, .064)], [V(.010, .046), V(-.002, .056)], [V(.012, .018), V(-.004, .006), V(-.021, .004)]]
def poly_dist(P, L, amp=.0016):
    q = P + amp * np.stack([pnoise(np.c_[P * 60, np.full(len(P), 1.)]), pnoise(np.c_[P * 60, np.full(len(P), 7.)])], 1); return np.min([np.min([seg2(q, np.array(a), np.array(b))[0] for a, b in zip(l, l[1:])], 0) for l in L], 0)
def skin_shape(thin=1., glove=None):
    """thin：干瘦程度；glove=(指套止于近指间关节前多少米) 时，手掌部分变成针织手套"""
    def fn(h, R, fl, k):
        f, t, a, r, Js = finger_coords(h, R); n = len(R); x, y, z = R.T; H = np.zeros(n); A = {}; back = sstep(-.006, .004, z); hand = (f <= 1) | (t < .004); th = np.radians(a); cs = np.cos(th); ds = sstep(-.2, .5, cs)
        ten = np.full(n, .05)   # 伸肌腱：腕背放射到各掌指关节
        for i in (2, 3, 4, 5): d, s = seg2(R[:, :2], h.head[f'finger{i}-1'][:2], V(.004 + (i - 3.5) * .0055, .012)); ten = np.minimum(ten, d)
        kn = np.min([np.linalg.norm(R[:, :2] - h.head[f'finger{i}-1'][:2], axis=1) for i in (2, 3, 4, 5)], 0); w = back * sstep(.0, .02, y) * sstep(.122, .100, y); H += w * thin * (.0016 * np.exp(-(ten / .0024) ** 2) * sstep(.004, .02, kn) - .0011 * (1 - np.exp(-(ten / .0050) ** 2)) * np.exp(-((y - .082) / .030) ** 2)); H += back * thin * .0016 * np.exp(-(kn / .0075) ** 2)
        vd = poly_dist(R[:, :2], veins(h)); H += back * thin * .00095 * np.exp(-(vd / .0015) ** 2) * (.6 + .4 * pnoise(R * 50)); A['vein'] = back * np.exp(-(vd / .0022) ** 2)
        wr = np.zeros(n)
        for q in range(1, 6):
            m = (f == q); L = Js[q]
            for j in range(3):
                c = L[j]; g = np.exp(-((t - c) / (.0068 if j else .0085)) ** 2) * m; warp = pnoise(R * 160 + q * 3 + j) * .55; bend = min(1, (fl.get(q, (10, 20, 10))[j] if q > 1 else 15) / 70)
                if j: H += ds * thin * .0011 * np.exp(-((t - c) / .0060) ** 2) * m * np.exp(-(a / 62) ** 2)   # 骨节粗
                line = np.clip(1 - np.abs(((t - c) * 1000 / 1.35 + warp + np.abs(th) * .35) % 1 - .5) * 3.2, 0, 1); d_ = g * ds * (1 - .55 * bend) * (.00042 if j else .00016) * line * np.exp(-(a / 75) ** 2); H -= d_; wr += d_ / .0004
                p_ = np.exp(-(((t - c) + .0006 * np.sin(th * 3) + .0008 * pnoise(R * 140)) / .0008) ** 2) + .6 * np.exp(-(((t - c - .0024)) / .0007) ** 2); d_ = m * (1 - ds) * .00042 * (p_ if j else np.exp(-((t - L[1] * .52) / .0010) ** 2) * 1.2); H -= d_; wr += d_ / .0006
            if q > 1: H -= m * thin * .0009 * (np.exp(-((t - (L[0] + L[1]) * .55) / .009) ** 2) + .8 * np.exp(-((t - (L[1] + L[2]) * .5) / .006) ** 2))   # 指节之间瘦下去
        for P_ in ([(-.030, .098), (-.012, .086), (.012, .086), (.036, .096)], [(-.036, .088), (-.014, .076), (.010, .064), (.034, .056)], [(-.036, .086), (-.020, .066), (-.012, .046), (-.010, .024)]): d = poly_dist(R[:, :2], [[V(*p) for p in P_]]); e = sstep(-.004, -.010, z) * (f <= 1) * sstep(.02, .0, t * (f == 1)) * np.exp(-(d / .0011) ** 2) * (.6 + .4 * pnoise(R * 55)); H -= .0006 * e; wr += e * .6
        for c in (-.002, .003): e = np.exp(-((y - c + .0012 * np.sin(x * 90)) / .0008) ** 2) * (z < .004); H -= .0008 * e; wr += e * .8
        cr = ridge(np.c_[x * 70, y * 260, z * 70] + pnoise(R * 45)[:, None] * .8, 2); H -= back * hand * thin * .00022 * np.clip(cr - .25, 0, 1); A['wr'] = np.clip(wr, 0, 1.5)
        nail = np.zeros(n)
        for q in range(1, 6): L = Js[q]; w_ = .0056 if q in (2, 3, 4) else .0046 if q == 5 else .0072; t0 = L[2] + (L[3] - L[2]) * (.40 if q > 1 else .42); t1 = L[3] + .0006; m = (f == q) & (np.abs(a) < 88); arc = th * np.clip(r, .003, .0085); u = (t - (t0 + t1) / 2) / ((t1 - t0) / 2); v = arc / w_; e = np.abs(u) ** 3.2 + np.abs(v) ** 3.2; nail = np.where(m, np.maximum(nail, sstep(1.10, .92, e)), nail); H += np.where(m, -.00045 * np.exp(-((e - 1.25) / .22) ** 2) + .00028 * sstep(1.05, .85, e), 0)
        A['nail'] = nail; A['tipx'] = np.max([np.where(f == q, sstep(Js[q][1], Js[q][3], t), 0) for q in range(1, 6)], 0); A['kn'] = np.clip(back * np.exp(-(kn / .010) ** 2) + sum((f == q) * ds * np.exp(-((t - Js[q][1]) / .008) ** 2) for q in range(1, 6)), 0, 1); A['bk'] = back
        if glove is not None:
            e = np.full(n, .03)   # 到手套边缘的距离：正在里面
            for q in range(1, 6): m = f == q; e = np.where(m, np.minimum(e, (Js[q][1] - glove if q > 1 else Js[q][1] - .002) - t + .0012 * pnoise(R * 120)), e)
            e = np.minimum(e, y + .075); m = sstep(-.0003, .0004, e); soft = .0024 + .0011 * np.exp(-((e - .0022) / .0018) ** 2) + .0007 * fbm(R * 60, 2) + .0006 * np.exp(-(kn / .010) ** 2) * back; fold = -.0011 * np.clip(ridge(np.c_[x * 40, y * 90, z * 40] + pnoise(R * 30)[:, None] * .7, 2) - .30, 0, 1); H = H * (1 - m) * 1. - .0008 * np.exp(-(np.minimum(e, 0) / .0020) ** 2) * (1 - m) + m * (soft + fold); A['gm'] = m; A['ge'] = e; ang = np.where(f == 0, x / .0095, th); A['ga'] = ang * np.where(f == 0, .0095, .0095); A['gt'] = np.where(f == 0, y, y)
        return H, A
    return fn
def skin_n(m, tex, tone, red, vein, dark, nail, vk=.35, age=0., rough=.52):
    """tone 是目标肤色（线性），贴图只取它的明暗和色差"""
    R = m.attr('rest', True); c0 = m.uvimg(SKIN + tex, 'mh'); q = m.rgb(c0); lum = q[0] * .35 + q[1] * .5 + q[2] * .15; big = m.noise(R, 45, 5, .6); mid = m.noise(R, 260, 4, .6); pore = m.voro(R, 1500); cell = m.voro(m.scale(R, (1, .55, 1)), 900, 'DISTANCE_TO_EDGE'); wr = m.attr('wr'); ve = m.attr('vein'); na = m.attr('nail'); tip = m.attr('tipx'); kn = m.attr('kn'); cav = m.geo('Pointiness').step(.495, .44)
    c = m.mix(((lum - .50) * 1.5 + .5).sat(), tuple(x * .62 for x in tone), tuple(x * 1.22 for x in tone)); c = m.mix(big.step(.35, .7) * .35, c, red); c = m.mix((kn * .65 + tip * .5).sat() * mid.step(.2, .6), c, red); c = m.mix(ve * vk, c, vein); c = m.mix((wr * .65 + cav * .45).sat(), c, dark)
    if age: sp = m.noise(R, 160, 3, .6).step(.60, .68) * m.attr('bk'); c = m.mix(sp * age, c, tuple(x * .42 for x in tone)); dirt = big.step(.45, .7) * mid.step(.4, .65); c = m.mix(dirt * age * .45, c, (.05, .035, .025))
    ed = (na * (1 - na) * 4).sat(); c = m.mix(na, c, nail); c = m.mix(ed * .75, c, dark); r = (rough + (mid - .5) * .2 + wr * .12 - na * .22 - tip * .04).sat(); ht = cell.step(.0, .22) * .00007 - pore * .00002 + mid * .00008 - na * cell.step(.0, .22) * .00006 + m.noise(m.scale(R, (1, .12, 1)), 1400, 2) * na * .00003; return c, r, 0., ht
