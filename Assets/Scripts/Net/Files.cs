using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Networking;

namespace Fog {
  /// <summary>读 StreamingAssets 里的数据。电脑版直接读硬盘；浏览器版没有硬盘，开始时从房主那里一次取齐放进内存</summary>
  public static class Files {
#if UNITY_WEBGL && !UNITY_EDITOR
    static readonly Dictionary<string, byte[]> got = new(); static HashSet<string> all = new(); public static float Progress; public static string Error;
    static string Url(string p) => new Uri(new Uri(Application.absoluteURL), "data/" + p).ToString();
    public static bool Has(string p) => all.Contains(p.Replace('\\', '/')); public static byte[] Bytes(string p) { p = p.Replace('\\', '/'); if (!got.TryGetValue(p, out var b)) throw new FileNotFoundException(p); return b; }
    /// <summary>用完就放掉，省内存</summary>
    public static void Free(string p) => got.Remove(p.Replace('\\', '/'));
    [Serializable] class Entry { public string p; public long n; } [Serializable] class Index { public Entry[] files; }
    public static IEnumerator Fetch() {
      using var r = UnityWebRequest.Get(Url("index.json")); yield return r.SendWebRequest(); if (r.result != UnityWebRequest.Result.Success) { Error = "取不到文件列表：" + r.error; yield break; } var list = JsonUtility.FromJson<Index>(r.downloadHandler.text).files; long sum = 0, done = 0; foreach (var f in list) { all.Add(f.p); sum += f.n; }
      var live = new List<(UnityWebRequest r, Entry e)>(); var next = 0; var tries = new Dictionary<string, int>(); while (next < list.Length || live.Count > 0) {
        while (live.Count < 5 && next < list.Length) { var q = UnityWebRequest.Get(Url(list[next].p)); q.SendWebRequest(); live.Add((q, list[next++])); } yield return null; long part = 0;
        for (var i = live.Count - 1; i >= 0; i--) { var (q, e) = live[i]; if (!q.isDone) { part += (long)Mathf.Min(q.downloadedBytes, e.n); continue; } live.RemoveAt(i); if (q.result == UnityWebRequest.Result.Success) { got[e.p] = q.downloadHandler.data; done += e.n; q.Dispose(); } else { q.Dispose(); tries.TryGetValue(e.p, out var t); if (t >= 3) { Error = "下载中断：" + e.p; yield break; } tries[e.p] = t + 1; var again = UnityWebRequest.Get(Url(e.p)); again.SendWebRequest(); live.Add((again, e)); } } Progress = sum > 0 ? (done + part) / (float)sum : 1;
      }
    }
#else
    static string At(string p) => Path.IsPathRooted(p) ? p : Path.Combine(Application.streamingAssetsPath, p);
    public static bool Has(string p) => File.Exists(At(p)); public static byte[] Bytes(string p) => File.ReadAllBytes(At(p)); public static void Free(string p) { }
#endif
    public static string Text(string p) => System.Text.Encoding.UTF8.GetString(Bytes(p));
  }
}
