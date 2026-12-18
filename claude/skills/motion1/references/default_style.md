# 기본 레퍼런스 스타일 (default style)

Use this when the project has no reference videos of its own. It was distilled from three Korean
"illustrated documentary" videos (써에이스쇼 channel: 마오쩌둥 비공개 일대기 50 min, 예수의 부활 사건 27 min,
마르크스의 실체 25 min) plus what the user approved in the first motion1 film (기독교와 예정론, 18 min).
Where the two differ, the approved film wins, because the user saw and accepted it.

## Contents
1. The look in one paragraph
2. Measured rhythm
3. Layout grid
4. Characters
5. Backgrounds
6. Text on screen
7. Recurring visual devices
8. Motion
9. Colour and type tokens
10. What to avoid

## 1. The look in one paragraph

A narrated explainer told as a slow comic-book collage: a softly lit, desaturated background plate
(a place from the story, a mood sky, a library, a map), one to four caricature characters cut out and standing on the bottom
edge of the frame, name badges on them, and one big idea per scene spelled out in a white outlined box,
a speech bubble or a large outlined word. The frame is almost still; things *arrive* on the spoken word and
then hold. The narrator's voice carries the film; the picture names, labels and illustrates what she says.

## 2. Measured rhythm (from the references)

| Measure | References | motion1 default |
|---|---|---|
| Frames that do not move at all | ~95 % | keep scenes still between arrivals; only a slow background drift |
| A new element appears | every 5-10 s (median entrance ~0.3 s) | on the key words of each sentence (1-3 per sentence) |
| Full background / scene change | every 15-20 s | one shot per sentence or per two short sentences (avg ~7 s) |
| Transition between scenes | hard cut | hard cut (shots start 0.25 s before their first word) |
| Camera | none | background Ken Burns: scale 1.00 -> 1.07, x 0 -> -60 px over the shot |

So: never animate for the sake of motion. An element enters, lands, and stays until the scene changes.

## 3. Layout grid (1920 x 1080)

- **Characters** stand on the bottom edge: a bust 750-810 px tall placed at y = 270-330 so the body is cut by
  the frame. Left character x ≈ 60-120, right character x ≈ 1180-1360. Two characters face each other.
- **Idea area** is the space the characters leave: usually the other half of the frame, y 150-700.
- **Top band** (y < 130) is kept for chapter bars / source references (dark bar, centred) and the channel logo
  (top-left). Do not put titles in the top-left corner if the logo is used.
- **Caption band** y > 960 stays clear of boxes and tags (captions sit 74 px from the bottom).
- Big statements centre in the free area; on a two-box comparison the sign sits in a fixed centre column
  (x 760-1160) and the right box is anchored to the right edge so long words never collide with the sign.

## 4. Characters

- **Named people**: semi-realistic Korean-webtoon caricatures (bold black ink outlines, flat cel shading with one
  shadow tone, muted palette, fine wrinkle lines), upper body, three-quarter view, transparent background.
  A white oval **name badge** (Jua, black text) sits on the chest or just below the head for main characters;
  secondary characters get a black **block label** with white text.
- **Anonymous people / crowds**: simple stylised figures designed for each film (shape, colour and clothing
  chosen for its topic and era; 예정론 used yellow round-headed figures — do not reuse them). They act out
  ideas (choosing, receiving, refusing, being surprised); give them the poses this script needs.
- **Every film gets a new cast**: the people, figures, props and symbols are designed for that film only;
  what carries over is the drawing style, layout, rhythm and devices described here.
- **Villains / unknown agents**: flat black silhouettes; red eyes or X-eyes for menace or death.
- Poses change by cross-fading two images of the same character in the same place (writing -> looking up).
- Characters face the centre of the frame; mirror the image (flip) when a pose faces the wrong way.
- Friendly characters need kind faces: relaxed eyebrows, natural eyes, no teeth-baring (users reject "sinister" faces).

## 5. Backgrounds

Every film gets its own background set, made fresh for its topic — nothing is reused from an earlier film.
- **Character of a plate**: soft, slightly blurred, a little desaturated, darker at the edges (vignette), so the
  cut-outs and boxes always read on top. The references use places that belong to the story (ruined cities,
  a palace courtyard, a library, a battlefield in fog, a mountain road, maps) rather than abstract backdrops.
- **A set**: 6-10 plates per film, planned in scene_planning.md §3 — the places the story visits (e.g. 고대
  예루살렘, 서재, 전쟁터, 궁궐) plus mood plates for idea scenes: one warm/neutral, one bright "light from above"
  for revelation or conclusion, one cool or dark for doubt/warning, one deep night for mystery/eternity/time,
  one red-toned for conflict, one plain soft gradient for diagram-heavy scenes.
- **Choosing per shot**: a scene that happens somewhere uses that place; an idea scene uses the mood plate that
  matches the sentence's emotion. Avoid the same plate more than 3 shots in a row. The opening/ending title uses
  the brightest plate (`config.title_bg`).
