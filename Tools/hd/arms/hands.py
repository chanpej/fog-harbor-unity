"""四个英雄的双手：摆姿势、分左右、生成高模和低模（都在握持坐标里，左手已镜像）。"""
from kit import *
MIR = np.diag([-1., 1, 1])
def free(Y, Zb, off=(0, 0, 0), wrist=(-.022, .085, 0)):
    """不握东西的手：直接在镜头空间给出掌指方向 Y 和手背方向 Zb（Unity：x 右 y 上 z 前），off 是腕部相对手骨的偏移（Unity 轴）"""
    def f(hero, side):
        X = handspace(stance(hero), side); u = lambda v: V(-v[0], -v[2], v[1]); y = nrm(u(Y)); z = u(Zb); z = nrm(z - y * (z @ y)); x = np.cross(y, z) * (1 if side == 'r' else -1); m = MIR if side == 'l' else np.eye(3); iX = np.linalg.inv(X[:3, :3]); M = np.eye(4); M[:3, :3] = m @ iX @ np.stack([x, y, z], 1); M[:3, 3] = V(*wrist) + m @ iX @ u(off); return M
    return f
# 每只手：人体参数、放大倍数、手的位置、握柄半径、手指侧摆、拇指目标或角度。坐标都按右手写，左手自动镜像
CFG = {
 'warden': dict(body=YOUNG, k=1.04, pad=.0016, r=dict(M=dict(phi=20, tilt=-4, wrist=(-.034, .082, 0)), rx=.0155, ry=.013, ab={2: 9, 3: 0, 4: -10, 5: -19}, tip=('finger2-3', .35, .0215, (0, 0, -.004))),
                l=dict(M=dict(phi=48, tilt=22, wrist=(-.024, .085, 0)), fl={2: (22, 30, 18), 3: (32, 34, 20), 4: (38, 36, 22), 5: (40, 38, 22)}, ab={2: 7, 3: 1, 4: -8, 5: -15}, th=[(8, -22, 4), (-14, 6, 4), (-18, 8, 4)])),

 'binder': dict(body=BONY, k=1.03, pad=.0, r=dict(M=free((-.10, .34, .93), (.30, -.88, .30), (0, .0, .0)), fl={2: (2, 14, 8), 3: (12, 22, 12), 4: (20, 28, 14), 5: (22, 30, 16)}, ab={2: -5, 3: 0, 4: 3, 5: 6}, th=[(4, -10, 4), (-6, 4, 4), (-14, 6, 2)], cup=8),
                l=dict(M=free((.08, .24, .97), (0, -.97, .24), (.004, -.046, -.014)), fl={2: (6, 12, 8), 3: (8, 14, 8), 4: (10, 16, 10), 5: (12, 18, 10)}, ab={2: -4, 3: 0, 4: 3, 5: 6}, th=[(-18.6, -32.7, 35.7), (-1.5, 0, -18.7), (-6, 0, 5)], cup=2)),
 'lantern': dict(body=OLD, k=1.05, pad=.0020, r=dict(M=free((-.06, .30, .95), (.38, -.86, .30)), fl={2: (10, 24, 14), 3: (18, 28, 16), 4: (24, 30, 18), 5: (26, 32, 18)}, ab={2: -2, 3: 0, 4: 0, 5: 1}, th=[(6, -16, 4), (-10, 6, 4), (-20, 8, 4)], cup=8),
                 l=dict(M=dict(phi=4, tilt=2, wrist=(-.034, .080, 0), spin=16), rx=.0120, ry=.0120, ab={2: 8, 3: 0, 4: -10, 5: -18}, tip=('finger2-3', .4, .0205, (0, 0, 0)))),
 'rivet': dict(body=BIG, k=1.09, pad=.0034, r=dict(M=dict(phi=18, tilt=-3, wrist=(-.042, .086, 0), spin=2), rx=.0182, ry=.0182, fl={2: (36, 40, 25), 3: (52, 36, 22), 4: (56, 28, 18), 5: (50, 22, 14)}, ab={2: 7, 3: 0, 4: -9, 5: -17}, tip=('finger2-3', .4, .0235, (0, 0, .000))),
               l=dict(M=dict(phi=14, tilt=-3, wrist=(-.042, .086, 0), spin=-10), rx=.0182, ry=.0182, ab={2: 7, 3: 0, 4: -9, 5: -17}, tip=('finger2-3', .4, .0235, (0, 0, .000)))),
}
def forearm(hero, p, side):
    """待机时前臂方向（握持坐标，右手写法）"""
    r = Rig(); r.pose(p); s = 'Right' if side == 'r' else 'Left'; at = lambda n: r.world(r.id[s + n])[:3, 3]; f = nrm(at('Hand') - at('ForeArm')); _, _, back, K = grip(p[side], side == 'l'); B = nrm(p[side][1]); return V(-(f @ back), -(f @ K), f @ B)
