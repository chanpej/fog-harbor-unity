using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

namespace Fog {
  public struct Motion { public float vx, vz, yaw, pitch; public bool air; public Hold hold; }
  public abstract class Body {
    public readonly Transform root = new GameObject("角色").transform; public float scale = 1; public static float RimS = .4f; public static readonly Vector4 Red = new(.85f, 0, .022f), Blue = new(.05f, .3f, .48f);
    public static Stage stage; public static readonly List<Body> All = new(); public static Body Make(string id) { Body b = id == "shog" ? new Shoggoth() : new Actor(id); All.Add(b); return b; }
    /// <summary>投在地上和墙上的影子：朝着最亮的光源反方向；k 是深浅</summary>
    public Vector3 lightDir = Vector3.up; public float lightK; float lightT; Vector3 wantDir = Vector3.up; float wantK; public virtual float Tall => 1.75f * scale; public bool casts = true;
    public bool Shade(float dt) { if (!casts) return false; if ((lightT -= dt) <= 0) { lightT = .15f; (wantDir, wantK) = stage.LightAt(root.position.Up(1.1f * scale)); if (lightK == 0) lightDir = wantDir; } var e = 1 - Mathf.Exp(-6 * dt); lightDir = Vector3.Slerp(lightDir, wantDir, e).normalized; lightK += (wantK - lightK) * e; return true; }
    public abstract void Tick(float dt, Motion m); public abstract void Do(Deed k, int n = 0); public abstract void Hit(Vector3? at = null, Vector3? dir = null, bool heavy = false); public abstract void Xray(bool v, int c = 0xff4a3a); public abstract void Rim(bool v, bool ally = false); public virtual void Cloak(float k) { } public abstract Vector3 HandAt(); public abstract void Lod(float d); public abstract void Skip(float dt); public abstract void Die(Vector3 push); public abstract bool Corpse(float dt); public abstract void Dispose();
    protected static int Tier(float d) => d < 4.5f ? 0 : d < 13 ? 1 : 2; static float K(float r, float dt) => 1 - Mathf.Exp(-r * dt); protected static float Ease(float r, float dt) => K(r, dt);
    public static Material SkinMat(bool fish) { var m = Res.Mat("Skin"); m.SetTexture("_Noise", Res.Tex(fish ? "Surf/cobble_c" : "Surf/sand_c")); m.SetTexture("_NoiseN", Res.Tex(fish ? "Surf/cobble_n" : "Surf/sand_n")); m.SetFloat("_Fish", fish ? 1 : 0); return m; }
    protected static Material XrayMat() => new(Res.Shader("Xray")); protected static Material RimMat() => new(Res.Shader("Rim"));
    protected static void Mats(Renderer r, Material skin, Material rim, Material xray, bool rimOn, bool xrayOn) { var l = new List<Material> { skin }; if (rimOn) l.Add(rim); if (xrayOn) l.Add(xray); r.sharedMaterials = l.ToArray(); }
    public static void Fade(Material m, float k) { var t = k > .01f; m.SetFloat("_Alpha", 1 - k * .94f); m.SetFloat("_Src", (float)(t ? BlendMode.SrcAlpha : BlendMode.One)); m.SetFloat("_Dst", (float)(t ? BlendMode.OneMinusSrcAlpha : BlendMode.Zero)); m.SetFloat("_ZW", t ? 0 : 1); m.renderQueue = t ? 2990 : 2000; }
  }

