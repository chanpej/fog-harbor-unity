"""港口三样：木箱 herd_1、木桶 herd_2、街灯 herd_17 / herd_18。用法：blender … -P harbor.py -- crate barrel lamp"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lib import *

def nails(points, r=.0042, name='nail'):
    """钉子头：points=[(位置, 朝向)]，做成略扁的圆帽，烘到低模法线里"""
    bm = bmesh.new(); rng = np.random.default_rng(3)
    for p, n in points:
        k = r * rng.uniform(.85, 1.15); M = Matrix.Translation(Vector(p) + Vector(n) * k * rng.uniform(-.05, .15)) @ Vector(n).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(rng.uniform(-.12, .12), 4, 'X') @ Matrix.Diagonal((k, k, k * .45, 1)); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=1, matrix=M)
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); select(o); bpy.ops.object.shade_smooth(); return o
def iron(name, rust=.75):
    g = G(name); f = g.ss(g.noise(35, 5), .2, .8, rust - .35, rust + .25); c, r, m, q = g.rusty((.09, .085, .08), .5, .9, f, 220); return g.out(c, r, m, g.bump(g.noise(700, 3), .0006, .6))

def crate():
    reset(3); S = load('wooden_crate_02'); hi = join(list(S.values()), 'hi'); weld(hi, 1e-6); lo_b, hi_b = bbox(hi); print('尺寸', lo_b, hi_b)
    low = copy(hi, 'low'); cull_hidden(low, floor=-.005); low = lowpoly(low, 2450, 45); repack(low)
    # 锈源：贴图里的金属包角
    img = load_image(f'{SRC}/wooden_crate_02/textures/wooden_crate_02_arm_4k.jpg', 1024)[..., 2]; dense(hi, .009); uv = np.array([l.uv[:] for l in hi.data.uv_layers[0].data]); vi = np.array([l.vertex_index for l in hi.data.loops]); mt = np.zeros(len(hi.data.vertices)); mt[vi] = img[np.clip((uv[:, 1] * 1024).astype(int), 0, 1023), np.clip((uv[:, 0] * 1024).astype(int), 0, 1023)]; V, N = verts(hi), norms(hi); src = V[mt > .5]; print('  高模', tris(hi), '金属点', len(src))
    # 沿盖板边和箱体四角补钉子
    tree = BVHTree.FromPolygons([v.co for v in hi.data.vertices], [p.vertices[:] for p in hi.data.polygons]); pts = []; rng = np.random.default_rng(5)
    def hit(o, d):
        p, n, i, t = tree.ray_cast(Vector(o), Vector(d))
        if p is not None and n.dot(Vector(d)) < -.8: pts.append((p, n))
    for sx in (-1, 1):
        for y in np.linspace(-.47, .47, 9): hit((sx * .195, y + rng.uniform(-.01, .01), 1), (0, 0, -1))
        for y in np.linspace(-.46, .46, 7): hit((sx, y + rng.uniform(-.01, .01), .032), (-sx, 0, 0))
    for sy in (-1, 1):
        for x in np.linspace(-.17, .17, 5): hit((x, sy * .485, 1), (0, 0, -1))
        for x in (-.19, -.1, .1, .19): hit((x, sy, .032), (0, -sy, 0))
    nl = one_mat(nails(pts), iron('nail', .8)); src = np.concatenate([src, np.array([p[:] for p, _ in pts])]); streaks(hi, src, .11, .009)
    g = G('wood'); c, r, m, n, a = g.ph('wooden_crate_02', 'wooden_crate_02', '4k', 1.15); L = g.lum(c); wood = g.inv(m)
    big = g.noise(5, 5, .6); fine = g.noise(60, 5, .65); grain = g.noise(26, 5, .6, g.scale(g.P, (6, .8, 6)))
    c = g.mix(.45, c, g.hsv(c, .5, .55, 1.15)); c = g.tint(c, g.ss(big, .3, .7, .78, 1.18))                         # 日晒褪色，深浅不匀
    damp = g.ss(g.add(g.z, g.mul(g.sub(big, .5), .22)), .20, .03); top = g.mul(g.ss(g.nz, .6, .95), g.ss(big, .5, .62)); wet = g.mul(g.max(damp, g.mul(top, .55)), wood)   # 底部返潮、盖上积水处
    e = g.mul(g.edge(.007), g.ss(g.add(fine, g.mul(big, .5)), .55, .85), wood); c = g.mix(g.mul(e, .85), c, g.tint((.36, .25, .15), g.ss(grain, .3, .7, .75, 1.2)))   # 边角磨出新木色
    c = g.tint(c, g.ss(wet, 0, 1, 1, .42)); r = g.lerp(wet, g.add(r, .06), g.mul(r, .62))
    line = g.sub(g.add(g.z, g.mul(g.sub(g.noise(9, 4), .5), .10)), .155); tide = g.mul(g.ss(g.math('ABSOLUTE', line), .03, .0), g.ss(g.noise(40, 6, .75), .42, .62), g.ss(g.noise(3.5, 3, .5, g.shift(g.P, (1, 2, 3))), .44, .6)); spots = g.mul(g.ss(g.noise(14, 6, .7, g.shift(g.P, (3, 7, 1))), .6, .72), g.ss(fine, .45, .6), .6); salt = g.mul(g.max(tide, spots), wood, g.inv(g.mul(e, .7))); c = g.mix(g.mul(salt, .6), c, (.50, .49, .45)); r = g.lerp(salt, r, .92)   # 盐霜
    dr = g.mul(g.attr('drip'), g.ss(g.noise(90, 4, .6, g.scale(g.P, (1, 1, .12))), .3, .6), wood); c = g.mix(g.mul(dr, .8), c, g.tint((.17, .065, .025), g.ss(fine, .3, .7, .7, 1.2)))   # 锈水
    cav = g.mul(g.cavity(.015), .8); c = g.mix(cav, c, g.tint(c, .35))
    rc, rr, rm, q = g.rusty(c, r, m, g.mul(m, g.ss(g.noise(18, 5), .3, .62, .1, .95)), 90); g.out(rc, rr, rm, g.bump(g.add(g.mul(salt, .5), g.mul(q, .7)), .0012, .5, n)); one_mat(hi, g.m)
    out = clean(HD + '/herd_1'); mt = bakes(low, [hi, nl], out, 'crate', 2048, .006, .014); mt['two'] = False; density(low, 2048); L1 = decimate(low, 650); shade(L1, 50); export(out, [('crate', 0, [low, L1])], [mt])

def barrel():
    reset(3); S = load('wine_barrel_01'); hi = join(list(S.values()), 'hi'); weld(hi, 1e-6); print('尺寸', *bbox(hi)); 
    H = [(.013, .3058, .3140, .063), (.107, .3246, .3302, .136), (.2555, .3556, .3622, .2965), (.5755, .3624, .3550, .6205), (.7355, .3300, .3240, .7675), (.8105, .3146, .3056, .8605)]; body = lambda z: float(np.interp(z, [0, .101, .245, .305, .377, .437, .497, .565, .63, .733, .805, .872], [.2985, .3208, .3500, .3603, .3700, .3715, .3700, .3620, .3500, .3290, .3140, .3012]))   # 六道铁箍：下沿高、半径、上沿半径、上沿高
    prof = [(.2975, 0.)]
    for z0, r0, r1, z1 in H: prof += [(body(z0) - .001, z0), (r0, z0 + .0005), (r1, z1 - .0005), (body(z1) - .001, z1)]
    prof += [(body(z), z) for z in (.38, .437, .5)] + [(.3005, .8712), (.287, .8715), (.281, .8375)]; prof = sorted(prof[:-3], key=lambda p: p[1]) + prof[-3:]; SEG = 30
    side, W, Hh, L = lathe(prof, SEG); k = 1.02; R = .281 * k; top = disc(.2815, .8375, SEG, uvat=(W + .02 + R, R + .01), k=k); a = -math.pi / 2; bung = lathe([(.026, 0.), (.0245, .018), (.018, .0205)], 8, stretch=1.)[0]; cap = disc(.018, .0205, 8, uvat=(.3, .03)); bung = join([bung, cap]); bung.data.transform(Matrix.Translation((.0025, .3655, .4365)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')); u = bung.data.uv_layers.active.data
    for l in u: l.uv = (l.uv.x * 1.6 + W + .03, l.uv.y * 1.6 + 2 * R + .06)
    WW = max(W + .04 + 2 * R, Hh); b1 = copy(bung, 'b1'); low = join([side, top, bung], 'low'); weld(low, 1e-4); uv_fit(low, WW); shade(low, 38); print('  低模', tris(low), 'UV 边长', WW)
    pick = [0, *[i for i, p in enumerate(prof) if any(abs(p[1] - z) < .003 for z in (.107, .2555, .437, .6205, .7675))][::2], len(prof) - 3, len(prof) - 2, len(prof) - 1]; pick = sorted(set(pick)); L1 = lathe([prof[i] for i in pick], 20, arc=L[pick])[0]
    for l in L1.data.uv_layers.active.data: l.uv.y = l.uv.y if l.uv.y <= L[-1] + 1e-6 else l.uv.y
    t1 = disc(.2815, .8375, 20, uvat=(W + .02 + R, R + .01), k=k); L1 = join([L1, t1, b1], 'lod1'); weld(L1, 1e-4); uv_fit(L1, WW); shade(L1, 38)
    dense(hi, .011); img = load_image(f'{SRC}/wine_barrel_01/textures/wine_barrel_01_arm_4k.jpg', 1024)[..., 2]; uv = np.array([l.uv[:] for l in hi.data.uv_layers[0].data]); vi = np.array([l.vertex_index for l in hi.data.loops]); mt = np.zeros(len(hi.data.vertices)); mt[vi] = img[np.clip((uv[:, 1] * 1024).astype(int), 0, 1023), np.clip((uv[:, 0] * 1024).astype(int), 0, 1023)]; V = verts(hi); src = V[mt > .5]; print('  高模', tris(hi), '金属点', len(src)); rng = np.random.default_rng(2)
    a = np.arctan2(src[:, 1], src[:, 0]); keep = np.zeros(len(src), bool)   # 只在部分角度淌锈水，才像真的
    for t in rng.uniform(-np.pi, np.pi, 26): keep |= np.abs((a - t + np.pi) % (2 * np.pi) - np.pi) < rng.uniform(.015, .05)
    streaks(hi, src[keep], .16, .014)
    g = G('barrel'); c, r, m, n, _ = g.ph('wine_barrel_01', 'wine_barrel_01', '4k', 1.2); wood = g.inv(m); big = g.noise(4.5, 5, .6); fine = g.noise(55, 5, .65); ang = g.math('ARCTAN2', g.y, g.x)
    stave = g.noise(2.2, 1, .5, g.scale(g.P, (4, 4, .15))); c = g.mix(.8, c, g.hsv(c, .5, .42, 1.12)); c = g.tint(c, g.ss(g.add(g.mul(big, .5), g.mul(stave, .5)), .35, .65, .68, 1.2))
    damp = g.ss(g.add(g.z, g.mul(g.sub(big, .5), .35)), .30, .04); top = g.mul(g.ss(g.nz, .6, .95), g.ss(g.noise(8, 4), .42, .6)); wet = g.mul(g.max(damp, g.mul(top, .8)), wood); c = g.tint(c, g.ss(wet, 0, 1, 1, .4)); r = g.lerp(wet, g.add(r, .08), g.mul(r, .6))
    e = g.mul(g.edge(.008), g.ss(fine, .4, .6), wood); c = g.mix(g.mul(e, g.ss(big, .45, .62), .45), c, (.24, .175, .115))
    green = g.mul(g.ss(g.noise(16, 5, .7), .5, .66), g.ss(g.z, .28, .02), wood); c = g.mix(g.mul(green, .55), c, (.045, .06, .025))   # 桶底青苔
    line = g.sub(g.add(g.z, g.mul(g.sub(g.noise(6, 4), .5), .2)), .33); tide = g.mul(g.ss(g.math('ABSOLUTE', line), .05, 0), g.ss(g.noise(45, 6, .75), .42, .62), g.ss(g.noise(3.5, 3), .48, .62)); spots = g.mul(g.ss(g.noise(11, 6, .7, g.shift(g.P, (3, 7, 1))), .6, .74), g.ss(fine, .45, .6), .5); salt = g.mul(g.max(tide, spots), wood); c = g.mix(g.mul(salt, .55), c, (.5, .49, .45)); r = g.lerp(salt, r, .92)
    dr = g.mul(g.attr('drip'), g.ss(g.noise(70, 4, .6, g.scale(g.P, (1, 1, .1))), .28, .55), wood); c = g.mix(g.mul(dr, .6), c, g.tint((.10, .048, .024), g.ss(fine, .3, .7, .7, 1.2)))
    c = g.mix(g.mul(g.cavity(.02), .8), c, g.tint(c, .35)); band = g.mul(m, g.ss(g.add(g.noise(8, 6, .7), g.ss(g.z, .4, 0, 0, .10)), .47, .66, .06, .85)); c = g.mix(m, c, g.mix(.8, g.tint(c, .5), (.075, .07, .068))); rc, rr, rm, q = g.rusty(c, g.lerp(m, r, g.add(r, .12)), m, band, 70); g.out(rc, rr, rm, g.bump(g.add(g.mul(salt, .4), g.mul(q, .8)), .0014, .5, n)); one_mat(hi, g.m)
    out = clean(HD + '/herd_2'); mt = bakes(low, [hi], out, 'barrel', 2048, .008, .02); density(low, 2048); export(out, [('barrel', 0, [low, L1])], [mt])

def lamp(dead=False):
    reset(3); i = 18 if dead else 17; S = split(next(iter(load('street_lamp_01').values()))); hi, glass, bulb = S['street_lamp_01'], S['street_lamp_01_glass'], S['street_lamp_01_bulb']; low = copy(hi, 'low'); cull_hidden(low, floor=.004); low = lowpoly(low, 4300, 40); repack(low)
    dense(hi, .02); g = G('lamp'); c, r, m, n, _ = g.ph('street_lamp_01', 'street_lamp_01', '4k', 1.2); big = g.noise(3, 5, .65, g.scale(g.P, (4, 4, 1))); fine = g.noise(120, 5, .7); c = g.mix(.5, c, (.028, .036, .034)); c = g.tint(c, g.ss(big, .3, .7, .8, 1.35))   # 旧铸铁上的墨绿漆
    low_ = g.ss(g.add(g.z, g.mul(g.sub(big, .5), .5)), .55, .02); up = g.ss(g.nz, .3, .9); e = g.edge(.006); f = g.max(g.mul(e, g.ss(fine, .38, .6), .8), g.mul(g.cavity(.03), g.ss(big, .4, .6), .7), g.mul(low_, g.ss(big, .35, .65), .7), g.ss(big, *((.50, .62) if dead else (.60, .72)), 0, .95 if dead else .7)); streak = g.mul(g.ss(g.noise(28, 4, .6, g.scale(g.P, (1, 1, .06))), .55, .7), .45 if dead else .3); f = g.max(f, streak)
    c, r, m2, q = g.rusty(c, g.lerp(.5, r, .55), .35, f, 130); bare = g.mul(e, g.ss(fine, .56, .68), g.inv(q)); c = g.mix(bare, c, (.20, .19, .18)); r = g.lerp(bare, r, .38); m2 = g.max(m2, bare)
    grime = g.mul(up, g.ss(big, .35, .6), .5); c = g.mix(grime, c, (.16, .155, .135)); r = g.lerp(grime, r, .9); splash = g.mul(g.ss(g.add(g.z, g.mul(g.sub(fine, .5), .2)), .22, 0), .75); c = g.mix(splash, c, (.06, .048, .034)); r = g.lerp(splash, r, .85)   # 顶上落灰，根部溅泥
    g.out(c, r, m2, g.bump(g.add(q, g.mul(fine, .3)), .0012, .6, n)); one_mat(hi, g.m); out = clean(f'{HD}/herd_{i}'); mt = bakes(low, [hi], out, 'lamp', 2048, .006, .016); density(low, 2048); L1 = lod1(low, 640, 50)
    # 玻璃：四块平板，内外同一张图；灯罩里有火苗
    bm = bmesh.new(); ul = bm.loops.layers.uv.new('UVMap')
    for i4 in range(4):
        R4 = Matrix.Rotation(i4 * math.pi / 2, 3, 'Z'); q = [R4 @ Vector(v) for v in ((.0885, -.083, 3.14), (.0885, .083, 3.14), (.1695, .163, 3.508), (.1695, -.163, 3.508))]; f = bm.faces.new([bm.verts.new(v) for v in q]); ox, oy = i4 % 2 * .5, i4 // 2 * .5
        for l, (u0, v0) in zip(f.loops, ((.13, .02), (.37, .02), (.485, .48), (.015, .48))): l[ul].uv = (ox + u0, oy + v0)
    me = bpy.data.meshes.new('pane'); bm.to_mesh(me); bm.free(); pane = bpy.data.objects.new('pane', me); bpy.context.collection.objects.link(pane); hp = copy(pane, 'hp'); g = G('glass'); F = (0., 0., 3.265); d = g.math('SQRT', g.add(g.add(g.mul(g.x, g.x, .55), g.mul(g.y, g.y, .55)), g.mul(g.sub(g.z, F[2]), g.sub(g.z, F[2])))); soot = g.noise(14, 6, .7); dirt = g.max(g.mul(g.cavity(.03), .9), g.ss(g.z, 3.40, 3.52, 0, .8), g.ss(soot, .42, .75, 0, .55), g.ss(g.z, 3.19, 3.14, 0, .7))
    c = g.mix(dirt, (.30, .29, .24) if not dead else (.10, .115, .11), (.045, .038, .028)); r = g.ss(dirt, 0, .8, .14, .7); glow = g.mul(g.add(g.mul(g.ss(d, .20, .0), 1.), g.ss(d, .34, .05, .10, .42)), g.inv(g.mul(dirt, .82))); g.out(c, r, 0., g.bump(g.noise(40, 3), .002, .35), None if dead else g.tint(g.mix(g.ss(d, .02, .24), (1, .72, .38), (1, .46, .14)), glow)); one_mat(hp, g.m)
    
    def holes(A):   # 碎玻璃：每块一个砸点，尖茬朝向砸点，放射裂纹；第三块整片没了，只剩边上几片
        n = len(A['r']); h = n // 2; rng = np.random.default_rng(8); A['a'] = np.ones((n, n), np.float32); v, u = np.mgrid[0:h, 0:h] / h
        for k, (cx, cy, R0) in enumerate(((.55, .55, .20), (.40, .70, .13), (.5, .5, .40), (.62, .35, .16))):
            K = int(rng.integers(14, 20)); an = np.sort(rng.uniform(0, 2 * np.pi, K)); a = np.arctan2((v - cy), (u - cx)) % (2 * np.pi); d = np.hypot(u - cx, v - cy); i1 = np.searchsorted(an, a) % K; i0 = i1 - 1; w = (an[i1] - an[i0]) % (2 * np.pi); f = ((a - an[i0]) % (2 * np.pi)) / np.maximum(w, 1e-3); r1 = R0 * rng.uniform(.6, 2.1, K); tip = R0 * rng.uniform(.25, .95, K); mid = rng.uniform(.3, .7, K)[i0]; r = np.where(f < mid, r1[i0] + (tip[i0] - r1[i0]) * f / mid, tip[i0] + (r1[i1] - tip[i0]) * (f - mid) / (1 - mid)); sl = np.s_[k // 2 * h:(k // 2 + 1) * h, k % 2 * h:(k % 2 + 1) * h]; A['a'][sl] = d > r
            line = np.minimum(f, 1 - f) * w * d; far = (R0 * rng.uniform(1.6, 3.6, K)); far = np.where(f < .5, far[i0], far[i1]); crack = np.clip(1 - line / .0045, 0, 1) * (d < far); rim = np.clip(1 - (d - r) / .012, 0, 1); q = np.maximum(crack * .75, rim * .6)[..., None]; A['c'][sl] = A['c'][sl] * (1 - q) + np.array((.42, .46, .44)) * q; A['r'][sl] = np.maximum(A['r'][sl], q[..., 0] * .6)
    gm = bakes(pane, [hp], out, 'glass', 1024 if dead else 512, .001, .003, emit=not dead, post=holes if dead else None); gm.update(two=True, alpha=.62 if not dead else .5); (gm.update(cut=.5) if dead else None)
    if not dead: gm['emissive'] = [2.6 * x for x in (1, 1, 1)]
    FP = ([(.010, 3.19), (.018, 3.2), (.018, 3.215), (.012, 3.222), (.012, 3.24), (.001, 3.243)] if dead else [(.012, 3.19), (.024, 3.215), (.030, 3.245), (.022, 3.29), (.008, 3.335), (.001, 3.355)]); fl, f1 = [lathe(FP, n, stretch=1)[0] for n in (10, 4)]; [(uv_fit(x, .5), shade(x, 180)) for x in (fl, f1)]; fm = dict(name='flame', color=[.8, .6, .4], rough=1, metal=0, emissive=[9, 5.2, 2.0]) if not dead else dict(name='wick', color=[.12, .11, .09], rough=.8, metal=0)
    export(out, [('lamp', 0, [low, L1]), ('glass', 1, [pane, pane]), ('flame', 2, [fl, f1])], [mt, gm, fm])
def lampdead(): lamp(True)

for a in args(): print('==', a); globals()[a]()
