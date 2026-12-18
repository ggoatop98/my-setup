# NOTE: background names (sky_*) are the 예정론 film's own plates; a new film uses its own background set.
# ===================================================================== narration 5 (sentences 59-76)

def versus(S, pre, left, right, mid='≠', mid_color='#e2382d', y=360, size=76):
    S.add(f'<div id="{pre}-l" class="titlebox" style="left:110px;top:{y}px;font-size:{size}px">{left}</div>')
    S.add(f'<div class="abs" style="left:760px;width:400px;top:{y - 20}px;text-align:center"><span id="{pre}-mid" class="big" '
          f'style="display:inline-block;font-size:150px;color:{mid_color}">{mid}</span></div>')
    S.add(f'<div id="{pre}-r" class="titlebox" style="right:110px;top:{y}px;font-size:{size}px">{right}</div>')


@shot([59], 'sky_storm')
def s_objection(S):
    S.add(char('p59-obj', 'objector_ask', 80, 330, 750))
    S.rise('#p59-obj', 0.1, sfx='whsoft', dy=140)
    S.add('<div class="abs" style="left:700px;width:1220px;top:260px;text-align:center"><span id="p59-t" class="big red" style="display:inline-block;font-size:230px">반론</span></div>')
    S.add('<div class="abs" style="left:700px;width:1220px;top:560px;text-align:center"><span id="p59-s" class="bar" style="font-size:56px">여기서 한 가지 반론이 가능합니다</span></div>')
    S.slam('#p59-t', S.k(59, '반론이'), sfx='thump')
    S.blurin('#p59-s', S.k(59, '한 가지'))


@shot([60], 'sky_storm')
def s_merit_q(S):
    S.add(char('p60-obj', 'objector_doubt', 80, 330, 750))
    S.add('<div id="p60-b" class="bubble tail-bl" style="left:700px;top:230px;font-size:64px;text-align:left;line-height:1.35">'
          '자유롭게 믿기로 선택한다면,<br>결국 구원은 <span id="p60-h" style="color:#2b2118">인간의 공로</span>가<br>되는 것 아닙니까?</div>')
    S.pop('#p60-b', S.k(60, '인간이'), sfx='lift')
    S.tw(f"tl.fromTo('#p60-h', {{color: '#2b2118'}}, {{color: '#c0281e', duration: 0.35}}, {S.k(60, '공로가')});")


@shot([61], 'sky_grey')
def s_ground_vs_response(S):
    S.add(char('p61-nar', 'narrator_point', 1380, 330, 750))
    S.rise('#p61-nar', 0.1, dy=140)
    S.add('<div id="p61-a" class="card" style="left:110px;top:230px;width:540px;height:460px;background:rgba(255,248,220,.97)">'
          + img('p61-ia', 'cross', 190, 40, 220, R_CROSS, cls='abs')
          + f'<div style="position:absolute;left:0;top:300px;width:526px;text-align:center;font-family:BlackHan;font-size:70px;color:{INK}">구원의 <span style="color:#b3261e">근거</span></div></div>')
    S.add(f'<div id="p61-b" class="card" style="left:770px;top:230px;width:540px;height:460px">'
          + img('p61-ib', 'fig_receive', 200, 50, 230, R_REC, cls='abs')
          + f'<div style="position:absolute;left:0;top:300px;width:526px;text-align:center;font-family:BlackHan;font-size:70px;color:{INK}">구원에 대한 <span style="color:#b3261e">응답</span></div></div>')
    S.add('<div class="abs" style="left:0;width:1420px;top:760px;text-align:center"><span id="p61-t" class="tag" style="position:relative;display:inline-block;font-size:60px">구별해야 합니다</span></div>')
    S.rise('#p61-a', S.k(61, '근거와'), sfx='slide', dy=90)
    S.rise('#p61-b', S.k(61, '응답을'), dy=90)
    S.pop('#p61-t', S.k(61, '구별해야'))


