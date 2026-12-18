# NOTE: background names (sky_*) are the 예정론 film's own plates; a new film uses its own background set.
# ===================================================================== narration 9 (sentences 125-157) + ending

def big_line(S, id_, text, top, size, gold=False, width=1920, left=0, font=None):
    f = f'font-family:{font};' if font else ''
    S.add(f'<div class="abs" style="left:{left}px;width:{width}px;top:{top}px;text-align:center"><span id="{id_}" class="big{" gold" if gold else ""}" '
          f'style="display:inline-block;font-size:{size}px;{f}">{text}</span></div>')


def reveal(S, sel, t, sfx=None):
    S.tw(f"tl.fromTo('{sel}', {{opacity: 0, scale: 1.3, filter: 'blur(14px)'}}, {{opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.5, ease: 'expo.out'}}, {t});")
    if sfx:
        S.cue(t, sfx)


def pair(S, pre, sid_a, sid_b, god, human, god_icon, human_icon):
    """God's side on top, man's side below, joined by 그러나"""
    S.add(f'<div id="{pre}-gi" class="abs" style="left:150px;top:150px;width:220px;height:220px;display:flex;align-items:center;justify-content:center" data-layout-ignore>{god_icon}</div>')
    S.add(f'<div id="{pre}-g" class="titlebox" style="left:420px;top:190px;font-size:74px;background:#ffd24d">{god}</div>')
    S.add(f'<div id="{pre}-but" class="tag" style="left:780px;top:430px;font-size:56px">그러나</div>')
    S.add(f'<div id="{pre}-hi" class="abs" style="left:150px;top:540px;width:220px;height:330px;display:flex;align-items:flex-end;justify-content:center" data-layout-ignore>{human_icon}</div>')
    S.add(f'<div id="{pre}-h" class="titlebox" style="left:420px;top:600px;font-size:74px">{human}</div>')
    S.pop(f'#{pre}-gi', S.k(sid_a), scale=0.5)
    S.slam(f'#{pre}-g', round(S.k(sid_a) + 0.2, 3), sfx='glow')
    S.pop(f'#{pre}-but', S.k(sid_b))
    S.rise(f'#{pre}-hi', round(S.k(sid_b) + 0.1, 3), dy=80)
    S.slam(f'#{pre}-h', round(S.k(sid_b) + 0.35, 3))


FIG = lambda name, h, ratio=R_FIG: img('', name, 0, 0, h, ratio, cls='abs', style='position:relative').replace('id="" ', '')
CROSS = lambda h: img('', 'cross', 0, 0, h, R_CROSS, cls='abs', style='position:relative').replace('id="" ', '')


@shot([125], 'sky_gold')
def s_back(S):
    S.add(char('p125-nar', 'narrator_point', 1340, 330, 750))
    S.rise('#p125-nar', 0.1, dy=140)
    big_line(S, 'p125-a', '다시,', 280, 90, width=1300, font='Jua')
    big_line(S, 'p125-t', '처음의 질문으로', 400, 140, gold=True, width=1300)
    S.blurin('#p125-a', S.k(125, '이제'))
    reveal(S, '#p125-t', S.k(125, '처음의'), 'whsoft')


@shot([126], 'sky_heaven')
def s_question_again(S):
    xs = [70 + 255 * i for i in range(7)]
    for i, x in enumerate(xs):
        S.add(img(f'p126-f{i}', 'fig_front', x, 600, 470, R_FIG, cls='fig'))
    S.tw("tl.fromTo('#p126-f0,#p126-f1,#p126-f2,#p126-f3,#p126-f4,#p126-f5,#p126-f6', {opacity: 0, y: 80}, {opacity: 1, y: 0, duration: 0.4, ease: 'back.out(1.6)', stagger: 0.07}, 0.1);")
    S.add('<div class="center" style="top:150px"><span id="p126-t" class="titlebox" style="position:relative;display:inline-block;font-size:70px">태어나기도 전에<br><span class="red">누가 구원받을지 아셨을까?</span></span></div>')
    S.slam('#p126-t', S.k(126, '태어나기도'), sfx='lift')


