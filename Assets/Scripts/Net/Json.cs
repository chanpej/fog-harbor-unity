using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Text;
using UnityEngine;

namespace Fog {
  /// <summary>存档用的小型 JSON 读写：按字段名对应，缺的用默认值，多的忽略</summary>
  public static class Json {
    public static string Write(object o) { var s = new StringBuilder(); Put(s, o); return s.ToString(); }
    static void Put(StringBuilder s, object o) {
      switch (o) {
        case null: s.Append("null"); return; case string t: s.Append('"'); foreach (var c in t) if (c is '"' or '\\') s.Append('\\').Append(c); else if (c < 32) s.Append($"\\u{(int)c:x4}"); else s.Append(c); s.Append('"'); return; case bool b: s.Append(b ? "true" : "false"); return; case IFormattable n when o.GetType().IsPrimitive: s.Append(n.ToString(null, CultureInfo.InvariantCulture)); return;
        case Dictionary<string, int> d: { var f = true; s.Append('{'); foreach (var x in d) { if (!f) s.Append(','); f = false; Put(s, x.Key); s.Append(':').Append(x.Value); } s.Append('}'); return; } case IList l: { s.Append('['); for (var i = 0; i < l.Count; i++) { if (i > 0) s.Append(','); Put(s, l[i]); } s.Append(']'); return; } }
      var first = true; s.Append('{'); foreach (var x in o.GetType().GetFields(BindingFlags.Public | BindingFlags.Instance)) { if (!first) s.Append(','); first = false; Put(s, x.Name); s.Append(':'); Put(s, x.GetValue(o)); } s.Append('}');
    }
    public static T Read<T>(string s) { var i = 0; return (T)Fit(Value(s, ref i), typeof(T)); }
    static void Skip(string s, ref int i) { while (i < s.Length && char.IsWhiteSpace(s[i])) i++; }
    static object Value(string s, ref int i) {
      Skip(s, ref i); var c = s[i]; if (c == '{') { i++; var d = new Dictionary<string, object>(); for (; ; ) { Skip(s, ref i); if (s[i] == '}') { i++; return d; } if (s[i] == ',') { i++; continue; } var k = (string)Value(s, ref i); Skip(s, ref i); if (s[i++] != ':') throw new FormatException(); d[k] = Value(s, ref i); } }
      if (c == '[') { i++; var l = new List<object>(); for (; ; ) { Skip(s, ref i); if (s[i] == ']') { i++; return l; } if (s[i] == ',') { i++; continue; } l.Add(Value(s, ref i)); } }
      if (c == '"') { var b = new StringBuilder(); for (i++; s[i] != '"'; i++) if (s[i] == '\\') { i++; if (s[i] == 'u') { b.Append((char)Convert.ToInt32(s.Substring(i + 1, 4), 16)); i += 4; } else b.Append(s[i] == 'n' ? '\n' : s[i]); } else b.Append(s[i]); i++; return b.ToString(); }
      var j = i; while (i < s.Length && ",]} \r\n\t".IndexOf(s[i]) < 0) i++; if (i == j) throw new FormatException(); var w = s.Substring(j, i - j); return w switch { "null" => null, "true" => true, "false" => false, _ => double.Parse(w, CultureInfo.InvariantCulture) };
    }
    static object Fit(object v, Type t) {
      if (v == null) return t.IsValueType ? Activator.CreateInstance(t) : null; if (t == typeof(string)) return v as string; if (t == typeof(bool)) return v is true; if (t.IsPrimitive) return v is double n ? Convert.ChangeType(n, t, CultureInfo.InvariantCulture) : Activator.CreateInstance(t);
      if (t == typeof(Dictionary<string, int>)) { var d = new Dictionary<string, int>(); if (v is Dictionary<string, object> m) foreach (var x in m) if (x.Value is double q) d[x.Key] = (int)q; return d; } if (t.IsArray) { var l = v as List<object> ?? new(); var a = Array.CreateInstance(t.GetElementType(), l.Count); for (var i = 0; i < l.Count; i++) a.SetValue(Fit(l[i], t.GetElementType()), i); return a; }
      var o = Activator.CreateInstance(t); if (o is IList li) { if (v is List<object> l) foreach (var x in l) li.Add(Fit(x, t.GetGenericArguments()[0])); return o; } if (v is Dictionary<string, object> f) foreach (var x in t.GetFields(BindingFlags.Public | BindingFlags.Instance)) if (f.TryGetValue(x.Name, out var q)) x.SetValue(o, Fit(q, x.FieldType)); return o;
    }
  }
  /// <summary>存档：写到临时文件再替换，断电也不会丢；坏了就用上一份</summary>
  public static class Save {
    static string At => Path.Combine(Settings.Folder, "profile.json");
#if UNITY_WEBGL && !UNITY_EDITOR
    [System.Runtime.InteropServices.DllImport("__Internal")] static extern void FogSync(); public static void Sync() => FogSync(); // 浏览器里的存档要主动写进 IndexedDB
#else
    public static void Sync() { }
#endif
    public static Profile Load() { foreach (var f in new[] { At, At + ".bak" }) try { if (File.Exists(f)) { var p = Office.Sanitize(Json.Read<Profile>(File.ReadAllText(f))); if (string.IsNullOrEmpty(p.key)) p.key = Guid.NewGuid().ToString("N"); Office.Refund(p); return p; } } catch (Exception e) { Debug.LogWarning($"存档读取失败 {f}: {e.Message}"); } return Office.Sanitize(new Profile()); }
    public static void Write(Profile p) { try { File.WriteAllText(At + ".tmp", Json.Write(p)); if (File.Exists(At)) File.Replace(At + ".tmp", At, At + ".bak"); else File.Move(At + ".tmp", At); Sync(); } catch (Exception e) { Debug.LogError($"存档写入失败: {e.Message}"); } }
  }
}
