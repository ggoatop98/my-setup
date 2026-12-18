# NOTE: background names (sky_*) are the 예정론 film's own plates; a new film uses its own background set.
# ===================================================================== narration 4 (sentences 42-58)

KEY_SVG = ('<svg width="320" height="150" viewBox="0 0 320 150"><g stroke="#17171b" stroke-width="9" stroke-linejoin="round">'
           '<circle cx="70" cy="75" r="52" fill="#ffd24d"/><circle cx="70" cy="75" r="20" fill="#fbf4e2"/>'
           '<path d="M 118 62 L 300 62 L 300 88 L 280 88 L 280 120 L 252 120 L 252 88 L 228 88 L 228 110 L 204 110 L 204 88 L 118 88 Z" fill="#ffd24d"/></g></svg>')


def verse_card(id_, x, y, w, h, ref, body, size=56, note='개역한글'):
    return (f'<div id="{id_}" class="card" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:rgba(250,240,214,.97)">'
            f'<div style="position:absolute;left:0;top:40px;width:{w - 14}px;text-align:center;font-family:BlackHan;font-size:66px;color:#b3261e">{ref}</div>'
            f'<div style="position:absolute;left:{w * 0.16:.0f}px;top:130px;width:{w * 0.68 - 14:.0f}px;height:4px;background:#2b2118;opacity:.25"></div>'
            f'<div style="position:absolute;left:30px;top:165px;width:{w - 74}px;text-align:center;font-family:Jua;font-size:{size}px;color:#2b2118;line-height:1.42">{body}</div>'
            f'<div style="position:absolute;right:36px;bottom:20px;font-family:Jua;font-size:30px;color:#7a6a55">{note}</div></div>')


def hl(S, sel, t):
    S.tw(f"tl.fromTo('{sel}', {{color: '#2b2118'}}, {{color: '#c0281e', duration: 0.35}}, {t});")


@shot([42], 'sky_night')
def s_key_concept(S):
    S.add(char('p42-nar', 'narrator_point', 1340, 330, 750))
    S.rise('#p42-nar', 0.1, dy=140)
    S.add(halo('p42-halo', 230, 140, 760, 0.6))
    S.add(f'<div id="p42-key" class="abs" style="left:450px;top:330px;width:320px;height:150px" data-layout-ignore>{KEY_SVG}</div>')
    S.add('<div class="abs" style="left:0;width:1240px;top:560px;text-align:center"><span id="p42-t" class="titlebox" style="position:relative;display:inline-block;font-size:88px">중요한 <span class="red">개념</span> 하나</span></div>')
    tk = S.k(42, '중요한')
    S.pop('#p42-halo', round(tk - 0.2, 3), scale=0.4, dur=0.8, ease='power2.out')
    S.tw(f"tl.fromTo('#p42-key', {{opacity: 0, rotation: -40, scale: 0.4}}, {{opacity: 1, rotation: 0, scale: 1, duration: 0.6, ease: 'back.out(1.8)'}}, {tk});")
    S.cue(tk, 'glow')
    S.slam('#p42-t', round(S.k(42, '개념') - 0.1, 3))


@shot([43], 'sky_heaven')
def s_term(S):
    S.add('<div id="p43-a" class="titlebox" style="left:330px;top:230px;font-size:96px;background:#ffd24d">예지</div>')
    S.add(arrow('p43-ar', 640, 255, 260))
    S.add('<div id="p43-b" class="titlebox" style="left:960px;top:230px;font-size:96px">예정</div>')
    S.add('<div id="p43-ab" class="abs" style="left:1240px;top:250px;font-family:Jua;font-size:46px;color:#2b2118;line-height:1.2">미리 아심에<br>근거한 정하심</div>')
    S.add('<div class="center" style="top:520px"><span id="p43-t" class="big gold" style="display:inline-block;font-size:190px">예지예정론</span></div>')
    S.slam('#p43-a', S.k(43, '예지에'))
    S.pop('#p43-ar', round(S.k(43, '근거한') - 0.1, 3))
    S.slam('#p43-b', S.k(43, '예정,'))
    S.blurin('#p43-ab', round(S.k(43, '예정,') + 0.3, 3))
    tt = S.k(43, '예지예정론')
    S.tw(f"tl.fromTo('#p43-t', {{opacity: 0, scale: 1.35, filter: 'blur(14px)'}}, {{opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.5, ease: 'expo.out'}}, {tt});")
    S.cue(tt, 'thump')


