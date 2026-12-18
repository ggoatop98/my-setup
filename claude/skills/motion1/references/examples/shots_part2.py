# NOTE: background names (sky_*) are the 예정론 film's own plates; a new film uses its own background set.
# ===================================================================== narration 2 (sentences 13-25)
SPEED_CSS = ("#root .speed { position: absolute; left: -300px; top: -700px; width: 2520px; height: 2520px; border-radius: 50%;"
             " background: repeating-conic-gradient(from 0deg, rgba(255,255,255,.42) 0deg 2deg, rgba(255,255,255,0) 2deg 9deg);"
             " -webkit-mask-image: radial-gradient(circle, transparent 18%, #000 46%); mask-image: radial-gradient(circle, transparent 18%, #000 46%); }")


@shot([13], 'sky_night')
def s_alltime(S):
    S.add('<div class="center" style="top:110px"><span id="p13-t" class="big gold" style="display:inline-block;font-size:96px">모든 것을 아시는 하나님</span></div>')
    S.blurin('#p13-t', 0.2, dur=0.4)
    S.add('<div id="p13-halo" class="abs" style="left:160px;top:250px;width:1600px;height:560px;border-radius:50%;'
          'background:radial-gradient(ellipse, rgba(255,236,170,.55) 0%, rgba(255,220,140,.22) 40%, rgba(255,220,140,0) 70%)" data-layout-ignore></div>')
    S.add('<svg class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080" data-layout-ignore>'
          '<path id="p13-line" d="M 260 620 L 1660 620" pathLength="1" fill="none" stroke="#ffe7a8" stroke-width="12" stroke-linecap="butt" stroke-dasharray="0 1" /></svg>')
    t_past = S.k(13, '과거')
    S.tw(f"tl.fromTo('#p13-line', {{strokeDasharray: '0 1'}}, {{strokeDasharray: '1 0', duration: 1.6, ease: 'power2.inOut'}}, {round(max(0.3, t_past - 0.3), 3)});")
    marks = [('과거', 360, img('p13-i0', 'scroll', 0, 0, 150, 520 / 400, cls='abs', style='position:relative')),
             ('현재', 960, img('p13-i1', 'fig_front', 0, 0, 190, R_FIG, cls='abs', style='position:relative')),
             ('미래에', 1560, '<span class="big" style="font-size:150px">?</span>')]
    for n, (word, x, icon) in enumerate(marks):
        S.add(f'<div id="p13-n{n}" class="abs" style="left:{x - 30}px;top:590px;width:60px;height:60px;border-radius:50%;background:#ffd24d;border:6px solid #17171b"></div>')
        S.add(f'<div id="p13-ic{n}" class="abs" style="left:{x - 160}px;top:350px;width:320px;height:220px;display:flex;align-items:flex-end;justify-content:center" data-layout-ignore>{icon}</div>')
        S.add(f'<div class="abs" style="left:{x - 150}px;top:690px;width:300px;text-align:center"><span id="p13-l{n}" class="tag" style="position:relative;display:inline-block">{word.replace("에", "")}</span></div>')
        t = S.k(13, word)
        S.pop(f'#p13-n{n}', t)
        S.rise(f'#p13-ic{n}', round(t + 0.05, 3), dy=60)
        S.pop(f'#p13-l{n}', round(t + 0.12, 3))
    S.pop('#p13-halo', S.k(13, '모든 일까지'), sfx='glow', scale=0.5, dur=0.8, ease='power2.out')


