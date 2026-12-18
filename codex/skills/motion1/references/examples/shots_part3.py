# NOTE: background names (sky_*) are the 예정론 film's own plates; a new film uses its own background set.
# ===================================================================== narration 3 (sentences 26-41)

def halo(id_, x, y, d, a=0.85):
    return (f'<div id="{id_}" class="abs" style="left:{x}px;top:{y}px;width:{d}px;height:{d}px;border-radius:50%;'
            f'background:radial-gradient(circle, rgba(255,240,180,{a}) 0%, rgba(255,225,150,{a * 0.4:.2f}) 40%, rgba(255,225,150,0) 70%)" data-layout-ignore></div>')


def arrow(id_, x, y, w=170, color='#17171b'):
    return (f'<svg id="{id_}" class="abs" style="left:{x}px;top:{y}px" width="{w}" height="90" viewBox="0 0 {w} 90" data-layout-ignore>'
            f'<path d="M 8 45 L {w - 50} 45" stroke="{color}" stroke-width="18" stroke-linecap="round"/>'
            f'<path d="M {w - 62} 12 L {w - 10} 45 L {w - 62} 78 Z" fill="{color}" stroke="{color}" stroke-width="8" stroke-linejoin="round"/></svg>')


@shot([26], 'sky_grey')
def s_q_here(S):
    S.add(char('p26-nar', 'narrator_point', 140, 330, 750))
    S.rise('#p26-nar', 0.1, dy=140)
    S.add('<div id="p26-q" class="abs big red" style="left:1120px;top:170px;font-size:360px">?</div>')
    S.add('<div id="p26-t" class="titlebox" style="left:950px;top:640px;font-size:90px">여기서 질문!</div>')
    S.slam('#p26-q', S.k(26, '질문'), sfx='lift')
    S.blurin('#p26-t', round(S.k(26, '질문') + 0.25, 3))


@shot([27, 28], 'sky_heaven')
def s_knew_winner(S):
    S.add(char('p27-a', 'rps_a_ready', 60, 420, 660))
    S.add(char('p27-b', 'rps_b_ready', 1370, 420, 660))
    S.rise('#p27-a,#p27-b', 0.1, dy=120)
    S.add('<div class="center" style="top:60px"><span id="p27-t" class="bar" style="font-size:56px">게임이 시작되기 전</span></div>')
    S.blurin('#p27-t', S.k(27, '게임이'))
    S.add(halo('p27-halo', 610, 60, 700))
    S.add('<div id="p27-who" class="think" style="left:720px;top:300px;font-size:70px">누가 이길까?</div>')
    S.pop('#p27-halo', S.k(27, '누가'), scale=0.4, dur=0.7, ease='power2.out')
    S.pop('#p27-who', round(S.k(27, '누가') + 0.15, 3), sfx='lift')
    # the answer shows inside the light: God already sees the outcome
    tk = S.k(28, '당연히')
    S.fade('#p27-who', round(tk - 0.2, 3), 0, 0.2)
    S.add('<div id="p27-win" class="abs" style="left:800px;top:150px;width:320px;height:320px;border-radius:50%;overflow:hidden;'
          'border:9px solid #ffd24d;box-shadow:0 0 50px rgba(255,220,120,.9);background:#fff7e0">'
          '<img src="assets/chars/rps_b_win.png" alt="" style="position:absolute;left:-63px;top:-12px;width:446px;height:595px" /></div>')
    S.add('<div class="center" style="top:500px"><span id="p27-ans" class="titlebox gold" style="position:relative;display:inline-block;font-size:66px;background:#2b2118">이미 아셨다</span></div>')
    S.pop('#p27-win', tk, sfx='glow', scale=0.3, dur=0.6, ease='back.out(1.6)')
    S.pop('#p27-ans', round(tk + 0.4, 3))


