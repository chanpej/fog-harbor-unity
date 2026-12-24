"""雾港高清模型工具库（在 Blender 里运行）。用法见同目录 README.md。
坐标：Blender 里角色面朝 -Y，头顶 +Z；导出时换算成 Unity（面朝 +Z，头顶 +Y）。所有参考模型读进来就在正确的位置，照着它做即可。"""
import bpy, bmesh, json, math, os, struct, subprocess, sys
import numpy as np
from mathutils import Matrix, Vector
ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..')); SA = os.path.join(ROOT, 'Assets', 'StreamingAssets'); TEXCONV = 'D:/Unity/_tools/dl/texconv.exe'
_pk = {}

# ---------- 坐标 ----------
def u2b(v): v = np.asarray(v, dtype=np.float32); return np.stack([-v[..., 0], -v[..., 2], v[..., 1]], -1)   # Unity -> Blender
def b2u(v): v = np.asarray(v, dtype=np.float32); return np.stack([-v[..., 0], v[..., 2], -v[..., 1]], -1)   # Blender -> Unity
def _w2u(v): v = np.array(v, dtype=np.float32); v[..., 2] *= -1; return v                                   # 网页版数据 -> Unity
U2B = Matrix(((-1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

# ---------- 场景 ----------
def reset(threads=4):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.render.threads_mode = 'FIXED'; s.render.threads = threads; s.cycles.samples = 16; s.view_settings.view_transform = 'Standard'
def select(*obs, active=None):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = active or obs[-1]
def apply_mods(o): select(o); bpy.ops.object.convert(target='MESH'); return bpy.context.view_layer.objects.active
def join(obs, name=None):
    select(*obs, active=obs[0]); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active
    if name: o.name = name
    return o
def copy(o, name=None): n = o.copy(); n.data = o.data.copy(); bpy.context.collection.objects.link(n); n.name = name or o.name; return n
def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)

# ---------- 读取现有模型 ----------
def pack(name):
    if name not in _pk: d = SA if os.path.exists(os.path.join(SA, name + '.json')) else os.environ.get('FOG_REF', 'D:/Unity/_work/ref'); _pk[name] = (json.load(open(os.path.join(d, name + '.json'), encoding='utf-8')), open(os.path.join(d, name + '.bin'), 'rb').read())   # bodies 是最早的占位模型，只作对位参考，不在仓库里
    return _pk[name]
def _attr(raw, v):
    t = [np.float32, np.float16, np.int8, np.uint8][v[3]]; a = np.frombuffer(raw, t, v[1] * v[2], v[0]).astype(np.float32)
    if v[4] == 1: a = np.maximum(a / (127 if v[3] == 2 else 255), -1)
    return a.reshape(v[1], v[2])
def _mat4(e, at=0):
    m = Matrix([[e[at + c * 4 + r] * (-1 if (r == 2) != (c == 2) else 1) for c in range(4)] for r in range(4)]); return U2B @ m @ U2B.inverted()   # 网页版列存矩阵 -> Blender 空间
def raw_mesh(pk, idx, name=None, bones=None):
    h, raw = pack(pk); d = h['meshes'][idx]; A = {a['k']: _attr(raw, a['v']) for a in d['attrs']}; P = u2b(_w2u(A['position'][:, :3])); I = np.frombuffer(raw, np.uint16 if d['idx'][2] == 1 else np.uint32, d['idx'][1], d['idx'][0]).astype(np.int32) if d['idx'] else np.arange(len(P)); F = I.reshape(-1, 3)
    m = bpy.data.meshes.new(name or d['name']); m.from_pydata(P.tolist(), [], F.tolist()); o = bpy.data.objects.new(name or d['name'], m); bpy.context.collection.objects.link(o); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))   # 网页版三角形在右手系里就是逆时针
    if 'uv' in A: u = m.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', A['uv'][I].reshape(-1))
    if 'color' in A: c = A['color']; c = c if c.shape[1] == 4 else np.concatenate([c, np.ones((len(c), 1), np.float32)], 1); m.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', c.reshape(-1))
    if 'skinIndex' in A and bones:
        si, sw = A['skinIndex'].astype(int), A['skinWeight']; sw = sw / np.maximum(sw.sum(1, keepdims=True), 1e-6)
        for b in bones: o.vertex_groups.new(name=b)
        for k in range(4):
            for j in np.unique(si[:, k]):
                for w in np.unique(np.round(sw[(si[:, k] == j), k], 3)):
                    if w > 0: o.vertex_groups[bones[j]].add(np.nonzero((si[:, k] == j) & (np.abs(sw[:, k] - w) < 6e-4))[0].tolist(), float(w), 'ADD')
    m.update(); return o