@shot([14], 'sky_gold')
def s_psalm(S):
    S.add(char('p14-d1', 'david_write', 90, 300, 780))
    S.add(char('p14-d2', 'david_awe', 90, 300, 780, style='opacity:0'))
    S.add('<div id="p14-dt" class="tag" style="left:330px;top:880px">다윗</div>')
    S.rise('#p14-d1', 0.1, sfx='whsoft', dy=120)
    S.pop('#p14-dt', 0.45)
    S.add('<div id="p14-card" class="card" style="left:800px;top:230px;width:980px;height:520px;background:rgba(250,240,214,.97)">'
          '<div style="position:absolute;left:0;top:44px;width:966px;text-align:center;font-family:BlackHan;font-size:70px;color:#b3261e">시편 139편 4절</div>'
          '<div style="position:absolute;left:150px;top:140px;width:666px;height:4px;background:#2b2118;opacity:.25"></div>'
          '<div style="position:absolute;left:0;top:178px;width:966px;text-align:center;font-family:Jua;font-size:62px;color:#2b2118;line-height:1.4">'
          '"여호와여 <span id="p14-h1">내 혀의 말을</span><br>알지 못하시는 것이<br><span id="p14-h2">하나도 없으시니이다</span>"</div>'
          '<div style="position:absolute;right:40px;bottom:22px;font-family:Jua;font-size:30px;color:#7a6a55">개역한글</div></div>')
    S.rise('#p14-card', S.k(14, '시편'), sfx='page', dy=80)
    S.tw(f"tl.fromTo('#p14-h1', {{color: '#2b2118'}}, {{color: '#c0281e', duration: 0.35}}, {S.k(14, '혀에')});")
    S.tw(f"tl.fromTo('#p14-h2', {{color: '#2b2118'}}, {{color: '#c0281e', duration: 0.35}}, {S.k(14, '모두')});")
    ta = S.k(14, '모두 아신다')
    S.tw(f"tl.fromTo('#p14-d2', {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {ta});")
    S.tw(f"tl.fromTo('#p14-d1', {{opacity: 1}}, {{opacity: 0, duration: 0.3, immediateRender: false}}, {ta});")


@shot([15], 'sky_heaven')
def s_future_choice(S):
    ends = [(520, 330), (960, 270), (1400, 330)]
    paths = ''.join(f'<path id="p15-p{n}" d="M 960 640 Q {(960 + x) / 2} {y + 220} {x} {y + 60}" pathLength="1" fill="none" stroke="#2b2118" stroke-width="10" stroke-dasharray="0 1" stroke-linecap="butt" />'
                    for n, (x, y) in enumerate(ends))
    S.add(f'<svg class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080" data-layout-ignore>{paths}</svg>')
    S.add('<div id="p15-beam" class="beam" style="left:840px;top:-60px;width:240px;height:1040px" data-layout-ignore></div>')
    for n, (x, y) in enumerate(ends):
        S.add(f'<div id="p15-q{n}" class="think" style="left:{x - 90}px;top:{y - 110}px;padding:24px 50px 18px;font-size:84px">?</div>')
    S.add(img('p15-f', 'fig_think', 860, 620, 420, R_FIG, cls='fig'))
    S.pop('#p15-f', 0.1)
    tf = S.k(15, '미래에')
    for n in range(3):
        S.tw(f"tl.fromTo('#p15-p{n}', {{strokeDasharray: '0 1'}}, {{strokeDasharray: '1 0', duration: 0.7, ease: 'power2.out'}}, {round(tf + 0.15 * n, 3)});")
        S.pop(f'#p15-q{n}', round(tf + 0.55 + 0.15 * n, 3))
    S.cue(tf, 'draw')
    tk = S.k(15, '알고')
    S.beam('#p15-beam', tk, sfx='glow')
    S.glow('#p15-q0,#p15-q1,#p15-q2,#p15-f', round(tk + 0.3, 3), stagger=0.1)


