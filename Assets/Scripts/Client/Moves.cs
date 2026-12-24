using UnityEngine;

namespace Fog {
  public enum Deed { None, Swing, Cast, Punch, Hook, Skill, Claw }
  public struct Hold { public bool block, charge, beam, wind, chant, stalk, coil, leap, tired, still, low; }
  /// <summary>手部姿势：位置、握持物朝向、指关节朝向。以双眼为原点：x 右 y 上 z 前</summary>
  public struct Hand {
    public Vector3 p, b, k; public Hand(float a, float b, float c, float d, float e, float f, float g, float h, float i) { p = new(a, b, c); this.b = new(d, e, f); k = new(g, h, i); }
    public static Hand Mix(Hand a, Hand b, float t) => new() { p = Vector3.LerpUnclamped(a.p, b.p, t), b = Vector3.LerpUnclamped(a.b, b.b, t), k = Vector3.LerpUnclamped(a.k, b.k, t) };
  }
  public struct Stance {
    public Hand r, l; public float openR, openL, lunge, twist;
    public static Stance Mix(Stance a, Stance b, float k) => new() { r = Hand.Mix(a.r, b.r, k), l = Hand.Mix(a.l, b.l, k), openR = Mathf.Lerp(a.openR, b.openR, k), openL = Mathf.Lerp(a.openL, b.openL, k), lunge = Mathf.Lerp(a.lunge, b.lunge, k), twist = Mathf.Lerp(a.twist, b.twist, k) };
  }
  /// <summary>姿势表：四个职业的握持与挥砍、怪物的扑抓</summary>
  public static class Moves {
    struct Key { public float t, twist, lunge; public Hand r; } static Hand H(float a, float b, float c, float d, float e, float f, float g, float h, float i) => new(a, b, c, d, e, f, g, h, i); static Key K(float t, Hand r, float twist = 0, float lunge = 0) => new() { t = t, r = r, twist = twist, lunge = lunge };
    static Stance Rest(string h) => h switch {
      "warden" => new() { r = H(.23f, -.19f, .46f, -.16f, .86f, .48f, 0, -.5f, .85f), l = H(-.25f, -.25f, .38f, .5f, .4f, .7f, .3f, -.3f, .8f), openL = .35f },
      "rivet" => new() { r = H(.31f, -.25f, .4f, -.84f, .36f, .4f, .2f, -.4f, .8f) },
      "binder" => new() { r = H(.23f, -.19f, .47f, -1, .1f, .25f, .15f, .85f, .5f), l = H(-.2f, -.2f, .45f, -1, 0, .1f, .25f, .05f, .95f), openR = .85f, openL = .7f },
      _ => new() { r = H(.23f, -.19f, .47f, -1, .15f, .2f, .1f, .8f, .55f), l = H(-.27f, -.07f, .52f, 1, 0, .1f, 0, -.3f, 1), openR = .8f },
    };
    static readonly Key[][] Sword = {
      new[] { K(0, H(.36f, -.08f, .3f, .75f, .62f, -.15f, -.4f, .5f, .75f), .35f), K(.1f, H(.08f, -.15f, .55f, .12f, .2f, 1, -1, -.1f, .1f), -.15f, .1f), K(.17f, H(-.24f, -.24f, .42f, -.95f, -.12f, .3f, -.35f, -.2f, -.9f), -.4f), K(.3f, H(-.22f, -.26f, .38f, -.85f, .1f, .3f, -.35f, -.3f, -.8f), -.3f) },
      new[] { K(0, H(-.26f, -.08f, .36f, -.8f, .6f, .05f, .4f, .5f, .7f), -.4f), K(.1f, H(.06f, -.15f, .56f, -.08f, .15f, 1, 1, -.1f, .05f), .1f, .1f), K(.17f, H(.36f, -.22f, .4f, .92f, -.15f, .35f, .35f, -.2f, -.9f), .4f), K(.3f, H(.32f, -.26f, .38f, .8f, .2f, .4f, .3f, -.4f, -.7f), .25f) },
      new[] { K(0, H(.28f, -.14f, .12f, -.1f, .12f, 1, 0, -1, .1f), .5f, -.12f), K(.17f, H(.05f, -.13f, .72f, -.03f, .02f, 1, 0, -1, 0), -.35f, .3f), K(.27f, H(.05f, -.15f, .7f, -.03f, 0, 1, 0, -1, 0), -.35f, .28f), K(.46f, H(.21f, -.21f, .46f, -.2f, .7f, .65f, 0, -.6f, .75f)) } };
    static readonly Key[][] Hammer = {
      new[] { K(0, H(.34f, -.1f, .18f, .6f, .78f, -.35f, -.3f, .5f, .75f), .6f), K(.16f, H(.36f, -.08f, .2f, .75f, .6f, -.3f, -.4f, .4f, .7f), .7f, -.08f), K(.22f, H(.1f, -.24f, .48f, .1f, .12f, 1, -1, 0, .1f), 0, .16f), K(.3f, H(-.24f, -.3f, .32f, -.95f, -.15f, .3f, -.3f, -.2f, -.9f), -.55f), K(.5f, H(-.2f, -.32f, .3f, -.85f, .15f, .3f, -.3f, -.3f, -.7f), -.4f) },
      new[] { K(0, H(-.18f, -.12f, .24f, -.7f, .7f, -.2f, .3f, .5f, .75f), -.6f), K(.16f, H(-.2f, -.08f, .24f, -.8f, .58f, -.2f, .4f, .4f, .7f), -.7f, -.08f), K(.22f, H(.04f, -.24f, .48f, -.1f, .12f, 1, 1, 0, .1f), 0, .16f), K(.3f, H(.32f, -.3f, .3f, .92f, -.15f, .3f, .3f, -.2f, -.9f), .55f), K(.5f, H(.3f, -.32f, .3f, .8f, .2f, .35f, .3f, -.3f, -.7f), .4f) } };
    public static Stance Of(string hero, Deed kind, int n, float t, Hold h) {
      var p = Rest(hero); var ks = kind != Deed.Swing ? null : hero == "warden" ? Sword[n % 3] : hero == "rivet" ? Hammer[n % 2] : null;
      if (ks != null && t < ks[^1].t) { var i = 0; while (i < ks.Length - 2 && ks[i + 1].t < t) i++; Key a = ks[i], b = ks[i + 1]; float k = Mathf.Clamp01((t - a.t) / (b.t - a.t)), e = k * k * (3 - 2 * k); p.r = Hand.Mix(a.r, b.r, e); p.twist = Mathf.Lerp(a.twist, b.twist, e); p.lunge = Mathf.Lerp(a.lunge, b.lunge, e); }
      else if (h.block) { p.r = H(.24f, -.16f, .42f, -.92f, .34f, .12f, 0, .1f, 1); p.l = H(-.2f, -.05f, .46f, -.92f, .34f, .12f, 0, .1f, 1); p.openR = 0; p.openL = .6f; } else if (h.charge) { p.r = H(.36f, -.2f, -.02f, .1f, .9f, -.3f, .1f, .2f, 1); p.twist = .6f; }
      if (kind == Deed.Punch && t < .5f) { p.r = H(.06f, -.14f, .72f, -.3f, .95f, 0, 0, 0, 1); p.twist = -.4f; p.lunge = .3f; } if (kind == Deed.Hook && t < .7f) { p.l = H(-.12f, -.08f, .6f, 1, 0, 0, 0, .1f, 1); p.openL = .6f; }
      if (kind == Deed.Cast && t < .3f) p.r = Hand.Mix(p.r, H(.1f, -.12f, .64f, -1, .1f, .1f, 0, .92f, .35f), t < .05f ? t / .05f : 1 - (t - .05f) / .25f);
      if (kind == Deed.Skill && t < .45f) { var k = Mathf.Sin(Mathf.Min(1, t / .45f) * Mathf.PI); if (hero == "warden") { p.r = Hand.Mix(p.r, H(.1f, -.12f, .42f, -.85f, .5f, .2f, 0, -.6f, .8f), k); p.l = Hand.Mix(p.l, H(-.16f, -.14f, .44f, .4f, .5f, .6f, .3f, .6f, .6f), k); } else if (hero == "rivet") p.r = Hand.Mix(p.r, H(.12f, -.3f, .45f, 0, 1, .1f, 0, 0, 1), k); else { p.r = Hand.Mix(p.r, H(.18f, .02f, .5f, -1, 0, 0, 0, 1, .1f), k); if (hero == "lantern") p.l = Hand.Mix(p.l, H(-.18f, .08f, .5f, 1, 0, 0, 0, -.3f, 1), k); } }
      if (h.beam) { p.l = H(-.12f, -.02f, .58f, 1, 0, .1f, 0, -.1f, 1); p.r = H(.18f, -.16f, .5f, -1, .1f, .2f, -.2f, .7f, .7f); } if (h.chant) p.r = H(.17f, -.1f, .5f, -1, .15f, .2f, 0, .95f, .2f);
      if (hero == "rivet") p.l = kind != Deed.Punch && !h.charge ? new() { p = p.r.p + p.r.b * .3f, b = p.r.b, k = p.r.k } : H(-.24f, -.34f, .34f, -.3f, .8f, .5f, .2f, -.4f, .8f); return p; // 双手握锤
    }
    public static Stance Beast(string kind, Deed act, float t, Hold h, float idle) {
      var s = Mathf.Sin(idle * 1.7f) * .03f; var p = new Stance { r = H(.26f, -.78f + s, .4f, -.5f, .5f, .4f, -.1f, -.75f, .65f), l = H(-.26f, -.82f - s, .34f, .5f, .5f, .4f, .1f, -.75f, .65f), openR = .55f, openL = .55f, twist = Mathf.Sin(idle * .9f) * .1f };
      if (kind == "cult") { p.r = H(.16f, -.36f, .34f, -1, .1f, .2f, -.3f, .7f, .6f); p.l = H(-.16f, -.36f, .34f, 1, .1f, .2f, .3f, .7f, .6f); if (h.wind) { p.r = H(.3f, .12f + s, .42f, -1, .1f, .2f, .2f, .95f, .2f); p.l = H(-.3f, .12f - s, .42f, 1, .1f, .2f, -.2f, .95f, .2f); } if (act == Deed.Cast && t < .3f) p.r = H(.08f, -.08f, .66f, -1, 0, .1f, 0, .7f, .7f); return p; }
      if (h.still) { p.r = H(.06f, -.72f, .1f, -.2f, .9f, .2f, 0, -.9f, .3f); p.l = H(-.06f, -.78f, .08f, .2f, .9f, .2f, 0, -.9f, .3f); p.openR = p.openL = p.twist = 0; return p; }
      if (h.stalk) { var w = Mathf.Sin(idle * 3.1f) * .09f; p.r = H(.32f, -.74f + w, .52f, -.6f, .6f, .2f, -.1f, -.45f, .9f); p.l = H(-.32f, -.74f - w, .46f, .6f, .6f, .2f, .1f, -.45f, .9f); p.openR = p.openL = .95f; }
      if (h.tired) { p.r = H(.24f, -.92f, .3f, -.3f, .6f, .5f, 0, -.95f, .2f); p.l = H(-.22f, -.95f, .28f, .3f, .6f, .5f, 0, -.95f, .2f); p.lunge = .15f; }
      if (h.coil) { p.r = H(.42f, -.66f, -.3f, -.4f, .5f, .6f, .3f, -.5f, .7f); p.l = H(-.42f, -.66f, -.3f, .4f, .5f, .6f, -.3f, -.5f, .7f); p.openR = p.openL = 1; p.lunge = .1f; } else if (h.leap) { p.r = H(.2f, -.1f, .78f, -.8f, .3f, .1f, 0, .25f, 1); p.l = H(-.2f, -.16f, .78f, .8f, .3f, .1f, 0, .25f, 1); p.openR = p.openL = 1; p.lunge = .35f; }
      else if (h.wind) { p.r = H(.52f, -.12f, -.12f, -.3f, .7f, .5f, .7f, .2f, .6f); p.l = H(-.2f, -.5f, .46f, .7f, .4f, .2f, .1f, -.2f, .9f); p.openR = 1; p.openL = .8f; p.twist = .75f; p.lunge = -.08f; }
      if (act == Deed.Claw && t < .4f) { var k = Mathf.Min(1, t / .12f); p.r = Hand.Mix(H(.52f, -.1f, .1f, -.3f, .7f, .5f, .7f, .2f, .6f), H(-.34f, -.5f, .56f, -.6f, .6f, .1f, -.8f, -.3f, .4f), k); p.twist = .75f - 1.4f * k; p.lunge = .32f * k; p.openR = 1; p.openL = .8f; } return p;
    }
    /// <summary>把握持方向换算成手掌朝向，以及武器自身的旋转（+y 为刃的方向）</summary>
    public static (Quaternion blade, Quaternion palm, Vector3 back, Vector3 k) Grip(Hand h, bool left, Vector3 R, Vector3 U, Vector3 F) { var B = (R * h.b.x + U * h.b.y + F * h.b.z).normalized; var K = R * h.k.x + U * h.k.y + F * h.k.z; K = (K - B * Vector3.Dot(K, B)).normalized; var back = Vector3.Cross(B, K) * (left ? -1 : 1); var Y = (K * .92f - B * .39f).normalized; return (Quaternion.LookRotation(K, B), Quaternion.LookRotation(Vector3.Cross(back, Y), Y), back, K); }
  }
}