def body(shape, lod=0):
    """读角色/怪物/袖子/手：warden rivet binder lantern under0 deep brute cult lure shog sleeve-warden… hand0。带顶点色和骨骼权重"""
    h, _ = pack('bodies'); s = next(x for x in h['shapes'] if x['name'] == shape); sk = 'under0' if shape.startswith('under') else 'hand0' if shape.startswith('hand') else 'sleeve' if shape.startswith('sleeve') else 'body'
    bones = next(x for x in h['skels'] if x['name'] == sk)['bones']; o = raw_mesh('bodies', s['lods'][min(lod, len(s['lods']) - 1)], shape, bones if shape != 'shog' else None)
    if len(s.get('bind') or []) == 16: o.data.transform(_mat4(s['bind']))   # 换到 skel 的绑定空间（和 warden 等同一空间，单位米）
    return o
def skeleton(skel='body', name='rig'):
    """按绑定姿势生成骨架，用来摆姿势检查蒙皮；骨骼名与游戏一致"""
    h, _ = pack('bodies'); s = next(x for x in h['skels'] if x['name'] == skel); nodes = h['nodes']; par = {n['name']: nodes[n['parent']]['name'] if n['parent'] >= 0 else None for n in nodes}; M = {b: _mat4(s['inv'], i * 16).inverted() for i, b in enumerate(s['bones'])}
    a = bpy.data.armatures.new(name); o = bpy.data.objects.new(name, a); bpy.context.collection.objects.link(o); select(o); bpy.ops.object.mode_set(mode='EDIT'); E = {}
    for b in s['bones']:
        e = a.edit_bones.new(b); p = M[b].translation; ch = [c for c in s['bones'] if par.get(c) == b]; q = M[ch[0]].translation if ch else p + (p - M[par[b]].translation) * .5 if par.get(b) in M else p + Vector((0, 0, .1)); e.head = p; e.tail = q if (q - p).length > 1e-3 else p + Vector((0, 0, .03)); E[b] = e
    for b in s['bones']:
        if par.get(b) in E: E[b].parent = E[par[b]]
    bpy.ops.object.mode_set(mode='OBJECT'); return o
def gear(set_name):
    """读武器：antique_estoc ornate_war_hammer Lantern_01；已换到握持空间（原点是握点，剑身朝上 +Z），单位米"""
    h, _ = pack('props'); s = next(x for x in h['sets'] if x['name'] == set_name); S, y = {'antique_estoc': (.86, 0), 'ornate_war_hammer': (1.95, .02), 'Lantern_01': (1.15, 0)}[set_name]; obs = [raw_mesh('props', p['mesh']) for p in s['parts']]
    for o in obs: o.data.transform(Matrix.Translation((0, 0, y - (.31 * S if set_name == 'Lantern_01' else 0))) @ Matrix.Scale(S, 4))
    return obs
def book():
    """魔典三件：封皮和两页"""
    h, _ = pack('bodies'); obs = []
    for b in h['book']: o = raw_mesh('bodies', b['mesh']); o.data.transform(Matrix.Translation((-b['x'], 0, 0))); obs.append(o)
    return obs
def loot(set_name):
    """读箱子：loot00 loot10 loot20（三档）loot01（遗物袋）loot32（星之祭品）；原点在地面"""
    h, _ = pack('props'); s = next(x for x in h['sets'] if x['name'] == set_name); obs = []
    for p in s['parts']: o = raw_mesh('props', p['mesh']); o.data.transform(_mat4(p['at'])); obs.append(o)
    return obs
def herd(i, lod=0):
    """读第 i 种道具（模型自身空间，原点在摆放点）"""
    h, _ = pack('city'); return [raw_mesh('city', p['mesh'], h['mats'][p['mat']]['name']) for p in h['herds'][i]['lods'][lod]['parts']]