_hc = {}
def solve(hero, side):
    """返回 (Hand, 姿势矩阵, M)；结果缓存到磁盘"""
    c = CFG[hero]; d = c[side]; key = str((c['body'], c['k'], c['pad'], sorted((k, str(v)) for k, v in d.items()))); fn = WORK + f'tmp/grip_{hero}_{side}.json'; hk = str((c['body'], c['k'])); h = _hc.setdefault(hk, None) or Hand(c['body'], c['k']); _hc[hk] = h; M = d['M'](hero, side) if callable(d['M']) else place(**d['M'])
    if 'fl' in d and 'th' in d and 'free' not in d: fl, th = d['fl'], d['th']
    elif 'free' in d: fl = d['fl']; g = h.pose(fl, d['ab'], d.get('tw'), None, d.get('cup', 6)); q = lambda p, b: (g[b] @ np.r_[p, 1])[:3]; A, B = q(h.head['finger2-2'], 'finger2-2'), q(h.head['finger2-3'], 'finger2-3'); th = thumb_to(h, g, A + (B - A) * d['free'][0] + V(*d['free'][1]))
    else:
        old = json.load(open(fn)) if os.path.exists(fn) else {}
        if old.get('key') == key: fl = {int(k): v for k, v in old['fl'].items()}; th = old['th']
        else: fl = d['fl'] if 'fl' in d else fit(h, M, d['rx'], d['ry'], None, d['ab'], pad=c['pad'], dip=d.get('dip', .62)); th = d['th'] if 'th' in d else fit_thumb(h, M, d['rx'], d['ry'], fl, d['ab'], d['tip'], pad=c['pad'], n=9000); json.dump(dict(key=key, fl={k: list(map(float, v)) for k, v in fl.items()}, th=[list(map(float, x)) for x in th]), open(fn, 'w'))
    G = h.pose(fl, d['ab'], d.get('tw'), th, d.get('cup', 6)); f = M[:3, :3].T @ forearm(hero, stance(hero), side); R = from_to(V(0, 1, 0), f); L = np.eye(4); L[:3, :3] = R
    for b in ('lowerarm01', 'lowerarm02'): G[b] = L
    print(hero, side, '腕部弯曲', round(math.degrees(math.acos(min(1, f[1]))), 1), '度'); return h, G, M, fl
