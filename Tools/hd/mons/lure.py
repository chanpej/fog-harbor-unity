"""诱灯者 mon_lure：枯瘦、皮肤像生锈铸铁，头顶钓竿挂着肉质灯笼；灯心位置与原模型一致 (0,-.32,2.105)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from fish import *; from prop import *
LAMP = V3((0, -.320, 2.105)); STALK = [(0, -.005, 1.775, .026), (0, -.012, 1.86, .017), (0, -.006, 1.95, .0125), (0, -.004, 2.03, .0115), (0, -.030, 2.13, .0105), (0, -.090, 2.205, .0095), (0, -.165, 2.243, .0085), (0, -.245, 2.232, .0075), (0, -.300, 2.193, .0085), (0, -.318, 2.166, .012)]
def paint(s, g, Z):
    """铸铁似的锈斑和绿铜色流痕，好混进街灯里"""
    V = g.V; n = fbm(V, 19, 4, 61); m = fbm(V * V3((1, 1, .22)), 26, 3, 62); k = (1 - np.maximum.reduce([Z['mouth'], Z['lip'], Z['gill'], Z['eye']])) * (1 - .6 * Z['belly']); g.C = mix(g.C, (.155, .080, .036), sm(.08, .42, n) * .6 * k); g.C = mix(g.C, (.10, .17, .13), sm(.15, .5, m) * .45 * k); g.M[:, 0] = np.clip(g.M[:, 0] + .16 * sm(.05, .4, n) * k, .13, .6)
    st = s.stalkd(V); a = sm(.004, -.0, st) * sm(1.80, 1.84, V[:, 2]); t = V[:, 2] + V[:, 1]; g.C = mix(g.C, mix((.055, .06, .05), (.20, .10, .07), sm(-.2, .4, n)), a * .8)
def make():
    s = Fish(seed=33, ref='lure', chest=.90, waist=.70, arm=.80, leg=.80, muscle=.72, head=.97, eye=.74, frill=.55, crest=0., dorsal=1.15, elbow=.8, calf=.7, rib=1.25, claw=1.35, teeth=15, jaw=1.5, gape=1.35, scale=1.15, amp=.75, target=20000, paint=paint, late=[lambda s, o: feelers(s)], pal=dict(back=(.070, .078, .072), dark=(.028, .032, .032), olive=(.105, .095, .062), belly=(.27, .255, .20), blush=(.22, .115, .085), fin=(.14, .07, .05), eye=(1.0, .55, .22), glow=3.4))
    S, r = s.S, s.r; S.tube(STALK, .02, False, n=60); ST = Sculpt().tube(STALK, .001, False, n=60); s.stalkd = ST.at
    for i, z in enumerate((1.835, 1.90, 1.99, 2.075)): j = spline(STALK, 200); p = j[np.argmin(np.abs(j[:, 2] - z) + (j[:, 1] < -.08))]; S.ball(p[:3], (p[3] * 1.35, p[3] * 1.35, .0075), .007, False)   # 竿节
    S.ball((0, -.004, 1.785), (.036, .042, .028), .02, False)
    # 灯笼：肉质花萼托着发光的囊，囊外有竖肋（像灯笼骨架）
    c, R = LAMP, V3((.044, .044, .050)); S.ball(c + V3((0, .002, .044)), (.026, .026, .016), .008, False)
    for i in range(7):
        a = i / 7 * 2 * np.pi + .2; d = V3((math.cos(a), math.sin(a), 0)); P = [(*(c + d * .018 + V3((0, 0, .054))), .0062), (*(c + d * .041 + V3((0, 0, .030))), .0052), (*(c + d * .0480 + V3((0, 0, -.004))), .0040), (*(c + d * .036 + V3((0, 0, -.036))), .0031), (*(c + d * .016 + V3((0, 0, -.056))), .0022), (*(c + d * .010 + V3((0, 0, -.078 - .02 * r.random()))), .0008)]
        g = sweep(P, 12, 46); n = noise(g.V, 200, i); g.push(.0006 * n + .0004 * np.sin(g.t * 120)); tint(g, mix((.075, .055, .04), (.20, .09, .05), sm(-.3, .5, n)), .3, 0, .6); g.E = np.tile(V3((.9, .42, .10)) * .10, (len(g.V), 1)); s.extraH.append(g); s.extraL.append((low_sweep(P, 4, 5), bone_w(s, 'Head')))
    g = ellip(c, R, 60); d = g.d; ph = np.arctan2(d[:, 0], d[:, 1]); vn = 1 - np.abs(fbm(d + .3 * np.stack([noise(d, 3, k) for k in (1, 2, 3)], -1), 3.2, 4, 7)); v = sm(.80, .97, vn); cl = fbm(d, 2.2, 4, 12); core = .55 + .45 * sm(.7, -.6, d[:, 2]); g.push(.0012 * v + .0010 * cl); g.C = mix((.55, .36, .14), (.30, .08, .03), v); g.E = (V3((1., .60, .20))[None] * (3.9 * (core * (.72 + .6 * cl) * (1 - .72 * v)))[:, None]).clip(.02).astype(F); g.M = np.tile(V3((.14, 0, .2)), (len(g.V), 1)); s.extraH.append(g); l = ellip(c, R * 1.01, 9).obj('lamp'); seam_ball(l, 9); s.extraL.append((l, bone_w(s, 'Head')))
    return s
def seam_ball(o, n):
    """经纬球：沿一条经线和赤道切开"""
    m = 2 * n; bm = bmesh.new(); bm.from_mesh(o.data)
    for e in bm.edges: a, b = sorted(x.index for x in e.verts); e.seam = len(e.link_faces) < 2 or (a % m == 0 and b - a == m) or (a // m == n // 2 and b // m == n // 2)
    bm.to_mesh(o.data); bm.free()
def feelers(s):
    """下颌垂着的细须"""
    r, h = s.r, s.h; k = s.c['head']; W = bone_w(s, 'Head')
    for i in range(9):
        t = (i - 4) / 4; b = V3(h(.062 * t, -.225 + .13 * t * t, 1.600)); L = r.uniform(.07, .15); P = [(*b, .0046), (*(b + V3((.01 * t, -.010, -L * .35))), .0034), (*(b + V3((.02 * t + r.normal(0, .008), .004, -L * .7))), .0024), (*(b + V3((.03 * t + r.normal(0, .012), .018, -L))), .0007)]; g = sweep(P, 9, 34); n = noise(g.V, 150, i); g.push(.0004 * n); tint(g, mix((.10, .085, .065), (.28, .13, .09), g.t), .24, 0, .4); s.extraH.append(g); s.extraL.append((low_sweep(P, 3, 4), W))
if __name__ == '__main__': run('mon_lure', make, 'lure', views=CLAY[:2] + [dict(target=(0, -.12, 1.9), dist=1.5, angle=35, size=(900, 900), height=.05), dict(target=(0, -.12, 1.85), dist=1.5, angle=88, size=(900, 900), height=.05), CLAY[4], dict(target=(0, -.3, 2.1), dist=.5, angle=30, size=(900, 900), height=.05)])
