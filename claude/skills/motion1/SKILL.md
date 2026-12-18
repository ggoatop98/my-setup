---
name: motion1
description: >-
  The user's own narrated motion-graphics video pipeline (YuniBBus style): turns a Korean script (대본) plus
  narration audio (one integrated file or split 나레이션1, 나레이션2 …) into a 1080p illustrated-documentary
  film with captions, characters, on-screen text, earshot sound effects, optional background music and an
  optional logo watermark — built stage by stage (opening + 도입부 first) with the user's confirmation at every
  stage. Use this whenever the user says motion1, asks to make a 모션그래픽 / 영상 / 설명 영상 / 유튜브 영상 from
  a 대본 and 나레이션, drops a script and narration files into a folder and asks for a video "like last time",
  asks to continue the next 나레이션 or 단계 of such a film, or wants reference videos analysed to set a film's style —
  even if they do not name the skill.
disable-model-invocation: true
---

# motion1 — narrated illustrated-documentary films

You are making a long narrated explainer (10-20 min) in the style of a comic-book collage documentary:
still backgrounds made fresh for each film's topic, cut-out caricature characters standing on the bottom edge, one idea per scene
in outlined boxes and big words, elements arriving exactly on the spoken word, calm paper-and-piano sound.
The user is Korean; talk to them in Korean, plainly, and keep them in the loop at every gate below.

**Every film is new; only the style and the method carry over.** Each topic gets its own cast (named people,
anonymous people, a host if any), its own props and symbols, its own backgrounds and its own title icon,
designed for that topic and era in the chosen style. Never bring back characters, figures, props or plates
from an earlier film (기독교와 예정론 included) — not even as "the same anonymous figures for consistency".
Consistency is *within* a film (the same person keeps one face across poses), never *across* films.
`references/examples/` shows how the 예정론 film was built; borrow its layouts and techniques, not its art.

The pipeline is code: `scripts/engine.py` builds a HyperFrames project from the aligned script and your
scene files; HyperFrames renders it. You write the scenes (Python, one function per shot) — that is where
the craft is. Everything else is scripted.

## Folder layout (per film)

```
<project>/                     the folder the user gives you (their files may be in sub-folders)
  …대본.txt, …나레이션*.wav    user input (found automatically)
  배경음악/*.mp3                optional music  ·  영상 레퍼런스/*.mp4  optional references
  video/                        HyperFrames project (assets: fonts sfx svg bg chars audio)
  work/  config.json  stages.json  plan.md  style.md  sentences.json  parts.json  words_N.json
         scenes/stage01.py …   ← you write these
  이미지 프롬프트/              prompt md files (image route)
  output/                       stage renders, previews, final films
```
`S=~/.claude/skills/motion1/scripts` below means this skill's scripts folder. Run Python with `-I`.

## The workflow and its gates

The user wants to approve every step before the next one starts. "Gate" = stop, show, ask, wait.
Only skip gates if the user explicitly asks for everything at once.

### 0. Intake
1. `python -I $S/init_project.py <project>` — finds script, narration(s), music, references; creates
   video/, work/, output/; copies fonts, effects and svg art (no backgrounds: each film gets its own set in step 3).
   Lines starting `ASK:` are ambiguities:
   ask the user (e.g. which file is the narration), then rerun with `--script/--narration/--bgm`.
2. Read the script once fully. Ask the user in ONE AskUserQuestion call:
   - **이미지 제작 방식**: external images (you write a prompt md, they generate PNGs) vs code-drawn only
     (simple figures, props and backgrounds drawn in code for this film). Record `config.image_route`.
     Never ask about backgrounds: they are always designed for the topic in the chosen style (step 3).
   - **로고**: none / logo version only / both versions — ask every film. Record `config.logo` (none|logo|both).
     If the user brings a new logo, cut it out and make the watermark with `images.py cutout|watermark`.
   - **제목**: propose a title split into a plain part and a gold accent part (e.g. 기독교와 + 예정론); also the
     title icon fitting this topic (a built-in key/crown/shield/warn/cross icon, a prop drawn for this film, or
     none). Record `config.title`, `title_icon`.
   - Narrator character gender/age if the image route will include a host (match the voice).
3. Install missing tools quietly if needed (`python -m pip install faster-whisper scipy`); check earshot with
   `doctor` once. Missing HyperFrames CLI is fetched by npx on first use.

### 1. Style
- References present → analyse them as in `references/reference_analysis.md` and write `work/style.md`.
  **Gate**: show the summary + a mock frame; wait for OK.
- No references → read `references/default_style.md`; that is the style. (No gate needed; mention it.)

### 2. Transcribe and align
- Every narration file: `python -I $S/transcribe.py "<audio>" <project>/work/words_<N>.json small`
  (background; ~40 s per minute of speech on CPU). Then `python -I $S/timeline.py <project>`.
