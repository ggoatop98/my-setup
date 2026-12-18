# NOTE: background names (sky_*) are the 예정론 film's own plates; a new film uses its own background set.
# ===================================================================== narration 7 (sentences 90-110)

SHIELD_SVG = ('<svg width="{w}" height="{h}" viewBox="0 0 200 240"><path d="M100 8 L188 40 Q190 160 100 232 Q10 160 12 40 Z" fill="#5a8ed6" stroke="#2b2118" stroke-width="9" stroke-linejoin="round"/>'
              '<path d="M100 50 V190 M56 100 H144" stroke="#fff" stroke-width="22" stroke-linecap="round"/></svg>')
WARN_SVG = ('<svg width="{w}" height="{h}" viewBox="0 0 220 200"><path d="M110 12 L210 188 L10 188 Z" fill="#ffd24d" stroke="#17171b" stroke-width="12" stroke-linejoin="round"/>'
            '<path d="M110 70 L110 128" stroke="#17171b" stroke-width="20" stroke-linecap="round"/><circle cx="110" cy="158" r="12" fill="#17171b"/></svg>')


def icon(id_, svg, x, y, w, ratio):
    h = round(w * ratio)
    return f'<div id="{id_}" class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px" data-layout-ignore>{svg.format(w=w, h=h)}</div>'


def ref_bar(S, id_, text, t, sfx='page'):
    S.add(f'<div class="center" style="top:56px"><span id="{id_}" class="bar" style="font-size:56px">{text}</span></div>')
    S.blurin(f'#{id_}', t, sfx=sfx)


@shot([90], 'sky_night')
def s_next_problem(S):
    S.add(char('p90-nar', 'narrator_point', 1340, 330, 750))
    S.rise('#p90-nar', 0.1, dy=140)
    S.add(halo('p90-halo', 220, 120, 800, 0.55))
    S.add('<div class="abs" style="left:0;width:1260px;top:300px;text-align:center"><span id="p90-a" class="big" style="display:inline-block;font-size:80px;font-family:Jua">예정론의</span></div>')
    S.add('<div class="abs" style="left:0;width:1260px;top:420px;text-align:center"><span id="p90-t" class="big gold" style="display:inline-block;font-size:150px">또 다른 문제</span></div>')
    S.blurin('#p90-a', S.k(90, '예정론의'))
    tt = S.k(90, '또 다른')
    S.pop('#p90-halo', round(tt - 0.2, 3), scale=0.5, dur=0.8, ease='power2.out')
    S.tw(f"tl.fromTo('#p90-t', {{opacity: 0, scale: 1.3, filter: 'blur(14px)'}}, {{opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.5, ease: 'expo.out'}}, {tt});")
    S.cue(tt, 'thump')


@shot([91], 'sky_storm')
def s_lose(S):
    S.add('<div id="p91-beam" class="beam" style="left:820px;top:-60px;width:280px;height:1060px" data-layout-ignore></div>')
    S.add(img('p91-f', 'fig_up', 860, 560, 460, R_FIG, cls='fig'))
    S.add('<div id="p91-t" class="titlebox" style="left:90px;top:220px;font-size:72px">한 번 구원받으면<br><span class="red">절대 잃지 않을까?</span></div>')
    S.add('<div id="p91-q" class="abs big red" style="left:1300px;top:200px;font-size:300px">?</div>')
    S.beam('#p91-beam', 0.1)
    S.pop('#p91-f', 0.2)
    S.glow('#p91-f', 0.6)
    S.slam('#p91-t', S.k(91, '한 번'))
    S.slam('#p91-q', S.k(91, '잃지'), sfx='lift')


