using System;
using System.Collections.Generic;
using System.Linq;

namespace Fog {
  /// <summary>四种印记：命中叠层，两种不同的印记碰在一起会触发反应</summary>
  public enum School { blood, fire, curse, steam }
  public class SchoolDef { public string name, icon, mark, does; public int color; }
  public class ReactDef { public string id, name, desc; public School a, b; public int color; public float dmg; }
  public class Augment { public string id, tier, icon, name, desc, hero; public School? school; }
  public class Talent { public string id, branch, icon, name, desc; public int tier, max; }
  /// <summary>所有加成最后都落到这一张表上</summary>
  public class Mods { public float hp, shield, shieldDelay, speed, dmg, atk, reach, shiftCd, skillCd, ultRate, medTime, medHeal, search, extract, calm, charge, punchCd, sneak, xp; public int airJumps, shiftMax, skillMax, mag, bag, volley; public bool ghost, twin, ultOn; }

  public static class Build {
    public const float MarkTime = 6, Vuln = .04f, ReactGap = 1, Combo = 1.5f, Burst = 42, Spill = 4.5f; public const int MarkMax = 5, SetOne = 1, SetTwo = 2, SetFour = 4, Every = 3; public static readonly float[] Dot = { 3.2f, 4.2f, 0, 0 };
    public static readonly School[] Schools = { School.blood, School.fire, School.curse, School.steam };
    public static readonly SchoolDef[] SchoolDefs = { new() { name = "血祭", icon = "🩸", color = 0xe0404a, mark = "血痕", does = "持续流血" }, new() { name = "炉火", icon = "🔥", color = 0xff8a2a, mark = "灼烧", does = "持续灼烧" }, new() { name = "深渊", icon = "🐙", color = 0xa86aff, mark = "诅咒", does = "每层受到的伤害 +4%" }, new() { name = "汽轮", icon = "⚙️", color = 0x6fd0dc, mark = "汽蚀", does = "3 层减速，叠满 5 层过压爆裂" } };
    public static SchoolDef Of(School s) => SchoolDefs[(int)s];
    public static readonly Dictionary<string, School> Native = new() { ["warden"] = School.blood, ["rivet"] = School.steam, ["binder"] = School.curse, ["lantern"] = School.fire };
    public static readonly ReactDef[] Reacts = {
      new() { id = "boil", a = School.blood, b = School.fire, name = "沸血", color = 0xff5a30, dmg = 34, desc = "血液沸腾，目标越残，伤害越高" }, new() { id = "rite", a = School.blood, b = School.curse, name = "献祭", color = 0xe050c0, dmg = 38, desc = "造成伤害，并为你和附近队友恢复生命与理智" }, new() { id = "rend", a = School.blood, b = School.steam, name = "撕裂", color = 0xff8a90, dmg = 16, desc = "所有血痕一次爆开，层数越多越痛" },
      new() { id = "ghost", a = School.fire, b = School.curse, name = "鬼火", color = 0x9a7aff, dmg = 40, desc = "炸开幽焰，把诅咒传给周围的敌人" }, new() { id = "blast", a = School.fire, b = School.steam, name = "蒸汽爆", color = 0xffd8a0, dmg = 46, desc = "大范围爆炸，震飞并打断敌人" }, new() { id = "bind", a = School.curse, b = School.steam, name = "禁锢", color = 0x70b0ff, dmg = 40, desc = "触手缠住目标，使其无法移动" } };
    public static ReactDef ReactOf(School x, School y) => Reacts.First(r => (r.a == x && r.b == y) || (r.a == y && r.b == x)); public static ReactDef React(string id) => Reacts.First(r => r.id == id);
    public static string[] SetText(School s, string hero) { var d = Of(s); var own = Native[hero] == s; return new[] { own ? $"你的攻击天生附带{d.mark}" : $"每第 {Every} 次命中附带{d.mark}", own ? $"每次命中多叠 1 层{d.mark}" : $"每次命中都附带{d.mark}", $"{d.mark}威力翻倍，相关反应伤害 +60%" }; }
    public static int[] Count(IEnumerable<string> augs) { var n = new int[4]; foreach (var id in augs) if (Aug(id).school is School s) n[(int)s]++; return n; }

