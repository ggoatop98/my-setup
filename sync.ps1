# ─────────────────────────────────────────────────────────────
#  my-setup 양방향 비교·맞추기 (이 PC ↔ 팩)
#
#  비교만 (아무것도 바꾸지 않음):
#    powershell -NoProfile -ExecutionPolicy Bypass -File sync.ps1          (같은 것은 개수만)
#    ... sync.ps1 -All                                                      (같은 것도 모두)
#  고른 것만 옮기기 (항목 이름은 비교 결과의 왼쪽 칸 그대로, 쉼표로 여러 개):
#    ... sync.ps1 -ToPC   "winget:Gyan.FFmpeg,claude-skill:foo"    팩 → 이 PC (설치·덮어쓰기, 덮어쓰기 전 백업)
#    ... sync.ps1 -ToPack "pip:requests,mcp:earshot"               이 PC → 팩 폴더 (아직 GitHub 에는 안 올림)
#    ... sync.ps1 -Ignore "winget:Some.Game"                       팩에 넣지 않기로 함 (다음부터 묻지 않음)
#    ... sync.ps1 -RemoveFromPack "codex-skill:old"                팩에서 뺌 (이 PC 에서는 지우지 않음)
#  남이 만든 스킬 (파일 대신 받아 온 주소만 팩에 적기):
#    ... sync.ps1 -Origin "codex-skill:foo"                        출처 단서 찾기 (읽기만)
#    ... sync.ps1 -CheckLink "codex-skill:foo|https://github.com/a/b|skills/foo"   그 주소의 스킬이 이 PC 것과 같은지 확인 (읽기만)
#    ... sync.ps1 -ToPackLink "codex-skill:foo|https://github.com/a/b|skills/foo"  주소를 packages/skills.txt 에 적기
#    주소로 적힌 스킬은 -ToPC 로 원래 주소에서 최신판을 다시 받을 수 있다.
#  올리기:
#    ... sync.ps1 -Push        비밀 정보 검사 → 통과하면 GitHub 에 올림. 걸리면 올리지 않고 멈춤(종료 코드 2)
#
#  이 PC 에서 무언가를 지우는 일은 하지 않는다. 팩에서 빼는 것은 -RemoveFromPack 으로 고른 것만.
#  팩은 공개 저장소다. -ToPack 은 홈 경로·메일 주소를 가려서 넣지만, 올리기 전에 무엇이 올라가는지 꼭 확인한다.
# ─────────────────────────────────────────────────────────────
param([string[]]$ToPC, [string[]]$ToPack, [string[]]$Ignore, [string[]]$RemoveFromPack,
      [string[]]$Origin, [string[]]$CheckLink, [string[]]$ToPackLink, [switch]$Push, [switch]$All)

$ErrorActionPreference = 'Stop'
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch { }
$Pack = $PSScriptRoot
$Backup = Join-Path $HOME (Join-Path '.my-setup-backup' (Get-Date -Format 'yyyyMMdd-HHmmss'))
. (Join-Path $Pack 'lib/common.ps1')

function Ok([string]$m)   { Write-Host "  [v] $m" -ForegroundColor Green }
function Warn([string]$m) { Write-Host "  [!] $m" -ForegroundColor Yellow }
function Bad([string]$m)  { Write-Host "  [x] $m" -ForegroundColor Red }
function Head([string]$m) { Write-Host ''; Write-Host "== $m" -ForegroundColor Cyan }

$ClaudeDir = Join-Path $HOME '.claude'
$CodexDir = Join-Path $HOME '.codex'
$SkillSets = @(
  @{ Kind = 'claude-skill'; Pack = 'claude/skills'; PC = (Join-Path $ClaudeDir 'skills') },
  @{ Kind = 'codex-skill';  Pack = 'codex/skills';  PC = (Join-Path $CodexDir 'skills') },
  @{ Kind = 'agents-skill'; Pack = 'agents/skills'; PC = (Join-Path $HOME '.agents/skills') }
)
$Files = @{
  'claude.md'     = @{ Pack = 'claude/CLAUDE.md';     PC = (Join-Path $ClaudeDir 'CLAUDE.md');     Show = 'CLAUDE.md' }
  'settings.json' = @{ Pack = 'claude/settings.json'; PC = (Join-Path $ClaudeDir 'settings.json'); Show = 'settings.json' }
  'agents.md'     = @{ Pack = 'codex/AGENTS.md';      PC = (Join-Path $CodexDir 'AGENTS.md');      Show = 'AGENTS.md' }
  'config.toml'   = @{ Pack = 'codex/config.toml';    PC = (Join-Path $CodexDir 'config.toml');    Show = 'config.toml' }
}
$Label = @{
  'winget' = '프로그램'; 'pip' = 'Python 패키지'; 'npm' = 'Node 패키지'; 'uv' = 'uv 도구'
  'claude-skill' = 'Claude 스킬'; 'codex-skill' = 'Codex 스킬'; 'agents-skill' = '공용 스킬'; 'self' = '팩 관리 스킬'
  'mcp' = 'MCP 서버'; 'plugin' = 'Claude 플러그인'; 'file' = '설정 파일'
}
$PackMcpPath = Join-Path $Pack 'claude/mcp-servers.json'
$PackSettingsPath = Join-Path $Pack 'claude/settings.json'
$PcSettingsPath = Join-Path $ClaudeDir 'settings.json'
$ClaudeJsonPath = Join-Path $HOME '.claude.json'

