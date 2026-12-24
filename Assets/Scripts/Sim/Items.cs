using System;
using System.Collections.Generic;
using System.Linq;

namespace Fog {
  public class ItemDef { public string id, name, icon, kind, desc, charm, relic, gain, curse; public int size, value, rarity; public float weight, mad, power; }
  public class RelicDef { public string id, name, icon, gain, curse; public float cd, mad; public int value; }
  public class CharmDef { public string id, name, icon; public float[] v; public Func<float, string> text; }
  /// <summary>身上穿的：两枚护符、护甲、背包、禁忌遗物</summary>
  public class Gear { public string[] c = new string[2]; public string armor, pack, r; public Gear Copy() => new() { c = (string[])c.Clone(), armor = armor, pack = pack, r = r }; public IEnumerable<string> All() => new[] { c[0], c[1], armor, pack, r }.Where(x => x != null); }
  public class Item { public int u; public string id; public int dur = -1; public Item() { } public Item(int u, string id, int dur = -1) { this.u = u; this.id = id; this.dur = dur; } }

  public static class Items {
    public static readonly string[] RarityName = { "寻常", "稀有", "诡秘", "禁忌" }, Groups = { "gear", "use", "loot" }; public static readonly int[] RarityColor = { 0xa9a392, 0x5fa3c7, 0xa874d8, 0xe0912f };
    public static readonly Dictionary<string, string> GroupName = new() { ["gear"] = "装备", ["use"] = "补给", ["loot"] = "财物" }, GroupIcon = new() { ["gear"] = "🗡️", ["use"] = "🩹", ["loot"] = "💰" };
    public static readonly Dictionary<string, string> Slot = new() { ["charm"] = "护符", ["armor"] = "护甲", ["pack"] = "背包", ["relic"] = "遗物", ["med"] = "治疗", ["tonic"] = "理智", ["loot"] = "财物" };
    static string Pct(float v) => $"{Math.Round(v * 100)}%";
    public static readonly Dictionary<string, CharmDef> Charms = new CharmDef[] {
      new() { id = "edge", name = "磨刀石护符", icon = "🔪", v = new[] { .05f, .08f, .12f, .17f }, text = v => $"伤害 +{Pct(v)}" }, new() { id = "cog", name = "发条护符", icon = "🕰️", v = new[] { .06f, .09f, .13f, .18f }, text = v => $"技能与位移冷却 -{Pct(v)}" }, new() { id = "heart", name = "铁心护符", icon = "❤️", v = new[] { 15f, 26, 40, 60 }, text = v => $"最大生命 +{v}" },
      new() { id = "mind", name = "银铃护符", icon = "🔔", v = new[] { .12f, .2f, .3f, .45f }, text = v => $"理智流失 -{Pct(v)}" }, new() { id = "wind", name = "鸦羽护符", icon = "🪶", v = new[] { .03f, .045f, .06f, .08f }, text = v => $"移速 +{(v * 100).ToString("0.#")}%" } }.ToDictionary(c => c.id);
    public static readonly string[] CharmIds = Charms.Keys.ToArray();
    /// <summary>禁忌遗物：同时只能执掌一件。cd 大于 0 的按 T 主动使用</summary>
    public static readonly Dictionary<string, RelicDef> Relics = new RelicDef[] {
      new() { id = "bell", name = "溺亡者之钟", icon = "🔔", gain = "在脚下敲响幻钟，8 秒内把 35 米内的怪物引过去", curse = "每隔 45 秒左右会自己响一次", cd = 28, value = 1500, mad = 5 }, new() { id = "eye", name = "无瞳之眼", icon = "👁️", gain = "看穿墙壁，看见 24 米内的一切活物", curse = "理智上限降为 60", value = 1900, mad = 4 },
      new() { id = "mask", name = "苍白面具", icon = "🎭", gain = "怪物把你当成同类，4 米外不会攻击你", curse = "出手会暴露 8 秒；无法使用急救包", value = 2100, mad = 6 }, new() { id = "glass", name = "逆流沙漏", icon = "⏳", gain = "回到 4 秒前的位置与生命", curse = "每次使用失去 15 点理智", cd = 40, value = 2200, mad = 4 },
      new() { id = "tide", name = "潮汐之心", icon = "🌊", gain = "在黑暗中伤害 +40%", curse = "在灯光下伤害 -25%，且灯光不再安抚你", value = 1700, mad = 5 }, new() { id = "ember", name = "不熄的火种", icon = "🔥", gain = "黑暗不再侵蚀你，理智缓慢恢复", curse = "一切都能从更远处看见你", value = 1600 },
      new() { id = "key", name = "银钥匙", icon = "🗝️", gain = "站定 5 秒打开一道门，立刻带着东西离开", curse = "只能用一次；门会吞掉背包里一半的东西", cd = 1, value = 2600, mad = 6 }, new() { id = "goat", name = "黑山羊之种", icon = "🐐", gain = "每次击杀恢复 35 生命与 6 理智", curse = "护盾不再自动恢复", value = 1800, mad = 5 } }.ToDictionary(r => r.id);
    public static readonly string[] RelicIds = Relics.Keys.ToArray();
    public static readonly List<ItemDef> List = Build(); public static readonly Dictionary<string, ItemDef> All = List.ToDictionary(i => i.id);
    static List<ItemDef> Build() {
      var l = new List<ItemDef>(); void L(string id, string name, string icon, int size, int value, int rarity, float weight, string desc, float mad = 0) => l.Add(new() { id = id, name = name, icon = icon, size = size, value = value, rarity = rarity, weight = weight, desc = desc, mad = mad, kind = "loot" });
      void G(string id, string name, string icon, int size, int value, int rarity, string kind, float weight, float power, string desc) => l.Add(new() { id = id, name = name, icon = icon, size = size, value = value, rarity = rarity, kind = kind, weight = weight, power = power, desc = desc });
      L("gear", "黄铜齿轮", "⚙️", 1, 45, 0, 24, "还带着机油的余温"); L("candle", "鲸油蜡烛", "🕯️", 1, 70, 0, 20, "烧起来有海的味道"); L("goblet", "银高脚杯", "🏆", 2, 170, 0, 12, "杯底刻着没人认识的字"); L("watch", "停摆的怀表", "⌚", 1, 280, 1, 9, "永远停在 3 点 33 分", 1); L("page", "古籍残页", "📜", 1, 340, 1, 7, "墨迹偶尔会动", 3); L("idol", "黄金小像", "🗿", 1, 720, 2, 3, "看久了，它会换表情", 5);
      L("pearl", "深海黑珍珠", "🦪", 2, 1150, 2, 2, "贴近耳边能听到潮声", 7); L("heartbox", "跳动的木匣", "🫀", 3, 1700, 2, 1.3f, "千万别打开", 9); L("tome", "无名之书", "📕", 2, 3200, 3, .5f, "你不记得自己是怎么拿到它的", 16);
      G("medkit", "急救包", "🩹", 1, 90, 0, "med", 13, 0, "恢复 90 生命"); G("tonic", "镇定剂", "🧪", 1, 100, 0, "tonic", 13, 0, "恢复 45 理智"); G("armor1", "硬皮大衣", "🧥", 2, 210, 0, "armor", 4, 40, "护甲 40"); G("armor2", "黄铜胸甲", "🛡️", 2, 540, 1, "armor", 3, 75, "护甲 75"); G("armor3", "深潜重甲", "🤿", 2, 1550, 2, "armor", 1, 110, "护甲 110"); G("pack1", "医生皮包", "👜", 2, 250, 0, "pack", 3, 4, "背包 +4 格"); G("pack2", "远征行囊", "🧳", 3, 920, 2, "pack", 1, 9, "背包 +9 格");
      foreach (var r in Relics.Values) l.Add(new() { id = "r_" + r.id, name = r.name, icon = r.icon, size = 2, value = r.value, rarity = 3, kind = "relic", relic = r.id, desc = $"得：{r.gain}\n失：{r.curse}", gain = r.gain, curse = r.curse, mad = r.mad });
      float[] drop = { 3.2f, 2.2f, 1.1f, .35f }; int[] cost = { 230, 520, 1080, 2200 }; foreach (var c in Charms.Values) for (var r = 0; r < 4; r++) l.Add(new() { id = c.id + r, name = c.name, icon = c.icon, size = 1, value = cost[r], rarity = r, kind = "charm", weight = drop[r], charm = c.id, desc = c.text(c.v[r]), mad = r == 3 ? 3 : 0 }); return l;
    }
    public static bool Is(string id) => id != null && All.ContainsKey(id);
    public static string RelicOf(string id) => id != null && All.TryGetValue(id, out var d) ? d.relic : null;
    public static int Value(IEnumerable<string> ids) => ids.Sum(i => All[i].value);
    public static float Madness(IEnumerable<string> ids) => ids.Sum(i => All[i].mad);
    public static int BuyPrice(string id) => (int)Math.Round(All[id].value * 1.6 / 10, MidpointRounding.AwayFromZero) * 10;
    public static readonly string[] Shop = { "medkit", "tonic", "armor1", "armor2", "pack1", "edge0", "cog0", "heart0", "mind0", "wind0", "edge2", "cog2", "heart2", "mind2", "wind2", "armor3", "pack2" };
    static readonly float[] boost = { 1, 2.1f, 3.6f, 5.5f };
    /// <summary>tier 0 普通 1 高级 2 核心 3 降临/首领</summary>
    public static List<string> Roll(int tier, int count = -1) {
      if (count < 0) count = 1 + Rng.Int(2 + Math.Min(tier, 2)); var w = List.Select(d => d.weight * (float)Math.Pow(boost[d.rarity], tier)).ToArray(); var total = w.Sum(); var o = new List<string>();
      for (var k = 0; k < count; k++) { var r = Rng.F * total; var i = 0; while (i < List.Count - 1 && (r -= w[i]) > 0) i++; o.Add(List[i].id); } return o;
    }
    public static string GroupOf(string id) { var k = All[id].kind; return k == "loot" ? "loot" : k == "med" || k == "tonic" ? "use" : "gear"; }
    /// <summary>格子上的一行效果</summary>
    public static string Brief(string id) { var d = All[id]; return d.kind switch { "relic" => Relics[d.relic].cd > 1 ? "按 T 使用" : Relics[d.relic].cd > 0 ? "按 T · 一次性" : "持续生效", "pack" => $"+{d.power} 格", "med" => "生命 +90", "tonic" => "理智 +45", _ => d.desc.Replace("技能与位移冷却", "冷却").Replace("最大生命", "生命") }; }
    /// <summary>和身上穿的比：new 有空位，up 更好，same 差不多，down 更差；不能装备的返回 null</summary>
    public static (string k, string old)? Versus(string id, Gear w) {
      var d = All[id]; if (GroupOf(id) != "gear") return null; if (d.kind == "relic") return w.r != null ? ("same", w.r) : ("new", null);
      string a = w.c[0], b = w.c[1], old = d.kind == "armor" ? w.armor : d.kind == "pack" ? w.pack : a == null || b == null ? null : All[a].rarity <= All[b].rarity ? a : b; if (old == null) return ("new", null);
      float S(string x) => d.kind == "charm" ? All[x].rarity : All[x].power; var n = S(id) - S(old); return (n > 0 ? "up" : n < 0 ? "down" : "same", old);
    }
  }
  public static class Rng {
    static Random r = new(); public static void Seed(int s) => r = new Random(s);
    public static float F => (float)r.NextDouble(); public static int Int(int n) => n <= 0 ? 0 : r.Next(n); public static float Range(float a, float b) => a + F * (b - a); public static bool Chance(float p) => F < p;
    public static T Pick<T>(IReadOnlyList<T> l) => l[Int(l.Count)]; public static List<T> Shuffle<T>(IEnumerable<T> l) { var a = l.ToList(); for (var i = a.Count - 1; i > 0; i--) { var j = Int(i + 1); (a[i], a[j]) = (a[j], a[i]); } return a; }
  }
}
