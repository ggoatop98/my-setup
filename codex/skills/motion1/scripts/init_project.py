"""Set up a motion1 project folder around the user's files.

  python -I init_project.py <project> [--script FILE] [--narration F1 F2 ...] [--bgm FILE] [--refs DIR] [--logo]

Without flags it finds inputs itself (excluding video/, work/, output/):
  script     the .txt whose name contains 대본 (or the only .txt)
  narration  audio files whose name contains 나레이션: numbered ones (나레이션1, 나레이션2 ...) become parts in order;
             if there are none, a single un-numbered file is the integrated narration
  bgm        an audio file inside a folder named 배경음악 / music / bgm (or a file with 배경음악 in its name)
  refs       .mp4/.mov/.mkv files inside a folder whose name contains 레퍼런스 / reference
It prints what it found; anything ambiguous is reported so you can ask the user, then rerun with flags.

Creates  video/ (HyperFrames project with fonts, sfx, neutral marks, music copy; characters, props and
         backgrounds are made new for every film)
         work/config.json, work/scenes/, output/
"""
import json, os, re, sys, shutil, glob, subprocess
sys.stdout.reconfigure(encoding='utf-8', errors='replace') if hasattr(sys.stdout, 'reconfigure') else None

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(sys.argv[1])
ARGS = sys.argv[2:]
SKIP = {'video', 'work', 'output', '이미지 프롬프트', 'node_modules', '.hyperframes'}
AUDIO = ('.wav', '.mp3', '.m4a', '.flac', '.aac', '.ogg')
VIDEO_EXT = ('.mp4', '.mov', '.mkv', '.webm')


def flag(name, many=False):
    if name not in ARGS:
        return None
    i = ARGS.index(name) + 1
    if not many:
        return ARGS[i]
    out = []
    while i < len(ARGS) and not ARGS[i].startswith('--'):
        out.append(ARGS[i]); i += 1
    return out


def walk():
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith('.')]
        for f in files:
            yield os.path.relpath(os.path.join(d, f), ROOT)


files = list(walk())
notes = []

script = flag('--script')
if not script:
    txts = [f for f in files if f.lower().endswith('.txt')]
    named = [f for f in txts if '대본' in os.path.basename(f) or 'script' in f.lower()]
    cand = named or txts
    script = cand[0] if len(cand) == 1 else None
    if len(cand) > 1:
        notes.append(f'script: several candidates {cand}')
if not script:
    notes.append('script: not found')

narration = flag('--narration', many=True)
if not narration:
    aud = [f for f in files if f.lower().endswith(AUDIO) and '나레이션' in os.path.basename(f)]
    numbered = {}
    for f in aud:
        m = re.search(r'나레이션\s*(\d+)\s*\.', os.path.basename(f))
        if m:
            numbered[int(m.group(1))] = f
    if numbered:
        keys = sorted(numbered)
        narration = [numbered[k] for k in keys]
        if keys != list(range(1, len(keys) + 1)):
            notes.append(f'narration: numbering has gaps {keys}')
        extra = [f for f in aud if f not in narration]
        if extra:
            notes.append(f'narration: also found un-numbered files (ignored, ask if one is the full version): {extra}')
    elif len(aud) == 1:
        narration = aud
    else:
        narration = []
        notes.append(f'narration: {"several un-numbered candidates " + str(aud) if aud else "not found"}')

bgm = flag('--bgm')
if not bgm:
    music = [f for f in files if f.lower().endswith(AUDIO) and '나레이션' not in os.path.basename(f)
             and re.search(r'배경음악|bgm|music|음악', f, re.I)]
    bgm = music[0] if len(music) == 1 else None
    if len(music) > 1:
        notes.append(f'bgm: several candidates {music}')

refs_dir = flag('--refs')
refs = [f for f in files if f.lower().endswith(VIDEO_EXT) and (re.search(r'레퍼런스|reference|ref', f, re.I) if not refs_dir else f.startswith(refs_dir))]

# ---------------------------------------------------------------- video project
video = os.path.join(ROOT, 'video')
if not os.path.exists(os.path.join(video, 'hyperframes.json')):
    os.makedirs(video, exist_ok=True)
    for f in glob.glob(os.path.join(SKILL, 'assets', 'template', '*')):
        shutil.copy(f, video)
    meta = os.path.join(video, 'meta.json')
    json.dump({'id': 'video', 'name': os.path.basename(ROOT)}, open(meta, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
for sub in ('fonts', 'sfx', 'svg'):
    dst = os.path.join(video, 'assets', sub)
    os.makedirs(dst, exist_ok=True)
    for f in glob.glob(os.path.join(SKILL, 'assets', sub, '*')):
        if not os.path.exists(os.path.join(dst, os.path.basename(f))):
            shutil.copy(f, dst)
os.makedirs(os.path.join(video, 'assets', 'chars'), exist_ok=True)
os.makedirs(os.path.join(video, 'assets', 'bg'), exist_ok=True)   # plates are made per film (make_bg.py or the user's images)
os.makedirs(os.path.join(video, 'assets', 'audio'), exist_ok=True)
os.makedirs(os.path.join(ROOT, 'work', 'scenes'), exist_ok=True)
os.makedirs(os.path.join(ROOT, 'output'), exist_ok=True)
logo_path = os.path.join(video, 'assets', 'chars', 'logo_wm.png')
if not os.path.exists(logo_path):
    shutil.copy(os.path.join(SKILL, 'assets', 'logo', 'logo_wm.png'), logo_path)

# ---------------------------------------------------------------- music: copy + skip its quiet intro
bgm_file, bgm_offset = None, 0.0
if bgm:
    ext = os.path.splitext(bgm)[1].lower()
    bgm_file = f'assets/audio/bgm{ext}'
    shutil.copy(os.path.join(ROOT, bgm), os.path.join(video, bgm_file))
    err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-t', '30', '-i', os.path.join(ROOT, bgm), '-af',
                          'silencedetect=noise=-38dB:d=0.3', '-f', 'null', '-'], capture_output=True, text=True,
                         encoding='utf-8', errors='replace').stderr
    m = re.search(r'silence_end: ([\d.]+)', err)
    first_silence_start = re.search(r'silence_start: ([\d.]+)', err)
    if m and first_silence_start and float(first_silence_start.group(1)) < 0.1:
        bgm_offset = round(float(m.group(1)), 2)

cfg_path = os.path.join(ROOT, 'work', 'config.json')
cfg = json.load(open(cfg_path, encoding='utf-8')) if os.path.exists(cfg_path) else {}
cfg.update({k: v for k, v in {'script': script, 'narration': narration, 'bgm_file': bgm_file, 'bgm_offset': bgm_offset,
                               'references': refs}.items() if v is not None})
cfg.setdefault('title', {'plain': '', 'accent': ''})
cfg.setdefault('title_icon', None)
cfg.setdefault('opening', True)
cfg.setdefault('ending', True)
cfg.setdefault('caption_style', 'outline')
cfg.setdefault('image_route', None)     # 'imagegen' or 'code'
cfg.setdefault('logo', None)            # 'both' | 'logo' | 'none'  -- ask the user every project
json.dump(cfg, open(cfg_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

print(json.dumps({'script': script, 'narration': narration, 'bgm': bgm, 'bgm_offset': bgm_offset, 'references': refs},
                 ensure_ascii=False, indent=1))
for n in notes:
    print('ASK:', n)
print('config:', cfg_path)
