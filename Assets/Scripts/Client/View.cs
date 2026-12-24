using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

namespace Fog {
  /// <summary>渲染管线：不透明场景 → 遮蔽与角色影子 → 体积雾 → 特效 → 时域抗锯齿 → 双手 → 泛光与色调映射</summary>
  public class View : MonoBehaviour {
    public Camera main, hands, output; Material post; RenderTexture color, depth, full, fulld, fog, fog2, half, occ, occ2, dof; readonly RenderTexture[] hist = new RenderTexture[2], bloom = new RenderTexture[5]; CommandBuffer pre, end; int w, h, frame; float avg = .016f, hold = 3; bool fresh = true; Matrix4x4 pvp = Matrix4x4.identity; Vector2 jit;
    public float hurt, exposure = 1, mad, punch, scale = 1, focus, focusR = 4; public string quality = "auto"; public int off; // 测试用：按位关掉 1 遮蔽 2 角色影子 4 倒影 8 抗锯齿 16 光柱 32 地面起伏
    /// <summary>集成显卡：默认用省一档的效果</summary>
#if UNITY_WEBGL && !UNITY_EDITOR
    [System.Runtime.InteropServices.DllImport("__Internal")] static extern string FogGpu(); static readonly string Gpu = FogGpu();
#else
    static readonly string Gpu = SystemInfo.graphicsDeviceName;
#endif
    public static readonly bool Weak = System.Text.RegularExpressions.Regex.IsMatch(Gpu, @"Intel.*(HD|Iris|Graphics)|Radeon\(TM\) (Vega|Graphics)|Vega \d", System.Text.RegularExpressions.RegexOptions.IgnoreCase) && !Gpu.Contains("Arc(TM) A");
    int Tier => quality == "high" ? 2 : quality == "medium" ? 1 : quality == "low" ? 0 : Weak ? 1 : 2; bool On(int bit, int tier) => (off & bit) == 0 && Tier >= tier;
    public static View Make() {
      var g = new GameObject("镜头"); DontDestroyOnLoad(g); var v = g.AddComponent<View>(); v.main = g.AddComponent<Camera>(); Setup(v.main, 0, CameraClearFlags.Skybox, ~(1 << 9), .05f, 700); var a = new GameObject("双手镜头"); a.transform.SetParent(g.transform, false); v.hands = a.AddComponent<Camera>(); Setup(v.hands, 1, CameraClearFlags.Depth, 1 << 9, .01f, 10); v.hands.fieldOfView = 56; var b = new GameObject("输出"); b.transform.SetParent(g.transform, false); v.output = b.AddComponent<Camera>(); Setup(v.output, 2, CameraClearFlags.SolidColor, 0, .1f, 1); b.AddComponent<Final>().v = v; g.AddComponent<AudioListener>(); v.post = new(Resources.Load<Shaders>("Shaders").Get("Post")) { hideFlags = HideFlags.DontUnloadUnusedAsset }; v.pre = new() { name = "遮蔽与雾" }; v.end = new() { name = "抗锯齿" }; v.main.AddCommandBuffer(CameraEvent.BeforeForwardAlpha, v.pre); v.main.AddCommandBuffer(CameraEvent.AfterForwardAlpha, v.end); return v;
    }
    static void Setup(Camera c, int d, CameraClearFlags f, int mask, float near, float far) { c.depth = d; c.clearFlags = f; c.cullingMask = mask; c.nearClipPlane = near; c.farClipPlane = far; c.allowMSAA = false; c.allowHDR = true; c.renderingPath = RenderingPath.Forward; c.backgroundColor = Color.black; c.useOcclusionCulling = false; }
    void Resize() {
      foreach (var t in new[] { color, depth, full, fulld, fog, fog2, half, occ, occ2, dof }.Concat(hist).Concat(bloom)) if (t) { t.Release(); Destroy(t); } w = Screen.width; h = Screen.height; int pw = Mathf.Max(16, (int)(w * scale)), ph = Mathf.Max(16, (int)(h * scale)); const RenderTextureFormat F = RenderTextureFormat.RGB111110Float; RenderTexture T(int x, int y, RenderTextureFormat f, int d = 0) { var r = new RenderTexture(Mathf.Max(1, x), Mathf.Max(1, y), d, f, RenderTextureReadWrite.Linear) { filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.DontUnloadUnusedAsset }; r.Create(); return r; }
      color = T(pw, ph, F); depth = T(pw, ph, RenderTextureFormat.Depth, 32); depth.filterMode = FilterMode.Point; fog = T(pw / 4, ph / 4, RenderTextureFormat.ARGBHalf); fog2 = T(pw / 4, ph / 4, RenderTextureFormat.ARGBHalf); half = T(pw / 2, ph / 2, RenderTextureFormat.RFloat); half.filterMode = FilterMode.Point; occ = T(pw / 2, ph / 2, RenderTextureFormat.RG16); occ2 = T(pw / 2, ph / 2, RenderTextureFormat.RG16); dof = T(pw / 2, ph / 2, RenderTextureFormat.ARGBHalf); full = T(w, h, F); fulld = T(w, h, RenderTextureFormat.Depth, 24); for (var i = 0; i < 2; i++) hist[i] = T(w, h, RenderTextureFormat.ARGBHalf); for (var i = 0; i < 5; i++) bloom[i] = T(w >> (i + 2), h >> (i + 2), F); fresh = true; two[0] = two[1] = null;
      main.SetTargetBuffers(color.colorBuffer, depth.depthBuffer); hands.SetTargetBuffers(full.colorBuffer, fulld.depthBuffer); foreach (var c in new[] { main, hands }) c.aspect = w / (float)h; // 双手直接画在全分辨率上
    }
    double gpu; float tried, cool = 8; readonly FrameTiming[] ft = new FrameTiming[1];
    /// <summary>自动分辨率：掉帧就降；显卡确实有余量才升。开着垂直同步时帧间隔看不出余量，所以看显卡实际耗时；拿不到耗时（浏览器）就隔一阵试一次，撑不住退回来并延长冷却</summary>
    void Adapt(float dt) {
      avg += (dt - avg) * .04f; FrameTimingManager.CaptureFrameTimings(); if (FrameTimingManager.GetLatestTimings(1, ft) > 0 && ft[0].gpuFrameTime > .1) gpu += (Math.Min(ft[0].gpuFrameTime, 50) - gpu) * .03; tried += dt; if ((hold -= dt) > 0) return;
      if (avg > .0178f && scale > .5f) { scale = Mathf.Max(.5f, scale - .08f); hold = 1.6f; w = 0; cool = tried < 12 ? Mathf.Min(cool * 2, 90) : 8; }
      else if (scale < 1 && tried > cool && avg < .0171f && (gpu > 0 ? gpu * Math.Pow((scale + .05) / scale, 1.2) < 13.2 : true)) { scale = Mathf.Min(1, scale + .05f); hold = 2.5f; tried = 0; w = 0; }
    }
    static Vector4 Texel(Texture t) => new(1f / t.width, 1f / t.height, t.width, t.height);
    static void Pass(CommandBuffer cb, Material m, int pass, RenderTargetIdentifier to) { cb.SetRenderTarget(to); cb.DrawProcedural(Matrix4x4.identity, m, pass, MeshTopology.Triangles, 3); }
    // 深度贴图不能一边采样一边绑着：每一步只绑颜色，最后再把深度绑回来
    void Build() {
      var cur = hist[frame & 1]; var old = hist[~frame & 1]; pre.Clear(); pre.SetGlobalTexture("_Dep", depth); bool ao = On(1, 1), cap = On(2, 1);
      pre.SetGlobalTexture("_HZ", half); pre.SetGlobalVector("_HZ_TexelSize", Texel(half)); Pass(pre, post, 9, half); if (ao || cap) { Pass(pre, post, 10, occ); pre.SetGlobalTexture("_MainTex2", occ); Pass(pre, post, 11, occ2); pre.SetGlobalTexture("_AoTex", occ2); Pass(pre, post, 12, color); }
      Pass(pre, post, 6, fog); pre.SetGlobalTexture("_FogA", fog); pre.SetGlobalVector("_FogA_TexelSize", Texel(fog)); Pass(pre, post, 7, fog2); pre.SetGlobalTexture("_FogTex", fog2); pre.SetGlobalVector("_FogTex_TexelSize", Texel(fog2)); Pass(pre, post, 8, color); pre.SetRenderTarget(color.colorBuffer, depth.depthBuffer);
      end.Clear(); end.SetGlobalTexture("_Dep", depth); end.SetGlobalTexture("_MainTex2", color); if (On(8, 1)) { end.SetGlobalTexture("_Hist", old); end.SetGlobalVector("_Hist_TexelSize", Texel(old)); end.SetGlobalVector("_Jit", jit); end.SetGlobalVector("_In", new(color.width, color.height, 1f / color.width, 1f / color.height)); end.SetRenderTarget(two[frame & 1] ??= new RenderTargetIdentifier[] { cur, full }, full); end.DrawProcedural(Matrix4x4.identity, post, 13, MeshTopology.Triangles, 3); } else { Pass(end, post, 14, cur); Pass(end, post, 14, full); } end.SetGlobalTexture("_Prev", cur); end.SetRenderTarget(color.colorBuffer, depth.depthBuffer);
    }
    public void Rebuild() => w = 0;
    readonly RenderTargetIdentifier[][] two = new RenderTargetIdentifier[2][];
    static float Halton(int i, int b) { float f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i /= b; } return r; }
    // 只在渲染的那一刻错开投影，界面标签用的投影不受影响
    void OnPreCull() { if (!color || !On(8, 1)) return; var p = main.projectionMatrix; p.m02 -= jit.x * 2 / color.width; p.m12 -= jit.y * 2 / color.height; main.projectionMatrix = p; } void OnPostRender() => main.ResetProjectionMatrix();
    readonly Vector4[] ca = new Vector4[8], cb8 = new Vector4[8];
    public void Prepare(float dt) {
      if (quality == "auto" && dt < .2f) Adapt(dt); else { var s = quality == "high" ? 1 : quality == "medium" ? .77f : quality == "low" ? .6f : scale; if (s != scale) { scale = s; w = 0; } }
      if (w != Screen.width || h != Screen.height) Resize(); frame++; var P = main.projectionMatrix; var p = GL.GetGPUProjectionMatrix(P, false); var vp = p * main.worldToCameraMatrix; jit = new(Halton(frame % 16 + 1, 2) - .5f, Halton(frame % 16 + 1, 3) - .5f); Shader.SetGlobalMatrix("_IVP", vp.inverse); Shader.SetGlobalMatrix("_PVP", fresh ? vp : pvp); pvp = vp; Shader.SetGlobalFloat("_RimK", 1 / exposure); Shader.SetGlobalFloat("_Frame", On(8, 1) ? frame % 8 : 0);
      Shader.SetGlobalVector("_Pj", new(1 / P.m00, 1 / P.m11, 1f / color.width, 1f / color.height)); post.SetFloat("_AoK", On(1, 1) ? 1 : 0); post.SetFloat("_Shaft", On(16, 1) ? 1 : 0); post.SetFloat("_Rst", fresh ? 1 : 0); Shader.SetGlobalFloat("_SsrN", fresh || !On(4, 1) ? 0 : Tier > 1 ? 18 : 10); Shader.SetGlobalFloat("_Pom", !On(32, 1) ? 0 : Tier > 1 ? 14 : 7); fresh = false;
      if ((off & 64) != 0) hands.enabled = false; var c = main.transform.position; var n = 0; if (On(2, 1)) foreach (var b in Body.All.Where(b => b.root && b.root.gameObject.activeInHierarchy && b.Shade(dt)).OrderBy(b => (b.root.position - c).sqrMagnitude).Take(Tier > 1 ? 8 : 5)) { if ((b.root.position - c).sqrMagnitude > 900) break; var q = b.root.position; ca[n] = new(q.x, q.y, q.z, b.Tall); cb8[n++] = new(b.lightDir.x, b.lightDir.y, b.lightDir.z, b.lightK); } Shader.SetGlobalInt("_CapN", n); Shader.SetGlobalVectorArray("_CapA", ca); Shader.SetGlobalVectorArray("_CapB", cb8); Build();
    }
    public void Output(RenderTexture dst) {
      if ((off & 128) != 0) Graphics.Blit(Texture2D.blackTexture, bloom[0]); else { Graphics.Blit(full, bloom[0], post, 3); for (var i = 1; i < 5; i++) Graphics.Blit(bloom[i - 1], bloom[i], post, 15); for (var i = 4; i > 0; i--) { post.SetVector("_Dir", new(i == 4 ? .9f : 1, 0)); Graphics.Blit(bloom[i], bloom[i - 1], post, 16); } }
      if (focus > 0) { post.SetVector("_Dir", new(focus, focusR)); Graphics.Blit(full, dof, post, 17); post.SetTexture("_Dof", dof); } post.SetFloat("_Dofk", focus > 0 ? 1 : 0);
      post.SetTexture("_Bloom", bloom[0]); post.SetFloat("_Hurt", hurt); post.SetFloat("_Ex", exposure); post.SetFloat("_Mad", mad); post.SetFloat("_Pun", punch); post.SetFloat("_Shp", On(8, 1) ? .16f + Mathf.Max(0, 1 / scale - 1) * .12f : Mathf.Min(.2f, Mathf.Max(0, 1 / scale - 1) * .35f)); if ((off & 256) != 0) Graphics.Blit(full, dst); else Graphics.Blit(full, dst, post, 5);
    }
    /// <summary>调试：看某张中间图在九个点上的数值</summary>
    public string Probe() { string One(string n, RenderTexture t) { var q = RenderTexture.GetTemporary(3, 3, 0, RenderTextureFormat.ARGBFloat, RenderTextureReadWrite.Linear); var f = t.filterMode; t.filterMode = FilterMode.Point; Graphics.Blit(t, q); t.filterMode = f; var old = RenderTexture.active; RenderTexture.active = q; var x = new Texture2D(3, 3, TextureFormat.RGBAFloat, false, true); x.ReadPixels(new(0, 0, 3, 3), 0, 0); RenderTexture.active = old; RenderTexture.ReleaseTemporary(q); var o = n; foreach (var c in x.GetPixels()) o += $" [{c.r:0.0000} {c.g:0.0000} {c.b:0.0000} {c.a:0.000}]"; Destroy(x); return o; } return One("color", color) + "\n" + One("half", half) + "\n" + One("occ", occ2) + "\n" + One("fog2", fog2) + "\n" + One("hist", hist[0]); }
  }
  /// <summary>最后一台镜头什么都不画，只把合成好的画面放到屏幕上</summary>
  public class Final : MonoBehaviour { public View v; void OnRenderImage(RenderTexture s, RenderTexture d) => v.Output(d); }
}
