# NOTE: background names (sky_*) are the 예정론 film's own plates; a new film uses its own background set.
# ===================================================================== narration 6 (sentences 77-89)

CROWN_SVG = ('<svg width="{w}" height="{h}" viewBox="0 0 300 200"><g stroke="#17171b" stroke-width="9" stroke-linejoin="round">'
             '<path d="M 22 175 L 40 55 L 100 115 L 150 22 L 200 115 L 260 55 L 278 175 Z" fill="#ffd24d"/>'
             '<path d="M 22 175 L 278 175 L 278 195 L 22 195 Z" fill="#e0a92a"/>'
             '<circle cx="150" cy="140" r="16" fill="#c8342b"/><circle cx="85" cy="148" r="11" fill="#3d7ed0"/><circle cx="215" cy="148" r="11" fill="#3d7ed0"/></g></svg>')


def crown(id_, x, y, w):
    h = round(w * 200 / 300)
    return f'<div id="{id_}" class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px" data-layout-ignore>{CROWN_SVG.format(w=w, h=h)}</div>'


def round_portrait(id_, name, cx, cy, d, crop_top=-10, scale=1.0):
    h = round(d * 1.85 * scale)
    w = round(h * 1086 / 1448)
    return (f'<div id="{id_}" class="abs" style="left:{cx - d // 2}px;top:{cy - d // 2}px;width:{d}px;height:{d}px;border-radius:50%;overflow:hidden;'
            f'border:7px solid #17171b;background:#f3e9d2" data-layout-ignore>'
            f'<img src="assets/chars/{name}.png" alt="" style="position:absolute;left:{(d - w) // 2}px;top:{crop_top}px;width:{w}px;height:{h}px" /></div>')


@shot([77], 'sky_storm')
def s_q2(S):
    S.add(char('p77-obj', 'objector_ask', 80, 330, 750))
    S.rise('#p77-obj', 0.1, sfx='whsoft', dy=140)
    S.add('<div id="p77-q" class="abs big red" style="left:1100px;top:150px;font-size:330px">?</div>')
    S.add('<div id="p77-t" class="titlebox" style="left:850px;top:620px;font-size:88px">또 하나의 질문</div>')
    tq = S.k(77, '질문이')
    S.slam('#p77-q', tq, sfx='lift')
    S.blurin('#p77-t', round(S.k(77, '또 하나의'), 3))


@shot([78], 'sky_storm')
def s_sovereignty_limited(S):
    S.add(char('p78-obj', 'objector_doubt', 80, 330, 750))
    S.add('<div id="p78-b" class="bubble tail-bl" style="left:700px;top:180px;font-size:62px;text-align:left;line-height:1.35">'
          '은혜를 거절할 수 있다면,<br>하나님의 <span id="p78-h" style="color:#2b2118">주권</span>이<br>제한되는 것일까요?</div>')
    S.add(crown('p78-crown', 1250, 640, 300))
    S.pop('#p78-b', S.k(78, '인간이'))
    S.tw(f"tl.fromTo('#p78-h', {{color: '#2b2118'}}, {{color: '#c0281e', duration: 0.35}}, {S.k(78, '주권이')});")
    S.pop('#p78-crown', S.k(78, '주권이'), sfx='glow')
    S.tw(f"tl.fromTo('#p78-crown', {{filter: 'grayscale(0) brightness(1)'}}, {{filter: 'grayscale(0.8) brightness(0.7)', duration: 0.6}}, {S.k(78, '제한되는')});")


@shot([79], 'sky_gold')
def s_not_so(S):
    S.add(char('p79-nar', 'narrator_point', 1340, 330, 750))
    S.rise('#p79-nar', 0.1, dy=140)
    S.add(crown('p79-crown', 460, 170, 360))
    S.add('<div class="abs" style="left:0;width:1300px;top:500px;text-align:center"><span id="p79-t" class="titlebox" style="position:relative;display:inline-block;font-size:86px">그렇지 <span class="red">않습니다</span></span></div>')
    S.pop('#p79-crown', 0.2, sfx='glow')
    S.slam('#p79-t', S.k(79, '그렇지'))


