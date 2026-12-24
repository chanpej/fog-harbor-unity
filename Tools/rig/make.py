"""雾港自己的人体骨架和待机、行走、奔跑动作。全部由这份脚本算出，不依赖任何外部模型或动作素材。
坐标是 Unity：x 右、y 上、z 前，单位米；人物面朝 +z，双臂平举（T 姿势）。运行：python Tools/rig/make.py → Assets/StreamingAssets/rig.json
步态：先定脚掌在地面上怎么走（着地期相对身体匀速后退，所以不打滑；脚跟着地、放平、脚跟离地、摆动），再定骨盆的起伏、横移和扭转，最后用两段反向动力学解出大腿和小腿。"""
import json, math, os
import numpy as np
V = lambda *a: np.array(a, float)
# ---------- 骨架：右侧关节的位置（厘米），左侧镜像 ----------
MID = dict(Hips=(0, 106, 1), Spine=(0, 115.5, 0), Spine1=(0, 126.5, -2), Spine2=(0, 139.5, -3.5), Neck=(0, 153.5, -6), Head=(0, 157, -5.5))
ARM = dict(Shoulder=(7, 151, -6), Arm=(21, 148, -6), ForeArm=(44, 148, -6), Hand=(68, 148, -6), HandThumb1=(72.3, 146, -4.4), HandThumb2=(75.3, 144.2, -2.6), HandThumb3=(79, 142, -.5), HandIndex1=(82.8, 147.5, -2.9), HandIndex2=(86, 147.5, -2.9), HandIndex3=(88.6, 147.5, -2.9),
           HandMiddle1=(82.6, 148, -6), HandMiddle2=(85.8, 148, -6), HandMiddle3=(88.4, 148, -6), HandRing1=(81.1, 148.2, -9), HandRing2=(83.7, 148.2, -9), HandRing3=(85.9, 148.2, -9), HandPinky1=(79.8, 147.4, -11.5), HandPinky2=(81.4, 147.4, -11.5), HandPinky3=(83, 147.4, -11.5))
LEG = dict(UpLeg=(9.8, 101, 0), Leg=(9.8, 57.5, 1.7), Foot=(9.8, 13.2, -2.8), ToeBase=(11, 1.4, 13))
UP = dict(Spine='Hips', Spine1='Spine', Spine2='Spine1', Neck='Spine2', Head='Neck', Shoulder='Spine2', Arm='Shoulder', ForeArm='Arm', Hand='ForeArm', UpLeg='Hips', Leg='UpLeg', Foot='Leg', ToeBase='Foot')
for f in ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky'): UP |= {f'Hand{f}1': 'Hand', f'Hand{f}2': f'Hand{f}1', f'Hand{f}3': f'Hand{f}2'}
def frame(y, z): y, z = V(*y), V(*z); return np.stack([np.cross(y, z), y, z], 1)     # 约定：y 轴顺着骨头
MIDR, LEGR, FOOTR = frame((0, 1, 0), (0, 0, -1)), frame((0, -1, 0), (0, 0, 1)), frame((0, 0, 1), (0, 1, 0))
P, R, PA, order = {}, {}, {}, []
def add(n, p, r, up): P[n] = V(*p) / 100; R[n] = r; PA[n] = up; order.append(n)
for n, p in MID.items(): add(n, p, MIDR, UP.get(n))
for side, s in (('Left', -1), ('Right', 1)):
    for n, p in (ARM | LEG).items():
        u = UP[n]; r = frame((s, 0, 0), (0, 0, -s)) if n in ARM else FOOTR if n in ('Foot', 'ToeBase') else LEGR; add(side + n, (p[0] * s, p[1], p[2]), r, u if u in MID else side + u)

# ---------- 数学 ----------
def ax(a, d): a = V(*a) / np.linalg.norm(a); c, s = math.cos(d), math.sin(d); x, y, z = a; C = 1 - c; return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])   # 与 Unity 的 AngleAxis 相同
def quat(m):
    t = np.trace(m)
    if t > 0: s = math.sqrt(t + 1) * 2; q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4]
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1 + m[i, i] - m[j, j] - m[k, k], 1e-12)) * 2; q = [0, 0, 0, (m[k, j] - m[j, k]) / s]; q[i] = s / 4; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s
    return np.array(q) / np.linalg.norm(q)
