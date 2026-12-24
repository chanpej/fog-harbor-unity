"""缚咒师：兜帽长袍、暗金绣边、锁链、小书、羊皮纸条，兜帽里只有两点紫光
用法：go.sh binder [draft|mid|full]"""
import sys, time; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from head import *
MODE = sys.argv[-1]; reset(3);   # 必须 3 线程：细分后的顶点顺序会随线程数变，缓存和低模对应都靠它
t0 = time.time(); tick = lambda s: print(f'[{time.time() - t0:.0f}s]', s)
h = Human(mh.macro(.7, .25, .12, .75) + [('hands/l-hand-fingers-length-incr', .5), ('hands/r-hand-fingers-length-incr', .5), ('hands/l-hand-fingers-diameter-decr', .5), ('hands/r-hand-fingers-diameter-decr', .5)]); hd = Head(h); hw = h.weights; pcs = []; EZ = hd.eye['l'][2]
def add(lo, hi, **k): pcs.append(Piece(lo, hi, **k)); return pcs[-1]
# ---------- 材质 ----------
MUD = (.060, .048, .038)
robe = surface('长袍', (.043, .028, .082), 'terlenka', .27, .9, 1.3, (.74, .97), wear=(.105, .08, .16), wear_k=.6, vary=.45, fine=.3, grime=(.018, .013, .022), mud=MUD)
robe2 = surface('内袍', (.034, .024, .058), 'rough_linen', .27, .9, 1.4, (.8, .98), wear=(.09, .075, .12), wear_k=.5, vary=.4, mud=MUD)
mantle = surface('肩披', (.034, .021, .072), 'velour_velvet', .28, .8, 1., (.70, .95), wear=(.10, .075, .16), wear_k=.6, vary=.45, fine=.3, grime=(.016, .012, .02), mud=MUD)
gold = surface('暗金绣', (.055, .032, .066), None, rough=(.48, .8), tint=(.40, .265, .085), wear=(.62, .45, .19), wear_k=.45, grime=(.028, .018, .014), grime_k=1.2, vary=.4, fine=.5, mud=MUD)
black = surface('深影', (.004, .0035, .006), None, rough=(.95, 1.), metal=1., vary=.1, grime_k=0.)   # 金属度 1：连 4% 的介电反射也没有，灯照上去仍是黑的
skin = surface('枯手', (.29, .255, .255), None, rough=(.55, .8), tint=(.022, .016, .026), wear=(.33, .29, .28), wear_k=.5, grime=(.085, .055, .075), grime_k=1.1, vary=.35, fine=.35)
linen = surface('绷带', (.27, .235, .175), 'rough_linen', .27, .9, 1.5, (.8, .98), wear=(.42, .37, .29), wear_k=.6, vary=.4, grime=(.06, .04, .03))
iron = surface('锁链铁', (.24, .225, .215), None, rough=(.32, .6), metal=1., wear=(.58, .56, .53), wear_k=1.1, wear_rough=.28, grime=(.045, .028, .02), grime_k=1.2, vary=.4, fine=.3, spots=((.13, .055, .025), .6))
leather = surface('书皮', (.105, .038, .032), 'fabric_leather_02', .22, .7, .8, (.45, .78), wear=(.25, .12, .085), wear_k=.9, vary=.4, fine=.3, tint=(.38, .25, .08))
belt = surface('皮带', (.062, .038, .028), 'fabric_leather_02', .3, .6, .6, (.5, .8), wear=(.17, .11, .07), wear_k=.8, vary=.35, fine=.3)
page = surface('书页', (.40, .33, .21), None, rough=(.8, .97), wear=(.52, .44, .30), vary=.3, grime=(.12, .075, .04))
parch = surface('羊皮纸', (.42, .335, .205), None, rough=(.75, .95), tint=(.050, .028, .024), wear=(.55, .46, .31), vary=.45, fine=.35, grime=(.13, .08, .04))
wax = surface('火漆', (.27, .022, .020), None, rough=(.25, .5), wear=(.42, .06, .05), vary=.3, fine=.3)
brass = surface('旧金', (.50, .335, .13), None, rough=(.32, .6), metal=1., wear=(.80, .58, .26), wear_k=1., wear_rough=.26, grime=(.045, .03, .02), grime_k=1.3, vary=.4, fine=.25)
tend = surface('触须', (.050, .030, .058), None, rough=(.22, .5), wear=(.15, .10, .16), vary=.4, fine=.4)
shoe = surface('鞋', (.045, .034, .030), 'brown_leather', .3, .6, .8, (.45, .75), wear=(.14, .10, .07), vary=.35, fine=.3, mud=MUD)
glow = surface('紫瞳', (.03, .01, .05), None, rough=(.2, .4), emit=(.42, .10, 1.), estr=5., vary=.05, glow=True)
# ---------- 长袍 ----------
L, H = memo('b_up', upper, h, off=.016, grow=.07, bend=.5); csurf = Surf(H); HF = subdiv(H, 1); give(fx(HF), robe2); fit_low(L, H); add(L, [HF], w=lambda P, E: hw(P), dens=.7); tick('上身')
fw = h.facew('LeftForeArm', 'RightForeArm', 'LeftArm', 'RightArm'); tr = h.sub('腿', [k for k in h.b['G']['helper-tights'] if h.b['P'][h.b['F'][k]].mean(0)[2] < 1.08 and fw[k] < .1]); setP(tr, getP(tr) + getN(tr) * .006)
Bo, So = boot(h, top=.24, bulk=.88, heel=.022, nu=16); BH = subdiv(Bo, 3); P = getP(BH); setP(BH, P + getN(BH) * (noise(P, 14, 8) * .002 + np.sin(P[:, 1] * 200 + 4 * noise(P, 12, 3)) * np.exp(-((P[:, 1] + .08) / .03) ** 2) * .0012)[:, None]); give(fx(BH, lambda P: .9 * sst(.12, .0, P[:, 2]) + .2), shoe); fit_low(Bo, subdiv(Bo, 1)); LW = leg_w(h); add(Bo, [BH], mirror=True, w=LW, dens=.7); SoH = subdiv(So, 1); give(fx(SoH, .6), shoe); add(So, [SoH], mirror=True, w=LW, dens=.6)
NU, NV = 80, 27; S, SH = memo('b_sk', skirt, h, csurf, 1.09, .045, .225, [tr], nu=NU, nv=NV, folds=9, amp=.046, g=.45, bend=4, frames=44, back=.35, front=.05, lap_=.30, cuts=5, off=.008); tick('袍摆')
def jag(o, z0=.10):   # 破损的下摆
    P = getP(o); a = np.arctan2(P[:, 1], P[:, 0]); k = sst(.20, .05, P[:, 2]); P[:, 2] += k * (.016 * np.sin(a * 9 + 1) + .010 * np.sin(a * 23) + .006 * np.sin(a * 41 + 2)); P[:, 2] = np.maximum(P[:, 2], .022); setP(o, P)
