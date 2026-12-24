using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UIElements;

namespace Fog {
  /// <summary>贴图与字体的导入规则</summary>
  public class Rules : AssetPostprocessor {
    static string[] linear; public override uint GetVersion() => 9;
    void OnPreprocessTexture() {
      var p = assetPath.Replace('\\', '/'); if (!p.StartsWith("Assets/Resources/Tex/")) return; var t = (TextureImporter)assetImporter; linear ??= File.ReadAllLines("Assets/Editor/linear.txt"); var id = p.Substring("Assets/Resources/Tex/".Length); id = id.Substring(0, id.LastIndexOf('.')); var ui = id.StartsWith("UI/") || id.StartsWith("Fx/");
      var lin = linear.Contains(id) || (id.StartsWith("Surf/") && !id.EndsWith("_c")) || id is "Ground/mask" or "Ground/ao"; t.textureType = TextureImporterType.Default; t.sRGBTexture = !lin; t.mipmapEnabled = !ui || id == "UI/icons"; t.anisoLevel = ui ? 1 : 8; t.wrapMode = ui || id.StartsWith("Ground/") || id.StartsWith("Art/") ? TextureWrapMode.Clamp : TextureWrapMode.Repeat; t.alphaIsTransparency = false; t.npotScale = TextureImporterNPOTScale.None; t.isReadable = id is "UI/cursor" or "UI/appicon" or "UI/appiconSmall"; t.maxTextureSize = 4096;
      t.textureCompression = ui ? TextureImporterCompression.Uncompressed : lin ? TextureImporterCompression.CompressedHQ : TextureImporterCompression.Compressed; if (id.StartsWith("Surf/")) { t.SetPlatformTextureSettings(new TextureImporterPlatformSettings { name = "WebGL", overridden = true, maxTextureSize = 1024, format = TextureImporterFormat.BC7 }); t.alphaSource = lin ? TextureImporterAlphaSource.None : TextureImporterAlphaSource.FromInput; t.textureCompression = TextureImporterCompression.CompressedHQ; } // 颜色图的 alpha 是高度
      if (id.StartsWith("UI/") && !t.isReadable) { t.mipmapEnabled = true; t.mipMapBias = -.5f; if (id == "UI/leather") t.wrapMode = TextureWrapMode.Repeat; if (id is "UI/desk" or "UI/kraken" or "UI/paper" or "UI/mapSheet" or "UI/mapSmall" or "UI/rosette" or "UI/vigEdge" or "UI/vigBlood" or "UI/vigMad" || id.StartsWith("UI/card")) t.textureCompression = TextureImporterCompression.CompressedHQ; } // 界面图按 2 倍画，低分辨率要靠多级贴图；大图压缩省显存
    }
  }
  public static class Setup {
    const string Scene = "Assets/Main.unity";
    /// <summary>生成工程设置、着色器清单、界面面板和启动场景。命令行：-executeMethod Fog.Setup.Run</summary>
    [MenuItem("雾港/初始化工程")] public static void Run() {
      PlayerSettings.companyName = "FogHarbor"; PlayerSettings.productName = "雾港"; PlayerSettings.bundleVersion = "3.4.0"; PlayerSettings.colorSpace = ColorSpace.Linear; PlayerSettings.gpuSkinning = true; PlayerSettings.enableFrameTimingStats = true; PlayerSettings.runInBackground = true; PlayerSettings.defaultIsNativeResolution = true; PlayerSettings.fullScreenMode = FullScreenMode.FullScreenWindow; PlayerSettings.resizableWindow = true; PlayerSettings.visibleInBackground = true; PlayerSettings.SplashScreen.showUnityLogo = false; PlayerSettings.SplashScreen.show = false; PlayerSettings.stripEngineCode = false;
      PlayerSettings.SetScriptingBackend(BuildTargetGroup.Standalone, ScriptingImplementation.Mono2x); PlayerSettings.SetApiCompatibilityLevel(BuildTargetGroup.Standalone, ApiCompatibilityLevel.NET_Standard); PlayerSettings.SetManagedStrippingLevel(BuildTargetGroup.Standalone, ManagedStrippingLevel.Disabled); PlayerSettings.SetGraphicsAPIs(BuildTarget.StandaloneWindows64, new[] { UnityEngine.Rendering.GraphicsDeviceType.Direct3D11 });
      var q = QualitySettings.names.Length; for (var i = 0; i < q; i++) { QualitySettings.SetQualityLevel(i); QualitySettings.shadows = ShadowQuality.Disable; QualitySettings.antiAliasing = 0; QualitySettings.anisotropicFiltering = AnisotropicFiltering.Enable; QualitySettings.vSyncCount = 1; QualitySettings.lodBias = 1; QualitySettings.skinWeights = SkinWeights.FourBones; QualitySettings.globalTextureMipmapLimit = 0; }
      { var big = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Resources/Tex/UI/appicon.png"); var small = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Resources/Tex/UI/appiconSmall.png"); if (big && small) PlayerSettings.SetIconsForTargetGroup(BuildTargetGroup.Standalone, PlayerSettings.GetIconSizesForTargetGroup(BuildTargetGroup.Standalone).Select(s => s > 48 ? big : small).ToArray()); } // 应用图标：exe、窗口左上角、任务栏
      Directory.CreateDirectory("Assets/Resources/UI"); var names = new[] { "City", "Ground", "Prop", "Skin", "Rim", "Xray", "Glow", "Tentacle", "Sea", "Sky", "Shadow", "Fx", "Post", "Hd" }; var list = names.Select(n => AssetDatabase.LoadAssetAtPath<Shader>($"Assets/Shaders/{n}.shader")).ToArray(); if (list.Any(s => !s)) throw new Exception("缺少着色器"); var so = AssetDatabase.LoadAssetAtPath<Shaders>("Assets/Resources/Shaders.asset"); if (!so) { so = ScriptableObject.CreateInstance<Shaders>(); AssetDatabase.CreateAsset(so, "Assets/Resources/Shaders.asset"); } so.list = list; EditorUtility.SetDirty(so);
      const string tss = "Assets/Resources/UI/Theme.tss"; if (!File.Exists(tss)) { File.WriteAllText(tss, "@import url(\"unity-theme://default\");\n"); AssetDatabase.ImportAsset(tss); } const string pa = "Assets/Resources/UI/Panel.asset"; var ps = AssetDatabase.LoadAssetAtPath<PanelSettings>(pa); if (!ps) { ps = ScriptableObject.CreateInstance<PanelSettings>(); AssetDatabase.CreateAsset(ps, pa); } ps.themeStyleSheet = AssetDatabase.LoadAssetAtPath<ThemeStyleSheet>(tss); ps.scaleMode = PanelScaleMode.ScaleWithScreenSize; ps.referenceResolution = new(1600, 900); ps.screenMatchMode = PanelScreenMatchMode.MatchWidthOrHeight; ps.match = .6f; EditorUtility.SetDirty(ps);
      var s = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); EditorSceneManager.SaveScene(s, Scene); EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(Scene, true) }; AssetDatabase.SaveAssets();
      foreach (var x in list) foreach (var m in ShaderUtil.GetShaderMessages(x)) Debug.Log($"[着色器] {x.name} {m.severity} {m.line}: {m.message}"); Debug.Log("工程初始化完成");
    }
    /// <summary>打包 Windows 版到 Build 目录。命令行：-executeMethod Fog.Setup.Build</summary>
    /// <summary>浏览器版：数据不打进包里，由房主在局域网里现发</summary>
    [MenuItem("雾港/打包浏览器版")] public static void BuildWeb() {
      Run(); var g = BuildTargetGroup.WebGL; PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.WebGL, false); PlayerSettings.SetGraphicsAPIs(BuildTarget.WebGL, new[] { UnityEngine.Rendering.GraphicsDeviceType.OpenGLES3 }); PlayerSettings.SetManagedStrippingLevel(g, ManagedStrippingLevel.Minimal); PlayerSettings.SetApiCompatibilityLevel(g, ApiCompatibilityLevel.NET_Standard); PlayerSettings.insecureHttpOption = InsecureHttpOption.AlwaysAllowed; PlayerSettings.WebGL.template = "PROJECT:Fog"; PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Gzip; PlayerSettings.WebGL.decompressionFallback = false; PlayerSettings.WebGL.dataCaching = false; PlayerSettings.WebGL.nameFilesAsHashes = true; PlayerSettings.WebGL.exceptionSupport = WebGLExceptionSupport.ExplicitlyThrownExceptionsOnly; PlayerSettings.WebGL.initialMemorySize = 512; PlayerSettings.WebGL.maximumMemorySize = 4096; PlayerSettings.WebGL.powerPreference = WebGLPowerPreference.HighPerformance; EditorUserBuildSettings.webGLBuildSubtarget = WebGLTextureSubtarget.DXT;
      var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { Scene }, locationPathName = "Build/web", target = BuildTarget.WebGL, options = BuildOptions.None }); Debug.Log($"打包结果 {r.summary.result} {r.summary.totalSize / 1e6:0}MB 错误 {r.summary.totalErrors}"); if (r.summary.result != BuildResult.Succeeded && Application.isBatchMode) { EditorApplication.Exit(3); return; }
      // 游戏数据由房主从自己的 StreamingAssets 里发，包里这份副本用不上
      var copy = "Build/web/StreamingAssets"; if (System.IO.Directory.Exists(copy)) System.IO.Directory.Delete(copy, true);
    }
    [MenuItem("雾港/打包 Windows 版")] public static void Build() { Run(); var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { Scene }, locationPathName = "Build/FogHarbor.exe", target = BuildTarget.StandaloneWindows64, options = BuildOptions.None }); Debug.Log($"打包结果 {r.summary.result} {r.summary.totalSize / 1e6:0}MB 错误 {r.summary.totalErrors}"); if (r.summary.result != BuildResult.Succeeded) { if (Application.isBatchMode) EditorApplication.Exit(3); } }
  }
}