- **Code route**: `scripts/make_bg.py` builds plates from a JSON spec — sky colours, clouds, sun and rays,
  horizon fog, layered silhouettes (mountains hills forest city skyline temple columns ruins domes pagoda crosses
  tents walls), a library interior, or a soft gradient. Choose palettes from the topic and era (a Chinese
  history film: warm cream-to-rose gradients and pagoda roofs; a biblical film: dusk over domes, light rays).
- **Image route**: the plates are part of the prompt md (image_prompts.md §Backgrounds).
- Maps: country shapes in flat colours with a red highlight region and bold arrows (references use these for history);
  build them as SVG inside the scene, over a soft gradient plate.

## 6. Text on screen

- **Captions** (always): the script's exact words, bottom centre, max ~30 characters per group, broken at commas
  first, then balanced halves at the most natural word (after …고/…면/…위해/the subject); never let a clause spill
  into the next caption, and never cut between words that belong together (한 | 가지, 어떤 | 선택, 할 | 수,
  알고 | 계신, 하나님의 | X, 중요한 | 개념) — engine.py's `_cut_cost` encodes this; extend it when a new case shows up. Style `outline` (white Pretendard
  ExtraBold 50 px, 10 px dark stroke) is the motion1 default; `box` (white on a translucent dark strip) is the
  references' look.
- **Title box**: white rounded box, 7 px dark outline, hard drop shadow, Black Han Sans 60-110 px; one word in red
  (`.red`) or a gold box (`background:#ffd24d`) for the positive/central term.
- **Big word**: Black Han Sans 150-300 px, white or gold fill with a 16 px dark stroke (신비, 왜?, 반론, a question mark).
- **Chapter / source bar**: dark translucent bar at the top centre (e.g. "사도행전 7장 51절", "두 가지 입장").
- **Speech bubble / thought cloud**: white, Jua 58-70 px; references also use loose handwritten dialogue with no bubble.
- **Quote card** (scripture, documents, letters): parchment card, red reference title, the quote in Jua with the
  phrases being read turning red one by one. Quotes come from a source: flag them for the user to verify.
- **Dated title card**: dark box with name + years (이오시프 스탈린 1878-1953) when a person's life matters.
- Numbers, lists: 2-4 white cards in a row with an icon and a short label; arrows or "›" between steps.

## 7. Recurring visual devices (pick by the *shape* of the sentence)

| Sentence shape | Device |
|---|---|
| A question is raised | big red "?", a thought cloud, the narrator character thinking |
| A claim is denied ("…은 아닙니다") | A → B flow with a red X (know_flow), or the word struck through |
| Two things differ | versus(): two boxes and "≠" / "VS" in the centre column |
| Two things are both true ("A, 그러나 B") | contrast_pair(): gold box on top, white box below, joined by "그러나" |
| A process / chain | cards or boxes in a row joined by arrows, each appearing on its word |
| Choice / free will | figures on a fork, check (받아들임) vs X (거절) |
| God / grace / knowledge | light beam from above, halo, rays, a hand reaching down, crown for sovereignty |
| Time | a clock, a timeline line with round portraits, past/present/future dots |
| Warning / danger | yellow warning triangle, red stamp |
| Certainty | red rubber stamp on a scroll ("확실") |
| A person's story | the same character at different ages, round portraits on a life line |
| A source is cited | quote card or a dark reference bar + the author character |
| Conclusion | the narrator with a warm pose, gold big words, light |

## 8. Motion

- Entrances: pop (scale 0.4 -> 1, back.out), slam (scale 1.7 + blur -> 1, 0.26 s) for key words, blur-in for
  lines of text, rise (+70 px) for characters and cards, slide from the side for people entering a debate.
- Light: beam grows from the top (0.55 s), glow adds a warm drop-shadow, dim darkens the not-chosen.
- Drawing: SVG paths draw on (paths, roads, strings).
- Exits: none inside a shot (the hard cut is the exit). Swap poses by cross-fade.
- Opening (3 s): black -> light rays, halo, title icon, "plain" word blur-in, gold "accent" word reveal with a
  soft piano chord, a gold rule, white flash into the first scene.
- Ending (~6 s after the last word): the title returns over light, then the frame fades to black.

## 9. Colour and type tokens

| Token | Value | Use |
|---|---|---|
| ink | #2b2118 | outlines, text in boxes |
| deep | #17171b | strokes of big words, arrows |
| red | #e2382d | the key word, X marks, warnings |
| gold | #ffd24d | positive / divine / central term, gold boxes |
| parchment | #efdcaf / rgba(250,240,214,.97) | scrolls, quote cards |
| Black Han Sans | titles, big words, labels |
| Jua | bubbles, tags, quotes, soft text |
| Pretendard ExtraBold | captions, bars |

## 10. What to avoid (all learned from user feedback)

- Sound on every pop ("빵빵" sounds): keep effects sparse (see sound.md).
- Floating limbs: an arm must visibly connect to a shoulder; when a pose is hard (folded arms) choose another pose.
- Elements colliding: boxes over a character's face, "VS" over a box, X marks hiding the word they negate.
- Blank-faced "turned back" figures for refusal: show a face with an expression.
- Flat props where a richer one is expected (a 3-D open book with page thickness, not a flat outline).
- Modern clothing among historical characters unless the script is modern: keep one period per film.
