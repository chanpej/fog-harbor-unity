using System.Collections.Generic;
using System.Linq;

namespace Fog {
  public static class Player { public const float shieldDelay = 5, shieldRegen = 25, jump = 6.1f, gravity = 19, runMul = 1.44f, runUp = .42f, accel = 21, brake = 27, medHeal = 90, medTime = 1.6f, tonicTime = 1.4f, tonicSan = 45, ultCharge = 1100, ultPassive = 1f / 240; public const int bag = 16; }
  public static class Rule { public const float time = 14 * 60, countdown = 3, extractOpen = 240, searchTime = .65f, extractHold = 10, extractRadius = 4, reconnect = 60, threatStep = 130; public const double interp = 100, rewind = 400; public const int maxHumans = 6, sides = 3, maxAgents = 12, threatMax = 5, monsterCap = 60; public static readonly float[] drops = { 110, 300, 500 }; }
  /// <summary>理智：0–100。越低法术越强，也越容易看见不存在的东西</summary>
  public static class Sanity { public const float drain = .2f, light = .45f, near = .8f, nearDist = 11, power = .4f, broken = 5; }
  public static class Parry { public const float window = .24f, cd = .5f, cue = .34f, maxDelay = .25f; }
  public static class Stealth { public const float low = .5f, speed = .5f, detect = .42f, run = 1.35f, melee = 2.6f, spell = 1.7f; }
  public static class Threat { public const float hp = .19f, damage = .11f, mate = 1.2f; }
  /// <summary>紧张感调度：平静超过 gap 秒就派出跟踪者；每过一分钟缩短 step 秒</summary>
  public static class Pace { public const float clear = 54, gap = 62, step = 7, min = 26, relief = 30; public static readonly float[] diff = { 1.2f, 1, .72f }; }
  public static class Tier {
    public static readonly float[] hp = { .8f, 1.05f, 1.4f }, dmg = { .55f, .86f, 1.3f }, wind = { 1.2f, 1, .86f }, rival = { .32f, .5f, .82f }, truce = { 120, 90, 75 }; public static readonly int[] pack = { 1, 2, 3 };
    public const float rivalStart = .36f, rivalRamp = 180; public static readonly string[] name = { "初访者", "老练者", "无可救药" };
  }

  public class Ability { public string name, desc, icon; public float cd, time; public int max; public Ability(string n, string d, string i, float cd = 0, int max = 1, float time = 0) { name = n; desc = d; icon = i; this.cd = cd; this.max = max; this.time = time; } }
  public class HeroDef { public string id, name, role, line; public int color; public float hp, shield, speed, reload; public bool melee; public int mag; public Ability prim, sec, shift, skill, ult; }
  public class Swing { public float dmg, windup, gap, reach, arc, push; }
  public class SpellDef { public float dmg, gap, speed, turn, life; }
  public static class Spell {
    public static readonly SpellDef binder = new() { dmg = 27, gap = .44f, speed = 29, turn = 1.3f, life = 1.9f }, lantern = new() { dmg = 29, gap = .48f, speed = 29, turn = .6f, life = 1.8f };
    public const float whisperDmg = 27, whisperCharge = .6f, whisperCd = 2, whisperSan = 4, beamHeal = 42, beamDmg = 42, beamRange = 20, punchDmg = 45, punchBonus = 60, punchWall = 55, punchTime = .42f, punchSpeed = 18, hookRange = 30, hookSpeed = 18, hookTime = 1.7f, glide = 13.5f, leapX = 7.5f, leapY = 11; public const int blink = 5;
  }
  public class MonsterDef { public string id, name; public float hp, speed, damage, xp, melee, windup, cooldown, range, bolt, scale, fear, sense, pounce; public int burst, tier; public bool stalk; }
  public class JobDef { public string id, name, desc; public int need, money, xp; }