@shot([80], 'sky_grey')
def s_puppet_only(S):
    S.add(crown('p80-crown', 810, 40, 300))
    xs = [310, 660, 1010, 1360]
    lines = ''.join(f'<path id="p80-s{n}" d="M 960 230 L {x + 100} 560" pathLength="1" stroke="#8a8f99" stroke-width="5" fill="none" stroke-dasharray="0 1"/>' for n, x in enumerate(xs))
    S.add(f'<svg class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080" data-layout-ignore>{lines}</svg>')
    for n, x in enumerate(xs):
        S.add(img(f'p80-f{n}', 'fig_front', x, 560, 420, R_FIG, cls='fig'))
    S.add('<div id="p80-t" class="titlebox" style="left:90px;top:290px;font-size:66px">모든 선택을<br><span class="red">직접 결정</span>하는<br>방식으로만?</div>')
    S.pop('#p80-crown', 0.1)
    S.tw("tl.fromTo('#p80-f0,#p80-f1,#p80-f2,#p80-f3', {opacity: 0, y: 80}, {opacity: 1, y: 0, duration: 0.4, ease: 'back.out(1.6)', stagger: 0.08}, 0.2);")
    tm = S.k(80, '모든 선택을')
    S.tw(f"tl.fromTo('#p80-s0,#p80-s1,#p80-s2,#p80-s3', {{strokeDasharray: '0 1'}}, {{strokeDasharray: '1 0', duration: 0.7, ease: 'power2.out', stagger: 0.08}}, {tm});")
    S.cue(tm, 'draw')
    S.slam('#p80-t', S.k(80, '직접 결정'))
    S.tw(f"tl.to('#p80-f0,#p80-f1,#p80-f2,#p80-f3', {{y: -24, duration: 0.35, ease: 'power2.inOut', yoyo: true, repeat: 1, stagger: 0.06}}, {S.k(80, '방식으로만')});")
    S.cue(S.k(80, '행사되어야'), 'lift')


@shot([81], 'sky_heaven')
def s_converge(S):
    goal = (1600, 450)
    starts = [(330, 240), (330, 470), (330, 700), (330, 900)]
    paths = ''.join(
        f'<path id="p81-p{n}" d="M {x + 60} {y} C {700 + 120 * ((n % 2) * 2 - 1)} {y + (220 if n < 2 else -260)}, {1150} {goal[1] + (n - 1.5) * 160}, {goal[0] - 40} {goal[1]}" '
        f'pathLength="1" fill="none" stroke="#2b2118" stroke-width="9" stroke-dasharray="0 1" stroke-linecap="butt"/>'
        for n, (x, y) in enumerate(starts))
    S.add(f'<svg class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080" data-layout-ignore>{paths}</svg>')
    for n, (x, y) in enumerate(starts):
        S.add(img(f'p81-f{n}', 'fig_right', x - 60, y - 140, 170, R_FIG, cls='fig'))
    S.add(halo('p81-halo', goal[0] - 230, goal[1] - 230, 460, 0.95))
    S.add(crown('p81-crown', goal[0] - 95, goal[1] - 70, 190))
    S.add('<div id="p81-a" class="tag" style="left:560px;top:120px;font-size:54px">자유로운 선택</div>')
    S.add('<div id="p81-b" class="titlebox" style="left:1340px;top:690px;font-size:64px;background:#ffd24d">뜻을 이루심</div>')
    S.tw("tl.fromTo('#p81-f0,#p81-f1,#p81-f2,#p81-f3', {opacity: 0, x: -60}, {opacity: 1, x: 0, duration: 0.4, ease: 'power2.out', stagger: 0.08}, 0.1);")
    ta = S.k(81, '자유로운')
    S.tw(f"tl.fromTo('#p81-p0,#p81-p1,#p81-p2,#p81-p3', {{strokeDasharray: '0 1'}}, {{strokeDasharray: '1 0', duration: 1.4, ease: 'power2.inOut', stagger: 0.12}}, {ta});")
    S.cue(ta, 'draw')
    S.pop('#p81-a', round(ta + 0.2, 3))
    tg = S.k(81, '뜻을')
    S.pop('#p81-halo,#p81-crown', round(tg - 0.2, 3), scale=0.4, dur=0.7, ease='back.out(1.6)')
    S.slam('#p81-b', tg, sfx='glow')


