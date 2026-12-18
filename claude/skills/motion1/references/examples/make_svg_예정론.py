"""Cartoon SVG assets in the reference's cut-out style: flat fills, thick dark outline, one shade tone."""
import os, sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
INK = '#2b2118'
SW = 6


def save(name, w, h, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>'
    open(os.path.join(OUT, name + '.svg'), 'w', encoding='utf-8').write(svg)
    print('wrote', name)


# ---------------------------------------------------------------- yellow figures
Y, YS = '#F4B63F', '#D8962A'


def figure(eyes, extra='', mouth=''):
    return f'''
<g stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round" stroke-linecap="round">
  <path d="M28 420 L30 300 Q34 222 100 214 Q166 222 170 300 L172 420 Z" fill="{Y}"/>
  <path d="M136 226 Q166 236 170 300 L172 420 L138 420 Z" fill="{YS}" stroke="none"/>
  <path d="M28 420 L30 300 Q34 222 100 214 Q166 222 170 300 L172 420" fill="none"/>
  <path d="M78 232 L80 200 L120 200 L122 232" fill="{Y}"/>
  <ellipse cx="100" cy="112" rx="70" ry="92" fill="{Y}"/>
  <path d="M138 40 Q172 80 168 126 Q160 182 112 202 Q150 160 150 110 Q150 70 138 40 Z" fill="{YS}" stroke="none"/>
  <ellipse cx="100" cy="112" rx="70" ry="92" fill="none"/>
  {eyes}{mouth}{extra}
</g>'''


EYES_FRONT = f'''<ellipse cx="72" cy="104" rx="19" ry="23" fill="#fff"/><ellipse cx="128" cy="104" rx="19" ry="23" fill="#fff"/>
<circle cx="74" cy="108" r="7" fill="{INK}" stroke="none"/><circle cx="126" cy="108" r="7" fill="{INK}" stroke="none"/>'''
EYES_RIGHT = f'''<ellipse cx="104" cy="104" rx="18" ry="22" fill="#fff"/><ellipse cx="150" cy="104" rx="16" ry="21" fill="#fff"/>
<circle cx="112" cy="106" r="7" fill="{INK}" stroke="none"/><circle cx="157" cy="106" r="6.5" fill="{INK}" stroke="none"/>'''
EYES_UP = f'''<ellipse cx="72" cy="100" rx="19" ry="23" fill="#fff"/><ellipse cx="128" cy="100" rx="19" ry="23" fill="#fff"/>
<circle cx="76" cy="88" r="7" fill="{INK}" stroke="none"/><circle cx="124" cy="88" r="7" fill="{INK}" stroke="none"/>'''
EYES_SHOCK = f'''<ellipse cx="70" cy="100" rx="22" ry="27" fill="#fff"/><ellipse cx="130" cy="100" rx="22" ry="27" fill="#fff"/>
<circle cx="70" cy="100" r="4.5" fill="{INK}" stroke="none"/><circle cx="130" cy="100" r="4.5" fill="{INK}" stroke="none"/>'''
EYES_HAPPY = f'''<path d="M54 108 Q72 86 90 108" fill="none"/><path d="M110 108 Q128 86 146 108" fill="none"/>'''

save('fig_front', 200, 424, figure(EYES_FRONT))
save('fig_right', 200, 424, figure(EYES_RIGHT))
save('fig_up', 200, 424, figure(EYES_UP))
save('fig_shock', 200, 424, figure(EYES_SHOCK, mouth=f'<ellipse cx="100" cy="162" rx="14" ry="18" fill="{INK}"/>'))
save('fig_happy', 200, 424, figure(EYES_HAPPY, mouth=f'<path d="M78 150 Q100 176 122 150" fill="none"/>'))
# thinking: hand on chin
save('fig_think', 200, 424, figure(EYES_UP, extra=f'''
  <path d="M150 338 Q176 262 124 206" fill="none" stroke-width="24" stroke="{INK}"/>
  <path d="M150 338 Q176 262 124 206" fill="none" stroke-width="13" stroke="{Y}"/>
  <ellipse cx="116" cy="196" rx="19" ry="17" fill="{Y}"/>
  <path d="M104 186 Q110 178 120 182" fill="none" stroke-width="4"/>'''))
# arms raised (cheer / receive)
save('fig_receive', 260, 424, f'<g transform="translate(30 0)">' + figure(EYES_UP, mouth=f'<path d="M84 156 Q100 170 116 156" fill="none"/>', extra=f'''
  <path d="M40 270 Q0 220 -6 150" fill="none" stroke-width="22" stroke="{INK}"/>
  <path d="M40 270 Q0 220 -6 150" fill="none" stroke-width="12" stroke="{Y}"/>
  <path d="M160 270 Q200 220 206 150" fill="none" stroke-width="22" stroke="{INK}"/>
  <path d="M160 270 Q200 220 206 150" fill="none" stroke-width="12" stroke="{Y}"/>
  <circle cx="-6" cy="142" r="15" fill="{Y}"/><circle cx="206" cy="142" r="15" fill="{Y}"/>''') + '</g>')
# refusing: head turned away from the centre, half-shut eyes, pout, arms crossed
EYES_REFUSE = f'''<ellipse cx="108" cy="104" rx="18" ry="21" fill="#fff"/><ellipse cx="152" cy="104" rx="15" ry="20" fill="#fff"/>
<circle cx="119" cy="111" r="7" fill="{INK}" stroke="none"/><circle cx="160" cy="111" r="6.5" fill="{INK}" stroke="none"/>
<path d="M88 102 Q108 92 127 100 L127 82 L88 82 Z" fill="{Y}" stroke="none"/><path d="M137 102 Q152 93 168 100 L168 82 L137 82 Z" fill="{Y}" stroke="none"/>
<path d="M89 102 Q108 92 127 100" fill="none"/><path d="M137 102 Q152 93 167 100" fill="none"/>
<path d="M88 76 L124 86" fill="none" stroke-width="7"/><path d="M140 86 L168 78" fill="none" stroke-width="7"/>'''
ANGER = ('<g stroke="#d23a2f" stroke-width="6" fill="none" stroke-linecap="round">'
         '<path d="M150 34 Q158 44 168 40"/><path d="M178 52 Q170 60 174 70"/><path d="M162 76 Q154 68 144 72"/><path d="M134 58 Q142 50 138 40"/></g>')
save('fig_refuse', 240, 424, '<g transform="translate(40 0)">' + figure(EYES_REFUSE, mouth=f'<path d="M112 166 Q128 152 146 164" fill="none" stroke-width="6"/>', extra=f'''
  <path d="M46 290 Q8 246 18 176" fill="none" stroke-width="24" stroke="{INK}"/>
  <path d="M46 290 Q8 246 18 176" fill="none" stroke-width="13" stroke="{Y}"/>
  <rect x="-2" y="108" width="9" height="30" rx="4.5" fill="{Y}" stroke-width="4"/>
  <rect x="8" y="100" width="9" height="36" rx="4.5" fill="{Y}" stroke-width="4"/>
  <rect x="18" y="102" width="9" height="34" rx="4.5" fill="{Y}" stroke-width="4"/>
  <rect x="28" y="110" width="9" height="28" rx="4.5" fill="{Y}" stroke-width="4"/>
  <path d="M36 150 Q48 140 50 128" fill="none" stroke-width="13" stroke="{INK}"/>
  <path d="M36 150 Q48 140 50 128" fill="none" stroke-width="5" stroke="{Y}"/>
  <ellipse cx="18" cy="152" rx="21" ry="22" fill="{Y}"/>
  {ANGER}''') + '</g>')
# turned away (refuse): back of head, no eyes, arms crossed hint
save('fig_back', 200, 424, figure('', extra=f'<path d="M60 60 Q100 30 140 60" fill="none" stroke="{YS}" stroke-width="5"/>'))

# ---------------------------------------------------------------- historical portraits (bust, 600x720)
SKIN, SKINS = '#F2C9A0', '#D9A57D'


def face_base(cx=300, cy=300, rx=118, ry=150):
    return f'''
  <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{SKIN}"/>
  <path d="M{cx+40} {cy-ry+20} Q{cx+rx+10} {cy-20} {cx+60} {cy+ry-10} Q{cx+rx-30} {cy} {cx+40} {cy-ry+20} Z" fill="{SKINS}" stroke="none"/>
  <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none"/>'''


def eyes(cx=300, y=285, gap=48, brow='#4a3424', look=6, tired=True):
    lid = f'<path d="M{cx-gap-22} {y-4} Q{cx-gap} {y-16} {cx-gap+22} {y-4}" fill="none" stroke-width="4"/><path d="M{cx+gap-22} {y-4} Q{cx+gap} {y-16} {cx+gap+22} {y-4}" fill="none" stroke-width="4"/>' if tired else ''
    return f'''
  <ellipse cx="{cx-gap}" cy="{y}" rx="20" ry="13" fill="#fff" stroke-width="4"/>
  <ellipse cx="{cx+gap}" cy="{y}" rx="20" ry="13" fill="#fff" stroke-width="4"/>
  <circle cx="{cx-gap+look}" cy="{y+1}" r="8" fill="#3b2a1e" stroke="none"/><circle cx="{cx+gap+look}" cy="{y+1}" r="8" fill="#3b2a1e" stroke="none"/>
  <circle cx="{cx-gap+look+3}" cy="{y-2}" r="2.5" fill="#fff" stroke="none"/><circle cx="{cx+gap+look+3}" cy="{y-2}" r="2.5" fill="#fff" stroke="none"/>
  {lid}
  <path d="M{cx-gap-30} {y-30} Q{cx-gap} {y-44} {cx-gap+26} {y-30}" fill="none" stroke="{brow}" stroke-width="11"/>
  <path d="M{cx+gap-26} {y-30} Q{cx+gap} {y-44} {cx+gap+30} {y-30}" fill="none" stroke="{brow}" stroke-width="11"/>'''


def nose(cx=300, y=285, long=70):
    return f'<path d="M{cx+4} {y+8} Q{cx+16} {y+long-10} {cx+20} {y+long} Q{cx+6} {y+long+10} {cx-12} {y+long}" fill="none" stroke-width="5"/>'


def ears(cx=300, cy=300, rx=118):
    return f'''<ellipse cx="{cx-rx+2}" cy="{cy+10}" rx="20" ry="34" fill="{SKIN}"/><ellipse cx="{cx+rx-2}" cy="{cy+10}" rx="20" ry="34" fill="{SKINS}"/>'''


def tag(text, x=300, y=640, size=54):
    w = 70 + len(text) * size
    return f'''<g><ellipse cx="{x}" cy="{y}" rx="{w/2}" ry="44" fill="#fff" stroke="{INK}" stroke-width="6"/>
<text x="{x}" y="{y+18}" text-anchor="middle" font-family="Jua" font-size="{size}" fill="{INK}">{text}</text></g>'''


# John Calvin: gaunt long face, long forked brown beard, black flat bonnet, black gown with fur collar
calvin = f'''
<g stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round" stroke-linecap="round">
  <path d="M40 720 Q50 520 190 470 L410 470 Q550 520 560 720 Z" fill="#1e1d22"/>
  <path d="M120 720 Q130 560 210 500 L250 720 Z" fill="#5a4636"/>
  <path d="M480 720 Q470 560 390 500 L350 720 Z" fill="#5a4636"/>
  <path d="M120 720 Q130 560 210 500 M480 720 Q470 560 390 500" fill="none"/>
  {ears(rx=108)}
  {face_base(rx=108, ry=160)}
  <path d="M196 300 Q200 420 250 470 Q290 560 300 610 Q312 560 350 470 Q400 420 404 300 Q380 360 340 380 Q300 392 260 380 Q220 360 196 300 Z" fill="#6b4a30"/>
  <path d="M300 520 L296 600 M276 470 L270 540 M324 470 L332 540" fill="none" stroke="#3d2a1b" stroke-width="4"/>
  <path d="M252 392 Q300 372 348 392 Q300 404 252 392 Z" fill="#6b4a30"/>
  <path d="M276 418 Q300 426 324 418" fill="none" stroke-width="4"/>
  {eyes(y=280, gap=44, brow='#3d2a1b', look=4)}
  {nose(y=280, long=80)}
  <path d="M234 226 Q300 214 366 226" fill="none" stroke="#c99a74" stroke-width="4"/>
  <path d="M176 196 Q176 120 300 112 Q424 120 424 196 Q300 176 176 196 Z" fill="#1a1a1e"/>
  <path d="M168 204 Q300 176 432 204 Q440 186 424 180 Q300 160 176 180 Q160 186 168 204 Z" fill="#1a1a1e"/>
</g>'''
save('calvin', 600, 720, calvin)

# Jacobus Arminius: receding hair, short pointed reddish beard and moustache, big white ruff, black doublet
ruff = ''.join(
    f'<ellipse cx="{300 + 175*__import__("math").cos(a/18*3.14159)}" cy="{520 + 42*__import__("math").sin(a/18*3.14159)}" rx="34" ry="30" fill="#fbfaf5"/>'
    for a in range(18, 37))
arminius = f'''
<g stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round" stroke-linecap="round">
  <path d="M40 720 Q50 580 190 540 L410 540 Q550 580 560 720 Z" fill="#232227"/>
  <path d="M300 590 L300 720" fill="none" stroke="#55545c" stroke-width="5"/>
  <circle cx="300" cy="630" r="6" fill="#9a9aa3"/><circle cx="300" cy="680" r="6" fill="#9a9aa3"/>
  <ellipse cx="300" cy="515" rx="200" ry="62" fill="#fbfaf5"/>
  {''.join(f'<path d="M{300+190*__import__("math").cos(k/14*3.14159):.0f} {515+58*__import__("math").sin(k/14*3.14159):.0f} L{300+120*__import__("math").cos(k/14*3.14159):.0f} {515+36*__import__("math").sin(k/14*3.14159):.0f}" fill="none" stroke-width="4"/>' for k in range(0, 28))}
  <path d="M188 250 Q176 330 196 380 L214 360 Q200 310 206 250 Z" fill="#6a3e24"/>
  <path d="M412 250 Q424 330 404 380 L386 360 Q400 310 394 250 Z" fill="#6a3e24"/>
  {ears(rx=112)}
  {face_base(rx=112, ry=150)}
  <path d="M206 330 Q214 420 262 448 Q290 500 300 524 Q310 500 338 448 Q386 420 394 330 Q370 400 330 410 Q300 416 270 410 Q230 400 206 330 Z" fill="#8a4b28"/>
  <path d="M244 398 Q270 380 300 392 Q330 380 356 398 Q330 410 300 402 Q270 410 244 398 Z" fill="#8a4b28"/>
  <path d="M282 424 Q300 430 318 424" fill="none" stroke-width="4"/>
  {eyes(y=282, gap=46, brow='#5a3420', look=-4, tired=False)}
  {nose(y=282, long=72)}
  <path d="M250 200 Q300 186 350 200" fill="none" stroke="#c99a74" stroke-width="4"/>
</g>'''
save('arminius', 600, 720, arminius)

# John Wesley: clean shaven, long white/silver hair to shoulders, black gown, white preaching bands
wesley = f'''
<g stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round" stroke-linecap="round">
  <path d="M40 720 Q50 540 190 490 L410 490 Q550 540 560 720 Z" fill="#1c1b20"/>
  <path d="M206 190 Q150 290 156 440 Q170 486 214 470 Q222 460 216 440 Q204 340 222 250 Z" fill="#d3cec4"/>
  <path d="M394 190 Q450 290 444 440 Q430 486 386 470 Q378 460 384 440 Q396 340 378 250 Z" fill="#d3cec4"/>
  <path d="M190 300 Q178 380 186 450 M410 300 Q422 380 414 450" fill="none" stroke="#9e998f" stroke-width="4"/>
  {face_base(rx=106, ry=146)}
  <path d="M192 250 Q186 136 300 126 Q414 136 408 250 Q392 186 330 170 Q306 200 300 168 Q294 200 270 170 Q208 186 192 250 Z" fill="#d3cec4"/>
  <path d="M232 168 Q260 150 296 156 M368 168 Q340 150 304 156" fill="none" stroke="#9e998f" stroke-width="4"/>
  {eyes(y=284, gap=44, brow='#8c877e', look=2, tired=False)}
  {nose(y=284, long=66)}
  <path d="M266 386 Q300 404 334 386" fill="none" stroke-width="5"/>
  <ellipse cx="232" cy="356" rx="22" ry="12" fill="#f0a98a" stroke="none" opacity="0.6"/>
  <ellipse cx="368" cy="356" rx="22" ry="12" fill="#f0a98a" stroke="none" opacity="0.6"/>
  <path d="M232 470 Q300 500 368 470 L368 500 Q300 520 232 500 Z" fill="#fbfaf5"/>
  <path d="M274 500 L262 610 L298 610 L300 506 M326 500 L338 610 L302 610 L300 506" fill="#fbfaf5"/>
</g>'''
save('wesley', 600, 720, wesley)

# ---------------------------------------------------------------- props
save('cross', 300, 420, f'''<g stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round">
<path d="M120 10 H180 V120 H290 V180 H180 V410 H120 V180 H10 V120 H120 Z" fill="#5b3a22"/>
<path d="M164 14 V124 M164 176 V406" stroke="#3e2716" stroke-width="5"/></g>''')

save('scroll', 520, 400, f'''<g stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round" stroke-linecap="round">
<rect x="70" y="40" width="380" height="320" fill="#efdcaf"/>
<path d="M70 40 H450 V360 H70 Z" fill="none"/>
<path d="M110 100 H410 M110 140 H390 M110 180 H410 M110 220 H360 M110 260 H400 M110 300 H330" stroke="#8a6a3c" stroke-width="5" stroke-dasharray="18 8 30 8"/>
<rect x="30" y="20" width="44" height="360" rx="22" fill="#c9a46a"/>
<rect x="446" y="20" width="44" height="360" rx="22" fill="#c9a46a"/>
<rect x="38" y="0" width="28" height="26" rx="8" fill="#7a5530"/><rect x="38" y="374" width="28" height="26" rx="8" fill="#7a5530"/>
<rect x="454" y="0" width="28" height="26" rx="8" fill="#7a5530"/><rect x="454" y="374" width="28" height="26" rx="8" fill="#7a5530"/></g>''')

save('bible', 460, 340, f'''<defs>
<linearGradient id="gl" x1="0" x2="1"><stop offset="0" stop-color="#fbf6e8"/><stop offset="0.78" stop-color="#f3ead2"/><stop offset="1" stop-color="#d9c9a3"/></linearGradient>
<linearGradient id="gr" x1="1" x2="0"><stop offset="0" stop-color="#fbf6e8"/><stop offset="0.78" stop-color="#f3ead2"/><stop offset="1" stop-color="#d9c9a3"/></linearGradient></defs>
<ellipse cx="230" cy="322" rx="214" ry="16" fill="#000" opacity="0.2"/>
<g stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round" stroke-linecap="round">
<path d="M14 96 Q130 58 230 92 Q330 58 446 96 L446 316 Q330 290 230 320 Q130 290 14 316 Z" fill="#6b3420"/>
<path d="M26 86 Q130 48 230 84 L230 306 Q130 274 26 302 Z" fill="#e6d7b2"/>
<path d="M434 86 Q330 48 230 84 L230 306 Q330 274 434 302 Z" fill="#e6d7b2"/>
<path d="M32 70 Q132 30 230 68 L230 296 Q132 258 32 290 Z" fill="url(#gl)"/>
<path d="M428 70 Q328 30 230 68 L230 296 Q328 258 428 290 Z" fill="url(#gr)"/>
<path d="M230 68 L230 300" fill="none" stroke-width="5"/></g>
<g fill="none" stroke="#a8946c" stroke-width="3">
<path d="M28 294 Q130 262 230 299"/><path d="M27 298 Q130 268 230 303"/>
<path d="M432 294 Q330 262 230 299"/><path d="M433 298 Q330 268 230 303"/></g>
<g fill="none" stroke="#9c8a66" stroke-width="5" stroke-linecap="round">
<path d="M64 114 Q130 92 196 112 M64 150 Q130 128 196 148 M64 186 Q130 164 196 184 M64 222 Q130 200 176 216"/>
<path d="M264 112 Q330 92 396 114 M264 148 Q330 128 396 150 M264 184 Q330 164 396 186 M284 216 Q330 200 396 222"/></g>
<path d="M222 292 L222 334 L232 324 L242 334 L242 292" fill="#b3261e" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>''')

# balance scale: beam pivots (rotate the beam group in the composition)
save('scale_base', 600, 520, f'''<g stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round">
<path d="M290 120 H310 V460 H290 Z" fill="#c8962e"/>
<path d="M180 500 Q300 430 420 500 Z" fill="#c8962e"/>
<circle cx="300" cy="110" r="26" fill="#e2b043"/></g>''')
save('scale_beam', 600, 400, f'''<g stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round" stroke-linecap="round">
<path d="M40 100 H560" stroke-width="22"/><path d="M40 100 H560" stroke="#e2b043" stroke-width="12"/>
<path d="M70 100 L20 260 M70 100 L120 260 M530 100 L480 260 M530 100 L580 260" fill="none" stroke-width="4"/>
<path d="M0 260 Q70 320 140 260 Z" fill="#e2b043"/><path d="M460 260 Q530 320 600 260 Z" fill="#e2b043"/></g>''')

# fork signpost
save('signpost', 520, 560, f'''<g stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round">
<rect x="245" y="60" width="30" height="490" fill="#7a5530"/>
<path d="M280 80 H480 L510 125 L480 170 H280 Z" fill="#e9d3a2"/>
<path d="M240 200 H40 L10 245 L40 290 H240 Z" fill="#e9d3a2"/></g>''')

save('check', 200, 200, f'<circle cx="100" cy="100" r="90" fill="#2f9e5b" stroke="{INK}" stroke-width="{SW}"/><path d="M52 104 L88 140 L152 66" fill="none" stroke="#fff" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/>')
save('xmark', 200, 200, f'<circle cx="100" cy="100" r="90" fill="#c8342b" stroke="{INK}" stroke-width="{SW}"/><path d="M62 62 L138 138 M138 62 L62 138" fill="none" stroke="#fff" stroke-width="22" stroke-linecap="round"/>')

# hand of grace reaching down (light sleeve)
save('hand_down', 360, 640, f'''<g stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round" stroke-linecap="round">
<path d="M110 0 L250 0 L240 380 L130 380 Z" fill="#fbf7ee"/>
<path d="M200 0 L250 0 L240 380 L210 380 Z" fill="#e4ddcc" stroke="none"/>
<path d="M110 0 L130 380 M250 0 L240 380" fill="none"/>
<path d="M120 380 Q110 440 120 500 L130 600 Q140 620 152 600 L150 520 L160 610 Q172 632 184 608 L180 520 L192 600 Q204 620 214 598 L210 512 L222 570 Q236 588 246 566 L240 470 Q252 430 250 380 Z" fill="{SKIN}"/>
<path d="M120 400 Q90 440 96 480 Q104 500 118 480" fill="{SKIN}"/></g>''')
