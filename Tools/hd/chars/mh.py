"""用 MakeHuman 底模（CC0）生成贴合游戏骨架的人体。纯 numpy，不依赖 Blender。
fit(targets, M) 返回 dict：P 顶点（Blender 坐标、已摆到姿势 M）、W 权重（n×49，按 anim.BONES）、F 面、UV、分组"""
import gzip, json, os
import numpy as np
import anim
D = 'D:/Unity/_work/chars/dl/mpfb/x/data'; _b = None
def base():
    global _b
    if _b: return _b
    v, vt, F, FT, G, g = [], [], [], [], {}, None
    for l in open(D + '/3dobjs/base.obj'):
        s = l.split()
        if not s: continue
        if s[0] == 'v': v.append([float(x) for x in s[1:4]])
        elif s[0] == 'vt': vt.append([float(x) for x in s[1:3]])
        elif s[0] == 'g': g = s[1]
        elif s[0] == 'f': q = [x.split('/') for x in s[1:]]; G.setdefault(g, []).append(len(F)); F.append([int(x[0]) - 1 for x in q]); FT.append([int(x[1]) - 1 if len(x) > 1 and x[1] else 0 for x in q])
    _b = dict(v=np.array(v), vt=np.array(vt), F=F, FT=FT, G=G); return _b
def target(rel):
    o = np.zeros((len(base()['v']), 3))
    for l in gzip.open(f'{D}/targets/{rel}.target.gz', 'rt'):
        s = l.split()
        if len(s) == 4 and s[0][0] != '#': o[int(s[0])] += [float(x) for x in s[1:]]
    return o
def macro(age=.5, muscle=.5, weight=.5, height=.5):
    """返回宏观目标与权重；0.5 为中间值，age 0.5 青年、1 老年"""
    A = {'young': 1 - max(0, age - .5) * 2, 'old': max(0, age - .5) * 2}; Mu = {'minmuscle': max(0, .5 - muscle) * 2, 'maxmuscle': max(0, muscle - .5) * 2}; Mu['averagemuscle'] = 1 - sum(Mu.values()); We = {'minweight': max(0, .5 - weight) * 2, 'maxweight': max(0, weight - .5) * 2}; We['averageweight'] = 1 - sum(We.values()); hs = ('maxheight', max(0, height - .5) * 2) if height > .5 else ('minheight', max(0, .5 - height) * 2); T = []
    for a, x in A.items():
        if x: T.append((f'macrodetails/caucasian-male-{a}', x))
        for m, y in Mu.items():
            for w, z in We.items():
                if x * y * z > 0:
                    T.append((f'macrodetails/universal-male-{a}-{m}-{w}', x * y * z))
                    if hs[1]: T.append((f'macrodetails/height/male-{a}-{m}-{w}-{hs[0]}', x * y * z * hs[1]))
    return T