@shot([16, 17], 'sky_storm')
def s_know_decide(S):
    S.add(char('p16-nar', 'narrator_think', 1360, 330, 750))
    S.rise('#p16-nar', 0.15, dy=140)
    S.add('<div class="abs" style="left:0;width:1360px;top:110px;text-align:center"><span id="p16-q" class="bar" style="font-size:58px">그런데, 질문이 생깁니다</span></div>')
    S.blurin('#p16-q', S.k(16, '질문이'), sfx='slide')
    S.add('<div id="p16-a" class="titlebox" style="left:90px;top:420px;font-size:84px">미리 아심</div>')
    S.add('<div id="p16-eq" class="abs big" style="left:605px;top:400px;font-size:150px">=</div>')
    S.add('<div id="p16-b" class="titlebox" style="left:790px;top:420px;font-size:84px"><span class="red">미리 정하심</span></div>')
    S.add('<div id="p16-qm" class="abs big red" style="left:615px;top:200px;font-size:190px">?</div>')
    S.slam('#p16-a', S.k(17, '미래의 일을'))
    tb = S.k(17, '미리 결정')
    S.pop('#p16-eq', round(tb - 0.1, 3))
    S.slam('#p16-b', tb)
    S.slam('#p16-qm', S.k(17, '뜻일까요'), sfx='lift')


@shot([18], 'sky_grey')
def s_example(S):
    S.add(char('p18-nar', 'narrator_point', 110, 330, 750))
    S.rise('#p18-nar', 0.1, dy=140)
    S.add('<div id="p18-t" class="titlebox" style="left:820px;top:250px;font-size:100px">예시 : <span class="red">가위바위보</span></div>')
    S.slam('#p18-t', S.k(18, '예를'), sfx='slide')
    for n, h in enumerate(['hand_scissors', 'hand_rock', 'hand_paper']):
        S.add(f'<img id="p18-h{n}" class="abs" src="assets/chars/{h}.png" alt="" style="left:{860 + 300 * n}px;top:470px;width:250px;height:250px" data-layout-ignore />')
        S.pop(f'#p18-h{n}', round(S.k(18, '예를') + 0.35 + 0.12 * n, 3))


def rps_pair(S, pre, a, b, enter=True):
    S.add(char(f'{pre}-a', a, 60, 330, 750))
    S.add(char(f'{pre}-b', b, 1300, 330, 750))
    if enter:
        S.rise(f'#{pre}-a', 0.1, sfx='whsoft', dy=140)
        S.rise(f'#{pre}-b', 0.25, dy=140)


@shot([19, 20], 'sky_gold')
def s_rps_intro(S):
    rps_pair(S, 'p19', 'rps_a_ready', 'rps_b_ready')
    S.add('<div class="center" style="top:60px"><span id="p19-t" class="bar" style="font-size:60px">두 사람의 가위바위보</span></div>')
    S.blurin('#p19-t', S.k(19, '가위바위보'))
    ta = S.k(20, '아직')
    S.add('<div id="p19-d1" class="dot" style="left:520px;top:330px;width:26px;height:26px"></div>')
    S.add('<div id="p19-d2" class="dot" style="left:560px;top:280px;width:38px;height:38px"></div>')
    S.add('<div id="p19-q1" class="think" style="left:560px;top:150px;font-size:60px">뭘 낼까?</div>')
    S.add('<div id="p19-d3" class="dot" style="left:1374px;top:330px;width:26px;height:26px"></div>')
    S.add('<div id="p19-d4" class="dot" style="left:1322px;top:280px;width:38px;height:38px"></div>')
    S.add('<div id="p19-q2" class="think" style="left:1010px;top:150px;font-size:60px">뭘 낼까?</div>')
    for n, sel in enumerate(['#p19-d1', '#p19-d2', '#p19-q1']):
        S.pop(sel, round(ta + 0.08 * n, 3))
    for n, sel in enumerate(['#p19-d3', '#p19-d4', '#p19-q2']):
        S.pop(sel, round(ta + 0.35 + 0.08 * n, 3))