# ── 비교 ──────────────────────────────────────────────────────
#  상태: same(같음) · pack(팩에만) · pc(PC에만) · diff(내용 다름)
$Items = New-Object System.Collections.Generic.List[object]
$IgnoredCount = 0
$Notes = New-Object System.Collections.Generic.List[string]
$Ign = ReadIgnore

function AddItem([string]$kind, [string]$name, [string]$status, [string]$note, $extra) {
  $key = "${kind}:$name"
  if ($status -eq 'pc' -and $Ign.ContainsKey(($kind + ':' + (NormName $kind $name)))) { $script:IgnoredCount++; return }
  $Items.Add([pscustomobject]@{ Key = $key; Kind = $kind; Name = $name; Status = $status; Note = $note; Extra = $extra })
}

function ComparePrograms {
  foreach ($kind in $ProgramKinds) {
    if ($kind -eq 'winget' -and -not $OnWindows) { $Notes.Add('winget 프로그램은 Windows 에서만 비교합니다'); continue }
    $inst = InstalledPrograms $kind
    if ($null -eq $inst) { $Notes.Add("$kind 가 이 PC 에 없어 $($Label[$kind]) 는 모두 '팩에만'으로 나옵니다"); $inst = @{} }
    $top = $inst
    if ($kind -eq 'pip' -or $kind -eq 'winget') { $t = InstalledPrograms $kind -TopOnly; if ($null -ne $t) { $top = $t } }
    $packNames = @{}
    foreach ($e in (ReadProgramList $kind)) {
      if ($e.WinOnly -and -not $OnWindows) { continue }
      $n = NormName $kind $e.Name
      $packNames[$n] = $true
      if ($inst.ContainsKey($n)) { AddItem $kind $e.Name 'same' ([string]$inst[$n]) $e }
      elseif ($e.Cmd -and (FindCmd $e.Cmd)) { AddItem $kind $e.Name 'same' ('다른 방법으로 깔림: ' + (FindCmd $e.Cmd)) $e }
      else { AddItem $kind $e.Name 'pack' '' $e }
    }
    foreach ($n in ($top.Keys | Sort-Object)) {
      if ($packNames.ContainsKey($n)) { continue }
      $show = $n; $ver = [string]$top[$n]
      if ($kind -eq 'winget') { $show = $top[$n]; $ver = '' }
      AddItem $kind $show 'pc' $ver $null
    }
  }
}

