"""自己的烘焙器。Cycles 的“选中到活动”烘焙每个通道都要重新投射一遍全图，还会让低模挡住遮蔽射线；
这里每个像素只投射一次，颜色、粗糙、金属、自发光、法线一起取，遮蔽用半分辨率的半球射线，只看高模。"""
from mlib import *
from mathutils.bvhtree import BVHTree
def raster(U, size):
    """把 UV 三角形栅格化到像素中心；返回 (像素序号, 三角形号, 重心坐标)"""
    px, tr, bc = [], [], []; T = U * size - .5; lo = np.floor(T.min(1)).astype(int).clip(0, size - 1); hi = np.ceil(T.max(1)).astype(int).clip(0, size - 1); w = hi - lo + 1; B = 2 ** np.ceil(np.log2(np.maximum(w[:, 0], w[:, 1]))).astype(int)
    for k in np.unique(B):   # 同尺寸的三角形成批处理
        sel = np.nonzero(B == k)[0]; g = np.stack(np.meshgrid(np.arange(k), np.arange(k)), -1).reshape(-1, 2)
        for idx in np.array_split(sel, len(sel) * k * k // 3000000 + 1):
            P = lo[idx][:, None] + g; a, b, c = (T[idx, i][:, None] for i in range(3)); v0, v1, v2 = b - a, c - a, P - a; d = v0[..., 0] * v1[..., 1] - v1[..., 0] * v0[..., 1]; d = np.where(np.abs(d) < 1e-9, 1e-9, d); v = (v2[..., 0] * v1[..., 1] - v1[..., 0] * v2[..., 1]) / d; q = (v0[..., 0] * v2[..., 1] - v2[..., 0] * v0[..., 1]) / d; u = 1 - v - q; m = (u >= -.01) & (v >= -.01) & (q >= -.01) & (P[..., 0] < size) & (P[..., 1] < size); i, j = np.nonzero(m); px.append(P[i, j, 1] * size + P[i, j, 0]); tr.append(idx[i]); bc.append(np.stack([u[i, j], v[i, j], q[i, j]], -1))
    px, tr, bc = np.concatenate(px), np.concatenate(tr), np.concatenate(bc).astype(F); px, f = np.unique(px, return_index=True); return px, tr[f], bc[f]
def dilate(I, mask, n):
    """向外扩边，避免 mip 渗黑"""
    I = I.copy(); m = mask.copy()
    for _ in range(n):
        acc = np.zeros_like(I); c = np.zeros(m.shape, F)
        for s in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)): r = np.roll(m, s, (0, 1)); acc += np.roll(I, s, (0, 1)) * r[..., None]; c += r
        new = ~m & (c > 0); I[new] = acc[new] / c[new][:, None]; m |= new
    return I
def soft(A, m, n):
    """只在有效像素之间抹匀"""
    for _ in range(n):
        acc = A * .4; c = np.full(m.shape, .4, F)
        for s in ((0, 1), (0, -1), (1, 0), (-1, 0)): r = np.roll(m, s, (0, 1)) * F(.15); acc = acc + np.roll(A, s, (0, 1)) * r[..., None]; c += r
        A = np.where(m[..., None], acc / c[..., None], A)
    return A
def bary(p, a, b, c):
    dt = lambda x, y: (x * y).sum(1); v0, v1, v2 = b - a, c - a, p - a; d00, d01, d11, d20, d21 = dt(v0, v0), dt(v0, v1), dt(v1, v1), dt(v2, v0), dt(v2, v1); q = np.maximum(d00 * d11 - d01 * d01, 1e-20); v = (d11 * d20 - d01 * d21) / q; w = (d00 * d21 - d01 * d20) / q; return np.stack([1 - v - w, v, w], 1)
