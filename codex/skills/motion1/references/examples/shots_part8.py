# NOTE: background names (sky_*) are the 예정론 film's own plates; a new film uses its own background set.
# ===================================================================== narration 8 (sentences 111-124)

LIFE = [('life_20', '20세'), ('life_50', '50세'), ('life_old', '마지막')]


def life_line(S, pre, y=560, d=230, xs=(420, 960, 1500), labels=True):
    S.add(f'<svg class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080" data-layout-ignore>'
          f'<path id="{pre}-line" d="M 240 {y} L 1680 {y}" pathLength="1" stroke="#ffe7a8" stroke-width="12" fill="none" stroke-dasharray="1 0"/></svg>')
    for n, ((name, age), x) in enumerate(zip(LIFE, xs)):
        S.add(round_portrait(f'{pre}-p{n}', name, x, y, d, crop_top=-6))
        if labels:
            S.add(f'<div class="abs" style="left:{x - 120}px;top:{y + d // 2 + 14}px;width:240px;text-align:center"><span id="{pre}-a{n}" class="tag" style="position:relative;display:inline-block;font-size:46px">{age}</span></div>')


def chain(S, pre, y=440, keys=None, show_all=False):
    steps = ['미리 아심', '예정', '부르심', '의롭다 하심', '영화롭게 하심']
    x = 110
    for n, w in enumerate(steps):
        width = 92 + 46 * len(w)
        S.add(f'<div id="{pre}-c{n}" class="titlebox" style="left:{x}px;top:{y}px;font-size:46px;{"background:#ffd24d;" if n == 4 else ""}">{w}</div>')
        if n < 4:
            S.add(f'<div id="{pre}-k{n}" class="abs big" style="left:{x + width + 2}px;top:{y - 10}px;font-size:66px;-webkit-text-stroke:9px #17171b;color:#ffd24d">›</div>')
        if show_all:
            pass
        elif keys:
            t = keys[n]
            S.rise(f'#{pre}-c{n}', t, dy=50)
            if n:
                S.pop(f'#{pre}-k{n - 1}', round(t - 0.1, 3))
        x += width + 44


@shot([111], 'sky_gold')
def s_one_life(S):
    S.add('<div class="center" style="top:150px"><span id="p111-t" class="big gold" style="display:inline-block;font-size:130px">한 사람의 인생</span></div>')
    life_line(S, 'p111', y=600, d=220)
    S.blurin('#p111-t', S.k(111, '한 사람의'), sfx='slide', dur=0.4)
    S.tw("tl.fromTo('#p111-line', {strokeDasharray: '0 1'}, {strokeDasharray: '1 0', duration: 1.2, ease: 'power2.inOut'}, 0.2);")
    for n in range(3):
        S.pop(f'#p111-p{n},#p111-a{n}', round(S.k(111, '인생을') + 0.25 * n, 3))


@shot([112], 'sky_heaven')
def s_age20(S):
    S.add(halo('p112-halo', 1120, 80, 700, 0.9))
    S.add(img('p112-cross', 'cross', 1350, 230, 360, R_CROSS))
    S.add(char('p112-p', 'life_20', 200, 300, 780))
    S.add('<div id="p112-t" class="titlebox" style="left:860px;top:640px;font-size:76px;background:#ffd24d">20세 · <span class="red">진심으로 믿고 구원</span></div>')
    S.rise('#p112-p', 0.1, sfx='whsoft', dy=120)
    S.pop('#p112-halo,#p112-cross', S.k(112, '예수님을'), scale=0.5, dur=0.7, ease='power2.out')
    S.glow('#p112-p', S.k(112, '믿고'))
    S.slam('#p112-t', S.k(112, '구원받았습니다'), sfx='glow')


@shot([113], 'sky_storm')
def s_age50(S):
    S.add(char('p113-p50', 'life_50', 120, 300, 780))
    S.add(char('p113-old', 'life_old', 1160, 330, 750, style='opacity:0'))
    S.add('<div id="p113-t1" class="titlebox" style="left:640px;top:170px;font-size:66px;color:#fff;background:#b3261e">50세 · 그리스도를 부인</div>')
    S.add('<div id="p113-t2" class="tag" style="left:1240px;top:330px;font-size:54px">끝까지 돌아오지 않음</div>')
    S.rise('#p113-p50', S.k(113, '오십'), sfx='whsoft', dy=120)
    S.slam('#p113-t1', S.k(113, '부인했고'), sfx='no')
    to = S.k(113, '죽을 때까지')
    S.tw(f"tl.fromTo('#p113-old', {{opacity: 0, y: 60}}, {{opacity: 1, y: 0, duration: 0.6, ease: 'power2.out'}}, {to});")
    S.pop('#p113-t2', S.k(113, '돌아오지'))


