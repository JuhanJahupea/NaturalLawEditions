# culverwell_zoom.py <gaps dir> <out dir> [per]: second reading of the gaps of the Culverwell text (culverwell_gaps.py), on close crops.
# For each gap to read again (the first reader not sure, or Greek or Hebrew of more than three words), finds the words around it in
# the archive.org hOCR of the image (work/culverwell/arch_hocr.html), crops the lines from the word before to the word after at full
# resolution, and writes batches <out>/in/zNNN.txt for TRANSCRIBE_PROMPT_CULVERWELL_ZOOM.md, with the first reading beside each gap.
import sys, os, re, json, io, html, difflib, urllib.request, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
from culverwell_gaps import pages, render, ITEM
from PIL import Image
GD, OUT = sys.argv[1], sys.argv[2]; PER = int(sys.argv[3]) if len(sys.argv) > 3 else 24
W = os.path.join(WORK, 'culverwell'); os.makedirs(OUT + '/in', exist_ok=True); os.makedirs(OUT + '/out', exist_ok=True)
ZD = os.path.join(W, 'zoom'); os.makedirs(ZD, exist_ok=True)
PM = json.load(open(os.path.join(W, 'pagemap.json')))
def bb(t): return [int(x) for x in re.search(r'bbox (\d+) (\d+) (\d+) (\d+)', t).groups()]
H = {}
src = open(os.path.join(W, 'arch_hocr.html')).read()
for pg in re.split(r'(?=<div class="ocr_page")', src)[1:]:
    n = int(re.search(r'id="page_(\d+)"', pg).group(1)); size = bb(pg[:600])
    words = []
    for li, line in enumerate(re.split(r'(?=<span class="ocr_line")', pg)[1:]):
        lb = bb(line[:300])
        for m in re.finditer(r'<span class="ocrx_word"[^>]*title="([^"]*)"[^>]*>(.*?)</span>', line):
            words.append((html.unescape(re.sub(r'<[^>]+>', '', m.group(2))), bb(m.group(1)), li, lb))
    H[n] = (size, words)
def fold(w): return re.sub(r'[^a-z]', '', w.lower().replace('ſ', 's'))
def find(seq, words, start=0):   # position in words where seq (folded) matches best, scanning forward
    best = (0, None)
    for i in range(start, len(words) - len(seq) + 1):
        sc = sum(difflib.SequenceMatcher(None, s, fold(words[i + j][0])).ratio() for j, s in enumerate(seq)) / len(seq)
        if sc > best[0]: best = (sc, i)
    return best
G = json.load(open(GD + '/gaps.json')); R = {}
for f in sorted(os.listdir(GD + '/out')):
    for r in json.load(open(os.path.join(GD, 'out', f))).get('gaps', []): R[r['id']] = r
want = [g for g in G if g in R and (not R[g].get('sure') or (R[g].get('lang') in ('grc', 'heb') and len(R[g]['reading'].split()) > 3))]
IMG = {}
def image(n):
    if n not in IMG:
        url = 'https://archive.org/download/%s/page/n%d.jpg' % (ITEM, n)
        for a in range(4):
            try: IMG.clear(); IMG[n] = Image.open(io.BytesIO(urllib.request.urlopen(url, timeout=120).read())).convert('L'); break
            except Exception: time.sleep(5 * (a + 1))
    return IMG[n]
P = pages(); gid = [0]; ctx = {}
for k, (pb, xml) in enumerate(P):
    t = render(xml, gid)
    for m in re.finditer(r'⟦(G\d+)[^⟧]*⟧', t):
        before = [fold(w) for w in re.findall(r'\S+', re.sub(r'⟦[^⟧]*⟧', ' ', t[:m.start()]))][-3:]
        after = [fold(w) for w in re.findall(r'\S+', re.sub(r'⟦[^⟧]*⟧', ' ', t[m.end():]))][:3]
        ctx[m.group(1)] = (k, [w for w in before if w], [w for w in after if w], t[max(0, m.start() - 160):m.end() + 160])
items = []
for g in sorted(want, key=lambda x: int(x[1:])):
    k, before, after, around = ctx[g]; n = PM[str(k)]; size, words = H[n]
    sb, ib = find(before, words) if before else (0, None)
    sa, ia = find(after, words, (ib or 0) + 1) if after else (0, None)
    im = image(n); sx, sy = im.width / size[2], im.height / size[3]
    if ib is not None and sb > 0.5 and ia is not None and sa > 0.5 and words[ia][2] - words[ib][2] <= 6:
        y0 = min(words[ib][3][1], words[ia][3][1]); y1 = max(words[ib][3][3], words[ia][3][3]); lh = max(40, words[ib][3][3] - words[ib][3][1])
        if words[ia][2] == words[ib][2] and words[ia][1][2] > words[ib][1][0]: x0, x1 = words[ib][1][0] - 250, words[ia][1][2] + 250
        else: x0, x1 = min(w[3][0] for w in words if words[ib][2] <= w[2] <= words[ia][2]) - 60, max(w[3][2] for w in words if words[ib][2] <= w[2] <= words[ia][2]) + 60
        box = (max(0, int(x0 * sx)), max(0, int((y0 - lh) * sy)), min(im.width, int(x1 * sx)), min(im.height, int((y1 + lh) * sy))); how = 'lines'
        if box[2] - box[0] < 200 or box[3] - box[1] < 60: box = (0, 0, im.width, im.height); how = 'page'
    else:
        box = (0, 0, im.width, im.height); how = 'page'
    c = im.crop(box)
    if c.width > 1500: c = c.resize((1500, int(c.height * 1500 / c.width)))
    if c.height > 1500: c = c.resize((int(c.width * 1500 / c.height), 1500))
    path = os.path.join(ZD, '%s.jpg' % g); c.save(path, quality=90)
    items.append((g, path, how, around, R[g]))
for b in range(0, len(items), PER):
    o = []
    for g, path, how, around, r in items[b:b + PER]:
        o.append('=============== %s ===============\nimage: %s%s\ncontext: …%s…\nfirst reading: %s\n' % (
            g, path, '' if how == 'lines' else ' (the whole page: the gap could not be located)', around.replace('\n', ' '),
            json.dumps({x: r[x] for x in ('reading', 'word', 'lang', 'note') if r.get(x)}, ensure_ascii=False)))
    open('%s/in/z%03d.txt' % (OUT, b // PER), 'w').write('\n'.join(o))
print(len(items), 'gaps;', sum(1 for i in items if i[2] == 'page'), 'not located;', (len(items) + PER - 1) // PER, 'batches')
