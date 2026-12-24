"""造箱子用的零件库：高模零件和对应的低模零件一起生成"""
from lib import *
from mathutils import noise as mn
RNG = np.random.default_rng(11)

def mesh_of(bm, name='p'): m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); return o
def T(x=0, y=0, z=0, rx=0, ry=0, rz=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X')
def boxuv(o, grain=0, k=1., off=(0, 0)):
    """按局部坐标三向投影；grain：木纹沿哪个轴（贴图里木纹是竖直方向，即 v）"""
    m = o.data; uv = m.uv_layers.get('UVMap') or m.uv_layers.new(name='UVMap'); a = np.empty(len(m.loops) * 2, np.float32); V = verts(o); vi = np.empty(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', vi)
    for p in m.polygons:
        n = [abs(x) for x in p.normal]; ax = [0, 1, 2]
        if n[grain] == max(n): u, v = [i for i in ax if i != grain]     # 端面
        else: v = grain; u = min((i for i in ax if i != grain), key=lambda i: n[i])
        s = slice(p.loop_start, p.loop_start + p.loop_total); P = V[vi[s]]; q = np.stack([P[:, u], P[:, v]], 1) * k + off; a[p.loop_start * 2:(p.loop_start + p.loop_total) * 2] = q.reshape(-1)
    uv.data.foreach_set('uv', a)
def rough_up(o, amp, k=9., fine=.35, seed=0.):   # 顺法线轻微起伏，边角自然不直
    V, N = verts(o), norms(o); S = Vector((seed * 7.1, seed * 3.3, seed)); d = np.array([mn.noise(Vector(v) * k + S) + fine * mn.noise(Vector(v) * k * 5 + S) for v in V]); o.data.vertices.foreach_set('co', (V + N * (d * amp)[:, None]).reshape(-1).astype(np.float32)); o.data.update()

class Kit:
    def __init__(s): s.hi, s.lo = [], []
    def add(s, h, mat, low=None, M=None, rnd=None, smooth=True):
        if mat is not None: one_mat(h, mat)
        attr_set(h, 'rnd', np.full(len(h.data.vertices), RNG.random() if rnd is None else rnd))
        if M is not None: h.data.transform(M); (low.data.transform(M) if low else None)
        if smooth: h.data.polygons.foreach_set('use_smooth', [True] * len(h.data.polygons))
        s.hi.append(h); (s.lo.append(low) if low else None); return h
    def slab(s, mat, L, W, H, M, bevel=.003, amp=.0012, grain=0, low=True, cell=.012, segs=2, k=1., taper=None):
        """倒角木板/铁条，中心在原点；low=True 自动配一个低模盒子（给元组就用那个尺寸）"""
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(L, W, H), verts=bm.verts); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=segs, profile=.6, affect='EDGES'); o = mesh_of(bm)
        if cell: dense(o, cell)
        if taper: taper(o)
        boxuv(o, grain, k, RNG.random(2) * 3)
        if amp: rough_up(o, amp, 7., .4, RNG.random() * 50)
        lo = None
        if low: a = (L, W, H) if low is True else low; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=a, verts=bm.verts); (bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel * 1.1, min(a) * .3), segments=1, affect='EDGES') if min(a) > .018 else None); lo = mesh_of(bm); (taper(lo) if taper else None)
        return s.add(o, mat, lo, M)
    def rivets(s, mat, pts, r=.007, flat=.55, low=False, segs=16):
        """铆钉/钉帽：pts=[(位置, 朝向)]"""
        bm = bmesh.new(); lb = bmesh.new()
        for p, n in pts:
            k = r * RNG.uniform(.9, 1.1); R = Vector(n).to_track_quat('Z', 'Y').to_matrix().to_4x4(); bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=10, radius=1, matrix=Matrix.Translation(Vector(p)) @ R @ Matrix.Rotation(RNG.uniform(-.1, .1), 4, 'X') @ Matrix.Diagonal((k, k, k * flat, 1)))
            if low: bmesh.ops.create_cone(lb, cap_ends=True, segments=6, radius1=r, radius2=r * .55, depth=r * flat, matrix=Matrix.Translation(Vector(p) + Vector(n) * r * flat * .5) @ R)
        lo = mesh_of(lb) if low else (lb.free() or None); o = mesh_of(bm); o.data.uv_layers.new(name='UVMap'); return s.add(o, mat, lo)
    def tube(s, mat, pts, rad, segs=20, low=6, lowstep=4, twist=0, uvk=1., caps=True, shape=None, sub=6, ridge=None, M=None):
        """沿折线的管子（样条插值）；rad 可以是列表。twist：绳股圈数/米。shape(θ)→截面倍率。low：低模边数（0 不要低模），lowstep：低模每隔几个控制段取一环"""
        P = np.array(pts, float); n = len(P); R = np.array(rad if hasattr(rad, '__len__') else [rad] * n, float)
        def cr(A, t): i = min(int(t), n - 2); f = t - i; a, b, c, d = A[max(i - 1, 0)], A[i], A[i + 1], A[min(i + 2, n - 1)]; return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
        def sweep(ts, sg, fancy):
            C = np.array([cr(P, t) for t in ts]); rr = np.array([max(float(cr(R, t)), 1e-4) for t in ts]); D = np.gradient(C, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; up = np.array([0, 0, 1.]) if abs(D[0][2]) < .9 else np.array([1., 0, 0]); u = np.cross(D[0], up); u /= np.linalg.norm(u); bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); rings = []; ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
            for i in range(len(C)):
                u = u - D[i] * u.dot(D[i]); u /= np.linalg.norm(u); v = np.cross(D[i], u); ring = []
                for j in range(sg):
                    a = 2 * math.pi * j / sg; k = 1.
                    if fancy and twist: k = .80 + .30 * abs(math.sin(1.5 * (a + ln[i] * twist * 2 * math.pi / 1.)))   # 三股绳
                    if fancy and shape: k *= shape(a, ln[i], i / len(C))
                    ring.append(bm.verts.new(C[i] + (u * math.cos(a) + v * math.sin(a)) * rr[i] * k))
                rings.append(ring)
            for i in range(len(C) - 1):
                for j in range(sg):
                    q = (j + 1) % sg; f = bm.faces.new((rings[i][j], rings[i][q], rings[i + 1][q], rings[i + 1][j]))
                    for l, w in zip(f.loops, ((j / sg, ln[i]), ((j + 1) / sg, ln[i]), ((j + 1) / sg, ln[i + 1]), (j / sg, ln[i + 1]))): l[uv].uv = (w[0] * (uvk * .2 if fancy else 1.), w[1] * uvk)
            if not fancy:   # 低模：展成长条，单位米
                w = 2 * math.pi * float(rr.mean())
                for q_, f in enumerate(bm.faces):   # 太长的分段摆开，免得一根长条拖低整张图的密度
                    i = q_ // sg; c = int(ln[i] / .42); [setattr(l[uv], 'uv', (l[uv].uv.x * w + c * w * 1.3, l[uv].uv.y / uvk - c * .42)) for l in f.loops]
            if caps: bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
            o = mesh_of(bm); o['strip'] = 0 if fancy else 1; return o
        h = sweep(np.linspace(0, n - 1, (n - 1) * sub + 1), segs, True); lo = None
        if low: t = list(np.arange(0, n - 1 - lowstep * .5, lowstep)) + [n - 1]; lo = sweep(t, low, False)
        return s.add(h, mat, lo, M)
    def lathe(s, mat, prof, M, segs=48, low=10, lowprof=None):
        h = lathe(prof, segs)[0]; lo = lathe(lowprof or prof, low)[0] if low else None; (lo.__setitem__('strip', 1) if lo else None); return s.add(h, mat, lo, M)
    def mesh(s, mat, o, low=None, M=None, lowtris=0):
        if lowtris: low = decimate(o, lowtris)
        return s.add(o, mat, low, M)
    def finish(s, angle=40, cull=True, floor=.004, margin=.002, uvangle=60, target=0, sharp_uv=True):
        for h in s.hi:
            if not h.data.uv_layers: h.data.uv_layers.new(name='UVMap')
        G_ = {}
        for h in s.hi: G_.setdefault(h.data.materials[0].name, []).append(h)
        s.hi = [join(v, 'hi_' + k) if len(v) > 1 else v[0] for k, v in G_.items()]
        A = [l for l in s.lo if l.get('strip')]; B = [l for l in s.lo if not l.get('strip')]   # 管子和旋转体保留自己的长条展开，其余自动展开
        for l in B:
            while l.data.uv_layers: l.data.uv_layers.remove(l.data.uv_layers[0])
        if B: b_ = join(B, 'lowb') if len(B) > 1 else B[0]; unwrap(b_, uvangle, .001); A.append(b_)
        for l in A: l.data.uv_layers[0].name = 'UVMap'
        low = join(A, 'low') if len(A) > 1 else A[0]; print('  高模', sum(tris(h) for h in s.hi), '低模', tris(low))
        if cull: cull_hidden(low, floor=floor)
        if target and tris(low) > target: low = lowpoly(low, target, angle)
        shade(low, angle); repack(low, margin); print('  低模', tris(low)); return low

