using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace Fog {
  /// <summary>总控：载入、菜单、开局、联机、每帧驱动</summary>
  public class App : MonoBehaviour, IConn {
    public static App I; public Stage stage; public Fx fx; public View cam; public HandsView hands; public Hud hud; public Menu menu; public Lan lan; public Server server; public Remote remote; public Match match; public Profile profile; public bool ready; World w; Synth synth; UIDocument doc; VisualElement pause = Ui.El("screen"), net, toast, loading; Label toastT, netT, fpsT, loadT; readonly Queue<Msg> inbox = new(); Body hero; string heroId = ""; float t, toastLeft, showT = 2, fpsLeft, spin, roomsT; int frames, showN; bool watching; public float Rtt => remote?.Rtt ?? 0; static readonly Vector3 stand = new(-10.5f, 0, -31);
    public static Action<Camera> free; public void ShowHero(bool v) => hero?.root.gameObject.SetActive(v); public float fps; public bool Watching => watching; public Over lastOver;

    void Awake() { I = this; DontDestroyOnLoad(gameObject); Application.runInBackground = true; QualitySettings.vSyncCount = 1; Application.targetFrameRate = -1; profile = Save.Load(); doc = gameObject.AddComponent<UIDocument>(); doc.panelSettings = Resources.Load<PanelSettings>("UI/Panel"); }
    IEnumerator Start() {
      var root = doc.rootVisualElement; root.styleSheets.Add(Resources.Load<StyleSheet>("UI/style")); root.Cls("app"); root.style.position = Position.Absolute; root.RegisterCallback<GeometryChangedEvent>(e => { var m = e.newRect.width > e.newRect.height * 1.8f ? 1 : .6f; if (doc.panelSettings.match != m) doc.panelSettings.match = m; }); /* 比 16:9 更宽的屏幕按高度缩放，否则纵向放不下 */ loadT = Ui.T("正在翻阅卷宗…", "serif").St(s => { s.letterSpacing = 2; s.fontSize = 17; s.color = Res.Srgb(0xcdb98c); }); var cog = Ui.Ico("set", 26).Cls("cog"); cog.schedule.Execute(s => cog.style.rotate = new Rotate(Time.realtimeSinceStartup * 60)).Every(16); loading = Ui.El("fill loading", Ui.El("biglogo"), Ui.Rule().St(s => s.marginTop = 6), Ui.Row(cog, loadT)); root.Add(loading); ApplyScreen(); yield return null; yield return null;
#if UNITY_WEBGL && !UNITY_EDITOR
      var fetch = StartCoroutine(Files.Fetch()); while (Files.Progress < 1 && Files.Error == null) { loadT.text = $"正在从房主那里取来雾港…{Files.Progress * 100:0}%"; yield return null; } if (Files.Error != null) { loadT.text = Files.Error + "。请刷新页面重试"; yield break; } yield return fetch;
#endif
      w = World.Load(); loadT.text = "正在点亮街灯…"; yield return null; cam = View.Make(); synth = cam.gameObject.AddComponent<Synth>(); if (!Browser && Res.Tex("UI/cursor") is { } cur) UnityEngine.Cursor.SetCursor(cur, new(4, 3), CursorMode.Auto); Listener(); stage = new(w); Body.stage = stage; loadT.text = "正在唤醒沉睡之物…"; yield return null; fx = new(stage); hands = new(cam.hands); foreach (var h in Def.HeroIds) hands.SetHero(h); hands.Show(false); lan = new();
      hud = new(); menu = new(this); net = Ui.El("center", netT = Ui.T("", "b")).St(s => { s.top = 0; s.backgroundColor = Res.Srgb(0x7a2416, .96f); s.paddingTop = s.paddingBottom = 9; s.borderBottomWidth = 2; s.borderBottomColor = Res.Srgb(0xe8644a); }); toast = Ui.El("toast", Ui.Ico("seal", 22).St(s => s.marginRight = 11), toastT = Ui.T("").St(s => s.flexShrink = 1)); toast.pickingMode = PickingMode.Ignore; fpsT = Ui.T("", "xs good shadow").St(s => { s.position = Position.Absolute; s.left = 8; s.top = 4; }); Tip.layer = Ui.El("fill"); Tip.layer.pickingMode = PickingMode.Ignore; foreach (var e in new VisualElement[] { hud.root, hud.panel, hud.choose, menu.root, pause, menu.result, menu.names, Tip.layer, toast, net, fpsT }) root.Add(e); net.Show(false); pause.Show(false); hud.root.Show(false); loading.BringToFront(); ApplySettings(); yield return Warm(); Synth.Music = true; ready = true; ToMenu(); JoinHere(); loading.schedule.Execute(() => loading.RemoveFromHierarchy()).ExecuteLater(60);
    }
    /// <summary>是不是在浏览器里玩</summary>
    public static bool Browser => Application.platform == RuntimePlatform.WebGLPlayer;
    /// <summary>浏览器版从房主发的链接打开：直接进他的房间</summary>
    void JoinHere() { if (Browser && Uri.TryCreate(Application.absoluteURL, UriKind.Absolute, out var u)) menu.JoinLink(u.Host, u.Port); }
    static void Listener() { }
    /// <summary>每种角色先画一遍，把着色器和网格都送进显存，开局后不会卡顿</summary>
    IEnumerator Warm() { cam.main.transform.SetPositionAndRotation(stand + new Vector3(0, 1.4f, -4), Quaternion.identity); var l = Def.HeroIds.Concat(Def.MonsterIds).Select(Body.Make).ToList(); for (var i = 0; i < l.Count; i++) { l[i].root.position = stand + new Vector3((i - 5) * .8f, 0, 2); l[i].Tick(.02f, default); l[i].Rim(true, false); l[i].Xray(true); } for (var i = 0; i < 3; i++) { stage.Tick(.02f, cam.main); cam.Prepare(.02f); yield return null; } foreach (var b in l) b.Dispose(); yield return Resources.UnloadUnusedAssets(); }

    // ---------- 设置 ----------
    public void ApplySettings() { var s = Settings.I; Synth.VolFx = s.fx; Synth.VolMusic = s.music; Body.RimS = s.rim; Shader.SetGlobalFloat("_RimS", s.rim); if (cam) cam.quality = s.quality; fpsT.Show(s.fps); ApplyScreen(); }
    void ApplyScreen() { if (Browser || Array.IndexOf(Environment.GetCommandLineArgs(), "-autotest") >= 0) return; var f = Settings.I.full; if (f == Screen.fullScreen) return; if (f) Screen.SetResolution(Display.main.systemWidth, Display.main.systemHeight, FullScreenMode.FullScreenWindow); else Screen.SetResolution(Mathf.Min(1600, Display.main.systemWidth * 4 / 5), Mathf.Min(900, Display.main.systemHeight * 4 / 5), FullScreenMode.Windowed); }
    public void Toast(string m) { toastT.text = m; toast.AddToClassList("on"); toastLeft = m.Length > 24 ? 5.5f : 2.8f; } public void Quit() { server?.Close(); remote?.Close(); Save.Write(profile); Application.Quit(); } void OnApplicationQuit() { server?.Close(); remote?.Close(); lan?.Close(); }
    void OnApplicationFocus(bool on) { if (!on && !Inp.auto) match?.Blur(); }

    // ---------- 存档与基地操作 ----------
    public void Do(Op op) { if (match != null && match.Alive && !match.Drill) { Toast("行动中无法调整装备"); return; } var e = Office.Apply(profile, op); if (e != null) { Toast(e); Sfx.Deny(); } Changed(); }
    void Changed() { Save.Write(profile); SetHero(); if (server != null) server.room.Refresh(); else remote?.Send(new Hello { p = profile }); if (match == null) menu.Render(); }

    // ---------- 开局与联机 ----------
    public void Send(Msg m) { if (server != null) server.Handle(m); else remote?.Send(m); } void Local(Msg m) => inbox.Enqueue(m);
    public void StartSolo(bool drill) { CloseNet(); server = new(w, profile, Local, true, lan); var r = server.room; r.opts = new() { mode = "ffa", bots = 6, diff = menu.diff }; r.drill = drill; r.mate = !drill && Def.Heroes.ContainsKey(menu.mate) ? menu.mate : null; server.Enter(); r.Start(); }
    public void CreateRoom() { CloseNet(); try { server = new(w, profile, Local, false, lan); server.Enter(); } catch (Exception e) { server = null; Toast(e.Message); Sfx.Deny(); } }
    public void JoinRoom(string ip, int port) { CloseNet(); menu.room = "····"; menu.lobby = null; menu.tab = "net"; menu.Render(); remote = new(ip, port, () => profile, Receive); }
    public void LeaveRoom() { CloseNet(); EndMatch(); } void CloseNet() { server?.Close(); server = null; remote?.Close(); remote = null; inbox.Clear(); if (menu != null) { menu.room = null; menu.lobby = null; } net?.Show(false); }
    void Receive(Msg msg) {
      switch (msg) {
        case ErrorMsg m: Toast(m.m); Sfx.Deny(); return; case ProfileMsg m: if (m.p != profile) { var key = profile.key; profile = Office.Sanitize(m.p); profile.key = key; } Save.Write(profile); SetHero(); if (match == null) menu.Render(); return;
        case Joined m: menu.room = m.solo ? null : m.code; if (!m.solo) { menu.tab = "net"; if (match == null) menu.Render(); } return; case LeftMsg: return; case LobbyMsg m: if (menu.room == null) return; menu.lobby = m; if (match == null) menu.Render(); return;
        case StartMsg m: menu.CancelName(); match?.Dispose(); watching = false; lastOver = null; Goods.owner = profile; match = new(stage, fx, hands, hud, cam, hud.ears, this, m); hud.match = match; match.onOver = Ended; match.onPause = Paused; hud.Tips(!m.drill && profile.raids <= 3); menu.root.Show(false); menu.result.Show(false); pause.Show(false); hud.root.Show(true); if (hero != null) hero.root.gameObject.SetActive(false); return;
        default: match?.Receive(msg); return;
      }
    }
    void Ended(Over o) { lastOver = o; if (match.Drill) { Send(new Leave()); CloseNet(); EndMatch(); return; } menu.Result(o, match.Solo, !match.Solo && menu.lobby?.members.Any(x => !x.you && x.state == "alive") == true); hud.root.Show(false); }
    static readonly (string, string)[] keys = { ("WASD", "移动"), ("Shift", "疾跑"), ("空格", "跳跃"), ("X", "潜行"), ("Q", "位移"), ("E", "技能"), ("R", "大招"), ("T", "遗物"), ("F", "搜索"), ("Tab", "背包"), ("M", "地图"), ("C", "契约"), ("H", "急救包"), ("G", "镇定剂"), ("- =", "灵敏度") };
    void Paused(bool v) { pause.Show(v); pause.Clear(); if (!v) return; var m = match; pause.Add(Ui.El("row", Ui.El("panel", Ui.T(m.Solo ? "已暂停" : "对局仍在进行", "xw hi").St(s => s.fontSize = 34), Ui.Rule(), Ui.Btn("继 续", () => match?.SetPause(false), "main big"), Ui.El("grid", keys.Select(k => (VisualElement)Ui.Row(Ui.Cap(k.Item1).St(s => s.minWidth = 34), Ui.T(k.Item2, "sm").St(s => s.marginLeft = 9)).St(s => { s.width = 140; s.marginTop = 9; })).ToArray()).St(s => { s.marginTop = 8; s.marginBottom = 28; }), Ui.El("grow"), Ui.HoldBtn(m.Drill ? "离开训练场" : "放弃行动", m.Drill ? "按住 1 秒" : "按住 1 秒 · 携带的一切都会丢失", GiveUp)).Framed().St(s => { s.width = 336; s.marginRight = 18; }), menu.SetPage(false).St(s => { s.width = 560; s.marginBottom = 0; })).Rise().St(s => s.alignItems = Align.Stretch)); }
    public void GiveUp() { var m = match; if (m == null) return; m.SetPause(false); if (m.Drill) { CloseNet(); EndMatch(); } else Send(new Quit()); }
    public void Back() { var solo = match?.Solo ?? true; if (solo) CloseNet(); EndMatch(); } public void Again() { EndMatch(); StartSolo(false); } public void Watch() { watching = true; menu.result.Show(false); hud.root.Show(true); Toast("观战中 · 按 Esc 返回"); }
    void EndMatch() { match?.Dispose(); match = null; hud.match = null; watching = false; ToMenu(); } void ToMenu() { foreach (var e in new[] { hud.root, menu.result, pause, hud.panel, hud.choose }) e.Show(false); menu.root.Show(true); Inp.Locked = false; SetHero(); if (hero != null) hero.root.gameObject.SetActive(true); menu.Render(); Sfx.Heat = 0; }

    // ---------- 基地场景 ----------
    void SetHero() { if (stage == null || heroId == profile.hero) return; hero?.Dispose(); hero = Body.Make(profile.hero); hero.root.position = stand; heroId = profile.hero; hero.Do(Deed.Skill); if (match != null) hero.root.gameObject.SetActive(false); }
    void Lounge(float dt) {
      var p = stand; var a = Mathf.PI - 2.45f - Mathf.Sin(t * .16f) * .05f; var T = cam.main.transform; T.position = p + new Vector3(Mathf.Sin(a) * 4.2f, 1.2f + Mathf.Sin(t * .4f) * .03f, Mathf.Cos(a) * 4.2f); T.LookAt(p + new Vector3(Mathf.Cos(a) * .42f, 1.22f, -Mathf.Sin(a) * .42f)); cam.main.fieldOfView = 42; cam.focus = 4.2f; cam.focusR = 9; if (Input.GetMouseButton(0)) spin -= Input.GetAxisRaw("Mouse X") * .24f; if ((showT -= dt) <= 0) { showT = 4 + Rng.F * 3; if (heroId is "warden" or "rivet") hero.Do(Deed.Swing, showN++ % 3); else hero.Do(Deed.Cast); }
      hero.Tick(dt, new() { yaw = a - .3f + spin, pitch = -.04f }); stage.torchP = p + new Vector3(Mathf.Sin(a - .8f) * 2.2f, 2.3f, Mathf.Cos(a - .8f) * 2.2f); stage.torchI = 9 + Mathf.Sin(t * 11) * .5f; fx.Tick(dt); cam.hurt = cam.mad = cam.punch = 0; Sfx.Listen(Vector3.zero, 0);
    }
    void Update() {
      if (!ready) return; var dt = Time.unscaledDeltaTime; var vis = Mathf.Min(dt, .05f); t += vis; Inp.Tick(); if (toastLeft > 0 && (toastLeft -= dt) <= 0) toast.RemoveFromClassList("on"); Prof.Start(); server?.Tick(dt); Prof.Mark("房主"); while (inbox.Count > 0) Receive(inbox.Dequeue());
      if (remote != null) { var r = remote; r.Tick(); if (r == remote) { if (r.gone) { var why = r.reason; CloseNet(); EndMatch(); if (why != null) { Toast(why); Sfx.Deny(); } } else { net.Show(match != null && !r.Online); netT.text = "连接中断，正在重连…"; } } } if (watching && Inp.Down(KeyCode.Escape)) { watching = false; menu.result.Show(true); hud.root.Show(false); } if (Browser && match != null && Inp.Lost) match.Blur(); if (match == null && (roomsT -= dt) <= 0) { roomsT = .5f; menu.Rooms(); }
      cam.focus = 0; if (match != null) { Prof.Mark("收消息"); match.Frame(dt); Prof.Mark("对局"); if (match != null) { cam.hurt = hud.hurtK; cam.mad = match.mad; cam.punch = match.punch; } } else Lounge(vis); cam.main.enabled = match != null || free != null || !menu.Covers; cam.hands.enabled = match != null && match.phase != "over";
      if (free != null) { cam.focus = 0; free(cam.main); } var (e, sky) = stage.Ambient(cam.main.transform.position); if (match != null) { var at = cam.main.transform.position; Sfx.Space(sky, sky < .25f && M.Hyp(at.x, at.z - 60) < 22); } else Synth.Wet = .12f; cam.exposure += (Mathf.Clamp(.95f / (.3f + e * .85f), .8f, 2.4f) - cam.exposure) * (1 - Mathf.Exp(-1.6f * dt)); Prof.Mark("杂项"); stage.Tick(vis, cam.main); Prof.Mark("场景"); cam.Prepare(dt); Prof.Mark("镜头"); // 自动曝光：暗巷里瞳孔放大，灯下收缩
      frames++; if ((fpsLeft += dt) > .5f) { fps = frames / fpsLeft; if (Settings.I.fps) fpsT.text = $"{fps:0} FPS · 分辨率 {Mathf.RoundToInt(cam.scale * 100)}%"; frames = 0; fpsLeft = 0; }
    }
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)] static void Boot() { if (!I && Resources.Load<PanelSettings>("UI/Panel")) new GameObject("雾港").AddComponent<App>(); }
  }
}
