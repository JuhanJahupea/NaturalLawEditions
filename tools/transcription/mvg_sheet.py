# Contact sheets of the places that tools/transcription/mvg_qc.py lists (work/mackintosh/<key>/qc.json): for each, the line in each
# copy, cut from the archive.org page image, under the text's words. Usage:
#   python3 tools/transcription/mvg_sheet.py <key> <list: votes, single or numbers> <out dir> [first last]
import json, os, re, subprocess, sys, time
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'mackintosh')
KEY, LIST, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
Q = json.load(open(os.path.join(W, KEY, 'qc.json'), encoding='utf-8'))[LIST]
if len(sys.argv) > 5: Q = Q[int(sys.argv[4]):int(sys.argv[5])]
SIZE = {}
IMG = os.path.join(W, 'img'); os.makedirs(IMG, exist_ok=True)


def size(f, leaf):
    if f not in SIZE:
        x = open(os.path.join(W, 'ia', f + '_djvu.xml'), encoding='utf-8', errors='replace').read()
        SIZE[f] = [(int(re.search(r'width="(\d+)"', o).group(1)), int(re.search(r'height="(\d+)"', o).group(1))) for o in re.findall(r'<OBJECT[^>]*>', x)]
    return SIZE[f][leaf]


IAID = {'dli81047': 'in.ernet.dli.2015.81047'}


def page(f, leaf):
    p = os.path.join(IMG, '%s_%d.jpg' % (f[-16:], leaf))
    for i in range(12):   # archive.org sometimes cuts a transfer short
        if os.path.exists(p): break
        r = subprocess.run(['curl', '-sL', '-o', p + '.part', 'https://archive.org/download/%s/page/n%d_w1800.jpg' % (IAID.get(f, f), leaf)])
        if r.returncode == 0: os.rename(p + '.part', p)
        else: time.sleep(5)
    return Image.open(p).convert('L')


strips = []
for n, r in enumerate(Q):
    row = []
    for f, w in sorted(r['where'].items()):
        if not w or f.endswith('.txt'): continue
        leaf, l, t, rr, b = w
        im = page(f, leaf); Wd, H = size(f, leaf); s = im.size[0] / Wd
        y0 = max(0, int((t - 50) * s) - 10); y1 = min(im.size[1], int((b + 50) * s) + 10)
        if y1 - y0 > 200: y1 = y0 + 200
        x0 = max(0, int(l * s) - 350); x1 = min(im.size[0], int(rr * s) + 350)
        row.append(im.crop((x0, y0, x1, y1)))
    ocr = r['ocr'] if 'ocr' in r else ' / '.join(r['copies'].values())
    lab = '%d %s %s | %s | OCR: %s' % (n + (int(sys.argv[4]) if len(sys.argv) > 5 else 0), r['unit'], r['part'], r['context'], ocr[:60])
    strips.append((lab, row))
k = 0
for i in range(0, len(strips), 6):
    parts = []
    for lab, row in strips[i:i + 6]:
        h = 22 + sum(x.size[1] + 4 for x in row)
        c = Image.new('L', (1200, h), 255); d = ImageDraw.Draw(c); d.text((4, 4), lab[:200], fill=0); y = 22
        for x in row:
            if x.size[0] > 1200: x = x.resize((1200, int(x.size[1] * 1200 / x.size[0])))
            c.paste(x, (0, y)); y += x.size[1] + 4
        parts.append(c)
    H = sum(p.size[1] + 8 for p in parts); sheet = Image.new('L', (1200, H), 200); y = 0
    for p in parts: sheet.paste(p, (0, y)); y += p.size[1] + 8
    sheet.save(os.path.join(OUT, '%s_%s%02d.png' % (KEY, LIST, k))); k += 1
print(k, 'sheets', len(strips), 'places')
