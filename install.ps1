# 开拍 Kaipai — 一步安装 / one-step install (Windows 10 / 11)
#   powershell -c "irm https://raw.githubusercontent.com/seqi781/kaipai-app/master/install.ps1 | iex"
# 下载最新版、装好（只给当前用户装，不要管理员）、打开。再运行一次 = 升级；项目和设置（%USERPROFILE%\lev）不受影响。
# Downloads the latest version, installs it for this user (no admin) and opens it. Run again to upgrade.
# $env:KAIPAI_NO_OPEN = 1: install only, don't open (the npm package uses this).

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'  # the progress bar makes big downloads very slow in Windows PowerShell
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$Repo = 'seqi781/kaipai-app'
function Say($m) { Write-Host "==> $m" -ForegroundColor Cyan }

if (-not [Environment]::Is64BitOperatingSystem) { throw '需要 64 位 Windows · 64-bit Windows is needed' }

$rel = Invoke-RestMethod "https://api.github.com/repos/$Repo/releases/latest" -Headers @{ 'User-Agent' = 'kaipai-install' }
$asset = $rel.assets | Where-Object { $_.name -like 'Kaipai-Setup-*-windows-x64.exe' } | Select-Object -First 1
if (-not $asset) { throw '找不到安装包 · No Windows installer in the latest release' }

$setup = Join-Path $env:TEMP $asset.name
Say "下载 · Downloading $($asset.name) ($([math]::Round($asset.size / 1MB)) MB)"
Invoke-WebRequest $asset.browser_download_url -OutFile $setup -UseBasicParsing

Say '安装 · Installing'
# the old one, if it's running (its files would be in use)
Get-CimInstance Win32_Process -Filter "Name = 'python.exe'" -ErrorAction SilentlyContinue |
  Where-Object { $_.ExecutablePath -like "$env:LOCALAPPDATA\Programs\Kaipai\*" } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
$p = Start-Process $setup -ArgumentList '/SILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/CURRENTUSER', '/TASKS=desktopicon' -Wait -PassThru
Remove-Item $setup -ErrorAction SilentlyContinue
if ($p.ExitCode -ne 0) { throw "安装没成功（代码 $($p.ExitCode)）· Install failed (code $($p.ExitCode))" }

$app = Join-Path $env:LOCALAPPDATA 'Programs\Kaipai\Kaipai.cmd'
if (-not $env:KAIPAI_NO_OPEN) {
  Say '打开开拍 · Opening Kaipai'
  Start-Process $app
}
Write-Host ''
Write-Host '开拍装好了：以后从开始菜单或桌面打开「开拍 Kaipai」。'
Write-Host 'Kaipai is installed: open "开拍 Kaipai" from the Start menu or desktop from now on.'
