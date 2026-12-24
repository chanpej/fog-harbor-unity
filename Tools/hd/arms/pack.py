"""烘焙与装配：双手一套 2048，袖子一套 2048（左右镜像共用）。"""
from glove import *
from sleeve import *
import time
def unwrap_hand(o):
    """按 MakeHuman 原接缝（手指两侧、掌缘）在静止形状上展开"""
    P = verts(o).copy(); R = getattr_(o, 'rest'); me = o.data; uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['mh'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); e = {}
    for p in me.polygons:
        L = list(p.loop_indices); v = list(p.vertices)
        for a in range(len(v)): b = (a + 1) % len(v); k = (min(v[a], v[b]), max(v[a], v[b])); e.setdefault(k, []).append((tuple(uv[L[a]].round(5)), tuple(uv[L[b]].round(5))) if v[a] < v[b] else (tuple(uv[L[b]].round(5)), tuple(uv[L[a]].round(5))))
    for x in me.edges: q = e[tuple(sorted(x.vertices))]; x.use_seam = len(q) == 2 and q[0] != q[1]
    setv(o, R * ([1, 1, 1] if o.get('side') != 'l' else [-1, 1, 1])); n = me.uv_layers.new(name='UVMap'); me.uv_layers.active = n; select(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.002); bpy.ops.object.mode_set(mode='OBJECT'); setv(o, P); return o