def bake_own(low, geos, out, name, size=2048, extrude=.006, ray=.014, ao=14, margin=12, emit=True, reach=.28, micro=1., grain=900., tex=None, flat=0.):
    """tex(位置) -> 起伏（约 -1~1）：给 M 第三个数大于 1.25 的地方（布）逐像素画织纹"""
    m = low.data.copy(); bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(m); bm.free(); uvn = m.uv_layers.active.name; m.calc_tangents(uvmap=uvn); n = len(m.loops); g = lambda k, w: (lambda a: (m.loops.foreach_get(k, a), a.reshape(-1, w))[1])(np.empty(n * w, F)); vi = np.empty(n, np.int32); m.loops.foreach_get('vertex_index', vi); co = np.empty(len(m.vertices) * 3, F); m.vertices.foreach_get('co', co); P = co.reshape(-1, 3)[vi].reshape(-1, 3, 3); vn = np.empty(len(m.vertices) * 3, F); m.vertices.foreach_get('normal', vn); G = vn.reshape(-1, 3)[vi].reshape(-1, 3, 3);   # G：几何法线，投射用它；N 可能是自定义的平滑法线
    N = g('normal', 3).reshape(-1, 3, 3); T = g('tangent', 3).reshape(-1, 3, 3); S = g('bitangent_sign', 1).reshape(-1, 3); U = np.empty(n * 2, F); m.uv_layers[uvn].data.foreach_get('uv', U); U = U.reshape(-1, 3, 2)
    px, tr, bc = raster(U, size); f = lambda A: (A[tr] * bc[..., None]).sum(1); P, N, T, G = f(P), unit(f(N)), f(T), unit(f(G)); S = np.where(S[tr, 0] < 0, -1, 1).astype(F); T = unit(T - N * (T * N).sum(1, keepdims=True)); B = np.cross(N, T) * S[:, None]; mi = np.empty(len(m.polygons), np.int32); m.polygons.foreach_get('material_index', mi); gp = mi[tr]; bpy.data.meshes.remove(m); log('像素', len(px))
    Hn = np.concatenate([x.normals() for x in geos]); H = fuse(geos); VL = H.V.tolist(); tree = BVHTree.FromPolygons(VL, H.Q.tolist(), all_triangles=False, epsilon=0.); fg = np.concatenate([np.full(len(x.Q), getattr(x, 'grp', 0)) for x in geos]); ks = [k for k in np.unique(gp) if (fg == k).any()]; trees = {0: (tree, None)}
    if len(ks) > 1 or (fg != 0).any():
        for k in ks: w = np.nonzero(fg == k)[0]; trees[k] = (BVHTree.FromPolygons(VL, H.Q[w].tolist(), all_triangles=False, epsilon=0.), w)
    del VL; log('BVH', len(H.Q), '分组', list(trees)); fi = np.empty(len(px), np.int64); hit = np.empty_like(P); D = extrude + ray; rc, fn = tree.ray_cast, tree.find_nearest; miss = 0
    for k, q in [(k, w[a:a + 200000]) for k in trees for w in [np.nonzero(gp == k)[0] if k else np.nonzero(~np.isin(gp, [j for j in trees if j]))[0]] for a in range(0, len(w), 200000)]:
        tk, fm = trees[k]; rc, fn = tk.ray_cast, tk.find_nearest; r = [rc(x, y, D) for x, y in zip((P[q] + G[q] * extrude).tolist(), (-G[q]).tolist())]; bad = [i for i, x in enumerate(r) if x[2] is None]; miss += len(bad)
        for i in bad: r[i] = fn(P[q[i]].tolist())
        for i, x in enumerate(r):   # 打到薄布的背面：从更远处重新投射
            if x[1] is not None and x[1].dot(Vector(G[q[i]].tolist())) < -.05:
                y = rc((P[q[i]] + G[q[i]] * extrude * 3).tolist(), (-G[q[i]]).tolist(), extrude * 3 + ray); r[i] = y if y[2] is not None and y[1].dot(x[1]) < 0 else x
        fj = np.array([x[2] for x in r]); fi[q] = fj if fm is None else fm[fj]; hit[q] = [x[0][:] for x in r]
    log('投射完，未命中', miss); Q = H.Q[fi]; a_, b_, c_, d_ = (H.V[Q[:, i]] for i in range(4)); w1, w2 = bary(hit, a_, b_, c_), bary(hit, a_, c_, d_); s1 = w1.min(1) >= w2.min(1); W = np.zeros((len(px), 4), F); W[:, 0] = np.where(s1, w1[:, 0], w2[:, 0]); W[:, 1] = np.where(s1, w1[:, 1], 0); W[:, 2] = np.where(s1, w1[:, 2], w2[:, 1]); W[:, 3] = np.where(s1, 0, w2[:, 2]); W = np.clip(W, 0, 1); W /= np.maximum(W.sum(1, keepdims=True), 1e-6); at = lambda A: (A[Q] * W[..., None]).sum(1); C, M, E, n_ = at(H.C), at(H.M), at(H.E), unit(at(Hn))
    # 微观凹凸和颜色颗粒
    hf = lambda p: fbm(p, grain * .35, 3, 3, .6) * .5 + .30 * noise(p, grain * .9, 9)
    if tex: hs_ = hf; cl = M[:, 2] > 1.25; hf = lambda p: np.where(cl, tex(p), hs_(p)).astype(F)
    h0 = hf(hit); e = .0006 * 900 / grain; gr = np.stack([hf(hit + V3(o) * e) - h0 for o in np.eye(3)], -1) / e; gr -= n_ * (gr * n_).sum(1, keepdims=True); amp = np.clip(M[:, 2:3], 0, 1.6); nh = unit(n_ - gr * (.00032 * 900 / grain * micro * amp)); k = 1 + .24 * h0 * amp[:, 0]; C = C * k[:, None]; M = M.copy(); M[:, 0] *= k
    # 遮蔽：半分辨率，余弦分布的半球射线
    hs = size // 2; key = (px // size // 2) * hs + (px % size) // 2; ij, fst = np.unique(key, return_index=True); p = hit[fst] + (n_[fst] + G[fst]) * .0012; nn = unit(n_[fst] + G[fst] * .5); t1 = unit(np.cross(nn, np.where(np.abs(nn[:, 2:3]) < .9, V3((0, 0, 1))[None], V3((1, 0, 0))[None]))); t2 = np.cross(nn, t1); rc = tree.ray_cast; rnd = np.random.default_rng(1); ph = rnd.random(len(p)) * 6.283; oc = np.zeros(len(p), F); pl = p.tolist()
    for i in range(ao): r2 = (i + rnd.random(len(p))) / ao; a = ph + i * 2.39996; r = np.sqrt(r2); d = t1 * (np.cos(a) * r)[:, None] + t2 * (np.sin(a) * r)[:, None] + nn * np.sqrt(1 - r2 * .98)[:, None]; x = V3([reach if q[3] is None else q[3] for q in map(lambda o, y: rc(o, y, reach), pl, d.tolist())]); oc += 1 - (x / reach) ** .75
    A = np.zeros((hs, hs, 1), F); mk = np.zeros((hs, hs), bool); A.reshape(-1)[ij] = (1 - oc / ao) ** 1.4; mk.reshape(-1)[ij] = True; A = soft(A, mk, 2); AO = np.clip(A[px // size // 2, px % size // 2, 0], .10, 1); del tree, trees; log('遮蔽完，平均', round(float(AO.mean()), 2))
    if flat: nh = unit(nh + N * (flat + .6 * sm(.5, .42, M[:, 2]))[:, None])   # 压平：湿皮的边缘光会把掠射的碎起伏全点亮
    ts = unit(np.stack([(nh * T).sum(1), (nh * B).sum(1), np.maximum((nh * N).sum(1), .08)], 1)); mask = np.zeros((size, size), bool); mask.reshape(-1)[px] = True
    def img(a, bg): I = np.tile(V3(bg), (size, size, 1)); I.reshape(-1, 3)[px] = a; return dilate(I, mask, margin)
    save_dds(img(C, (.05, .05, .05)), f'{out}/{name}_c.dds', srgb=True, linear=True); save_dds(img(ts * .5 + .5, (.5, .5, 1)), f'{out}/{name}_n.dds', normal=True); save_dds(img(np.stack([AO, M[:, 0], M[:, 1]], 1), (1, .5, 0)), f'{out}/{name}_m.dds'); res = dict(name=name, c=f'{name}_c.dds', n=f'{name}_n.dds', m=f'{name}_m.dds', rough=1, metal=1)
    if emit: k = max(float(E.max()), 1e-3); save_dds(np.clip(img(E / k, (0, 0, 0)), 0, 1), f'{out}/{name}_e.dds', srgb=True, linear=True); res.update(e=f'{name}_e.dds', emissive=[k] * 3)
    log('贴图写完'); return res
