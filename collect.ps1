# ─────────────────────────────────────────────────────────────
#  my-setup 수집 (집 PC 에서만 실행)
#    지금 PC 의 스킬·규칙·설정을 팩 폴더로 모으고, 비밀 정보가 없는지 검사한 뒤 GitHub 에 올린다.
#    모으기+검사+올리기:  powershell -NoProfile -ExecutionPolicy Bypass -File collect.ps1
#    모으기+검사만:       ... collect.ps1 -NoPush
#    검사+올리기만:       ... collect.ps1 -PushOnly   (모은 뒤 손으로 고친 것을 올릴 때)
#    새로 깐 프로그램 찾기: ... collect.ps1 -Scan     (아무것도 바꾸지 않고 목록만 낸다)
#  프로그램 목록(packages/*.txt)은 자동으로 바꾸지 않는다. -Scan 결과를 보고 사람이 고른 것만
#  알맞은 목록에 더하고, 넣지 않기로 한 것은 packages/ignore.txt 에 적는다.
# ─────────────────────────────────────────────────────────────
param([switch]$NoPush, [switch]$PushOnly, [switch]$Scan)

$ErrorActionPreference = 'Stop'
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch { }
$Pack = $PSScriptRoot
$Utf8 = New-Object System.Text.UTF8Encoding $false

# 팩에 넣지 않는 것
# my-setup 스킬은 팩의 skill/my-setup 이 원본이라 따로 모으지 않는다.
$SkipClaudeSkills = @('ego-browser', 'my-setup')            # ego lite 를 깔면 저절로 생긴다
$SkipCodexSkills  = @('.system', 'voicestudio', 'my-setup') # 내장 스킬, 빼기로 한 VoiceStudio
$SkipAgentsSkills = @('my-setup')
$DropWords        = @('claude-mem', 'thedotmack') # 빼기로 한 플러그인

function Say([string]$m)  { Write-Host $m }
function Ok([string]$m)   { Write-Host "  [v] $m" -ForegroundColor Green }
function Warn([string]$m) { Write-Host "  [!] $m" -ForegroundColor Yellow }
function Head([string]$m) { Write-Host ''; Write-Host "== $m" -ForegroundColor Cyan }

