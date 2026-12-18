# 내 작업 환경 팩 (my-setup)

집 PC·학교 PC·Claude 클라우드의 작업 환경(프로그램, Claude·Codex 스킬, 플러그인, MCP, 규칙, 설정)을 하나로 맞추는 팩이다.
**공개 저장소**다. 비밀번호·로그인 정보·개인 자료는 넣지 않는다. 팩에 올릴 때 메일 주소는 `{{EMAIL}}`, 홈 폴더 경로는 `{{HOME}}` 으로 자동으로 가려진다.

## 들어 있는 것

| 파일 | 하는 일 |
|---|---|
| `bootstrap.ps1` | 새 Windows PC 에서 한 줄로 팩 받기 + 설치 (로그인 필요 없음) |
| `install.ps1` | Windows 설치·점검. 팩에 있는 것을 모두 깐다 |
| `install.sh` | Linux 설치·점검 (Claude 클라우드) |
| `sync.ps1` | 이 PC ↔ 팩 양방향 비교. 고른 것만 PC 에 깔거나 팩에 올린다 |
| `lib/common.ps1` | 위 PowerShell 파일들이 같이 쓰는 부품 |
| `skill/my-setup/` | 팩 관리 스킬. 어느 폴더의 대화에서든 "작업 환경 업데이트·설치·점검해줘"로 쓴다 |
| `packages/*.txt` | 깔 프로그램 목록 (winget, pip, npm, uv). 한 줄에 하나 |
| `packages/skills.txt` | 남이 만든 스킬의 받아 온 주소. 파일 대신 주소만 적고, 새 PC 에서는 그 주소에서 최신판을 받는다 |
| `packages/ignore.txt` | 넣지 않기로 한 것. 비교할 때 다시 묻지 않는다 |
| `claude/` | Claude 스킬, `CLAUDE.md`, `settings.json`(플러그인 목록), MCP 목록 |
| `codex/`, `agents/` | Codex 스킬, `AGENTS.md`, `config.toml`, 공용 스킬 |

## 새 PC 에서 설치하기

1. Windows 의 PowerShell 을 열고 아래 한 줄을 붙여 넣는다. Git 설치 → 팩 받기(`~\my-setup`) → 설치까지 한다 (10~20분).

```
irm https://raw.githubusercontent.com/ggoatop98/my-setup/main/bootstrap.ps1 | iex
```

2. 설치가 끝나면 직접 로그인한다: Claude 앱, ChatGPT 앱과 `codex login`, ego lite, Google Drive, 크롬.
3. Claude 앱을 껐다 켠다. 플러그인 설치를 물으면 허용한다.

Claude 데스크톱 앱이 먼저 있다면 Code 탭에서 아무 폴더나 열고 이렇게 말해도 된다.

```
PowerShell 에서 irm https://raw.githubusercontent.com/ggoatop98/my-setup/main/bootstrap.ps1 | iex 를 실행해줘. 10~20분 걸리니 끝날 때까지 기다렸다가 설치된 것과 실패한 것을 알려줘.
```

## PC 와 팩 맞추기 (양방향)

팩을 한 번 설치한 PC 에는 `my-setup` 스킬이 있다. 어느 폴더의 대화에서든 이렇게 말한다.

```
작업 환경 업데이트해줘
```

스킬이 하는 일:
1. 팩을 최신으로 받는다.
2. `sync.ps1` 로 비교해 표로 보여 준다. 표는 **팩에만 있음 / PC 에만 있음 / 내용 다름** 으로 나뉜다.
3. 항목마다 무엇을 할지 묻는다.
   - 이 PC 에 설치
   - 팩에 올리기
   - 넣지 않기
   - 팩에서 빼기
   - 그대로 두기
4. 고른 것만 실행한다.
5. 비밀 정보를 검사한다.
6. 바뀐 것을 보여 주고, 허락을 받은 뒤 GitHub 에 올린다.

**남이 만든 스킬**은 "팩에 올리기"를 고르면 스킬이 먼저 출처를 조사한다. 원본 주소를 찾아 내용이 같은지 확인되면, 파일 대신 그 주소만 `packages/skills.txt` 에 적는다. 그래서 라이선스 걱정이 없고, 새 PC 는 늘 최신판을 받는다. 원본을 못 찾으면 직접 만든 것인지 묻는다.