@shot([114], 'sky_grey')
def s_lost(S):
    life_line(S, 'p114', y=560, d=240)
    S.tw("tl.fromTo('#p114-p0,#p114-p1,#p114-p2,#p114-a0,#p114-a1,#p114-a2', {opacity: 0}, {opacity: 1, duration: 0.3}, 0.1);")
    marks = [('check', '실제로', '구원'), ('xmark', '배교를', '배교'), ('xmark', '상실할', '구원 상실')]
    for n, ((m, key, label), x) in enumerate(zip(marks, (420, 960, 1500))):
        S.add(img(f'p114-m{n}', m, x + 60, 360, 120, 1))
        S.add(f'<div class="abs" style="left:{x - 160}px;top:250px;width:320px;text-align:center"><span id="p114-l{n}" class="titlebox" style="position:relative;display:inline-block;font-size:50px;{"background:#ffd24d" if n == 0 else "color:#fff;background:#b3261e"}">{label}</span></div>')
        t = S.k(114, key)
        S.pop(f'#p114-m{n}', t, sfx='yes' if n == 0 else ('no' if n == 2 else None))
        S.slam(f'#p114-l{n}', round(t + 0.15, 3))


@shot([115], 'sky_night')
def s_did_he_know(S):
    S.add(halo('p115-halo', 560, -160, 800, 0.8))
    life_line(S, 'p115', y=640, d=200, labels=False)
    S.tw("tl.fromTo('#p115-p0,#p115-p1,#p115-p2', {opacity: 0}, {opacity: 1, duration: 0.3}, 0.1);")
    S.add('<div class="center" style="top:200px"><span id="p115-t" class="titlebox" style="position:relative;display:inline-block;font-size:80px">하나님은 <span class="red">알고 계셨을까?</span></span></div>')
    S.pop('#p115-halo', 0.2, scale=0.5, dur=0.8, ease='power2.out')
    S.slam('#p115-t', S.k(115, '알고'), sfx='lift')


@shot([116], 'sky_heaven')
def s_of_course(S):
    S.add(halo('p116-halo', 460, 40, 1000, 0.7))
    S.add('<div class="center" style="top:330px"><span id="p116-t" class="big gold" style="display:inline-block;font-size:170px">당연히 아셨다</span></div>')
    S.pop('#p116-halo', 0.05, scale=0.5, dur=0.7, ease='power2.out')
    S.tw(f"tl.fromTo('#p116-t', {{opacity: 0, scale: 1.3, filter: 'blur(14px)'}}, {{opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.45, ease: 'expo.out'}}, {S.k(116, '당연히')});")
    S.cue(S.k(116, '당연히'), 'glow')


@shot([117], 'sky_night')
def s_knew_all(S):
    S.add('<div id="p117-arc" class="abs" style="left:240px;top:120px;width:1440px;height:420px;border-radius:50%;'
          'background:radial-gradient(ellipse, rgba(255,236,170,.6) 0%, rgba(255,220,140,.2) 45%, rgba(255,220,140,0) 70%)" data-layout-ignore></div>')
    life_line(S, 'p117', y=600, d=220)
    S.tw("tl.fromTo('#p117-p0,#p117-p1,#p117-p2,#p117-a0,#p117-a1,#p117-a2', {opacity: 0}, {opacity: 1, duration: 0.3}, 0.1);")
    S.add('<div class="center" style="top:110px"><span id="p117-t" class="titlebox" style="position:relative;display:inline-block;font-size:70px;background:#ffd24d">이미 알고 계셨다</span></div>')
    for n, (key, label) in enumerate([('회심할', '회심'), ('배교할', '배교'), ('마지막까지', '돌아오지 않음')]):
        x = (420, 960, 1500)[n]
        S.add(f'<div class="abs" style="left:{x - 170}px;top:330px;width:340px;text-align:center"><span id="p117-l{n}" class="tag" style="position:relative;display:inline-block;font-size:48px">{label}</span></div>')
        t = S.k(117, key)
        S.pop(f'#p117-l{n}', t)
        S.glow(f'#p117-p{n}', t)
    tk = S.k(117, '이미')
    S.pop('#p117-arc', round(tk - 0.2, 3), scale=0.6, dur=0.8, ease='power2.out')
    S.slam('#p117-t', tk, sfx='glow')