def herd_at(i): h, _ = pack('city'); a = h['herds'][i]['at']; return [_mat4(a, k * 16) for k in range(len(a) // 16)]
def blocks(kind='near', box=None):
    """读街区建筑（世界坐标，Blender x = -Unity x，y = -Unity z）；box=(x0,z0,x1,z1) 用 Unity 坐标筛选。返回 [(街区数据, 物体)]；顶点色 alpha*255 是表面种类"""
    h, _ = pack('city'); o = []
    for b in h['blocks']:
        if box and (b['x1'] < box[0] or b['x0'] > box[2] or b['z1'] < box[1] or b['z0'] > box[3]): continue
        if b[kind] >= 0: o.append((b, raw_mesh('city', b[kind])))
    return o

# ---------- 建模辅助 ----------
def transfer_weights(dst, src, max_dist=0):
    """把 src 的骨骼权重按最近表面插值到 dst，再限制为每点最多 4 根骨骼"""
    for g in src.vertex_groups:
        if g.name not in dst.vertex_groups: dst.vertex_groups.new(name=g.name)
    m = dst.modifiers.new('dt', 'DATA_TRANSFER'); m.object = src; m.use_vert_data = True; m.data_types_verts = {'VGROUP_WEIGHTS'}; m.vert_mapping = 'POLYINTERP_NEAREST'; m.layers_vgroup_select_src = 'ALL'; m.layers_vgroup_select_dst = 'NAME'
    select(dst); bpy.ops.object.modifier_move_to_index(modifier='dt', index=0); bpy.ops.object.modifier_apply(modifier='dt'); fix_weights(dst)
def fix_weights(o): select(o); bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4); bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
def decimate(o, target, name=None):
    """按目标三角形数生成简化版（保留 UV 和权重）"""
    n = copy(o, name or o.name + '_lod'); k = target / max(tris(n), 1)
    if k < 1: m = n.modifiers.new('d', 'DECIMATE'); m.ratio = k; m.use_collapse_triangulate = True; n = apply_mods(n)
    return n
def unwrap(o, angle=66, margin=.004): select(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin, correct_aspect=True); bpy.ops.object.mode_set(mode='OBJECT')
def material(name, color=(.5, .5, .5), rough=.7, metal=0., emit=None):
    """最简单的 Principled 材质；要纹理就自己往 m.node_tree 里加节点"""
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = 1
    return m

# ---------- 烘焙与贴图 ----------
def _img(name, size, data): i = bpy.data.images.new(name, size, size, alpha=False, float_buffer=True, is_data=True); i.colorspace_settings.name = 'Non-Color' if data else 'Linear Rec.709'; return i
def _pix(i): a = np.empty(len(i.pixels), np.float32); i.pixels.foreach_get(a); return a.reshape(i.size[1], i.size[0], 4)
def bake(low, highs, out, name, size=2048, extrude=.02, ray=.06, samples=24, margin=12, emit=False):
    """把 highs（可以是多个高模，各自带 Principled 材质）烘到 low 的 UV 上，写出 <name>_c/_n/_m[/_e].dds 到 out 目录。
    _c 颜色，_n 切线法线，_m = 遮蔽、粗糙、金属。highs 可以就是 [low] 自己（只烘材质和遮蔽）。返回材质字典，直接交给 export"""
    os.makedirs(out, exist_ok=True); s = bpy.context.scene; s.cycles.samples = samples; own = list(highs) == [low]; low_mats = list(low.data.materials)
    if not own: low.data.materials.clear(); low.data.materials.append(bpy.data.materials.new('bake'))
    for m in low.data.materials: m.use_nodes = True
    b = s.render.bake; b.use_selected_to_active = not own; b.cage_extrusion = extrude; b.max_ray_distance = ray; b.margin = margin; b.use_clear = True; mats = {m for h in highs for m in h.data.materials if m}; res = {}
    def run(kind, data):
        img = _img(kind, size, data); nodes = []
        for m in set(low.data.materials): n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; m.node_tree.nodes.active = n; nodes.append((m, n))
        select(*(highs if own else [*highs, low]), active=low); bpy.ops.object.bake(type=kind); p = _pix(img)
        for m, n in nodes: m.node_tree.nodes.remove(n)
        bpy.data.images.remove(img); return p
    def channel(sock):   # 把某个输入接到自发光上再烘：颜色、粗糙、金属都这么取，不受光照影响
        undo = []
        for m in mats:
            t = m.node_tree; p = next((n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'), None); o = next((n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'), None)
            if not p or not o: continue
            e = t.nodes.new('ShaderNodeEmission'); i = p.inputs[sock]; old = o.inputs['Surface'].links[0].from_socket if o.inputs['Surface'].links else None
            if i.links: t.links.new(i.links[0].from_socket, e.inputs['Color'])
            else: v = i.default_value; e.inputs['Color'].default_value = tuple(v) if hasattr(v, '__len__') else (v, v, v, 1)
            if sock == 'Emission Color': e.inputs['Strength'].default_value = p.inputs['Emission Strength'].default_value
            t.links.new(e.outputs[0], o.inputs['Surface']); undo.append((t, e, old, o))
        p = run('EMIT', sock != 'Base Color')
        for t, e, old, o in undo:
            if old: t.links.new(old, o.inputs['Surface'])
            t.nodes.remove(e)
        return p
    c = channel('Base Color'); r = channel('Roughness'); me = channel('Metallic'); b.normal_space = 'TANGENT'; n = run('NORMAL', True); a = run('AO', True); m = np.stack([a[..., 0], r[..., 0], me[..., 0]], -1)
    res = dict(name=name, c=f'{name}_c.dds', n=f'{name}_n.dds', m=f'{name}_m.dds', rough=1, metal=1); save_dds(c[..., :3], os.path.join(out, name + '_c.dds'), srgb=True, linear=True); save_dds(n[..., :3], os.path.join(out, name + '_n.dds'), normal=True); save_dds(m, os.path.join(out, name + '_m.dds'))
    if emit: e = channel('Emission Color'); k = max(float(e[..., :3].max()), 1e-3); save_dds(np.clip(e[..., :3] / k, 0, 1), os.path.join(out, name + '_e.dds'), srgb=True, linear=True); res.update(e=f'{name}_e.dds', emissive=[k] * 3)
    if not own: low.data.materials.clear(); [low.data.materials.append(x) for x in low_mats if x]
    return res
def to_srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-8), 1 / 2.4) - .055)
def save_dds(a, path, srgb=False, normal=False, linear=False, alpha=None):
    """a：高×宽×3，第一行在图的最下面（Blender 图像本来就是这样）；linear=True 表示颜色是线性值，要转成 sRGB。普通图片用 dds_from_file"""
    a = np.asarray(a, np.float32)
    if srgb and linear: a = to_srgb(a)
    if alpha is not None: a = np.concatenate([a, alpha[..., None]], -1)
    _enc((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), path, srgb, normal)   # Unity 的原始数据也是从下往上，所以不翻转
