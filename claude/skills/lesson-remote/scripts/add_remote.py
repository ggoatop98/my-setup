# -*- coding: utf-8 -*-
"""HTML 발표 자료에 "폰 리모컨" 한 줄을 넣는다(빼거나, 들어 있는지 살펴볼 수도 있다).

쓰는 법
  python add_remote.py "자료.html" [...]            그 파일에 바로 넣는다
  python add_remote.py --copy "자료.html" [...]     원본은 두고 "자료 (리모컨).html" 사본을 만든다
  python add_remote.py --remove "자료.html" [...]   넣었던 한 줄을 뺀다
  python add_remote.py --check "자료.html" [...]    아무것도 바꾸지 않고 상태만 알려 준다

넣는 한 줄:  <script src="https://ggoatop98.github.io/lesson-remote/remote.js" async></script>
자리:        마지막 </body> 바로 앞 (없으면 </html> 앞, 그것도 없으면 맨 끝)

글자 변환 없이 바이트 그대로 끼워 넣으므로 한글이 깨지지 않고, 수십 MB짜리 한 파일 자료도 그대로 된다.
리모컨은 → / ← 키를 대신 눌러 주는 방식이다. 넣기 전에 check_keys.mjs 로 화살표 키로 넘어가는 자료인지 먼저 확인한다.

끝날 때의 값: 0 = 모두 됨, 1 = 건너뛴 파일이 있음
"""
import os
import re
import sys

REMOTE_JS = "https://ggoatop98.github.io/lesson-remote/remote.js"
TAG = '<script src="%s" async></script>' % REMOTE_JS
SUFFIX = " (리모컨)"

# 이미 들어 있는 한 줄(따옴표·속성 순서가 조금 달라도) 찾기
HAS = re.compile(r"<script\b[^>]*\blesson-remote/remote\.js[^>]*>\s*</script>[ \t]*\r?\n?", re.I)
BODY_END = re.compile(r"</body\s*>", re.I)
HTML_END = re.compile(r"</html\s*>", re.I)

# 화살표 키로 넘기는 자료에서 흔히 보이는 흔적(참고용 — 확실한 판정은 check_keys.mjs 가 한다)
KEY_HINTS = [
    ("ArrowRight / ArrowLeft 를 읽는 코드", re.compile(r"Arrow(Right|Left)")),
    ("keyCode 39 / 37 을 읽는 코드", re.compile(r"(keyCode|which)\s*={2,3}\s*(39|37)\b|case\s+(39|37)\s*:")),
    ("keydown 을 듣는 코드", re.compile(r"""(addEventListener\(\s*['"]keydown|onkeydown)""")),
]
FRAMEWORKS = [
    ("reveal.js", re.compile(r"Reveal\.initialize|reveal\.js", re.I)),
    ("impress.js", re.compile(r"impress\(\)\.init|impress\.js", re.I)),
    ("Marp / Bespoke", re.compile(r"marpit|bespoke", re.I)),
    ("Slidev", re.compile(r"slidev", re.I)),
    ("remark", re.compile(r"remark\.create", re.I)),
    ("Swiper", re.compile(r"new Swiper\(", re.I)),
]


def read(path):
    """(글, 인코딩 이름)을 돌려준다. UTF-16 파일만 따로 다루고 나머지는 바이트를 1:1 로 옮긴다."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16"), "utf-16"
    return data.decode("latin-1"), "latin-1"      # latin-1 은 바이트를 하나도 바꾸지 않는다


def write(path, text, enc):
    with open(path, "wb") as f:
        f.write(text.encode(enc))


def newline_of(text):
    return "\r\n" if "\r\n" in text[:4000] else "\n"


def insert(text):
    line = TAG + newline_of(text)
    found = list(BODY_END.finditer(text)) or list(HTML_END.finditer(text))
    if found:
        i = found[-1].start()
        return text[:i] + line + text[i:]
    return text + ("" if text.endswith("\n") else newline_of(text)) + line


def add(path, copy):
    text, enc = read(path)
    if HAS.search(text):
        return "이미 리모컨이 들어 있습니다", path
    out = path
    if copy:
        base, ext = os.path.splitext(path)
        out = base + SUFFIX + ext
    write(out, insert(text), enc)
    return ("사본을 만들었습니다" if copy else "리모컨을 넣었습니다"), out


def remove(path):
    text, enc = read(path)
    new, n = HAS.subn("", text)
    if not n:
        return "리모컨이 들어 있지 않습니다", path
    write(path, new, enc)
    return "리모컨을 뺐습니다", path


def check(path):
    text, _ = read(path)
    size = os.path.getsize(path)
    lines = ["%s  (%.1f MB)" % (path, size / 1048576.0)]
    lines.append("  리모컨 한 줄: %s" % ("들어 있음" if HAS.search(text) else "없음"))
    lines.append("  </body>: %s" % ("있음" if BODY_END.search(text) else "없음 → 맨 끝(또는 </html> 앞)에 넣게 됨"))
    hints = [name for name, rx in KEY_HINTS if rx.search(text)]
    frames = [name for name, rx in FRAMEWORKS if rx.search(text)]
    lines.append("  키 입력 흔적: %s" % (", ".join(hints) if hints else "이 파일 안에서는 못 찾음(밖의 .js 에 있을 수 있음)"))
    if frames:
        lines.append("  발표 틀: %s" % ", ".join(frames))
    n_iframe = len(re.findall(r"<iframe\b", text, re.I))
    if n_iframe:
        lines.append("  iframe %d개: 장면이 iframe 안에 있으면 리모컨 신호가 닿지 않는다" % n_iframe)
    if re.search(r"""http-equiv\s*=\s*['"]?Content-Security-Policy""", text, re.I):
        lines.append("  주의: Content-Security-Policy 가 있다. 밖의 스크립트를 막는 설정이면 리모컨이 불러와지지 않는다")
    checker = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_keys.mjs")
    lines.append("  → 실제로 넘어가는지는  node \"%s\" \"%s\"  로 확인한다" % (checker, path))
    return "\n".join(lines)


def main(args):
    mode = "add"
    files = []
    for a in args:
        if a in ("--copy", "--remove", "--check"):
            mode = a[2:]
        elif a in ("-h", "--help"):
            print(__doc__)
            return 0
        else:
            files.append(a)
    if not files:
        print(__doc__)
        return 1
    bad = 0
    for p in files:
        if not os.path.isfile(p) or not p.lower().endswith((".html", ".htm")):
            print("건너뜀 (HTML 파일이 아님): %s" % p)
            bad += 1
            continue
        if mode == "check":
            print(check(p))
            continue
        msg, out = remove(p) if mode == "remove" else add(p, mode == "copy")
        print("%s: %s" % (msg, out))
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main(sys.argv[1:]))
