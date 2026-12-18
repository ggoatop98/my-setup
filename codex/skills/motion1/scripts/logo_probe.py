"""Find shots whose top-left corner is busy and plan where the watermark goes.

  python -I logo_probe.py <project>

Builds the full film WITHOUT the logo, snapshots every shot twice (middle and 0.45 s before its end),
measures hard-edge density in the top-left and top-right logo boxes (blurred skies score ~0,
outlined boxes/characters score > 0.004) and writes work/logo_plan.json: {"s12": "tr", ...}.
A single top-left shot squeezed between two top-right shots also goes top-right, so the logo does
not ping-pong. Prints the plan and writes work/logo_probe.jpg (corner crops of flagged shots) to look at.
Speed lines / rays are decorative and score high: look at the sheet and drop those from the plan if you like.
"""
import json, os, sys, subprocess, tempfile
sys.stdout.reconfigure(encoding='utf-8', errors='replace') if hasattr(sys.stdout, 'reconfigure') else None
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(sys.argv[1])
WORK, VIDEO = os.path.join(ROOT, 'work'), os.path.join(ROOT, 'video')
NPX = 'npx.cmd' if os.name == 'nt' else 'npx'
TL, TR = (20, 14, 356, 126), (1564, 14, 1900, 126)
THRESH = 0.004

subprocess.run([sys.executable, '-I', os.path.join(HERE, 'engine.py'), ROOT], check=True)
rep = json.load(open(os.path.join(WORK, 'build_report.json'), encoding='utf-8'))
times = []
for s in rep['shots']:
    a, b = s['start'], s['end']
    times += [round(max(a + 0.3, b - 0.45), 2), round((a + b) / 2, 2)]
scratch = tempfile.TemporaryDirectory(prefix='logo_probe_', dir=WORK)
out = scratch.name
subprocess.run([NPX, '--yes', 'hyperframes@0.9.104', 'snapshot', '--at', ','.join(map(str, dict.fromkeys(times))),
                '--no-end', '--keep', '-o', out], cwd=VIDEO, check=True)


def busy(im, box):
    g = np.asarray(im.crop(box).convert('L')).astype(np.float32)
    gx = np.abs(np.diff(g, axis=1))[:-1]
    gy = np.abs(np.diff(g, axis=0))[:, :-1]
    return float(((gx + gy) > 60).mean())


scores = []
for n, s in enumerate(rep['shots']):
    tl = tr = 0.0
    for t in times[2 * n: 2 * n + 2]:
        f = os.path.join(out, f'at-{t:g}s.png')
        with Image.open(f) as im:
            tl, tr = max(tl, busy(im, TL)), max(tr, busy(im, TR))
    scores.append((s['id'], tl, tr))
pos = []
for sid, tl, tr in scores:
    if tl <= THRESH:
        pos.append('tl')
    elif tr <= THRESH:
        pos.append('tr')
    else:
        pos.append('hide')          # both corners busy: hide the logo for this shot
for i in range(1, len(pos) - 1):
    if pos[i] == 'tl' and pos[i - 1] == pos[i + 1] == 'tr':
        pos[i] = 'tr'
plan = {sid: p for (sid, _, _), p in zip(scores, pos) if p != 'tl'}
json.dump(plan, open(os.path.join(WORK, 'logo_plan.json'), 'w'), indent=1)

flag = [(sid, tl) for sid, tl, _ in scores if tl > THRESH]
if flag:
    cw, ch = 480, 200
    sheet = Image.new('RGB', (cw * 3, ch * ((len(flag) + 2) // 3)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for k, (sid, sc) in enumerate(flag):
        i = [x[0] for x in scores].index(sid)
        with Image.open(os.path.join(out, f'at-{times[2 * i]:g}s.png')) as frame:
            im = frame.crop((0, 0, 720, 300)).resize((cw, ch))
        x, y = (k % 3) * cw, (k // 3) * ch
        sheet.paste(im, (x, y))
        d.rectangle([x + 20 * cw / 720, y + 14 * ch / 300, x + 356 * cw / 720, y + 126 * ch / 300], outline=(255, 0, 0), width=2)
        d.text((x + 6, y + ch - 20), f'{sid} {sc:.3f} -> {plan.get(sid, "tl")}', fill=(255, 255, 0))
    sheet.save(os.path.join(WORK, 'logo_probe.jpg'), quality=88)
scratch.cleanup()
print('logo plan:', plan or 'top-left everywhere')