@shot([92], 'sky_grey')
def s_perseverance(S):
    S.add(char('p92-cal', 'calvin_base', 1180, 270, 810))
    S.add('<div id="p92-ct" class="tag" style="left:1400px;top:870px">칼빈</div>')
    S.rise('#p92-cal', 0.1, sfx='whsoft', dy=120)
    S.pop('#p92-ct', 0.45)
    S.add('<div id="p92-t" class="titlebox" style="left:100px;top:180px;font-size:70px">칼빈주의 : <span class="red">성도의 견인</span></div>')
    S.add(img('p92-f', 'fig_up', 300, 460, 400, R_FIG, cls='fig'))
    S.add(icon('p92-sh', SHIELD_SVG, 560, 470, 260, 1.2))
    S.add('<div id="p92-s" class="tag" style="left:150px;top:330px;font-size:50px">참으로 중생한 사람을 끝까지 보존</div>')
    S.slam('#p92-t', S.k(92, '칼빈주의는'))
    S.pop('#p92-f', S.k(92, '중생한'))
    S.pop('#p92-sh', S.k(92, '보존하신다고'), sfx='glow')
    S.pop('#p92-s', S.k(92, '끝까지'))


@shot([93], 'sky_gold')
def s_epistles(S):
    S.add(char('p93-nar', 'narrator_think', 1340, 330, 750))
    S.rise('#p93-nar', 0.1, dy=140)
    S.add(img('p93-bible', 'bible', 200, 220, 330, 460 / 340))
    S.add('<div id="p93-a" class="titlebox" style="left:700px;top:250px;font-size:70px">신약의 <span class="red">서신서</span></div>')
    S.add('<div id="p93-b" class="titlebox" style="left:560px;top:560px;font-size:76px;background:#ffd24d">다른 가능성</div>')
    S.rise('#p93-bible', S.k(93, '성경 전체'), sfx='page', dy=80)
    S.slam('#p93-a', S.k(93, '서신서들에서'))
    S.slam('#p93-b', S.k(93, '다른 가능성'))


@shot([94], 'sky_gold')
def s_letters_to_church(S):
    S.add(char('p94-ch', 'church_listen', 250, 300, 620))
    S.add('<div id="p94-a" class="tag" style="left:360px;top:200px;font-size:56px">이미 복음을 받아들인 성도들</div>')
    S.add('<div id="p94-b" class="titlebox" style="left:1180px;top:440px;font-size:66px">서신서는<br><span class="red">교회에 보낸 편지</span></div>')
    S.rise('#p94-ch', S.k(94, '서신서들은'), dy=100)
    S.pop('#p94-a', S.k(94, '복음을'))
    S.slam('#p94-b', S.k(94, '기록되었습니다'), sfx='slide')


@shot([95], 'sky_storm')
def s_warnings(S):
    S.add(char('p95-paul', 'paul_warn', 40, 330, 750))
    S.add(char('p95-ch', 'church_worried', 1000, 560, 480))
    S.rise('#p95-paul', 0.1, sfx='whsoft', dy=120)
    S.rise('#p95-ch', 0.25, dy=120)
    words = [('죄와', '죄', 760, 180), ('불신앙,', '불신앙', 1080, 140), ('타락과', '타락', 1410, 180), ('배교를', '배교', 1700, 230)]
    for n, (key, w, x, y) in enumerate(words):
        S.add(f'<div id="p95-w{n}" class="titlebox" style="left:{x - 100}px;top:{y}px;font-size:66px;background:#fff0ee;color:#b3261e">{w}</div>')
        S.slam(f'#p95-w{n}', S.k(95, key))
    S.add(icon('p95-warn', WARN_SVG, 760, 360, 170, 200 / 220))
    S.pop('#p95-warn', S.k(95, '경고합니다'), sfx='thump')


@shot([96], 'sky_storm')
def s_why(S):
    S.add(char('p96-nar', 'narrator_think', 1340, 330, 750))
    S.rise('#p96-nar', 0.05, dy=140)
    S.add('<div class="abs" style="left:0;width:1300px;top:280px;text-align:center"><span id="p96-t" class="big red" style="display:inline-block;font-size:280px">왜?</span></div>')
    S.slam('#p96-t', S.k(96, '왜'), sfx='lift')


