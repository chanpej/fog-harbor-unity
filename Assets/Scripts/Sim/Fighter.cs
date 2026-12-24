using System;
using UnityEngine;

namespace Fog {
  public static class Btn { public const int fire = 1, alt = 4, jump = 8, shift = 16, reload = 32, skill = 64, ult = 128, med = 256, tonic = 512, sneak = 1024, relic = 2048, run = 4096; }
  /// <summary>一个固定步长的输入。q 序号，x/z 移动，a/p 视角，b 按键位，r 出手时画面对应的房主时间</summary>
  public class Cmd { public int q, b; public float x, z, a, p; public double r; }
  public class FighterState { public Vector3 p, v; public bool g; public float[] n; }
  public struct StepResult { public int swing, strike, cast; public bool volley, beam, shift, skill, ult, jumped, pad, reloading, guard; public float punch, landed; public Vector3? blink; }
  public enum Move { none, slide, hook, punch }

  /// <summary>移动、攻击和技能计时的确定性模拟：客户端用来预测，房主用来裁定，两边跑同一份代码</summary>
  public class Fighter {
    public const float Step = 1f / 60, Eye = 1.62f; const float Skin = .03f; public Vector3 pos, vel; public float yaw, pitch; public bool grounded; public Mods mods; public readonly string hero; readonly CharacterController cc; readonly World w; readonly HeroDef h;
    // 顺序固定，写进快照
    public float[] n = new float[37]; 
    ref float N(int i) => ref n[i];
    public ref float mag => ref N(0); public ref float reloadT => ref N(1); public ref float atkCd => ref N(2); public ref float combo => ref N(3); public ref float comboT => ref N(4); public ref float swingT => ref N(5); public ref float swingK => ref N(6); public ref float altT => ref N(7); public ref float altCd => ref N(8); public ref float queue => ref N(9); public ref float queueT => ref N(10); public ref float shift => ref N(11); public ref float shiftCd => ref N(12); public ref float skill => ref N(13); public ref float skillCd => ref N(14); public ref float ult => ref N(15); public ref float ultT => ref N(16); public ref float moveT => ref N(17); public ref float moveK => ref N(18); public ref float mx => ref N(19); public ref float my => ref N(20); public ref float mz => ref N(21); public ref float airJ => ref N(22); public ref float cloakT => ref N(23); public ref float slowT => ref N(24); public ref float rootT => ref N(25); public ref float stunT => ref N(26); public ref float rageT => ref N(27); public ref float padCd => ref N(28); public ref float runT => ref N(29); public ref float jetT => ref N(30); public ref float parryT => ref N(31); public ref float guardCd => ref N(32); public ref float crouch => ref N(33); public ref float fury => ref N(34); public ref float furyT => ref N(35); public ref float landT => ref N(36);
    static readonly int[] timers = { 2, 8, 4, 23, 24, 25, 26, 27, 16, 28, 30, 31, 32, 35, 36 };
    public Move mode { get => (Move)(int)moveK; set => moveK = (int)value; }

    public Fighter(World w, string hero) {
      this.w = w; this.hero = hero; h = Def.Heroes[hero]; mods = Build.Make(hero, Array.Empty<string>(), null, new Gear()); var g = new GameObject("角色 " + hero) { layer = World.ActorLayer }; UnityEngine.Object.DontDestroyOnLoad(g); cc = g.AddComponent<CharacterController>(); cc.radius = .4f; cc.height = 1.8f; cc.skinWidth = Skin; cc.center = new(0, .9f + Skin, 0); cc.slopeLimit = 46; cc.stepOffset = .4f; cc.minMoveDistance = 0;
    }
    public void Dispose() { if (cc) UnityEngine.Object.Destroy(cc.gameObject); }
    public void Reset(float x, float z, Mods m, float ultStart = 0) { mods = m; Array.Clear(n, 0, n.Length); mag = m.mag; shift = m.shiftMax; skill = m.skillMax; ult = ultStart; vel = default; pitch = 0; yaw = Mathf.Atan2(-x, -z); grounded = false; Teleport(new(x, .05f, z)); }
    public void Teleport(Vector3 p) { pos = p; cc.enabled = false; cc.transform.position = p; cc.enabled = true; }
    public Vector3 EyePos => new(pos.x, pos.y + Eye - Stealth.low * crouch, pos.z); public Vector3 Chest => new(pos.x, pos.y + 1.1f - .4f * crouch, pos.z); public float Tall => 1.85f - .55f * crouch; public Vector3 Forward => M.Dir(yaw, pitch); public Vector3 Flat => M.Dir(yaw);
    Vector3 Wish(float x, float z) { float s = Mathf.Sin(yaw), c = Mathf.Cos(yaw); var v = new Vector3(x * c + z * s, 0, -x * s + z * c); return v.sqrMagnitude > 1 ? v.normalized : v; }
    public bool Running => runT > .55f; public bool Blocking => hero == "warden" && altT > 0; public bool Parrying => Blocking && parryT > 0; public bool Hunting => hero == "warden" && ultT > 0; public float Haste => mods.atk * (1 - fury * .08f) * (rageT > 0 ? .69f : 1) * (Hunting ? .85f : 1);
    CollisionFlags Slide(Vector3 d) { if ((cc.transform.position - pos).sqrMagnitude > 1e-8f) Teleport(pos); var f = cc.Move(d); pos = cc.transform.position; return f; }