@shot([62], 'sky_gold')
def s_eph289(S):
    S.add(char('p62-paul', 'paul_teach', 1250, 300, 780))
    S.add('<div id="p62-pt" class="tag" style="left:1470px;top:880px">바울</div>')
    S.rise('#p62-paul', 0.1, sfx='whsoft', dy=120)
    S.pop('#p62-pt', 0.45)
    S.add(verse_card('p62-card', 100, 170, 1100, 700, '에베소서 2장 8-9절',
                     '"너희가 <span id="p62-h1">그 은혜를 인하여</span><br><span id="p62-h2">믿음으로 말미암아</span> 구원을 얻었나니<br>'
                     '이것이 너희에게서 난 것이 아니요<br>하나님의 선물이라<br><span id="p62-h3">행위에서 난 것이 아니니</span><br>이는 누구든지 자랑치 못하게 함이니라"', 48))
    S.rise('#p62-card', S.k(62, '에베소서'), sfx='page', dy=80)
    hl(S, '#p62-h1', S.k(62, '은혜로'))
    hl(S, '#p62-h2', S.k(62, '믿음을'))
    hl(S, '#p62-h3', S.k(62, '행위에서'))


@shot([63], 'sky_heaven')
def s_cross_res(S):
    S.add(halo('p63-halo', 140, 110, 760, 0.9))
    S.add(img('p63-cross', 'cross', 380, 210, 460, R_CROSS))
    S.add(char('p63-jesus', 'jesus_invite', 1130, 300, 780))
    S.add('<div class="center" style="top:60px"><span id="p63-t" class="titlebox" style="position:relative;display:inline-block;font-size:70px">구원의 근거는 <span class="red">오직</span></span></div>')
    S.add('<div id="p63-t1" class="tag" style="left:400px;top:720px;font-size:60px">십자가</div>')
    S.add('<div id="p63-t2" class="tag" style="left:1400px;top:220px;font-size:60px">부활</div>')
    S.blurin('#p63-t', S.k(63, '근거는'))
    tc = S.k(63, '십자가와')
    S.pop('#p63-halo', round(tc - 0.1, 3), scale=0.4, dur=0.8, ease='power2.out')
    S.pop('#p63-cross', tc, sfx='glow', scale=0.6)
    S.pop('#p63-t1', round(tc + 0.25, 3))
    tr = S.k(63, '부활')
    S.rise('#p63-jesus', round(tr - 0.2, 3), dy=140)
    S.glow('#p63-jesus', round(tr + 0.2, 3))
    S.pop('#p63-t2', round(tr + 0.25, 3))


@shot([64], 'sky_storm')
def s_cannot(S):
    S.add(char('p64-pit', 'fallen_reach', 610, 300, 760))
    S.add('<div id="p64-a" class="tag" style="left:120px;top:260px;font-size:58px">죄로 타락한 인간</div>')
    S.add('<div id="p64-b" class="titlebox" style="left:1240px;top:330px;font-size:70px">자신의 능력만으로는<br><span class="red">나아갈 수 없음</span></div>')
    S.rise('#p64-pit', 0.1, dy=100)
    S.pop('#p64-a', S.k(64, '죄로'))
    S.slam('#p64-b', S.k(64, '나아갈 수'), sfx='no')


@shot([65], 'sky_heaven')
def s_grace_first(S):
    S.add('<div id="p65-beam" class="beam" style="left:800px;top:-60px;width:320px;height:1060px" data-layout-ignore></div>')
    S.add(char('p65-pit', 'fallen_reach', 610, 380, 700))
    S.add(img('p65-hand', 'hand_down', 860, -200, 520, 360 / 640))
    S.add('<div id="p65-t" class="titlebox" style="left:110px;top:200px;font-size:84px;background:#ffd24d">하나님이<br><span class="red">먼저</span> 은혜를</div>')
    th = S.k(65, '먼저')
    S.tw(f"tl.fromTo('#p65-hand', {{y: -480}}, {{y: 0, duration: 1.0, ease: 'power3.out'}}, {round(th - 0.3, 3)});")
    S.beam('#p65-beam', th, sfx='glow')
    S.slam('#p65-t', round(th + 0.2, 3))
    S.glow('#p65-pit', round(th + 0.6, 3))