@shot([118], 'sky_heaven')
def s_unchanged(S):
    know_flow(S, 'p118', '처음부터<br><span class="gold" style="-webkit-text-stroke:3px #2b2118">모든 것을 아심</span>', '예지가<br><span class="red">변경될 이유</span>', False, size=72)
    S.slam('#p118-l', S.k(118, '처음부터'))
    S.pop('#p118-ar', round(S.k(118, '하나님의 예지가') - 0.2, 3))
    S.slam('#p118-r', S.k(118, '변경될'))
    S.pop('#p118-m', S.k(118, '없습니다'), sfx='no')


@shot([119], 'sky_gold')
def s_golden_chain(S):
    ref_bar(S, 'p119-ref', '로마서 8장 29-30절', S.k(119, '로마서'))
    S.add('<div class="center" style="top:200px"><span id="p119-s" class="tag" style="position:relative;display:inline-block;font-size:52px">구원의 사슬</span></div>')
    S.pop('#p119-s', round(S.k(119, '로마서') + 0.4, 3))
    keys = [S.k(119, '미리 아시고'), S.k(119, '예정하신'), S.k(119, '부르시고'), S.k(119, '의롭다'), S.k(119, '영화롭게')]
    chain(S, 'p119', y=470, keys=keys)
    S.cue(keys[4], 'glow')


@shot([120], 'sky_gold')
def s_completed(S):
    chain(S, 'p120', y=300, show_all=True)
    S.add('<svg id="p120-br" class="abs" style="left:110px;top:420px" width="1700" height="90" viewBox="0 0 1780 90" preserveAspectRatio="none" data-layout-ignore>'
          '<path d="M 10 10 Q 10 45 60 45 L 840 45 Q 890 45 890 80 Q 890 45 940 45 L 1720 45 Q 1770 45 1770 10" fill="none" stroke="#17171b" stroke-width="10" stroke-linecap="round"/></svg>')
    S.add('<div class="center" style="top:560px"><span id="p120-t" class="titlebox" style="position:relative;display:inline-block;font-size:66px">최종적으로 구원에 이를 사람들의<br><span class="red">완성된 구원 과정</span></span></div>')
    S.tw(f"tl.fromTo('#p120-br', {{opacity: 0, scaleX: 0.2, transformOrigin: '50% 50%'}}, {{opacity: 1, scaleX: 1, duration: 0.5, ease: 'power3.out'}}, {S.k(120, '최종적으로')});")
    S.slam('#p120-t', round(S.k(120, '최종적으로') + 0.4, 3), sfx='slide')


@shot([121], 'sky_heaven')
def s_glorify(S):
    S.add('<svg class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080" data-layout-ignore>'
          '<path id="p121-path" d="M 110 820 C 520 880, 700 620, 1040 670 S 1420 580, 1560 540" pathLength="1" fill="none" '
          'stroke="#c9a24a" stroke-width="14" stroke-linecap="butt" stroke-dasharray="0 1" /></svg>')
    S.add(halo('p121-halo', 1290, 0, 640, 0.95))
    S.add(crown('p121-crown', 1490, 230, 240))
    pts = [(300, 848), (640, 756), (960, 670), (1270, 635)]
    for n, (x, y) in enumerate(pts):
        S.add(img(f'p121-f{n}', 'fig_right', x - 50, y - 210, 212, R_FIG, cls='fig'))
    S.add('<div id="p121-a" class="tag" style="left:360px;top:420px;font-size:52px">끝까지 믿음을 지킨 사람들</div>')
    S.add('<div id="p121-b" class="titlebox" style="left:1000px;top:110px;font-size:62px;background:#ffd24d">그리스도 안에서 <span class="red">영화롭게</span></div>')
    S.tw("tl.fromTo('#p121-path', {strokeDasharray: '0 1'}, {strokeDasharray: '1 0', duration: 1.6, ease: 'power2.inOut'}, 0.1);")
    for n in range(4):
        S.pop(f'#p121-f{n}', round(0.35 + 0.3 * n, 3))
    S.pop('#p121-a', S.k(121, '끝까지'))
    S.pop('#p121-halo,#p121-crown', S.k(121, '영원한'), scale=0.4, dur=0.7, ease='back.out(1.6)')
    tg = S.k(121, '영화롭게')
    S.slam('#p121-b', tg, sfx='glow')
    S.glow('#p121-f0,#p121-f1,#p121-f2,#p121-f3', round(tg + 0.2, 3), stagger=0.1)