function CompareSkills {
  $links = @{}
  foreach ($l in (ReadSkillLinks)) { $links["$($l.Kind):$($l.Name.ToLower())"] = $l }
  foreach ($set in $SkillSets) {
    $packDir = Join-Path $Pack $set.Pack
    $names = @{}
    foreach ($l in $links.Values) { if ($l.Kind -eq $set.Kind) { $names[$l.Name] = $true } }
    foreach ($d in @(Get-ChildItem -LiteralPath $packDir -Directory -Force -ErrorAction SilentlyContinue)) { $names[$d.Name] = $true }
    foreach ($d in @(Get-ChildItem -LiteralPath $set.PC -Directory -Force -ErrorAction SilentlyContinue)) { $names[$d.Name] = $true }
    foreach ($n in ($names.Keys | Sort-Object)) {
      if ($AlwaysSkipSkills -contains $n) { continue }
      $p = Join-Path $packDir $n; $c = Join-Path $set.PC $n
      $inPack = Test-Path -LiteralPath $p; $inPC = Test-Path -LiteralPath $c
      $lk = $links["$($set.Kind):$($n.ToLower())"]
      if ($lk) {
        # 남이 만든 스킬: 팩에는 주소만 있다. 원본과의 비교는 -CheckLink 로 따로 한다(매번 인터넷에서 받지 않으려고)
        $ex = @{ PackDir = $p; PCDir = $c; Link = $lk }
        $where = $lk.Url + $(if ($lk.Sub) { ' · ' + $lk.Sub } else { '' })
        if ($inPC) { AddItem $set.Kind $n 'same' "외부 스킬 · $where" $ex } else { AddItem $set.Kind $n 'pack' "외부 스킬 · 원래 주소에서 받음 · $where" $ex }
        continue
      }
      $ex = @{ PackDir = $p; PCDir = $c }
      if ($inPack -and $inPC) {
        $k = DiffCount (DirSigMap $p) (DirSigMap $c)
        if ($k -eq 0) { AddItem $set.Kind $n 'same' '' $ex } else { AddItem $set.Kind $n 'diff' "파일 $k 개 다름" $ex }
      } elseif ($inPack) { AddItem $set.Kind $n 'pack' '' $ex }
      else { AddItem $set.Kind $n 'pc' '' $ex }
    }
  }
  # 팩 관리 스킬(my-setup): 팩의 skill/ 이 원본이라 팩 → PC 방향만 있다
  $src = Join-Path $Pack 'skill/my-setup'
  if (Test-Path -LiteralPath $src) {
    $want = DirSigMap $src
    $bad = @()
    foreach ($d in @($ClaudeDir, $CodexDir)) {
      $c = Join-Path $d 'skills/my-setup'
      if (-not (Test-Path -LiteralPath $c) -or (DiffCount $want (DirSigMap $c)) -gt 0) { $bad += (Short $c) }
    }
    if ($bad.Count -eq 0) { AddItem 'self' 'my-setup' 'same' '' $null }
    else { AddItem 'self' 'my-setup' 'diff' ('최신이 아님: ' + ($bad -join ', ')) $null }
  }
}

function PcMcp {
  $r = [ordered]@{}
  $all = ReadJson $ClaudeJsonPath
  if ($all -and $all.PSObject.Properties['mcpServers']) {
    foreach ($p in (Props $all.mcpServers)) {
      if (HasDropWord ($p.Name + (ToJsonC $p.Value))) { continue }
      $r[$p.Name] = $p.Value
    }
  }
  return $r
}
function PackMcp {
  $r = [ordered]@{}
  $o = ReadJson $PackMcpPath
  foreach ($p in (Props $o)) { $r[$p.Name] = $p.Value }
  return $r
}
function CompareMcp {
  $pc = PcMcp; $pk = PackMcp
  $names = @{}; foreach ($k in $pc.Keys) { $names[$k] = $true }; foreach ($k in $pk.Keys) { $names[$k] = $true }
  foreach ($n in ($names.Keys | Sort-Object)) {
    if ($pc.Contains($n) -and $pk.Contains($n)) {
      if ((TextSig (ToJsonC $pc[$n])) -eq (TextSig (ToJsonC $pk[$n]))) { AddItem 'mcp' $n 'same' '' $null } else { AddItem 'mcp' $n 'diff' '' $null }
    } elseif ($pk.Contains($n)) { AddItem 'mcp' $n 'pack' '' $null }
    else { AddItem 'mcp' $n 'pc' '' $null }
  }
}

function ComparePlugins {
  $pc = ReadJson $PcSettingsPath; $pk = ReadJson $PackSettingsPath
  $a = @{}; $b = @{}
  if ($pc -and $pc.PSObject.Properties['enabledPlugins']) { foreach ($p in (Props $pc.enabledPlugins)) { if (-not (HasDropWord $p.Name)) { $a[$p.Name] = $p.Value } } }
  if ($pk -and $pk.PSObject.Properties['enabledPlugins']) { foreach ($p in (Props $pk.enabledPlugins)) { $b[$p.Name] = $p.Value } }
  $names = @{}; foreach ($k in $a.Keys) { $names[$k] = $true }; foreach ($k in $b.Keys) { $names[$k] = $true }
  foreach ($n in ($names.Keys | Sort-Object)) {
    if ($a.ContainsKey($n) -and $b.ContainsKey($n)) {
      if ([string]$a[$n] -eq [string]$b[$n]) { AddItem 'plugin' $n 'same' '' $null }
      else { AddItem 'plugin' $n 'diff' ("PC 켜짐=$($a[$n]) · 팩 켜짐=$($b[$n])") $null }
    } elseif ($b.ContainsKey($n)) { AddItem 'plugin' $n 'pack' '' $null }
    else { AddItem 'plugin' $n 'pc' '' $null }
  }
}