    public StepResult Tick(Cmd c) {
      var m = mods; bool on(int b) => (c.b & b) != 0; var o = new StepResult { swing = -1, strike = -1 }; yaw = c.a; pitch = c.p; crouch = Mathf.Clamp01(crouch + (on(Btn.sneak) ? 1 : -1) * Step * 7); foreach (var i in timers) n[i] = Mathf.Max(0, n[i] - Step); if (furyT <= 0) fury = 0;
      if (shift < m.shiftMax && (shiftCd -= Step) <= 0) { shift++; shiftCd = shift < m.shiftMax ? m.shiftCd : 0; } if (skill < m.skillMax && (skillCd -= Step) <= 0) { skill++; skillCd = skill < m.skillMax ? m.skillCd : 0; }
      bool free = stunT <= 0, mobile = free && rootT <= 0, busy = false; if (comboT <= 0) combo = 0;
      // —— 右键：格挡 / 蓄力拳 / 三重低语 / 光链 ——
      var alt = on(Btn.alt) && free && mode != Move.punch;
      if (hero == "warden") { if (alt) { swingT = 0; if (altT <= 0) { o.guard = true; parryT = guardCd <= 0 ? Parry.window : 0; guardCd = Parry.cd; } altT += Step; busy = true; } else altT = 0; }
      else if (hero == "rivet") { if (alt && altCd <= 0 && mobile) { altT = Mathf.Min(1, altT + Step * m.charge); busy = true; } else { if (altT > .12f && mobile) { var f = Flat; mx = f.x; mz = f.z; my = altT; mode = Move.punch; moveT = Spell.punchTime * (.45f + altT * .55f); altCd = 4.5f * (m.shiftCd / h.shift.cd) * m.punchCd; o.punch = altT; } altT = 0; } }
      else if (hero == "binder") { if (alt && altCd <= 0 && reloadT <= 0) { altT += Step; busy = true; if (altT >= Spell.whisperCharge) { altT = 0; altCd = Spell.whisperCd * (m.volley > 3 ? .75f : 1); queue = m.volley; queueT = 0; o.volley = true; } } else altT = 0; }
      else if (alt) { o.beam = true; busy = true; altT = Mathf.Min(1, altT + Step * 3); } else altT = Mathf.Max(0, altT - Step * 4);
      // —— 位移技能 ——
      if (on(Btn.jump) && mobile && mode == 0 && landT <= 0 && (grounded || airJ < m.airJumps)) { if (!grounded) airJ++; vel.y = Player.jump; grounded = false; o.jumped = true; }
      if (on(Btn.shift) && mobile && shift > 0 && mode == 0) {
        var d = (c.x != 0 || c.z != 0 ? Wish(c.x, c.z) : Wish(0, 1)).normalized; var ok = true;
        if (hero == "warden") { if (w.Ray(EyePos, Forward, Spell.hookRange, out var hit) && hit.distance > 3) { var t = EyePos + Forward * (hit.distance - .7f); mx = t.x; my = Mathf.Max(.4f, t.y - .6f); mz = t.z; mode = Move.hook; moveT = Spell.hookTime; } else ok = false; }
        else if (hero == "rivet") { vel = new(d.x * Spell.leapX, Spell.leapY, d.z * Spell.leapX); grounded = false; jetT = .9f; }
        else if (hero == "binder") { o.blink = pos; Slide(new(0, .45f, 0)); for (var i = 0; i < Spell.blink; i++) Slide(d); vel = d * 4; }
        else { mx = d.x; mz = d.z; mode = Move.slide; moveT = .36f; cloakT = Mathf.Max(cloakT, .7f); }
        if (ok) { shift--; if (shiftCd <= 0) shiftCd = m.shiftCd; if (m.ghost) cloakT = Mathf.Max(cloakT, 1.5f); o.shift = true; }
      }
      // —— 移动 ——
      var was = grounded; var fall = vel.y;
      if (mode != 0 && (!mobile || (moveT -= Step) <= 0)) { if (mode != Move.hook) vel *= .35f; mode = 0; moveT = 0; }
      if (mode == Move.slide) vel = new(mx * Spell.glide, -2, mz * Spell.glide); else if (mode == Move.punch) vel = new(mx * Spell.punchSpeed, -1, mz * Spell.punchSpeed);
      else if (mode == Move.hook) { var d = new Vector3(mx, my, mz) - pos; var l = d.magnitude; if (l < 1.6f || on(Btn.jump)) { mode = 0; vel *= .45f; vel.y = Mathf.Max(vel.y, 6); } else vel = d / l * Spell.hookSpeed; }
      else {
        // 跑步按真人的节奏来：起步要蹬地加速，松手会滑半步，侧移和后退明显更慢，出手时脚步放慢
        var rush = on(Btn.run) && c.z > .5f && !on(Btn.sneak) && !busy && swingT <= 0 && atkCd <= .05f && landT <= 0; runT = Mathf.Clamp01(runT + (rush ? Step / Player.runUp : -Step / .22f));
        var moving = c.x != 0 || c.z != 0; float ramp = runT * runT * (3 - 2 * runT), side = c.z < -.1f ? .7f : c.z < .1f ? .88f : 1, act = swingT > 0 || atkCd > .12f ? (h.melee ? .62f : .8f) : 1;
        var sp = !mobile ? 0 : m.speed * side * act * (on(Btn.sneak) ? Stealth.speed : 1) * (1 + (Player.runMul - 1) * ramp) * (landT > .1f ? .55f : 1) * (slowT > 0 ? .65f : 1) * (busy ? (hero == "warden" ? .55f : .75f) : 1) * (Hunting ? 1.25f : 1) * (cloakT > 0 ? 1.12f : 1); var v = Wish(c.x, c.z) * sp;
        float dx = v.x - vel.x, dz = v.z - vel.z, l = M.Hyp(dx, dz), grip = grounded ? (moving ? Player.accel : Player.brake) : jetT > 0 ? 5 : moving ? 8 : .6f, k = Mathf.Min(1, Mathf.Max(grip, grounded ? l * 6.5f : 0) * Step / Mathf.Max(l, 1e-4f)); vel.x += dx * k; vel.z += dz * k; vel.y -= Player.gravity * Step;
        if (swingT > 0 && h.melee && grounded) { var f = Flat; var go = moving ? 16 : 9; vel.x += f.x * go * Step; vel.z += f.z * go * Step; }
      }
      var before = pos.y; var want = vel.y * Step; var hitF = Slide(vel * Step); grounded = (hitF & CollisionFlags.Below) != 0 && vel.y <= .01f;
      if (!grounded && was && vel.y <= 0 && mode != Move.hook) { var keep = pos; if ((Slide(new(0, -.3f, 0)) & CollisionFlags.Below) != 0) grounded = true; else Teleport(keep); } // 下坡、下台阶时贴住地面
      if (grounded) { if (!was && fall < -3) { o.landed = -fall; landT = fall < -8 ? .4f : .1f; } if (mode == 0) vel.y = -1; airJ = 0; jetT = 0; } else if (vel.y > 0 && pos.y - before < want * .3f) vel.y = 0;
      if (grounded && padCd <= 0) foreach (var p in w.d.pads) if (M.Hyp(p.x - pos.x, p.z - pos.z) < 1.1f && Mathf.Abs(p.y - pos.y) < .5f) { vel = new(p.vx, p.vy, p.vz); grounded = false; padCd = .5f; mode = 0; o.pad = true; }
      // —— 普攻 ——
      if (reloadT > 0 && (reloadT -= Step) <= 0) { reloadT = 0; mag = m.mag; } if (swingT > 0 && (swingT -= Step) <= 0) { swingT = 0; o.strike = (int)swingK; } if (queue > 0 && (queueT -= Step) <= 0) { queue--; queueT = .09f; o.cast = 2; cloakT = 0; }
      if (on(Btn.fire) && free && !busy && atkCd <= 0 && swingT <= 0 && queue <= 0) {
        if (h.melee) { var set = Def.Swings[hero]; var i = (int)combo % set.Length; swingK = i; swingT = set[i].windup * Haste; atkCd = set[i].gap * Haste; combo = (i + 1) % set.Length; comboT = atkCd + .55f; cloakT = 0; o.swing = i; }
        else if (reloadT <= 0) { if (mag > 0) { mag--; atkCd = (hero == "binder" ? Spell.binder : Spell.lantern).gap * Haste; cloakT = 0; o.cast = 1; } else { reloadT = h.reload * m.atk; o.reloading = true; } }
      } else if (on(Btn.reload) && m.mag > 0 && reloadT <= 0 && mag < m.mag) { reloadT = h.reload * m.atk; o.reloading = true; }
      // —— 技能与大招 ——
      if (on(Btn.skill) && free && skill > 0) { skill--; if (skillCd <= 0) skillCd = m.skillCd; if (hero == "warden") rageT = 5; o.skill = true; }
      if (on(Btn.ult) && free && m.ultOn && ult >= 1 && ultT <= 0) { ult = 0; ultT = h.ult.time; o.ult = true; } return o;
    }
    public FighterState Snap() => new() { p = pos, v = vel, g = grounded, n = (float[])n.Clone() };
    public void Shift(int k, float d) => n[k] = Mathf.Max(0, n[k] + d);
    public void Restore(FighterState s) { vel = s.v; grounded = s.g; Array.Copy(s.n, n, n.Length); Teleport(s.p); }
    public static bool Differs(FighterState a, FighterState b) { if ((a.p - b.p).sqrMagnitude > 4e-4f || (a.v - b.v).sqrMagnitude > .01f) return true; for (var i = 0; i < a.n.Length; i++) if (i != 15 && Mathf.Abs(a.n[i] - b.n[i]) > .03f) return true; return false; }

