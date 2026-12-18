# NOTE: background names (sky_*) are the 예정론 film's own plates; a new film uses its own background set.
# ===================================================================== narration 1 (sentences 0-12)
# (예정론 example; uses the old calvin/arminius SVGs which were later replaced by character PNGs)

@shot([0], 'sky_heaven')
def s_intro(S):
    xs = [70 + 255 * i for i in range(7)]
    chosen = [1, 4, 5]
    for i in chosen:
        S.add(f'<div id="s0-beam{i}" class="beam" style="left:{xs[i] + 111 - 95}px;top:-60px;width:190px;height:1060px" data-layout-ignore></div>')
    for i, x in enumerate(xs):
        S.add(img(f's0-f{i}', 'fig_front', x, 600, 470, R_FIG, cls='fig'))
        if i in chosen:
            S.add(img(f's0-u{i}', 'fig_up', x, 600, 470, R_FIG, cls='fig', style='opacity:0'))
    order = [3, 2, 4, 1, 5, 0, 6]
    for n, i in enumerate(order):
        S.pop(f'#s0-f{i}', round(0.2 + 0.42 * n, 3), sfx=None)
    t1 = S.k(0, '구원받고')
    for n, i in enumerate(chosen):
        S.beam(f'#s0-beam{i}', round(t1 + 0.08 * n, 3), sfx='glow' if n == 0 else None)
        S.tw(f"tl.fromTo('#s0-u{i}', {{opacity: 0}}, {{opacity: 1, duration: 0.25}}, {round(t1 + 0.25 + 0.08 * n, 3)});")
        S.tw(f"tl.fromTo('#s0-f{i}', {{opacity: 1}}, {{opacity: 0, duration: 0.25, immediateRender: false}}, {round(t1 + 0.25 + 0.08 * n, 3)});")
    S.glow(','.join(f'#s0-u{i}' for i in chosen), round(t1 + 0.3, 3), stagger=0.08)
    S.dim(','.join(f'#s0-f{i}' for i in range(7) if i not in chosen), S.k(0, '구원받지 못할지'))
    S.add('<div id="s0-q" class="abs big" style="left:1530px;top:40px;font-size:360px">?</div>')
    S.slam('#s0-q', S.k(0, '정해'), sfx='thump')


@shot([1], 'sky_gold')
def s_meaning(S):
    S.add(img('s1-post', 'signpost', 1120, 300, 620, 520 / 560))
    sc = 620 / 560
    S.add(f'<div id="s1-b1" class="abs" style="left:{1120 + 395 * sc - 130:.0f}px;top:{300 + 125 * sc - 40:.0f}px;width:260px;text-align:center;font-family:Jua;font-size:62px;color:{INK}">믿음?</div>')
    S.add(f'<div id="s1-b2" class="abs" style="left:{1120 + 125 * sc - 130:.0f}px;top:{300 + 245 * sc - 40:.0f}px;width:260px;text-align:center;font-family:Jua;font-size:62px;color:{INK}">선택?</div>')
    S.add(img('s1-fig', 'fig_think', 330, 410, 660, R_FIG, cls='fig'))
    S.add('<div id="s1-d1" class="dot" style="left:520px;top:372px;width:26px;height:26px"></div>')
    S.add('<div id="s1-d2" class="dot" style="left:548px;top:318px;width:40px;height:40px"></div>')
    S.add('<div id="s1-t" class="think" style="left:420px;top:110px">의미가 있을까?</div>')
    S.pop('#s1-fig', 0.1, sfx=None)
    S.pop('#s1-post', 0.3, sfx=None)
    S.pop('#s1-b1', S.k(1, '믿음'), sfx=None)
    S.pop('#s1-b2', S.k(1, '선택'), sfx=None)
    tq = S.k(1, '의미')
    S.pop('#s1-d1', tq)
    S.pop('#s1-d2', round(tq + 0.08, 3))
    S.pop('#s1-t', round(tq + 0.16, 3), sfx='lift')