setP(SH, lap(getP(SH), edges(SH), 3, .5)); jag(SH); aS = fine(SH, NU, NV, 2); SF = subdiv(SH, 1); hem(SF, .012, .0012); give(fx(SF, lambda P: 1.05 * sst(.34, .05, P[:, 2]) ** 1.5 + .05, edge=.5), robe); fit_low(S, SH); rim(S, .004, .016); skw = wskirt(1.04, .84, .96, wide=.10, shin=(.68, .28), shin_k=.78, back_k=.12)
SW = lambda P, E: (lambda k: skw(P, E) * (1 - k) + lap(hw(P), E, 8, .6) * k)(sst(.82, 1.0, P[:, 2])[:, None]); add(S, [SF], w=SW, smooth_w=2, ext=.004)
sg = 1 if ((getP(S)[:NU * NV] - A(0, 0, .6)) * getN(S)[:NU * NV]).sum() > 0 else -1; B_ = lambda lo, hi, m, w, **k: add(lo, [give(fx(hi, k.pop('mud', None), r=3, tint=m), gold)], w=w, dens=k.get('dens', 1.25))
lo, hi, m = embroider('下摆绣边', aS, (0, 1), (.905, .962), 'u', .0045, (NU - 1, 2), .058, c0=(0, .03, .6)); B_(lo, hi, m, SW, mud=lambda P: .75 * sst(.22, .04, P[:, 2]))
for u in ((.004, .032),): lo, hi, m = embroider('前襟绣边', aS, u, (.06, .90), 'v', .0045, (36, 2), .058, c0=(0, .03, .6)); B_(lo, hi, m, SW)
tick('绣边')
# ---------- 喇叭袖 ----------
wr, el, sh = PJ['LeftHand'], PJ['LeftForeArm'], PJ['LeftArm']; NSU, NSV = 30, 10
def bell(): 
    d = unit(wr - el); L = limb(csurf, el, wr, .012, .285, off=.009, flare=.085, n=NSU, rows=NSV, name='喇叭袖', side=(0, 0, 1)); P = getP(L).reshape(NSU, NSV, 3); k = np.linspace(0, 1, NSV)[None, :, None] ** 1.5; dn = np.clip(-(P - (el + d * .1))[..., 2:3] / .08, 0, 1); P = P + A(0, 0, -1) * k * dn * .055; setP(L, P.reshape(-1, 3)); H = subdiv(L, 2); s_ = (getP(H) - el) @ d; drape(H, sst(.085, .035, s_), [h.o], 40, .02, .7, bend=1.2, thick=.004); setP(H, lap(getP(H), edges(H), 3, .5)); return L, H
