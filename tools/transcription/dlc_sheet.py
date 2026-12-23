# Contact sheets of the places where two or three copies of 1784 read the same against Lieberman's text (work/delolme/qc.json,
# "vote"): for each, the lines in two of the copies that agree, cut from the archive.org page images.
# Usage: python3 -I tools/transcription/dlc_sheet.py work/delolme <out dir> [first index]
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw
D, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
FIRST = int(sys.argv[3]) if len(sys.argv) > 3 else 0
V = json.load(open(os.path.join(D, 'qc.json'), encoding='utf-8'))['vote']
ID = {'NY': 'constitutioneng06lolmgoog', 'OX': 'constitutioneng05lolmgoog', 'EC': 'bim_eighteenth-century_the-constitution-of-engl_de-lolme-jean-louis_1784'}
SIZE = {}
for k, f in ID.items():
    x = open(os.path.join(D, 'ia', f + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    SIZE[k] = [(int(re.search(r'width="(\d+)"', o).group(1)), int(re.search(r'height="(\d+)"', o).group(1))) for o in re.findall(r'<OBJECT[^>]*>', x)]
IMG = os.path.join(D, 'img'); os.makedirs(IMG, exist_ok=True)


def page(k, leaf):
    p = os.path.join(IMG, '%s_%d.jpg' % (k, leaf))
    if not os.path.exists(p) or os.path.getsize(p) < 1000:
        subprocess.run(['curl', '-sL', '-o', p, 'https://archive.org/download/%s/page/n%d_w1800.jpg' % (ID[k], leaf)], check=True)
    return Image.open(p).convert('L')


strips = []
for n, r in enumerate(V):
    if n < FIRST: continue
    row = []
    for k in [c for c in ('NY', 'OX', 'EC') if c in r['where']][:2]:
        w = r['where'][k]
        if not w: continue
        leaf, l, t, rr, b = w
        im = page(k, leaf); W, H = SIZE[k][leaf]; s = im.size[0] / W
        y0 = max(0, int((t - 30) * s) - 30); y1 = min(im.size[1], int((b + 30) * s) + 30)
        if y1 - y0 > 220: y1 = y0 + 220
        x0 = max(0, int(l * s) - 450); x1 = min(im.size[0], int(rr * s) + 450)
        row.append(im.crop((x0, y0, x1, y1)))
    strips.append(('%d %s %s | %s | OCR: %s' % (n, r['unit'], r['part'], r['context'], r['ocr']), row))
k = FIRST // 8
for i in range(0, len(strips), 8):
    parts = []
    for lab, row in strips[i:i + 8]:
        h = 22 + sum(x.size[1] + 4 for x in row)
        c = Image.new('L', (1200, h), 255); d = ImageDraw.Draw(c); d.text((4, 4), lab[:200], fill=0); y = 22
        for x in row:
            if x.size[0] > 1200: x = x.resize((1200, int(x.size[1] * 1200 / x.size[0])))
            c.paste(x, (0, y)); y += x.size[1] + 4
        parts.append(c)
    H = sum(p.size[1] + 8 for p in parts); sheet = Image.new('L', (1200, H), 200); y = 0
    for p in parts: sheet.paste(p, (0, y)); y += p.size[1] + 8
    sheet.save(os.path.join(OUT, 'sheet%02d.png' % k)); k += 1
print(k, 'sheets', len(strips), 'places')