@shot([127, 128], 'sky_heaven')
def s_yes_knows(S):
    S.add(halo('p127-halo', 460, 40, 1000, 0.8))
    big_line(S, 'p127-a', '그렇습니다', 250, 170, gold=True)
    big_line(S, 'p127-b', '하나님은 모든 것을 아십니다', 520, 96)
    S.pop('#p127-halo', S.k(127), scale=0.5, dur=0.8, ease='power2.out')
    reveal(S, '#p127-a', S.k(127), 'glow')
    S.blurin('#p127-b', S.k(128, '모든'), dur=0.4)


@shot([129], 'sky_storm')
def s_not_because(S):
    know_flow(S, 'p129', '모든 믿음과 불신앙을<br><span class="red">직접 결정</span>', '그래서<br><span class="gold" style="-webkit-text-stroke:3px #2b2118">미래를 아신다</span>', False, size=66)
    S.slam('#p129-l', S.k(129, '직접 결정'))
    S.pop('#p129-ar', round(S.k(129, '그 미래를') - 0.2, 3))
    S.slam('#p129-r', S.k(129, '그 미래를'))
    S.pop('#p129-m', S.k(129, '않습니다'), sfx='no')


@shot([130], 'sky_heaven')
def s_calls(S):
    S.add('<div id="p130-beam" class="beam" style="left:850px;top:-60px;width:220px;height:1060px" data-layout-ignore></div>')
    S.add(img('p130-hand', 'hand_down', 802, -150, 560, 360 / 640))
    S.add(img('p130-f', 'fig_up', 858, 620, 430, R_FIG, cls='fig'))
    S.add('<div id="p130-a" class="bubble tail-bl" style="left:1120px;top:170px;font-size:58px">먼저 은혜를</div>')
    S.add('<div id="p130-b" class="titlebox" style="left:90px;top:300px;font-size:68px">믿음으로<br><span class="red">응답하도록 부르심</span></div>')
    th = S.k(130, '먼저')
    S.tw(f"tl.fromTo('#p130-hand', {{y: -520}}, {{y: 0, duration: 1.0, ease: 'power3.out'}}, {round(th - 0.5, 3)});")
    S.beam('#p130-beam', th, sfx='glow')
    S.pop('#p130-f', 0.1)
    S.pop('#p130-a', round(th + 0.3, 3))
    S.slam('#p130-b', S.k(130, '응답하도록'))


@shot([131], 'sky_heaven')
def s_free_answer(S):
    S.add('<div id="p131-beam" class="beam" style="left:850px;top:-60px;width:220px;height:1060px" data-layout-ignore></div>')
    S.add(img('p131-hand', 'hand_down', 802, -150, 560, 360 / 640))
    S.add(img('p131-yes', 'fig_receive', 270, 620, 430, R_REC, cls='fig'))
    S.add(img('p131-no', 'fig_refuse', 1420, 620, 430, R_REF, cls='fig'))
    S.add(img('p131-chk', 'check', 325, 400, 160, 1))
    S.add(img('p131-x', 'xmark', 1445, 400, 160, 1))
    S.add('<div class="center" style="top:120px"><span id="p131-t" class="titlebox" style="position:relative;display:inline-block;font-size:66px">자유롭게 <span class="red">응답하거나 거절</span></span></div>')
    S.beam('#p131-beam', 0.1)
    S.rise('#p131-yes,#p131-no', 0.2, dy=120)
    S.slam('#p131-t', S.k(131, '자유롭게'))
    S.pop('#p131-chk', S.k(131, '응답하거나'), sfx='yes')
    S.pop('#p131-x', S.k(131, '거절할'), sfx='no')


