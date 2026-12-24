"""头部相关：头壳、兜帽、鸟嘴面具、护目镜、帽子"""
from parts import *
class Head:
    """把头抹平成光滑的壳（去掉耳朵鼻子的起伏），可按方位角/仰角取点。az 从正前方朝 +X（角色左侧）"""
    def __init__(s, h, smooth_=10, na=72, ne=37):
        b = h.b; ids = np.array(h.o['ids']); P = b['P'][ids]; hd = P[b['W'][ids][:, BN['Head']] > .9]; s.top = hd[:, 2].max(); s.eye = {k: b['P'][np.unique(np.concatenate([b['F'][i] for i in b['G'][f'helper-{k}-eye']]))].mean(0) for k in 'lr'}
        s.c = A(0, (hd[:, 1].min() + hd[:, 1].max()) / 2 + .005, s.eye['l'][2] + .01); s.h = h; s.na, s.ne = na, ne; s.az = np.linspace(0, 2 * np.pi, na, endpoint=False); s.el = np.linspace(-np.pi / 2, np.pi / 2, ne); R = np.zeros((na, ne))
        for i, a in enumerate(s.az):
            for j, e in enumerate(s.el): d = s.dir(a, e); hit = h.surf.t.ray_cast(Vector(s.c + d * .4), Vector(-d), .4); R[i, j] = np.linalg.norm(np.array(hit[0]) - s.c) if hit[0] else .1
        for _ in range(smooth_): R = np.minimum(R, (np.roll(R, 1, 0) + np.roll(R, -1, 0) + np.roll(R, 2, 0) + np.roll(R, -2, 0)) / 4 + .002) * .6 + .4 * (np.roll(R, 1, 0) + np.roll(R, -1, 0)) / 2; R[:, 1:-1] = R[:, 1:-1] * .6 + .2 * (R[:, 2:] + R[:, :-2])
        s.R = R
    def dir(s, a, e): return np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e) * np.ones_like(a)], -1)
    def at(s, a, e, off=0.):
        a = np.asarray(a, float); e = np.asarray(e, float); a, e = np.broadcast_arrays(a, e); x = (a / (2 * np.pi) % 1) * s.na; y = np.clip((e / np.pi + .5) * (s.ne - 1), 0, s.ne - 1.001); i, j = x.astype(int) % s.na, y.astype(int); fx_, fy = (x - np.floor(x)), y - j; g = lambda p, q: s.R[p % s.na, q]; r = (g(i, j) * (1 - fx_) + g(i + 1, j) * fx_) * (1 - fy) + (g(i, j + 1) * (1 - fx_) + g(i + 1, j + 1) * fx_) * fy; return s.c + s.dir(a, e) * (r + off)[..., None]
