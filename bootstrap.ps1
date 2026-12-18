# ─────────────────────────────────────────────────────────────
#  새 Windows PC 에서 한 줄로 팩 받기 + 설치 (GitHub 로그인 필요 없음)
#    PowerShell 에 붙여 넣기:
#    irm https://raw.githubusercontent.com/ggoatop98/my-setup/main/bootstrap.ps1 | iex
#  하는 일: Git 이 없으면 깐다 → 팩을 ~\my-setup 에 받는다(있으면 최신으로) → install.ps1 실행
# ─────────────────────────────────────────────────────────────
$ErrorActionPreference = 'Stop'
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch { }
$repo = 'https://github.com/ggoatop98/my-setup'
$dir = Join-Path $HOME 'my-setup'

function Reload { $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User') }

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
  if (-not (Get-Command winget -ErrorAction SilentlyContinue)) { throw 'winget 이 없습니다. Microsoft Store 에서 "앱 설치 관리자"를 설치한 뒤 다시 실행하세요.' }
  Write-Host 'Git 설치 중...'
  winget install --id Git.Git -e --silent --accept-package-agreements --accept-source-agreements --disable-interactivity
  Reload
}
if (Test-Path (Join-Path $dir '.git')) {
  Write-Host "팩을 최신으로: $dir"
  git -C $dir pull --ff-only
} else {
  Write-Host "팩 받기: $dir"
  git clone $repo $dir
}
powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $dir 'install.ps1')