  /// <summary>一副骨架：节点、动画采样、双臂反向动力学</summary>
  public class Rig {
    [System.Serializable] public class NodeData { public string name; public int parent; public float[] p, q; } [System.Serializable] public class ClipData { public string name; public float dur; public int n; public string[] bones; public float[] q, hip; } [System.Serializable] public class RigData { public NodeData[] nodes; public ClipData[] clips; }
    static RigData data; static readonly Dictionary<string, Matrix4x4> bind = new(); static readonly Dictionary<string, (ClipData c, int[] node, Quaternion[] q, Vector3[] hip)> clips = new(); public readonly Transform root; public readonly Dictionary<string, Transform> bone = new(); readonly Transform[] nodes; readonly Vector3[] rp; readonly Quaternion[] rq; readonly Transform hips;
    static void Load() {
      data = JsonUtility.FromJson<RigData>(Files.Text("rig.json")); var W = new Matrix4x4[data.nodes.Length]; for (var i = 0; i < W.Length; i++) { var n = data.nodes[i]; var m = Matrix4x4.TRS(new(n.p[0], n.p[1], n.p[2]), new(n.q[0], n.q[1], n.q[2], n.q[3]), Vector3.one); W[i] = n.parent < 0 ? m : W[n.parent] * m; bind[n.name] = W[i].inverse; }
      foreach (var c in data.clips) { var q = new Quaternion[c.q.Length / 4]; for (var i = 0; i < q.Length; i++) q[i] = new(c.q[i * 4], c.q[i * 4 + 1], c.q[i * 4 + 2], c.q[i * 4 + 3]); var h = new Vector3[c.n]; for (var i = 0; i < c.n; i++) h[i] = new(c.hip[i * 3], c.hip[i * 3 + 1], c.hip[i * 3 + 2]); clips[c.name] = (c, c.bones.Select(b => System.Array.FindIndex(data.nodes, x => x.name == b)).ToArray(), q, h); }
    }
    /// <summary>某根骨头在绑定姿势（T 姿势）下的逆矩阵</summary>
    public static Matrix4x4 Bind(string b) { if (data == null) Load(); return bind.TryGetValue(b, out var m) ? m : throw new System.Exception("骨架里没有 " + b); }
    public Rig(Transform parent) {
      if (data == null) Load(); root = new GameObject("骨架").transform; root.SetParent(parent, false); var N = data.nodes; nodes = new Transform[N.Length]; rp = new Vector3[N.Length]; rq = new Quaternion[N.Length]; for (var i = 0; i < N.Length; i++) { var n = N[i]; var t = new GameObject(n.name).transform; nodes[i] = bone[n.name] = t; t.SetParent(n.parent < 0 ? root : nodes[n.parent], false); rp[i] = t.localPosition = new(n.p[0], n.p[1], n.p[2]); rq[i] = t.localRotation = new(n.q[0], n.q[1], n.q[2], n.q[3]); } hips = bone["Hips"];
    }
    public void Rest() { for (var i = 0; i < nodes.Length; i++) nodes[i].SetLocalPositionAndRotation(rp[i], rq[i]); }
    static readonly Quaternion[] acc = new Quaternion[64]; static readonly float[] aw = new float[64];
    /// <summary>按权重混合待机、行走、奔跑；t 是秒，循环播放</summary>
    public void Play((string n, float t, float w)[] mix) {
      System.Array.Clear(aw, 0, nodes.Length); var hip = Vector3.zero; float hw = 0;
      foreach (var (n, t, w) in mix) { if (w < .01f) continue; var (c, node, q, h) = clips[n]; var x = Mathf.Repeat(t / c.dur, 1) * (c.n - 1); var i = Mathf.Min((int)x, c.n - 2); var k = x - i; for (var b = 0; b < node.Length; b++) { var j = node[b]; var v = Quaternion.SlerpUnclamped(q[b * c.n + i], q[b * c.n + i + 1], k); aw[j] += w; acc[j] = aw[j] == w ? v : Quaternion.Slerp(acc[j], v, w / aw[j]); } hip += Vector3.Lerp(h[i], h[i + 1], k) * w; hw += w; }
      for (var i = 0; i < nodes.Length; i++) if (aw[i] > 0) nodes[i].localRotation = acc[i]; if (hw > 0) hips.localPosition = hip / hw;
    }
    public static void Turn(Transform b, Quaternion q) => b.rotation = q * b.rotation;
    /// <summary>两段骨骼的反向动力学；pole 是肘部大致朝向</summary>
    void Reach(string side, Vector3 target, Vector3 pole, Quaternion hand, bool slide = false) {
      Transform P = bone[side + "Arm"], E = bone[side + "ForeArm"], C = bone[side + "Hand"]; Vector3 a = P.position, b = E.position, c = C.position; float l1 = Vector3.Distance(a, b), l2 = Vector3.Distance(b, c); var d = target - a; var l = Mathf.Clamp(d.magnitude, .08f, (l1 + l2) * .995f); d.Normalize();
      var cos = Mathf.Clamp((l1 * l1 + l * l - l2 * l2) / (2 * l1 * l), -1, 1); var s = (pole - d * Vector3.Dot(pole, d)).normalized; var elbow = a + d * (l1 * cos) + s * (l1 * Mathf.Sqrt(1 - cos * cos)); var end = a + d * l; Turn(P, Quaternion.FromToRotation(b - a, elbow - a)); b = E.position; c = C.position; Turn(E, Quaternion.FromToRotation(c - b, end - b)); C.rotation = hand; if (slide) E.position += target - C.position; // 够不到的差额由前臂整体补上，第一人称里肩膀在画面外看不出来
    }
    static readonly string[] Fingers = { "Index", "Middle", "Ring", "Pinky" }; readonly Dictionary<string, Transform[]> hands = new();
    public void Curl(string side, float open) { if (!hands.TryGetValue(side, out var f)) hands[side] = f = Fingers.SelectMany(x => new[] { 1, 2, 3 }.Select(i => bone.TryGetValue($"{side}Hand{x}{i}", out var t) ? t : null)).ToArray(); for (var j = 0; j < f.Length; j++) { var i = j % 3 + 1; if (f[j]) f[j].localRotation = Quaternion.AngleAxis(((i == 1 ? .95f : 1.15f) * (1 - open) + .12f * open * i) * Mathf.Rad2Deg, Vector3.forward); } }
    public struct Held { public Vector3 r, l; public Quaternion rq, lq; }
    /// <summary>手掌绕柄转到顺着前臂的方向，武器朝向不变：挥到哪里手腕都不会拧断。i 为 0 是右手，1 是左手</summary>
    (Quaternion palm, Vector3 back, Vector3 k) Round(string side, int i, Vector3 g, Vector3 B, float deg, float dt) {
      var d = g - bone[side + "Arm"].position; var f = d - B * Vector3.Dot(d, B); if (f.magnitude > .08f || grip[i] == Vector3.zero) { var q = root.InverseTransformDirection(Quaternion.AngleAxis(deg, B) * f.normalized); grip[i] = grip[i] == Vector3.zero ? q : Vector3.RotateTowards(grip[i], q, 35 * dt, 0); }
      var w = root.TransformDirection(grip[i]); var k = (w - B * Vector3.Dot(w, B)).normalized; var back = Vector3.Cross(B, k) * (i == 1 ? -1 : 1); var Y = (k * .92f - B * .39f).normalized; return (Quaternion.LookRotation(Vector3.Cross(back, Y), Y), back, k);
    }
    readonly Vector3[] grip = new Vector3[2]; public void Regrip() => grip[0] = grip[1] = Vector3.zero;
    public Held Hands(Stance p, Vector3 o, Vector3 R, Vector3 U, Vector3 F, float s, float flare = .75f, bool first = false, float? turnR = null, float? turnL = null, float dt = 0) {
      Vector3 At(Hand h) => o + (R * h.p.x + U * h.p.y + F * h.p.z) * s; var r = Moves.Grip(p.r, false, R, U, F); var l = Moves.Grip(p.l, true, R, U, F); Vector3 gr = At(p.r), gl = At(p.l); Curl("Right", p.openR); Curl("Left", p.openL); if (turnR is { } tr) (r.palm, r.back, r.k) = Round("Right", 0, gr, r.blade * Vector3.up, tr, dt); if (turnL is { } tl) (l.palm, l.back, l.k) = Round("Left", 1, gl, l.blade * Vector3.up, tl, dt);
      Reach("Right", gr - r.k * (.085f * s) + r.back * (.022f * s), U * -.8f + R * flare, r.palm, first); Reach("Left", gl - l.k * (.085f * s) + l.back * (.022f * s), U * -.8f - R * flare, l.palm, first); return new() { r = gr, l = gl, rq = r.blade, lq = l.blade };
    }
  }

