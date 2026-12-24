using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace Fog {
  /// <summary>声纹：看不见的敌人每发出声音，就在屏幕外圈的大矩形上、对应的方向画出波形和箭头。上边是前方，下边是背后</summary>
  public class Ears : VisualElement {
    static readonly Dictionary<string, (string icon, int c)> kinds = new() { ["step"] = ("👟", 0xf0e6cc), ["melee"] = ("⚔️", 0xff9a70), ["spell"] = ("🔮", 0xc39aff), ["skill"] = ("💥", 0xffc060), ["beast"] = ("🐙", 0x9af0a2), ["search"] = ("📦", 0xe8d070) };
    public class Echo { public int s, h; public string k; public float x, z, tx, tz, a, m, d, t, hold, v, ask; public bool seen; } readonly List<Echo> list = new(); List<(Echo e, int n)> show = new(); float t, tan = 1, yaw; public bool on = true; bool skip; /* 波形隔帧重画，省一半开销 */ const float Life = 1.3f, Close = 8; const int Bars = 15; readonly List<(VisualElement root, VisualElement ico, Label l)> pool = new();
    public Ears() { pickingMode = PickingMode.Ignore; this.Cls("fill"); generateVisualContent += Draw; } public new void Clear() { list.Clear(); show.Clear(); Labels(); MarkDirtyRepaint(); } public int Count => list.Count;
    public void Add(int s, string k, float x, float z, int h, float d) { var e = list.Find(o => s != 0 ? o.s == s : o.s == 0 && M.Hyp(o.tx - x, o.tz - z) < 4); if (e == null) { list.Add(new() { s = s, k = k, x = x, z = z, tx = x, tz = z, h = h, d = d }); return; } e.tx = x; e.tz = z; e.h = h; e.d = d; e.t = 0; if (k != "step" && k != "beast") { e.k = k; e.hold = .8f; } else if (e.hold <= 0) e.k = k; } // 出招的图标多留一会儿，不被脚步盖掉
    /// <summary>声源挪动了：只更新位置，不延长也不新增声纹</summary>
    public void Move(int s, float x, float z, int h) { var e = list.Find(o => o.s == s); if (e != null) { e.tx = x; e.tz = z; e.h = h; } }
    /// <summary>声源相对视线的角度：0 正前、正值在右、±π 背后</summary>
    public static float Bearing(float yaw, float a) => M.Wrap(a - yaw);
    /// <summary>声源该画在矩形边的哪里：从左上角起顺时针量的周长位置。上边和画面对齐，下边是身后的镜像</summary>
    public static float Rim(float phi, float w, float h, float half, float tan) { float a = Mathf.Abs(phi), f = half / tan, edge = Mathf.Atan(w / f); var right = phi >= 0; float X(float b) => Mathf.Min(w, f * Mathf.Tan(b)) * (right ? 1 : -1); if (a <= edge) return w + X(a); if (a >= Mathf.PI - edge) return 2 * w + 2 * h + (w - X(Mathf.PI - a)); var y = h * (a - Mathf.PI / 2) / (Mathf.PI / 2 - edge); return right ? 2 * w + y + h : 4 * w + 2 * h + (h - y); }
    public static (Vector2 p, Vector2 n) Along(float t, float w, float h) { var s = Mathf.Repeat(t, 4 * (w + h)); if (s < 2 * w) return (new(s - w, -h), new(0, -1)); if (s < 2 * (w + h)) return (new(w, s - 2 * w - h), new(1, 0)); if (s < 4 * w + 2 * h) return (new(w - (s - 2 * w - 2 * h), h), new(0, 1)); return (new(-w, h - (s - 4 * w - 2 * h)), new(-1, 0)); }
    public void Tick(float dt, float yaw, Vector3 me, float tan, Func<int, bool> seen) {
      t += dt; this.yaw = yaw; this.tan = tan; foreach (var e in list) { e.t += dt; e.hold -= dt; var f = 1 - Mathf.Exp(-16 * dt); e.x += (e.tx - e.x) * f; e.z += (e.tz - e.z) * f; float dx = e.x - me.x, dz = e.z - me.z, l = M.Hyp(dx, dz); e.a = Mathf.Atan2(dx, dz); e.m = l < 14 ? Mathf.Max(1, Mathf.Round(l)) : Mathf.Round(l / 5) * 5; if ((e.ask -= dt) <= 0) { e.ask = .12f; e.seen = e.s != 0 && seen(e.s); } e.v += ((e.seen ? 0 : 1) - e.v) * (1 - Mathf.Exp(-14 * dt)); } list.RemoveAll(e => e.t >= Life);
      if (list.Count == 0 && show.Count == 0 || (skip = !skip) && list.Count > 0) return; var had = show.Count > 0; show.Clear(); if (on) foreach (var e in list.Where(e => !e.seen || e.v > .05f).OrderBy(e => e.m)) { var i = show.FindIndex(o => Mathf.Abs(M.Wrap(o.e.a - e.a)) < .2f); if (i >= 0) show[i] = (show[i].e, show[i].n + 1); else show.Add((e, 1)); } if (had || show.Count > 0) { Labels(); MarkDirtyRepaint(); }
    }
    (float W, float H, float k, float w, float h, Vector2 o) Box { get { var r = contentRect; return (r.width, r.height, Mathf.Min(1.5f, r.height / 820), r.width * .32f, r.height * .285f, new(r.width / 2, r.height * .465f)); } }
    void Labels() {
      while (pool.Count < show.Count) { var ico = Ui.Ico("👟", 22); var l = Ui.T("", "b shadow nowrap").St(s => s.fontSize = 14); var r = Ui.El("", ico, l).St(s => { s.position = Position.Absolute; s.alignItems = Align.Center; s.translate = new Translate(Length.Percent(-50), Length.Percent(-50)); }); Add(r); pool.Add((r, ico, l)); }
      if (contentRect.width < 10) return; var (W, H, k, w, h, o) = Box; for (var i = 0; i < pool.Count; i++) { var (r, ico, l) = pool[i]; r.Show(i < show.Count); if (i >= show.Count) continue; var (e, n) = show[i]; var (p, nn) = Along(Rim(Bearing(yaw, e.a), w, h, W / 2, tan), w, h); var at = o + p - new Vector2(nn.x * 34 * k, nn.y * 30 * k); r.style.left = at.x; r.style.top = at.y; r.style.flexDirection = nn.y > 0 ? FlexDirection.ColumnReverse : FlexDirection.Column; r.style.opacity = Alpha(e); Ui.SetIco(ico, kinds[e.k].icon); l.Text($"{e.m}米{(e.h > 0 ? " ▲" : e.h < 0 ? " ▼" : "")}{(n > 1 ? $" ×{n}" : "")}"); l.style.color = Col(e); }
    }
    static float Near(Echo e) => Mathf.Max(.15f, 1 - e.m / 32); static float Alpha(Echo e) => e.v * Mathf.Min(1, (Life - e.t) / .5f) * (.6f + .4f * Near(e)); static Color Col(Echo e) => Res.Srgb(e.m <= Close ? 0xff5a44 : kinds[e.k].c);
    void Draw(MeshGenerationContext m) {
      if (show.Count == 0) return; var g = m.painter2D; var (W, H, k, w, h, o) = Box; g.lineWidth = 1; g.strokeColor = Res.Srgb(0xf0e6cc, .22f * show.Max(x => x.e.v)); g.BeginPath(); foreach (var (x, y) in new[] { (-1, -1), (1, -1), (1, 1), (-1, 1) }) { var q = o + new Vector2(x * w, y * h); g.MoveTo(q - new Vector2(x * 16 * k, 0)); g.LineTo(q); g.LineTo(q - new Vector2(0, y * 16 * k)); } g.Stroke(); /* 只留四个角，整圈细线像是画面出错 */ g.lineCap = LineCap.Butt;
      foreach (var (e, _) in show) {
        float near = Near(e), wide = (40 + 46 * near) * k, amp = (16 + 24 * near) * k, phi = Bearing(yaw, e.a), t0 = Rim(phi, w, h, W / 2, tan), al = Alpha(e); var (p, n) = Along(t0, w, h); var c = Col(e); c.a = al;
        float lean = n.y != 0 ? Mathf.Clamp01((Mathf.Abs(p.x) / w - .75f) * 4) : 1, tilt = n.y > 0 ? Mathf.PI - (Mathf.PI - Mathf.Abs(phi)) * lean : Mathf.Abs(phi) * lean; var d = new Vector2(Mathf.Sin(tilt) * Mathf.Sign(phi), -Mathf.Cos(tilt)); var sz = (9 + 5 * near) * k; var b = o + p + d * (amp + 5 * k); var q = new Vector2(-d.y, d.x) * sz;
        for (var pass = 0; pass < 2; pass++) { g.strokeColor = pass == 0 ? new Color(0, 0, 0, al * .55f) : c; g.lineWidth = (3.2f + 1.4f * near) * k + (pass == 0 ? 2.5f : 0); g.BeginPath(); for (var i = 0; i < Bars; i++) { var u = i / (Bars - 1f) * 2 - 1; var (x, y) = Along(t0 + u * wide, w, h); float wave = .4f + .6f * Mathf.Abs(Mathf.Sin(t * 12 + i * 1.7f + e.s) * Mathf.Cos(t * 7 - i * .9f)), len = Mathf.Max(2 * k, amp * Mathf.Cos(u * 1.4f) * wave); g.MoveTo(o + x); g.LineTo(o + x + y * len); } g.Stroke(); g.fillColor = g.strokeColor; g.BeginPath(); var f = pass == 0 ? 1.25f : 1; g.MoveTo(b + d * (sz * 1.7f * f)); g.LineTo(b + q * f); g.LineTo(b + d * (sz * .4f)); g.LineTo(b - q * f); g.ClosePath(); g.Fill(); } // 上下两边的标记已经和那一列对齐，箭头直指；靠近四角才逐渐倾斜
      }
    }
  }
}