# 설정 파일을 비교할 수 있는 "팩 모양" 글로 바꾼다. 없으면 $null.
function FileShape([string]$id, [string]$side) {
  $f = $Files[$id]
  if ($side -eq 'pack') { $p = Join-Path $Pack $f.Pack } else { $p = $f.PC }
  if (-not (Test-Path -LiteralPath $p)) { return $null }
  switch ($id) {
    'settings.json' { return (ToJsonC (SettingsBody (ReadJson $p))) }
    'config.toml' { if ($side -eq 'pc') { return (CodexFilter (ReadText $p)) } return (ReadText $p) }
    default { return (ReadText $p) }
  }
}
function CompareFiles {
  foreach ($id in @('claude.md', 'settings.json', 'agents.md', 'config.toml')) {
    $a = FileShape $id 'pack'; $b = FileShape $id 'pc'
    $name = $Files[$id].Show
    if ($null -ne $a -and $null -ne $b) {
      if ((TextSig $a) -eq (TextSig $b)) { AddItem 'file' $name 'same' '' $null } else { AddItem 'file' $name 'diff' '' $null }
    } elseif ($null -ne $a) { AddItem 'file' $name 'pack' '' $null }
    elseif ($null -ne $b) { AddItem 'file' $name 'pc' '' $null }
  }
}

function RunCompare {
  $Items.Clear(); $script:IgnoredCount = 0; $Notes.Clear()
  ComparePrograms; CompareSkills; CompareMcp; ComparePlugins; CompareFiles
}

function ShowTable {
  $groups = @(
    @('pack', '팩에만 있음 (이 PC 에 없음 → -ToPC 로 설치)'),
    @('pc',   'PC 에만 있음 (팩에 없음 → -ToPack 으로 올리기, -Ignore 로 다시 묻지 않기)'),
    @('diff', '둘 다 있지만 내용이 다름 (-ToPC 는 팩 것으로, -ToPack 은 PC 것으로 맞춤)')
  )
  if ($All) { $groups += , @('same', '같음') }
  foreach ($g in $groups) {
    $list = @($Items | Where-Object { $_.Status -eq $g[0] })
    Head ("{0}  {1} 개" -f $g[1], $list.Count)
    foreach ($it in $list) { Write-Host ("  {0,-48} {1}  {2}" -f $it.Key, $Label[$it.Kind], $it.Note) }
  }
  $c = @{}; foreach ($s in @('same', 'pack', 'pc', 'diff')) { $c[$s] = @($Items | Where-Object { $_.Status -eq $s }).Count }
  Write-Host ''
  foreach ($n in $Notes) { Write-Host "  (참고) $n" -ForegroundColor DarkGray }
  Write-Host ("SUMMARY 같음={0} 팩에만={1} PC에만={2} 다름={3} 넣지않기로함={4}" -f $c['same'], $c['pack'], $c['pc'], $c['diff'], $script:IgnoredCount)
}

# ── 옮기기 ────────────────────────────────────────────────────
function SplitKeys([string[]]$arr) {
  $r = @(); foreach ($a in $arr) { foreach ($x in ($a -split ',')) { if ($x.Trim()) { $r += $x.Trim() } } }
  return $r
}
function FindItem([string]$key) {
  $i = $key.IndexOf(':')
  if ($i -lt 1) { return $null }
  $kind = $key.Substring(0, $i).ToLower(); $name = $key.Substring($i + 1)
  foreach ($it in $Items) { if ($it.Kind -eq $kind -and ((NormName $kind $it.Name) -eq (NormName $kind $name))) { return $it } }
  return $null
}
$script:Fails = 0
$script:PackChanged = $false

function SaveProgramLine([string]$kind, [string]$line) {
  $f = ListFile $kind
  $t = ''; if (Test-Path -LiteralPath $f) { $t = (ReadText $f).TrimEnd() + "`n" }
  WriteText $f ($t + $line + "`n")
}
function DropProgramLine([string]$kind, [string]$name) {
  $f = ListFile $kind
  $keep = @()
  foreach ($raw in ((ReadText $f) -split "\r?\n")) {
    $body = ($raw -replace '(^|\s)#.*$', '').Trim()
    if ($body) {
      if ($kind -eq 'uv') { $n = ($body -split '\|')[0].Trim() } else { $n = ($body -split '\s+')[0] }
      if ((NormName $kind $n) -eq (NormName $kind $name)) { continue }
    }
    $keep += $raw
  }
  WriteText $f ((($keep -join "`n").TrimEnd()) + "`n")
}