@shot([132], 'sky_night')
def s_knows_who_all(S):
    S.add(halo('p132-halo', 460, -220, 1000, 0.8))
    groups = [('믿을', '누가 믿을지', 'fig_receive', R_REC), ('배교할', '누가 배교할지', 'fig_refuse', R_REF), ('끝까지', '누가 끝까지', 'fig_up', R_FIG)]
    for n, (key, label, f, r) in enumerate(groups):
        cx = 400 + 560 * n
        S.add(img(f'p132-f{n}', f, cx - round(380 * r / 2), 560, 380, r, cls='fig'))
        S.add(f'<div class="abs" style="left:{cx - 200}px;top:440px;width:400px;text-align:center"><span id="p132-l{n}" class="tag" style="position:relative;display:inline-block;font-size:52px">{label}</span></div>')
        t = S.k(132, key)
        S.rise(f'#p132-f{n}', t, dy=100)
        S.pop(f'#p132-l{n}', round(t + 0.15, 3))
    S.add('<div class="center" style="top:150px"><span id="p132-t" class="titlebox" style="position:relative;display:inline-block;font-size:76px;background:#ffd24d">완벽하게 아심</span></div>')
    tk = S.k(132, '완벽하게')
    S.pop('#p132-halo', round(tk - 0.2, 3), scale=0.5, dur=0.8, ease='power2.out')
    S.slam('#p132-t', tk, sfx='glow')


@shot([133], 'sky_heaven')
def s_to_eternal(S):
    S.add('<svg class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080" data-layout-ignore>'
          '<path id="p133-path" d="M 110 820 C 520 880, 700 620, 1040 670 S 1420 580, 1560 540" pathLength="1" fill="none" '
          'stroke="#c9a24a" stroke-width="14" stroke-linecap="butt" stroke-dasharray="0 1" /></svg>')
    S.add(halo('p133-halo', 1290, 0, 640, 0.95))
    S.add(img('p133-cross', 'cross', 1495, 150, 340, R_CROSS))
    pts = [(300, 848), (640, 756), (960, 670), (1270, 635)]
    for n, (x, y) in enumerate(pts):
        S.add(img(f'p133-f{n}', 'fig_right', x - 50, y - 210, 212, R_FIG, cls='fig'))
    S.add('<div id="p133-t" class="titlebox" style="left:100px;top:110px;font-size:66px">그리스도 안에서 끝까지 → <span class="red">영원한 구원</span></div>')
    S.tw("tl.fromTo('#p133-path', {strokeDasharray: '0 1'}, {strokeDasharray: '1 0', duration: 1.6, ease: 'power2.inOut'}, 0.1);")
    for n in range(4):
        S.pop(f'#p133-f{n}', round(0.35 + 0.3 * n, 3))
    S.pop('#p133-halo,#p133-cross', S.k(133, '영원한'), scale=0.4, dur=0.7, ease='back.out(1.6)')
    S.slam('#p133-t', S.k(133, '영원한'), sfx='glow')
    S.glow('#p133-f0,#p133-f1,#p133-f2,#p133-f3', round(S.k(133, '예정하셨습니다') - 0.3, 3), stagger=0.1)


@shot([134], 'sky_gold')
def s_rps_again(S):
    rps_pair(S, 'p134', 'rps_a_ready', 'rps_b_ready')
    S.add('<div class="center" style="top:200px"><span id="p134-t" class="titlebox" style="position:relative;display:inline-block;font-size:96px">다시, <span class="red">가위바위보</span></span></div>')
    S.slam('#p134-t', S.k(134, '가위바위보'), sfx='slide')


@shot([135], 'sky_gold')
def s_rps_free(S):
    for n, (h, word, key) in enumerate([('hand_scissors', '가위', '가위와'), ('hand_rock', '바위', '바위와'), ('hand_paper', '보', '보 가운데')]):
        x = 230 + 530 * n
        S.add(f'<div id="p135-c{n}" class="card" style="left:{x}px;top:200px;width:400px;height:480px">'
              f'<img src="assets/chars/{h}.png" alt="" style="position:absolute;left:43px;top:30px;width:300px;height:300px" />'
              f'<div style="position:absolute;left:0;top:350px;width:386px;text-align:center;font-family:BlackHan;font-size:80px;color:{INK}">{word}</div></div>')
        S.rise(f'#p135-c{n}', S.k(135, key), dy=90)
    S.add('<div class="center" style="top:760px"><span id="p135-t" class="tag" style="position:relative;display:inline-block;font-size:62px">자유롭게 결정</span></div>')
    S.pop('#p135-t', S.k(135, '자유롭게'), sfx='yes')