    // ---------- 禁忌契约 ----------
    public static readonly Dictionary<string, string> TierName = new() { ["silver"] = "低语", ["gold"] = "誓言", ["prism"] = "禁忌" };
    static Augment A(string id, string tier, School? s, string icon, string name, string desc, string hero = null) => new() { id = id, tier = tier, school = s, icon = icon, name = name, desc = desc, hero = hero };
    const School B = School.blood, F = School.fire, C = School.curse, T = School.steam;
    public static readonly Augment[] Augments = {
      A("w_wave", "prism", B, "🌙", "月牙血刃", "三连斩的最后一击挥出一道血刃，穿透 14 米内的所有敌人", "warden"), A("w_duel", "prism", B, "⚔️", "以血还血", "弹反后恢复 35 生命，4 秒内的下一击造成 2.2 倍伤害并叠 3 层血痕", "warden"), A("w_shadow", "prism", B, "🌑", "影袭", "钩爪后隐身 2.5 秒，现身的第一击伤害 +80%，击杀立刻刷新钩爪", "warden"),
      A("r_quake", "prism", T, "🌋", "震地锤", "每第 3 锤砸裂地面，震飞 5 米内的敌人", "rivet"), A("r_engine", "prism", T, "🚂", "全速引擎", "冲拳蓄力快一倍、冷却 -45%，命中叠 3 层汽蚀", "rivet"), A("r_fort", "prism", T, "🏰", "移动堡垒", "力场附近受到的伤害 -35%；力场消失时爆炸，重创周围敌人", "rivet"),
      A("b_split", "prism", C, "🕸️", "分裂虚空", "虚空弹命中后裂成两枚，追踪附近的敌人", "binder"), A("b_whisper", "prism", C, "🌀", "低语风暴", "三重低语变成五重，冷却 -25%", "binder"), A("b_pact", "prism", C, "🐙", "触手亲缘", "深渊触手范围 +35%、时间 +60%；敌人死在触手里会立刻刷新它", "binder"),
      A("l_flare", "prism", F, "💥", "爆燃", "灯焰弹命中时爆开，烧到 3.5 米内的所有敌人", "lantern"), A("l_judge", "prism", F, "⚡", "审判光链", "光链同时连接附近另外两个敌人，伤害 +25%", "lantern"), A("l_sanct", "prism", F, "⛪", "焚罪圣所", "圣光区会灼烧踏入的敌人；站在里面的己方伤害 +25%", "lantern"),
      A("leech", "silver", B, "🩸", "血契", "造成伤害的 8% 转化为生命，目标流血时翻倍"), A("frenzy", "silver", B, "🐺", "嗜血", "每次击杀攻速 +10%，最多叠 5 层，持续 12 秒"), A("execute", "gold", B, "⚰️", "临终祷告", "对生命低于 35% 的敌人伤害 +50%"), A("thorns", "gold", B, "🌵", "荆棘冠", "把受到伤害的 35% 反弹给攻击者，并留下 2 层血痕"), A("glass", "prism", B, "🔮", "玻璃之躯", "伤害 +60%，但失去全部护盾"), A("moon", "prism", B, "🌕", "血月", "血痕上限提高到 8 层，目标每有一层，你对它的伤害 +6%"),
      A("cinder", "silver", F, "🕯️", "余烬", "灼烧伤害 +80%"), A("kindle", "silver", F, "🔥", "助燃", "对灼烧中的敌人伤害 +25%"), A("wildfire", "gold", F, "🌾", "野火", "灼烧会不断蔓延到 5 米内的其他敌人"), A("boom", "gold", F, "💥", "尸爆", "击杀敌人时引发爆炸并点燃周围，可以连锁"), A("surge", "gold", F, "🔆", "炉心过热", "大招充能 +60%，释放大招时点燃 10 米内的敌人"), A("phoenix", "prism", F, "🦅", "不死契约", "首次受到致命伤时，恢复 60% 生命、无敌 1.5 秒，并点燃周围"),
      A("hex", "silver", C, "🧿", "恶咒", "诅咒每层的易伤从 4% 提高到 8%"), A("calm", "silver", C, "🧊", "铁石心肠", "理智流失 -45%"), A("abyss", "gold", C, "🕳️", "深渊回望", "理智低于 50 时，伤害 +30%"), A("chain", "gold", C, "🔗", "连锁诅咒", "每第 4 次命中会弹向附近 2 个敌人，造成 60% 伤害"), A("tentacle", "prism", C, "🦑", "寄生触须", "每第 6 次命中，在目标脚下唤出触手缠住敌人"),
      A("rapid", "silver", T, "⏱️", "急促齿轮", "普攻间隔 -15%"), A("light", "silver", T, "🪶", "空骨", "移速 +10%，位移技能冷却 -20%"), A("barrier", "silver", T, "🔵", "黄铜外壳", "护盾上限 +40，提前 1.5 秒开始恢复"), A("cool", "silver", T, "❄️", "冷却管", "E 技能冷却 -30%"), A("frost", "gold", T, "🌊", "深海寒意", "命中使目标减速 35%，持续 1.5 秒"), A("pressure", "gold", T, "🧨", "高压", "每移动 16 米蓄满压力：下一击伤害翻倍，并震退周围敌人"), A("echo", "prism", T, "🔁", "回声", "E 技能可以储存 2 次，冷却 -15%"),
      A("reach", "silver", null, "🦾", "长臂之影", "近战距离 +25%，法术飞行速度 +25%"), A("spring", "silver", null, "🐸", "蛙足", "可以在空中再跳一次"), A("doctor", "silver", null, "🩺", "瘟疫医师", "用药时间减半，效果 +50%"), A("greed", "gold", null, "💰", "贪婪之触", "背包每 £500 伤害 +5%（最多 +50%）。超过 £2000 时附近的人都能感知到你"), A("nose", "gold", null, "🔍", "鬣狗之鼻", "搜索速度翻倍，每个新箱子多 1 件物品"), A("first", "gold", null, "🗡️", "暗处一击", "对满状态的敌人伤害 +40%"), A("smuggle", "gold", null, "🚪", "走私暗门", "撤离读秒减半，背包 +4 格"), A("ghost", "gold", null, "🌫️", "雾行", "使用位移技能后隐身 1.5 秒"),
      A("twin", "prism", null, "♊", "双生", "近战每次命中追加 40% 伤害；法术多射出一枚"), A("catalyst", "prism", null, "⚗️", "催化剂", "反应伤害 +80%，触发间隔减半"), A("midas", "prism", null, "👑", "黄衣之印", "击杀的敌人必定额外掉落一件稀有以上物品"), A("titan", "prism", null, "🗿", "巨人之血", "最大生命 +120，移速 -8%"),
    };
    static readonly Dictionary<string, Augment> by = Augments.ToDictionary(a => a.id); public static Augment Aug(string id) => by[id];
    public static float XpNeed(int level) => 25 + level * 45;
    public const int SkillAt = 2, UltAt = 4; const float growBase = .79f, growDmg = .07f, growHp = 9;
    /// <summary>等级带来的伤害倍率，4 级时正好是 1</summary>
    public static float LevelPower(int level) => level > 50 ? 1 : growBase + (level - 1) * growDmg;
    /// <summary>第一次给出本职业的三种觉醒；之后偏向已经走上的流派，不属于流派的最多一张</summary>
    public static List<string> Offer(ICollection<string> owned, int level, ICollection<string> avoid, string hero) {
      if (!Augments.Any(a => a.hero != null && owned.Contains(a.id))) return Rng.Shuffle(Augments.Where(a => a.hero == hero).Select(a => a.id));
      float prism = Math.Min(.32f, .12f + level * .03f), gold = Math.Min(.5f, .35f + level * .03f), r = Rng.F; var tier = r < prism ? "prism" : r < prism + gold ? "gold" : "silver"; var have = Count(owned); var o = new List<string>(); var plain = 0;
      var list = Augments.Where(a => !owned.Contains(a.id) && (a.hero == null || (a.hero == hero && tier == "prism"))).Select(a => (a, k: (a.tier == tier ? 0 : 2) + (avoid.Contains(a.id) ? 1 : 0) + Rng.F / (a.school is School s && have[(int)s] > 0 ? 1.7f : 1) + (a.hero != null ? .35f : 0))).OrderBy(x => x.k).Select(x => x.a).ToList();
      foreach (var a in list) { if (o.Count == 3) break; if (a.school == null && plain++ > 0) continue; o.Add(a.id); } foreach (var a in list) if (o.Count < 3 && !o.Contains(a.id)) o.Add(a.id);
      if (o.All(i => Aug(i).school is not School s || s == Native[hero])) { var x = list.FirstOrDefault(a => a.school is School s && s != Native[hero]); if (x != null && o.Count > 2) o[2] = x.id; } return o; // 反应要靠别家的印记：三张里至少给一张
    }

