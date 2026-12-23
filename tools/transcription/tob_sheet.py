# Contact sheets of the places where the OCR of the 1742 film reads words against the text (work/turnbull_obs/vote.json): for
# each, the line cut from the archive.org page image, with the text's reading above it.
# Usage: python3 tools/transcription/tob_sheet.py work/turnbull_obs <out dir> [list.json]  (page images go to work/turnbull_obs/img/)
# The list is vote.json by default; quotes.json (tob_qc.py) works too.
import json, os, re, subprocess, sys, time
from PIL import Image, ImageDraw
D, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
IA = 'bim_eighteenth-century_observations-upon-libera_turnbull-george_1742'
V = json.load(open(sys.argv[3] if len(sys.argv) > 3 else os.path.join(D, 'vote.json'), encoding='utf-8'))
V = [r for r in V if r.get('where')]
x = open(os.path.join(D, 'ia', IA + '_djvu.xml'), encoding='utf-8', errors='replace').read()
SIZE = [(int(re.search(r'width="(\d+)"', o).group(1)), int(re.search(r'height="(\d+)"', o).group(1))) for o in re.findall(r'<OBJECT[^>]*>', x)]
IMG = os.path.join(D, 'img'); os.makedirs(IMG, exist_ok=True)


def page(leaf):
    p = os.path.join(IMG, 'n%d.jpg' % leaf)
    for k in range(12):   # archive.org sometimes closes a transfer early: fetch again until the image loads whole
        if os.path.exists(p) and os.path.getsize(p) > 1000:
            try:
                im = Image.open(p); im.load(); return im.convert('L')
            except OSError: pass
        subprocess.run(['curl', '-sL', '-o', p, 'https://archive.org/download/%s/page/n%d_w1800.jpg' % (IA, leaf)])
        time.sleep(min(3 * k, 12))
    raise SystemExit('leaf %d: no whole image' % leaf)


CW, PER = 900, 16
strips = []
for n, r in enumerate(V):
    leaf, l, t, rr, b = r['where']
    im = page(leaf); W, H = SIZE[leaf]; s = im.size[0] / W
    cx = (l + rr) / 2 * s; cy = (t + b) / 2 * s
    crop = im.crop((max(0, int(cx - 750)), max(0, int(cy - 95)), min(im.size[0], int(cx + 750)), min(im.size[1], int(cy + 95))))
    crop = crop.resize((CW, int(crop.size[1] * CW / crop.size[0])))
    lab = '%d %s %s | %s | OCR: %s' % (n, r['unit'], r['in'], r['context'], r.get('ocr', r.get('mark')))
    c = Image.new('L', (CW, crop.size[1] + 30), 255); d = ImageDraw.Draw(c); d.text((4, 4), lab[:150], fill=0); c.paste(crop, (0, 28))
    strips.append(c)
k = 0
for i in range(0, len(strips), PER):
    grp = strips[i:i + PER]; rows = [grp[j:j + 2] for j in range(0, len(grp), 2)]
    H = sum(max(c.size[1] for c in row) + 8 for row in rows); sheet = Image.new('L', (2 * CW + 8, H), 160); y = 0
    for row in rows:
        for j, c in enumerate(row): sheet.paste(c, (j * (CW + 8), y))
        y += max(c.size[1] for c in row) + 8
    sheet.save(os.path.join(OUT, 'v%02d.png' % k)); k += 1
print(k, 'sheets', len(strips), 'places')
