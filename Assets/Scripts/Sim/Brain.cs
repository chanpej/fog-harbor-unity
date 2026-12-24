using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Fog {
  /// <summary>AI 调查员：和真人用同一套输入与规则行动——搜刮、交战、治疗、撤离</summary>
  public class Brain {
    struct Skill { public float react, err, turn, range, guard; } static readonly Skill[] skill = { new() { react = .65f, err = .1f, turn = 3.8f, range = 20, guard = .15f }, new() { react = .42f, err = .065f, turn = 5.2f, range = 25, guard = .4f }, new() { react = .26f, err = .04f, turn = 7, range = 30, guard = .7f } };
    class Foe { public Unit u; public float dist; }
    readonly Room room; readonly Agent me; readonly int diff; readonly float greed = 2000 + Rng.F * 6500, patience = Rng.F * 200, chase = 2 + Rng.F * 4; int q, bits, side; float yaw, pitch, seen, lost = 99, senseT = Rng.F * .2f, planT, boxT, lootT, strafe = 1, strafeT, errT, hideT, stuckT, altHold, altWait = 1; Foe foe; List<P2> path = new(), hide = new(); P2 goal; Box box; readonly HashSet<int> done = new(); Vector2 err; Vector3 stuckP; bool leaving;
    public Brain(Room r, Agent a, int d) { room = r; me = a; diff = d; yaw = a.f.yaw; }
    Agent Boss => me.leader?.alive == true ? me.leader : null;
    bool Sense() {
      var boss = Boss; bool calm = boss != null && boss.quiet && boss.exposed <= 0 && boss.sinceHit > 4; var eye = me.f.EyePos; var S = skill[diff]; Foe best = null; var score = float.MaxValue;
      void Consider(Unit u, float w, bool hidden, float k) {
        var p = u.Pos; float dx = p.x - me.f.pos.x, dz = p.z - me.f.pos.z, dist = M.Hyp(dx, dz); bool known = me.lastFoe == u.id && me.sinceHit < 4, cur = foe?.u == u; if (boss != null && !known && (calm || M.Flat(p, boss.f.pos) > 17)) return; if (dist > (known ? 48 : cur ? S.range * 1.35f : S.range) * k || (hidden && dist > 3.5f)) return;
        var front = (dx * Mathf.Sin(yaw) + dz * Mathf.Cos(yaw)) / Mathf.Max(dist, .1f); if (front < .15f && dist > 6 && !known) return; var s = dist * w * (cur ? .6f : 1) * (known ? .6f : 1); if (s < score && room.w.Sees(eye, u.Chest)) { score = s; best = new() { u = u, dist = dist }; }
      }
      foreach (var a in room.agents) if (a != me && a.alive && a.team != me.team) Consider(a, .85f, a.f.cloakT > 0, a.member != null && Rule.time - room.left < Tier.truce[room.opts.diff] && me.member == null ? .26f : a.brain != null ? (room.ExtractOpen ? .65f : .45f) : 1); // AI 之间不主动远距离开战
      foreach (var m in room.monsters) Consider(m, m.Boss ? 3 : 1, false, m.Boss ? .5f : 1); if (best != null) { if (foe?.u != best.u) seen = 0; foe = best; lost = 0; } return best != null;
    }
    void GoTo(P2 p) { goal = p; path = room.w.nav.Path(me.f.pos, p); }
    void Plan() {
      var boss = Boss; var f = me.f; var nav = room.w.nav; if (boss != null) { var b = boss.f.pos; var d = M.Flat(f.pos, b); box = null; leaving = false; if (d > 4.5f) GoTo(nav.RandomNear(b.x, b.z, 1.6f, 3.4f) ?? new P2(b.x, b.z)); else if (d > 2) path.Clear(); return; }
      var value = me.Value; var full = room.Used(me) >= me.Cap - 1; if (!leaving && room.ExtractOpen && room.left < Rule.time - Rule.extractOpen - patience && (value > greed || full || room.left < 230 || me.san < 12)) { leaving = true; box = null; } var lit = room.w.Lit(f.pos.x, f.pos.z);
      if (me.san < 34 && !me.Holds("tonic") && !lit && !leaving) { var l = room.w.d.lamps.OrderBy(p => M.Hyp(p.x - f.pos.x, p.z - f.pos.z)).First(); box = null; GoTo(new(l.x, l.z)); return; } if (me.san < 60 && me.dread < .3f && lit && !leaving && me.san > 0 && path.Count == 0) return;
      if (leaving) { var e = room.extracts.OrderBy(p => M.Hyp(p.x - f.pos.x, p.z - f.pos.z)).First(); if (M.Hyp(e.x - f.pos.x, e.z - f.pos.z) > 1.5f) GoTo(e); else path.Clear(); return; }
      if (box != null && !done.Contains(box.info.id) && path.Count > 0) return; if (full) { if (path.Count == 0) { var p = nav.RandomNear(f.pos.x, f.pos.z, 8, 26); if (p != null) GoTo(p); } return; }
      var shy = Rule.time - room.left < Tier.truce[room.opts.diff] ? room.Living.Where(a => a.member != null).ToList() : new(); Box best = null; var bs = float.MaxValue;
      foreach (var b in room.boxes) { if (room.left > Rule.time - 150 && b.items.Any(i => Items.All[i.id].kind == "relic")) continue; if (b.info.empty || done.Contains(b.info.id) || b.info.p.y > .8f) continue; var s = M.Flat(b.center, f.pos) - b.info.tier * 9 + (shy.Any(a => M.Flat(b.center, a.f.pos) < 38) ? 60 : 0) + (room.w.InLair(b.center.x, b.center.z) && diff < 2 ? 60 : 0) + Rng.F * 6; if (s < bs) { bs = s; best = b; } }
      box = best; boxT = 0; if (best != null) { var p = room.w.Approach(best.center.x, best.info.p.y, best.center.z); if (p != null) GoTo(p); else { done.Add(best.info.id); box = null; planT = 0; } } else if (path.Count == 0) { var p = nav.RandomNear(f.pos.x, f.pos.z, 15, 60); if (p != null) GoTo(p); }
    }
    bool Loot(float dt) {
      var b = box; if (b == null) return false; if (b.info.empty && b.items.Count == 0) { done.Add(b.info.id); box = null; return false; } if (M.Flat(b.center, me.f.pos) > 2.4f) return false; if (me.open != b) room.OpenBox(me, b.info.id); boxT += dt;
      if ((lootT -= dt) <= 0) { lootT = .35f; var it = b.items.Take(b.revealed).Where(i => room.Used(me) + Items.All[i.id].size <= me.Cap).OrderByDescending(i => Items.All[i.id].value / (float)Items.All[i.id].size).FirstOrDefault(); if (it != null) room.Take(me, it.u); else if (b.revealed >= b.items.Count || boxT > 7) { done.Add(b.info.id); me.open = null; box = null; planT = .5f + Rng.F * 3; } } return true;
    }
    public Cmd Think(float dt) {
      var f = me.f; var S = skill[diff]; var hero = f.hero; var melee = Def.Heroes[hero].melee; bits = 0; float wx = 0, wz = 0; Vector3? look = null; if ((senseT -= dt) <= 0) { senseT = .13f; if (!Sense()) lost += .13f; }
      if (Boss != null && foe != null && M.Flat(Boss.f.pos, f.pos) > 19) { foe = null; lost = 99; planT = 0; } if (foe != null && (!foe.u.Alive || lost > chase)) foe = null;
      bool visible = foe != null && lost < .2f; float hpK = me.hp / f.mods.hp; bool weak = hpK < .35f && f.ult < 1 && !f.Hunting; altWait -= dt;
      if (foe != null) {
        seen = visible ? seen + dt : 0; look = foe.u.Chest; var fp = foe.u.Pos; float dx = fp.x - f.pos.x, dz = fp.z - f.pos.z, d = M.Hyp(dx, dz), ideal = melee ? 1.7f : 13; var ready = visible && seen > S.react;
        if ((strafeT -= dt) <= 0) { strafeT = .7f + Rng.F; strafe = Rng.Chance(.15f) ? 0 : strafe >= 0 ? -1 : 1; if (visible && Rng.Chance(.12f)) bits |= Btn.jump; }
        float l = Mathf.Max(d, .1f), fx = dx / l, fz = dz / l, push = weak ? -1 : !visible ? 0 : d > ideal * 1.25f ? 1 : d < ideal * (melee ? .4f : .55f) ? -.8f : 0, sw = melee ? (d > 4 ? .3f : .45f) : 1; wx = fx * push - fz * strafe * sw; wz = fz * push + fx * strafe * sw;
        if (visible && (weak || (f.reloadT > .4f && d > 7))) { // 重伤或正在凝聚法力：找一处对手看不见的地方躲
          if ((hideT -= dt) <= 0) { hideT = 1; hide.Clear(); for (var i = 0; i < 10; i++) { var p = room.w.nav.RandomNear(f.pos.x, f.pos.z, 2.5f, 10); if (p != null && M.Hyp(p.x - fp.x, p.z - fp.z) > d * .7f && !room.w.Sees(foe.u.Chest, p.At(1.2f))) { hide = room.w.nav.Path(f.pos, p); break; } } }
          while (hide.Count > 0 && M.Hyp(hide[0].x - f.pos.x, hide[0].z - f.pos.z) < .6f) hide.RemoveAt(0); if (hide.Count > 0) { var h = hide[0]; var k = M.Hyp(h.x - f.pos.x, h.z - f.pos.z); wx = (h.x - f.pos.x) / k; wz = (h.z - f.pos.z) / k; } }
        if (visible && d > (melee ? 6 : 20) && !weak) bits |= Btn.run; if (!visible) { bits |= Btn.run; if (weak && lost > 1) Heal(); else { if (path.Count == 0 || (planT -= dt) <= 0) { planT = 1; GoTo(new(fp.x, fp.z)); } (wx, wz) = Follow(); } }
        if ((errT -= dt) <= 0) { errT = .25f + Rng.F * .3f; float e = S.err * (.4f + Rng.F) * (1 + Mathf.Max(0, 1 - seen) * .8f), a = Rng.F * 6.28f; err = new(Mathf.Cos(a) * e, Mathf.Sin(a) * e * .6f); }
        if (ready) {
          if (melee ? d < 3.1f : d < 34) bits |= Btn.fire;
          if (hero == "warden") { if (d > 6 && d < 26 && f.shift > 0 && Rng.Chance(dt * 3)) { bits |= Btn.shift; look = fp.Up(.1f); } if (f.skill > 0 && d < 5 && hpK > .55f) bits |= Btn.skill; if (altHold > 0) { altHold -= dt; bits |= Btn.alt; bits &= ~Btn.fire; } else if (me.sinceHit < .3f && altWait <= 0) { altWait = 1.8f; if (Rng.Chance(S.guard)) altHold = .3f + Rng.F * .5f; } }
          if (hero == "rivet") { if (altHold > 0) { altHold -= dt; if (altHold > .05f) bits |= Btn.alt; } else if (d > 3 && d < 11 && f.altCd <= 0 && altWait <= 0) { altWait = 3; altHold = .75f; } if (d > 7 && f.shift > 0 && Rng.Chance(dt * 2.5f)) bits |= Btn.shift; if (f.skill > 0 && me.sinceHit < .4f && d > 6) bits |= Btn.skill; }
          if (hero == "binder") { if (altHold > 0) { altHold -= dt; bits |= Btn.alt; } else if (f.altCd <= 0 && altWait <= 0 && me.san > 25) { altWait = 2.4f; altHold = .5f; } if (f.skill > 0 && d < 22) bits |= Btn.skill; if (d < 5 && f.shift > 0 && Rng.Chance(dt * 4)) bits |= Btn.shift; }
          if (hero == "lantern") { if (d < 17 && f.mag < 3) bits |= Btn.alt; if (f.skill > 0 && (hpK < .7f || me.san < 35)) bits |= Btn.skill; if (d < 4 && f.shift > 0) bits |= Btn.shift; }
          if (f.ult >= 1 && ((hero == "warden" && d < 12) || (hero == "rivet" && d < 7) || (hero == "binder" && d < 20 && d > 4) || (hero == "lantern" && hpK < .4f))) bits |= Btn.ult;
        }
      } else {
        var boss = Boss; var busy = boss == null && Loot(dt); if ((planT -= dt) <= 0 && !busy) { planT = boss != null ? .45f : 2.5f; Plan(); } if (boss?.quiet == true) bits |= Btn.sneak; else if (path.Count > 0 && (boss == null || boss.f.Running || M.Flat(boss.f.pos, f.pos) > 7)) bits |= Btn.run;
        if (hpK < .75f && me.Holds("med")) Heal(); else if (me.san < 40 && me.Holds("tonic")) bits |= Btn.tonic; if (hero == "lantern" && f.skill > 0 && (hpK < .6f || me.san < 30)) bits |= Btn.skill;
        if (busy && box != null) look = box.center; else { (wx, wz) = Follow(); if (path.Count == 0) { if (Boss != null) yaw += M.Wrap(Boss.f.yaw - yaw) * dt * 2; else yaw += dt * .9f; } } if (f.mods.mag > 0 && f.mag < f.mods.mag * .5f) bits |= Btn.reload;
      }
      // 转头：受转速限制，并带有随时间变化的误差
      float wa = yaw, wp = 0; if (look is Vector3 v) { wa = Mathf.Atan2(v.x - f.pos.x, v.z - f.pos.z) + err.x; wp = Mathf.Atan2(v.y - f.pos.y - 1.62f, M.Hyp(v.x - f.pos.x, v.z - f.pos.z)) + err.y; } else if (wx != 0 || wz != 0) wa = Mathf.Atan2(wx, wz);
      float da = M.Wrap(wa - yaw), max = S.turn * dt; yaw += Mathf.Clamp(da * .3f, -max, max); pitch += Mathf.Clamp((wp - pitch) * .3f, -max, max); if ((bits & Btn.fire) != 0 && Mathf.Abs(da) > (melee ? .7f : .16f)) bits &= ~Btn.fire;
      if (wx != 0 || wz != 0) { if ((stuckT += dt) > .9f) { stuckT = 0; if (Vector3.Distance(stuckP, f.pos) < .6f && f.rootT <= 0) { bits |= Btn.jump; side = side != 0 ? 0 : Rng.Chance(.5f) ? 1 : -1; if (goal != null) path = room.w.nav.Path(f.pos, goal); } else side = 0; stuckP = f.pos; } }
      if (side != 0) { var t = wx; wx = wx * .5f - wz * side; wz = wz * .5f + t * side; } float sn = Mathf.Sin(yaw), cs = Mathf.Cos(yaw); return new() { q = ++q, x = Mathf.Clamp(wx * cs - wz * sn, -1, 1), z = Mathf.Clamp(wx * sn + wz * cs, -1, 1), a = yaw, p = pitch, b = bits, r = room.time };
    }
    void Heal() { if (me.medT <= 0 && me.Holds("med")) bits |= Btn.med; }
    (float, float) Follow() { var p = me.f.pos; while (path.Count > 0 && M.Hyp(path[0].x - p.x, path[0].z - p.z) < .55f) path.RemoveAt(0); if (path.Count == 0) return (0, 0); var t = path[0]; var l = M.Hyp(t.x - p.x, t.z - p.z); return ((t.x - p.x) / l, (t.z - p.z) / l); }
  }
}
