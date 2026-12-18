# Sound: narration, music, earshot effects

## Narration
- timeline.py loudness-matches every narration file to the same level (−19.8 LUFS loudnorm, −1.5 dBTP) and
  writes the copies into video/assets/audio; the user's originals are never touched. Parts that were recorded
  quieter (it happens: one part came in 1.8 dB low) end up level with the rest.
- Parts sit back to back with 0.6 s between them; the first word starts 0.5 s after the opening.
- The finished mix lands around −16.7 LUFS integrated, true peak ≈ −1.0 dBTP. Measure every render with
  earshot `measure` (light=true) and report the numbers; say it was measured, not heard.

## Music (only if the user put a music file in the project)
- init_project.py copies it and detects a quiet intro (`bgm_offset`): the film starts on the first notes.
- Under the opening title it plays at 0.42 volume, then the same take continues at 0.13 under the voice
  (≈ 18 dB below the narration), fading out over 2.5 s at the end. Adjust `bgm_volume` if the user asks.
- Measure the key and tempo once: earshot `measure` with music=true on the first 90 s. Re-render the tonal
  effects (lift, yes, no, bloom) in that key so they never clash (see below).
- No music file → no music. Do not generate or fetch music.

## Effects (earshot)
The palette in assets/sfx was chosen after the user rejected busy "pop" sounds. It is calm and papery:

| name | sound | use it for |
|---|---|---|
| slide | paper sliding | a title box / card / bar arriving |
| page | a page turning | a quote card or book appearing |
| bookplace | a book set down | the first card of a list |
| thump | a book closing softly | a key word slamming in, a stamp |
| whsoft | soft short whoosh | a character entering |
| draw | cloth swipe | a line or path drawing on, a hand coming down |
| glow | soft rising shimmer | light, a beam, a halo, a revelation |
| lift | two felt-piano notes rising | a question |
| yes | one clear felt-piano note | a check mark, an affirmation, a conclusion |
| no | two low felt-piano notes falling | an X mark, a denial |
| bloom | a rolled piano chord | the title (opening/ending), the biggest reveal |

Rules (enforced by engine.py, keep them when writing scenes):
- Most entrances are silent. Give a sound only to the one action per shot that carries the meaning.
- At least 1.8 s between two sounds; when two collide the more important one wins (bloom > glow/yes/no >
  lift/thump > draw/whsoft > slide/page).
- The sound's peak lands one frame after the picture event (engine handles it from the measured peak times).
- Tonal sounds in the music's key: with earshot `make`, sound=open/lift | success/done | error/fall | logo/bloom,
  voice=felt_piano, pitch=<tonic>5 (no: fifth below, e.g. B3 for E major), write to video/assets/sfx/<name>.wav,
  then update SFX peak/duration in config `sfx_extra` if they changed (sfx_render/make report peak and length).
- A new kind of sound for a project: earshot `sounds` (search) then `make` or `sfx_render`; check the result
  line says "clean"; add it to config `sfx_extra` as `"name": [peak, duration, gain]`.
