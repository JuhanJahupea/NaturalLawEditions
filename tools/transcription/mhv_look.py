# mhv_look.py <work dir> <out.jpg> <unit|vol>::<words> ...: crop the lines of the BSB scans of 1803 that hold the given words (OCR
# word coordinates; long s read as f) and stack the crops in one image, each with its label. For reading QC candidates.
import io, json, os, re, sys, html, urllib.request, subprocess
from PIL import Image, ImageDraw

W = sys.argv[1]; OUT = sys.argv[2]
BSB = {'I': '10280980bsb', 'II': '10280981bsb', 'III': '10280982bsb', 'IV': '10280983bsb'}
DATA = json.load(open(os.path.join(W, 'data.json'), encoding='utf-8'))
S = {s['id']: s for s in DATA['sections']}
CACHE = {}


def norm(t): return re.sub(r'[^a-z]', '', html.unescape(t).lower().replace('ſ', 's').replace('s', 'f'))


def ocr(v):
    if v not in CACHE:
        x = open(os.path.join(W, 'ia', BSB[v] + '_djvu.xml'), encoding='utf-8', errors='replace').read()
        P = []
        for obj in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
            wd = int(re.search(r'width="(\d+)"', obj).group(1))
            ws = [(norm(t), tuple(map(int, c.split(',')[:4]))) for c, t in re.findall(r'<WORD coords="([^"]*)"[^>]*>([^<]*)</WORD>', obj)]
            P.append((wd, [w for w in ws if w[0]]))
        CACHE[v] = P
    return CACHE[v]


def find(v, leaves, q):
    best = None
    for lf in leaves:
        if lf >= len(ocr(v)): continue
        ws = ocr(v)[lf][1]
        for i in range(len(ws)):
            sc = 0; j = i
            for w in q:
                if j < len(ws) and ws[j][0] == w: sc += 1; j += 1
                elif j + 1 < len(ws) and ws[j + 1][0] == w: sc += 1; j += 2
                else: j += 1
            if best is None or sc > best[0]: best = (sc, lf, i, j)
    return best


crops = []
for arg in sys.argv[3:]:
    key, words = arg.split('::')
    q = [norm(w) for w in words.split() if norm(w)]
    if key in S:
        s = S[key]; v = s['pages'][0]['vol']; lv = [p['leaf'] for p in s['pages'] if 'item' not in p]
        leaves = range(min(lv) - 1, max(lv) + 2)
    else:
        v, a, b = key.split(':'); leaves = range(int(a), int(b) + 1)
    got = find(v, leaves, q)
    if not got or got[0] < max(2, len(q) // 2): print('not found', arg, got); continue
    sc, lf, i, j = got
    wd, ws = ocr(v)[lf]
    box = [c for _, c in ws[i:j]]
    x0 = 0; y0 = min(c[3] for c in box) - 60; y1 = max(c[1] for c in box) + 40
    url = 'https://archive.org/download/%s/page/n%d_w1800.jpg' % (BSB[v], lf)
    fn = os.path.join(W, 'img', '%s_n%d.jpg' % (BSB[v], lf))
    if not os.path.exists(fn):
        os.makedirs(os.path.dirname(fn), exist_ok=True)
        subprocess.run(['curl', '-sL', '-o', fn, url], check=True)
    im = Image.open(fn); f = im.width / wd
    c = im.crop((0, max(0, int(y0 * f)), im.width, min(im.height, int(y1 * f))))
    if c.height > 420: c = c.crop((0, 0, c.width, 420))
    crops.append(('%s  leaf %d  [%s]' % (key, lf, words), c))
    print(arg, 'leaf', lf, 'score', sc, '/', len(q))
H = sum(c.height + 30 for _, c in crops); Wd = max(c.width for _, c in crops)
out = Image.new('RGB', (Wd, H), 'white'); d = ImageDraw.Draw(out); y = 0
for lab, c in crops:
    d.text((10, y + 8), lab, fill='red'); y += 30; out.paste(c, (0, y)); y += c.height
out.thumbnail((1400, 100000))
out.save(OUT, quality=80)
print(OUT, out.size)
