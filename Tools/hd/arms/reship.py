"""不重烘，从 tmp/<id>.blend 重新导出现有 IK 用的网格。用法：… -P reship.py -- <hd 目录> fp_rivet"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from pack import *
hd, id_ = sys.argv[sys.argv.index('--') + 1:][:2]; reset(3)
with bpy.data.libraries.load(WORK + f'tmp/{id_}.blend') as (a, b): b.objects = [n for n in a.objects if n in ('hands', 'hands_slide', 'sleeve', 'sleeves')]
O = {o.name: o for o in b.objects}; [bpy.context.collection.objects.link(o) for o in O.values()]; 
if 'restore' in sys.argv:   # 一次性修复：把整只手里被误移的前臂点按骨骼矩阵还原
    import propose; hero = id_[3:]; A, B = Rig().pose(stance(hero)), propose.slide_mats(hero); lo = O['hands']; W, names = weights(lo); P, Q = verts(lo), verts(O['hands_slide']); sd = np.empty(len(P), np.int32); lo.data.attributes['side'].data.foreach_get('value', sd); nl = np.empty(len(lo.data.loops) * 3, np.float32); lo.data.loops.foreach_get('normal', nl)
    for j, n in enumerate(names):
        i = (W[:, j] > .999) & (sd < 2) & n.endswith('ForeArm'); T = np.linalg.inv(to_blender(A[n])) @ to_blender(B[n]); R = (np.c_[Q, np.ones(len(Q))] @ T.T)[:, :3]; print(n, i.sum(), '还原最大位移cm', round(float(np.linalg.norm(R - P, axis=1)[i].max()) * 100, 2) if i.any() else 0); P[i] = R[i]
    setv(lo, P); lo.data.normals_split_custom_set(nl.reshape(-1, 3).tolist())
if 'restore' not in sys.argv: bridge(O['hands'], O['hands_slide'])
out = os.path.join(hd, id_); j = json.load(open(os.path.join(out, 'mesh.json'), encoding='utf-8')); export(out, [('hands', 0, [O['hands']]), ('sleeves', 1, [O.get('sleeves') or O['sleeve']])], j['mats'], skel='sleeve', bind='sleeve-warden')
