"""守夜人：三角帽、鸟嘴面具、双排扣皮大衣、短披肩、武装带、长靴、手套
用法：go.sh warden [draft|full]；draft 只看造型（Blender 渲染），full 烘焙并导出"""
import sys, time; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from head import *
MODE = sys.argv[-1]; reset(3);   # 必须 3 线程：细分后的顶点顺序会随线程数变，缓存和低模对应都靠它
t0 = time.time(); tick = lambda s: print(f'[{time.time() - t0:.0f}s]', s, flush=True)
h = Human(mh.macro(.6, .5, .3, .75)); hd = Head(h); pcs = []; EZ = hd.eye['l'][2]; print('眼睛', hd.eye['l'], '头顶', hd.top)
def add(lo, hi, **k): pcs.append(Piece(lo, hi, **k)); return pcs[-1]
# ---------- 材质 ----------
coat = surface('大衣皮', (.036, .037, .044), 'brown_leather', .42, .5, .8, (.50, .82), wear=(.115, .105, .095), wear_k=.7, wear_rough=.52, vary=.35, fine=.3, mud=(.070, .055, .040))
cuffB = surface('翻边袖口', (.105, .072, .043), 'fabric_leather_01', .26, .7, .7, (.60, .88), wear=(.23, .165, .105), wear_k=.7, vary=.4, fine=.3)
capeM = surface('披肩呢', (.050, .051, .060), 'caban', .27, .9, 1.2, (.78, 1.), wear=(.12, .11, .105), wear_k=.45, vary=.3, tint=(.20, .15, .07))
belt = surface('皮带', (.125, .064, .035), 'fabric_leather_02', .3, .6, .6, (.48, .78), wear=(.27, .165, .095), wear_k=.8, wear_rough=.5, vary=.35, fine=.3)
bootM = surface('靴皮', (.052, .038, .030), 'brown_leather', .3, .6, .8, (.40, .72), wear=(.17, .11, .07), wear_k=.8, wear_rough=.5, vary=.35, fine=.35)
cuffM = surface('靴口皮', (.034, .027, .023), 'brown_leather', .3, .5, .8, (.6, .85), wear=(.11, .078, .054), wear_k=.5, vary=.3, fine=.3)
soleM = surface('靴底', (.04, .033, .028), None, rough=(.75, .95), wear=(.11, .08, .06), fine=.8)
gloveM = surface('手套', (.024, .025, .029), 'leather_white', .22, .5, .8, (.40, .68), wear=(.085, .084, .088), wear_k=.7, wear_rough=.42, vary=.3, fine=.3)
threadL = surface('明线', (.36, .28, .175), None, rough=(.7, .9), vary=.2)
maskM = surface('面具皮', (.235, .172, .115), 'fabric_leather_01', .26, .8, .7, (.50, .80), wear=(.40, .31, .21), wear_k=.7, wear_rough=.55, vary=.5, fine=.35, grime_k=1.2, tint=(.09, .055, .036))
hoodM = surface('头套皮', (.085, .055, .038), 'fabric_leather_02', .3, .6, .7, (.55, .85), wear=(.2, .13, .08), wear_k=.6, vary=.35, fine=.3)
hatM = surface('毡帽', (.044, .040, .043), 'scuba_suede', .2, .6, .8, (.75, .97), wear=(.13, .105, .085), wear_k=.6, vary=.3, fine=.4)
braid = surface('镶边', (.30, .22, .10), None, rough=(.5, .8), metal=.5, wear=(.55, .42, .2), grime_k=1.2, vary=.3)
brass = surface('黄铜', (.56, .37, .155), None, rough=(.30, .56), metal=1., wear=(.86, .63, .30), wear_rough=.24, grime=(.05, .034, .02), grime_k=1.2, vary=.35, fine=.2, spots=((.10, .13, .09), .35))
steel = surface('钢', (.42, .41, .40), None, rough=(.3, .55), metal=1., wear=(.7, .69, .66), grime=(.05, .035, .025), vary=.3, fine=.2, spots=((.13, .06, .03), .5))
thread = surface('线', (.24, .17, .10), None, rough=(.7, .9), vary=.2)
redM = surface('红羽', (.36, .018, .014), None, rough=(.55, .85), wear=(.55, .07, .04), wear_k=.6, vary=.5, grime=(.10, .008, .008), tint=(.10, .01, .012))
pants = surface('裤', (.055, .050, .050), 'terlenka', .27, .7, .8, (.8, .97), vary=.25)
glass = surface('镜片', (.10, .035, .008), None, rough=(.10, .22), emit=(1., .27, .035), estr=1.7, vary=.1, glow=True)
mudz = lambda z0, z1, k=1.: (lambda P: k * sst(z1, z0, P[:, 2]))
# ---------- 大衣 ----------
L, H = memo('w_up', upper, h, off=.013, grow=.055); csurf = Surf(H); tick('上衣'); fw = h.facew('LeftForeArm', 'RightForeArm', 'LeftArm', 'RightArm')
tr = h.sub('裤', [k for k in h.b['G']['helper-tights'] if h.b['P'][h.b['F'][k]].mean(0)[2] < 1.08 and fw[k] < .1]); setP(tr, getP(tr) + getN(tr) * .005); tr['sig'] = 'tr2' + h.sig
S, SH = memo('w_sk', skirt, h, csurf, 1.075, .42, .165, [tr], folds=8, amp=.022, g=.3, bend=9, frames=36, back=.42, front=-.15, gap=.21); tick('下摆')
C, CH = memo('w_cp', cape, csurf, [H], full=.985, length=.40, neck=(.082, .098, 1.56), slope=-.05, frames=60, bend=6, folds=0, amp=.004); tick('披肩')
HF = subdiv(H, 1); hw = h.weights
for a0, a1 in ((0, 1),):   # 前后中缝、侧缝、肩缝
    zz = np.linspace(1.09, 1.49, 60)
    for ang in (0, math.pi, math.pi / 2): groove(HF, np.array([ring(csurf, z, 1, 0, ang, ang + 1)[0][0] for z in zz]), .0035, .002)