  /// <summary>手上拿的东西：剑、战锤、魔典与咒火、提灯与灯焰</summary>
  public class GearView {
    public readonly Transform right, left; public readonly List<Material> mats = new(); readonly string hero; readonly float tip; readonly Transform lamp, orb; Vector2 sway; Vector3 prev;
    public static readonly Dictionary<string, Vector3> Cloth = new() { ["warden"] = new(.16f, .14f, .14f), ["rivet"] = new(.34f, .24f, .16f), ["binder"] = new(.16f, .14f, .2f), ["lantern"] = new(.34f, .28f, .19f) };
    Material Basic(int c, float k) { var m = Res.Mat("Glow"); m.SetVector("_Tint", Res.Hex(c, k)); return m; }
    public GearView(string hero, Transform parent) {
      this.hero = hero; right = new GameObject("右手").transform; left = new GameObject("左手").transform; right.SetParent(parent, false); left.SetParent(parent, false); var hd = Hd.Get("wpn_" + hero); { tip = hero == "warden" ? 1.08f : hero == "rivet" ? 1.02f : 0; var g = hd.Place(hero is "binder" or "lantern" ? left : right, mats); if (hero == "lantern") { lamp = g; Flame(-.2f); } }
      if (hero is "binder" or "lantern") { var om = Res.Fx(12, Res.Hex(hero == "binder" ? 0x9a5aff : 0xffa040), .85f); om.SetFloat("_Dst", 0); om.SetFloat("_Z", 1); om.renderQueue = 2450; orb = Res.Obj("咒火", Res.Sphere, om, right).transform; orb.localScale = Vector3.one * .035f; }
    }
    void Flame(float y) { var fm = Res.Fx(12, Res.Hex(0xffa040)); fm.SetFloat("_Dst", 0); fm.SetFloat("_Z", 1); fm.SetVector("_P", new(1, 0)); fm.renderQueue = 2450; var f = Res.Obj("灯焰", Res.Sphere, fm, lamp).transform; f.localScale = new(.022f, .033f, .022f); f.localPosition = new(0, y, 0); }
    public void Layer(int l) { foreach (var t in right.GetComponentsInChildren<Transform>(true).Concat(left.GetComponentsInChildren<Transform>(true))) t.gameObject.layer = l; }
    public void Place(Rig.Held h, Vector3 R, Vector3 U, Vector3 F, float dt, float t, float s) {
      right.SetPositionAndRotation(h.r, h.rq); left.SetPositionAndRotation(h.l, h.lq); if (hero == "binder") left.SetPositionAndRotation(h.l + (U * .035f + F * .03f) * s, Quaternion.LookRotation(F, U) * Quaternion.Euler(-28.6f, 0, 0) * Quaternion.Euler(0, 14.3f, 0));
      if (lamp) { var v = h.l - prev; prev = h.l; if (dt > 0 && v.magnitude < 1) { var k = Mathf.Min(1, dt * 9); sway.x += (Mathf.Clamp(Vector3.Dot(v, R) * 6, -.5f, .5f) - sway.x) * k; sway.y += (Mathf.Clamp(Vector3.Dot(v, F) * 6, -.5f, .5f) - sway.y) * k; } left.rotation = Quaternion.LookRotation(Vector3.Cross(R, Vector3.up), Vector3.up); lamp.localRotation = Quaternion.Euler(-(sway.y + Mathf.Sin(t * 2.1f) * .04f) * Mathf.Rad2Deg, 0, (sway.x + Mathf.Cos(t * 1.7f) * .04f) * Mathf.Rad2Deg); }
      if (orb) { right.SetPositionAndRotation(h.r + (F + U) * (.05f * s), Quaternion.identity); orb.localScale = Vector3.one * (.035f * (1 + Mathf.Sin(t * 9) * .12f)); }
    }
    public bool Ends(out Vector3 a, out Vector3 b) { a = right.TransformPoint(0, tip * .28f, 0); b = right.TransformPoint(0, tip, 0); return tip > 0; }
    public void Dispose() { Object.Destroy(right.gameObject); Object.Destroy(left.gameObject); foreach (var m in mats) Object.Destroy(m); }
  }

