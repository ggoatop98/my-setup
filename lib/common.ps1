# ─────────────────────────────────────────────────────────────
#  install.ps1 · sync.ps1 이 같이 쓰는 함수 (dot-source 로 읽는다)
#  이 저장소는 공개 저장소다. PC → 팩 으로 옮기는 글은 항상 Normalize 를 거친다:
#    - 이 PC 의 홈 폴더 경로 → {{HOME}} (사용자 이름이 드러나지 않게)
#    - 메일 주소 → {{EMAIL}}
#  팩 → PC 로 옮길 때는 {{HOME}} 만 이 PC 경로로 되돌린다. {{EMAIL}} 은 그대로 둔다.
# ─────────────────────────────────────────────────────────────

$Utf8 = New-Object System.Text.UTF8Encoding $false
$OnWindows = ($env:OS -eq 'Windows_NT')
$DropWords = @('claude-mem', 'thedotmack')  # 빼기로 한 플러그인. 보이지도 않게 한다
$AlwaysSkipSkills = @('.system', 'my-setup') # 내장 스킬, 팩 관리 스킬(팩의 skill/ 이 원본)
$JunkRx = '[\\/](\.git|__pycache__|node_modules|\.venv)([\\/]|$)|[\\/](\.DS_Store|Thumbs\.db|desktop\.ini)$|\.pyc$'
$Sha = [Security.Cryptography.SHA256]::Create()

function Has([string]$n) { return [bool](Get-Command $n -ErrorAction SilentlyContinue) }
function Short([string]$p) { if ($p.StartsWith($HOME)) { return '~' + $p.Substring($HOME.Length) } return $p }
function HasDropWord([string]$t) { foreach ($w in $DropWords) { if ($t -match [regex]::Escape($w)) { return $true } } return $false }

function RefreshPath {
  $parts = @([Environment]::GetEnvironmentVariable('Path', 'Machine'), [Environment]::GetEnvironmentVariable('Path', 'User'),
             (Join-Path $HOME '.local/bin'), $env:Path)
  if ($env:APPDATA) { $parts += (Join-Path $env:APPDATA 'npm') }
  $sep = [IO.Path]::PathSeparator
  $env:Path = (($parts | Where-Object { $_ }) -join $sep)
}

# 명령이 이 PC 에서 실행되는지. Windows 의 가짜 python(스토어 안내)은 없는 것으로 본다.
# PATH 에 없으면 App Paths 등록(크롬 등)도 본다.
function FindCmd([string]$name) {
  if (-not $name) { return $null }
  foreach ($c in @(Get-Command $name -All -ErrorAction SilentlyContinue)) {
    if ($c.Source -and $c.Source -notmatch 'WindowsApps') { return $c.Source }
  }
  if ($OnWindows) {
    foreach ($root in @('HKCU:', 'HKLM:')) {
      $k = "$root\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\$name.exe"
      $v = (Get-ItemProperty -LiteralPath $k -ErrorAction SilentlyContinue).'(default)'
      if ($v -and (Test-Path -LiteralPath $v.Trim('"'))) { return $v.Trim('"') }
    }
  }
  return $null
}

function FindPython {
  $names = @('python', 'py', 'python3')
  foreach ($c in $names) {
    $cmd = Get-Command $c -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($cmd -and ($cmd.Source -notmatch 'WindowsApps')) { return $cmd.Source }
  }
  if ($env:LOCALAPPDATA) {
    $local = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python313\python.exe'
    if (Test-Path -LiteralPath $local) { return $local }
  }
  return $null
}