@shot([2], 'sky_red')
def s_debate(S):
    S.add('<div class="center" style="top:56px"><span id="s2-bar" class="bar" style="font-size:60px">기독교 역사 속 오랜 논쟁</span></div>')
    people = [('augustine_base', '아우구스티누스', '5세기'), ('calvin_base', '칼빈', '16세기'),
              ('arminius_base', '아르미니우스', '17세기'), ('wesley_base', '웨슬리', '18세기')]
    t0 = S.k(2)
    for n, (img_, name, cen) in enumerate(people):
        cx = 245 + 477 * n
        S.add(char(f's2-p{n}', img_, cx - 210, 520, 560))
        S.add(f'<div class="abs" style="left:{cx - 160}px;top:430px;width:320px;text-align:center"><span id="s2-c{n}" class="tag" style="position:relative;display:inline-block;font-size:44px;border-radius:30px">{cen}</span></div>')
        S.add(f'<div class="abs" style="left:{cx - 200}px;top:880px;width:400px;text-align:center"><span id="s2-n{n}" class="tag" style="position:relative;display:inline-block;font-size:40px">{name}</span></div>')
        t = round(t0 + 0.15 + 0.75 * n, 3)
        S.rise(f'#s2-p{n}', t, sfx='whsoft' if n == 0 else None, dy=120)
        S.pop(f'#s2-c{n},#s2-n{n}', round(t + 0.25, 3))
    S.blurin('#s2-bar', S.k(2, '오랫동안'), sfx='slide')


@shot([3], 'sky_grey')
def s_two(S):
    S.add('<div class="center" style="top:70px"><span id="s3-t" class="big" style="display:inline-block;font-size:120px">두 가지 입장</span></div>')
    S.blurin('#s3-t', 0.12, sfx='slide')
    for n, (x, num) in enumerate([(330, '1'), (1030, '2')]):
        S.add(f'<div id="s3-c{n}" class="card" style="left:{x}px;top:290px;width:560px;height:560px">'
              f'<div style="position:absolute;left:105px;top:60px;width:340px;height:340px;border-radius:50%;background:#F4B63F;border:8px solid {INK}"></div>'
              f'<div style="position:absolute;left:0;top:70px;width:546px;text-align:center;font-family:BlackHan;font-size:260px;color:{INK};line-height:1.2">{num}</div>'
              f'<div style="position:absolute;left:0;top:428px;width:546px;text-align:center;font-family:Jua;font-size:62px;color:{INK}">{["첫 번째 입장", "두 번째 입장"][n]}</div></div>')
    S.rise('#s3-c0', S.k(3, '두'), sfx='bookplace')
    S.rise('#s3-c1', S.k(3, '입장'), sfx=None)


def calvin(S, pre, animate, pose='calvin_base'):
    S.add(char(f'{pre}-cal', pose, 1180, 270, 810))
    S.add(f'<div id="{pre}-calt" class="tag" style="left:1400px;top:870px">칼빈</div>')
    if animate:
        S.slide(f'#{pre}-cal', 0.1, sfx='whsoft')
        S.pop(f'#{pre}-calt', 0.5)


@shot([4], 'sky_grey')
def s_calvin(S):
    calvin(S, 's4', True)
    S.add('<div id="s4-box" class="titlebox" style="left:110px;top:290px;font-size:92px">① 칼빈주의</div>')
    S.add('<div id="s4-l2" class="titlebox red" style="left:150px;top:450px;font-size:118px">무조건적 선택론</div>')
    S.blurin('#s4-box', S.k(4, '칼빈주의'), sfx='slide')
    S.slam('#s4-l2', S.k(4, '무조건적'), sfx='thump')


