# 내 작업 환경 팩 (my-setup)

집 PC 의 작업 환경(프로그램, Claude·Codex 스킬, 규칙, 설정)을 다른 PC 와 Claude 클라우드에 똑같이 까는 팩이다.
비공개 저장소다. 비밀번호·로그인 정보·개인 자료는 넣지 않는다.

## 들어 있는 것

| 파일 | 하는 일 |
|---|---|
| `install.ps1` | Windows 설치·점검 (집 PC, 학교 PC, 새 PC) |
| `install.sh` | Linux 설치·점검 (Claude 클라우드) |
| `collect.ps1` | 집 PC 의 스킬·설정을 팩으로 모으고 비밀 정보를 검사한 뒤 GitHub 에 올린다 |
| `skill/my-setup/` | 팩 관리 스킬. 설치하면 Claude·Codex 에 깔리고, 어느 폴더의 대화에서든 "작업 환경 업데이트·설치·점검해줘"로 쓴다 |
| `packages/*.txt` | 깔 프로그램 목록 (winget, pip, npm, uv). 한 줄에 하나 |
| `packages/ignore.txt` | 넣지 않기로 한 것. 업데이트 때 다시 묻지 않는다 |
| `claude/` | Claude 스킬, `CLAUDE.md`, `settings.json`, MCP 목록 |
| `codex/`, `agents/` | Codex 스킬, `AGENTS.md`, `config.toml`, 공용 스킬 |

## 새 PC 에서 설치하기

1. Claude 데스크톱 앱을 설치하고 로그인한다 (claude.com/download).
2. Code 탭(Local)에서 아무 폴더나 열고 아래 문장을 붙여 넣는다.

```
내 작업 환경 팩을 설치해줘. 순서대로 해줘.
1. winget 으로 Git.Git 과 GitHub.cli 를 설치해줘 (이미 있으면 건너뛰기).
2. gh auth login --web 으로 GitHub 로그인 창을 열어줘. 로그인은 내가 직접 한다.
3. 로그인이 끝나면 gh repo clone ggoatop98/my-setup 으로 내 문서 폴더에 받아줘 (이미 있으면 git pull).
4. 그 폴더에서 powershell -NoProfile -ExecutionPolicy Bypass -File install.ps1 을 실행해줘. 10~20분 걸리니 백그라운드로 실행하고 끝날 때까지 기다려줘.
5. 끝나면 설치된 것과 실패한 것을 짧게 알려줘. 실패가 있으면 새 창에서 한 번 더 실행해줘.
```

3. 설치가 끝나면 직접 로그인한다: ChatGPT 앱과 `codex login`, ego lite, Google Drive, 크롬.
4. Claude 앱을 껐다 켠다. codex 플러그인 설치를 물으면 허용한다.

학교 PC 처럼 내 PC 가 아니면, 다 쓴 뒤 `gh auth logout` 으로 GitHub 로그인을 지운다.

## 점검하기 (아무것도 바꾸지 않음)

```
my-setup 폴더에서 powershell -NoProfile -ExecutionPolicy Bypass -File install.ps1 -Check 를 실행하고 결과를 표로 보여줘.
```

`[-]` 이미 있음 · `[ ]` 없음 · `[x]` 실패. 없는 것을 채우려면 `-Check` 없이 다시 실행한다.

## PC 에서 새로 깐 것을 팩에 반영하기

팩을 한 번 설치한 PC 에는 `my-setup` 스킬이 있다. 어느 폴더의 대화에서든 이렇게 말하면 된다.

```
작업 환경 업데이트해줘
```

스킬이 하는 일: 팩 받기(`git pull`) → 새로 깐 프로그램 찾기(`collect.ps1 -Scan`) → 넣을지 뺄지 묻기 →
목록 고치기(뺀 것은 `ignore.txt`) → 스킬·플러그인·설정 모으기 → 비밀 정보 검사 → GitHub 에 올리기.

스킬이 아직 없는 PC 에서는 아래 문장을 쓴다.

```
my-setup 폴더에서 git pull 한 뒤 powershell -NoProfile -ExecutionPolicy Bypass -File collect.ps1 -Scan 으로 새로 깐 프로그램을 찾아 표로 보여줘.
내가 고른 것만 packages 의 알맞은 목록에, 뺀 것은 packages/ignore.txt 에 더해줘.
그다음 collect.ps1 을 실행해줘. 비밀 정보가 발견되어 멈추면, 팩 폴더의 사본에서 그 부분만 [메일 주소] 같은 자리 표시로 바꾸고
collect.ps1 -PushOnly 로 다시 검사하고 올려줘. 원본 스킬은 건드리지 마.
```

다른 PC 에서는 "작업 환경 설치해줘"라고 하면 새것만 깔린다.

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
| 드라이버, 런타임, Windows 기본 앱, 게임 | 작업 환경이 아니거나 Windows 가 알아서 깐다 |
| 보안·공공 프로그램(K-edufine, VPN, 인증서), 한컴오피스 | 학교 PC 에 이미 있거나, 정품 인증이 필요하다 |
| 로그인 파일(`.credentials.json`, `.claude.json` 의 나머지, `auth.json` 등), 대화 기록 | 비밀 정보 |

계정에 올린 플러그인·커넥터(motion-jang, kordoc, Canva, ElevenLabs 등)는 같은 계정으로 로그인하면 따라오므로 팩에 넣지 않는다.