@shot([29], 'sky_storm')
def s_puppet(S):
    hands = [('hand_scissors', 480), ('hand_rock', 1140)]
    lines = ''
    for n, (h, x) in enumerate(hands):
        cx = x + 150
        for k, dx in enumerate((-70, 0, 70)):
            lines += f'<path id="p29-s{n}{k}" d="M {cx + dx * 2} 0 L {cx + dx} 430" pathLength="1" stroke="#e8e2d2" stroke-width="5" fill="none" stroke-dasharray="0 1"/>'
    S.add(f'<svg class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080" data-layout-ignore>{lines}</svg>')
    for n, (h, x) in enumerate(hands):
        S.add(f'<img id="p29-h{n}" class="abs" src="assets/chars/{h}.png" alt="" style="left:{x}px;top:400px;width:300px;height:300px" data-layout-ignore />')
        S.rise(f'#p29-h{n}', round(0.15 + 0.15 * n, 3), dy=80)
    S.add('<div class="center" style="top:60px"><span id="p29-t" class="bar" style="font-size:56px">손동작을 미리 정해 놓으셨다?</span></div>')
    ts = S.k(29, '손동작을')
    S.tw(f"tl.fromTo('#p29-s00,#p29-s01,#p29-s02,#p29-s10,#p29-s11,#p29-s12', {{strokeDasharray: '0 1'}}, {{strokeDasharray: '1 0', duration: 0.8, ease: 'power2.out', stagger: 0.05}}, {ts});")
    S.cue(ts, 'draw')
    S.blurin('#p29-t', round(ts + 0.3, 3))
    tm = S.k(29, '미리 결정')
    S.tw(f"tl.to('#p29-h0,#p29-h1', {{y: -30, duration: 0.5, ease: 'power2.inOut', yoyo: true, repeat: 1}}, {tm});")
    S.add('<div id="p29-q" class="abs big red" style="left:860px;top:330px;font-size:300px">?</div>')
    S.slam('#p29-q', S.k(29, '있을까요'), sfx='lift')


@shot([30], 'sky_gold')
def s_free_choice(S):
    S.add(char('p30-a', 'rps_a_scissors', 60, 330, 750))
    S.add(char('p30-b', 'rps_b_rock', 1300, 330, 750))
    S.rise('#p30-a,#p30-b', 0.1, dy=120)
    S.add('<div class="center" style="top:150px"><span id="p30-t" class="titlebox" style="position:relative;display:inline-block;font-size:110px">자유롭게 <span class="red">선택</span></span></div>')
    S.slam('#p30-t', S.k(30, '자유롭게'), sfx='thump')
    for n, x in enumerate((440, 1340)):
        S.add(img(f'p30-c{n}', 'check', x, 420, 130, 1))
        S.pop(f'#p30-c{n}', round(S.k(30, '선택했습니다') + 0.1 * n, 3))


@shot([31], 'sky_heaven')
def s_already_knew(S):
    S.add(halo('p31-halo', 510, -120, 900))
    S.add(char('p31-a', 'rps_a_scissors', 160, 470, 610))
    S.add(char('p31-b', 'rps_b_rock', 1310, 470, 610))
    S.add('<div id="p31-beam" class="beam" style="left:700px;top:-60px;width:520px;height:1040px" data-layout-ignore></div>')
    S.add('<div class="center" style="top:220px"><span id="p31-t" class="big gold" style="display:inline-block;font-size:120px">이미 알고 계셨다</span></div>')
    S.pop('#p31-halo', 0.1, scale=0.5, dur=0.8, ease='power2.out')
    tk = S.k(31, '이미')
    S.beam('#p31-beam', round(tk - 0.2, 3), sfx='glow')
    S.blurin('#p31-t', tk, dur=0.4)
    S.glow('#p31-a,#p31-b', round(tk + 0.3, 3), stagger=0.1)


@shot([32], 'sky_night')
def s_mystery(S):
    S.add(halo('p32-halo', 360, 40, 1000, 0.55))
    S.add('<div class="abs" style="left:0;width:1400px;top:230px;text-align:center"><span id="p32-t" class="big gold" style="display:inline-block;font-size:250px">신비</span></div>')
    S.add('<div class="abs" style="left:0;width:1400px;top:540px;text-align:center"><span id="p32-s" class="big" style="display:inline-block;font-size:66px;font-family:Jua;-webkit-text-stroke:12px #17171b">쉽게 이해할 수 없는</span></div>')
    S.add(char('p32-nar', 'narrator_think', 1360, 330, 750))
    S.rise('#p32-nar', 0.1, dy=140)
    tm = S.k(32, '신비')
    S.blurin('#p32-s', S.k(32, '쉽게'), dur=0.4)
    S.pop('#p32-halo', round(tm - 0.1, 3), scale=0.5, dur=0.9, ease='power2.out')
    S.tw(f"tl.fromTo('#p32-t', {{opacity: 0, scale: 1.4, filter: 'blur(16px)'}}, {{opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.6, ease: 'expo.out'}}, {tm});")
    S.cue(tm, 'glow')