@shot([136], 'sky_heaven')
def s_rps_known(S):
    S.add(char('p136-a', 'rps_a_ready', 60, 420, 660))
    S.add(char('p136-b', 'rps_b_ready', 1370, 420, 660))
    S.add(halo('p136-halo', 610, 60, 700))
    S.add('<div id="p136-win" class="abs" style="left:800px;top:150px;width:320px;height:320px;border-radius:50%;overflow:hidden;'
          'border:9px solid #ffd24d;box-shadow:0 0 50px rgba(255,220,120,.9);background:#fff7e0">'
          '<img src="assets/chars/rps_b_win.png" alt="" style="position:absolute;left:-63px;top:-12px;width:446px;height:595px" /></div>')
    S.add('<div class="center" style="top:520px"><span id="p136-t" class="titlebox gold" style="position:relative;display:inline-block;font-size:66px;background:#2b2118">결과를 이미 아심</span></div>')
    S.rise('#p136-a,#p136-b', 0.1, dy=100)
    tk = S.k(136, '결과를')
    S.pop('#p136-halo', round(tk - 0.2, 3), scale=0.4, dur=0.7, ease='power2.out')
    S.pop('#p136-win', tk, sfx='glow', scale=0.3, dur=0.6, ease='back.out(1.6)')
    S.pop('#p136-t', round(S.k(136, '이미') + 0.1, 3))


@shot([137], 'sky_storm')
def s_not_cause(S):
    know_flow(S, 'p137', '하나님이 <span class="gold" style="-webkit-text-stroke:3px #2b2118">아시기 때문에</span>', '인간이 그렇게<br><span class="red">선택한다</span>', False, size=70)
    S.slam('#p137-l', S.k(137, '알고 계시기'))
    S.pop('#p137-ar', round(S.k(137, '인간이') - 0.2, 3))
    S.slam('#p137-r', S.k(137, '선택하는'))
    S.pop('#p137-m', S.k(137, '아닙니다'), sfx='no')


@shot([138], 'sky_heaven')
def s_is_known(S):
    know_flow(S, 'p138', '인간의 <span class="red">실제 선택</span>', '하나님이<br><span class="gold" style="-webkit-text-stroke:3px #2b2118">완벽하게 아심</span>', True, size=70)
    S.slam('#p138-l', S.k(138, '실제로'))
    S.pop('#p138-ar', round(S.k(138, '하나님께서') - 0.2, 3))
    S.slam('#p138-r', S.k(138, '완벽하게'))
    S.pop('#p138-m', round(S.k(138, '알고') + 0.2, 3), sfx='yes')


@shot([139], 'sky_night')
def s_eternal_knowledge(S):
    S.add(halo('p139-halo', 300, 60, 800, 0.55))
    S.add(char('p139-nar', 'narrator_think', 1340, 330, 750))
    S.rise('#p139-nar', 0.1, dy=140)
    big_line(S, 'p139-t', '영원하신 하나님의 지식', 250, 104, gold=True, width=1320)
    S.add('<div class="abs" style="left:0;width:1320px;top:500px;text-align:center"><span id="p139-s" class="titlebox" style="position:relative;display:inline-block;font-size:66px">완전히 <span class="red">이해할 수 없음</span></span></div>')
    S.pop('#p139-halo', S.k(139, '영원하신'), scale=0.5, dur=0.8, ease='power2.out')
    reveal(S, '#p139-t', S.k(139, '영원하신'), 'glow')
    S.slam('#p139-s', S.k(139, '이해할'))


@shot([140], 'sky_grey')
def s_not_contradiction(S):
    versus(S, 'p140', '이해하기<br><span class="red">어렵다</span>', '논리적<br><span class="red">모순이다</span>', size=78)
    S.add('<div class="center" style="top:760px"><span id="p140-t" class="tag" style="position:relative;display:inline-block;font-size:60px">같은 말이 아닙니다</span></div>')
    S.slam('#p140-l', S.k(140, '이해하기'))
    S.slam('#p140-r', S.k(140, '논리적인'))
    S.pop('#p140-mid', round(S.k(140, '모순을') + 0.2, 3), sfx='no')
    S.pop('#p140-t', round(S.k(140, '모순을') + 0.4, 3))


