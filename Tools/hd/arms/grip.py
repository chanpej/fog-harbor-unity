"""手握在什么位置、手指怎么弯。右手直接在武器坐标（Blender，柄沿 +Z，掌指方向 -Y，手背 -X）里摆，左手是右手摆法的镜像。
游戏里手骨相对握点的位置是固定的（Rig.Hands）：腕在 -K*.085+back*.022，所以在这里摆好，导出时换回绑定空间就不会错位。"""
from mhhand import *
def place(phi=20, tilt=0, roll=0, up=0, wrist=(-.022, .085, 0), spin=0):
    """phi：掌指方向相对 K 向刃的方向抬多少度；tilt：手掌绕横轴（正=指尖往手心方向压）；roll：绕掌指方向转；up：沿柄移动"""
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi)); Y = V(0, -c, s); X = V(0, -s, -c); Z = np.cross(X, Y); R = np.stack([X, Y, Z], 1) @ axis(math.radians(-tilt), V(1, 0, 0)) @ axis(math.radians(roll), V(0, 1, 0)); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = V(*wrist) + V(0, 0, up); Q = np.eye(4); Q[:3, :3] = axis(math.radians(-spin), V(0, 0, 1)); return Q @ M   # spin：整只手绕柄转，正=掌指方向偏向手背一侧
def fit(h, M, rx, ry, thumb, ab, pad=.0013, cup=6, lo=20, hi=88, tw=None, dip=.62, want=None):
    """每根手指从伸直收拢，直到指腹贴住椭圆柄。返回屈曲角"""
    fl = {}; top = np.argmax(h.W, 1)
    for f in (2, 3, 4, 5):
        J = [BONES.index(f'finger{f}-{j}') for j in (1, 2, 3)]; idx = np.nonzero(h.W[:, J].sum(1) > .55)[0]; seg = np.argmax(h.W[idx][:, J], 1); best = (1e9,)
        for a1 in np.arange(lo, hi, 4.):
            for a2 in np.arange(20, 112, 4.):
                P = h.skin(h.pose({f: (a1, a2, a2 * dip)}, ab, tw, thumb, cup), idx); P = P @ M[:3, :3].T + M[:3, 3]; q = P[:, :2] / np.array([rx + pad, ry + pad]); g = (np.linalg.norm(q, axis=1) - 1) * (rx + ry) / 2; d = np.array([g[seg == j].min() for j in range(3)]); c = np.where(d < 0, -d * 4, d) ** 2; e = c @ np.array([1, 1.2, 1]) + 1e-8 * ((a1 - 55) ** 2 * .3 + (a2 - 75) ** 2 * .15)
                if e < best[0]: best = (e, a1, a2, d)
        fl[f] = (best[1], best[2], best[2] * dip); print(f'指{f} 掌指{best[1]:.0f} 近指间{best[2]:.0f} 间隙mm', (best[3] * 1000).round(1))
    return fl
def _seg(a, b, c, d):
    """两段线段的最近距离（采样即可）"""
    t = np.linspace(0, 1, 7)[:, None]; A = a + (b - a) * t; B = c + (d - c) * t; return np.min(np.linalg.norm(A[:, None] - B[None], axis=2))
def fit_thumb(h, M, rx, ry, fl, ab, tip, pad=.0013, cup=6, tw=None, r=(.0125, .0105, .0095), rf=.0088, seed=1, n=6000, base=((0, 0, 0), 5, 5), handle=True, z=None):
    """拇指：指尖到目标点（武器坐标），不穿柄也不穿四指"""
    rng = np.random.default_rng(seed); W = lambda p, G, b: (M @ G[b] @ np.r_[p, 1])[:3]; G0 = h.pose(fl, ab, tw, None, cup); F = [(W(h.head[b], G0, b), W(h.tail[b], G0, b)) for b in BONES if b.startswith('finger') and b[6] != '1']; a = h.ax[1]
    def th(x): return [tuple(x[:3]), tuple(np.array(a) * -x[3] + V(0, 0, x[5])), tuple(np.array(a) * -x[4])]
    def cost(x):
        G = h.pose({}, None, None, th(x), 0); S = [(W(h.head[f'finger1-{j}'], G, f'finger1-{j}'), W(h.tail[f'finger1-{j}'], G, f'finger1-{j}')) for j in (1, 2, 3)]; e = np.sum((S[2][1] - tip) ** 2) * 1
        for j in (0, 1, 2):
            if handle:
                for t in (0, .35, .7, 1):
                    if j == 0 and t < .5: continue
                    p = S[j][0] + (S[j][1] - S[j][0]) * t; g = (np.linalg.norm(p[:2] / np.array([rx, ry])) - 1) * (rx + ry) / 2 - r[j] - pad; e += max(0, -g) ** 2 * 8 + (max(0, g) ** 2 * .3 if j else 0)
            if j:
                for c, d in F: g = _seg(*S[j], c, d) - r[j] - rf - pad * 1.6; e += max(0, -g) ** 2 * 6
        v = np.array(x); lim = np.array([45, 45, 45, 45, 60, 15]); return e + 1e-5 * np.sum(np.maximum(np.abs(v) - lim, 0) ** 2) * .1 + 2e-9 * np.sum(v ** 2) + 1e-6 * max(0, -v[4]) ** 2 + 1e-6 * max(0, -v[3]) ** 2
    if isinstance(tip, tuple) and isinstance(tip[0], str): b = tip[0]; p = W(h.head[b], G0, b) * (1 - tip[1]) + W(h.tail[b], G0, b) * tip[1]; o = nrm(np.r_[p[:2], 0]); tip = p + o * tip[2] + V(*tip[3])
    best = (9, None)
    for k in range(5):
        x = np.array([*base[0], base[1], base[2], 0.]) + rng.normal(0, 20, 6) * (k > 0); b = cost(x); sg = 25.
        for i in range(n // 4):
            y = x + rng.normal(0, sg, 6) * (rng.random(6) < .5); c = cost(y)
            if c < b: x, b = y, c
            if i % 150 == 149: sg *= .7
        if b < best[0]: best = (b, x)
    b, x = best; G = h.pose({}, None, None, th(x), 0); print('拇指', x.round(1), '误差mm', round(math.sqrt(b) * 1000, 2), '目标', tip.round(3), '实际', W(h.tail['finger1-3'], G, 'finger1-3').round(3), '掌指节', W(h.head['finger1-2'], G, 'finger1-2').round(3)); return th(x)
def palm_gap(h, P, rx, ry):
    J = [BONES.index(b) for b in ('wrist', 'metacarpal1', 'metacarpal2', 'metacarpal3', 'metacarpal4')]; i = h.W[:, J].sum(1) > .7; q = P[i][:, :2] / np.array([rx, ry]); return ((np.linalg.norm(q, axis=1) - 1) * (rx + ry) / 2).min() * 1000