@shot([44], 'sky_grey')
def s_definitions(S):
    for n, (x, word, han, icon) in enumerate([
            (130, '예지', '豫知', halo('p44-hl0', 220, 120, 280, 0.9) + '<div style="position:absolute;left:0;top:175px;width:706px;text-align:center;font-family:BlackHan;font-size:150px;color:#17171b">?</div>'),
            (1050, '예정', '豫定', img('p44-sc', 'scroll', 225, 140, 220, 520 / 400, cls='abs'))]):
        bg = 'rgba(255,248,220,.97)' if n == 0 else 'rgba(255,253,246,.97)'
        S.add(f'<div id="p44-c{n}" class="card" style="left:{x}px;top:150px;width:720px;height:680px;background:{bg}">'
              f'<div style="position:absolute;left:0;top:34px;width:706px;text-align:center;font-family:BlackHan;font-size:92px;color:{INK}">{word} <span style="font-size:52px;color:#7a6a55">{han}</span></div>'
              f'{icon}'
              f'<div id="p44-d{n}" style="position:absolute;left:30px;top:420px;width:646px;text-align:center;font-family:Jua;font-size:56px;color:#b3261e;line-height:1.35">'
              + ('미래에 일어날 일을<br>미리 아심' if n == 0 else '뜻에 따라 목적과 결과를<br>미리 정하심') + '</div></div>')
    S.rise('#p44-c0', S.k(44, '예지란'), sfx='slide', dy=90)
    S.tw(f"tl.fromTo('#p44-d0', {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {S.k(44, '미리 아시는')});")
    S.rise('#p44-c1', S.k(44, '예정이란'), sfx='slide', dy=90)
    S.tw(f"tl.fromTo('#p44-d1', {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {S.k(44, '목적과')});")


@shot([45], 'sky_gold')
def s_linked(S):
    S.add('<div id="p45-l" class="abs" style="left:290px;top:220px;width:520px;height:520px;border-radius:50%;background:rgba(255,210,77,.72);border:9px solid #17171b"></div>')
    S.add('<div id="p45-r" class="abs" style="left:1110px;top:220px;width:520px;height:520px;border-radius:50%;background:rgba(226,56,45,.55);border:9px solid #17171b"></div>')
    S.add('<div id="p45-lt" class="abs big" style="left:380px;top:410px;font-size:110px">예지</div>')
    S.add('<div id="p45-rt" class="abs big" style="left:1280px;top:410px;font-size:110px">예정</div>')
    S.add('<div class="center" style="top:80px"><span id="p45-t1" class="bar" style="font-size:56px">서로 다른 개념</span></div>')
    S.add('<div class="center" style="top:800px"><span id="p45-t2" class="titlebox" style="position:relative;display:inline-block;font-size:64px;background:#fff7e0">밀접하게 <span class="red">연결</span></span></div>')
    S.pop('#p45-l,#p45-lt', 0.1)
    S.pop('#p45-r,#p45-rt', 0.3)
    S.blurin('#p45-t1', S.k(45, '서로 다른'), sfx='slide')
    tm = S.k(45, '밀접하게')
    S.tw(f"tl.fromTo('#p45-l,#p45-lt', {{x: 0}}, {{x: 230, duration: 0.9, ease: 'power3.inOut'}}, {tm});")
    S.tw(f"tl.fromTo('#p45-r,#p45-rt', {{x: 0}}, {{x: -230, duration: 0.9, ease: 'power3.inOut'}}, {tm});")
    S.cue(tm, 'whsoft')
    S.slam('#p45-t2', round(tm + 0.7, 3))


@shot([46], 'sky_gold')
def s_rom829(S):
    S.add(char('p46-paul', 'paul_write', 70, 300, 780))
    S.add('<div id="p46-pt" class="tag" style="left:300px;top:880px">바울</div>')
    S.rise('#p46-paul', 0.1, sfx='whsoft', dy=120)
    S.pop('#p46-pt', 0.45)
    S.add(verse_card('p46-card', 790, 200, 1010, 600, '로마서 8장 29절',
                     '"하나님이 <span id="p46-h1">미리 아신 자들로</span><br>또한 그 아들의 <span id="p46-h3">형상을</span><br>본받게 하기 위하여<br><span id="p46-h2">미리 정하셨으니</span>"', 58))
    S.rise('#p46-card', S.k(46, '로마서'), sfx='page', dy=80)
    hl(S, '#p46-h1', S.k(46, '미리 아신'))
    hl(S, '#p46-h3', S.k(46, '형상을'))
    hl(S, '#p46-h2', S.k(46, '미리 정하셨다고'))


