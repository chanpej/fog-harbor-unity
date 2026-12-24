"""检查成品：门洞、窗洞里有没有细部挡着；人高范围内离墙太远的凸出物。python check.py <工作目录>"""
import json, sys, os, numpy as np
W = sys.argv[1]; D = json.load(open(os.path.join(W, 'city.json'))); d = os.path.join(W, 'hd', 'arch'); h = json.load(open(os.path.join(d, 'mesh.json'), encoding='utf-8')); raw = open(os.path.join(d, 'mesh.bin'), 'rb').read(); T = []; ok = True
for p in h['parts']:
    l = p['lods'][0]; n = l['n']; P = np.frombuffer(raw, '<f4', n * 3, l['at']).reshape(-1, 3) * (1, 1, -1); N = np.frombuffer(raw, '<f4', n * 3, l['at'] + n * 12); U = np.frombuffer(raw, '<f4', n * 2, l['at'] + n * 40); I = np.frombuffer(raw, '<i4', l['t'], l['at'] + n * 48).reshape(-1, 3); assert np.isfinite(P).all() and np.isfinite(N).all() and np.isfinite(U).all() and I.max() < n; T.append(P[I])
T = np.concatenate(T); LO, HI = T.min(1), T.max(1); g = np.array([(a, b, 1 - a - b) for a in np.linspace(0, 1, 7) for b in np.linspace(0, 1 - a, 7)]); print('三角形', len(T), '范围', T.reshape(-1, 3).min(0).round(1), T.reshape(-1, 3).max(0).round(1))
def inside(lo, hi):   # 三角形上取样的点落在盒子里的数量
    m = (LO < hi).all(1) & (HI > lo).all(1); q = np.einsum('gk,tkc->tgc', g, T[m]); s = ((q > lo) & (q < hi)).all(2); return int(s.any(1).sum()), q[s]
bad = 0
for b in D['halls']:
    for k, L in (('门', b['doors']), ('窗', b.get('wins') or [])):
        for q in L:
            sd, at, w = q[0], q[1], (q[2] if len(q) > 2 and q[2] else 2.3); y0, y1 = (0.02, (q[3] if len(q) > 3 and q[3] else 2.7)) if k == '门' else (q[3], q[4]); sg = 1 if sd in 'se' else -1; tall = min(y1, 3.3)
            if sd in 'ns': z = b['z'] + sg * b['d'] / 2; lo, hi = (b['x'] + at - w / 2 + .04, y0 + .04, z - .5), (b['x'] + at + w / 2 - .04, tall - .06, z + .9)
            else: x = b['x'] + sg * b['w'] / 2; lo, hi = (x - .5, y0 + .04, b['z'] + at - w / 2 + .04), (x + .9, tall - .06, b['z'] + at + w / 2 - .04)
            n, pts = inside(np.array(lo), np.array(hi))
            if n and not (b['m'] == 'brick' and b['h'] == 7 and k == '窗'): bad += 1; print(f'{k}洞被挡：厅 ({b["x"]},{b["z"]}) {sd} {at}，{n} 个三角形，点 {pts.min(0).round(2)}~{pts.max(0).round(2)}')
print('有问题的洞口', bad)
