using System;
using System.Collections.Generic;
using System.Linq;

namespace Fog {
  public class Loadout { public string[] c = new string[2]; public string armor, pack, r; public List<string> bag = new(); public Gear Gear() => new() { c = (string[])c.Clone(), armor = armor, pack = pack, r = r }; public IEnumerable<string> All() => new[] { c[0], c[1], armor, pack, r }.Where(x => x != null).Concat(bag); public Loadout Copy() => new() { c = (string[])c.Clone(), armor = armor, pack = pack, r = r, bag = new(bag) }; }
  public class Tally { public int mons, boss, jobs, relics, earned, craft; }
  public class DealLog { public int n; public List<int> got = new(); }
  /// <summary>玩家存档，保存在自己电脑上；加入别人的房间时带着它过去</summary>
  public class Profile {
    public string key = Guid.NewGuid().ToString("N"), name = Office.NoName; public int money = 800; public List<string> stash = new() { "medkit", "medkit", "tonic", "edge0" }; public Loadout load = new(); public string hero = "warden"; public int level = 1, xp; public Dictionary<string, int> talents = new(); public int raids, wins, kills, best;
    public Dictionary<string, int> fac = new(), mast = new(), got = new(); public Tally tally = new(); public List<string> seen = new() { "medkit", "tonic", "edge0" }; public int seed = 1 + new Random().Next(2000000000); public DealLog deal = new();
    /// <summary>进图时带走的装备；中途崩溃时原样退还</summary>
    public Loadout escrow;
  }
  /// <summary>一次基地操作</summary>
  public class Op { public string k, id, slot; public int i = -1; }
  public class JobDone { public string id; public bool ok; }
  public class Settle { public int xp, level, levels, money, bonus, found, from, lv, have, need; public List<JobDone> jobs = new(); public List<string> fresh = new(), kept = new(); public string hero; }
  public class RaidResult { public bool win; public int kills, mons, boss; public string hero; public List<string> kept = new(), bag = new(); public Gear gear = new(); public float time; public List<JobDone> jobs = new(); }

  public class Cost { public int money; public Dictionary<string, int> mats; }
  public class Facility { public string id, name, icon, desc; public string[] fx; public Cost[] cost; }
  public class Recipe { public string to, from; public int money, lv; }
  public class Deal { public string id; public int price; public float off; public bool sold; }
  public class Goal { public string id, name, icon, desc; public int[] need; public Func<Profile, int> at; public bool money; }

