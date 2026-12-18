# ─────────────────────────────────────────────────────────────
#  my-setup 설치 (Windows)
#    설치:  powershell -NoProfile -ExecutionPolicy Bypass -File install.ps1
#    점검:  powershell -NoProfile -ExecutionPolicy Bypass -File install.ps1 -Check
#  - 이미 있는 것은 건너뛴다. 몇 번을 다시 실행해도 된다.
#  - 관리자 권한 없이 설치한다(가능한 것은 사용자 범위로).
#  - 덮어쓰는 설정·스킬은 먼저 ~\.my-setup-backup\<시각>\ 에 백업한다.
#  - 로그인·비밀번호는 다루지 않는다. 설치가 끝나면 직접 로그인한다.
# ─────────────────────────────────────────────────────────────
param([switch]$Check)

$ErrorActionPreference = 'Continue'
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch { }
$Pack = $PSScriptRoot
$Stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$Backup = Join-Path $HOME (Join-Path '.my-setup-backup' $Stamp)
$script:okList = @(); $script:skipList = @(); $script:missList = @(); $script:failList = @()

. (Join-Path $Pack 'lib/common.ps1')

function Ok([string]$m)   { Write-Host "  [v] $m" -ForegroundColor Green;    $script:okList   += $m }
function Skip([string]$m) { Write-Host "  [-] $m" -ForegroundColor DarkGray; $script:skipList += $m }
function Miss([string]$m) { Write-Host "  [ ] $m" -ForegroundColor Yellow;   $script:missList += $m }
function Fail([string]$m) { Write-Host "  [x] $m" -ForegroundColor Red;      $script:failList += $m }
function Head([string]$m) { Write-Host ''; Write-Host "== $m" -ForegroundColor Cyan }

function ReadList([string]$name) {
  $f = Join-Path $Pack (Join-Path 'packages' $name)
  if (-not (Test-Path -LiteralPath $f)) { return @() }
  return @(Get-Content -LiteralPath $f -Encoding UTF8 | ForEach-Object { ($_ -replace '(^|\s)#.*$', '').Trim() } | Where-Object { $_ })
}

# $text 를 $dst 에 쓴다. 같으면 건너뛰고, 다르면 백업한 뒤 쓴다.
function PutText([string]$text, [string]$dst) {
  if ((Test-Path -LiteralPath $dst) -and ((ReadText $dst).Replace("`r`n", "`n").TrimEnd() -ceq $text.Replace("`r`n", "`n").TrimEnd())) { Skip ((Short $dst) + ' (같음)'); return }
  if ($Check) { Miss ((Short $dst) + ' (팩과 다름)'); return }
  BackupThen $dst
  WriteText $dst $text
  Ok (Short $dst)
}
function PutFile([string]$src, [string]$dst) {
  if (-not (Test-Path -LiteralPath $src)) { return }
  PutText (ExpandHome (ReadText $src)) $dst
}

function PutSkills([string]$srcDir, [string]$dstDir, [string]$label) {
  if (-not (Test-Path -LiteralPath $srcDir)) { Skip "$label (팩에 없음)"; return }
  foreach ($d in (Get-ChildItem -LiteralPath $srcDir -Directory)) {
    $dst = Join-Path $dstDir $d.Name
    if ((Test-Path -LiteralPath $dst) -and ((DiffCount (DirSigMap $d.FullName) (DirSigMap $dst)) -eq 0)) { Skip "$label $($d.Name)"; continue }
    if ($Check) { Miss "$label $($d.Name)"; continue }
    BackupThen $dst
    CopyTree $d.FullName $dst 'toPC'
    Ok "$label $($d.Name)"
  }
}

Write-Host ''
if ($Check) { Write-Host '내 작업 환경 팩 · 점검 (아무것도 바꾸지 않습니다)' -ForegroundColor Cyan }
else { Write-Host '내 작업 환경 팩 · 설치' -ForegroundColor Cyan }
RefreshPath

# ── 1. 프로그램 ───────────────────────────────────────────────
Head '1. 프로그램 (winget)'
if (-not (Has 'winget')) {
  Fail 'winget 이 없습니다. Microsoft Store 에서 "앱 설치 관리자"를 설치한 뒤 다시 실행하세요.'
} else {
  foreach ($line in (ReadList 'winget.txt')) {
    $id = ($line -split '\s+')[0]
    if ($line -match '(^|\s)cmd=(\S+)') { $c = FindCmd $Matches[2]; if ($c) { Skip "$id (이미 있음: $c)"; continue } }
    winget list --id $id -e --accept-source-agreements --disable-interactivity *> $null
    if ($LASTEXITCODE -eq 0) { Skip $id; continue }
    if ($Check) { Miss $id; continue }
    $common = @('install', '--id', $id, '-e', '--silent', '--accept-package-agreements', '--accept-source-agreements', '--disable-interactivity')
    winget @common --scope user *> $null
    if ($LASTEXITCODE -ne 0) { winget @common *> $null }
    if ($LASTEXITCODE -eq 0) { Ok $id } else { Fail "$id 설치 실패 (관리자 권한이 필요할 수 있습니다)" }
  }
  RefreshPath
}