function DoToPC($it) {
  switch ($it.Kind) {
    { $ProgramKinds -contains $_ } {
      if ($it.Kind -eq 'winget' -and -not (Has 'winget')) { Bad "$($it.Key) winget 이 없습니다"; $script:Fails++; return }
      if ($it.Kind -eq 'pip' -and -not (FindPython)) { Bad "$($it.Key) Python 이 없습니다"; $script:Fails++; return }
      if (($it.Kind -eq 'npm' -or $it.Kind -eq 'uv') -and -not (Has $it.Kind)) { Bad "$($it.Key) $($it.Kind) 가 없습니다"; $script:Fails++; return }
      if (InstallProgram $it.Kind $it.Extra) { Ok "$($it.Key) 설치" } else { Bad "$($it.Key) 설치 실패"; $script:Fails++ }
    }
    { $_ -like '*-skill' } {
      $src = $it.Extra.PackDir
      if ($it.Extra.Link) { $src = FetchLink $it.Extra.Link.Url $it.Extra.Link.Sub }
      BackupThen $it.Extra.PCDir
      CopyTree $src $it.Extra.PCDir 'toPC'
      if ($it.Extra.Link) { Ok "$($it.Key) → $(Short $it.Extra.PCDir) (원래 주소의 최신판)" } else { Ok "$($it.Key) → $(Short $it.Extra.PCDir)" }
    }
    'self' {
      foreach ($d in @($ClaudeDir, $CodexDir)) {
        $c = Join-Path $d 'skills/my-setup'
        BackupThen $c; CopyTree (Join-Path $Pack 'skill/my-setup') $c 'toPC'
        Ok "$($it.Key) → $(Short $c)"
      }
    }
    'mcp' {
      $want = (ExpandHome (ToJsonC (PackMcp)[$it.Name])) | ConvertFrom-Json
      $cfg = ReadJson $ClaudeJsonPath
      if (-not $cfg) { $cfg = New-Object psobject }
      if (-not $cfg.PSObject.Properties['mcpServers']) { SetProp $cfg 'mcpServers' (New-Object psobject) }
      SetProp $cfg.mcpServers $it.Name $want
      BackupThen $ClaudeJsonPath
      WriteText $ClaudeJsonPath (ToJson $cfg)
      Ok "$($it.Key) → ~/.claude.json"
    }
    'plugin' {
      $pk = ReadJson $PackSettingsPath
      $pc = ReadJson $PcSettingsPath; if (-not $pc) { $pc = New-Object psobject }
      if (-not $pc.PSObject.Properties['enabledPlugins']) { SetProp $pc 'enabledPlugins' (New-Object psobject) }
      SetProp $pc.enabledPlugins $it.Name $pk.enabledPlugins.($it.Name)
      $market = ($it.Name -split '@')[-1]
      if ($pk.PSObject.Properties['extraKnownMarketplaces'] -and $pk.extraKnownMarketplaces.PSObject.Properties[$market]) {
        if (-not $pc.PSObject.Properties['extraKnownMarketplaces']) { SetProp $pc 'extraKnownMarketplaces' (New-Object psobject) }
        if (-not $pc.extraKnownMarketplaces.PSObject.Properties[$market]) {
          SetProp $pc.extraKnownMarketplaces $market ((ExpandHome (ToJsonC $pk.extraKnownMarketplaces.$market)) | ConvertFrom-Json)
        }
      }
      BackupThen $PcSettingsPath
      WriteText $PcSettingsPath (ToJson $pc)
      Ok "$($it.Key) → ~/.claude/settings.json (Claude 앱을 껐다 켜면 설치됩니다)"
    }
    'file' {
      $id = $it.Name.ToLower(); $f = $Files[$id]; $src = Join-Path $Pack $f.Pack
      BackupThen $f.PC
      switch ($id) {
        'settings.json' {
          $body = (ExpandHome (ToJsonC (SettingsBody (ReadJson $src)))) | ConvertFrom-Json
          WriteText $f.PC (ToJson (SettingsJoin $body (ReadJson $f.PC)))
        }
        'config.toml' {
          $pcText = $null; if (Test-Path -LiteralPath $f.PC) { $pcText = ReadText $f.PC }
          WriteText $f.PC (CodexMerge (ReadText $src) $pcText)
          if ($script:codexLost -gt 0) { Warn "config.toml 안쪽 표의 비밀 값 줄 $($script:codexLost) 개는 팩에 없어 빠졌습니다. 백업에서 다시 넣으세요: $(Short $Backup)" }
        }
        default { WriteText $f.PC (ExpandHome (ReadText $src)) }
      }
      Ok "$($it.Key) → $(Short $f.PC)"
    }
  }
}