@shot([122], 'sky_grey')
def s_possible(S):
    S.add(round_portrait('p122-a', 'life_20', 480, 470, 300))
    S.add(round_portrait('p122-b', 'life_50', 1440, 470, 300))
    S.add(arrow('p122-ar', 760, 425, 400, color='#b3261e'))
    S.add('<div id="p122-la" class="tag" style="left:300px;top:660px;font-size:52px">의롭다 하심을 받음</div>')
    S.add('<div id="p122-lb" class="tag" style="left:1340px;top:660px;font-size:52px">배교</div>')
    S.add('<div class="center" style="top:120px"><span id="p122-t" class="titlebox" style="position:relative;display:inline-block;font-size:66px">이 가능성까지 <span class="red">부정할 필요는 없다</span></span></div>')
    S.pop('#p122-a', S.k(122, '의롭다'))
    S.pop('#p122-la', round(S.k(122, '의롭다') + 0.2, 3))
    S.pop('#p122-ar', round(S.k(122, '배교한') - 0.2, 3))
    S.pop('#p122-b', S.k(122, '배교한'))
    S.pop('#p122-lb', round(S.k(122, '배교한') + 0.2, 3))
    S.slam('#p122-t', S.k(122, '가능성까지'), sfx='slide')


@shot([123], 'sky_heaven')
def s_two_levels(S):
    S.add(img('p123-scroll', 'scroll', 140, 150, 300, 520 / 400))
    S.add('<div id="p123-a" class="titlebox" style="left:600px;top:200px;font-size:68px;background:#ffd24d">하나님의 최종 구원 계획 : <span class="red">변하지 않음</span></div>')
    S.add('<div class="abs" style="left:140px;top:500px;width:1640px;height:6px;background:#17171b;opacity:.35" data-layout-ignore></div>')
    S.add(img('p123-yes', 'fig_receive', 160, 560, 380, R_REC, cls='fig'))
    S.add(img('p123-no', 'fig_refuse', 460, 560, 380, R_REF, cls='fig'))
    S.add('<div id="p123-b" class="titlebox" style="left:760px;top:640px;font-size:66px">인간 : 역사 속에서<br>믿음을 <span class="red">선택하거나 버림</span></div>')
    S.rise('#p123-scroll', 0.1, dy=60)
    S.slam('#p123-a', S.k(123, '변하지'), sfx='thump')
    tm = S.k(123, '인간은')
    S.rise('#p123-yes', tm, dy=100)
    S.rise('#p123-no', round(tm + 0.15, 3), dy=100)
    S.slam('#p123-b', round(S.k(123, '인간은') + 0.35, 3))


@shot([124], 'sky_gold')
def s_no_contradiction(S):
    S.add(char('p124-nar', 'narrator_warm', 1380, 330, 750))
    S.rise('#p124-nar', 0.1, dy=140)
    S.add('<div id="p124-a" class="titlebox" style="left:110px;top:250px;font-size:66px;background:#ffd24d">변하지 않는 계획</div>')
    S.add('<div id="p124-b" class="titlebox" style="left:700px;top:250px;font-size:66px">실제적인 선택</div>')
    S.add(burst_svg('p124-clash', 660, 600, 400, 240, '모순?', 72, fill='#ffe14d'))
    S.add(img('p124-x', 'xmark', 790, 480, 140, 1))
    S.pop('#p124-a,#p124-b', 0.15)
    S.pop('#p124-clash', S.k(124, '모순되는'), scale=0.2)
    S.pop('#p124-x', S.k(124, '아닙니다'), sfx='no')
