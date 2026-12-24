using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;

namespace Fog {
  [Serializable] public class P2 { public float x, z; public P2() { } public P2(float x, float z) { this.x = x; this.z = z; } public Vector3 At(float y = 0) => new(x, y, z); }
  [Serializable] public class ColData { public int t; public float[] p, q, d, v; }
  [Serializable] public class LootSpot { public float x, y, z, ry; public int tier; }
  [Serializable] public class PadData { public float x, y, z, vx, vy, vz, top; }
  [Serializable] public class LampData { public float x, y, z, i, r; public int c; public bool street; }
  [Serializable] public class Lair { public float x, z, r; public string[] kinds; }
  [Serializable] public class Place { public string n; public float x, z; }
  [Serializable] public class Smoke { public float x, y, z, s; }
  [Serializable] public class WorldData { public ColData[] cols; public string nav, light; public LootSpot[] loot; public PadData[] pads; public LampData[] lamps; public Lair[] lairs; public P2[] broken, spawns, extracts, dropSites; public Place[] places; public Smoke[] smoke; }

  /// <summary>雾港：边长 240 米，z 为负的一侧临海。碰撞与寻路数据由网页版导出，房主和客户端共用同一份</summary>
  public class World {
    public const int Half = 120; public const float Quay = -94; public const int Ground = 1 << 0, ActorLayer = 8; public static World I { get; private set; }
    public readonly WorldData d; public readonly Nav nav; readonly byte[] light;
    public static World Load() {
      if (I != null) return I; var d = JsonUtility.FromJson<WorldData>(Files.Text("world.json")); return I = new World(d);
    }
    World(WorldData d) {
      this.d = d; nav = new Nav(Half, Convert.FromBase64String(d.nav)); light = Convert.FromBase64String(d.light); var root = new GameObject("碰撞体"); UnityEngine.Object.DontDestroyOnLoad(root); Physics.gravity = Vector3.zero; Physics.IgnoreLayerCollision(ActorLayer, ActorLayer);
      foreach (var c in d.cols) { var g = new GameObject(); g.transform.SetParent(root.transform); g.transform.SetPositionAndRotation(new(c.p[0], c.p[1], c.p[2]), new(c.q[0], c.q[1], c.q[2], c.q[3])); g.isStatic = true; if (c.t == 1) g.AddComponent<BoxCollider>().size = new Vector3(c.d[0], c.d[1], c.d[2]) * 2; else { var m = g.AddComponent<MeshCollider>(); m.convex = true; m.sharedMesh = c.t == 9 ? Hull(c.v) : Cylinder(c.d[0], c.d[1]); } } Physics.SyncTransforms();
    }
    static Mesh Hull(float[] v) { var p = new Vector3[v.Length / 3]; for (var i = 0; i < p.Length; i++) p[i] = new(v[i * 3], v[i * 3 + 1], v[i * 3 + 2]); var t = new List<int>(); for (var i = 2; i < p.Length; i++) { t.Add(0); t.Add(i - 1); t.Add(i); } return new Mesh { vertices = p, triangles = t.ToArray() }; }
    static readonly Dictionary<(float, float), Mesh> cyl = new();
    static Mesh Cylinder(float r, float h) { if (cyl.TryGetValue((r, h), out var m)) return m; var n = r > 2 ? 24 : 12; var p = new List<Vector3>(); var t = new List<int>(); for (var i = 0; i < n; i++) { var a = i * Mathf.PI * 2 / n; p.Add(new(Mathf.Cos(a) * r, -h, Mathf.Sin(a) * r)); p.Add(new(Mathf.Cos(a) * r, h, Mathf.Sin(a) * r)); } for (var i = 0; i < n; i++) { int a = i * 2, b = (i + 1) % n * 2; t.AddRange(new[] { a, a + 1, b, b, a + 1, b + 1 }); if (i > 1) { t.AddRange(new[] { 0, a, a - 2, 1, a - 1, a + 1 }); } } return cyl[(r, h)] = new Mesh { vertices = p.ToArray(), triangles = t.ToArray() }; }

