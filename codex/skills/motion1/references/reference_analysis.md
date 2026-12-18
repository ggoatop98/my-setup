# Analysing the user's reference videos

When the project contains reference videos, the film's style comes from them, not from default_style.md.
The goal is a written style profile precise enough that every scene decision can be checked against it:
`work/style.md`, same section headings as default_style.md (so the rest of the workflow reads it the same way).

## Steps

Work in the scratchpad for frames; long videos are fine (sample, do not decode everything).

1. **Inventory**: `ffprobe` each file (duration, resolution, fps). Note the channel logo, intro/outro if any.
2. **Contact sheets**: one frame every `duration/36` s, tiled 6x6 at 400 px wide
   (`ffmpeg -i REF -vf "fps=1/STEP,scale=400:-1,tile=6x6" -frames:v 1 sheet.jpg`). Look at every sheet.
3. **Full frames**: 3-5 full-resolution stills of typical moments (a character scene, a text/quote scene,
   a map or diagram, a caption). Read typography, outline weights, label styles, caption treatment.
4. **Motion strips**: 12 s at 3 fps tiled 6x6 from two or three places: shows what moves and how
   elements enter.
5. **Rhythm numbers** (measure, do not guess): decode 4 minutes at 10 fps, 96x54 gray, and compute the mean
   absolute difference between frames:
   ```python
   raw = subprocess.run(['ffmpeg','-v','error','-ss','600','-t','240','-i',v,'-vf','fps=10,scale=96:54,format=gray','-f','rawvideo','-'],capture_output=True).stdout
   f = np.frombuffer(raw,np.uint8).reshape(-1,54,96).astype(np.float32); d = np.abs(np.diff(f,axis=0)).mean((1,2))
   ```
   still share = `(d<=3).mean()`, visual events = onsets of `d>2.5`, full-frame changes = `d>15`.
   Report: % still frames, one new element every N s, full scene change every N s, typical entrance length.
6. **Sound**: run earshot `timeline` (detail low) on a 60 s stretch: is there music under the voice, how loud,
   are there effects and on what. `measure` gives loudness.
7. **Write `work/style.md`** with the sections of default_style.md filled in from what you saw, each with
   concrete numbers (px sizes, colours sampled from frames, seconds). Add a "Differences from the default"
   list so the user sees what changes.
8. **Show the user** a short summary (5-8 lines) plus one image: a contact sheet of the reference next to a
   mock frame of how a scene of *their* film would look (build one test shot and snapshot it). Ask for
   confirmation before planning scenes.

## What to look for (checklist)

- Characters: drawing style, how big, where they stand, how they are labelled, how many per scene, crowds.
- Backgrounds: photo / painted / flat; blur and colour treatment; how often they change; maps and diagrams.
  Write this into style.md as a **background recipe** the new film's plates will follow (they are always made
  fresh for the new topic, never copied from the reference): kinds of places, palette and light, blur/grain,
  vignette, how characters sit on them, and the BG STYLE prompt line for the image route.
- Text: caption style and position; title boxes; big words; bubbles; quote presentation; highlight colours.
- Motion: what enters and how; is anything continuously moving; transitions; camera moves.
- Rhythm: the numbers from step 5.
- Sound: music bed, effects, their density.
- Branding: logo position and size, intro/outro cards.

## Copying boundaries

Recreate the *style* (layout logic, rhythm, type treatment, devices), never the reference's own channel logo,
mascots, characters or footage. The user's watermark replaces the reference channel's logo.