function DoToPack($it) {
  switch ($it.Kind) {
    { $ProgramKinds -contains $_ } {
      $line = $it.Name
      if ($it.Kind -eq 'uv') {
        $line = "{0,-8}|      | {0}" -f $it.Name
        Warn "$($it.Key): git 주소나 Python 버전이 필요한 도구면 packages/uv.txt 의 줄을 고쳐야 합니다"
      }
      SaveProgramLine $it.Kind $line
      Ok "$($it.Key) → packages/$($it.Kind).txt"
    }
    { $_ -like '*-skill' } {
      CopyTree $it.Extra.PCDir $it.Extra.PackDir 'toPack'
      Ok "$($it.Key) → $($it.Extra.PackDir.Substring($Pack.Length).TrimStart('\','/'))"
    }
    'mcp' {
      $pk = ReadJson $PackMcpPath; if (-not $pk) { $pk = New-Object psobject }
      SetProp $pk $it.Name ((Normalize (ToJsonC (PcMcp)[$it.Name])) | ConvertFrom-Json)
      WriteText $PackMcpPath (Normalize (ToJson $pk))
      Ok "$($it.Key) → claude/mcp-servers.json"
    }
    'plugin' {
      $pc = ReadJson $PcSettingsPath
      $pk = ReadJson $PackSettingsPath; if (-not $pk) { $pk = New-Object psobject }
      if (-not $pk.PSObject.Properties['enabledPlugins']) { SetProp $pk 'enabledPlugins' (New-Object psobject) }
      SetProp $pk.enabledPlugins $it.Name $pc.enabledPlugins.($it.Name)
      $market = ($it.Name -split '@')[-1]
      if ($pc.PSObject.Properties['extraKnownMarketplaces'] -and $pc.extraKnownMarketplaces.PSObject.Properties[$market] -and -not (HasDropWord $market)) {
        if (-not $pk.PSObject.Properties['extraKnownMarketplaces']) { SetProp $pk 'extraKnownMarketplaces' (New-Object psobject) }
        SetProp $pk.extraKnownMarketplaces $market ((Normalize (ToJsonC $pc.extraKnownMarketplaces.$market)) | ConvertFrom-Json)
      }
      WriteText $PackSettingsPath (Normalize (ToJson $pk))
      Ok "$($it.Key) → claude/settings.json"
    }
    'file' {
      $id = $it.Name.ToLower(); $f = $Files[$id]; $dst = Join-Path $Pack $f.Pack
      switch ($id) {
        'settings.json' {
          $body = (Normalize (ToJsonC (SettingsBody (ReadJson $f.PC)))) | ConvertFrom-Json
          WriteText $dst (Normalize (ToJson (SettingsJoin $body (ReadJson $dst))))
        }
        'config.toml' { WriteText $dst (CodexFilter (ReadText $f.PC)) }
        default { WriteText $dst (Normalize (ReadText $f.PC)) }
      }
      Ok "$($it.Key) → $($f.Pack)"
    }
  }
  $script:PackChanged = $true
}

function DoRemoveFromPack($it) {
  switch ($it.Kind) {
    { $ProgramKinds -contains $_ } { DropProgramLine $it.Kind $it.Name; Ok "$($it.Key) 를 packages/$($it.Kind).txt 에서 뺌" }
    { $_ -like '*-skill' } {
      if ($it.Extra.Link) { SetSkillLink $it.Key $null; Ok "$($it.Key) 주소를 packages/skills.txt 에서 뺌" }
      else { Remove-Item -LiteralPath $it.Extra.PackDir -Recurse -Force; Ok "$($it.Key) 를 팩에서 뺌" }
    }
    'mcp' {
      $pk = ReadJson $PackMcpPath; $pk.PSObject.Properties.Remove($it.Name)
      WriteText $PackMcpPath (ToJson $pk); Ok "$($it.Key) 를 팩에서 뺌"
    }
    'plugin' {
      $pk = ReadJson $PackSettingsPath; $pk.enabledPlugins.PSObject.Properties.Remove($it.Name)
      WriteText $PackSettingsPath (ToJson $pk); Ok "$($it.Key) 를 팩에서 뺌"
    }
    'file' { Remove-Item -LiteralPath (Join-Path $Pack $Files[$it.Name.ToLower()].Pack) -Force; Ok "$($it.Key) 를 팩에서 뺌" }
  }
  $script:PackChanged = $true
}

function DoIgnore($it) {
  $f = Join-Path $Pack 'packages/ignore.txt'
  $t = ''; if (Test-Path -LiteralPath $f) { $t = (ReadText $f).TrimEnd() + "`n" }
  WriteText $f ($t + ("{0,-32} # 넣지 않기로 함 ({1})" -f $it.Key, (Get-Date -Format 'yyyy-MM-dd')) + "`n")
  Ok "$($it.Key) 를 packages/ignore.txt 에 적음 (다음부터 묻지 않음)"
  $script:PackChanged = $true
}

