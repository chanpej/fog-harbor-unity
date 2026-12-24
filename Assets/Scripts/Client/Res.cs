using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;

namespace Fog {
  [Serializable] public class AttrData { public string k; public int[] v; }
  [Serializable] public class MeshData { public string name; public AttrData[] attrs; public int[] idx; }
  [Serializable] public class MatData { public string name, map, nor, rm, em; public float[] color, emissive; public float rough, metal, eK, alpha, cut; public bool blend, two, vc; }
  [Serializable] public class PartData { public int mesh, mat; public float[] at, basic; }
  [Serializable] public class LodData { public PartData[] parts; }
  [Serializable] public class BlockData { public float x0, z0, x1, z1; public int near, mid, far; }
  [Serializable] public class LooseData { public string kind, tex; public int mesh; public float from, to, x, z; public bool cast; }
  [Serializable] public class GrassData { public int mesh, mat; public float[] at, tint; }
  [Serializable] public class HerdData { public float far; public float[] at; public LodData[] lods; }
  [Serializable] public class SetData { public string name; public PartData[] parts; }
  [Serializable] public class PackHead { public MeshData[] meshes; public MatData[] mats; public BlockData[] blocks; public LooseData[] loose; public GrassData[] grass; public HerdData[] herds; public SetData[] sets; public int tentacle; }
  [Serializable] public class SkyHead { public int w, h; public float[] a, b, g; }