@shot([97], 'sky_gold')
def s_gal54(S):
    S.add(char('p97-paul', 'paul_warn', 1240, 300, 780))
    S.add('<div id="p97-pt" class="tag" style="left:1470px;top:880px">바울</div>')
    S.rise('#p97-paul', 0.1, dy=120)
    S.pop('#p97-pt', 0.45)
    S.add(verse_card('p97-card', 100, 220, 1080, 540, '갈라디아서 5장 4절',
                     '"율법 안에서 의롭다 함을<br>얻으려 하는 너희는<br>그리스도에게서 끊어지고<br><span id="p97-h">은혜에서 떨어진 자로다</span>"', 58))
    S.rise('#p97-card', S.k(97, '갈라디아서'), sfx='page', dy=80)
    hl(S, '#p97-h', S.k(97, '은혜에서'))


@shot([98], 'sky_gold')
def s_gal521(S):
    S.add(char('p98-paul', 'paul_teach', 1240, 300, 780))
    S.add(verse_card('p98-card', 100, 220, 1080, 540, '갈라디아서 5장 21절',
                     '"… 이런 일을 하는 자들은<br><span id="p98-h">하나님의 나라를<br>유업으로 받지 못할 것이요</span>"', 62, '개역한글 (일부)'))
    S.rise('#p98-card', S.k(98, '같은 장'), sfx='page', dy=80)
    hl(S, '#p98-h', S.k(98, '하나님 나라를'))


@shot([99], 'sky_grey')
def s_heb312(S):
    S.add(char('p99-ch', 'church_worried', 1180, 560, 480))
    S.rise('#p99-ch', 0.1, dy=120)
    S.add(verse_card('p99-card', 100, 170, 1060, 680, '히브리서 3장 12절',
                     '"형제들아 너희가 삼갈 것은<br>혹 너희 중에 누가<br><span id="p99-h1">믿지 아니하는 악심을 품고</span><br>살아 계신 하나님에게서<br><span id="p99-h2">떨어질까 함이요</span>"', 56))
    S.rise('#p99-card', S.k(99, '히브리서'), sfx='page', dy=80)
    hl(S, '#p99-h1', S.k(99, '불신앙으로'))
    hl(S, '#p99-h2', S.k(99, '떨어지지'))


@shot([100], 'sky_night')
def s_heb646(S):
    ref_bar(S, 'p100-ref', '히브리서 6장 4-6절', S.k(100, '히브리서'))
    steps = [('빛을', '빛을 받고'), ('하늘의', '하늘의 은사를 맛보고'), ('성령에', '성령에 참여한 사람들')]
    for n, (key, label) in enumerate(steps):
        S.add(f'<div id="p100-s{n}" class="titlebox" style="left:{180 + 120 * n}px;top:{200 + 150 * n}px;font-size:62px;background:#fff7d6">{label}</div>')
        S.rise(f'#p100-s{n}', S.k(100, key), sfx='glow' if n == 0 else None, dy=60)
    S.add(arrow('p100-ar', 1180, 600, 260, color='#e2382d'))
    S.add('<div id="p100-fall" class="titlebox" style="left:1460px;top:570px;font-size:84px;color:#fff;background:#b3261e">타락</div>')
    tf = S.k(100, '타락을')
    S.pop('#p100-ar', round(tf - 0.25, 3))
    S.slam('#p100-fall', tf, sfx='thump')


@shot([101], 'sky_gold')
def s_to_community(S):
    S.add(char('p101-ch', 'church_listen', 160, 330, 600))
    S.add(icon('p101-warn', WARN_SVG, 1240, 200, 260, 200 / 220))
    S.add('<div id="p101-t" class="titlebox" style="left:1000px;top:520px;font-size:66px">믿음을 가진 <span class="red">공동체</span>를<br>향한 경고</div>')
    S.rise('#p101-ch', 0.1, dy=100)
    S.pop('#p101-warn', S.k(101, '공동체를'), sfx='thump')
    S.slam('#p101-t', round(S.k(101, '공동체를') + 0.2, 3))


