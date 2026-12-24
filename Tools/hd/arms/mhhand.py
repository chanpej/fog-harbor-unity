"""从 MakeHuman（CC0）人体上截取右手和前臂，按手骨摆姿势。结果是右手，左手由镜像得到。
局部坐标：原点在腕关节，+Y 朝指尖，+Z 朝手背，+X 朝小指一侧（右手，拇指在 -X）。单位米。"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from sim import *
MH = 'D:/Unity/_work/arms/dl/mh/'
def _obj():
    V_, T, F, g = [], [], {}, ''
    for l in open(MH + 'base.obj'):
        k = l.split()
        if not k: continue
        if k[0] == 'v': V_.append([float(x) for x in k[1:4]])
        elif k[0] == 'vt': T.append([float(x) for x in k[1:3]])
        elif k[0] == 'g': g = k[1]
        elif k[0] == 'f': F.setdefault(g, []).append([tuple(int(y) - 1 for y in x.split('/')[:2]) for x in k[1:]])
    return np.array(V_), np.array(T), F
def _target(V_, name, k=1.):
    for l in open(MH + 't/' + name + '.target'):
        if l[0] != '#' and l.strip(): a = l.split(); V_[int(a[0])] += k * np.array([float(x) for x in a[1:4]])
BONES = ['lowerarm01', 'lowerarm02', 'wrist'] + [f'metacarpal{i}' for i in (1, 2, 3, 4)] + [f'finger{f}-{j}' for f in range(1, 6) for j in (1, 2, 3)]
class Hand:
    def __init__(s, targets, scale=1.):
        P, T, F = _obj()
        for n, k in targets: _target(P, n, k)
        P = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1) * .1; sk = json.load(open(MH + 'default.mhskel')); W = json.load(open(MH + 'default_weights.mhw'))['weights']; J = {k: P[v].mean(0) for k, v in sk['joints'].items()}; s.head = {}; s.tail = {}; s.par = {}
        for b in BONES: d = sk['bones'][b + '.R']; s.head[b] = J[d['head']]; s.tail[b] = J[d['tail']]; q = (d['parent'] or '').replace('.R', ''); s.par[b] = q if q in BONES else None
        w = np.zeros((len(P), len(BONES)))
        for j, b in enumerate(BONES):
            for i, x in W.get(b + '.R', []): w[i, j] = x
        faces = [f for f in F['body'] if all(w[i].sum() > .5 for i, _ in f)]; used = sorted({i for f in faces for i, _ in f}); at = {i: k for k, i in enumerate(used)}
        s.F = [[at[i] for i, _ in f] for f in faces]; s.UV = [[T[t] for _, t in f] for f in faces]; w = w[used]; s.W = w / w.sum(1, keepdims=True); P = P[used]
        # 局部坐标系
        O = s.head['wrist']; m = {i: s.head[f'finger{i}-1'] for i in (2, 3, 4, 5)}; y = nrm(m[3] * .6 + m[4] * .4 - O); x = m[5] - m[2]; x = nrm(x - y * np.dot(x, y)); z = np.cross(x, y); R = np.stack([x, y, z])
        s.P = (P - O) @ R.T * scale; s.head = {b: R @ (p - O) * scale for b, p in s.head.items()}; s.tail = {b: R @ (p - O) * scale for b, p in s.tail.items()}; s.ax = {}
        for f in range(1, 6):   # 屈曲轴：四指取关节所在平面，拇指另给
            a, b, c, d = (s.head[f'finger{f}-1'], s.head[f'finger{f}-2'], s.head[f'finger{f}-3'], s.tail[f'finger{f}-3']); n = np.cross(b - a, d - b); n = nrm(n) if np.linalg.norm(n) > 1e-7 else V(1, 0, 0); u = nrm(d - a); base = nrm(np.cross(V(0, 0, 1), u)) * -1
            if f == 1: s.ax[f] = n; continue
            n = n if np.dot(n, base) > 0 else -n; s.ax[f] = nrm(n * .3 + base * .7)
    def pose(s, fl, ab=None, tw=None, thumb=None, cup=0):
        """fl：{指:(掌指,近指间,远指间) 度}；ab：侧摆（正值朝小指）；thumb：三节各自的旋转向量（度，局部坐标）；cup：掌心收拢"""
        ab = ab or {}; tw = tw or {}; G = {}
        def rv(v): v = np.array(v, float); a = np.linalg.norm(v); return np.eye(3) if a < 1e-9 else axis(math.radians(a), v)
        for b in BONES:
            R = np.eye(3)
            if b.startswith('finger'):
                f, j = int(b[6]), int(b[8])
                if f == 1: R = rv(thumb[j - 1]) if thumb else R
                else:
                    a = s.ax[f]; R = axis(math.radians(-fl.get(f, (0, 0, 0))[j - 1]), a)
                    if j == 1: R = axis(math.radians(-ab.get(f, 0)), V(0, 0, 1)) @ R @ axis(math.radians(tw.get(f, 0)), nrm(s.tail[b] - s.head[b]))
            elif b == 'metacarpal4' and cup: R = axis(math.radians(-cup), V(1, 0, 0))
            elif b == 'metacarpal3' and cup: R = axis(math.radians(-cup * .5), V(1, 0, 0))
            L = np.eye(4); L[:3, :3] = R; L[:3, 3] = s.head[b] - R @ s.head[b]; G[b] = (G[s.par[b]] if s.par[b] else np.eye(4)) @ L
        return G
    def skin(s, G, idx=None):
        """对偶四元数蒙皮，弯曲处不塌"""
        P = s.P if idx is None else s.P[idx]; W = s.W if idx is None else s.W[idx]; Q = np.array([_q(G[b][:3, :3]) for b in BONES])
        for i, b in enumerate(BONES):   # 符号沿骨骼链对齐，手指总弯曲超过 180 度也不会翻
            if s.par[b] and Q[i] @ Q[BONES.index(s.par[b])] < 0: Q[i] *= -1
        T = np.array([G[b][:3, 3] for b in BONES]); D = .5 * _qm(np.c_[np.zeros(len(T)), T], Q); q = W @ Q; d = W @ D; n = np.linalg.norm(q, axis=1, keepdims=True); q /= n; d /= n
        t = 2 * _qm(d, q * [1, -1, -1, -1])[:, 1:]; u = q[:, 1:]; c = np.cross(u, P); return P + 2 * (q[:, :1] * c + np.cross(u, c)) + t
    def mesh(s, P, name='hand', mirror=False):
        P = P * [-1, 1, 1] if mirror else P; F = [f[::-1] for f in s.F] if mirror else s.F; U = [u[::-1] for u in s.UV] if mirror else s.UV; m = bpy.data.meshes.new(name); m.from_pydata(P.tolist(), [], F); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); m.uv_layers.new(name='mh').data.foreach_set('uv', np.array([c for f in U for c in f]).reshape(-1)); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))
        for j, b in enumerate(BONES):
            g = o.vertex_groups.new(name=b)
            for i in np.nonzero(s.W[:, j] > 1e-3)[0]: g.add([int(i)], float(s.W[i, j]), 'REPLACE')
        return o
def _q(R):
    t = np.trace(R)
    if t > 0: r = math.sqrt(1 + t) * 2; return np.array([r / 4, (R[2, 1] - R[1, 2]) / r, (R[0, 2] - R[2, 0]) / r, (R[1, 0] - R[0, 1]) / r])
    i = int(np.argmax(np.diag(R))); j, k = (i + 1) % 3, (i + 2) % 3; r = math.sqrt(1 + R[i, i] - R[j, j] - R[k, k]) * 2; q = np.zeros(4); q[0] = (R[k, j] - R[j, k]) / r; q[1 + i] = r / 4; q[1 + j] = (R[j, i] + R[i, j]) / r; q[1 + k] = (R[k, i] + R[i, k]) / r; return q
def _qm(a, b):
    w, x, y, z = np.moveaxis(np.asarray(a), -1, 0); W, X, Y, Z = np.moveaxis(np.asarray(b), -1, 0); return np.stack([w * W - x * X - y * Y - z * Z, w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W], -1)
YOUNG = [('caucasian-male-young', 1), ('universal-male-young-averagemuscle-averageweight', 1)]
BONY = [('caucasian-male-old', .6), ('caucasian-male-young', .4), ('universal-male-old-minmuscle-minweight', 1), ('r-hand-fingers-length-incr', .55), ('r-hand-fingers-diameter-decr', .8)]
BIG = [('caucasian-male-young', 1), ('universal-male-young-maxmuscle-averageweight', 1)]
OLD = [('caucasian-male-old', 1), ('universal-male-old-averagemuscle-averageweight', .5), ('universal-male-old-averagemuscle-minweight', .5)]
THIN = [('caucasian-male-old', .6), ('caucasian-male-young', .4), ('universal-male-old-minmuscle-minweight', 1)]
def shot(path, target=(0, .1, 0), eye=(0, .1, .5), up=(0, 1, 0), ang=30, size=(700, 700), samples=12):
    s = bpy.context.scene; c = bpy.data.objects.get('sc') or bpy.data.objects.new('sc', bpy.data.cameras.new('sc'))
    if c.name not in s.collection.objects: s.collection.objects.link(c)
    f = nrm(V(*target) - V(*eye)); r = nrm(np.cross(f, V(*up))); u = np.cross(r, f); c.matrix_world = Matrix(np.c_[np.r_[np.stack([r, u, -f], 1), [[0, 0, 0]]], [*eye, 1]].tolist()); c.data.angle = math.radians(ang); c.data.clip_start = .01; s.camera = c; s.render.resolution_x, s.render.resolution_y = size; render(path, samples)