@shot([47], 'sky_gold')
def s_eph14(S):
    S.add(char('p47-paul', 'paul_teach', 1240, 300, 780))
    S.rise('#p47-paul', 0.1, dy=120)
    S.add(verse_card('p47-card', 110, 180, 1080, 640, '에베소서 1장 4-5절',
                     '"<span id="p47-h1">창세 전에</span> <span id="p47-h2">그리스도 안에서</span><br>우리를 택하사 …<br>그 기쁘신 뜻대로 우리를 <span id="p47-h3">예정하사</span><br>예수 그리스도로 말미암아<br><span id="p47-h4">자기의 아들들이 되게</span> 하셨으니"', 54, '개역한글 (일부)'))
    S.rise('#p47-card', S.k(47, '에베소서'), sfx='page', dy=80)
    hl(S, '#p47-h1', S.k(47, '창세전에'))
    hl(S, '#p47-h2', S.k(47, '그리스도 안에서'))
    hl(S, '#p47-h4', S.k(47, '자녀가'))
    hl(S, '#p47-h3', S.k(47, '예정하셨다고'))


@shot([48], 'sky_grey')
def s_my_reading(S):
    S.add(char('p48-nar', 'narrator_base', 120, 330, 750))
    S.rise('#p48-nar', 0.1, dy=140)
    S.add('<div id="p48-t" class="titlebox" style="left:860px;top:300px;font-size:92px">이 말씀들을<br><span class="red">이렇게 이해합니다</span></div>')
    S.slam('#p48-t', S.k(48, '이 말씀들을'), sfx='slide')


@shot([49], 'sky_heaven')
def s_decreed(S):
    S.add('<div class="center" style="top:60px"><span id="p49-chip" class="titlebox" style="position:relative;display:inline-block;font-size:60px;background:#ffd24d">하나님이 정하신 것</span></div>')
    S.blurin('#p49-chip', 0.15)
    items = [('구원하시고', '그리스도를 통한<br>구원', img('p49-i0', 'cross', 0, 0, 240, R_CROSS, cls='abs', style='position:relative')),
             ('자녀로', '믿는 자를<br>자녀로', char('p49-i1', 'church_listen', 0, 0, 220, style='position:relative;filter:none')),
             ('형상을', '그리스도의<br>형상을 닮게', char('p49-i2', 'jesus_invite', 0, 0, 260, style='position:relative;filter:none'))]
    for n, (key, label, icon) in enumerate(items):
        x = 150 + 570 * n
        S.add(f'<div id="p49-c{n}" class="card" style="left:{x}px;top:220px;width:480px;height:600px">'
              f'<div style="position:absolute;left:0;top:24px;width:466px;text-align:center;font-family:BlackHan;font-size:66px;color:#b3261e">{n + 1}</div>'
              f'<div style="position:absolute;left:0;top:110px;width:466px;height:280px;display:flex;align-items:flex-end;justify-content:center;overflow:hidden">{icon}</div>'
              f'<div style="position:absolute;left:0;top:420px;width:466px;text-align:center;font-family:BlackHan;font-size:56px;color:{INK};line-height:1.25">{label}</div></div>')
        S.rise(f'#p49-c{n}', S.k(49, key), sfx='slide' if n == 0 else None, dy=90)


@shot([50], 'sky_night')
def s_knows_who(S):
    S.add('<svg class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080" data-layout-ignore>'
          '<path id="p50-path" d="M 110 820 C 520 880, 700 620, 1040 670 S 1420 580, 1560 540" pathLength="1" fill="none" '
          'stroke="#ffe7a8" stroke-width="14" stroke-linecap="butt" stroke-dasharray="0 1" /></svg>')
    S.add(halo('p50-halo', 1330, 40, 560, 0.85))
    S.add(img('p50-cross', 'cross', 1495, 170, 340, R_CROSS))
    pts = [(300, 848), (640, 756), (960, 670), (1270, 635)]
    for n, (x, y) in enumerate(pts):
        S.add(img(f'p50-f{n}', 'fig_right', x - 50, y - 210, 212, R_FIG, cls='fig'))
    S.tw("tl.fromTo('#p50-path', {strokeDasharray: '0 1'}, {strokeDasharray: '1 0', duration: 1.8, ease: 'power2.inOut'}, 0.1);")
    for n in range(4):
        S.pop(f'#p50-f{n}', round(0.35 + 0.35 * n, 3))
    S.pop('#p50-halo,#p50-cross', 0.5, scale=0.5, dur=0.7, ease='power2.out')
    S.add('<div id="p50-t1" class="tag" style="left:420px;top:440px;font-size:50px">어떻게 응답할지</div>')
    S.add('<div id="p50-t2" class="tag" style="left:990px;top:320px;font-size:50px">끝까지 믿음</div>')
    S.add('<div id="p50-t" class="titlebox" style="left:100px;top:90px;font-size:76px">전지하신 하나님은 <span class="red">완벽하게 아심</span></div>')
    S.pop('#p50-t1', S.k(50, '응답할지'))
    S.pop('#p50-t2', S.k(50, '끝까지'))
    tk = S.k(50, '완벽하게')
    S.blurin('#p50-t', tk, sfx='glow')
    S.glow('#p50-f0,#p50-f1,#p50-f2,#p50-f3', round(tk + 0.3, 3), stagger=0.12)


