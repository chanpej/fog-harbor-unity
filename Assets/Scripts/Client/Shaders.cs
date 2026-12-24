using System.Linq;
using UnityEngine;

namespace Fog {
  /// <summary>用到的全部着色器。放进一个资源里引用着，打包时才不会被剔除</summary>
  public class Shaders : ScriptableObject { public Shader[] list; public Shader Get(string n) => list.First(s => s.name.EndsWith("/" + n)); }
}