  /// <summary>网页版导出的一个数据包。three.js 是右手系，读入时把 z 取反、三角形反向</summary>
  public class Pack {
    public readonly PackHead head; readonly byte[] raw; readonly Dictionary<int, Mesh> cache = new();
    public Pack(string name) { head = JsonUtility.FromJson<PackHead>(Files.Text(name + ".json")); raw = Files.Bytes(name + ".bin"); Files.Free(name + ".bin"); }
    float[] Read(int[] v) { int n = v[1] * v[2], at = v[0]; var o = new float[n]; switch (v[3]) { case 0: Buffer.BlockCopy(raw, at, o, 0, n * 4); break; case 1: for (var i = 0; i < n; i++) o[i] = Mathf.HalfToFloat(BitConverter.ToUInt16(raw, at + i * 2)); break; case 2: for (var i = 0; i < n; i++) o[i] = v[4] == 1 ? Mathf.Max((sbyte)raw[at + i] / 127f, -1) : (sbyte)raw[at + i]; break; case 3: for (var i = 0; i < n; i++) o[i] = v[4] == 1 ? raw[at + i] / 255f : raw[at + i]; break; } return o; }
    public float[] Floats(int at, int n) { var o = new float[n]; Buffer.BlockCopy(raw, at, o, 0, n * 4); return o; }
    /// <summary>keep 为真时把绑定姿势下的位置和法线存进 uv1、uv2，给三向贴图用</summary>
    public Mesh Get(int id, bool keep = false, Matrix4x4[] bind = null) {
      var key = id * 2 + (bind != null ? 1 : 0); if (cache.TryGetValue(key, out var old)) return old; var d = head.meshes[id]; var m = new Mesh { name = d.name }; Vector3[] P = null, N = null; float[] si = null, sw = null; int n = 0;
      foreach (var a in d.attrs) {
        var f = Read(a.v); n = a.v[1]; var s = a.v[2];
        switch (a.k) {
          case "position": P = new Vector3[n]; for (var i = 0; i < n; i++) P[i] = new(f[i * s], f[i * s + 1], -f[i * s + 2]); m.indexFormat = n > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16; m.vertices = P; break;
          case "normal": N = new Vector3[n]; for (var i = 0; i < n; i++) N[i] = new(f[i * s], f[i * s + 1], -f[i * s + 2]); break;
          case "uv": { var u = new Vector2[n]; for (var i = 0; i < n; i++) u[i] = new(f[i * s], f[i * s + 1]); m.uv = u; break; }
          case "aC": { var c = new Color32[n]; Color32 B(int i) => new(raw[a.v[0] + i * 4], raw[a.v[0] + i * 4 + 1], raw[a.v[0] + i * 4 + 2], raw[a.v[0] + i * 4 + 3]); for (var i = 0; i < n; i++) c[i] = B(i); m.colors32 = c; break; }
          case "color": { var c = new Color[n]; for (var i = 0; i < n; i++) c[i] = new(f[i * s], f[i * s + 1], f[i * s + 2], s > 3 ? f[i * s + 3] : 1); m.colors = c; break; }
          case "aL": case "aH": { var u = new Vector3[n]; for (var i = 0; i < n; i++) u[i] = new(f[i * s], f[i * s + 1], f[i * s + 2]); m.SetUVs(a.k == "aL" ? 1 : 2, u); break; }
          case "skinIndex": si = f; break; case "skinWeight": sw = f; break;
        }
      }
      var t = new int[d.idx != null && d.idx.Length > 0 ? d.idx[1] : P.Length]; if (d.idx != null && d.idx.Length > 0) for (var i = 0; i < t.Length; i++) t[i] = d.idx[2] == 1 ? BitConverter.ToUInt16(raw, d.idx[0] + i * 2) : BitConverter.ToInt32(raw, d.idx[0] + i * 4); else for (var i = 0; i < t.Length; i++) t[i] = i; for (var i = 0; i < t.Length; i += 3) (t[i + 1], t[i + 2]) = (t[i + 2], t[i + 1]); m.triangles = t;
      if (N != null) m.normals = N; else { m.RecalculateNormals(); N = m.normals; } if (keep) { m.SetUVs(1, P); m.SetUVs(2, N); }
      if (bind != null) { var w = new BoneWeight[n]; for (var i = 0; i < n; i++) w[i] = new() { boneIndex0 = (int)si[i * 4], boneIndex1 = (int)si[i * 4 + 1], boneIndex2 = (int)si[i * 4 + 2], boneIndex3 = (int)si[i * 4 + 3], weight0 = sw[i * 4], weight1 = sw[i * 4 + 1], weight2 = sw[i * 4 + 2], weight3 = sw[i * 4 + 3] }; m.boneWeights = w; m.bindposes = bind; m.bounds = new(new(0, 1, 0), Vector3.one * 5); }
      m.UploadMeshData(true); return cache[key] = m;
    }
    /// <summary>three.js 按列存的矩阵</summary>
    public static Matrix4x4 Mat(float[] e, int at = 0) { var m = new Matrix4x4(); for (var c = 0; c < 4; c++) for (var r = 0; r < 4; r++) m[r, c] = e[at + c * 4 + r] * ((r == 2) != (c == 2) ? -1 : 1); return m; }
    Material[] mats; public Material Material(int i) { mats ??= new Material[head.mats.Length]; return mats[i] ??= Make(head.mats[i]); }
    static Material Make(MatData d) {
      var glass = System.Text.RegularExpressions.Regex.IsMatch(d.name, "glass|flame|lamps?_", System.Text.RegularExpressions.RegexOptions.IgnoreCase) && d.emissive[0] > 0; var m = new Material(Res.Shader("Prop")) { name = d.name, enableInstancing = true }; var grass = d.name.StartsWith("grass");
      m.SetVector("_Color", new(d.color[0], d.color[1], d.color[2], 1)); if (d.map != "") m.SetTexture("_MainTex", Res.Tex(d.map)); if (d.rm != "") m.SetTexture("_RM", Res.Tex(d.rm)); if (d.em != "") m.SetTexture("_Em", Res.Tex(d.em)); if (d.nor != "") m.SetTexture("_Nor", Res.Tex(d.nor)); m.SetVector("_Flags", new(d.nor != "" ? 1 : 0, d.vc ? 1 : 0, 0, grass ? 1 : 0)); m.SetFloat("_Rough", d.rough); m.SetFloat("_Metal", d.metal); m.SetVector("_Emi", new Vector4(d.emissive[0], d.emissive[1], d.emissive[2]) * d.eK); m.SetFloat("_Cut", grass ? .35f : d.cut); m.SetFloat("_Cull", d.two || grass ? 0 : 2);
      if (glass) { m.SetFloat("_Alpha", Mathf.Max(d.alpha, .8f)); } return m;
    }
  }
  public static class Res {
    static readonly Dictionary<string, Texture2D> tex = new(); static readonly Dictionary<string, Shader> sh = new();
    public static Texture2D Tex(string n) => tex.TryGetValue(n, out var t) ? t : tex[n] = Resources.Load<Texture2D>("Tex/" + n);
    public static Shader Shader(string n) => sh.TryGetValue(n, out var s) ? s : sh[n] = Resources.Load<Shaders>("Shaders").Get(n);
    public static Material Mat(string shader) => new(Shader(shader)) { enableInstancing = shader == "Prop" };
    public static Color Hex(int c, float k = 1) { var o = new Color((c >> 16 & 255) / 255f, (c >> 8 & 255) / 255f, (c & 255) / 255f).linear * k; o.a = 1; return o; } public static Color Srgb(int c, float a = 1) => new((c >> 16 & 255) / 255f, (c >> 8 & 255) / 255f, (c & 255) / 255f, a);
    static Mesh quad, sphere, cyl, disc; const float TAU = Mathf.PI * 2;
    public static Mesh Quad => quad ??= new() { vertices = new Vector3[] { new(-.5f, -.5f), new(.5f, -.5f), new(.5f, .5f), new(-.5f, .5f) }, normals = new[] { Vector3.back, Vector3.back, Vector3.back, Vector3.back }, uv = new Vector2[] { new(0, 0), new(1, 0), new(1, 1), new(0, 1) }, triangles = new[] { 0, 2, 1, 0, 3, 2 } };
    public static Mesh Sphere { get { if (sphere) return sphere; var p = new List<Vector3>(); var t = new List<int>(); const int a = 28, b = 18; for (var j = 0; j <= b; j++) for (var i = 0; i <= a; i++) { float u = i * TAU / a, v = j * Mathf.PI / b; p.Add(new(Mathf.Cos(u) * Mathf.Sin(v), Mathf.Cos(v), Mathf.Sin(u) * Mathf.Sin(v))); } for (var j = 0; j < b; j++) for (var i = 0; i < a; i++) { int q = j * (a + 1) + i, r = q + a + 1; t.AddRange(new[] { q, q + 1, r, q + 1, r + 1, r }); } return sphere = new() { vertices = p.ToArray(), normals = p.ToArray(), triangles = t.ToArray() }; } }
    /// <summary>单位圆柱侧面，y 从 0 到 1，uv.y 随高度增加</summary>
    public static Mesh Tube { get { if (cyl) return cyl; var p = new List<Vector3>(); var nn = new List<Vector3>(); var u = new List<Vector2>(); var t = new List<int>(); const int a = 40; for (var i = 0; i <= a; i++) { var q = i * TAU / a; for (var j = 0; j < 2; j++) { p.Add(new(Mathf.Cos(q), j, Mathf.Sin(q))); nn.Add(new(Mathf.Cos(q), 0, Mathf.Sin(q))); u.Add(new(i / (float)a, j)); } } for (var i = 0; i < a; i++) t.AddRange(new[] { i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2 }); return cyl = new() { vertices = p.ToArray(), normals = nn.ToArray(), uv = u.ToArray(), triangles = t.ToArray() }; } }
    /// <summary>上下半径不同的圆柱侧面</summary>
    public static Mesh Cone(float top, float bottom) { var p = Tube.vertices; for (var i = 0; i < p.Length; i++) { var r = p[i].y > .5f ? top : bottom; p[i] = new(p[i].x * r, p[i].y, p[i].z * r); } return new() { vertices = p, normals = Tube.normals, uv = Tube.uv, triangles = Tube.triangles }; }
    public static Mesh Disc { get { if (disc) return disc; const int a = 48; var p = new Vector3[a + 1]; var u = new Vector2[a + 1]; var t = new int[a * 3]; var nn = new Vector3[a + 1]; u[0] = new(.5f, .5f); nn[0] = Vector3.up; for (var i = 0; i < a; i++) { var q = i * TAU / a; p[i + 1] = new(Mathf.Cos(q), 0, Mathf.Sin(q)); u[i + 1] = new(.5f + p[i + 1].x * .5f, .5f + p[i + 1].z * .5f); nn[i + 1] = Vector3.up; t[i * 3] = 0; t[i * 3 + 1] = (i + 1) % a + 1; t[i * 3 + 2] = i + 1; } return disc = new() { vertices = p, uv = u, normals = nn, triangles = t }; } }
    public static Material Fx(int mode, Color c, float k = 1, bool alpha = false) { var m = Mat("Fx"); m.SetFloat("_Mode", mode + .5f); m.SetVector("_Tint", c); m.SetFloat("_K", k); if (alpha) { m.SetFloat("_Src", (float)BlendMode.SrcAlpha); m.SetFloat("_Dst", (float)BlendMode.OneMinusSrcAlpha); } if (mode == 3 || mode == 8 || mode == 10) { m.SetFloat("_Dst", 0); m.SetFloat("_Z", 1); } return m; }
    public static GameObject Obj(string name, Mesh m, Material mat, Transform parent = null) { var g = new GameObject(name); g.transform.SetParent(parent, false); g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = mat; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; return g; }
  }
}
