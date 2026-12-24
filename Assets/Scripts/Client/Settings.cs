using System;
using System.IO;
using UnityEngine;

namespace Fog {
  [Serializable] public class Settings {
    public float sens = 1, fov = 95, fx = .7f, music = .45f, bob = .3f, rim = .4f; public string quality = "auto", ip = ""; public bool numbers = true, fps, ears = true, full = true, tips;
    public static Settings I = Load(); static string File_ => Path.Combine(Folder, "settings.json");
    /// <summary>存档目录；自动测试时用命令行 -save 指到别处，不动玩家的存档</summary>
    public static string Folder { get { var a = Environment.GetCommandLineArgs(); var i = Array.IndexOf(a, "-save"); var d = i >= 0 && i + 1 < a.Length ? a[i + 1] : Application.persistentDataPath; Directory.CreateDirectory(d); return d; } }
    static Settings Load() { try { return JsonUtility.FromJson<Settings>(File.ReadAllText(File_)) ?? new(); } catch { return new(); } } public void Save() { try { File.WriteAllText(File_, JsonUtility.ToJson(this)); Fog.Save.Sync(); } catch { } }
  }
}
