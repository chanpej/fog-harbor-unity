"""邪教徒 mon_cult：粗麻长袍、高尖兜帽、缝合的麻布面罩、枯手、麻绳骨饰、胸前缝着的符号"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from fish import *; from prop import *; from brute import smooth_k
RED = (.21, .028, .020)
class Cult(Fish):
    """只借用鱼人的手，其余自己做：s.S 是皮肤，s.R 是袍子"""
    def torso(s): pass
    def leg(s): pass
    def head(s): s.eyes = []; s.mark = {}
    def arm(s): S = s.S; S.limb((.52, .057, 1.479), (.69, .056, 1.476), .021, .0155, .01); S.tube([(.55, .073, 1.481, .007), (.68, .071, 1.483, .0075)], .008, n=5); [S.tube([(.58, y, 1.491, .003), (.68, y, 1.493, .003), (.76, y + (y - .056) * 1.4, 1.4925, .0028)], .004) for y in (.046, .056, .066)]
    def foot(s):   # 腐烂的旧靴
        S = s.S; S.tube([(.1, .035, .34, .043), (.1, .036, .2, .041), (.1, .035, .1, .040)], .02); S.tube([(.101, .045, .045, .038), (.108, -.03, .042, .036), (.118, -.11, .036, .038), (.126, -.165, .030, .029)], .025, flat=((0, 0, 1), 1.15)); S.tube([(.1, .078, .012, .013), (.105, -.02, .010, .012), (.12, -.13, .010, .015), (.128, -.19, .010, .010)], .004, flat=((0, 0, 1), .9)); S.custom(lambda P: P[..., 2] - .002, .004, '-')
def build():
    s = Cult(seed=5, ref='cult', claw=.62, arm=.8); r = s.r; R = s.R = Sculpt(); f_ = lambda a, k, sd: fbm(np.stack([np.cos(a) * k * .33, np.sin(a) * k * .33, np.full(a.shape, sd * 3.7, F)], -1).reshape(-1, 3).astype(F), 1, 2, sd).reshape(a.shape) * 1.6
    # 下摆：腰部收紧，往下张开成深褶
    def prof(a, z):
        d = np.clip(1.09 - z, 0, 1.1); rx = .150 + .055 * sm(0, .12, d) + d * .118; ry = .118 + .035 * sm(0, .12, d) + d * .145; w = f_(a, 2.4, 4); fold = np.sin(a * 8 + 2.4 * w + d * .9) + .45 * np.sin(a * 17 + 3 * w - d * 2); return rx, ry, fold * (.004 + .040 * np.clip(d, 0, 1) ** .8), .022 + d * .055
    def skirt_(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; d = np.clip(1.09 - z, 0, 1.1); cy = .022 + d * .05; a = np.arctan2(x, -(y - cy)); rx, ry, fo, _ = prof(a, z); rad = 1 / np.sqrt((np.sin(a) / rx) ** 2 + (np.cos(a) / ry) ** 2) + fo; rho = np.hypot(x, y - cy); hem = .045 + .035 * f_(a, 4, 6) + .022 * f_(a, 15, 7) + .02 * np.cos(a); o = np.maximum.reduce([(rho - rad) * .8, z - 1.10, (hem - z) * .7]); return np.maximum(o, -np.maximum(rho - rad + .021, z - .58) * .8).astype(F)
    R.custom(skirt_, .02); R.P[-1] = (*R.P[-1][:3], (V3((-.42, -.36, -.02)), V3((.42, .5, 1.13))))
    R.ball((0, .028, 1.13), (.166, .118, .12), .03, False); R.ball((0, .034, 1.33), (.172, .112, .20), .05, False); R.ball((.09, .035, 1.43), (.11, .10, .10), .04); R.tube([(.0, -.075, 1.15, .035), (.0, -.078, 1.22, .03)], .03, False)   # 腰上堆叠的布
    # 喇叭袖
    R.tube([(.10, .05, 1.465, .098), (.22, .055, 1.470, .088), (.34, .058, 1.462, .074), (.46, .060, 1.452, .078), (.58, .062, 1.436, .096), (.685, .064, 1.418, .118)], .05, n=19, flat=((0, 1, 0), 1.18)); R.custom(lambda P: .672 + .018 * noise(P.reshape(-1, 3), 22, 3).reshape(P.shape[:-1]) + (P[..., 2] - 1.43) * .12 - np.abs(P[..., 0]), .006, '-') if False else None
    R.tube([(.50, .060, 1.458, .036), (.60, .062, 1.438, .080), (.72, .064, 1.418, .116)], .006, True, '-', n=9, flat=((0, 1, 0), 1.18)); R.custom(lambda P: .680 + .020 * noise(P.reshape(-1, 3), 26, 3).reshape(P.shape[:-1]) - np.abs(P[..., 0]), .005, '-')
    # 短披肩（兜帽的领）
    def cape(P):
        x, y, z = P[..., 0], P[..., 1] - .035, P[..., 2]; a = np.arctan2(x, -y); lo = np.maximum(1.45 - z, 0); q = np.sqrt((x / (.243 + .16 * lo)) ** 2 + (y / (np.where(y < 0, .150, .172) + .22 * lo)) ** 2 + (np.maximum(z - 1.45, 0) / .135) ** 2); w = f_(a, 2.6, 14); fo = (.010 * np.sin(a * 9 + 2.5 * w) + .005 * np.sin(a * 21 + 4 * w)) * sm(1.56, 1.42, z) * (1 - .75 * np.exp(-(a / .75) ** 2)); hem = 1.350 + .020 * f_(a, 3, 15) + .014 * f_(a, 13, 16) + .05 * np.cos(a) ** 2 * 0 - .055 * np.exp(-(a / .5) ** 2); d = (q - 1) * .165 - fo; return np.maximum(np.maximum(d, -(d + .017)), (hem - z) * .8).astype(F)
    R.custom(cape, .006); R.P[-1] = (*R.P[-1][:3], (V3((-.30, -.22, 1.28)), V3((.30, .28, 1.62))))
    # 高尖兜帽：帽檐前伸，尖端后仰打折
    R.ball((0, .045, 1.655), (.130, .150, .150), .03, False); R.tube([(0, .035, 1.72, .118), (0, .045, 1.80, .088), (0, .060, 1.88, .055), (0, .085, 1.96, .028), (0, .120, 2.02, .011)], .04, False, n=17); R.tube([(0, .05, 1.53, .125), (0, .045, 1.58, .118)], .03, False)
    rim = [(math.cos(a) * .088 * (1 - .12 * math.sin(a)), -.106 + .078 * max(0, math.sin(a)) ** 1.8 + .020 * max(0, -math.sin(a)), 1.665 + math.sin(a) * (.128 if math.sin(a) > 0 else .112), .0105) for a in np.linspace(0, 2 * np.pi, 25)]; R.tube([(x, y + .022, z, .020) for x, y, z, _ in rim], .045, False, n=49); R.tube(rim, .016, False, n=49); R.ball((0, -.075, 1.662), (.074, .155, .108), .008, False, '-', (.05, 0, 0))
    s.rim = Sculpt().tube(rim, .001, False, n=49); s.hole = Sculpt().ball((0, -.075, 1.662), (.074, .155, .108), .001, False, '+', (.05, 0, 0))
    # 兜帽里的头：麻布面罩，凹陷的眼窝里两点暗橙光
    M = s.M = Sculpt(); M.ball((0, .028, 1.695), (.066, .085, .082), .02, False); M.ball((0, -.012, 1.63), (.045, .060, .062), .03, False); M.tube([(0, -.062, 1.70, .010), (0, -.066, 1.672, .011), (0, -.060, 1.655, .010)], .014, False); M.tube([(.012, -.060, 1.725, .010), (.034, -.050, 1.728, .011), (.055, -.025, 1.715, .010)], .012); M.ball((.045, -.030, 1.665), (.018, .022, .014), .012); M.ball((.027, -.064, 1.702), (.0165, .022, .013), .006, True, '-'); M.ball((0, -.075, 1.615), (.026, .02, .0045), .004, False, '-')
    s.eyeC = [V3((sx * .027, -.046, 1.702)) for sx in (1, -1)]; return s
def burlap(P):
    """逐像素的粗麻织纹：经纬线上下交错，线有粗细节疤"""
    ax = np.abs(P[:, 0]); y, z = P[:, 1], P[:, 2]; sl = (ax > .24) & (z > 1.27); th = np.arctan2(P[:, 0], -(y - .04)); u = np.where(sl, np.arctan2(z - 1.45, y - .06) * .095, th * np.where(z < 1.09, .155 + (1.09 - z) * .125, .155)); v = np.where(sl, ax, z); p = .0058; q = np.stack([u, v, sl * 3.], -1).astype(F); u = u + .0011 * noise(q, 45, 5); v = v + .0011 * noise(q, 45, 6); a, b = np.sin(u * 2 * np.pi / p), np.sin(v * 2 * np.pi / p); s1 = noise(np.stack([u * 170, v * 14, sl], -1), 1, 7); s2 = noise(np.stack([u * 14, v * 170, sl], -1), 1, 8); return (.55 * a * b + .30 * (np.abs(a) * (1 + s1) + np.abs(b) * (1 + s2)) - .35 + .35 * (s1 + s2) + .15 * noise(q, 900, 9)).astype(F)
def cloth(s, g):
    """布：皱褶、织纹、补丁、缝线、泥、胸前的符号"""
    V, N = g.V, g.normals(); ax = np.abs(V[:, 0]); y, z = V[:, 1], V[:, 2]; sl = sm(.20, .28, ax) * (z > 1.28); hood = sm(1.56, 1.62, z) * (1 - sl); sk = sm(1.10, 1.02, z); th = np.arctan2(V[:, 0], -(y - .04))
    # 坐标 (u,v)：u 沿纬向，v 沿经向，单位米
    u = np.where(sl > .5, np.arctan2(z - 1.45, y - .06) * .095, th * (.17 + .13 * sk)); v = np.where(sl > .5, ax, z); q = np.stack([u, v, sl * 3], -1).astype(F)
    lng = np.where(sl[:, None] > .5, V * V3((2.4, 1, 1)), V * V3((1, 1, .38))); W = warp(lng, 9, .03, 3); r1 = 1 - np.abs(fbm(W, 13, 3, 21)); r2 = 1 - np.abs(fbm(W, 31, 3, 22)); cr = sm(.72, 1, r1) * .0052 + sm(.75, 1, r2) * .0020; torso = (1 - sk) * (1 - hood) * (1 - sl)
    el = np.exp(-((ax - .44) / .07) ** 2) * sl; comp = np.sin(ax * 2 * np.pi / .034 + 9 * fbm(V, 10, 3, 25)) * el * .0030; gat = np.exp(-((z - 1.09) / .055) ** 2) * (1 - sl) * np.sin(th * 34 + 5 * fbm(V, 9, 2, 26)) * .0034; hf = hood * np.sin(z * 2 * np.pi / .085 + V[:, 0] * 22 + 11 * fbm(V, 7, 3, 27)) * sm(1.78, 1.90, z) * .0030
    h = cr + comp + gat + hf + fbm(V, 7, 3, 28) * .006 * (1 - .5 * hood) + fbm(V, 60, 3, 29) * .0006; h *= 1 - .8 * sm(.012, .0, s.rim.at(V))
    # 补丁：几块方布，四周粗针脚
    pat = np.zeros(len(V), F); st = np.zeros(len(V), F)
    for k, (a, zz, w, hh, rot) in enumerate(((.75, .72, .075, .085, .2), (-1.1, .42, .09, .075, -.25), (2.4, .85, .085, .10, .1), (-2.3, .55, .10, .09, .3), (1.5, .30, .08, .07, -.1), (-.45, .95, .05, .06, .15))):
        du = (np.arctan2(np.sin(th - a), np.cos(th - a))) * .24; dv = z - zz; c_, s_ = math.cos(rot), math.sin(rot); p, q_ = (du * c_ + dv * s_) / w, (dv * c_ - du * s_) / hh; b = np.maximum(np.abs(p), np.abs(q_)) + .06 * noise(V, 40, k); i = sm(1.03, .97, b) * (1 - sl) * (z < 1.05); pat = np.maximum(pat, i * (k + 1)); along = np.where(np.abs(p) > np.abs(q_), dv, du); st = np.maximum(st, np.exp(-((b - .90) / .055) ** 2) * (np.sin(along * 2 * np.pi / .013) > .1) * (i > 0))
    h += (pat > .3) * .0016 + st * .0016 - .0012 * np.exp(-((ax - .012) / .003) ** 2) * hood * (y > .02)
    seam = np.exp(-(np.abs(ax - .215) / .0035) ** 2) * (z > 1.36) * (1 - hood); stitch = seam * (np.sin(th * 60 + z * 500 + y * 500) > 0); h += -.0022 * seam + .0030 * stitch
    # 胸前符号：歪曲的枝状印，中间一只眼，用粗红线缝上去
    X, Y_ = V[:, 0] / 1.0, z - 1.420; front = (y < 0) * (z < 1.56) * (1 - sl) * sm(.13, .11, ax); T = []
    for a0 in range(3): a = a0 * 2.0944 + .52; t = np.linspace(0, 1, 9); rr = .020 + .052 * t; aa = a + 1.35 * t ** 1.4; T.append(np.stack([np.cos(aa) * rr, np.sin(aa) * rr * 1.08], 1)); e = T[-1][-1]; T.append(np.stack([e, e * .84 + .017 * V3((math.cos(aa[-1] - 1.7), math.sin(aa[-1] - 1.7)))]))
    t = np.linspace(0, 2 * np.pi, 21); T.append(np.stack([.019 * np.cos(t), .0125 * np.sin(t) * (1 + .0 * t)], 1)); T.append(np.stack([.0045 * np.cos(t), .0050 * np.sin(t)], 1)); T.append(np.stack([.083 * np.cos(t), .083 * np.sin(t)], 1)); dd = np.full(len(V), 9., F); al = np.zeros(len(V), F); L = 0; Q = np.stack([X + .003 * noise(V, 35, 5), Y_ + .003 * noise(V, 35, 6)], -1)
    ii = np.nonzero(front * (np.abs(Q).max(1) < .11))[0]
    for c in T:
        for a, b in zip(c[:-1], c[1:]): ab = b - a; tt = np.clip((Q[ii] - a) @ ab / (ab @ ab), 0, 1); d = np.linalg.norm(Q[ii] - a - tt[:, None] * ab, axis=1); m = d < dd[ii]; al[ii] = np.where(m, L + tt * np.linalg.norm(ab), al[ii]); dd[ii] = np.minimum(dd[ii], d); L += float(np.linalg.norm(ab))
    thr = sm(.0046, .0028, dd); tw = .5 + .5 * np.sin(al * 2 * np.pi / .0058 + dd * 700); h += thr * (.0022 + .0014 * tw) - .0014 * np.exp(-((dd - .006) / .003) ** 2) * (dd < 1)
    s_rag = (.016 * f1(V, 5)); hemd = np.where(sl > .5, sm(.60, .67, ax), sm(.30, .06, z + s_rag)); wv = np.sin(u * 2 * np.pi / .0046) * np.sin(v * 2 * np.pi / .0046); g.push(h); cv = g.curv(4, 1); wide = g.curv(26, 3)
    n1 = fbm(V, 4.5, 4, 41); n2 = fbm(V, 17, 4, 42); C = mix((.158, .122, .080), (.098, .080, .058), sm(-.2, .45, n1)); C = mix(C, (.225, .185, .130), sm(.1, .5, n2) * .45)
    for k, c in enumerate(((.12, .105, .085), (.17, .115, .06), (.075, .070, .060), (.16, .14, .105), (.125, .075, .05), (.10, .095, .07))): C = mix(C, c, (np.abs(pat - k - 1) < .5) * .85)
    warpn = noise(np.stack([u * 1.0, v * .02, sl], -1), 420, 7) + noise(np.stack([u * .02, v, sl], -1), 420, 8); C = C * (1 + .16 * warpn)[:, None]; mud = np.where(sl > .5, .55 * hemd, sm(.42, .05, z + .16 * n2 + .10 * n1)); C = mix(C, (.062, .050, .036), mud * .85); stain = sm(.22, .5, fbm(V * V3((1, 1, .4)), 6, 4, 44)); C = mix(C, (.075, .055, .035), stain * .6); blood = sm(.15, .5, fbm(V * V3((1, 1, .3)), 9, 4, 46) + .25 * np.exp(-((z - 1.25) / .16) ** 2) * front - .1); C = mix(C, (.10, .022, .014), blood * .65)
    C = C * (1 + .45 * np.clip(cv, -1, .8) + .25 * np.clip(wide, -1, 1))[:, None]; C = mix(C, V3(RED) * 1., thr); C = C * np.where(thr > .3, .6 + .6 * tw, 1)[:, None]; C = mix(C, (.045, .035, .025), np.maximum(st, stitch * .8) * .85); ins = sm(.002, -.004, s.hole.at(V)) + (ax > .5) * (ax < .69) * sm(.0, .3, -(N * unit(np.stack([V[:, 0] * 0, y - .062, z - 1.43], -1))).sum(-1)); C = C * (1 - .72 * np.clip(ins, 0, 1))[:, None]
    g.C = np.clip(C, .010, .55); g.M = np.stack([np.clip(.90 - .25 * mud - .22 * blood + .05 * n2, .5, .98), np.zeros(len(V)), np.full(len(V), 1.3)], -1).astype(F); return g
def f1(V, k): return fbm(V, k, 2, 77)
def flesh(s, g):
    """枯手和烂靴"""
    V, N = g.V, g.normals(); ax = np.abs(V[:, 0]); boot = V[:, 2] < .6; n1 = fbm(V, 40, 4, 1); W = warp(V, 25, .012, 2); vein = sm(.93, .985, 1 - np.abs(fbm(W, 17, 2, 3))); J = np.zeros(len(V), F)
    for f in (*s.fing, s.thumb):
        for p in f[:3]: J += np.exp(-((np.stack([ax, V[:, 1], V[:, 2]], -1) - V3(p)) ** 2).sum(-1) / .0095 ** 2)
    top = sm(-.1, .5, N[:, 2]); wr = np.sin(ax * 2 * np.pi / .0042 + 3 * n1) * np.clip(J * top + .15, 0, 1); h = np.where(boot, .0018 * n1 + .0030 * sm(.7, 1, 1 - np.abs(fbm(V * V3((1, 1, 2.2)), 22, 3, 8))) - .002 * (np.abs(V[:, 2] - .030) < .003), .0007 * n1 + .0011 * vein * top + .0009 * wr + .0006 * sm(.75, .98, 1 - np.abs(fbm(W, 70, 2, 5)))); g.push(h * np.where(boot, 1, 1.7)); cv = g.curv(4, 1)
    C = mix((.225, .195, .150), (.125, .108, .092), sm(-.3, .4, fbm(V, 14, 3, 9))); C = mix(C, (.17, .16, .20), vein * top * .7); C = mix(C, (.33, .16, .13), np.clip(J, 0, 1) * .5); C = mix(C, (.085, .065, .055), sm(.855, .95, ax) * .75); C = mix(C, (.11, .09, .05), sm(.1, .5, n1) * .4); B = mix((.105, .070, .045), (.05, .040, .032), sm(-.2, .4, n1)); B = mix(B, (.20, .15, .10), sm(.3, 1, cv) * .5); C = np.where(boot[:, None], B, C); g.C = np.clip(C * (1 + .75 * cv)[:, None], .012, .55); g.M = np.stack([np.where(boot, .58 + .2 * n1, .55 + .12 * n1), np.zeros(len(V)), np.ones(len(V))], -1).astype(F); return g
def mask(s, g):
    """麻布面罩：织纹、竖缝、渗出的污渍；眼窝周围焦黑"""
    V = g.V; wv = np.sin(V[:, 0] * 2 * np.pi / .0040 + V[:, 1] * 300) * np.sin(V[:, 2] * 2 * np.pi / .0040); r1 = sm(.75, 1, 1 - np.abs(fbm(V * V3((1, 1, .5)), 26, 3, 3))); sd = np.abs(V[:, 0] + .004 * noise(V, 30, 2)); st = np.exp(-(sd / .006) ** 2) * (np.sin(V[:, 2] * 2 * np.pi / .0085) > .2) * (V[:, 2] > 1.71); mth = np.exp(-((V[:, 2] - 1.615) / .009) ** 2) * (np.sin(V[:, 0] * 2 * np.pi / .0095) > .35) * (sd < .034) * (V[:, 1] < -.03); g.push(.0004 * wv + .0024 * r1 - .0014 * np.exp(-(sd / .0018) ** 2) * (V[:, 2] > 1.71) + .0024 * np.maximum(st, mth)); cv = g.curv(4, 1); n = fbm(V, 24, 4, 5); C = mix((.115, .092, .062), (.060, .048, .034), sm(-.2, .4, n)); eye = np.min([np.linalg.norm(V - e, axis=1) for e in s.eyeC], 0); C = mix(C, (.028, .020, .016), sm(.034, .018, eye)); C = mix(C, (.09, .022, .014), sm(.0, .5, n + .5 * sm(1.67, 1.59, V[:, 2])) * .6); C = mix(C, (.035, .025, .02), np.maximum(st, mth)); g.C = np.clip(C * (1 + .4 * cv + .16 * wv)[:, None], .01, .4); g.M = np.tile(V3((.88, 0, 1.2)), (len(V), 1)); g.E = (V3((1., .30, .05))[None] * (sm(.022, .009, eye) * .16)[:, None]).astype(F); return g
def props(s):
    """绳带、骨饰、圣带、胡须般的触须"""
    r = s.r; ref = body('cult'); W = get_w(ref, s.bones); Vr = verts(ref); bpy.data.objects.remove(ref); m = np.abs(Vr[:, 0]) < .38; sw = lambda V: smooth_k(V, Vr[m], W[m], 12); HB = bone_w(s, 'Head'); s.sw = sw; ys = np.linspace(-.42, .1, 400)
    def front(x, z, side=-1):   # 布面上的点
        yy = ys if side < 0 else np.linspace(.6, -.05, 400); d = s.R.at(np.stack([np.full(400, x), yy, np.full(400, z)], -1).astype(F), .5); return V3((x, float(yy[np.argmax(d < 0)]), z))
    def around(a, z, o=.008):
        c = V3((0, .03, z)); d = V3((math.sin(a), -math.cos(a), 0)); t = np.linspace(.32, .0, 400); D = s.R.at((c + d * t[:, None]).astype(F), .5); return c + d * (t[np.argmax(D < 0)] + o)
    put = lambda t, w=sw: (s.extraH.append(t[0]), s.extraL.append((t[1], w)))
    for z, k, rr in ((1.088, 0, .0082), (1.066, 1, .0088), (1.108, 2, .0070)): A = np.linspace(0, 2 * np.pi, 21); put(rope([around(a, z + .007 * math.sin(a * 2 + k * 2), .003) for a in A], rr, lo=(5, 20), seed=k, col=(.30, .235, .14)))
    kn = front(.045, 1.085) + V3((0, -.012, 0)); put(rope([kn + V3(p) * 1.0 for p in ((-.022, .008, .014), (.004, -.012, .010), (.020, -.004, -.006), (.002, -.013, -.018), (-.018, -.004, -.004), (.004, -.014, .008))], .0088, lo=(5, 7), seed=8, col=(.30, .235, .14)))
    for dx, L in ((-.012, .36), (.016, .27)): P = [kn + V3((dx * .5, -.004, -.01))] + [front(.045 + dx * (1 + t * 2), 1.08 - L * t) + V3((0, -.010, 0)) for t in (.3, .6, .85, 1.)]; put(rope(P, .0072, lo=(4, 5), seed=int(L * 100), col=(.30, .235, .14))); e = P[-1]; g = ellip(e - V3((0, 0, .004)), (.012, .012, .013), 14); n = noise(g.V, 200, 1); g.push(.0014 * n); tint(g, mix((.16, .12, .07), (.32, .25, .15), sm(-.4, .5, n)), .9, 0, 1.3); s.extraH.append(g)
    def bone(a, b, R, seed):   # 指骨
        a, b = V3(a), V3(b); P = [(*(a + (b - a) * t), R * k) for t, k in ((-.04, .3), (.03, 1.15), (.14, .9), (.5, .55), (.86, .85), (.97, 1.1), (1.04, .3))]; g = sweep(P, 16, 40); n = noise(g.V, 160, seed); g.push(R * (.10 * n + .12 * np.cos(g.a * 2) * (np.abs(g.t - .5) > .36))); tint(g, mix((.52, .46, .33), (.26, .19, .10), sm(-.1, .6, n + .5 * (np.abs(g.t - .5) > .4))), .5, 0, .8); return g, low_sweep(P, 4, 5)
    for i, (a, z0) in enumerate(((-.75, 1.06), (-.52, 1.055), (-.33, 1.06), (.72, 1.06), (.98, 1.055))):
        L = r.uniform(.045, .085); p = around(a, z0, .012); q = around(a, z0 - L, .013); put(rope([p, (p + q) / 2, q], .0024, lo=(3, 2), seed=i)); e = around(a + r.uniform(-.05, .05), z0 - L - r.uniform(.055, .08), .016); put(bone(q, e, .0068, i)); put(bone(q + V3((.010, -.004, -.004)), e + V3((.022, -.004, .012)), .0052, i + 9)) if i % 2 == 0 else None
    # 渡鸦头骨
    p = around(-1.05, 1.055, .012); q = around(-1.05, .955, .022); put(rope([p, (p + q) / 2, q], .0026, lo=(3, 2), seed=31)); n = unit(q * V3((1, 1, 0)) - V3((0, .03, 0))); R_ = look(unit(n * .35 + V3((0, 0, -1)))); K = Sculpt(); K.ball((0, 0, 0), (.019, .024, .017), .004, False); K.tube([(0, -.016, -.001, .010), (0, -.042, -.004, .0065), (0, -.066, -.012, .0012)], .006, False, n=9); K.ball((.0125, -.010, .004), (.007, .0075, .007), .0015, True, '-'); K.ball((.004, -.036, .002), (.0018, .006, .002), .001, True, '-'); 
    for vox, hi in ((.0011, 1), (.0032, 0)):
        V, Q = K.mesh((V3((-.03, -.08, -.03)), V3((.03, .035, .03))), vox); g = Geo((V * 1.25) @ R_.T + q - V3((0, 0, .022)), Q)
        if hi: n_ = noise(g.V, 220, 3); g.push(.0005 * n_); cv = g.curv(4, 1); tint(g, mix(mix((.50, .44, .31), (.24, .17, .09), sm(-.2, .6, n_)), (.03, .025, .02), sm(-.2, -.9, cv)), .5, 0, .8); s.extraH.append(g)
        else: o = g.obj('skull'); o.modifiers.new('d', 'DECIMATE').ratio = min(1, 170 / tris(o)); o = apply_mods(o); unwrap_edges(o); s.extraL.append((o, sw))
    # 圣带：两条暗红长布，边上绣着符文
    for sx in (1, -1):
        zs = (1.385, 1.33, 1.27, 1.19, 1.10, .98, .86, .74 + .05 * sx); P = [front(sx * (.098 + .010 * math.sin(i * 1.3) + .003 * i), min(z, 1.255)) * V3((1, 1, 0)) + V3((0, 0, z)) + V3((0, -.0085 - .004 * (i > 4), 0)) for i, z in enumerate(zs)]
        def rel(g, sx=sx):
            t, u = g.t, g.u; L = .72; n = fbm(g.V, 30, 4, 7 + sx); g.V = g.V + g.nr * (.005 * np.sin(t * 17 + sx) * np.abs(u))[:, None]; run = cells(np.stack([u * .022, t * L, 0 * t + sx], -1), 62, .5, 3); gl = sm(.085, .045, np.abs(run[0] - .30)) * (np.abs(u) < .62) * (run[3] > .25); bd = sm(.05, .02, np.abs(np.abs(u) - .80)); g.push(.0011 * np.maximum(gl, bd) + .0008 * n + .0002 * np.sin(t * L / .0032 * 6.28)); C = mix((.150, .024, .019), (.060, .014, .012), sm(-.2, .5, n)); C = mix(C, (.42, .32, .15), np.maximum(gl, bd) * .75 * sm(.5, .0, n)); C = mix(C, (.05, .035, .025), sm(.7, 1.02, t + .2 * n) * .8); tint(g, C, .82, 0, 1.2)
        put(strip(P, .056, (1, 0, 0), .0022, hi=(150, 26), lo=(9, 2), relief=rel, taper=lambda t: 1 + .25 * t))
    # 面罩下伸出的触须
    for i in range(7):
        x = (i - 3) * .0115; b = V3((x, -.052 + abs(i - 3) * .004, 1.612 - abs(i - 3) * .001)); L = r.uniform(.10, .165) * (1 - .06 * abs(i - 3)); P = [(*b, .0072), (*(b + V3((x * .25, -.034, -L * .22))), .0068), (*(b + V3((x * .6 + r.normal(0, .006), -.040, -L * .6))), .0048), (*(b + V3((x * 1.0 + r.normal(0, .010), -.052 - r.uniform(0, .012), -L))), .0012)]; g = sweep(P, 14, 60); n = noise(g.V, 130, i); un = np.maximum(np.cos(g.a - 1.57), 0); g.push(.0004 * n + .0007 * np.sin(g.t * 150) * un * (1 - g.t)); tint(g, mix((.20, .135, .145), (.34, .20, .185), sm(-.3, .5, n + un * .4)), .22, 0, .4); s.extraH.append(g); s.extraL.append((low_sweep(P, 5, 5), HB))
    for e in s.eyeC: g = ellip(e, .0098, 16); g.C[:] = (.03, .01, .005); g.E = np.tile(V3((1., .30, .05)) * 2.0, (len(g.V), 1)) * (.35 + .65 * sm(.9, .2, np.arccos(np.clip(-g.d[:, 1], -1, 1))))[:, None]; g.M[:, 0] = .3; s.extraH.append(g); o = ellip(e, .0099, 4).obj('eye'); unwrap_edges(o); s.extraL.append((o, HB))
def unwrap_edges(o, ang=1.05):
    bm = bmesh.new(); bm.from_mesh(o.data)
    for e in bm.edges: e.seam = len(e.link_faces) != 2 or e.calc_face_angle(0) > ang or (abs(e.verts[0].co.x - e.verts[1].co.x) < 1e-6 and False)
    bm.to_mesh(o.data); bm.free()
def part(s, sc, box, vox, target, lab, wf, relax=2):
    """一块低模：抽取、分片、权重"""
    low = low_body(sc, box, vox, target, .0008, None, 'p', relax); me = low.data; P = np.array([p.center for p in me.polygons]); N = np.array([p.normal for p in me.polygons]); chart_seams(low, lab(P, N)); W = wf(low, verts(low)); set_w(low, W, s.bones); return low
BR = (V3((-.75, -.40, -.01)), V3((.75, .50, 2.06))); BH = (V3((.50, -.09, 1.38)), V3((1.02, .20, 1.56))); BF = (V3((-.25, -.26, -.01)), V3((.25, .14, .40))); BM_ = (V3((-.09, -.12, 1.55)), V3((.09, .12, 1.79)))
def highs(s, fine):
    L = []; low = V3((-.75, -.40, -.01)); 
    for a, b, v in ((BR[0], V3((.75, .5, 1.12)), .0028), (V3((-.75, -.4, 1.10)), BR[1], .0021)): V, Q = s.R.mesh((a, b), v * fine); L.append(cloth(s, Geo(V, Q))); log('袍', len(Q))
    for b, v in ((BH, .0014), ((BH[0] * V3((-1, 1, 1)) - V3((.52, 0, 0)), BH[1] * V3((-1, 1, 1)) + V3((.52, 0, 0))), .0014), (BF, .002)): V, Q = s.S.mesh(b, v * fine); L.append(flesh(s, Geo(V, Q)))
    V, Q = s.M.mesh(BM_, .0014 * fine); L.append(mask(s, Geo(V, Q))); L.append(fuse([horn_geo(h, dict(claw=((.22, .17, .09), (.10, .075, .045), .4))) for h in s.horns])); O = L + s.extraH; log('高模合计', sum(len(g.Q) for g in O) * 2); return O
def rlab(P, N):
    x, y, z = P.T; ax = np.abs(x); sx = (x > 0) * 1; sl = (ax > .235 - .0 * z) & (z > 1.27); hood = (z > 1.56) & ~sl; a = np.arctan2(x, -(y - .04)); L = np.where(z > 1.10, 10, 0) + np.where(N[:, 1] < 0, 0, 1) + 0 * sx; L[z <= 1.10] = 20 + ((a[z <= 1.10] + np.pi) / (2 * np.pi) * 4).astype(int) % 4; o = np.stack([0 * x, y - .060, z - 1.44], 1); inner = (N * o).sum(1) < 0; L[sl] = 30 + sx[sl] * 4 + (N[sl][:, 2] > 0) + 2 * (inner[sl] & (ax[sl] > .5)); q = (N * np.stack([x, y - .04, z - 1.68], 1)).sum(1) < 0; L[hood] = 40 + np.where(q[hood] & (y[hood] < .1), 2, sx[hood]); inn = (N * np.stack([x, y - .05, 0 * z], 1)).sum(1) < 0; L[(z < .63) & inn] += 100; cp = (z < 1.50) & (z > 1.30) & ~sl & inn; L[cp] = 60; return L
def boost_(C, N):
    x, y, z = C.T; ax = np.abs(x); r = 1 + .5 * (z > 1.5) * (ax < .2) + .35 * (ax > .7); inn = (N * np.stack([x, y - .04, 0 * z], 1)).sum(1) < 0; r[(z < .62) & inn & (ax < .4)] = .35; r[(ax > .5) & (ax < .69) & ((N * np.stack([0 * x, y - .06, z - 1.44], 1)).sum(1) < 0)] = .6; r[(z > 1.55) & (ax < .13) & ((N * np.stack([x, y - .05, z - 1.68], 1)).sum(1) < 0)] = .7; return r
def main():
    reset(3); s = build(); clay = 'clay' in sys.argv; draft = 'draft' in sys.argv; props(s); [bpy.data.objects.remove(o) for o, _ in s.extraL] if clay else None
    if clay: show(highs(s, 1.3), .4); return shots(f'{WORK}/clay', 'mon_cult', [dict(target=(0, 0, 1.0), dist=3.9, angle=25, size=(900, 900)), dict(target=(0, 0, 1.0), dist=3.9, angle=155, size=(900, 900)), dict(target=(0, -.05, 1.66), dist=1.1, angle=15, size=(900, 900), height=.05), dict(target=(0, 0, 1.6), dist=1.5, angle=88, size=(900, 900), height=.05), dict(target=(0, .0, 1.2), dist=1.4, angle=10, size=(900, 900)), dict(target=(.72, .05, 1.45), dist=.9, angle=35, size=(900, 900), height=.7)])
    ref = body('cult')
    def wt(o, V): transfer_weights(o, ref); return blur_w(o, get_w(o, s.bones), 14)
    def wh(o, V): W = np.zeros((len(V), len(s.bones)), F); W[:, s.bones.index('LeftForeArm')] = V[:, 0] > 0; W[:, s.bones.index('RightForeArm')] = V[:, 0] < 0; return finger_w(V, W, s.bones, s.J)
    def wf(o, V): transfer_weights(o, u); W = get_w(o, s.bones); return blur_w(o, W, 3)
    u = body('deep'); hl = lambda P, N: (P[:, 0] > 0) * 40 + (N[:, 2] > 0) + 2 * np.argmin(np.stack([np.min([np.linalg.norm(np.abs(P) * V3((1, 0, 0)) + P * V3((0, 1, 1)) - (V3(a) * (1 - t) + V3(b) * t), axis=1) for a, b in zip(f[:-1], f[1:]) for t in (.3, .8)], 0) for f in (*s.fing, s.thumb)] + [np.where(np.abs(P[:, 0]) < .80, -1., 1.)]), 0)
    L = [part(s, s.R, BR, .0065, 13500, rlab, wt, 3)]; two = (BH[0] * V3((-1, 1, 1)) - V3((.52, 0, 0)), BH[1])
    L.append(part(s, s.S, (V3((-1.02, -.09, 1.38)), V3((1.02, .2, 1.56))), .0032, 5200, hl, wh, 1)); L.append(part(s, s.S, BF, .006, 1300, lambda P, N: (P[:, 0] > 0) * 2 + (N[:, 2] > -.5) * 4 + (N[:, 0] * P[:, 0] > 0) * 1, wf)); L.append(part(s, s.M, BM_, .004, 1100, lambda P, N: (N[:, 1] < .2) * 1, lambda o, V: np.tile(bone_w(s, 'Head'), (len(V), 1)))); Vh = verts(L[1]); Wh = get_w(L[1], s.bones)
    for h in s.horns: o = low_sweep(h['pts'], h['sides'], h['segs']); set_w(o, np.tile(nearest_w(V3([h['pts'][0, :3]]), Vh, Wh), (len(o.data.vertices), 1)), s.bones); L.append(o)
    for o, w in s.extraL: set_w(o, w(verts(o)) if callable(w) else np.tile(w, (len(o.data.vertices), 1)), s.bones); L.append(o)
    bpy.data.objects.remove(ref); bpy.data.objects.remove(u); low = join(L, 'low'); log('低模', tris(low)); unwrap_charts(low, boost_); H = highs(s, 1.4 if draft else 1.); finish('mon_cult', lods(low), H, 'cult', wet=0, sheen=.35, extrude=.010, ray=.018, bk=dict(tex=burlap, micro=2.2), samples=8 if draft else 14); log('完成')
if __name__ == '__main__': main()