def between(a, b): a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); c = np.cross(a, b); l = np.linalg.norm(c); return np.eye(3) if l < 1e-9 else ax(c, math.atan2(l, a @ b))
def smooth(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def curve(keys, t):   # 周期样条：keys = [(相位, 值)]，单调三次插值，不过冲
    k = sorted(keys); xs = [k[-1][0] - 1] + [a for a, _ in k] + [k[0][0] + 1]; ys = [k[-1][1]] + [b for _, b in k] + [k[0][1]]; t %= 1
    if t < xs[1]: t += 1; 
    if t > xs[-1]: t -= 1
    i = max(j for j in range(len(xs) - 1) if xs[j] <= t); n = len(k)
    def slope(j):
        a, b = (j - 1) % n, j % n; g = lambda q: (k[(q + 1) % n][1] - k[q % n][1]) / ((k[(q + 1) % n][0] - k[q % n][0]) % 1 or 1); d0, d1 = g(a), g(b); return 0 if d0 * d1 <= 0 else 2 * d0 * d1 / (d0 + d1)
    j = i - 1; h = xs[i + 1] - xs[i]; u = (t - xs[i]) / h; m0, m1 = slope(j) * h, slope(j + 1) * h; return (2 * u ** 3 - 3 * u * u + 1) * ys[i] + (u ** 3 - 2 * u * u + u) * m0 + (-2 * u ** 3 + 3 * u * u) * ys[i + 1] + (u ** 3 - u * u) * m1

# ---------- 一帧姿势：骨盆 + 双脚 → 全部关节 ----------
D = math.pi / 180; ANK, HEEL, BALL = P['RightFoot'], .055, .158       # 脚踝高度；脚跟在踝后，前掌在踝前
def solve(hip, pel, spine, neck, feet):
    W, X = {}, {}; W['Hips'] = pel @ R['Hips']; X['Hips'] = hip
    def fk(n): X[n] = X[PA[n]] + W[PA[n]] @ R[PA[n]].T @ (P[n] - P[PA[n]]); W[n] = W[PA[n]] @ R[PA[n]].T @ R[n]
    for n in order:
        if n == 'Hips' or any(n.endswith(q) for q in ('UpLeg', 'Leg', 'Foot', 'ToeBase')): continue
        fk(n)
        if n in ('Spine', 'Spine1', 'Spine2'): W[n] = spine @ W[n]
        if n in ('Neck', 'Head'): W[n] = neck @ W[n]
    for side, s in (('Left', -1), ('Right', 1)):
        a, pitch, toe, out = feet[side]; U, L, F, T = (side + q for q in ('UpLeg', 'Leg', 'Foot', 'ToeBase')); fk(U); l1, l2 = np.linalg.norm(P[L] - P[U]), np.linalg.norm(P[F] - P[L]); d = a - X[U]; l = np.linalg.norm(d); m = (l1 + l2) * .998; global stretch; stretch = max(stretch, l / m); l = min(l, m); d = d / np.linalg.norm(d); fwd = pel @ ax((0, 1, 0), s * 7 * D) @ V(0, 0, 1); f = fwd - d * (fwd @ d); f /= np.linalg.norm(f)
        c = (l1 * l1 + l * l - l2 * l2) / (2 * l1 * l); knee = X[U] + d * l1 * c + f * l1 * math.sqrt(max(0, 1 - c * c)); foot = X[U] + d * l; r0 = W[U]; W[U] = between(r0 @ R[U].T @ (P[L] - P[U]), knee - X[U]) @ r0; X[L] = knee; W[L] = W[U] @ R[U].T @ R[L]; W[L] = between(W[L] @ R[L].T @ (P[F] - P[L]), foot - knee) @ W[L]; X[F] = foot; W[F] = ax((0, 1, 0), s * out * D) @ ax((1, 0, 0), pitch * D) @ R[F]; X[T] = foot + W[F] @ R[F].T @ (P[T] - P[F]); W[T] = W[F] @ ax((1, 0, 0), -toe * D)   # 脚尖局部 x 轴就是左右方向
    return X, W
def sole(z, pitch, x):   # 脚掌平放时踝的水平位置是 z；pitch>0 脚跟抬起（绕前掌转），<0 脚尖翘起（绕脚跟转）
    p = pitch * D; piv = BALL if pitch > 0 else -HEEL; q = ax((1, 0, 0), p) @ V(0, ANK[1], -piv); return V(x, q[1], z + piv + q[2])
stretch = 0
def gait(T, stride, duty, front, n, hipkeys, sway, pyaw, proll, ptilt, lean, pitchkeys, liftkeys, width, twist):
    out = []; back = front - stride * duty
    for i in range(n + 1):
        ph = (i % n) / n; feet = {}
        for side, s, o in (('Left', -1, .5), ('Right', 1, 0)):
            u = (ph + o) % 1; pitch = curve(pitchkeys, u); x = s * width
            if u < duty: z = front - stride * u; a = sole(z, pitch, x)
            else:   # 摆动：接着离地时的速度往后一点，再划弧到前面
                k = (u - duty) / (1 - duty); v = -stride * (1 - duty); h = (2 * k ** 3 - 3 * k * k + 1) * back + (k ** 3 - 2 * k * k + k) * v * .55 + (-2 * k ** 3 + 3 * k * k) * front + (k ** 3 - k * k) * v * .55; a = sole(h, pitch, x); a[1] += curve(liftkeys, k * .999) if 0 < k < 1 else 0
            feet[side] = (a, pitch, max(0, pitch) * .75 if u < duty + .06 else 0, 6)
        w = 2 * math.pi * ph; hip = V(math.cos(w - .35) * sway, P['Hips'][1] + curve(hipkeys, (ph * 2) % 1), P['Hips'][2] + lean * .0025); pel = ax((0, 1, 0), -math.cos(w) * pyaw * D) @ ax((0, 0, 1), math.cos(w - .9) * proll * D) @ ax((1, 0, 0), ptilt * D); spine = ax((0, 1, 0), math.cos(w) * (pyaw + twist) / 3 * D) @ ax((0, 0, 1), -math.cos(w - .9) * proll * .8 / 3 * D) @ ax((1, 0, 0), (lean + math.cos(2 * w) * .8) / 3 * D); neck = ax((0, 1, 0), -math.cos(w) * twist / 2 * D) @ ax((1, 0, 0), -(lean + ptilt) * .45 * D); out.append(solve(hip, pel, spine, neck, feet))
    return T, out
def idle(T, n):
    out = []
    for i in range(n + 1):
        w = 2 * math.pi * (i % n) / n; b = math.sin(w * 2); s = math.sin(w); hip = V(.010 * s, P['Hips'][1] - .022 + .0035 * b, P['Hips'][2] + .004 * math.cos(w)); pel = ax((0, 1, 0), 1.2 * s * D) @ ax((0, 0, 1), -.9 * s * D); spine = ax((1, 0, 0), (1.2 - .55 * b) * D) @ ax((0, 1, 0), -.5 * s * D); neck = ax((1, 0, 0), (-1.0 + .5 * b) * D); feet = {'Left': (sole(.055, 0, -.125), 0, 0, 9), 'Right': (sole(-.05, 0, .125), 0, 0, 14)}; out.append(solve(hip, pel, spine, neck, feet))
    return T, out
CLIPS = {
    'Idle': idle(4.0, 24),
    # 走：每周期 1.45 米，着地 62%；骨盆在双脚支撑时最低、单脚支撑时最高
    'Walk': gait(1.0, 1.45, .62, .345, 32, [(.06, -.052), (.56, -.018)], .018, 5, 3.2, 1.5, 3, [(0, -17), (.10, 0), (.36, 0), (.50, 20), (.62, 52), (.74, 40), (.88, -6), (.97, -18)], [(0, 0), (.30, .055), (.62, .030), (.88, .018)], .072, 5),
    # 跑：每周期 2.9 米，着地 30%，有腾空；身体前倾，小腿往后甩
    'Run': gait(.62, 2.9, .30, .235, 32, [(.22, -.085), (.74, -.018)], .012, 8, 3.5, 6, 9, [(0, -6), (.05, 0), (.15, 6), (.30, 62), (.46, 92), (.62, 60), (.82, 6), (.95, -9)], [(0, 0), (.26, .17), (.50, .22), (.74, .11), (.94, .015)], .055, 10),
}
KEEP = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head'] + [s + q for s in ('Left', 'Right') for q in ('UpLeg', 'Leg', 'Foot', 'ToeBase')]
def local(W, n): return quat(W[n] if PA[n] is None else W[PA[n]].T @ W[n])
def pack():
    nodes = [dict(name=n, parent=order.index(PA[n]) if PA[n] else -1, p=[round(float(x), 5) for x in (P[n] if PA[n] is None else R[PA[n]].T @ (P[n] - P[PA[n]]))], q=[round(float(x), 6) for x in local(R, n)]) for n in order]; clips = []
    for name, (T, fr) in CLIPS.items():
        q = []
        for n in KEEP:
            prev = None
            for X, W in fr:
                x = local(W, n); x = -x if prev is not None and x @ prev < 0 else x; prev = x; q += [round(float(v), 5) for v in x]
        clips.append(dict(name=name, dur=T, n=len(fr), bones=KEEP, q=q, hip=[round(float(v), 5) for X, _ in fr for v in X['Hips']]))
    return dict(nodes=nodes, clips=clips)
if __name__ == '__main__':
    o = os.path.join(os.path.dirname(__file__), '..', '..', 'Assets', 'StreamingAssets', 'rig.json'); json.dump(pack(), open(o, 'w', encoding='utf-8'), separators=(',', ':')); print('写出', os.path.normpath(o), os.path.getsize(o) // 1024, 'KB  腿伸直比例最大', round(stretch, 3))
    for name, (T, fr) in CLIPS.items():
        kn = [math.degrees(math.acos(np.clip((X['RightLeg'] - X['RightUpLeg']) @ (X['RightFoot'] - X['RightLeg']) / np.linalg.norm(X['RightLeg'] - X['RightUpLeg']) / np.linalg.norm(X['RightFoot'] - X['RightLeg']), -1, 1))) for X, _ in fr]; low = min(min(X[s + 'Foot'][1], X[s + 'ToeBase'][1]) for X, _ in fr for s in ('Left', 'Right')); print(name, '膝弯 %.0f~%.0f 度' % (min(kn), max(kn)), '脚最低 %.3f' % low)
