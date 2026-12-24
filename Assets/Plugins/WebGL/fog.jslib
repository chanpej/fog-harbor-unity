// 浏览器版的两样东西：联机（WebSocket）和声音（把合成器算好的一段段波形排进 Web Audio）
mergeInto(LibraryManager.library, {
  $Fog: { ws: null, inbox: [], state: 0, ctx: null, at: 0 },
  FogOpen__deps: ['$Fog'],
  FogOpen: function (url) { var u = UTF8ToString(url); Fog.inbox = []; Fog.state = 1; var w = Fog.ws = new WebSocket(u); w.binaryType = 'arraybuffer'; w.onopen = function () { if (Fog.ws === w) Fog.state = 2; }; w.onmessage = function (e) { if (Fog.ws === w) Fog.inbox.push(new Uint8Array(e.data)); }; w.onclose = w.onerror = function () { if (Fog.ws === w) Fog.state = 3; }; },
  FogState__deps: ['$Fog'], FogState: function () { return Fog.state; },
  FogSend__deps: ['$Fog'], FogSend: function (p, n) { if (Fog.ws && Fog.ws.readyState === 1) Fog.ws.send(HEAPU8.slice(p, p + n)); },
  FogSize__deps: ['$Fog'], FogSize: function () { return Fog.inbox.length ? Fog.inbox[0].length : -1; },
  FogRead__deps: ['$Fog'], FogRead: function (p) { HEAPU8.set(Fog.inbox.shift(), p); },
  FogClose__deps: ['$Fog'], FogClose: function () { var w = Fog.ws; Fog.ws = null; Fog.state = 0; if (w) setTimeout(function () { try { w.close(); } catch (e) { } }, 60); },
  FogLocked: function () { return document.pointerLockElement ? 1 : 0; },
  FogCopy: function (s) { var t = UTF8ToString(s), a = document.createElement('textarea'); a.value = t; document.body.appendChild(a); a.select(); try { document.execCommand('copy'); } catch (e) { } a.remove(); },
  // 显卡的真名（Unity 自己只拿得到 “WebKit WebGL”）
  FogGpu: function () { var g = GLctx, x = g.getExtension('WEBGL_debug_renderer_info'), s = String(x ? g.getParameter(x.UNMASKED_RENDERER_WEBGL) : g.getParameter(g.RENDERER)), n = lengthBytesUTF8(s) + 1, p = _malloc(n); stringToUTF8(s, p, n); return p; },
  FogSync: function () { if (typeof FS !== 'undefined') FS.syncfs(false, function () { }); },
  // 返回还缺多少采样才能保持约 90 毫秒的余量；还没有用户操作时浏览器不让出声，返回 0
  FogNeed__deps: ['$Fog'],
  FogNeed: function () { if (!Fog.ctx) { var A = window.AudioContext || window.webkitAudioContext; if (!A) return 0; Fog.ctx = new A(); ['pointerdown', 'keydown'].forEach(function (k) { window.addEventListener(k, function () { if (Fog.ctx.state === 'suspended') Fog.ctx.resume(); }); }); } var c = Fog.ctx; if (c.state !== 'running') return 0; if (Fog.at < c.currentTime) Fog.at = c.currentTime + .02; return Math.max(0, Math.ceil((c.currentTime + .09 - Fog.at) * c.sampleRate)); },
  FogRate__deps: ['$Fog'], FogRate: function () { return Fog.ctx ? Fog.ctx.sampleRate : 48000; },
  FogPlay__deps: ['$Fog'],
  FogPlay: function (p, n) { var c = Fog.ctx, b = c.createBuffer(2, n, c.sampleRate), l = b.getChannelData(0), r = b.getChannelData(1), o = p >> 2; for (var i = 0; i < n; i++) { l[i] = HEAPF32[o + i * 2]; r[i] = HEAPF32[o + i * 2 + 1]; } var s = c.createBufferSource(); s.buffer = b; s.connect(c.destination); s.start(Fog.at); Fog.at += n / c.sampleRate; }
});