def pack_uv(o, margin=.004, scale=True):
    o.data.uv_layers.active = o.data.uv_layers['UVMap']; select(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    if scale: bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(margin=margin, rotate=True, margin_method='ADD', shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
def smart(o, angle=60): unwrap(o, angle, .01); return o
def drop_uv(o, keep='UVMap'):
    for n in [u.name for u in o.data.uv_layers if u.name != keep]: o.data.uv_layers.remove(o.data.uv_layers[n])
def clean(o):
    for n in [a.name for a in o.data.attributes if a.name in ('rest', 'sd', 'st', 'rib', 'rt', 'pad', 'band', 'hem', 'pl', 'cth', 'sth', 's', 'al', 'rn', 'along', 'edge', 'duv', 'pm', 'vein', 'wr', 'nail', 'tipx', 'kn', 'bk', 'gm', 'ge', 'ga', 'gt')]: o.data.attributes.remove(o.data.attributes[n])
def fuse(highs):
    """烘焙时每个像素要对每个高模各打一次射线，零件一多就极慢，先并成一个"""
    for h in highs:
        if h.matrix_world != Matrix(): h.data.transform(h.matrix_world); h.matrix_world = Matrix()
    return [join(highs, 'high')] if len(highs) > 1 else highs
def shift(o, d): o.data.transform(Matrix.Translation(d)); return o
ALT = []   # 按“够不到就平移前臂”的新 IK 换算的双手，贴图相同
OFF = {'r': (0, 0, 0), 'l': (.8, 0, 0), 'ra': (0, .6, 0), 'la': (.8, .6, 0)}   # 烘焙时各截分开放，免得互相遮挡
def finish_hands(hero, lows, highs, out, size=2048, samples=20, emit=False, extrude=.004, ray=.010):
    """lows/highs：{'r': [件…], 'l': […], 'ra'/'la': 分开做的前臂截}（握持坐标，低模已有 UV 和游戏骨骼权重）。烘焙后换回绑定空间，返回低模和材质"""
    L = []; H = []; K = [k for k in OFF if lows.get(k)]
    for i, k in enumerate(K):
        for o in lows[k]: drop_uv(o); a = o.data.attributes.new('side', 'INT', 'POINT'); a.data.foreach_set('value', np.full(len(o.data.vertices), i, np.int32)); shift(o, OFF[k]); L.append(o)
        for o in highs[k]: shift(o, OFF[k]); H.append(o)
    low = join(L, 'hands'); pack_uv(low); low.data.polygons.foreach_set('use_smooth', [True] * len(low.data.polygons)); print('双手低模', tris(low), '高模', sum(tris(h) for h in H)); t = time.time(); mat = bake(low, fuse(H), out, 'hand', size=size, samples=samples, extrude=extrude, ray=ray, margin=10, emit=emit); print('烘焙秒', round(time.time() - t))
    sd = np.empty(len(low.data.vertices), np.int32); low.data.attributes['side'].data.foreach_get('value', sd); p = stance(hero); mats = Rig().pose(p); X = np.stack([handspace(p, k[0]) @ np.array(Matrix.Translation(-Vector(OFF[k]))) for k in K])[sd]; import propose; ALT[:] = [copy(low, 'hands_slide')]; unbind_each(ALT[0], propose.slide_mats(hero), X); unbind_each(low, mats, X); bridge(low, ALT[0]); return low, mat
def bridge(low, alt):
    """现有 IK 够不到时，待机的手比手骨靠前一截。前臂那截的前端跟着手、后端留在护臂/袖口里，中间拉长，保证任何动作里都连着袖子"""
    sd = np.empty(len(low.data.vertices), np.int32); low.data.attributes['side'].data.foreach_get('value', sd); a = sd >= 2   # 只动分开做的前臂截（OFF 里排第 3、4 的）
    y = getattr_(low, 'rest')[:, 1]; t = np.where(a, sstep(.010, -.055, y), 0)[:, None]; me = low.data; nl = np.empty(len(me.loops) * 3, np.float32); me.loops.foreach_get('normal', nl); P, Q = verts(low), verts(alt); print('前臂截前移', round(float(np.linalg.norm(P - Q, axis=1)[a].max()) * 100, 1) if a.any() else 0, 'cm'); setv(low, P * (1 - t) + Q * t); me.normals_split_custom_set(nl.reshape(-1, 3).tolist())
def put(D, L):
    for o, k in L: D.setdefault(k, []).append(o)
def unbind_each(o, mats, X):
    me = o.data; W, names = weights(o); W /= W.sum(1, keepdims=True); A = np.einsum('vb,bij->vij', W, np.array([to_blender(mats[n]) for n in names])); P = np.einsum('vij,vj->vi', X, np.c_[verts(o), np.ones(len(W))]); nl = np.empty(len(me.loops) * 3, np.float32); me.loops.foreach_get('normal', nl); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); nl = np.einsum('vij,vj->vi', X[vi][:, :3, :3], nl.reshape(-1, 3)); B = np.linalg.inv(A); n = np.einsum('vij,vj->vi', B[vi][:, :3, :3], nl); setv(o, np.einsum('vij,vj->vi', B, P)[:, :3]); me.normals_split_custom_set(nrm_rows(n).tolist())
def finish_sleeve(low, highs, out, size=2048, samples=20, extrude=.006, ray=.014, name='sleeve', emit=False):
    clean(low); print('袖子低模', tris(low), '高模', sum(tris(h) for h in highs)); t = time.time(); mat = bake(low, fuse(highs), out, name, size=size, samples=samples, extrude=extrude, ray=ray, margin=10, emit=emit); print('烘焙秒', round(time.time() - t)); return mat
def sleeve_weights(o, bend=(.20, .32)):
    s = -(WR[0] - verts(o)[:, 0])
    if 'se' in o.data.attributes: e = getattr_(o, 'se'); s = np.where(e > 1e-4, e, s); o.data.attributes.remove(o.data.attributes['se'])
    a = np.clip((s - bend[0]) / (bend[1] - bend[0]), 0, 1); a = .5 * a + .5 * sstep(0, 1, a); set_weights(o, np.stack([1 - a, a], 1), ['RightForeArm', 'RightArm'])
def mirror_arm(o, name='l'):
    n = copy(o, name); P = verts(n) * [-1, 1, 1] + V(-.0008, -.0018, 0); nl = np.empty(len(n.data.loops) * 3, np.float32); setv(n, P); select(n); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.flip_normals(); bpy.ops.object.mode_set(mode='OBJECT')
    for g in n.vertex_groups: g.name = g.name.replace('Right', 'Left')
    return n

def ship(out, id_, lh, mh, s, ms):
    """导出两份：out 适合现在的 IK；旁边的 <hd>_slide 适合改过 Reach 之后的 IK"""
    import shutil; a = dict(skel='sleeve', bind='sleeve-warden'); export(out, [('hands', 0, [lh]), ('sleeves', 1, [s])], [mh, ms], **a); o2 = os.path.join(os.path.dirname(out) + '_slide', id_); export(o2, [('hands', 0, [ALT[0]]), ('sleeves', 1, [s])], [mh, ms], **a)
    for m in (mh, ms): [shutil.copy(os.path.join(out, m[k]), o2) for k in 'cnme' if m.get(k)]
    bpy.ops.wm.save_as_mainfile(filepath=WORK + f'tmp/{id_}.blend')