Be, BeH = memo('b_bell', bell); BF = subdiv(BeH, 1); hem(BF, .010, .0012); give(fx(BF, lambda P: .06 + 0 * P[:, 0], edge=.5), robe); fit_low(Be, BeH); SlW = near_w(h, it=8); rim(Be, .004, .02); add(Be, [BF], mirror=True, w=SlW, ext=.004)
q = getP(BeH)[:NSU * NSV].reshape(NSU, NSV, 3); q2 = np.concatenate([q, q[:1]]); ref = Surf(BeH); G = np.zeros((NSU * 4 + 1, 13, 3)); uu, vv = np.meshgrid(np.linspace(0, 1, NSU * 4 + 1), np.linspace(.80, .955, 13), indexing='ij'); G = ref.near(samp2(q2, uu, vv).reshape(-1, 3))[0].reshape(uu.shape + (3,)); d = unit(wr - el); lo, hi, m = embroider('袖口绣边', G, (0, 1), (0, 1), 'u', .0045, (NSU, 1), .050, c0=el + d * .2)
add(lo, [give(fx(hi, r=3, tint=m), gold)], mirror=True, w=SlW, dens=1.25); tick('袖')
# ---------- 手 ----------
def tattoo(H):   # 紫色刺青：手背和掌心的眼状法阵、腕上的符带、指节的环
    R_ = GUARD['LeftHand'][:3, :3]; q = (getP(H) - wr) @ R_; n = getN(H) @ R_; x, y, up = q[:, 0], q[:, 1], np.abs(n[:, 2]); ln = lambda v, w_=.0009: sst(w_ * 1.9, w_ * .7, np.abs(v)); cx, cy = x - .088, y - .008; r = np.hypot(cx, cy); an = np.arctan2(cy, cx); tri = np.min([np.abs(cx * math.cos(k) + cy * math.sin(k) - .0125) + 9 * (r > .0255) for k in np.arange(3) * 2.0944 + .52], 0); eye = np.abs(np.abs(cy) - .0068 * np.cos(np.clip(cx / .0135, -1, 1) * 1.5708)) + 9 * (np.abs(cx) > .0135)
    m = np.maximum.reduce([ln(r - .0335), ln(r - .0270), ln(tri), ln(eye), sst(.0040, .0026, r), ln(np.sin(an * 12) * r / 12, .0008) * (r > .0275) * (r < .033)]) * sst(.25, .5, up); wb = np.maximum.reduce([ln(x - .012), ln(x - .026), ln(x - .019 - .0045 * np.sign(np.sin(y * 420)) * np.abs(np.sin(y * 420)) ** .7)]); m = np.maximum(m, wb * (x > .004) * (x < .034))
    for f in ('Index', 'Middle', 'Ring', 'Pinky'):
        for i, o_ in ((1, .014), (2, .011)):
            if f'LeftHand{f}{i}' in PJ and f'LeftHand{f}{i + 1}' in PJ: c = PJ[f'LeftHand{f}{i}']; ax_ = unit(PJ[f'LeftHand{f}{i + 1}'] - c); t = (getP(H) - c) @ ax_; m = np.maximum(m, ln(t - o_) * (np.linalg.norm(getP(H) - c - t[:, None] * ax_, axis=1) < .014) * (x > .12))
    a = H.data.color_attributes.new('mk', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.stack([m, m, m, m], 1).astype(np.float32).ravel())
