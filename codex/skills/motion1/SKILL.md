---
name: motion1
description: >-
  한국어 대본과 나레이션 파일로 자막, 삽화, 인물, 화면 글자, 효과음이 들어간 1080p 모션그래픽 설명 영상을 만든다.
  통합 또는 분할 나레이션을 지원하며 그림은 코드로 만들거나 imagegen 스킬로 직접 생성한다. 배경음악과 로고는 선택 사항이다.
  사용자가 $motion1을 명시적으로 호출했을 때만 사용한다.
---

# motion1

한국어 나레이션을 중심으로 삽화가 들어간 설명 영상을 만든다. 장면마다 한 가지 요점을 전달하고, 핵심 단어와 화면 움직임이 발화에 맞도록 배치한다. 주제와 시대에 맞게 새 인물, 소품, 배경, 제목 아이콘을 만든다. 같은 영상에서 인물의 외형을 유지한다. `references/examples/`의 「기독교와 예정론」 예제는 배치와 구현 방식의 참고 자료다. 다른 영상에 인물이나 그림을 재사용하지 않는다.

## 실행 환경

이 PC의 PowerShell에서 아래처럼 경로를 정한다. 프로젝트 폴더에는 사용자가 제공한 대본과 나레이션을 둔다.

```powershell
$S = '{{HOME_FWD}}/.codex/skills/motion1/scripts'
$project = '작업할 영상의 폴더 경로'
python -X utf8 -I "$S/init_project.py" $project
```

- Python, FFmpeg와 FFprobe, Node.js 22 이상, npm이 필요하다. Python 패키지가 빠진 경우 `python -m pip install faster-whisper scipy Pillow`로 보완한다.
- 영상 검사와 출력에는 템플릿과 같은 HyperFrames 0.9.104를 사용한다. 첫 실행 때 npm이 해당 버전을 가져온다. 기본 애니메이션은 CDN에서 제공하는 GSAP을 로드한다.
- 오디오를 검수할 때는 Earshot의 `measure`를 사용한다. 첫 사용 시 `doctor`로 연결을 확인한다. 사용 가능한 측정 수단으로 작업을 이어간다.
- `video/`에는 영상 프로젝트와 소재, `work/`에는 설정·대본 정렬 결과·장면 코드, `output/`에는 검토본과 완성 영상이 저장된다.

## 1. 입력과 스타일 확인

1. 초기화가 찾은 대본, 나레이션, 배경음악, 영상 레퍼런스를 확인한다. `ASK:`가 표시되면 해당 후보를 확인하고, 필요할 때만 사용자에게 묻는다. 파일을 지정하려면 `--script`, `--narration`, `--bgm` 옵션을 사용한다.
2. 대본을 읽고 이미지 제작 방식, 제목의 기본 부분과 강조 부분, 주제에 맞는 제목 아이콘을 정한다. 진행자가 나오면 목소리와 어울리는 외형을 정한다. 로고는 없음·로고 있는 버전·두 가지 버전 중 필요한 것을 정한다. 사용자가 이미 정한 내용을 반영하고, 중요한 선택이 남아 있으면 한 번에 확인한다. `work/config.json`의 `image_route`에는 `code` 또는 `imagegen`, `logo`에는 `none`, `logo`, `both`를 기록한다. 기존 프로젝트의 `external`은 `imagegen` 방식으로 이어서 처리한다.
3. 레퍼런스가 있으면 [레퍼런스 분석](references/reference_analysis.md)에 따라 `work/style.md`와 시안 한 장을 만든다. 없으면 [기본 스타일](references/default_style.md)을 적용한다.

단계별 확인 방식으로 시작한 작업에서는 정해진 검토 시점에 사용자에게 결과를 보여준다. 사용자가 전체 제작이나 합본을 맡겼으면 맡긴 범위까지 진행한다.

## 2. 나레이션과 대본 맞추기

나레이션 순서에 맞춰 각 파일을 받아쓰고, 타임라인을 생성한다. 아래는 첫 파일 예시다.

```powershell
python -X utf8 -I "$S/transcribe.py" (Join-Path $project '나레이션1.wav') (Join-Path $project 'work/words_1.json') small
python -X utf8 -I "$S/timeline.py" $project
```