# ── 경로·메일 가리기 ─────────────────────────────────────────
function CollapseHome([string]$t) {
  if (-not $t) { return $t }
  $h = $HOME.TrimEnd('\', '/')
  if ($h.Contains('\')) {
    $t = $t -replace ('(?i)' + [regex]::Escape($h.Replace('\', '\\'))), '{{HOME_JSON}}'
    $t = $t -replace ('(?i)' + [regex]::Escape($h.Replace('\', '/'))), '{{HOME_FWD}}'
  }
  return ($t -replace ('(?i)' + [regex]::Escape($h)), '{{HOME}}')
}
function ExpandHome([string]$t) {
  if (-not $t) { return $t }
  $h = $HOME.TrimEnd('\', '/')
  $t = $t.Replace('{{HOME_JSON}}', $h.Replace('\', '\\'))
  $t = $t.Replace('{{HOME_FWD}}', $h.Replace('\', '/'))
  return $t.Replace('{{HOME}}', $h)
}
$EmailRx = '(?<![\w.%+-])([A-Za-z0-9._%+-]+)@((?:[A-Za-z0-9-]+\.)+(?:com|net|org|kr|io|co|edu|gov|me|dev|app|ai|info|biz))\b'
function MaskEmails([string]$t) {
  if (-not $t) { return $t }
  return [regex]::Replace($t, $EmailRx, {
    param($m)
    $local = $m.Groups[1].Value.ToLower(); $dom = $m.Groups[2].Value.ToLower()
    if ($local -eq 'git' -or $local -match 'noreply' -or $dom -match 'noreply' -or $dom -match '(^|\.)example\.(com|org|net)$') { return $m.Value }
    return '{{EMAIL}}'
  })
}
function Normalize([string]$t) { return (MaskEmails (CollapseHome $t)) }

# ── 파일·폴더 ─────────────────────────────────────────────────
function WriteText([string]$path, [string]$text, [bool]$bom = $false) {
  $dir = Split-Path $path
  if ($dir) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
  [IO.File]::WriteAllText($path, $text, (New-Object System.Text.UTF8Encoding $bom))
}
function ReadText([string]$path) { return [IO.File]::ReadAllText($path) }
function HasBom([string]$p) {
  $fs = [IO.File]::OpenRead($p)
  try { $b = New-Object byte[] 3; $n = $fs.Read($b, 0, 3) } finally { $fs.Close() }
  return ($n -eq 3 -and $b[0] -eq 0xEF -and $b[1] -eq 0xBB -and $b[2] -eq 0xBF)
}
function IsTextFile([string]$p) {
  $len = (Get-Item -LiteralPath $p -Force).Length
  if ($len -gt 2MB) { return $false }
  if ($len -eq 0) { return $true }
  $fs = [IO.File]::OpenRead($p)
  try { $buf = New-Object byte[] ([Math]::Min(8000, $len)); $n = $fs.Read($buf, 0, $buf.Length) } finally { $fs.Close() }
  return ([Array]::IndexOf($buf, [byte]0, 0, $n) -lt 0)
}
function HashText([string]$t) { return [BitConverter]::ToString($Sha.ComputeHash($Utf8.GetBytes($t))).Replace('-', '') }
function TextSig([string]$t) { return (HashText ((Normalize $t).Replace("`r`n", "`n").TrimEnd())) }
function FileSig([string]$p) {
  if (IsTextFile $p) { return 'T' + (TextSig (ReadText $p)) }
  return 'B' + (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash
}
function TreeFiles([string]$dir) {
  return @(Get-ChildItem -LiteralPath $dir -Recurse -File -Force -ErrorAction SilentlyContinue |
           Where-Object { $_.FullName -notmatch $JunkRx } | Sort-Object FullName)
}
# 폴더 안 파일마다 "상대경로 → 내용 지문". 홈 경로·메일은 가린 뒤 비교하고, 줄바꿈 차이는 무시한다.
function DirSigMap([string]$dir) {
  $map = @{}
  if (-not (Test-Path -LiteralPath $dir)) { return $map }
  $base = (Get-Item -LiteralPath $dir -Force).FullName.TrimEnd('\', '/')
  foreach ($f in (TreeFiles $dir)) { $map[$f.FullName.Substring($base.Length + 1).Replace('\', '/')] = (FileSig $f.FullName) }
  return $map
}
function DiffCount($a, $b) {
  $n = 0
  foreach ($k in $a.Keys) { if (-not $b.ContainsKey($k) -or $b[$k] -ne $a[$k]) { $n++ } }
  foreach ($k in $b.Keys) { if (-not $a.ContainsKey($k)) { $n++ } }
  return $n
}
# mode: toPack = 홈 경로·메일 가림, toPC = {{HOME}} 되돌림. 바꿀 것이 없는 파일은 그대로 복사한다(BOM 유지).
function CopyOneFile([string]$src, [string]$out, [string]$mode) {
  $dir = Split-Path $out
  if ($dir) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
  if (IsTextFile $src) {
    $text = ReadText $src
    if ($mode -eq 'toPack') { $new = Normalize $text } else { $new = ExpandHome $text }
    if ($new -cne $text) { WriteText $out $new (HasBom $src); return }
  }
  Copy-Item -LiteralPath $src -Destination $out -Force
}
function CopyTree([string]$src, [string]$dst, [string]$mode) {
  if (Test-Path -LiteralPath $dst) { Remove-Item -LiteralPath $dst -Recurse -Force }
  New-Item -ItemType Directory -Force -Path $dst | Out-Null
  $base = (Get-Item -LiteralPath $src -Force).FullName.TrimEnd('\', '/')
  foreach ($f in (TreeFiles $src)) {
    CopyOneFile $f.FullName (Join-Path $dst $f.FullName.Substring($base.Length + 1)) $mode
  }
}
function BackupThen([string]$dst) {
  if (-not (Test-Path -LiteralPath $dst)) { return }
  $rel = $dst
  if ($dst.StartsWith($HOME)) { $rel = $dst.Substring($HOME.Length).TrimStart('\', '/') }
  $b = Join-Path $Backup $rel
  New-Item -ItemType Directory -Force -Path (Split-Path $b) | Out-Null
  Copy-Item -LiteralPath $dst -Destination $b -Recurse -Force
}

# ── JSON ──────────────────────────────────────────────────────
function ReadJson([string]$p) {
  if (-not (Test-Path -LiteralPath $p)) { return $null }
  $t = ReadText $p
  if (-not $t.Trim()) { return (New-Object psobject) }
  return ($t | ConvertFrom-Json)
}
function ToJson($o) { return (ConvertTo-Json -InputObject $o -Depth 50) }
function ToJsonC($o) { return (ConvertTo-Json -InputObject $o -Depth 50 -Compress) }
function SetProp($obj, [string]$name, $val) {
  if ($obj.PSObject.Properties[$name]) { $obj.PSObject.Properties[$name].Value = $val }
  else { $obj | Add-Member -NotePropertyName $name -NotePropertyValue $val }
}
function Props($obj) { if ($null -eq $obj) { return @() } return @($obj.PSObject.Properties) }
function CloneJson($o) { return ((ToJsonC $o) | ConvertFrom-Json) }

# Claude settings.json: 플러그인 두 칸(enabledPlugins, extraKnownMarketplaces)은 sync 가 하나씩 따로 다룬다.
$PluginKeys = @('enabledPlugins', 'extraKnownMarketplaces')
function SettingsBody($s) {
  $c = CloneJson $s
  foreach ($k in $PluginKeys) { if ($c.PSObject.Properties[$k]) { $c.PSObject.Properties.Remove($k) } }
  return $c
}
# 몸통은 $body 에서, 플러그인 두 칸은 $plugins 에서 가져와 합친다.
function SettingsJoin($body, $plugins) {
  $r = CloneJson $body
  foreach ($k in $PluginKeys) { if ($plugins -and $plugins.PSObject.Properties[$k]) { SetProp $r $k (CloneJson $plugins.$k) } }
  return $r
}
# 설치용: 팩 설정을 쓰되, 이 PC 에만 있는 플러그인·마켓은 지우지 않고 남긴다.
function SettingsUnion($pack, $pc) {
  $r = CloneJson $pack
  if (-not $pc) { return $r }
  foreach ($k in $PluginKeys) {
    if (-not $pc.PSObject.Properties[$k]) { continue }
    if (-not $r.PSObject.Properties[$k]) { SetProp $r $k (New-Object psobject) }
    foreach ($p in (Props $pc.$k)) { if (-not $r.$k.PSObject.Properties[$p.Name]) { SetProp $r.$k $p.Name $p.Value } }
  }
  return $r
}

# 이 PC 설정이 팩 설정을 이미 다 담고 있는지 (몸통이 같고, 팩의 플러그인·마켓이 모두 같은 값으로 있음. 순서는 따지지 않는다)
function SettingsCovers($pack, $pc) {
  if (-not $pc) { return $false }
  if ((TextSig (ToJsonC (SettingsBody $pack))) -ne (TextSig (ToJsonC (SettingsBody $pc)))) { return $false }
  foreach ($k in $PluginKeys) {
    foreach ($p in (Props $pack.$k)) {
      if (-not $pc.PSObject.Properties[$k] -or -not $pc.$k.PSObject.Properties[$p.Name]) { return $false }
      if ((TextSig (ToJsonC $p.Value)) -ne (TextSig (ToJsonC $pc.$k.($p.Name)))) { return $false }
    }
  }
  return $true
}

# ── Codex config.toml ─────────────────────────────────────────
#  팩에 넣지 않는 줄: 파일 전체 접근(sandbox_mode), 폴더별 신뢰 목록([projects.*]), 비밀 값처럼 보이는 줄
$SecretKeyRx = '(?i)^\s*[\w\.-]*(token|secret|password|api_key|apikey)[\w\.-]*\s*='
function CodexFilter([string]$text) {
  $keep = New-Object System.Collections.Generic.List[string]
  $inProjects = $false
  foreach ($line in ($text -split "\r?\n")) {
    if ($line -match '^\s*\[') { $inProjects = ($line -match '^\s*\[\s*projects[\.\]]') }
    if ($inProjects) { continue }
    if ($line -match '^\s*sandbox_mode\s*=') { continue }
    if ($line -match $SecretKeyRx) { continue }
    $keep.Add($line)
  }
  return (Normalize ((($keep -join "`n").Trim()) + "`n"))
}
# 팩의 config.toml 을 이 PC 에 쓰되, 이 PC 의 sandbox_mode·비밀 값(맨 위)과 [projects.*] 는 남긴다.
function CodexMerge([string]$packText, [string]$pcText) {
  $top = New-Object System.Collections.Generic.List[string]
  $proj = New-Object System.Collections.Generic.List[string]
  $script:codexLost = 0
  if ($pcText) {
    $inTable = $false; $inProjects = $false
    foreach ($line in ($pcText -split "\r?\n")) {
      if ($line -match '^\s*\[') { $inTable = $true; $inProjects = ($line -match '^\s*\[\s*projects[\.\]]') }
      if ($inProjects) { $proj.Add($line); continue }
      if (-not $inTable -and (($line -match '^\s*sandbox_mode\s*=') -or ($line -match $SecretKeyRx))) { $top.Add($line); continue }
      if ($inTable -and ($line -match $SecretKeyRx)) { $script:codexLost++ }
    }
  }
  $out = @()
  if ($top.Count) { $out += $top; $out += '' }
  $out += ((ExpandHome $packText).Replace("`r`n", "`n").TrimEnd())
  if ($proj.Count) { $out += ''; $out += (($proj -join "`n").TrimEnd()) }
  return (($out -join "`n") + "`n")
}

# ── 프로그램 목록 ─────────────────────────────────────────────
$ProgramKinds = @('winget', 'pip', 'npm', 'uv')
function NormName([string]$kind, [string]$name) {
  $n = $name.Trim().ToLower()
  if ($kind -eq 'pip') { $n = $n -replace '[-_.]+', '-' }
  return $n
}
function ListFile([string]$kind) { return (Join-Path $Pack (Join-Path 'packages' "$kind.txt")) }
# 목록의 한 줄 → @{ Name; Line } (주석·빈 줄·이 OS 에서 안 쓰는 줄은 뺀다)
function ReadProgramList([string]$kind) {
  $f = ListFile $kind
  $out = @()
  if (-not (Test-Path -LiteralPath $f)) { return $out }
  foreach ($raw in (Get-Content -LiteralPath $f -Encoding UTF8)) {
    $line = ($raw -replace '(^|\s)#.*$', '').Trim()
    if (-not $line) { continue }
    if ($kind -eq 'uv') { $name = ($line -split '\|')[0].Trim() } else { $name = ($line -split '\s+')[0] }
    $win = ($line -match '\[win\]')
    $cmd = $null; if ($line -match '(^|\s)cmd=(\S+)') { $cmd = $Matches[2] }
    $out += [pscustomobject]@{ Name = $name; Line = $line; WinOnly = $win; Cmd = $cmd }
  }
  return $out
}
function ReadIgnore {
  $set = @{}
  $f = Join-Path $Pack 'packages/ignore.txt'
  if (-not (Test-Path -LiteralPath $f)) { return $set }
  foreach ($raw in (Get-Content -LiteralPath $f -Encoding UTF8)) {
    $line = ($raw -replace '(^|\s)#.*$', '').Trim()
    if ($line -notmatch '^([\w-]+):(.+)$') { continue }
    $set[($Matches[1].ToLower() + ':' + (NormName $Matches[1].ToLower() $Matches[2]))] = $true
  }
  return $set
}

# 이 PC 에 깔린 것: 이름(정규화) → 버전. 도구가 없으면 $null.
#  $TopOnly(pip): 다른 패키지에 딸려 온 것은 빼고 직접 깐 것만
$WingetNoise = '^(Microsoft\.(VCRedist|VCLibs|UI\.Xaml|WindowsAppRuntime|DotNet|NET|AppInstaller|Edge|EdgeWebView2Runtime|OneDrive|WindowsTerminal|Outlook|365Copilot|Teams|Winget|Store|DesktopAppInstaller)|Intel|Realtek|RivetNetworks|AppUp\.)'
function InstalledPrograms([string]$kind, [switch]$TopOnly) {
  $ErrorActionPreference = 'Continue'
  $map = @{}
  switch ($kind) {
    'winget' {
      if (-not (Has 'winget')) { return $null }
      $tmp = Join-Path ([IO.Path]::GetTempPath()) ('my-setup-winget-' + $PID + '.json')
      winget export -o $tmp --accept-source-agreements --disable-interactivity *> $null
      if (Test-Path -LiteralPath $tmp) {
        $ex = (ReadText $tmp) | ConvertFrom-Json
        foreach ($src in @($ex.Sources)) { foreach ($p in @($src.Packages)) {
          $id = $p.PackageIdentifier
          if ($id -and (-not $TopOnly -or $id -notmatch $WingetNoise)) { $map[(NormName 'winget' $id)] = $id }
        } }
        Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
      }
    }
    'pip' {
      $py = FindPython
      if (-not $py) { return $null }
      $a = @('-m', 'pip', 'list', '--format=json', '--disable-pip-version-check')
      if ($TopOnly) { $a += '--not-required' }
      $pj = (& $py @a 2>$null) -join ''
      # Windows PowerShell 5.1 은 파이프로 받은 JSON 배열을 한 덩어리로 넘기므로 변수에 담아 하나씩 돈다
      if ($pj) { $arr = ConvertFrom-Json -InputObject $pj; foreach ($p in $arr) { $map[(NormName 'pip' $p.name)] = $p.version } }
    }
    'npm' {
      if (-not (Has 'npm')) { return $null }
      $nj = (npm ls -g --depth=0 --json 2>$null) -join ''
      if ($nj) {
        $deps = ($nj | ConvertFrom-Json).dependencies
        if ($deps) { foreach ($p in $deps.PSObject.Properties) { $map[(NormName 'npm' $p.Name)] = $p.Value.version } }
      }
    }
    'uv' {
      if (-not (Has 'uv')) { return $null }
      foreach ($line in @(uv tool list 2>$null)) {
        if ($line -match '^([A-Za-z0-9][A-Za-z0-9._-]*)\s+v(\S+)') { $map[(NormName 'uv' $Matches[1])] = $Matches[2] }
      }
    }
  }
  return $map
}
# 목록 한 줄을 설치한다. 성공하면 $true.
function InstallProgram([string]$kind, $entry) {
  $ErrorActionPreference = 'Continue'
  switch ($kind) {
    'winget' {
      $common = @('install', '--id', $entry.Name, '-e', '--silent', '--accept-package-agreements', '--accept-source-agreements', '--disable-interactivity')
      winget @common --scope user *> $null
      if ($LASTEXITCODE -ne 0) { winget @common *> $null }
    }
    'pip' {
      $py = FindPython
      & $py -m pip install --disable-pip-version-check -q $entry.Name *> $null
      if ($LASTEXITCODE -ne 0 -and -not $OnWindows) { & $py -m pip install --disable-pip-version-check -q --break-system-packages $entry.Name *> $null }
    }
    'npm' { npm install -g $entry.Name *> $null }
    'uv' {
      $f = $entry.Line -split '\|'
      $argv = @('tool', 'install')
      if ($f.Count -ge 3) {
        if ($f[1].Trim()) { $argv += @('--python', $f[1].Trim()) }
        $argv += $f[2].Trim()
      } else { $argv += $entry.Name }
      uv @argv *> $null
    }
  }
  $ok = ($LASTEXITCODE -eq 0)
  RefreshPath
  return $ok
}

# ── 외부 스킬 (남이 만든 스킬은 파일 대신 받아 온 주소만 팩에 적는다) ─────────
#  packages/skills.txt 한 줄:  종류:이름 | git 주소 | 저장소 안 폴더(맨 위면 비움)
function SkillLinksFile { return (Join-Path $Pack 'packages/skills.txt') }
function ReadSkillLinks {
  $out = @()
  $f = SkillLinksFile
  if (-not (Test-Path -LiteralPath $f)) { return $out }
  foreach ($raw in (Get-Content -LiteralPath $f -Encoding UTF8)) {
    $line = ($raw -replace '(^|\s)#.*$', '').Trim()
    if (-not $line) { continue }
    $p = $line -split '\|'
    if ($p.Count -lt 2 -or $p[0].Trim() -notmatch '^([\w-]+):(.+)$') { continue }
    $kind = $Matches[1].ToLower(); $name = $Matches[2].Trim()
    $sub = ''; if ($p.Count -ge 3) { $sub = $p[2].Trim().Trim('/', '\') }
    $out += [pscustomobject]@{ Kind = $kind; Name = $name; Url = $p[1].Trim(); Sub = $sub }
  }
  return $out
}
function SkillLinkLine([string]$key, [string]$url, [string]$sub) {
  return ("{0,-36} | {1} | {2}" -f $key, $url, $sub).TrimEnd()
}
# 같은 항목의 줄은 지우고, $newLine 이 있으면 끝에 더한다
function SetSkillLink([string]$key, [string]$newLine) {
  $f = SkillLinksFile
  $keep = @()
  if (Test-Path -LiteralPath $f) {
    foreach ($raw in ((ReadText $f) -split "\r?\n")) {
      $body = ($raw -replace '(^|\s)#.*$', '').Trim()
      if ($body -and (($body -split '\|')[0].Trim().ToLower() -eq $key.ToLower())) { continue }
      $keep += $raw
    }
  } else {
    $keep += '# 남이 만든 스킬: 파일 대신 받아 온 주소만 적는다. 새 PC 에서는 이 주소에서 최신판을 받아 깐다.'
    $keep += '# 형식:  종류:이름 | git 주소 | 저장소 안 폴더(맨 위면 비움)'
    $keep += ''
  }
  $t = (($keep -join "`n").TrimEnd()) + "`n"
  if ($newLine) { $t += $newLine + "`n" }
  WriteText $f $t
}
# git 주소를 받아 그 안의 스킬 폴더 경로를 돌려준다. 한 번 받은 주소는 다시 받지 않는다.
$FetchCache = @{}
function FetchLink([string]$url, [string]$sub) {
  $ErrorActionPreference = 'Continue'
  if (-not (Has 'git')) { throw 'git 이 없습니다' }
  if (-not $FetchCache.ContainsKey($url)) {
    $tmp = Join-Path ([IO.Path]::GetTempPath()) ('my-setup-src-' + [guid]::NewGuid().ToString('N').Substring(0, 8))
    git clone -q --depth 1 $url $tmp 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $tmp)) { throw "받지 못했습니다: $url" }
    $FetchCache[$url] = $tmp
  }
  $dir = $FetchCache[$url]
  if ($sub) { $dir = Join-Path $dir $sub }
  if (-not (Test-Path -LiteralPath (Join-Path $dir 'SKILL.md'))) { throw "그 위치에 SKILL.md 가 없습니다: $url $sub" }
  return $dir
}
function ClearFetch {
  foreach ($d in @($FetchCache.Values)) { Remove-Item -LiteralPath $d -Recurse -Force -ErrorAction SilentlyContinue }
  $FetchCache.Clear()
}

# 스킬 폴더에서 출처 단서를 모은다 (읽기만 한다)
function SkillOrigin([string]$dir) {
  $ErrorActionPreference = 'Continue'
  $r = New-Object System.Collections.Generic.List[string]
  $item = Get-Item -LiteralPath $dir -Force
  $real = $item.FullName
  if ($item.LinkType) {
    $t = @($item.Target)[0]
    $r.Add("링크: 이 폴더는 $t 를 가리킨다")
    if ($t -and (Test-Path -LiteralPath $t)) { $real = (Get-Item -LiteralPath $t -Force).FullName }
  }
  if (Has 'git') {
    $top = (git -C $real rev-parse --show-toplevel 2>$null)
    if ($LASTEXITCODE -eq 0 -and $top) {
      $topN = ([string]$top).Replace('\', '/').TrimEnd('/')
      $realN = $real.Replace('\', '/').TrimEnd('/')
      $homeN = $HOME.Replace('\', '/').TrimEnd('/')
      if ($topN -ne $homeN) {
        $url = (git -C $real remote get-url origin 2>$null)
        $rel = ''
        if ($realN.Length -gt $topN.Length -and $realN.ToLower().StartsWith($topN.ToLower())) { $rel = $realN.Substring($topN.Length + 1) }
        $r.Add("git 저장소: $url | 저장소 안 폴더: $rel")
      }
    }
  }
  foreach ($lf in @(Get-ChildItem -LiteralPath $real -File -Force -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '^(LICEN[CS]E|COPYING)' })) {
    $first = (@((ReadText $lf.FullName) -split "\r?\n" | Where-Object { $_.Trim() } | Select-Object -First 3 | ForEach-Object { $_.Trim() }) -join ' / ') -replace '\s+', ' '
    $r.Add("라이선스 파일 $($lf.Name): $first")
  }
  $sk = Join-Path $real 'SKILL.md'
  if (Test-Path -LiteralPath $sk) {
    $lines = (ReadText $sk) -split "\r?\n"
    if ($lines.Count -gt 1 -and $lines[0].Trim() -eq '---') {
      for ($i = 1; $i -lt $lines.Count -and $lines[$i].Trim() -ne '---'; $i++) {
        if ($lines[$i] -match '^\s*(author|authors|license|repository|repo|homepage|source|url|origin|maintainer|creator|version)\s*:\s*(.+)$') { $r.Add("SKILL.md 머리말 $($Matches[1]): $($Matches[2].Trim())") }
      }
    }
  }
  $urls = @{}
  foreach ($f in @(Get-ChildItem -LiteralPath $real -File -Force -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '^(SKILL\.md|README.*|package\.json|.*\.json|.*\.ya?ml|LICEN[CS]E.*)$' -and $_.Length -lt 1MB })) {
    foreach ($m in [regex]::Matches((ReadText $f.FullName), 'https?://(github\.com|gitlab\.com|raw\.githubusercontent\.com|huggingface\.co|www\.npmjs\.com|clawhub\.ai|skills\.sh)/[^\s\)\]"''<>`,]+')) { $urls[$m.Value.TrimEnd('.', '/')] = $true }
  }
  foreach ($u in @($urls.Keys | Sort-Object | Select-Object -First 10)) { $r.Add("글 속 주소: $u") }
  # 스킬 설치 도구들이 남기는 기록 파일(lock 등)에서 이 이름을 찾는다
  $name = Split-Path $dir -Leaf
  foreach ($root in @((Join-Path $HOME '.agents'), (Join-Path $HOME '.claude'), (Join-Path $HOME '.codex'))) {
    if (-not (Test-Path -LiteralPath $root)) { continue }
    $cands = @(Get-ChildItem -LiteralPath $root -File -Force -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '(lock|install|manifest|registry|source)' -and $_.Length -lt 2MB })
    $cands += @(Get-ChildItem -LiteralPath $root -Directory -Force -ErrorAction SilentlyContinue | Where-Object { $_.Name -notmatch '^(sessions|projects|log|logs|tmp|cache|skills|plugins|file-history|shell-snapshots|todos)$' } |
               ForEach-Object { Get-ChildItem -LiteralPath $_.FullName -File -Force -ErrorAction SilentlyContinue } | Where-Object { $_.Name -match '(lock|install|manifest|registry|source)' -and $_.Length -lt 2MB })
    foreach ($f in $cands) {
      $t = ReadText $f.FullName
      $i = $t.IndexOf('"' + $name + '"')
      if ($i -lt 0) { continue }
      $snip = $t.Substring($i, [Math]::Min(400, $t.Length - $i)) -replace '\s+', ' '
      $r.Add("설치 기록 $(Short $f.FullName): $snip")
    }
  }
  return $r
}

# ── 비밀 정보 검사 (팩 폴더 전체) ─────────────────────────────
function ScanSecrets {
  $patterns = @(
    @('메일 주소', $EmailRx),
    @('API 키', '(sk-[A-Za-z0-9_-]{16,}|sk_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,})'),
    @('GitHub 토큰', '(ghp_|gho_|ghs_|github_pat_)[A-Za-z0-9_]{16,}'),
    @('Slack 토큰', 'xox[abprs]-[A-Za-z0-9-]{10,}'),
    @('개인 키', '-----BEGIN [A-Z ]*PRIVATE KEY-----'),
    @('비밀 값', '(?i)(api[_-]?key|secret|password|passwd|token|bearer)["''\s]*[:=]\s*["'']?[A-Za-z0-9_\-\.]{16,}'),
    @('PC 사용자 경로', '(?i)[A-Z]:[\\/]+Users[\\/]+[^\\/\s"'']+')
  )
  $hits = @()
  $base = (Get-Item -LiteralPath $Pack).FullName.TrimEnd('\', '/')
  foreach ($f in (TreeFiles $Pack)) {
    $rel = $f.FullName.Substring($base.Length + 1).Replace('\', '/')
    # 팩 자신의 도구 파일은 검사 대상이 아니다(검사용 글자가 들어 있다)
    if ($rel -match '^(sync\.ps1|install\.(ps1|sh)|bootstrap\.ps1|README\.md|lib/|skill/my-setup/)') { continue }
    if (-not (IsTextFile $f.FullName)) { continue }
    $lines = (ReadText $f.FullName) -split "\r?\n"
    for ($i = 0; $i -lt $lines.Count; $i++) {
      foreach ($p in $patterns) {
        if ($lines[$i] -match $p[1]) {
          $v = $Matches[0]
          if ($p[0] -eq '메일 주소' -and (MaskEmails $v) -ceq $v) { continue }  # 가리지 않기로 한 주소(예시·noreply)
          $hits += ('{0}:{1}  [{2}]  {3}' -f $rel, ($i + 1), $p[0], $v)
        }
      }
    }
  }
  return $hits
}
