# Contact sheets of places in work/aurelius/qc.json: for each, the lines of the 1742 film (ECCO, British Museum copy) where the
# place stands, cut from the archive.org page image. Usage:
#   python3 tools/transcription/mam_sheet.py work/aurelius <out dir> [read|agree|odd] [unit ...]
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw
D, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
KEY = sys.argv[3] if len(sys.argv) > 3 else 'read'; ONLY = set(sys.argv[4:])
Q = json.load(open(os.path.join(D, 'qc.json'), encoding='utf-8'))
if os.path.exists(KEY): Q = {KEY: json.load(open(KEY, encoding='utf-8'))}   # a list of places of the same form
DATA = {s['id']: s for s in json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))['sections']}
LEAF = json.load(open(os.path.join(D, 'pages.json'), encoding='utf-8'))['leaf_of']
F = 'bim_eighteenth-century_the-meditations-of-the-e_marcus-aurelius-emperor_1742'
x = open(os.path.join(D, 'ia', F + '_djvu.xml'), encoding='utf-8', errors='replace').read()
OBJ = re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)
SIZE = [(int(re.search(r'width="(\d+)"', o).group(1)), int(re.search(r'height="(\d+)"', o).group(1))) for o in OBJ]


def fold(w):
    import html
    w = html.unescape(w).lower().replace('ſ', 's').replace('’', '').replace("'", '')
    return re.sub(r'[^a-z]', '', w).replace('s', 'f')


WORDS = [[(fold(w), tuple(int(c) for c in co.split(',')[:4])) for co, w in re.findall(r'<WORD coords="([^"]+)"[^>]*>([^<]*)</WORD>', o)] for o in OBJ]
IMG = os.path.join(D, 'img'); os.makedirs(IMG, exist_ok=True)


def page(leaf):
    p = os.path.join(IMG, 'A_%d.jpg' % leaf)
    if not os.path.exists(p):
        subprocess.run(['curl', '-sL', '-o', p, 'https://archive.org/download/%s/page/n%d_w1800.jpg' % (F, leaf)], check=True)
    return Image.open(p).convert('L')


def find(item):
    s = DATA[item['unit']]; lv = [LEAF[q['printed']] for q in s['pages'] if LEAF.get(q['printed']) is not None]
    ctx = [w for w in item['ctx'].split() if len(w) > 2]
    best = (0, None)
    for leaf in range(min(lv), max(lv) + 2):
        ws = [w for w in WORDS[leaf] if w[0]]
        for i in range(len(ws)):
            win = ws[i:i + len(ctx) + 6]; got = sum(1 for w in ctx if any(w == v[0] for v in win))
            if got > best[0]: best = (got, (leaf, win))
    return best[1]


strips = []
for n, it in enumerate(Q[KEY]):
    if ONLY and it['unit'] not in ONLY: continue
    hit = find(it)
    lab = '%d %s %s | %s -> %s (%s) | %s' % (n, it['unit'], it['part'], it['text'], it['read'], it['by'], it['ctx'])
    if not hit: strips.append((lab, None)); continue
    leaf, win = hit; im = page(leaf); W, H = SIZE[leaf]; s = im.size[0] / W
    l = min(c[1][0] for c in win); r = max(c[1][2] for c in win); b = max(c[1][1] for c in win); t = min(c[1][3] for c in win)
    if b - t > 700: b = t + 700
    y0 = max(0, int((t - 30) * s)); y1 = min(im.size[1], int((b + 30) * s))
    x0 = max(0, int((l - 900) * s)); x1 = min(im.size[0], int((r + 900) * s))
    cr = im.crop((x0, y0, x1, y1))
    if cr.size[0] > 1800: cr = cr.resize((1800, int(cr.size[1] * 1800 / cr.size[0])))
    strips.append((lab, cr))
k = 0
for i in range(0, len(strips), 8):
    parts = []
    for lab, cr in strips[i:i + 8]:
        h = 22 + (cr.size[1] + 4 if cr else 0)
        c = Image.new('L', (1800, h), 255); d = ImageDraw.Draw(c); d.text((4, 4), lab[:260], fill=0)
        if cr: c.paste(cr, (0, 22))
        parts.append(c)
    H = sum(p.size[1] + 8 for p in parts); sheet = Image.new('L', (1800, H), 200); y = 0
    for p in parts: sheet.paste(p, (0, y)); y += p.size[1] + 8
    sheet.save(os.path.join(OUT, 'sheet%02d.png' % k)); k += 1
print(k, 'sheets', len(strips), 'places')