def curl(p, a, L, bend, n=14, power=1.6, plane=None):
    """卷曲触须的中心线：从平面点 p 沿角度 a 出发，越往尖端卷得越紧；plane(x, z)→三维点"""
    q = np.array(p, float); out = []; st = L / (n - 1)
    for i in range(n): out.append(plane(*q)); t = i / (n - 1); q = q + np.array([math.cos(a), math.sin(a)]) * st * (1 - .35 * t); a += bend * (t ** power) * st / L * 6
    return out
def suckers(k, mat, pts, rad, side, r=.42, every=1, start=1):   # 吸盘：贴在触须一侧的小圆环
    bm = bmesh.new(); P = [Vector(x) for x in pts]
    for i in range(start, len(P) - 1):
        for f in (0., .5):
            p = P[i].lerp(P[i + 1], f); d = (P[min(i + 1, len(P) - 1)] - P[i - 1]).normalized(); R = (rad[i] * (1 - f) + rad[i + 1] * f); n = side(p, d).normalized(); q = max(R * r, .0022); M = Matrix.Translation(p + n * R * .86) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4(); prof = [(q * 1., -q * .4), (q * 1.05, q * .15), (q * .85, q * .38), (q * .6, q * .30), (q * .35, -q * .05), (0.0005, -q * .15)]; K = 12
            rg = [[bm.verts.new(M @ Vector((a * math.cos(2 * math.pi * j / K), a * math.sin(2 * math.pi * j / K), z))) for j in range(K)] for a, z in prof]; [bm.faces.new((rg[u][j], rg[u][(j + 1) % K], rg[u + 1][(j + 1) % K], rg[u + 1][j])) for u in range(len(prof) - 1) for j in range(K)]
    o = mesh_of(bm); o.data.uv_layers.new(name='UVMap'); return k.add(o, mat)