@shot([82], 'sky_heaven')
def s_created_free(S):
    S.add('<div id="p82-beam" class="beam" style="left:800px;top:-60px;width:320px;height:1060px" data-layout-ignore></div>')
    S.add(img('p82-hand', 'hand_down', 802, -170, 520, 360 / 640))
    S.add(img('p82-f', 'fig_happy', 860, 560, 440, R_FIG, cls='fig'))
    S.add('<div id="p82-t1" class="tag" style="left:200px;top:640px;font-size:56px">자유의지를 가진 인간</div>')
    S.add('<div id="p82-t2" class="titlebox" style="left:1180px;top:250px;font-size:72px;background:#ffd24d">완벽하게 아심</div>')
    S.tw(f"tl.fromTo('#p82-hand', {{y: -480}}, {{y: 0, duration: 0.9, ease: 'power3.out'}}, 0.1);")
    S.beam('#p82-beam', 0.4)
    tc = S.k(82, '창조하셨고')
    S.tw(f"tl.fromTo('#p82-f', {{opacity: 0, scale: 0.2}}, {{opacity: 1, scale: 1, duration: 0.6, ease: 'back.out(1.8)'}}, {round(tc - 0.3, 3)});")
    S.cue(round(tc - 0.3, 3), 'glow')
    S.pop('#p82-t1', S.k(82, '자유의지를'))
    S.slam('#p82-t2', S.k(82, '완벽하게'))


@shot([83], 'sky_night')
def s_history(S):
    S.add('<svg class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080" data-layout-ignore>'
          '<path id="p83-line" d="M 120 760 C 500 820, 760 560, 1080 600 S 1480 420, 1640 380" pathLength="1" fill="none" stroke="#ffe7a8" stroke-width="12" stroke-dasharray="0 1" stroke-linecap="butt"/></svg>')
    pts = [(300, 790, 'augustine_base'), (640, 690, 'calvin_base'), (960, 600, 'arminius_base'), (1280, 520, 'wesley_base')]
    for n, (x, y, name) in enumerate(pts):
        S.add(round_portrait(f'p83-p{n}', name, x, y - 120, 170))
    S.add(halo('p83-halo', 1450, 120, 420, 0.95))
    S.add(crown('p83-crown', 1580, 250, 160))
    S.add('<div id="p83-t" class="titlebox" style="left:110px;top:90px;font-size:70px">모든 역사 속에서 <span class="red">목적을 이루심</span></div>')
    S.tw("tl.fromTo('#p83-line', {strokeDasharray: '0 1'}, {strokeDasharray: '1 0', duration: 2.0, ease: 'power2.inOut'}, 0.1);")
    for n in range(4):
        S.pop(f'#p83-p{n}', round(0.4 + 0.4 * n, 3))
    S.cue(0.15, 'draw')
    S.blurin('#p83-t', S.k(83, '모든 역사'))
    S.pop('#p83-halo,#p83-crown', S.k(83, '목적을'), sfx='glow', scale=0.4, dur=0.7, ease='back.out(1.6)')


@shot([84], 'sky_gold')
def s_rom9(S):
    S.add(char('p84-paul', 'paul_write', 70, 300, 780))
    S.add('<div id="p84-pt" class="tag" style="left:300px;top:880px">바울</div>')
    S.rise('#p84-paul', 0.1, sfx='whsoft', dy=120)
    S.pop('#p84-pt', 0.45)
    S.add(verse_card('p84-card', 790, 200, 1010, 600, '로마서 9장 16절',
                     '"그런즉 원하는 자로 인함도 아니요<br><span id="p84-h1">달음박질하는 자로 인함도 아니요</span><br>오직 <span id="p84-h2">긍휼히 여기시는 하나님</span>으로<br>말미암음이니라"', 54))
    S.rise('#p84-card', S.k(84, '로마서'), sfx='page', dy=80)
    hl(S, '#p84-h1', S.k(84, '노력이나'))
    hl(S, '#p84-h2', S.k(84, '긍휼에'))