@shot([102], 'sky_grey')
def s_cor5(S):
    ref_bar(S, 'p102-ref', '고린도전서 5장', S.k(102, '고린도전서'))
    S.add(char('p102-m', 'corinth_man_shame', 640, 300, 780))
    S.add('<div id="p102-t" class="tag" style="left:1260px;top:400px;font-size:58px;background:#fff0ee">교회 안의 심각한 죄</div>')
    S.rise('#p102-m', round(S.k(102, '교회 안에서') - 0.2, 3), dy=120)
    S.pop('#p102-t', S.k(102, '심각한'))


@shot([103], 'sky_grey')
def s_cor5_purpose(S):
    S.add(char('p103-paul', 'paul_teach', 1240, 300, 780))
    S.add(char('p103-m', 'corinth_man_leave', 380, 330, 700))
    S.add('<div id="p103-a" class="tag" style="left:80px;top:330px;font-size:54px">공동체에서 내보냄</div>')
    S.add('<div id="p103-b" class="titlebox" style="left:560px;top:150px;font-size:58px;background:#ffd24d">목적 : 마지막 날에<br>그의 영이 <span class="red">구원받도록</span></div>')
    S.rise('#p103-paul', 0.1, dy=120)
    S.slide('#p103-m', S.k(103, '내보내라고'), dx=-300)
    S.pop('#p103-a', round(S.k(103, '내보내라고') + 0.2, 3))
    S.slam('#p103-b', S.k(103, '목적이'), sfx='glow')


@shot([104], 'sky_heaven')
def s_final_salvation(S):
    S.add(char('p104-paul', 'paul_teach', 1240, 300, 780))
    S.add(halo('p104-halo', 160, 120, 900, 0.6))
    S.add('<div class="abs" style="left:0;width:1240px;top:330px;text-align:center"><span id="p104-t" class="titlebox" style="position:relative;display:inline-block;font-size:84px">그 사람의<br><span class="red">최종적인 구원</span>을<br>중요하게</span></div>')
    S.pop('#p104-halo', 0.1, scale=0.5, dur=0.8, ease='power2.out')
    S.slam('#p104-t', S.k(104, '최종적인'), sfx='glow')


@shot([105], 'sky_grey')
def s_means(S):
    S.add(char('p105-cal', 'calvin_teach', 1240, 270, 810))
    S.add('<div id="p105-ct" class="tag" style="left:1460px;top:870px">칼빈</div>')
    S.rise('#p105-cal', 0.1, sfx='whsoft', dy=120)
    S.pop('#p105-ct', 0.45)
    S.add('<div class="abs" style="left:0;width:1240px;top:90px;text-align:center"><span id="p105-c" class="titlebox" style="position:relative;display:inline-block;font-size:60px">칼빈주의의 설명</span></div>')
    S.add(icon('p105-w', WARN_SVG, 160, 330, 220, 200 / 220))
    S.add('<div id="p105-wt" class="tag" style="left:170px;top:560px;font-size:56px">경고</div>')
    S.add(arrow('p105-ar', 450, 400, 240))
    S.add(icon('p105-sh', SHIELD_SVG, 760, 290, 200, 1.2))
    S.add('<div id="p105-st" class="tag" style="left:700px;top:560px;font-size:56px">끝까지 보존</div>')
    S.add('<div class="abs" style="left:0;width:1240px;top:700px;text-align:center"><span id="p105-t" class="titlebox" style="position:relative;display:inline-block;font-size:62px">경고 = 보존의 <span class="red">수단</span></span></div>')
    S.blurin('#p105-c', S.k(105, '칼빈주의는'))
    S.pop('#p105-w,#p105-wt', S.k(105, '경고들이'))
    S.pop('#p105-ar', round(S.k(105, '하나님께서') - 0.1, 3))
    S.pop('#p105-sh,#p105-st', S.k(105, '보존하시는'), sfx='glow')
    S.slam('#p105-t', S.k(105, '수단이라고'))