  /// <summary>局外养成：设施、工坊、黑市特供、专精、长期目标与图鉴。只有纯函数</summary>
  public static class Office {
    public const string NoName = "无名调查员"; public const int BringMax = 4, MasterMax = 10;
    static Cost K(int money, params object[] m) { var d = new Dictionary<string, int>(); for (var i = 0; i < m.Length; i += 2) d[(string)m[i]] = (int)m[i + 1]; return new() { money = money, mats = d }; }
    public static readonly Facility[] Facs = {
      new() { id = "vault", name = "储藏室", icon = "🗄️", desc = "架子越多，能攒下的东西越多", fx = new[] { "存放 60 件", "存放 75 件", "存放 90 件", "存放 110 件", "存放 140 件" }, cost = new[] { K(400, "gear", 3), K(1200, "goblet", 2), K(3000, "watch", 2, "gear", 4), K(7000, "idol", 2) } },
      new() { id = "safe", name = "保险匣", icon = "🔐", desc = "死在雾里时，自动替你保住最值钱的财物（不含装备）", fx = new[] { "没有保险匣", "保住 1 格财物", "保住 2 格财物", "保住 3 格财物" }, cost = new[] { K(900, "gear", 2, "watch", 1), K(3200, "watch", 2, "idol", 1), K(8500, "pearl", 1, "heartbox", 1) } },
      new() { id = "clinic", name = "医务室", icon = "⚕️", desc = "每次启程免费配发补给，不占携带栏位", fx = new[] { "没有配发", "急救包 ×1", "急救包 ×1、镇定剂 ×1", "急救包 ×2、镇定剂 ×1" }, cost = new[] { K(350, "candle", 2), K(1300, "goblet", 1, "candle", 3), K(3600, "page", 2) } },
      new() { id = "market", name = "黑市人脉", icon = "🤝", desc = "每次行动回来，黑市会换一批打折的特供", fx = new[] { "1 件特供，九折", "2 件特供，八八折", "3 件特供，八五折，可能有诡秘品", "4 件特供，八二折，可能有禁忌遗物", "5 件特供，七八折，可能有禁忌品" }, cost = new[] { K(500, "goblet", 1), K(1600, "watch", 1, "page", 1), K(4200, "idol", 1), K(9000, "pearl", 1, "idol", 1) } },
      new() { id = "forge", name = "工坊", icon = "🔨", desc = "把两件同样的装备合成更好的一件", fx = new[] { "还不能合成", "合成稀有品", "合成诡秘品", "合成禁忌品" }, cost = new[] { K(600, "gear", 4), K(2200, "gear", 6, "watch", 1), K(6500, "page", 2, "heartbox", 1) } },
      new() { id = "study", name = "书房", icon = "📚", desc = "线索越多，能同时接的委托越多", fx = new[] { "每局 2 条委托", "每局 3 条委托", "每局 3 条委托，赏金 +25%" }, cost = new[] { K(800, "page", 1, "candle", 2), K(4000, "page", 3, "idol", 1) } } };
    public static Facility Fac(string id) => Facs.FirstOrDefault(f => f.id == id);
    public static int StashMax(Profile p) => new[] { 60, 75, 90, 110, 140 }[p.fac.Get("vault")]; public static int SafeRoom(Profile p) => p.fac.Get("safe"); public static string[] Supplies(Profile p) => new[] { new string[0], new[] { "medkit" }, new[] { "medkit", "tonic" }, new[] { "medkit", "medkit", "tonic" } }[p.fac.Get("clinic")]; public static int JobCount(Profile p) => p.fac.Get("study") > 0 ? 3 : 2;
    public static int CountOf(Profile p, string id) => p.stash.Count(x => x == id); public static Cost NextCost(Profile p, string f) { var d = Fac(f); var lv = p.fac.Get(f); return lv < d.cost.Length ? d.cost[lv] : null; }
    public static bool CanPay(Profile p, Cost c) => p.money >= c.money && c.mats.All(m => CountOf(p, m.Key) >= m.Value);
    public static Dictionary<string, int> Wanted(Profile p) { var w = new Dictionary<string, int>(); foreach (var f in Facs) { var c = NextCost(p, f.id); if (c != null) foreach (var m in c.mats) w[m.Key] = Math.Max(w.Get(m.Key), m.Value); } return w; }
    public static List<string> WantedBy(Profile p, string id) => Facs.Where(f => NextCost(p, f.id)?.mats.ContainsKey(id) == true).Select(f => f.name).ToList();
    /// <summary>除去升级要留的，能放心卖掉的财物位置</summary>
    public static List<int> Spare(Profile p) { var keep = Wanted(p); var o = new List<int>(); for (var i = 0; i < p.stash.Count; i++) { var id = p.stash[i]; if (Items.All[id].kind != "loot") continue; if (keep.Get(id) > 0) { keep[id]--; continue; } o.Add(i); } return o; }
    public static List<string> Salvage(int room, IEnumerable<string> bag) { var o = new List<string>(); foreach (var id in bag.Where(i => Items.All[i].kind == "loot").OrderByDescending(i => Items.All[i].value)) if (Items.All[id].size <= room) { room -= Items.All[id].size; o.Add(id); } return o; }
    public static readonly List<Recipe> Recipes = Items.CharmIds.SelectMany(c => new[] { 200, 500, 1200 }.Select((m, r) => new Recipe { from = c + r, to = c + (r + 1), money = m, lv = r + 1 })).Concat(new[] { new Recipe { from = "armor1", to = "armor2", money = 250, lv = 1 }, new Recipe { from = "pack1", to = "pack2", money = 500, lv = 2 }, new Recipe { from = "armor2", to = "armor3", money = 700, lv = 2 } }).ToList();
    static readonly float[] off = { .1f, .12f, .15f, .18f, .22f }; static readonly int[] top = { 1, 1, 2, 2, 3 };
    public static List<Deal> Deals(Profile p) {
      var lv = p.fac.Get("market"); var s = ((long)p.seed * 31 + p.raids * 7919L + 17) % 2147483647; if (s == 0) s = 1; double rnd() => (s = s * 48271 % 2147483647) / 2147483647.0; for (var i = 0; i < 5; i++) rnd();
      var pool = Items.List.Where(d => (d.kind == "charm" || d.kind == "armor" || d.kind == "pack") && d.rarity >= 1 && d.rarity <= top[lv]).Select(d => d.id).ToList(); var relics = Items.List.Where(d => d.kind == "relic").Select(d => d.id).ToList(); var o = new List<string>();
      for (var i = 0; i <= lv; i++) { var from = lv >= 3 && i == 0 && rnd() < .4 ? relics : pool; var id = from[(int)(rnd() * from.Count)]; if (o.Contains(id)) { i--; continue; } o.Add(id); }
      return o.Select((id, i) => new Deal { id = id, off = off[lv], price = (int)Math.Round(Items.BuyPrice(id) * (1 - off[lv]) / 10) * 10, sold = p.deal.n == p.raids && p.deal.got.Contains(i) }).ToList();
    }
    public static int MasterNeed(int lv) => 400 + lv * 300;
    public static (int lv, int have, int need) Master(int xp) { var lv = 1; while (lv < MasterMax && xp >= MasterNeed(lv)) xp -= MasterNeed(lv++); return (lv, lv == MasterMax ? 0 : xp, MasterNeed(lv)); }
    public static int MasterOf(Profile p, string h) => Master(p.mast.Get(h)).lv;
    public static readonly Dictionary<int, (string icon, string text)> MasterGift = new() { [2] = ("❤️", "最大生命 +5"), [3] = ("🎖️", "称号「学徒」"), [4] = ("💨", "位移冷却 -3%"), [5] = ("🎖️", "称号「行家」，名字变金色"), [6] = ("❤️", "最大生命再 +5"), [7] = ("✨", "技能冷却 -3%"), [8] = ("🎖️", "称号「宿将」"), [9] = ("🔆", "开局大招充能 +10%"), [10] = ("👑", "称号「宗师」，每局多换 1 次契约") };
    public static string TitleOf(int lv) => lv >= 10 ? "宗师" : lv >= 8 ? "宿将" : lv >= 5 ? "行家" : lv >= 3 ? "学徒" : "";
    static Goal G(string id, string n, string i, string d, int a, int b, int c, int e, Func<Profile, int> at, bool m = false) => new() { id = id, name = n, icon = i, desc = d, need = new[] { a, b, c, e }, at = at, money = m };
    public static readonly Goal[] Goals = {
      G("wins", "生还者", "⚓", "成功撤离的次数", 1, 5, 15, 40, p => p.wins), G("mons", "驱魔人", "🐙", "放逐的怪物", 20, 100, 300, 800, p => p.tally.mons), G("kills", "竞争者", "⚔️", "击倒的对手", 1, 10, 30, 80, p => p.kills), G("jobs", "可靠的人", "📋", "完成并领赏的委托", 2, 10, 30, 80, p => p.tally.jobs), G("relics", "禁忌收藏家", "🗝️", "带出的禁忌遗物", 1, 5, 12, 30, p => p.tally.relics), G("earned", "古董商", "💰", "带出东西的总价值", 5000, 30000, 100000, 300000, p => p.tally.earned, true),
      G("best", "满载而归", "🏆", "单局带出的最高价值", 2000, 5000, 8000, 12000, p => p.best, true), G("boss", "弑神者", "👁️", "放逐的修格斯", 1, 3, 8, 20, p => p.tally.boss), G("craft", "工匠", "🔨", "在工坊合成的次数", 1, 5, 15, 30, p => p.tally.craft), G("codex", "博物学家", "📖", "图鉴里点亮的条目", 8, 18, 30, 42, p => p.seen.Count), G("build", "体面的事务所", "🏛️", "设施的总等级", 3, 8, 14, 19, p => Facs.Sum(f => p.fac.Get(f.id))), G("master", "术业专攻", "🎖️", "最高的一项职业专精", 3, 5, 8, 10, p => Def.HeroIds.Max(h => MasterOf(p, h))) };
    public static readonly (int money, int point)[] GoalGift = { (300, 0), (900, 0), (2000, 1), (5000, 1) };
    public static bool GoalReady(Profile p, Goal g) { var k = p.got.Get(g.id); return k < 4 && g.at(p) >= g.need[k]; } public static int GoalPoints(Profile p) => Goals.Sum(g => Math.Max(0, p.got.Get(g.id) - 2));
    public static readonly int[] Find = { 30, 80, 200, 500 }; public static int SellPrice(Profile p, string id) => (int)Math.Round(Items.All[id].value * (1 + .04 * p.talents.Get("appraise")));
    public static int PointsLeft(Profile p) => p.level - 1 + GoalPoints(p) - p.talents.Values.Sum(); public static float PayRate(Profile p) => (1 + .15f * p.talents.Get("broker")) * (p.fac.Get("study") >= 2 ? 1.25f : 1);
    public static string CleanName(string s) { var o = new System.Text.StringBuilder(); var it = System.Globalization.StringInfo.GetTextElementEnumerator((s ?? "").Trim()); var n = 0; while (it.MoveNext() && n < 12) { var e = it.GetTextElement(); if (e.Length == 1 && (char.IsControl(e[0]) || char.GetUnicodeCategory(e[0]) == System.Globalization.UnicodeCategory.Format || "\u115f\u1160\u2800\u3164\uffa0".Contains(e))) continue; o.Append(e); n++; } var r = o.ToString().Trim(); return r == "" ? NoName : r; }

