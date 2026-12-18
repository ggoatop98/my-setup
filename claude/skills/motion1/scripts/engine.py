"""motion1 engine: build the HyperFrames film from the aligned script + scene files.

  python -I engine.py <project> [--stage N | --upto SENTENCE_ID] [--logo]

Reads   <project>/work/config.json, sentences.json, parts.json, stages.json (optional),
        <project>/work/scenes/*.py      (scene files register shots with @shot)
Writes  <project>/video/index.html + compositions/*.html, <project>/work/build_report.json

A scene file is plain Python executed inside this module, so it can use every helper below
(Shot motions, img/char/halo/arrow/verse_card/know_flow/versus/crown/icon/...).
"""
import json, os, re, sys, math, glob
sys.stdout.reconfigure(encoding='utf-8', errors='replace') if hasattr(sys.stdout, 'reconfigure') else None

ARGS = sys.argv[1:]
ROOT = os.path.abspath(ARGS[0])
WITH_LOGO = '--logo' in ARGS
VIDEO = os.path.join(ROOT, 'video')
WORK = os.path.join(ROOT, 'work')
CFG = json.load(open(os.path.join(WORK, 'config.json'), encoding='utf-8'))
SENTS = json.load(open(os.path.join(WORK, 'sentences.json'), encoding='utf-8'))
PARTS = json.load(open(os.path.join(WORK, 'parts.json'), encoding='utf-8'))
STAGES = json.load(open(os.path.join(WORK, 'stages.json'), encoding='utf-8')) if os.path.exists(os.path.join(WORK, 'stages.json')) else []
OPENING = PARTS['opening'] if CFG.get('opening', True) else 0.0
FPS = 30
_plates = sorted(os.path.splitext(f)[0] for f in os.listdir(os.path.join(VIDEO, 'assets', 'bg'))) if os.path.isdir(os.path.join(VIDEO, 'assets', 'bg')) else []
TITLE_BG = CFG.get('title_bg') or (_plates[0] if _plates else None)


def _arg(name, cast=int):
    return cast(ARGS[ARGS.index(name) + 1]) if name in ARGS else None


LAST = len(SENTS) - 1
if _arg('--stage') is not None:
    LAST = STAGES[_arg('--stage') - 1]['last_sentence']
if _arg('--upto') is not None:
    LAST = _arg('--upto')
TOTAL_SENTENCES = PARTS.get('total_sentences', len(SENTS))
FINAL = LAST >= TOTAL_SENTENCES - 1

keep = lambda ch: re.match(r'[가-힣A-Za-z0-9]', ch) is not None
INK, DEEP, RED, GOLD = '#2b2118', '#17171b', '#e2382d', '#ffd24d'

# --------------------------------------------------------------------------- timing


def kt(sid, phrase=None):
    """film time at which `phrase` starts being spoken inside sentence sid (sentence start if None)"""
    s = SENTS[sid]
    if phrase is None:
        return s['start']
    i = s['text'].find(phrase)
    if i < 0:
        raise ValueError(f'"{phrase}" not in sentence {sid}: {s["text"]}')
    k = sum(1 for c in s['text'][:i] if keep(c))
    return s['chars'][min(k, len(s['chars']) - 1)][0]


def kend(sid):
    return SENTS[sid]['end']


# --------------------------------------------------------------------------- sound (earshot palette in video/assets/sfx)

SFX = {  # name: (peak seconds, duration, gain)  -- measured with earshot when rendered
    'page': (.20, .51, .4), 'slide': (.24, .32, .35), 'bookplace': (.08, .40, .4),
    'glow': (.43, 1.78, .3), 'lift': (.12, 1.6, .28), 'whsoft': (.24, .39, .3),
    'thump': (.13, .40, .45), 'yes': (.04, 1.4, .28), 'no': (.07, .42, .35),
    'bloom': (.33, 4.19, .4), 'draw': (.265, 1.15, .3),
}
SFX.update({k: tuple(v) for k, v in CFG.get('sfx_extra', {}).items()})   # project-specific sounds
PRIO = {'bloom': 5, 'glow': 4, 'yes': 4, 'no': 4, 'lift': 3, 'thump': 3, 'draw': 2, 'whsoft': 2,
        'slide': 1, 'page': 1, 'bookplace': 1}
MIN_GAP = CFG.get('sfx_min_gap', 1.8)    # never two sounds closer than this: the film stays calm
START_SHIFT = {int(k): v for k, v in CFG.get('start_shift', {}).items()}  # sentence id -> its shot starts later (s)
CUES = []

# --------------------------------------------------------------------------- shared style

