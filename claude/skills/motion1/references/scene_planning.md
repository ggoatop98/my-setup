# Planning every scene before building

The plan is the contract with the user: they approve it, then each stage is built exactly from it.
Write it to `work/plan.md` (Korean, because the user reads it) and give a summary in chat.

## 1. Stages

- **Split narration** (나레이션1, 나레이션2, …): one stage per narration file; stage 1 also holds the opening.
- **Integrated narration**: propose stages that follow the script's flow — a topic change, a "그렇다면 …"
  turn, a blank-line paragraph break — each about 1.5-2.5 minutes. List them with first/last sentence and
  length, and let the user adjust before anything is built.
- Write `work/stages.json`: `[{"name": "오프닝+도입부", "last_sentence": 12}, …]`. The last stage ends on the
  final sentence and gets the ending title.

## 2. The scene table

One shot per sentence by default; two short sentences that make one point may share a shot; a long sentence
(> 12 s) may get two shots (split at its comma, using start_shift / a second @shot on the same sentence is not
possible — instead put the change inside one shot with a cross-fade). For each shot:

| 필드 | 내용 |
|---|---|
| 시간 | film time of the sentence (from sentences.json) |
| 문장 | the sentence id and its first words |
| 배경 | plate name and why (emotion) |
| 인물 | which characters (image file names) and poses, where they stand |
| 화면 문구 | exact on-screen text (title box, big word, bubble, quote) |
| 등장 순서 | which element enters on which spoken word (`S.k(id, '단어')`) |
| 효과음 | at most 1-2 per shot, from the palette (sound.md) |

Choose the device by the shape of the sentence (default_style.md §7). Vary devices: never the same layout
three shots in a row; alternate character scenes, diagram scenes and big-word scenes.

## 3. The image list

From the table, list every image the film needs, all designed new for this topic: named people (each pose),
anonymous people / figures (with the poses this script needs), groups, props and symbols, and the title icon.
Nothing comes from an earlier film. Reuse poses across shots *within* this film where you can — it keeps the
prompt list short and the characters consistent. This list feeds image_prompts.md (image route) or
`work/make_svg.py` (code route).

## 3b. The background set (new for every film)

Read the whole script and list the places and moods it needs; design 6-10 plates (default_style.md §5 or the
reference's style.md for the look). In plan.md give each plate a short English name (used in `@shot(..., 'name')`),
what it shows, its palette, and the shots that use it; mark the brightest one as the title plate (`config.title_bg`).
- Code route: write `work/bg_spec.json` and run `python -I $S/make_bg.py <project> work/bg_spec.json`; look at
  `work/bg_sheet.jpg`, adjust palettes/silhouettes until each plate reads as its place and stays calm behind
  cut-outs, and show the sheet with the plan.
- Image route: the plates go into the prompt md with the characters; until the user's plates arrive you can
  build a code version with the same names so stages can be previewed, then swap the files in.

## 4. Presenting the plan

In chat: stages with lengths, number of shots, the cast list (characters x poses), the background set (show the
sheet in the code route), the image count, anything you need to decide (title wording, logo).
Point to `work/plan.md` for the full table.
Wait for approval. Changes the user asks for go into plan.md before building.

## 5. Writing a stage's scene file

`work/scenes/stageNN.py`, one `@shot([ids], 'bg')` function per shot, using the helpers in engine.py
(read its helper section once: img, char, name_tag, name_label, halo, arrow, big_line, know_flow, versus,
contrast_pair, verse_card, ref_bar, card, crown, icon, round_portrait, char_pair, burst_svg, and the Shot
motions pop/slam/blurin/rise/slide/reveal/swap/beam/glow/dim/draw/hl). `references/examples/` holds all 157
shots of 기독교와 예정론 — open the file of a similar stage to borrow layouts.

Rules that keep scenes right (each came from a correction):
- Time every entrance to a spoken word with `S.k(sid, '단어')`; the phrase must appear verbatim in the
  sentence (spaces included). Content arrives on or just before the word, never long after.
- Ids are unique per shot: prefix them with the shot's sentence id (`p42-key`).
- Text the viewer must read stays on screen ≥ 0.5 s + 0.3 s per word; when a short sentence would cut it,
  shift the next shot with `config.start_shift` or show the text earlier.
- Keep the top-left 360x130 px free when the logo will be used, the bottom 120 px for captions.
- Characters: bottom-anchored busts (h 750-810, y 270-330); a second element never covers a face.
- Two-box comparisons: use versus() (fixed centre column), never hand-place a sign between two boxes.
- After writing, run engine.py for the stage, `npx hyperframes check --json` in video/, then snapshot every
  shot of the stage (`npx hyperframes snapshot --at t1,t2,… --no-end -o …` at each shot's end − 0.4 s) and
  look at all of them before rendering. Fix overlaps, clipped text, unreadable contrast.