    /// <summary>射线与人形的命中检测；pos 是脚底位置，pad 放宽判定。未命中返回 -1</summary>
    public static float RayBody(Vector3 p, float s, Vector3 o, Vector3 d, float pad = 0, float tall = 1.85f) { var w = .42f * s + pad; var b = new Bounds(); b.SetMinMax(new(p.x - w, p.y - pad, p.z - w), new(p.x + w, p.y + tall * s + pad, p.z + w)); if (b.Contains(o)) return 0; return b.IntersectRay(new Ray(o, d), out var t) && t >= 0 ? t : -1; }
    /// <summary>近战锥形判定</summary>
    public static bool InSwing(Vector3 eye, float yaw, float pitch, Vector3 p, float scale, float reach, float arc) { float dx = p.x - eye.x, dz = p.z - eye.z, flat = M.Hyp(dx, dz); if (flat - .42f * scale > reach) return false; float top = p.y + 1.9f * scale, aim = eye.y + Mathf.Tan(Mathf.Clamp(pitch, -1.2f, 1.2f)) * Mathf.Min(flat, reach); if (aim < p.y - 1.1f || aim > top + 1.1f) return false; return flat < .7f * scale || (dx * Mathf.Sin(yaw) + dz * Mathf.Cos(yaw)) / flat > arc; }
    /// <summary>齿轮力场：宽 4.2 高 2.8 的立面</summary>
    public const float WallW = 4.2f, WallH = 2.8f, WallHp = 420, WallTime = 7;
    public static float RayWall(Vector3 p, float yaw, Vector3 o, Vector3 d) { float nx = Mathf.Sin(yaw), nz = Mathf.Cos(yaw), den = d.x * nx + d.z * nz; if (Mathf.Abs(den) < 1e-5f) return -1; var t = ((p.x - o.x) * nx + (p.z - o.z) * nz) / den; if (t < 0) return -1; float side = (o.x + d.x * t - p.x) * nz - (o.z + d.z * t - p.z) * nx, y = o.y + d.y * t - p.y; return Mathf.Abs(side) < WallW / 2 && y > 0 && y < WallH ? t : -1; }
  }
}