- It prints match rates per part and sentences to double-check. Above ~95 % is normal.
- Split narration whose later parts are not recorded yet is fine: plan with what exists, align new parts as
  they arrive (rerun transcribe for the new file, then timeline).

### 3. Full scene plan  — **Gate**
Follow `references/scene_planning.md`: stages (stages.json), a shot table for every sentence (work/plan.md),
the device per shot from the style, the cast and image list, and the film's **background set** (§3b): 6-10
plates designed for this topic, era and the chosen style (style.md or default_style.md §5), never plates from an
earlier film. Code route: generate them now (`work/bg_spec.json` → `python -I $S/make_bg.py <project>
work/bg_spec.json`) and show `work/bg_sheet.jpg` with the plan. Present it; wait for approval or edits.

### 4. Images
- **External route**: write the prompt md per `references/image_prompts.md` into `이미지 프롬프트/` (characters,
  props and the background plates), send it, and wait (**Gate**) until the user says the images are in
  `video/assets/chars/` (plates in `video/assets/bg/`). Then check them
  (`images.py check` + `images.py sheet`, look at the sheets) and report. Redo prompts only for real problems.
- **Code route**: write `work/make_svg.py` that draws this film's own anonymous figures and props into
  `video/assets/svg/` (look, colours, clothing and era chosen for the topic; drawing technique can follow
  `references/examples/make_svg_예정론.py`, the shapes must not), render it, show a sheet of the new drawings.
  Backgrounds come from step 3; a place the plan missed → add it to `work/bg_spec.json` and rerun make_bg.py.
- Both routes: the only shared marks are `check.svg` and `xmark.svg`; everything else on screen is made for
  this film.

### 5. Stage loop — one **Gate** per stage
For stage N:
1. Write `work/scenes/stageNN.py` from the plan (helpers and examples: scene_planning.md §5,
   `references/examples/shots_part*.py`).
2. `python -I $S/engine.py <project> --stage N`, then in `video/`: `npx hyperframes check --json`.
3. Snapshot every shot of the stage (`npx hyperframes snapshot --at <each shot end−0.4> --no-end -o work/snap`)
   and look at every frame. Fix overlaps, clipped text, faces covered, wrong timing. Re-snapshot what you fixed.
4. `python -I $S/render.py <project> --stage N` (background if > 8 min of film) → `output/<제목>_NN_<단계>.mp4`
   + a phone-sized preview. Measure audio with earshot `measure`.
5. Send the preview (SendUserFile), list each shot's time and what it shows, what you fixed, the loudness,
   anything that needs their check (quotes!). Ask to continue to stage N+1 or revise. Apply revisions,
   re-render the stage, ask again.
Stage 1 includes the 3 s opening title; the last stage gets the ending title automatically.

### 6. Final
1. Logo wanted → `python -I $S/logo_probe.py <project>` (moves the logo to the top-right on shots whose
   top-left is busy, hides it where both corners are busy); look at `work/logo_probe.jpg`.
2. `python -I $S/render.py <project> --final` (background, ~20 min per version) → `<제목>_완성본.mp4`
   and/or `<제목>_완성본_로고.mp4` + previews. Never overwrite an earlier final the user kept: if one exists,
   ask or add a suffix.
3. Measure loudness of the final, report, send the preview. Offer cleanup of intermediate stage files
   (they are not needed for later edits — everything rebuilds from video/ and work/); delete to the Recycle
   Bin only on a yes.

## Revisions after delivery
Edits change scene files, svg/png art or config, then rebuild and re-render only what changed (a stage
range for review, the full film at the end). A change to a shared drawing (e.g. a figure's arms) fixes every
shot that uses it — tell the user which times are affected.

## Reference files
- `references/default_style.md` — the default look, rhythm, layout grid, devices, tokens (read for every film without references)
- `references/reference_analysis.md` — how to turn reference videos into work/style.md
- `references/scene_planning.md` — stages, the shot table, scene-file rules
- `references/image_prompts.md` — prompt md structure, style blocks, negatives, checking returned images
- `references/sound.md` — narration levels, music, the earshot effect palette and rules
- `references/pitfalls.md` — environment, alignment, HyperFrames and picture gotchas (skim before stage 1)
- `references/examples/shots_part1-9.py` — all 157 shots of 기독교와 예정론, by narration part (layouts only:
  their `sky_*` background names belonged to that film)
- `references/examples/make_svg_예정론.py`, `예정론_svg/` — how that film's figures and props were drawn (technique only)
- `scripts/` — init_project, transcribe, timeline, engine, render, logo_probe, images, make_bg

The HyperFrames contract (fromTo only, unique ids, timelines registered per composition) is already honoured
by engine.py; read the `hyperframes` skill only if you hand-edit compositions.
