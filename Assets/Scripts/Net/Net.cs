using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Net;
using System.Net.NetworkInformation;
using System.Net.Sockets;
using System.Text;
using System.Threading;
using UnityEngine;

namespace Fog {
  /// <summary>一条连接，传一条条消息。第一条是暗号和协议版本，对不上就断开</summary>
  public class Link {
    public volatile bool dead; public volatile string why; public double heard = Now; public Member m; public static double Now => Time.realtimeSinceStartupAsDouble; bool greeted;
    static byte[] Magic => Encoding.ASCII.GetBytes("FOG2").Concat(BitConverter.GetBytes(Wire.Version)).ToArray();
    /// <summary>收到的原始消息变成游戏消息；头一条只核对暗号，返回 null</summary>
    Msg Open(byte[] b) { if (greeted) return Wire.Unpack(b); greeted = true; if (b.Length != 8 || !b.Take(4).SequenceEqual(Magic.Take(4))) throw new InvalidDataException("对方不是雾港"); if (!b.SequenceEqual(Magic)) throw new InvalidDataException("双方的游戏版本不一样，请都更新到同一版"); return null; }
#if UNITY_WEBGL && !UNITY_EDITOR
    [System.Runtime.InteropServices.DllImport("__Internal")] static extern void FogOpen(string url); [System.Runtime.InteropServices.DllImport("__Internal")] static extern int FogState(); [System.Runtime.InteropServices.DllImport("__Internal")] static extern void FogSend(byte[] b, int n); [System.Runtime.InteropServices.DllImport("__Internal")] static extern int FogSize(); [System.Runtime.InteropServices.DllImport("__Internal")] static extern void FogRead(byte[] b); [System.Runtime.InteropServices.DllImport("__Internal")] static extern void FogClose();
    readonly List<byte[]> wait = new() { Magic }; public Link(string url) => FogOpen(url); public bool Up => FogState() == 2;
    public void Send(Msg m) { if (dead) return; wait.Add(Wire.Pack(m)); Flush(); }
    void Flush() { if (wait.Count == 0 || !Up) return; foreach (var b in wait) FogSend(b, b.Length); wait.Clear(); }
    public bool TryRead(out Msg m) { m = null; Flush(); try { while (!dead) { var n = FogSize(); if (n < 0) { if (FogState() == 3) Close(null); return false; } var b = new byte[Math.Max(n, 1)]; FogRead(b); m = Open(b); if (m != null) { heard = Now; return true; } } } catch (InvalidDataException e) { Close(e.Message); } return false; }
    public void Finish() { dead = true; FogClose(); } public void Close(string reason) { if (dead) return; why ??= reason; dead = true; FogClose(); }
#else
    readonly IPipe c; readonly ConcurrentQueue<Msg> inbox = new(); readonly BlockingCollection<byte[]> outbox = new();
    public Link(IPipe c) { this.c = c; outbox.Add(Magic); new Thread(Read) { IsBackground = true }.Start(); new Thread(Write) { IsBackground = true }.Start(); }
    public void Send(Msg m) { if (dead) return; try { if (outbox.Count > 2000) Close("对方太久没有响应"); else outbox.Add(Wire.Pack(m)); } catch (InvalidOperationException) { } }
    public bool TryRead(out Msg m) { if (!inbox.TryDequeue(out m)) return false; heard = Now; return true; }
    void Read() { try { for (; ; ) { var m = Open(c.Read()); if (m != null) inbox.Enqueue(m); } } catch (InvalidDataException e) { Close(e.Message); } catch { Close(null); } }
    void Write() { try { foreach (var b in outbox.GetConsumingEnumerable()) c.Write(b); } catch { Close(null); } finally { c.Close(); } }
    /// <summary>发完已经排队的消息再断开</summary>
    public void Finish() { try { outbox.CompleteAdding(); } catch { } dead = true; } public void Close(string reason) { if (dead) return; why ??= reason; dead = true; try { outbox.CompleteAdding(); } catch { } c.Close(); }
#endif
  }

