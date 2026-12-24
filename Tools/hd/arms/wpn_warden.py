"""守夜人细剑。护手和配重来自 Poly Haven antique_estoc（CC0，4k），剑身、握柄、缠皮、铜丝、铭饰重做。先跑 etch.py 生成蚀刻图。"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from sleeve import *; from pack import pack_uv, drop_uv, smart, fuse
Z0, Z1 = .126, 1.0815
def half(z): return np.where(z < .97, .0168 - .0052 * (z - Z0) / (.97 - Z0), (.0116) * np.sqrt(np.clip((Z1 - z) / (Z1 - .97), 0, 1)) ** 1.25)
def thick(z): return np.where(z < .97, .0044 - .0016 * (z - Z0) / (.97 - Z0), .0028 * np.clip((Z1 - z) / (Z1 - .97), 0, 1) ** .6)
def face(u, z, detail=True):
    """剑身一面：u 从 -1 到 1，返回 (x, y)；面朝 -Y"""
    a = np.abs(u); w = half(z); t = thick(z); k = np.where(a < .80, 1 - .62 * (a / .80) ** 1.25, .38 * (1 - (a - .80) / .20) ** .85); f = sstep(.72, .60, z) * sstep(.128, .150, z); g = .40 * sstep(1.02, .7, z) + .02; y = t * k - f * .0017 * sstep(g, g * .55, a) * (1 + .15 * (1 - a / g))
    if detail: n = np.clip(pnoise(np.stack([z * 95, np.sign(u) * 3.3, 0 * z + 2], -1).reshape(-1, 3)).reshape(np.shape(z)) - .48, 0, 1) + .8 * np.clip(pnoise(np.stack([z * 260, np.sign(u) * 7.7, 0 * z], -1).reshape(-1, 3)).reshape(np.shape(z)) - .60, 0, 1); w = w - .0022 * n * sstep(.86, 1, a) * sstep(.16, .3, z)
    return u * w, -y
def blade(us, zs, name, detail):
    U, Z = np.meshgrid(us, zs); x, y = face(U, Z, detail); o = make(np.stack([x, y, Z], -1).reshape(-1, 3), grid(len(us), len(zs), False), name); attr(o, 'rest', np.stack([x, 0 * x, Z], -1).reshape(-1, 3)); attr(o, 'eu', ((Z - .152) / .36).reshape(-1)); attr(o, 'ev', (x / .034 + .5).reshape(-1)); attr(o, 'eg', np.abs(U).reshape(-1)); return o
def steel(name, blade=False):
    m = Mat(name); R = m.attr('rest', True) if blade else m.obj(); big = m.noise(R, 22, 6, .62); mid = m.noise(R, 140, 5, .6); pit = m.noise(R, 520, 3, .6); streak = m.noise(m.scale(R, (1, 1, .035)), 1500, 3, .6); scr = m.noise(m.scale(R, (1, 1, .22)), 420, 2, .6, .4).step(.655, .70); pt = m.geo('Pointiness'); edge = pt.step(.51, .57); cav = (pt.step(.49, .43) + m.ao(.006).step(.8, .4)).sat(); stain = (big.step(.50, .66) * mid.step(.35, .6)).sat(); rust = (big.step(.60, .74) * pit.step(.5, .62)).sat()
    c = m.mix(stain * .8 + (mid - .5) * .35, (.225, .22, .21), (.10, .088, .076)); c = m.mix(rust * .5, c, (.13, .062, .03)); r = (.43 + stain * .16 + (streak - .5) * .16 + (mid - .5) * .16 + rust * .3 + scr * .10); me = 1. - rust * .55; h = streak * .000012 + mid * .00004 - scr * .00003 - rust * pit * .00012 - stain * .00003
    if blade:
        ez = m.attr('eg'); hone = ez.step(.80, .84); t = m.img(WORK + 'tmp/img/etch.png', m.vec(m.attr('eu'), m.attr('ev'), 0.), channel=None, box=False); inr = m.attr('eu').step(0., .002) * m.attr('eu').step(1., .998); e = m.rgb(t); et = (e[0] * inr).sat(); gi = (e[1] * inr * mid.step(.36, .50)).sat(); c = m.mix(hone * .7, c, (.36, .36, .355)); r = r - hone * .08; c = m.mix(et * .95, c, (.030, .024, .020)); c = m.mix(gi, c, (.52, .33, .11)); r = r + et * .25 - gi * .28; h = h - et * .00020 + gi * .00012; me = me - (et - gi).sat() * .6
    c = m.mix(edge * .55, c, (.45, .44, .43)); r = r - edge * .06; c = m.mix(cav * .8, c, (.075, .055, .042)); r = (r + cav * .3).sat().max(.2); return m.done(c, r, (me - cav * .45).sat(), h)
def ph_parts():
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=WORK + 'dl/estoc/estoc.gltf'); o = [x for x in bpy.data.objects if x not in before and x.type == 'MESH'][0]; o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); o.data.transform(Matrix.Scale(.86, 4)); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free(); select(o); bpy.ops.mesh.separate(type='LOOSE'); L = [x for x in bpy.data.objects if x not in before and x.type == 'MESH']
    def z(x): q = verts(x); return q[:, 2].min(), q[:, 2].max(), np.ptp(q[:, 0])
    g = next(x for x in L if z(x)[2] > .3); p = next(x for x in L if z(x)[0] < -.15); [bpy.data.objects.remove(x) for x in L if x not in (g, p)]; return g, p
def grip_r(z): t = (z + .112) / .228; b = .0140 + .0019 * np.sin(np.pi * np.clip((t - .08) / .84, 0, 1)) ** .8 - .0010 * sstep(.55, .0, t); return b
def grip_mesh(n, zs, name, detail):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); Z, A = np.meshgrid(zs, a, indexing='ij'); r = grip_r(Z); hx = (Z / .0125 - A / (2 * np.pi)); q = hx % 1 - .5; h = 0 * r
    if detail: h = .0009 * (1 - (np.abs(q) * 2) ** 6) - .0006 * (np.abs(q) > .47) + .00025 * fbm(np.stack([np.cos(A) * .7, np.sin(A) * .7, Z * 60], -1).reshape(-1, 3), 3).reshape(r.shape) - .0004 * np.clip(ridge(np.stack([np.cos(A) * 1.1, np.sin(A) * 1.1, Z * 130], -1).reshape(-1, 3), 2).reshape(r.shape) - .55, 0, 1)
    else: h = h + .0006
    P = np.stack([(r + h) * np.cos(A) * 1.08, (r + h) * np.sin(A) * .92, Z], -1).reshape(-1, 3); o = make(P, grid(n, len(zs)), name); attr(o, 'rest', np.stack([A * .015, Z, 0 * Z], -1).reshape(-1, 3)); return o
def ring(prof, n, name): o = knob([(r, z) for r, z in prof], n, name); o.data.transform(Matrix.Diagonal((1.08, .92, 1, 1))); return o
def main(out, size=2048, samples=24):
    st = steel('steel'); sb = steel('blade', True); br = brass(); hi = []; lo = []
    hb = blade(np.linspace(-1, 1, 81), np.linspace(Z0, Z1, 2400), 'bh', True); hb.data.materials.append(sb); hi.append(hb)
    zs = np.r_[np.linspace(Z0, .97, 13), np.linspace(.99, 1.076, 7), Z1 - .0008]; us = np.array([-1, -.82, -.42, -.24, 0, .24, .42, .82, 1]); lb = blade(us, zs, 'bl', False); me = lb.data; u = np.empty((len(me.loops), 2), np.float32); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); P = verts(lb); cut = np.array([zs[5], zs[10]]); fz = np.repeat(np.array([P[list(p.vertices), 2].mean() for p in me.polygons]), 4); seg = (fz > cut[0]).astype(int) + (fz > cut[1]); u[:, 0] = P[vi, 2] - np.array([0, cut[0], cut[1]])[seg]; u[:, 1] = P[vi, 0] + seg * .05; me.uv_layers.new(name='UVMap').data.foreach_set('uv', u.reshape(-1)); me.attributes.new('bl', 'INT', 'FACE').data.foreach_set('value', np.ones(len(me.polygons), np.int32)); lo.append(lb)
    g, p = ph_parts()
    for o, m in ((g, st), (p, st)):
        drop_uv(o, 'none'); h = subdiv(copy(o), 2); h.data.materials.clear(); h.data.materials.append(m); hi.append(h); o.data.materials.clear(); smart(o, 70); lo.append(o)
    gh = grip_mesh(160, np.linspace(-.112, .119, 1100), 'gh', True); gh.data.materials.append(hide('gripm', (.105, .045, .026), (.26, .14, .075), (.3, .2, .1), k=9., rough=.52, flat=False)); hi.append(gh); gl = grip_mesh(20, np.linspace(-.112, .119, 9), 'gl', False); tube_uv(gl, 20, 9, (0, .097), np.linspace(0, .231, 9)); lo.append(gl)
    # 双股扭花铜丝沿皮缝绕上去
    zz = np.linspace(-.098, .104, 3000); A = (zz / .0125 - .5) * 2 * np.pi
    for ph in (0, np.pi):
        tw = A * 14 + ph; r = grip_r(zz) + .0004 + .00045 * np.cos(tw); z = zz + .00045 * np.sin(tw); C = np.stack([r * np.cos(A) * 1.08, r * np.sin(A) * .92, z], 1); T = np.gradient(C, axis=0); T = nrm_rows(T); N = np.stack([np.cos(A), np.sin(A), 0 * A], 1); B = np.cross(T, N); q = np.linspace(0, 2 * np.pi, 6, endpoint=False); W_ = (C[:, None] + .00052 * (np.cos(q)[None, :, None] * N[:, None] + np.sin(q)[None, :, None] * B[:, None])).reshape(-1, 3); w = make(W_, grid(6, len(C)), 'wire'); w.data.materials.append(br); hi.append(w)
    for zc, s, k in ((.108, 1, 1.0), (-.106, -1, .93)):   # 两头铜箍
        f = [(.0125, -.0085), (.0163, -.0085), (.0172, -.0072), (.0163, -.0058), (.0164, -.0030), (.0186, -.0012), (.0192, .0006), (.0184, .0024), (.0166, .0040), (.0168, .0072), (.0180, .0082), (.0172, .0098), (.012, .0100)]; f = [(r * k, zc + s * z) for r, z in f]; h = subdiv(ring(f, 72, 'ferh'), 2); q = verts(h); a = np.arctan2(q[:, 1], q[:, 0]); b = np.abs(s * (q[:, 2] - zc) - .0006) < .0022; q[:, :2] *= (1 + .035 * b * np.sign(np.sin(a * 30 + (q[:, 2] - zc) * 900)) * np.abs(np.sin(a * 30 + (q[:, 2] - zc) * 900)) ** .6)[:, None]; setv(h, q); h.data.materials.append(br); hi.append(h); l = ring(f, 20, 'ferl'); smart(l, 50); lo.append(l)
    for s in (-1, 1):   # 护手正中的铜徽：一只放光的眼
        f = [(0, .0030), (.0030, .0028), (.0042, .0018), (.0072, .0022), (.0088, .0018), (.0100, .0034), (.0112, .0034), (.0120, .0020), (.0120, -.006)]; T_ = Matrix.Translation((0, s * .0158, .1325)) @ Matrix.Rotation(math.radians(90 * (1 if s < 0 else -1)), 4, 'X'); h = subdiv(knob(f, 64, 'medh'), 2); q = verts(h); r = np.hypot(q[:, 0], q[:, 1]); a = np.arctan2(q[:, 1], q[:, 0]); q[:, 2] += .0006 * ((r > .0045) & (r < .0085)) * np.clip(np.cos(a * 12) * 1.6, -1, 1) - .0009 * (r < .0011); setv(h, q); h.data.materials.append(br); h.data.transform(T_); hi.append(h); l = knob([(0, .0030), (.0095, .0030), (.0112, .0034), (.0120, .0018), (.0120, -.006)], 18, 'medl'); disc_uv(l, (0, 0, .03), .012); l.data.transform(T_); lo.append(l)
    low = join(lo, 'sword'); drop_uv(low); low.data.polygons.foreach_set('use_smooth', [True] * len(low.data.polygons)); pack_uv(low); mt = bake(low, fuse(hi), out, 'sword', size=size, samples=samples, extrude=.0025, ray=.006, margin=8)
    # 另一面剑身是这一面绕 Z 转半圈，共用贴图
    q = bmesh.new(); q.from_mesh(low.data); ly = q.faces.layers.int['bl']; keep = [f for f in q.faces if f[ly] == 1]; dup = bmesh.ops.duplicate(q, geom=keep)['geom']; vs = [v for v in dup if isinstance(v, bmesh.types.BMVert)]; bmesh.ops.rotate(q, verts=vs, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi, 3, 'Z')); q.to_mesh(low.data); q.free(); print('背面复制', len(keep)); export(out, [('sword', 0, [low])], [mt]); print('细剑', tris(low)); bpy.ops.wm.save_as_mainfile(filepath=WORK + 'tmp/wpn_warden.blend')
if __name__ == '__main__': reset(3); q = 'fast' in sys.argv; main(os.path.join(sys.argv[sys.argv.index('--') + 1], 'wpn_warden'), 1024 if q else 2048, 6 if q else 8)