COMMON_CSS = f"""
@font-face {{ font-family: 'Jua'; src: url('assets/fonts/Jua-Regular.ttf'); }}
@font-face {{ font-family: 'BlackHan'; src: url('assets/fonts/BlackHanSans-Regular.ttf'); }}
@font-face {{ font-family: 'Pretendard'; src: url('assets/fonts/Pretendard-ExtraBold.woff2'); font-weight: 800; }}
#root {{ position: absolute; inset: 0; overflow: hidden; background: #222; }}
#root .bg {{ position: absolute; left: -120px; top: -68px; width: 2160px; height: 1216px; object-fit: cover; }}
#root .wash {{ position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 40%, rgba(0,0,0,.28) 100%); }}
#root .abs {{ position: absolute; }}
#root .fig {{ position: absolute; filter: brightness(1) saturate(1) drop-shadow(0px 0px 0px rgba(255,226,140,0)); }}
#root .tag {{ position: absolute; background: #fff; border: 6px solid {INK}; border-radius: 50%; padding: 8px 34px 4px;
  font-family: 'Jua'; font-size: 54px; color: {INK}; white-space: nowrap; line-height: 1.2; }}
#root .label {{ position: absolute; background: {DEEP}; color: #fff; font-family: 'BlackHan'; font-size: 52px; padding: 4px 16px 0; white-space: nowrap; }}
#root .bubble {{ position: absolute; background: #fff; border: 6px solid {INK}; border-radius: 56px; padding: 26px 46px 20px;
  font-family: 'Jua'; font-size: 64px; color: {INK}; line-height: 1.18; text-align: center; white-space: nowrap; }}
#root .bubble.tail-br::after, #root .bubble.tail-bl::after {{ content: ''; position: absolute; bottom: -28px; width: 46px; height: 46px;
  background: #fff; border-right: 6px solid {INK}; border-bottom: 6px solid {INK}; transform: rotate(45deg) skew(12deg, 12deg); }}
#root .bubble.tail-br::after {{ right: 70px; }}
#root .bubble.tail-bl::after {{ left: 70px; }}
#root .think {{ position: absolute; background: #fff; border: 6px solid {INK}; border-radius: 50%; padding: 40px 58px 34px;
  font-family: 'Jua'; font-size: 70px; color: {INK}; white-space: nowrap; line-height: 1.1; }}
#root .say {{ position: absolute; font-family: 'Jua'; font-size: 66px; color: {DEEP}; white-space: nowrap; }}
#root .dot {{ position: absolute; background: #fff; border: 5px solid {INK}; border-radius: 50%; }}
#root .titlebox {{ position: absolute; background: #fff; border: 7px solid {INK}; border-radius: 16px; padding: 18px 44px 12px;
  font-family: 'BlackHan'; color: {INK}; box-shadow: 12px 12px 0 rgba(0,0,0,.32); line-height: 1.2; white-space: nowrap; }}
#root .bar {{ display: inline-block; background: rgba(18,18,22,.86); color: #fff; font-family: 'Pretendard'; font-weight: 800;
  font-size: 54px; padding: 14px 40px 12px; white-space: nowrap; }}
#root .big {{ font-family: 'BlackHan'; color: #fff; -webkit-text-stroke: 16px {DEEP}; paint-order: stroke fill;
  text-shadow: 0 10px 0 rgba(0,0,0,.35); white-space: nowrap; line-height: 1.1; }}
#root .red {{ color: {RED}; }}
#root .gold {{ color: {GOLD}; }}
#root .beam {{ position: absolute; background: linear-gradient(to bottom, rgba(255,248,214,0), rgba(255,248,214,.9) 18%, rgba(255,240,190,.55) 85%, rgba(255,240,190,0));
  filter: blur(16px); mix-blend-mode: screen; }}
#root .card {{ position: absolute; background: rgba(255,253,246,.95); border: 7px solid {INK}; border-radius: 28px; box-shadow: 12px 12px 0 rgba(0,0,0,.3); }}
#root .center {{ position: absolute; left: 0; width: 1920px; text-align: center; }}
#root .rays {{ position: absolute; left: -340px; top: -1100px; width: 2600px; height: 2600px; border-radius: 50%;
  background: repeating-conic-gradient(from 0deg, rgba(255,250,222,.4) 0deg 5deg, rgba(255,250,222,0) 5deg 15deg);
  -webkit-mask-image: radial-gradient(circle, #000 10%, transparent 62%); mask-image: radial-gradient(circle, #000 10%, transparent 62%); }}
#root .speed {{ position: absolute; left: -300px; top: -700px; width: 2520px; height: 2520px; border-radius: 50%;
  background: repeating-conic-gradient(from 0deg, rgba(255,255,255,.42) 0deg 2deg, rgba(255,255,255,0) 2deg 9deg);
  -webkit-mask-image: radial-gradient(circle, transparent 18%, #000 46%); mask-image: radial-gradient(circle, transparent 18%, #000 46%); }}
""" + CFG.get('extra_css', '')


class Shot:
    """one scene = one sub-composition; times passed to motions are LOCAL seconds (use S.k())"""

    def __init__(self, sid, sids, bg, start, end):
        self.id, self.sids, self.bg = sid, sids, bg
        self.start, self.end = start, end
        self.html, self.js, self.css = [], [], []

    def L(self, t):
        return round(max(0.0, t - self.start), 3)

    def k(self, sid, phrase=None, off=0.0):
        """local time of a spoken word: S.k(12, '전지성')"""
        return self.L(kt(sid, phrase) + off)

    @property
    def dur(self):
        return round(self.end - self.start, 3)

    def add(self, h):
        self.html.append(h)

    def tw(self, j):
        self.js.append(j)

    def cue(self, local_t, name):
        if name and name in SFX:
            CUES.append((self.start + local_t, name))

    # ---- motion vocabulary (fromTo only: seek-safe)
    def pop(self, sel, t, sfx=None, scale=0.4, dur=0.42, ease='back.out(2.2)'):
        self.tw(f"tl.fromTo('{sel}', {{opacity: 0, scale: {scale}}}, {{opacity: 1, scale: 1, duration: {dur}, ease: '{ease}'}}, {t});")
        if sfx: self.cue(t + 0.05, sfx)

    def slam(self, sel, t, sfx=None):
        self.tw(f"tl.fromTo('{sel}', {{opacity: 0, scale: 1.7, filter: 'blur(10px)'}}, {{opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.26, ease: 'power3.out'}}, {t});")
        if sfx: self.cue(t + 0.2, sfx)

    def blurin(self, sel, t, sfx=None, dur=0.3):
        self.tw(f"tl.fromTo('{sel}', {{opacity: 0, filter: 'blur(12px)'}}, {{opacity: 1, filter: 'blur(0px)', duration: {dur}, ease: 'power2.out'}}, {t});")
        if sfx: self.cue(t, sfx)

    def rise(self, sel, t, sfx=None, dy=70, dur=0.55):
        self.tw(f"tl.fromTo('{sel}', {{opacity: 0, y: {dy}}}, {{opacity: 1, y: 0, duration: {dur}, ease: 'back.out(1.5)'}}, {t});")
        if sfx: self.cue(t + 0.1, sfx)

    def slide(self, sel, t, sfx=None, dx=420, dur=0.6):
        self.tw(f"tl.fromTo('{sel}', {{opacity: 0, x: {dx}}}, {{opacity: 1, x: 0, duration: {dur}, ease: 'expo.out'}}, {t});")
        if sfx: self.cue(t + 0.08, sfx)

    def reveal(self, sel, t, sfx=None):
        self.tw(f"tl.fromTo('{sel}', {{opacity: 0, scale: 1.3, filter: 'blur(14px)'}}, {{opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.5, ease: 'expo.out'}}, {t});")
        if sfx: self.cue(t, sfx)

    def swap(self, old, new, t, dur=0.3):
        """cross-fade one pose/image into another at t (both elements stacked in the same place)"""
        self.tw(f"tl.fromTo('{new}', {{opacity: 0}}, {{opacity: 1, duration: {dur}}}, {t});")
        self.tw(f"tl.fromTo('{old}', {{opacity: 1}}, {{opacity: 0, duration: {dur}, immediateRender: false}}, {t});")

    def fade(self, sel, t, to=0, dur=0.3):
        self.tw(f"tl.to('{sel}', {{opacity: {to}, duration: {dur}, ease: 'power2.inOut'}}, {t});")

    def beam(self, sel, t, sfx=None):
        self.tw(f"tl.fromTo('{sel}', {{opacity: 0, scaleY: 0, transformOrigin: '50% 0%'}}, {{opacity: 1, scaleY: 1, duration: 0.55, ease: 'power3.out'}}, {t});")
        if sfx: self.cue(t + 0.1, sfx)

    def glow(self, sel, t, stagger=0):
        self.tw(f"tl.fromTo('{sel}', {{filter: 'brightness(1) saturate(1) drop-shadow(0px 0px 0px rgba(255,226,140,0))'}}, "
                f"{{filter: 'brightness(1.12) saturate(1.1) drop-shadow(0px 0px 34px rgba(255,226,140,1))', duration: 0.5, stagger: {stagger}, ease: 'power2.out'}}, {t});")

    def dim(self, sel, t):
        self.tw(f"tl.fromTo('{sel}', {{filter: 'brightness(1) saturate(1) drop-shadow(0px 0px 0px rgba(255,226,140,0))'}}, "
                f"{{filter: 'brightness(0.42) saturate(0.5) drop-shadow(0px 0px 0px rgba(255,226,140,0))', duration: 0.6, ease: 'power2.inOut'}}, {t});")

    def draw(self, sel, t, dur=1.2, sfx='draw'):
        """draw an svg path (pathLength="1" stroke-dasharray="0 1" stroke-linecap="butt")"""
        self.tw(f"tl.fromTo('{sel}', {{strokeDasharray: '0 1'}}, {{strokeDasharray: '1 0', duration: {dur}, ease: 'power2.inOut'}}, {t});")
        if sfx: self.cue(t, sfx)

    def hl(self, sel, t, color='#c0281e'):
        """turn a span red as the word is spoken"""
        self.tw(f"tl.fromTo('{sel}', {{color: '#2b2118'}}, {{color: '{color}', duration: 0.35}}, {t});")

    def drift(self, sel, deg=24):
        """slow constant rotation over the whole shot (rays)"""
        self.tw(f"tl.fromTo('{sel}', {{rotation: 0, opacity: 0.6}}, {{rotation: {deg}, opacity: 1, duration: {self.dur}, ease: 'none'}}, 0);")

    def render(self):
        d = self.dur
        bg = (f'  <img class="bg" id="{self.id}-bg" src="assets/bg/{self.bg}.jpg" alt="" data-layout-ignore />\n'
              f'  <div class="wash" data-layout-ignore></div>') if self.bg else ''
        pan = (f"tl.fromTo('#{self.id}-bg', {{ scale: 1.0, x: 0, y: 0 }}, {{ scale: 1.07, x: -60, y: -12, duration: {d}, ease: 'none' }}, 0);"
               if self.bg else '')
        return f"""<template>
<style>
{COMMON_CSS}
{''.join(self.css)}
</style>
<div id="root" data-composition-id="{self.id}" data-width="1920" data-height="1080">
{bg}
{chr(10).join(self.html)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{pan}
{chr(10).join(self.js)}
window.__timelines["{self.id}"] = tl;
</script>
</template>
"""