# 어떤 상태에서 어떤 일을 할 수 있는지
$Allowed = @{
  'ToPC'           = @('pack', 'diff')
  'ToPack'         = @('pc', 'diff')
  'RemoveFromPack' = @('pack', 'same', 'diff')
  'Ignore'         = @('pc')
}
$Why = @{
  'ToPC'           = '이미 같거나 PC 에만 있는 것입니다 (이 PC 에서 지우는 일은 하지 않습니다)'
  'ToPack'         = '이미 같거나 팩에만 있는 것입니다'
  'RemoveFromPack' = '팩에 없는 것입니다'
  'Ignore'         = 'PC 에만 있는 것만 "넣지 않기"로 적을 수 있습니다'
}

function RunActions {
  $jobs = @(
    @('ToPC', (SplitKeys $ToPC)), @('ToPack', (SplitKeys $ToPack)),
    @('RemoveFromPack', (SplitKeys $RemoveFromPack)), @('Ignore', (SplitKeys $Ignore))
  )
  foreach ($j in $jobs) {
    $act = $j[0]; $keys = @($j[1])
    if ($keys.Count -eq 0) { continue }
    Head $act
    foreach ($k in $keys) {
      $it = FindItem $k
      if (-not $it) { Bad "$k : 비교 결과에 없는 이름입니다 (넣지 않기로 한 것이면 ignore.txt 에서 먼저 지웁니다)"; $script:Fails++; continue }
      $linked = ($it.Extra -is [hashtable]) -and $it.Extra.Link
      $okNow = ($Allowed[$act] -contains $it.Status) -or ($act -eq 'ToPC' -and $linked)
      if ($linked -and $act -eq 'ToPack') { Warn "$($it.Key) : 주소로 적힌 외부 스킬입니다. 파일로 올리려면 먼저 -RemoveFromPack 으로 주소를 뺍니다"; continue }
      if (-not $okNow) { Warn "$($it.Key) : 건너뜀. $($Why[$act])"; continue }
      if ($it.Kind -eq 'self' -and $act -ne 'ToPC') { Warn "$($it.Key) : 팩 관리 스킬은 팩의 skill/ 폴더가 원본이라 -ToPC 만 됩니다"; continue }
      try {
        switch ($act) {
          'ToPC' { DoToPC $it }
          'ToPack' { DoToPack $it }
          'RemoveFromPack' { DoRemoveFromPack $it }
          'Ignore' { DoIgnore $it }
        }
      } catch { Bad "$($it.Key) : $($_.Exception.Message)"; $script:Fails++ }
    }
  }
}

