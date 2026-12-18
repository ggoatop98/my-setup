#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
#  my-setup 설치 (Linux · Claude 클라우드)
#    설치:  bash install.sh
#    점검:  bash install.sh --check
#  Windows 판(install.ps1)과 같은 목록을 쓴다. 다른 점:
#  - winget 대신 apt 로 기본 도구만 확인한다(클라우드에는 대부분 이미 있다).
#  - pip.txt 의 [win] 줄(openai-whisper, 수 GB)은 건너뛴다.
#  - Claude settings.json·MCP, Codex config.toml 은 Windows 경로가 들어 있고
#    클라우드가 직접 관리하는 파일이라 건드리지 않는다. 스킬과 규칙 파일만 넣는다.
# ─────────────────────────────────────────────────────────────
set -u
PACK="$(cd "$(dirname "$0")" && pwd)"
CHECK=0; [ "${1:-}" = "--check" ] && CHECK=1
BACKUP="$HOME/.my-setup-backup/$(date +%Y%m%d-%H%M%S)"
N_OK=0; N_SKIP=0; N_MISS=0; FAILS=()

ok()   { echo "  [v] $1"; N_OK=$((N_OK+1)); }
skip() { echo "  [-] $1"; N_SKIP=$((N_SKIP+1)); }
miss() { echo "  [ ] $1"; N_MISS=$((N_MISS+1)); }
fail() { echo "  [x] $1"; FAILS+=("$1"); }
head() { echo; echo "== $1"; }
has()  { command -v "$1" >/dev/null 2>&1; }
readlist() {  # 주석과 빈 줄을 뺀 목록
  [ -f "$PACK/packages/$1" ] || return 0
  sed -E 's/(^|[[:space:]])#.*$//; s/^[[:space:]]+//; s/[[:space:]]+$//' "$PACK/packages/$1" | grep -v '^$' || true
}
export PATH="$HOME/.local/bin:$PATH"