# ── 2. Python 패키지 ──────────────────────────────────────────
Head '2. Python 패키지'
$py = FindPython
if (-not $py) { Fail 'Python 을 찾지 못해 건너뜁니다. 새 창에서 다시 실행하면 찾을 수 있습니다.' }
else {
  foreach ($line in (ReadList 'pip.txt')) {
    $name = ($line -split '\s+')[0]
    & $py -m pip show $name *> $null
    if ($LASTEXITCODE -eq 0) { Skip $name; continue }
    if ($Check) { Miss $name; continue }
    & $py -m pip install --disable-pip-version-check -q $name *> $null
    if ($LASTEXITCODE -eq 0) { Ok $name } else { Fail "$name 설치 실패" }
  }
}

# ── 3. Node 전역 패키지 ───────────────────────────────────────
Head '3. Node 전역 패키지'
if (-not (Has 'npm')) { Fail 'npm 을 찾지 못해 건너뜁니다. 새 창에서 다시 실행하면 찾을 수 있습니다.' }
else {
  foreach ($line in (ReadList 'npm.txt')) {
    $name = ($line -split '\s+')[0]
    if ($line -match '(^|\s)cmd=(\S+)') { $c = FindCmd $Matches[2]; if ($c) { Skip "$name (이미 있음: $c)"; continue } }
    npm ls -g --depth=0 $name *> $null
    if ($LASTEXITCODE -eq 0) { Skip $name; continue }
    if ($Check) { Miss $name; continue }
    npm install -g $name *> $null
    if ($LASTEXITCODE -eq 0) { Ok $name } else { Fail "$name 설치 실패" }
  }
  RefreshPath
}

# ── 4. uv 도구 ────────────────────────────────────────────────
Head '4. uv 도구 (earshot · yt-dlp)'
if (-not (Has 'uv')) { Fail 'uv 를 찾지 못해 건너뜁니다. 새 창에서 다시 실행하면 찾을 수 있습니다.' }
else {
  $listed = ((uv tool list 2>$null) -join "`n")
  foreach ($line in (ReadList 'uv.txt')) {
    $f = $line -split '\|'
    if ($f.Count -lt 3) { continue }
    $name = $f[0].Trim(); $pyver = $f[1].Trim(); $spec = $f[2].Trim()
    if ($listed -match ('(?m)^' + [regex]::Escape($name) + '\s')) { Skip $name; continue }
    if ($Check) { Miss $name; continue }
    $argv = @('tool', 'install')
    if ($pyver) { $argv += @('--python', $pyver) }
    $argv += $spec
    uv @argv *> $null
    if ($LASTEXITCODE -eq 0) { Ok $name } else { Fail "$name 설치 실패" }
  }
  RefreshPath
}

# ── 5. Claude 스킬·설정 ───────────────────────────────────────
Head '5. Claude (스킬 · 규칙 · 설정 · MCP)'
$claudeDir = Join-Path $HOME '.claude'
PutSkills (Join-Path $Pack 'skill') (Join-Path $claudeDir 'skills') '팩 관리 스킬'
PutSkills (Join-Path $Pack 'claude/skills') (Join-Path $claudeDir 'skills') '스킬'
PutFile (Join-Path $Pack 'claude/CLAUDE.md') (Join-Path $claudeDir 'CLAUDE.md')
# settings.json: 팩 설정을 쓰되 이 PC 에만 있는 플러그인은 남긴다
$sp = Join-Path $Pack 'claude/settings.json'
if (Test-Path -LiteralPath $sp) {
  $want = (ExpandHome (ReadText $sp)) | ConvertFrom-Json
  $dst = Join-Path $claudeDir 'settings.json'
  $have = ReadJson $dst
  if (SettingsCovers $want $have) { Skip ((Short $dst) + ' (같음)') } else { PutText (ToJson (SettingsUnion $want $have)) $dst }
}