@shot([51], 'sky_heaven')
def s_glory(S):
    S.add('<div id="p51-a" class="titlebox" style="left:70px;top:380px;font-size:66px">예지에<br>근거하여</div>')
    S.add(arrow('p51-ar1', 440, 440, 160))
    S.add(f'<div id="p51-m" class="card" style="left:620px;top:250px;width:640px;height:520px">'
          + char('p51-ch', 'church_listen', 20, 40, 400, style='filter:none')
          + f'<div style="position:absolute;left:0;top:440px;width:626px;text-align:center;font-family:Jua;font-size:46px;color:{INK}">그리스도 안에서 끝까지 믿는 사람들</div></div>')
    S.add(arrow('p51-ar2', 1290, 440, 160))
    S.add('<div id="p51-c" class="titlebox" style="left:1470px;top:350px;font-size:66px;background:#ffd24d">영원한<br>구원과<br>영광</div>')
    S.slam('#p51-a', S.k(51, '예지에'))
    S.pop('#p51-ar1', round(S.k(51, '그리스도') - 0.2, 3))
    S.rise('#p51-m', S.k(51, '그리스도'), sfx='slide', dy=90)
    tg = S.k(51, '영원한')
    S.pop('#p51-ar2', round(tg - 0.2, 3))
    S.slam('#p51-c', tg, sfx='glow')


@shot([52], 'sky_grey')
def s_not_spectator(S):
    S.add(char('p52-nar', 'narrator_point', 1340, 330, 750))
    S.rise('#p52-nar', 0.1, dy=140)
    S.add('<div id="p52-t" class="titlebox" style="left:160px;top:330px;font-size:96px">그저 <span class="red">지켜보기만</span>?</div>')
    S.add(img('p52-x', 'xmark', 900, 200, 230, 1))
    S.add('<div id="p52-s" class="abs" style="left:170px;top:560px;font-family:Jua;font-size:58px;color:#17171b;line-height:1.3">예지예정론은 하나님을<br>구경꾼으로 만들지 않습니다</div>')
    S.slam('#p52-t', S.k(52, '지켜보기만'))
    S.pop('#p52-x', S.k(52, '아닙니다'), sfx='no')
    S.blurin('#p52-s', round(S.k(52, '지켜보기만') + 0.6, 3))


@shot([53], 'sky_heaven')
def s_sovereign(S):
    S.add('<div class="center" style="top:90px"><span id="p53-t" class="titlebox" style="position:relative;display:inline-block;font-size:80px;background:#ffd24d">하나님이 <span class="red">주권적으로</span> 정하심</span></div>')
    for n, (x, word, icon) in enumerate([(300, '구원의 방법', img('p53-i0', 'cross', 0, 0, 260, R_CROSS, cls='abs', style='position:relative')),
                                         (1020, '구원의 목적', char('p53-i1', 'jesus_invite', 0, 0, 300, style='position:relative;filter:none'))]):
        S.add(f'<div id="p53-c{n}" class="card" style="left:{x}px;top:300px;width:600px;height:520px">'
              f'<div style="position:absolute;left:0;top:30px;width:586px;height:320px;display:flex;align-items:flex-end;justify-content:center;overflow:hidden">{icon}</div>'
              f'<div style="position:absolute;left:0;top:390px;width:586px;text-align:center;font-family:BlackHan;font-size:70px;color:{INK}">{word}</div></div>')
    S.rise('#p53-c0', S.k(53, '방법'), dy=90)
    S.rise('#p53-c1', S.k(53, '목적'), dy=90)
    S.slam('#p53-t', S.k(53, '주권적으로'), sfx='thump')


