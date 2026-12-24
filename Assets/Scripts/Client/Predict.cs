using System;
using System.Collections.Generic;
using UnityEngine;

namespace Fog {
  /// <summary>自己的角色：先在本地算出结果，再用房主快照核对</summary>
  public class Predictor {
    class Past { public Cmd c; public FighterState s; } readonly List<Past> hist = new(); readonly int start; readonly Func<double> time; public readonly Fighter f; public int q, corrections; public double offset = double.NaN; public readonly Dictionary<string, int> why = new(); // 校正的原因，测试时看
    public Predictor(Fighter f, int start, Func<double> time) { this.f = f; q = this.start = start; this.time = time; }
    /// <summary>用最快到达的包估计房主时钟</summary>
    public void Clock(double ts) { var s = ts - time(); if (double.IsNaN(offset) || s > offset || s < offset - 300) offset = s; else offset += (s - offset) * .01; } public bool Ready => !double.IsNaN(offset); public double Now => time() + (Ready ? offset : 0);
    /// <summary>画面上其他单位所处的房主时刻</summary>
    public double View => Now - Rule.interp;
    public StepResult Step(Cmd c) { var r = f.Tick(c); hist.Add(new() { c = c, s = f.Snap() }); if (hist.Count > 180) hist.RemoveAt(0); return r; }
    /// <summary>与房主不一致时，回到房主状态并重放尚未确认的输入；返回画面需要平滑掉的位移</summary>
    public Vector3? Reconcile(FighterState st, int ack) {
      var at = hist.Find(h => h.c.q == ack); hist.RemoveAll(h => h.c.q < ack);
      if (at != null) { var du = st.n[15] - at.s.n[15]; if (Mathf.Abs(du) > 1e-4f && f.ultT <= 0 && at.s.n[16] <= 0 && st.n[16] <= 0) { f.ult = Mathf.Clamp01(f.ult + du); foreach (var h in hist) h.s.n[15] += du; } for (var k = 24; k <= 26; k++) { var dk = st.n[k] - at.s.n[k]; if (Mathf.Abs(dk) > .02f && at.s.n[k] > 0 && st.n[k] > 0) { f.Shift(k, dk); foreach (var h in hist) h.s.n[k] = Mathf.Max(0, h.s.n[k] + dk); } } // 减速、定身、眩晕被不断刷新时只续时间，不用整段重放
        if (!Fighter.Differs(at.s, st)) return null; void W(string k) => why[k] = why.GetValueOrDefault(k) + 1; if ((at.s.p - st.p).magnitude > .02f) W("位置"); if ((at.s.v - st.v).magnitude > .05f) W("速度"); if (at.s.g != st.g) W("着地"); for (var i = 0; i < st.n.Length; i++) if (Mathf.Abs(at.s.n[i] - st.n[i]) > .02f) W("n" + i); } else if (ack != start && hist.Count > 0) return null;
      var before = f.pos; float yaw = f.yaw, pitch = f.pitch; f.Restore(st); foreach (var h in hist) { if (h.c.q > ack) f.Tick(h.c); h.s = f.Snap(); } f.yaw = yaw; f.pitch = pitch; corrections++; return before - f.pos;
    }
  }
  /// <summary>输入缓冲：稍早按下的键先记着，能用时立刻生效，连点和落地起跳才不会丢</summary>
  public class InputBuffer {
    static readonly Dictionary<int, float> hold = new() { [Btn.fire] = .34f, [Btn.jump] = .2f, [Btn.shift] = .16f, [Btn.skill] = .2f, [Btn.ult] = .2f }; readonly Dictionary<int, float> left = new(); int once;
    public void Press(int b) { if (hold.TryGetValue(b, out var t)) left[b] = t; else once |= b; } public void Clear() { left.Clear(); once = 0; } public void Used(int b) => left.Remove(b);
    public int Take(Fighter f) { var b = once; once = 0; foreach (var k in new List<int>(left.Keys)) { var t = left[k]; if (t <= 0) { left.Remove(k); continue; } left[k] = t - Fighter.Step; if (k != Btn.jump || f.grounded || f.airJ < f.mods.airJumps) b |= k; } return b; }
  }
}