@shot([5], 'sky_grey')
def s_calvin2(S):
    calvin(S, 's5', False, 'calvin_teach')
    xs = [110 + 175 * i for i in range(5)]
    chosen = [1, 3]
    for i in chosen:
        S.add(f'<div id="s5-beam{i}" class="beam" style="left:{xs[i] + 78 - 80}px;top:-60px;width:160px;height:1040px" data-layout-ignore></div>')
    for i, x in enumerate(xs):
        S.add(img(f's5-f{i}', 'fig_front', x, 640, 330, R_FIG, cls='fig'))
        if i in chosen:
            S.add(img(f's5-u{i}', 'fig_up', x, 640, 330, R_FIG, cls='fig', style='opacity:0'))
    S.add('<div class="abs" style="left:120px;top:110px;transform:rotate(-8deg)" data-layout-ignore>'
          '<div id="s5-stamp" style="border:9px solid #c8342b;color:#c8342b;background:rgba(255,255,255,.82);font-family:BlackHan;font-size:84px;padding:6px 34px 0;border-radius:12px">창세전</div></div>')
    S.slam('#s5-stamp', S.k(5, '창세전에'))
    S.add('<div id="s5-will" class="tag" style="left:150px;top:300px;font-size:50px">하나님의 뜻대로</div>')
    S.pop('#s5-will', S.k(5, '뜻에'), sfx=None)
    tp = S.k(5, '구원받을')
    S.tw(f"tl.fromTo('{','.join(f'#s5-f{i}' for i in range(5))}', {{opacity: 0, scale: 0.4}}, {{opacity: 1, scale: 1, duration: 0.4, ease: 'back.out(2.2)', stagger: 0.08}}, {tp});")
    t1 = S.k(5, '선택하셨다고')
    for n, i in enumerate(chosen):
        S.beam(f'#s5-beam{i}', round(t1 + 0.08 * n, 3), sfx='glow' if n == 0 else None)
        S.tw(f"tl.fromTo('#s5-u{i}', {{opacity: 0}}, {{opacity: 1, duration: 0.25}}, {round(t1 + 0.25, 3)});")
        S.tw(f"tl.fromTo('#s5-f{i}', {{opacity: 1}}, {{opacity: 0, duration: 0.25, immediateRender: false}}, {round(t1 + 0.25, 3)});")
    S.glow('#s5-u1,#s5-u3', round(t1 + 0.3, 3), 0.08)
    S.dim('#s5-f0,#s5-f2,#s5-f4', round(t1 + 0.2, 3))
    S.add('<div id="s5-bub" class="bubble tail-br" style="left:600px;top:230px">조건 없이<br>선택하셨다!</div>')
    S.pop('#s5-bub', S.k(5, '조건'))


@shot([6], 'sky_heaven')
def s_tulip(S):
    S.add('<div id="s6-chip" class="titlebox" style="left:80px;top:60px;font-size:54px;padding:10px 30px 4px">① 칼빈주의</div>')
    S.blurin('#s6-chip', 0.1)
    shield = (f'<svg width="200" height="240" viewBox="0 0 200 240"><path d="M100 8 L188 40 Q190 160 100 232 Q10 160 12 40 Z" fill="#5a8ed6" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
              f'<path d="M100 50 V190 M56 100 H144" stroke="#fff" stroke-width="22" stroke-linecap="round"/></svg>')
    icons = [img('s6-i0', 'fig_up', 0, 0, 250, R_FIG, cls='abs', style='position:relative;filter:drop-shadow(0 0 22px rgba(255,220,120,1))'),
             img('s6-i1', 'hand_down', 0, 0, 280, 360 / 640, cls='abs', style='position:relative'),
             img('s6-i2', 'cross', 0, 0, 250, R_CROSS, cls='abs', style='position:relative'),
             shield]
    labels = ['선택', '효과적인 은혜', '믿음', '끝까지 보존']
    xs = [90, 540, 990, 1440]
    keys = ['선택받은', '효과적인', '믿게', '보존']
    snd = ['pop1', 'pop3', 'pop2', 'pop1']
    for n in range(4):
        fs = 60 if len(labels[n]) <= 4 else 50
        S.add(f'<div id="s6-c{n}" class="card" style="left:{xs[n]}px;top:250px;width:360px;height:480px">'
              f'<div style="position:absolute;left:0;top:34px;width:346px;height:300px;display:flex;align-items:flex-end;justify-content:center">{icons[n]}</div>'
              f'<div style="position:absolute;left:0;top:362px;width:346px;text-align:center;font-family:BlackHan;font-size:{fs}px;color:{INK}">{labels[n]}</div></div>')
        t = S.k(6, keys[n])
        S.rise(f'#s6-c{n}', t, sfx='slide' if n == 0 else None)
        if n:
            S.add(f'<div id="s6-a{n}" class="abs big" style="left:{xs[n] - 78}px;top:430px;font-size:80px;-webkit-text-stroke:10px #17171b">▶</div>')
            S.pop(f'#s6-a{n}', round(t - 0.12, 3))