@shot([54], 'sky_heaven')
def s_response(S):
    S.add('<div id="p54-beam" class="beam" style="left:850px;top:-60px;width:220px;height:1060px" data-layout-ignore></div>')
    S.add(img('p54-hand', 'hand_down', 802, -150, 560, 360 / 640))
    S.add(img('p54-yes', 'fig_receive', 270, 620, 430, R_REC, cls='fig'))
    S.add(img('p54-no', 'fig_refuse', 1420, 620, 430, R_REF, cls='fig'))
    S.add('<div id="p54-g" class="bubble tail-bl" style="left:1120px;top:170px;font-size:58px">구원의 은혜</div>')
    S.add('<div class="center" style="top:420px"><span id="p54-t" class="titlebox" style="position:relative;display:inline-block;font-size:70px">응답은 <span class="red">자유로운 믿음의 선택</span></span></div>')
    th = S.k(54, '은혜에')
    S.tw(f"tl.fromTo('#p54-hand', {{y: -520}}, {{y: 0, duration: 1.0, ease: 'power3.out'}}, {round(th - 0.6, 3)});")
    S.beam('#p54-beam', th, sfx='glow')
    S.pop('#p54-g', round(th + 0.2, 3))
    tr = S.k(54, '응답할')
    S.rise('#p54-yes', tr, dy=120)
    S.rise('#p54-no', round(tr + 0.15, 3), dy=120)
    S.slam('#p54-t', S.k(54, '자유로운'), sfx='slide')


@shot([55], 'sky_heaven')
def s_plan_sure(S):
    S.add(halo('p55-halo', 460, 40, 1000, 0.7))
    S.add(img('p55-scroll', 'scroll', 600, 230, 560, 520 / 400))
    S.add('<div class="abs" style="left:1100px;top:520px;transform:rotate(-12deg)" data-layout-ignore>'
          '<div id="p55-stamp" style="border:12px solid #c8342b;color:#c8342b;background:rgba(255,255,255,.85);font-family:BlackHan;font-size:120px;padding:4px 40px 0;border-radius:16px">확실</div></div>')
    S.add('<div class="center" style="top:70px"><span id="p55-t" class="big gold" style="display:inline-block;font-size:110px">하나님의 구원 계획</span></div>')
    S.pop('#p55-halo', 0.1, scale=0.5, dur=0.8, ease='power2.out')
    S.rise('#p55-scroll', 0.2, dy=80)
    S.blurin('#p55-t', S.k(55, '구원 계획'))
    S.slam('#p55-stamp', S.k(55, '확실합니다'), sfx='thump')


@shot([56], 'sky_storm')
def s_plan_not_all(S):
    know_flow(S, 'p56', '확실한 <span class="gold" style="-webkit-text-stroke:3px #2b2118">계획</span>', '모든 선택을<br><span class="red">일방적 결정</span>', False)
    S.slam('#p56-l', S.k(56, '계획이'))
    S.pop('#p56-ar', round(S.k(56, '모든 선택') - 0.2, 3))
    S.slam('#p56-r', S.k(56, '일방적으로'))
    S.pop('#p56-m', S.k(56, '아닙니다'), sfx='no')


@shot([57], 'sky_night')
def s_faith_not_forced(S):
    know_flow(S, 'p57', '믿음을 <span class="gold" style="-webkit-text-stroke:3px #2b2118">미리 아심</span>', '믿음을<br><span class="red">일방적 결정</span>', False)
    S.slam('#p57-l', S.k(57, '미리 아신다는'))
    S.pop('#p57-ar', round(S.k(57, '반드시') - 0.2, 3))
    S.slam('#p57-r', S.k(57, '일방적으로'))
    S.pop('#p57-m', S.k(57, '아니라는'), sfx='no')


@shot([58], 'sky_gold')
def s_core(S):
    S.add(char('p58-nar', 'narrator_warm', 1340, 330, 750))
    S.rise('#p58-nar', 0.1, dy=140)
    S.add(halo('p58-halo', 160, 120, 900, 0.55))
    S.add('<div class="abs" style="left:0;width:1300px;top:250px;text-align:center"><span id="p58-a" class="big" style="display:inline-block;font-size:90px;font-family:Jua">이것이</span></div>')
    S.add('<div class="abs" style="left:0;width:1300px;top:380px;text-align:center"><span id="p58-t" class="big gold" style="display:inline-block;font-size:150px">예지예정론의 핵심</span></div>')
    S.blurin('#p58-a', round(S.k(58, '이것이'), 3))
    tt = S.k(58, '예지예정론의')
    S.pop('#p58-halo', round(tt - 0.2, 3), scale=0.5, dur=0.8, ease='power2.out')
    S.tw(f"tl.fromTo('#p58-t', {{opacity: 0, scale: 1.3, filter: 'blur(14px)'}}, {{opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.5, ease: 'expo.out'}}, {tt});")
    S.cue(tt, 'glow')
