# -*- coding: utf-8 -*-
"""폰 리모컨 화면(site/index.html)에 나오는 글자만 고운돋움에서 추려 site/remote-dodum.woff2 를 만든다.
화면의 글귀를 바꿨으면 다시 실행한다:  python scripts/make_font.py   (스킬 폴더에서)
(fonttools, brotli 필요: pip install fonttools brotli. 고운돋움은 SIL OFL 1.1 — assets/OFL-GowunDodum.txt)"""
import io, os, re, sys
from fontTools import subset

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)                                   # 스킬 폴더
SRC = os.path.join(SKILL, "assets", "GowunDodum-Regular.woff")  # 고운돋움 원본
PAGE = os.path.join(SKILL, "site", "index.html")
OUT = os.path.join(SKILL, "site", "remote-dodum.woff2")

html = io.open(PAGE, encoding="utf-8").read()
html = re.sub(r"<style>.*?</style>", "", html, flags=re.S)      # 꾸밈 규칙 안의 설명은 화면에 나오지 않는다
html = re.sub(r"/\*.*?\*/", "", html, flags=re.S)               # 코드 설명
html = re.sub(r"(?m)//[^\n\"']*$", "", html)
chars = set(c for c in html if ord(c) > 0x7f and not c.isspace())
chars |= set(chr(c) for c in range(0x20, 0x7f))
text = "".join(sorted(chars))

opt = subset.Options()
opt.flavor = "woff2"
opt.layout_features = ["*"]
opt.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]                    # 저작권·라이선스 표기는 남긴다
opt.notdef_outline = True
font = subset.load_font(SRC, opt)
sub = subset.Subsetter(opt)
sub.populate(text=text)
sub.subset(font)
subset.save_font(font, OUT, opt)
han = [c for c in text if ord(c) > 0x7f]
sys.stdout.buffer.write(("글자 %d개(한글 등 %d개) → %s, %d바이트\n" % (len(text), len(han), os.path.basename(OUT), os.path.getsize(OUT))).encode("utf-8"))
sys.stdout.buffer.write(("".join(han) + "\n").encode("utf-8"))
