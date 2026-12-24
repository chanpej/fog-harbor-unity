using System.Collections.Generic;
using UnityEngine;

namespace Fog {
  /// <summary>键鼠输入的唯一入口；自动测试时可以注入虚拟按键</summary>
  public static class Inp {
    public static readonly HashSet<KeyCode> fake = new(); static readonly HashSet<KeyCode> was = new(), now = new(); public static bool auto; public static Vector2 look;
    public static bool Held(KeyCode k) => auto ? fake.Contains(k) : Input.GetKey(k); public static bool Down(KeyCode k) => auto ? now.Contains(k) && !was.Contains(k) : Input.GetKeyDown(k);
    /// <summary>鼠标移动的原始计数</summary>
    public static Vector2 Mouse { get { if (auto) { var v = look; look = default; return v; } return new Vector2(Input.GetAxisRaw("Mouse X"), Input.GetAxisRaw("Mouse Y")) * 20; } }
    public static void Tick() { if (!auto) return; was.Clear(); was.UnionWith(now); now.Clear(); now.UnionWith(fake); }
    public static bool Locked { get => auto ? lockd : Real; set { lockd = value; if (auto) return; Cursor.lockState = value ? CursorLockMode.Locked : CursorLockMode.None; Cursor.visible = !value; } } static bool lockd; /// <summary>浏览器里按 Esc 会先解开鼠标，游戏收不到按键：靠这个知道该暂停了</summary>
    public static bool Lost { get { if (auto || !lockd) { had = false; return false; } if (Real) { had = true; return false; } if (!had) return false; had = false; lockd = false; return true; } } static bool had;
#if UNITY_WEBGL && !UNITY_EDITOR
    [System.Runtime.InteropServices.DllImport("__Internal")] static extern int FogLocked(); static bool Real => FogLocked() != 0; // Unity 在浏览器里不会及时更新锁定状态，直接问浏览器
#else
    static bool Real => Cursor.lockState == CursorLockMode.Locked;
#endif
  }
}
