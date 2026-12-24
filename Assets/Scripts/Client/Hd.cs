using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

namespace Fog {
  /// <summary>高清模型：每个模型一个文件夹（mesh.json、mesh.bin、若干 dds），直接从硬盘读取，由 Tools/hd/fog.py 导出。
  /// 缺了哪个就退回原来的模型。测试时用 -hd 指定别的目录</summary>
  public class Hd {
    [Serializable] public class LodHead { public int n, t, at; public bool skin, col; public float lod; }
    [Serializable] public class PartHead { public string name; public int mat; public LodHead[] lods; public float[] box; public float far; }
    [Serializable] public class MatHead { public string name, c, n, m, e; public float[] color, emissive; public float rough = 1, metal = 1, cut, alpha = 1, sheen, wet, bump = 1; public bool two; }
    [Serializable] public class Head { public string skel, bind; public string[] bones; public PartHead[] parts; public MatHead[] mats; public float[] at; }
    public readonly Head head; public readonly string id, dir; readonly byte[] raw; readonly Dictionary<(int, int), Mesh> meshes = new(); readonly Dictionary<int, Material> mats = new(); static readonly Dictionary<string, Hd> cache = new(); static readonly Dictionary<string, Texture2D> tex = new(); static string root;
    static string Root { get { if (root != null) return root; var a = Environment.GetCommandLineArgs(); var i = Array.IndexOf(a, "-hd"); return root = i >= 0 && i + 1 < a.Length ? a[i + 1] : "hd"; } }
    public static Hd Get(string id) { if (cache.TryGetValue(id, out var h)) return h; var d = Path.Combine(Root, id); try { h = Files.Has(Path.Combine(d, "mesh.json")) ? new Hd(id, d) : null; } catch (Exception e) { Debug.LogError($"高清模型 {id} 读取失败：{e.Message}"); h = null; } return cache[id] = h; }
    Hd(string id, string d) { this.id = id; dir = d; head = JsonUtility.FromJson<Head>(Files.Text(Path.Combine(d, "mesh.json"))); raw = Files.Bytes(Path.Combine(d, "mesh.bin")); }
    T[] Block<T>(ref int at, int n, int size) where T : struct { var o = new T[n]; var h = System.Runtime.InteropServices.GCHandle.Alloc(o, System.Runtime.InteropServices.GCHandleType.Pinned); System.Runtime.InteropServices.Marshal.Copy(raw, at, h.AddrOfPinnedObject(), n * size); h.Free(); at += n * size; return o; }
    public Mesh Get(int part, int lod, Matrix4x4[] bind = null) {
      var P = head.parts[part]; lod = Mathf.Min(lod, P.lods.Length - 1); if (meshes.TryGetValue((part, lod), out var m)) return m; var l = P.lods[lod]; var at = l.at; m = new Mesh { name = $"{id}/{P.name}{lod}", indexFormat = l.n > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16, hideFlags = HideFlags.DontUnloadUnusedAsset };
      var p = Block<Vector3>(ref at, l.n, 12); var nn = Block<Vector3>(ref at, l.n, 12); m.vertices = p; m.normals = nn; m.tangents = Block<Vector4>(ref at, l.n, 16); m.uv = Block<Vector2>(ref at, l.n, 8); if (l.col) m.colors32 = Block<Color32>(ref at, l.n, 4);
      if (l.skin) { var b = Block<Color32>(ref at, l.n, 4); var w = Block<Vector4>(ref at, l.n, 16); var o = new BoneWeight[l.n]; for (var i = 0; i < l.n; i++) o[i] = new() { boneIndex0 = b[i].r, boneIndex1 = b[i].g, boneIndex2 = b[i].b, boneIndex3 = b[i].a, weight0 = w[i].x, weight1 = w[i].y, weight2 = w[i].z, weight3 = w[i].w }; m.boneWeights = o; m.bindposes = bind; m.SetUVs(1, p); m.SetUVs(2, nn); }
      m.triangles = Block<int>(ref at, l.t, 4); if (l.skin) m.bounds = new(new(0, 1, 0), Vector3.one * 5); else m.RecalculateBounds(); m.UploadMeshData(true); return meshes[(part, lod)] = m;
    }
    /// <summary>共享材质；要单独调参数的先复制一份</summary>
    public Material Mat(int i) {
      if (mats.TryGetValue(i, out var m)) return m; var d = head.mats[i]; m = new(Res.Shader("Hd")) { name = id + "/" + d.name, enableInstancing = true, hideFlags = HideFlags.DontUnloadUnusedAsset }; void T(string k, string f, bool lin) { if (!string.IsNullOrEmpty(f)) m.SetTexture(k, Tex(Path.Combine(dir, f), lin)); } T("_MainTex", d.c, false); T("_Nor", d.n, true); T("_RM", d.m, true); T("_Em", d.e, false); Vector4 V(float[] f, float x) => f != null && f.Length >= 3 ? new(f[0], f[1], f[2], 1) : new(x, x, x, 1);
      m.SetVector("_Color", V(d.color, 1)); m.SetVector("_Emi", V(d.emissive, string.IsNullOrEmpty(d.e) ? 0 : 1)); m.SetFloat("_Rough", d.rough); m.SetFloat("_Metal", d.metal); m.SetFloat("_Cut", d.cut); m.SetFloat("_Cull", d.two ? 0 : 2); m.SetFloat("_Sheen", d.sheen); m.SetFloat("_Fish", d.wet); m.SetFloat("_Bump", string.IsNullOrEmpty(d.n) ? 0 : d.bump); if (d.alpha < 1) { Body.Fade(m, 1 - d.alpha); m.renderQueue = 2995; } return mats[i] = m;
    }
    /// <summary>集显和主内存共用带宽：场景道具少读最大的一级，占用降到四分之一；角色、武器、双手、建筑不降</summary>
    static bool Trim(string f) => View.Weak && System.Text.RegularExpressions.Regex.IsMatch(f, @"[\\/](herd|loot)_[^\\/]*[\\/]");
    static Texture2D Tex(string f, bool lin) {
      if (tex.TryGetValue(f, out var t)) return t; var b = Files.Bytes(f); Files.Free(f); int I(int o) => BitConverter.ToInt32(b, o); int h = I(12), w = I(16), mips = Mathf.Max(1, I(28)), at = 128; TextureFormat fmt; var four = System.Text.Encoding.ASCII.GetString(b, 84, 4); if (four == "DX10") { at = 148; fmt = I(128) switch { 98 or 99 => TextureFormat.BC7, 83 => TextureFormat.BC5, 80 => TextureFormat.BC4, 71 or 72 => TextureFormat.DXT1, 77 or 78 => TextureFormat.DXT5, var x => throw new Exception($"{f} 的格式 {x} 不支持") }; } else fmt = four switch { "DXT1" => TextureFormat.DXT1, "DXT5" => TextureFormat.DXT5, "BC5U" or "ATI2" => TextureFormat.BC5, "BC4U" => TextureFormat.BC4, _ => throw new Exception($"{f} 的格式 {four} 不支持") };
      if (Trim(f) && w >= 2048 && mips > 1) { at += w * h / (fmt is TextureFormat.DXT1 or TextureFormat.BC4 ? 2 : 1); w /= 2; h /= 2; mips--; }
      t = new(w, h, fmt, mips, lin) { name = Path.GetFileName(f), anisoLevel = f.Contains("fp_") || f.Contains("wpn_") || f.Contains("char_") || f.Contains("mon_") ? 2 : View.Weak ? 4 : 8, wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear, hideFlags = HideFlags.DontUnloadUnusedAsset }; var d = new byte[b.Length - at]; Buffer.BlockCopy(b, at, d, 0, d.Length); t.LoadRawTextureData(d); t.Apply(false, true); return tex[f] = t;
    }
    /// <summary>摆一份静态模型；返回根节点</summary>
    public Transform Place(Transform parent, List<Material> own = null, int layer = 0, int lod = 0) {
      var g = new GameObject(id).transform; g.SetParent(parent, false); for (var i = 0; i < head.parts.Length; i++) { var m = Mat(head.parts[i].mat); if (own != null) { m = new(m); own.Add(m); } Res.Obj(head.parts[i].name, Get(i, lod), m, g).layer = layer; } return g;
    }
    /// <summary>有骨骼的模型：每个部件一个渲染器</summary>
    public List<(SkinnedMeshRenderer r, Mesh[] l, Material m)> Skin(Rig rig, Transform parent) {
      var bind = head.bones.Select(Rig.Bind).ToArray(); var o = new List<(SkinnedMeshRenderer, Mesh[], Material)>(); for (var i = 0; i < head.parts.Length; i++) { var k = i; var P = head.parts[i]; var l = Enumerable.Range(0, 3).Select(x => Get(k, x, bind)).ToArray(); var g = new GameObject(P.name); g.transform.SetParent(parent, false); var r = g.AddComponent<SkinnedMeshRenderer>(); r.sharedMesh = l[0]; r.bones = head.bones.Select(b => rig.bone[b]).ToArray(); r.rootBone = rig.root; r.localBounds = new(new(0, 1, 0), Vector3.one * 4); r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; o.Add((r, l, new Material(Mat(P.mat)))); } return o;
    }
  }
}