@shot([141], 'sky_night')
def s_deep_mystery(S):
    S.add(halo('p141-halo', 260, 0, 1000, 0.6))
    S.add(char('p141-nar', 'narrator_warm', 1360, 330, 750))
    S.rise('#p141-nar', 0.1, dy=140)
    big_line(S, 'p141-a', '예정론의 깊은', 250, 80, width=1380, font='Jua')
    big_line(S, 'p141-t', '신비', 380, 260, gold=True, width=1380)
    S.blurin('#p141-a', S.k(141, '예정론의'))
    tm = S.k(141, '신비가')
    S.pop('#p141-halo', round(tm - 0.2, 3), scale=0.5, dur=0.9, ease='power2.out')
    reveal(S, '#p141-t', tm, 'glow')


@shot([142, 143], 'sky_gold')
def s_pair1(S):
    pair(S, 'p142', 142, 143, '하나님은 모든 것을 아신다', '인간의 선택은 <span class="red">무의미하지 않다</span>',
         halo('', 0, 0, 220, 0.9).replace('id="" ', '').replace('class="abs" style="left:0px;top:0px;', 'class="abs" style="position:relative;') + '',
         FIG('fig_think', 300))


@shot([144, 145], 'sky_heaven')
def s_pair2(S):
    pair(S, 'p144', 144, 145, '하나님은 구원을 <span class="red">먼저</span> 마련하셨다', '인간은 믿음으로 <span class="red">응답해야</span> 한다',
         CROSS(210), FIG('fig_receive', 300, R_REC))


@shot([146, 147], 'sky_gold')
def s_pair3(S):
    pair(S, 'p146', 146, 147, '최종 구원 계획은 <span class="red">확실하다</span>', '끝까지 믿음 안에 <span class="red">머물도록</span>',
         crown('', 0, 0, 210).replace('id="" ', '').replace('class="abs" style="left:0px;top:0px;', 'class="abs" style="position:relative;'),
         FIG('fig_up', 300))


@shot([148], 'sky_storm')
def s_not_fate(S):
    S.add(char('p148-cage', 'fate_caged', 120, 300, 720))
    S.add(img('p148-x', 'xmark', 400, 380, 260, 1))
    S.add('<div id="p148-t" class="titlebox" style="left:900px;top:330px;font-size:70px">예정론은<br>인간을 <span class="red">운명에 가두는</span><br>교리가 아니다</div>')
    S.rise('#p148-cage', 0.1, dy=100)
    S.slam('#p148-t', S.k(148, '운명에'))
    S.pop('#p148-x', S.k(148, '안 됩니다'), sfx='no')


@shot([149], 'sky_heaven')
def s_awaken(S):
    items = [('전지성과', '놀라운 전지성', crown('', 0, 0, 230).replace('id="" ', '').replace('class="abs" style="left:0px;top:0px;', 'class="abs" style="position:relative;')),
             ('은혜,', '은혜', img('', 'hand_down', 0, 0, 280, 360 / 640, cls='abs', style='position:relative').replace('id="" ', '')),
             ('책임을', '인간의 책임', char('', 'believer_pray', 0, 0, 280, style='position:relative;filter:none').replace('id="" ', ''))]
    for n, (key, label, icon) in enumerate(items):
        x = 150 + 570 * n
        S.add(f'<div id="p149-c{n}" class="card" style="left:{x}px;top:220px;width:480px;height:520px">'
              f'<div style="position:absolute;left:0;top:30px;width:466px;height:320px;display:flex;align-items:flex-end;justify-content:center;overflow:hidden">{icon}</div>'
              f'<div style="position:absolute;left:0;top:390px;width:466px;text-align:center;font-family:BlackHan;font-size:64px;color:{INK}">{label}</div></div>')
        S.rise(f'#p149-c{n}', S.k(149, key), sfx='slide' if n == 0 else None, dy=90)
    S.add('<div class="center" style="top:80px"><span id="p149-t" class="titlebox" style="position:relative;display:inline-block;font-size:62px;background:#ffd24d">함께 일깨우는 교리</span></div>')
    S.slam('#p149-t', S.k(149, '일깨우는'), sfx='glow')


