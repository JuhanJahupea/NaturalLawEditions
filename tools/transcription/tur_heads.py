# tur_heads.py: the heads of the contents of Turnbull's Principles (turnbull-principles-1740), read on the ECCO films of London 1740
# (TRIAGE J33, item 21.4). Broadie prints "CHAPTER I.", "PART I Introduction.", "SECTION I."; the OCR of both copies of each volume
# reads "CHAP." and "SECT.". Each head is cut from its leaf of the film (the head and the line after it) for HEADS_PROMPT_TUR.md
# (Claude Sonnet), and the heads are set as 1740 prints them (FIX in tur_data.py).
#   tur_heads.py prep: work/open_problems/tur_heads/crops/hNN.jpg and in/h00.json (leaves not on disk go to leaves/).
#   tur_heads.py recrop [keys, default h10]: a taller crop for Claude Opus (in/h01.json, crops/hNN_2.jpg).
#   tur_heads.py show: the readings (out/h00.json, and out/h01.json over them) against the edition.
import html, json, os, re, subprocess, sys, time, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

MODE = sys.argv[1] if len(sys.argv) > 1 else ''
ED = 'turnbull-principles-1740'
W = os.path.join(ROOT, 'work', 'open_problems', 'tur_heads')
IA = {'TUR40A': 'bim_eighteenth-century_the-principles-of-moral-_turnbull-george_1740_1',
      'TUR40B': 'bim_eighteenth-century_the-principles-of-moral-_turnbull-george_1740_2'}
OLD = os.path.join(ROOT, 'work', 'turnbull', 'img')   # leaves fetched for the QC of 2026-12-22
HEAD = re.compile(r'PART I+ Introduction\.|PART I+\b|INTRODUCTION\.|CHAPTER [IVX]+\.|SECTION [IVX]+\.|CONCLUSION\.')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'HEADS_PROMPT_TUR.md')


def fold(t): return re.findall(r'[a-z]+', html.unescape(t).lower().replace('ſ', 's').replace('’', "'"))


