"""Align the script to the narration and lay out the film's spoken timeline.

  python -I timeline.py <project>

Reads <project>/work/config.json:
  script      path of the script .txt (relative to the project)
  narration   ordered list of narration audio files (one integrated file, or parts 1..N)
Script markers: a line '[나레이션N]' starts part N for numbered or multiple narration files.
An unnumbered, integrated recording covers the whole script.

Needs work/words_<i>.json for every narration file (transcribe.py), writes
  work/sentences.json  every sentence with film-time start/end and per-character times
  work/parts.json      where each narration file sits in the film, loudness-matched copies in video/assets/audio
Parts whose words file is missing yet are skipped (and so are all later parts).
"""
import json, os, re, sys, difflib, subprocess
sys.stdout.reconfigure(encoding='utf-8', errors='replace') if hasattr(sys.stdout, 'reconfigure') else None

ROOT = os.path.abspath(sys.argv[1])
WORK = os.path.join(ROOT, 'work')
CFG = json.load(open(os.path.join(WORK, 'config.json'), encoding='utf-8'))
OPENING = CFG.get('opening_seconds', 3.0) if CFG.get('opening', True) else 0.0
LEAD = 0.5          # breath before the first word
PART_GAP = 0.6      # silence between two narration files
VOICE_LUFS = -19.8  # loudnorm reading every part is brought to (mono speech ~ -16.7 LUFS in the mix)
VOICE_TP = -1.5

keep = lambda ch: re.match(r'[가-힣A-Za-z0-9]', ch) is not None


def parse_script(multi):
    text = open(os.path.join(ROOT, CFG['script']), encoding='utf-8').read()
    sents, part = [], 1
    for line in text.splitlines():
        line = line.strip()
        m = re.match(r'\[\s*나레이션\s*(\d+)\s*\]', line)
        if m:
            part = int(m.group(1)) if multi else 1
            continue
        if not line or line.startswith('#'):
            continue
        for s in re.findall(r'[^.?!]+[.?!]?["”’]?', line):
            s = s.strip()
            if s and any(keep(c) for c in s):
                sents.append({'part': part, 'text': s})
    for i, s in enumerate(sents):
        s['id'] = i
    return sents


def align(sents, words):
    T, Ts, Te = [], [], []
    for w in words:
        cs = [c for c in w['w'] if keep(c)]
        for i, c in enumerate(cs):
            T.append(c)
            Ts.append(w['s'] + (w['e'] - w['s']) * i / len(cs))
            Te.append(w['s'] + (w['e'] - w['s']) * (i + 1) / len(cs))
    S, owner = [], []
    for n, s in enumerate(sents):
        for c in s['text']:
            if keep(c):
                S.append(c)
                owner.append(n)
    m = [None] * len(S)
    for a, b, n in difflib.SequenceMatcher(None, S, T, autojunk=False).get_matching_blocks():
        for k in range(n):
            m[a + k] = b + k
    st, en = [None] * len(S), [None] * len(S)
    for i, j in enumerate(m):
        if j is not None:
            st[i], en[i] = Ts[j], Te[j]
    idx = [i for i in range(len(S)) if st[i] is not None]
    for i in range(len(S)):
        if st[i] is None:
            prev = max([k for k in idx if k < i], default=None)
            nxt = min([k for k in idx if k > i], default=None)
            if prev is None:
                st[i] = en[i] = Ts[0] if Ts else 0.0
            elif nxt is None:
                st[i] = en[i] = en[prev]
            else:
                f = (i - prev) / (nxt - prev)
                st[i] = en[i] = en[prev] + (st[nxt] - en[prev]) * f
    for n, s in enumerate(sents):
        ks = [k for k in range(len(S)) if owner[k] == n]
        s['start'], s['end'] = st[ks[0]], en[ks[-1]]
        s['match'] = round(sum(m[k] is not None for k in ks) / len(ks), 2)
        s['chars'] = [[st[k], en[k]] for k in ks]
    return sum(x is not None for x in m) / max(len(S), 1)


def duration(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                         capture_output=True, text=True).stdout
    return float(out.strip())


def ffmpeg_err(args):
    return subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y'] + args, capture_output=True, text=True,
                          encoding='utf-8', errors='replace').stderr


def normalise(src, dst):
    """two-pass loudnorm to VOICE_LUFS / VOICE_TP into the video project; the source is never touched"""
    err = ffmpeg_err(['-i', src, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'])
    m = json.loads(err[err.rindex('{'):err.rindex('}') + 1])
    af = (f"loudnorm=I={VOICE_LUFS}:TP={VOICE_TP}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true:print_format=json")
    err = ffmpeg_err(['-i', src, '-af', af, '-ar', '24000', '-ac', '1', dst])
    o = json.loads(err[err.rindex('{'):err.rindex('}') + 1])
    return float(m['input_i']), float(o['output_i']), float(o['output_tp'])


narr = CFG['narration']
multi = len(narr) > 1 or any(re.search(r'나레이션\s*\d+\s*\.', os.path.basename(path)) for path in narr)
sents = parse_script(multi)
total_sentences = len(sents)
parts, offset, done = [], OPENING + LEAD, []
for p, rel in enumerate(narr, start=1):
    audio = os.path.join(ROOT, rel)
    words = os.path.join(WORK, f'words_{p}.json')
    if not os.path.exists(words) or not os.path.exists(audio):
        print(f'part {p}: no transcript yet ({os.path.basename(words)}) - stopping here')
        break
    ps = [s for s in sents if s['part'] == p]
    if not ps:
        print(f'part {p}: the script has no [나레이션{p}] section - check the markers')
        break
    rate = align(ps, json.load(open(words, encoding='utf-8')))
    dur = duration(audio)
    for s in ps:
        s['start'] = round(s['start'] + offset, 3)
        s['end'] = round(s['end'] + offset, 3)
        s['chars'] = [[round(a + offset, 3), round(b + offset, 3)] for a, b in s['chars']]
    dst = os.path.join(ROOT, 'video', 'assets', 'audio', f'narration{p}.wav')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    src_i, out_i, out_tp = normalise(audio, dst)
    parts.append({'part': p, 'audio': f'assets/audio/narration{p}.wav', 'source': rel, 'start': round(offset, 3),
                  'duration': round(dur, 3), 'first': ps[0]['id'], 'last': ps[-1]['id'], 'match': round(rate, 3),
                  'lufs_in': src_i, 'lufs_out': out_i, 'volume': 1.0})
    low = [s['id'] for s in ps if s['match'] < 0.85]
    print(f'part {p}: sentences {ps[0]["id"]}-{ps[-1]["id"]} ({len(ps)}), {dur:.1f}s at {offset:.2f}s, '
          f'matched {rate:.1%}, voice {src_i:.1f} -> {out_i:.1f} LUFS' + (f', check sentences {low}' if low else ''))
    done += ps
    offset += dur + PART_GAP

if not done:
    sys.exit('nothing aligned yet')
json.dump(done, open(os.path.join(WORK, 'sentences.json'), 'w', encoding='utf-8'), ensure_ascii=False)
json.dump({'opening': OPENING, 'total_sentences': total_sentences, 'parts': parts},
          open(os.path.join(WORK, 'parts.json'), 'w', encoding='utf-8'), indent=1)
print(f'{len(done)}/{total_sentences} sentences aligned; film narration ends at {done[-1]["end"]:.1f}s')