@shot([7], 'sky_gold')
def s_arminius(S):
    S.add(char('s7-arm', 'arminius_base', 250, 330, 750))
    S.add('<div id="s7-armt" class="tag" style="left:330px;top:880px;font-size:50px">아르미니우스</div>')
    S.add(char('s7-wes', 'wesley_base', 1110, 330, 750))
    S.add('<div id="s7-west" class="tag" style="left:1320px;top:880px">웨슬리</div>')
    S.add('<div class="center" style="top:40px"><div id="s7-box" class="titlebox" style="position:relative;display:inline-block;font-size:66px">② 아르미니우스 · 웨슬리안 전통</div></div>')
    S.add('<div class="center" style="top:178px"><div id="s7-l2" class="titlebox red" style="position:relative;display:inline-block;font-size:104px">예지예정론</div></div>')
    S.blurin('#s7-box', 0.1, sfx='slide')
    ta, tw_ = S.k(7, '아르미니우스'), S.k(7, '웨슬리안')
    S.slide('#s7-arm', ta, sfx='whsoft', dx=-420)
    S.pop('#s7-armt', round(ta + 0.35, 3), sfx=None)
    S.slide('#s7-wes', tw_, sfx='whsoft', dx=420)
    S.pop('#s7-west', round(tw_ + 0.35, 3), sfx=None)
    S.slam('#s7-l2', S.k(7, '예지예정론'), sfx='thump')


@shot([8], 'sky_heaven')
def s_grace(S):
    S.add('<div id="s8-beam" class="beam" style="left:850px;top:-60px;width:220px;height:1060px" data-layout-ignore></div>')
    S.add(img('s8-hand', 'hand_down', 802, -150, 560, 360 / 640))
    S.add(img('s8-f', 'fig_front', 858, 620, 430, R_FIG, cls='fig'))
    S.add(img('s8-r', 'fig_receive', 828, 620, 430, R_REC, cls='fig', style='opacity:0'))
    S.pop('#s8-f', 0.1, sfx=None)
    th = S.k(8, '먼저 은혜를')
    S.tw(f"tl.fromTo('#s8-hand', {{y: -520}}, {{y: 0, duration: 1.0, ease: 'power3.out'}}, {th});")
    S.cue(th + 0.15, 'draw')
    S.beam('#s8-beam', round(th + 0.5, 3), sfx='glow')
    S.add('<div id="s8-pg" class="bubble tail-bl" style="left:1130px;top:150px;font-size:58px">먼저 주시는 은혜<br><span style="font-size:44px">(선행은혜)</span></div>')
    S.pop('#s8-pg', S.k(8, '베푸셔서'), sfx=None)
    S.fade('#s8-pg', round(S.k(8, '인간은 그') - 0.1, 3), 0, 0.25)
    tr = S.k(8, '응답할')
    S.tw(f"tl.fromTo('#s8-r', {{opacity: 0}}, {{opacity: 1, duration: 0.25}}, {tr});")
    S.tw(f"tl.to('#s8-f', {{opacity: 0, duration: 0.25}}, {tr});")
    S.glow('#s8-r', tr)
    tsplit = S.k(8, '인간은 그')
    S.fade('#s8-r', tsplit, 0, 0.3)
    S.add(img('s8-yes', 'fig_receive', 270, 620, 430, R_REC, cls='fig'))
    S.add(img('s8-no', 'fig_refuse', 1420, 620, 430, R_REF, cls='fig'))
    S.rise('#s8-yes', tsplit, sfx=None)
    S.rise('#s8-no', round(tsplit + 0.12, 3))
    S.add(img('s8-chk', 'check', 325, 400, 160, 1))
    S.add('<div id="s8-chkt" class="tag" style="left:270px;top:270px">받아들임</div>')
    S.add(img('s8-x', 'xmark', 1445, 400, 160, 1))
    S.add('<div id="s8-xt" class="tag" style="left:1440px;top:270px">거절</div>')
    ty, tn = S.k(8, '받아들이거나'), S.k(8, '거절할')
    S.pop('#s8-chk', ty, sfx='yes')
    S.pop('#s8-chkt', round(ty + 0.1, 3))
    S.glow('#s8-yes', ty)
    S.pop('#s8-x', tn, sfx='no')
    S.pop('#s8-xt', round(tn + 0.1, 3))