# --------------------------------------------------------------------------- element helpers (return html strings)

_RATIO_CACHE = {}


def svg_ratio(src):
    """width/height of video/assets/svg/<src>.svg, read from its width/height or viewBox"""
    if src not in _RATIO_CACHE:
        t = open(os.path.join(VIDEO, 'assets', 'svg', src + '.svg'), encoding='utf-8').read(2000)
        m = re.search(r'viewBox="\s*[-\d.]+\s+[-\d.]+\s+([\d.]+)\s+([\d.]+)', t)
        if not m:
            m = re.search(r'width="([\d.]+)[^"]*"\s+height="([\d.]+)', t)
        _RATIO_CACHE[src] = float(m.group(1)) / float(m.group(2)) if m else 1.0
    return _RATIO_CACHE[src]


def img(id_, src, x, y, h, ratio=None, cls='abs', style='', ignore=True):
    """an SVG this film drew into video/assets/svg; ratio = width/height (read from the file when omitted)"""
    w = round(h * (ratio or svg_ratio(src)))
    ig = ' data-layout-ignore' if ignore else ''
    idattr = f'id="{id_}" ' if id_ else ''
    return f'<img {idattr}class="{cls}" src="assets/svg/{src}.svg" alt="" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}"{ig} />'


# aspect ratios of the 예정론 film's own drawings (only so references/examples run unchanged; a new film draws
# its own svg set and lets img() read the ratio from the file)
R_FIG, R_REC, R_REF, R_PORT, R_CROSS = 200 / 424, 260 / 424, 240 / 424, 600 / 720, 300 / 420
R_SCROLL, R_BIBLE, R_HAND, R_SIGN = 520 / 400, 460 / 340, 360 / 640, 520 / 560


def char(id_, name, x, y, h, style='', flip=False, shadow=True):
    """a character PNG from video/assets/chars (transparent). flip mirrors it via a wrapper."""
    from PIL import Image as _PI
    w0, h0 = _PI.open(os.path.join(VIDEO, 'assets', 'chars', name + '.png')).size
    w = round(h * w0 / h0)
    if flip:
        return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;transform:scaleX(-1)" data-layout-ignore>'
                + char(id_, name, 0, 0, h, style, shadow=shadow) + '</div>')
    sh = 'filter:drop-shadow(0px 8px 14px rgba(0,0,0,.35));' if shadow else ''
    idattr = f'id="{id_}" ' if id_ else ''
    return (f'<img {idattr}class="abs" src="assets/chars/{name}.png" alt="" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;'
            f'{sh}{style}" data-layout-ignore />')


def name_tag(id_, text, x, y, size=54):
    """white oval name badge (main characters)"""
    return f'<div id="{id_}" class="tag" style="left:{x}px;top:{y}px;font-size:{size}px">{text}</div>'


def name_label(id_, text, x, y, size=52):
    """black block label with white text (secondary characters)"""
    return f'<div id="{id_}" class="label" style="left:{x}px;top:{y}px;font-size:{size}px">{text}</div>'


def burst_svg(id_, cx, cy, w, h, text, size=54, fill='#fff'):
    n, pts = 16, []
    for i in range(n * 2):
        a = math.pi * i / n
        r = 1.0 if i % 2 == 0 else 0.74 + 0.06 * ((i * 7) % 3)
        pts.append(f'{w/2 + math.cos(a) * w/2 * r * 0.98:.1f},{h/2 + math.sin(a) * h/2 * r * 0.98:.1f}')
    return (f'<div id="{id_}" class="abs" style="left:{cx - w/2}px;top:{cy - h/2}px;width:{w}px;height:{h}px" data-layout-allow-overlap>'
            f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="position:absolute;left:0;top:0"><polygon points="{" ".join(pts)}" fill="{fill}" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/></svg>'
            f'<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;text-align:center;font-family:BlackHan;font-size:{size}px;color:{INK};line-height:1.15">{text}</div></div>')