    // ---------- 学识 ----------
    public static readonly (string id, string icon, string desc)[] Branches = { ("猎杀", "🗡️", "打得更狠"), ("求生", "🕯️", "活得更久"), ("搜刮", "🧳", "赚得更多") }; public static readonly int[] TierNeed = { 0, 3, 6, 9 };
    static Talent N(string id, string b, int t, string i, string n, string d, int m) => new() { id = id, branch = b, tier = t, icon = i, name = n, desc = d, max = m };
    public static readonly Talent[] Talents = {
      N("atk", "猎杀", 0, "🔪", "熟练手法", "普攻间隔 -2%", 3), N("ultstart", "猎杀", 0, "🔆", "蓄势待发", "开局大招充能 +10%", 3), N("skillcd", "猎杀", 1, "✨", "仪式专精", "E 技能冷却 -4%", 3), N("ambush", "猎杀", 1, "🌑", "暗处出手", "暗杀伤害 +8%", 2), N("veteran", "猎杀", 2, "📈", "身经百战", "局内经验 +5%", 2), N("choice", "猎杀", 3, "🎴", "老猎人的眼光", "每局多换 1 次契约", 1),
      N("hp", "求生", 0, "❤️", "强健体魄", "最大生命 +6", 3), N("calm", "求生", 0, "🧘", "坚定意志", "理智流失 -6%", 3), N("shift", "求生", 1, "💨", "身轻如燕", "位移技能冷却 -5%", 3), N("medic", "求生", 1, "🩹", "久病成医", "急救包和镇定剂效果 +8%", 2), N("ward", "求生", 2, "🛡️", "及时喘息", "护盾提前 0.4 秒开始恢复", 2), N("grit", "求生", 3, "🔥", "困兽", "每局一次：生命低于 30% 时护盾立刻回满", 1),
      N("search", "搜刮", 0, "🖐️", "巧手", "搜索速度 +12%", 3), N("bag", "搜刮", 0, "🎒", "暗袋", "背包 +1 格", 3), N("extract", "搜刮", 1, "⚓", "熟门熟路", "撤离读秒 -0.5 秒", 3), N("appraise", "搜刮", 1, "💷", "鉴赏眼光", "出售价格 +4%", 3), N("broker", "搜刮", 2, "📋", "讨价还价", "委托赏金 +15%", 2), N("scent", "搜刮", 3, "👃", "寻宝直觉", "小地图上好箱子的显示范围 50 → 80 米", 1),
    };
    public static int Get(this Dictionary<string, int> t, string id) => t != null && t.TryGetValue(id, out var n) ? n : 0;
    public static int Below(Dictionary<string, int> t, string id) { var me = Talents.First(x => x.id == id); return Talents.Where(x => x.branch == me.branch && x.tier < me.tier).Sum(x => t.Get(x.id)); }
    public static bool Unlocked(Dictionary<string, int> t, string id) => Below(t, id) >= TierNeed[Talents.First(x => x.id == id).tier];
    public static int LevelNeed(int level) => 250 + level * 120;