$mcpSrc = Join-Path $Pack 'claude/mcp-servers.json'
if (Test-Path -LiteralPath $mcpSrc) {
  $want = (ExpandHome (ReadText $mcpSrc)) | ConvertFrom-Json
  $cfgPath = Join-Path $HOME '.claude.json'
  $cfg = ReadJson $cfgPath; if (-not $cfg) { $cfg = New-Object psobject }
  if (-not $cfg.PSObject.Properties['mcpServers']) { $cfg | Add-Member -NotePropertyName 'mcpServers' -NotePropertyValue (New-Object psobject) }
  $changed = $false
  foreach ($p in $want.PSObject.Properties) {
    $have = $cfg.mcpServers.PSObject.Properties[$p.Name]
    if ($have -and (($have.Value | ConvertTo-Json -Depth 20 -Compress) -eq ($p.Value | ConvertTo-Json -Depth 20 -Compress))) { Skip "MCP $($p.Name)"; continue }
    if ($Check) { Miss "MCP $($p.Name)"; continue }
    if ($have) { $cfg.mcpServers.PSObject.Properties.Remove($p.Name) }
    $cfg.mcpServers | Add-Member -NotePropertyName $p.Name -NotePropertyValue $p.Value
    $changed = $true
    Ok "MCP $($p.Name)"
  }
  if ($changed) {
    BackupThen $cfgPath
    WriteText $cfgPath (ToJson $cfg)
  }
}

# ── 6. Codex 스킬·설정 ────────────────────────────────────────
Head '6. Codex (스킬 · 규칙 · 설정)'
$codexDir = Join-Path $HOME '.codex'
PutSkills (Join-Path $Pack 'skill') (Join-Path $codexDir 'skills') '팩 관리 스킬'
PutSkills (Join-Path $Pack 'codex/skills') (Join-Path $codexDir 'skills') '스킬'
PutSkills (Join-Path $Pack 'agents/skills') (Join-Path $HOME '.agents/skills') '공용 스킬'
PutFile (Join-Path $Pack 'codex/AGENTS.md') (Join-Path $codexDir 'AGENTS.md')
# config.toml: 팩 설정을 쓰되 이 PC 의 sandbox_mode·폴더 신뢰 목록·비밀 값은 남긴다
$ct = Join-Path $Pack 'codex/config.toml'
if (Test-Path -LiteralPath $ct) {
  $dst = Join-Path $codexDir 'config.toml'
  $pcText = $null; if (Test-Path -LiteralPath $dst) { $pcText = ReadText $dst }
  if ($pcText -and ((CodexFilter $pcText) -ceq (CodexFilter (ExpandHome (ReadText $ct))))) { Skip ((Short $dst) + ' (같음)') }
  else { PutText (CodexMerge (ReadText $ct) $pcText) $dst }
}

# ── 7. 외부 스킬 ─────────────────────────────────────────────
#  남이 만든 스킬은 팩에 주소만 있다. 없으면 원래 주소에서 최신판을 받아 깐다. 이미 있으면 건드리지 않는다.
Head '7. 외부 스킬 (원래 주소에서 받기)'
$linkDirs = @{ 'claude-skill' = (Join-Path $claudeDir 'skills'); 'codex-skill' = (Join-Path $codexDir 'skills'); 'agents-skill' = (Join-Path $HOME '.agents/skills') }
$links = @(ReadSkillLinks)
if ($links.Count -eq 0) { Skip '외부 스킬 (팩에 없음)' }
foreach ($l in $links) {
  if (-not $linkDirs.ContainsKey($l.Kind)) { continue }
  $dst = Join-Path $linkDirs[$l.Kind] $l.Name
  if (Test-Path -LiteralPath $dst) { Skip "외부 스킬 $($l.Name)"; continue }
  if ($Check) { Miss "외부 스킬 $($l.Name)"; continue }
  try { CopyTree (FetchLink $l.Url $l.Sub) $dst 'toPC'; Ok "외부 스킬 $($l.Name) ($($l.Url))" }
  catch { Fail "외부 스킬 $($l.Name): $($_.Exception.Message)" }
}
ClearFetch

# ── 결과 ──────────────────────────────────────────────────────
Write-Host ''
Write-Host '== 결과' -ForegroundColor Cyan
Write-Host ("  설치·갱신 {0} · 이미 있음 {1} · 없음 {2} · 실패 {3}" -f $script:okList.Count, $script:skipList.Count, $script:missList.Count, $script:failList.Count)
foreach ($m in $script:failList) { Write-Host "  [x] $m" -ForegroundColor Red }
if ($Check -and $script:missList.Count -gt 0) { Write-Host '  없는 것을 채우려면 -Check 없이 다시 실행합니다.' }
if (-not $Check -and $script:okList.Count -gt 0) { Write-Host "  덮어쓴 파일의 백업: $(Short $Backup)" }
if (-not $Check) {
  Write-Host ''
  Write-Host '직접 할 일 (처음 한 번만)' -ForegroundColor Cyan
  Write-Host '  1. Claude 앱 로그인 → 계정에 올린 플러그인·커넥터가 따라옵니다'
  Write-Host '  2. Claude 앱을 껐다 켜기 → codex 플러그인 설치를 물으면 허용'
  Write-Host '  3. ChatGPT 앱 로그인, 그리고 터미널에서 codex login'
  Write-Host '  4. ego lite, Google Drive, 크롬 로그인'
  Write-Host '  5. 실패한 것이 있으면 창을 새로 열고 같은 설치를 한 번 더 실행'
}
exit $script:failList.Count
