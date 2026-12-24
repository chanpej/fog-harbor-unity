using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Fog {
  /// <summary>身上的印记：四种，各记层数、剩余时间、施加者</summary>
  public class Mark { public int n; public float t; public Agent by; }
  /// <summary>调查员和怪物共有的部分</summary>
  public abstract class Unit {
    public int id; public float hp; public readonly Mark[] marks = { new(), new(), new(), new() }; public float reactT, dotT; public bool spread; public double loudAt = -1e9; public float loudR; public readonly List<(double ts, Vector3 p)> track = new();
    public abstract Vector3 Pos { get; } public abstract Vector3 Chest { get; } public abstract float Scale { get; } public abstract float Tall { get; } public abstract bool Alive { get; } public abstract float Life { get; }
    public Mark this[School s] => marks[(int)s]; public int Packed => marks.Select((m, i) => Math.Min(15, m.n) << (i * 4)).Aggregate(0, (a, b) => a | b);
  }
  /// <summary>weak 表示理智低，怪物会更大胆</summary>
  public struct Prey { public int id; public Vector3 eye, face; public bool cloaked, weak, hidden; public float detect; }
  public enum Mood { patrol, search, stalk, combat }

  /// <summary>巡逻 → 察觉 →（潜伏者先跟踪，躲开视线再突袭）→ 交战 → 丢失目标后搜寻</summary>
  public class Monster : Unit {
    public readonly MonsterDef def; public readonly string kind; public Vector3 pos; public float yaw = Rng.F * 6, maxHp, damageMul; public Mood state; public double earT = -1e9; public float windT, slowT, rootT, stunT, leapT, tiredT, wind = 1; public int pack = 2, target; public bool slammed; public Agent slammedBy;
    readonly P2 home; readonly float roam; bool pounceWind, visible; Vector3 leap, knock, last; float pounceCd, stalkT, patience = Rng.Range(5, 11), cryT = Rng.Range(2, 6), seeT, lostT, repath, wait = Rng.F * 2, cd = .6f, gap, senseT = Rng.F * .15f, special = 4; int shots; List<P2> path = new();
    public Monster(int id, string kind, P2 p, P2 home, float roam, float hpMul, float dmgMul) { this.id = id; this.kind = kind; def = Def.Monsters[kind]; hp = maxHp = def.hp * hpMul; damageMul = dmgMul; pos = p.At(); this.home = home; this.roam = roam; }
    public override Vector3 Pos => pos; public override Vector3 Chest => new(pos.x, 1.05f * def.scale, pos.z); public Vector3 EyePos => new(pos.x, 1.6f * def.scale, pos.z); public override float Scale => def.scale; public override float Tall => 1.85f; public override bool Alive => hp > 0; public override float Life => hp / maxHp;
    public bool Boss => kind == "shog"; public bool Roaming => path.Count > 0; public bool Unaware => state == Mood.patrol && stunT <= 0; public bool Pouncing => windT > 0 && pounceWind;
    public void Alert(Vector3 p) { if (state == Mood.combat || state == Mood.stalk || kind == "lure") return; state = Mood.search; last = p; path.Clear(); repath = lostT = wait = 0; }
    public void StalkOn(int id, Vector3 p) { target = id; last = p; state = def.stalk ? Mood.stalk : Mood.search; stalkT = 0; patience = Rng.Range(9, 16); cryT = Rng.Range(1.5f, 3.5f); lostT = 0; }
    public void Lured(Vector3 p) { if (windT > 0 || leapT > 0) return; state = Mood.search; visible = false; seeT = -.6f; last = p; lostT = 0; if (repath > .5f || path.Count == 0) repath = 0; }
    public void Provoke(int id, Vector3 p) { target = id; last = p; lostT = 0; if (state != Mood.combat) { state = Mood.combat; path.Clear(); repath = 0; cd = Mathf.Max(cd, .35f); } }
    public void Push(float dx, float dz, float v) { var k = Boss ? .1f : kind == "brute" ? .45f : 1; knock = new Vector3(dx, 0, dz).normalized * (v * k); slammed = false; }
    public void Stagger(float t) { if (Boss) t *= .25f; stunT = Mathf.Max(stunT, t); if (t > .2f) { windT = 0; shots = 0; leapT = 0; } }
    void Sense(Room r) {
      visible = false; var best = float.MaxValue; var idle = state == Mood.patrol;
      foreach (var q in r.prey) {
        float dx = q.eye.x - pos.x, dz = q.eye.z - pos.z, dist = M.Hyp(dx, dz); if (q.hidden && dist > 4 && target != q.id) continue; if (q.hidden && dist > 6) continue; if (dist > (idle ? def.sense * q.detect : 36) || (q.cloaked && dist > 3.5f)) continue;
        if (idle && kind != "lure" && dist > 2.5f && (dx * Mathf.Sin(yaw) + dz * Mathf.Cos(yaw)) / dist < .25f) continue; var s = dist * (q.id == target ? .7f : 1); if (s >= best || !r.w.Sees(EyePos, q.eye)) continue; best = s; visible = true; target = q.id; last = q.eye;
      }
    }
    void Walk(float dt, float speed, bool look = true) { if (path.Count == 0 || rootT > 0) return; var t = path[0]; float dx = t.x - pos.x, dz = t.z - pos.z, d = M.Hyp(dx, dz), step = speed * dt * (slowT > 0 ? .6f : 1); if (d <= step) { pos.x = t.x; pos.z = t.z; path.RemoveAt(0); } else { pos.x += dx / d * step; pos.z += dz / d * step; } if (look) Face(dx, dz, dt); }
    void Face(float dx, float dz, float dt) { yaw += M.Wrap(Mathf.Atan2(dx, dz) - yaw) * Mathf.Min(1, dt * (Boss ? 4 : 9)); }
    void Hunt(Room r) { state = Mood.combat; path.Clear(); repath = 0; cd = Mathf.Max(cd, .3f); r.MonSound(this, "notice"); if (kind == "lure") { pounceWind = true; windT = .5f * wind; } }

    public void Tick(float dt, Room r) {
      var nav = r.w.nav; slowT -= dt; rootT -= dt; stunT -= dt; pounceCd -= dt; var kv = knock.magnitude;
      if (kv > .4f) { float nx = pos.x + knock.x * dt, nz = pos.z + knock.z * dt; if (nav.IsFree(nx, nz)) { pos.x = nx; pos.z = nz; } else { if (kv > 8) slammed = true; knock = default; } knock *= Mathf.Exp(-4.5f * dt); }
      if (leapT > 0) { // 扑击途中：撞到人就结算，扑空会露出破绽
        leapT -= dt; float nx = pos.x + leap.x * dt, nz = pos.z + leap.z * dt; if (nav.IsFree(nx, nz) || !nav.IsFree(pos.x, pos.z)) { pos.x = nx; pos.z = nz; } else leapT = 0;
        foreach (var p in r.prey) if (M.Hyp(p.eye.x - pos.x, p.eye.z - pos.z) < 1.35f * def.scale && Mathf.Abs(p.eye.y - 1.6f) < 1.5f) { leapT = 0; tiredT = .35f; r.PounceHit(this, p.id); return; } if (leapT <= 0) { leapT = 0; tiredT = 1.05f; } return;
      }
      if (stunT > 0) return; if (tiredT > 0) { tiredT -= dt; return; } if ((senseT -= dt) <= 0) { senseT = .12f; Sense(r); } repath -= dt; cd -= dt; Prey? q = null; foreach (var p in r.prey) if (p.id == target) q = p;
      if (visible) { seeT += dt; lostT = 0; if ((state == Mood.patrol || state == Mood.search) && seeT > (kind == "lure" ? .05f : state == Mood.patrol ? .55f : .25f)) { var d = M.Flat(last, pos); if (def.stalk && d > 7) { state = Mood.stalk; stalkT = 0; path.Clear(); repath = 0; r.MonSound(this, "stalk"); } else Hunt(r); } } else { seeT = 0; lostT += dt; }
      if (state == Mood.patrol) { if (kind == "cult" && (cryT -= dt) <= 0) { cryT = Rng.Range(5, 9); r.MonSound(this, "chant"); } if (path.Count > 0) Walk(dt, def.speed * .3f); else if ((wait -= dt) <= 0) { wait = Rng.Range(2, 7); var p = roam < 1 ? (M.Hyp(pos.x - home.x, pos.z - home.z) > 1 ? home : null) : nav.RandomNear(home.x, home.z, 1, roam); if (p != null) path = nav.Path(pos, p); } return; }
      var leash = Boss && M.Hyp(last.x - home.x, last.z - home.z) > 20; // 首领不离开大教堂
      List<P2> To(Vector3 v) => leash ? nav.Path(pos, home) : nav.Path(pos, v);
      if (state == Mood.search) { if (repath <= 0) { repath = 3; path = To(last); } Walk(dt, def.speed * (seeT < 0 ? .9f : .6f)); if (lostT > 12) { state = Mood.patrol; path.Clear(); } return; }
      float dx = last.x - pos.x, dz = last.z - pos.z, dist = M.Hyp(dx, dz);
      if (state == Mood.stalk) {
        if (q == null || dist > 40 || lostT > 16) { state = Mood.search; repath = 0; return; } var Q = q.Value; if (dist < 30) last = Q.eye; stalkT += dt; if ((cryT -= dt) <= 0) { cryT = Rng.Range(3.5f, 7); r.MonSound(this, "stalk"); }
        bool free = r.Busy(Q.id) < pack, watched = visible && (-dx * Q.face.x - dz * Q.face.z) / Mathf.Max(dist, .1f) > .8f; if (free && (dist < 6 || stalkT > patience || (Q.weak && stalkT > 2.5f))) { patience = Rng.Range(5, 11); pounceCd = 0; Hunt(r); return; }
        if (watched) { if (repath <= 0) { repath = 1.1f; P2 go = null; for (var i = 0; i < 9 && go == null; i++) { var p = nav.RandomNear(pos.x, pos.z, 3, 11); if (p == null) continue; var d = M.Hyp(p.x - Q.eye.x, p.z - Q.eye.z); if (d > 8 && d < 24 && !r.w.Sees(Q.eye, p.At(1.3f))) go = p; } path = nav.Path(pos, go ?? new P2(pos.x - dx / dist * 4, pos.z - dz / dist * 4)); } Walk(dt, def.speed * .95f); }
        else { if (repath <= 0) { repath = .5f; path = free || dist > 9 ? nav.Path(pos, last) : new(); } Walk(dt, def.speed * .6f); if (path.Count == 0) Face(dx, dz, dt); } return;
      }
      if (windT > 0) {
        Face(dx, dz, dt * .6f); if ((windT -= dt) > 0) return; windT = 0; cd = def.cooldown * Rng.Range(.85f, 1.25f);
        if (pounceWind) { pounceWind = false; var v = Mathf.Min(16.5f, Mathf.Max(7, dist / .52f + 1.5f)); leap = new Vector3(dx, 0, dz) / Mathf.Max(dist, .1f) * v; leapT = .6f; yaw = Mathf.Atan2(dx, dz); return; }
        if (def.melee > 0 && (def.burst == 0 || dist < def.melee * 1.2f)) { r.Claw(this); if (def.stalk && Rng.Chance(.4f)) { state = Mood.stalk; stalkT = patience - Rng.Range(2.5f, 4); path.Clear(); repath = 0; } } else { shots = def.burst; gap = 0; } return;
      }
      if (shots > 0) { Face(dx, dz, dt); if ((gap -= dt) <= 0) { gap = .2f; shots--; var s = def.scale; var from = new Vector3(pos.x + Mathf.Sin(yaw) * .6f * s, 1.35f * s, pos.z + Mathf.Cos(yaw) * .6f * s); var d = (last - from).Up(-.4f).normalized; var e = Boss ? .16f : .05f; d += new Vector3(Rng.F - .5f, Rng.F - .5f, Rng.F - .5f) * e; r.Spit(this, from, d.normalized); } return; }
      if (!visible) { if (repath <= 0) { repath = .8f; path = To(last); } Walk(dt, def.speed); if (lostT > 6) { state = Mood.search; repath = 0; } return; }
      Face(dx, dz, dt); if (Boss && (special -= dt) <= 0 && dist < 16) { special = 9; r.Howl(this); }
      if (def.pounce > 0 && pounceCd <= 0 && cd <= 0 && dist > 3.2f && dist < 9 && nav.ClearLine(pos.x, pos.z, last.x, last.z)) { pounceCd = Rng.Range(4.5f, 8); pounceWind = true; windT = .72f * wind; return; }
      if (cd <= 0 && (dist < def.range || (def.burst > 0 && dist < (def.melee > 0 ? 24 : def.range)))) { pounceWind = false; windT = def.windup * wind; return; }
      if (repath <= 0) { repath = def.melee > 0 ? .35f : Rng.Range(.9f, 1.9f); if (leash) path = nav.Path(pos, home); else { var near = def.melee > 0 || dist > def.range * .8f ? new P2(last.x, last.z) : dist < 7 ? new P2(pos.x - dx, pos.z - dz) : nav.RandomNear(pos.x, pos.z, 2, 5); if (near != null) path = def.melee > 0 && dist > 1 && nav.ClearLine(pos.x, pos.z, last.x, last.z) ? new() { new(last.x, last.z) } : nav.Path(pos, near); } }
      if (def.melee <= 0 || dist > def.range * .86f) Walk(dt, def.speed, false);
    }
  }

  /// <summary>印记的叠加、持续伤害与反应</summary>
  public class Reactor {
    readonly Room r; public Reactor(Room r) { this.r = r; }
    float Power(Agent by, School s) => by.f.mods.dmg * Build.LevelPower(by.level) * (by.sets[(int)s] >= Build.SetFour ? 2 : 1);
    public void Hit(Agent by, Unit x) { var own = Build.Native[by.f.hero]; Add(x, own, by, by.sets[(int)own] >= Build.SetTwo ? 2 : 1); foreach (var s in Build.Schools) if (s != own && (by.sets[(int)s] >= Build.SetTwo || (by.sets[(int)s] > 0 && by.hits % Build.Every == 0))) Add(x, s, by, 1); }
    public void Add(Unit x, School s, Agent by, int n = 1) {
      if (!x.Alive) return; var m = x[s]; m.n = Math.Min(Build.MarkMax + (s == School.blood && by.Has("moon") ? 3 : 0), m.n + n); m.t = Build.MarkTime; m.by = by; if (s == School.steam && m.n >= Build.MarkMax) { m.n = 0; r.Stagger(x, .4f); r.BurstFx(x, by, r.Harm(by, x, Build.Burst * Power(by, s))); return; } if (x.reactT > 0) return;
      foreach (var o in Build.Schools) if (o != s && x[o].n > 0) { React(x, s, o, by, x[o].by); return; }
    }
    void React(Unit x, School s, School o, Agent by, Agent other) {
      var k = Build.ReactOf(s, o); bool combo = other != null && other != by && other.team == by.team; var blood = x[School.blood].n; var at = x.Chest; float P = by.f.mods.dmg * Build.LevelPower(by.level) * (by.Has("catalyst") ? 1.8f : 1) * (by.sets[(int)s] >= 4 || by.sets[(int)o] >= 4 ? 1.6f : 1) * (combo ? Build.Combo : 1), D = k.dmg * P, n = 0;
      x[s].n = x[o].n = 0; x.reactT = Build.ReactGap * (by.Has("catalyst") ? .5f : 1); by.f.ult = Mathf.Min(1, by.f.ult + (combo ? .06f : .02f)); if (combo) other.f.ult = Mathf.Min(1, other.f.ult + .06f);
      void Around(float rad, Action<Unit, float> f) { foreach (var t in r.Foes(by.team)) { var d = Vector3.Distance(t.Chest, at); if (d < rad && (t == x || r.w.Sees(at, t.Chest))) f(t, d); } }
      if (k.id == "boil") n = r.Harm(by, x, D * (1 + 1.4f * (1 - x.Life))); else if (k.id == "rend") n = r.Harm(by, x, D * Math.Max(1, blood)); else if (k.id == "rite") { n = r.Harm(by, x, D); r.Bless(by, 16 * Mathf.Sqrt(P), 5); } else if (k.id == "bind") { r.Root(x, 1.4f); n = r.Harm(by, x, D); }
      else if (k.id == "ghost") Around(4.5f, (u, _) => { var e = r.Harm(by, u, D * (u == x ? 1 : .7f)); if (u == x) n = e; else if (u.Alive) { var m = u[School.curse]; m.n = Math.Min(Build.MarkMax, m.n + 2); m.t = Build.MarkTime; m.by = by; } });
      else Around(5, (u, d) => { var e = r.Harm(by, u, D * (1 - d / 5 * .4f)); if (u == x) n = e; if (u.Alive) { r.Push(u, u.Pos.x - at.x, u.Pos.z - at.z, u == x ? 6 : 10, null, 3); r.Stagger(u, .45f); } });
      r.TellReact(k.id, x, by, n, combo);
    }
    /// <summary>死者身上的印记传给旁边的敌人；若它们带着别的印记，当场引爆</summary>
    public void Spill(Unit x, Agent by) { var c = x.Chest; var has = Build.Schools.Where(s => x[s].n > 0).ToList(); if (has.Count == 0) return; foreach (var t in r.Foes(by.team).Where(t => t != x && Vector3.Distance(t.Chest, c) < Build.Spill).ToList()) foreach (var s in has) if (t.Alive) Add(t, s, x[s].by?.alive == true ? x[s].by : by); }
    public void Tick(Unit x, float dt) {
      if (x.reactT > 0) x.reactT -= dt; var any = false; foreach (var m in x.marks) { if (m.n > 0 && (m.t -= dt) <= 0) m.n = 0; if (m.n > 0) any = true; } if (!any || (x.dotT -= dt) > 0) return; x.dotT = .5f;
      foreach (var s in Build.Schools) { var m = x[s]; var by = m.by; if (m.n == 0 || by == null || Build.Dot[(int)s] <= 0) continue; r.Harm(by, x, Build.Dot[(int)s] * m.n * .5f * Power(by, s) * (s == School.fire && by.Has("cinder") ? 1.8f : 1)); if (!x.Alive) return; if (s == School.fire && by.Has("wildfire") && (x.spread = !x.spread)) { var c = x.Chest; var next = r.Foes(by.team).Where(t => t != x && t[School.fire].n == 0 && Vector3.Distance(t.Chest, c) < 5).OrderBy(t => Vector3.Distance(t.Chest, c)).FirstOrDefault(); if (next != null) Add(next, School.fire, by, 2); } }
    }
    public static float Bonus(Agent a, Unit x) { var v = Mathf.Min(.6f, x[School.curse].n * Build.Vuln * (a.Has("hex") ? 2 : 1) * (a.sets[2] >= 4 ? 2 : 1)); return (1 + v) * (x[School.fire].n > 0 && a.Has("kindle") ? 1.25f : 1) * (a.Has("moon") ? 1 + .06f * x[School.blood].n : 1); }
  }
}
