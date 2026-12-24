#if !UNITY_WEBGL || UNITY_EDITOR
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Net.Sockets;
using System.Security.Cryptography;
using System.Text;
using UnityEngine;

namespace Fog {
  /// <summary>房主开房时顺便当网页服务器：同一个端口上，浏览器来的请求发网页和数据，升级成 WebSocket 后和安装版走同一套消息。
  /// 只发两处的文件：StreamingAssets 里的游戏数据，和旁边 web 文件夹里的浏览器版</summary>
  public static class Web {
    static string data, site; static readonly ConcurrentDictionary<string, byte[]> zipped = new(); static byte[] index; static readonly object gate = new();
    /// <summary>主线程先调一次，记下路径（子线程里不能问 Unity）</summary>
    public static void Init() { data = Path.GetFullPath(Application.streamingAssetsPath); site = Path.GetFullPath(Path.Combine(Application.dataPath, Application.isEditor ? "../Build/web" : "../web")); }
    public static bool Ready => site != null && File.Exists(Path.Combine(site, "index.html"));
    static readonly Dictionary<string, string> mime = new() { [".html"] = "text/html; charset=utf-8", [".js"] = "application/javascript", [".wasm"] = "application/wasm", [".json"] = "application/json", [".css"] = "text/css", [".png"] = "image/png", [".jpg"] = "image/jpeg", [".ico"] = "image/x-icon" };
    /// <summary>浏览器版的贴图少发一到两级：显存和下载都省得多</summary>
    static int Drop(string p) => !p.EndsWith(".dds") ? 0 : p.Contains("/herd_") || p.Contains("/loot_") ? 2 : 1;
    static (int skip, int w, int h, int mips) Trim(byte[] head, int drop) { int I(int o) => BitConverter.ToInt32(head, o); int h = I(12), w = I(16), m = Math.Max(1, I(28)), skip = 0; var bc = I(128) is 71 or 72 or 80 ? 8 : 16; while (drop-- > 0 && m > 1 && w > 256) { skip += Math.Max(1, (w + 3) / 4) * Math.Max(1, (h + 3) / 4) * bc; w = Math.Max(1, w / 2); h = Math.Max(1, h / 2); m--; } return (skip, w, h, m); }
    static byte[] Dds(string f, string p) { using var s = File.OpenRead(f); var head = new byte[148]; s.Read(head, 0, 148); var (skip, w, h, m) = Trim(head, Drop(p)); BitConverter.GetBytes(h).CopyTo(head, 12); BitConverter.GetBytes(w).CopyTo(head, 16); BitConverter.GetBytes(m).CopyTo(head, 28); s.Position = 148 + skip; var o = new byte[s.Length - skip]; head.CopyTo(o, 0); for (var i = 148; i < o.Length;) { var k = s.Read(o, i, o.Length - i); if (k <= 0) break; i += k; } return o; }
    static byte[] Index() { lock (gate) { if (index != null) return index; var l = Directory.GetFiles(data, "*", SearchOption.AllDirectories).Select(f => f.Substring(data.Length + 1).Replace('\\', '/')).Where(p => !p.EndsWith(".meta")).Select(p => { var n = new FileInfo(Path.Combine(data, p)).Length; if (p.EndsWith(".dds")) { using var s = File.OpenRead(Path.Combine(data, p)); var b = new byte[148]; s.Read(b, 0, 148); n -= Trim(b, Drop(p)).skip; } return $"{{\"p\":\"{p}\",\"n\":{n}}}"; }); return index = Encoding.UTF8.GetBytes("{\"files\":[" + string.Join(",", l) + "]}"); } }