@shot([9], 'sky_night')
def s_foreknow(S):
    S.add('<svg class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080" data-layout-ignore>'
          '<path id="s9-path" d="M 110 800 C 520 860, 700 600, 1040 650 S 1420 560, 1560 520" pathLength="1" fill="none" '
          'stroke="#ffe7a8" stroke-width="14" stroke-linecap="butt" stroke-dasharray="0 1" /></svg>')
    S.add('<div id="s9-halo" class="abs" style="left:1340px;top:30px;width:560px;height:560px;border-radius:50%;'
          'background:radial-gradient(circle, rgba(255,236,170,.85) 0%, rgba(255,220,140,.35) 35%, rgba(255,220,140,0) 70%)" data-layout-ignore></div>')
    S.add(img('s9-cross', 'cross', 1505, 160, 340, R_CROSS))
    pts = [(300, 828), (640, 736), (960, 650), (1270, 615)]
    for n, (x, y) in enumerate(pts):
        S.add(img(f's9-f{n}', 'fig_right', x - 50, y - 210, 212, R_FIG, cls='fig'))
    S.add('<div id="s9-now" class="tag" style="left:40px;top:860px;font-size:44px">지금</div>')
    S.tw("tl.fromTo('#s9-path', {opacity: 0}, {opacity: 1, duration: 0.01}, 0.1);")
    S.tw("tl.fromTo('#s9-path', {strokeDasharray: '0 1'}, {strokeDasharray: '1 0', duration: 1.8, ease: 'power2.inOut'}, 0.1);")
    S.cue(0.15, 'draw')
    S.pop('#s9-now', 0.15)
    for n in range(4):
        S.pop(f'#s9-f{n}', round(0.35 + 0.35 * n, 3), sfx=None if n in (0, 2) else None)
    S.add('<div id="s9-end" class="tag" style="left:1290px;top:470px;font-size:44px">끝까지</div>')
    S.pop('#s9-end', S.k(9, '끝까지'), sfx=None)
    S.add('<div id="s9-lbl" class="titlebox" style="left:100px;top:100px;font-size:76px">미리 아심 = <span class="red">예지(豫知)</span></div>')
    S.blurin('#s9-lbl', S.k(9, '미리'), sfx='slide')
    tc = S.k(9, '그리스도')
    S.pop('#s9-halo', tc, scale=0.3, dur=0.6, ease='power2.out')
    S.pop('#s9-cross', tc, sfx='glow', scale=0.6)
    S.glow('#s9-f0,#s9-f1,#s9-f2,#s9-f3', S.k(9, '그들을'), stagger=0.12)


@shot([10], 'sky_red')
def s_scale(S):
    S.add('<div class="center" style="top:60px"><span id="s10-bar" class="bar">오늘날까지 계속되는 논쟁</span></div>')
    S.add(img('s10-base', 'scale_base', 700, 470, 451, 600 / 520))
    sc = 520 / 600
    S.add(f'<div id="s10-beam" class="abs" style="left:700px;top:{565 - 100 * sc:.0f}px;width:520px;height:{400 * sc:.0f}px" data-layout-ignore>'
          + img('s10-bimg', 'scale_beam', 0, 0, round(400 * sc), 600 / 400)
          + img('s10-pl', 'cross', round(70 * sc - 43), round(260 * sc - 120), 120, R_CROSS)
          + img('s10-pr', 'fig_front', round(530 * sc - 28), round(260 * sc - 120), 120, R_FIG) + '</div>')
    S.add(char('s10-prof1', 'prof_reformed_argue', 10, 470, 610, flip=True))
    S.add(char('s10-prof2', 'prof_wesleyan_argue', 1450, 470, 610))
    S.rise('#s10-prof1,#s10-prof2', 0.15, sfx='whsoft', dy=100)
    S.add('<div id="s10-l" class="titlebox" style="left:90px;top:250px;font-size:72px">하나님의<br><span class="gold" style="-webkit-text-stroke:3px #2b2118">주권</span></div>')
    S.add('<div id="s10-r" class="titlebox" style="left:1420px;top:250px;font-size:72px;text-align:right">인간의<br><span class="red">자유의지</span></div>')
    S.pop('#s10-base', 0.1, sfx=None)
    S.pop('#s10-beam', 0.2)
    t1, t2 = S.k(10, '주권'), S.k(10, '자유의지')
    t3, t4 = S.k(10, '논쟁은'), S.k(10, '오늘날까지')
    S.slam('#s10-l', t1, sfx='thump')
    S.slam('#s10-r', t2, sfx='thump')
    rocks = [(t1, -9), (t2, 9), (t3, -6), (t4, 5), (round(t4 + 1.4, 3), -3)]
    for n, (t, r) in enumerate(rocks):
        nxt = rocks[n + 1][0] if n + 1 < len(rocks) else t + 1
        dur = round(min(0.8, nxt - t - 0.02), 3)
        if n == 0:
            S.tw(f"tl.fromTo('#s10-beam', {{rotation: 0, transformOrigin: '50% 25%'}}, {{rotation: {r}, duration: {dur}, ease: 'power2.inOut'}}, {t});")
        else:
            S.tw(f"tl.to('#s10-beam', {{rotation: {r}, duration: {dur}, ease: 'power2.inOut'}}, {t});")
    S.blurin('#s10-bar', t4, sfx='slide')


