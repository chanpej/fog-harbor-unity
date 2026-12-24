"""游戏骨架的离线复刻（与 Body.cs/Moves.cs 同一套算法）：走跑待机动画 + 双手反向动力学，用来在 Blender 里检查蒙皮。
内部用 Unity 坐标，skin(...) 返回 Blender 空间的蒙皮矩阵 {骨骼名: 4x4}，作用在绑定姿势（T 形）上。"""
import json, math, os
import numpy as np
SA = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'Assets', 'StreamingAssets'))
SA = SA if os.path.exists(os.path.join(SA, 'bodies.json')) else os.environ.get('FOG_REF', 'D:/Unity/_work/ref')   # 参考模型已从成品里移走，和 fog.pack 同样回退
H = json.load(open(os.path.join(SA, 'bodies.json'), encoding='utf-8')); RAW = open(os.path.join(SA, 'bodies.bin'), 'rb').read()
C4 = np.array([[-1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]); C4i = np.linalg.inv(C4)
V = lambda *a: np.array(a, float)
def nz(v): return v / max(np.linalg.norm(v), 1e-9)
def qmul(a, b): x, y, z, w = a; X, Y, Z, W = b; return V(w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W, w * W - x * X - y * Y - z * Z)
def qinv(q): return V(-q[0], -q[1], -q[2], q[3])
def qmat(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def mq(m):
    t = np.trace(m)
    if t > 0: s = math.sqrt(t + 1) * 2; return V((m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4)
    i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1 + m[i, i] - m[j, j] - m[k, k], 1e-12)) * 2; q = V(0, 0, 0, (m[k, j] - m[j, k]) / s); q[i] = s / 4; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s; return q
def aa(a, ax): ax = nz(np.asarray(ax, float)); s = math.sin(a / 2); return V(*(ax * s), math.cos(a / 2))
def slerp(a, b, t):
    d = a @ b
    if d < 0: b = -b; d = -d
    if d > .9995: q = a + (b - a) * t; return q / np.linalg.norm(q)
    o = math.acos(min(d, 1)); return (a * math.sin((1 - t) * o) + b * math.sin(t * o)) / math.sin(o)
def fromto(a, b):
    a, b = nz(a), nz(b); c = np.cross(a, b); w = 1 + a @ b
    if w < 1e-6: return aa(math.pi, np.cross(a, V(0, 1, 0) if abs(a[1]) < .9 else V(1, 0, 0)))
    q = V(*c, w); return q / np.linalg.norm(q)
def look(f, u=V(0, 1, 0)): z = nz(f); x = nz(np.cross(u, z)); return mq(np.stack([x, np.cross(z, x), z], 1))   # Unity 的 LookRotation
def fl(at, n): return np.frombuffer(RAW, np.float32, n, at).astype(float)
def web(e, at=0): m = np.array(e[at:at + 16], float).reshape(4, 4).T; F = np.diag([1, 1, -1, 1.]); return F @ m @ F   # 网页版矩阵 -> Unity
def hx(q): return V(-q[0], -q[1], q[2], q[3])
CL = {}
for c in H['clips']:
    R = {}; P = None
    for t in c['tracks']:
        if t['k'] == 'quaternion': v = fl(t['vals'], t['n'] * 4).reshape(-1, 4); v[:, :2] *= -1; R[t['node']] = (fl(t['times'], t['n']), v)
        elif t['k'] == 'position' and t['node'] == 'Hips': v = fl(t['vals'], t['n'] * 3).reshape(-1, 3); v[:, 2] *= -1; P = (fl(t['times'], t['n']), v)
    CL[c['name']] = (c['dur'], R, P)
def samp(tr, x): t, v = tr; i = int(np.clip(np.searchsorted(t, x, 'right') - 1, 0, len(t) - 2)); return v[i], v[i + 1], float(np.clip((x - t[i]) / (t[i + 1] - t[i]), 0, 1))
INV = {b: web(s['inv'], i * 16) for s in H['skels'] if s['name'] == 'body' for i, b in enumerate(s['bones'])}; BONES = list(INV)
BIND = {b: C4 @ np.linalg.inv(m) @ C4i for b, m in INV.items()}   # Blender 空间里每根骨骼的绑定矩阵（含 0.01 缩放）
JOINT = {b: m[:3, 3].copy() for b, m in BIND.items()}
REST = {   # Moves.cs 里的持械姿势：位置、握持物方向、指关节方向
    'warden': dict(r=(.23, -.19, .46, -.16, .86, .48, 0, -.5, .85), l=(-.25, -.25, .38, .5, .4, .7, .3, -.3, .8), oR=0, oL=.35),
    'rivet': dict(r=(.31, -.25, .4, -.84, .36, .4, .2, -.4, .8), l=(.31 - .252, -.25 + .108, .4 + .12, -.84, .36, .4, .2, -.4, .8), oR=0, oL=0),
    'binder': dict(r=(.23, -.19, .47, -1, .1, .25, .15, .85, .5), l=(-.2, -.2, .45, -1, 0, .1, .25, .05, .95), oR=.85, oL=.7),
    'lantern': dict(r=(.23, -.19, .47, -1, .15, .2, .1, .8, .55), l=(-.27, -.07, .52, 1, 0, .1, 0, -.3, 1), oR=.8, oL=0),
    'windup': dict(r=(.36, -.08, .3, .75, .62, -.15, -.4, .5, .75), l=(-.25, -.25, .38, .5, .4, .7, .3, -.3, .8), oR=0, oL=.35, twist=.35),
    'slash': dict(r=(-.24, -.24, .42, -.95, -.12, .3, -.35, -.2, -.9), l=(-.25, -.25, .38, .5, .4, .7, .3, -.3, .8), oR=0, oL=.35, twist=-.4),
    'hammer': dict(r=(.34, -.1, .18, .6, .78, -.35, -.3, .5, .75), l=(.34 + .18, -.1 + .234, .18 - .105, .6, .78, -.35, -.3, .5, .75), oR=0, oL=0, twist=.6)}
class Rig:
    def __init__(s):
        s.N = H['nodes']; s.i = {n['name']: k for k, n in enumerate(s.N)}; s.par = [n['parent'] for n in s.N]; s.rest()
    def rest(s): s.p = [V(n['p'][0], n['p'][1], -n['p'][2]) for n in s.N]; s.q = [hx(n['q']) for n in s.N]; s.s = [n['s'][0] for n in s.N]
    def W(s, n):
        k = s.i[n] if isinstance(n, str) else n
        if k < 0: return V(0, 0, 0), V(0, 0, 0, 1), 1.
        P, Q, S = s.W(s.par[k]); return P + qmat(Q) @ (s.p[k] * S), qmul(Q, s.q[k]), S * s.s[k]
    def pos(s, n): return s.W(n)[0]
    def setrot(s, n, q): k = s.i[n]; s.q[k] = qmul(qinv(s.W(s.par[k])[1]), q)
    def turn(s, n, q): s.setrot(n, qmul(q, s.W(n)[1]))
    def play(s, mix):
        acc, aw = {}, {}; hip, hw = V(0, 0, 0), 0
        for n, t, w in mix:
            if w < .01: continue
            d, R, P = CL[n]; x = t % d
            for b, tr in R.items():
                a, c, k = samp(tr, x); q = slerp(a, c, k); aw[b] = aw.get(b, 0) + w; acc[b] = q if aw[b] == w else slerp(acc[b], q, w / aw[b])
            a, c, k = samp(P, x); hip = hip + (a + (c - a) * k) * w; hw += w
        for b, q in acc.items():
            if b in s.i: s.q[s.i[b]] = q
        if hw: s.p[s.i['Hips']] = hip / hw
    def reach(s, sd, target, pole, hand):
        a, b, c = s.pos(sd + 'Arm'), s.pos(sd + 'ForeArm'), s.pos(sd + 'Hand'); l1, l2 = np.linalg.norm(a - b), np.linalg.norm(b - c); d = target - a; l = min(max(np.linalg.norm(d), .08), (l1 + l2) * .995); d = nz(d)
        cs = np.clip((l1 * l1 + l * l - l2 * l2) / (2 * l1 * l), -1, 1); sd_ = nz(pole - d * (pole @ d)); el = a + d * l1 * cs + sd_ * l1 * math.sqrt(1 - cs * cs); end = a + d * l; s.turn(sd + 'Arm', fromto(b - a, el - a)); b, c = s.pos(sd + 'ForeArm'), s.pos(sd + 'Hand'); s.turn(sd + 'ForeArm', fromto(c - b, end - b)); s.setrot(sd + 'Hand', hand)
    def curl(s, sd, op):
        for f in ('Index', 'Middle', 'Ring', 'Pinky'):
            for i in (1, 2, 3):
                n = f'{sd}Hand{f}{i}'
                if n in s.i: s.q[s.i[n]] = aa((.95 if i == 1 else 1.15) * (1 - op) + .12 * op * i, V(0, 0, 1))
    def hands(s, st, F=V(0, 0, 1), R=V(1, 0, 0), U=V(0, 1, 0), flare=.75):
        o = (s.pos('LeftArm') + s.pos('RightArm')) * .5 + U * .17; s.curl('Right', st['oR']); s.curl('Left', st['oL'])
        for sd, h, left in (('Right', st['r'], 0), ('Left', st['l'], 1)):
            At = o + R * h[0] + U * h[1] + F * h[2]; B = nz(R * h[3] + U * h[4] + F * h[5]); K = R * h[6] + U * h[7] + F * h[8]; K = nz(K - B * (K @ B)); back = np.cross(B, K) * (-1 if left else 1); Y = nz(K * .92 - B * .39); s.reach(sd, At - K * .085 + back * .022, U * -.8 + R * flare * (-1 if left else 1), look(np.cross(back, Y), Y))
    def pose(s, stance=None, speed=0, t=0, crouch=0, legs=None):
        """按 Actor.Tick 摆姿势；speed 米/秒，t 是对应动画的时间"""
        s.rest(); v = speed; c1 = lambda x: min(max(x, 0), 1); s.play([('Idle', t, c1(1 - v / 1.4)), ('Walk', t, c1(v / 1.6) * c1((4.2 - v) / 2)), ('Run', t, c1((v - 2.2) / 2))]); R = V(1, 0, 0); hunch = .06 + crouch * .4; tw = (stance or {}).get('twist', 0)
        if crouch:
            for sd in ('Left', 'Right'): s.turn(sd + 'UpLeg', aa(-crouch * .95, R)); s.turn(sd + 'Leg', aa(crouch * 1.5, R)); s.turn(sd + 'Foot', aa(-crouch * .55, R))
        for q in ('Spine', 'Spine1', 'Spine2'): s.turn(q, aa(tw * .8 / 3, V(0, 1, 0))); s.turn(q, aa(hunch / 3, R))
        s.turn('Head', qmul(aa(-hunch * .9, R), aa(-tw * .8, V(0, 1, 0))))
        if stance: s.hands(stance)
        return s.skin()
    def skin(s):
        o = {}
        for b in BONES: P, Q, S = s.W(b); m = np.eye(4); m[:3, :3] = qmat(Q) * S; m[:3, 3] = P; o[b] = C4 @ m @ INV[b] @ C4i
        return o
    def guard(s):
        """建模姿势：两臂对称地举在身前（和游戏里的持械姿势接近），腿保持绑定姿势。衣服在这个姿势上做，再反算回绑定姿势"""
        s.rest(); mk = lambda sg: (.27 * sg, -.27, .36, .15 * sg, .97, .05, 0, .25, 1); s.hands(dict(r=mk(1), l=mk(-1), oR=.8, oL=.8)); return s.skin()
def skin_points(P, W, M, bones=BONES):
    """P: n×3；W: n×骨骼数；M: skin 字典"""
    A = np.stack([M[b] for b in bones]); T = np.einsum('nb,bij->nij', W, A); return np.einsum('nij,nj->ni', T[:, :3, :3], P) + T[:, :3, 3], T
def unskin_points(P, W, M, bones=BONES):
    A = np.stack([M[b] for b in bones]); T = np.linalg.inv(np.einsum('nb,bij->nij', W, A)); return np.einsum('nij,nj->ni', T[:, :3, :3], P) + T[:, :3, 3], T
if __name__ == '__main__':
    r = Rig(); M = r.skin(); print('绑定误差', {b: round(float(np.abs(M[b] - np.eye(4)).max()), 3) for b in BONES[:12]}); M = r.pose(REST['warden']); print({b: np.round(M[b][:3, :3] @ JOINT[b] + M[b][:3, 3], 2).tolist() for b in ('Head', 'LeftHand', 'RightHand', 'LeftForeArm', 'LeftFoot')}); M = r.guard(); print({b: np.round((M[b] @ np.append(JOINT[b], 1))[:3], 2).tolist() for b in ('LeftArm', 'LeftHand', 'RightHand', 'LeftForeArm', 'RightForeArm', 'LeftFoot')})