  /// <summary>在自己电脑上运行的房间：单人局只有自己；开房后局域网里的朋友可以连进来</summary>
  public class Server {
    public const int Port = 7777; public readonly Room room; public readonly Member me; public readonly int port; readonly TcpListener tcp; readonly ConcurrentQueue<Link> knocks = new(); readonly List<Link> peers = new(); readonly Lan lan; float acc, beat; volatile bool closed; public double cost; public int Peers => peers.Count(p => p.m != null);
    const string Letters = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"; static string Code() { var r = new System.Random(); return new string(Enumerable.Range(0, 4).Select(_ => Letters[r.Next(Letters.Length)]).ToArray()); }
    public Server(World w, Profile p, Action<Msg> send, bool solo, Lan lan) {
      room = new(w, Code(), solo); me = new() { profile = p, send = send }; this.lan = lan; 
#if !UNITY_WEBGL || UNITY_EDITOR
      if (solo) return; Web.Init(); for (var i = 0; i < 10 && tcp == null; i++) try { var t = new TcpListener(IPAddress.Any, Port + i); t.Start(); tcp = t; port = Port + i; } catch (SocketException) { } if (tcp == null) throw new IOException("端口 7777–7786 都被占用了，没法开房"); new Thread(() => { try { while (!closed) { var c = tcp.AcceptTcpClient(); if (busy < 60) new Thread(() => Greet(c)) { IsBackground = true }.Start(); else c.Close(); } } catch { } }) { IsBackground = true }.Start();
#endif
    }
#if !UNITY_WEBGL || UNITY_EDITOR
    int busy; /// <summary>看头四个字节：浏览器说的是 HTTP，安装版直接发消息</summary>
    void Greet(TcpClient c) { Interlocked.Increment(ref busy); try { c.NoDelay = true; c.SendTimeout = 120000; var s = c.GetStream(); s.ReadTimeout = 8000; var b = new byte[4]; for (var i = 0; i < 4;) { var k = s.Read(b, i, 4 - i); if (k <= 0) { c.Close(); return; } i += k; } var http = b[0] == 'G' && b[1] == 'E' && b[2] == 'T' || b[0] == 'H' && b[1] == 'E' && b[2] == 'A'; var p = http ? Web.Serve(c, s, b) : new TcpPipe(c, s, b); if (p == null) return; s.ReadTimeout = Timeout.Infinite; c.SendTimeout = 5000; if (closed) p.Close(); else knocks.Enqueue(new Link(p)); } catch { try { c.Close(); } catch { } } finally { Interlocked.Decrement(ref busy); } }
#endif
    public void Enter() => room.Join(me); public void Handle(Msg m) { try { room.Handle(me, m); } catch (Exception e) { Debug.LogException(e); } }
    public void Tick(float dt) {
      while (knocks.TryDequeue(out var c)) if (peers.Count < 16) peers.Add(c); else c.Close("房间人数已满");
      foreach (var p in peers.ToList()) { var n = 0; while (n++ < 300 && p.TryRead(out var m)) try { From(p, m); } catch (Exception e) { Debug.LogException(e); } if (!p.dead && Link.Now - p.heard > 12) p.Close(null); if (p.dead) { peers.Remove(p); if (p.m != null && p.m.online && room.members.Contains(p.m) && !peers.Any(q => q.m == p.m)) room.DropOff(p.m); } }
      var t0 = Link.Now; acc = Mathf.Min(acc + dt, .25f); while (acc >= Fighter.Step) { acc -= Fighter.Step; try { room.Tick(); } catch (Exception e) { Debug.LogException(e); } } cost += (Link.Now - t0 - cost) * .05; if (tcp != null && (beat -= dt) <= 0) { beat = 1; lan.Shout(room, port); }
    }
    void From(Link p, Msg msg) {
      switch (msg) {
        case Ping g: p.Send(new Pong { c = g.c }); return;
        case Hello h: {
          var pr = Office.Sanitize(h.p); if (p.m != null) { if (p.m.agent?.alive != true) { p.m.profile = pr; room.Refresh(); } return; } var old = room.members.Find(x => x != me && x.profile.key == pr.key); // 同一个人断线后回来：接上原来的席位
          if (old != null) { foreach (var q in peers) if (q != p && q.m == old) { q.m = null; q.Close("你在另一个窗口进来了"); } p.m = old; if (old.agent == null) old.profile = pr; room.Resume(old, p.Send); p.Send(new ProfileMsg { p = old.profile }); return; }
          var m = new Member { profile = pr, send = p.Send }; if (!room.Join(m)) { p.Send(new ErrorMsg { m = "房间人数已满" }); p.Finish(); return; } p.m = m; return; }
        case Leave: if (p.m != null) { var m = p.m; p.m = null; m.send = _ => { }; if (room.members.Contains(m)) room.LeaveRoom(m); } p.Send(new LeftMsg()); p.Finish(); return;
        default: if (p.m != null) room.Handle(p.m, msg); return;
      }
    }
    public void Close() { closed = true; if (tcp != null) { lan.Shout(room, 0); try { tcp.Stop(); } catch { } } foreach (var p in peers) { p.Send(new ErrorMsg { m = "房主关闭了房间" }); p.Send(new LeftMsg()); p.Finish(); } peers.Clear(); room.Dispose(); }
  }