def thumb_to(h, G, tip, ip=28., seed=3, keep=None):
    """空手：把拇指尖放到 tip（手的局部坐标），指间关节弯 ip 度左右"""
    rng = np.random.default_rng(seed); a = h.ax[1]; W = lambda q, g, b: (g[b] @ np.r_[q, 1])[:3]
    def th(x): return [tuple(x[:3]), tuple(np.array(a) * -x[3] + V(0, 0, x[5])), tuple(np.array(a) * -x[4])]
    def cost(x): g = h.pose({}, None, None, th(x), 0); t = W(h.tail['finger1-3'], g, 'finger1-3'); return np.sum((t - tip) ** 2) + 4e-8 * (x[4] - ip) ** 2 + 3e-8 * (x[3] - 14) ** 2 + 1e-8 * np.sum(np.array(x[:3]) ** 2) + 1e-6 * np.sum(np.maximum(np.abs(x) - [40, 50, 45, 40, 55, 12], 0) ** 2)
    best = (9, None)
    for k in range(6):
        x = np.array([10., -20, 5, 14, ip, 0]) + rng.normal(0, 15, 6) * (k > 0); b = cost(x); s = 20.
        for n in range(1600):
            y = x + rng.normal(0, s, 6) * (rng.random(6) < .5); c = cost(y)
            if c < b: x, b = y, c
            if n % 150 == 149: s *= .7
        if b < best[0]: best = (b, x)
    print('空手拇指', best[1].round(1), '误差mm', round(math.sqrt(best[0]) * 1000, 1)); return th(best[1])
def finger_coords(h, R):
    """静止坐标 -> 手指坐标：f 哪根（0 是掌）、t 沿指长（米，掌指关节为 0）、a 绕指的角度（0 背面，±180 掌面，负是拇指侧）、r 到轴距离、J 关节位置"""
    n = len(R); f = np.zeros(n, int); t = np.zeros(n); a = np.zeros(n); rr = np.full(n, 1.); best = np.full(n, 1e9); Js = {}
    for k in range(1, 6):
        J = [h.head[f'finger{k}-1'], h.head[f'finger{k}-2'], h.head[f'finger{k}-3'], h.tail[f'finger{k}-3']]; L = np.cumsum([0] + [np.linalg.norm(J[i + 1] - J[i]) for i in range(3)]); Js[k] = L; ax = h.ax[k] if k > 1 else nrm(h.ax[1]) * -1
        for i in range(3):
            u = nrm(J[i + 1] - J[i]); l = L[i + 1] - L[i]; q = R - J[i]; s = q @ u; lo = -.03 if i == 0 and k > 1 else -.012 if i == 0 else 0; sc = np.clip(s, lo, l + (.02 if i == 2 else 0)); d = q - sc[:, None] * u; dist = np.linalg.norm(d, axis=1); x = nrm(ax - u * (ax @ u)); z = np.cross(x, u); m = dist < best; best[m] = dist[m]; f[m] = k; t[m] = (L[i] + sc)[m]; a[m] = np.degrees(np.arctan2(d @ x, d @ z))[m]; rr[m] = dist[m]
    return f, t, a, rr, Js