  public static class Def {
    public const float Tempo = 1.4f;
    public static readonly string[] HeroIds = { "warden", "rivet", "binder", "lantern" };
    public static readonly Dictionary<string, HeroDef> Heroes = new HeroDef[] {
      new() { id = "warden", name = "守夜人", role = "近战 · 刺客", line = "“我猎杀的东西，都曾经有名字。”", color = 0xb8402f, hp = 175, shield = 60, speed = 3.95f, melee = true,
        prim = new("细剑三连", "快速三连斩，第三下伤害更高", "🗡️"), sec = new("格挡", "减少正面 70% 伤害；抢在命中前一刻格挡，可震退近战、弹回法术", "✋"), shift = new("蒸汽钩爪", "射向墙面或地面，把自己拉过去", "🪝", 6), skill = new("血祭", "献出 25 生命，5 秒内攻速 +45%", "🩸", 11), ult = new("狂猎", "8 秒内吸血 40%、移速 +25%，每次击杀刷新钩爪", "🌑", time: 8) },
      new() { id = "rivet", name = "铆钉", role = "近战 · 坦克", line = "“锅炉不停，我就不停。”", color = 0xc98a3a, hp = 270, shield = 80, speed = 3.55f, melee = true,
        prim = new("战锤横扫", "沉重的大范围横扫，可同时击中多个敌人", "🔨"), sec = new("蒸汽冲拳", "按住蓄力，松开冲出；把人撞上墙会造成重创", "👊"), shift = new("喷汽跳跃", "向前高高跃起", "💨", 6), skill = new("齿轮力场", "展开一面挡住敌方法术的护盾，持续 7 秒", "⚙️", 13), ult = new("锅炉过载", "重创并震飞 9 米内的所有敌人", "💥", time: .6f) },
      new() { id = "binder", name = "缚咒师", role = "远程 · 输出", line = "“它们在听。所以我说得很轻。”", color = 0x7a4fd0, hp = 150, shield = 50, speed = 3.75f, mag = 14, reload = 1.35f,
        prim = new("虚空弹", "发射会轻微追踪的虚空弹", "🔮"), sec = new("三重低语", "短暂蓄力后连发三枚，消耗 4 点理智", "🌀"), shift = new("虚空闪现", "瞬间向移动方向闪出 5 米", "✨", 5, 2), skill = new("深渊触手", "在指定位置唤出触手，缠住并持续伤害敌人", "🐙", 11), ult = new("旧日之眼", "召出巨眼，把周围敌人吸入并撕扯 4 秒", "👁️", time: 1) },
      new() { id = "lantern", name = "提灯人", role = "远程 · 辅助", line = "“只要还有一盏灯亮着。”", color = 0xe0b04a, hp = 160, shield = 60, speed = 3.7f, mag = 18, reload = 1.25f,
        prim = new("灯焰弹", "灼烧敌人，也能治疗命中的队友", "🔥"), sec = new("光链", "按住连接准星处的目标：治疗队友，灼烧敌人", "🔗"), shift = new("烛影滑行", "化作烛影向前滑行，期间难以被看清", "🕯️", 6), skill = new("圣光区", "放下灯火：为己方恢复生命与理智，并照出隐身者", "🏮", 13), ult = new("破晓", "自己与附近队友回满生命和理智、无敌 2 秒，并眩晕附近怪物", "🌅", time: 2) },
    }.ToDictionary(h => h.id);
    static Swing S(float d, float w, float g, float r, float a, float p) => new() { dmg = d, windup = w, gap = g, reach = r, arc = a, push = p };
    /// <summary>近战连段：windup 出手到命中的时间，gap 到下一击的间隔</summary>
    public static readonly Dictionary<string, Swing[]> Swings = new() { ["warden"] = new[] { S(43, .14f, .48f, 3.1f, .45f, 1.4f), S(43, .14f, .48f, 3.1f, .45f, 1.4f), S(70, .24f, .8f, 3.4f, .55f, 4) }, ["rivet"] = new[] { S(70, .31f, .95f, 3.4f, .2f, 4), S(70, .31f, .95f, 3.4f, .2f, 4) } };
    public static readonly string[] MonsterIds = { "deep", "cult", "brute", "shog", "lure", "fry" };
    public static readonly Dictionary<string, MonsterDef> Monsters = new MonsterDef[] {
      new() { id = "deep", name = "深潜者", hp = 150, speed = 3.85f, damage = 24, xp = 45, melee = 2.5f, windup = .56f, cooldown = 1.6f, range = 2.1f, scale = 1, fear = 1, sense = 19, stalk = true, pounce = 36 },
      new() { id = "cult", name = "邪教徒", hp = 110, speed = 2.45f, damage = 15, xp = 50, windup = .75f, cooldown = 2.8f, range = 24, bolt = 19, burst = 3, scale = 1, fear = .6f, sense = 21 },
      new() { id = "brute", name = "深潜者祭司", hp = 460, speed = 2.8f, damage = 46, xp = 120, melee = 3.3f, windup = .85f, cooldown = 2.1f, range = 2.8f, scale = 1.42f, tier = 1, fear = 1.6f, sense = 17 },
      new() { id = "shog", name = "修格斯", hp = 3200, speed = 2.2f, damage = 48, xp = 420, melee = 6, windup = .95f, cooldown = 2.1f, range = 5, bolt = 16, burst = 5, scale = 2.1f, tier = 3, fear = 3.5f, sense = 19 },
      new() { id = "lure", name = "诱灯者", hp = 280, speed = 3.75f, damage = 34, xp = 110, melee = 2.8f, windup = .52f, cooldown = 1.5f, range = 2.4f, scale = 1.16f, tier = 1, fear = 1.8f, sense = 6.5f, pounce = 52 },
      new() { id = "fry", name = "深潜幼体", hp = 58, speed = 4.1f, damage = 9, xp = 17, melee = 1.75f, windup = .44f, cooldown = 1.5f, range = 1.45f, scale = .62f, fear = .3f, sense = 18 },
    }.ToDictionary(m => m.id);
    public static readonly string[] ModeIds = { "ffa", "duo", "coop" }; public static readonly Dictionary<string, string> Mode = new() { ["ffa"] = "各自为战", ["duo"] = "双人小队", ["coop"] = "全员合作" };
    public static readonly string[] BotNames = { "渡鸦", "奥古斯特", "夜莺", "莫里亚蒂", "黑荆棘", "伊莎贝尔", "钟表匠", "掘墓人", "灰鸽", "维克托", "药剂师", "哑先知", "海因里希", "白蜡", "蜡像师", "洛伦佐" };
    static JobDef J(string i, string n, string d, int need, int m, int x) => new() { id = i, name = n, desc = d, need = need, money = m, xp = x };
    public static readonly Dictionary<string, JobDef> Jobs = new[] {
      J("deep", "清理码头", "放逐 4 只深潜者", 4, 600, 120), J("cult", "打断仪式", "放逐 3 名邪教徒", 3, 600, 120), J("lure", "熄灭假灯", "找出并放逐 1 只诱灯者", 1, 700, 150), J("relic", "禁忌藏品", "带着至少一件禁忌遗物撤离", 1, 900, 150), J("brink", "疯狂边缘", "撤离时理智低于 40", 1, 650, 140),
      J("rich", "满载而归", "带出价值 £3500 的东西", 3500, 700, 140), J("sneak", "无声之刃", "暗杀 2 只怪物", 2, 650, 140), J("brute", "拔除祭司", "放逐 1 名深潜者祭司", 1, 700, 150), J("boss", "弑神者", "放逐教堂里的修格斯", 1, 2600, 500), J("quiet", "过客", "撤离时没有击倒任何调查员", 1, 450, 90) }.ToDictionary(j => j.id);
  }
}