def _enc(a, path, srgb, normal):
    h, w, k = a.shape; tga = path[:-4] + '.tga'; bgr = a[..., [2, 1, 0] + ([3] if k == 4 else [])]
    with open(tga, 'wb') as f: f.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 8 * k, 0x20 | (8 if k == 4 else 0))); f.write(bgr.tobytes())   # 0x20：按给出的顺序存
    fmt = 'BC5_UNORM' if normal else 'BC7_UNORM_SRGB' if srgb else 'BC7_UNORM'; r = subprocess.run([TEXCONV, '-nologo', '-y', '-m', '0', '-f', fmt, '-dx10', '-bc', 'q', '-gpu', '0', *(['-srgb'] if srgb else []), '-o', os.path.dirname(path), tga], capture_output=True, text=True, errors='replace')
    if r.returncode: r = subprocess.run([TEXCONV, '-nologo', '-y', '-m', '0', '-f', fmt, '-dx10', '-nogpu', '-bc', 'q', *(['-srgb'] if srgb else []), '-o', os.path.dirname(path), tga], capture_output=True, text=True, errors='replace')
    os.remove(tga)
    if r.returncode: raise RuntimeError(r.stdout + r.stderr)
def load_image(path, size=None):
    """读 png/jpg 为 高×宽×4 的数组（第一行在最下面），不做色彩转换"""
    i = bpy.data.images.load(path, check_existing=False); i.colorspace_settings.name = 'Non-Color'
    if size: i.scale(size, size)
    p = _pix(i); bpy.data.images.remove(i); return p
def dds_from_file(src, dst, srgb=False, normal=False, size=None): save_dds(load_image(src, size)[..., :3], dst, srgb=srgb, normal=normal)

