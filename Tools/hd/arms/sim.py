"""第一人称姿势模拟：把 Moves.cs / Rig.Hands / GearView.Place 搬到 Blender 里，不开游戏就能看握姿。
内部全用 Unity 坐标（镜头在原点，x 右 y 上 z 前），出图前再换算到 Blender。"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from fog import *
import fog
V = lambda *a: np.array(a, dtype=np.float64)
nrm = lambda v: v / max(np.linalg.norm(v), 1e-12)
def H(*a): return (V(*a[:3]), V(*a[3:6]), V(*a[6:9]))
def mix(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
REST = {
 'warden': dict(r=H(.23, -.19, .46, -.16, .86, .48, 0, -.5, .85), l=H(-.25, -.25, .38, .5, .4, .7, .3, -.3, .8), oR=0, oL=.35),
 'rivet': dict(r=H(.31, -.25, .4, -.84, .36, .4, .2, -.4, .8), l=None, oR=0, oL=0),
 'binder': dict(r=H(.23, -.19, .47, -1, .1, .25, .15, .85, .5), l=H(-.2, -.2, .45, -1, 0, .1, .25, .05, .95), oR=.85, oL=.7),
 'lantern': dict(r=H(.23, -.19, .47, -1, .15, .2, .1, .8, .55), l=H(-.27, -.07, .52, 1, 0, .1, 0, -.3, 1), oR=.8, oL=0)}
def stance(hero, act='idle'):
    p = dict(REST[hero]); melee = hero in ('warden', 'rivet')
    if act == 'swing': p['r'] = mix(H(.36, -.08, .3, .75, .62, -.15, -.4, .5, .75), H(.08, -.15, .55, .12, .2, 1, -1, -.1, .1), .3) if hero == 'warden' else H(.36, -.08, .2, .75, .6, -.3, -.4, .4, .7)
    if act == 'swing2': p['r'] = H(-.24, -.24, .42, -.95, -.12, .3, -.35, -.2, -.9) if hero == 'warden' else H(-.24, -.3, .32, -.95, -.15, .3, -.3, -.2, -.9)
    if act == 'thrust': p['r'] = H(.05, -.13, .72, -.03, .02, 1, 0, -1, 0)
    if act == 'block': p.update(r=H(.24, -.16, .42, -.92, .34, .12, 0, .1, 1), l=H(-.2, -.05, .46, -.92, .34, .12, 0, .1, 1), oR=0, oL=.6)
    if act == 'cast': p['r'] = H(.1, -.12, .64, -1, .1, .1, 0, .92, .35)
    if act == 'skill':
        k = .8
        if hero == 'warden': p['r'] = mix(p['r'], H(.1, -.12, .42, -.85, .5, .2, 0, -.6, .8), k); p['l'] = mix(p['l'], H(-.16, -.14, .44, .4, .5, .6, .3, .6, .6), k)
        elif hero == 'rivet': p['r'] = mix(p['r'], H(.12, -.3, .45, 0, 1, .1, 0, 0, 1), k)
        else:
            p['r'] = mix(p['r'], H(.18, .02, .5, -1, 0, 0, 0, 1, .1), k)
            if hero == 'lantern': p['l'] = mix(p['l'], H(-.18, .08, .5, 1, 0, 0, 0, -.3, 1), k)
    if act == 'beam': p.update(l=H(-.12, -.02, .58, 1, 0, .1, 0, -.1, 1), r=H(.18, -.16, .5, -1, .1, .2, -.2, .7, .7))
    if hero == 'rivet': r = p['r']; p['l'] = (r[0] + r[1] * .3, r[1], r[2])
    return p
SWORD = [[(0, H(.36, -.08, .3, .75, .62, -.15, -.4, .5, .75), 0), (.1, H(.08, -.15, .55, .12, .2, 1, -1, -.1, .1), .1), (.17, H(-.24, -.24, .42, -.95, -.12, .3, -.35, -.2, -.9), 0), (.3, H(-.22, -.26, .38, -.85, .1, .3, -.35, -.3, -.8), 0)], [(0, H(-.26, -.08, .36, -.8, .6, .05, .4, .5, .7), 0), (.1, H(.06, -.15, .56, -.08, .15, 1, 1, -.1, .05), .1), (.17, H(.36, -.22, .4, .92, -.15, .35, .35, -.2, -.9), 0), (.3, H(.32, -.26, .38, .8, .2, .4, .3, -.4, -.7), 0)], [(0, H(.28, -.14, .12, -.1, .12, 1, 0, -1, .1), -.12), (.17, H(.05, -.13, .72, -.03, .02, 1, 0, -1, 0), .3), (.27, H(.05, -.15, .7, -.03, 0, 1, 0, -1, 0), .28), (.46, H(.21, -.21, .46, -.2, .7, .65, 0, -.6, .75), 0)]]
HAMMER = [[(0, H(.34, -.1, .18, .6, .78, -.35, -.3, .5, .75), 0), (.16, H(.36, -.08, .2, .75, .6, -.3, -.4, .4, .7), -.08), (.22, H(.1, -.24, .48, .1, .12, 1, -1, 0, .1), .16), (.3, H(-.24, -.3, .32, -.95, -.15, .3, -.3, -.2, -.9), 0), (.5, H(-.2, -.32, .3, -.85, .15, .3, -.3, -.3, -.7), 0)], [(0, H(-.18, -.12, .24, -.7, .7, -.2, .3, .5, .75), 0), (.16, H(-.2, -.08, .24, -.8, .58, -.2, .4, .4, .7), -.08), (.22, H(.04, -.24, .48, -.1, .12, 1, 1, 0, .1), .16), (.3, H(.32, -.3, .3, .92, -.15, .3, .3, -.2, -.9), 0), (.5, H(.3, -.32, .3, .8, .2, .35, .3, -.3, -.7), 0)]]
def moves(hero, act='idle', n=0, t=0., left=None):
    """Moves.Of 的完整版：按时间取姿势。act：idle swing block charge punch hook cast skill beam chant。left 可替换铆工左手的算法，用来试改法。返回的 lunge 要加到两手的 z 上"""
    p = dict(REST[hero]); p['lunge'] = 0.; ks = None if act != 'swing' else SWORD[n % 3] if hero == 'warden' else HAMMER[n % 2] if hero == 'rivet' else None
    if ks and t < ks[-1][0]: i = max(j for j in range(len(ks) - 1) if ks[j][0] <= t); a, b = ks[i], ks[i + 1]; k = min(max((t - a[0]) / (b[0] - a[0]), 0), 1); e = k * k * (3 - 2 * k); p['r'] = mix(a[1], b[1], e); p['lunge'] = a[2] + (b[2] - a[2]) * e
    if act == 'block': p.update(r=H(.24, -.16, .42, -.92, .34, .12, 0, .1, 1), l=H(-.2, -.05, .46, -.92, .34, .12, 0, .1, 1), oR=0, oL=.6)
    if act == 'charge': p['r'] = H(.36, -.2, -.02, .1, .9, -.3, .1, .2, 1)
    if act == 'punch' and t < .5: p['r'] = H(.06, -.14, .72, -.3, .95, 0, 0, 0, 1); p['lunge'] = .3
    if act == 'hook' and t < .7: p['l'] = H(-.12, -.08, .6, 1, 0, 0, 0, .1, 1); p['oL'] = .6
    if act == 'cast' and t < .3: p['r'] = mix(p['r'], H(.1, -.12, .64, -1, .1, .1, 0, .92, .35), t / .05 if t < .05 else 1 - (t - .05) / .25)
    if act == 'skill' and t < .45:
        k = math.sin(min(1, t / .45) * math.pi)
        if hero == 'warden': p['r'] = mix(p['r'], H(.1, -.12, .42, -.85, .5, .2, 0, -.6, .8), k); p['l'] = mix(p['l'], H(-.16, -.14, .44, .4, .5, .6, .3, .6, .6), k)
        elif hero == 'rivet': p['r'] = mix(p['r'], H(.12, -.3, .45, 0, 1, .1, 0, 0, 1), k)
        else:
            p['r'] = mix(p['r'], H(.18, .02, .5, -1, 0, 0, 0, 1, .1), k)
            if hero == 'lantern': p['l'] = mix(p['l'], H(-.18, .08, .5, 1, 0, 0, 0, -.3, 1), k)
    if act == 'beam': p.update(l=H(-.12, -.02, .58, 1, 0, .1, 0, -.1, 1), r=H(.18, -.16, .5, -1, .1, .2, -.2, .7, .7))
    if act == 'chant': p['r'] = H(.17, -.1, .5, -1, .15, .2, 0, .95, .2)
    if hero == 'rivet': r = p['r']; p['l'] = H(-.24, -.34, .34, -.3, .8, .5, .2, -.4, .8) if act in ('punch', 'charge') else left(p) if left else (r[0] + r[1] * .3, r[1], r[2])
    z = V(0, 0, p['lunge'] * .25); p['r'] = (p['r'][0] + z, *p['r'][1:]); p['l'] = (p['l'][0] + z, *p['l'][1:]); return p
def look(f, u): z = nrm(f); x = nrm(np.cross(u, z)); return np.stack([x, np.cross(z, x), z], 1)
def grip(h, left):
    B = nrm(h[1]); K = h[2] - B * np.dot(h[2], B); K = nrm(K); back = np.cross(B, K) * (-1 if left else 1); Y = nrm(K * .92 - B * .39); return look(K, B), look(np.cross(back, Y), Y), back, K
def axis(a, v): v = nrm(v); c, s = math.cos(a), math.sin(a); x, y, z = v; C = 1 - c; return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
def from_to(a, b): a, b = nrm(a), nrm(b); c = np.cross(a, b); s = np.linalg.norm(c); return np.eye(3) if s < 1e-9 else axis(math.atan2(s, np.dot(a, b)), c)
def qmat(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
class Rig:
    def __init__(s):
        h, _ = pack('bodies'); s.N = h['nodes']; s.id = {n['name']: i for i, n in enumerate(s.N)}; s.p = [V(n['p'][0], n['p'][1], -n['p'][2]) for n in s.N]; s.R = [qmat((-n['q'][0], -n['q'][1], n['q'][2], n['q'][3])) for n in s.N]; s.s = [n['s'][0] for n in s.N]; s.p[0] = V(0, -1.655, -.02)
        k = next(x for x in h['skels'] if x['name'] == 'sleeve'); s.bones = k['bones']; s.bind = {b: s._u(k['inv'], i * 16) for i, b in enumerate(s.bones)}
    @staticmethod
    def _u(e, at): return np.array([[e[at + c * 4 + r] * (-1 if (r == 2) != (c == 2) else 1) for c in range(4)] for r in range(4)])
    def world(s, i):
        n = s.N[i]; L = np.eye(4); L[:3, :3] = s.R[i] * s.s[i]; L[:3, 3] = s.p[i]; return L if n['parent'] < 0 else s.world(n['parent']) @ L
    def rot(s, i): n = s.N[i]; return s.R[i] if n['parent'] < 0 else s.rot(n['parent']) @ s.R[i]
    def turn(s, i, q): p = s.rot(s.N[i]['parent']); s.R[i] = p.T @ q @ p @ s.R[i]
    def reach(s, side, T, pole, hand):
        P, E, C = (s.id[side + x] for x in ('Arm', 'ForeArm', 'Hand')); at = lambda i: s.world(i)[:3, 3]; a, b, c = at(P), at(E), at(C); l1 = np.linalg.norm(a - b); l2 = np.linalg.norm(b - c); d = T - a; l = min(max(np.linalg.norm(d), .08), (l1 + l2) * .995); d = nrm(d)
        cs = min(max((l1 * l1 + l * l - l2 * l2) / (2 * l1 * l), -1), 1); o = nrm(pole - d * np.dot(pole, d)); el = a + d * (l1 * cs) + o * (l1 * math.sqrt(1 - cs * cs)); end = a + d * l; s.turn(P, from_to(b - a, el - a)); b, c = at(E), at(C); s.turn(E, from_to(c - b, end - b)); s.R[C] = s.rot(s.N[C]['parent']).T @ hand
    def curl(s, side, o):
        for f in ('Index', 'Middle', 'Ring', 'Pinky'):
            for i in (1, 2, 3):
                k = s.id.get(f'{side}Hand{f}{i}')
                if k is not None: s.R[k] = axis((.95 if i == 1 else 1.15) * (1 - o) + .12 * o * i, V(0, 0, 1))
    def pose(s, p):
        for side, k, o in (('Right', 'r', 'oR'), ('Left', 'l', 'oL')):
            s.curl(side, p[o]); bl, palm, back, K = grip(p[k], k == 'l'); s.reach(side, p[k][0] - K * .085 + back * .022, V(.12 if k == 'r' else -.12, -.8, 0), palm)
        return {b: s.world(s.id[b]) @ s.bind[b] for b in s.bones}
def gear_at(hero, p):
    """武器节点的 Unity 矩阵（右手挂剑锤，左手挂书灯）"""
    M = np.eye(4)
    if hero in ('warden', 'rivet'): M[:3, :3] = grip(p['r'], False)[0]; M[:3, 3] = p['r'][0]
    elif hero == 'binder': M[:3, :3] = axis(math.radians(-28.6), V(1, 0, 0)) @ axis(math.radians(14.3), V(0, 1, 0)); M[:3, 3] = p['l'][0] + V(0, .035, .03)
    else: M[:3, 3] = p['l'][0]
    return M
_C = np.array(U2B)
def to_blender(M): return _C @ M @ np.linalg.inv(_C)
def posed(o, mats, name=None):
    """按骨骼矩阵摆好姿势的副本（线性混合蒙皮，和游戏一样）"""
    n = copy(o, name or o.name + '_posed'); m = n.data; k = len(m.vertices); co = np.empty(k * 3); m.vertices.foreach_get('co', co); co = np.c_[co.reshape(-1, 3), np.ones(k)]; W = np.zeros((k, len(o.vertex_groups)))
    for v in o.data.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9); out = np.zeros((k, 3))
    for j, g in enumerate(o.vertex_groups):
        if W[:, j].any(): out += (co @ to_blender(mats[g.name]).T)[:, :3] * W[:, j:j + 1]
    m.vertices.foreach_set('co', out.reshape(-1)); m.update(); return n
def camera(fov=56, w=1280, h=720, scale=.75):
    s = bpy.context.scene; c = bpy.data.objects.new('fpcam', bpy.data.cameras.new('fpcam')); s.collection.objects.link(c); c.data.sensor_fit = 'VERTICAL'; c.data.angle_y = math.radians(fov); c.data.clip_start = .01; c.rotation_euler = Vector((0, -1, 0)).to_track_quat('-Z', 'Z').to_euler(); s.camera = c; s.render.resolution_x, s.render.resolution_y = int(w * scale), int(h * scale); return c
def lights():
    s = bpy.context.scene; w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .12, .16, 1); s.world = w; s.view_settings.exposure = .6
    for p, e, c, z in (((-.9, -.4, .9), 9, (.75, .85, 1), .5), ((.8, -1.6, .5), 9, (1, .72, .45), .6), ((.1, .5, .3), 1.5, (.8, .85, 1), .8)):
        l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA')); l.data.energy = e; l.data.size = z; l.data.color = c; l.location = p; l.rotation_euler = (Vector((0, -.45, -.2)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(l)
def render(path, samples=16): s = bpy.context.scene; s.cycles.samples = samples; s.cycles.use_denoising = True; s.render.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True)
def hand0():
    """hand0 读进来后实际在它自己的骨架空间里，这里补上到袖子空间的换算（fog.body 的小问题）"""
    h, _ = pack('bodies'); sk = {s['name']: s for s in h['skels']}; i = sk['sleeve']['bones'].index('RightHand') * 16; o = body('hand0'); o.data.transform(fog._mat4(sk['sleeve']['inv'], i).inverted() @ fog._mat4(sk['hand0']['inv'], i)); return o
def show(hero, act, arms, gears, path, samples=16, extra=None):
    """arms 是绑定姿势的手臂网格，gears 是武器网格；摆好、渲染、清掉"""
    p = stance(hero, act); r = Rig(); mats = r.pose(p); L = [posed(o, mats) for o in arms]; G = Matrix(to_blender(gear_at(hero, p)).tolist())
    for g in gears: n = copy(g); n.matrix_world = G @ g.matrix_world; n.hide_render = False; L.append(n)
    for o in [*arms, *gears]: o.hide_render = True
    for o in L: o.hide_render = False
    if extra: extra(L, p, mats)
    render(path, samples)
    for o in L: bpy.data.objects.remove(o)