def grid(f, nu, nv, wrap=True, name='g'):   # f(u, v)→点；u 绕一圈
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); R = [[bm.verts.new(f(i / nu, j / (nv - 1))) for i in range(nu if wrap else nu + 1)] for j in range(nv)]
    for j in range(nv - 1):
        for i in range(nu):
            k = (i + 1) % nu if wrap else i + 1; F = bm.faces.new((R[j][i], R[j][k], R[j + 1][k], R[j + 1][i]))
            for l, q in zip(F.loops, ((i / nu, j / (nv - 1)), ((i + 1) / nu, j / (nv - 1)), ((i + 1) / nu, (j + 1) / (nv - 1)), (i / nu, (j + 1) / (nv - 1)))): l[uv].uv = q
    return mesh_of(bm, name)

def shot(obs, name):   # 不烘焙，直接看高模；环境变量 SHOT=1
    a, b = bbox(*obs); r = float(np.linalg.norm(b - a)); c = tuple((a + b) / 2)
    for o in bpy.data.objects: o.hide_render = o.type == 'MESH' and o not in obs
    for i, (an, h, k) in enumerate(((155, .35, 1.7), (195, .15, 1.0), (75, .6, 1.7))): preview(f'{WORK}/tmp/s{i}_{name}.png', c, r * k, an, h, (900, 700), 10)