def halo(id_, x, y, d, a=0.85):
    return (f'<div id="{id_}" class="abs" style="left:{x}px;top:{y}px;width:{d}px;height:{d}px;border-radius:50%;'
            f'background:radial-gradient(circle, rgba(255,240,180,{a}) 0%, rgba(255,225,150,{a * 0.4:.2f}) 40%, rgba(255,225,150,0) 70%)" data-layout-ignore></div>')


def arrow(id_, x, y, w=170, color=DEEP):
    return (f'<svg id="{id_}" class="abs" style="left:{x}px;top:{y}px" width="{w}" height="90" viewBox="0 0 {w} 90" data-layout-ignore>'
            f'<path d="M 8 45 L {w - 50} 45" stroke="{color}" stroke-width="18" stroke-linecap="round"/>'
            f'<path d="M {w - 62} 12 L {w - 10} 45 L {w - 62} 78 Z" fill="{color}" stroke="{color}" stroke-width="8" stroke-linejoin="round"/></svg>')


def big_line(S, id_, text, top, size, gold=False, width=1920, left=0, font=None):
    """a big outlined line of type, centred in [left, left+width]"""
    f = f'font-family:{font};' if font else ''
    S.add(f'<div class="abs" style="left:{left}px;width:{width}px;top:{top}px;text-align:center"><span id="{id_}" class="big{" gold" if gold else ""}" '
          f'style="display:inline-block;font-size:{size}px;{f}">{text}</span></div>')


def know_flow(S, pre, left, right, ok, size=78):
    """'A -> B' with a check or X: 'A does (not) lead to B'"""
    S.add(f'<div id="{pre}-l" class="titlebox" style="left:110px;top:380px;font-size:{size}px">{left}</div>')
    S.add(arrow(f'{pre}-ar', 800, 420, 230))
    S.add(f'<div id="{pre}-r" class="titlebox" style="left:1100px;top:380px;font-size:{size}px">{right}</div>')
    S.add(img(f'{pre}-m', 'check' if ok else 'xmark', 1600, 180, 220, 1))


def versus(S, pre, left, right, mid='≠', mid_color=RED, y=360, size=76):
    """two boxes with a sign in a fixed centre column (left box at the left edge, right box at the right edge)"""
    S.add(f'<div id="{pre}-l" class="titlebox" style="left:110px;top:{y}px;font-size:{size}px">{left}</div>')
    S.add(f'<div class="abs" style="left:760px;width:400px;top:{y - 20}px;text-align:center"><span id="{pre}-mid" class="big" '
          f'style="display:inline-block;font-size:150px;color:{mid_color}">{mid}</span></div>')
    S.add(f'<div id="{pre}-r" class="titlebox" style="right:110px;top:{y}px;font-size:{size}px">{right}</div>')


def verse_card(id_, x, y, w, h, ref, body, size=56, note=''):
    """quotation / scripture card; wrap words in <span id=...> and S.hl() them as they are read"""
    nt = f'<div style="position:absolute;right:36px;bottom:20px;font-family:Jua;font-size:30px;color:#7a6a55">{note}</div>' if note else ''
    return (f'<div id="{id_}" class="card" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:rgba(250,240,214,.97)">'
            f'<div style="position:absolute;left:0;top:40px;width:{w - 14}px;text-align:center;font-family:BlackHan;font-size:66px;color:#b3261e">{ref}</div>'
            f'<div style="position:absolute;left:{w * 0.16:.0f}px;top:130px;width:{w * 0.68 - 14:.0f}px;height:4px;background:#2b2118;opacity:.25"></div>'
            f'<div style="position:absolute;left:30px;top:165px;width:{w - 74}px;text-align:center;font-family:Jua;font-size:{size}px;color:#2b2118;line-height:1.42">{body}</div>'
            f'{nt}</div>')


def ref_bar(S, id_, text, t, sfx='page'):
    """dark bar at the top: a source / chapter reference"""
    S.add(f'<div class="center" style="top:56px"><span id="{id_}" class="bar" style="font-size:56px">{text}</span></div>')
    S.blurin(f'#{id_}', t, sfx=sfx)


def card(id_, x, y, w, h, icon_html, label, label_size=60, number=None):
    """a white card with an icon on top and a label below (lists of 2-4 items)"""
    num = f'<div style="position:absolute;left:0;top:24px;width:{w - 14}px;text-align:center;font-family:BlackHan;font-size:66px;color:#b3261e">{number}</div>' if number else ''
    top_icon = 110 if number else 30
    return (f'<div id="{id_}" class="card" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{num}'
            f'<div style="position:absolute;left:0;top:{top_icon}px;width:{w - 14}px;height:{h - top_icon - 190}px;display:flex;align-items:flex-end;justify-content:center;overflow:hidden">{icon_html}</div>'
            f'<div style="position:absolute;left:0;top:{h - 170}px;width:{w - 14}px;text-align:center;font-family:BlackHan;font-size:{label_size}px;color:{INK};line-height:1.25">{label}</div></div>')


def inline_img(src, h, ratio):
    """an svg for use inside a card / flex box"""
    return img('', src, 0, 0, h, ratio, cls='abs', style='position:relative')


def inline_char(name, h):
    return char('', name, 0, 0, h, style='position:relative;filter:none', shadow=False)


KEY_SVG = ('<svg width="{w}" height="{h}" viewBox="0 0 320 150"><g stroke="#17171b" stroke-width="9" stroke-linejoin="round">'
           '<circle cx="70" cy="75" r="52" fill="#ffd24d"/><circle cx="70" cy="75" r="20" fill="#fbf4e2"/>'
           '<path d="M 118 62 L 300 62 L 300 88 L 280 88 L 280 120 L 252 120 L 252 88 L 228 88 L 228 110 L 204 110 L 204 88 L 118 88 Z" fill="#ffd24d"/></g></svg>')
CROWN_SVG = ('<svg width="{w}" height="{h}" viewBox="0 0 300 200"><g stroke="#17171b" stroke-width="9" stroke-linejoin="round">'
             '<path d="M 22 175 L 40 55 L 100 115 L 150 22 L 200 115 L 260 55 L 278 175 Z" fill="#ffd24d"/>'
             '<path d="M 22 175 L 278 175 L 278 195 L 22 195 Z" fill="#e0a92a"/>'
             '<circle cx="150" cy="140" r="16" fill="#c8342b"/><circle cx="85" cy="148" r="11" fill="#3d7ed0"/><circle cx="215" cy="148" r="11" fill="#3d7ed0"/></g></svg>')
SHIELD_SVG = ('<svg width="{w}" height="{h}" viewBox="0 0 200 240"><path d="M100 8 L188 40 Q190 160 100 232 Q10 160 12 40 Z" fill="#5a8ed6" stroke="#2b2118" stroke-width="9" stroke-linejoin="round"/>'
              '<path d="M100 50 V190 M56 100 H144" stroke="#fff" stroke-width="22" stroke-linecap="round"/></svg>')