    public bool Lit(float x, float z) { int X = Mathf.FloorToInt(x + Half), Z = Mathf.FloorToInt(z + Half); return X >= 0 && Z >= 0 && X < Half * 2 && Z < Half * 2 && light[Z * Half * 2 + X] == 1; }
    public bool InLair(float x, float z) => Mathf.Abs(x) < 14 && Mathf.Abs(z - 60) < 16;
    public P2 Shore(float x) { x = Mathf.Clamp(x, -114, 104); return nav.RandomNear(x, Quay + 5, 0, 4) ?? new P2(x, Quay + 6); }
    public bool Ray(Vector3 o, Vector3 dir, float max, out RaycastHit h) => Physics.Raycast(o, dir, out h, max, Ground, QueryTriggerInteraction.Ignore);
    public bool Hits(Vector3 o, Vector3 dir, float max) => Physics.Raycast(o, dir, max, Ground, QueryTriggerInteraction.Ignore);
    public bool Sees(Vector3 a, Vector3 b) => !Physics.Linecast(a, b, Ground, QueryTriggerInteraction.Ignore);
    /// <summary>站在哪里能伸手够到这个箱子</summary>
    public P2 Approach(float x, float y, float z) { var top = new Vector3(x, y + .95f, z); foreach (var r in new[] { 1.3f, 1.7f }) for (var i = 0; i < 12; i++) { var a = i / 12f * Mathf.PI * 2; float px = x + Mathf.Cos(a) * r, pz = z + Mathf.Sin(a) * r; if (nav.IsFree(px, pz) && Sees(new(px, 1.4f, pz), top)) return new(px, pz); } return null; }
  }