  [Serializable] public class Beacon { public string g = "fog-harbor", code, host, mode; public int v, port, n, max, bots, diff; public bool playing, hidden; [NonSerialized] public string ip; [NonSerialized] public double at; }
  /// <summary>局域网房间发现：房主每秒广播一次，其他人收听</summary>
  public class Lan {
    const int Port = 7778; readonly ConcurrentDictionary<string, Beacon> found = new(); UdpClient ear, mouth; volatile bool closed; List<IPAddress> casts = new(); double castAt = -99; public string error;
#if UNITY_WEBGL && !UNITY_EDITOR
    public Lan() => error = "浏览器里收不到局域网广播";
#else
    public Lan() { try { ear = new UdpClient(); ear.Client.SetSocketOption(SocketOptionLevel.Socket, SocketOptionName.ReuseAddress, true); ear.Client.Bind(new IPEndPoint(IPAddress.Any, Port)); new Thread(Listen) { IsBackground = true }.Start(); } catch (Exception e) { error = e.Message; } try { mouth = new UdpClient { EnableBroadcast = true }; } catch (Exception e) { error = e.Message; } }
#endif
    readonly System.Diagnostics.Stopwatch clock = System.Diagnostics.Stopwatch.StartNew();
    void Listen() { while (!closed) try { var from = new IPEndPoint(IPAddress.Any, 0); var b = ear.Receive(ref from); if (b.Length > 1000) continue; var r = Json.Read<Beacon>(Encoding.UTF8.GetString(b)); if (r?.g != "fog-harbor" || r.code == null || r.code.Length != 4) continue; r.ip = from.Address.ToString(); r.at = clock.Elapsed.TotalSeconds; if (r.port <= 0) found.TryRemove(r.code, out _); else found[r.code] = r; } catch (Exception) when (!closed) { Thread.Sleep(20); } catch { return; } }
    static IEnumerable<UnicastIPAddressInformation> Cards() { try { return NetworkInterface.GetAllNetworkInterfaces().Where(n => n.OperationalStatus == OperationalStatus.Up && n.NetworkInterfaceType != NetworkInterfaceType.Loopback).SelectMany(n => n.GetIPProperties().UnicastAddresses).Where(a => a.Address.AddressFamily == AddressFamily.InterNetwork && !a.Address.ToString().StartsWith("169.254")).ToList(); } catch { return new List<UnicastIPAddressInformation>(); } }
    /// <summary>这台电脑的局域网地址，真实网卡排在虚拟网卡前面</summary>
    public static List<string> Mine() { try { return NetworkInterface.GetAllNetworkInterfaces().Where(n => n.OperationalStatus == OperationalStatus.Up && n.NetworkInterfaceType != NetworkInterfaceType.Loopback).OrderBy(n => n.GetIPProperties().GatewayAddresses.Any(g => g.Address.AddressFamily == AddressFamily.InterNetwork) ? 0 : 1).SelectMany(n => n.GetIPProperties().UnicastAddresses).Where(a => a.Address.AddressFamily == AddressFamily.InterNetwork).Select(a => a.Address.ToString()).Where(a => !a.StartsWith("169.254")).Take(2).ToList(); } catch { return new(); } }
    public void Shout(Room r, int port) {
      if (mouth == null) return; if (clock.Elapsed.TotalSeconds - castAt > 15) { castAt = clock.Elapsed.TotalSeconds; casts = new() { IPAddress.Broadcast, IPAddress.Loopback }; foreach (var a in Cards()) { byte[] ip = a.Address.GetAddressBytes(), mk = a.IPv4Mask?.GetAddressBytes() ?? new byte[4]; if (mk.All(x => x == 0)) continue; casts.Add(new(ip.Select((x, i) => (byte)(x | ~mk[i])).ToArray())); } }
      var b = Encoding.UTF8.GetBytes(Json.Write(new Beacon { v = Wire.Version, port = port, code = r.code, host = r.members.Count > 0 ? r.members[0].profile.name : "", mode = r.opts.mode, n = r.members.Count, max = Rule.maxHumans, bots = r.opts.bots, diff = r.opts.diff, playing = r.phase != "lobby", hidden = !r.opts.open })); foreach (var c in casts) try { mouth.Send(b, b.Length, new IPEndPoint(c, Port)); } catch (SocketException) { }
    }
    public List<Beacon> Rooms() { var now = clock.Elapsed.TotalSeconds; foreach (var x in found.Values) if (now - x.at > 3.6) found.TryRemove(x.code, out _); return found.Values.OrderBy(x => x.playing).ThenByDescending(x => x.n).ThenBy(x => x.code).ToList(); }
    public void Close() { closed = true; try { ear?.Close(); mouth?.Close(); } catch { } }
  }

