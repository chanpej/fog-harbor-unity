"""低模拼装：在“墙面局部坐标”（x 右、y 上、z 朝墙外，米）里摆模块件，贴图从四张图版里取；最后直接写 mesh.json/mesh.bin。
全局坐标用网页版的（右手系，z 与 Unity 相反），写文件时换算。只用 numpy，不需要 Blender，格式与 fog.export 一致。"""
import json, math, os, random
import numpy as np
SHEETS = ['stone', 'wm', 'panel', 'cut', 'street', 'soft']; RECT = {}; WHERE = {}; IV = 2 / 2048
FAR = {'S': 19, 'P': 25, 'M': 38, 'L': 75, 'R': 150}; CELL = {'S': 20, 'P': 18, 'M': 26, 'L': 40, 'R': 60}
def load(tmp):
    for s in SHEETS:
        for k, r in json.load(open(os.path.join(tmp, s + '.json'))).items(): assert k not in RECT, k; RECT[k] = r; WHERE[k] = SHEETS.index(s)
def rot(ax, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return {'x': np.array([[1, 0, 0], [0, c, s], [0, -s, c]]), 'y': np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]), 'z': np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])}[ax]
class F:   # 坐标架：R 的三行是 右、上、外
    def __init__(s, o, R): s.o = np.array(o, float); s.R = np.array(R, float)
    def at(s, x=0, y=0, z=0): return F(s.o + np.array([x, y, z]) @ s.R, s.R)
    def turn(s, ax, deg): return F(s.o, rot(ax, deg) @ s.R)
    def side(s, e): return s.turn('y', 90 * e)   # 朝向局部 ±x 的面
    def w(s, p): return s.o + np.asarray(p, float) @ s.R