이 PC 에서 무언가를 지우는 일은 없다. 덮어쓰는 것은 `~/.my-setup-backup/<시각>/` 에 먼저 백업한다.

스킬 없이 직접 쓸 때:

| 명령 | 하는 일 |
|---|---|
| `sync.ps1` | 비교만 (`-All` 이면 같은 것도 보여 줌) |
| `sync.ps1 -ToPC "winget:Gyan.FFmpeg,claude-skill:foo"` | 팩 → 이 PC |
| `sync.ps1 -ToPack "pip:requests,mcp:earshot"` | 이 PC → 팩 폴더 |
| `sync.ps1 -Ignore "winget:Some.Game"` | 넣지 않기로 적기 |
| `sync.ps1 -RemoveFromPack "codex-skill:old"` | 팩에서 빼기 |
| `sync.ps1 -Origin "codex-skill:foo"` | 스킬의 출처 단서 찾기 (읽기만) |
| `sync.ps1 -CheckLink "codex-skill:foo\|https://github.com/a/b\|skills/foo"` | 그 주소의 스킬이 이 PC 것과 같은지 확인 (읽기만) |
| `sync.ps1 -ToPackLink "codex-skill:foo\|https://github.com/a/b\|skills/foo"` | 남이 만든 스킬을 주소로 팩에 적기 |
| `sync.ps1 -Push` | 비밀 정보 검사 후 GitHub 에 올리기 (올리려면 `gh auth login` 필요) |

(모두 `powershell -NoProfile -ExecutionPolicy Bypass -File` 뒤에 붙인다.)

## 점검하기 (아무것도 바꾸지 않음)

```
작업 환경 점검해줘
```

`install.ps1 -Check` 를 실행한다. `[-]` 이미 있음 · `[ ]` 없음 · `[x]` 실패. 없는 것을 채우려면 `-Check` 없이 다시 실행한다.

## 클라우드

클라우드 환경의 설정 스크립트가 새 대화마다 `install.sh` 를 실행한다. 클라우드에서는:
- `openai-whisper` 는 너무 무거워 빼고 `faster-whisper` 만 깐다.
- Claude `settings.json`·MCP, Codex `config.toml` 은 Windows 경로가 들어 있고 클라우드가 관리하는 파일이라 건드리지 않는다.
- earshot 설치에는 네트워크 허용 주소 `download.pytorch.org`, `download-r2.pytorch.org` 가 필요하다.

## 팩에서 뺀 것

| 뺀 것 | 이유 |
|---|---|
| Docker, WSL(우분투) | 무겁고 관리자 권한이 필요. 최근에 쓰지 않음 |
| claude-mem 플러그인, Bun | 훅이 많아 느려질 수 있고 Claude 메모리와 겹침 |
| Codex `sandbox_mode`(파일 전체 접근), 폴더 신뢰 목록 | 다른 PC 에서는 기본값(물어보고 하기)으로 쓴다 |
| Antigravity, Gemini, VoiceStudio(와 `voicestudio` 스킬), 행기 | 쓰지 않음 |
| `ego-browser` 스킬 | ego lite 를 깔면 저절로 생긴다 |
| 업무·학생·상담 내용이 든 스킬과 규칙 | 공개 저장소라서. 올릴지는 비교할 때 항목마다 묻는다 |
| 드라이버, 런타임, Windows 기본 앱, 게임 | 작업 환경이 아니거나 Windows 가 알아서 깐다 |
| 보안·공공 프로그램(K-edufine, VPN, 인증서), 한컴오피스 | 학교 PC 에 이미 있거나, 정품 인증이 필요하다 |
| 로그인 파일(`.credentials.json`, `.claude.json` 의 나머지, `auth.json` 등), 대화 기록 | 비밀 정보 |

계정에 올린 플러그인·커넥터(motion-jang, kordoc, Canva, ElevenLabs 등)는 같은 계정으로 로그인하면 따라오므로 팩에 넣지 않는다.