@shot([11], 'sky_storm')
def s_how(S):
    S.add('<div class="abs" style="left:0;width:1400px;top:250px;text-align:center"><span id="s11-a" class="big red" style="display:inline-block;font-size:180px">예정론,</span></div>')
    S.add('<div class="abs" style="left:0;width:1400px;top:480px;text-align:center"><span id="s11-b" class="big" style="display:inline-block;font-size:110px">어떻게 이해해야 할까?</span></div>')
    S.add(char('s11-nar', 'narrator_think', 1330, 330, 750))
    S.slam('#s11-a', S.k(11, '예정론'))
    S.blurin('#s11-b', round(S.k(11, '예정론') + 0.4, 3))
    S.rise('#s11-nar', round(S.k(11, '이해해야') - 0.4, 3), sfx='lift', dy=160)


@shot([12], 'sky_heaven')
def s_omni(S):
    S.css.append("#root .rays { position: absolute; left: -340px; top: -1100px; width: 2600px; height: 2600px; border-radius: 50%;"
                 " background: repeating-conic-gradient(from 0deg, rgba(255,250,222,.38) 0deg 5deg, rgba(255,250,222,0) 5deg 15deg);"
                 " -webkit-mask-image: radial-gradient(circle, #000 10%, transparent 62%); mask-image: radial-gradient(circle, #000 10%, transparent 62%); }")
    S.add('<div id="s12-rays" class="rays" data-layout-ignore></div>')
    d = round(S.end - S.start, 3)
    S.tw(f"tl.fromTo('#s12-rays', {{rotation: 0, opacity: 0.6}}, {{rotation: 24, opacity: 1, duration: {d}, ease: 'none'}}, 0);")
    W = 'position:absolute;left:0;width:1440px;text-align:center'
    S.add(f'<div style="{W};top:250px"><span id="s12-a" class="big" style="display:inline-block;font-size:76px;font-family:Jua">그 답은</span></div>')
    S.add(f'<div style="{W};top:380px"><span id="s12-t" class="big gold" style="display:inline-block;font-size:172px">하나님의 전지성</span></div>')
    S.add(f'<div style="{W};top:620px"><span id="s12-s" class="big" style="display:inline-block;font-size:64px;font-family:Jua;-webkit-text-stroke:12px #17171b">全知 · 모든 것을 아시는 하나님</span></div>')
    S.add(char('s12-nar', 'narrator_point', 1400, 400, 680))
    S.rise('#s12-nar', 0.1, dy=140)
    S.blurin('#s12-a', 0.4)
    tt = S.k(12, '전지성')
    S.tw(f"tl.fromTo('#s12-t', {{opacity: 0, scale: 1.35, filter: 'blur(14px)'}}, {{opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.45, ease: 'expo.out'}}, {tt});")
    S.cue(tt + 0.02, 'bloom')
    S.blurin('#s12-s', round(tt + 0.35, 3), dur=0.4)