def wall(x, y, z, nx, nz): return F((x, y, z), [(nz, 0, -nx), (0, 1, 0), (nx, 0, nz)])
class City:
    def __init__(s): s.b = {}; s.tier = 'S'; s.R = random.Random(1); s.stat = {}; s.tag = None; s.anchor = None; s.poi = {}; s.fresh = False; s.pale = False
    def emit(s, m, f, P, UV, T, Nn=None, face=None):
        """P 局部坐标，T 三角形，Nn 局部法线（缺省按面）；face 给出朝向时自动翻正三角形"""
        P = np.asarray(P, float); T = np.asarray(T, int); UV = np.asarray(UV, float)
        if face is not None: q = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]) @ np.asarray(face, float) < 0; T = np.where(q[:, None], T[:, [0, 2, 1]], T)
        if Nn is None: a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; n = np.cross(b - a, c - a); Nn = np.zeros_like(P); [np.add.at(Nn, T[:, k], n) for k in range(3)]
        Nn = np.asarray(Nn, float); Nn = Nn / np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-9); W = f.w(P)
        if s.fresh: s.fresh = False; s.poi.setdefault(s.tag, []).append([round(float(q), 2) for q in (*f.o, *f.R[2])])   # 记下每件的位置，检查时好找机位
        c = s.anchor if s.anchor is not None else W.mean(0); q = CELL[s.tier]; key = (s.tier, m, math.floor(c[0] / q), math.floor(c[2] / q)); s.b.setdefault(key, []).append((W, Nn @ f.R, UV, T)); s.stat[s.tag] = s.stat.get(s.tag, 0) + len(T)
    # ----- 基本件 -----
    def st(s, n):   # 条带名或 (条带名, v0, v1) → 名字和贴图 v 范围
        n, a, b = n if isinstance(n, tuple) else (n, 0, 1); n = n if n in RECT else n[:-2]; n = 'ashL' if s.pale and n in ('ash', 'smooth', 'mould', 'dentil', 'egg') else n; r = RECT[n]; h = r[3] - r[1] - 2 * IV; return n, r[1] + IV + h * a, r[1] + IV + h * b
    def uvs(s, name, u0, u1, v0=0, v1=1):   # 条带：u 用米，v 用 0~1
        name, a, b = s.st(name); return u0 / 4, u1 / 4, a + (b - a) * v0, a + (b - a) * v1
    def quad(s, f, a, b, c, d, name, u0=0, u1=1, v0=0, v1=1):
        x0, x1, y0, y1 = s.uvs(name, u0, u1, v0, v1); s.emit(WHERE[s.st(name)[0]], f, [a, b, c, d], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(0, 1, 2), (0, 2, 3)])
    def mold(s, f, segs, x0, x1, m0=0, m1=0, caps='', cap='smooth', u=None):
        """沿局部 x 拉伸剖面。segs：[(y,z), 条带, (y,z), 条带, (y,z)…]，从下往外再往上；m0/m1 是两端随 z 外伸的斜接系数；caps 含 l/r 时封端"""
        pts = segs[::2]; st = segs[1::2]; u = s.R.random() * 4 if u is None else u; zb = 0
        for (y0, z0), n, (y1, z1) in zip(pts, st, pts[1:]):
            if n is None: continue
            n, va, vb = s.st(n); P = [(x0 - m0 * z0, y0, z0), (x1 + m1 * z0, y0, z0), (x1 + m1 * z1, y1, z1), (x0 - m0 * z1, y1, z1)]; s.emit(WHERE[n], f, P, [((u + p[0] - x0) / 4, v) for p, v in zip(P, (va, va, vb, vb))], [(0, 1, 2), (0, 2, 3)])
        for c in caps:
            x, q = (x0, -1) if c == 'l' else (x1, 1); y0 = min(p[0] for p in pts); y1 = max(p[0] for p in pts); r = RECT[cap]; P = [(x, y, z) for y, z in pts] + [(x, pts[-1][0], 0), (x, pts[0][0], 0)]; h = max(y1 - y0, .05); k = (r[3] - r[1] - 2 * IV) / max(h, r[5]); UV = [(u / 4 + p[2] / 4, r[1] + IV + (p[1] - y0) * k) for p in P]; ce = np.mean(P, 0); n = len(P); P.append(tuple(ce)); UV.append(tuple(np.mean(UV, 0))); T = [(n, a, (a + 1) % n) if q > 0 else (n, (a + 1) % n, a) for a in range(n)]
            # 剖面从下到外到上，从 +x 看是顺时针还是逆时针由 q 决定
            s.emit(WHERE[cap], f, P, UV, [(a, c_, b_) for a, b_, c_ in T], [(q, 0, 0)] * len(P))
    def frame(s, f, x0, y0, x1, y1, segs, sides='brtl'):
        """相框式边框：segs=[(向内距离,z), 条带, …]，从外侧根部绕到内侧根部"""
        pts = segs[::2]; st = segs[1::2]; c = [(x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)]
        for k, sd in enumerate('brtl'):
            if sd not in sides: continue
            a, b = c[k], c[(k + 1) % 4]; ma, mb = 'brtl'[k - 1] in sides, 'brtl'[(k + 1) % 4] in sides; L = abs(b[0] - a[0]) + abs(b[1] - a[1]); u = s.R.random() * 4
            for (d0, z0), n, (d1, z1) in zip(pts, st, pts[1:]):
                if n is None: continue
                n, va, vb = s.st(n); pt = lambda q, m, d, z: (q[0] + q[2] * (d if (m or k % 2) else 0), q[1] + q[3] * (d if (m or k % 2 == 0) else 0), z); P = [pt(a, ma, d0, z0), pt(b, mb, d0, z0), pt(b, mb, d1, z1), pt(a, ma, d1, z1)]; s.emit(WHERE[n], f, P, [((u + d0) / 4, va), ((u + L - d0) / 4, va), ((u + L - d1) / 4, vb), ((u + d1) / 4, vb)], [(0, 1, 2), (0, 2, 3)])
    def box(s, f, x0, x1, y0, y1, z0, z1, n, sd=None, faces='flrud', v=(0, 1), u=None):
        """六面条带盒：f 前 b 后 l 左 r 右 u 上 d 下"""
        sd = sd or n; Q = {'f': ((x0, y0, z1), (1, 0, 0), (0, 1, 0)), 'b': ((x1, y0, z0), (-1, 0, 0), (0, 1, 0)), 'r': ((x1, y0, z1), (0, 0, -1), (0, 1, 0)), 'l': ((x0, y0, z0), (0, 0, 1), (0, 1, 0)), 'u': ((x0, y1, z1), (1, 0, 0), (0, 0, -1)), 'd': ((x0, y0, z0), (1, 0, 0), (0, 0, 1))}; D = (x1 - x0, y1 - y0, z1 - z0); u = s.R.random() * 4 if u is None else u
        for k in faces:
            o, a, b = Q[k]; la = sum(abs(p) * q for p, q in zip(a, D)); lb = sum(abs(p) * q for p, q in zip(b, D)); nm = n if k in 'fb' else sd; nm, a_, b_ = s.st(nm); va, vb = a_ + (b_ - a_) * v[0], a_ + (b_ - a_) * v[1]; P = [np.array(o) + np.array(a) * i * la + np.array(b) * j * lb for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))]
            UV = [((u + i * la) / 4, va + (vb - va) * j) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))] if la >= lb else [((u + j * lb) / 4, vb + (va - vb) * i) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))]; s.emit(WHERE[nm], f, P, UV, [(0, 1, 2), (0, 2, 3)])
    def card(s, f, x0, y0, x1, y1, z, name, mir=False, crop=(0, 0, 1, 1), z1=None, back=False):   # 单件图；镂空材质自带双面
        r = RECT[name]; i = .5 / 2048; u0, u1 = r[0] + (r[2] - r[0]) * crop[0] + i, r[0] + (r[2] - r[0]) * crop[2] - i; v0, v1 = r[1] + (r[3] - r[1]) * crop[1] + i, r[1] + (r[3] - r[1]) * crop[3] - i; z1 = z if z1 is None else z1
        if mir: u0, u1 = u1, u0
        s.emit(WHERE[name], f, [(x0, y0, z), (x1, y0, z), (x1, y1, z1), (x0, y1, z1)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], [(0, 1, 2), (0, 2, 3)])
        if back: s.emit(WHERE[name], f, [(x1, y0, z), (x0, y0, z), (x0, y1, z1), (x1, y1, z1)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], [(0, 1, 2), (0, 2, 3)])
    def poly(s, f, pts, name, scale=1, u=0, n=None):   # 平面多边形（凸），条带贴图平面投影，v 夹在条带内
        r = RECT[name]; y0 = min(p[1] for p in pts); h = max(max(p[1] for p in pts) - y0, 1e-3); k = (r[3] - r[1] - 2 * IV) / max(h, 1e-3) if h > r[5] * .7 else (r[3] - r[1] - 2 * IV) / r[5]; s.emit(WHERE[name], f, pts, [((u + p[0]) / 4, r[1] + IV + (p[1] - y0) * k) for p in pts], [(0, a, a + 1) for a in range(1, len(pts) - 1)], face=n)
    def tube(s, f, path, r, name, n=6, v=(0, 1), cap=False, close=False):
        P = np.asarray([p[:3] for p in path], float); rs = np.array([r * (p[3] if len(p) > 3 else 1) for p in path]); m = len(P); T = np.gradient(P, axis=0) if not close else np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); up = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([0, 1., 0]); A = []
        for t in T: up = up - t * (up @ t); up /= np.linalg.norm(up); A.append(up)
        A = np.array(A); B = np.cross(T, A); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); u = s.R.random() * 4; name, a_, b_ = s.st(name); va, vb = a_ + (b_ - a_) * v[0], a_ + (b_ - a_) * v[1]; V, N, U = [], [], []
        for i in range(m):
            for k in range(n + 1): a = k / n * 2 * math.pi; d = A[i] * math.cos(a) + B[i] * math.sin(a); V.append(P[i] + d * rs[i]); N.append(d); U.append(((u + L[i]) / 4, va + (vb - va) * k / n))
        W = n + 1; I = [t for i in range(m - 1) for k in range(n) for t in ((i * W + k, i * W + k + 1, (i + 1) * W + k + 1), (i * W + k, (i + 1) * W + k + 1, (i + 1) * W + k))]; s.emit(WHERE[name], f, V, U, I, N)
        if cap:
            for i, q_ in ((0, -1), (m - 1, 1)): s.emit(WHERE[name], f, [V[i * W + k] for k in range(n)], [(u / 4 + .01 * math.cos(k), (va + vb) / 2 + .01 * math.sin(k)) for k in range(n)], [(0, a, a + 1) if q_ > 0 else (0, a + 1, a) for a in range(1, n - 1)], [T[i] * q_] * n)
    def lathe(s, f, prof, name, n=8, v=(0, 1), arc=(0, 360), us=1):   # 绕局部 y 轴；prof [(半径,y)] 从下往上
        name, a_, b_ = s.st(name); va, vb = a_ + (b_ - a_) * v[0], a_ + (b_ - a_) * v[1]; L = np.concatenate([[0], np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(prof, prof[1:])])]); L /= max(L[-1], 1e-6); u = s.R.random() * 4; R = max(p[0] for p in prof); per = max(.25, round(2 * math.pi * R * us * 4) / 4)
        for j, (a, b) in enumerate(zip(prof, prof[1:])):
            V, N, U = [], [], []; dr, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dr, dy) or 1
            for k in range(n + 1):
                t = math.radians(arc[0] + (arc[1] - arc[0]) * k / n); c, z = math.sin(t), math.cos(t)
                for (r, y), vv in ((a, L[j]), (b, L[j + 1])): V.append((r * c, y, r * z)); N.append((dy / l * c, -dr / l, dy / l * z)); U.append(((u + per * k / n) / 4, va + (vb - va) * vv))
            s.emit(WHERE[name], f, V, U, [t for k in range(n) for t in (([(2 * k, 2 * k + 2, 2 * k + 3)] if a[0] > 1e-5 else []) + ([(2 * k, 2 * k + 3, 2 * k + 1)] if b[0] > 1e-5 else []))], N)
    def ash(s, f, x0, x1, y0, y1, z0, z1, faces='flr', n='ash', row=.56):
        """砌石方柱：正面和侧面按层铺石块纹理，不会被拉长"""
        m = max(1, round((y1 - y0) / row)); h = (y1 - y0) / m; w, d = x1 - x0, z1 - z0
        for i in range(m):
            a, b, u = y0 + i * h, y0 + (i + 1) * h, i % 2 * .4 + (s.R.randrange(5) * .8)
            if 'f' in faces: s.quad(f, (x0, a, z1), (x1, a, z1), (x1, b, z1), (x0, b, z1), n, u, u + w)
            if 'r' in faces: s.quad(f, (x1, a, z1), (x1, a, z0), (x1, b, z0), (x1, b, z1), n, u + w, u + w + d)
            if 'l' in faces: s.quad(f, (x0, a, z0), (x0, a, z1), (x0, b, z1), (x0, b, z0), n, u - d, u)
    def terrain(s, f, xs, zs, h, name, rep=None, soft=.02):
        """高度场曲面 y=h(x,z)：油布、棚顶、干草。法线用差分算，所以很顺；贴图 v 每 rep 米重复一次"""
        nm, va, vb = s.st((name, 0, .84) if name == 'tarp' else name); rep = rep or RECT[nm][5]; e = soft; u = s.R.random() * 4
        def nn(x, z): return (-(h(x + e, z) - h(x - e, z)) / (2 * e), 1, -(h(x, z + e) - h(x, z - e)) / (2 * e))
        for a, b in zip(zs, zs[1:]):
            q = ((a - zs[0]) / rep) % 1; q = 0 if q > .999 else q; w = min(1, q + (b - a) / rep); V = [(x, h(x, z), z) for z in (a, b) for x in xs]; m = len(xs); s.emit(WHERE[nm], f, V, [((u + x) / 4, va + (vb - va) * t) for t in (q, w) for x in xs], [t for i in range(m - 1) for t in ((i, i + 1, m + i + 1), (i, m + i + 1, m + i))], [nn(x, z) for z in (a, b) for x in xs], face=(0, 1, 0))
    def slopes(s, f, y0, half, rh, L, off=.035):
        """双坡石板屋面：原网格的坡面朝里（从外面看不见），这里补上。f 在屋脊中点下方，右方向沿屋脊"""
        n = max(1, round(math.hypot(half, rh) / .66)); t = rh / half; ny, nz = half / math.hypot(half, rh), rh / math.hypot(half, rh)
        for e in (-1, 1):
            for i in range(n):
                a, b = i / n, (i + 1) / n; P = [(x, y0 + rh * v + ny * o, e * (half * (1 - v) + nz * o)) for x, v, o in ((-L / 2, a, off + .012), (L / 2, a, off + .012), (L / 2, b, off - .008), (-L / 2, b, off - .008))]; u = s.R.randrange(16) * .25; x0, x1, v0, v1 = s.uvs('slate', u, u + L); s.emit(0, f, P, [(x0, v0), (x1, v0), (x1, v1), (x0, v1)], [(0, 1, 2), (0, 2, 3)], face=(0, 1, 0))
            s.quad(f, *((-L / 2 * e, y0 - .03, e * (half + .03)), (L / 2 * e, y0 - .03, e * (half + .03)), (L / 2 * e, y0 + .05, e * (half + .03)), (-L / 2 * e, y0 + .05, e * (half + .03))), 'slate', 0, L, .0, .1)
    def ball(s, f, r, name, n=8, m=4, sy=1): s.lathe(f, [(r * math.sin(a), -r * sy * math.cos(a)) for a in np.linspace(0, math.pi, m + 1)], name, n)
    # ----- 输出 -----
    def save(s, out, mats):
        buf = bytearray(); parts = []; tot = 0; os.makedirs(out, exist_ok=True)
        for key in sorted(s.b):
            t, m, i, j = key; P = []; N = []; U = []; I = []; k = 0
            for p, n, u, q in s.b[key]: P.append(p); N.append(n); U.append(u); I.append(q + k); k += len(p)
            P, N, U, I = map(np.concatenate, (P, N, U, I)); a, b, c = I.T; e1, e2 = P[b] - P[a], P[c] - P[a]; ar = np.linalg.norm(np.cross(e1, e2), axis=1); I = I[ar > 1e-9]; a, b, c = I.T; e1, e2 = P[b] - P[a], P[c] - P[a]; d1, d2 = U[b] - U[a], U[c] - U[a]; det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; g = np.where(np.abs(det) < 1e-12, 0, 1 / np.where(det == 0, 1, det))[:, None]; tt = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) * g; bb = (e2 * d1[:, :1] - e1 * d2[:, :1]) * g; w = np.linalg.norm(np.cross(e1, e2), axis=1)[:, None]; nz = lambda x: x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-9); TT = np.zeros_like(P); BB = np.zeros_like(P)
            for q in (a, b, c): np.add.at(TT, q, nz(tt) * w); np.add.at(BB, q, nz(bb) * w)
            TT = nz(TT - N * (TT * N).sum(1, keepdims=True)); bad = np.linalg.norm(TT, axis=1) < .5; TT[bad] = nz(np.cross(N[bad], [.3, 1, .2])); sg = np.where((np.cross(N, TT) * BB).sum(1) < 0, -1., 1.); fl = np.array([1, 1, -1.]); at = len(buf)
            for x in (P * fl, N * fl, np.concatenate([TT * fl, -sg[:, None]], 1), U): buf += x.astype('<f4').tobytes()
            buf += I[:, [0, 2, 1]].astype('<i4').tobytes(); x0, z0 = P[:, 0].min(), -P[:, 2].max(); x1, z1 = P[:, 0].max(), -P[:, 2].min(); parts.append(dict(name=f'{t}{m}_{i}_{j}', mat=m, lods=[dict(n=len(P), t=int(I.size), at=at, skin=False, col=False)], box=[round(float(v), 2) for v in (x0, z0, x1, z1)], far=FAR[t])); tot += len(I)
        open(os.path.join(out, 'mesh.bin'), 'wb').write(buf); json.dump(dict(skel='', bind='', bones=[], parts=parts, mats=mats), open(os.path.join(out, 'mesh.json'), 'w', encoding='utf-8'), ensure_ascii=False); print('总三角形', tot, '部件', len(parts), 'mesh.bin MB', round(len(buf) / 1e6, 1)); s.report(parts); return parts
    def report(s, parts):   # 每隔 4 米站一个点，统计显示距离内的面数和绘制次数
        B = np.array([p['box'] for p in parts]); f = np.array([p['far'] for p in parts]); t = np.array([p['lods'][0]['t'] // 3 for p in parts]); ti = np.array([p['name'][0] for p in parts]); res = []
        for x in range(-116, 117, 4):
            for z in range(-116, 117, 4): d = np.hypot(np.maximum(0, np.maximum(B[:, 0] - x, x - B[:, 2])), np.maximum(0, np.maximum(B[:, 1] - z, z - B[:, 3]))); v = d < f; res.append((int(t[v].sum()), x, z, int(v.sum()), *[int(t[v & (ti == k)].sum()) for k in 'SPMLR']))
        res.sort(reverse=True); print('最坏位置（面数,x,z,绘制次数,近,街面,中,远,屋面）', res[:3], '中位', res[len(res) // 2][0], '最多绘制次数', max(r[3] for r in res)); print({k: v for k, v in sorted(s.stat.items(), key=lambda q: -q[1])})