@shot([33, 34], 'sky_gold')
def s_both(S):
    S.add(f'<div id="p33-l" class="card" style="left:150px;top:200px;width:740px;height:600px">'
          + img('p33-lf', 'fig_think', 270, 120, 380, R_FIG, cls='abs')
          + f'<div style="position:absolute;left:0;top:30px;width:726px;text-align:center;font-family:BlackHan;font-size:72px;color:{INK}">인간</div>'
          + f'<div style="position:absolute;left:0;top:510px;width:726px;text-align:center;font-family:Jua;font-size:58px;color:#b3261e">자유롭게 선택</div></div>')
    S.add(f'<div id="p33-r" class="card" style="left:1030px;top:200px;width:740px;height:600px;background:rgba(255,248,220,.97)">'
          + '<div style="position:absolute;left:170px;top:110px;width:380px;height:380px;border-radius:50%;background:radial-gradient(circle, rgba(255,214,110,.95) 0%, rgba(255,214,110,.35) 45%, rgba(255,214,110,0) 70%)"></div>'
          + img('p33-rc', 'cross', 290, 150, 300, R_CROSS, cls='abs')
          + f'<div style="position:absolute;left:0;top:30px;width:726px;text-align:center;font-family:BlackHan;font-size:72px;color:{INK}">하나님</div>'
          + f'<div style="position:absolute;left:0;top:510px;width:726px;text-align:center;font-family:Jua;font-size:58px;color:#9a6b00">완벽하게 아심</div></div>')
    S.rise('#p33-l', S.k(33, '인간은'), sfx='slide', dy=90)
    S.rise('#p33-r', S.k(34, '하나님은'), sfx='glow', dy=90)


@shot([35], 'sky_grey')
def s_common_thought(S):
    S.add(char('p35-cage', 'fate_caged', 80, 330, 700))
    S.add('<div id="p35-tag" class="tag" style="left:860px;top:180px;font-size:52px">우리의 흔한 생각</div>')
    S.add('<div id="p35-a" class="titlebox" style="left:860px;top:330px;font-size:70px">미래가 이미 <span class="red">결정</span></div>')
    S.add(arrow('p35-ar', 1110, 480, 200))
    S.add('<div id="p35-b" class="titlebox" style="left:960px;top:600px;font-size:70px">그래야 <span class="red">알 수 있다</span></div>')
    S.rise('#p35-cage', 0.1, dy=120)
    S.pop('#p35-tag', S.k(35, '흔히'), sfx='slide')
    S.slam('#p35-a', S.k(35, '결정되어'))
    S.pop('#p35-ar', round(S.k(35, '그 미래를') - 0.1, 3))
    S.slam('#p35-b', S.k(35, '알 수'))