  /// <summary>1 米网格 A*，只覆盖地面层</summary>
  public class Nav {
    readonly int half, n; readonly byte[] blocked; readonly float[] cost; readonly int[] prev; readonly uint[] mark, shut; uint stamp = 1; float[] hk = new float[1024]; int[] hv = new int[1024]; int hn;
    public Nav(int half, byte[] blocked) { this.half = half; n = half * 2; this.blocked = blocked; cost = new float[n * n]; prev = new int[n * n]; mark = new uint[n * n]; shut = new uint[n * n]; }
    int C(float v) => Mathf.Clamp(Mathf.FloorToInt(v + half), 0, n - 1); int Cell(float x, float z) => C(z) * n + C(x); P2 Point(int c) => new(c % n + .5f - half, c / n + .5f - half);
    public bool IsFree(float x, float z) => Mathf.Abs(x) < half && Mathf.Abs(z) < half && blocked[Cell(x, z)] == 0;
    int FreeCell(float x, float z) { var c = Cell(x, z); if (blocked[c] == 0) return c; int ci = c % n, cj = c / n; for (var r = 1; r < 14; r++) { int best = -1, bd = int.MaxValue; for (var dj = -r; dj <= r; dj++) for (var di = -r; di <= r; di++) { if (Math.Max(Math.Abs(di), Math.Abs(dj)) != r) continue; int i = ci + di, j = cj + dj; if (i < 0 || j < 0 || i >= n || j >= n || blocked[j * n + i] != 0) continue; var d = di * di + dj * dj; if (d < bd) { bd = d; best = j * n + i; } } if (best >= 0) return best; } return -1; }
    public P2 RandomNear(float x, float z, float rMin, float rMax) { for (var k = 0; k < 24; k++) { float a = Rng.F * Mathf.PI * 2, r = Rng.Range(rMin, rMax), px = x + Mathf.Cos(a) * r, pz = z + Mathf.Sin(a) * r; if (IsFree(px, pz)) return new(px, pz); } return null; }
    public bool ClearLine(float ax, float az, float bx, float bz) { var d = M.Hyp(bx - ax, bz - az); var s = Mathf.CeilToInt(d / .25f); for (var i = 1; i <= s; i++) if (!IsFree(ax + (bx - ax) * i / s, az + (bz - az) * i / s)) return false; return true; }
    void Push(float k, int v) { if (hn == hk.Length) { Array.Resize(ref hk, hn * 2); Array.Resize(ref hv, hn * 2); } var i = hn++; while (i > 0) { var p = (i - 1) >> 1; if (hk[p] <= k) break; hk[i] = hk[p]; hv[i] = hv[p]; i = p; } hk[i] = k; hv[i] = v; }
    int Pop() { var top = hv[0]; hn--; if (hn > 0) { var k = hk[hn]; var v = hv[hn]; var i = 0; for (; ; ) { var c = i * 2 + 1; if (c >= hn) break; if (c + 1 < hn && hk[c + 1] < hk[c]) c++; if (hk[c] >= k) break; hk[i] = hk[c]; hv[i] = hv[c]; i = c; } hk[i] = k; hv[i] = v; } return top; }
    public List<P2> Path(Vector3 from, P2 to) => Path(from.x, from.z, to.x, to.z); public List<P2> Path(Vector3 from, Vector3 to) => Path(from.x, from.z, to.x, to.z);
    public List<P2> Path(float fx, float fz, float tx, float tz) {
      int s = FreeCell(fx, fz), g = FreeCell(tx, tz); var o = new List<P2>(); if (s < 0 || g < 0) return o; stamp++; int gi = g % n, gj = g / n; float H(int c) { int a = Math.Abs(c % n - gi), b = Math.Abs(c / n - gj); return (Math.Max(a, b) + .414f * Math.Min(a, b)) * 1.15f; }
      hn = 0; Push(H(s), s); cost[s] = 0; prev[s] = -1; mark[s] = stamp;
      while (hn > 0) {
        var c = Pop(); if (c == g) break; if (shut[c] == stamp) continue; shut[c] = stamp; int ci = c % n, cj = c / n;
        for (var dj = -1; dj <= 1; dj++) for (var di = -1; di <= 1; di++) { int i = ci + di, j = cj + dj; if ((di == 0 && dj == 0) || i < 0 || j < 0 || i >= n || j >= n) continue; var m = j * n + i; if (blocked[m] != 0 || (di != 0 && dj != 0 && (blocked[cj * n + i] != 0 || blocked[j * n + ci] != 0))) continue; var nc = cost[c] + (di != 0 && dj != 0 ? 1.414f : 1); if (mark[m] == stamp && nc >= cost[m]) continue; cost[m] = nc; prev[m] = c; mark[m] = stamp; Push(nc + H(m), m); }
      }
      if (s != g && mark[g] != stamp) return o; var raw = new List<P2>(); for (var c = g; c != -1; c = prev[c]) raw.Add(Point(c)); raw.Reverse(); var k = 0; while (k < raw.Count - 1) { var j = Math.Min(raw.Count - 1, k + 28); while (j > k + 1 && !ClearLine(raw[k].x, raw[k].z, raw[j].x, raw[j].z)) j--; o.Add(raw[j]); k = j; } return o.Count > 0 ? o : raw;
    }
  }
  public static class M {
    public static float Hyp(float a, float b) => Mathf.Sqrt(a * a + b * b); public static float Flat(Vector3 a, Vector3 b) => Hyp(a.x - b.x, a.z - b.z); public static float Wrap(float a) => Mathf.Atan2(Mathf.Sin(a), Mathf.Cos(a)); public static Vector3 Y(this Vector3 v, float y) => new(v.x, y, v.z); public static Vector3 Up(this Vector3 v, float y) => new(v.x, v.y + y, v.z);
    public static Vector3 Dir(float yaw, float pitch = 0) { var c = Mathf.Cos(pitch); return new(Mathf.Sin(yaw) * c, Mathf.Sin(pitch), Mathf.Cos(yaw) * c); }
  }
}