  /// <summary>连到别人房间的客户端；断线后一分钟内自动重连，回到原来的席位</summary>
  public class Remote : IConn {
    readonly string host; readonly int port; readonly Func<Profile> profile; readonly Action<Msg> on; Link link; volatile Link got; volatile string fail; double next, lost = -1, pinged; bool welcomed; public float Rtt { get; private set; } public bool gone; public string reason; public bool Online => link != null && !link.dead;
    public Remote(string host, int port, Func<Profile> profile, Action<Msg> on) { this.host = host; this.port = port; this.profile = profile; this.on = on; Dial(); }
#if UNITY_WEBGL && !UNITY_EDITOR
    double dialed; void Dial() { fail = null; got = null; dialed = Link.Now; var l = new Link($"ws://{host}:{port}/ws"); pending = l; } Link pending; void Poll() { if (pending == null) return; if (pending.Up) { got = pending; pending = null; } else { pending.TryRead(out _); if (pending.dead || Link.Now - dialed > 6) { pending.Close(null); pending = null; fail = "连不上房主，请确认房间还开着"; } } }
#else
    void Poll() { } void Dial() { fail = null; got = null; new Thread(() => { try { var c = new TcpClient(AddressFamily.InterNetwork); var w = c.BeginConnect(host, port, null, null); if (!w.AsyncWaitHandle.WaitOne(4000)) { c.Close(); throw new TimeoutException(); } c.EndConnect(w); c.NoDelay = true; c.SendTimeout = 5000; got = new Link(new TcpPipe(c, c.GetStream())); } catch (Exception e) { fail = e is TimeoutException ? "对方没有回应，可能被防火墙挡住了" : "连不上，请确认地址没错、房间还开着"; } }) { IsBackground = true }.Start(); }
#endif
    public void Send(Msg m) => link?.Send(m);
    public void Tick() {
      if (gone) return; Poll(); var now = Link.Now; if (link == null) { if (got != null) { link = got; got = null; link.Send(new Hello { p = profile() }); } else if (fail != null) { if (!welcomed) { gone = true; reason = fail; } else if (now - lost > 58) { gone = true; reason = "重连失败，已离开房间"; } else if (now > next) { next = now + 1; Dial(); } } return; }
      while (link.TryRead(out var m)) { if (m is Pong p) { var d = (float)(now * 1000 - p.c); Rtt = Rtt > 0 ? Rtt * .8f + d * .2f : d; continue; } if (m is Joined) { welcomed = true; lost = -1; } if (m is LeftMsg) { gone = true; reason = null; } on(m); if (gone) return; } if (now - pinged > 1) { pinged = now; link.Send(new Ping { c = now * 1000 }); } if (!link.dead && now - link.heard > 12) link.Close(null);
      if (link.dead) { if (!welcomed || link.why != null) { gone = true; reason = link.why ?? "连接被断开了"; return; } link = null; if (lost < 0) lost = now; next = now + .5; fail = ""; }
    }
    public void Close() { gone = true; if (link != null) { link.Send(new Leave()); link.Finish(); } }
  }
}