def leaves(vol):
    x = open(os.path.join(ROOT, 'work', 'turnbull', 'ia', IA[vol] + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = []
    for o in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
        w = int(re.search(r'width="(\d+)"', o).group(1)); lines = []
        for line in re.findall(r'<LINE[^>]*>(.*?)</LINE>', o, re.S):
            ws = [(html.unescape(c[4]), tuple(int(v) for v in c[:4])) for c in re.findall(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)[^"]*"[^>]*>([^<]*)</WORD>', line)]
            if ws: lines.append(ws)
        out.append((w, lines))
    return out


def image(vol, leaf):
    from PIL import Image
    for p in (os.path.join(OLD, '%s_%d.jpg' % (IA[vol][-12:], leaf)), os.path.join(W, 'leaves', '%s_%d.jpg' % (vol, leaf))):
        if os.path.exists(p) and os.path.getsize(p) > 1000:
            try:
                im = Image.open(p); im.load(); return im.convert('RGB')
            except OSError: pass
    os.makedirs(os.path.join(W, 'leaves'), exist_ok=True); p = os.path.join(W, 'leaves', '%s_%d.jpg' % (vol, leaf))
    for k in range(12):
        subprocess.run(['curl', '-sL', '-o', p, 'https://archive.org/download/%s/page/n%d_w1800.jpg' % (IA[vol], leaf)])
        try:
            im = Image.open(p); im.load(); return im.convert('RGB')
        except OSError: time.sleep(min(3 * k + 1, 12))
    raise SystemExit('%s leaf %d: no whole image' % (vol, leaf))


def heads():
    T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))
    out = []
    for u in T['units']:
        if u['div'] not in ('CnA', 'CnB'): continue
        for m in HEAD.finditer(u['text']):
            pg = u['pages'][0]
            for at, vol, scan, printed in u.get('pb', []):
                if at <= m.start(): pg = next(q for q in u['pages'] if q['scan'] == scan)
            out.append({'unit': u['id'], 'at': m.start(), 'head': m.group(0), 'vol': pg['vol'], 'leaf': pg['leaf'],
                        'next': u['text'][m.end():m.end() + 60].strip()})
    return out


def locate(h, L):
    """The line where the words after the head begin, by the letters of their first 40 characters (the OCR garbles words)."""
    nxt = ' '.join(fold(h['next']))[:40]; best = None
    for lf in (h['leaf'], h['leaf'] + 1, h['leaf'] - 1):   # the head may stand at the foot of the page before or the top of the next
        w0, lines = L[h['vol']][lf]
        for li in range(len(lines)):
            st = ' '.join(fold(' '.join(t for t, _ in lines[li] + (lines[li + 1] if li + 1 < len(lines) else []))))
            sc = difflib.SequenceMatcher(None, nxt, st[:len(nxt) + 5], autojunk=False).ratio()
            if best is None or sc > best[0]: best = (sc, lf, li)
    return best


def cut(vol, lf, L, a, b, out):
    """Lines a to b of a leaf, the whole width of the text, 1400 pixels wide."""
    from PIL import Image
    w0, lines = L[vol][lf]; im = image(vol, lf); s = im.size[0] / w0
    a, b = max(0, a), min(len(lines) - 1, b)
    top = min(c[3] for _, c in lines[a]) * s; bot = max(c[1] for _, c in lines[b]) * s; lh = (bot - top) / (b - a + 1)
    xs = sorted(c[0] for ln in lines for _, c in ln); xe = sorted(c[2] for ln in lines for _, c in ln)
    x0, x1 = max(0, int(xs[len(xs) // 50] * s - 40)), min(im.size[0], int(xe[-1 - len(xe) // 50] * s + 40))
    c = im.crop((x0, max(0, int(top - 1.2 * lh)), x1, min(im.size[1], int(bot + 0.6 * lh))))
    c.resize((1400, int(c.size[1] * 1400 / c.size[0])), Image.LANCZOS).save(out, quality=88)


if MODE == 'recrop':
    # Round 2 (2026-12-31), for Claude Opus. h10 (vol. I, the head of Part II): the first reading sees only "INTRODUCTION." and
    # no part head, perhaps above the crop. The new crop runs from eighteen OCR lines above the words after the head (the OCR of
    # the leaf breaks the lines above them into scraps; the crop reaches the line "A REGULAR SUMMARY") to the line after
    # them. h05, h16 and h17 need none: their crops end at the head, and the OCR has the words after it on the next line.
    H = {h['key']: h for h in json.load(open(os.path.join(W, 'heads.json'), encoding='utf-8'))}; L = {v: leaves(v) for v in IA}; items = []
    for key in sys.argv[2:] or ['h10']:
        h = H[key]; sc, lf, li = locate(h, L); f = os.path.join(W, 'crops', key + '_2.jpg')
        cut(h['vol'], lf, L, li - 18, li + 1, f)
        items.append({'key': key, 'image': f, 'crop': 'lines', 'edition': h['head'], 'next': h['next'][:40],
                      'first_reading': 'Claude Sonnet read "INTRODUCTION." and saw no part head; look above it, up to the end of the first part'})
        print(key, h['vol'], 'leaf', lf, 'line', li, round(sc, 2), f)
    json.dump({'items': items}, open(os.path.join(W, 'in', 'h01.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit()

if MODE == 'prep':
    from PIL import Image
    H = heads(); L = {v: leaves(v) for v in IA}; items = []
    os.makedirs(os.path.join(W, 'crops'), exist_ok=True); os.makedirs(os.path.join(W, 'in'), exist_ok=True); os.makedirs(os.path.join(W, 'out'), exist_ok=True)
    for n, h in enumerate(H):
        # the line where the words after the head begin, by the letters of their first 40 characters (the OCR garbles words)
        sc, lf, li = locate(h, L)
        if sc >= 0.8:   # the head and the line after it
            w0, lines = L[h['vol']][lf]; im = image(h['vol'], lf); s = im.size[0] / w0
            top = min(c[3] for _, c in lines[max(0, li - 2)]) * s; bot = max(c[1] for _, c in lines[li]) * s
            lh = (bot - top) / 3
            xs = sorted(c[0] for ln in lines for _, c in ln); xe = sorted(c[2] for ln in lines for _, c in ln)
            x0, x1 = max(0, int(xs[len(xs) // 50] * s - 40)), min(im.size[0], int(xe[-1 - len(xe) // 50] * s + 40))
            c = im.crop((x0, max(0, int(top - 1.2 * lh)), x1, min(im.size[1], int(bot + 0.6 * lh))))
            c = c.resize((1400, int(c.size[1] * 1400 / c.size[0])), Image.LANCZOS)
        else:           # the OCR does not find the place: the page of the unit and the next, side by side
            lf = h['leaf']; a, b = image(h['vol'], lf), image(h['vol'], lf + 1)
            c = Image.new('RGB', (a.size[0] + b.size[0], max(a.size[1], b.size[1])), (255, 255, 255)); c.paste(a, (0, 0)); c.paste(b, (a.size[0], 0))
            c = c.resize((1600, int(c.size[1] * 1600 / c.size[0])), Image.LANCZOS)
        h['key'] = 'h%02d' % n; h['image'] = os.path.join(W, 'crops', h['key'] + '.jpg'); h['match'] = round(sc, 2); h['scan_leaf'] = lf
        c.save(h['image'], quality=88)
        items.append({'key': h['key'], 'image': h['image'], 'crop': 'lines' if sc >= 0.8 else 'two pages', 'edition': h['head'], 'next': h['next'][:40]})
    json.dump({'items': items}, open(os.path.join(W, 'in', 'h00.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(H, open(os.path.join(W, 'heads.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for h in H: print(h['key'], h['unit'], h['vol'], h['leaf'], '->', h['scan_leaf'], h['match'], h['head'], '|', h['next'][:30])
    sys.exit()

if MODE == 'show':
    H = json.load(open(os.path.join(W, 'heads.json'), encoding='utf-8'))
    R = {r['key']: r for f in ('h00', 'h01') if os.path.exists(os.path.join(W, 'out', f + '.json'))
         for r in json.load(open(os.path.join(W, 'out', f + '.json'), encoding='utf-8'))['readings']}   # the second round over the first
    for h in H:
        r = R.get(h['key'], {})
        print(h['key'], h['unit'], repr(h['head']), '->', repr(r.get('head')), r.get('note', ''))