# ── 외부 스킬: 출처 찾기 · 주소 확인 · 주소 적기 ──────────────
function SkillItem([string]$key) {
  $it = FindItem $key
  if (-not $it -or $it.Kind -notlike '*-skill') { Bad "$key : 비교 결과에 있는 스킬 이름이 아닙니다"; $script:Fails++; return $null }
  return $it
}
function RunOrigin {
  foreach ($k in (SplitKeys $Origin)) {
    $it = SkillItem $k; if (-not $it) { continue }
    Head "출처 단서 · $($it.Key)"
    if (-not (Test-Path -LiteralPath $it.Extra.PCDir)) { Warn '이 PC 에 없습니다'; continue }
    $clues = @(SkillOrigin $it.Extra.PCDir)
    if ($clues.Count -eq 0) { Write-Host '  단서 없음 (폴더 안에 주소·작성자·라이선스·설치 기록이 없습니다)' }
    foreach ($c in $clues) { Write-Host "  - $c" }
  }
}
# spec: 종류:이름|git주소|저장소 안 폴더
function RunLink([string[]]$specs, [bool]$write) {
  foreach ($spec in (SplitKeys $specs)) {
    $p = $spec -split '\|'
    if ($p.Count -lt 2) { Bad "$spec : '종류:이름|git주소|폴더' 모양으로 씁니다"; $script:Fails++; continue }
    $it = SkillItem $p[0].Trim(); if (-not $it) { continue }
    $url = $p[1].Trim(); $sub = ''; if ($p.Count -ge 3) { $sub = $p[2].Trim().Trim('/', '\') }
    Head "원래 주소 확인 · $($it.Key)"
    try { $src = FetchLink $url $sub } catch { Bad $_.Exception.Message; $script:Fails++; continue }
    Write-Host "  주소: $url  폴더: $(if ($sub) { $sub } else { '(맨 위)' })"
    if (Test-Path -LiteralPath $it.Extra.PCDir) {
      $k = DiffCount (DirSigMap $src) (DirSigMap $it.Extra.PCDir)
      if ($k -eq 0) { Ok '이 PC 의 스킬과 원본이 같습니다' }
      else { Warn "이 PC 의 스킬과 원본이 파일 $k 개 다릅니다 (이 PC 에서 고쳤거나, 원본이 그 뒤에 바뀌었습니다)" }
    }
    if ($write) {
      SetSkillLink $it.Key (SkillLinkLine $it.Key $url $sub)
      Ok "$($it.Key) 주소를 packages/skills.txt 에 적음 (새 PC 에서는 이 주소에서 최신판을 받습니다)"
      if (Test-Path -LiteralPath $it.Extra.PackDir) { Remove-Item -LiteralPath $it.Extra.PackDir -Recurse -Force; Ok "팩에 있던 파일 사본은 뺌 ($($it.Extra.PackDir.Substring($Pack.Length).TrimStart('\','/')))" }
      $script:PackChanged = $true
    }
  }
}

function ShowSecretHits($hits) {
  Warn "비밀 정보로 보이는 것이 $($hits.Count) 곳 있습니다."
  foreach ($h in $hits) { Write-Host "      $h" }
  Write-Host '  팩 폴더의 그 파일에서 해당 부분만 지우거나 자리 표시로 바꾼 뒤 다시 -Push 합니다. (원본은 그대로 둡니다)'
}

function DoPush {
  Head '비밀 정보 검사'
  $hits = @(ScanSecrets)
  if ($hits.Count -gt 0) { ShowSecretHits $hits; Write-Host '  올리지 않고 멈춥니다.'; exit 2 }
  Ok '없음'
  Head 'GitHub 에 올리기 (공개 저장소)'
  git -C $Pack add -A
  git -C $Pack diff --cached --quiet
  if ($LASTEXITCODE -eq 0) { Ok '올릴 것이 없습니다'; return }
  $who = @()
  if (-not (git -C $Pack config user.email)) {
    $login = $null
    if (Has 'gh') { $login = (gh api user --jq .login 2>$null) }
    if (-not $login) { $login = 'my-setup' }
    $who = @('-c', "user.name=$login", '-c', "user.email=$login@users.noreply.github.com")
  }
  git -C $Pack @who commit -q -m ('작업 환경 팩 갱신 · ' + (Get-Date -Format 'yyyy-MM-dd HH:mm'))
  git -C $Pack pull --rebase -q
  if ($LASTEXITCODE -ne 0) { Bad '다른 PC 에서 올린 것과 겹쳐 합치지 못했습니다. git -C <팩폴더> rebase --abort 후 상황을 확인하세요.'; exit 3 }
  git -C $Pack push -q
  if ($LASTEXITCODE -eq 0) { Ok '올렸습니다' } else { Bad 'push 에 실패했습니다. GitHub 로그인(gh auth login)을 확인하세요.'; exit 3 }
}

# ── 실행 ──────────────────────────────────────────────────────
$acting = (@(SplitKeys $ToPC).Count + @(SplitKeys $ToPack).Count + @(SplitKeys $Ignore).Count + @(SplitKeys $RemoveFromPack).Count + @(SplitKeys $ToPackLink).Count) -gt 0
$looking = (@(SplitKeys $Origin).Count + @(SplitKeys $CheckLink).Count) -gt 0
RefreshPath
Write-Host ''
Write-Host "내 작업 환경 팩 · 이 PC ↔ 팩 비교  (팩: $(Short $Pack))" -ForegroundColor Cyan
RunCompare

if ($looking) {
  RunOrigin
  RunLink $CheckLink $false
}
if ($acting) {
  RunActions
  RunLink $ToPackLink $true
  if ($script:PackChanged) {
    $hits = @(ScanSecrets)
    if ($hits.Count -gt 0) { Head '비밀 정보 검사'; ShowSecretHits $hits }
    Head '팩 폴더에서 바뀐 것 (아직 GitHub 에 올리지 않음)'
    git -C $Pack status --short
  }
  if ($script:Fails -gt 0) { Write-Host ''; Bad "실패 $($script:Fails) 개" }
  if ((SplitKeys $ToPC).Count -gt 0) { Write-Host "  덮어쓴 것의 백업: $(Short $Backup)" }
}
if ($Push) { DoPush }
if (-not $acting -and -not $Push -and -not $looking) { ShowTable }
ClearFetch
exit $script:Fails