    public static Mods Make(string hero, ICollection<string> augs, Dictionary<string, int> t, Gear g, int level = 99, int mast = 0) {
      var up = level > 50 ? 0 : level - 1; var a = Def.Heroes[hero]; bool h(string id) => augs.Contains(id); int r(string id) => t.Get(id); float c(string id) => g.c.Sum(x => x != null && Items.All[x].charm == id ? Items.Charms[id].v[Items.All[x].rarity] : 0);
      return new Mods {
        hp = a.hp + up * growHp + r("hp") * 6 + (mast >= 2 ? 5 : 0) + (mast >= 6 ? 5 : 0) + c("heart") + (h("titan") ? 120 : 0), shield = h("glass") ? 0 : a.shield + (h("barrier") ? 40 : 0), shieldDelay = Player.shieldDelay - (h("barrier") ? 1.5f : 0) - r("ward") * .4f, speed = a.speed * (1 + c("wind")) * (h("light") ? 1.1f : 1) * (h("titan") ? .92f : 1), airJumps = h("spring") ? 1 : 0,
        dmg = (1 + c("edge")) * (h("glass") ? 1.6f : 1), atk = (h("rapid") ? .85f : 1) * (1 - r("atk") * .02f), reach = h("reach") ? 1.25f : 1, shiftCd = a.shift.cd * (h("light") ? .8f : 1) * (1 - c("cog")) * (1 - r("shift") * .05f) * (mast >= 4 ? .97f : 1), shiftMax = a.shift.max, skillCd = a.skill.cd * (h("cool") ? .7f : 1) * (h("echo") ? .85f : 1) * (1 - c("cog")) * (1 - r("skillcd") * .04f) * (mast >= 7 ? .97f : 1), skillMax = level < SkillAt ? 0 : h("echo") ? 2 : 1,
        ultRate = h("surge") ? 1.6f : 1, mag = a.mag, ghost = h("ghost") || h("w_shadow"), twin = h("twin"), bag = Player.bag + r("bag") + (h("smuggle") ? 4 : 0) + (g.pack != null ? (int)Items.All[g.pack].power : 0), medTime = h("doctor") ? .5f : 1, medHeal = (h("doctor") ? 1.5f : 1) * (1 + r("medic") * .08f), sneak = 1 + r("ambush") * .08f, xp = 1 + r("veteran") * .05f, search = (h("nose") ? 2 : 1) * (1 + r("search") * .12f), extract = (h("smuggle") ? .5f : 1) * (1 - r("extract") * .05f),
        ultOn = level >= UltAt, volley = h("b_whisper") ? 5 : 3, charge = h("r_engine") ? 2 : 1, punchCd = h("r_engine") ? .55f : 1, calm = (h("calm") ? .55f : 1) * (1 - Math.Min(.7f, c("mind"))) * (1 - r("calm") * .06f),
      };
    }
  }
}