@shot([21], 'sky_gold')
def s_rps_options(S):
    for n, (h, word, key) in enumerate([('hand_scissors', '가위', '가위를'), ('hand_rock', '바위', '바위를'), ('hand_paper', '보', '보를')]):
        x = 230 + 530 * n
        S.add(f'<div id="p21-c{n}" class="card" style="left:{x}px;top:230px;width:400px;height:480px">'
              f'<img src="assets/chars/{h}.png" alt="" style="position:absolute;left:43px;top:30px;width:300px;height:300px" />'
              f'<div style="position:absolute;left:0;top:350px;width:386px;text-align:center;font-family:BlackHan;font-size:80px;color:{INK}">{word}</div></div>')
        S.rise(f'#p21-c{n}', S.k(21, key), sfx='bookplace' if n == 0 else None, dy=90)


@shot([22], 'sky_red')
def s_rps_start(S):
    S.css.append(SPEED_CSS)
    S.add('<div id="p22-speed" class="speed" data-layout-ignore></div>')
    S.tw("tl.fromTo('#p22-speed', {opacity: 0}, {opacity: 1, duration: 0.4}, 0.2);")
    rps_pair(S, 'p22', 'rps_a_ready', 'rps_b_ready', enter=False)
    S.add('<div class="center" style="top:330px"><span id="p22-t" class="big" style="display:inline-block;font-size:170px">게임 <span class="gold">시작!</span></span></div>')
    S.slam('#p22-t', S.k(22, '시작'), sfx='slide')


@shot([23], 'sky_red')
def s_rps_shout(S):
    S.css.append(SPEED_CSS)
    S.add('<div id="p23-speed" class="speed" data-layout-ignore></div>')
    d = round(S.end - S.start, 3)
    S.tw(f"tl.fromTo('#p23-speed', {{rotation: 0}}, {{rotation: 12, duration: {d}, ease: 'none'}}, 0);")
    for n, (w, key, x) in enumerate([('가위!', '가위', 190), ('바위!', '바위', 760), ('보!', '보', 1370)]):
        S.add(f'<div id="p23-w{n}" class="abs big{" gold" if n == 2 else ""}" style="left:{x}px;top:360px;font-size:{200 if n < 2 else 240}px">{w}</div>')
        S.slam(f'#p23-w{n}', S.k(23, key), sfx='thump' if n == 2 else None)


@shot([24], 'sky_gold')
def s_rps_throw(S):
    S.add(char('p24-a', 'rps_a_scissors', 60, 330, 750))
    S.add(char('p24-b', 'rps_b_rock', 1300, 330, 750))
    S.add('<div class="center" style="top:420px"><span id="p24-vs" class="big red" style="display:inline-block;font-size:150px">VS</span></div>')
    S.add('<div id="p24-ta" class="tag" style="left:330px;top:250px;font-size:64px">가위</div>')
    S.add('<div id="p24-tb" class="tag" style="left:1430px;top:250px;font-size:64px">바위</div>')
    ta, tb = S.k(24, '가위를'), S.k(24, '바위를')
    S.slide('#p24-a', round(ta - 0.25, 3), sfx='whsoft', dx=-420)
    S.pop('#p24-ta', round(ta + 0.15, 3))
    S.slide('#p24-b', round(tb - 0.25, 3), sfx='whsoft', dx=420)
    S.pop('#p24-tb', round(tb + 0.15, 3))
    S.pop('#p24-vs', round(tb + 0.4, 3))


@shot([25], 'sky_heaven')
def s_rps_result(S):
    S.add(char('p25-a', 'rps_a_lose', 60, 330, 750))
    S.add(char('p25-b', 'rps_b_win', 1260, 330, 750))
    S.add('<div id="p25-win" class="titlebox" style="left:1290px;top:150px;font-size:96px;background:#ffd24d">바위 승리!</div>')
    S.add('<div id="p25-lose" class="tag" style="left:330px;top:220px;font-size:54px;background:#ddd">가위 패</div>')
    tw_ = S.k(25, '이겼습니다')
    S.slam('#p25-win', tw_, sfx='yes')
    S.pop('#p25-lose', round(tw_ + 0.35, 3))