@shot([85], 'sky_gold')
def s_admit(S):
    S.add(char('p85-nar', 'narrator_warm', 1340, 330, 750))
    S.rise('#p85-nar', 0.1, dy=140)
    S.add('<div class="abs" style="left:0;width:1300px;top:380px;text-align:center"><span id="p85-t" class="titlebox" style="position:relative;display:inline-block;font-size:96px">저도 <span class="red">인정합니다</span></span></div>')
    S.add(img('p85-ok', 'check', 1040, 230, 170, 1))
    S.slam('#p85-t', S.k(85, '인정합니다'))
    S.pop('#p85-ok', round(S.k(85, '인정합니다') + 0.2, 3), sfx='yes')


@shot([86], 'sky_grey')
def s_mercy_not_deny(S):
    know_flow(S, 'p86', '<span class="gold" style="-webkit-text-stroke:3px #2b2118">긍휼</span> =<br>구원의 근거', '자유로운 믿음까지<br><span class="red">부정</span>', False)
    S.slam('#p86-l', S.k(86, '긍휼이'))
    S.pop('#p86-ar', round(S.k(86, '인간의') - 0.2, 3))
    S.slam('#p86-r', S.k(86, '부정한다는'))
    S.pop('#p86-m', S.k(86, '아닙니다'), sfx='no')


@shot([87], 'sky_gold')
def s_john644(S):
    S.add(char('p87-j', 'jesus_teach', 1200, 300, 780))
    S.rise('#p87-j', 0.1, sfx='whsoft', dy=120)
    S.add(verse_card('p87-card', 100, 190, 1060, 640, '요한복음 6장 44절',
                     '"나를 보내신 아버지께서<br><span id="p87-h1">이끌지 아니하시면</span><br><span id="p87-h2">아무라도 내게 올 수 없으니</span><br>오는 그를 내가<br>마지막 날에 다시 살리리라"', 54))
    S.rise('#p87-card', S.k(87, '요한복음'), sfx='page', dy=80)
    hl(S, '#p87-h1', S.k(87, '이끌지'))
    hl(S, '#p87-h2', S.k(87, '아무도'))


@shot([88], 'sky_grey')
def s_drawing(S):
    versus(S, 'p88', '이끄심이<br><span class="red">반드시 필요</span>', '이끄심을<br><span class="red">거절할 수 없다</span>', size=74)
    S.add(img('p88-ok', 'check', 520, 160, 160, 1))
    S.add('<div class="center" style="top:760px"><span id="p88-t" class="tag" style="position:relative;display:inline-block;font-size:60px">동일한 주장이 아닙니다</span></div>')
    S.slam('#p88-l', S.k(88, '이끄심이'))
    S.pop('#p88-ok', round(S.k(88, '필요하다는') + 0.3, 3), sfx='yes')
    S.slam('#p88-r', S.k(88, '거절할 수'))
    S.pop('#p88-mid', round(S.k(88, '거절할 수') + 0.5, 3))
    S.pop('#p88-t', S.k(88, '동일한'))


@shot([89], 'sky_heaven')
def s_no_clash(S):
    S.add(char('p89-nar', 'narrator_warm', 1380, 330, 750))
    S.rise('#p89-nar', 0.1, dy=140)
    S.add(crown('p89-crown', 190, 160, 220))
    S.add('<div id="p89-a" class="titlebox" style="left:110px;top:330px;font-size:76px;background:#ffd24d">하나님의 주권</div>')
    S.add('<div id="p89-b" class="titlebox" style="left:820px;top:330px;font-size:76px">인간의 <span class="red">자유</span></div>')
    S.add(burst_svg('p89-clash', 690, 680, 360, 220, '충돌?', 64, fill='#ffe14d'))
    S.add(img('p89-x', 'xmark', 800, 560, 130, 1))
    S.add('<div class="abs" style="left:0;width:1380px;top:815px;text-align:center"><span id="p89-t" class="tag" style="position:relative;display:inline-block;font-size:58px;background:#fff7e0">함께 갈 수 있다</span></div>')
    S.slam('#p89-a', S.k(89, '주권과'))
    S.pop('#p89-crown', round(S.k(89, '주권과') + 0.2, 3))
    S.slam('#p89-b', S.k(89, '자유가'))
    S.pop('#p89-clash', S.k(89, '충돌하는'), scale=0.2)
    tx = S.k(89, '아니라고')
    S.pop('#p89-x', tx, sfx='no')
    S.pop('#p89-t', round(tx + 0.3, 3))
