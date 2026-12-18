# 리모컨 자체를 고칠 때

자료에 리모컨을 넣는 일에는 이 문서가 필요 없다. 폰 화면의 모양·글귀, 수신 코드, Firebase 규칙을 바꿀 때만 본다.

## 먼저: 허락이 필요한 일

- `site/`를 고쳐 **올리는(push)** 것은 누구나 볼 수 있는 곳에 게시하는 일이다. 무엇이 바뀌는지 사용자에게 알리고 허락을 받은 뒤 올린다. 올리면 그 한 줄을 쓰는 **모든 자료**가 한꺼번에 바뀐다.
- **Firebase 규칙**을 바꾸는 것은 보안 설정 변경이다. 역시 무엇을 왜 바꾸는지 알리고 허락을 받은 뒤 한다.
- 깃허브 저장소나 Firebase 프로젝트·데이터베이스를 **새로 만들지 않는다.** 이미 있는 것을 고친다.
- 비밀번호는 넣지 않는다. 로그인이 풀려 있으면 멈추고 사용자에게 로그인을 부탁한다.

## 있는 것

| 파일 | 무엇 |
| --- | --- |
| `site/remote.js` | 수신 코드. 자료에 넣은 한 줄이 불러오는 파일 |
| `site/index.html` | 폰 리모컨 페이지(마우스 판, 이전, 다음) |
| `site/config.js` | Firebase 주소. 이 한 곳에만 적는다 |
| `site/qrcode.js` | QR 그리는 부분(qrcode-generator 2.0.4, MIT) |
| `site/remote-dodum.woff2`, `site/OFL-GowunDodum.txt` | 폰 화면 글꼴(고운돋움에서 쓰는 글자만 추린 것)과 그 라이선스 |
| `firebase-rules.json` | 지금 Firebase에 게시돼 있는 규칙과 같은 것 |
| `assets/GowunDodum-Regular.woff` | 글꼴을 다시 추릴 때 쓰는 고운돋움 원본(SIL OFL 1.1) |
| `scripts/make_font.py` | 폰 화면에 나오는 글자만 추려 `site/remote-dodum.woff2`를 다시 만든다 |

`site/`는 깃허브 저장소 `ggoatop98/lesson-remote`(공개, main, 깃허브 페이지)의 git 작업 폴더다. 이 폴더가 없으면(다른 컴퓨터에 스킬만 옮겨 온 경우) 스킬 폴더에서 다음으로 받는다.

```bash
git clone https://github.com/ggoatop98/lesson-remote.git site
```

## 고치는 순서

1. `site/` 안의 파일을 고친다.
2. 올리기 전에 이 컴퓨터에서 시험한다. `site/`를 로컬 서버로 띄우고(예: `python -m http.server 8791 --directory site`), 시험용 자료의 한 줄을 `http://localhost:8791/remote.js`로 바꾼 사본을 만들어 `node scripts/check_keys.mjs 사본.html --e2e --shots 폴더`로 본다. 중계소는 진짜 Firebase를 쓰므로 인터넷이 필요하다.
3. 폰 화면의 **글귀를 바꿨으면** 글꼴을 다시 추린다: `python scripts/make_font.py`(fonttools와 brotli 필요). 새 글자가 빠지면 그 글자만 다른 글꼴로 보인다.
4. 사용자에게 바뀌는 것을 알리고 허락을 받은 뒤 올린다.

   ```bash
   git -C site add -A
   git -C site commit -m "무엇을 바꿨는지"
   git -C site push
   ```

   커밋에 쓰는 이메일은 이 폴더에 깃허브 noreply 주소로 맞춰 두었다(`git -C site config user.email`). 사용자의 실제 이메일을 넣지 않는다.
5. 1~2분 뒤 `https://ggoatop98.github.io/lesson-remote/remote.js`에 반영됐는지 본다.
6. **사용자에게 알린다:** 깃허브 페이지는 10분 동안 예전 파일을 쓰게 한다. 바로 써 보려면 수업 화면에서 Ctrl+Shift+R, 폰에서는 리모컨 페이지를 새로 고쳐야 한다. (이걸 알리지 않아서 "문질러도 아무 변화가 없다"는 일이 실제로 있었다.)

`config.js`의 주소를 바꾸면 그 순간부터 모든 자료가 새 중계소를 본다. 바꿀 일은 거의 없다.

## 신호의 모양을 바꿀 때 (새 칸을 더하는 등)

폰 칸은 `{f, b, c, x, y}`, 화면 칸은 `{o, a, t, r}`만 받도록 규칙이 막고 있다. 새 칸을 보내려면 규칙도 같이 바꿔야 하고, 순서는 **규칙 먼저, 코드 나중**이다(반대로 하면 새 코드가 보낸 것을 옛 규칙이 거절한다).

규칙 게시(사용자 허락 뒤): `firebase-rules.json`을 고치고, 사용자의 구글 계정으로 로그인된 브라우저(ego 브라우저)에서 Firebase 콘솔 → 프로젝트 `lesson-remote` → Realtime Database → 규칙 화면을 연다. 편집기(CodeMirror, `.cm-editor .cm-content`)의 내용을 파일 내용으로 바꾸고, 화면에 들어간 내용이 파일과 같은지 다시 읽어 확인한 다음 "게시"를 누른다. 게시 뒤에는 규칙이 허용해야 할 요청과 거절해야 할 요청을 `curl`로 몇 개 보내 확인한다(예: 20자 방에 `{"f":0,"b":0}` 쓰기는 되고, 엉뚱한 칸 쓰기와 `rooms` 전체 읽기는 거절).

## 오래된 방 치우기

방은 QR 창을 열 때마다 하나씩 생기고 저절로 지워지지 않는다. 방 하나는 몇백 바이트라 무료 범위(1GB)를 채우려면 아주 오래 걸리지만, 치우고 싶다고 하면 Firebase 콘솔의 Realtime Database 데이터 화면에서 `rooms` 노드를 지운다. 수업 중이 아닐 때 한다(쓰고 있던 연결이 끊긴다). 데이터를 지우는 일이므로 사용자가 시킬 때만 한다.

## 이 스킬의 사본

스킬 폴더 전체(단, `site/`는 빼고)는 깃허브 비공개 저장소 `ggoatop98/works`의 `skills/lesson-remote/`에도 올려 두었다. 스킬 문서나 도구를 고쳤으면 그쪽도 맞춰 올린다(사용자에게 알리고). 다른 컴퓨터에서 쓰려면 그 폴더를 `~/.claude/skills/lesson-remote`로 복사한다.
