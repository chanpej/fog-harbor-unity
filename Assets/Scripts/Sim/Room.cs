using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Fog {
  public class Box { public BoxInfo info; public Vector3 center; public List<Item> items; public int revealed; public float t; public bool fresh; }
  class Wall { public int id, team; public Agent by; public Vector3 p; public float yaw, hp, left; }
  class Zone { public int id, team; public string k; public Agent by; public Vector3 p; public float r, left, tick, age; }
  /// <summary>弹道种类：0 虚空弹 1 低语 2 灯焰 3 邪教咒 4 修格斯黏液 5 血刃</summary>
  class Orb { public int n, k, team, tg; public Agent by; public Monster mon; public Vector3 p, d; public float speed, life, dmg, turn; public HashSet<int> pierce; public bool child; }
  /// <summary>房间里的一个真人</summary>
  public class Member { public Profile profile; public Action<Msg> send; public bool online = true; public float offT; public Agent agent; public Score score; public int side; }

  public class Agent : Unit {
    public readonly string name; public readonly int team; public readonly Fighter f; public readonly Member member; public Brain brain; public Agent leader, killer;
    public float shield, armor, armorMax, san = 100, sinceHit = 99, medT, medMax = 1, invul, slamT, dread, loudT, relicT, tollT = 40, gateT, exposed, calm, scoutT, scoutCd, duelT, shadowT, dist, extractT, xp; public string medKind = "med", state = "alive"; public bool alive = true, phoenix, quiet, lift, charged, grit = true; public int hits, blows, beamT, level = 1, pending = 1, rerolls = 2, kills, mons, boss, lastQ, ack, lastFoe; public Agent slamBy;
    public double ping, warned = -1e9; public Box rumor, open; public List<JobState> jobs = new(); public readonly List<(Vector3 p, float hp, float sh)> past = new(); public readonly Dictionary<string, double> earT = new(); public int[] sets = new int[4]; public List<Item> bag = new(); public Gear gear = new(); public HashSet<string> augs = new(); public List<string> choices = new(), kept = new(); public readonly Queue<Cmd> queue = new(); public float credit;
    public Agent(int id, string name, int team, Fighter f, Member m) { this.id = id; this.name = name; this.team = team; this.f = f; member = m; }
    public override Vector3 Pos => f.pos; public override Vector3 Chest => f.Chest; public override float Scale => 1; public override float Tall => f.Tall; public override bool Alive => alive; public override float Life => hp / f.mods.hp;
    public bool Has(string a) => augs.Contains(a); public int Ml => member != null ? Office.MasterOf(member.profile, f.hero) : 0; public int Cap => f.mods.bag; public string Relic => Items.RelicOf(gear.r); public float SanMax => Relic == "eye" ? 60 : 100; public int Value => Items.Value(bag.Select(i => i.id)); public bool Holds(string kind) => bag.Any(i => Items.All[i.id].kind == kind); public int Talent(string id) => member == null ? 0 : member.profile.talents.Get(id);
    public void Send(Msg m) { if (member?.online == true) member.send(m); }
  }

  /// <summary>一个房间，也是一局游戏的裁判。只有房主的电脑上运行，其他人通过消息参与</summary>
  public class Room {
    const float Step = Fighter.Step; static readonly string[] tierName = { "旧木箱", "黄铜宝箱", "封印圣匣" }; static readonly (string, string, string)[] lessons = { ("deep", "深潜者", "抬手后寒光一闪，就是出手的瞬间"), ("deep", "深潜者", "它还会扑过来，躲开后有破绽"), ("brute", "深潜者祭司", "出手慢，但很重"), ("cult", "邪教徒", "法术也能挡，守夜人可以弹回去"), ("lure", "诱灯者", "又快又狠"), ("fry", "深潜幼体", "成群结队，试试你的范围伤害") };
    public readonly World w; public readonly string code; public readonly bool solo; public readonly List<Member> members = new(); public List<Agent> agents = new(); public readonly List<Monster> monsters = new(); public List<Box> boxes = new(); public readonly List<Prey> prey = new(); public RoomOpts opts = new(); public string phase = "lobby", mate; public bool paused, drill; public double time; public float left; public int threat; public List<P2> extracts = new();
    readonly Reactor marks; readonly List<(double at, Action run)> later = new(); readonly List<(Vector3 p, float left)> tolls = new(); readonly List<Wall> walls = new(); List<Zone> zones = new(); List<Orb> orbs = new(); int uid = 100, freshLeft, ticks, course; Queue<string> names = new(); float fresh, wait, away, rest; bool opened, nested; List<Score> last = new(); (HashSet<string> augs, int level)? keptMate; readonly Dictionary<long, double> sight = new(); class Fall { public float at, eta, x, z; } List<Fall> drops = new();
    public Room(World w, string code, bool solo) { this.w = w; this.code = code; this.solo = solo; marks = new(this); }
    public void Dispose() { agents.ForEach(a => a.f.Dispose()); agents.Clear(); }

    // ---------- 房间 ----------
    public bool Join(Member m) { if (members.Count >= Rule.maxHumans) return false; m.side = Enumerable.Range(0, Rule.sides).FirstOrDefault(n => Crew(n) < 2); members.Add(m); m.send(new Joined { code = code, solo = solo }); Lobby(); return true; }
    string Call(Member m) { var n = m.profile.name; var k = members.TakeWhile(x => x != m).Count(x => x.profile.name == n); return k > 0 ? $"{n} {k + 1}" : n; } int Crew(int n) => members.Count(m => m.side == n);
    public RoomInfo Info() => solo || !opts.open || members.Count == 0 ? null : new() { code = code, host = members[0].profile.name, n = members.Count, max = Rule.maxHumans, mode = opts.mode, bots = opts.bots, diff = opts.diff, playing = phase != "lobby" };
    List<int> Pairs(int total) { var t = members.Select(m => 1 + m.side).ToList(); foreach (var n in t.Distinct().ToList()) if (t.Count < total && t.Count(x => x == n) < 2) t.Add(n); for (var i = 0; t.Count < total; i++) t.Add(10 + (i >> 1)); return t; }
    public void LeaveRoom(Member m) { if (m.agent?.alive == true) Eliminate(m.agent, null, "离开了战场"); members.Remove(m); Lobby(); }
    /// <summary>掉线：局内保留一段时间等待重连</summary>
    public bool DropOff(Member m) { m.online = false; m.send = _ => { }; if (m.agent?.alive == true) { m.offT = Rule.reconnect; m.agent.queue.Clear(); return true; } LeaveRoom(m); return false; }
    public void Resume(Member m, Action<Msg> send) { m.send = send; m.online = true; send(new Joined { code = code, solo = solo }); if (m.agent?.alive == true) { m.agent.ack = m.agent.lastQ += 1000; m.agent.queue.Clear(); SendStart(m.agent); if (phase == "play") send(new Go()); } else Lobby(); }
    public void Lobby() { foreach (var m in members) if (m.online) m.send(new LobbyMsg { playing = phase != "lobby", opts = opts, last = last.Select(s => { var c = s.Copy(); c.you = m.score == s; return c; }).ToList(), members = members.Select((x, i) => new MemberInfo { name = Call(x), hero = x.profile.hero, level = x.profile.level, ml = Office.MasterOf(x.profile, x.profile.hero), host = i == 0, you = x == m, side = x.side, state = x.agent?.state ?? "lobby" }).ToList() }); }
    public void Refresh(bool force = false) { if (force || phase == "lobby") Lobby(); }
    void Field(Msg m, Agent except = null) { foreach (var a in agents) if (a != except) a.Send(m); }
    static void Say(Agent a, string m, int c, bool big = false) => a.Send(new Note { m = m, c = c, big = big });
    public bool ExtractOpen => Rule.time - left >= Rule.extractOpen; public IEnumerable<Agent> Living => agents.Where(a => a.alive);

    public void Start() {
      if (phase != "lobby" || members.Count == 0) return; phase = "count"; wait = solo ? 1.5f : Rule.countdown; left = Rule.time; threat = 0; opened = paused = false; boxes.Clear(); monsters.Clear(); later.Clear(); tolls.Clear(); walls.Clear(); zones.Clear(); orbs.Clear(); sight.Clear(); last = new(); var d = w.d;
      foreach (var l in d.loot) AddBox(tierName[l.tier], l.tier, new(l.x, l.y, l.z), Items.Roll(l.tier).Select(NewItem), 0, l.ry); extracts = d.extracts.Skip(Rng.Chance(.5f) ? 0 : 3).Take(3).ToList(); drops = Rule.drops.Select((at, i) => { var s = d.dropSites[(i + Rng.Int(d.dropSites.Length)) % d.dropSites.Length]; return new Fall { at = at, x = s.x, z = s.z }; }).ToList();
      course = 0; rest = 2; int total = Math.Min(Rule.maxAgents, members.Count + (drill ? 0 : opts.bots)), k = Rng.Int(d.spawns.Length); var duo = opts.mode == "duo" ? Pairs(total) : null; var sides = duo != null ? duo.Distinct().Count() : opts.mode == "coop" ? total - members.Count + 1 : total; int Team(int i, bool bot) => duo != null ? duo[i] : opts.mode == "coop" && !bot ? 1 : 10 + i;
      var spot = new Dictionary<int, int>(); var order = d.spawns.OrderBy(s => Mathf.Atan2(s.x, s.z)).ToList(); // 队友出生在一起，其余人沿地图边缘均匀分布
      P2 Place(int t) { if (!spot.TryGetValue(t, out var s)) spot[t] = s = spot.Count; var p = order[(k + Mathf.RoundToInt(s * order.Count / (float)Math.Max(1, sides))) % order.Count]; return w.nav.RandomNear(p.x, p.z, 0, 2.5f) ?? p; }
      agents.ForEach(a => a.f.Dispose()); agents.Clear();
      for (var i = 0; i < members.Count; i++) {
        var m = members[i]; var load = drill ? m.profile.load.Copy() : Office.BeginRaid(m.profile); if (!drill) m.send(new ProfileMsg { p = m.profile }); var t = Team(i, false); var p = drill ? d.dropSites[0] : Place(t); var a = new Agent(uid++, Call(m), t, new Fighter(w, m.profile.hero), m); m.agent = a; m.score = null;
        Equip(a, load.Gear(), drill ? load.bag : load.bag.Concat(Office.Supplies(m.profile)), p); a.jobs = drill ? new() : PickJobs(Office.JobCount(m.profile)); a.rerolls += a.Talent("choice") + (a.Ml >= 10 ? 1 : 0); if (drill) { a.level = 6; a.pending = 6; Rebuild(a); a.hp = a.f.mods.hp; } a.phoenix = true; agents.Add(a);
      }
      names = new(Rng.Shuffle(Def.BotNames.Where(n => members.All(m => m.profile.name != n)))); away = 0; keptMate = null; if (mate != null && solo && agents.Count > 0) { var b = agents[0]; AddBot(b.team, w.nav.RandomNear(b.f.pos.x, b.f.pos.z, 1.5f, 3) ?? new(b.f.pos.x, b.f.pos.z), mate, b); } for (var i = members.Count; i < total; i++) { var t = Team(i, true); AddBot(t, Place(t)); }
      fresh = 0; freshLeft = drill ? 0 : opts.bots; if (drill) { foreach (var a in agents) SendStart(a); Lobby(); return; }
      foreach (var z in d.lairs) { if (agents.Any(a => M.Hyp(a.f.pos.x - z.x, a.f.pos.z - z.z) < (a.member != null ? Pace.clear : 20))) continue; foreach (var kind in z.kinds) Spawn(kind, new(z.x, z.z), z.r); }
      // 禁忌遗物：放进较好的箱子，离出生点有一段路；每个真人开局会听到其中一件的传闻
      var rare = Rng.Shuffle(Items.RelicIds); var vault = new List<Box>(); foreach (var b in boxes.Where(b => b.info.tier >= 1 && b.info.p.y < 2 && !agents.Any(a => a.member != null && Vector3.Distance(a.f.pos, b.center) < 42)).OrderByDescending(b => b.info.tier * .5f + Rng.F)) if (vault.Count < rare.Count && vault.All(v => Vector3.Distance(v.center, b.center) >= 26)) vault.Add(b); for (var i = 0; i < vault.Count; i++) { vault[i].items.Insert(0, NewItem("r_" + rare[i])); vault[i].info.empty = false; }
      foreach (var a in agents) if (a.member != null) a.rumor = vault.Where(b => !w.InLair(b.center.x, b.center.z) && agents.All(x => x.rumor != b)).OrderBy(b => Mathf.Abs(Vector3.Distance(b.center, a.f.pos) - 90)).FirstOrDefault();
      foreach (var p in Rng.Shuffle(d.broken).Where(p => !agents.Any(a => a.member != null && M.Hyp(a.f.pos.x - p.x, a.f.pos.z - p.z) < Pace.clear)).Take(4)) { var a = Rng.F * 6.28f; Spawn("lure", new(p.x + Mathf.Sin(a) * .42f, p.z + Mathf.Cos(a) * .42f), 0, 0).yaw = a; }
      foreach (var a in agents) if (a.member != null) SendStart(a); Lobby();
    }
    List<JobState> PickJobs(int n) => Rng.Shuffle(Def.Jobs.Keys.Where(j => j != "boss" || Rng.Chance(.35f))).Take(n).Select(id => new JobState { id = id }).ToList();
    void SendRumor(Agent a) { var it = a.rumor?.items.FirstOrDefault(i => Items.All[i.id].kind == "relic"); a.Send(new Rumor { id = it?.id, x = a.rumor?.info.p.x ?? 0, z = a.rumor?.info.p.z ?? 0 }); }
    void SendJobs(Agent a) => a.Send(new JobsMsg { j = a.jobs.Select(j => j.Copy()).ToList() });
    void Job(Agent a, string id, int n = 1) { var j = a.jobs.Find(x => x.id == id); if (j == null || j.done) return; j.n += n; if (j.n >= Def.Jobs[id].need) { j.done = true; Say(a, $"委托完成：{Def.Jobs[id].name}（活着回去才能领赏）", 0xe8c06b, true); } SendJobs(a); }
    Agent AddBot(int team, P2 p, string hero = null, Agent leader = null) {
      hero ??= Rng.Pick(Def.HeroIds); var name = names.Count > 0 ? names.Dequeue() : "无名氏"; names.Enqueue(name); var a = new Agent(uid++, name, team, new Fighter(w, hero), null); var d = opts.diff; string Charm() => Rng.Chance(new[] { .2f, .5f, .9f }[d]) ? Rng.Pick(Items.CharmIds) + Math.Min(3, Rng.Int(d + 1)) : null;
      Equip(a, new() { c = new[] { Charm(), Charm() }, armor = d == 0 ? null : d == 1 ? (Rng.Chance(.5f) ? "armor1" : null) : Rng.Chance(.6f) ? "armor2" : "armor1" }, new[] { "medkit", "tonic" }, p); a.phoenix = true; agents.Add(a); a.brain = new(this, a, leader != null ? 2 : d); a.leader = leader; AutoPick(a); return a;
    }
    /// <summary>搭档：走散了会赶上来，倒下 40 秒后带着原来的契约归队</summary>
    void Escort() {
      if (mate == null) return; var a = agents.Find(x => x.leader != null); var boss = a?.leader ?? agents.Find(x => x.member != null); if (boss?.alive != true) return; P2 Hidden() { for (var i = 0; i < 12; i++) { var p = w.nav.RandomNear(boss.f.pos.x, boss.f.pos.z, 7, 16); if (p != null && !w.Sees(boss.f.EyePos, p.At(1.5f))) return p; } return null; }
      if (a?.alive == true) { keptMate = (a.augs, a.level); var d = Vector3.Distance(a.f.pos, boss.f.pos); if (a.sinceHit > 6) { a.hp = Mathf.Min(a.f.mods.hp, a.hp + 14 * Step); a.san = Mathf.Max(a.san, 60); } if (d > 38 && ticks % 60 == 0) { var p = Hidden(); if (p != null) { a.f.Teleport(p.At(.05f)); a.track.Clear(); } } away = 0; return; }
      if ((away += Step) < 40 || ticks % 30 != 0) return; var q = Hidden(); if (q == null) return; away = 0; if (a != null) { agents.Remove(a); a.f.Dispose(); } var b = AddBot(boss.team, q, mate, boss); if (keptMate is var (augs, lv)) { b.level = lv; b.augs = new(augs); b.pending = 0; Rebuild(b); b.hp = b.f.mods.hp; } Field(new AgentAdd { a = Info(b) }); Say(boss, $"{b.name} 跟上来了", 0x9fd0e0);
    }
    static AgentInfo Info(Agent x) => new() { id = x.id, name = x.name, hero = x.f.hero, team = x.team, bot = x.member == null, ml = x.Ml };
    /// <summary>有 AI 调查员出局后，从远离所有人的地图边缘补充新的</summary>
    void Reinforce() {
      if (freshLeft <= 0 || left < 200 || Living.Count(a => a.brain != null && a.leader == null) >= opts.bots || (fresh += Step) < 35) return; fresh = 0; var (s, d) = w.d.spawns.Select(s => (s, d: Living.Min(a => M.Hyp(a.f.pos.x - s.x, a.f.pos.z - s.z)))).OrderByDescending(x => x.d).First(); if (d < 28) return;
      freshLeft--; var b = AddBot(1000 + uid, s); Field(new AgentAdd { a = Info(b) }); Field(new Note { m = $"{b.name} 走进了雾里", c = 0xcfe3f2 });
    }
    Mods ModsOf(Agent a) => Build.Make(a.f.hero, a.augs, a.member?.profile.talents, a.gear, a.level, a.Ml);
    void Equip(Agent a, Gear g, IEnumerable<string> bag, P2 p) { a.gear = g; a.bag = bag.Select(NewItem).ToList(); a.armor = a.armorMax = g.armor != null ? Items.All[g.armor].power : 0; var m = ModsOf(a); a.f.Reset(p.x, p.z, m, a.Talent("ultstart") * .1f + (a.Ml >= 9 ? .1f : 0)); a.sets = Build.Count(a.augs); a.hp = m.hp; a.shield = m.shield; }
    void SendStart(Agent a) {
      a.Send(new StartMsg { ml = a.Ml, q = a.lastQ, tal = new(a.member.profile.talents), id = a.id, hero = a.f.hero, x = a.f.pos.x, z = a.f.pos.z, solo = solo, drill = drill, mode = opts.mode, wait = Mathf.Max(0, wait), ext = extracts.Select(e => e.At()).ToList(), boxes = boxes.Select(b => b.info.Copy()).ToList(), walls = walls.Select(x => Info(x, a)).ToList(), zones = zones.Select(x => Info(x, a)).ToList(), agents = agents.Where(x => x.alive || x == a).Select(Info).ToList() });
      SendInv(a); SendAug(a); SendJobs(a); SendRumor(a); if (threat > 0) a.Send(new ThreatMsg { n = threat });
    }
    void Finish() {
      last = agents.Select(a => { var s = new Score { name = a.name, hero = a.f.hero, bot = a.member == null, isOut = a.state == "out", value = a.state == "out" ? a.Value : 0, kills = a.kills }; if (a.member != null) a.member.score = s; return s; }).OrderByDescending(s => s.isOut).ThenByDescending(s => s.value).ThenByDescending(s => s.kills).ToList();
      phase = "lobby"; agents.ForEach(a => a.f.Dispose()); agents.Clear(); monsters.Clear(); foreach (var m in members) m.agent = null; members.RemoveAll(m => !m.online); Lobby();
    }

    // ---------- 消息 ----------
    public void Handle(Member m, Msg msg) {
      var a = m.agent;
      switch (msg) {
        case StartReq: if (members[0] == m) Start(); return;
        case Side s: if (phase == "lobby" && s.n >= 0 && s.n < Rule.sides && m.side != s.n && Crew(s.n) < 2) { m.side = s.n; Lobby(); } return;
        case OptsMsg o: if (members[0] == m && !solo && phase == "lobby" && o.o != null && Def.Mode.ContainsKey(o.o.mode ?? "")) { opts = new() { mode = o.o.mode, bots = Mathf.Clamp(o.o.bots, 0, Rule.maxAgents - 1), diff = Mathf.Clamp(o.o.diff, 0, 2), open = o.o.open }; Lobby(); } return;
        case Pause p: if (solo) paused = p.on; return;
      }
      if (a?.alive != true || phase != "play") return;
      switch (msg) {
        case CmdMsg c: Enqueue(a, c.c); break; case Quit: Eliminate(a, null, "放弃了行动"); break; case Fog.OpenBox o: OpenBox(a, o.id); break; case CloseBox: a.open = null; break; case Fog.Take t: Take(a, t.u); break; case Use u: UseItem(a, u.u); break; case Fog.Toss u: Toss(a, u.u); break;
        case Fog.Pick p: Pick(a, p.i); break; case Reroll: if (a.pending > 0 && a.rerolls > 0) { a.rerolls--; a.choices = Build.Offer(a.augs, a.level, a.choices, a.f.hero); SendAug(a); } break;
      }
    }
    void Enqueue(Agent a, Cmd c) {
      if (c == null || float.IsNaN(c.x + c.z + c.a + c.p) || float.IsInfinity(c.x + c.z + c.a + c.p) || double.IsNaN(c.r) || c.q <= a.lastQ || c.q > a.lastQ + 1000) return;
      a.lastQ = c.q; a.queue.Enqueue(new() { q = c.q, x = Mathf.Clamp(c.x, -1, 1), z = Mathf.Clamp(c.z, -1, 1), a = c.a, p = Mathf.Clamp(c.p, -1.54f, 1.54f), b = c.b & 8191, r = c.r }); if (a.queue.Count > 30) a.queue.Dequeue();
    }

    // ---------- 契约与等级 ----------
    void SendAug(Agent a) { if (a.pending > 0 && a.choices.Count == 0) a.choices = Build.Offer(a.augs, a.level, a.choices, a.f.hero); a.Send(new AugMsg { lv = a.level, own = a.augs.ToList(), pending = a.pending, choices = new(a.choices), rerolls = a.rerolls }); }
    void GainXp(Agent a, float n) { if (drill) return; a.xp += n * a.f.mods.xp; var up = false; while (a.xp >= Build.XpNeed(a.level)) { a.xp -= Build.XpNeed(a.level); a.level++; up = true; a.hp = Mathf.Min(a.f.mods.hp, a.hp + 30); if (a.augs.Count + a.pending < Build.Augments.Length / 2) a.pending++; var d = Def.Heroes[a.f.hero]; if (a.level == Build.SkillAt) Say(a, $"技能解锁：{d.skill.name}（按 E）", 0xffe0a0, true); if (a.level == Build.UltAt) Say(a, $"大招解锁：{d.ult.name}（按 R）", 0xffe0a0, true); } if (up) { Rebuild(a); if (a.brain != null) AutoPick(a); else SendAug(a); } }
    void AutoPick(Agent a) { while (a.pending > 0) { a.choices = Build.Offer(a.augs, a.level, new List<string>(), a.f.hero); var best = 0; var bs = -1f; for (var i = 0; i < a.choices.Count; i++) { var s = Build.Aug(a.choices[i]).school; var v = (s is not School x ? .2f : x == Build.Native[a.f.hero] ? (a.sets[(int)x] < 2 ? .7f : .3f) : .8f + a.sets[(int)x] * .7f) + Rng.F * 1.2f; if (v > bs) { bs = v; best = i; } } Pick(a, best); } }
    void Pick(Agent a, int i) { if (a.pending <= 0 || i < 0 || i >= a.choices.Count) return; a.pending--; a.augs.Add(a.choices[i]); a.choices = new(); Rebuild(a); SendAug(a); }
    void Rebuild(Agent a) { var f = a.f; var o = f.mods; var m = ModsOf(a); f.mods = m; a.sets = Build.Count(a.augs); if (m.hp > o.hp) a.hp += m.hp - o.hp; a.hp = Mathf.Min(a.hp, m.hp); if (m.shield > o.shield) a.shield += m.shield - o.shield; a.shield = Mathf.Min(a.shield, m.shield); f.skill += Math.Max(0, m.skillMax - o.skillMax); SendInv(a); }

    // ---------- 物资 ----------
    Item NewItem(string id) => new(uid++, id);
    Box AddBox(string name, int tier, Vector3 p, IEnumerable<Item> items, int kind, float ry = 0) { var l = items.ToList(); var b = new Box { info = new() { id = uid++, name = name, tier = Math.Min(tier, 3), p = p, ry = ry, kind = kind, empty = l.Count == 0 }, center = p.Up(kind == 1 ? .2f : .4f), items = l, fresh = kind != 1 }; boxes.Add(b); return b; }
    void Spill(string name, int tier, Vector3 p, IEnumerable<Item> items) { var l = items.ToList(); if (l.Count > 0) Field(new BoxAdd { b = AddBox(name, tier, p, l, 1, Rng.F * 6).info.Copy() }); }
    public int Used(Agent a) => a.bag.Sum(i => Items.All[i.id].size); void SendInv(Agent a) => a.Send(new Inv { gear = a.gear.Copy(), armor = a.armorMax, bag = new(a.bag), cap = a.Cap });
    /// <summary>箱子内容只发给正在翻它的人，没搜出来的只告诉数量</summary>
    void SendBox(Box b) { foreach (var a in agents) if (a.open == b) a.Send(new BoxMsg { id = b.info.id, name = b.info.name, items = b.items.Take(b.revealed).ToList(), hidden = b.items.Count - b.revealed }); if (b.info.empty != (b.items.Count == 0)) { b.info.empty = !b.info.empty; Field(new BoxSet { id = b.info.id, empty = b.info.empty }); } }
    static bool Reach(Agent a, Box b) => Vector3.Distance(a.f.EyePos, b.center) < 3.5f;
    public void OpenBox(Agent a, int id) { var b = boxes.Find(x => x.info.id == id); if (b == null || !Reach(a, b)) return; a.open = b; if (b.fresh) { b.fresh = false; if (a.Has("nose")) b.items.Add(NewItem(Items.Roll(b.info.tier, 1)[0])); GainXp(a, b.info.kind == 2 ? 70 : 15 + b.info.tier * 10); } SendBox(b); Sound(a, "search", b.center, 16, 900); }
    public void Take(Agent a, int u) {
      var b = a.open; if (b == null) return; var i = b.items.FindIndex(x => x.u == u); if (i < 0 || i >= b.revealed) return; var it = b.items[i]; var d = Items.All[it.id]; var auto = (d.kind == "armor" && a.gear.armor == null) || (d.kind == "pack" && a.gear.pack == null) || (d.kind == "relic" && a.gear.r == null) || (d.kind == "charm" && a.gear.c.Contains(null)); // 有空位就直接穿上
      if (!auto && Used(a) + d.size > a.Cap) { Say(a, "背包空间不足", 0xff8a7a); return; } b.items.RemoveAt(i); b.revealed--; a.bag.Add(it); if (d.kind == "relic") foreach (var x in agents) if (x.rumor == b) { x.rumor = null; SendRumor(x); if (x != a) Say(x, $"有人先一步拿走了{d.name}", 0xe09070); } if (auto) UseItem(a, u); else SendInv(a); SendBox(b);
    }
    public void UseItem(Agent a, int u) {
      var i = a.bag.FindIndex(x => x.u == u); if (i < 0) return; var it = a.bag[i]; var d = Items.All[it.id]; var g = a.gear; void Back(string id, int dur = -1) { if (id != null) a.bag.Add(new(uid++, id, dur)); }
      switch (d.kind) {
        case "med": case "tonic": Medicate(a, d.kind); return; case "loot": return;
        case "pack": { var old = g.pack; var cap = a.Cap - (old != null ? (int)Items.All[old].power : 0) + (int)d.power; if (Used(a) - d.size + (old != null ? Items.All[old].size : 0) > cap) { Say(a, "换包后装不下现有物品", 0xff8a7a); return; } a.bag.RemoveAt(i); g.pack = it.id; Back(old); Rebuild(a); return; }
        case "relic": { a.bag.RemoveAt(i); Back(g.r); g.r = it.id; a.relicT = Mathf.Max(a.relicT, 3); a.gateT = 0; a.san = Mathf.Min(a.san, a.SanMax); SendInv(a); return; }
        case "charm": { var s = g.c[0] == null ? 0 : g.c[1] == null ? 1 : Items.All[g.c[0]].rarity <= Items.All[g.c[1]].rarity ? 0 : 1; a.bag.RemoveAt(i); Back(g.c[s]); g.c[s] = it.id; Rebuild(a); return; }
        default: { a.bag.RemoveAt(i); var old = g.armor; var dur = Mathf.RoundToInt(a.armor); g.armor = it.id; a.armorMax = d.power; a.armor = it.dur >= 0 ? it.dur : d.power; Back(old, dur); SendInv(a); return; }
      }
    }
    void Toss(Agent a, int u) { var i = a.bag.FindIndex(x => x.u == u); if (i < 0) return; var it = a.bag[i]; a.bag.RemoveAt(i); if (a.open != null) { a.open.items.Insert(a.open.revealed++, it); SendBox(a.open); } else Spill("丢弃的物资", 0, a.f.pos, new[] { it }); SendInv(a); }
    void Medicate(Agent a, string k) { if (a.medT > 0 || !a.Holds(k) || (k == "med" ? a.hp >= a.f.mods.hp : a.san >= a.SanMax)) return; if (k == "med" && a.Relic == "mask") { Say(a, "面具不允许你疗伤", 0xe09070); return; } a.medKind = k; a.medT = a.medMax = (k == "med" ? Player.medTime : Player.tonicTime) * a.f.mods.medTime; }

    // ---------- 战斗 ----------
    static Vector3 Rewind(Unit x, double ts) { var t = x.track; if (t.Count == 0) return x.Pos; for (var i = t.Count - 1; i > 0; i--) if (t[i - 1].ts <= ts) return Vector3.Lerp(t[i - 1].p, t[i].p, (float)((ts - t[i - 1].ts) / (t[i].ts - t[i - 1].ts))); return t[0].p; }
    (float t, Wall wall) BlockedBy(int team, Vector3 o, Vector3 d, float max) { var t = max; Wall hit = null; foreach (var x in walls) if (x.team != team) { var h = Fighter.RayWall(x.p, x.yaw, o, d); if (h >= 0 && h < t) { t = h; hit = x; } } return (t, hit); }
    void HitWall(Wall x, float n) { x.hp -= n; Field(new WallSet { id = x.id, hp = Mathf.Max(0, x.hp / Fighter.WallHp) }); }
    float DamageMul(Agent a, float hp, float max, bool full) => a.f.mods.dmg * Build.LevelPower(a.level) * (zones.Any(z => z.k == "light" && z.team == a.team && z.by.Has("l_sanct") && Vector3.Distance(z.p, a.f.pos) < z.r) ? 1.25f : 1) * (1 + (100 - a.san) / 100 * Sanity.power) * (a.Has("greed") ? 1 + Mathf.Min(.5f, a.Value / 500f * .05f) : 1) * (a.Has("execute") && hp < max * .35f ? 1.5f : 1) * (a.Has("first") && full ? 1.4f : 1) * (a.Has("abyss") && a.san < 50 ? 1.3f : 1) * (a.Relic == "tide" ? (w.Lit(a.f.pos.x, a.f.pos.z) ? .75f : 1.4f) : 1);
    public List<Unit> Foes(int team) { var l = new List<Unit>(); foreach (var a in agents) if (a.alive && a.team != team) l.Add(a); if (team != -1) l.AddRange(monsters); return l; }
    public void Push(Unit x, float dx, float dz, float v, Agent by, float up = 0) { if (x is Monster m) { m.Push(dx, dz, v); return; } var a = (Agent)x; var l = Mathf.Max(M.Hyp(dx, dz), 1e-3f); a.f.vel = new(dx / l * v, Mathf.Max(a.f.vel.y, up > 0 ? up : v * .22f), dz / l * v); a.f.grounded = false; a.f.jetT = .35f; if (by != null && v > 9) { a.slamBy = by; a.slamT = .5f; } }
    public void Stagger(Unit x, float t) { if (x is Monster m) m.Stagger(t); else ((Agent)x).f.stunT = Mathf.Max(((Agent)x).f.stunT, t); }
    public void Root(Unit x, float t) { if (x is Agent a) a.f.rootT = Mathf.Max(a.f.rootT, t); else { var m = (Monster)x; m.rootT = Mathf.Max(m.rootT, m.Boss ? t * .3f : t); } }
    static void Slow(Unit x, float t) { if (x is Agent a) a.f.slowT = Mathf.Max(a.f.slowT, t); else ((Monster)x).slowT = Mathf.Max(((Monster)x).slowT, t); }
    static void SendHits(Agent a, params HitInfo[] h) => a.Send(new HitMsg { hits = h.ToList() });

    /// <summary>近战命中：按出手者画面里的目标位置判定（延迟补偿），可同时命中多个</summary>
    void SwingAt(Agent a, Cmd c, int k) {
      var f = a.f; var s = Def.Swings[f.hero][k]; var eye = f.EyePos; var ts = Math.Clamp(c.r, time - Rule.rewind, time); var reach = s.reach * f.mods.reach; var hits = new List<HitInfo>(); var blocked = false;
      foreach (var x in walls) if (x.team != a.team) { var t = Fighter.RayWall(x.p, x.yaw, eye, f.Forward); if (t >= 0 && t < reach) { HitWall(x, s.dmg); blocked = true; hits.Add(new(eye + f.Forward * t, s.dmg, 3)); } }
      if (!blocked) foreach (var t in Foes(a.team)) {
        var p = Rewind(t, ts); if (!Fighter.InSwing(eye, f.yaw, f.pitch, p, t.Scale, reach, s.arc) || !w.Sees(eye, t.Chest)) continue;
        void Hit(List<HitInfo> o) { var at = Vector3.Lerp(t.Chest, eye, .25f); var r = Strike(a, t, s.dmg); o.Add(new(at, r.n, r.dead ? 2 : r.guard ? 3 : k == 2 ? 1 : 0)); if (r.guard) return; if (f.mods.twin && !r.dead) { var e = Strike(a, t, s.dmg * .4f); o.Add(new(at, e.n, e.dead ? 2 : 0)); r.dead = e.dead; } if (!r.dead) { Push(t, t.Pos.x - f.pos.x, t.Pos.z - f.pos.z, s.push * 1.6f, null); Stagger(t, t is Monster ? (f.hero == "rivet" ? .35f : k == 2 ? .3f : .12f) : 0); } }
        if (t is Agent x && x.member != null && x.f.hero == "warden" && !x.f.Parrying) Defer(x, 0, () => { if (!x.alive || !a.alive) return; var late = new List<HitInfo>(); Hit(late); if (late.Count > 0) a.Send(new HitMsg { hits = late }); }); else Hit(hits);
      }
      if (hits.Count > 0) a.Send(new HitMsg { hits = hits }); Noise(a, 12); Sound(a, "melee", f.pos, 34); if (a.Has("w_wave") && k == 2) Loose(a, 5, eye + f.Forward * .9f, f.Forward, 19, .74f, 72, 0, pierce: new()); if (a.Has("r_quake") && ++a.blows % 3 == 0) Blast(a, (f.pos + f.Flat * 1.8f).Up(.6f), 5, 72, "slam");
    }
    /// <summary>放出一枚不经客户端预测的弹道，所有人都由房主通知</summary>
    void Loose(Agent a, int k, Vector3 p, Vector3 d, float speed, float life, float dmg, float turn, HashSet<int> pierce = null, bool child = false, int tg = 0) { var b = new Orb { n = uid++, k = k, team = a.team, by = a, p = p, d = d.normalized, speed = speed, life = life, dmg = dmg, turn = turn, tg = tg, pierce = pierce, child = child }; orbs.Add(b); Field(new OrbMsg { n = b.n, id = a.id, k = k, p = p, v = b.d * speed, tg = tg }); }
    public static int OrbId(int agent, int q, int i) => 1000000 + agent * 200000 + q % 50000 * 4 + i;
    void Cast(Agent a, Cmd c, int k) {
      var f = a.f; var lamp = f.hero == "lantern"; var S = lamp ? Spell.lantern : Spell.binder; var b = f.Forward; var n = f.mods.twin ? 2 : 1; var eye = f.EyePos; var tg = Homing(a, eye, b);
      for (var i = 0; i < n; i++) { var off = (k == 2 ? (f.queue - (f.mods.volley - 1) / 2f) * .05f : 0) + (n > 1 ? (i - .5f) * .05f : 0); var o = new Orb { n = OrbId(a.id, c.q, i), k = lamp ? 2 : k == 2 ? 1 : 0, team = a.team, by = a, p = eye + b * .5f, d = Quaternion.Euler(0, off * Mathf.Rad2Deg, 0) * b, speed = S.speed * f.mods.reach, life = S.life, dmg = k == 2 ? Spell.whisperDmg : S.dmg, turn = k == 2 ? S.turn * 1.6f : S.turn, tg = tg }; orbs.Add(o); Field(new OrbMsg { n = o.n, id = a.id, k = o.k, p = o.p, v = o.d * o.speed, tg = tg }, a); }
      Field(new Act { id = a.id, k = "cast", n = k }, a); Noise(a, 20); Sound(a, "spell", f.pos, 46);
    }
    int Homing(Agent a, Vector3 eye, Vector3 f) { var best = 0; var bs = .985f; foreach (var t in Foes(a.team)) { if (t is Agent x && x.f.cloakT > 0) continue; var d = t.Chest - eye; var l = d.magnitude; if (l > 45) continue; var s = Vector3.Dot(d, f) / l; if (s > bs && w.Sees(eye, t.Chest)) { bs = s; best = t.id; } } return best; }
    Unit Find(int id) => (Unit)agents.Find(a => a.id == id && a.alive) ?? monsters.Find(m => m.id == id);
    void MoveOrbs() {
      var flying = orbs; orbs = new(); foreach (var o in flying) if (Fly(o)) orbs.Add(o); // 命中时可能放出新的弹道，不能边遍历边改同一个数组
    }
    bool Fly(Orb o) {
      o.life -= Step; var t = o.tg != 0 ? Find(o.tg) : null; if (t != null && o.turn > 0) { var to = (t.Chest - o.p).normalized; if (Vector3.Dot(to, o.d) > (o.child ? -.9f : .2f)) o.d = Vector3.Lerp(o.d, to, Mathf.Min(1, o.turn * Step * 2.2f)).normalized; }
      var len = o.speed * Step; var hitW = w.Ray(o.p, o.d, len, out var h); if (hitW) len = h.distance; var (bt, wall) = BlockedBy(o.team, o.p, o.d, len); if (wall != null) len = bt; void End() => Field(new OrbEnd { n = o.n, p = o.p });
      if (o.pierce != null) { foreach (var x in Foes(o.team)) { var b = o.pierce.Contains(x.id) ? -1 : Fighter.RayBody(x.Pos, x.Scale, o.p, o.d, .75f, x.Tall); if (b < 0 || b > len) continue; o.pierce.Add(x.id); var c = x.Chest; var e = Strike(o.by, x, o.dmg, o.p); SendHits(o.by, new HitInfo(c, e.n, e.dead ? 2 : e.guard ? 3 : 1)); } o.p += o.d * len; if (!hitW && wall == null && o.life > 0) return true; if (wall != null) HitWall(wall, o.dmg); End(); return false; }
      Unit who = null; foreach (var x in Foes(o.team)) { var b = Fighter.RayBody(x.Pos, x.Scale, o.p, o.d, .12f, x.Tall); if (b >= 0 && b <= len) { len = b; who = x; } } if (o.k == 2 && o.by != null) foreach (var x in Living) if (x.team == o.team && x != o.by && x.hp < x.f.mods.hp) { var b = Fighter.RayBody(x.f.pos, 1, o.p, o.d, .2f); if (b >= 0 && b <= len) { len = b; who = x; } }
      o.p += o.d * len; if (who == null) { if (!hitW && wall == null && o.life > 0) return true; if (wall != null) HitWall(wall, o.dmg); End(); return false; }
      if (who is Agent ally && ally.team == o.team) { ally.hp = Mathf.Min(ally.f.mods.hp, ally.hp + o.dmg); SendHits(o.by, new HitInfo(o.p, o.dmg, 4)); ally.Send(new FxMsg { k = "heal", p = o.p, id = ally.id }); End(); return false; }
      if (who is Agent foe && foe.f.hero == "warden" && foe.member != null && !foe.f.Parrying) { Defer(foe, 0, () => { if (foe.alive && Land(o, foe)) orbs.Add(o); }); return false; } return Land(o, who);
    }
    /// <summary>弹道打在敌人身上；返回 true 表示被弹回，继续飞行</summary>
    bool Land(Orb o, Unit who) {
      var src = (Unit)o.by ?? o.mon; void End() => Field(new OrbEnd { n = o.n, p = o.p });
      if (who is Agent g && Guard(g, o.p) == 2) { o.team = g.team; o.by = g; o.mon = null; o.d = src != null ? (src.Chest - o.p).normalized : -o.d; o.tg = src?.id ?? 0; o.turn = .8f; o.life = 1.6f; o.dmg *= 1.5f; o.speed *= 1.25f; End(); o.n = uid++; Field(new FxMsg { k = "parry", p = o.p, id = g.id }); Field(new OrbMsg { n = o.n, id = g.id, k = o.k, p = o.p, v = o.d * o.speed, tg = o.tg }); return true; }
      if (o.by != null) { var r = Strike(o.by, who, o.dmg, o.p); SendHits(o.by, new HitInfo(o.p, r.n, r.dead ? 2 : r.guard ? 3 : o.k == 1 ? 1 : 0)); if (!r.dead) Stagger(who, who is Monster ? .1f : 0); After(o, who); } else if (who is Agent a) { HurtAgent(a, o.dmg, o.p, null, o.mon); Scare(a, o.k == 4 ? 6 : 3); } End(); return false;
    }
    /// <summary>觉醒对法术命中的改造：分裂虚空、爆燃</summary>
    void After(Orb o, Unit who) {
      var a = o.by; if (!a.alive || o.child) return; List<Unit> Near(float r) => Foes(a.team).Where(t => t != who && Vector3.Distance(t.Chest, o.p) < r && w.Sees(o.p, t.Chest)).OrderBy(t => Vector3.Distance(t.Chest, o.p)).ToList();
      if (a.Has("b_split") && o.k < 2) { var l = Near(12); var side = new Vector3(o.d.z, .15f, -o.d.x); var at = o.p - o.d * .7f; for (var s = 1; s >= -1; s -= 2) Loose(a, 0, at + side * (s * .4f), side * s - o.d * .2f, 20, 1, o.dmg * .55f, 7, child: true, tg: (l.ElementAtOrDefault(s > 0 ? 0 : 1) ?? l.FirstOrDefault() ?? who).id); }
      if (a.Has("l_flare") && o.k == 2) { Field(new Boom { p = o.p, r = 3.5f, k = "flare" }); var hits = new List<HitInfo>(); foreach (var t in Near(3.5f)) { var c = t.Chest; var e = Strike(a, t, o.dmg * .6f, o.p); hits.Add(new(c, e.n, e.dead ? 2 : 0)); } if (hits.Count > 0) a.Send(new HitMsg { hits = hits }); }
    }
    /// <summary>挨打一方看到的画面比房主晚一个往返延迟：等他当时的输入到了再结算，看准了格挡就算数</summary>
    void Defer(Agent x, double extra, Action run) { var ms = x.member?.online == true ? Math.Min(Parry.maxDelay * 1000, x.ping + extra) : 0; if (ms < Step * 1000) run(); else later.Add((time + ms, run)); }
    void SettleHits() { for (var i = 0; i < later.Count;) if (later[i].at <= time) { var r = later[i].run; later.RemoveAt(i); r(); } else i++; }
    /// <summary>0 未格挡 1 格挡 2 弹反</summary>
    static int Guard(Agent x, Vector3 from) { if (!x.f.Blocking) return 0; float dx = from.x - x.f.pos.x, dz = from.z - x.f.pos.z, l = Mathf.Max(M.Hyp(dx, dz), 1e-3f); if ((dx * Mathf.Sin(x.f.yaw) + dz * Mathf.Cos(x.f.yaw)) / l < .15f) return 0; return x.f.Parrying ? 2 : 1; }
    (float n, bool dead, bool guard) Strike(Agent a, Unit x, float b, Vector3? from = null) {
      a.hits++; a.exposed = 8; var echo = !nested; b *= Reactor.Bonus(a, x); if (echo) b *= Windup(a, x); (float n, bool dead, bool guard) res; var c = x.Chest;
      if (x is Agent t) { if (!t.alive) return default; var m = t.f.mods; var g = Guard(t, from ?? a.f.pos); var n = b * (a.member != null ? 1 : t.member == null ? .55f : Rival) * DamageMul(a, t.hp, m.hp, t.hp >= m.hp && t.shield >= m.shield); var iv = t.invul > 0; var dealt = HurtAgent(t, n, from ?? a.f.pos, a, null); Reward(a, dealt, t); res = (g == 2 || (iv && dealt <= 0) ? 0 : g > 0 ? n * .3f : n, !t.alive, g > 0); if (a.Has("frost")) Slow(t, 1.5f); }
      else { var q = (Monster)x; if (q.hp <= 0) return default; if (q.Unaware && !nested) { b *= (from != null ? Stealth.spell : Stealth.melee) * a.f.mods.sneak; a.Send(new FxMsg { k = "sneak", p = c, id = a.id }); Job(a, "sneak"); } else if (q.tiredT > .25f && !nested) { b *= 1.45f; a.Send(new FxMsg { k = "open", p = c, id = a.id }); } var n = b * DamageMul(a, q.hp, q.maxHp, q.hp >= q.maxHp); Reward(a, Mathf.Min(n, q.hp), q); q.hp -= n; q.Provoke(a.id, a.f.EyePos); if (a.Has("frost")) Slow(q, 1.5f); if (q.hp <= 0) Slay(q, a); res = (n, q.hp <= 0, false); }
      if (echo && a.alive && !res.guard) marks.Hit(a, x);
      if (echo && a.alive) { nested = true; if (a.Has("chain") && a.hits % 4 == 0) foreach (var f in Foes(a.team).Where(f => f != x && Vector3.Distance(f.Chest, c) < 10 && w.Sees(c, f.Chest)).OrderBy(f => Vector3.Distance(f.Chest, c)).Take(2).ToList()) { var fc = f.Chest; Field(new ChainMsg { a = c, b = fc }); var k = Strike(a, f, b * .6f); SendHits(a, new HitInfo(fc, k.n, k.dead ? 2 : 0)); } if (a.Has("tentacle") && a.hits % 6 == 0) AddZone("tent", a, c.Y(FloorAt(c)), 2.4f, 1.6f); nested = false; } return res;
    }
    /// <summary>蓄好的一击：以血还血、影袭、高压。返回伤害倍率</summary>
    float Windup(Agent a, Unit x) {
      var k = 1f; void Pop(string n, int c) => a.Send(new Pop { m = n, c = c }); if (a.duelT > 0) { a.duelT = 0; k *= 2.2f; marks.Add(x, School.blood, a, 3); Pop("以血还血", 0xff6a60); } if (a.shadowT > 0) { a.shadowT = 0; k *= 1.8f; Pop("影袭", 0xc0a0ff); }
      if (a.charged) { a.charged = false; a.dist = 0; k *= 2; Pop("高压释放", 0xa0e8f0); var c = a.f.Chest; Field(new Boom { p = c, r = 4.5f, k = "steam" }); foreach (var t in Foes(a.team)) if (Vector3.Distance(t.Chest, c) < 4.5f) { Push(t, t.Pos.x - a.f.pos.x, t.Pos.z - a.f.pos.z, 9, null, 3); Stagger(t, .35f); marks.Add(t, School.steam, a, 2); } } return k;
    }
    // 印记与反应用到的动作
    public float Harm(Agent by, Unit x, float n) { if (x is Agent t) { if (!t.alive) return 0; var d = HurtAgent(t, n * (by.member != null ? 1 : t.member == null ? .55f : Rival), by.f.pos, by, null, true); Reward(by, d, t); return d; } var m = (Monster)x; if (m.hp <= 0) return 0; Reward(by, Mathf.Min(n, m.hp), m); m.hp -= n; m.Provoke(by.id, by.f.EyePos); if (m.hp <= 0) Slay(m, by); return n; }
    public void Bless(Agent by, float hp, float san) { foreach (var a in Living) if (a.team == by.team && Vector3.Distance(a.f.pos, by.f.pos) < 14) { a.hp = Mathf.Min(a.f.mods.hp, a.hp + hp); a.san = Mathf.Min(a.SanMax, a.san + san); a.Send(new FxMsg { k = "heal", p = a.f.pos, id = a.id }); } }
    public void BurstFx(Unit x, Agent by, float n) { Field(new Boom { p = x.Chest, r = 1.8f, k = "steam" }); SendHits(by, new HitInfo(x.Chest, n, 1)); }
    public void TellReact(string k, Unit x, Agent by, float n, bool combo) { foreach (var a in agents) if (a == by || a.team == by.team || Vector3.Distance(a.f.pos, by.f.pos) < 60) a.Send(new ReactMsg { k = k, p = x.Chest, n = Mathf.RoundToInt(n), me = a == by || (combo && a.team == by.team), co = combo }); Sound(by, "skill", by.f.pos, 45); }
    /// <summary>AI 调查员打真人的伤害倍率</summary>
    float Rival { get { var full = Tier.rival[opts.diff]; return Mathf.Min(full, Tier.rivalStart + (full - Tier.rivalStart) * (Rule.time - left) / Tier.rivalRamp); } }
    void Reward(Agent a, float dealt, Unit x) { var m = a.f.mods; if (a.f.ultT <= 0) a.f.ult = Mathf.Min(1, a.f.ult + dealt / Player.ultCharge * m.ultRate); var k = (a.Has("leech") ? (x[School.blood].n > 0 ? .16f : .08f) : 0) + (a.f.Hunting ? .4f : 0); if (k > 0 && a.alive) a.hp = Mathf.Min(m.hp, a.hp + dealt * k); }
    static void Scare(Agent a, float n) => a.san = Mathf.Max(0, a.san - n * a.f.mods.calm);
    /// <summary>对调查员造成伤害，返回实际扣除量</summary>
    float HurtAgent(Agent x, float n, Vector3 from, Agent by, Monster mon, bool reflect = false, string why = "死于疯狂") {
      if (!x.alive || x.invul > 0) return 0; var g = reflect ? 0 : Guard(x, from); var f = x.f;
      if (g == 2) { x.Send(new Hurt { p = from, b = 2 }); Field(new FxMsg { k = "parry", p = f.Chest, id = x.id }); if (by != null && Vector3.Distance(by.f.pos, f.pos) < 5) Stagger(by, .75f); mon?.Stagger(1.4f); f.atkCd = 0; f.guardCd = 0; f.ult = Mathf.Min(1, f.ult + .04f); if (x.Has("w_duel")) { x.duelT = 4; x.hp = Mathf.Min(f.mods.hp, x.hp + 35); } return 0; }
      if (g > 0) n *= .3f; if (n > 0 && walls.Any(q => q.team == x.team && q.by.Has("r_fort") && Vector3.Distance(q.p, f.pos) < 6.5f)) n *= .65f; var rem = n; x.sinceHit = 0; x.medT = 0; void Eat(ref float v) { var d = Mathf.Min(v, rem); v -= d; rem -= d; } Eat(ref x.shield); Eat(ref x.armor); Eat(ref x.hp); if (drill && x.member != null) x.hp = Mathf.Max(1, x.hp); x.Send(new Hurt { p = from, n = Mathf.RoundToInt(n), b = g }); if (by != null) x.lastFoe = by.id; else if (mon != null) x.lastFoe = mon.id;
      if (!reflect && x.Has("thorns")) { if (by != null) HurtAgent(by, n * .35f, f.pos, x, null, true); else if (mon != null) { mon.hp -= n * .35f; if (mon.hp <= 0) Slay(mon, x); } var foe = (Unit)by ?? mon; if (foe != null) marks.Add(foe, School.blood, x, 2); }
      if (x.hp > 0 && x.grit && x.hp < f.mods.hp * .3f && x.Talent("grit") > 0) { x.grit = false; x.shield = f.mods.shield; x.Send(new Pop { m = "困兽：护盾回满", c = 0xffb070 }); } if (x.hp > 0 || !x.alive) return n - rem;
      if (x.Has("phoenix") && x.phoenix) { x.phoenix = false; x.hp = f.mods.hp * .6f; x.invul = 1.5f; Field(new FxMsg { k = "phoenix", p = f.pos, id = x.id }); Ignite(x, 7, 4); return n - rem; } Eliminate(x, by, mon != null ? $"被{mon.def.name}撕碎" : by != null ? $"被 {by.name} 击倒" : why); return n - rem;
    }
    void Ignite(Agent a, float r, int n) { foreach (var t in Foes(a.team)) if (Vector3.Distance(t.Chest, a.f.pos) < r) marks.Add(t, School.fire, a, n); }
    void OnKill(Agent a, Vector3 at) {
      var f = a.f; if (a.Has("frenzy")) { f.fury = Mathf.Min(5, f.fury + 1); f.furyT = 12; } if (a.Has("w_shadow") || f.Hunting) { f.shift = f.mods.shiftMax; f.shiftCd = 0; } if (a.Has("b_pact") && zones.Any(z => z.k == "tent" && z.by == a && M.Flat(z.p, at) < z.r + 1)) { f.skill = f.mods.skillMax; f.skillCd = 0; a.Send(new Pop { m = "触手饱食", c = 0xc090ff }); }
      if (a.Relic == "goat" && a.alive) { a.hp = Mathf.Min(f.mods.hp, a.hp + 35); a.san = Mathf.Min(a.SanMax, a.san + 6); a.Send(new FxMsg { k = "heal", p = f.pos, id = a.id }); } if (a.Has("midas")) { var id = "gear"; while (Items.All[id].rarity < 1) id = Items.Roll(2, 1)[0]; Spill("黄衣赠礼", 2, new(at.x + .7f, 0, at.z + .7f), new[] { NewItem(id) }); } if (a.Has("boom")) { Ignite2(a, at, 4.5f); Blast(a, at, 4.5f, 60, "corpse"); }
    }
    void Ignite2(Agent a, Vector3 at, float r) { foreach (var t in Foes(a.team)) if (Vector3.Distance(t.Chest, at) < r) marks.Add(t, School.fire, a, 1); }
    void Slay(Monster m, Agent a) {
      if (!monsters.Remove(m)) return; a.mons++; Field(new MonGone { id = m.id, p = m.pos, kind = m.kind }); var ids = m.Boss ? Items.Roll(3, 4).Append("tome").Append("r_" + Rng.Pick(Items.RelicIds)) : m.kind == "lure" ? Items.Roll(2, 3) : m.kind == "fry" ? (Rng.Chance(.16f) ? Items.Roll(0, 1) : new()) : Rng.Chance(.7f) ? Items.Roll(Math.Min(2, m.def.tier + threat / 2), 1 + m.def.tier) : new();
      Spill($"{m.def.name}的遗骸", m.Boss ? 3 : m.def.tier, m.pos, ids.Select(NewItem)); if (m.Boss) { Field(new Note { m = $"{a.name} 放逐了修格斯！", c = 0xe8c06b, big = true }); a.boss++; Job(a, "boss"); } else if (m.kind != "fry") Job(a, m.kind); ShareXp(a, m.def.xp); marks.Spill(m, a); OnKill(a, m.Chest);
    }
    void Eliminate(Agent x, Agent by, string reason) {
      if (!x.alive) return; var pos = x.f.pos; var g = x.gear; x.killer = by; if (x.member != null && !drill) { x.kept = Office.Salvage(Office.SafeRoom(x.member.profile), x.bag.Select(i => i.id)); foreach (var id in x.kept) x.bag.RemoveAt(x.bag.FindIndex(i => i.id == id)); } // 保住的不会再掉在地上
      var drop = x.bag.Concat(new[] { g.c[0], g.c[1], g.pack, g.r }.Where(i => i != null).Select(NewItem)).ToList(); if (g.armor != null && x.armor > 5) drop.Add(new(uid++, g.armor, Mathf.RoundToInt(x.armor))); Settle(x, false, reason); if (by != null) { by.kills++; ShareXp(by, 110); }
      Spill($"{x.name}的遗物", 2, pos.Y(Mathf.Max(0, FloorAt(pos))), drop); foreach (var a in agents) if (a != x) a.Send(new Gone { id = x.id, dead = true, p = pos, a = by?.name ?? "", b = x.name, h = by?.f.hero ?? "", you = a == by ? 1 : 0 }); if (by != null) OnKill(by, pos.Up(1));
    }
    float FloorAt(Vector3 p) => w.Ray(p.Up(.5f), Vector3.down, 20, out var h) ? h.point.y : 0;
    void Settle(Agent x, bool win, string reason) {
      x.alive = false; x.state = win ? "out" : "dead"; x.open = null; x.queue.Clear(); Settle s = null; var t = Rule.time - left;
      if (win) { if (x.gear.r != null || x.Holds("relic")) Job(x, "relic"); if (x.san < 40) Job(x, "brink"); if (x.kills == 0) Job(x, "quiet"); Job(x, "rich", x.Value); }
      if (x.member != null && !drill) { s = Office.EndRaid(x.member.profile, new() { win = win, hero = x.f.hero, boss = x.boss, kept = x.kept, kills = x.kills, mons = x.mons, gear = x.gear, bag = x.bag.Select(i => i.id).ToList(), time = t, jobs = x.jobs.Select(j => new JobDone { id = j.id, ok = j.done }).ToList() }); x.Send(new ProfileMsg { p = x.member.profile }); }
      x.Send(new Over { win = win, reason = reason, items = x.bag.Select(i => i.id).Concat(x.gear.r != null ? new[] { x.gear.r } : new string[0]).ToList(), kills = x.kills, mons = x.mons, time = t, augs = x.augs.ToList(), settle = s }); Lobby();
    }
    void ShareXp(Agent a, float n) { GainXp(a, n); foreach (var x in Living.ToList()) if (x != a && x.team == a.team && Vector3.Distance(x.f.pos, a.f.pos) < 45) GainXp(x, n * .6f); }
    /// <summary>声纹：让听得见的真人知道大致位置</summary>
    void Sound(Unit src, string k, Vector3 p, float r, float gap = 400) {
      if (src is Agent a) { if (a.quiet && k == "step") return; if (Vector3.Distance(a.f.pos, p) < 2.5f) { a.loudAt = time; a.loudR = r; } if (a.earT.TryGetValue(k, out var t) && time - t < gap) return; a.earT[k] = time; } else if (src is Monster m) { m.loudAt = time; m.loudR = r; if (time - m.earT < gap) return; m.earT = time; }
      var from = src != null && Vector3.Distance(src.Pos, p) < 2.5f ? src.id : 0; foreach (var v in Living) { if (v.member == null || v == src || (src is Agent s && s.team == v.team)) continue; var d = M.Flat(p, v.f.pos); if (d > r || d < .5f) continue; var q = Whereabouts(v, p); v.Send(new Ear { s = from, k = k, x = q.x, z = q.y, h = (int)q.z, d = 1 - d / r }); }
    }
    /// <summary>听声辨位：14 米内准确，再远只知道方向和大约几个 5 米</summary>
    static Vector3 Whereabouts(Agent v, Vector3 p) { var o = v.f.pos; float dx = p.x - o.x, dz = p.z - o.z, d = M.Hyp(dx, dz), k = d < 14 ? 1 : Mathf.Round(d / 5) * 5 / d, h = p.y - o.y; return new(o.x + dx * k, o.z + dz * k, h > 2.6f ? 1 : h < -2.6f ? -1 : 0); }
    void Trails() {
      if (ticks % 7 != 0) return; foreach (var v in Living) { if (v.member?.online != true) continue; var l = new List<(float d, Vector4 e)>(); void Add(Unit x, double keep) { if (time - x.loudAt > keep) return; var d = M.Flat(x.Pos, v.f.pos); if (d < x.loudR && d > .5f) { var q = Whereabouts(v, x.Pos); l.Add((d, new(x.id, q.x, q.y, q.z))); } } foreach (var a in Living) if (a.team != v.team) Add(a, a.quiet ? 0 : 600); foreach (var m in monsters) Add(m, 200); if (l.Count > 0) v.Send(new Trail { l = l.OrderBy(x => x.d).Take(10).Select(x => x.e).ToList() }); }
    }
    void Noise(Agent a, float r) { if (a.quiet) r *= .35f; foreach (var m in monsters) if (m.state == Mood.patrol && M.Flat(m.pos, a.f.pos) < r) m.Alert(a.f.pos); }
    void Blast(Agent by, Vector3 p, float r, float dmg, string k) {
      Sound(by, "skill", p, 60); Field(new Boom { p = p, r = r, k = k }); var hits = new List<HitInfo>(); foreach (var x in Foes(by.team)) { var c = x.Chest; var d = Vector3.Distance(c, p); if (d >= r || !w.Sees(p, c)) continue; var e = Strike(by, x, dmg * (1 - d / r * .6f)); hits.Add(new(c, e.n, e.dead ? 2 : 0)); if (k == "slam" && !e.dead) { Push(x, c.x - p.x, c.z - p.z, 13, by, 8); Stagger(x, .6f); } } if (hits.Count > 0) by.Send(new HitMsg { hits = hits });
    }

    // ---------- 技能 ----------
    void AddZone(string k, Agent a, Vector3 p, float r, float t) { var z = new Zone { id = uid++, k = k, team = a.team, by = a, p = p, r = r, left = t }; zones.Add(z); foreach (var x in agents) x.Send(new ZoneMsg { z = Info(z, x) }); }
    Vector3 AimSpot(Agent a, float max) { var e = a.f.EyePos; var f = a.f.Forward; var p = e + f * Mathf.Max(.5f, (w.Ray(e, f, max, out var h) ? h.distance : max) - .4f); p.y = FloorAt(p); return p; }
    void UseSkill(Agent a) {
      var f = a.f; Sound(a, "skill", f.pos, 45); Field(new Act { id = a.id, k = "skill" }, a);
      if (f.hero == "warden") { a.hp = Mathf.Max(1, a.hp - 25); a.Send(new FxMsg { k = "mad", p = f.pos, id = a.id }); } if (f.hero == "rivet") { var x = new Wall { id = uid++, by = a, team = a.team, p = f.pos + f.Flat * 2, yaw = f.yaw, hp = Fighter.WallHp, left = Fighter.WallTime }; walls.Add(x); foreach (var v in agents) v.Send(new WallMsg { w = Info(x, v) }); }
      if (f.hero == "binder") { Scare(a, 5); var big = a.Has("b_pact"); AddZone("tent", a, AimSpot(a, 24), 3.6f * (big ? 1.35f : 1), 3.6f * (big ? 1.6f : 1)); } if (f.hero == "lantern") AddZone("light", a, f.pos, 5.2f, 7);
    }
    void UseRelic(Agent a) {
      var k = a.Relic; if (k == null || Items.Relics[k].cd <= 0 || a.relicT > 0 || a.gateT > 0) return; var f = a.f; if (k == "bell") { a.relicT = Items.Relics[k].cd; RingToll(f.pos, 8); }
      if (k == "glass" && a.past.Count > 0) { var q = a.past[0]; a.relicT = Items.Relics[k].cd; Field(new Act { id = a.id, k = "shift", n = 1, p = f.pos }, a); f.Teleport(q.p); f.vel = default; a.hp = Mathf.Max(a.hp, Mathf.Min(f.mods.hp, q.hp)); a.shield = Mathf.Max(a.shield, Mathf.Min(f.mods.shield, q.sh)); a.slamBy = null; Scare(a, 15); a.past.Clear(); a.Send(new FxMsg { k = "rewind", p = f.pos, id = a.id }); }
      if (k == "key") { a.gateT = .01f; Noise(a, 30); foreach (var x in agents) if (x != a && Vector3.Distance(x.f.pos, f.pos) < 60) Say(x, "附近有人打开了一道不该存在的门", 0xc8a0ff); a.Send(new FxMsg { k = "gate", p = f.pos, id = a.id }); }
    }
    void RingToll(Vector3 p, float t) { tolls.Add((p, t)); Field(new Toll { p = p, left = t }); }
    void UseUlt(Agent a) {
      var f = a.f; Sound(a, "skill", f.pos, 80); if (a.Has("surge")) Ignite(a, 10, 3); Field(new FxMsg { k = "ult", p = f.pos, id = a.id }); if (f.hero == "rivet") Blast(a, f.Chest, 9, 150, "slam"); if (f.hero == "binder") { Scare(a, 12); AddZone("eye", a, AimSpot(a, 16).Up(2), 8.5f, 4); }
      if (f.hero == "lantern") { foreach (var x in Living) if (x.team == a.team && Vector3.Distance(x.f.pos, f.pos) < 15) { x.hp = x.f.mods.hp; x.shield = x.f.mods.shield; x.san = x.SanMax; x.invul = 2; Field(new FxMsg { k = "pulse", p = x.f.pos, id = x.id }); } foreach (var m in monsters) if (Vector3.Distance(m.pos, f.pos) < 13) m.Stagger(2.5f); }
    }
    void Beam(Agent a) {
      var e = a.f.EyePos; var f = a.f.Forward; Unit best = null; var bs = .965f; void Try(Unit x, float add) { var d = x.Chest - e; var l = d.magnitude; var s = Vector3.Dot(d, f) / l + add; if (l < Spell.beamRange && s > bs && w.Sees(e, x.Chest)) { bs = s; best = x; } } foreach (var x in Living) if (x != a && x.team == a.team && x.hp < x.f.mods.hp) Try(x, .02f); foreach (var t in Foes(a.team)) Try(t, 0); if (best == null) return;
      var at = best.Chest; var ally = best is Agent b && b.team == a.team; if (ally) { var t = (Agent)best; t.hp = Mathf.Min(t.f.mods.hp, t.hp + Spell.beamHeal * Step); } if (++a.beamT % 8 != 0) return; Field(new BeamMsg { id = a.id, to = at, heal = ally }); if (ally) { a.f.ult = Mathf.Min(1, a.f.ult + .004f); return; }
      var judge = a.Has("l_judge"); var r = Strike(a, best, Spell.beamDmg * Step * 8 * (judge ? 1.25f : 1)); SendHits(a, new HitInfo(at, r.n, r.dead ? 2 : 0)); if (judge) foreach (var t in Foes(a.team).Where(t => t != best && Vector3.Distance(t.Chest, at) < 7 && w.Sees(at, t.Chest)).Take(2).ToList()) { var c = t.Chest; Field(new ChainMsg { a = at, b = c }); var q = Strike(a, t, Spell.beamDmg * Step * 8); SendHits(a, new HitInfo(c, q.n, q.dead ? 2 : 0)); }
    }
    void Punch(Agent a) {
      var f = a.f; var e = f.Chest; foreach (var t in Foes(a.team)) { var c = t.Chest; var d = c - e; if (M.Hyp(d.x, d.z) > 1.5f + .4f * t.Scale || Mathf.Abs(d.y) > 2 * t.Scale || d.x * f.mx + d.z * f.mz < -.3f) continue; var r = Strike(a, t, Spell.punchDmg + Spell.punchBonus * f.my); SendHits(a, new HitInfo(c, r.n, r.dead ? 2 : 1)); if (!r.dead) { Push(t, f.mx, f.mz, 14 + 9 * f.my, a, 4); Stagger(t, .4f); if (a.Has("r_engine")) marks.Add(t, School.steam, a, 3); if (t is Monster m) m.slammedBy = a; } f.moveT = 0; f.mode = 0; f.vel *= .2f; Field(new Boom { p = c, r = 2, k = "wall" }); return; }
    }
    static WallInfo Info(Wall x, Agent a) => new() { id = x.id, p = x.p, yaw = x.yaw, ally = x.team == a.team, hp = x.hp / Fighter.WallHp, left = x.left }; static ZoneInfo Info(Zone z, Agent a) => new() { id = z.id, k = z.k, p = z.p, r = z.r, left = z.left, ally = z.team == a.team };

    // ---------- 主循环：固定 60 次/秒 ----------
    public void Tick() {
      if (phase == "lobby" || paused) return; time += Step * 1000.0; ticks++; if (phase == "count") { if ((wait -= Step) <= 0) { phase = "play"; Field(new Go()); } return; }
      foreach (var m in members) if (!m.online && m.agent?.alive == true && (m.offT -= Step) <= 0) Eliminate(m.agent, null, "断线离场");
      foreach (var a in Living.ToList()) { if (!a.alive) continue; if (a.brain != null) Run(a, a.brain.Think(Step)); else { a.credit = Mathf.Min(15, a.credit + 1); while (a.queue.Count > 0 && a.credit >= 1 && a.alive) { a.credit--; Run(a, a.queue.Dequeue()); } } if (!a.alive) continue; a.track.Add((time, a.f.pos)); if (a.track.Count > 40) a.track.RemoveAt(0); Upkeep(a); }
      SettleHits(); MoveMonsters(); MoveOrbs(); Fields(); Reveal(); Trails(); if (drill) Lesson(); else { Director(); Reinforce(); Escort(); } if (!drill && (left -= Step) <= 0) foreach (var a in Living.ToList()) Eliminate(a, null, "行动超时，未能撤离"); if (!agents.Any(a => a.member != null && a.alive)) { Finish(); return; } if (ticks % 2 == 0) Snapshot();
    }
    void Run(Agent a, Cmd c) {
      var f = a.f; var r = f.Tick(c); a.ack = c.q; if (a.member != null) a.ping += (Math.Clamp(time - c.r - Rule.interp, 0, 400) - a.ping) * .1; a.quiet = (c.b & Btn.sneak) != 0 && !f.Running; if (r.swing >= 0) { a.medT = 0; Field(new Act { id = a.id, k = "swing", n = r.swing }, a); } if (r.strike >= 0) SwingAt(a, c, r.strike); if (r.volley) Scare(a, Spell.whisperSan); if (r.cast > 0) { a.medT = 0; Cast(a, c, r.cast); } if (r.beam) { a.medT = 0; Beam(a); }
      if (r.pad) { a.lift = true; Sound(a, "skill", f.pos, 40); } else if (a.lift && f.grounded) { a.lift = false; if (f.pos.y > 5 && a.scoutCd <= 0) { a.scoutT = 7; a.scoutCd = 30; Say(a, "居高临下：7 秒内看清 45 米内的敌人", 0xa8e0dc, true); } } if (r.punch > 0) { Sound(a, "skill", f.pos, 40); Field(new Act { id = a.id, k = "punch" }, a); }
      if (r.shift) { if (a.Has("w_shadow")) { a.shadowT = 3.5f; f.cloakT = Mathf.Max(f.cloakT, 2.5f); } Sound(a, "skill", f.pos, 32); Field(new Act { id = a.id, k = "shift", p = r.blink ?? new Vector3(f.mx, f.my, f.mz) }, a); } if (!a.alive) return; if (f.mode == Move.punch) Punch(a); if (r.skill) UseSkill(a); if (r.ult) UseUlt(a); if ((c.b & Btn.relic) != 0) UseRelic(a); if ((c.b & Btn.med) != 0) Medicate(a, "med"); if ((c.b & Btn.tonic) != 0) Medicate(a, "tonic");
    }
    static void Down(ref float t) => t = Mathf.Max(0, t - Step);
    void Upkeep(Agent a) {
      var f = a.f; var m = f.mods; var p = f.pos; marks.Tick(a, Step); if (!a.alive) return; Down(ref a.duelT); Down(ref a.scoutT); Down(ref a.scoutCd); Down(ref a.shadowT); Down(ref a.invul); Down(ref a.relicT); Down(ref a.exposed); a.sinceHit += Step; if (a[School.steam].n >= 3) Slow(a, .2f); var walk = f.grounded ? M.Hyp(f.vel.x, f.vel.z) : 0;
      if (a.Has("pressure") && !a.charged && (a.dist += walk * Step) >= 16) { a.charged = true; a.Send(new Pop { m = "高压就绪", c = 0xa0e8f0 }); } if (walk > 1.2f) Sound(a, "step", p, f.Running ? 38 : 20, f.Running ? 330 : 480); if (a.sinceHit > m.shieldDelay && a.Relic != "goat") a.shield = Mathf.Min(m.shield, a.shield + Player.shieldRegen * Step); if (f.ultT <= 0) f.ult = Mathf.Min(1, f.ult + Player.ultPassive * Step * m.ultRate);
      var relic = a.Relic; if (ticks % 15 == 0) { a.past.Add((p, a.hp, a.shield)); if (a.past.Count > 16) a.past.RemoveAt(0); } if (relic == "bell" && (a.tollT -= Step) <= 0) { a.tollT = 38 + Rng.F * 14; RingToll(p, 3); }
      if (a.gateT > 0) { if (relic != "key" || M.Hyp(f.vel.x, f.vel.z) > 1.2f || a.sinceHit < .1f) { a.gateT = 0; a.relicT = 4; Say(a, "门合上了", 0xe09070); } else if ((a.gateT += Step) >= 5) { a.gear.r = null; var keep = a.bag.Where(_ => Rng.Chance(.5f)).ToList(); a.bag = keep.Count > 0 || a.bag.Count == 0 ? keep : new() { a.bag[0] }; Settle(a, true, "穿过银钥匙之门离开，一半的东西留在了门里"); Out(a); return; } }
      if (f.Running && (a.loudT -= Step) <= 0) { a.loudT = .6f; Noise(a, 11); } if (a.medT > 0 && (a.medT -= Step) <= 0) { a.medT = 0; var i = a.bag.FindIndex(x => Items.All[x.id].kind == a.medKind); if (i >= 0) { a.bag.RemoveAt(i); if (a.medKind == "med") a.hp = Mathf.Min(m.hp, a.hp + Player.medHeal * m.medHeal); else a.san = Mathf.Min(a.SanMax, a.san + Player.tonicSan * m.medHeal); a.Send(new FxMsg { k = "heal", p = p, id = a.id }); SendInv(a); } }
      // 理智：黑暗、怪物和禁忌遗物会消耗它，灯光能让人平静
      var near = 0f; foreach (var q in monsters) { var d = Vector3.Distance(q.pos, p); if (d < Sanity.nearDist) near = Mathf.Max(near, q.def.fear * (1 - d / Sanity.nearDist)); } a.dread = near; bool on = w.Lit(p.x, p.z), ember = relic == "ember", lit = on && relic != "tide"; var bad = (Sanity.drain * (on || ember ? 0 : 1) + near * Sanity.near + (Items.Madness(a.bag.Select(i => i.id)) + (a.gear.r != null ? Items.All[a.gear.r].mad : 0)) / 60) * m.calm; a.san = Mathf.Clamp(a.san + ((lit && near < .3f ? Sanity.light : ember && near < .3f ? .25f : 0) - bad) * Step, 0, a.SanMax); if (a.san <= 0) { a.hp -= Sanity.broken * Step; if (a.hp <= 0) { a.hp = .01f; HurtAgent(a, 1, p, null, null, true); if (!a.alive) return; } }
      if (a.slamBy != null) { var d = new Vector3(f.vel.x, 0, f.vel.z); var l = d.magnitude; if ((a.slamT -= Step) <= 0 || l < 3) a.slamBy = null; else if (w.Hits(f.Chest, d / l, .75f)) { var by = a.slamBy; a.slamBy = null; Field(new Boom { p = f.Chest, r = 2.4f, k = "wall" }); var r = Strike(by, a, Spell.punchWall); SendHits(by, new HitInfo(f.Chest, r.n, r.dead ? 2 : 1)); if (!a.alive) return; Stagger(a, .8f); } }
      if (p.y < -2.5f) { f.Teleport(w.Shore(p.x).At(.1f)); f.vel = default; Scare(a, 18); Say(a, "有什么东西把你从海里推了上来……", 0x7fb0c0); HurtAgent(a, 30, p, null, null, true, "被海水吞没"); if (!a.alive) return; } if (a.open != null && !Reach(a, a.open)) { a.open = null; a.Send(new Shut()); }
      var e = ExtractOpen && !drill ? extracts.FindIndex(x => M.Hyp(x.x - p.x, x.z - p.z) < Rule.extractRadius) : -1; if (e < 0) { a.extractT = Mathf.Max(0, a.extractT - Step * 2); return; } if (time - a.warned > 25000) { a.warned = time; foreach (var x in agents) if (x != a) Say(x, x.team == a.team ? $"{a.name} 正在撤离点 {"ABC"[e]} 撤离" : $"有人正在撤离点 {"ABC"[e]} 撤离！", 0xff8a7a); if (a.member != null) Ambush(extracts[e], a); }
      if ((a.extractT += Step) < Rule.extractHold * m.extract) return; Settle(a, true, $"从撤离点 {"ABC"[e]} 安全撤离"); Out(a);
    }
    void Out(Agent a) { foreach (var x in agents) if (x != a) x.Send(new Gone { id = a.id, p = a.f.pos, a = "", b = a.name, h = "" }); }

    // ---------- 怪物与场地效果 ----------
    Monster Spawn(string kind, P2 home, float roam, float near = -1) { var p = w.nav.RandomNear(home.x, home.z, 0, near < 0 ? roam : near) ?? home; var m = new Monster(uid++, kind, p, home, roam, (1 + threat * Threat.hp) * Tier.hp[opts.diff] * (mate != null ? Threat.mate : 1), (1 + threat * Threat.damage) * Tier.dmg[opts.diff]) { wind = Tier.wind[opts.diff], pack = Tier.pack[opts.diff] }; monsters.Add(m); return m; }
    public void MonSound(Monster m, string k) { foreach (var a in agents) if (a.member != null && M.Flat(a.f.pos, m.pos) < 45) a.Send(new Cry { k = k, m = m.kind, x = m.pos.x, z = m.pos.z }); } public int Busy(int id) => monsters.Count(m => m.state == Mood.combat && m.target == id && m.def.melee > 0 && m.kind != "fry");
    public void Claw(Monster m) {
      var reach = m.def.melee; var light = m.kind == "deep" || m.kind == "fry"; if (!light) Field(new Boom { p = m.pos + M.Dir(m.yaw) * reach * .55f, r = reach * .75f, k = "wall" }); var at = m.pos; var yaw = m.yaw; var eye = m.Chest;
      foreach (var a in Living.ToList()) if (Vector3.Distance(a.f.pos, at) < reach + 4) Defer(a, 0, () => { if (!a.alive || m.hp <= 0 || m.stunT > .2f) return; float dx = a.f.pos.x - at.x, dz = a.f.pos.z - at.z, d = M.Hyp(dx, dz); if (d > reach + .4f || a.f.pos.y > 2.4f * m.def.scale || (d > 1.2f && (dx * Mathf.Sin(yaw) + dz * Mathf.Cos(yaw)) / d < .25f) || !w.Sees(eye, a.f.Chest)) return; HurtAgent(a, m.def.damage * m.damageMul, at, null, m); if (a.alive && a.sinceHit == 0) { Scare(a, 5 * m.def.fear); if (!light) Push(a, dx, dz, m.Boss ? 12 : 8, null, 5); } });
    }
    public void PounceHit(Monster m, int id) { var a = Living.FirstOrDefault(x => x.id == id); if (a == null) return; var at = m.pos; Defer(a, Rule.interp, () => { if (!a.alive || m.hp <= 0 || m.stunT > .2f) return; if (M.Flat(a.f.pos, at) > 2.9f * m.def.scale || a.f.pos.y > 2) { m.tiredT = 1.05f; return; } var was = a.hp + a.shield + a.armor; HurtAgent(a, m.def.pounce * m.damageMul, m.pos, null, m); if (a.alive && a.hp + a.shield + a.armor < was) { Scare(a, 9 * m.def.fear); Push(a, a.f.pos.x - m.pos.x, a.f.pos.z - m.pos.z, 9, null, 4); Stagger(a, .25f); } }); }
    public void Spit(Monster m, Vector3 from, Vector3 dir) { var o = new Orb { n = uid++, k = m.Boss ? 4 : 3, team = -1, mon = m, p = from, d = dir, speed = m.def.bolt, life = 2.4f, dmg = (m.Boss ? 24 : m.def.damage) * m.damageMul, turn = m.Boss ? 0 : .5f, tg = m.target }; orbs.Add(o); Field(new OrbMsg { n = o.n, id = m.id, k = o.k, p = from, v = dir * o.speed, tg = o.tg }); }
    public void Howl(Monster m) { Field(new Boom { p = m.pos, r = 14, k = "howl" }); foreach (var a in Living.ToList()) { var d = (m.pos - a.f.pos).Y(0); var l = d.magnitude; if (l > 14 || !w.Sees(m.EyePos, a.f.EyePos)) continue; Scare(a, 14); if (l > 4) Push(a, d.x, d.z, 9, null, 4); } }
    void Spread() { var L = monsters.Where(m => m.state != Mood.patrol && m.leapT <= 0).ToList(); for (var i = 0; i < L.Count; i++) for (var j = i + 1; j < L.Count; j++) { var p = L[i]; var q = L[j]; float dx = q.pos.x - p.pos.x, dz = q.pos.z - p.pos.z, min = .62f * (p.def.scale + q.def.scale); if (Mathf.Abs(dx) > min || Mathf.Abs(dz) > min) continue; var d = Mathf.Max(M.Hyp(dx, dz), .01f); if (d >= min) continue; var k = Mathf.Min((min - d) / 2, 5 * Step) / d; if (w.nav.IsFree(p.pos.x - dx * k, p.pos.z - dz * k)) { p.pos.x -= dx * k; p.pos.z -= dz * k; } if (w.nav.IsFree(q.pos.x + dx * k, q.pos.z + dz * k)) { q.pos.x += dx * k; q.pos.z += dz * k; } } }
    void MoveMonsters() {
      Spread(); prey.Clear(); foreach (var a in Living) prey.Add(new() { id = a.id, eye = a.f.EyePos, cloaked = a.f.cloakT > 0 && !zones.Any(z => z.k == "light" && z.team != a.team && Vector3.Distance(z.p, a.f.pos) < z.r), detect = (a.Has("greed") ? 1.25f : 1) * (a.san < 30 ? 1.35f : 1) * (a.quiet ? Stealth.detect : a.f.Running ? Stealth.run : 1) * (a.Relic == "ember" ? 1.6f : 1), face = a.f.Flat, weak = a.san < 30, hidden = a.Relic == "mask" && a.exposed <= 0 });
      for (var i = tolls.Count - 1; i >= 0; i--) { var (p, t) = tolls[i]; if (Mathf.FloorToInt(t * 2) != Mathf.FloorToInt((t - Step) * 2)) foreach (var m in monsters) if (!m.Boss && M.Flat(m.pos, p) < 35) m.Lured(p); if ((t -= Step) > 0) tolls[i] = (p, t); else tolls.RemoveAt(i); }
      foreach (var m in monsters.ToList()) {
        if (m.hp <= 0) continue; marks.Tick(m, Step); if (m.hp <= 0) continue; if (m[School.steam].n >= 3) Slow(m, .2f); if (m.state != Mood.patrol || m.Boss) Sound(m, "beast", m.pos, m.state == Mood.stalk ? 18 : m.Boss ? 40 : 28); else if (m.kind != "lure") Sound(m, "beast", m.pos, m.Roaming ? 20 : 13, m.Roaming ? 500 : 900); m.Tick(Step, this); Apart(m);
        if (m.slammed) { m.slammed = false; var by = m.slammedBy; if (by?.alive == true) { Field(new Boom { p = m.Chest, r = 2.4f, k = "wall" }); var r = Strike(by, m, Spell.punchWall); SendHits(by, new HitInfo(m.Chest, r.n, r.dead ? 2 : 1)); m.Stagger(1); } m.slammedBy = null; } m.track.Add((time, m.pos)); if (m.track.Count > 40) m.track.RemoveAt(0);
      }
    }
    void Apart(Monster m) { if (m.leapT > 0) return; var min = m.Boss ? 2.6f : .75f + .8f * m.def.scale; foreach (var a in Living) { float dx = m.pos.x - a.f.pos.x, dz = m.pos.z - a.f.pos.z, d = M.Hyp(dx, dz); if (d >= min || a.f.pos.y > 1.6f) continue; if (d < .05f) { dx = Mathf.Sin(a.f.yaw); dz = Mathf.Cos(a.f.yaw); d = 1; } var k = Mathf.Min(min - d, 9 * Step) / d; if (w.nav.IsFree(m.pos.x + dx * k, m.pos.z + dz * k)) { m.pos.x += dx * k; m.pos.z += dz * k; } } }
    void Fields() {
      foreach (var x in walls.ToList()) { x.left -= Step; if (x.left > 0 && x.hp > 0) continue; walls.Remove(x); Field(new WallSet { id = x.id }); if (x.by.alive && x.by.Has("r_fort")) Blast(x.by, x.p.Up(1), 5.5f, 95, "slam"); }
      var live = zones; zones = new(); nested = true; var keep = new List<Zone>(); // 持续伤害不触发“每第 N 次命中”类契约
      foreach (var z in live) {
        z.left -= Step; z.age += Step; var beat = (z.tick -= Step) <= 0; if (beat) z.tick = .25f;
        if (z.k == "light") { if (beat && z.by.Has("l_sanct")) foreach (var t in Foes(z.team)) if (Vector3.Distance(t.Chest, z.p) < z.r + .5f) { var c = t.Chest; var e = Strike(z.by, t, 7, z.p); SendHits(z.by, new HitInfo(c, Mathf.Max(1, e.n), e.dead ? 2 : 0)); if (!e.dead) marks.Add(t, School.fire, z.by); } foreach (var a in Living) { if (Vector3.Distance(a.f.pos, z.p) > z.r) continue; if (a.team == z.team) { a.hp = Mathf.Min(a.f.mods.hp, a.hp + 20 * Step); a.san = Mathf.Min(a.SanMax, a.san + 9 * Step); } else a.f.cloakT = 0; } }
        else { var eye = z.k == "eye"; foreach (var t in Foes(z.team)) { var c = t.Chest; var d = z.p - c; var l = M.Hyp(d.x, d.z); if (l > z.r + .3f * t.Scale || Mathf.Abs(d.y) > 4) continue;
            if (eye) { if (l > 1.2f) { if (t is Agent a) { a.f.vel += new Vector3(d.x / l, 0, d.z / l) * (46 * Step); a.f.slowT = .3f; } else if (t is Monster m && !m.Boss) { float nx = m.pos.x + d.x / l * 5.5f * Step, nz = m.pos.z + d.z / l * 5.5f * Step; if (w.nav.IsFree(nx, nz)) { m.pos.x = nx; m.pos.z = nz; } } } } else if (z.age < 1.8f) { if (!(t is Monster m && m.Boss)) Root(t, .15f); } else Slow(t, .2f);
            if (beat) { var r = Strike(z.by, t, (eye ? 44 : 26) * .25f, z.p); SendHits(z.by, new HitInfo(c, Mathf.Max(1, r.n), r.dead ? 2 : 0)); if (t is Agent a) Scare(a, eye ? 1.5f : .8f); if (!r.dead && Rng.Chance(.5f)) marks.Add(t, School.curse, z.by); } } }
        if (z.left > 0) keep.Add(z);
      } nested = false; keep.AddRange(zones); zones = keep;
    }
    void Reveal() { foreach (var b in Living.Select(a => a.open).Where(b => b != null).Distinct().ToList()) { if (b.revealed >= b.items.Count) continue; b.t += Step * Living.Where(a => a.open == b).Max(a => a.f.mods.search); if (b.t > Rule.searchTime) { b.t = 0; b.revealed++; SendBox(b); } } }
    bool Hidden(P2 p, float h = 1.5f) => !Living.Any(x => w.Sees(x.f.EyePos, p.At(h))); bool Reaches(P2 p, Vector3 to) { var l = w.nav.Path(p.At(), to); return l.Count > 0 && M.Hyp(l[^1].x - to.x, l[^1].z - to.z) <= 3; }
    /// <summary>导演：太久没有动静，就让什么东西开始跟踪你；刚挨过一顿打则多给一点喘息</summary>
    void Paces(float t) {
      foreach (var a in Living.ToList()) {
        if (a.member == null) continue; if (a.sinceHit < 5 || a.exposed > 4) { a.calm = a.hp < a.f.mods.hp * .4f ? -Pace.relief : Mathf.Min(0, a.calm); continue; } if ((a.calm += Step) < Mathf.Max(Pace.min, Pace.gap - t / 60 * Pace.step) * Pace.diff[opts.diff] * (a.san < 35 ? .8f : 1) || monsters.Count >= Rule.monsterCap) continue; var due = a.calm; a.calm = 0; var made = 0;
        if (Rng.Chance(.55f)) { Swarm(a, 3 + threat + Rng.Int(2), t > 300 && Rng.Chance(.5f) ? "deep" : null); continue; } var n = t > 330 ? 2 + (Rng.Chance(.4f) ? 1 : 0) : t > 200 ? 1 + (Rng.Chance(.6f) ? 1 : 0) : 1; var kind = t > 420 && Rng.Chance(.25f) ? "brute" : "deep";
        for (var i = 0; i < 26 && made < n; i++) { var p = w.nav.RandomNear(a.f.pos.x, a.f.pos.z, 17, 32); if (p == null || !Hidden(p) || !Reaches(p, a.f.pos)) continue; made++; Spawn(made > 1 ? "deep" : kind, p, 8, .1f).StalkOn(a.id, a.f.EyePos); } if (made == 0) a.calm = due - 3;
      }
    }
    /// <summary>训练场的课程：一次一只，打倒后换下一种</summary>
    void Lesson() {
      foreach (var a in Living.ToList()) { a.san = Mathf.Max(a.san, 70); if (a.sinceHit > 1.5f) a.hp = Mathf.Min(a.f.mods.hp, a.hp + 70 * Step); if (monsters.Count > 0) { foreach (var m in monsters) if (m.state != Mood.combat && m.state != Mood.stalk) m.Provoke(a.id, a.f.EyePos); continue; } if ((rest -= Step) > 0) continue; var (kind, name, tip) = lessons[course++ % lessons.Length]; var p = w.nav.RandomNear(a.f.pos.x, a.f.pos.z, 7, 10); if (p == null) continue; rest = 2; for (var i = 0; i < (kind == "fry" ? 6 : 1); i++) Spawn(kind, p, 6, kind == "fry" ? 2.5f : .1f).Provoke(a.id, a.f.EyePos); Say(a, $"{name}：{tip}", 0xcfe6ff, true); }
    }
    void Swarm(Agent a, int n, string lead) { for (var i = 0; i < 26; i++) { var p = w.nav.RandomNear(a.f.pos.x, a.f.pos.z, 15, 28); if (p == null || !Hidden(p, 1.2f) || !Reaches(p, a.f.pos)) continue; for (var k = 0; k < Math.Min(8, n) && monsters.Count < Rule.monsterCap; k++) Spawn("fry", p, 8, 2.4f).StalkOn(a.id, a.f.EyePos); if (lead != null) Spawn(lead, p, 8, 1).StalkOn(a.id, a.f.EyePos); return; } }
    /// <summary>威胁升级、追兵和空投</summary>
    void Director() {
      var t = Rule.time - left; Paces(t);
      if (threat < Rule.threatMax && t >= (threat + 1) * Rule.threatStep) {
        threat++; Field(new ThreatMsg { n = threat }); foreach (var b in boxes) if (b.fresh) b.items.Add(NewItem(Items.Roll(Math.Min(3, b.info.tier + 1), 1)[0])); var alive = Living.ToList(); if (alive.Count > 0) { var prey = Rng.Pick(alive); foreach (var k in threat >= 4 ? new[] { "brute", "deep", "deep" } : threat >= 2 ? new[] { "deep", "deep", "cult" } : new[] { "deep", "cult" }) { if (monsters.Count >= Rule.monsterCap) break; var z = w.d.lairs.Where(z => !z.kinds.Contains("shog") && !Living.Any(a => M.Hyp(a.f.pos.x - z.x, a.f.pos.z - z.z) < 22 || w.Sees(a.f.EyePos, new(z.x, 1.6f, z.z)))).ToList(); if (z.Count == 0) break; var s = Rng.Pick(z); Spawn(k, new(s.x, s.z), s.r).Alert(prey.f.pos); } } foreach (var a in alive) if (a.member != null) Swarm(a, 2 + threat, null);
      }
      if (!opened && ExtractOpen) { opened = true; Field(new Note { m = "撤离点已开放", c = 0x7dffb0, big = true }); }
      foreach (var d in drops) { if (d.eta == 0 && t >= d.at) { d.eta = 15; Field(new DropMsg { x = d.x, z = d.z, eta = d.eta }); Field(new Note { m = "天上有东西正在降临……地图上已标出位置", c = 0xffcf6b, big = true }); } if (d.eta > 0 && (d.eta -= Step) <= 0) { d.eta = -1; Field(new BoxAdd { b = AddBox("星之祭品", 3, new(d.x, 0, d.z), Items.Roll(3, 4).Append("r_" + Rng.Pick(Items.RelicIds)).Select(NewItem), 2).info.Copy() }); } }
    }
    void Ambush(P2 p, Agent a) { for (var i = 0; i < 2 && monsters.Count < Rule.monsterCap; i++) { var q = w.nav.RandomNear(p.x * .55f, p.z * .55f, 0, 7); if (q != null && !w.Sees(a.f.EyePos, q.At(1.6f))) Spawn("deep", q, 4, 1).Alert(a.f.pos); } Swarm(a, 3 + threat, null); }

    // ---------- 快照：只发送看得见或听得见的单位 ----------
    bool Visible(Agent a, Unit u, float h, float wide) {
      var eye = a.f.EyePos; var p = u.Pos; var d = Vector3.Distance(eye, p); if (d < wide) return true; if (d > 72) return false; var key = a.id * 1000003L + u.id; if (sight.TryGetValue(key, out var t) && time - t < 700) return true; if (((ticks >> 1) + u.id) % 3 != 0) return false; var top = p.Up(h); var side = new Vector3(-(p.z - eye.z), 0, p.x - eye.x).normalized * 1.1f; for (var k = -1; k <= 1; k++) if (w.Sees(eye + side * k, top + side * (k * .4f))) { sight[key] = time; return true; } return false;
    }
    void Snapshot() {
      var greedy = Living.Where(a => a.Has("greed") && a.Value > 2000).ToList();
      foreach (var v in agents) {
        if (v.member?.online != true) continue; var seen = v.alive ? v : Living.FirstOrDefault(x => x.team == v.team) ?? (v.killer?.alive == true ? v.killer : Living.FirstOrDefault()); if (seen == null) continue; var f = seen.f; bool rev = f.Hunting; float eyes = seen.scoutT > 0 ? 45 : seen.Relic == "eye" ? 24 : 0; var ps = new List<Pose>(); var ms = new List<Pose>();
        foreach (var x in Living) { if (x == v) continue; var g = x.f; bool ally = x.team == v.team; var d = Vector3.Distance(g.pos, f.pos); bool r = (rev && d < 60) || d < eyes; if (!ally && !r && x != seen && !Visible(seen, x, 1.5f - Stealth.low * g.crouch, 20)) continue; Flag l = 0; void On(bool c, Flag q) { if (c) l |= q; } On(g.cloakT > 0, Flag.cloak); On(x.invul > 0, Flag.invul); On(g.ultT > 0, Flag.ult); On(r && !ally, Flag.reveal); On(ally, Flag.ally); On(g.slowT > 0, Flag.slow); On(g.Blocking, Flag.block); On(g.hero == "rivet" && g.altT > 0, Flag.charge); On(g.rageT > 0, Flag.rage); On(g.stunT > 0, Flag.stun); On(g.hero == "lantern" && g.altT > .3f, Flag.beam); On(g.rootT > 0, Flag.root); On(g.crouch > .5f, Flag.low); ps.Add(new() { id = x.id, p = g.pos, yaw = g.yaw, pitch = g.pitch, fl = (int)l, hp = (x.hp + x.shield + x.armor) / (g.mods.hp + g.mods.shield + x.armorMax), mk = x.Packed }); }
        foreach (var m in monsters) { var d = Vector3.Distance(m.pos, f.pos); bool r = (rev && d < 60) || d < eyes; if (!r && !Visible(seen, m, 1.5f * m.def.scale, 18)) continue; ms.Add(new() { id = m.id, kind = Array.IndexOf(Def.MonsterIds, m.kind), p = m.pos, yaw = m.yaw, hp = m.hp / m.maxHp, mk = m.Packed, fl = (m.windT > 0 ? 1 : 0) | (m.state != Mood.patrol ? 2 : 0) | (m.state == Mood.stalk ? 4 : 0) | (r ? 8 : 0) | (m.leapT > 0 ? 16 : 0) | (m.tiredT > .4f ? 32 : 0) | (m.Pouncing ? 64 : 0) | (m.windT > 0 && m.windT <= Parry.cue && !m.Pouncing && m.def.melee > 0 ? 128 : 0) | (m.stunT > 0 ? 512 : 0) | (m.rootT > 0 ? 2048 : 0) }); }
        v.member.send(new Snap { ts = time, ack = v.ack, left = left, sp = v.alive ? 0 : seen.id, ps = ps, ms = ms, mk = greedy.Where(g => g != v && M.Flat(g.f.pos, f.pos) < 50).Select(g => new Vector3(g.id, g.f.pos.x, g.f.pos.z)).ToList(), me = !v.alive ? null : new() { f = f.Snap(), hp = v.hp, shield = v.shield, armor = v.armor, mhp = f.mods.hp, mshield = f.mods.shield, marmor = v.armorMax, san = v.san, dread = v.dread, med = v.medT, medMax = v.medMax, ex = v.extractT, exMax = Rule.extractHold * f.mods.extract, kills = v.kills, relicT = v.relicT, relicCd = v.Relic != null ? Items.Relics[v.Relic].cd : 0, gate = v.gateT / 5, lv = v.level, xp = v.xp / Build.XpNeed(v.level), inv = v.invul > 0, mk = v.Packed, bf = (v.duelT > 0 ? 1 : 0) | (v.shadowT > 0 ? 2 : 0) | (v.charged ? 4 : 0) } });
      }
    }
  }
}
