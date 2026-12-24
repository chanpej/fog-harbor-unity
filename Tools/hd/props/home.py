"""室内家具与灯具：herd 0 3 4 5 6 7 8 9 10 11 12 13 14 15 16。原始模型、贴图来自 Poly Haven（CC0），烘到新的低模上并加使用痕迹。
用法：blender … -P home.py -- 10 12 8"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lib import *
FIRE = (1., .55, .2)

def aged(g, c, r, m, n, dust=.35, grime=.75, wear=(.30, .19, .11), wear_k=.5, wear_d=.006, metal_wear=(.80, .60, .30), tar=.4, k=1., e=None):
    """通用做旧：顶面积灰、缝里积垢、木边磨白、金属边磨亮、金属凹处发乌"""
    big = g.noise(5 * k, 5, .65); fine = g.noise(90 * k, 5, .7); wood = g.inv(m) if not isinstance(m, float) else 1. - m
    c = g.tint(c, g.ss(big, .3, .7, .84, 1.12)); ed = g.mul(g.edge(wear_d), g.ss(g.add(fine, g.mul(big, .4)), .55, .82), wear_k); c = g.mix(ed, c, g.mix(m, wear, metal_wear)); r = g.lerp(ed, r, g.lerp(m, .62, .22))
    cv = g.cavity(.02 / k); c = g.mix(g.mul(cv, grime), c, g.tint(c, .22)); r = g.lerp(g.mul(cv, grime), r, .85); t = g.mul(m, tar, g.ss(g.add(g.mul(big, .7), g.mul(fine, .3)), .46, .66)); c = g.mix(t, c, g.tint(c, (.42, .36, .30))); r = g.lerp(t, r, g.add(r, .22))
    d = g.mul(g.ss(g.nz, .55, .95), g.ss(g.add(g.mul(big, .7), g.mul(fine, .4)), .38, .68), dust); c = g.mix(d, c, (.235, .22, .19)); r = g.lerp(d, r, .92); return g.out(c, r, g.mul(m, g.inv(g.mul(d, .8))), n, e)
def std(asset, stem, res='2k', nk=1.1, tone=None, name='m', **kw):
    g = G(name); c, r, m, n, a = g.ph(asset, stem, res, nk)
    if tone: c, r, m = tone(g, c, r, m)
    return aged(g, c, r, m, n, **kw)
def make(i, name, hi, tri, size, tri1=680, angle=42, cull=True, floor=.004, extrude=.006, ray=.014, pack=True, rays=72, extra=None, emit=False, boost=1., two=False, low=None, flat_=0., margin=.002, far=None, own_far=None, far_ray=(.03, .08), **kw):
    """hi：高模列表（各自一种材质）→ 一张图的低模两级，extra：[(部件名, 材质, [lod0, lod1])]"""
    if low is None:
        src = [copy(h, 'c') for h in hi]
        for s in src: s.data.materials.clear()
        low = join(src, 'low') if len(src) > 1 else src[0]
    if cull: cull_hidden(low, floor=floor, rays=rays)
    low = lowpoly(low, tri, angle, flatten=flat_)
    if pack: repack(low, margin)
    if os.environ.get('SHOT'): a, b = bbox(*hi); R = float(np.linalg.norm(b - a)); [setattr(o, 'hide_render', o.type == 'MESH' and o not in hi) for o in bpy.data.objects]; preview(f'{WORK}/tmp/h_{i}.png', tuple((a + b) / 2), R * 1.6, 150, .3, (800, 800), 10); return
    out = clean(f'{HD}/herd_{i}'); mt = bakes(low, hi, out, name, size, extrude, ray, emit, **kw); mt['two'] = two; density(low, size)
    if emit and not NOBAKE: mt['emissive'] = [x * boost for x in mt['emissive']]
    mats = [mt]
    if own_far: L1 = own_far(low); shade(L1, 50); unwrap(L1, 60, .006); repack(L1, .006); fm = bakes(L1, hi, out, 'far', 512, *far_ray, emit); (fm.update(emissive=mt['emissive']) if emit else None); fm['two'] = two; mats.append(fm); parts = [(name, 0, [low, tiny(low)]), ('far', 1, [tiny(low), L1])]; print('  远景', tris(L1))   # 远景自带一张小图
    else: L1 = far(low) if far else lod1(low, tri1); parts = [(name, 0, [low, L1])]
    for p, m, L in extra or []: mats.append(m); parts.append((p, len(mats) - 1, L))
    export(out, parts, mats)
def flames(P, h, r, name='flame'):   # 烛焰：小水滴；两级
    L = []
    for n, prof in ((5, [(.35, 0), (1, .25), (.7, .6), (.02, 1)]), (3, [(.5, 0), (1, .3), (.02, 1)])): L.append(join([(lambda o: (o.data.transform(Matrix.Translation(p)), o)[1])(lathe([(a * r, z * h) for a, z in prof], n)[0]) for p in P], name)); uv_fit(L[-1], 1.); shade(L[-1], 180)
    return L, dict(name=name, color=[.6, .5, .4], rough=1, metal=0, emissive=[7, 4.1, 1.6])
def rod(a, b, r, n):   # 两点间的细杆
    a, b = Vector(a), Vector(b); o = lathe([(r, 0), (r, (b - a).length)], n)[0]; o.data.transform(Matrix.Translation(a) @ (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4()); return o
def islands(o):   # 连在一起的各块的中心
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); seen, out = set(), []
    for v in bm.verts:
        if v in seen: continue
        st, g = [v], []; seen.add(v)
        while st: a = st.pop(); g.append(a.co.copy()); [(seen.add(w), st.append(w)) for e in a.link_edges for w in (e.other_vert(a),) if w not in seen]
        P = np.array(g); out.append((P.min(0), P.max(0)))
    bm.free(); return out
def near_attr(o, P, d, name='near'): k = KDTree(len(P)); [k.insert(p, i) for i, p in enumerate(P)]; k.balance(); attr_set(o, name, [max(0, 1 - k.find(v)[2] / d) for v in verts(o)])
def one(asset): S = load(asset); o = join(list(S.values()), 'hi'); return o
def light(name='glass', color=(.3, .28, .22), emi=(1, .55, .2), k=2.6, alpha=.35, rough=.12): return dict(name=name, color=list(color), rough=rough, metal=0, emissive=[x * k for x in emi], alpha=alpha, two=True)
brass = lambda g, c, r, m: (g.mix(g.mul(m, .7), c, g.tint((.46, .285, .098), g.ss(g.lum(c), .02, .40, .35, 1.08))), r, m)

def h0():   # 提灯
    def far(low):   # 提灯零件太碎，简化会破，远处用重新搭的外形；UV 缩在底座一小块黄铜上
        T = BVHTree.FromPolygons([v.co for v in hi.data.vertices], [p.vertices[:] for p in hi.data.polygons])
        def r_(z): R = [math.hypot(h.x, h.y) for a in np.linspace(.7, 2.4, 14) for h in [T.ray_cast(Vector((math.cos(a) * .3, math.sin(a) * .3, z)), Vector((-math.cos(a), -math.sin(a), 0)))[0]] if h]; return float(np.median(R)) if R else .004
        L = [lathe([(r_(z), z) for z in zs] + end, 10)[0] for zs, end in (((.001, .012, .022, .034, .045, .058), [(.02, .062)]), ((.132, .142, .155, .168, .180, .192, .200), [(.002, .204)]))]
        for s in (-1, 1): P = [(s * .040, 0, .170), (s * .053, 0, .165), (s * .056, 0, .10), (s * .054, 0, .045), (s * .036, 0, .030)]; L += [rod(P[i], P[i + 1], .0055, 4) for i in range(4)]
        H = [(-.057, 0, .150), (-.052, 0, .225), (-.032, 0, .275), (0, 0, .293), (.032, 0, .275), (.052, 0, .225), (.057, 0, .150)]; L += [rod(H[i], H[i + 1], .0016, 3) for i in range(6)]; o = join(L, 'lod1'); shade(o, 50); u = low.data.uv_layers.active.data; q = max((p for p in low.data.polygons if p.center.z < .05 and abs(p.normal.z) < .4), key=lambda p: p.area); c = np.mean([u[i].uv[:] for i in q.loop_indices], 0); W = np.array([l.uv[:] for l in o.data.uv_layers.active.data]); W = (W - W.mean(0)) * .04 + c; o.data.uv_layers.active.data.foreach_set('uv', W.reshape(-1).astype(np.float32)); print('  远景提灯', tris(o)); return o
    S = load('Lantern_01'); hi = S['Lantern_01']; gl = S['Lantern_01_glass']; one_mat(hi, std('Lantern_01', 'Lantern_01_brass', tone=brass, k=4, wear_d=.0015, dust=.3, tar=.6)); a, b = bbox(gl); L = [lowpoly(gl, t, 180, n) for t, n in ((420, 'g0'), (90, 'g1'))]; c = (a + b) / 2
    fl, fm = flames([(c[0], c[1], a[2] + .012)], .034, .0075); gm = light(k=.24, alpha=.36); make(0, 'lantern', [hi], 4300, 1024, far=far, extrude=.0025, ray=.006, floor=.001, extra=[('glass', gm, L), ('flame', fm, fl)])
def h3():   # 三件铜烛台
    S = load('brass_candleholders'); P = {}
    for o in S.values():
        for k, x in split(o).items(): P.setdefault(k, []).append(x)
    fl = [q for x in P['brass_candleholders_flame'] for q in islands(x)]; pts = [((a + b) / 2, a[2]) for a, b in fl]; C = []
    for p, z in pts:   # 十字片合并
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > .01 for q in C): C.append((p[0], p[1], z))
    print('  火苗', len(C)); hi = []
    for k in ('01', '02', '03'): o = P[f'brass_candleholders_{k}'][0]; hi.append(one_mat(o, std('brass_candleholders', f'brass_candleholders_{k}', tone=brass, name='b' + k, k=3, wear_d=.0018, tar=.55, dust=.3)))
    w = P['brass_candleholders_candles'][0]; near_attr(w, C, .075); g = G('wax'); c, r, m, n, a = g.ph('brass_candleholders', 'brass_candleholders_candles', '2k'); near = g.attr('near'); one_mat(w, aged(g, g.tint(c, (.95, .82, .62)), r, 0., n, dust=.1, wear_k=0, e=g.tint((1, .46, .14), g.math('POWER', near, 2.2)))); hi.append(w); F, fm = flames(C, .034, .0062); make(3, 'holders', hi, 4600, 2048, tri1=550, extrude=.003, ray=.007, floor=.001, emit=True, boost=1.6, extra=[('flame', fm, F)])
def h4():   # 教堂大吊灯
    S = split(one('Chandelier_01')); hi, lamp = S['basecolor_classic_chandelier_1'], S['lamps_classic_chandelier_1']; C = []; [C.append((a + b) / 2) for a, b in islands(lamp) if all(math.hypot(*((a + b) / 2 - c)[:2]) > .05 for c in C)]; print('  灯口', len(C)); near_attr(hi, C, .16); g = G('m'); c, r, m, n, a = g.ph('Chandelier_01', 'Chandelier_01', '2k', 1.1); L = g.lum(c); sh = g.mul(g.ss(L, .30, .50), g.inv(m)); c2, r, m = brass(g, c, r, m); c2 = g.mix(sh, c2, g.tint(c, (.80, .66, .46))); one_mat(hi, aged(g, c2, r, m, n, k=2, wear_d=.002, dust=.25, e=g.tint((1, .50, .18), g.mul(sh, g.ss(g.attr('near'), .05, .8, .12, 1.)))))
    def far(low):   # 远景外形手工搭：直接简化会丢铜臂。灯罩、铜碗、弯臂、水晶各六份，中间一根旋转体
        T = BVHTree.FromPolygons([v.co for v in hi.data.vertices], [p.vertices[:] for p in hi.data.polygons]); A = sorted(math.atan2(c[1], c[0]) for c in C); mid = [(A[i] + (A[(i + 1) % 6] + (2 * math.pi if i == 5 else 0))) / 2 for i in range(6)]
        def r_(z): R = [math.hypot(h.x, h.y) for a in mid for h in [T.ray_cast(Vector((math.cos(a) * .2, math.sin(a) * .2, z)), Vector((-math.cos(a), -math.sin(a), 0)))[0]] if h]; return max(float(np.median(R)) if R else 0, .006)
        L = [lathe([(r_(z), z) for z in (-.775, -.74, -.70, -.655, -.60, -.45, -.30, -.27, -.23, -.195, -.075, -.05, -.004)], 7)[0]]; mv = lambda o, c: (o.data.transform(Matrix.Translation((c[0], c[1], 0))), o)[1]
        for c in C:
            d = Vector((c[0], c[1], 0)).normalized(); q = math.hypot(c[0], c[1]); L += [mv(lathe([(.108, -.54), (.054, -.38)], 8)[0], c), mv(lathe([(.018, -.685), (.072, -.625), (.026, -.54)], 6)[0], c), mv(lathe([(.001, -.79), (.012, -.765), (.001, -.70)], 3)[0], c + d * .02), tubeline([tuple(d * r + Vector((0, 0, z))) for r, z in ((.03, -.68), (q * .45, -.735), (q * .8, -.735), (q, -.68))], .012, 3)]
        return join(L, 'far')
    make(4, 'chandelier', [hi], 4800, 2048, own_far=far, far_ray=(.02, .05), extrude=.003, ray=.008, floor=-9, emit=True, boost=1.5, two=True, extra=[('lamps', dict(name='lamps', color=[.8, .7, .5], rough=.5, metal=0, emissive=[3.6, 2.0, .8]), [lowpoly(lamp, 150, 180, 'l0'), lowpoly(lamp, 60, 180, 'l1')])])
def h5():   # 大理石胸像
    o = one('marble_bust_01'); one_mat(o, std('marble_bust_01', 'marble_bust_01', tone=lambda g, c, r, m: (g.mix(g.mul(g.ss(g.noise(26, 5, .6, g.scale(g.P, (1, 1, .14))), .54, .74), .55), g.tint(c, (.80, .77, .70)), g.tint(c, (.30, .29, .24))), r, 0.), k=2, dust=.55, wear=(.5, .48, .44), wear_k=.3, grime=.8)); make(5, 'bust', [o], 4200, 2048, angle=180, extrude=.004, ray=.01)
def h6():   # 街边吊灯
    S = split(one('lantern_chandelier_01')); hi, gl, lamp = S['lantern_chandelier_01'], S['lantern_chandelier_01_glass'], S['lantern_chandelier_01_lamp']; one_mat(hi, std('lantern_chandelier_01', 'lantern_chandelier_01', k=2, wear_d=.002, wear=(.2, .1, .05), metal_wear=(.55, .33, .15), tar=.3)); a, b = bbox(gl); c = (a + b) / 2
    g = G('glass'); q, r, m, n, o = g.ph('lantern_chandelier_01', 'lantern_chandelier_01_glass', '2k'); lp = bbox(lamp); lc = (lp[0] + lp[1]) / 2; d = g.math('SQRT', g.add(g.add(g.mul(g.sub(g.x, lc[0]), g.sub(g.x, lc[0])), g.mul(g.sub(g.y, lc[1]), g.sub(g.y, lc[1]))), g.mul(g.sub(g.z, lc[2]), g.sub(g.z, lc[2])))); dirt = g.max(g.ss(g.noise(16, 6, .7), .45, .75, 0, .6), g.mul(g.cavity(.03), .7)); L = g.lum(q); one_mat(gl, g.out(g.tint(q, (.8, .66, .42)), .3, 0., n, g.tint(g.mix(g.ss(d, .05, .3), (1, .66, .30), (1, .44, .13)), g.mul(g.ss(d, .40, .06, .16, 1.), g.inv(dirt), g.ss(L, .0, .25, .35, 1.)))))
    low = copy(gl, 'gl'); unwrap(low, 30, .02)
    if not os.environ.get('SHOT'): os.makedirs(f'{WORK}/tmp/g6', exist_ok=True); gm = bakes(low, [gl], f'{WORK}/tmp/g6', 'glass', 1024, .002, .006, True); gm.update(two=True, alpha=.62); gm['emissive'] = [.75] * 3
    else: gm = {}
    make(6, 'chandelier', [hi], 4300, 2048, tri1=600, extrude=.003, ray=.008, floor=-9, two=True, extra=[('glass', gm, [low, low]), ('lamp', dict(name='lamp', color=[.8, .7, .5], rough=.4, metal=0, emissive=[7, 4.2, 1.8]), [lowpoly(lamp, 150, 180, 'l0'), lowpoly(lamp, 60, 180, 'l1')])])
    if gm: import shutil; [shutil.move(f'{WORK}/tmp/g6/glass_{k}.dds', f'{HD}/herd_6/glass_{k}.dds') for k in 'cnme']
cup = lambda g, c, r, m: (g.tint((.45, .265, .085), g.ss(g.lum(c), .01, .34, .30, 1.05)), g.lerp(g.ss(g.lum(c), .02, .22), .52, .27), g.ss(g.lum(c), .0, .06, .75, .97))   # 杯身原图金属度太低，像骨头，改成实打实的黄铜
def h7():   # 三只铜杯
    S = load('brass_goblets'); hi = [one_mat(S[f'brass_goblet_{k}'], std('brass_goblets', f'brass_goblet_{k}', tone=cup, name='g' + k, k=4, wear_d=.0015, tar=.55, dust=.15)) for k in ('01', '02', '03')]; make(7, 'goblets', hi, 4200, 2048, extrude=.0025, ray=.006, floor=.007, angle=60)
def h8():   # 扶手椅：褪色的酒红绒面
    def tone(g, c, r, m): L = g.lum(c); f = g.ss(L, .10, .20); b = g.noise(4, 5); nap = g.noise(9, 4, .6, warp=1.2); v = g.tint(g.mix(g.ss(b, .3, .7), (.105, .030, .029), (.155, .052, .044)), g.ss(L, .12, .55, .55, 1.5)); v = g.mix(g.mul(g.ss(nap, .5, .7), .5), v, (.13, .062, .050)); worn = g.mul(g.edge(.03), g.ss(b, .4, .6)); v = g.mix(g.mul(worn, .6), v, (.17, .11, .08)); return g.mix(f, g.tint(c, (1.5, 1.05, .8)), v), g.lerp(f, g.mul(r, .8), .88), m
    o = one('ArmChair_01'); one_mat(o, std('ArmChair_01', 'Armchair_01', tone=tone, dust=.22, wear=(.22, .13, .075))); make(8, 'armchair', [o], 4900, 2048, angle=60, extrude=.006, ray=.015); sheen(8, .6)
def sheen(i, k, name=None):
    f = f'{HD}/herd_{i}/mesh.json'
    if os.environ.get('SHOT'): return
    j = json.load(open(f, encoding='utf-8')); j['mats'][0]['sheen'] = k; json.dump(j, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
def h9():   # 白瓷马
    S = split(one('horse_statue_01')); hi = [one_mat(o, std('horse_statue_01', 'horse_statue_01', name=k, k=4, dust=.5, wear=(.45, .43, .38), wear_k=.25, wear_d=.0015, tone=lambda g, c, r, m: (g.tint(c, (.80, .78, .72)), g.max(r, .16), 0.))) for k, o in S.items()]; make(9, 'horse', hi, 4200, 1024, angle=70, extrude=.002, ray=.005, floor=.001)
walnut = lambda g, c, r, m: (g.tint(g.tint(g.hsv(c, .5, .68, 1.), (1.95, 1.8, 1.62)), g.ss(g.lum(c), .10, .30, 1., .45)), g.mul(r, g.ss(g.noise(3, 4), .35, .65, .72, 1.08)), m)
def h10(): o = one('GothicCabinet_01'); one_mat(o, std('GothicCabinet_01', 'GothicCabinet_01', tone=walnut, dust=.45)); make(10, 'cabinet', [o], 4950, 2048, extrude=.006, ray=.016)
def h15(): o = one('GothicCommode_01'); one_mat(o, std('GothicCommode_01', 'GothicCommode_01', tone=walnut, dust=.5)); make(15, 'commode', [o], 3600, 2048, extrude=.006, ray=.016)
def h12():
    def tone(g, c, r, m): L = g.lum(c); f = g.ss(L, .22, .36); a, b, m = walnut(g, c, r, m); st = g.ss(g.noise(3.2, 5, .65), .54, .70); s = g.mix(g.mul(st, .55), g.tint(c, (.66, .60, .49)), g.tint(c, (.36, .28, .18))); return g.mix(f, a, s), g.lerp(f, b, .92), m
    o = one('GothicBed_01'); one_mat(o, std('GothicBed_01', 'GothicBed_01', tone=tone, dust=.2)); make(12, 'bed', [o], 5000, 2048, extrude=.008, ray=.02, rays=60)
def h11():   # 画框：油画发黄开裂
    S = load('fancy_picture_frame_01'); f, cv = S['fancy_picture_frame_01'], S['fancy_picture_frame_01_canvas']; one_mat(f, std('fancy_picture_frame_01', 'fancy_picture_frame_01', k=3, wear_d=.002, tone=lambda g, c, r, m: (g.tint(c, (.95, .72, .42)), g.mul(r, .75), g.ss(g.lum(c), .12, .4, 0, .75)), wear=(.55, .38, .16), dust=.6)); g = G('canvas'); c, r, m, n, a = g.ph('fancy_picture_frame_01', 'fancy_picture_frame_01_canvas', '2k'); v = g.cells(90, feature='DISTANCE_TO_EDGE').outputs['Distance']; cr = g.mul(g.ss(v, .05, .01), g.ss(g.noise(9, 4), .45, .62)); c = g.tint(g.hsv(c, .5, .9, 1.25), (1., .88, .66)); c = g.mix(g.ss(g.noise(6, 5), .5, .75, 0, .5), c, g.tint(c, .55)); c = g.mix(g.mul(cr, .7), c, (.03, .022, .014)); c = g.mix(g.mul(g.cavity(.03), .8), c, g.tint(c, .25)); one_mat(cv, g.out(c, g.ss(g.noise(7, 4), .35, .65, .28, .5), 0., g.bump(g.inv(cr), .0008, .6, n))); make(11, 'picture', [f, cv], 1200, 2048, tri1=240, floor=-9, extrude=.003, ray=.008)
def h13():   # 落地钟
    S = split(one('vintage_grandfather_clock_01')); hi, gl = S['vintage_grandfather_clock_01'], S['vintage_grandfather_clock_01_glass']; one_mat(hi, std('vintage_grandfather_clock_01', 'vintage_grandfather_clock_01', tone=lambda g, c, r, m: (g.tint(c, 1.25), g.mul(r, .85), m), dust=.45)); make(13, 'clock', [hi], 4900, 2048, extrude=.005, ray=.014, extra=[('glass', dict(name='glass', color=[.05, .055, .055], rough=.10, metal=0, alpha=.22, two=True), [gl, gl])])
def h14():   # 镜子：水银斑驳
    def tone(g, c, r, m): L = g.lum(c); f = g.ss(r, .22, .10); s = g.ss(g.add(g.noise(8, 6, .7), g.mul(g.cavity(.05), .25)), .56, .72); return g.mix(f, brass(g, c, r, m)[0], g.mix(s, (.62, .64, .62), (.05, .045, .035))), g.lerp(f, r, g.lerp(s, .10, .6)), g.lerp(f, m, g.lerp(s, 1., .2))
    o = one('ornate_mirror_01'); one_mat(o, std('ornate_mirror_01', 'ornate_mirror_01', tone=tone, k=3, wear_d=.002, dust=.4)); make(14, 'mirror', [o], 4600, 2048, extrude=.003, ray=.008, floor=-9)
def h16():   # 工业管道：起皮的灰漆和锈
    S = load('modular_industrial_pipes_01'); G1 = {}
    for o in S.values(): G1.setdefault(o.data.materials[0].name[-7:], []).append(o)
    hi = []
    for k, L in G1.items():
        o = join(L, k); g = G(k); c, r, m, n, a = g.ph('modular_industrial_pipes_01', f'modular_industrial_pipes_01_{k}', '2k', 1.2); big = g.noise(3.5, 5, .65); f = g.max(g.ss(big, .50, .66, 0, .9), g.mul(g.cavity(.03), .8), g.mul(g.edge(.005), .6), g.mul(g.ss(g.noise(30, 4, .6, g.scale(g.P, (1, 1, .07))), .56, .72), .5)); c, r, m, q = g.rusty(c, r, g.mul(m, .8), f, 80); hi.append(one_mat(o, aged(g, c, r, m, g.bump(q, .0015, .6, n), dust=.35, wear_k=.2)))
    def far(low):   # 远景外形按各段管子的走向手工搭（源文件坐标，最后转 180 度）
        r, R, y, h = .072, .103, .025, .03; U = lambda *q: [(x, y, z) for x, z in q]; ends = [(.4, -.955, 0, -1), (.4, -.095, 0, 1), (-.6, -1.002, 0, -1), (-.6, .952, 0, 1), (-.403, .319, 0, 1), (-.013, -.995, 0, -1), (-.077, .929, 0, 1), (-.397, .589, -1, 0), (.205, .891, 0, 1), (.595, .891, 0, 1), (.4, -.004, 0, -1), (.4, .354, 0, 1), (.605, .175, 1, 0), (0, -.131, 0, -1), (0, .28, 0, 1), (-.178, .0745, -1, 0), (.178, .0745, 1, 0), (-.3, -.914, 0, -1), (-.3, -.535, 0, 1)]
        lines = [U((.4, -.955), (.4, -.095)), U((-.6, -1.), (-.6, .95)), U((-.403, .319), (-.403, -.14), (-.34, -.29), (-.076, -.40), (-.013, -.55), (-.013, -.995)), U((-.077, .929), (-.077, .69), (-.14, .61), (-.397, .589)), U((.205, .891), (.205, .69), (.27, .575), (.4, .531), (.53, .575), (.595, .69), (.595, .891)), U((.4, 0), (.4, .354)), U((.4, .175), (.605, .175)), U((0, -.13), (0, .28)), U((-.178, .0745), (.178, .0745)), U((-.3, -.91), (-.3, -.535))]
        L = [tubeline(q, r, 6) for q in lines] + [plug((x, y, z), (a, 0, b), R, h, 6) for x, z, a, b in ends] + [plug((-.3, -.165, -.76), (0, -1, 0), .085, .02, 6)]; o = join(L, 'far'); o.data.transform(Matrix.Rotation(math.pi, 4, 'Z')); return o
    make(16, 'pipes', hi, 5000, 2048, own_far=far, extrude=.005, ray=.012, floor=-9, two=True)

for a in args(): print('==', a); reset(3); globals()['h' + a]()