@shot([36], 'sky_night')
def s_time(S):
    ticks = ''.join(f'<line x1="0" y1="-170" x2="0" y2="{-150 if i % 3 else -135}" stroke="#2b2118" stroke-width="{6 if i % 3 else 10}" transform="rotate({i * 30})"/>' for i in range(12))
    S.add('<svg class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080" data-layout-ignore>'
          '<g id="p36-clock" transform="translate(960 560)">'
          '<circle r="200" fill="#fbf4e2" stroke="#17171b" stroke-width="12"/>' + ticks +
          '<line id="p36-hh" x1="0" y1="0" x2="0" y2="-95" stroke="#17171b" stroke-width="14" stroke-linecap="round"/>'
          '<line id="p36-mh" x1="0" y1="0" x2="0" y2="-150" stroke="#b3261e" stroke-width="9" stroke-linecap="round"/>'
          '<circle r="14" fill="#17171b"/></g></svg>')
    S.add(halo('p36-halo', 560, 160, 800, 0.6))
    d = round(S.end - S.start, 3)
    S.tw(f"tl.fromTo('#p36-mh', {{rotation: 0, transformOrigin: '50% 100%'}}, {{rotation: 1440, duration: {d}, ease: 'none'}}, 0);")
    S.tw(f"tl.fromTo('#p36-hh', {{rotation: 0, transformOrigin: '50% 100%'}}, {{rotation: 120, duration: {d}, ease: 'none'}}, 0);")
    S.tw("tl.fromTo('#p36-clock', {opacity: 0}, {opacity: 1, duration: 0.4}, 0.1);")
    S.add('<div class="center" style="top:70px"><span id="p36-t" class="big gold" style="display:inline-block;font-size:100px">시간을 창조하신 하나님</span></div>')
    S.blurin('#p36-t', S.k(36, '시간을'), sfx='glow', dur=0.4)
    S.pop('#p36-halo', S.k(36, '시간을'), scale=0.5, dur=0.8, ease='power2.out')
    S.add(img('p36-f', 'fig_think', 1390, 600, 420, R_FIG, cls='fig'))
    S.add('<div id="p36-b" class="think" style="left:1450px;top:330px;font-size:54px">과거 → 미래?</div>')
    tp = S.k(36, '인간의 사고방식')
    S.rise('#p36-f', tp, dy=160)
    S.pop('#p36-b', round(tp + 0.35, 3), sfx='lift')


@shot([37], 'sky_heaven')
def s_no_force(S):
    links = ''.join(f'<rect x="{i * 92}" y="{(i % 2) * 14}" width="120" height="58" rx="29" fill="none" stroke="#5a5a62" stroke-width="16"/>' for i in range(5))
    S.add(f'<svg id="p37-chain" class="abs" style="left:150px;top:470px" width="600" height="100" viewBox="-10 -10 600 100" data-layout-ignore>{links}</svg>')
    S.add(img('p37-x', 'xmark', 370, 400, 200, 1))
    S.add('<div id="p37-lt" class="tag" style="left:330px;top:660px;font-size:54px">억압 없이</div>')
    S.add('<div id="p37-beam" class="beam" style="left:1180px;top:-60px;width:300px;height:1040px" data-layout-ignore></div>')
    S.add(img('p37-f', 'fig_happy', 1230, 560, 470, R_FIG, cls='fig'))
    S.add('<div id="p37-rt" class="titlebox" style="left:1080px;top:200px;font-size:70px;background:#ffd24d">완전하게 아심</div>')
    S.pop('#p37-f', 0.1)
    S.pop('#p37-chain', round(S.k(37, '억압') - 0.3, 3))
    S.pop('#p37-x', S.k(37, '않으면서도'), sfx='no')
    S.pop('#p37-lt', round(S.k(37, '않으면서도') + 0.2, 3))
    tk = S.k(37, '완전하게')
    S.beam('#p37-beam', tk, sfx='glow')
    S.slam('#p37-rt', round(tk + 0.2, 3))
    S.glow('#p37-f', round(tk + 0.3, 3))


@shot([38], 'sky_gold')
def s_if_paper(S):
    S.add(char('p38-nar', 'narrator_paper', 1240, 330, 750))
    S.rise('#p38-nar', 0.1, dy=140)
    S.add('<div id="p38-c1" class="card" style="left:120px;top:250px;width:360px;height:420px">'
          '<img src="assets/chars/hand_scissors.png" alt="" style="position:absolute;left:43px;top:30px;width:260px;height:260px" />'
          f'<div style="position:absolute;left:0;top:310px;width:346px;text-align:center;font-family:BlackHan;font-size:70px;color:{INK}">가위</div></div>')
    S.add(img('p38-x', 'xmark', 360, 210, 150, 1))
    S.add('<div id="p38-c2" class="card" style="left:600px;top:200px;width:460px;height:520px;border-color:#b3261e">'
          '<img src="assets/chars/hand_paper.png" alt="" style="position:absolute;left:58px;top:30px;width:330px;height:330px" />'
          f'<div style="position:absolute;left:0;top:380px;width:446px;text-align:center;font-family:BlackHan;font-size:90px;color:#b3261e">보</div></div>')
    S.add('<div class="abs" style="left:0;width:1240px;top:780px;text-align:center"><span id="p38-t" class="titlebox" style="position:relative;display:inline-block;font-size:60px;background:#ffd24d">처음부터 아셨다</span></div>')
    S.rise('#p38-c1', S.k(38, '가위가'), dy=80)
    S.pop('#p38-x', round(S.k(38, '아니라') + 0.1, 3), sfx='no')
    S.rise('#p38-c2', S.k(38, '보를 선택했다면'), sfx='slide', dy=80)
    S.slam('#p38-t', S.k(38, '처음부터'), sfx='glow')


