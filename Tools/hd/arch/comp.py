"""图版合成：高模的高度 + CC0 扫描素材 → 颜色、法线、遮蔽/粗糙/金属（镂空图版另有透明和自发光）。
用法：blender -b -P comp.py -- <工作目录> [图版,图版…]；高模渲染结果缓存在 tmp/，加 re 重新渲染"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from sheets2 import *
W = sys.argv[sys.argv.index('--') + 1:]; ROOTW = W[0]; which = [w for w in (W[1] if len(W) > 1 else 'stone,wm,panel,cut,street,soft').split(',')]; RE = 're' in W; DL = os.path.join(ROOTW, 'dl'); TMP = os.path.join(ROOTW, 'tmp'); OUT = os.path.join(ROOTW, 'hd', 'arch'); os.makedirs(OUT, exist_ok=True)
FX = np.fft.rfftfreq(N)[None, :]; FY = np.fft.fftfreq(N)[:, None]; F2 = (FX ** 2 + FY ** 2).astype(np.float32)
blur = lambda a, s: np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * np.pi ** 2 * s * s * F2), s=(N, N)).astype(np.float32)
from functools import lru_cache
@lru_cache(12)
def noise(sx, sy, seed): r = np.random.default_rng(seed).standard_normal((N, N)).astype(np.float32); a = np.fft.irfft2(np.fft.rfft2(r) * np.exp(-2 * np.pi ** 2 * ((sx * FX) ** 2 + (sy * FY) ** 2)), s=(N, N)); return (a / a.std()).astype(np.float32)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
mix = lambda a, b, t: a + (b - a) * (t[..., None] if np.ndim(t) == 2 and np.ndim(b) != 2 else t)
_t = {}
def tex(id, k, rep=1, rot=False, off=(0, 0)):   # 平铺 rep 次的素材
    key = (id, k, rep, rot, off)
    if key not in _t:
        a = load_image(os.path.join(DL, id, k + '.jpg'), N if rep == 1 else N // rep)[..., :3]; a = np.tile(a, (rep, rep, 1)) if rep > 1 else a; a = a.transpose(1, 0, 2) if rot else a; a = np.roll(a, off, (0, 1)); _t[key] = lin(a).astype(np.float32) if k == 'c' else a[..., 0].astype(np.float32)
    return _t[key]
def lum(c): l = c @ np.array([.3, .59, .11], np.float32); return l / l.mean()
V = lambda *c: np.array(c, np.float32)
PAINT = {CRM: V(.27, .245, .19), GRN: V(.045, .076, .058), OXB: V(.125, .042, .033), NVY: V(.045, .063, .088), OCH: V(.26, .165, .07), BLU: V(.1, .14, .155), RED: V(.17, .035, .025), CCA: V(.036, .06, .062), CCB: V(.1, .03, .028)}
VERT = {CRMV: CRM, GRNV: GRN, OXBV: OXB, NVYV: NVY, BLUV: BLU, OCHV: OCH}
def compose(name):
    f = os.path.join(TMP, name + '.npz'); s = globals()[{'panel': 'panel_'}.get(name, name)]()
    if RE or not os.path.exists(f): H, I = s.render(TMP); np.savez(f, H=H, I=I)
    d = np.load(f); H, I = d['H'], d['I']; del s.v, s.f; json.dump(s.rect, open(os.path.join(TMP, name + '.json'), 'w')); A = (I > 0).astype(np.float32); px = S / N
    # 空白处用最近的材质填满，避免远处串色
    for k in (1, 2, 4, 8, 12, 12, 12):
        for ax, dr in ((0, k), (0, -k), (1, k), (1, -k)): J = np.roll(I, dr, ax); q = (I == 0) & (J > 0); I = np.where(q, J, I)
    I[I == 0] = SOOT; H = blur(H, .55); C = np.zeros((N, N, 3), np.float32); R = np.full((N, N), .8, np.float32); M = np.zeros((N, N), np.float32); D = np.zeros((N, N), np.float32); E = np.zeros((N, N, 3), np.float32); has = lambda *i: np.isin(I, i)
    cv = (H - blur(H, 3)) / (3 * px); cw = (H - blur(H, 9)) / (9 * px); n1, n2, n3 = noise(5, 5, 1), noise(40, 40, 2), noise(1.6, 1.6, 3); streak = noise(3, 90, 4); streakL = noise(9, 260, 5)
    oc = sum(np.clip((blur(H, g) - H) / (g * px), 0, 1.5) * w for g, w in ((2.5, .55), (7, .8), (20, .8), (55, .5))); ao = np.exp(-1.35 * oc).astype(np.float32); edge = ss(.05, .2, cv + n1 * .035); crev = ss(.06, .3, -cv + n1 * .03)
    def put(m, c, r, me=0., dz=0.):
        nonlocal C, R, M, D
        C = np.where(m[..., None], c, C); R = np.where(m, r, R); M = np.where(m, me, M); D = np.where(m, dz, D)
    # ---- 石 ----
    m = has(ST, STR, STL)
    if has(STD, STDV).any(): h = tex('sandstone_cracks', 'h', 2); L = lum(tex('sandstone_cracks', 'c', 2)); put(has(STD, STDV), mix(V(.075, .072, .085) * (L * (1 + .12 * n2))[..., None], V(.2, .19, .21), edge * .5) * (1 - .5 * crev)[..., None], np.clip(.5 + .1 * n1, .25, .8), 0, h * .006 + n1 * .0005)
    if m.any():
        t = tex('sandstone_cracks', 'c', 2); h = tex('sandstone_cracks', 'h', 2); L = lum(t) * .75 + lum(tex('concrete_wall_008', 'c', 1)) * .25; blk = noise(230, 30, 8); c = V(.16, .146, .121) * L[..., None] ** 1.5 * (1 + .1 * n2 + .07 * blk)[..., None]; c = mix(c, c * V(.92, 1.0, .96), ss(.2, 1.5, n2)); soot = ss(.2, 1.9, streak * .45 + n2 * .75 + noise(12, 14, 14) * .35 + streakL * .3); c = np.where(has(STL)[..., None], c * 3.0, c); c = c * (1 - .45 * soot)[..., None]
        c = mix(c, V(.05, .062, .034) * (.7 + .5 * L)[..., None], ss(1.0, 2.4, n2 * .6 + noise(18, 18, 9) * .5 + noise(5, 5, 10) * .5 + crev * 1.2) * .6); c = mix(c, c * 1.4 + .015, edge * .6); c = mix(c, V(.035, .034, .03), crev * .55); chip = ss(1.25, 1.7, noise(7, 7, 12) * .6 + noise(16, 16, 13) * .6 + edge * .75) * edge; put(m, c, np.clip(.74 - .16 * soot + .08 * n1 * .3, .4, .95), 0, h * .007 - chip * .006 + n3 * .00035)
    m = has(BRK)
    if m.any(): t = tex('castle_brick_02_red', 'c', 4); L = lum(blur3(t, 2)); hue = noise(16, 6, 21); c = np.where(hue[..., None] > .5, V(.125, .074, .056), np.where(hue[..., None] < -.7, V(.07, .053, .047), V(.1, .064, .051))) * np.clip(L, .5, 1.6)[..., None]; c = c * (1 - .55 * ss(.2, 1.8, streak + n2 * .5))[..., None]; put(m, mix(c, c * 1.35 + .01, edge * .4), .82, 0, n1 * .0012 + n3 * .0006)
    m = has(MOR); put(m, V(.135, .125, .105) * (1 + .15 * n1)[..., None], .92, 0, n3 * .001)
    m = has(SLA)
    if m.any(): L = lum(tex('concrete_wall_008', 'c', 1)) * .4 + lum(tex('sandstone_cracks', 'c', 2)) * .6; t = noise(22, 30, 23); c = V(.066, .071, .08) * (.75 + .3 * L + .16 * t)[..., None]; c = mix(c, V(.11, .095, .08), ss(1.1, 1.6, t) * .6); c = mix(c, V(.09, .11, .05), ss(1.2, 2.2, n2 + n1 * .5) * .5); put(m, mix(c, c * 1.35, edge * .25), np.clip(.5 + .05 * n1, .3, .8), 0, noise(26, 2.2, 24) * .0004 + n1 * .0006)
    m = has(CLA)
    if m.any(): L = lum(tex('sandstone_cracks', 'c', 2)); c = V(.135, .083, .058) * (L * (1 + .12 * n2))[..., None]; c = c * (1 - .6 * ss(-.2, 1.7, streak * .6 + n2 * .6))[..., None]; put(m, mix(c, c * 1.4 + .01, edge * .5), .78, 0, n1 * .0008)
    m = has(LEAD, ZNC); put(m, mix(V(.1, .104, .108) * (1 + .12 * n1 + .1 * n2)[..., None], V(.2, .2, .195), ss(.4, 1.6, streak) * .35), np.clip(.55 + .06 * n1, .3, .8), .35, n2 * .0012 + n1 * .0004)
    m = has(SOOT); put(m, V(.022, .02, .019) * (1 + .2 * n1)[..., None], .9)
    # ---- 木、漆 ----
    if has(*PAINT, *VERT, BAR, BARV, TAR, CCA, CCB).any():
        for v in (False, True):
            gr0 = noise(*((3, 50) if v else (50, 3)), 33)
            t = tex('wood_peeling_paint_weathered', 'c', 2, v); q = to_srgb(t); chip = ss(-.03, .06, q[..., 2] - q[..., 0]); chip = np.maximum(chip, 1 - ss(.75, 1.6, n2 + n1 * .5 + gr0 * .35)); g = tex('weathered_brown_planks', 'c', 1, v); gl = lum(g); gz = tex('wood_peeling_paint_weathered', 'h', 2, v); gr = noise(*((1.1, 70) if v else (70, 1.1)), 31); bare = V(.155, .125, .098) * (np.clip(.45 + .55 * lum(t), .4, 1.6) * (1 + .13 * gr + .12 * n2))[..., None]; bare = mix(bare, V(.2, .19, .175) * (1 + .14 * gr)[..., None], ss(-.3, 1.3, n2) * .55)
            bare = bare * (1 - .45 * ss(.3, 1.8, streak if v else n2 + n1 * .3))[..., None]
            m = has(BARV if v else BAR); put(m, mix(mix(bare, bare * 1.35, edge * .5), V(.03, .026, .022), crev * .6), np.clip(.78 + .05 * gr, .5, 1), 0, gr * .0009 + (gz - .5) * .003)
            if not v: m = has(TAR); k = chip * .8; put(m, mix(bare * .8, V(.05, .046, .043) * (1 + .12 * gr)[..., None], k), .7 - .15 * k, 0, gr * .0006 + (gz - .5) * .002)
            for i, col in PAINT.items():
                m = has(*([a for a, b in VERT.items() if b == i] if v else [i])) if v is False or i in VERT.values() else has(-1)
                if not m.any(): continue
                chip_ = np.maximum(chip, ss(-.6, .2, n1 + n2 * .6 + 1.1)) if i in (CCA, CCB) else chip; k = chip_ * (1 - edge * ss(-.4, .9, n1 + n2 * .5) * .9); k = np.clip(k, 0, 1); rub = 1 + .1 * n2 + .05 * gr + .05 * n1; c = mix(bare * 1.1, col * rub[..., None] + .004, k); dirt = np.clip(ss(.4, 2, (streak if v else n1) * .6 + n2 * .6) * .38 + crev * .6, 0, .75); c = mix(c, V(.03, .027, .022), dirt); put(m, c, np.clip(.8 - (.5 if i in (CCA, CCB) else .34) * k + .07 * n1 + dirt * .2, .24, .95), 0, k * .0009 + gr * .0004 + (gz - .5) * .0016)
    if has(OAK, OAKV).any():   # 打蜡的深色橡木
        for v in (False, True):
            t = tex('wood_table_worn', 'c', 2, v); gr = noise(*((1.1, 60) if v else (60, 1.1)), 35); L = lum(t); c0 = V(.105, .058, .032) * (np.clip(L, .4, 1.8) * (1 + .12 * gr + .1 * n2))[..., None]; c0 = mix(c0, c0 * 1.8 + .01, edge * .55); put(has(OAKV if v else OAK), mix(c0, V(.022, .016, .012), crev * .7), np.clip(.42 + .07 * n2 + .06 * gr - .06 * edge, .25, .8), 0, gr * .0005)
    if name in ('soft', 'street'):
        lt = tex('hessian_230', 'c', 8); hh = tex('hessian_230', 'h', 8); L = np.clip(lum(lt), .3, 1.6); put(has(BUR), V(.25, .195, .125) * (L * (1 + .13 * n2))[..., None] * (1 - .5 * ss(.3, 1.9, n2 + n1 * .3))[..., None] * (1 - .45 * crev)[..., None], .92, 0, (hh - .5) * .0022 + noise(26, 16, 81) * .0035)
        wv = (tex('rough_linen', 'h', 4) - .5) * .001; fold = noise(60, 14, 82) * .5 + noise(18, 34, 83) * .5; LL = lum(tex('rough_linen', 'c', 4)); put(has(TRP), mix(V(.105, .112, .075) * (LL * (1 + .1 * n2 + .12 * fold))[..., None], V(.2, .185, .14), ss(.6, 1.6, fold + n1 * .2) * .4) * (1 - .45 * ss(.5, 2, n2 + streak * .3))[..., None], np.clip(.6 + .1 * n2, .4, .85), 0, fold * .006 + wv)
        for i, a in ((CNB, V(.075, .115, .16)), (CNG, V(.1, .12, .06))): u = (np.arange(N) / N * 16) % 1; st = np.broadcast_to((u < .5)[None, :], (N, N)); put(has(i), np.where(st[..., None], V(.33, .3, .23), a) * (LL * (1 + .1 * n2))[..., None] * (1 - .5 * ss(.2, 1.8, streak * .5 + n2))[..., None], .9, 0, wv + noise(30, 90, 71) * .003)
        put(has(WIC), mix(V(.22, .15, .08) * (1 + .16 * noise(20, 3, 84) + .12 * n2)[..., None], V(.03, .02, .012), crev * .8), .75, 0, n3 * .0004); put(has(HAY), V(.27, .21, .095) * (1 + .2 * n1 + .15 * n2)[..., None] * (1 - .6 * crev)[..., None], .9)
        put(has(LEA), mix(V(.085, .045, .028) * (lum(tex('fabric_leather_02', 'c', 4)) * (1 + .15 * n2))[..., None], V(.2, .12, .07), edge * .5) * (1 - .5 * crev)[..., None], np.clip(.46 + .1 * n1, .3, .7), 0, (tex('fabric_leather_02', 'h', 4) - .5) * .002)
        if has(BRKB).any(): t = tex('bark_brown_02', 'c', 4, True, (0, 0)); h = tex('bark_brown_02', 'h', 4, True, (0, 0)); g = lum(t); c0 = t * .75 * .6 + V(.12, .1, .08) * g[..., None] * .5; put(has(BRKB), c0 * (.55 + .7 * h)[..., None], np.clip(.86 - .1 * h, .5, 1), 0, (h - .5) * .05)
        put(has(FSH), mix(V(.24, .25, .245) * (1 + .18 * n1)[..., None], V(.07, .09, .1), ss(-.4, .9, n1 + n2 * .4) * .6) * (1 - .6 * crev)[..., None], .3, .15, n3 * .0004); hue = noise(16, 16, 85); put(has(VEG), np.where(hue[..., None] > .2, V(.2, .05, .025), np.where(hue[..., None] < -.6, V(.11, .13, .035), V(.2, .1, .035))) * (1 + .12 * n1)[..., None] * (1 - .6 * crev)[..., None], .42, 0, n1 * .0003)
        put(has(RUN), V(.12, .09, .16), .5); E = np.where(has(RUN)[..., None], V(.42, .2, 1.0) * (.55 + .3 * ss(-1, 1, n2))[..., None], E); put(has(FIR), V(.1, .04, .02), .7); E = np.where(has(FIR)[..., None], V(1, .26, .04) * (.7 + .2 * n1)[..., None], E)
        if name == 'street':   # 单件里也用到的墨迹、陶、纸
            put(has(INK), V(.05, .042, .036) * (1 + .1 * n1)[..., None], .85)
    # ---- 金属 ----
    if has(IRN, COP, RIP, BRS, RST, PLT).any():
        rc = tex('rust_coarse_01', 'c', 2); rl = lum(rc); rust = V(.17, .068, .028) * np.clip(rl, .4, 1.8)[..., None] * (1 + .12 * n1)[..., None]; mk = noise(12, 12, 41) * .6 + noise(4, 4, 42) * .4 + n2 * .5
        rr = ss(.35, 1.15, mk + crev * .8 + ss(.2, 1.4, noise(4, 60, 43)) * .4); m = has(IRN); c = mix(V(.062, .062, .064) * (1 + .15 * n1)[..., None], V(.24, .235, .225), edge * .55); put(m, mix(c, rust * .8, rr * .85), .46 + .32 * rr - .08 * edge, .62 * (1 - rr), rr * n3 * .0006 + n1 * .0004)
        m = has(PLT); c = mix(V(.1, .1, .1) * (1 + .15 * n1)[..., None], V(.3, .29, .27), edge * .5); put(m, mix(c, rust, ss(.1, 1.1, mk + crev) * .9), .5 + .3 * ss(.1, 1.1, mk), .7 * (1 - ss(.1, 1.1, mk)), n1 * .0006)
        r2 = ss(-.6, .5, mk + crev); m = has(RIP); put(m, mix(mix(V(.13, .105, .085), V(.28, .26, .24), edge * .5), rust * .9, r2 * .8), .55 + .25 * r2, .55 * (1 - r2 * .8), n1 * .0005 + n3 * r2 * .0005)
        m = has(RST); put(m, mix(rust, V(.09, .05, .035), ss(0, 1.2, n2 + n1 * .4) * .7), .84, .12, n3 * .0009 + n1 * .0006)
        ver = ss(.25, 1.3, mk * .8 + crev * 1.1 + ss(.3, 1.8, streak) * .6); m = has(COP); c = mix(V(.30, .145, .085) * (1 + .12 * n2 + .05 * n1)[..., None], V(.085, .05, .036), ss(-.7, 1.0, n2 - n1 * .2 + streak * .4) * .8); c = mix(c, V(.55, .31, .2), edge * .5); put(m, mix(c, V(.095, .185, .155) * (1 + .15 * n1)[..., None], ver * .8), .34 + .4 * ver, .95 * (1 - ver * .9), n1 * .0004 + n2 * .0008)
        m = has(BRS); c = mix(V(.42, .29, .12) * (1 + .1 * n1)[..., None], V(.12, .075, .035), ss(-.3, 1.0, n2 + n1 * .5) * .75); c = mix(c, V(.75, .56, .27), edge * .65); put(m, mix(c, V(.12, .22, .17), ss(.7, 1.6, mk + crev) * .6), .36 + .16 * ss(-.3, 1.2, n2 + n1), .92, n1 * .0003)
    m = has(ROP); put(m, V(.27, .2, .115) * (1 + .15 * n3 + .1 * n2)[..., None] * (1 - .5 * crev)[..., None], .9, 0, n3 * .001); m = has(GLD); put(m, V(.03, .036, .04) * (1 + .3 * ss(0, 2, n2))[..., None], np.clip(.14 + .1 * ss(.2, 1.6, n2 + n1 * .4), .1, .6), .0, n2 * .0006)
    m = has(CAN)
    if m.any(): u = (np.arange(N) / N * 16) % 1 if name == 'wm' else (np.arange(N) - 1690) / 340 * 3 % 1; st = np.broadcast_to((u < .5)[None, :], (N, N)); L = lum(tex('rough_linen', 'c', 4)); c = np.where(st[..., None], V(.36, .32, .24), V(.2, .055, .045)) * (L * (1 + .1 * n2))[..., None]; put(m, c * (1 - .5 * ss(.2, 1.8, streak + n2))[..., None], .88, 0, (tex('rough_linen', 'h', 4) - .5) * .002 + noise(30, 90, 71) * .003)
    # ---- 布、纸、植物、发光 ----
    if name == 'cut':
        L = lum(tex('rough_linen', 'c', 4)); fold = noise(16, 110, 61); wv = (tex('rough_linen', 'h', 4) - .5) * .0015
        for i, col in ((LIN, V(.38, .355, .3)), (CRT, V(.2, .1, .075)), (LAC, V(.36, .34, .29))): m = has(i); put(m, col * (L * (1 + .1 * n2))[..., None] * (1 - .35 * ss(.3, 2, n2 + streak * .4))[..., None] * (.8 + .2 * ss(-1.5, 1, fold))[..., None], .9, 0, fold * .005 + wv)
        for i, col in ((PAP, V(.4, .34, .22)), (PAPB, V(.34, .3, .24)), (INK, V(.06, .05, .045))): m = has(i); c = col * (1 + .07 * n2 + .05 * n1)[..., None]; put(m, mix(c, V(.15, .105, .06), ss(.4, 2, n2 + streak * .7) * .65), .82, 0, noise(14, 14, 62) * .0009)
        vein = noise(3, 3, 63)
        for i, col in ((LF1, V(.05, .092, .036)), (LF2, V(.105, .115, .04))): m = has(i); k = noise(8, 8, 64); c = col * (1 + .22 * k + .1 * vein)[..., None]; c = mix(c, V(.13, .062, .025), ss(1.3, 2, k + n2 * .5) * .8); put(m, mix(c, c * 1.5, edge * .5), .48 + .08 * n1 * .5, 0, vein * .0006)
        m = has(STM); put(m, V(.1, .075, .05) * (1 + .2 * n1)[..., None], .85); m = has(MOS); put(m, V(.045, .06, .022) * (1 + .3 * n1 * .5 + .15 * n2)[..., None] * (.5 + .7 * ao)[..., None], .95, 0, n3 * .003); m = has(NET); put(m, V(.15, .135, .1) * (1 + .2 * n1)[..., None], .9)
        m = has(SIL); put(m, V(.012, .009, .008), .9)
        # 亮窗帘：背后有灯，褶皱处厚而暗
        th = .5 + .5 * np.clip((H - blur(H, 14)) / .012, -1, 1); y = (np.arange(N) - 516)[:, None] / 494; hot = .55 + .45 * np.exp(-((y - .45) / .4) ** 2); m = has(CRTL); put(m, V(.26, .17, .1), .9, 0, wv); E = np.where(m[..., None], V(.62, .25, .075) * ((.16 + .5 * (1 - th)) * hot * (.8 + .2 * L))[..., None], E)
        m = has(PANL); y = (np.arange(N) - 850)[:, None] / 300; x = (np.arange(N) - 4)[None, :] / 240; g = np.exp(-((x - .55) ** 2 + (y - .42) ** 2) * 2.6); put(m, V(.1, .06, .03), .3); E = np.where(m[..., None], V(1, .5, .16) * (.95 * g * (1 - .3 * ss(.3, 1.8, n2 + n1 * .3)))[..., None], E); m = has(PAN); put(m, V(.03, .036, .042) * (1 + .3 * n2)[..., None], np.clip(.15 + .08 * n2, .08, .5), 0, n2 * .0005)
        m = has(FLM); y = (np.arange(N) - 850)[:, None] / 136; x = np.where(np.arange(N) < 588, (np.arange(N) - 540) / 80, (np.arange(N) - 638) / 96)[None, :]; g = np.exp(-(x / .2) ** 2 - ((y - .42) / .26) ** 2) * 1.5 + .42; put(m, V(.3, .2, .1), .4); E = np.where(m[..., None], np.clip(V(1, .62, .24) * (g * (1 - .3 * ss(0, 2, n1 + n2)))[..., None], 0, 1), E)
        E *= .55 + .45 * ao[..., None]
    # 每块砖、石、瓦各有深浅
    if name == 'stone':
        for k, nc, rh, off, amp in (('slate', 16, .22, .5, .19), ('brick', 17, .075, 0, .3), ('ash', 5, .28, 0, .13), ('rough', 8, .44, 0, .12), ('ridge', 12, .3, 0, .2)):
            r = s.rect[k]; a, b = round(r[1] * N), round(r[3] * N); rows = ((np.arange(a, b) + .5) / N * S - r[1] * S) // rh; par = (rows + (k == 'slate')) % 2; cols = np.floor(np.arange(N)[None, :] / N * nc + off - par[:, None] * .5).astype(int) % nc; T = np.random.default_rng(nc).normal(1, amp, (64, nc)).clip(.45, 1.7); C[a:b] *= T[rows.astype(int)[:, None], cols][..., None]
    # 法线
    Z = H + D; Z = Z * 1.; gx = np.clip((np.roll(Z, -1, 1) - np.roll(Z, 1, 1)) / (2 * px), -2.2, 2.2); gy = np.clip((np.roll(Z, -1, 0) - np.roll(Z, 1, 0)) / (2 * px), -2.2, 2.2); l = 1 / np.sqrt(gx * gx + gy * gy + 1); nm = np.stack([-gx * l * .5 + .5, -gy * l * .5 + .5, l], -1); fine = np.exp(-6 * np.clip(blur(D, 2) - D, 0, .01) / .004); ao *= .7 + .3 * fine; C = np.clip(C, .004, .85) * (.62 + .38 * ao)[..., None]
    alpha = None
    if name == 'cut': alpha = np.clip(blur(A, .7) * 1.0, 0, 1); alpha = np.clip((alpha - .5) * 1.6 + .5, 0, 1)
    save_dds(C, os.path.join(OUT, name + '_c.dds'), srgb=True, linear=True, alpha=alpha); save_dds(nm, os.path.join(OUT, name + '_n.dds'), normal=True); save_dds(np.stack([ao, np.clip(R, .06, 1), np.clip(M, 0, 1)], -1), os.path.join(OUT, name + '_m.dds'))
    if name in ('cut', 'street'): save_dds(E, os.path.join(OUT, name + '_e.dds'), srgb=True, linear=True)
    if name == 'cut': C = C * (.2 + .8 * alpha[..., None]) + E
    if name == 'street': C = C + E
    for k, a in (('c', to_srgb(C)), ('n', nm)): im = bpy.data.images.new(k, N, N); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.concatenate([a, np.ones((N, N, 1), np.float32)], -1).astype(np.float32).ravel()); im.filepath_raw = os.path.join(TMP, f'{name}_{k}.png'); im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
    print('图版完成', name)
def blur3(t, s): return np.stack([blur(t[..., k], s) for k in range(3)], -1)
reset(3)
for w in which: compose(w)