대본을 자막의 기준으로 사용한다. 분할 녹음의 대본에는 `[나레이션1]`, `[나레이션2]`처럼 각 파일의 시작을 표시한다. 정렬률이 낮거나 `check sentences`가 표시된 문장은 등장 타이밍을 원음과 대조한다. 뒤 녹음의 받아쓰기 파일이 아직 없으면 현재까지 정렬한 분량으로 진행한다.

## 3. 영상 전체 계획과 소재

- [장면 설계](references/scene_planning.md)에 따라 `work/stages.json`, 문장별 장면을 적은 `work/plan.md`, 등장인물과 이미지 목록을 만든다. 배경은 주제와 스타일에 맞는 6~10개를 계획한다.
- 코드 제작이면 `work/bg_spec.json`을 작성하고 `python -X utf8 -I "$S/make_bg.py" $project work/bg_spec.json`을 실행한다. `work/bg_sheet.jpg`와 장면 계획을 함께 검토한다. 이 영상의 등장인물과 소품은 `work/make_svg.py`에서 그려 `video/assets/svg/`에 저장한다. 기본으로 제공되는 공통 표시는 `check.svg`와 `xmark.svg`다.
- `imagegen` 방식이면 먼저 [이미지 프롬프트 지침](references/image_prompts.md)에 따라 `이미지 프롬프트/`에 소재별 프롬프트를 저장한다. 설치된 `imagegen` 스킬의 `SKILL.md`를 읽고, 저장한 프롬프트를 내장 `image_gen` 도구에 소재별로 입력해 직접 생성한다. 장면에 필요한 인물·소품 PNG와 배경을 검수해 각각 `video/assets/chars/`와 `video/assets/bg/`에 배치하고 장면 제작을 이어간다. 사용자가 이미 제공한 소재는 활용하고, 프롬프트 파일은 나중에 같은 소재를 수정할 수 있도록 남긴다.

## 4. 구간 제작과 검토

`work/scenes/stage01.py`부터 문장별 장면을 작성한다. 장면 함수 예시는 `references/examples/shots_part*.py`에 있다. 아래는 1구간의 빌드와 검사 예시다.

```powershell
python -X utf8 -I "$S/engine.py" $project --stage 1
Push-Location (Join-Path $project 'video')
npx.cmd --yes hyperframes@0.9.104 check --json
Pop-Location
python -X utf8 -I "$S/render.py" $project --stage 1
```

- `video/`에서 `npx.cmd --yes hyperframes@0.9.104 snapshot --at '3.5,6.2' --no-end`처럼 해당 구간의 각 장면이 끝나기 약 0.4초 전을 캡처한다. 겹침, 잘림, 인물 얼굴을 가리는 요소와 타이밍을 확인한다. 캡처를 저장할 위치를 지정하려면 `-o`에 검토 전용 폴더를 준다.
- 각 구간은 MP4와 휴대전화용 미리보기로 저장한다. 기본 구성은 첫 구간에 3초 오프닝을, 마지막 구간에 엔딩을 넣는다. 8분이 넘는 구간은 오래 걸릴 수 있으므로 백그라운드에서 렌더링을 실행하고 완료를 확인한다.
- 검토 요청이 있으면 미리보기를 앱에 표시하거나 절대 경로 링크로 전달한다. 장면 시간, 확인할 인용 문구, 수정 사항, 음량을 함께 안내한다.

## 5. 완성본과 수정

- 로고 버전이 필요하면 `python -X utf8 -I "$S/logo_probe.py" $project`로 장면별 로고 위치를 확인한다. 비어 있는 상단 모서리에 배치하고 양쪽이 복잡하면 해당 장면에서 숨긴다. 이동 또는 숨김 대상이 있을 때 생기는 `work/logo_probe.jpg`로 판단을 확인한다.
- `python -X utf8 -I "$S/render.py" $project --final`로 완성본과 미리보기를 출력한다. 같은 이름의 영상이 있으면 새 파일에 버전 번호가 붙는다. 완성본의 영상과 소리를 확인해 전달한다.
- 수정은 원본 장면 코드, 이미지, 설정에서 반영한다. 해당 구간을 먼저 확인한 후 필요한 완성본을 다시 출력한다. 공통 인물이나 소재를 고쳤으면 영향을 받는 구간을 함께 확인한다.

추가 자료는 [효과음과 음량](references/sound.md), [실행 환경과 검수 유의점](references/pitfalls.md)에 있다. 엔진이 HyperFrames 장면을 생성한다. 생성 HTML을 직접 편집하는 작업에는 HyperFrames 스킬을 참고한다.