# 이 PC 의 홈 폴더 경로를 {{HOME}} 으로 바꿔, 다른 PC 에서도 맞게 한다.
function CollapseHome([string]$t) {
  $t = $t -replace [regex]::Escape($HOME.Replace('\', '\\')), '{{HOME_JSON}}'
  $t = $t -replace [regex]::Escape($HOME.Replace('\', '/')), '{{HOME_FWD}}'
  return ($t -replace [regex]::Escape($HOME), '{{HOME}}')
}
function HasDropWord([string]$t) { foreach ($w in $DropWords) { if ($t -match [regex]::Escape($w)) { return $true } } return $false }
function WriteText([string]$path, [string]$text) {
  New-Item -ItemType Directory -Force -Path (Split-Path $path) | Out-Null
  [IO.File]::WriteAllText($path, $text, $Utf8)
}
function CopySkills([string]$src, [string]$dst, [string[]]$skip, [string]$label) {
  if (Test-Path -LiteralPath $dst) { Remove-Item -LiteralPath $dst -Recurse -Force }
  if (-not (Test-Path -LiteralPath $src)) { Warn "$label 폴더가 없습니다: $src"; return }
  New-Item -ItemType Directory -Force -Path $dst | Out-Null
  $n = 0
  foreach ($d in (Get-ChildItem -LiteralPath $src -Directory -Force)) {
    if ($skip -contains $d.Name) { continue }
    Copy-Item -LiteralPath $d.FullName -Destination (Join-Path $dst $d.Name) -Recurse -Force
    $n++
  }
  Ok "$label $n 개"
}

# ── 새로 깐 프로그램 찾기 (-Scan) ─────────────────────────────
#  출력 형식(한 줄에 하나):  NEW <종류>:<이름>  <설명>
#  팩 목록(packages/*.txt)에도 없고 ignore.txt 에도 없는 것만 낸다.
if ($Scan) {
  function ListNames([string]$file) {
    $f = Join-Path $Pack (Join-Path 'packages' $file)
    if (-not (Test-Path -LiteralPath $f)) { return @() }
    return @(Get-Content -LiteralPath $f -Encoding UTF8 | ForEach-Object { ($_ -replace '(^|\s)#.*$', '').Trim() } |
             Where-Object { $_ } | ForEach-Object { (($_ -split '\|')[0] -split '\s+')[0].Trim().ToLower() })
  }
  $known = @{}
  foreach ($k in @('winget', 'pip', 'npm', 'uv')) { $known[$k] = ListNames "$k.txt" }
  $ignored = ListNames 'ignore.txt'
  $script:found = 0
  function Report([string]$kind, [string]$name, [string]$note) {
    $low = $name.ToLower()
    if ($known[$kind] -contains $low) { return }
    if ($ignored -contains "${kind}:$low") { return }
    Write-Host ("NEW {0}:{1}  {2}" -f $kind, $name, $note)
    $script:found++
  }
  # Windows 부품·드라이버처럼 사람이 고를 일이 없는 것
  $noise = '^(Microsoft\.(VCRedist|VCLibs|UI\.Xaml|WindowsAppRuntime|DotNet|NET|AppInstaller|Edge|EdgeWebView2Runtime|OneDrive|WindowsTerminal|Outlook|365Copilot|Teams|Winget|Store|DesktopAppInstaller)|Intel|Realtek|RivetNetworks|AppUp\.)'

  if (Get-Command winget -ErrorAction SilentlyContinue) {
    $tmp = Join-Path ([IO.Path]::GetTempPath()) ('my-setup-winget-' + $PID + '.json')
    winget export -o $tmp --accept-source-agreements --disable-interactivity *> $null
    if (Test-Path -LiteralPath $tmp) {
      $ex = [IO.File]::ReadAllText($tmp) | ConvertFrom-Json
      foreach ($src in @($ex.Sources)) { foreach ($p in @($src.Packages)) {
        $id = $p.PackageIdentifier
        if ($id -and ($id -notmatch $noise)) { Report 'winget' $id '' }
      } }
      Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
    }
  } else { Write-Host 'SKIP winget 이 없어 Windows 프로그램은 살피지 않음' }

  $py = $null
  foreach ($c in @('python', 'py', 'python3')) {
    $cmd = Get-Command $c -ErrorAction SilentlyContinue
    if ($cmd -and ($cmd.Source -notmatch 'WindowsApps')) { $py = $cmd.Source; break }
  }
  if ($py) {
    # --not-required: 다른 패키지에 딸려 온 것은 빼고, 직접 깐 것만
    $pj = (& $py -m pip list --not-required --format=json --disable-pip-version-check 2>$null) -join ''
    if ($pj) { foreach ($p in @($pj | ConvertFrom-Json)) { Report 'pip' $p.name $p.version } }
  }

  if (Get-Command npm -ErrorAction SilentlyContinue) {
    $nj = (npm ls -g --depth=0 --json 2>$null) -join ''
    if ($nj) {
      $deps = ($nj | ConvertFrom-Json).dependencies
      if ($deps) { foreach ($p in $deps.PSObject.Properties) { Report 'npm' $p.Name $p.Value.version } }
    }
  }

  if (Get-Command uv -ErrorAction SilentlyContinue) {
    foreach ($line in @(uv tool list 2>$null)) {
      if ($line -match '^([A-Za-z0-9._-]+)\s+v?(\S+)') { Report 'uv' $Matches[1] $Matches[2] }
    }
  }

  Write-Host ("FOUND {0}" -f $script:found)
  exit 0
}

if (-not $PushOnly) {
  Head '1. Claude'
  $claudeDir = Join-Path $HOME '.claude'
  CopySkills (Join-Path $claudeDir 'skills') (Join-Path $Pack 'claude/skills') $SkipClaudeSkills '스킬'

  $md = Join-Path $claudeDir 'CLAUDE.md'
  if (Test-Path -LiteralPath $md) { Copy-Item -LiteralPath $md -Destination (Join-Path $Pack 'claude/CLAUDE.md') -Force; Ok 'CLAUDE.md' }

  $sp = Join-Path $claudeDir 'settings.json'
  if (Test-Path -LiteralPath $sp) {
    $s = [IO.File]::ReadAllText($sp) | ConvertFrom-Json
    foreach ($key in @('enabledPlugins', 'extraKnownMarketplaces')) {
      if ($s.PSObject.Properties[$key]) {
        foreach ($p in @($s.$key.PSObject.Properties)) {
          if ((HasDropWord $p.Name) -or (HasDropWord ($p.Value | ConvertTo-Json -Depth 20 -Compress))) { $s.$key.PSObject.Properties.Remove($p.Name) }
        }
      }
    }
    WriteText (Join-Path $Pack 'claude/settings.json') (CollapseHome ($s | ConvertTo-Json -Depth 50))
    Ok 'settings.json (claude-mem 뺌)'
  }

  $cj = Join-Path $HOME '.claude.json'
  if (Test-Path -LiteralPath $cj) {
    $all = [IO.File]::ReadAllText($cj) | ConvertFrom-Json
    $out = New-Object psobject
    if ($all.PSObject.Properties['mcpServers']) {
      foreach ($p in $all.mcpServers.PSObject.Properties) {
        if (HasDropWord ($p.Name + ($p.Value | ConvertTo-Json -Depth 20 -Compress))) { continue }
        $out | Add-Member -NotePropertyName $p.Name -NotePropertyValue $p.Value
      }
    }
    WriteText (Join-Path $Pack 'claude/mcp-servers.json') (CollapseHome ($out | ConvertTo-Json -Depth 50))
    Ok ('MCP ' + (@($out.PSObject.Properties).Count) + ' 개 (~/.claude.json 의 나머지는 로그인 정보가 있어 넣지 않음)')
  }

  Head '2. Codex'
  $codexDir = Join-Path $HOME '.codex'
  CopySkills (Join-Path $codexDir 'skills') (Join-Path $Pack 'codex/skills') $SkipCodexSkills '스킬'
  CopySkills (Join-Path $HOME '.agents/skills') (Join-Path $Pack 'agents/skills') $SkipAgentsSkills '공용 스킬'

  $am = Join-Path $codexDir 'AGENTS.md'
  if (Test-Path -LiteralPath $am) { Copy-Item -LiteralPath $am -Destination (Join-Path $Pack 'codex/AGENTS.md') -Force; Ok 'AGENTS.md' }

  $ct = Join-Path $codexDir 'config.toml'
  if (Test-Path -LiteralPath $ct) {
    # 빼는 것: 파일 전체 접근(sandbox_mode), 폴더별 신뢰 목록([projects.*]), 비밀 값처럼 보이는 줄
    $keep = New-Object System.Collections.Generic.List[string]
    $inProjects = $false
    foreach ($line in [IO.File]::ReadAllLines($ct)) {
      if ($line -match '^\s*\[') { $inProjects = ($line -match '^\s*\[\s*projects[\.\]]') }
      if ($inProjects) { continue }
      if ($line -match '^\s*sandbox_mode\s*=') { continue }
      if ($line -match '(?i)^\s*[\w\.-]*(token|secret|password|api_key|apikey)[\w\.-]*\s*=') { continue }
      $keep.Add($line)
    }
    WriteText (Join-Path $Pack 'codex/config.toml') (CollapseHome (($keep -join "`n") + "`n"))
    Ok 'config.toml (파일 전체 접근·폴더 신뢰 목록 뺌)'
  }
}

# ── 비밀 정보 검사 ────────────────────────────────────────────
Head '3. 비밀 정보 검사'
$patterns = @(
  @('메일 주소', '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'),
  @('API 키',   '(sk-[A-Za-z0-9_-]{16,}|sk_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,})'),
  @('GitHub 토큰', '(ghp_|gho_|ghs_|github_pat_)[A-Za-z0-9_]{16,}'),
  @('Slack 토큰', 'xox[abprs]-[A-Za-z0-9-]{10,}'),
  @('개인 키',  '-----BEGIN [A-Z ]*PRIVATE KEY-----'),
  @('비밀 값',  '(?i)(api[_-]?key|secret|password|passwd|token|bearer)["''\s]*[:=]\s*["'']?[A-Za-z0-9_\-\.]{16,}')
)
$hits = @()
$files = Get-ChildItem -LiteralPath $Pack -Recurse -File -Force | Where-Object { $_.FullName -notmatch '[\\/]\.git[\\/]' -and $_.Length -lt 2MB }
foreach ($f in $files) {
  $rel = $f.FullName.Substring($Pack.Length).TrimStart('\', '/')
  if ($rel -match '^(collect\.ps1|install\.(ps1|sh)|README\.md)$') { continue }
  try { $lines = [IO.File]::ReadAllLines($f.FullName) } catch { continue }
  for ($i = 0; $i -lt $lines.Count; $i++) {
    foreach ($p in $patterns) {
      if ($lines[$i] -match $p[1]) { $hits += ('{0}:{1}  [{2}]  {3}' -f $rel, ($i + 1), $p[0], $matches[0]) }
    }
  }
}
if ($hits.Count -gt 0) {
  Warn "비밀 정보로 보이는 것이 $($hits.Count) 곳 있습니다. 올리지 않고 멈춥니다."
  foreach ($h in $hits) { Say "      $h" }
  Say ''
  Say '  팩 폴더의 그 파일에서 해당 부분을 지우거나 바꾼 뒤, collect.ps1 -PushOnly 로 다시 검사하고 올립니다.'
  Say '  (원본 스킬은 그대로 둡니다. 팩에 들어간 사본만 고칩니다.)'
  exit 2
}
Ok '없음'

if ($NoPush) { Say ''; Say '올리지 않고 끝냅니다 (-NoPush).'; exit 0 }

Head '4. GitHub 에 올리기'
git -C $Pack add -A
git -C $Pack diff --cached --quiet
if ($LASTEXITCODE -eq 0) { Ok '바뀐 것이 없습니다'; exit 0 }
git -C $Pack commit -q -m ("집 PC 환경을 팩에 반영 · " + (Get-Date -Format 'yyyy-MM-dd HH:mm'))
git -C $Pack push -q
if ($LASTEXITCODE -eq 0) { Ok '올렸습니다' } else { Warn 'push 에 실패했습니다. GitHub 로그인(gh auth login)을 확인하세요.'; exit 3 }