CROSS_SVG = ('<svg width="{w}" height="{h}" viewBox="0 0 300 420"><path d="M120 12 H180 V120 H288 V180 H180 V408 H120 V180 H12 V120 H120 Z" '
             'fill="#6b4226" stroke="#17171b" stroke-width="10" stroke-linejoin="round"/></svg>')
WARN_SVG = ('<svg width="{w}" height="{h}" viewBox="0 0 220 200"><path d="M110 12 L210 188 L10 188 Z" fill="#ffd24d" stroke="#17171b" stroke-width="12" stroke-linejoin="round"/>'
            '<path d="M110 70 L110 128" stroke="#17171b" stroke-width="20" stroke-linecap="round"/><circle cx="110" cy="158" r="12" fill="#17171b"/></svg>')
ICON_RATIO = {'KEY': 150 / 320, 'CROWN': 200 / 300, 'SHIELD': 240 / 200, 'WARN': 200 / 220, 'CROSS': 420 / 300}


def icon(id_, svg, x, y, w, ratio):
    """inline SVG icon (KEY_SVG, CROWN_SVG, SHIELD_SVG, WARN_SVG or your own with {w}/{h})"""
    h = round(w * ratio)
    idattr = f'id="{id_}" ' if id_ else ''
    return f'<div {idattr}class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px" data-layout-ignore>{svg.format(w=w, h=h)}</div>'


def crown(id_, x, y, w):
    return icon(id_, CROWN_SVG, x, y, w, ICON_RATIO['CROWN'])


def round_portrait(id_, name, cx, cy, d, crop_top=-10, scale=1.0):
    """a character PNG cropped into a circle (timelines, small references to people)"""
    from PIL import Image as _PI
    w0, h0 = _PI.open(os.path.join(VIDEO, 'assets', 'chars', name + '.png')).size
    h = round(d * 1.85 * scale)
    w = round(h * w0 / h0)
    return (f'<div id="{id_}" class="abs" style="left:{cx - d // 2}px;top:{cy - d // 2}px;width:{d}px;height:{d}px;border-radius:50%;overflow:hidden;'
            f'border:7px solid {DEEP};background:#f3e9d2" data-layout-ignore>'
            f'<img src="assets/chars/{name}.png" alt="" style="position:absolute;left:{(d - w) // 2}px;top:{crop_top}px;width:{w}px;height:{h}px" /></div>')


def char_pair(S, pre, a, b, enter=True, h=750):
    """two characters facing each other at the left and right edges"""
    S.add(char(f'{pre}-a', a, 60, 1080 - h, h))
    S.add(char(f'{pre}-b', b, 1300, 1080 - h, h))
    if enter:
        S.rise(f'#{pre}-a', 0.1, sfx='whsoft', dy=140)
        S.rise(f'#{pre}-b', 0.25, dy=140)


def contrast_pair(S, pre, sid_a, sid_b, top, bottom, top_icon, bottom_icon, joiner='그러나'):
    """two statements stacked (top: gold box, bottom: white box) joined by a word, each on its own sentence"""
    S.add(f'<div id="{pre}-gi" class="abs" style="left:150px;top:150px;width:220px;height:220px;display:flex;align-items:center;justify-content:center" data-layout-ignore>{top_icon}</div>')
    S.add(f'<div id="{pre}-g" class="titlebox" style="left:420px;top:190px;font-size:74px;background:{GOLD}">{top}</div>')
    S.add(f'<div id="{pre}-but" class="tag" style="left:780px;top:430px;font-size:56px">{joiner}</div>')
    S.add(f'<div id="{pre}-hi" class="abs" style="left:150px;top:540px;width:220px;height:330px;display:flex;align-items:flex-end;justify-content:center" data-layout-ignore>{bottom_icon}</div>')
    S.add(f'<div id="{pre}-h" class="titlebox" style="left:420px;top:600px;font-size:74px">{bottom}</div>')
    S.pop(f'#{pre}-gi', S.k(sid_a), scale=0.5)
    S.slam(f'#{pre}-g', round(S.k(sid_a) + 0.2, 3), sfx='glow')
    S.pop(f'#{pre}-but', S.k(sid_b))
    S.rise(f'#{pre}-hi', round(S.k(sid_b) + 0.1, 3), dy=80)
    S.slam(f'#{pre}-h', round(S.k(sid_b) + 0.35, 3))


# --------------------------------------------------------------------------- shot registry

SHOT_DEFS = []  # (sids, bg, builder)


def shot(sids, bg):
    """@shot([sentence ids], 'background name') -- the shot starts 0.25 s before its first sentence"""
    def deco(fn):
        SHOT_DEFS.append((sids, bg, fn))
        return fn
    return deco


for _f in sorted(glob.glob(os.path.join(WORK, 'scenes', '*.py'))):
    exec(compile(open(_f, encoding='utf-8').read(), _f, 'exec'))


# --------------------------------------------------------------------------- title cards

def _title_html(prefix, size):
    t = CFG.get('title', {'plain': '', 'accent': ''})
    plain, accent = t.get('plain', ''), t.get('accent', '')
    gap = '<span style="display:inline-block;width:46px"></span>' if plain and accent else ''
    return (f'<span id="{prefix}-w1" class="big" style="display:inline-block;font-size:{size}px">{plain}</span>{gap}'
            f'<span id="{prefix}-w2" class="big gold" style="display:inline-block;font-size:{size}px">{accent}</span>')