    static void Store(Profile p, IEnumerable<string> ids) { foreach (var id in ids) if (p.stash.Count < StashMax(p)) p.stash.Add(id); else p.money += SellPrice(p, id); }
    static List<string> Discover(Profile p, IEnumerable<string> ids) { var f = ids.Distinct().Where(i => !p.seen.Contains(i)).ToList(); p.seen.AddRange(f); return f; }
    /// <summary>执行一次基地操作，返回错误信息或 null</summary>
    public static string Apply(Profile p, Op op) {
      var l = p.load; bool In(int i, int n) => i >= 0 && i < n; var max = StashMax(p);
      switch (op.k) {
        case "hero": if (!Def.Heroes.ContainsKey(op.id ?? "")) return "无效的调查员"; p.hero = op.id; return null;
        case "name": p.name = CleanName(op.id); return null;
        case "buy": { if (!Items.Shop.Contains(op.id)) return "商店没有这件物品"; var c = Items.BuyPrice(op.id); if (p.money < c) return "资金不足"; if (p.stash.Count >= max) return "储藏室已满"; p.money -= c; p.stash.Add(op.id); return null; }
        case "sell": { if (!In(op.i, p.stash.Count)) return "物品不存在"; p.money += SellPrice(p, p.stash[op.i]); p.stash.RemoveAt(op.i); return null; }
        case "sellLoot": { var junk = Spare(p); foreach (var i in junk) p.money += SellPrice(p, p.stash[i]); for (var k = junk.Count - 1; k >= 0; k--) p.stash.RemoveAt(junk[k]); return null; }
        case "equip": {
          if (!In(op.i, p.stash.Count)) return "物品不存在"; var id = p.stash[op.i]; var k = Items.All[id].kind; if (k == "loot") return "财物不能装备，只能卖钱或升级设施"; if ((k == "med" || k == "tonic") && l.bag.Count >= BringMax) return $"最多携带 {BringMax} 件补给"; p.stash.RemoveAt(op.i); string old = null;
          if (k == "charm") { var s = l.c[0] == null ? 0 : l.c[1] == null ? 1 : Items.All[l.c[0]].rarity <= Items.All[l.c[1]].rarity ? 0 : 1; old = l.c[s]; l.c[s] = id; } else if (k == "relic") { old = l.r; l.r = id; } else if (k == "armor") { old = l.armor; l.armor = id; } else if (k == "pack") { old = l.pack; l.pack = id; } else l.bag.Add(id); if (old != null) Store(p, new[] { old }); return null; }
        case "unequip": { string old; switch (op.slot) { case "c0": old = l.c[0]; l.c[0] = null; break; case "c1": old = l.c[1]; l.c[1] = null; break; case "armor": old = l.armor; l.armor = null; break; case "pack": old = l.pack; l.pack = null; break; case "r": old = l.r; l.r = null; break; case "bag" when In(op.i, l.bag.Count): old = l.bag[op.i]; l.bag.RemoveAt(op.i); break; default: return "无效的栏位"; } if (old != null) Store(p, new[] { old }); return null; }
        case "talent": { var t = Build.Talents.FirstOrDefault(x => x.id == op.id); if (t == null) return "无效的天赋"; if (PointsLeft(p) <= 0) return "没有可用的学识点"; if (p.talents.Get(t.id) >= t.max) return "已经满级"; if (!Build.Unlocked(p.talents, t.id)) return "先在这一系的前几层多投几点"; p.talents[t.id] = p.talents.Get(t.id) + 1; return null; }
        case "respec": p.talents.Clear(); return null;
        case "build": { if (Fac(op.id) == null) return "没有这个设施"; var c = NextCost(p, op.id); if (c == null) return "已经是最高级"; if (!CanPay(p, c)) return "资金或材料不够"; p.money -= c.money; foreach (var m in c.mats) for (var i = 0; i < m.Value; i++) p.stash.Remove(m.Key); p.fac[op.id] = p.fac.Get(op.id) + 1; return null; }
        case "craft": { var r = Recipes.FirstOrDefault(x => x.to == op.id); if (r == null) return "没有这个配方"; if (p.fac.Get("forge") < r.lv) return $"需要 {r.lv} 级工坊"; if (CountOf(p, r.from) < 2) return $"储藏室里要有 2 件{Items.All[r.from].name}"; if (p.money < r.money) return "资金不足"; p.money -= r.money; p.stash.Remove(r.from); p.stash.Remove(r.from); p.stash.Add(r.to); p.tally.craft++; Discover(p, new[] { r.to }); return null; }
        case "deal": { var d = Deals(p); if (!In(op.i, d.Count)) return "没有这件特供"; if (d[op.i].sold) return "已经买走了"; if (p.money < d[op.i].price) return "资金不足"; if (p.stash.Count >= max) return "储藏室已满"; p.money -= d[op.i].price; p.stash.Add(d[op.i].id); if (p.deal.n != p.raids) p.deal = new() { n = p.raids }; p.deal.got.Add(op.i); return null; }
        case "claim": { var g = Goals.FirstOrDefault(x => x.id == op.id); if (g == null) return "没有这个目标"; if (!GoalReady(p, g)) return "还没有达成"; var k = p.got.Get(g.id); p.got[g.id] = k + 1; p.money += GoalGift[k].money; return null; }
        case "auto": Outfit(p); return null;
        case "strip": { var all = l.All().ToList(); if (p.stash.Count + all.Count > max) return "储藏室放不下"; p.load = new(); p.stash.AddRange(all); return null; }
        default: return "未知操作";
      }
    }
    /// <summary>一键配装：空位补上最好的，更好的换掉差的；遗物留给玩家自己选</summary>
    static void Outfit(Profile p) {
      var l = p.load; string Take(string kind, Func<string, float> score, float floor = -1) { var best = -1; var bs = floor; for (var i = 0; i < p.stash.Count; i++) if (Items.All[p.stash[i]].kind == kind && score(p.stash[i]) > bs) { bs = score(p.stash[i]); best = i; } if (best < 0) return null; var id = p.stash[best]; p.stash.RemoveAt(best); return id; }
      float Pow(string id) => Items.All[id].power; float Rank(string id) => Items.All[id].rarity + (Array.IndexOf(new[] { "mind", "wind", "heart", "cog", "edge" }, Items.All[id].charm) + 1) * .01f;
      var a = Take("armor", Pow, l.armor != null ? Pow(l.armor) : -1); if (a != null) { if (l.armor != null) p.stash.Add(l.armor); l.armor = a; } var b = Take("pack", Pow, l.pack != null ? Pow(l.pack) : -1); if (b != null) { if (l.pack != null) p.stash.Add(l.pack); l.pack = b; }
      for (var s = 0; s < 2; s++) { var g = Take("charm", Rank, l.c[s] != null ? Rank(l.c[s]) : -1); if (g != null) { if (l.c[s] != null) p.stash.Add(l.c[s]); l.c[s] = g; } }
      foreach (var k in new[] { "med", "tonic", "med", "med", "tonic" }) { if (l.bag.Count >= BringMax) break; if (l.bag.Count(i => Items.All[i].kind == k) >= 2 && p.stash.Any(i => Items.All[i].kind == (k == "med" ? "tonic" : "med"))) continue; var g = Take(k, _ => 1); if (g != null) l.bag.Add(g); }
    }
    public static Loadout BeginRaid(Profile p) { var l = p.load; p.escrow = l.Copy(); p.load = new(); p.raids++; return l; }
    public static void Refund(Profile p) { if (p.escrow == null) return; Store(p, p.escrow.All()); p.escrow = null; }
    public static Settle EndRaid(Profile p, RaidResult r) {
      var hero = r.hero ?? p.hero; int was = MasterOf(p, hero), from = p.level; var brought = p.escrow?.r; p.escrow = null; p.kills += r.kills; p.tally.mons += r.mons; p.tally.boss += r.boss; var done = r.win ? r.jobs.Where(j => j.ok).ToList() : new();
      int value = r.win ? Items.Value(r.bag) : 0, xp = (int)Math.Round(30 + r.kills * 60 + r.mons * 12 + value / 12f + (r.win ? 150 : 0) + Math.Min(r.time, 480) / 8) + done.Sum(j => Def.Jobs[j.id].xp), bonus = (int)Math.Round(done.Sum(j => Def.Jobs[j.id].money) * PayRate(p)); p.money += bonus; List<string> fresh;
      if (r.win) {
        p.wins++; p.best = Math.Max(p.best, value); p.load = new() { c = (string[])r.gear.c.Clone(), armor = r.gear.armor, pack = r.gear.pack, r = r.gear.r }; var rest = new List<string>(r.bag); var meds = r.bag.Where(i => Items.GroupOf(i) == "use").Take(BringMax).ToList(); foreach (var m in meds) rest.Remove(m);
        var all = r.bag.Concat(p.load.All()).ToList(); p.load.bag = meds; Store(p, rest); fresh = Discover(p, all); p.tally.earned += value; p.tally.jobs += done.Count; p.tally.relics += all.Count(i => Items.All[i].kind == "relic") - (brought != null && all.Contains(brought) ? 1 : 0);
      } else { Store(p, r.kept); fresh = Discover(p, r.kept); }
      var found = fresh.Sum(i => Find[Items.All[i].rarity]); p.money += found; p.mast[hero] = p.mast.Get(hero) + xp; p.xp += xp; while (p.xp >= Build.LevelNeed(p.level)) { p.xp -= Build.LevelNeed(p.level); p.level++; } var m2 = Master(p.mast[hero]);
      return new() { xp = xp, level = p.level, levels = p.level - from, money = value, jobs = r.jobs, bonus = bonus, fresh = fresh, found = found, kept = r.kept, hero = hero, from = was, lv = m2.lv, have = m2.have, need = m2.need };
    }
    /// <summary>读入的存档做一次清洗，损坏字段回落到默认值</summary>
    public static Profile Sanitize(Profile p) {
      p ??= new(); p.stash = (p.stash ?? new()).Where(Items.Is).ToList(); p.load ??= new(); if (p.load.c == null || p.load.c.Length != 2) p.load.c = new string[2]; bool Ok(string i, string k) => Items.Is(i) && Items.All[i].kind == k; for (var i = 0; i < 2; i++) if (!Ok(p.load.c[i], "charm")) p.load.c[i] = null; if (!Ok(p.load.armor, "armor")) p.load.armor = null; if (!Ok(p.load.pack, "pack")) p.load.pack = null; if (!Ok(p.load.r, "relic")) p.load.r = null; p.load.bag = (p.load.bag ?? new()).Where(Items.Is).Take(BringMax).ToList();
      p.level = Math.Max(1, p.level); p.money = Math.Max(0, p.money); p.name = CleanName(p.name); if (!Def.Heroes.ContainsKey(p.hero ?? "")) p.hero = "warden"; p.fac ??= new(); foreach (var f in Facs) p.fac[f.id] = Math.Clamp(p.fac.Get(f.id), 0, f.cost.Length); p.mast ??= new(); p.got ??= new(); p.tally ??= new(); p.deal ??= new(); p.deal.got ??= new(); p.seen = (p.seen ?? new()).Where(Items.Is).Distinct().ToList(); p.talents ??= new();
      if (PointsLeft(p) < 0 || Build.Talents.Any(t => p.talents.Get(t.id) > t.max || (p.talents.Get(t.id) > 0 && !Build.Unlocked(p.talents, t.id)))) p.talents = new(); return p;
    }
  }
}
