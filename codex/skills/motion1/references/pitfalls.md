# Known pitfalls and their fixes

## Environment (Windows, Korean paths)
- Run Python with `-I`; print with `sys.stdout.reconfigure(encoding='utf-8')` or Korean text crashes cp949.
- subprocess reading ffmpeg output: `encoding='utf-8', errors='replace'`.
- faster-whisper's own decoder fails (`av.open(... metadata_errors)`): transcribe.py decodes with ffmpeg instead.
- Install once if missing: `python -m pip install faster-whisper scipy`. CPU transcription of 15 min ≈ 10 min:
  run it in the background. Model `small`, language ko.
- 15분 영상 렌더링은 오래 걸릴 수 있으므로 `render.py`를 백그라운드에서 실행하고 완료를 확인한다.
  구간 렌더링은 HyperFrames 0.9.104의 `--start`와 `--end`로 해당 분량만 출력한다.
- Deleting user files: send to the Recycle Bin (`Microsoft.VisualBasic.FileIO.FileSystem.DeleteFile … SendToRecycleBin`),
  and only after the user says yes.
- `render.py`는 휴대전화로 확인할 수 있도록 원본과 함께 작은 미리보기 파일을 만든다.

## Transcription / alignment
- Whisper misspells names (에베소서 → 앱에서서, 스데반 → 스테바, 스무 살 → 20살). Alignment still works because the
  script's own text is used and missing characters are interpolated; check the sentences timeline.py lists
  under "check sentences" by verifying the key words' times before timing entrances to them.
- Script markers `[나레이션N]` must exist when narration is split; the sentence count per part must match
  what the voice actually says, otherwise everything after drifts.

## HyperFrames
- Every tween is `fromTo` (seek-safe). A second tween on the same element after the first needs
  `immediateRender: false` (Shot.swap does this).
- Never animate `#root` of a scene; animate its children.
- SVG path drawing: `pathLength="1" stroke-dasharray="0 1" stroke-linecap="butt"` then Shot.draw.
- Rotating SVG lines (clock hands): `transformOrigin: '50% 100%'`, not svgOrigin.
- Mirroring an image: wrap it (char(..., flip=True)); a CSS transform on the tweened element breaks GSAP.
- Unique ids across the whole film: prefix with the sentence id.
- 엔진은 해당 빌드에서 빠진 이전 자동 생성 장면만 정리한다. 수동으로 만든 장면에서는 호스트 ID, 장면 ID,
  타임라인 키를 같은 값으로 둔다.

## Picture
- Floating arms: draw arms as a thick stroke starting inside the shoulder; avoid folded arms on simple
  figures (they read as a separate bar) — use a raised stop-palm for refusal.
- Overlaps found by review: a mark covering the word it negates (put the X at the box corner), a tag on a
  title box, a label crossing a face, "VS" over a box (use versus()).
- Bright skies swallow pastel artwork: give logos/light-coloured cut-outs a thin dark outline (images.py watermark).
- `line_unread` and `dead_stretch` warnings from `hyperframes check` are advisory for this style (the reference
  is deliberately still); fix line_unread when a text leaves before it can be read.

## Content
- Quotations (scripture, documents) typed from memory must be flagged for the user to check against the source,
  with the translation named on the card (e.g. 개역한글). Long quotes: show the part being read, mark "(일부)".
- Keep a short changelog in the final message of each stage so the user can find what changed.
