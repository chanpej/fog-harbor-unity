using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;

namespace Fog {
  /// <summary>自动测试用的分段计时：每帧各环节花了多少毫秒</summary>
  public static class Prof {
    public static bool On; static readonly Dictionary<string, (double sum, double max, int n)> all = new(); static readonly Stopwatch w = Stopwatch.StartNew(); static double last;
    public static void Start() { if (On) last = w.Elapsed.TotalMilliseconds; }
    public static void Mark(string k) { if (!On) return; var t = w.Elapsed.TotalMilliseconds; Add(k, t - last); last = w.Elapsed.TotalMilliseconds; }
    public static void Add(string k, double ms) { all.TryGetValue(k, out var a); all[k] = (a.sum + ms, System.Math.Max(a.max, ms), a.n + 1); }
    public static double Now => w.Elapsed.TotalMilliseconds;
    public static string Report() => string.Join("  ", all.OrderByDescending(x => x.Value.sum).Select(x => $"{x.Key} {x.Value.sum / x.Value.n:0.00}/{x.Value.max:0.0}")); public static void Clear() => all.Clear();
  }
}