@shot([66], 'sky_grey')
def s_two_claims(S):
    versus(S, 'p66', '은혜가 <span class="red">먼저</span><br>필요하다', '은혜를 <span class="red">거절할 수</span><br><span class="red">없다</span>', size=72)
    S.add(img('p66-ok', 'check', 520, 160, 160, 1))
    S.add('<div class="center" style="top:760px"><span id="p66-t" class="tag" style="position:relative;display:inline-block;font-size:60px">서로 다른 주장</span></div>')
    S.slam('#p66-l', S.k(66, '먼저 필요하다는'))
    S.pop('#p66-ok', round(S.k(66, '먼저 필요하다는') + 0.4, 3), sfx='yes')
    S.slam('#p66-r', S.k(66, '거절할 수'))
    S.pop('#p66-mid', S.k(66, '서로 다릅니다'))
    S.pop('#p66-t', round(S.k(66, '거절할 수') + 0.5, 3))


@shot([67], 'sky_red')
def s_stephen(S):
    S.add(char('p67-st', 'stephen_rebuke', 40, 330, 750))
    S.add(char('p67-sh', 'sanhedrin_group', 900, 470, 600))
    S.add('<div id="p67-stt" class="tag" style="left:250px;top:880px">스데반</div>')
    S.add('<div class="center" style="top:60px"><span id="p67-ref" class="bar" style="font-size:58px">사도행전 7장 51절</span></div>')
    S.add('<div id="p67-t" class="titlebox" style="left:1140px;top:250px;font-size:66px">성령을 <span class="red">거스르는</span> 사람들</div>')
    S.blurin('#p67-ref', S.k(67, '사도행전'), sfx='page')
    S.slide('#p67-st', round(S.k(67, '스데반은') - 0.3, 3), sfx='whsoft', dx=-420)
    S.pop('#p67-stt', round(S.k(67, '스데반은') + 0.2, 3))
    S.rise('#p67-sh', round(S.k(67, '성령을') - 0.2, 3), dy=120)
    S.slam('#p67-t', S.k(67, '거스르는'))


@shot([68], 'sky_storm')
def s_jesus_lament(S):
    S.add(char('p68-j', 'jesus_lament', 60, 300, 780))
    S.add('<div class="center" style="top:60px"><span id="p68-ref" class="bar" style="font-size:58px">마태복음 23장 37절</span></div>')
    xs = [1020, 1200, 1380, 1560]
    for n, x in enumerate(xs):
        S.add(img(f'p68-f{n}', 'fig_refuse', x, 600, 400, R_REF, cls='fig'))
    S.add('<div id="p68-t" class="titlebox" style="left:1050px;top:280px;font-size:72px">그들이 <span class="red">원하지 않았다</span></div>')
    S.blurin('#p68-ref', S.k(68, '마태복음'), sfx='page')
    S.rise('#p68-j', round(S.k(68, '예수님께서는') - 0.3, 3), dy=120)
    tw_ = S.k(68, '원하지')
    S.tw(f"tl.fromTo('#p68-f0,#p68-f1,#p68-f2,#p68-f3', {{opacity: 0, y: 100}}, {{opacity: 1, y: 0, duration: 0.45, ease: 'back.out(1.6)', stagger: 0.1}}, {S.k(68, '모으려')});")
    S.slam('#p68-t', tw_, sfx='no')


@shot([69], 'sky_grey')
def s_resist(S):
    S.add('<div id="p69-beam" class="beam" style="left:650px;top:-60px;width:260px;height:1060px" data-layout-ignore></div>')
    S.add(img('p69-f', 'fig_refuse', 1000, 560, 460, R_REF, cls='fig'))
    S.add('<div id="p69-g" class="bubble tail-br" style="left:300px;top:200px;font-size:58px">말씀과 성령의 역사</div>')
    S.add('<div id="p69-t" class="titlebox" style="left:1200px;top:290px;font-size:76px">인간은<br><span class="red">저항할 수 있다</span></div>')
    S.beam('#p69-beam', 0.1)
    S.pop('#p69-f', 0.2)
    S.pop('#p69-g', S.k(69, '하나님의 말씀과'))
    S.slam('#p69-t', S.k(69, '저항할'), sfx='thump')