def know_flow(S, pre, left, right, ok, size=78):
    S.add(f'<div id="{pre}-l" class="titlebox" style="left:110px;top:380px;font-size:{size}px">{left}</div>')
    S.add(arrow(f'{pre}-ar', 800, 420, 230))
    S.add(f'<div id="{pre}-r" class="titlebox" style="left:1100px;top:380px;font-size:78px">{right}</div>')
    S.add(img(f'{pre}-m', 'check' if ok else 'xmark', 1600, 180, 220, 1))


@shot([39], 'sky_storm')
def s_not_force(S):
    know_flow(S, 'p39', '하나님의 <span class="gold" style="-webkit-text-stroke:3px #2b2118">지식</span>', '선택을 <span class="red">강제</span>', False)
    S.slam('#p39-l', S.k(39, '하나님의 지식'))
    S.pop('#p39-ar', round(S.k(39, '인간의 선택') - 0.2, 3))
    S.slam('#p39-r', S.k(39, '강제'))
    S.pop('#p39-m', S.k(39, '아닙니다'), sfx='no')


@shot([40], 'sky_heaven')
def s_but_knows(S):
    know_flow(S, 'p40', '인간의 <span class="red">실제 선택</span>', '하나님이 <span class="gold" style="-webkit-text-stroke:3px #2b2118">아심</span>', True)
    S.slam('#p40-l', S.k(40, '인간이'))
    S.pop('#p40-ar', round(S.k(40, '하나님께서') - 0.2, 3))
    S.slam('#p40-r', S.k(40, '완벽하게'))
    S.pop('#p40-m', round(S.k(40, '알고') + 0.2, 3), sfx='yes')


@shot([41], 'sky_gold')
def s_together(S):
    S.add(char('p41-nar', 'narrator_warm', 1360, 330, 750))
    S.rise('#p41-nar', 0.1, dy=140)
    S.add('<div id="p41-a" class="titlebox" style="left:120px;top:250px;font-size:86px;background:#ffd24d">하나님의 예지</div>')
    S.add('<div id="p41-and" class="abs big" style="left:350px;top:405px;font-size:110px">+</div>')
    S.add('<div id="p41-b" class="titlebox" style="left:120px;top:560px;font-size:86px">인간의 <span class="red">자유의지</span></div>')
    S.add('<svg id="p41-br" class="abs" style="left:880px;top:280px" width="120" height="440" viewBox="0 0 120 440" data-layout-ignore>'
          '<path d="M 10 10 Q 50 10 50 60 L 50 180 Q 50 220 100 220 Q 50 220 50 260 L 50 380 Q 50 430 10 430" fill="none" stroke="#17171b" stroke-width="12" stroke-linecap="round"/></svg>')
    S.add('<div id="p41-t" class="titlebox" style="left:1000px;top:440px;font-size:76px;background:#fff7e0">함께 <span class="red">존재</span></div>')
    S.slam('#p41-a', S.k(41, '예지'))
    S.slam('#p41-b', S.k(41, '자유의지'))
    tt = S.k(41, '함께')
    S.pop('#p41-and', round(S.k(41, '자유의지') - 0.15, 3))
    S.tw(f"tl.fromTo('#p41-br', {{opacity: 0, scaleY: 0.2, transformOrigin: '50% 50%'}}, {{opacity: 1, scaleY: 1, duration: 0.4, ease: 'power3.out'}}, {round(tt - 0.2, 3)});")
    S.slam('#p41-t', tt, sfx='yes')