@shot([106], 'sky_storm')
def s_real_danger(S):
    S.add(char('p106-nar', 'narrator_point', 1340, 330, 750))
    S.rise('#p106-nar', 0.1, dy=140)
    S.add(icon('p106-w', WARN_SVG, 480, 150, 280, 200 / 220))
    S.add('<div class="abs" style="left:0;width:1260px;top:460px;text-align:center"><span id="p106-t" class="titlebox" style="position:relative;display:inline-block;font-size:84px">배교의 위험은<br><span class="red">실제적인 위험</span></span></div>')
    S.pop('#p106-w', S.k(106, '배교의'), sfx='thump')
    S.slam('#p106-t', S.k(106, '실제적인'))


@shot([107], 'sky_storm')
def s_apostasy_path(S):
    S.add('<svg class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080" data-layout-ignore>'
          '<path id="p107-path" d="M 120 800 C 420 840, 640 620, 900 640" pathLength="1" fill="none" stroke="#ffe7a8" stroke-width="14" stroke-dasharray="0 1" stroke-linecap="butt"/>'
          '<path id="p107-gap" d="M 1060 620 C 1240 600, 1420 520, 1580 470" pathLength="1" fill="none" stroke="#ffe7a8" stroke-width="14" stroke-dasharray="0.04 0.04" opacity="0.35"/></svg>')
    S.add(halo('p107-halo', 1380, 60, 520, 0.85))
    S.add(img('p107-cross', 'cross', 1520, 170, 320, R_CROSS))
    S.add(img('p107-f1', 'fig_up', 790, 420, 230, R_FIG, cls='fig'))
    S.add(img('p107-f2', 'fig_refuse', 790, 420, 230, R_REF, cls='fig', style='opacity:0'))
    S.add('<div id="p107-a" class="tag" style="left:620px;top:300px;font-size:52px">한때 진정으로 구원받음</div>')
    S.add('<div id="p107-b" class="titlebox" style="left:560px;top:120px;font-size:66px;color:#fff;background:#b3261e">최종적으로 거절 → 구원 상실</div>')
    S.tw("tl.fromTo('#p107-path', {strokeDasharray: '0 1'}, {strokeDasharray: '1 0', duration: 1.2, ease: 'power2.out'}, 0.1);")
    S.pop('#p107-halo,#p107-cross', 0.3, scale=0.5, dur=0.6, ease='power2.out')
    S.pop('#p107-f1', 0.6)
    S.glow('#p107-f1', 0.9)
    S.pop('#p107-a', S.k(107, '진정으로'))
    tb = S.k(107, '믿음을 버리고')
    S.tw(f"tl.fromTo('#p107-f2', {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {tb});")
    S.tw(f"tl.fromTo('#p107-f1', {{opacity: 1}}, {{opacity: 0, duration: 0.3, immediateRender: false}}, {tb});")
    S.tw(f"tl.fromTo('#p107-f2', {{x: 0}}, {{x: -260, duration: 1.4, ease: 'power2.inOut'}}, {round(tb + 0.3, 3)});")
    S.tw(f"tl.fromTo('#p107-halo,#p107-cross', {{opacity: 1}}, {{opacity: 0.35, duration: 0.8, immediateRender: false}}, {S.k(107, '거절함으로써')});")
    S.slam('#p107-b', S.k(107, '상실할'), sfx='no')


@shot([108], 'sky_grey')
def s_not_every_sin(S):
    know_flow(S, 'p108', '죄를 <span class="red">한 번</span><br>범할 때마다', '구원을 <span class="red">잃는다</span>', False)
    S.slam('#p108-l', S.k(108, '죄를'))
    S.pop('#p108-ar', round(S.k(108, '구원을') - 0.2, 3))
    S.slam('#p108-r', S.k(108, '잃는다는'))
    S.pop('#p108-m', S.k(108, '아닙니다'), sfx='no')


