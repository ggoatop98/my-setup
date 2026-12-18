"""motion1의 이미지 소재 검사와 준비 도구.

  python -I images.py check <project> <prompts.md>      프롬프트 목록의 인물·소품·배경 파일과 투명도 검사
  python -I images.py sheet <project> [names...]          labelled contact sheet -> work/images_sheet_N.jpg (look at it)
  python -I images.py cutout <in.png|webp> <out.png> [--black | --white]
        remove a plain black (glow kept: alpha from brightness) or white background, crop to content
  python -I images.py watermark <in.png> <out.png> [width]
        logo for the corner: resized to 2x width, thin dark outline + soft shadow so it reads on bright skies
"""
import os, re, sys, glob
sys.stdout.reconfigure(encoding='utf-8', errors='replace') if hasattr(sys.stdout, 'reconfigure') else None
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

cmd = sys.argv[1]


def check(root, md):
    with open(md, encoding='utf-8-sig') as f:
        entries = re.findall(r'`(?:(video/assets/(?:chars|bg))/)?([A-Za-z0-9_-]+\.(?:png|jpe?g|webp))`',
                             f.read(), re.IGNORECASE)
    sources = {}
    for folder, name in entries:
        # 이전 프롬프트의 짧은 파일명은 PNG를 인물로, JPG를 배경으로 찾는다.
        folder = folder.lower() or ('video/assets/chars' if name.lower().endswith('.png') else 'video/assets/bg')
        sources[f'{folder}/{name}'] = folder.endswith('/chars')
    if not sources:
        print('프롬프트 파일에서 검사할 이미지 경로를 찾지 못했습니다.')
        return False

    invalid = 0
    for relative, cutout_needed in sources.items():
        path = os.path.join(root, relative)
        if not os.path.isfile(path):
            print(f'누락  {relative}')
            invalid += 1
            continue
        try:
            with Image.open(path) as im:
                im.load()
                size = f'{im.width}×{im.height}'
                low, high = im.convert('RGBA').getchannel('A').getextrema()
                if cutout_needed and (im.format != 'PNG' or not relative.lower().endswith('.png') or low >= 10 or high <= 10):
                    issue = '피사체와 투명 배경이 있는 PNG가 필요합니다.'
                elif not cutout_needed and (im.width <= im.height or low < 255):
                    issue = '배경은 가로형 불투명 이미지가 필요합니다.'
                else:
                    issue = ''
        except OSError:
            print(f'읽기 실패  {relative}')
            invalid += 1
            continue
        if issue:
            print(f'수정 필요  {relative}  {size}  {issue}')
            invalid += 1
        else:
            print(f'확인  {relative}  {size}')
    print(f'소재 {len(sources)}개 중 {len(sources) - invalid}개 통과')
    return invalid == 0


def sheet(root, names):
    d = os.path.join(root, 'video', 'assets', 'chars')
    fs = [os.path.join(d, n if n.endswith('.png') else n + '.png') for n in names] if names else sorted(glob.glob(os.path.join(d, '*.png')))
    fs = [f for f in fs if os.path.basename(f) != 'logo_wm.png']
    CW, CH, per = 330, 420, 18
    font = ImageFont.load_default(22)
    for k in range(0, len(fs), per):
        chunk = fs[k:k + per]
        rows = (len(chunk) + 5) // 6
        sh = Image.new('RGB', (CW * 6, CH * rows), (70, 110, 140))
        dr = ImageDraw.Draw(sh)
        for i, f in enumerate(chunk):
            im = Image.open(f).convert('RGBA')
            im.thumbnail((CW - 10, CH - 40))
            x, y = (i % 6) * CW, (i // 6) * CH
            sh.paste(Image.new('RGB', (CW - 6, CH - 6), (90, 130, 160) if i % 2 else (150, 90, 80)), (x + 3, y + 3))
            sh.paste(im, (x + (CW - im.width) // 2, y + 34), im)
            dr.text((x + 8, y + 6), os.path.basename(f)[:-4], fill=(255, 255, 255), font=font)
        out = os.path.join(root, 'work', f'images_sheet_{k // per + 1}.jpg')
        sh.save(out, quality=88)
        print(out)


def cutout(src, dst, mode):
    a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255
    if mode == 'white':
        dark = 1 - a.min(-1)
        alpha = np.clip((dark - 0.03) / 0.97, 0, 1)
        rgb = np.where(alpha[..., None] > 1e-3, np.clip(1 - (1 - a) / np.maximum(alpha[..., None], 1e-3), 0, 1), 0)
    else:
        lum = a.max(-1)
        alpha = np.clip((lum - 0.02) / 0.98, 0, 1)
        rgb = np.where(alpha[..., None] > 1e-3, np.clip(a / np.maximum(lum[..., None], 1e-3), 0, 1), 0)
    out = np.dstack([rgb, alpha])
    ys, xs = np.where(alpha > 0.04)
    y0, y1 = max(ys.min() - 8, 0), min(ys.max() + 8, a.shape[0])
    x0, x1 = max(xs.min() - 8, 0), min(xs.max() + 8, a.shape[1])
    Image.fromarray((out[y0:y1, x0:x1] * 255).round().astype(np.uint8), 'RGBA').save(dst)
    print(dst)


def watermark(src, dst, width=314):
    lg0 = Image.open(src).convert('RGBA')
    W = width * 2
    H = round(lg0.height * W / lg0.width)
    lg = lg0.resize((W, H), Image.LANCZOS)
    pad = 14
    canvas = Image.new('RGBA', (W + 2 * pad, H + 2 * pad), (0, 0, 0, 0))
    a = np.asarray(lg)[..., 3].astype(np.float32) / 255
    core = Image.fromarray(((a > 0.45) * 255).astype(np.uint8))

    def layer(mask, rgb, scale, dy=0):
        m = np.asarray(mask).astype(np.float32) * scale
        L = np.zeros((H, W, 4), np.uint8)
        L[..., :3] = rgb
        L[..., 3] = np.clip(m, 0, 255).astype(np.uint8)
        o = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        o.paste(Image.fromarray(L), (pad, pad + dy))
        return o
    canvas.alpha_composite(layer(core.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(6)), (0, 0, 0), 0.45, 5))
    canvas.alpha_composite(layer(core.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.2)), (28, 26, 48), 0.92))
    top = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    top.paste(lg, (pad, pad))
    canvas.alpha_composite(top)
    canvas.save(dst)
    print(dst, canvas.size)


if cmd == 'check':
    sys.exit(0 if check(os.path.abspath(sys.argv[2]), sys.argv[3]) else 1)
elif cmd == 'sheet':
    sheet(os.path.abspath(sys.argv[2]), sys.argv[3:])
elif cmd == 'cutout':
    cutout(sys.argv[2], sys.argv[3], 'white' if '--white' in sys.argv else 'black')
elif cmd == 'watermark':
    watermark(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 314)