hem(HF, .012, .0012); give(fx(HF, None, edge=.3), coat); fit_low(L, H); add(L, [HF], w=lambda P, E: hw(P), dens=.9)
setP(SH, lap(getP(SH), edges(SH), 5, .5)); SF = subdiv(SH, 1); hem(SF, .024, .0018); pp = np.array([getP(SH)[b] for b in border(SH)]); give(fx(SF, lambda P: 1.0 * sst(.56, .42, P[:, 2]) ** 1.4 + .06, edge=.6), coat); fit_low(S, SH); rim(S, .005, .016); skw = wskirt(1.04, .84, .96, wide=.10, shin=(.69, .46), back_k=1.); SW = lambda P, E: (lambda k: skw(P, E) * (1 - k) + lap(hw(P), E, 8, .6) * k)(sst(.82, 1.0, P[:, 2])[:, None]); add(S, [SF], w=SW, smooth_w=2, ext=.004)
setP(CH, lap(getP(CH), edges(CH), 9, .6)); CF = subdiv(CH, 1); hem(CF, .02, .0018); cb = bdist(CF); give(fx(CF, lambda P: .10 + 0 * P[:, 0], tint=sst(.0265, .0235, cb) * sst(.0185, .0205, cb) * .9, edge=.7), capeM); fit_low(C, CH); rim(C, .006, .016); add(C, [CF], w=near_w(h, it=16), ext=.005)
tick('大衣高模')
zn = 1.512   # 立领
def collar(off0=.016, h0=.105, flare=.030, open_=.30, nu=40, nv=7):
    a = np.linspace(-math.pi / 2 + open_, 1.5 * math.pi - open_, nu); b, D = ring(h.surf, 1.555, nu, .0, a[0], a[-1], c=(0, .045), closed=False); b = np.stack([lap(b[:, k], np.stack([np.arange(nu - 1), np.arange(1, nu)], 1), 8, .5) for k in range(3)], 1); fr = np.exp(-((np.minimum(a - a[0], a[-1] - a)) / .42) ** 2); G = np.zeros((nu, nv, 3)); bk = np.clip(D[:, 1], 0, 1)
    for j, k in enumerate(np.linspace(0, 1, nv)): G[:, j] = b + D * (off0 + .010 * (1 - k) + flare * k ** 1.4 * (1 + .9 * fr) + .012 * fr)[:, None]; G[:, j, 2] = zn - .012 * (1 - bk) - .012 * fr + k * h0 * (1 + .10 * bk + .10 * fr)
    return grid('立领', G, cuts=[nu // 2])
K = collar(); KH = subdiv(K, 3); hem(KH, .012, .0016); P = getP(KH); setP(KH, P + getN(KH) * (noise(P, 14, 2) * .003)[:, None]); give(fx(KH, None, edge=.6), coat); rim(K, .006, .020)
def cw(P, E): W = np.zeros((len(P), len(BN))); k = sst(1.50, 1.60, P[:, 2]); W[:, BN['Spine2']] = 1 - .55 * k; W[:, BN['Neck']] = .55 * k; return W
add(K, [KH], w=cw)
ix = lambda k: (-.098 + .030 * k - .02 * sst(.25, 0, k), .098 - .030 * k + .02 * sst(.25, 0, k)); F = panel(csurf, ix, (1.492, 1.095), 9, 14, .007); FH = subdiv(F, 3); hem(FH, .014, .0016); P = getP(FH); setP(FH, P + getN(FH) * (noise(P * A(1, 1, .5), 16, 4) * .003)[:, None]); give(fx(FH, None, edge=.4), coat); rim(F, .006, .012); add(F, [FH], w=lambda P, E: lap(hw(P), E, 3, .5)); fsurf = Surf(FH, H); bl, bh = [], []
for i, z in enumerate((1.425, 1.335, 1.245, 1.158)):
    for s in (-1, 1): p, n = fsurf.cast([(s * (.066 - .006 * i), -.6, z)], (0, 1, 0)); lo, hi = button(p[0], unit(n[0] + A(0, -.6, 0)), .0128, brass); pcs.append(Piece(lo, hi, w=rigid(h, p[0]), dens=1.5))
tick('领、前襟、扣')
# ---------- 袖口 ----------
wr, el = PJ['LeftHand'], PJ['LeftForeArm']; Cf = limb(csurf, wr, el, .012, .125, off=.007, flare=.012, n=22, rows=6); CfH = subdiv(Cf, 3); hem(CfH, .013, .0018); P = getP(CfH); setP(CfH, P + getN(CfH) * (noise(P, 20, 3) * .0028)[:, None]); give(fx(CfH, None, edge=.6), cuffB); rim(Cf, .006, .016); _d = unit(el - wr); _u = unit(np.cross(_d, A(0, 0, 1))); _v = np.cross(_d, _u); _cs = Surf(CfH); st = []
for s_ in (.0205, .1165): q, n = oblique(_cs, wr + _d * s_, _u, _v, 60, .0003, 2); st.append(give(fx(stitches(np.r_[q, q[:1]], np.r_[n, n[:1]], step=.0085, l=.0062, r=.0013)), threadL))   # 袖口上下各一道明线，与第一人称袖口一致
add(Cf, [CfH, *st], mirror=True, w=lambda P, E: lap(hw(P), E, 4, .5)); d = unit(el - wr); sd = unit(np.cross(d, A(0, 0, 1))); sd *= np.sign(sd[0]); cs = Surf(CfH)
for k in (.045, .078, .108): q = wr + d * k; p, n = cs.cast([q + sd * .15], -sd); lo, hi = button(p[0], n[0], .0095, brass, seg=8); pcs.append(Piece(lo, hi, mirror=True, w=rigid(h, q), dens=1.4))
# ---------- 手套 ----------
G_, GH = hands(h, add, gloveM, keep=1800)
rg, D = [], []
cg = wr - d * .006; u = unit(np.cross(d, A(0, 0, 1))); v = np.cross(d, u); gs = Surf(G_)
for t in np.linspace(0, 2 * np.pi, 28, endpoint=False): q = u * math.cos(t) + v * math.sin(t); p = gs.t.ray_cast(Vector(cg + q * .1), Vector(-q), .1); rg.append(np.array(p[0]) if p[0] else cg + q * .035); D.append(q)
rg = lap(np.array(rg), np.stack([np.arange(28), (np.arange(28) + 1) % 28], 1), 3, .5) + np.array(D) * .002; lo, hi = strap('腕带', rg, np.array(D), .017, .0028, belt, thread=thread, lo_step=.02); add(lo, hi, mirror=True, w=rigid(h, wr))
# ---------- 裤、靴 ----------
seams_by(tr, h, False); TH = subdiv(tr, 2); P = getP(TH); setP(TH, P + getN(TH) * ((noise(P * A(1, 1, 2.2), 9, 6) * .010) + noise(P * A(1, 1, 1.5), 22, 7) * .004)[:, None]); give(fx(TH), pants); fit_low(tr, TH); bm = bmesh.new(); bm.from_mesh(tr.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < .425], context='FACES')
for e in bm.edges: e.seam = len(e.link_faces) == 2 and (abs(e.verts[0].co.y - .02) + abs(e.verts[1].co.y - .02) < .022 or abs(e.verts[0].co.x) + abs(e.verts[1].co.x) < .004)
bm.to_mesh(tr.data); bm.free(); uvwrap(tr); add(tr, [TH], w=lambda P, E: hw(P), dens=.45, spread=True)
Bo, So = boot(h, top=.435, bulk=.92, nu=18); BH = subdiv(Bo, 3); P = getP(BH); N = getN(BH); ank = np.exp(-((P[:, 2] - .135) / .05) ** 2) * sst(.02, -.06, P[:, 1] - .03) + .6 * np.exp(-((P[:, 2] - .13) / .045) ** 2); wv = np.sin(P[:, 2] * 210 + 5 * noise(P, 7, 9) + P[:, 1] * 60) * ank * .0022; tb = np.exp(-((P[:, 1] + .085) / .022) ** 2) * sst(.03, .05, P[:, 2]); wv += np.sin(P[:, 1] * 330 + 4 * noise(P, 20, 8)) * tb * .0011; setP(BH, P + N * (wv + noise(P, 13, 8) * .0015)[:, None])
fx_z = lambda P: .75 * sst(.12, .0, P[:, 2]) + .12 * sst(.45, .1, P[:, 2]); bs = Surf(BH)
groove(BH, np.array([ring(bs, z, 1, 0, a, a + 1, c=(PJ['LeftFoot'][0], .035))[0][0] for a in (math.pi / 2,) for z in np.linspace(.05, .42, 60)]), .003, .0018); fit_low(Bo, subdiv(Bo, 1)); give(fx(BH, fx_z, edge=.8), bootM); LW = leg_w(h); add(Bo, [BH], mirror=True, w=LW)
SoH = subdiv(So, 2); P = getP(SoH); give(fx(SoH, lambda P: .9 * sst(.045, .0, P[:, 2]) + .2, edge=0), soleM); add(So, [SoH], mirror=True, w=LW, dens=.8); c0 = PJ['LeftFoot']
cx = lambda z: A(*(lambda q: ((q[:, 0].max() + q[:, 0].min()) / 2, (q[:, 1].max() + q[:, 1].min()) / 2))(ring(bs, z, 24, 0, c=(c0[0], .03))[0]), z)
Cu = lambda: None; cc = cx(.42); t = np.linspace(0, 2 * np.pi, 22, endpoint=False); tp, D = ring(bs, .418, 22, .002, 0, 2 * np.pi, c=tuple(cc[:2])); G = np.zeros((22, 5, 3))
for j, k in enumerate(np.linspace(0, 1, 5)): G[:, j] = tp + D * (.002 + .008 * math.sin(k * 2.2)) + A(0, 0, .022 - .085 * k)   # 翻下来的靴口
Cu = grid('靴口', G, cu=True, cuts=[11]); faceout(Cu, cx(.40)); CuH = subdiv(Cu, 3); hem(CuH, .010, .0014); P = getP(CuH); setP(CuH, P + getN(CuH) * (noise(P, 18, 11) * .003)[:, None]); give(fx(CuH, None, edge=.4), cuffM); rim(Cu, .005, .012); add(Cu, [CuH], mirror=True, w=LW)
for z, tl in ((.30, 0.), (.125, -.5)):
    q, n = oblique(bs, cx(z) if tl == 0 else (c0[0] + .004, .0, z), (1, 0, 0), (0, math.cos(tl), math.sin(tl)), 40, .001, 4); lo, hi = strap('靴带', q, n, .019, .003, belt, thread=thread, lo_step=.03); add(lo, hi, mirror=True, w=LW); i = int(np.argmax(q[:, 0] - .3 * q[:, 1])); tg = unit(np.roll(q, -1, 0) - np.roll(q, 1, 0))[i]; lo, hi = buckle(q[i] + n[i] * .003, n[i], tg, .022, .028, .0022, brass); add(lo, hi, mirror=True, w=LW, dens=1.3)
tick('手套、裤、靴')
# ---------- 头 ----------
CO = coif(hd, nu=32, rows=9, nrow=5); COH = subdiv(CO, 3); P = getP(COH); N = getN(COH); setP(COH, P + N * (noise(P, 15, 12) * .0045 + noise(P, 45, 13) * .0012)[:, None]); groove(COH, np.array([hd.at(math.pi, e, .007) for e in np.linspace(-.4, 1.5, 50)]), .003, .0016); give(fx(COH), hoodM); add(CO, [COH], w=lambda P, E: hw(P), dens=.8)
M_ = beak(hd); MH = subdiv(M_, 3); P = getP(MH); N = getN(MH); mid = np.abs(P[:, 0]); setP(MH, P + N * (noise(P, 17, 14) * .0030 + noise(P, 60, 15) * .0007)[:, None]); up = N[:, 2] > 0; n0 = P[:, 1] < hd.at(0., -.32)[1] + .012; tip = P[:, 1].min(); P = getP(MH)
for dx in (-.0035, .0035): x = np.abs(P[:, 0] - dx); k = np.exp(-(x / .0016) ** 2) * n0 * (np.abs(N[:, 2]) > .3); setP(MH, getP(MH) - N * (k * .0016)[:, None])   # 喙背和喙底的合缝
seam = np.array([p for p in getP(MH)[(np.abs(P[:, 0]) < .003) & up & n0]]); seam = seam[np.argsort(seam[:, 1])]; seam = lap(resample(seam[::3], n=60), np.stack([np.arange(59), np.arange(1, 60)], 1), 6, .5); hs = []
for i in range(0, 60, 2): p = seam[i]; hs.append(np.array([p + A(-.0065, 0, -.001), p + A(0, .0006, .0012), p + A(.0065, .001, -.001)]))
xs_ = [give(fx(pipe('缝', spline(q, 6), .0010, 6)), thread) for q in hs]; hem(MH, .009, .0016); give(fx(MH, lambda P: .15 + 0 * P[:, 0], tint=sst(tip + .055, tip + .02, P[:, 1]), edge=1.), maskM); br = [getP(M_)[i] for i in range(0, 36 * 13, 13)]; print('面具行数', len(getP(M_)) // 36); rim(M_, .005, .010); add(M_, [MH, join(xs_, '缝')], w='Head', dens=1.5, ext=.014); ms = Surf(MH)
for s in ('l', 'r'):
    e = hd.eye[s]; sg = 1 if s == 'l' else -1; dr = unit(A(sg * .30, -1, .02)); p, n = ms.cast([A(sg * abs(e[0]) * 1.06, e[1] - .15, e[2] - .002)], A(0, 1, 0)); M = basis(p[0] + dr * .004, dr); lo, gl, hi, gh = goggle('镜', M, .0245, .017); gt = [np.clip(.25 + .75 * np.exp(-((np.linalg.norm(getP(x) - M[:3, 3] + A(0, 0, .006), axis=1)) / .014) ** 2), 0, 1) for x in gh]; add(lo, [give(fx(x), brass) for x in hi], w='Head', dens=1.6); add(gl, [give(fx(x, tint=q_), glass) for x, q_ in zip(gh, gt)], w='Head', dens=1.3)
q = spline(np.array([getP(MH)[np.argmin(np.linalg.norm(P - (hd.at(0., -.32) + A(0, -.055, z)), axis=1))] for z in (.03,)] * 2), 4) if False else None
for k, off in ((.62, .0015),):   # 喙根的铜箍
    y = hd.at(0., -.32)[1] - .040; a = np.linspace(0, 2 * np.pi, 40, endpoint=False); cz = hd.at(0., -.32)[2] - .001; r_, nn = [], []
    for t in a: d_ = A(math.cos(t), 0, math.sin(t)); hh = ms.t.ray_cast(Vector(A(0, y, cz) + d_ * .1), Vector(-d_), .1); r_.append(np.array(hh[0]) if hh[0] else A(0, y, cz) + d_ * .03); nn.append(d_)
    lo, hi = strap('喙箍', np.array(r_), np.array(nn), .010, .0022, brass, stitch=False, lo_step=.014); add(lo, hi, w='Head', dens=1.4)
for el_, w_ in ((.22, .016), (-.36, .016)):
    a = np.linspace(1.12, 2 * np.pi - 1.12, 48); q = hd.at(a, np.full(48, el_) + .10 * np.sin((a - 1.12) / (2 * np.pi - 2.24) * np.pi), .0125); lo, hi = strap('面具带', q, unit(q - hd.c), w_, .0026, belt, closed=False, thread=thread, lo_step=.03); add(lo, hi, w='Head')
    for sg in (1, -1): i = 6 if sg > 0 else 41; lo, hi = buckle(q[i] + unit(q[i] - hd.c) * .003, unit(q[i] - hd.c), q[i + 1] - q[i], .018, .024, .0018, brass); add(lo, hi, w='Head', dens=1.3)
hz = EZ + .058; hc = A(0, hd.c[1] + .002, hz); BR, KR, ed, HM = tricorn(hc, R=.180, nu=60, nb=9); BRH, KRH = subdiv(BR, 3), subdiv(KR, 3); hatc = Surf(KRH)
for X in (BRH, KRH): P = getP(X); setP(X, P + getN(X) * (noise(P, 9, 16) * .006 + noise(P, 30, 17) * .0016)[:, None]); give(fx(X, lambda P: .06 + 0 * P[:, 0]), hatM)
fit_low(BR, BRH); fit_low(KR, KRH); add(BR, [BRH], w='Head', dens=1.15); add(KR, [KRH], w='Head', dens=.95); i = np.arange(len(ed)); T = unit(np.roll(ed, -1, 0) - np.roll(ed, 1, 0)); bP = getP(BR).reshape(60, -1, 3); inn = unit(bP[:, -1] - bP[:, -2]); e2 = bP[:, -1]
lo = pipe('帽檐镶边', e2 - inn * .002, .0052, 4, True); tw = resample(e2 - inn * .002, n=900, closed=True); hi = pipe('帽檐镶边高', tw, .0048, 14, True); P = getP(hi).reshape(900, 14, 3); ph = np.arange(900)[:, None] * .9; a14 = np.arange(14)[None] / 14 * 2 * np.pi; P += (P - tw[:, None]) * (.20 * np.sin(ph + a14 * 3) * np.sign(np.sin(ph * .11 + 99)))[..., None]; setP(hi, P.reshape(-1, 3)); add(lo, [give(fx(hi, r=3), braid)], w='Head', dens=1.0)
q = []; nn = []
for t in np.linspace(0, 2 * np.pi, 48, endpoint=False): d_ = HM @ A(math.cos(t), math.sin(t), 0); o_ = hc + HM @ A(0, 0, .014); hh = hatc.t.ray_cast(Vector(o_ + d_ * .3), Vector(-d_), .3); q.append(np.array(hh[0])); nn.append(d_)
lo, hi = strap('帽带', np.array(q) + np.array(nn) * .001, np.array(nn), .020, .0022, belt, thread=thread); add(lo, hi, w='Head'); j = int(np.argmax(bP[:, -1, 0] * 1.0 - np.abs(bP[:, -1, 1] - .02) * 1.5)); pk = bP[j, 5]; pn = unit(A(pk[0] - hc[0], pk[1] - hc[1], .02))   # 帽徽在帽檐左侧
lo, hi = button(pk + pn * .006, pn, .017, brass, .35, 14); add(lo, hi, w='Head', dens=1.3); fp = [pk + pn * .004 + A(0, .012, .012), pk + pn * .014 + A(.004, .03, .07), pk + pn * .012 + A(.004, .10, .135), pk + pn * .006 + A(-.002, .19, .155), pk + A(-.012, .275, .125)]
for sc, dy, wd in ((1., 0., .030), (.72, .012, .022)):
    f_ = [fp[0] + (x - fp[0]) * sc + A(.004 if sc < 1 else 0, 0, dy * k) for k, x in enumerate(fp)]; Fe = feather(f_, wd, 14, 5, up=pn); FeH = feather(f_, wd, 150, 41, up=pn); P = getP(FeH).reshape(150, 41, 3); N = getN(FeH).reshape(150, 41, 3); g2 = np.sin(np.arange(150)[:, None] * 1.25 + np.abs(np.arange(41) - 20)[None] * .55) * .0009 + np.sin(np.arange(150)[:, None] * .31 + np.abs(np.arange(41) - 20)[None] * .4 + 1) * .0012; setP(FeH, (P + N * g2[..., None]).reshape(-1, 3)); qp = pipe('羽轴', spline(f_, 60), .0016, 8, taper=np.linspace(1, .3, 60)); add(Fe, [give(fx(FeH, r=2, tint=np.repeat(np.linspace(.6, 0, 150) ** 2, 41)), redM), give(fx(qp), thread)], w='Head', dens=1.2)
tick('头')
# ---------- 武装带 ----------
alls = Surf(H, SH, FH); q, n = oblique(alls, (0, .02, 1.078), (0, -1, 0), (1, 0, .0), 90, .002, 6); bw = lambda P, E: lap(hw(P), E, 6, .5); lo, hi = strap('腰带', q, n, .052, .0045, belt, thread=thread, lo_step=.030); add(lo, hi, w=bw, dens=1.1); lo, hi = buckle(q[0] + n[0] * .005, n[0], A(1, 0, 0), .062, .068, .0045, brass); add(lo, hi, w=rigid(h, q[0]), dens=1.4)
q2, n2 = oblique(alls, (0, .02, 1.045), (0, -1, -.10), (1, .0, -.22), 90, .004, 6); lo, hi = strap('斜腰带', q2, n2, .028, .0035, belt, thread=thread, lo_step=.034); add(lo, hi, w=lambda P, E: lap(SW(P, E), E, 6, .5))
qs, ns = oblique(alls, (.02, .02, 1.28), (.62, -.02, -1), (0, -1, 0), 90, .003, 6); lo, hi = strap('斜背带', qs, ns, .040, .004, belt, thread=thread, lo_step=.030); add(lo, hi, w=bw, dens=1.05); i = int(np.argmin(np.linalg.norm(qs - A(-.035, -.2, 1.34), axis=1))); lo, hi = buckle(qs[i] + ns[i] * .004, ns[i], qs[i + 1] - qs[i], .046, .054, .0036, brass); add(lo, hi, w=rigid(h, qs[i]), dens=1.3)
for ang, z in ((.62, 1.005), (-.95, 1.0), (2.45, 1.01)): p, D = ring(alls, z, 1, .018, -math.pi / 2 + ang, 0); d_ = D[0]; pouch(h, pcs, p[0], unit(d_ + A(0, 0, .12)), belt, brass, weights=SW)
for k in range(3):   # 胸前飞刀
    i = int(np.argmin(np.linalg.norm(qs - A(.035 + .032 * k, -.2, 1.235 - .055 * k), axis=1))); ax = unit(np.cross(unit(qs[i + 1] - qs[i]), ns[i])); ax *= np.sign(ax[2]); p = qs[i] + ns[i] * .008; path = [p - ax * .040, p + ax * .055]; sh = pipe('刀鞘', spline([p - ax * .046, p - ax * .02, p + ax * .012], 4), .0095, 6, taper=[.45, .8, 1, 1.05]); shh = pipe('刀鞘高', spline([p - ax * .046, p - ax * .02, p + ax * .012], 40), .0092, 24, taper=np.interp(np.linspace(0, 1, 40), [0, .33, .66, 1], [.45, .8, 1, 1.05])); hn = [p + ax * .010, p + ax * .030, p + ax * .052]; hl = pipe('刀柄', spline(hn, 4), .0062, 6, taper=[1, 1.05, .9, 1.3], caps=True); hh_ = pipe('刀柄高', spline(hn, 80), .0062, 20, taper=np.interp(np.linspace(0, 1, 80), [0, .4, .86, .9, 1], [1, 1.1, .85, 1.35, 1.2]) + .06 * np.sin(np.arange(80) * .9), caps=True); w_ = rigid(h, p); add(sh, [give(fx(shh, edge=1.), belt)], w=w_, ext=.008); add(hl, [give(fx(hh_), steel)], w=w_, dens=1.2)
tick('武装带'); n_ = sum(tris(p.low) * (2 if p.mirror else 1) for p in pcs); print('部件', len(pcs), '低模三角形', n_, '高模', sum(tris(x) for p in pcs for x in p.highs))
if MODE == 'draft':
    ob = mirror_show(pcs)
    for i, (a, tg, ds) in enumerate(((20, (0, 0, .98), 3.5), (195, (0, 0, .98), 3.5), (25, (0, -.05, 1.62), 1.05), (75, (0, -.05, 1.6), 1.15))): shot(f'w{i}.png', ob, tg, ds, a, .1, (760, 1000), 14)
else: assemble('warden', pcs, h, f'{WORK}/hd/char_warden', 2048 if MODE == 'full' else 1024, 6 if MODE == 'full' else 2, sheen=.5); tick('完成')
