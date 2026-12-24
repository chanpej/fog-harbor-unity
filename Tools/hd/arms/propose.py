"""建议的 IK 改法（C# 由总控改，这里只在模拟里验证）：
1. 第一人称手臂够不到时，前臂连手整体平移到目标上，手永远落在目标点；肘部那段袖子靠权重自然拉长，在镜头外。
2. 圆柄双手握（铆工）：手掌绕柄转到顺着前臂的方向，锤子自身的朝向不变。"""
import sim; from sim import *
_reach = Rig.reach; _pose = Rig.pose; _init = Rig.__init__; DEG = {'Right': None, 'Left': None}
def reach(s, side, T, pole, hand):
    """原来的两段 IK 做完后，够不到的差额由前臂整体平移补上：E.position += target - C.position"""
    _reach(s, side, T, pole, hand); E, C = s.id[side + 'ForeArm'], s.id[side + 'Hand']; gap = T - s.world(C)[:3, 3]
    if np.linalg.norm(gap) > 1e-6: M = s.world(s.N[E]['parent']); s.p[E] = s.p[E] + np.linalg.inv(M[:3, :3]) @ gap
def perp(s, side, h): a = s.world(s.id[side + 'Arm'])[:3, 3]; B = nrm(h[1]); d = h[0] - a; f = d - B * (d @ B); return B, f
def ang(B, f, K): return math.atan2(np.cross(f, K) @ B, f @ K)
def around(s, side, h, deg):
    """K：前臂方向在柄的垂面上的投影，再绕柄转固定角度；投影太短（柄正对着手臂）时退回原来的 k"""
    B, f = perp(s, side, h); K0 = nrm(h[2] - B * (h[2] @ B)); K = axis(math.radians(deg), B) @ nrm(f); w = min(1, max(0, (np.linalg.norm(f) - .05) / .10)); w = w * w * (3 - 2 * w); K = nrm(K * w + K0 * (1 - w) + 1e-6); return (h[0], h[1], K)
def pose(s, p):
    if p.get('round'):   # 'both' 铆工，'right' 守夜人
        q = dict(p)
        for side, k in (('Right', 'r'), ('Left', 'l'))[:2 if p['round'] == 'both' else 1]: q[k] = around(s, side, p[k], DEG[side])
        s.palm = q; return _pose(s, q)
    return _pose(s, p)
def apply(hero='rivet'):
    Rig.reach = reach; Rig.pose = pose; p = moves(hero, 'idle')
    for side, k in (('Right', 'r'), ('Left', 'l')): h = p[k]; B, f = perp(Rig(), side, h); K = nrm(h[2] - B * (h[2] @ B)); DEG[side] = math.degrees(ang(B, nrm(f), K))
    print(hero, '手掌相对前臂的固定角（度）', {k: round(v, 1) for k, v in DEG.items()})
def left(p): r = p['r']; p['round'] = 'both'; return (r[0] + r[1] * .3, r[1], r[2])
def slide_mats(hero):
    """新 IK 下待机姿势的骨骼矩阵（只开第 1 条），给导出用"""
    r = Rig(); r.reach = lambda *a: reach(r, *a); return _pose(r, stance(hero))
