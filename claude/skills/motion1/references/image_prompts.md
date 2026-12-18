# Image route: prompt files for an external image generator

When the user chooses to make images themselves (Higgsfield, Midjourney, GPT image, …), write one Korean
markdown file, `이미지 프롬프트/<제목>_이미지_프롬프트.md`, with an English prompt per image. Everything they
generate comes back into `video/assets/chars/` under the exact file names you give.

## Structure of the md file

1. **한눈에 보기**: table of every character/group/prop/plate with the number of images; total count.
2. **생성 방법** (always include):
   - aspect ratio per type: busts 3:4, full body 2:3, groups 4:3, props 1:1, background plates 16:9
   - solid plain white background for cut-outs (transparent if the tool can); plates are full-bleed
   - make each character's first image first, then use it as the character reference (e.g. Higgsfield Soul ID)
     for the other poses so the face stays the same; for one person at several ages, make the youngest first
   - never reuse an old image as reference when the character's look changes (clothes come back)
   - save with the exact file name into `video/assets/chars/` (plates: `video/assets/bg/<name>.jpg`)
3. **네거티브 프롬프트** blocks (general, and "kind" for friendly characters).
4. One section per character: who, which scenes use it (film times), then one fenced prompt per pose:
   `` `name_pose.png` (3:4) `` followed by a ```code block``` with the full English prompt.
5. **배경** section (always): every plate of the film's background set (scene_planning.md §3b), each as
   `` `plate_name.jpg` (16:9) `` with its prompt and the shots that use it.

## Backgrounds

Plates are places and moods made for this film's topic and era, in the film's style, never generic stock skies.
Recipe: `[place / view, era-correct architecture or landscape, time of day, weather, light] , BG STYLE`.
Keep them empty of people and text, wide, with a calm lower third where characters will stand.

**BG STYLE (default)**:
```
wide cinematic background plate, soft painterly semi-realistic illustration, gentle atmospheric haze, slightly blurred and desaturated, muted natural palette, soft vignette, calm empty foreground with space for characters at the bottom, no people, no text, no logo, no watermark, 16:9
```
**Negative (backgrounds)**: `people, characters, crowd, text, letters, logo, watermark, frame, border, oversaturated, harsh contrast, busy details in the foreground, fisheye`
If the project has a style.md from references, describe the references' plates instead (e.g. "photo-real, heavily
blurred, warm desaturated grade").

## Prompt recipe

`[who: age, ethnicity/era, build] , [face: kind/stern + eyes + hair + beard] , [clothes and props, era-correct] ,
[pose + expression + what the hands do] , [framing: upper body, three-quarter view facing left/right] , STYLE`

Pick the facing direction from the plan (left-side characters face right, right-side face left).
Write hands explicitly (holding X with one hand, the other raised); impossible poses come back broken.

**STYLE (default, from the references and the approved film)**:
```
Korean webtoon-style editorial caricature, semi-realistic proportions with slightly exaggerated expressive features, bold black ink outlines with varied line weight, flat cel-shaded colors with one soft shadow tone, muted natural palette, fine wrinkle and fold lines, clean digital comic illustration, isolated on a plain solid white background, no scenery, no text, no logo, no watermark
```
**STYLE (friendly characters: narrator, children, ordinary believers)** — softer face, same drawing:
```
Korean webtoon-style editorial caricature, semi-realistic proportions with natural-sized eyes, kind gentle face with relaxed eyebrows, bold black ink outlines with varied line weight, flat cel-shaded colors with one soft shadow tone, muted natural palette, soft minimal face lines, clean digital comic illustration, isolated on a plain solid white background, no scenery, no text, no logo, no watermark
```
**Negative (general)**:
```
photorealistic, photo, 3D render, anime, chibi, cute big eyes, painterly, watercolor, sketchy rough lines, blurry, background scenery, gradient background, text, letters, speech bubble, logo, watermark, frame, border, extra fingers, deformed hands, cropped head
```
**Negative (add for friendly characters)**: `angry, aggressive, frowning, furrowed brows, scowling, glaring, squinting, sneering, smirking, gritted teeth, evil, menacing, harsh face lines, deep wrinkles, messy wild hair`
**Negative (historical films)**: `modern clothing, glasses, wristwatch, zipper, hoodie, t-shirt, jeans, sneakers`

If the project has its own style.md, rewrite STYLE to match the reference's drawing style.

## Cast choices (what the user asked for last time)

- The cast is new for every film: design people for this topic and era. Never reuse or imitate the faces of an
  earlier film's characters (the 예정론 professor host, Calvin, Arminius …) unless the user asks for it.

- Include unnamed people who make scenes concrete (the two players of an example game, a gift receiver, a
  person at three ages, a narrator/host character, an objector, debaters), not just the named figures.
- Keep the whole cast in one era and visual world; if the script is about the past, modern helpers become
  period characters too.
- A host/narrator character (if the film has one, designed new) appears in "저는 …" lines, questions and conclusions: 5 poses (base, think,
  point, a gesture the script needs, warm). Match their gender/age to the voice — ask if unsure.
- Two characters who interact need matching scale and opposite facing.
- Faces of friendly characters must read kind; the user rejects sinister faces.

## Checking what comes back

1. `python -I scripts/images.py check <project> <prompts.md>` — names, sizes, transparency.
2. `python -I scripts/images.py sheet <project>` and look at every sheet: same face across poses, era-correct
   clothes, hands and arms intact, facing direction, kindness of friendly faces, style match with the rest.
3. Report per character what is fine and what could be redone (with a corrected prompt in a
   `…_재생성.md` only if the user wants to redo). Small issues (a pose facing the wrong way) are fixed in the
   film with `flip=True` — say so instead of asking for a remake.
4. A plain black/white background that was not removed: `images.py cutout`.