def _title_icon(prefix):
    ic = CFG.get('title_icon')
    if not ic:
        return ''
    k = ic.upper()
    if k + '_SVG' in globals():
        r = ICON_RATIO.get(k, 0.6)
        w = round(min(280, 260 / r))
        return icon(f'{prefix}-icon', globals()[k + '_SVG'], 960 - w // 2, 140, w, r)
    if os.path.exists(os.path.join(VIDEO, 'assets', 'svg', ic + '.svg')):
        h = 250
        return img(f'{prefix}-icon', ic, 960 - round(h * svg_ratio(ic)) // 2, 120, h)
    return char(f'{prefix}-icon', ic, 960 - 130, 110, 270, shadow=False)


def build_opening(d):
    S = Shot('opening', [], TITLE_BG, 0.0, d)
    S.css.append("#root .rule { position: absolute; left: 660px; width: 600px; height: 6px; top: 676px; background: #ffd24d; border: 3px solid #17171b; border-radius: 4px; }")
    S.add('<div id="op-rays" class="rays" data-layout-ignore></div>')
    S.tw(f"tl.fromTo('#op-rays', {{rotation: -6, opacity: 0.5}}, {{rotation: 10, opacity: 1, duration: {d}, ease: 'none'}}, 0);")
    S.add(halo('op-halo', 760, 40, 400, 0.95))
    S.add(_title_icon('op'))
    S.add(f'<div class="center" style="top:430px">{_title_html("op", 190)}</div>')
    S.add('<div id="op-rule" class="rule" data-layout-ignore></div>')
    S.add('<div id="op-black" class="abs" style="left:0;top:0;width:1920px;height:1080px;background:#000" data-layout-ignore></div>')
    S.add('<div id="op-white" class="abs" style="left:0;top:0;width:1920px;height:1080px;background:#fffaf0" data-layout-ignore></div>')
    S.tw("tl.fromTo('#op-black', {opacity: 1}, {opacity: 0, duration: 0.5, ease: 'power2.out'}, 0);")
    S.pop('#op-halo', 0.25, scale=0.4, dur=0.7, ease='power2.out')
    if CFG.get('title_icon'):
        S.pop('#op-icon', 0.3, scale=0.6, dur=0.6, ease='back.out(1.6)')
    S.blurin('#op-w1', 0.62, dur=0.3)
    S.reveal('#op-w2', 0.95, 'bloom')
    S.tw("tl.fromTo('#op-rule', {scaleX: 0, transformOrigin: '50% 50%'}, {scaleX: 1, duration: 0.5, ease: 'power3.out'}, 1.25);")
    S.tw(f"tl.fromTo('#op-white', {{opacity: 0}}, {{opacity: 1, duration: 0.32, ease: 'power2.in'}}, {round(d - 0.34, 3)});")
    return S


def build_ending(start, end):
    """the title returns over light, then the frame fades to black; everything sits in one wrapper that fades in"""
    S = Shot('ending', [], None, start, end)
    d = S.dur
    bg = TITLE_BG
    S.css.append("#root { background: transparent; } #root #en-all { position: absolute; inset: 0; overflow: hidden; }")
    S.add(f'<div id="en-all" data-layout-ignore><img class="bg" id="en-bg" src="assets/bg/{bg}.jpg" alt="" />'
          '<div class="wash"></div><div id="en-rays" class="rays"></div>'
          f'<div class="center" style="top:430px">{_title_html("en", 170)}</div></div>')
    S.add('<div id="en-black" class="abs" style="left:0;top:0;width:1920px;height:1080px;background:#000" data-layout-ignore></div>')
    S.tw("tl.fromTo('#en-all', {opacity: 0}, {opacity: 1, duration: 0.7, ease: 'power2.out'}, 0);")
    S.tw(f"tl.fromTo('#en-bg', {{scale: 1.0}}, {{scale: 1.05, duration: {d}, ease: 'none'}}, 0);")
    S.tw(f"tl.fromTo('#en-rays', {{rotation: 0}}, {{rotation: 18, duration: {d}, ease: 'none'}}, 0);")
    S.blurin('#en-w1', 0.6, dur=0.4)
    S.reveal('#en-w2', 0.95, 'bloom')
    S.tw(f"tl.fromTo('#en-black', {{opacity: 0}}, {{opacity: 1, duration: 1.4, ease: 'power2.in'}}, {round(d - 1.6, 3)});")
    return S


# --------------------------------------------------------------------------- logo watermark

LOGO_W = CFG.get('logo_width', 314)


def build_logo(shots, t_start, t_end):
    from PIL import Image as _PI
    lw, lh = _PI.open(os.path.join(VIDEO, 'assets', 'chars', 'logo_wm.png')).size
    LOGO_H = round(LOGO_W * lh / lw)
    pos_xy = {'tl': (30, 24), 'tr': (1920 - 30 - LOGO_W, 24)}
    p = os.path.join(WORK, 'logo_plan.json')
    plan = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    js = [f"tl.set('#wm', {{opacity: 0, x: {pos_xy['tl'][0]}, y: {pos_xy['tl'][1]}}}, 0);"]
    cur, t = None, t_start
    for sid, st, en in shots:
        if st >= t_end:
            break
        pos = plan.get(sid, 'tl')
        if pos == cur:
            continue
        t = round(max(st, t_start), 3)
        if cur not in (None, 'hide'):
            js.append(f"tl.to('#wm', {{opacity: 0, duration: 0.2, ease: 'power1.in'}}, {round(max(t - 0.2, 0), 3)});")
        if pos != 'hide':
            x, y = pos_xy[pos]
            js.append(f"tl.set('#wm', {{x: {x}, y: {y}}}, {t});")
            js.append(f"tl.to('#wm', {{opacity: 0.92, duration: {0.6 if cur is None else 0.3}, ease: 'power1.out'}}, {t});")
        cur = pos
    if cur not in (None, 'hide'):
        js.append(f"tl.to('#wm', {{opacity: 0, duration: 0.4, ease: 'power1.in'}}, {round(t_end, 3)});")
    return f"""<template>
<style>
#root {{ position: absolute; inset: 0; pointer-events: none; }}
#root #wm {{ position: absolute; left: 0; top: 0; width: {LOGO_W}px; height: {LOGO_H}px; }}
</style>
<div id="root" data-composition-id="logo" data-width="1920" data-height="1080">
  <img id="wm" src="assets/chars/logo_wm.png" alt="logo" data-layout-ignore />
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["logo"] = tl;
</script>
</template>
"""


# --------------------------------------------------------------------------- captions

# --- caption split points (Korean): never cut between words that belong together
# (a determiner/adverb and its word, a modifier and its noun, a verb and its auxiliary, A와 B),
# prefer cuts after a clause ending (…고, …면, …위해) or after the subject/topic.
_BIND_NEXT = {'한', '두', '세', '네', '다섯', '여섯', '몇', '첫', '여러', '이', '그', '저', '이런', '그런', '저런', '어떤',
              '무슨', '모든', '각', '온', '새', '옛', '다른', '어느', '매', '약', '총', '단', '아주', '매우', '너무', '가장', '더',
              '잘', '안', '못', '꼭', '또', '즉', '곧', '오직', '특히', '마치', '전혀', '결코', '반드시', '미리', '이미',
              '함께', '직접', '서로', '끝까지', '쉽게', '먼저', '다시', '아직', '바로', '참으로', '완전히', '정말', '훨씬', '어떻게', '왜', '누가'}
_BOUND_NOUN = {'수', '수가', '수는', '수도', '것', '것을', '것이', '것은', '것도', '것인지', '것인지는', '것입니다', '것이라고', '때',
               '때에', '때문에', '때문', '때문입니다', '줄', '등', '중', '중에', '뿐', '뿐만', '바', '만큼', '대로', '적', '적이', '듯',
               '데', '데에', '통해', '위해', '대해', '대한', '따라', '향해', '관해', '의해', '앞에서', '안에서', '속에서'}
_ADJ = ('깊은', '좋은', '많은', '작은', '높은', '넓은', '같은', '낮은', '짧은', '옳은', '받은', '믿은', '얻은', '남은', '죽은',
        '젊은', '늙은', '어린', '긴', '큰', '참된', '거룩한', '영원한')
_ADN_END = ('하는', '되는', '있는', '없는', '받는', '받을', '하신', '되신', '계신', '다는', '라는', '하던', '있을', '없을',
            '하실', '되실', '시는', '시던', '셨던', '했던', '았던', '었던', '던', '할', '될', '줄', '갈', '올', '볼', '이를',
            '한', '된', '인', '운', '진', '난', '쓴', '본', '간', '준', '든', '린', '신')
_GOOD = ('고', '며', '면', '서', '지만', '는데', '은데', '위해', '해', '따라', '니다', '니까', '므로', '도록', '다가', '면서',
         '듯이', '처럼', '라도', '든지', '거나', '인지', '는지', '을지', '할지', '될지', '죠', '요', '다')
_TOPIC = ('께서는', '께서', '는', '은', '이', '가')
_PART = ('를', '을', '에', '에서', '에게', '께', '으로', '로', '도', '만', '부터', '까지', '보다')
_AUX_AFTER_GO = ('있', '계', '싶', '말', '나서', '난')
_AUX_AFTER_A = ('주', '줍', '준', '보', '봅', '가', '갑', '간', '오', '옵', '온', '내', '버', '놓', '두')


def _cut_cost(prev, nxt):
    """how bad it is to end a caption line with `prev` and start the next one with `nxt` (negative = good)"""
    p = prev.rstrip('.,?!"\'')
    n = nxt.lstrip('"\'')
    if prev[-1:] in ',.?!':
        return -14
    if (p in _BIND_NEXT or p in ('수', '줄', '것') or p.endswith('의') or p[-1:].isdigit() or n.rstrip('.,?!') in _BOUND_NOUN
            or p.endswith('고') and n.startswith(_AUX_AFTER_GO)
            or p.endswith(('어', '아', '여', '워', '와', '해')) and n.startswith(_AUX_AFTER_A)
            or p.endswith('게') and n.startswith(('하', '되', '만', '여기'))):
        return 40
    if p in _ADJ or p.endswith(('와', '과', '이나')) and len(p) <= 6:
        return 25
    if p.endswith(_GOOD):
        return -10
    if p.endswith(_ADN_END) and not p.endswith(('께서는', '에서는', '에는', '으로는', '로는', '들은', '들을', '인간', '신앙')):
        return 25
    if len(n) <= 3 and n.endswith(_ADN_END) and not n.endswith(_TOPIC):
        return 15                     # 구원에 | 이를 사람들: keeps a relative clause together
    if p.endswith(_TOPIC):
        return -7
    if p.endswith(_PART):
        return -4
    return 6                          # a bare word (구원 | 과정을) is usually mid-phrase


def _balanced(words, limit):
    """split a run of words into near-equal pieces that fit, cutting at the most natural place"""
    text = ' '.join(words)
    if len(text) <= limit or len(words) < 2:
        return [text]
    best, cut = None, 1
    for i in range(1, len(words)):
        a, b = len(' '.join(words[:i])), len(' '.join(words[i:]))
        score = max(a, b) + _cut_cost(words[i - 1], words[i]) * 0.5 + (30 if min(a, b) < 4 else 0)
        if best is None or score < best:
            best, cut = score, i
    return _balanced(words[:cut], limit) + _balanced(words[cut:], limit)


def chunks(text, limit=30):
    """caption groups: break at commas first (a clause never spills into the next caption),
    pack whole short clauses together, split a long clause into balanced halves"""
    clauses, cur = [], []
    for w in text.split(' '):
        cur.append(w)
        if w.endswith(','):
            clauses.append(cur)
            cur = []
    if cur:
        clauses.append(cur)
    out, pack = [], ''
    for c in clauses:
        t = ' '.join(c)
        if len(t) > limit:
            if pack:
                out.append(pack)
                pack = ''
            out += _balanced(c, limit)
        elif not pack:
            pack = t
        elif len(pack) + 1 + len(t) <= limit:
            pack = pack + ' ' + t
        else:
            out.append(pack)
            pack = t
    if pack:
        out.append(pack)
    return out


CAPTION_CSS = {
    # outline: white type with a thick dark stroke (what 예정론 shipped with)
    'outline': ("font-family: 'Pretendard'; font-weight: 800; font-size: 50px; color: #fff; letter-spacing: -0.01em;"
                " -webkit-text-stroke: 10px #111; paint-order: stroke fill; text-shadow: 0 4px 10px rgba(0,0,0,.55);"),
    # box: white type on a translucent dark strip (what the reference channel uses)
    'box': ("font-family: 'Pretendard'; font-weight: 800; font-size: 46px; color: #fff; background: rgba(10,10,14,.58);"
            " padding: 6px 22px 4px; border-radius: 4px;"),
}


def build_captions(sids, total):
    groups = []
    for sid in sids:
        s = SENTS[sid]
        k = 0
        parts = chunks(s['text'], CFG.get('caption_chars', 30))
        starts = []
        for p in parts:
            starts.append(s['chars'][min(k, len(s['chars']) - 1)][0])
            k += sum(1 for c in p if keep(c))
        nxt = SENTS[sid + 1]['start'] if sid + 1 < len(SENTS) else total
        for i, p in enumerate(parts):
            st = starts[i] - 0.08
            en = starts[i + 1] - 0.08 if i + 1 < len(parts) else min(kend(sid) + 0.45, nxt - 0.1)
            groups.append((round(max(st, 0.12), 3), round(min(en, total - 0.05), 3), p))
    html, js = [], []
    for n, (st, en, p) in enumerate(groups):
        html.append(f'<div id="cap{n}" class="cap"><span>{p}</span></div>')
        js.append(f"tl.set('#cap{n}', {{opacity: 1, visibility: 'visible'}}, {st}); tl.set('#cap{n}', {{opacity: 0, visibility: 'hidden'}}, {en});")
    style = CAPTION_CSS.get(CFG.get('caption_style', 'outline'), CAPTION_CSS['outline'])
    return f"""<template>
<style>
@font-face {{ font-family: 'Pretendard'; src: url('assets/fonts/Pretendard-ExtraBold.woff2'); font-weight: 800; }}
#root {{ position: absolute; inset: 0; }}
#root .cap {{ position: absolute; left: 0; width: 1920px; bottom: 74px; text-align: center; opacity: 0; visibility: hidden; overflow: visible; }}
#root .cap span {{ {style} white-space: nowrap; }}
</style>
<div id="root" data-composition-id="captions" data-width="1920" data-height="1080">
{chr(10).join(html)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["captions"] = tl;
</script>
</template>
""", groups


# --------------------------------------------------------------------------- assemble

def _host(cid, start, dur, track, z, kind='graphics'):
    return (f'      <div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{start}" '
            f'data-duration="{dur}" data-track-index="{track}" data-track-kind="{kind}" data-width="1920" data-height="1080" style="z-index:{z}"></div>')


def main():
    comp = os.path.join(VIDEO, 'compositions')
    os.makedirs(comp, exist_ok=True)
    for f in glob.glob(os.path.join(comp, '*.html')):
        os.remove(f)   # stale scenes from a longer earlier build would otherwise linger
    defs = sorted([d for d in SHOT_DEFS if max(d[0]) <= LAST and max(d[0]) < len(SENTS)], key=lambda d: d[0][0])
    missing_bg = sorted({d[1] for d in defs if d[1] and d[1] not in _plates} | ({TITLE_BG} if TITLE_BG and TITLE_BG not in _plates else set()))
    if missing_bg:
        sys.exit(f'background plates missing in video/assets/bg: {missing_bg} -- make them first (make_bg.py or the user images)')
    if not defs:
        sys.exit('no shots registered for these sentences: write work/scenes/*.py first')
    first = OPENING if CFG.get('opening', True) else 0.0
    starts = [first if i == 0 else round(kt(d[0][0]) - 0.25 + START_SHIFT.get(d[0][0], 0.0), 3) for i, d in enumerate(defs)]
    ending = FINAL and CFG.get('ending', True)
    tail = 7.0 if ending else 3.0
    total = round(kend(defs[-1][0][-1]) + tail, 3)
    ends = starts[1:] + [total]
    hosts = []
    if CFG.get('opening', True):
        op = build_opening(OPENING)
        open(os.path.join(comp, 'opening.html'), 'w', encoding='utf-8').write(op.render())
        hosts.append(_host('opening', 0, OPENING, 1, 1))
    for n, ((sids, bg, fn), st, en) in enumerate(zip(defs, starts, ends)):
        S = Shot(f's{n}', sids, bg, st, en)
        fn(S)
        open(os.path.join(comp, f'{S.id}.html'), 'w', encoding='utf-8').write(S.render())
        hosts.append(_host(S.id, st, round(en - st, 3), 1, 1))
    t_end_title = round(kend(defs[-1][0][-1]) + 0.6, 3)
    if ending:
        en = build_ending(t_end_title, total)
        open(os.path.join(comp, 'ending.html'), 'w', encoding='utf-8').write(en.render())
        hosts.append(_host('ending', t_end_title, round(total - t_end_title, 3), 2, 3))
    cap_html, groups = build_captions([i for d in defs for i in d[0]], total)
    open(os.path.join(comp, 'captions.html'), 'w', encoding='utf-8').write(cap_html)
    shot_spans = [(f's{n}', st, en) for n, (st, en) in enumerate(zip(starts, ends))]
    if WITH_LOGO:
        logo_end = round(t_end_title - 0.3, 3) if ending else total
        open(os.path.join(comp, 'logo.html'), 'w', encoding='utf-8').write(build_logo(shot_spans, first, logo_end))
        hosts.append(_host('logo', 0, total, 3, 4))
    hosts.append(_host('captions', 0, total, 2, 5, 'captions'))

    audio = []
    for p in PARTS['parts']:
        if p['start'] >= total:
            continue
        audio.append(f'      <audio id="narration{p["part"]}" class="clip" src="{p["audio"]}" data-start="{p["start"]}" '
                     f'data-duration="{min(p["duration"], round(total - p["start"], 3))}" data-track-index="10" data-volume="{p.get("volume", 1.0)}"></audio>')
    bgm = CFG.get('bgm_file')
    if bgm and os.path.exists(os.path.join(VIDEO, bgm)):
        off = CFG.get('bgm_offset', 0.0)
        under = CFG.get('bgm_volume', 0.13)
        if first > 0:
            # louder under the title, then the same take continues lower under the voice
            audio.append(f'      <audio id="bgm-open" class="clip" src="{bgm}" data-start="0" data-media-start="{off}" data-duration="{first + 0.5}" '
                         f'data-track-index="11" data-volume="{CFG.get("bgm_open_volume", 0.42)}" data-fade-in="0.6" data-fade-out="0.7"></audio>')
        s0 = max(first - 0.2, 0)
        audio.append(f'      <audio id="bgm" class="clip" src="{bgm}" data-start="{s0}" data-media-start="{round(off + s0, 3)}" data-duration="{round(total - s0, 3)}" '
                     f'data-track-index="12" data-volume="{under}" data-fade-in="0.5" data-fade-out="2.5"></audio>')
    kept = []
    for t, name in sorted(CUES):
        if t >= total:
            continue
        if kept and t - kept[-1][0] < MIN_GAP:
            if PRIO.get(name, 2) > PRIO.get(kept[-1][1], 2):
                kept[-1] = (t, name)
            continue
        kept.append((t, name))
    lanes = [0.0] * 4
    for n, (t, name) in enumerate(kept):
        peak, dur, gain = SFX[name]
        st = round(t + 1 / FPS - peak, 3)   # the sound's peak lands one frame after the picture
        if st < 0:
            dur += st
            st = 0
        lane = min(range(4), key=lambda i: lanes[i])
        lanes[lane] = st + dur
        audio.append(f'      <audio id="sfx{n}" class="clip" src="assets/sfx/{name}.wav" data-start="{st}" data-duration="{round(dur, 3)}" data-track-index="{20 + lane}" data-volume="{gain}"></audio>')

    index = f"""<!doctype html>
<html lang="ko">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #000; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1920" data-height="1080">
{chr(10).join(hosts)}
{chr(10).join(audio)}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
    open(os.path.join(VIDEO, 'index.html'), 'w', encoding='utf-8').write(index)
    report = {'shots': [{'id': f's{n}', 'sentences': d[0], 'start': s, 'end': e} for n, (d, s, e) in enumerate(zip(defs, starts, ends))],
              'opening': first, 'ending': [t_end_title, total] if ending else None, 'total': total, 'final': FINAL,
              'last_sentence': LAST, 'cues': kept, 'captions': groups, 'logo': WITH_LOGO}
    json.dump(report, open(os.path.join(WORK, 'build_report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    covered = {i for d in defs for i in d[0]}
    missing = [i for i in range(LAST + 1) if i not in covered]
    print(f'{len(defs)} shots, {len(groups)} caption groups, {len(kept)} sfx, total {total}s, final={FINAL}, logo={WITH_LOGO}')
    if missing:
        print('WARNING sentences without a shot (their captions still play over the previous shot):', missing)


main()