@shot([150], 'sky_night')
def s_tomorrow(S):
    S.add(halo('p150-halo', 460, 60, 1000, 0.6))
    big_line(S, 'p150-a', '내일', 240, 200, gold=True)
    S.add('<div class="center" style="top:540px"><span id="p150-t" class="titlebox" style="position:relative;display:inline-block;font-size:70px">우리의 선택을 <span class="red">이미 아심</span></span></div>')
    reveal(S, '#p150-a', S.k(150, '내일'), 'glow')
    S.pop('#p150-halo', S.k(150, '내일'), scale=0.5, dur=0.8, ease='power2.out')
    S.slam('#p150-t', S.k(150, '이미'))


@shot([151], 'sky_gold')
def s_today(S):
    S.add(char('p151-gm', 'believer_read', 1100, 300, 780))
    big_line(S, 'p151-a', '오늘', 200, 200, gold=True, width=1100)
    S.add('<div class="abs" style="left:0;width:1100px;top:500px;text-align:center"><span id="p151-t" class="titlebox" style="position:relative;display:inline-block;font-size:66px">말씀 앞에서<br><span class="red">믿음으로 응답</span></span></div>')
    S.rise('#p151-gm', 0.1, dy=120)
    reveal(S, '#p151-a', S.k(151, '오늘'), 'thump')
    S.slam('#p151-t', S.k(151, '믿음으로'))


@shot([152], 'sky_heaven')
def s_begin_grace(S):
    S.add(halo('p152-halo', 160, 120, 760, 0.9))
    S.add(img('p152-cross', 'cross', 400, 220, 440, R_CROSS))
    S.add('<div id="p152-t" class="titlebox" style="left:1000px;top:380px;font-size:80px">구원의 <span class="red">시작</span><br>= 하나님의 은혜</div>')
    S.pop('#p152-halo,#p152-cross', S.k(152, '구원의'), scale=0.5, dur=0.7, ease='power2.out')
    S.slam('#p152-t', S.k(152, '은혜입니다'), sfx='glow')


@shot([153], 'sky_heaven')
def s_helps_end(S):
    S.add('<div id="p153-beam" class="beam" style="left:440px;top:-60px;width:300px;height:1060px" data-layout-ignore></div>')
    S.add(img('p153-hand', 'hand_down', 410, -150, 560, 360 / 640))
    S.add(img('p153-f', 'fig_happy', 485, 600, 420, R_FIG, cls='fig'))
    S.add('<div id="p153-t" class="titlebox" style="left:1000px;top:380px;font-size:80px"><span class="red">끝까지</span> 도우시는 분<br>= 하나님</div>')
    S.tw(f"tl.fromTo('#p153-hand', {{y: -500}}, {{y: 0, duration: 0.9, ease: 'power3.out'}}, 0.05);")
    S.beam('#p153-beam', 0.3)
    S.pop('#p153-f', 0.2)
    S.slam('#p153-t', S.k(153, '끝까지'), sfx='glow')
    S.glow('#p153-f', round(S.k(153, '하나님이십니다'), 3))


@shot([154], 'sky_gold')
def s_our_part(S):
    S.add(char('p154-gm', 'believer_pray', 1120, 300, 780))
    S.add('<div id="p154-a" class="tag" style="left:200px;top:250px;font-size:58px">은혜 가운데</div>')
    S.add('<div id="p154-t" class="titlebox" style="left:160px;top:400px;font-size:78px">믿음을 지키며 사는 것<br>= <span class="red">우리의 책임</span></div>')
    S.rise('#p154-gm', 0.1, dy=120)
    S.pop('#p154-a', S.k(154, '은혜'))
    S.slam('#p154-t', S.k(154, '책임'), sfx='yes')


@shot([155], 'sky_night')
def s_not_erase(S):
    know_flow(S, 'p155', '하나님의<br><span class="gold" style="-webkit-text-stroke:3px #2b2118">완전한 지식</span>', '인간의 자유를<br><span class="red">지워 버림</span>', False, size=70)
    S.slam('#p155-l', S.k(155, '완전한'))
    S.pop('#p155-ar', round(S.k(155, '인간의') - 0.2, 3))
    S.slam('#p155-r', S.k(155, '지워'))
    S.tw(f"tl.fromTo('#p155-r', {{opacity: 1}}, {{opacity: 0.45, duration: 0.5, immediateRender: false}}, {round(S.k(155, '지워') + 0.4, 3)});")
    S.pop('#p155-m', S.k(155, '않습니다'), sfx='no')


