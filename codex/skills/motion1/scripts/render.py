"""Build and render a stage for review, or the finished film.

  python -I render.py <project> --stage N        renders only stage N's time range (fast review)
  python -I render.py <project> --upto ID         renders the opening through sentence ID
  python -I render.py <project> --final          full film; plus the logo version when config logo is 'both'/'logo'

Outputs go to <project>/output/. Every render also writes a smaller preview for phones.
A full 15-minute film takes about 20 minutes on CPU: run this in the background.
"""
import json, os, sys, subprocess
sys.stdout.reconfigure(encoding='utf-8', errors='replace') if hasattr(sys.stdout, 'reconfigure') else None

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(sys.argv[1])
ARGS = sys.argv[2:]
WORK, VIDEO, OUT = (os.path.join(ROOT, d) for d in ('work', 'video', 'output'))
CFG = json.load(open(os.path.join(WORK, 'config.json'), encoding='utf-8'))
NPX = 'npx.cmd' if os.name == 'nt' else 'npx'
title = (CFG.get('title', {}).get('plain', '') + ' ' + CFG.get('title', {}).get('accent', '')).strip() or os.path.basename(ROOT)


def build(*extra):
    r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'engine.py'), ROOT, *extra], capture_output=True, text=True, encoding='utf-8')
    print(r.stdout.strip())
    if r.returncode:
        sys.exit(r.stderr)
    return json.load(open(os.path.join(WORK, 'build_report.json'), encoding='utf-8'))


def render(out, start=None, end=None):
    stem, ext = os.path.splitext(out)
    revision = 2
    while os.path.exists(out) or os.path.exists(os.path.splitext(out)[0] + '_미리보기.mp4'):
        out = f'{stem}_v{revision}{ext}'
        revision += 1
    cmd = [NPX, '--yes', 'hyperframes@0.9.104', 'render', '-o', out, '--quiet']
    if start is not None:
        cmd += ['--start', f'{start:.3f}', '--end', f'{end:.3f}']
    r = subprocess.run(cmd, cwd=VIDEO, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode or not os.path.exists(out):
        sys.exit('render failed:\n' + (r.stdout + r.stderr)[-3000:])
    preview(out)
    print('rendered', out)


def preview(path):
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                               capture_output=True, text=True).stdout)
    kbps = max(250, min(2200, int(26 * 8 * 1000 / dur) - 112))   # under ~26 MB with 96 kb/s audio, never above 2.2 Mb/s
    dst = os.path.splitext(path)[0] + '_미리보기.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-c:v', 'libx264', '-b:v', f'{kbps}k', '-maxrate', f'{int(kbps * 1.5)}k',
                    '-bufsize', f'{kbps * 3}k', '-vf', 'scale=1280:-2' if kbps > 900 else 'scale=960:-2', '-c:a', 'aac', '-b:a', '96k', dst], check=True)
    print('preview', dst, f'{os.path.getsize(dst) / 1e6:.1f} MB')


if '--final' in ARGS:
    with open(os.path.join(WORK, 'parts.json'), encoding='utf-8') as f:
        parts = json.load(f)
    if parts['parts'][-1]['last'] + 1 < parts['total_sentences']:
        sys.exit('나레이션과 아직 맞추지 않은 대본이 있습니다. 현재 분량은 구간 검토본으로 출력하세요.')
    mode = CFG.get('logo') or 'none'
    if mode in ('both', 'none'):
        build()
        render(os.path.join(OUT, f'{title}_완성본.mp4'))
    if mode in ('both', 'logo'):
        if not os.path.exists(os.path.join(WORK, 'logo_plan.json')):
            sys.exit('run logo_probe.py first so the logo avoids busy corners')
        build('--logo')
        render(os.path.join(OUT, f'{title}_완성본_로고.mp4'))
        build()   # leave the project in its plain state
    sys.exit(0)

stages = json.load(open(os.path.join(WORK, 'stages.json'), encoding='utf-8'))
if '--stage' in ARGS:
    n = int(ARGS[ARGS.index('--stage') + 1])
    rep = build('--stage', str(n))
    first = 0 if n == 1 else stages[n - 2]['last_sentence'] + 1
    shot0 = next(s for s in rep['shots'] if first in s['sentences'] or s['sentences'][0] >= first)
    start = 0.0 if n == 1 else shot0['start']
    name = stages[n - 1].get('name', f'{n}단계')
    render(os.path.join(OUT, f'{title}_{n:02d}_{name}.mp4'), start, rep['total'])
elif '--upto' in ARGS:
    sid = ARGS[ARGS.index('--upto') + 1]
    rep = build('--upto', sid)
    render(os.path.join(OUT, f'{title}_문장{sid}까지.mp4'))
