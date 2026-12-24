using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Fog {
  /// <summary>第一人称双手与武器：单独一台镜头渲染，不会插进墙里</summary>
  public class HandsView {
    readonly Transform root, cam; readonly Rig rig; GearView gear; string hero = ""; Stance cur; bool fresh = true; Deed kind; int n; float at = 9, t, stop, sx, sy, land, air, swap = 1, run, moonK; Vector3 jolt; Color? aura; Color trailC; readonly List<(Vector3 a, Vector3 b, float t)> ribbon = new(); readonly Mesh trail; readonly Material trailM; readonly GameObject trailG;
    public static float Slow = 1; /* 测试用慢放 */ const int L = 9, SEG = 24; readonly List<SkinnedMeshRenderer> hd = new();
    public HandsView(Camera hands) {
      cam = hands.transform; root = new GameObject("双手").transform; root.SetParent(cam, false); rig = new(root); rig.root.localPosition = new(0, -1.655f, -.02f);
      trail = new() { vertices = new Vector3[SEG * 2], uv = new Vector2[SEG * 2], triangles = Enumerable.Range(0, SEG - 1).SelectMany(i => new[] { i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2 }).ToArray(), bounds = new(Vector3.zero, Vector3.one * 50) }; trail.MarkDynamic(); trailM = Res.Fx(5, Color.white); trailG = Res.Obj("刀光", trail, trailM, cam); trailG.layer = L;
    }
    public void Show(bool v) { root.gameObject.SetActive(v); if (!v) trailG.SetActive(false); }
    public void SetHero(string id) {
      swap = 1; if (hero == id) return; hero = id; rig.Regrip(); gear?.Dispose(); gear = new(id, cam); gear.Layer(L); fresh = true; foreach (var x in hd) { Object.Destroy(x.sharedMaterial); Object.Destroy(x.gameObject); } hd.Clear(); foreach (var p in Hd.Get("fp_" + id).Skin(rig, root)) { p.r.sharedMaterial = p.m; p.r.gameObject.layer = L; p.r.localBounds = new(Vector3.zero, Vector3.one * 50); hd.Add(p.r); }
    }
    public void Do(Deed k, int n = 0) { kind = k; this.n = n; at = 0; if (k == Deed.Swing) ribbon.Clear(); }
    /// <summary>命中的瞬间冻结动作，制造“砍进去”的阻力感</summary>
    public void Freeze(float s) { stop = Mathf.Max(stop, s); jolt = new((Rng.F - .5f) * .02f, -.012f, -.03f); } public void Aura(Color? c) => aura = c; public void Landed(float v) => land = Mathf.Min(1, v / 14); public void Sway(float dx, float dy) { sx = Mathf.Clamp(sx + dx * .00018f, -.035f, .035f); sy = Mathf.Clamp(sy + dy * .00018f, -.035f, .035f); }
    public void Tint(bool rage, bool hunt) => trailC = aura is { } a && !hunt && !rage ? a * 1.5f : hunt ? new(1.3f, .12f, .1f) : rage ? new(1.1f, .3f, .25f) : hero == "rivet" ? new(.7f, .5f, .3f) : new Color(.42f, .52f, .68f);
    public Vector3 Muzzle(Transform eye, bool left = false) => eye.TransformPoint(left ? -.16f : .16f, -.16f, .75f);
    static Vector3 Spline(List<Vector3> p, float u) { var f = u * (p.Count - 1); var i = Mathf.Min(p.Count - 2, (int)f); f -= i; Vector3 b = p[i], c = p[i + 1], a = i > 0 ? p[i - 1] : b * 2 - c, d = i + 2 < p.Count ? p[i + 2] : c * 2 - b; return .5f * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f * f * f); }
    public void Tick(float dt, float speed, bool grounded, float vy, Hold hold, float haste, bool running, float bob, float soft, bool lit, float real) {
      if (stop > 0) { stop -= dt; dt *= .06f; } dt *= Slow; float E(float k) => Mathf.Exp(-k * dt); t += dt; at += dt / (kind == Deed.Swing ? haste * Def.Tempo : 1); swap = Mathf.Max(0, swap - dt * 2.5f); sx *= E(9); sy *= E(9); land *= E(8); jolt *= E(14); air += ((grounded ? 0 : Mathf.Clamp(vy * .004f, -.04f, .03f)) - air) * (1 - E(8)); run += ((running ? 1 : 0) - run) * (1 - E(7));
      var b = Mathf.Min(1, speed / 4) * (1 + run * 1.5f) * soft; var p = Moves.Of(hero, kind, n, at, hold); var off = new Vector3(-sx + Mathf.Cos(bob) * .011f * b, sy + Mathf.Abs(Mathf.Sin(bob)) * .014f * b - run * .055f - swap * swap * .35f - land * .06f + air + Mathf.Sin(t * 1.6f) * .004f, -run * .04f) + jolt; var tilt = Quaternion.Euler(-(air * 1.2f - land * .1f - run * .16f) * Mathf.Rad2Deg, -sx * 1.4f * Mathf.Rad2Deg, (sx * 1.1f + Mathf.Cos(bob) * .012f * b) * Mathf.Rad2Deg);
      if (run > .05f && at > .5f) { var s = Mathf.Sin(bob) * .05f * run; p.r.p.z += s; p.l.p.z -= s; p.r.p.x -= .05f * run; } if (fresh) { cur = p; fresh = false; } else cur = Stance.Mix(cur, p, 1 - Mathf.Exp(-(at < .5f ? 60 : 16) * dt)); rig.Rest(); rig.root.localPosition = new(0, -1.655f, -.02f); root.localPosition = off * .6f;
      var q = cam.rotation * tilt; Vector3 R = q * Vector3.right, U = q * Vector3.up, F = q * Vector3.forward, o = cam.TransformPoint(off) + F * (cur.lunge * .25f); var solid = hd.Count > 0; var free = kind == Deed.Punch && at < .6f || hold.charge; var h = rig.Hands(cur, o, R, U, F, 1, .12f, solid, solid && hero == "warden" ? -7.5f : solid && hero == "rivet" && !free ? -15.1f : null, solid && hero == "rivet" && !free ? -30.4f : null, dt); gear.Place(h, R, U, F, dt, t, 1);
      var caster = hero is "binder" or "lantern"; float fi; Color fc; Vector3 fp = new(p.r.p.x, p.r.p.y + .08f, p.r.p.z + .05f); if (caster) { fi = (hero == "lantern" ? .16f : .3f) + Mathf.Sin(t * 11) * .05f + (kind == Deed.Cast ? Mathf.Max(0, .25f - at) * 6 : 0); fc = aura ?? Res.Hex(hero == "binder" ? 0x9a5aff : 0xffa050); if (hero == "lantern") fp = Vector3.Lerp(fp, new(p.l.p.x, p.l.p.y - .2f, p.l.p.z), .6f); } else if (aura is { } a) { fc = a; fi = .028f + Mathf.Sin(t * 7) * .008f + (at < .3f ? .10f : 0); fp = p.r.p + p.r.b * .5f; } else { fi = 0; fc = Color.black; } Shader.SetGlobalVector("_FireP", cam.TransformPoint(fp)); Shader.SetGlobalVector("_FireC", fc * fi);
      moonK += ((lit ? 1.9f : 0) - moonK) * (1 - Mathf.Exp(-8 * real)); var probe = cam.position; var pv = new Vector4(probe.x, probe.y - .2f, probe.z, 1); foreach (var m in gear.mats) { m.SetVector("_Probe", pv); m.SetFloat("_Moon", moonK); } foreach (var x in hd) { x.sharedMaterial.SetVector("_Probe", pv); x.sharedMaterial.SetFloat("_Moon", moonK); }
      if (gear.Ends(out var ea, out var eb) && kind == Deed.Swing && at is < .26f and > .02f) { ribbon.Add((cam.InverseTransformPoint(ea), cam.InverseTransformPoint(eb), t)); if (ribbon.Count > 24) ribbon.RemoveAt(0); } ribbon.RemoveAll(r => t - r.t >= .13f); trailG.SetActive(ribbon.Count > 1); if (ribbon.Count < 2) return; trailM.SetVector("_Tint", trailC); var A = ribbon.Select(r => r.a).ToList(); var B = ribbon.Select(r => r.b).ToList(); var P = new Vector3[SEG * 2]; var K = new Vector2[SEG * 2];
      for (var i = 0; i < SEG; i++) { float u = i / (SEG - 1f), f = u * (ribbon.Count - 1); var j = Mathf.Min(ribbon.Count - 2, (int)f); var k = Mathf.Max(0, 1 - (t - Mathf.Lerp(ribbon[j].t, ribbon[j + 1].t, f - j)) / .13f); P[i * 2] = Spline(A, u); P[i * 2 + 1] = Spline(B, u); K[i * 2] = new(k, 0); K[i * 2 + 1] = new(k, 1); } trail.vertices = P; trail.uv = K;
    }
  }
}
