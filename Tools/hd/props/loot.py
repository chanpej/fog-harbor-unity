"""战利品箱五种。正面朝 +Y（Unity 的 -Z）。用法：blender … -P loot.py -- box0 box1 box2 bag star"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
LIGHT = dict(name='light', color=[1, 1, 1], rough=1, metal=0)
def done(id, name, low, hi, size, extrude=.006, ray=.014, emit=False, kind=0, lights=(), extra=None, two=False, **kw):
    if os.environ.get('SHOT'): shot(hi, id); shot([low], id + 'L') if os.environ['SHOT'] == '2' else None; sys.stdout.flush(); os._exit(0)
    out = clean(f'{HD}/{id}'); mt = bakes(low, hi, out, name, size, extrude, ray, emit, **kw); mt['two'] = two; density(low, size); L = [spark(kind, p, r) for p, r in lights]; export(out, [(name, 0, [low]), *([('light', 1, [join(L, 'light') if len(L) > 1 else L[0]])] if L else [])], [mt, LIGHT]); return mt

def box0():
    """旧货运木箱：木板拼箱、铁皮包角、两道铁箍、搭扣、绳提手、喷字"""
    reset(3); K = Kit(); W = wood('wood', (1.05, .86, .66), .55, .95, stencil=(WORK + '/masks/stencil.png', (1.12, .30, .035)), damp=.07, drip=False); I = metal('iron', (.075, .072, .07), .55, .75); R = ropemat(); q = math.pi / 2
    X, Y, Z0, Z1 = .535, .350, .034, .335; h = (Z1 - Z0) / 3
    for s in (-1, 1):
        for i in range(3):   # 前后板、侧板
            j = RNG.uniform(-.0015, .0015, 3); K.slab(W, 2 * X, .026, h - .003, T(j[0] * 2, s * (Y - .013) + j[1], Z0 + h * (i + .5), 0, j[2] * .6), .0035, .0016, low=True); K.slab(W, 2 * Y - .05, .026, h - .003, T(s * (X - .015) + j[1], 0, Z0 + h * (i + .5), 0, 0, q), .0035, .0016, low=True)
        for y in (-.27, .27): K.slab(W, Z1 - Z0 - .01, .075, .022, T(s * (X + .011), y, (Z0 + Z1) / 2, 0, q), .004, .0018, low=True)
        K.slab(W, .11, 2 * Y - .02, .034, T(s * .40, 0, .017), .005, .002, grain=1, low=True)
    lo = bmesh.new(); bmesh.ops.create_cube(lo, size=1); bmesh.ops.scale(lo, vec=(2 * X - .02, 2 * Y - .02, Z1 - Z0 - .01), verts=lo.verts); lo = mesh_of(lo); lo.data.transform(T(0, 0, (Z0 + Z1) / 2)); K.lo.append(lo)
    LX, LY = .555, .372; w = 2 * LY / 4
    for i in range(4): j = RNG.uniform(-.0015, .0015, 3); K.slab(W, 2 * LX + j[0] * 5, w - .004, .030, T(j[0], -LY + w * (i + .5), Z1 + .018 + j[1], j[2] * 3), .004, .002, low=True)
    top = Z1 + .0335
    for s in (-1, 1): K.slab(W, .085, 2 * LY - .03, .026, T(s * .30, 0, top + .012), .0045, .002, grain=1, low=True)
    nail = []
    for s in (-1, 1): nail += [((s * .30 + a, y, top + .025), (0, 0, 1)) for y in np.linspace(-.32, .32, 8) for a in ((-.02, .02) if int(y * 100) % 2 else (.0,))]; nail += [((s * (X + .022), y, z), (s, 0, 0)) for y in (-.27, .27) for z in np.linspace(.07, .30, 5)]
    # 两道铁箍：前面、盖面、后面
    for s in (-1, 1):
        x = s * .455; b = .046; t = .004
        for d in (-1, 1): K.slab(I, b, t, Z1 - Z0 + .004, T(x, d * (Y + t / 2), (Z0 + Z1) / 2), .0012, .0010, low=True); K.slab(I, b, t, .044, T(x, d * (LY + t / 2), Z1 + .013), .0012, .0008, low=True)
        K.slab(I, b, 2 * LY + 2 * t, t, T(x, 0, top + t / 2), .0012, .0012, low=True)
        nail += [((x, d * (Y + t), z), (0, d, 0)) for d in (-1, 1) for z in (.06, .14, .22, .29)] + [((x, y, top + t), (0, 0, 1)) for y in np.linspace(-.33, .33, 7)]
    # 八个包角：三片铁皮
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z, zz, bx, by in ((Z0 + .043, 1, X, Y), ):
                K.slab(I, .085, .003, .085, T(sx * (bx - .040), sy * (by + .0015), z), .001, .0008, low=True); K.slab(I, .003, .085, .085, T(sx * (bx + .0015), sy * (by - .040), z), .001, .0008, low=True); nail += [((sx * (bx - .06), sy * (by + .003), z + d), (0, sy, 0)) for d in (-.026, .026)]
            K.slab(I, .085, .003, .034, T(sx * (LX - .040), sy * (LY + .0015), Z1 + .018), .001, .0006, low=True); K.slab(I, .003, .085, .034, T(sx * (LX + .0015), sy * (LY - .040), Z1 + .018), .001, .0006, low=True); K.slab(I, .085, .085, .003, T(sx * (LX - .040), sy * (LY - .040), top + .0015), .001, .0008, low=True)
            nail += [((sx * (LX - a), sy * (LY - b2), top + .003), (0, 0, 1)) for a, b2 in ((.015, .015), (.065, .015), (.015, .065))]
    # 搭扣：盖上的舌片、箱体的底座、锁环，左边挂旧挂锁
    for s in (-1, 1):
        x = s * .27; K.slab(I, .058, .005, .050, T(x, LY + .0025, Z1 + .012), .0015, .0006, low=True); K.slab(I, .046, .005, .085, T(x, LY - .006, Z1 - .040, .14), .0018, .0008, low=True); K.slab(I, .070, .004, .075, T(x, Y + .002, Z1 - .075), .0015, .0006, low=True)
        K.tube(I, [(x - .015, Y + .004, Z1 - .062), (x - .015, Y + .030, Z1 - .062), (x, Y + .036, Z1 - .062), (x + .015, Y + .030, Z1 - .062), (x + .015, Y + .004, Z1 - .062)], .0042, 14, 5, 1); K.tube(I, [(x - .030, LY + .006, Z1 + .036), (x + .030, LY + .006, Z1 + .036)], .0065, 14, 6, 1)
        nail += [((x + a, Y + .004, Z1 - .102), (0, 1, 0)) for a in (-.026, .026)]
    x = .27; B = metal('lockbrass', (.30, .20, .085), .42, 0, (.62, .46, .22), (.06, .13, .10, .7)); K.slab(B, .046, .020, .052, T(x, Y + .032, Z1 - .112, 0, .05), .005, .0008, low=True); K.tube(I, [(x - .014, Y + .032, Z1 - .090), (x - .014, Y + .032, Z1 - .066), (x, Y + .032, Z1 - .054), (x + .014, Y + .032, Z1 - .066), (x + .014, Y + .032, Z1 - .090)], .0042, 14, 5, 1); K.lathe(I, [(.0065, 0), (.0065, .002), (.003, .003), (.001, .003)], T(x, Y + .042, Z1 - .108, -q), 16, 0)
    # 绳提手
    for s in (-1, 1):
        K.slab(W, .30, .034, .036, T(s * (X + .017), 0, .262, 0, 0, q), .004, .0014, low=True); P = [(s * (X + .030), y, z) for y, z in ((-.115, .262), (-.112, .225), (-.09, .185), (-.05, .160), (0, .152), (.05, .160), (.09, .185), (.112, .225), (.115, .262))]; P = [(p[0] + s * .012 * math.sin(i / 8 * math.pi), p[1], p[2]) for i, p in enumerate(P)]; K.tube(R, P, .0125, 24, 6, 1, twist=9, sub=14)
        for y in (-.115, .115): bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=.021); o = mesh_of(bm); rough_up(o, .006, 60); o.data.uv_layers.new(name='UVMap'); lb = bmesh.new(); bmesh.ops.create_icosphere(lb, subdivisions=1, radius=.021); K.add(o, R, mesh_of(lb), T(s * (X + .038), y, .268))
    K.rivets(metal('nails', (.07, .06, .055), .6, .9), nail, .0058)
    low = K.finish(40); done('loot_0', 'box', low, K.hi, 2048, .005, .012, kind=0, lights=[((0, 0, .62), .034)])

def box1():
    """黄铜宝箱：Poly Haven treasure_chest（CC0）的形体，铁件换成錾花黄铜，木面换成深红漆木"""
    reset(3); S = load('treasure_chest'); hi = join(list(S.values()), 'hi'); a, b = bbox(hi); A, B = np.array([-.569, -.313, -.001]), np.array([.569, .313, .738]); V = verts(hi); hi.data.vertices.foreach_set('co', ((V - a) / (b - a) * (B - A) + A).reshape(-1).astype(np.float32)); hi.data.update()
    low = copy(hi, 'low'); cull_hidden(low, floor=.004, rays=40); low = lowpoly(low, 4700, 45); repack(low)
    g = G('chest'); c, r, m, n, o = g.ph('treasure_chest', 'treasure_chest', '4k', 1.25); L = g.lum(c); big = g.noise(6, 5, .65); fine = g.noise(110, 5, .7); rst = g.inv(g.ss(m, .2, .8)); m = g.sep(g.tex(WORK + '/masks/chest_metal.png', True))[0]
    w = g.tint(g.mix(.7, c, g.tint((.74, .36, .25), L)), .8); w = g.tint(w, g.ss(big, .3, .7, .7, 1.2)); e = g.edge(.006); w = g.mix(g.mul(e, g.ss(fine, .45, .6), .6), w, (.26, .16, .095)); wet = g.ss(g.add(g.z, g.mul(g.sub(big, .5), .2)), .16, .03); w = g.tint(w, g.ss(wet, 0, 1, 1, .5)); wr = g.lerp(wet, g.mul(r, .8), .35)
    h = g.ss(L, .05, .36); cav = g.max(g.cavity(.014), g.ss(L, .045, .012, 0, .6)); bc = g.mix(h, (.37, .215, .064), (.46, .275, .085)); bc = g.tint(bc, g.ss(big, .3, .7, .72, 1.15)); pol = g.mul(e, g.ss(fine, .35, .55)); bc = g.mix(g.mul(pol, .8), bc, (.78, .54, .22)); br = g.lerp(pol, g.add(.34, g.add(g.mul(g.sub(fine, .5), .35), g.ss(L, .30, .05, 0, .2))), .2)
    tar = g.mul(g.ss(g.noise(3.2, 3, .5, g.shift(g.P, (2, 8, 1))), .40, .72), .45); bc = g.mix(tar, bc, g.tint(bc, (.50, .40, .30))); br = g.lerp(tar, br, .52); bc = g.mix(g.mul(rst, .38), bc, (.20, .105, .035)); pat = g.mul(g.max(g.mul(cav, .9), g.ss(big, .66, .84, 0, .6)), g.ss(g.noise(50, 5, .7), .36, .70)); bc = g.mix(g.mul(pat, .7), bc, (.055, .13, .10)); br = g.lerp(pat, br, .85); bm_ = g.mul(g.inv(g.mul(pat, .7)), .97)
    dirt = g.mul(cav, .7); w = g.mix(dirt, w, g.tint(w, .25)); g.out(g.mix(m, w, bc), g.lerp(m, wr, br), g.mul(m, bm_), g.bump(g.add(g.mul(pat, .6), g.mul(fine, .2)), .001, .4, n)); one_mat(hi, g.m)
    done('loot_1', 'chest', low, [hi], 2048, .010, .022, kind=1, lights=[((0, 0, .92), .034)])

def box2():
    """高级宝箱：黑铁、金饰、深海浮雕（章鱼面具与触须），锁孔和箱缝透紫光"""
    reset(3); K = Kit(); q = math.pi / 2; I = metal('iron', (.045, .047, .052), .42, .12, (.24, .245, .26), hammered=.8); A = metal('gold', (.46, .285, .092), .34, 0, (.95, .72, .33), (.045, .10, .085, .55), .25, .9, 1., wear_d=.005)
    g = G('scale'); e, rn = scales(g, g.lerp(g.ss(g.math('ABSOLUTE', g.nx), .6, .7), g.x, g.y), g.lerp(g.mul(g.ss(g.z, .5275, .5285), g.inv(g.ss(g.math('ABSOLUTE', g.nx), .6, .7))), g.z, g.mul(.29, g.sub(1.5708, g.math('ABSOLUTE', g.sub(g.math('ARCTAN2', g.mul(g.sub(g.z, .527), 1.2), g.y), 1.5708))))), 30.); big = g.noise(7, 5); fine = g.noise(140, 4); c = g.mix(e, (.010, .013, .016), (.030, .052, .050)); c = g.tint(c, g.lerp(rn, .55, 1.5)); rim = g.mul(g.ss(e, .78, .97), g.ss(fine, .35, .6)); c = g.mix(g.mul(rim, .7), c, (.16, .17, .15)); ver = g.mul(g.ss(big, .5, .7), g.ss(e, .7, .1, .15, 1.)); c = g.mix(g.mul(ver, .75), c, (.030, .115, .090)); cv = g.cavity(.02); c = g.mix(g.mul(cv, .7), c, (.006, .009, .010)); E = g.out(c, g.lerp(ver, g.lerp(rim, .34, .24), .8), g.mul(g.inv(g.mul(ver, .8)), .75), g.bump(e, .0035, .9))   # 黑铁鱼鳞，缝里生铜绿
    g = G('glow'); nz = g.noise(16, 4); V = g.out((.05, .02, .08), .5, 0., None, g.tint(g.mix(g.ss(nz, .35, .65), (.20, .05, .55), (.55, .24, 1.)), g.ss(nz, .25, .7, .5, 1.)))
    X, Y = .555, .298; Z0, Z1 = .10, .495
    K.slab(I, 2 * X, 2 * Y, Z1 - Z0, T(0, 0, (Z0 + Z1) / 2), .008, .0012, cell=.02)
    for z, t, o in ((.088, .030, .045), (.118, .022, .028), (.484, .026, .026)): K.slab(A, 2 * (X + o), 2 * (Y + o), t, T(0, 0, z), .009, .0008, cell=.02, segs=3)
    K.slab(V, 2 * X - .01, 2 * Y - .01, .020, T(0, 0, .4995), .002, 0, cell=0)                                      # 箱缝里的光
    K.slab(A, 2 * (X + .024), 2 * (Y + .024), .026, T(0, 0, .5155), .009, .0008, cell=.02, segs=3)
    # 正背侧面的珐琅嵌板与金框
    def panel(M, w, h): K.slab(E, w, h, .012, M @ T(0, 0, .003), .003, 0, cell=0); [K.slab(A, w + .02, .014, .016, M @ T(0, s * h / 2, .006), .005, .0005, cell=.02) for s in (-1, 1)]; [K.slab(A, .014, h + .02, .016, M @ T(s * w / 2, 0, .006), .005, .0005, cell=.02) for s in (-1, 1)]
    zc = .30; F = lambda s: Matrix(((-s, 0, 0, 0), (0, 0, s, s * Y), (0, 1, 0, zc), (0, 0, 0, 1))); S = lambda s: Matrix(((0, 0, s, s * X), (s, 0, 0, 0), (0, 1, 0, zc), (0, 0, 0, 1)))   # 局部 z 朝外、y 朝上
    for s in (-1, 1): panel(F(s), .98, .29); panel(S(s), .46, .29)
    # 四角绞绳金柱、兽爪脚
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.tube(A, [(sx * (X + .004), sy * (Y + .004), z) for z in np.linspace(.13, .475, 6)], .024, 36, 8, 5, shape=lambda a, l, t: 1 + .16 * math.sin(3 * a + l * 95), sub=14); K.lathe(A, [(.030, 0), (.040, .008), (.040, .016), (.030, .022), (.026, .03)], T(sx * (X + .004), sy * (Y + .004), .128), 32, 8, [(.038, 0), (.038, .018), (.026, .03)])
            c = np.array([sx * (X + .018), sy * (Y + .018)]); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=1, matrix=T(c[0], c[1], .045) @ Matrix.Diagonal((.042, .042, .045, 1))); o = mesh_of(bm); lb = bmesh.new(); bmesh.ops.create_icosphere(lb, subdivisions=1, radius=1, matrix=T(c[0], c[1], .045) @ Matrix.Diagonal((.044, .044, .046, 1))); K.add(o, I, mesh_of(lb)); an = math.atan2(sy, sx)
            for j in (-1, 0, 1): b = an + j * .75; P = [(c[0] + math.cos(b) * r_, c[1] + math.sin(b) * r_, z) for r_, z in ((.012, .092), (.036, .078), (.047, .050), (.045, .022), (.050, .002))]; K.tube(A, P, [.016, .016, .013, .010, .004], 16, 5, 2)
    # 拱盖
    LZ, LH = .527, .255; arc = lambda x, t, r=1.: (x, -math.cos(t * math.pi) * (Y + .012) * r, LZ + math.sin(t * math.pi) ** .85 * LH * r)
    def vault(nu, nv, x0, x1, r=1.):
        bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); R = [[bm.verts.new(arc(x0 + (x1 - x0) * i / nu, j / nv, r)) for i in range(nu + 1)] for j in range(nv + 1)]
        for j in range(nv):
            for i in range(nu): f = bm.faces.new((R[j][i], R[j][i + 1], R[j + 1][i + 1], R[j + 1][i])); [setattr(l[uv], 'uv', (l.vert.co.x * 2, j / nv)) for l in f.loops]
        for i in (0, nu): bm.faces.new([R[j][i] for j in range(nv + 1)][::(1 if i else -1)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return mesh_of(bm)
    K.add(vault(80, 64, -X - .004, X + .004), I, vault(1, 14, -X - .004, X + .004, 1.012), smooth=True)
    for x in (-X + .006, -.205, .205, X - .006):
        w = .040; o = vault(4, 90, x - w / 2, x + w / 2, 1.); lo = vault(1, 14, x - w / 2, x + w / 2, 1.006); [ob.data.vertices.foreach_set('co', np.array([[v.co.x, v.co.y * 1.045, LZ + (v.co.z - LZ) * 1.05] for v in ob.data.vertices], np.float32).reshape(-1)) for ob in (o, lo)]; select(o); m = o.modifiers.new('b', 'BEVEL'); m.width = .005; m.segments = 3; m.limit_method = 'ANGLE'; o = apply_mods(o); K.add(o, A, lo)
        K.rivets(A, [(tuple(Vector(arc(x, t)) * 1 + Vector((0, -math.cos(t * math.pi) * .016, .016 * math.sin(t * math.pi)))), (0, -math.cos(t * math.pi), math.sin(t * math.pi))) for t in np.linspace(.06, .94, 9)], .0085)
    for x0, x1 in ((-X + .035, -.235), (-.175, .175), (.235, X - .035)):   # 盖上的珐琅嵌板
        def pn(nu, nv, r): bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); R = [[bm.verts.new(arc(x0 + (x1 - x0) * i / nu, .07 + .86 * j / nv, r)) for i in range(nu + 1)] for j in range(nv + 1)]; [bm.faces.new((R[j][i], R[j][i + 1], R[j + 1][i + 1], R[j + 1][i])) for j in range(nv) for i in range(nu)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return mesh_of(bm)
        o = pn(30, 70, 1.012)
        if sum((p.normal.z for p in o.data.polygons)) < 0: o.data.flip_normals()
        K.add(o, E)
    for s in (-1, 1):   # 拱盖两端：黑铁鳞板和金色独眼
        x = s * (X + .0145); P = [arc(x, .05 + .9 * j / 24, .80) for j in range(25)]; P = [(x, p[1], p[2] + .012) for p in P]; bm = bmesh.new(); f = bm.faces.new([bm.verts.new(p) for p in P]); e = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(s * .006, 0, 0), verts=[v for v in e['geom'] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = mesh_of(bm); boxuv(o); K.add(o, E, copy(o), smooth=False)
        K.tube(A, P + [P[0]], .0065, 14, 4, 3, sub=3, M=T(s * .006, 0, 0)); eye = [(.050, 0), (.050, .008), (.040, .012), (.034, .006), (.030, .006)]; K.lathe(A, eye, T(x + s * .006, 0, .635, 0, s * q), 40, 10, [(.050, 0), (.046, .010), (.030, .008)]); K.lathe(V, [(.030, .004), (.024, .014), (.012, .020), (.0005, .021)], T(x + s * .006, 0, .635, 0, s * q), 32, 8)
        for a in range(8): b = a * math.pi / 4 + .39; K.tube(A, [(x + s * .008, .046 * math.cos(b), .635 + .046 * math.sin(b)), (x + s * .012, .066 * math.cos(b + .15), .635 + .060 * math.sin(b + .15)), (x + s * .008, .084 * math.cos(b + .5), .635 + .070 * math.sin(b + .5))], [.009, .006, .0015], 12, 4, 1)
    # 章鱼面具与触须：正面
    out_ = Vector((0, 1, 0)); fr = lambda x, z: (x, Y + .020, z)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=72, v_segments=56, radius=1); o = mesh_of(bm); V0 = verts(o)
    def mask(v):
        x, y, z = v; r = 1 + .16 * max(0, z) ** 1.5 - .20 * max(0, -z - .25); brow = .20 * math.exp(-((z - .06 - .28 * abs(x)) / .13) ** 2) * (1 if y > 0 else 0) * min(1, abs(x) * 5 + .3); eye = -.26 * math.exp(-(((abs(x) - .42) / .17) ** 2 + ((z + .14) / .12) ** 2)) * (y > 0); rid = .035 * math.sin(abs(x) * 26) * max(0, z) * (y > 0); k = r + brow + eye + rid; return x * k * .088, y * k * .058, z * k * .105
    M = T(0, Y + .008, .405); o.data.vertices.foreach_set('co', np.array([mask(v) for v in V0], np.float32).reshape(-1)); o.data.update(); K.add(o, A, decimate(o, 260), M); bm = bmesh.new(); [bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=.0125, matrix=T(s * .036, Y + .046, .390)) for s in (-1, 1)]; o = mesh_of(bm); o.data.uv_layers.new(name='UVMap'); K.add(o, V)
    side = lambda p, d: d.cross(out_) * .8 + out_ * .75
    for x, z, a, L, b, r in ((.05, .37, -.15, .46, 1.35, .027), (.05, .34, -.75, .40, 1.5, .024), (.03, .33, -1.25, .20, 1.8, .017), (.055, .42, .35, .42, -1.45, .024)):
        for s in (-1, 1): n = 15; ax = (lambda s: lambda X_, Z_: fr(s * X_, min(max(Z_, .165), .455)))(s); P = curl((x, z), a, L, b, n, 1.5, ax); R = [r * (1 - .82 * i / (n - 1)) for i in range(n)]; K.tube(A, P, R, 24, 7, 1, sub=8); suckers(K, A, P, R, (lambda s: lambda p, d: d.cross(out_) * (.8 * s) + out_ * .75)(s if b > 0 else -s))
    # 锁孔牌
    K.lathe(A, [(.060, 0), (.060, .010), (.052, .016), (.046, .012), (.034, .013), (.030, .010)], T(0, Y + .012, .245, -q), 48, 14, [(.060, 0), (.058, .013), (.030, .012)]); d0 = bmesh.new(); bmesh.ops.create_circle(d0, cap_ends=True, segments=32, radius=.032, matrix=T(0, Y + .023, .245, -q)); o = mesh_of(d0); boxuv(o); lb = bmesh.new(); bmesh.ops.create_circle(lb, cap_ends=True, segments=14, radius=.032, matrix=T(0, Y + .023, .245, -q)); K.add(o, I, mesh_of(lb))
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=.0115, matrix=T(0, Y + .0245, .254, -q)); f = bm.faces.new([bm.verts.new((x, Y + .0245, z)) for x, z in ((.006, .250), (-.006, .250), (-.010, .222), (.010, .222))]); o = mesh_of(bm); boxuv(o); K.add(o, V)
    # 两侧拉环，盖顶的触须
    for s in (-1, 1): K.lathe(A, [(.034, 0), (.034, .008), (.022, .014), (.014, .022), (.001, .026)], T(s * (X + .008), 0, .36, 0, s * q), 32, 8, [(.034, 0), (.032, .010), (.012, .024)]); K.tube(A, [(s * (X + .034 + .006 * math.sin(t)), .062 * math.sin(t), .315 + .058 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 13)], .0095, 18, 5, 1, sub=5)
    lidp = lambda s1_: (lambda u, w: (lambda P: (P[0], P[1] * 1.03, LZ + (P[2] - LZ) * 1.035))(arc(u * s1_, .5 + w / .80)))
    for s1_ in (-1, 1):
        for a, L, b in ((.55, .36, 1.5), (-.55, .36, -1.5)): P = curl((.012, .02 * np.sign(a)), a, L, b, 13, 1.5, lidp(s1_)); R = [.022 * (1 - .8 * i / 12) for i in range(13)]; K.tube(A, P, R, 24, 7, 1, sub=8); suckers(K, A, P, R, lambda p, d: Vector((0, p.y, p.z - LZ + .1)).normalized() + d.cross(Vector((0, p.y, p.z - LZ))).normalized() * .7)
    K.lathe(A, [(.050, 0), (.050, .010), (.036, .018), (.030, .012), (.012, .020), (.0005, .022)], T(0, 0, LZ + LH * 1.02), 40, 10, [(.050, 0), (.046, .014), (.001, .02)])
    for o in K.hi:   # 朝向统一向外
        bm = bmesh.new(); bm.from_mesh(o.data); (bmesh.ops.recalc_face_normals(bm, faces=bm.faces) if all(e.is_manifold for e in bm.edges) else None); bm.to_mesh(o.data); bm.free()
    low = K.finish(42, target=4900); mt = done('loot_2', 'chest', low, K.hi, 2048, .008, .020, emit=True, kind=2, lights=[((0, 0, .93), .045)]); boost('loot_2', 3.2)
def boost(id, k):   # 自发光强度
    f = f'{HD}/{id}/mesh.json'; j = json.load(open(f, encoding='utf-8'))
    for m in j['mats']:
        if m.get('e'): m['emissive'] = [x * k for x in m['emissive']]
    json.dump(j, open(f, 'w', encoding='utf-8'), ensure_ascii=False)

def stitch(K, mat, pts, nrm, r=.0022, gap=2):   # 缝线：沿折线每隔几点一针
    for i in range(0, len(pts) - 1, gap): a, b = Vector(pts[i]), Vector(pts[i + 1]); n = Vector(nrm(a)); K.tube(mat, [a - n * .001, a.lerp(b, .25) + n * r, a.lerp(b, .75) + n * r, b - n * .001], r, 8, 0, sub=3)
def bag():
    """遗物袋：湿皮囊，束口绳，补丁和缝线，袋口露出金质星盘、卷轴和骨匕首"""
    reset(3); K = Kit(); q = math.pi / 2; C = (-.045, 0.)
    g = G('leather'); uv = g.t.nodes.new('ShaderNodeUVMap').outputs[0]; c, r, m, n, _ = g.ph('brown_leather', 'brown_leather', '2k', .8)
    for nd in g.t.nodes:
        if nd.type == 'TEX_IMAGE': g.put(nd.inputs[0], g.scale(uv, (3.2, 1.6, 1)))
    big = g.noise(8, 5, .65); fine = g.noise(90, 5, .7); c = g.tint(g.hsv(c, .5, .55, 1.05), g.ss(big, .3, .7, .65, 1.25)); hi_ = g.mul(g.ss(g.noise(17, 4, .6, warp=.8), .52, .7), g.ss(g.z, .05, .12)); c = g.mix(g.mul(hi_, g.ss(fine, .3, .65), .45), c, (.20, .135, .085)); wet = g.ss(g.add(g.z, g.mul(g.sub(big, .5), .28)), .20, .06); c = g.tint(c, g.ss(wet, 0, 1, 1, .42)); r = g.lerp(wet, g.lerp(g.ss(big, .4, .6), .70, .54), .40); salt = g.mul(g.ss(g.math('ABSOLUTE', g.sub(g.add(g.z, g.mul(g.sub(g.noise(11, 4), .5), .14)), .20)), .016, 0), g.ss(fine, .42, .6), .6); c = g.mix(salt, c, (.42, .39, .33)); r = g.lerp(salt, r, .9); cv = g.cavity(.03); c = g.mix(g.mul(cv, .9), c, g.tint(c, .2)); wr = g.math('ABSOLUTE', g.sub(g.noise(22, 4, .6, warp=.6), .5)); LE = g.out(c, r, 0., g.bump(g.ss(wr, 0, .10), .0016, .45, n))
    th = metal('thread', (.32, .25, .15), .9, 0, (.42, .34, .22), None, .1, .8, 0.); R = ropemat('rope', (.26, .19, .11)); A = metal('gold', (.46, .285, .092), .36, 0, (.90, .66, .30), (.05, .13, .10, .8), .2, .9, 1.); B = metal('bone', (.48, .42, .31), .55, 0, (.60, .55, .44), (.12, .08, .04, .8), .3, .9, 0.); g = G('paper'); f = g.noise(60, 5); PA = g.out(g.tint((.46, .36, .21), g.ss(g.noise(14, 5), .3, .7, .55, 1.15)), .9, 0., g.bump(f, .001, .5))
    zs = [0, .015, .05, .10, .16, .22, .28, .32, .345, .362, .378, .40, .425, .445, .452, .446, .42, .395, .375]; ks = [.70, .84, .97, 1.03, 1.0, .88, .66, .45, .30, .205, .20, .265, .34, .395, .385, .355, .27, .19, .15]; rx, ry = .312, .228; fold = [0, .0, .02, .03, .05, .07, .11, .16, .20, .20, .20, .22, .24, .26, .26, .26, .24, .2, .2]
    lz = np.concatenate([[0], np.cumsum(np.hypot(np.diff(zs), np.diff(ks) * .27))]); lz /= lz[-1]
    def surf(u, v):
        a = u * 2 * math.pi; z = float(np.interp(v, lz, zs)); k = float(np.interp(v, lz, ks)); fo = float(np.interp(v, lz, fold)); w = mn.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, z * 3))) ; s1 = math.sin(7 * a + 4.2 * w + 4 * z + .8 * math.sin(2 * a)); s2 = math.sin(13 * a - 5 * w + 1.3 + 1.2 * math.sin(3 * a + 1)); f = 1 + fo * (.65 * (1 - 2 * abs(s1) ** .7) + .35 * (1 - 2 * abs(s2) ** .8)); lump = mn.noise(Vector((math.cos(a) * 1.1 + 4, math.sin(a) * 1.1, z * 5))) * .16 * min(1, z * 9) * (z < .33); sag = 1 + .05 * math.cos(a) * (z < .3); x, y = math.cos(a) * rx * k * f * (1 + lump) * sag, math.sin(a) * ry * k * f * (1 + lump)
        neck = max(0, min(1, (z - .20) / .15)); wr = mn.noise(Vector((x * 14, y * 14, z * 9 + 3))) * .010 * min(1, z * 12); return (C[0] + x * (1 + wr) + .022 * neck, y * (1 + wr), z + .010 * mn.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 7))) * (z > .40))
    o = grid(surf, 420, 230); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); bagm = o; bvh = BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]); K.add(o, LE, decimate(o, 3300))
    def skin(a, z, off=0.):   # 袋面上的点和法线
        d = Vector((math.cos(a), math.sin(a), 0)); p, n, i, t = bvh.ray_cast(Vector((C[0], 0, z)) + d * .6, -d); return (p + n * off, n) if p else (Vector((C[0], 0, z)), d)
    near = lambda p: bvh.find_nearest(p)[1]
    for a in (.35, 2.85): P = [skin(a + .006 * i, z, .001)[0] for i, z in enumerate(np.linspace(.03, .33, 40))]; stitch(K, th, P, near)
    # 补丁：贴着袋面的一块帆布，四周粗针
    g = G('canvas'); c, r, m, n, _ = g.ph('hessian_230', 'hessian_230', '2k', 1.6); uv2 = g.t.nodes.new('ShaderNodeUVMap').outputs[0]; [g.put(nd.inputs[0], g.scale(uv2, (.55, .55, 1))) for nd in g.t.nodes if nd.type == 'TEX_IMAGE']; b2 = g.noise(16, 5); c = g.tint(g.tint(g.hsv(c, .5, .9, .8), (1, .88, .68)), g.ss(b2, .3, .7, .5, 1.1)); c = g.mix(g.mul(g.cavity(.01), .8), c, g.tint(c, .3)); CA = g.out(c, .93, 0., n)
    a0, z0, pw, ph = 1.05, .165, .36, .058; o = grid(lambda u, v: tuple(skin(a0 + (u - .5) * 2 * pw + .06 * (v - .5), z0 + (v - .5) * 2 * ph + .012 * math.sin(u * 5), .0035 + .0008 * math.sin(u * 40) * math.sin(v * 25))[0]), 60, 40, False); K.add(o, CA, decimate(o, 60)); E_ = [skin(a0 + x * pw * .90 + .06 * y * .5, z0 + y * ph * .86 + .012 * math.sin((x * .5 + .5) * 5), .004)[0] for x, y in [(t, -1) for t in np.linspace(-1, 1, 22)] + [(1, t) for t in np.linspace(-1, 1, 12)] + [(-t, 1) for t in np.linspace(-1, 1, 22)] + [(-1, -t) for t in np.linspace(-1, 1, 12)]]; stitch(K, th, E_, near, .0026)
    # 束口绳三圈、绳结、垂下的绳头
    def ring(z, h): return [tuple(skin(2 * math.pi * i / 20 + .3, z + h * i / 20, .0095)[0]) for i in range(21)]
    for z in (.350, .366, .382): K.tube(R, ring(z, .006), .0100, 20, 6, 1, twist=11, sub=8)
    kp, kn = skin(q, .368, .014); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=24, radius=.024, matrix=Matrix.Translation(kp)); o = mesh_of(bm); rough_up(o, .008, 55); o.data.uv_layers.new(name='UVMap'); K.add(o, R, decimate(o, 60))
    for s, L in ((-1, .20), (1, .15)):
        P = [kp + Vector((s * .012, .006, -.004))]
        for i in range(1, 9): a = q - s * .020 * i * 1.6; P.append(skin(a, .36 - L * i / 8, .010)[0])
        K.tube(R, [tuple(p) for p in P], .0085, 18, 5, 2, twist=11, sub=8); e = P[-1]; K.tube(R, [tuple(e), tuple(e + Vector((0, .003, -.012))), tuple(e + Vector((s * .004, .004, -.040)))], [.011, .013, .016], 26, 6, 1, shape=lambda a, l, t: 1 + .18 * math.sin(a * 9), sub=8)
    # 露出来的东西：星盘、卷轴、骨匕首柄
    M = Matrix.Translation((.050, -.012, .428)) @ Matrix.Rotation(.45, 4, 'Y') @ Matrix.Rotation(-q + .25, 4, 'X'); K.lathe(A, [(.066, -.004), (.070, -.002), (.070, .003), (.064, .005), (.060, .002), (.040, .002), (.037, .005), (.031, .005), (.028, .002), (.010, .002), (.009, .006), (.0005, .007)], M, 64, 16, [(.066, -.004), (.070, 0), (.064, .005), (.030, .003), (.0005, .006)]); K.lathe(A, [(.0005, .0041), (.066, .004)], M @ Matrix.Rotation(math.pi, 4, 'X'), 40, 16)
    for a in range(12): b = a * math.pi / 6; K.slab(A, .014, .0035, .004, M @ Matrix.Rotation(b, 4, 'Z') @ T(.050, 0, .003), .001, 0, low=False, cell=0)
    K.tube(A, [tuple(M @ Vector((.070 + .012 * (1 - math.cos(t)), .012 * math.sin(t), 0))) for t in np.linspace(0, 2 * math.pi, 9)], .003, 10, 4, 1)
    P = [Vector((-.075, .010, .36)), Vector((-.105, .016, .43)), Vector((-.125, .020, .478))]; K.tube(PA, P, .019, 40, 8, 1, shape=lambda a, l, t: 1 + .06 * ((a / 6.283 * 2) % 1), sub=6); K.tube(R, [tuple(P[1] + Vector((.0205 * math.cos(t), .0205 * math.sin(t), .006 * math.cos(t)))) for t in np.linspace(0, 6.283, 9)], .003, 8, 0)
    P = [(-.020, .050, .36), (-.026, .075, .42), (-.030, .092, .455), (-.032, .102, .476)]; K.tube(B, P, [.010, .0085, .010, .014], 20, 6, 1, shape=lambda a, l, t: 1 + .12 * math.sin(l * 260)); bm = bmesh.new(); [bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=.0125, matrix=Matrix.Translation((-.033 + s * .010, .104, .482))) for s in (-1, 1)]; o = mesh_of(bm); o.data.uv_layers.new(name='UVMap'); K.add(o, B, decimate(o, 56))
    low = K.finish(60, floor=.002, target=4950, uvangle=66); done('loot_bag', 'bag', low, K.hi, 2048, .006, .018, kind=0, lights=[((-.02, .01, .535), .034)])

def star():
    """星之祭品：坠地的非欧石匣，错位扭转的几段石块，缝里透绿光，触须盘绕而上，正面三枚符印"""
    reset(3); K = Kit(); q = math.pi / 2; GR = (.10, 1., .52)
    def stone(name, base, dark, crack=1., wetk=1.):
        g = G(name); rk = g.lum(g.tex(f'{SRC}/rock_pitted_mossy/textures/rock_pitted_mossy_diff_2k.jpg', False, g.scale(g.P, (2.2, 2.2, 2.2)), .35)); t = [g.tex(f'{SRC}/dark_rock/textures/dark_rock_{k}_2k.jpg', d, g.scale(g.P, (1.5, 1.5, 1.5)), .3) for k, d in (('diff', False), ('arm', True))]; L = g.lum(t[0]); big = g.noise(4, 5, .65); fine = g.noise(70, 6, .7); pit = g.noise(26, 6, .7); c = g.mix(g.ss(g.add(g.mul(big, .6), g.mul(pit, .5)), .35, .75), dark, base); c = g.tint(c, g.ss(rk, .12, .55, .38, 1.55)); c = g.mix(g.ss(L, .02, .10, 0, .3), c, (.12, .15, .145)); e = g.edge(.012); c = g.mix(g.mul(e, g.ss(fine, .4, .6), .6), c, (.24, .26, .245)); cv = g.cavity(.04); c = g.mix(g.mul(cv, .85), c, (.010, .013, .013)); r = g.lerp(g.ss(big, .4, .62), .72, .34)
        w = g.shift(g.P, g.scale(g.t.nodes.new('ShaderNodeTexNoise').outputs[1], (.10, .10, .10))); v = g.cells(5.2, w, 'DISTANCE_TO_EDGE'); d = v.outputs['Distance']; mask = g.mul(g.ss(g.noise(3.4, 3, .5, g.shift(g.P, (5, 1, 2))), .50, .62), crack); core = g.mul(g.ss(d, .017, .003), mask, g.ss(fine, .25, .5, .45, 1.)); halo_ = g.mul(g.ss(d, .09, .0), mask); em = g.add(core, g.mul(g.math('POWER', halo_, 3.), .10)); c = g.tint(c, g.inv(g.mul(core, .9))); h = g.add(g.add(g.mul(pit, .4), g.mul(g.ss(rk, .05, .55), 1.3)), g.add(g.mul(fine, .25), g.mul(g.ss(d, .0, .035), g.mul(mask, 1.4)))); return g.out(c, r, .05, g.bump(h, .006, .75), g.tint(GR, em))
    ST = stone('stone', (.074, .100, .100), (.026, .036, .040)); RB = stone('rubble', (.095, .092, .085), (.035, .036, .036), .45); g = G('flesh'); big = g.noise(9, 5); fine = g.noise(120, 5, .7); c = g.mix(g.ss(big, .3, .7), (.028, .058, .052), (.075, .105, .085)); c = g.mix(g.mul(g.edge(.008), .5), c, (.20, .23, .19)); c = g.mix(g.mul(g.cavity(.025), .85), c, (.008, .014, .013)); TE = g.out(c, g.ss(big, .3, .7, .22, .42), .0, g.bump(g.add(g.mul(g.ss(g.cells(75).outputs['Distance'], .5, .1), .6), fine), .0018, .7)); g = G('glow'); LI = g.out((.02, .08, .05), .5, 0., None, g.tint(GR, g.ss(g.noise(12, 4), .25, .7, .55, 1.)))
    # 错位石段：不规则六边截面，每段转一点、偏一点，彼此不肯对齐
    ang = [.20, 1.15, 2.05, 3.25, 4.10, 5.30]; mag = [1., .92, 1.04, .95, 1.05, .9]
    seg = [(.02, .60, .265, .235, .00, (0, 0)), (.622, 1.03, .205, .20, .40, (.030, -.008)), (1.050, 1.43, .200, .170, -.16, (-.034, .004)), (1.448, 1.83, .165, .140, .44, (.026, .0)), (1.845, 2.16, .140, .095, -.30, (-.016, .004))]
    def block(z0, z1, r0, r1, tw, off, fine):
        n = 14 if fine else 3; bm = bmesh.new(); R = []
        for j in range(n + 1): t = j / n; r = r0 + (r1 - r0) * t; a0 = tw + .22 * t; z = z0 + (z1 - z0) * t; R.append([bm.verts.new((off[0] + 1.42 * r * m_ * math.cos(a + a0), off[1] + .86 * r * m_ * math.sin(a + a0), z + ((.045 if z1 < 2 else .075) * math.cos(a * 1. + tw * 9) * (1 if j == n else 0)) + (.03 * math.sin(a + tw * 5) * (1 if j == 0 and z0 > .1 else 0)))) for a, m_ in zip(ang, mag)])
        for j in range(n): [bm.faces.new((R[j][i], R[j][(i + 1) % 6], R[j + 1][(i + 1) % 6], R[j + 1][i])) for i in range(6)]
        bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
        if fine: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .5], offset=.010, segments=2, profile=.6, affect='EDGES')
        return mesh_of(bm)
    for sg in seg:
        o = block(*sg, True); dense(o, .014); boxuv(o); rough_up(o, .009, 5, .5, sg[0]); K.add(o, ST, block(*sg, False))
    for i in range(4): z = (seg[i][1] + seg[i + 1][0]) / 2; r = seg[i][3] * .74; K.lathe(LI, [(r, -.03), (r, .03)], T(seg[i][5][0], 0, z) @ Matrix.Diagonal((1.25, .78, 1, 1)), 32, 8)   # 段与段之间的光
    cast = BVHTree.FromPolygons([v.co for o in K.hi for v in o.data.vertices], (lambda acc: [tuple(i + acc[k] for i in p.vertices) for k, o in enumerate(K.hi) for p in o.data.polygons])(np.concatenate([[0], np.cumsum([len(o.data.vertices) for o in K.hi])]).astype(int).tolist()))
    def face(x, z, off=0.): p, n, i, t = cast.ray_cast(Vector((x, 1, z)), Vector((0, -1, 0))); return (p + n * off if p else Vector((x, .05, z))), (n if p else Vector((0, 1, 0)))
    # 正面三枚符印：细环加放射刻线
    for z, r in ((.75, .078), (1.20, .064), (1.60, .052)):
        x0 = -.02; on = lambda u, w: tuple(face(x0 + u, z + w, .002)[0]); K.tube(LI, [on(r * 1.05 * math.cos(t), r * 1.05 * math.sin(t)) for t in np.linspace(.35, 5.6, 26)], [.0012 + .0034 * math.sin(i / 25 * math.pi) for i in range(26)], 10, 4, 3, sub=2)
        for i in range(3): a = i * 2.094 + z * 2; K.tube(LI, curl((r * .16 * math.cos(a), r * .16 * math.sin(a)), a + .5, r * 1.15, 1.6, 12, 1.2, on), [.0048 * (1 - .75 * j / 11) for j in range(12)], 10, 0, sub=2)   # 三条卷臂和中心的点
        for i in range(5): a = 1.4 + i * .42; K.tube(LI, [on(r * k * math.cos(a), r * k * math.sin(a)) for k in (1.22, 1.32, 1.42 + .1 * (i % 2))], [.0034, .003, .001], 8, 0, sub=2)
    # 盘绕触须
    def pr(z): s = next((s for s in seg if z <= s[1] + .012), seg[-1]); t = min(max((z - s[0]) / (s[1] - s[0]), 0), 1); return s[2] + (s[3] - s[2]) * t
    for a0, z1, tn, r0, dr in ((-.6, 1.70, 1.15, .078, 1), (2.5, 2.10, 1.35, .070, 1), (3.9, 1.30, -.95, .066, -1)):
        n = 26; P, Rr = [], []
        for i in range(n):
            t = i / (n - 1); z = -.03 + (z1 + .03) * t ** .92; a = a0 + tn * 2 * math.pi * t; out = .26 * max(0, 1 - t * 6) ** 1.5; w = pr(z) * .97 + r0 * .45 * (1 - .8 * t) + out + (.05 * max(0, t - .88) / .12); P.append((1.36 * w * math.cos(a), .90 * w * math.sin(a), z)); Rr.append(r0 * (1 - .86 * t))
        K.tube(TE, P, Rr, 28, 7, 1, sub=6); suckers(K, TE, P, Rr, lambda p, d: Vector((0, 0, -1)) * .9 + Vector((p.x, p.y, 0)).normalized() * .75, .40)
    for a, L, b in ((.4, .42, 1.6), (1.95, .40, -1.8), (3.1, .44, 1.5), (4.6, .42, -1.6), (5.6, .38, 1.7)):   # 贴地爬开的短触须
        P = curl((.26 * math.cos(a), .24 * math.sin(a)), a, L, b, 14, 1.5, lambda x, y: (x, y, 0)); P = [(p[0], p[1], .16 - .10 * min(1, i / 4) + .03 * math.sin(i * .9)) for i, p in enumerate(P)]; Rr = [.050 * (1 - .85 * i / 13) for i in range(14)]; K.tube(TE, P, Rr, 24, 6, 2, sub=7); suckers(K, TE, P, Rr, lambda p, d: d.cross(Vector((0, 0, 1))).normalized() * .9 + Vector((0, 0, .35)), .4)
    # 砸出来的坑沿与碎石
    def ground(u, v): a = u * 2 * math.pi; r = .10 + .64 * v; w = mn.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, r * 5))); h = .085 * math.exp(-((r - .40 - .05 * w) / .12) ** 2) + .03 * w - .11 * max(0, (r - .58) / .16) ** 1.4 + .012; r *= 1 + .06 * mn.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 5))) * v; return (r * math.cos(a), r * math.sin(a), h + .018 * mn.noise(Vector((r * math.cos(a) * 14, r * math.sin(a) * 14, 1))))
    o = grid(ground, 260, 70); boxuv(o, 0); K.add(o, RB, decimate(o, 420)); rg = np.random.default_rng(21)
    for i in range(24):
        a = i / 24 * 2 * math.pi + rg.uniform(-.1, .1); r = rg.uniform(.34, .60); sz = rg.uniform(.045, .115); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); D = [(Vector(rg.normal(size=3)).normalized(), rg.uniform(.45, .8)) for _ in range(9)]
        for v in bm.verts:
            for d, h in D: k = v.co.dot(d) - h; v.co -= d * max(k, 0)
        o = mesh_of(bm); boxuv(o); rough_up(o, .05, 3, .4, i); L = decimate(o, 44); M = Matrix.Translation((r * math.cos(a), r * math.sin(a), .055 - .05 * max(0, r - .45))) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(rg.uniform(-.8, .1), 4, 'Y') @ Matrix.Rotation(rg.uniform(0, 6), 4, 'Z') @ Matrix.Diagonal((sz * rg.uniform(1, 1.6), sz, sz * rg.uniform(.5, .9), 1)); K.add(o, RB, L, M)
    low = K.finish(48, target=4950, floor=-1, margin=.003); done('loot_star', 'star', low, K.hi, 2048, .012, .04, emit=True, kind=2, lights=[((-.02, .205, .75), .056), ((-.02, .185, 1.20), .044), ((-.02, .165, 1.60), .036), ((0, 0, 2.35), .080)]); boost('loot_star', 1.7)

for a in args(): print('==', a); globals()[a]()