def spark(kind, at, r):
    """悬浮标记：game 会把 light 材质染成档位色。0 菱晶 1 菱晶加细环 2 四芒星加环"""
    bm = bmesh.new(); n = 6; ring = [bm.verts.new((r * .55 * math.cos(i * math.pi / 3), r * .55 * math.sin(i * math.pi / 3), 0)) for i in range(n)]; a, b = bm.verts.new((0, 0, r * 1.05)), bm.verts.new((0, 0, -r * 1.05))
    for i in range(n): bm.faces.new((ring[i], ring[(i + 1) % n], a)); bm.faces.new((ring[(i + 1) % n], ring[i], b))
    if kind >= 1:
        K = 12; R0, R1 = r * .95, r * 1.05; I = [[bm.verts.new((q * math.cos(2 * math.pi * i / K), q * math.sin(2 * math.pi * i / K), 0)) for i in range(K)] for q in (R0, R1)]; [bm.faces.new((I[0][i], I[1][i], I[1][(i + 1) % K], I[0][(i + 1) % K])) for i in range(K)]
    if kind == 2:
        for s in range(4):
            c = Matrix.Rotation(s * math.pi / 2 + math.pi / 4, 3, 'Z'); q = [bm.verts.new(c @ Vector(v)) for v in ((r * 1.5, 0, 0), (r * .3, r * .16, 0), (r * .3, -r * .16, 0), (r * .3, 0, r * .16), (r * .3, 0, -r * .16))]; [bm.faces.new((q[0], q[x], q[y])) for x, y in ((1, 3), (3, 2), (2, 4), (4, 1))]
    o = mesh_of(bm, 'light'); o.data.transform(Matrix.Translation(at)); o.data.uv_layers.new(name='UVMap'); return o

# ---------- 材质 ----------
def wood(name, tint=(1, 1, 1), sat=.8, val=1., tex='rough_wood', damp=.10, stencil=None, wear=(.34, .25, .16), salt=.35, wet_k=.45, drip=False):
    g = G(name); c, r, m, n, a = g.ph(tex, tex, '2k', 1.3); rnd = g.attr('rnd'); c = g.hsv(c, .5, sat, g.lerp(rnd, val * .72, val * 1.22)); c = g.tint(c, tint); big = g.noise(5, 5, .6); fine = g.noise(70, 5, .7)
    c = g.tint(c, g.ss(big, .3, .7, .8, 1.15)); wet = g.ss(g.add(g.z, g.mul(g.sub(big, .5), .2)), damp + .06, damp - .06); c = g.tint(c, g.ss(wet, 0, 1, 1, wet_k)); r = g.lerp(wet, g.max(r, .6), .42)
    if stencil:
        cb = g.t.nodes.new('ShaderNodeCombineXYZ'); f, (w, h, z0) = stencil; g.put(cb.inputs[0], g.add(g.math('DIVIDE', g.mul(g.x, -1.), w), .5)); g.put(cb.inputs[1], g.math('DIVIDE', g.sub(g.z, z0), h)); im = g.tex(f, True, cb.outputs[0]); im.node.extension = 'CLIP'; k = g.mul(g.sep(im)[0], g.ss(g.ny, .7, .9), g.ss(g.add(g.mul(fine, .6), g.mul(g.lum(c), 2.2)), .30, .46), g.ss(big, .22, .42)); c = g.mix(g.mul(k, .85), c, (.46, .43, .36)); r = g.lerp(k, r, .8)
    e = g.mul(g.edge(.006), g.ss(g.add(fine, g.mul(big, .4)), .55, .85)); c = g.mix(g.mul(e, .8), c, wear)
    s = g.mul(g.ss(g.noise(13, 6, .7, g.shift(g.P, (3, 7, 1))), .58, .74), g.ss(fine, .42, .6), salt); c = g.mix(s, c, (.5, .48, .43))
    if drip: d = g.mul(g.attr('drip'), g.ss(g.noise(90, 4, .6, g.scale(g.P, (1, 1, .12))), .3, .6)); c = g.mix(g.mul(d, .8), c, (.10, .045, .02)); r = g.lerp(d, r, .85)
    cv = g.cavity(.018); c = g.mix(g.mul(cv, .85), c, g.tint(c, .28)); return g.out(c, r, 0., g.bump(fine, .0008, .35, n))