@shot([70], 'sky_grey')
def s_calvin_distinct(S):
    S.add(char('p70-cal', 'calvin_teach', 1240, 270, 810))
    S.add('<div id="p70-ct" class="tag" style="left:1460px;top:870px">칼빈</div>')
    S.rise('#p70-cal', 0.1, sfx='whsoft', dy=120)
    S.pop('#p70-ct', 0.45)
    S.add('<div class="abs" style="left:0;width:1240px;top:80px;text-align:center"><span id="p70-c" class="titlebox" style="position:relative;display:inline-block;font-size:62px">칼빈주의의 구별</span></div>')
    S.add('<div id="p70-a" class="titlebox" style="left:90px;top:360px;font-size:70px">일반적인<br><span class="red">저항</span></div>')
    S.add('<div id="p70-mid" class="abs big" style="left:520px;top:350px;font-size:150px;color:#e2382d">≠</div>')
    S.add('<div id="p70-b" class="titlebox" style="left:690px;top:360px;font-size:70px;background:#ffd24d">구원을 위한<br>효과적인 은혜</div>')
    S.blurin('#p70-c', S.k(70, '칼빈주의는'))
    S.slam('#p70-a', S.k(70, '저항과'))
    S.slam('#p70-b', S.k(70, '효과적인'))
    S.pop('#p70-mid', S.k(70, '구별합니다'))


@shot([71], 'sky_gold')
def s_real_response(S):
    S.add(char('p71-nar', 'narrator_point', 110, 330, 750))
    S.rise('#p71-nar', 0.1, dy=140)
    S.add(img('p71-bible', 'bible', 940, 160, 300, 460 / 340))
    S.add('<div id="p71-t" class="titlebox" style="left:800px;top:520px;font-size:76px">인간의 응답은<br><span class="red">실제적인 것</span></div>')
    S.add('<div id="p71-tag" class="tag" style="left:1420px;top:440px;font-size:56px">주목!</div>')
    S.rise('#p71-bible', S.k(71, '성경이'), sfx='page', dy=80)
    S.slam('#p71-t', S.k(71, '실제적인'))
    S.pop('#p71-tag', S.k(71, '주목합니다'))


@shot([72], 'sky_heaven')
def s_god_first(S):
    S.add('<div class="center" style="top:60px"><span id="p72-chip" class="titlebox" style="position:relative;display:inline-block;font-size:66px;background:#ffd24d">하나님이 <span class="red">먼저</span></span></div>')
    S.blurin('#p72-chip', 0.15)
    for n, (key, label, icon) in enumerate([('구원을', '구원을<br>마련하심', img('p72-i0', 'cross', 0, 0, 250, R_CROSS, cls='abs', style='position:relative')),
                                            ('믿을 수', '믿을 수 있도록<br>역사하심', img('p72-i1', 'hand_down', 0, 0, 280, 360 / 640, cls='abs', style='position:relative'))]):
        x = 330 + 690 * n
        S.add(f'<div id="p72-c{n}" class="card" style="left:{x}px;top:220px;width:570px;height:600px">'
              f'<div style="position:absolute;left:0;top:24px;width:556px;text-align:center;font-family:BlackHan;font-size:66px;color:#b3261e">{n + 1}</div>'
              f'<div style="position:absolute;left:0;top:110px;width:556px;height:290px;display:flex;align-items:flex-end;justify-content:center;overflow:hidden">{icon}</div>'
              f'<div style="position:absolute;left:0;top:420px;width:556px;text-align:center;font-family:BlackHan;font-size:60px;color:{INK};line-height:1.25">{label}</div></div>')
        S.rise(f'#p72-c{n}', S.k(72, key), sfx='slide' if n == 0 else 'glow', dy=90)


