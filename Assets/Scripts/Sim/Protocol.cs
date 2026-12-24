using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text;
using UnityEngine;

namespace Fog {
  public class RoomOpts { public string mode = "coop"; public int bots = 6, diff = 1; public bool open = true; }
  public class RoomInfo { public string code, host, mode; public int n, max, bots, diff; public bool playing; }
  public class BoxInfo { public int id, tier, kind; public string name; public Vector3 p; public float ry; public bool empty; public BoxInfo Copy() => (BoxInfo)MemberwiseClone(); } // kind 0 固定箱 1 遗物袋 2 降临祭品
  public class AgentInfo { public int id, team, ml; public string name, hero; public bool bot; }
  public class MemberInfo { public string name, hero, state; public int level, ml, side; public bool host, you; }
  public class Score { public string name, hero; public bool bot, isOut, you; public int value, kills; public Score Copy() => (Score)MemberwiseClone(); }
  [Flags] public enum Flag { cloak = 1, invul = 2, ult = 4, reveal = 8, ally = 16, slow = 32, block = 64, charge = 128, rage = 256, stun = 512, beam = 1024, root = 2048, low = 4096 }
  /// <summary>怪物标记：1 蓄力中 2 已惊醒 4 跟踪中 8 透视 16 扑击中 32 力竭 64 蓄力扑击 128 即将命中（弹反提示）</summary>
  public class Pose { public int id, fl, mk, kind; public Vector3 p; public float yaw, pitch, hp; }
  public class SelfState { public FighterState f; public float hp, shield, armor, mhp, mshield, marmor, san, dread, med, medMax, ex, exMax, xp, relicT, relicCd, gate; public int kills, lv, mk, bf; public bool inv; }
  public class JobState { public string id; public int n; public bool done; public JobState Copy() => (JobState)MemberwiseClone(); }
  public class WallInfo { public int id; public Vector3 p; public float yaw, hp, left; public bool ally; }
  public class ZoneInfo { public int id; public string k; public Vector3 p; public float r, left; public bool ally; }
  public class HitInfo { public Vector3 p; public int n, k; public HitInfo() { } public HitInfo(Vector3 p, float n, int k) { this.p = p; this.n = Mathf.RoundToInt(n); this.k = k; } } // k 0 普通 1 重击 2 击杀 3 被挡 4 治疗

  public abstract class Msg { }
  // ---------- 客户端 → 房主 ----------
  public class Hello : Msg { public Profile p; } public class OpMsg : Msg { public Op op; } public class Solo : Msg { public int diff; public bool drill; public string mate; } public class Create : Msg { } public class Leave : Msg { } public class StartReq : Msg { } public class Side : Msg { public int n; } public class OptsMsg : Msg { public RoomOpts o; }
  public class CmdMsg : Msg { public Cmd c; } public class OpenBox : Msg { public int id; } public class CloseBox : Msg { } public class Take : Msg { public int u; } public class Use : Msg { public int u; } public class Toss : Msg { public int u; } public class Pick : Msg { public int i; } public class Reroll : Msg { } public class Pause : Msg { public bool on; } public class Quit : Msg { } public class Ping : Msg { public double c; }
  // ---------- 房主 → 客户端 ----------
  public class ErrorMsg : Msg { public string m; } public class Pong : Msg { public double c; } public class ProfileMsg : Msg { public Profile p; } public class LeftMsg : Msg { } public class Joined : Msg { public string code; public bool solo; }
  public class LobbyMsg : Msg { public List<MemberInfo> members; public bool playing; public RoomOpts opts; public List<Score> last; }
  public class StartMsg : Msg { public int ml, q, id; public string hero, mode; public float x, z, wait; public bool solo, drill; public List<AgentInfo> agents; public List<BoxInfo> boxes; public List<WallInfo> walls; public List<ZoneInfo> zones; public List<Vector3> ext; public Dictionary<string, int> tal; }
  public class AgentAdd : Msg { public AgentInfo a; } public class Go : Msg { } public class Snap : Msg { public double ts; public int ack, sp; public float left; public SelfState me; public List<Pose> ps, ms; public List<Vector3> mk; }
  public class Inv : Msg { public Gear gear; public float armor; public List<Item> bag; public int cap; } public class BoxMsg : Msg { public int id, hidden; public string name; public List<Item> items; } public class Shut : Msg { } public class BoxAdd : Msg { public BoxInfo b; } public class BoxSet : Msg { public int id; public bool empty; }
  public class AugMsg : Msg { public int lv, pending, rerolls; public List<string> own, choices; } public class Act : Msg { public int id, n; public string k; public Vector3 p; } public class OrbMsg : Msg { public int n, id, k, tg; public Vector3 p, v; } public class OrbEnd : Msg { public int n; public Vector3 p; } public class BeamMsg : Msg { public int id; public Vector3 to; public bool heal; }
  public class HitMsg : Msg { public List<HitInfo> hits; } public class Hurt : Msg { public Vector3 p; public int n, b; } public class ReactMsg : Msg { public string k; public Vector3 p; public int n; public bool me, co; } public class Pop : Msg { public string m; public int c; }
  public class Ear : Msg { public int s; public string k; public float x, z, d; public int h; } public class Trail : Msg { public List<Vector4> l; } public class ChainMsg : Msg { public Vector3 a, b; } public class JobsMsg : Msg { public List<JobState> j; } public class Rumor : Msg { public string id; public float x, z; } public class Toll : Msg { public Vector3 p; public float left; } public class Cry : Msg { public string k, m; public float x, z; }
  public class Boom : Msg { public Vector3 p; public float r; public string k; } public class WallMsg : Msg { public WallInfo w; } public class WallSet : Msg { public int id; public float hp; } public class ZoneMsg : Msg { public ZoneInfo z; } public class FxMsg : Msg { public string k; public Vector3 p; public int id; }
  public class Gone : Msg { public int id, you; public bool dead; public Vector3 p; public string a, b, h; } public class MonGone : Msg { public int id; public Vector3 p; public string kind; } public class Note : Msg { public string m; public int c; public bool big; } public class ThreatMsg : Msg { public int n; } public class DropMsg : Msg { public float x, z, eta; }
  public class Over : Msg { public bool win; public string reason; public List<string> items, augs; public int kills, mons; public float time; public Settle settle; }

