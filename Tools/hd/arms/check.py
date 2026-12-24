"""不开游戏检查动作：读 tmp/<id>.blend 里的绑定网格，按 Moves 的时间点摆姿势出图。
blender -b … -P check.py -- fp_rivet 输出.png前缀 [new]   每帧两张：游戏镜头、侧上方外部镜头。new=用建议的新 IK 和左手算法"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from sim import *
A = sys.argv[sys.argv.index('--') + 1:]; id_, out = A[:2]; hero = id_[3:]; WORK = 'D:/Unity/_work/arms/'
FR = dict(warden=[('idle', 0, 0), ('swing', 0, .1), ('swing', 0, .17), ('swing', 1, .135), ('swing', 1, .2), ('swing', 2, .17), ('block', 0, 0), ('hook', 0, 0), ('skill', 0, .22)], rivet=[('idle', 0, 0), ('swing', 0, .05), ('swing', 0, .19), ('swing', 0, .22), ('swing', 0, .27), ('swing', 1, .1), ('swing', 1, .22), ('swing', 1, .27), ('charge', 0, 0), ('punch', 0, 0), ('skill', 0, .22)], binder=[('idle', 0, 0), ('cast', 0, .05), ('skill', 0, .22), ('beam', 0, 0), ('chant', 0, 0)], lantern=[('idle', 0, 0), ('cast', 0, .05), ('skill', 0, .22), ('beam', 0, 0)])[hero]
if 'new' in A: import propose; propose.apply(hero)
if 'slide' in A: import propose; Rig.reach = propose.reach   # 只开第 1 条
reset(3)
def load(f, names):
    with bpy.data.libraries.load(WORK + f'tmp/{f}.blend') as (a, b): b.objects = [n for n in a.objects if n in names]
    for o in b.objects: bpy.context.collection.objects.link(o)
    return list(b.objects)
arms = load(id_, ('hands_slide' if 'new' in A or 'slide' in A else 'hands', 'sleeve', 'sleeves')); gears = load('wpn_' + hero, ('sword', 'hammer', 'book', 'lantern'))
def flat(o, c, r=.5, m=0.): o.data.materials.clear(); o.data.materials.append(material(o.name + 'm', c, r, m)); o.data.materials[0].use_backface_culling = False
for o in arms: flat(o, (.42, .26, .16) if o.name.startswith('hand') else (.10, .16, .24), .6)
for o in gears: flat(o, (.35, .35, .33), .4, 1)
camera(scale=.5); lights(); c = bpy.context.scene.camera; GM = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); L = []
left = propose.left if 'new' in A and hero == 'rivet' else None; f = open(out + '.txt', 'w')
for i, (a, n, t) in enumerate(FR):
    p = moves(hero, a, n, t, left); p.update({'round': 'right'} if 'new' in A and hero == 'warden' else {}); r = Rig(); M = r.pose(p); P = [posed(o, M) for o in arms]; G = Matrix(to_blender(gear_at(hero, p)).tolist()); Q = []
    for g in gears: x = copy(g); x.matrix_world = G @ g.matrix_world; Q.append(x)
    for o in [*arms, *gears]: o.hide_render = True
    for o in P + Q: o.hide_render = False
    c.matrix_world = GM; c.data.angle_y = math.radians(56); render(f'{out}_{i:02d}a.png', 6); at = lambda b: Vector(to_blender(r.world(r.id[b]))[:3, 3]); m = (at('LeftHand') + at('RightHand')) / 2
    for k, e in (('b', Vector((.55, -.35, .35))), ('c', Vector((-.10, -.75, .25)))): q = m + e; c.matrix_world = Matrix.LocRotScale(q, (m - q).to_track_quat('-Z', 'Y'), None); c.data.angle_y = math.radians(42); render(f'{out}_{i:02d}{k}.png', 6)
    for o in P + Q: bpy.data.objects.remove(o)