def metal(name, base=(.09, .087, .085), rough=.5, rust=.5, worn=(.32, .31, .30), patina=None, hammered=.4, grime=.8, metalness=.95, k=60, wear_d=.004):
    """铁、黄铜、金：边角磨亮、锈或铜绿积在缝里"""
    g = G(name); big = g.noise(9, 5, .65); fine = g.noise(160, 5, .7); c = g.tint(base, g.ss(big, .3, .7, .85, 1.14)); r = g.add(rough, g.mul(g.sub(fine, .5), .35)); m = metalness; cav = g.cavity(.012); e = g.mul(g.edge(wear_d), g.ss(fine, .32, .55)); c = g.mix(g.mul(cav, grime), c, g.tint(c, .22)); r = g.lerp(g.mul(cav, grime), r, .85); q = None
    if rust: c, r, m, q = g.rusty(c, r, m, g.mul(g.max(g.ss(big, .45, .68), g.mul(cav, .8), g.ss(g.z, .12, .0, 0, .5)), rust), k)
    if patina: f = g.mul(g.max(g.mul(cav, .9), g.ss(big, .52, .72, 0, .75)), g.ss(g.noise(45, 5, .7), .4, .62), patina[3]); c = g.mix(f, c, patina[:3]); r = g.lerp(f, r, .92); m = g.mul(m, g.inv(g.mul(f, .9))) if not isinstance(m, float) else g.mul(g.inv(g.mul(f, .9)), m)
    e = g.mul(e, g.inv(g.mul(q, .6)) if q is not None else 1.); c = g.mix(g.mul(e, .85), c, worn); r = g.lerp(e, r, max(rough - .2, .18)); h = g.add(g.mul(g.noise(38, 2, .5), hammered), g.mul(fine, .25)); return g.out(c, r, m, g.bump(h if q is None else g.add(h, g.mul(q, .6)), .0016, .5))
def scales(g, u, v, k=30., R=.66):
    """鱼鳞：返回 (边缘度 0~1, 每片随机数)；u v 是米"""
    U, W = g.mul(u, k), g.mul(v, k * 1.25); r = g.math('FLOOR', W); fv = g.sub(W, r)
    def one(row, dv): o = g.mul(g.math('PINGPONG', row, 1.), .5); a = g.add(U, o); i = g.math('FLOOR', a); f = g.sub(g.sub(a, i), .5); return g.math('SQRT', g.add(g.mul(f, f), g.mul(dv, dv))), g.math('FRACT', g.mul(g.math('SINE', g.add(g.mul(i, 12.9), g.mul(row, 78.2))), 437.5))
    d1, n1 = one(g.add(r, 1.), g.sub(1., fv)); d0, n0 = one(r, g.mul(fv, .0)); q = g.math('LESS_THAN', d1, R); return g.lerp(q, g.ss(g.add(d0, g.mul(fv, .35)), .0, .9, .1, .75), g.ss(d1, .0, R)), g.lerp(q, n0, n1)
def ropemat(name='rope', c0=(.20, .15, .09)): g = G(name); f = g.noise(260, 3, .7); b = g.noise(12, 4); c = g.tint(c0, g.ss(f, .3, .7, .55, 1.35)); c = g.tint(c, g.ss(b, .35, .65, .6, 1.1)); c = g.mix(g.mul(g.cavity(.006), .8), c, g.tint(c, .25)); return g.out(c, .92, 0., g.bump(f, .0006, .8))