backup_then() {
  [ -e "$1" ] || return 0
  local rel="${1#$HOME/}"; mkdir -p "$BACKUP/$(dirname "$rel")"; cp -a "$1" "$BACKUP/$rel"
}
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
# 팩의 {{HOME}} 자리 표시를 이 컴퓨터의 홈 경로로 바꾼 사본을 만든다 ({{EMAIL}} 은 그대로 둔다)
expand_copy() {  # 원본 사본위치
  rm -rf "$2"; mkdir -p "$(dirname "$2")"; cp -a "$1" "$2"
  grep -rlI '{{HOME' "$2" 2>/dev/null | while IFS= read -r f; do
    sed -i -e "s#{{HOME_JSON}}#$HOME#g; s#{{HOME_FWD}}#$HOME#g; s#{{HOME}}#$HOME#g" "$f"
  done
}
put_file() {  # 원본 대상 이름
  [ -f "$1" ] || return 0
  local x="$TMP/f.$RANDOM"; expand_copy "$1" "$x"
  if [ -f "$2" ] && cmp -s "$x" "$2"; then skip "$3 (같음)"; return; fi
  if [ $CHECK = 1 ]; then miss "$3 (팩과 다름)"; return; fi
  backup_then "$2"; mkdir -p "$(dirname "$2")"; cp "$x" "$2" && ok "$3"
}
put_skills() {  # 원본폴더 대상폴더 이름
  [ -d "$1" ] || { skip "$3 (팩에 없음)"; return; }
  local d name x
  for d in "$1"/*/; do
    [ -d "$d" ] || continue
    name="$(basename "$d")"; x="$TMP/s.$RANDOM/$name"; expand_copy "${d%/}" "$x"
    if [ -d "$2/$name" ] && diff -rq "$x" "$2/$name" >/dev/null 2>&1; then skip "$3 $name"; continue; fi
    if [ $CHECK = 1 ]; then miss "$3 $name"; continue; fi
    backup_then "$2/$name"; rm -rf "$2/$name"; mkdir -p "$2"; cp -a "$x" "$2/$name" && ok "$3 $name"
  done
}
pip_install() {
  python3 -m pip install -q --disable-pip-version-check "$@" >/dev/null 2>&1 \
    || python3 -m pip install -q --disable-pip-version-check --break-system-packages "$@" >/dev/null 2>&1
}

echo
[ $CHECK = 1 ] && echo "내 작업 환경 팩 · 점검 (아무것도 바꾸지 않습니다)" || echo "내 작업 환경 팩 · 설치"

head "1. 기본 도구"
for t in git node npm python3 ffmpeg; do
  if has "$t"; then skip "$t"; continue; fi
  if [ $CHECK = 1 ]; then miss "$t"; continue; fi
  case "$t" in node|npm) p="nodejs npm" ;; python3) p="python3 python3-pip" ;; *) p="$t" ;; esac
  if (apt-get install -y -qq $p >/dev/null 2>&1 || sudo apt-get install -y -qq $p >/dev/null 2>&1); then ok "$t"; else fail "$t 설치 실패"; fi
done
if has uv; then skip "uv"
elif [ $CHECK = 1 ]; then miss "uv"
elif pip_install uv && has uv; then ok "uv"
else fail "uv 설치 실패"; fi

head "2. Python 패키지"
while IFS= read -r line; do
  name="${line%%[[:space:]]*}"
  case "$line" in *"[win]"*) skip "$name (Windows 전용)"; continue ;; esac
  if python3 -m pip show "$name" >/dev/null 2>&1; then skip "$name"; continue; fi
  if [ $CHECK = 1 ]; then miss "$name"; continue; fi
  if pip_install "$name"; then ok "$name"; else fail "$name 설치 실패"; fi
done < <(readlist pip.txt)

head "3. Node 전역 패키지"
while IFS= read -r line; do
  name="${line%%[[:space:]]*}"
  cmd="$(echo "$line" | grep -oE '(^|[[:space:]])cmd=[^[:space:]]+' | sed 's/.*cmd=//')"
  if [ -n "$cmd" ] && has "$cmd"; then skip "$name (이미 있음)"; continue; fi
  if npm ls -g --depth=0 "$name" >/dev/null 2>&1; then skip "$name"; continue; fi
  if [ $CHECK = 1 ]; then miss "$name"; continue; fi
  if npm install -g "$name" >/dev/null 2>&1; then ok "$name"; else fail "$name 설치 실패"; fi
done < <(readlist npm.txt)

head "4. uv 도구"
if has uv; then
  listed="$(uv tool list 2>/dev/null || true)"
  while IFS='|' read -r name pyver spec; do
    name="$(echo "$name" | xargs)"; pyver="$(echo "$pyver" | xargs)"; spec="$(echo "$spec" | sed -E 's/^[[:space:]]+|[[:space:]]+$//g')"
    [ -n "$spec" ] || continue
    if echo "$listed" | grep -q "^$name "; then skip "$name"; continue; fi
    if [ $CHECK = 1 ]; then miss "$name"; continue; fi
    args=(tool install); [ -n "$pyver" ] && args+=(--python "$pyver"); args+=("$spec")
    if uv "${args[@]}" >/dev/null 2>&1; then ok "$name"; else fail "$name 설치 실패"; fi
  done < <(readlist uv.txt)
else
  fail "uv 가 없어 건너뜁니다"
fi

head "5. Claude (스킬 · 규칙)"
put_skills "$PACK/skill" "$HOME/.claude/skills" "팩 관리 스킬"
put_skills "$PACK/claude/skills" "$HOME/.claude/skills" "스킬"
put_file "$PACK/claude/CLAUDE.md" "$HOME/.claude/CLAUDE.md" "~/.claude/CLAUDE.md"

head "6. Codex (스킬 · 규칙)"
put_skills "$PACK/skill" "$HOME/.codex/skills" "팩 관리 스킬"
put_skills "$PACK/codex/skills" "$HOME/.codex/skills" "스킬"
put_skills "$PACK/agents/skills" "$HOME/.agents/skills" "공용 스킬"
put_file "$PACK/codex/AGENTS.md" "$HOME/.codex/AGENTS.md" "~/.codex/AGENTS.md"

head "7. 외부 스킬 (원래 주소에서 받기)"
# 남이 만든 스킬은 팩에 주소만 있다. 없으면 원래 주소에서 최신판을 받아 깐다. 이미 있으면 건드리지 않는다.
n_link=0
while IFS= read -r line; do
  IFS='|' read -r key url sub <<< "$line"
  key="$(echo "$key" | xargs)"; url="$(echo "$url" | xargs)"; sub="$(echo "${sub:-}" | xargs)"; sub="${sub#/}"; sub="${sub%/}"
  [ -n "$url" ] || continue
  kind="${key%%:*}"; name="${key#*:}"
  case "$kind" in
    claude-skill) dir="$HOME/.claude/skills" ;; codex-skill) dir="$HOME/.codex/skills" ;; agents-skill) dir="$HOME/.agents/skills" ;; *) continue ;;
  esac
  n_link=$((n_link+1))
  if [ -d "$dir/$name" ]; then skip "외부 스킬 $name"; continue; fi
  if [ $CHECK = 1 ]; then miss "외부 스킬 $name"; continue; fi
  src="$TMP/g.$RANDOM"; from="$src${sub:+/$sub}"
  if git clone -q --depth 1 "$url" "$src" >/dev/null 2>&1 && [ -f "$from/SKILL.md" ]; then
    x="$TMP/x.$RANDOM/$name"; expand_copy "$from" "$x"; rm -rf "$x/.git"
    mkdir -p "$dir"; cp -a "$x" "$dir/$name" && ok "외부 스킬 $name ($url)"
  else
    fail "외부 스킬 $name: $url 에서 받지 못했거나 SKILL.md 가 없음"
  fi
done < <(readlist skills.txt)
[ $n_link = 0 ] && skip "외부 스킬 (팩에 없음)"

echo
echo "== 결과"
echo "  설치·갱신 $N_OK · 이미 있음 $N_SKIP · 없음 $N_MISS · 실패 ${#FAILS[@]}"
for f in "${FAILS[@]+"${FAILS[@]}"}"; do echo "  [x] $f"; done
exit 0   # 클라우드 설정 스크립트가 실패로 멈추지 않게, 실패는 위 목록으로만 알린다