t_ = skin.node_tree; P_ = t_.nodes['Principled BSDF']; at_ = t_.nodes.new('ShaderNodeAttribute'); at_.attribute_name = 'mk'; mx_ = t_.nodes.new('ShaderNodeMix'); mx_.data_type = 'RGBA'; mx_.inputs[7].default_value = (.115, .035, .21, 1); t_.links.new(P_.inputs['Base Color'].links[0].from_socket, mx_.inputs[6]); t_.links.new(at_.outputs['Fac'], mx_.inputs[0]); t_.links.new(mx_.outputs[2], P_.inputs['Base Color']); sc_ = t_.nodes.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'; sc_.inputs[0].default_value = (.40, .10, 1.); t_.links.new(at_.outputs['Fac'], sc_.inputs['Scale']); t_.links.new(sc_.outputs[0], P_.inputs['Emission Color']); P_.inputs['Emission Strength'].default_value = .38
tips = np.array([(GUARD[b] @ np.append(anim.JOINT[b] + A(.022, 0, 0), 1))[:3] for b in ('LeftHandIndex3', 'LeftHandMiddle3', 'LeftHandRing3', 'LeftHandPinky2')] + [(GUARD['LeftHandThumb2'] @ np.append(anim.JOINT['LeftHandThumb2'] + A(.03, -.02, -.02), 1))[:3]])
G_, GH = hands(h, add, skin, off=0., cut=.06, keep=2300, amp=.7, name='手', darts=False, levels=3); P = getP(GH); dt = np.linalg.norm(P[:, None] - tips[None], axis=2).min(1); fx(GH, None, r=4, tint=.92 * sst(.040, .008, dt + noise(P, 60, 4) * .012)); tattoo(GH); gs = Surf(G_); du = unit(np.cross(d, A(0, 0, 1))); dv = np.cross(d, du)
for i, (s_, tl) in enumerate(((-.040, .25), (-.018, -.2), (.006, .15), (.030, -.28), (.055, .22))):
    q, n = oblique(gs, wr + d * s_, unit(du + d * tl), dv, 30, .0012 + .0008 * (i % 2), 3); lo, hi = strap('绷带', q, n, .026, .0022, linen, stitch=False, lo_step=.022); add(lo, hi, mirror=True, w=lambda P, E: lap(hw(P), E, 3, .5), dens=.9)