def coif(hd, off=.007, nu=40, z1=1.49, el1=-.42, rows=10, nrow=6, noff=.012):
    """包住头和脖子的皮头套"""
    a = np.linspace(0, 2 * np.pi, nu, endpoint=False); R = [hd.at(a, np.full(nu, e), off) for e in np.linspace(1.5, el1, rows)]; R0 = R[-1]; zs = np.linspace(R0[:, 2].mean() - .03, z1, nrow)
    for z in zs: q, _ = ring(hd.h.surf, z, nu, noff, c=(0, .045)); R.append(q)
    G = np.array(R).transpose(1, 0, 2); L = grid('头套', G, cu=True, cuts=[nu // 2], flip=True); P = getP(L); m = np.ones(len(P)); m[::G.shape[1]] = 0; setP(L, lap(P, edges(L), 3, .5, m)); return L
def beak(hd, off=.010, nu=36, length=.165, drop=.055, base=(.034, .040), el0=-.32, rows=7, face=6, az1=1.25, elu=.36, eld=-.95):
    """鸟嘴面具：极坐标网格，从喙尖一路张开到贴脸的面板"""
    t = np.linspace(0, 2 * np.pi, nu, endpoint=False); cs, sn = np.cos(t), np.sin(t); b0 = hd.at(0., el0, off); R = []; root = b0 + A(0, .004, 0)
    for k in np.linspace(0, 1, rows):   # k=0 喙尖
        u = 1 - k; c = root + A(0, -length * u, -drop * u ** 2.1 + .006 * math.sin(u * math.pi)); r = (.10 + .90 * k ** .72); r = r if k else .02; tilt = A(0, -math.sin(.55 * u), math.cos(.55 * u)); R.append(c + A(1, 0, 0) * (cs * base[0] * r)[:, None] + tilt * (np.where(sn > 0, sn, np.sign(sn) * np.abs(sn) ** .8 * .78) * base[1] * r)[:, None])
    azb, elb = cs * .40, el0 + sn * .33
    for k in np.linspace(0, 1, face + 1)[1:]:
        q = sst(0, 1, k) * .5 + k * .5; a = azb + (cs * az1 - azb) * q; e = elb + ((el0 + np.where(sn > 0, sn * (elu - el0), -sn * (eld - el0))) - elb) * q; P = hd.at(a, e, off + .012 * (1 - k) ** 2); m = sst(.45, 0, k)[..., None] if False else max(0, 1 - k * 2.2); R.append(P + A(0, -1, 0) * (.012 * m * np.maximum(0, 1 - np.abs(cs) * .8))[:, None])
    G = np.array(R).transpose(1, 0, 2); G = np.roll(G, nu // 4, 0); L = grid('面具', G, cu=True, cuts=[nu // 2], flip=True); setP(L, lap(getP(L), edges(L), 2, .4, np.tile([0.] + [.6] * (G.shape[1] - 2) + [0.], nu))); return L
def goggle(name, M, r=.026, depth=.016, seg=20):
    """护目镜：铜圈低模、镜片低模、铜圈高模（带滚花和小钉）、镜片高模"""
    pr = [(r * 1.22, -.012), (r * 1.22, depth * .35), (r * 1.12, depth * .8), (r * .98, depth), (r * .86, depth * .8), (r * .82, depth * .25)]; lo = lathe(name + '圈', pr, seg, M); hp = [(r * 1.22, -.012), (r * 1.22, depth * .1), (r * 1.25, depth * .14), (r * 1.25, depth * .32), (r * 1.2, depth * .38), (r * 1.13, depth * .5), (r * 1.13, depth * .72), (r * 1.1, depth * .86), (r * 1.02, depth * .98), (r * .95, depth * .99), (r * .89, depth * .86), (r * .86, depth * .6), (r * .82, depth * .25)]; hi_ = lathe(name + '圈高', hp, 72, M); a = np.linspace(0, 2 * np.pi, 8, endpoint=False) + .2; MM = np.asarray(M); rv = rivets([(MM @ A(math.cos(x) * r * 1.19, math.sin(x) * r * 1.19, depth * .34, 1))[:3] for x in a], [MM[:3, 2]] * 8, .0026, .6, 8)
    gl = lambda n, k: lathe(name + '片', [(0, depth * .55), (r * .3, depth * .53), (r * .6, depth * .45), (r * .86, depth * .28)][::-1], k, M); return lo, gl(name, seg), [hi_, rv], [gl(name, 48)]
def tricorn(c, rx=.098, ry=.122, R=.165, h_=.10, nu=72, nb=10, nc=8, tilt=-.10, up=1.28, corners=(-90, 28, 152), roll_=0.):
    """三角帽：帽冠、帽檐。帽檐三面上翻，留出三个尖角"""
    a = np.linspace(0, 2 * np.pi, nu, endpoint=False) - math.pi / 2; dg = np.degrees(a); dl = np.min([np.abs((dg - k + 180) % 360 - 180) for k in corners], 0); lf = sst(5, 46, dl) * up; D = np.stack([np.cos(a), np.sin(a), 0 * a], 1); e = D * A(rx, ry, 0); up_ = A(0, 0, 1); N = 40; cur = e.copy(); pts = [cur.copy()]; tot = R * (1.12 - .22 * sst(5, 50, dl)); ds = tot / N
    for i in range(N): t = (i + .5) / N; ph = -.10 * (1 - lf / up) + lf * sst(.04, .42, t); cur = cur + (D * np.cos(ph)[:, None] + up_ * np.sin(ph)[:, None]) * ds[:, None]; pts.append(cur.copy())
    pts = np.array(pts); idx = np.linspace(0, N, nb).round().astype(int); br = pts[idx].transpose(1, 0, 2)
    pr = [(0, h_), (.35, h_ * .995), (.66, h_ * .95), (.86, h_ * .80), (.96, h_ * .55), (1.0, h_ * .28), (1.0, .0), (.99, -.02)][-nc:]; cn = 30; ca = np.linspace(0, 2 * np.pi, cn, endpoint=False) - math.pi / 2; CD = np.stack([np.cos(ca) * rx, np.sin(ca) * ry], 1); cr = np.stack([np.c_[CD * r, np.full(cn, z)] for r, z in pr], 1); cr[:, :, 2] += -.012 * np.exp(-(cr[:, :, 0] / .03) ** 2) * (cr[:, :, 2] > h_ * .7)
    cx, sx = math.cos(tilt), math.sin(tilt); cy, sy = math.cos(roll_), math.sin(roll_); M = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); X = lambda q: q @ M.T + c; B_ = grid('帽檐', X(br), cu=True, cuts=[nu // 3, 2 * nu // 3]); K_ = grid('帽冠', X(cr), cu=True, cuts=[cn // 2], flip=True); return B_, K_, X(pts[-1]), M
def feather(path, w=.030, nu=16, nv=5, up=(0, -.3, 1), hi=False, curl=.35):
    """羽毛：沿曲线的弯曲片，中间是羽轴，边缘有豁口"""
    P = spline(path, nu); T = unit(np.gradient(P, axis=0)); S = unit(np.cross(T, up)); N = np.cross(S, T); t = np.linspace(0, 1, nu); wd = w * np.clip(np.sin(np.pi * np.clip(t * .93 + .05, 0, 1)) ** .55, .06, 1) * (1 - .25 * t); v = np.linspace(-1, 1, nv); n1 = np.interp(t, np.linspace(0, 1, 23), np.random.default_rng(5).uniform(.8, 1.05, 23)); n2 = np.interp(t, np.linspace(0, 1, 19), np.random.default_rng(6).uniform(.78, 1.05, 19)); G = np.zeros((nu, nv, 3))
    for j, x in enumerate(v): k = np.where(x > 0, n1, n2); G[:, j] = P + S * (x * wd * k)[:, None] - T * (abs(x) * wd * .35)[:, None] + N * (-curl * wd * x * x)[:, None]
    return grid('羽毛', G)