@shot([156], 'sky_heaven')
def s_every_moment(S):
    S.add('<div id="p156-arc" class="abs" style="left:160px;top:60px;width:1600px;height:520px;border-radius:50%;'
          'background:radial-gradient(ellipse, rgba(255,236,170,.75) 0%, rgba(255,220,140,.25) 45%, rgba(255,220,140,0) 70%)" data-layout-ignore></div>')
    figs = [('fig_think', R_FIG), ('fig_receive', R_REC), ('fig_front', R_FIG), ('fig_happy', R_FIG), ('fig_up', R_FIG)]
    for n, (f, r) in enumerate(figs):
        cx = 260 + 350 * n
        S.add(img(f'p156-f{n}', f, cx - round(360 * r / 2), 620, 360, r, cls='fig'))
        S.tw(f"tl.fromTo('#p156-f{n}', {{opacity: 0, y: 80}}, {{opacity: 1, y: 0, duration: 0.4, ease: 'back.out(1.6)'}}, {round(S.k(156, '자유롭게') + 0.12 * n - 0.4, 3)});")
    S.add('<div class="center" style="top:200px"><span id="p156-t" class="titlebox" style="position:relative;display:inline-block;font-size:72px;background:#ffd24d">모든 순간을 <span class="red">영원히 아심</span></span></div>')
    tk = S.k(156, '영원히')
    S.pop('#p156-arc', round(tk - 0.3, 3), scale=0.6, dur=0.8, ease='power2.out')
    S.slam('#p156-t', tk, sfx='glow')
    S.glow('#p156-f0,#p156-f1,#p156-f2,#p156-f3,#p156-f4', round(tk + 0.2, 3), stagger=0.1)


@shot([157], 'sky_heaven')
def s_faithful_end(S):
    S.css.append("#root .rays { position: absolute; left: -340px; top: -1100px; width: 2600px; height: 2600px; border-radius: 50%;"
                 " background: repeating-conic-gradient(from 0deg, rgba(255,250,222,.4) 0deg 5deg, rgba(255,250,222,0) 5deg 15deg);"
                 " -webkit-mask-image: radial-gradient(circle, #000 10%, transparent 62%); mask-image: radial-gradient(circle, #000 10%, transparent 62%); }")
    S.add('<div id="p157-rays" class="rays" data-layout-ignore></div>')
    d = round(S.end - S.start, 3)
    S.tw(f"tl.fromTo('#p157-rays', {{rotation: 0, opacity: 0.5}}, {{rotation: 26, opacity: 1, duration: {d}, ease: 'none'}}, 0);")
    S.add(crown('p157-crown', 810, 140, 300))
    big_line(S, 'p157-a', '그 모든 과정 가운데', 380, 76, font='Jua')
    big_line(S, 'p157-t', '구원 계획을 신실하게 이루어 가시는 하나님', 500, 88, gold=True)
    S.pop('#p157-crown', S.k(157, '그 모든'), scale=0.5, dur=0.6, ease='back.out(1.6)')
    S.blurin('#p157-a', S.k(157, '그 모든'))
    reveal(S, '#p157-t', S.k(157, '신실하게'), 'glow')
    # ending: the film's title returns, then fade to black
    te = S.L(kend(157) + 0.8)
    S.tw(f"tl.to('#p157-crown,#p157-a,#p157-t', {{opacity: 0, duration: 0.5, ease: 'power2.in'}}, {round(te - 0.5, 3)});")
    S.add('<div class="center" style="top:420px"><span id="p157-w1" class="big" style="display:inline-block;font-size:170px">기독교와</span>'
          '<span style="display:inline-block;width:40px"></span><span id="p157-w2" class="big gold" style="display:inline-block;font-size:170px">예정론</span></div>')
    S.add('<div id="p157-black" class="abs" style="left:0;top:0;width:1920px;height:1080px;background:#000" data-layout-ignore></div>')
    S.blurin('#p157-w1', te, dur=0.4)
    reveal(S, '#p157-w2', round(te + 0.35, 3), 'bloom')
    S.tw(f"tl.fromTo('#p157-black', {{opacity: 0}}, {{opacity: 1, duration: 1.4, ease: 'power2.in'}}, {round(d - 1.6, 3)});")