def _frame(x, y): x = anim.nz(x); z = anim.nz(np.cross(x, y)); return np.stack([x, np.cross(z, x), z], 1)
def fit(targets, M, fat=None):
    """fat：{骨骼: 横向缩放}"""
    b = base(); v = b['v'].copy()
    for t, k in targets: v += target(t) * k
    v = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1) * .1; rig = json.load(open(D + '/rigs/standard/rig.mixamo.json'))['bones']; wt = json.load(open(D + '/rigs/standard/weights.mixamo.json'))['weights']
    at = lambda e: v[e['vertex_indices']].mean(0) if 'vertex_indices' in e else v[sorted({i for f in b['G'][e['cube_name']] for i in b['F'][f]})].mean(0); mj = {k[10:]: at(r['head']) for k, r in rig.items()}; mt = {k[10:]: at(r['tail']) for k, r in rig.items()}; J = anim.JOINT; B = anim.BONES; fat = fat or {}
    v_n = len(v); W = np.zeros((v_n, len(B)))
    alias = {'LeftHandThumb3': 'LeftHandThumb2', 'LeftHandPinky3': 'LeftHandPinky2', 'RightHandPinky3': 'RightHandPinky2'}
    kids = {'Hips': 'Spine', 'Spine': 'Spine1', 'Spine1': 'Spine2', 'Spine2': 'Neck', 'Neck': None, 'Head': None}
    for s in ('Left', 'Right'): kids.update({s + 'Shoulder': s + 'Arm', s + 'Arm': s + 'ForeArm', s + 'ForeArm': s + 'Hand', s + 'UpLeg': s + 'Leg', s + 'Leg': s + 'Foot', s + 'Foot': s + 'ToeBase', s + 'ToeBase': None})
    X = {}; ground = v[sorted({i for f in b['G']['body'] for i in b['F'][f]}), 2].min()
    for k in list(rig):
        n = k[10:]; h, t = mj[n], mt[n]; s = n[:4] if n[0] == 'L' else n[:5]; bone = alias.get(n, n)
        if bone not in J: continue
        if 'HandThumb' in n or 'HandI' in n or 'HandM' in n or 'HandR' in n or 'HandP' in n or n.endswith('Hand'): continue   # 手整体处理
        c = kids.get(n); H = J[n]
        if c is None: R, S = np.eye(3), np.ones(3)
        elif n in ('Hips', 'Spine', 'Spine1', 'Spine2'): c0 = mj[c]; R = np.eye(3); S = np.array([1, 1, (J[c][2] - H[2]) / (c0[2] - h[2])])
        elif n.endswith('Foot'): R = np.eye(3); k_ = (J[n][2]) / (h[2] - ground); S = np.array([1., 1., k_])   # 脚底落在 z=0
        else:
            c0 = mj[c]; q = anim.qmat(anim.fromto(c0 - h, J[c] - H)); L = np.linalg.norm(J[c] - H) / np.linalg.norm(c0 - h); d = anim.nz(J[c] - H); f = fat.get(n.replace('Left', '').replace('Right', ''), 1); R = (np.eye(3) * f + np.outer(d, d) * (L - f)) @ q; S = np.ones(3)
        A = np.eye(4); A[:3, :3] = R @ np.diag(S); A[:3, 3] = H - A[:3, :3] @ h; X[n] = A
    for s in ('Left', 'Right'):   # 头颈与手：按两个方向对齐整块
        X[s + 'ToeBase'] = X[s + 'Foot']; h = mj[s + 'Hand']; mid, idx, pin = mj[s + 'HandMiddle1'], mj[s + 'HandIndex1'], mj[s + 'HandPinky1']; H = J[s + 'Hand']; f0 = _frame(mid - h, idx - pin); f1 = _frame(J[s + 'HandMiddle1'] - H, J[s + 'HandIndex1'] - J[s + 'HandRing1']); L = np.linalg.norm(J[s + 'HandMiddle1'] - H) / np.linalg.norm(mid - h); k = 1 + (L - 1) * .35; A = np.eye(4); A[:3, :3] = f1 @ np.diag([L, k, k]) @ f0.T; A[:3, 3] = H - A[:3, :3] @ h; X[s + 'Hand'] = A
        for fg in ('Index', 'Middle', 'Ring', 'Pinky'):
            for i in (1, 2, 3):
                n = f'{s}Hand{fg}{i}'; bn = alias.get(n, n); h = mj[n]; e = mt[n] if i == 3 else mj[f'{s}Hand{fg}{i + 1}']; root = J[f'{s}Hand{fg}1']; base0 = mj[f'{s}Hand{fg}1']; x1 = f1[:, 0]; up = f1[:, 2]
                if i == 1: tip = np.linalg.norm(mt[f'{s}Hand{fg}3'] - base0); pos = root
                q = _frame(e - h, f0[:, 1]); q1 = _frame(x1, f1[:, 1]); A = np.eye(4); A[:3, :3] = q1 @ np.diag([1.06, 1.06, 1.06]) @ q.T; A[:3, 3] = pos - A[:3, :3] @ h; X[n] = A; pos = pos + x1 * np.linalg.norm(e - h) * 1.06
        for i in (1, 2, 3): X[f'{s}HandThumb{i}'] = X[s + 'Hand']
    # 头：按颈根到头顶整体平移
    nk = np.eye(4); nk[:3, 3] = J['Neck'] - mj['Neck']; nk[2, 3] = J['Neck'][2] - mj['Neck'][2]; X['Neck'] = nk; X['Head'] = nk.copy()
    T = np.zeros((v_n, 4, 4)); w = np.zeros(v_n)
    for k, lst in wt.items():
        n = k[10:]
        if n not in X: continue
        a = np.array(lst); i = a[:, 0].astype(int); bn = alias.get(n, n); P_ = M[bn] @ X[n]; T[i] += a[:, 1][:, None, None] * P_; w[i] += a[:, 1]; W[i, B.index(bn)] += a[:, 1]
    no = w < 1e-6; w[no] = 1; T /= w[:, None, None]; W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    # 躯干和肩部的变换沿网格扩散几步，去掉各骨骼缩放不同造成的台阶；手和头保持原样
    E = np.array(sorted({(min(f[i], f[i - 1]), max(f[i], f[i - 1])) for g in ('body', 'helper-tights') for k in b['G'][g] for f in [b['F'][k]] for i in range(len(f))})); keep = W[:, [i for i, n in enumerate(B) if 'Hand' in n]].sum(1) + W[:, B.index('Head')]; soft = np.clip(1 - keep * 1.5, 0, 1)[:, None] * ~no[:, None]; dg = np.bincount(E.ravel(), minlength=v_n).clip(1)[:, None]
    def spread(X_, n_):
        Y = X_.reshape(v_n, -1)
        for _ in range(n_): a_ = np.zeros_like(Y); np.add.at(a_, E[:, 0], Y[E[:, 1]]); np.add.at(a_, E[:, 1], Y[E[:, 0]]); Y = Y + (a_ / dg - Y) * soft * .7
        return Y.reshape(X_.shape)
    T = spread(T, 14); W = spread(W, 6); W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    P = np.einsum('nij,nj->ni', T[:, :3, :3], v) + T[:, :3, 3]; P[no] = v[no]
    return dict(P=P, W=W, F=b['F'], FT=b['FT'], vt=b['vt'], G=b['G'], free=no, rest=v, mj=mj)
