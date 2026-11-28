# Opens the voicecad panel as a small borderless-style floating window (no address bar, no tabs),
# pinned on top of SolidCraft at the right edge of the screen.
#   powershell -ExecutionPolicy Bypass -File tools\float_panel.ps1            (defaults)
#   powershell -ExecutionPolicy Bypass -File tools\float_panel.ps1 -Width 380 -Top:$false
param(
  [int]$Width = 400,
  [int]$Height = 0,          # 0 = full working-area height
  [switch]$Top = $true,      # keep above other windows
  [string]$Url = "http://127.0.0.1:8765/"
)

Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class VcWin {
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint flags);
}
"@

$area = [System.Windows.Forms.Screen]::PrimaryScreen.WorkingArea
if ($Height -le 0) { $Height = $area.Height }
$x = $area.Right - $Width
$y = $area.Top

$browser = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
             "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe",
             "$env:ProgramFiles\Google\Chrome\Application\chrome.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $browser) { throw "Edge or Chrome not found" }

# Own profile folder so this is a separate app window, not a tab in your normal browser.
$profileDir = Join-Path $env:LOCALAPPDATA "voicecad-panel-profile"
Start-Process $browser -ArgumentList @("--app=$Url", "--user-data-dir=`"$profileDir`"", "--no-first-run",
  "--window-size=$Width,$Height", "--window-position=$x,$y")

# Wait for the window titled "voicecad", then pin it on top.
$hwnd = [IntPtr]::Zero
for ($i = 0; $i -lt 40 -and $hwnd -eq [IntPtr]::Zero; $i++) {
  Start-Sleep -Milliseconds 250
  $p = Get-Process | Where-Object { $_.MainWindowTitle -like "voicecad*" } | Select-Object -First 1
  if ($p) { $hwnd = $p.MainWindowHandle }
}
if ($hwnd -eq [IntPtr]::Zero) { Write-Warning "Panel opened, but its window was not found to pin on top."; exit }
$after = if ($Top) { [IntPtr](-1) } else { [IntPtr](-2) }   # HWND_TOPMOST / HWND_NOTOPMOST
[VcWin]::SetWindowPos($hwnd, $after, $x, $y, $Width, $Height, 0x0040) | Out-Null  # SWP_SHOWWINDOW
Write-Output "voicecad panel floating at x=$x, ${Width}x$Height, on top: $Top"