# ---------- 导出 ----------
def export(out, parts, mats, skel='', bind='', colors=False, boxes=None):
    """parts：[(部件名, 材质序号, [lod0, lod1, lod2])]，每个部件一个渲染器一种材质；角色请尽量只用一个部件。
    mats：材质字典列表。键：name c n m e color emissive rough metal cut alpha two sheen（布料 0.5~1）wet（湿皮怪物 1）bump
    skel/bind：角色用 skel='body', bind='warden'（或 'deep' 等任一身体）；袖子和手用 skel='sleeve', bind='sleeve-warden'；静态模型留空
    boxes：arch 专用，{部件名: (x0,z0,x1,z1,far)}，Unity 坐标"""
    os.makedirs(out, exist_ok=True); bones = []
    if skel: h, _ = pack('bodies'); allb = next(x for x in h['skels'] if x['name'] == skel)['bones']; used = {o.vertex_groups[g.group].name for _, _, L in parts for o in L for v in o.data.vertices for g in v.groups if g.weight > 1e-4}; bad = used - set(allb); assert not bad, f'骨架里没有这些骨骼：{bad}'; bones = [b for b in allb if b in used]
    buf = bytearray(); P = []
    for name, mat, lods in parts:
        L = []
        for o in lods:
            m = o.data.copy(); m.transform(o.matrix_world); bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(m); bm.free(); uv = m.uv_layers.active; assert uv, f'{o.name} 没有 UV'; un = uv.name; m.calc_tangents(uvmap=un); uv = m.uv_layers[un];   # 算完切线后旧引用会失效
            n = len(m.loops)
            g = lambda c, k, t=np.float32: (lambda a: (c[0].foreach_get(c[1], a), a.reshape(-1, k) if k > 1 else a)[1])(np.empty(n * k, t)); vi = g((m.loops, 'vertex_index'), 1, np.int32); co = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[vi]; nr = g((m.loops, 'normal'), 3); tg = g((m.loops, 'tangent'), 3); sg = g((m.loops, 'bitangent_sign'), 1); U = np.empty(n * 2, np.float32); uv.data.foreach_get('uv', U); U = U.reshape(-1, 2)
            cols = [b2u(co), b2u(nr), np.concatenate([b2u(tg), -sg[:, None]], 1), U]   # 换手性后副切线的符号要反过来
            key = np.concatenate([np.round(cols[0], 5), np.round(cols[1], 2), np.round(cols[2], 1), np.round(U, 5)], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); C = [c[first].astype('<f4') for c in cols]; at = len(buf)
            for c in C: buf += c.tobytes()
            if colors: ca = m.color_attributes[0]; q = np.empty(len(ca.data) * 4, np.float32); ca.data.foreach_get('color', q); q = q.reshape(-1, 4); q = q[vi] if ca.domain == 'POINT' else q; buf += (np.clip(q[first], 0, 1) * 255 + .5).astype(np.uint8).tobytes()
            if skel:
                B = np.zeros((len(m.vertices), 4), np.uint8); W = np.zeros((len(m.vertices), 4), np.float32); names = [x.name for x in o.vertex_groups]
                for v in m.vertices:
                    gs = sorted(((g.weight, names[g.group]) for g in v.groups if g.weight > 1e-4), reverse=True)[:4]; s = sum(w for w, _ in gs); assert s > 0, f'{o.name} 的顶点 {v.index} 没有权重'
                    for k, (w, b) in enumerate(gs): B[v.index, k] = bones.index(b); W[v.index, k] = w / s
                buf += B[vi][first].tobytes(); buf += W[vi][first].astype('<f4').tobytes()
            I = inv.reshape(-1, 3)[:, [0, 2, 1]].astype('<i4'); buf += I.tobytes(); L.append(dict(n=len(first), t=I.size, at=at, skin=bool(skel), col=bool(colors))); bpy.data.meshes.remove(m)
        p = dict(name=name, mat=mat, lods=L)
        if boxes and name in boxes: x = boxes[name]; p['box'] = list(x[:4]); p['far'] = x[4]
        P.append(p); print('导出', name, [l['t'] // 3 for l in L], '三角形')
    open(os.path.join(out, 'mesh.bin'), 'wb').write(buf); json.dump(dict(skel=skel, bind=bind, bones=bones, parts=P, mats=mats), open(os.path.join(out, 'mesh.json'), 'w', encoding='utf-8'), ensure_ascii=False)

# ---------- 预览 ----------
def preview(path, target=(0, 0, 1), dist=3, angle=30, height=.3, size=(900, 1100), samples=24, fov=35):
    """快速渲染一张看形状；最终效果以游戏里为准"""
    s = bpy.context.scene; c = bpy.data.objects.get('_cam')
    if not c:
        c = bpy.data.objects.new('_cam', bpy.data.cameras.new('_cam')); s.collection.objects.link(c); w = bpy.data.worlds.new('_w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.12, .14, .18, 1); s.world = w
        for p, e, col in (((-2, -3, 3.5), 220, (1, .8, .6)), ((3, 1, 2.5), 160, (.6, .75, 1))): l = bpy.data.objects.new('_l', bpy.data.lights.new('_l', 'AREA')); l.data.energy = e; l.data.size = 1.5; l.data.color = col; l.location = p; l.rotation_euler = (Vector((0, 0, 1)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(l)
    t = Vector(target); a = math.radians(angle); c.location = t + Vector((math.sin(a) * dist, -math.cos(a) * dist, height * dist)); c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.angle = math.radians(fov); s.camera = c; s.render.resolution_x, s.render.resolution_y = size; s.cycles.samples = samples; s.cycles.use_denoising = True; s.render.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True)