@shot([73], 'sky_heaven')
def s_accept_refuse(S):
    S.add('<div id="p73-beam" class="beam" style="left:850px;top:-60px;width:220px;height:1060px" data-layout-ignore></div>')
    S.add(img('p73-hand', 'hand_down', 802, -150, 560, 360 / 640))
    S.add(img('p73-yes', 'fig_receive', 270, 620, 430, R_REC, cls='fig'))
    S.add(img('p73-no', 'fig_refuse', 1420, 620, 430, R_REF, cls='fig'))
    S.add(img('p73-chk', 'check', 325, 400, 160, 1))
    S.add('<div id="p73-chkt" class="tag" style="left:270px;top:270px">받아들임</div>')
    S.add(img('p73-x', 'xmark', 1445, 400, 160, 1))
    S.add('<div id="p73-xt" class="tag" style="left:1440px;top:270px">거절</div>')
    S.beam('#p73-beam', 0.1)
    S.rise('#p73-yes,#p73-no', 0.2, dy=120)
    ty, tn = S.k(73, '받아들이거나'), S.k(73, '거절할')
    S.pop('#p73-chk', ty, sfx='yes')
    S.pop('#p73-chkt', round(ty + 0.1, 3))
    S.glow('#p73-yes', ty)
    S.pop('#p73-x', tn, sfx='no')
    S.pop('#p73-xt', round(tn + 0.1, 3))


@shot([74], 'sky_gold')
def s_gift(S):
    S.add(char('p74-boy', 'gift_receive', 90, 300, 780))
    S.rise('#p74-boy', S.k(74, '선물을'), sfx='whsoft', dy=120)
    S.add('<div id="p74-a" class="titlebox" style="left:880px;top:200px;font-size:66px">선물을 받은 사람 ≠<br><span class="red">선물을 만든 사람</span></div>')
    S.add('<div id="p74-b" class="titlebox" style="left:880px;top:520px;font-size:66px;background:#ffd24d">믿음으로 받은 구원 =<br><span class="red">공로</span>?</div>')
    S.add(img('p74-x', 'xmark', 1570, 470, 200, 1))
    S.slam('#p74-a', S.k(74, '만들어'))
    S.slam('#p74-b', S.k(74, '믿음으로'))
    S.pop('#p74-x', S.k(74, '공로로'), sfx='no')


@shot([75], 'sky_gold')
def s_not_compete(S):
    versus(S, 'p75', '하나님의 <span class="gold" style="-webkit-text-stroke:3px #2b2118">은혜</span>', '인간의 <span class="red">믿음</span>', mid='VS', mid_color='#17171b', y=380, size=86)
    S.add(img('p75-x', 'xmark', 865, 345, 190, 1))
    S.add('<div class="center" style="top:640px"><span id="p75-t" class="tag" style="position:relative;display:inline-block;font-size:62px">경쟁하는 관계가 아니다</span></div>')
    S.slam('#p75-l', S.k(75, '은혜와'))
    S.slam('#p75-r', S.k(75, '믿음은'))
    S.pop('#p75-mid', round(S.k(75, '믿음은') + 0.3, 3))
    S.pop('#p75-x', S.k(75, '아닙니다'), sfx='no')
    S.pop('#p75-t', S.k(75, '경쟁하는'))


@shot([76], 'sky_heaven')
def s_grace_then_faith(S):
    S.add(char('p76-nar', 'narrator_warm', 1380, 330, 750))
    S.rise('#p76-nar', 0.1, dy=140)
    S.add('<div id="p76-a" class="titlebox" style="left:100px;top:300px;font-size:80px;background:#ffd24d">① 하나님의 은혜</div>')
    S.add('<div class="abs" style="left:230px;top:440px;width:220px;height:90px;transform:rotate(40deg)" data-layout-ignore>' + arrow('p76-ar', 0, 0, 220) + '</div>')
    S.add('<div id="p76-b" class="titlebox" style="left:400px;top:600px;font-size:80px">② 믿음으로 <span class="red">응답</span></div>')
    S.add('<div id="p76-tag" class="tag" style="left:900px;top:330px;font-size:56px">먼저</div>')
    S.slam('#p76-a', S.k(76, '하나님의 은혜가'))
    S.pop('#p76-tag', S.k(76, '먼저'))
    S.pop('#p76-ar', round(S.k(76, '인간은') - 0.2, 3))
    S.slam('#p76-b', S.k(76, '믿음으로'), sfx='yes')