# ---------- 兜帽 ----------
HU, HV = 41, 15
def hood():
    G = np.zeros((HU, HV, 3))
    for j, v in enumerate(np.linspace(0, 1, HV)):
        pm = 2.62 + (math.pi - 2.62) * sst(.18, .42, v); ph = np.linspace(-pm, pm, HU)   # 前面敞口，后面两边在颈后合拢
        s = 1.04 - .04 * v if v < .30 else 1.028 * math.sqrt(max(1 - ((v - .30) / .70) ** 2, 0)) * .95 + .05; zc = 1.695 - .10 * sst(.35, 1, v); y = -.172 + .352 * v; pk = np.exp(-(ph / .55) ** 2)
        x = .128 * np.sin(ph) * s * (1 - .10 * pk); z = zc + (.192 * np.cos(ph)) * s + .020 * pk * (1 - v) * s; yy = y - .030 * np.cos(ph) * (1 - v) + .050 * sst(1.7, 2.6, np.abs(ph)) * (1 - v); G[:, j] = np.c_[x, yy, z]
    L = grid('兜帽', G, cuts=[HU // 2]); outward(L, (0, 0, 1.70)); H = subdiv(L, 2); P = Q0 = getP(H); pin = np.maximum(sst(-.150, -.172, P[:, 1]) * .8, sst(1.60, 1.55, P[:, 2])); drape(H, pin, [h.o], 26, .05, .5, bend=1.6, thick=.012); q = grid('参', np.stack(np.meshgrid(np.arange(HU), np.arange(HV), [0.], indexing='ij'), -1)[:, :, 0]); t = subdiv(q, 2, simple=True); ij = np.round(getP(t)[:, :2] * 4).astype(int); [bpy.data.objects.remove(x) for x in (q, t)]; P = getP(H); im, jm = ij.max(0); idx = np.zeros((im + 1, jm + 1), int); idx[ij[:, 0], ij[:, 1]] = np.arange(len(P))
    def sew(P):   # 颈后合缝、后脑小口收拢
        for j in range(int(jm * .40), jm + 1): P[[idx[0, j], idx[im, j]]] = P[[idx[0, j], idx[im, j]]].mean(0)
        P[idx[:, jm]] = P[idx[:, jm]].mean(0); return P
    v = ij[:, 1] / jm; f = (ij[:, 0] / im - .5) * 2; E = edges(H); setP(H, Q0); N0 = getN(H) * (1 if (getN(H)[idx[im // 2, jm // 3]] @ A(0, 0, 1)) > 0 else -1); w = np.sin(f * 21 + 2.2 * np.sin(v * 5 + 1) + 1.5 * np.sin(f * 5)) * .0045 * sst(.15, .45, v) * sst(1., .80, v) + noise(Q0, 9, 77) * .006
    B = Q0 + N0 * w[:, None]; k = sst(.22, .50, v)[:, None]; P = sew(P * (1 - k) + B * k)   # 后脑部分不用模拟结果（会塌成一个兜）
    setP(H, sew(lap(sew(lap(P, E, 3, .5)), E, 2, .4))); return L, H   # 后脑的小口收拢
Ho, HoH = memo('b_hood', hood); aH = fine(HoH, HU, HV, 2); HoF = subdiv(HoH, 1); hem(HoF, .010, .0014); give(fx(HoF, edge=.5), robe); fit_low(Ho, HoH); rim(Ho, .006, .02); HdW = lambda P, E: (lambda k: k[:, None] * np.eye(len(BN))[BN['Head']] + (1 - k)[:, None] * np.eye(len(BN))[BN['Spine2']])(sst(1.50, 1.66, P[:, 2])); add(Ho, [HoF], w=HdW, dens=1.15, ext=.005); sgn = 1 if (getN(Ho)[(HU // 2) * HV + 4] @ A(0, 0, 1)) > 0 else -1
for inn, vr, nl in ((False, (.012, .115), 2), (True, (.0, .090), 1)):   # 帽沿内外各一圈，正面看到的是内侧那圈
    lo, hi, m = embroider('帽沿绣边', aH, (.02, .98), vr, 'u', .0045, (HU - 1, nl), .052, c0=(0, 0, 1.68), inner=inn); add(lo, [give(fx(hi, r=3, tint=m), gold)], w=HdW, dens=1.35)
U, V_ = np.meshgrid(np.linspace(.09, .91, 23), np.linspace(.17, .45, 6), indexing='ij'); lin = samp2(aH, U, V_); lin = (lin - A(0, 0, 1.70)) * A(.90, 1, .90) + A(0, 0, 1.70); hsf_ = Surf(HoH); c_, n_, _ = hsf_.near(lin.reshape(-1, 3)); n_ = n_ * np.sign((n_ * (c_ - A(0, 0, 1.68))).sum(1))[:, None]; q_ = lin.reshape(-1, 3); lin = np.where((((q_ - c_) * n_).sum(1) > -.012)[:, None], c_ - n_ * .012, q_).reshape(lin.shape); ln = grid('兜帽衬', lin); lh = subdiv(ln, 2); give(fx(lh), black); add(ln, [lh], w=HdW, dens=.35)
a = np.linspace(-1.12, 1.12, 21); G = np.stack([np.stack([hd.at(a, np.full(21, e), .004) for e in np.linspace(.85, -.95, 11)], 1)])[0]; vd = grid('暗脸', G); vh = subdiv(vd, 2); P = getP(vh); setP(vh, P + getN(vh) * (noise(P, 22, 5) * .006)[:, None]); give(fx(vh), black); outward(vd, hd.c); outward(vh, hd.c); add(vd, [vh], w='Head', dens=.4)
for s in ('l', 'r'):   # 紫瞳：微微上挑的两点
    e = hd.eye[s]; sg_ = 1 if s == 'l' else -1; dr = unit(A(sg_ * .16, -1, 0)); p = hd.at(sg_ * .33, .02, .010); M = basis(p, dr, (1, 0, sg_ * .30)); f = lambda k, r_: lathe('瞳', [(.0125 * x, .0045 * (1 - x * x)) for x in np.linspace(1, 0, r_)], k, None); lo, hi = f(12, 3), f(40, 10)
    P2 = None
    for o in (lo, hi): P = getP(o); r = np.hypot(P[:, 0], P[:, 1]) / .0125; P2 = np.clip(1.15 * np.exp(-(r / .55) ** 2) + .10, 0, 1); setP(o, (P * A(1.15, .62, 1)) @ M[:3, :3].T + M[:3, 3])
    outward(lo, hd.c); outward(hi, hd.c); add(lo, [give(fx(hi, tint=P2), glow)], w='Head', dens=1.5)
rr = np.random.default_rng(4)
for i in range(6):   # 兜帽下垂出的触须
    x = -.045 + .018 * i; p0 = hd.at(x * 9, -.62, -.006); q = [p0, p0 + A(x * .1, -.022, -.030), p0 + A(x * .4 + rr.uniform(-.01, .01), -.030, -.070), p0 + A(x * .7 + rr.uniform(-.018, .018), -.024 - rr.uniform(0, .02), -.105 - rr.uniform(0, .035))]; lo = pipe('触须', spline(q, 7), .0095, 5, taper=np.linspace(1, .22, 7), caps=True); n_ = 80; hp = spline(q, n_); hi = pipe('触须高', hp, .0095, 20, taper=np.linspace(1, .22, n_) * (1 + .05 * np.sin(np.arange(n_) * 1.3)), caps=True); add(lo, [give(fx(hi), tend)], w='Head', dens=.9)
tick('兜帽')
# ---------- 肩披与领巾 ----------
CU, CV = 60, 13; C, CH = memo('b_cp', cape, csurf, [H], length=.30, a_open=.10, neck=(.088, .104, 1.555), nu=CU, nv=CV, full=.985, slope=-.05, frames=46, bend=1.8, folds=6, amp=.005, front=.10, back=.15); setP(CH, lap(getP(CH), edges(CH), 8, .6)); aC = fine(CH, CU, CV, 2); CF = subdiv(CH, 1); hem(CF, .010, .0012); give(fx(CF, edge=.5), mantle); fit_low(C, CH); CW = near_w(h, it=16); rim(C, .005, .016); add(C, [CF], w=CW, ext=.005); lo, hi, m = embroider('肩披绣边', aC, (0, 1), (.80, .955), 'u', .0045, (CU - 1, 2), .056, c0=(0, .04, 1.25))
add(lo, [give(fx(hi, r=3, tint=m), gold)], w=CW, dens=1.25)
def cowl(n, m, hi=False):   # 颈间堆叠的布圈
    a = np.linspace(0, 2 * np.pi, n, endpoint=False) - math.pi / 2; b = np.linspace(0, 2 * np.pi, m, endpoint=False); G = np.zeros((n, m, 3)); D = np.c_[np.cos(a), np.sin(a), 0 * a]; c = A(0, .035, 1.545) + D * A(.098, .108, 0); c[:, 2] += .016 * np.sin(a) + .004 * np.sin(3 * a)
    for j, t in enumerate(b): r = np.stack([.030 * math.cos(t) + 0 * a, .046 * math.sin(t) + 0 * a]); G[:, j] = c + D * r[0][:, None] + A(0, 0, 1) * r[1][:, None]
    return G
cw = grid('领巾', cowl(28, 9), cu=True, cv=True, cuts=[14]); outward(cw, (0, .035, 1.545)) if False else None; ch = grid('领巾高', cowl(280, 90), cu=True, cv=True); P = getP(ch).reshape(280, 90, 3); N = getN(ch).reshape(280, 90, 3); ia, ib = np.meshgrid(np.linspace(0, 2 * np.pi, 280, endpoint=False), np.linspace(0, 2 * np.pi, 90, endpoint=False), indexing='ij'); f = .0065 * np.sin(ib * 4 + 1.6 * np.sin(ia * 2) + 2 * np.sin(ia * 3 + 1)) + .003 * np.sin(ib * 9 + 3 * np.sin(ia * 4)); sN = 1 if ((getP(ch) - A(0, .035, 1.545)) * getN(ch) * A(1, 1, 0)).reshape(280, 90, 3)[:, 0].sum() > 0 else -1; setP(ch, (P + N * sN * f[..., None]).reshape(-1, 3))
if sN < 0: cw.data.flip_normals(); ch.data.flip_normals()
give(fx(ch), mantle); add(cw, [ch], ext=.013, w=lambda P, E: np.repeat((.65 * np.eye(len(BN))[BN['Spine2']] + .35 * np.eye(len(BN))[BN['Neck']])[None], len(P), 0)); tick('肩披')
# ---------- 圣带、腰带、锁链 ----------
fr = Surf(H, SH, CH)
for sg_ in (1, -1):
    lo0 = panel(fr, lambda k: tuple(sorted((sg_ * (.052 - .010 * math.sin(k * 3.1) + .010 * k), sg_ * (.104 - .010 * math.sin(k * 3.1) + .018 * k)))), (1.36, .62), 5, 27, .009, ease=14); G = getP(lo0).reshape(5, 27, 3); bpy.data.objects.remove(lo0); lo, hi, m = embroider('圣带', G, (0, 1), (0, 1), 'v', .001, (26, 2), .064, c0=(0, .5, 1.))
    TW = lambda P, E: (lambda k: SW(P, E) * (1 - k) + lap(hw(P), E, 6, .5) * k)(sst(1.0, 1.12, P[:, 2])[:, None]); add(lo, [give(fx(hi, r=3, tint=m, edge=.4), gold)], w=TW, dens=1.2)
alls = Surf(H, SH, *[p.highs[0] for p in pcs if '圣带' in p.low.name]); q, n = oblique(alls, (0, .02, 1.085), (0, -1, 0), (1, 0, 0), 90, .007, 6); bw = lambda P, E: lap(hw(P), E, 6, .5); lo, hi = strap('腰带', q, n, .050, .005, belt, thread=linen, lo_step=.032); add(lo, hi, w=bw); lo, hi = buckle(q[0] + n[0] * .006, n[0], (1, 0, 0), .058, .066, .0048, brass); add(lo, hi, w=rigid(h, q[0]), dens=1.3); al3 = Surf(H, SH, *[p.highs[0] for p in pcs if '腰带' in p.low.name or '圣带' in p.low.name])
for z, tl, tw in ((1.050, -.10, .06), (1.030, -.24, -.12)):
    q, n = oblique(al3, (0, .02, z), (tw, -1, tl), (1, 0, tw), 120, .006, 5); lo, hi = chain(np.concatenate([q, q[:1]]), w=.0145, l=.027, r=.0036); core = pipe('芯', np.concatenate([q, q[:1]]), .0042, 6); add(lo, [give(fx(hi, r=2), iron), give(fx(core), black)], w=lambda P, E: lap(SW(P, E), E, 6, .5), dens=1.25)
def hang(p, n, l, sway=(0, 0, 0)): return [p + n * .012, p + n * .016 + A(0, 0, -l * .4) + A(*sway) * .4, p + n * .010 + A(0, 0, -l) + A(*sway)]
bp, bD = ring(al3, .93, 1, .030, -math.pi / 2 + .98, 0); bn = unit(bD[0] + A(0, 0, .06)); rw = lambda p: rigid(h, p, SW)
for dx in (-.030, .030): x_ = np.cross(A(0, 0, 1), bn); q = spline([bp[0] + x_ * dx * 1.3 + A(0, 0, .115), bp[0] + x_ * dx * 1.1 + bn * .012 + A(0, 0, .09), bp[0] + x_ * dx + A(0, 0, .062)], 20); lo, hi = chain(q, w=.011, l=.020, r=.0026, real=True); add(lo, [give(fx(hi, r=2), iron)], w=rw(bp[0]), dens=1.1)
# 小书
Bk, M = box(bp[0], bn, np.cross(A(0, 0, 1), bn), .096, .130, .036, '书', .12, 2); X = lambda q: np.asarray(q, float) @ M[:3, :3].T + M[:3, 3]; hs = []
for zz in (-1, 1): c, _ = box(X((0, 0, zz * .0155)), bn, M[:3, 0], .097, .131, .005, '封', .45, 3); c = subdiv(c, 2); P = getP(c); q = (P - M[:3, 3]) @ M[:3, :3]; r = np.hypot(q[:, 0], q[:, 1]); hs.append(give(fx(c, edge=0), leather))
pg, _ = box(X((.003, 0, 0)), bn, M[:3, 0], .088, .122, .028, '页', .06, 1); pg = subdiv(pg, 4, simple=True); P = getP(pg); q = (P - M[:3, 3]) @ M[:3, :3]; setP(pg, P + getN(pg) * (.0008 * np.sin(q[:, 2] * 2600))[:, None]); hs.append(give(fx(pg), page)); sp = pipe('脊', spline(X([(-.046, -.064, 0), (-.049, 0, 0), (-.046, .064, 0)]), 60), .0175, 24, taper=1 + .10 * sum(np.exp(-((np.arange(60) - c) / 1.6) ** 2) for c in (10, 24, 36, 50))); hs.append(give(fx(sp), leather))
for sx in (-1, 1):
    for sy in (-1, 1): c, _ = box(X((sx * .040, sy * .057, .0165)), bn, M[:3, 0], .020, .020, .0062, '角', .3, 3); hs.append(give(fx(subdiv(c, 1), edge=0), brass))
t = np.linspace(0, 2 * np.pi, 64, endpoint=False); hs.append(give(fx(pipe('徽', X(np.c_[np.cos(t) * .026, np.sin(t) * .034, np.full(64, .0185)]), .0026, 10, True)), brass)); hs.append(give(fx(pipe('徽', X(np.c_[np.cos(t) * .019, np.sin(t) * .0095, np.full(64, .0185)]), .0018, 10, True)), brass)); hs.append(give(fx(rivets(X([(0, 0, .0175)]), [bn], .0065, .7, 24)), brass)); add(Bk, hs, w=rw(bp[0]), dens=1.7, ext=.016)
q = np.array(X([(-.050, .030, .021), (.051, .030, .021), (.051, .030, -.021)])); lo, hi = strap('书带', spline(X([(-.049, .034, .019), (0, .034, .0215), (.049, .034, .019)]), 16), np.repeat(bn[None], 16, 0), .013, .002, belt, closed=False, stitch=False); add(lo, hi, w=rw(bp[0]))
# 羊皮纸条
for i, (ang, z, w_, l_) in enumerate(((-.62, 1.035, .050, .20), (-.86, 1.03, .042, .27), (-1.12, 1.03, .052, .17), (2.55, 1.035, .050, .22), (1.75, 1.03, .044, .25))):
    p, D = ring(al3, z, 1, .012, -math.pi / 2 + ang, 0); p1, _ = ring(al3, z - l_ * .6, 1, .012, -math.pi / 2 + ang, 0); dn = unit(p1[0] - p[0]); dn = unit(dn + A(.10 * math.sin(i * 2.3), .05 * math.cos(i * 1.9), 0)); lo, hi = paper(p[0], dn, D[0], w_, l_, parch, seed=i, curl=.12); PW = lambda P, E: lap(SW(P, E), E, 3, .5); add(lo, hi, w=PW, dens=1.35); sp_ = p[0] + D[0] * .006 + dn * .018; b1 = lathe('火漆', [(.0135, -.002), (.0145, .002), (.010, .0045), (0, .004)], 9, basis(sp_, D[0])); bh_ = lathe('火漆高', [(.0135, -.002), (.0148, .0015), (.0135, .0042), (.0105, .0040), (.0095, .0028), (.004, .0028), (.003, .0042), (0, .0044)], 40, basis(sp_, D[0])); P = getP(bh_); setP(bh_, P + unit(P - sp_) * (noise(P, 90, i) * .0025)[:, None]); add(b1, [give(fx(bh_), wax)], w=rw(sp_), dens=1.3)
for sg_, k in ((1, 0), (-1, 1)):   # 胸前护符
    p, n = Surf(CH, H).cast([(sg_ * .078, -.6, 1.335)], (0, 1, 0)); lo, hi = paper(p[0] + A(0, -.010, 0), A(sg_ * .10, -.10, -1), (0, -1, .1), .040, .13, parch, seed=20 + k, curl=.10); add(lo, hi, w=rigid(h, p[0]), dens=1.35)
tick('挂件'); print('部件', len(pcs), '低模三角形', sum(tris(p.low) * (2 if p.mirror else 1) for p in pcs), '高模', sum(tris(x) for p in pcs for x in p.highs))
if MODE == 'draft':
    ob = mirror_show(pcs)
    for i, (a, tg, ds) in enumerate(((20, (0, 0, .95), 3.5), (195, (0, 0, .95), 3.5), (12, (0, -.05, 1.62), 1.1), (40, (0, -.05, .98), 1.6))): shot(f'w{i}.png', ob, tg, ds, a, .1, (760, 1000), 14)
else: assemble('binder', pcs, h, f'{WORK}/hd/char_binder', 2048 if MODE == 'full' else 1024, 6 if MODE == 'full' else 2, sheen=.7, shade_black=True); tick('完成')