def seg2(P, a, b): d = np.array(b) - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - (np.array(a) + t[:, None] * d), axis=1), t * np.linalg.norm(d)
def base(hero, side, cut=-.085, part=None):
    """低分辨率四边面手：姿势坐标（握持坐标）、静止坐标、权重。
    part：None 整只（腕部靠权重混合）；'hand' 只要手，腕后封口；'arm' 只要腕部到前臂一截，前端封成圆头藏进手里。
    后两者是同一张皮切成互相重叠的两段，待机时严丝合缝，手腕怎么拧都只是一截转进另一截里，不会塌也看不到空腔"""
    h, G, M, fl = solve(hero, side); P = h.skin(G) @ M[:3, :3].T + M[:3, 3]; ys = [(h.P[f][:, 1].min(), h.P[f][:, 1].max()) for f in h.F]; keep = [i for i, (u, v) in enumerate(ys) if (u > -.020 if part == 'hand' else (u > cut and v < .016) if part == 'arm' else u > cut)]; used = np.unique(np.concatenate([h.F[i] for i in keep])); at = {int(v): k for k, v in enumerate(used)}; F = [[at[v] for v in h.F[i]] for i in keep]; UV = [h.UV[i] for i in keep]; P, R, W = P[used], h.P[used], h.W[used]
    if part:
        nx = {}; cnt = {}
        for f in F:
            for u, v in zip(f, f[1:] + f[:1]): cnt[(u, v)] = 1
        for u, v in cnt:
            if (v, u) not in cnt: nx[v] = u   # 反向走，补出来的面朝外
        loops = []
        while nx:
            u = next(iter(nx)); L = []
            while u in nx: L.append(u); u = nx.pop(u)
            loops.append(L)
        L = min(loops, key=lambda l: R[l][:, 1].mean() * (1 if part == 'hand' else -1)); s = -1 if part == 'hand' else 1; c, cr = P[L].mean(0), R[L].mean(0); d = nrm(np.cross(P[L[1]] - c, P[L[0]] - c)); d = d if d @ (P[L].mean(0) - P.mean(0)) > 0 else -d; prev = L; n0 = len(P); nP, nR, nW = [], [], []
        for q, z in ((.86, .0065), (.52, .0125)):
            ring = list(range(len(P) + len(nP), len(P) + len(nP) + len(L))); nP += list(c + (P[L] - c) * q + d * z); nR += list(cr + (R[L] - cr) * q + V(0, s * z, 0)); nW += list(W[L]); k = len(L); F += [[prev[i], prev[(i + 1) % k], ring[(i + 1) % k], ring[i]] for i in range(k)]; UV += [[(2 + i, z), (3 + i, z), (3 + i, z + 1), (2 + i, z + 1)] for i in range(k)]; prev = ring
        m = len(P) + len(nP); nP.append(c + d * .0145); nR.append(cr + V(0, s * .0145, 0)); nW.append(W[L].mean(0)); F += [[prev[i], prev[(i + 1) % k], m] for i in range(k)]; UV += [[(2 + i, 5), (3 + i, 5), (2.5 + i, 6)] for i in range(k)]; P = np.r_[P, nP]; R = np.r_[R, nR]; W = np.r_[W, nW]
    if side == 'l': P = P @ MIR; F = [f[::-1] for f in F]; UV = [u[::-1] for u in UV]
    o = make(P, F, f'{hero}_{side}'); o.data.uv_layers.new(name='mh').data.foreach_set('uv', np.array([c for u in UV for c in u], np.float32).reshape(-1)); attr(o, 'rest', R); o['side'] = side; return o, h, fl, W
GAME = {'wrist': 'Hand', 'lowerarm01': 'ForeArm', 'lowerarm02': 'ForeArm'}
def game_weights(h, W, side, hero=None, part=None):
    """MakeHuman 权重换成游戏骨骼。游戏的第一指节关节在掌指关节前 4 厘米，正好是真手的近指间关节，所以近指间→1、远指间→2；拇指没有动画，跟手走"""
    s = 'Right' if side == 'r' else 'Left'; names = [s + 'Hand', s + 'ForeArm'] + [f'{s}Hand{f}{j}' for f in ('Index', 'Middle', 'Ring', 'Pinky') for j in (1, 2)]; O = np.zeros((len(W), len(names)))
    for j, b in enumerate(BONES):
        n = s + GAME.get(b, 'Hand')
        if b.startswith('finger') and b[6] != '1' and b[8] != '1': n = f"{s}Hand{('Index', 'Middle', 'Ring', 'Pinky')[int(b[6]) - 2]}{int(b[8]) - 1}"
        O[:, names.index(n)] += W[:, j]
    if part: k = 0 if part == 'hand' else 1; O[:, k] += O[:, 1 - k]; O[:, 1 - k] = 0; O[:] = np.eye(O.shape[1])[k] if part == 'arm' else O; return O, names
    # 前臂骨和手骨在待机时如果拧得太厉害，腕部混合会塌成一点，这时整只手（连腕部一截）都跟手骨走，断口藏在袖口里
    M = Rig().pose(stance(hero)) if hero else None
    if M is not None:
        R = np.linalg.inv(M[s + 'ForeArm'][:3, :3]) @ M[s + 'Hand'][:3, :3]; tw = math.degrees(math.acos(np.clip((np.trace(R) - 1) / 2, -1, 1))); print(hero, side, '前臂与手骨相对转角', round(tw), '度', '整体跟手' if tw > 105 else '混合')
        if tw > 105: O[:, 0] += O[:, 1]; O[:, 1] = 0
    return O, names
