"""Generate a film's background plates from a JSON spec (code route). Every film gets its own set.

  python -I make_bg.py <project> <spec.json>      -> video/assets/bg/<name>.jpg  +  work/bg_sheet.jpg

spec.json is a list of plates. Every key is optional except name:
{
  "name": "jerusalem_dusk",            file name (used in @shot(..., 'jerusalem_dusk'))
  "kind": "sky",                      sky | gradient | interior
  "seed": 7,
  "top": "#4a5a78", "horizon": "#e6b47a",          sky colours (top of frame -> horizon)
  "ground": "#5a4636",                 colour of the nearest silhouette layer (default: darkened top)
  "clouds": 0.6,                       0 none .. 1 overcast        (sky)
  "cloud_lit": "#f4d7a8", "cloud_dark": "#6d6670",
  "sun": [0.55, 0.7], "sun_color": "#fff2c0", "sun_power": 0.7, "rays": 0.0,
  "silhouettes": [ {"type": "mountains", "height": 0.35, "layers": 2},
                   {"type": "city", "height": 0.25} ],   back to front; types:
        mountains hills forest city skyline temple columns ruins domes pagoda crosses tents walls
  "shelves": {"color": "#5b3a22"}      interior: a wall of book spines (library / study)
  "fog": 0.4,                          haze at the horizon (0..1)
  "darken": 0.0, "vignette": 0.45, "blur": 3, "grain": 0.6, "saturation": 0.85
}
Plates are deliberately soft (blur 2-6) and slightly desaturated so the cut-out characters and boxes read on top.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter

sys.stdout.reconfigure(encoding='utf-8', errors='replace') if hasattr(sys.stdout, 'reconfigure') else None
W, H = 2400, 1350


def col(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t[..., None]


def fbm(rng, w=W, h=H, octaves=6, base=3, persistence=0.5, aspect=1.0):
    acc = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        gw, gh = int(base * 2 ** o * aspect) + 2, int(base * 2 ** o) + 2
        g = rng.random((gh, gw)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        acc += amp * np.asarray(im, np.float32) / 255
        tot += amp
        amp *= persistence
    acc /= tot
    return (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)


def ridge(rng, n, rough, octaves=5):
    x = np.zeros(n, np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        k = int(3 * 2 ** o) + 2
        x += amp * np.interp(np.linspace(0, k - 1, n), np.arange(k), rng.random(k))
        tot += amp
        amp *= rough
    x /= tot
    return (x - x.min()) / (x.max() - x.min() + 1e-6)


# ---------------------------------------------------------------- silhouettes (0/255 mask; y grows downward)

def sil_mask(kind, rng, base_y, height):
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    hp = height * H
    if kind in ('mountains', 'hills'):
        r = ridge(rng, W, 0.55 if kind == 'mountains' else 0.35, 6 if kind == 'mountains' else 3)
        ys = base_y - hp * (0.35 + 0.65 * r)
        d.polygon([(0, H)] + [(x, ys[x]) for x in range(0, W, 4)] + [(W, H)], fill=255)
    elif kind == 'forest':
        d.rectangle([0, base_y - hp * 0.25, W, H], fill=255)
        x = -40
        while x < W + 40:
            th = hp * (0.5 + 0.5 * rng.random())
            tw = th * (0.25 + 0.15 * rng.random())
            if rng.random() < 0.5:
                d.polygon([(x - tw, base_y - hp * 0.2), (x, base_y - th), (x + tw, base_y - hp * 0.2)], fill=255)
            else:
                d.ellipse([x - tw * 1.3, base_y - th, x + tw * 1.3, base_y - th * 0.25], fill=255)
            x += tw * (0.9 + rng.random())
    elif kind in ('city', 'skyline', 'walls'):
        d.rectangle([0, base_y, W, H], fill=255)
        x = -20
        while x < W:
            bw = (40 + 110 * rng.random()) if kind == 'skyline' else (60 + 160 * rng.random())
            bh = hp * ((0.25 + 0.75 * rng.random()) if kind != 'walls' else (0.3 + 0.1 * rng.random()))
            if kind == 'skyline':
                bh *= 1.0 + 1.4 * rng.random()
            top = base_y - bh
            d.rectangle([x, top, x + bw, base_y], fill=255)
            if kind == 'skyline' and rng.random() < 0.5:                                   # setback + antenna
                d.rectangle([x + bw * 0.2, top - bh * 0.15, x + bw * 0.8, top], fill=255)
                if rng.random() < 0.5:
                    d.rectangle([x + bw / 2 - 2, top - bh * 0.32, x + bw / 2 + 2, top - bh * 0.15], fill=255)
            if kind == 'city' and rng.random() < 0.55:
                d.polygon([(x - 6, top), (x + bw / 2, top - bw * 0.45), (x + bw + 6, top)], fill=255)
            if kind == 'walls':
                for cx in np.arange(x, x + bw, 26):
                    d.rectangle([cx, top - 18, cx + 13, top], fill=255)
            x += bw + rng.random() * 12
    elif kind == 'temple':
        cx = W * (0.25 + 0.5 * rng.random())
        tw = W * (0.28 + 0.12 * rng.random())
        th = hp
        x0, x1 = cx - tw / 2, cx + tw / 2
        d.rectangle([0, base_y, W, H], fill=255)
        d.rectangle([x0 - 40, base_y - th * 0.08, x1 + 40, base_y], fill=255)
        d.rectangle([x0 - 20, base_y - th * 0.14, x1 + 20, base_y - th * 0.08], fill=255)
        n = 8
        cw = tw / (n * 2)
        for i in range(n):
            px = x0 + i * tw / (n - 1) - cw / 2
            d.rectangle([px, base_y - th * 0.78, px + cw, base_y - th * 0.14], fill=255)
        d.rectangle([x0 - 20, base_y - th * 0.88, x1 + 20, base_y - th * 0.78], fill=255)
        d.polygon([(x0 - 30, base_y - th * 0.88), (cx, base_y - th * 1.12), (x1 + 30, base_y - th * 0.88)], fill=255)
    elif kind in ('columns', 'ruins'):
        d.rectangle([0, base_y, W, H], fill=255)
        x = rng.random() * 120
        while x < W:
            cw = 34 + 30 * rng.random()
            ch = hp * ((0.35 + 0.65 * rng.random()) if kind == 'ruins' else (0.8 + 0.2 * rng.random()))
            top = base_y - ch
            if kind == 'ruins' and rng.random() < 0.35:
                aw = cw * 4
                d.rectangle([x, top, x + aw, base_y], fill=255)
                d.ellipse([x + cw, top + ch * 0.2, x + aw - cw, top + ch * 0.2 + (aw - 2 * cw) * 1.6], fill=0)
                d.rectangle([x + cw, top + ch * 0.2 + (aw - 2 * cw) * 0.8, x + aw - cw, base_y], fill=0)
                x += aw + 60 + 140 * rng.random()
                continue
            d.rectangle([x, top, x + cw, base_y], fill=255)
            d.rectangle([x - 8, top - 14, x + cw + 8, top], fill=255)
            x += cw + 50 + 160 * rng.random()
    elif kind == 'domes':
        d.rectangle([0, base_y, W, H], fill=255)
        x = -30
        while x < W:
            bw = 90 + 200 * rng.random()
            bh = hp * (0.25 + 0.4 * rng.random())
            top = base_y - bh
            d.rectangle([x, top, x + bw, base_y], fill=255)
            if rng.random() < 0.55:
                r = bw * (0.32 + 0.12 * rng.random())
                d.ellipse([x + bw / 2 - r, top - r * 1.1, x + bw / 2 + r, top + r * 0.9], fill=255)
                d.rectangle([x + bw / 2 - 3, top - r * 1.1 - 30, x + bw / 2 + 3, top - r], fill=255)
            elif rng.random() < 0.4:
                tw = 22 + 14 * rng.random()
                d.rectangle([x + bw - tw, top - hp * 0.45, x + bw, top], fill=255)
                d.polygon([(x + bw - tw - 6, top - hp * 0.45), (x + bw - tw / 2, top - hp * 0.6), (x + bw + 6, top - hp * 0.45)], fill=255)
            x += bw + rng.random() * 10
    elif kind == 'pagoda':
        d.rectangle([0, base_y, W, H], fill=255)
        x = rng.random() * 160
        while x < W:
            bw = 260 + 240 * rng.random()
            cx = x + bw / 2
            y, wcur = base_y, bw * 0.8
            d.rectangle([cx - bw * 0.48, y - hp * 0.06, cx + bw * 0.48, y], fill=255)        # platform
            y -= hp * 0.06
            for t in range(1 + int(rng.random() * 3)):
                wall = hp * (0.22 if t == 0 else 0.14)
                d.rectangle([cx - wcur * 0.42, y - wall, cx + wcur * 0.42, y], fill=255)     # walls
                y -= wall
                rh, half = hp * 0.11, wcur * 0.62                                            # roof with upturned eaves
                pts = []
                for k in range(25):
                    uu = k / 24 * 2 - 1
                    pts.append((cx + uu * half, y - rh * (1 - abs(uu) ** 0.55) + rh * 0.35 * abs(uu) ** 8))
                d.polygon(pts + [(cx + half * 0.8, y), (cx - half * 0.8, y)], fill=255)
                y -= rh * 0.95
                wcur *= 0.74
            d.rectangle([cx - 4, y - hp * 0.08, cx + 4, y + 4], fill=255)                     # finial
            x += bw + 60 + 220 * rng.random()
    elif kind == 'crosses':
        r = ridge(rng, W, 0.3, 3)
        ys = base_y - hp * 0.25 * r
        d.polygon([(0, H)] + [(x, ys[x]) for x in range(0, W, 4)] + [(W, H)], fill=255)
        cx = W * (0.4 + 0.2 * rng.random())
        for dx, s in [(-330, 0.72), (0, 1.0), (330, 0.72)]:
            x = int(cx + dx)
            top = ys[min(max(x, 0), W - 1)]
            ch, cw = hp * 1.05 * s, 16 * s + 6
            d.rectangle([x - cw / 2, top - ch, x + cw / 2, top + 5], fill=255)
            d.rectangle([x - ch * 0.32, top - ch * 0.78, x + ch * 0.32, top - ch * 0.78 + cw], fill=255)
    elif kind == 'tents':
        d.rectangle([0, base_y, W, H], fill=255)
        x = -50
        while x < W:
            tw = 120 + 160 * rng.random()
            th = hp * (0.25 + 0.3 * rng.random())
            d.polygon([(x, base_y), (x + tw / 2, base_y - th), (x + tw, base_y)], fill=255)
            x += tw * (0.7 + 0.6 * rng.random())
    return m


def shelves(rng, color):
    img = np.zeros((H, W, 3), np.float32)
    wood = col(color)
    img[:] = wood * 0.55
    rows, rh = 6, H / 6
    for r in range(rows):
        y0, y1 = int(r * rh + 18), int((r + 1) * rh - 8)
        x = 0
        while x < W:
            bw = int(16 + 30 * rng.random())
            bh = int((y1 - y0) * (0.7 + 0.28 * rng.random()))
            hue = rng.random()
            c = np.array([0.35 + 0.4 * hue, 0.22 + 0.25 * rng.random(), 0.15 + 0.2 * (1 - hue)], np.float32)
            img[y1 - bh:y1, x:x + bw] = c * (0.6 + 0.5 * rng.random())
            img[y1 - bh:y1, x + bw - 2:x + bw] *= 0.5
            x += bw + (0 if rng.random() < 0.85 else int(20 * rng.random()))
        img[y1:int((r + 1) * rh + 18)] = wood * 0.8
    return img


def plate(spec):
    rng = np.random.default_rng(spec.get('seed', 1))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v, u = yy / H, xx / W
    kind = spec.get('kind', 'sky')
    top, hor = col(spec.get('top', '#5b6b80')), col(spec.get('horizon', '#e8b878'))
    sun = spec.get('sun', [0.5, 0.65])
    d = np.sqrt(((u - sun[0]) * 1.6) ** 2 + (v - sun[1]) ** 2)
    glow = np.exp(-d * 3.2) * spec.get('sun_power', 0.6)
    if kind == 'interior':
        img = shelves(rng, spec.get('shelves', {}).get('color', '#5b3a22'))
        light = np.exp(-d * 2.2) * spec.get('sun_power', 0.6)
        img = img * (0.55 + 0.9 * light[..., None]) + col(spec.get('sun_color', '#ffe6b0'))[None, None] * light[..., None] * 0.25
    else:
        img = lerp(top, hor, smooth(0.0, 1.0, v) ** 0.8)
        img = img + col(spec.get('sun_color', '#fff2c0'))[None, None] * glow[..., None] * 0.9
        cover = spec.get('clouds', 0.55 if kind == 'sky' else 0.0)
        if cover > 0:
            n = fbm(rng, aspect=1.8) * 0.75 + fbm(rng, aspect=2.6, base=4, octaves=5, persistence=0.45) * 0.25
            lo = 0.75 - 0.45 * cover
            dens = smooth(lo, lo + 0.33, n)
            hb = gaussian_filter(dens, 14)
            gy, gx = np.gradient(hb)
            sx, sy = sun[0] - u, sun[1] - v
            sl = np.sqrt(sx ** 2 + sy ** 2) + 1e-4
            light = np.clip(0.45 - (gx * sx / sl + gy * sy / sl) * 260 + (1 - hb) * 0.35 + glow * 0.6, 0, 1)
            cloud = lerp(col(spec.get('cloud_dark', '#6d6670')), col(spec.get('cloud_lit', '#f4d9a8')), light)
            img = lerp(img, cloud, dens * 0.9)
        if kind == 'gradient':
            n = gaussian_filter(rng.random((H // 8, W // 8)).astype(np.float32), 6)
            n = (n - n.min()) / (np.ptp(n) + 1e-6)
            n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
            img = img * (0.94 + 0.12 * n[..., None])
        if spec.get('rays', 0) > 0:
            ang = np.arctan2(v - sun[1], (u - sun[0]) * 1.6)
            ph = rng.random(4) * 6.28
            streak = sum(((np.sin(ang * k + p) * 0.5 + 0.5) ** 8) for k, p in zip((9, 14, 23, 31), ph)) / 2.2
            img = img + col(spec.get('sun_color', '#fff2c0'))[None, None] * (streak * np.exp(-d * 1.4) * spec['rays'])[..., None]
    layers = []
    for s in spec.get('silhouettes', []):
        nk = s.get('layers', 1)
        for k in range(nk):
            layers.append((s, k, nk))
    ground = col(spec['ground']) if 'ground' in spec else top * 0.45
    for i, (s, k, nk) in enumerate(layers):
        depth = (i + 1) / len(layers)
        base_y = H * (s.get('base', 0.92) - 0.06 * (nk - 1 - k))
        mask = sil_mask(s['type'], np.random.default_rng(spec.get('seed', 1) * 31 + i), base_y, s.get('height', 0.3) * (0.8 + 0.2 * depth))
        mask = np.asarray(mask.filter(ImageFilter.GaussianBlur(1.0 + 3 * (1 - depth))), np.float32) / 255
        c = col(s['color']) if 'color' in s else ground
        mix = 0.25 + 0.75 * depth ** 1.3
        tone = hor * (1 - mix) + c * mix
        img = lerp(img, np.broadcast_to(tone, img.shape), mask * (0.55 + 0.45 * depth))
    if spec.get('fog', 0) > 0:
        f = np.exp(-((v - 0.78) / 0.16) ** 2) * spec['fog']
        img = lerp(img, np.broadcast_to(hor, img.shape), f)
    g = img.mean(-1, keepdims=True)
    img = g + (img - g) * spec.get('saturation', 0.88)
    vg = 1 - spec.get('vignette', 0.45) * smooth(0.35, 1.05, np.sqrt((u - 0.5) ** 2 * 1.2 + (v - 0.5) ** 2) * 1.4)
    img = img * vg[..., None] * (1 - spec.get('darken', 0.0))
    img = img + (rng.random(img.shape[:2], np.float32)[..., None] - 0.5) * 0.02 * spec.get('grain', 0.6)
    img = np.clip(img, 0, 1)
    return Image.fromarray((img * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(spec.get('blur', 3)))


root = os.path.abspath(sys.argv[1])
_spec = sys.argv[2] if os.path.exists(sys.argv[2]) else os.path.join(root, sys.argv[2])
specs = json.load(open(_spec, encoding='utf-8'))
dst = os.path.join(root, 'video', 'assets', 'bg')
os.makedirs(dst, exist_ok=True)
thumbs = []
for s in specs:
    im = plate(s)
    im.save(os.path.join(dst, s['name'] + '.jpg'), quality=90)
    thumbs.append((s['name'], im.resize((640, 360))))
    print('wrote', s['name'])
cols = 3
sheet = Image.new('RGB', (640 * cols, 380 * ((len(thumbs) + cols - 1) // cols)), (20, 20, 20))
dr = ImageDraw.Draw(sheet)
for i, (n, t) in enumerate(thumbs):
    x, y = (i % cols) * 640, (i // cols) * 380
    sheet.paste(t, (x, y + 20))
    dr.text((x + 6, y + 3), n, fill=(255, 255, 0))
os.makedirs(os.path.join(root, 'work'), exist_ok=True)
sheet.save(os.path.join(root, 'work', 'bg_sheet.jpg'), quality=88)
print('sheet', os.path.join(root, 'work', 'bg_sheet.jpg'))
