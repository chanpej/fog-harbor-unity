# Offline shader syntax check with the system D3D compiler (no Unity license needed)
param([string]$Root = "D:\FogHarborUnity\Assets\Shaders", [string]$Inc = "D:\Unity\2022.3.62f3\Editor\Data\CGIncludes")
Add-Type -TypeDefinition @'
using System; using System.IO; using System.Text; using System.Runtime.InteropServices;
public static class Fxc {
  [DllImport("d3dcompiler_47.dll")] static extern int D3DCompile(byte[] s, IntPtr n, string name, IntPtr def, IntPtr inc, string entry, string target, uint f1, uint f2, out IntPtr code, out IntPtr err);
  delegate IntPtr Get(IntPtr p); delegate IntPtr Size(IntPtr p);
  static string Text(IntPtr b) { if (b == IntPtr.Zero) return ""; var vt = Marshal.ReadIntPtr(b); var g = (Get)Marshal.GetDelegateForFunctionPointer(Marshal.ReadIntPtr(vt, 3 * IntPtr.Size), typeof(Get)); return Marshal.PtrToStringAnsi(g(b)); }
  public static string Run(string src, string name, string entry, string target) { var b = Encoding.UTF8.GetBytes(src); IntPtr c, e; var r = D3DCompile(b, (IntPtr)b.Length, name, IntPtr.Zero, IntPtr.Zero, entry, target, 0x1000, 0, out c, out e); return (r < 0 ? "FAIL " : "ok ") + Text(e); }
}
'@
$script:seen = @{}
function Expand-Inc([string]$text, [string]$dir) {
  $o = New-Object System.Text.StringBuilder
  foreach ($l in ($text -split "`r?`n")) {
    if ($l -match '^\s*#\s*include\s+"([^"]+)"') { $n = $matches[1]; $p = Join-Path $dir $n; if (-not (Test-Path $p)) { $p = Join-Path $Inc $n }; if (-not (Test-Path $p)) { [void]$o.AppendLine("// missing $n"); continue }; [void]$o.AppendLine((Expand-Inc ([IO.File]::ReadAllText($p)) (Split-Path $p))) }
    elseif ($l -match '^\s*#\s*pragma\s+(vertex|fragment|target|multi_compile|instancing|only_renderers|exclude|skip|shader_feature|editor_sync)') { [void]$o.AppendLine('') }
    else { [void]$o.AppendLine($l) }
  }
  $o.ToString()
}
$pre = "#define SHADER_API_D3D11 1`n#define SHADER_TARGET 50`n#define UNITY_COMPILER_HLSL 1`n#define SHADER_API_DESKTOP 1`n#define UNITY_VERSION 202203`n#define UNITY_REVERSED_Z 1`n#define UNITY_UV_STARTS_AT_TOP 1`n"
$bad = 0; $dump = $env:DUMP
foreach ($f in Get-ChildItem "$Root\*.shader") {
  $t = [IO.File]::ReadAllText($f.FullName); $shared = ''; if ($t -match '(?s)CGINCLUDE(.*?)ENDCG') { $shared = $matches[1] }
  $i = 0
  foreach ($m in [regex]::Matches($t, '(?s)CGPROGRAM(.*?)ENDCG')) {
    $body = $shared + "`n" + $m.Groups[1].Value; $src = $pre + "#include `"HLSLSupport.cginc`"`n" + $body; $v = [regex]::Match($m.Groups[1].Value, '#pragma\s+vertex\s+(\w+)').Groups[1].Value; $p = [regex]::Match($m.Groups[1].Value, '#pragma\s+fragment\s+(\w+)').Groups[1].Value
    foreach ($inst in @('', "#define INSTANCING_ON 1`n#define SHADER_STAGE_VERTEX 1`n")) {
      if ($inst -and $m.Groups[1].Value -notmatch 'multi_compile_instancing') { continue }
      $full = Expand-Inc ($inst + $src) $f.DirectoryName; if ($dump -and $f.Name -eq "City.shader") { [IO.File]::WriteAllText($dump, $full) }
      foreach ($q in @(@($v, 'vs_5_0'), @($p, 'ps_5_0'))) { $r = [Fxc]::Run($full, $f.Name, $q[0], $q[1]); if ($r.StartsWith('FAIL')) { $bad++; "$($f.Name) pass $i $($q[0]): " + (($r -split "`n" | Where-Object { $_ -match 'error' } | Select-Object -First 4) -join "`n") } }
    }
    $i++
  }
}
"done, failures: $bad"
