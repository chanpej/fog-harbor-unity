using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Fog {
  /// <summary>粒子（发光）、烟尘血雾（遮挡）、弹道、冲击波。全部在雾气合成之后绘制</summary>
  public class Fx {
    class P { public Vector3 p, v; public Color c; public float life, max, size, g, drag, grow, a; }
    class Shell { public GameObject g; public Material m; public float life, max, r; public bool flat; } class Bolt { public LineRenderer l; public Material m; public Color c; public float t, max; }
    const int MaxGlow = 1400, MaxDust = 500; const float Pt = 1; // 大小的含义和网页版的点精灵一样，着色器里按视野换算成米
    public static readonly int[] OrbColor = { 0x8a4aff, 0xb060ff, 0xffa040, 0xff5a20, 0x7ad050, 0xff3040 };
    readonly List<P> ps = new(), cs = new(); readonly List<(Vector3 p, Color c, float s)> halos = new(); readonly List<Shell> shells = new(); readonly List<Bolt> bolts = new(); readonly Stage stage; readonly Batch glow, dust; float flash; Vector3 flashP; Color flashC;
    class Batch {
      public readonly Mesh m; readonly Vector3[] p; readonly Color[] c; readonly Vector2[] s; int n, was; readonly int max;
      public Batch(int max, Material mat) { this.max = max; m = Stage.Billboards(max); m.bounds = new(Vector3.zero, Vector3.one * 2000); p = new Vector3[max * 4]; c = new Color[max * 4]; s = new Vector2[max * 4]; var g = Res.Obj("粒子", m, mat); Object.DontDestroyOnLoad(g); }
      public void Add(Vector3 at, Color col, float size) { if (n >= max) return; var i = n++ * 4; for (var k = 0; k < 4; k++) { p[i + k] = at; c[i + k] = col; s[i + k] = new(size, 0); } }
      public void Flush() { if (n == 0 && was == 0) return; m.SetVertices(p, 0, max * 4, MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontValidateIndices); m.SetColors(c, 0, max * 4); m.SetUVs(1, s, 0, max * 4); m.SetSubMesh(0, new SubMeshDescriptor(0, n * 6), MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontValidateIndices); was = n; n = 0; }
    }
    public Fx(Stage s) { stage = s; dust = new(MaxDust, s.fxDust); glow = new(MaxGlow, s.fxGlow); }
    static Vector3 Burst(float speed) => new Vector3(Rng.F - .5f, Rng.F - .5f, Rng.F - .5f).normalized * (speed * (.3f + Rng.F * .7f));
    /// <summary>发光粒子</summary>
    public void Emit(Vector3 p, int color, int n, float speed, float size, float life, float g = 12, Vector3? dir = null, float k = 1.6f) { for (var i = 0; i < n && ps.Count < MaxGlow; i++) { var v = Burst(speed); if (dir is { } d) v += d * (speed * .7f); var l = life * (.5f + Rng.F * .5f); ps.Add(new() { p = p, v = v, c = Res.Hex(color, k), life = l, max = l, size = size * (.6f + Rng.F * .7f), g = g, drag = 2 }); } }
    /// <summary>烟、尘、血雾、墨汁：会遮挡背后的东西</summary>
    public void Puff(Vector3 p, int color, int n, float speed, float size, float life, float a = .5f, float g = -.4f, Vector3? dir = null, float grow = 1.5f) { var lit = Mathf.Min(.9f, .1f + stage.Ambient(p).e * .9f); for (var i = 0; i < n && cs.Count < MaxDust; i++) { var v = Burst(speed); if (dir is { } d) v += d * speed; var l = life * (.6f + Rng.F * .4f); cs.Add(new() { p = p, v = v, c = Res.Hex(color, lit), a = a, life = l, max = l, size = size * (.6f + Rng.F * .7f), grow = grow, g = g }); } }
    public void Gore(Vector3 p, Vector3 dir, bool heavy, bool fish) { int c = fish ? 0x1a2e14 : 0x3a0406, d = fish ? 0x5a8a3a : 0xc01810; Puff(p, c, heavy ? 9 : 5, 1.6f, .34f, .55f, .62f, 1.5f, dir, 1.8f); Puff(p, c, heavy ? 16 : 8, 5, .07f, .5f, .95f, 13, dir, 0); Emit(p, d, heavy ? 8 : 4, 4, .05f, .3f, 11, dir, .7f); }
    public void Sparks(Vector3 p, Vector3? dir = null, int n = 14, int c = 0xffc070) { Emit(p, c, n, 7, .045f, .35f, 14, dir, 2.6f); Emit(p, c, 1, 0, .7f, .09f, 0, null, 1.4f); }
    public void Impact(Vector3 p, int k) { Emit(p, OrbColor[k], 16, 5, .07f, .35f, 5); Emit(p, OrbColor[k], 1, .2f, .42f, .13f, 0); if (k == 4) Puff(p, 0x1c2a14, 10, 3, .3f, .6f, .6f, 8); }
    public void Blast(Vector3 p, float r, string k) {
      switch (k) {
        case "howl": for (var i = 0; i < 3; i++) Ring(p.Up(1.5f), r * (.5f + i * .25f), 0x5a9a70, .5f + i * .2f, false); Puff(p.Y(1), 0x0c1410, 26, 9, 1.1f, 1, .4f, 0); return;
        case "wall": Puff(p, 0x4a443c, 16, 4.5f, .55f, .7f, .55f, 2.5f); Puff(p, 0x2a2622, 14, 6.5f, .09f, .8f, 1, 14, null, 0); Emit(p, 0xffc890, 6, 5, .05f, .3f); Ring(p.Y(.1f), r, 0x8a7a60, .32f, true); return;
        case "flare": Ring(p, r, 0xff9a40, .3f, false); Emit(p, 0xffa040, 22, 7, .1f, .45f, 4); Emit(p, 0xffd890, 2, .5f, .7f, .14f, 0); Light(p, 0xffa040, 24); return;
        case "steam": Ring(p, r, 0xc8eef4, .38f, false); Puff(p, 0x9aa0a0, 20, r * 1.9f, .8f, .9f, .4f, -.6f); Emit(p, 0xd8f4f8, 14, r * 2.2f, .06f, .4f, 5); return;
      }
      var c = k == "slam" ? 0xffa050 : 0xd83020; Ring(p, r, c, .4f, false); Ring(p.Up(-.8f), r * 1.15f, c, .55f, true); Emit(p, c, 46, r * 3, .13f, .65f, 9); Emit(p, 0xffd090, 5, r * .6f, 1.5f, .2f, 0, null, 1); Puff(p, k == "slam" ? 0x5a5650 : 0x2a0606, 30, r * 1.8f, .9f, 1.3f, .5f, -.6f); Light(p, c, 60);
    }
    /// <summary>六种印记反应各有各的样子。c0 是目标中心，p 是朝向玩家一侧的表面：火花从这里迸出，才不会被身体挡住</summary>
    public void React(Vector3 c0, Vector3 p, string k, bool co) {
      var c = Build.React(k).color; var big = co ? 1.35f : 1; Emit(p, 0xffffff, 1, 0, .34f * big, .09f, 0); Emit(p, c, 1, 0, .8f * big, .16f, 0); Emit(p, c, co ? 34 : 22, 9, .05f, .42f, 7); Light(p, c, 13 * big);
      switch (k) {
        case "boil": Ring(c0, 1.05f * big, c, .2f, false); Emit(p, 0xff4020, 26, 6, .09f, .55f, 8); Emit(p, 0xffa040, 14, 4, .12f, .4f, -4); Puff(p, 0x4a0808, 10, 2.6f, .4f, .7f, .6f, -1); break;
        case "rite": Ring(c0.Up(-.9f), 3 * big, c, .7f, true); Emit(p, c, 30, 2.2f, .1f, 1.1f, -5); Emit(p, 0xff80e0, 10, 1, .16f, .9f, -3); break;
        case "rend": for (var i = 0; i < 3; i++) { var a = Rng.F * 6.28f; Sparks(p, new(Mathf.Cos(a), (Rng.F - .5f) * .8f, Mathf.Sin(a)), 12, 0xff6070); } Puff(p, 0x5a0508, 16, 5, .12f, .6f, .95f, 12, null, 0); Ring(c0, 1.4f * big, c, .2f, false); break;
        case "ghost": Ring(c0, 1.9f * big, c, .3f, false); Ring(c0.Up(-.9f), 4.5f, c, .5f, true); Emit(p, 0x9a7aff, 34, 7, .14f, .7f, -2); Puff(p, 0x100820, 14, 3.4f, .7f, .8f, .6f, -.8f); break;
        case "blast": Ring(c0, 1.7f * big, c, .22f, false); Ring(c0.Up(-1), 4.6f, 0x8a7a60, .4f, true); Puff(c0, 0xa8a49c, 26, 8.5f, .6f, .9f, .42f, -.9f); Emit(p, 0xffc070, 26, 9, .09f, .5f, 9); break;
        default: Ring(c0.Up(-.9f), 2.2f * big, c, .8f, true); Emit(p, c, 22, 2, .1f, .9f, 4); Puff(p, 0x081428, 12, 1.6f, .6f, .9f, .6f, .4f); break;
      }
    }
    /// <summary>只存在一帧的光晕</summary>
    public void Halo(Vector3 p, int color, float size) => halos.Add((p, Res.Hex(color), size)); public void Light(Vector3 p, int color, float k) { flashP = p; flashC = Res.Hex(color); flash = Mathf.Max(flash, k); }
    public void Ring(Vector3 p, float r, int color, float life, bool flat) { var m = Res.Fx(flat ? 1 : 2, Res.Hex(color)); var g = Res.Obj("冲击波", flat ? Res.Tube : Res.Sphere, m); g.transform.position = p; g.transform.localScale = Vector3.one * .01f; shells.Add(new() { g = g, m = m, life = life, max = life, r = r, flat = flat }); }
    /// <summary>折线电弧：连锁诅咒、光链</summary>
    public void Arc(Vector3 a, Vector3 b, int color, float life = .22f, float jag = .25f) {
      const int n = 14; var g = new GameObject("电弧"); var l = g.AddComponent<LineRenderer>(); var m = Res.Fx(10, Res.Hex(color, 3)); m.SetFloat("_Dst", 1); m.SetFloat("_Z", 0); l.sharedMaterial = m; l.positionCount = n + 1; l.widthMultiplier = .022f; l.shadowCastingMode = ShadowCastingMode.Off; for (var i = 0; i <= n; i++) { float k = i / (float)n, s = Mathf.Sin(k * Mathf.PI) * jag; var q = Vector3.Lerp(a, b, k) + new Vector3(Rng.F - .5f, Rng.F - .5f, Rng.F - .5f) * s; l.SetPosition(i, q); if (i % 3 == 0) Emit(q, color, 1, .4f, .12f, .25f, 0); } bolts.Add(new() { l = l, m = m, c = Res.Hex(color, 3), t = life, max = life });
    }
    public void Tick(float dt) {
      for (var i = ps.Count - 1; i >= 0; i--) { var x = ps[i]; if ((x.life -= dt) <= 0) { ps[i] = ps[^1]; ps.RemoveAt(ps.Count - 1); continue; } x.v.y -= x.g * dt; x.v *= Mathf.Exp(-x.drag * dt); x.p += x.v * dt; if (x.p.y < .03f && x.g > 0) { x.p.y = .03f; x.v.y *= -.35f; } var k = x.life / x.max; glow.Add(x.p, x.c * k, x.size * (.5f + k * .5f) * Pt); }
      foreach (var h in halos) { glow.Add(h.p, h.c * .035f, h.s * Pt); glow.Add(h.p, h.c * .06f, h.s * .62f * Pt); glow.Add(h.p, h.c * .14f, h.s * .36f * Pt); glow.Add(h.p, h.c, h.s * .13f * Pt); } halos.Clear(); glow.Flush();
      for (var i = cs.Count - 1; i >= 0; i--) { var x = cs[i]; if ((x.life -= dt) <= 0) { cs[i] = cs[^1]; cs.RemoveAt(cs.Count - 1); continue; } x.v.y -= x.g * dt; x.v *= Mathf.Exp(-(x.grow > 0 ? 2.6f : .6f) * dt); x.p += x.v * dt; if (x.p.y < .03f) { x.p.y = .03f; x.v *= .4f; } var k = x.life / x.max; var c = x.c; c.a = x.a * Mathf.Min(1, k * 1.6f); dust.Add(x.p, c, x.size * (1 + (1 - k) * x.grow) * Pt); } dust.Flush();
      shells.RemoveAll(s => { if ((s.life -= dt) <= 0) { Object.Destroy(s.g); Object.Destroy(s.m); return true; } float k = 1 - s.life / s.max, e = 1 - Mathf.Pow(1 - k, 3), r = s.r * e; s.g.transform.localScale = s.flat ? new(r, .9f * (1 - k * .5f), r) : Vector3.one * r; s.m.SetFloat("_K", 1 - k); return false; });
      bolts.RemoveAll(b => { b.t -= dt; if (b.t > 0) { b.m.SetVector("_Tint", b.c * (b.t / b.max)); return false; } Object.Destroy(b.l.gameObject); Object.Destroy(b.m); return true; }); flash *= Mathf.Exp(-9 * dt); if (flash < .05f) flash = 0; stage.flashP = flashP; stage.flashC = flashC; stage.flashI = flash;
    }
    public void Clear() { ps.Clear(); cs.Clear(); foreach (var s in shells) { Object.Destroy(s.g); Object.Destroy(s.m); } shells.Clear(); foreach (var b in bolts) { Object.Destroy(b.l.gameObject); Object.Destroy(b.m); } bolts.Clear(); flash = 0; Tick(0); }
  }

  /// <summary>一枚飞行中的法术：核心、光晕与拖尾</summary>
  public class OrbView {
    public readonly Transform root = new GameObject("法术").transform; public readonly int k; readonly Transform core; readonly GameObject tail; readonly Material cm, tm; readonly float r; float t; static readonly Dictionary<float, Mesh> cones = new();
    static Mesh Cone(float r) { if (cones.TryGetValue(r, out var m)) return m; const int n = 10; var p = new Vector3[n + 1]; p[n] = new(0, 0, -1.5f); var i = new int[n * 3]; for (var j = 0; j < n; j++) { var a = j * Mathf.PI * 2 / n; p[j] = new(Mathf.Cos(a) * r, Mathf.Sin(a) * r, 0); i[j * 3] = j; i[j * 3 + 1] = (j + 1) % n; i[j * 3 + 2] = n; } m = new() { vertices = p, triangles = i }; m.RecalculateNormals(); return cones[r] = m; }
    public OrbView(int k) { this.k = k; r = new[] { .09f, .11f, .08f, .1f, .24f, .2f }[k]; var c = Res.Hex(Fx.OrbColor[k]); cm = Res.Fx(3, c); cm.SetVector("_P", new(k < 2 ? 1 : 0, 0)); core = Res.Obj("核心", Res.Sphere, cm, root).transform; tm = Res.Fx(4, c); tail = Res.Obj("拖尾", Cone(r * .95f), tm, root); }
    public void Tick(float dt, Vector3 v, Fx fx, Vector3 cam) { t += dt; var d = Vector3.Distance(root.position, cam); float n = Mathf.Clamp01((d - 1.2f) / 5), along = Mathf.Abs(Vector3.Dot(v.normalized, (root.position - cam).normalized)); fx.Halo(root.position, Fx.OrbColor[k], r * (2 + 5 * n)); tail.SetActive(along < .985f && d > 2.5f); root.rotation = Quaternion.LookRotation(v); core.localScale = Vector3.one * (r * (1 + Mathf.Sin(t * 30) * .12f)); if (d > 3 && Rng.Chance(dt * 45)) fx.Emit(root.position, Fx.OrbColor[k], 1, .7f, .13f, .4f, k is 2 or 3 ? -2 : 0); }
    public void Dispose() { Object.Destroy(root.gameObject); Object.Destroy(cm); Object.Destroy(tm); }
  }

  /// <summary>箱子、遗物袋、降临祭品</summary>
  public class LootView {
    public static readonly int[] TierColor = { 0xc9b48a, 0xe0a84a, 0xa874ff, 0x50e0b0 }; public readonly GameObject root = new("箱子"); readonly Material light = Res.Mat("Glow"); readonly Tentacles extra; readonly int tier;
    public LootView(Stage s, int tier, int kind) { this.tier = tier; var pk = s.props; var id = kind == 1 ? "loot01" : kind == 2 ? "loot32" : $"loot{Mathf.Min(tier, 2)}0"; var hd = Hd.Get(kind == 1 ? "loot_bag" : kind == 2 ? "loot_star" : $"loot_{Mathf.Min(tier, 2)}"); if (hd != null) for (var i = 0; i < hd.head.parts.Length; i++) { var q = hd.head.parts[i]; Res.Obj(q.name, hd.Get(i, 0), hd.head.mats[q.mat].name.StartsWith("light") ? light : hd.Mat(q.mat), root.transform); }
      else foreach (var p in System.Array.Find(pk.head.sets, x => x.name == id).parts) { var spark = p.basic != null && p.basic.Length > 0; var g = Res.Obj("件", pk.Get(p.mesh), spark ? light : pk.Material(p.mat), root.transform); var m = Pack.Mat(p.at); g.transform.localPosition = m.GetColumn(3); g.transform.localRotation = m.rotation; g.transform.localScale = m.lossyScale; } if (kind == 2) { extra = new(s, Tentacles.Ring(7, 1, 1.4f, .09f, .6f), 0xffffff, 1.1f, .6f); extra.Set(1); extra.root.SetParent(root.transform, false); } Empty(false); }
    public void Empty(bool v) => light.SetVector("_Tint", v ? Res.Hex(0x1a1814) : Res.Hex(TierColor[tier], 1.7f)); public void Dispose() { extra?.Dispose(); Object.Destroy(root); Object.Destroy(light); }
  }
}