  /// <summary>有骨骼的角色：调查员、深潜者、祭司、邪教徒。腿部按实际位移播放走跑动画，双手由姿势表驱动</summary>
  public class Actor : Body {
    readonly Rig rig; readonly Material rim = RimMat(), xray = XrayMat(); readonly List<Material> skins = new(); readonly List<Material> mats = new(); readonly List<(SkinnedMeshRenderer r, Mesh[] l, Material m)> parts = new(); readonly GearView gear; readonly GameObject shadow; readonly Material shadowM; readonly string hero, beast; int level = -1, wi, n; bool rimOn, xrayOn; float leg, speed, air, flash, crouch, flinch, flinchA, dead = -1, at = 9, t = Rng.F * 9, life = 1, cloak, deadYaw; Vector3 fall; Stance cur; Deed kind; readonly Vector4[] wounds = new Vector4[4]; readonly float[] ct = { Rng.F, Rng.F, Rng.F };
    public Actor(string id) {
      if (Def.Heroes.ContainsKey(id)) hero = id; else { beast = id; scale = Def.Monsters[id].scale; } var fish = beast != null && beast != "cult"; rig = new(root); foreach (var p in Hd.Get((hero != null ? "char_" : "mon_") + id).Skin(rig, root)) { parts.Add(p); mats.Add(p.m); skins.Add(p.m); }
      root.localScale = Vector3.one * scale; if (hero != null) { gear = new(hero, root); mats.AddRange(gear.mats); } shadowM = Res.Fx(11, new(.0006f, .0006f, .001f, .42f), 1, true); shadow = Res.Obj("影", Res.Disc, shadowM, root); shadow.transform.localPosition = new(0, .04f, 0); shadow.transform.localScale = Vector3.one * .5f; rim.SetVector("_Tint", Red); for (var i = 0; i < 4; i++) wounds[i] = new(0, -9, 0, 0); Wound(); Refresh(); cur = Want(default); Lod(0);
    }
    void Wound() { foreach (var m in skins) m.SetVectorArray("_Wound", wounds); }
    Stance Want(Hold h) => hero != null ? Moves.Of(hero, kind, n, at, h) : Moves.Beast(beast, kind, at, h, t); void Refresh() { foreach (var (r, _, m) in parts) Mats(r, m, rim, xray, rimOn, xrayOn); }
    public override void Do(Deed k, int n = 0) { kind = k; this.n = n; at = 0; }
    public override void Hit(Vector3? p, Vector3? dir, bool heavy) { flash = 1; if (p is { } q) { q = root.InverseTransformPoint(q); wounds[wi++ % 4] = new(Mathf.Clamp(q.x, -.13f, .13f), Mathf.Clamp(q.y * 1.12f, .95f, 1.66f), Mathf.Clamp(q.z, -.1f, .13f), heavy ? .2f : .13f); Wound(); } if (dir is { } d) { flinch = Mathf.Min(1.4f, flinch + (heavy ? 1.1f : .65f)); flinchA = Mathf.Atan2(d.x, d.z); } }
    public override void Xray(bool v, int c) { if (v) { var q = Res.Hex(c, Shader.GetGlobalFloat("_RimK")); q.a = .2f; xray.SetVector("_Tint", q); } if (v != xrayOn) { xrayOn = v; Refresh(); } } public override void Rim(bool v, bool ally) { rim.SetVector("_Tint", ally ? Blue : Red); if (v != rimOn) { rimOn = v; Refresh(); } }
    public override void Cloak(float k) { if (Mathf.Abs(k - cloak) < .002f) return; cloak = k; if (gear != null) { gear.right.gameObject.SetActive(k < .5f); gear.left.gameObject.SetActive(k < .5f); } casts = k < .5f; foreach (var m in mats) if (m.renderQueue != 2995) Fade(m, k); shadowM.SetVector("_Tint", new(.0006f, .0006f, .001f, .42f * (1 - k))); }
    public override Vector3 HandAt() => rig.bone["RightHand"].position; public override void Lod(float d) { var k = Tier(d); if (k == level) return; level = k; foreach (var (r, l, _) in parts) r.sharedMesh = l[k]; } public override void Skip(float dt) { t += dt; at += dt; flash = 0; }
    public override void Tick(float dt, Motion m) {
      if (dead >= 0) return; t += dt; at += kind is Deed.Swing or Deed.Claw ? dt / Def.Tempo : dt; var S = scale; float s = Mathf.Sin(m.yaw), c = Mathf.Cos(m.yaw), fwd = (m.vx * s + m.vz * c) / S, side = (m.vx * c - m.vz * s) / S, sp = Mathf.Min(M.Hyp(fwd, side), 10); speed += (sp - speed) * Ease(12, dt); flash = Mathf.Max(0, flash - dt * 6); air += ((m.air ? 1 : 0) - air) * Ease(10, dt);
      float ang = sp > .5f ? Mathf.Atan2(side, fwd) : 0, dir = 1; if (Mathf.Abs(ang) > 1.75f) { ang -= Mathf.Sign(ang) * Mathf.PI; dir = -1; } leg += (Mathf.Clamp(ang, -1.2f, 1.2f) - leg) * Ease(9, dt);
      float v = speed, wW = Mathf.Clamp01(v / 1.6f) * Mathf.Clamp01((4.2f - v) / 2), wR = Mathf.Clamp01((v - 2.2f) / 2), wI = Mathf.Clamp01(1 - v / 1.4f), slow = 1 - air * .75f; ct[0] += dt; ct[1] += dt * dir * v * slow / Mathf.Lerp(1.45f, 2.9f, wR / Mathf.Max(wW + wR, .01f)); /* 走和跑共用一个步伐相位，过渡时不会乱步；1.45 和 2.9 是每个周期走过的米数 */ rig.Rest(); if (wW + wR + wI < .01f) wI = 1; rig.Play(new[] { ("Idle", ct[0], wI), ("Walk", ct[1], wW), ("Run", ct[1] * .62f, wR) }); flinch *= Mathf.Exp(-7 * dt);
      cur = Stance.Mix(cur, Want(m.hold), Ease(at < .5f ? 38 : 14, dt)); root.rotation = Quaternion.Euler(0, (m.yaw + leg) * Mathf.Rad2Deg, 0); var pit = beast != null ? 0 : m.pitch; Vector3 F = new(s * Mathf.Cos(pit), Mathf.Sin(pit), c * Mathf.Cos(pit)), R = new(c, 0, -s), U = Vector3.Cross(F, R).normalized; var fishy = beast != null && beast != "cult"; var h = m.hold;
      var low = hero != null ? h.low ? .95f : 0 : !fishy ? 0 : h.coil ? 1.15f : h.leap ? .25f : h.stalk ? .95f : h.tired ? .8f : h.still ? 0 : beast == "brute" ? .35f : .55f; crouch += (low - crouch) * Ease(h.coil || h.leap ? 14 : 6, dt); float cr = crouch, hunch = fishy ? h.still ? .12f : .62f + cr * .42f : beast != null ? .22f : .06f + cr * .4f; static Quaternion A(float rad, Vector3 ax) => Quaternion.AngleAxis(rad * Mathf.Rad2Deg, ax);
      if (fishy || cr > .01f) { foreach (var sd in new[] { "Left", "Right" }) { Rig.Turn(rig.bone[sd + "UpLeg"], A(-cr * .95f, R)); Rig.Turn(rig.bone[sd + "Leg"], A(cr * 1.5f, R)); Rig.Turn(rig.bone[sd + "Foot"], A(-cr * .55f, R)); } rig.root.localPosition = new(0, -.43f * (1 - Mathf.Cos(cr * .95f)) - .45f * (1 - Mathf.Cos(cr * .55f)), 0); } else rig.root.localPosition = Vector3.zero;
      var yawQ = A((-leg + cur.twist * .8f) / 3, Vector3.up); var pitchQ = A(-(pit * .75f - hunch - cur.lunge * 1.2f) / 3, R) * A(flinch * .3f, new(Mathf.Cos(flinchA), 0, -Mathf.Sin(flinchA))); foreach (var q in new[] { "Spine", "Spine1", "Spine2" }) { var b = rig.bone[q]; Rig.Turn(b, yawQ); Rig.Turn(b, pitchQ); } Rig.Turn(rig.bone["Head"], A(-(hunch * (fishy ? .7f : .9f) + (fishy ? Mathf.Sin(t * 2.3f) * .06f : 0)), R) * A(-cur.twist * .8f, Vector3.up));
      var eye = (rig.bone["LeftArm"].position + rig.bone["RightArm"].position) * .5f + U * (.17f * S); var held = rig.Hands(cur, eye, R, U, F, S); gear?.Place(held, R, U, F, dt, t, 1); life += ((h.still ? .1f : 1) - life) * Ease(9, dt); foreach (var m2 in skins) { m2.SetFloat("_Hit", flash); m2.SetFloat("_Life", life); }
    }
    public override void Die(Vector3 push) { dead = 0; casts = false; Xray(false, 0); Rim(false, false); Cloak(0); fall = new Vector3(push.x, 0, push.z).normalized; if (fall == Vector3.zero) fall = Vector3.forward; shadow.SetActive(false); foreach (var m in skins) m.SetFloat("_Hit", 0); deadYaw = root.eulerAngles.y; }
    public override bool Corpse(float dt) { dead += dt; float q = Mathf.Min(1, dead / .62f), e = q * q * (2.2f - 1.2f * q); root.rotation = Quaternion.AngleAxis(Mathf.Min(1, e) * 1.5f * Mathf.Rad2Deg, Vector3.Cross(Vector3.up, fall)) * Quaternion.Euler(0, deadYaw, 0); root.position += fall * (dt * 1.6f * (1 - q)); rig.root.localPosition = new(0, Mathf.Min(1, e) * .1f, 0); if (q < 1) foreach (var (b, a) in new[] { ("LeftUpLeg", -.5f), ("RightLeg", .7f), ("LeftArm", .6f), ("Neck", .4f) }) rig.bone[b].localRotation *= Quaternion.Euler(-a * dt * 1.5f * Mathf.Rad2Deg, 0, 0); if (dead > 7) root.position += Vector3.down * (dt * .25f); return dead < 9; }
    public override void Dispose() { All.Remove(this); gear?.Dispose(); Object.Destroy(root.gameObject); foreach (var m in mats) Object.Destroy(m); Object.Destroy(rim); Object.Destroy(xray); Object.Destroy(shadowM); }
  }