  /// <summary>消息的二进制编码：按字段反射，双方版本必须一致</summary>
  public static class Wire {
    static readonly Type[] types = typeof(Msg).Assembly.GetTypes().Where(t => t.IsSubclassOf(typeof(Msg))).OrderBy(t => t.Name, StringComparer.Ordinal).ToArray(); static readonly Dictionary<Type, FieldInfo[]> cache = new();
    /// <summary>协议指纹：版本不同的客户端连不进来</summary>
    public static readonly int Version = types.SelectMany(t => Fields(t).Select(f => t.Name + f.Name + f.FieldType.Name)).Aggregate(17, (h, s) => s.Aggregate(h, (a, c) => a * 31 + c));
    static FieldInfo[] Fields(Type t) => cache.TryGetValue(t, out var f) ? f : cache[t] = t.GetFields(BindingFlags.Public | BindingFlags.Instance).OrderBy(x => x.Name, StringComparer.Ordinal).ToArray();
    public static byte[] Pack(Msg m) { var s = new MemoryStream(); var w = new BinaryWriter(s, Encoding.UTF8); w.Write((byte)Array.IndexOf(types, m.GetType())); foreach (var f in Fields(m.GetType())) Put(w, f.FieldType, f.GetValue(m)); return s.ToArray(); }
    public static Msg Unpack(byte[] b) { var r = new BinaryReader(new MemoryStream(b), Encoding.UTF8); var t = types[r.ReadByte()]; var m = (Msg)Activator.CreateInstance(t); foreach (var f in Fields(t)) f.SetValue(m, Get(r, f.FieldType)); return m; }
    static void Put(BinaryWriter w, Type t, object v) {
      if (t == typeof(int)) w.Write((int)v); else if (t == typeof(float)) w.Write((float)v); else if (t == typeof(bool)) w.Write((bool)v); else if (t == typeof(double)) w.Write((double)v); else if (t == typeof(Vector3)) { var a = (Vector3)v; w.Write(a.x); w.Write(a.y); w.Write(a.z); } else if (t == typeof(Vector4)) { var a = (Vector4)v; w.Write(a.x); w.Write(a.y); w.Write(a.z); w.Write(a.w); }
      else { w.Write(v != null); if (v == null) return; if (t == typeof(string)) w.Write((string)v); else if (t.IsArray) { var a = (Array)v; w.Write(a.Length); foreach (var x in a) Put(w, t.GetElementType(), x); } else if (v is Dictionary<string, int> d) { w.Write(d.Count); foreach (var x in d) { w.Write(x.Key); w.Write(x.Value); } } else if (v is System.Collections.IList l) { w.Write(l.Count); foreach (var x in l) Put(w, t.GetGenericArguments()[0], x); } else foreach (var f in Fields(t)) Put(w, f.FieldType, f.GetValue(v)); }
    }
    static int Len(BinaryReader r) { var n = r.ReadInt32(); if (n < 0 || n > 4096) throw new InvalidDataException(); return n; }
    static object Get(BinaryReader r, Type t) {
      if (t == typeof(int)) return r.ReadInt32(); if (t == typeof(float)) return r.ReadSingle(); if (t == typeof(bool)) return r.ReadBoolean(); if (t == typeof(double)) return r.ReadDouble(); if (t == typeof(Vector3)) return new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle()); if (t == typeof(Vector4)) return new Vector4(r.ReadSingle(), r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
      if (!r.ReadBoolean()) return null; if (t == typeof(string)) return r.ReadString(); if (t.IsArray) { var a = Array.CreateInstance(t.GetElementType(), Len(r)); for (var i = 0; i < a.Length; i++) a.SetValue(Get(r, t.GetElementType()), i); return a; }
      if (t == typeof(Dictionary<string, int>)) { var d = new Dictionary<string, int>(); for (var n = Len(r); n > 0; n--) { var k = r.ReadString(); d[k] = r.ReadInt32(); } return d; } var o = Activator.CreateInstance(t); if (o is System.Collections.IList l) { for (var n = Len(r); n > 0; n--) l.Add(Get(r, t.GetGenericArguments()[0])); return o; } foreach (var f in Fields(t)) f.SetValue(o, Get(r, f.FieldType)); return o;
    }
  }
}