    /// <summary>first 是已经读到的头几个字节。升级成 WebSocket 时返回一条可用的通道，否则处理完就关</summary>
    public static IPipe Serve(TcpClient c, NetworkStream s, byte[] first) {
      var buf = new List<byte>(first); s.ReadTimeout = 15000; var one = new byte[1]; for (; ; ) {
        while (buf.Count < 4 || buf[^4] != 13 || buf[^3] != 10 || buf[^2] != 13 || buf[^1] != 10) { if (buf.Count > 16384 || s.Read(one, 0, 1) <= 0) { c.Close(); return null; } buf.Add(one[0]); }
        var lines = Encoding.ASCII.GetString(buf.ToArray()).Split(new[] { "\r\n" }, StringSplitOptions.None); buf.Clear(); var req = lines[0].Split(' '); if (req.Length < 2 || req[0] is not ("GET" or "HEAD")) { Reply(s, "405 Method Not Allowed", "text/plain", new byte[0], false, false); c.Close(); return null; }
        string H(string k) => lines.Skip(1).FirstOrDefault(x => x.StartsWith(k + ":", StringComparison.OrdinalIgnoreCase))?.Substring(k.Length + 1).Trim(); var path = Uri.UnescapeDataString(req[1].Split('?')[0]).TrimStart('/');
        if (H("Upgrade")?.ToLowerInvariant() == "websocket" && H("Sec-WebSocket-Key") is { } key) { using var sha = SHA1.Create(); var accept = Convert.ToBase64String(sha.ComputeHash(Encoding.ASCII.GetBytes(key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"))); var b = Encoding.ASCII.GetBytes($"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: {accept}\r\n\r\n"); s.Write(b, 0, b.Length); s.ReadTimeout = System.Threading.Timeout.Infinite; return new WsPipe(c, s); }
        var head = req[0] == "HEAD"; var gz = H("Accept-Encoding")?.Contains("gzip") == true; try {
          if (path == "data/index.json") Reply(s, "200 OK", mime[".json"], Index(), head, false);
          else if (path.StartsWith("data/")) { var p = path.Substring(5); var f = Safe(data, p); if (f == null) Missing(s, head); else if (p.EndsWith(".dds")) Reply(s, "200 OK", "application/octet-stream", Dds(f, p), head, false, true); else if (gz) Reply(s, "200 OK", "application/octet-stream", zipped.GetOrAdd(p, _ => Zip(File.ReadAllBytes(f))), head, true, true); else Reply(s, "200 OK", "application/octet-stream", File.ReadAllBytes(f), head, false, true); }
          else { if (path == "") path = "index.html"; var f = Safe(site, path); if (f == null) { if (path == "index.html") Reply(s, "200 OK", mime[".html"], Encoding.UTF8.GetBytes("<meta charset=utf-8><body style='background:#0c0a08;color:#e8dcc4;font:18px sans-serif;padding:10vh 10vw'><h1>雾港</h1>房间已经开着，但房主的游戏文件夹里没有浏览器版（web 文件夹）。请让房主更新到完整版，或者直接用安装版加入。"), head, false); else Missing(s, head); } else { var zip = f.EndsWith(".gz"); var ext = Path.GetExtension(zip ? f.Substring(0, f.Length - 3) : f); Reply(s, "200 OK", mime.TryGetValue(ext, out var t) ? t : "application/octet-stream", File.ReadAllBytes(f), head, zip, path != "index.html"); } }
        } catch (IOException) { c.Close(); return null; } if (H("Connection")?.ToLowerInvariant() == "close") { c.Close(); return null; }
      }
    }
    static string Safe(string root, string p) { if (root == null || p.Contains("..") || p.Contains(':') || p.Contains('\\') || p.EndsWith(".meta")) return null; var f = Path.GetFullPath(Path.Combine(root, p)); return f.StartsWith(root + Path.DirectorySeparatorChar) && File.Exists(f) ? f : null; }
    static byte[] Zip(byte[] b) { var m = new MemoryStream(); using (var g = new GZipStream(m, System.IO.Compression.CompressionLevel.Fastest)) g.Write(b, 0, b.Length); return m.ToArray(); }
    static void Missing(Stream s, bool head) => Reply(s, "404 Not Found", "text/plain", new byte[0], head, false);
    static void Reply(Stream s, string status, string type, byte[] body, bool head, bool gz, bool keep = false) { var h = Encoding.ASCII.GetBytes($"HTTP/1.1 {status}\r\nContent-Type: {type}\r\nContent-Length: {body.Length}\r\n{(gz ? "Content-Encoding: gzip\r\n" : "")}Cache-Control: {(keep ? "private, max-age=86400" : "no-store")}\r\nX-Content-Type-Options: nosniff\r\nConnection: keep-alive\r\n\r\n"); s.Write(h, 0, h.Length); if (!head) s.Write(body, 0, body.Length); }
  }

  /// <summary>收发一条条完整消息的通道</summary>
  public interface IPipe { byte[] Read(); void Write(byte[] b); void Close(); }
  /// <summary>安装版之间：4 字节长度加消息体</summary>
  public class TcpPipe : IPipe {
    readonly TcpClient c; readonly NetworkStream s; byte[] pre; int at; public TcpPipe(TcpClient c, NetworkStream s, byte[] pre = null) { this.c = c; this.s = s; this.pre = pre; }
    byte[] Take(int n) { var b = new byte[n]; var i = 0; while (pre != null && i < n) { b[i++] = pre[at++]; if (at == pre.Length) pre = null; } while (i < n) { var k = s.Read(b, i, n - i); if (k <= 0) throw new EndOfStreamException(); i += k; } return b; }
    public byte[] Read() { var n = BitConverter.ToInt32(Take(4), 0); if (n <= 0 || n > 1 << 20) throw new InvalidDataException("收到了无法识别的数据"); return Take(n); }
    public void Write(byte[] b) { var f = new byte[b.Length + 4]; BitConverter.GetBytes(b.Length).CopyTo(f, 0); b.CopyTo(f, 4); s.Write(f, 0, f.Length); } public void Close() { try { c.Close(); } catch { } }
  }
  /// <summary>浏览器来的连接：WebSocket 二进制帧</summary>
  public class WsPipe : IPipe {
    readonly TcpClient c; readonly NetworkStream s; public WsPipe(TcpClient c, NetworkStream s) { this.c = c; this.s = s; }
    byte[] Take(int n) { var b = new byte[n]; for (var i = 0; i < n;) { var k = s.Read(b, i, n - i); if (k <= 0) throw new EndOfStreamException(); i += k; } return b; }
    public byte[] Read() {
      var all = new MemoryStream(); for (; ; ) { var h = Take(2); int op = h[0] & 15; long n = h[1] & 127; if (n == 126) { var x = Take(2); n = x[0] << 8 | x[1]; } else if (n == 127) { var x = Take(8); n = 0; foreach (var y in x) n = n << 8 | y; } if (n < 0 || n > 1 << 20 || (h[1] & 128) == 0) throw new InvalidDataException("收到了无法识别的数据"); var m = Take(4); var b = Take((int)n); for (var i = 0; i < b.Length; i++) b[i] ^= m[i & 3];
        if (op == 8) throw new EndOfStreamException(); if (op == 9) { Frame(10, b); continue; } if (op == 10) continue; all.Write(b, 0, b.Length); if (all.Length > 1 << 20) throw new InvalidDataException("收到了无法识别的数据"); if ((h[0] & 128) != 0) return all.ToArray(); }
    }
    void Frame(int op, byte[] b) { var h = b.Length < 126 ? new byte[] { (byte)(128 | op), (byte)b.Length } : b.Length < 65536 ? new byte[] { (byte)(128 | op), 126, (byte)(b.Length >> 8), (byte)b.Length } : new byte[] { (byte)(128 | op), 127, 0, 0, 0, 0, (byte)(b.Length >> 24), (byte)(b.Length >> 16), (byte)(b.Length >> 8), (byte)b.Length }; var f = new byte[h.Length + b.Length]; h.CopyTo(f, 0); b.CopyTo(f, h.Length); lock (s) s.Write(f, 0, f.Length); }
    public void Write(byte[] b) => Frame(2, b); public void Close() { try { Frame(8, new byte[0]); } catch { } try { c.Close(); } catch { } }
  }
}
#endif