  /// <summary>修格斯：一团蠕动的眼与口</summary>
  public class Shoggoth : Body {
    readonly Material skin, rim = RimMat(), xray = XrayMat(); readonly MeshRenderer r; readonly MeshFilter f; readonly Mesh[] lods; readonly Transform body; readonly Tentacles limbs, big; bool rimOn, xrayOn; float flash, dead = -1, t, slam = 9, wind; int wi; readonly Vector4[] wounds = new Vector4[4];
    public Shoggoth() {
      scale = Def.Monsters["shog"].scale; var hd = Hd.Get("mon_shog"); skin = new(hd.Mat(hd.head.parts[0].mat)); lods = Enumerable.Range(0, 3).Select(i => hd.Get(0, i)).ToArray(); var g = Res.Obj("躯体", lods[0], skin, root); body = g.transform; body.localRotation = Quaternion.Euler(0, 180, 0); r = g.GetComponent<MeshRenderer>(); f = g.GetComponent<MeshFilter>(); root.localScale = Vector3.one * scale; rim.SetVector("_Tint", Red);
      limbs = new(stage, Enumerable.Range(0, 9).Select(i => { var a = i / 9f * 6.283f + .3f; return new Limb { p = new(Mathf.Sin(a) * .95f, -.06f, Mathf.Cos(a) * .95f), ry = a, len = 1.1f + i % 3 * .25f, r = .13f, phase = i * 2.1f, lean = .75f }; }), 0xd8ffe8, 1.3f); limbs.Set(1); big = new(stage, new[] { -.6f, .62f }.Select((x, i) => new Limb { p = new(x, 1.1f, .35f), ry = x * .5f, len = 2.1f, r = .17f, phase = i * 3, lean = .35f }), 0xd8ffe8); big.Set(1); limbs.root.SetParent(root, false); big.root.SetParent(root, false); for (var i = 0; i < 4; i++) wounds[i] = new(0, -9, 0, 0); skin.SetVectorArray("_Wound", wounds);
    }
    void Sway() { var v = new Vector4(1, t * (1 + wind), wind, 0); skin.SetVector("_Sway", v); rim.SetVector("_Sway", v); xray.SetVector("_Sway", v); }
    public override void Tick(float dt, Motion m) { if (dead >= 0) return; t += dt; slam += dt; flash = Mathf.Max(0, flash - dt * 6); wind += ((m.hold.wind ? 1 : 0) - wind) * Ease(7, dt); root.rotation = Quaternion.Euler(0, m.yaw * Mathf.Rad2Deg, 0); Sway(); skin.SetFloat("_Hit", flash); big.Set(1, slam < .35f ? 4.5f * (1 - slam / .6f) : 1 - wind * 2.6f); }
    public override void Do(Deed k, int n) { if (k is Deed.Claw or Deed.Cast) slam = 0; } public override void Hit(Vector3? at, Vector3? dir, bool heavy) { flash = 1; if (at is { } p) { p = body.InverseTransformPoint(p); wounds[wi++ % 4] = new(p.x, p.y, p.z, .32f); skin.SetVectorArray("_Wound", wounds); } }
    public override void Xray(bool v, int c) { if (v) { var q = Res.Hex(c, Shader.GetGlobalFloat("_RimK")); q.a = .3f; xray.SetVector("_Tint", q); } if (v != xrayOn) { xrayOn = v; Mats(r, skin, rim, xray, rimOn, xrayOn); } } public override void Rim(bool v, bool ally) { if (v != rimOn) { rimOn = v; Mats(r, skin, rim, xray, rimOn, xrayOn); } }
    public override Vector3 HandAt() => root.position + Vector3.up * 3; public override void Lod(float d) { var m = lods[Tier(d - 3)]; if (f.sharedMesh != m) f.sharedMesh = m; } public override void Skip(float dt) { t += dt; slam += dt; }
    public override void Die(Vector3 push) { dead = 0; casts = false; Xray(false, 0); Rim(false, false); } public override bool Corpse(float dt) { dead += dt; t += dt * 6; Sway(); var k = Mathf.Max(.02f, 1 - dead / 3.2f); root.localScale = new(scale * (1.3f - k * .3f), scale * k, scale * (1.3f - k * .3f)); limbs.Set(k); big.Set(k); return dead < 3.2f; }
    public override float Tall => 3.6f; public override void Dispose() { All.Remove(this); limbs.Dispose(); big.Dispose(); Object.Destroy(root.gameObject); Object.Destroy(skin); Object.Destroy(rim); Object.Destroy(xray); }
  }
}