@shot([109], 'sky_red')
def s_peter(S):
    S.add(char('p109-girl', 'servant_girl_point', 1300, 330, 750))
    S.add(char('p109-deny', 'peter_deny', 260, 330, 750))
    S.add(char('p109-weep', 'peter_weep', 260, 330, 750, style='opacity:0'))
    S.add(char('p109-back', 'peter_restored', 260, 330, 750, style='opacity:0'))
    S.add('<div id="p109-pt" class="tag" style="left:500px;top:880px">베드로</div>')
    S.add('<div id="p109-t1" class="tag" style="left:880px;top:220px;font-size:60px">부인</div>')
    S.add('<div id="p109-t2" class="tag" style="left:880px;top:220px;font-size:60px;opacity:0">회개</div>')
    S.add('<div id="p109-t3" class="titlebox" style="left:820px;top:200px;font-size:72px;background:#ffd24d;opacity:0">돌아왔다</div>')
    S.rise('#p109-deny', 0.1, sfx='whsoft', dy=120)
    S.pop('#p109-pt', 0.4)
    S.slide('#p109-girl', round(S.k(109, '부인했지만') - 0.4, 3), dx=420)
    S.pop('#p109-t1', S.k(109, '부인했지만'))
    tr = S.k(109, '회개하고')
    S.tw(f"tl.fromTo('#p109-weep', {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {tr});")
    S.tw(f"tl.fromTo('#p109-deny', {{opacity: 1}}, {{opacity: 0, duration: 0.3, immediateRender: false}}, {tr});")
    S.tw(f"tl.fromTo('#p109-girl', {{opacity: 1}}, {{opacity: 0, duration: 0.4, immediateRender: false}}, {tr});")
    S.tw(f"tl.fromTo('#p109-t1', {{opacity: 1}}, {{opacity: 0, duration: 0.2, immediateRender: false}}, {tr});")
    S.tw(f"tl.fromTo('#p109-t2', {{opacity: 0}}, {{opacity: 1, duration: 0.2}}, {tr});")
    tb = S.k(109, '돌아왔습니다')
    S.tw(f"tl.fromTo('#p109-back', {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {tb});")
    S.tw(f"tl.fromTo('#p109-weep', {{opacity: 1}}, {{opacity: 0, duration: 0.3, immediateRender: false}}, {tb});")
    S.tw(f"tl.fromTo('#p109-t2', {{opacity: 1}}, {{opacity: 0, duration: 0.2, immediateRender: false}}, {tb});")
    S.tw(f"tl.fromTo('#p109-t3', {{opacity: 0, scale: 1.5}}, {{opacity: 1, scale: 1, duration: 0.3, ease: 'power3.out'}}, {tb});")
    S.glow('#p109-back', round(tb + 0.2, 3))
    S.cue(tb, 'yes')


@shot([110], 'sky_storm')
def s_apostasy_def(S):
    S.add(char('p110-nar', 'narrator_point', 1340, 330, 750))
    S.rise('#p110-nar', 0.1, dy=140)
    S.add('<div id="p110-card" class="card" style="left:110px;top:170px;width:1150px;height:640px">'
          f'<div style="position:absolute;left:0;top:40px;width:1136px;text-align:center;font-family:BlackHan;font-size:96px;color:#b3261e">배교</div>'
          '<div style="position:absolute;left:150px;top:170px;width:836px;height:4px;background:#2b2118;opacity:.25"></div>'
          f'<div id="p110-l1" style="position:absolute;left:0;top:230px;width:1136px;text-align:center;font-family:BlackHan;font-size:72px;color:{INK}">그리스도를 <span style="color:#b3261e">의도적으로</span> 버리고</div>'
          f'<div id="p110-l2" style="position:absolute;left:0;top:380px;width:1136px;text-align:center;font-family:BlackHan;font-size:72px;color:{INK}"><span style="color:#b3261e">끝내</span> 믿음으로</div>'
          f'<div id="p110-l3" style="position:absolute;left:0;top:480px;width:1136px;text-align:center;font-family:BlackHan;font-size:72px;color:{INK}">돌아오지 않음</div></div>')
    S.rise('#p110-card', S.k(110, '제가 말하는'), sfx='slide', dy=80)
    S.tw(f"tl.fromTo('#p110-l1', {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {S.k(110, '의도적으로')});")
    S.tw(f"tl.fromTo('#p110-l2,#p110-l3', {{opacity: 0}}, {{opacity: 1, duration: 0.3, stagger: 0.25}}, {S.k(110, '끝내')});")
