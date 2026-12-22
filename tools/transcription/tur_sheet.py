# Contact sheets of the places where both copies' OCR read against Broadie's text (work/turnbull/vote.json): for each, the line
# in each copy, cut from the archive.org page image. Usage: python3 tools/transcription/tur_sheet.py work/turnbull <out dir>
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw
D, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
V = json.load(open(os.path.join(D, 'vote.json'), encoding='utf-8'))
WIT = {'TUR40A': ['bim_eighteenth-century_the-principles-of-moral-_turnbull-george_1740_1', 'principlesofmora00turn'],
       'TUR40B': ['bim_eighteenth-century_the-principles-of-moral-_turnbull-george_1740_2', 'bim_eighteenth-century_christian-philosophy-or_turnbull-george_1740']}
if os.path.basename(os.path.normpath(D)) == 'fordyce':
    WIT = {'FOR54': ['elementsmoralph00fordgoog', 'bim_eighteenth-century_the-elements-of-moral-ph_fordyce-david_1754']}
SIZE = {}
for fs in WIT.values():
    for f in fs:
        x = open(os.path.join(D, 'ia', f + '_djvu.xml'), encoding='utf-8', errors='replace').read()
        SIZE[f] = [(int(re.search(r'width="(\d+)"', o).group(1)), int(re.search(r'height="(\d+)"', o).group(1))) for o in re.findall(r'<OBJECT[^>]*>', x)]
IMG = os.path.join(D, 'img'); os.makedirs(IMG, exist_ok=True)


def page(f, leaf):
    p = os.path.join(IMG, '%s_%d.jpg' % (f[-12:], leaf))
    if not os.path.exists(p):
        subprocess.run(['curl', '-sL', '-o', p, 'https://archive.org/download/%s/page/n%d_w1800.jpg' % (f, leaf)], check=True)
    return Image.open(p).convert('L')


strips = []
for n, r in enumerate(V):
    vol = 'TUR40A' if r['unit'][:2] in ('Ti', 'De', 'Ep', 'Pr', 'M1', 'M2', 'MC', 'Cn') and r['unit'][:3] not in ('CnB', 'Pre') or r['unit'][:3] in ('Pre',) and not r['unit'].startswith('PrefC') else 'TUR40B'
    if r['unit'].startswith(('CnB', 'PrefC', 'C0', 'C1', 'C2', 'C3', 'C4', 'TitB', 'TitC')): vol = 'TUR40B'
    vol = r.get('vol', vol)
    row = []
    for f, w in zip(WIT[vol], r['where']):
        if not w: continue
        leaf, l, t, rr, b = w
        im = page(f, leaf); W, H = SIZE[f][leaf]; s = im.size[0] / W
        y0 = max(0, int((t - 40) * s) - 10); y1 = min(im.size[1], int((b + 40) * s) + 10)
        if y1 - y0 > 260: y1 = y0 + 260
        x0 = max(0, int(l * s) - 300); x1 = min(im.size[0], int(rr * s) + 300)
        row.append(im.crop((x0, y0, x1, y1)))
    lab = '%d %s | %s | OCR: %s' % (n, r['unit'], r['context'], r['ocr'])
    strips.append((lab, row))
k = 0
for i in range(0, len(strips), 8):
    parts = []
    for lab, row in strips[i:i + 8]:
        h = 22 + sum(x.size[1] + 4 for x in row)
        c = Image.new('L', (1400, h), 255); d = ImageDraw.Draw(c); d.text((4, 4), lab[:230], fill=0); y = 22
        for x in row:
            if x.size[0] > 1400: x = x.resize((1400, int(x.size[1] * 1400 / x.size[0])))
            c.paste(x, (0, y)); y += x.size[1] + 4
        parts.append(c)
    H = sum(p.size[1] + 8 for p in parts); sheet = Image.new('L', (1400, H), 200); y = 0
    for p in parts: sheet.paste(p, (0, y)); y += p.size[1] + 8
    sheet.save(os.path.join(OUT, 'sheet%02d.png' % k)); k += 1
print(k, 'sheets', len(strips), 'places')
