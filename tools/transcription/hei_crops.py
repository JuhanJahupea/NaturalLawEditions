# hei_crops.py <out dir>: page crops for a reading of the open places of Heineccius, Elementa iuris naturae et gentium (Halle 1738)
# on the images (2026-12-24): the marks of doubt left in the transcription and the Greek that the glosses call corrupt
# (editions/heineccius-elementa-1738/provenance/open.json, as tools/transcription/jbp_open.py wrote it on 2026-12-09).
#  - Each place: its lines in the page file (texts/heineccius-elementa-1738/HEI38.json, HEI38N.json), found by the mark or by the
#    letters of the gloss's Greek (accents aside), over two pages where it runs on.
#  - Two copies of the same setting: the Getty copy (work/scans/pdf/HEI38.pdf, archive.org gottlheineccii00hein) and the Naples copy
#    (work/scans/pdf/HEI38N.pdf, archive.org bub_gb_QeiUgZDCT_4C). The Naples scan of a printed page: the scan whose running head
#    carries that page number (tesseract on the top tenth of the scan) among printed page + 33 to 35; else page + 34. Pp. 190-191 exist only in the Naples copy.
#  - The lines are found on each page image by tesseract (eng, line boxes, the page at half size; 90 seconds a page at most):
#    each line of the page file is matched to the closest OCR line; the lines that match well are anchors (the Latin; the OCR
#    cannot read Greek). The crop runs from the second anchor above the place to the second below it, the full width of the
#    page, at the scan's resolution.
#  - Writes <out>/img/<item>_<copy><scan>.jpg, <out>/items.json and the batch texts <out>/in/oNN.txt (the place, its lines as
#    the page file has them, numbered, and the images to read), for Claude Opus (GREEK_DOUBT_PROMPT_HEI.md).
import sys, os, re, json, csv, subprocess, unicodedata, difflib, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
import pymupdf
OUT = os.path.abspath(sys.argv[1]); os.makedirs(OUT + '/img', exist_ok=True); os.makedirs(OUT + '/in', exist_ok=True); os.makedirs(OUT + '/out', exist_ok=True)
ED = 'heineccius-elementa-1738'
O = json.load(open(os.path.join(ROOT, 'editions', ED, 'provenance', 'open.json')))
P = {(v, p['scan']): p for v in ('HEI38', 'HEI38N') for p in json.load(open(os.path.join(ROOT, 'texts', ED, v + '.json')))['pages']}
TX = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
PDF = {v: pymupdf.open(os.path.join(WORK, 'scans', 'pdf', v + '.pdf')) for v in ('HEI38', 'HEI38N')}
def bare(s): return ''.join(c for c in unicodedata.normalize('NFD', s.replace('ſ', 's')) if not unicodedata.combining(c)).lower()
def letters(s): return re.sub(r'[^a-zα-ω]', '', bare(re.sub(r'<[^>]+>', '', s)))
def render(v, scan):
    pg = PDF[v][scan - 1]; w = max(i[2] for i in pg.get_images()); sc = w / pg.rect.width
    return pg.get_pixmap(matrix=pymupdf.Matrix(sc, sc), colorspace=pymupdf.csGRAY)
_ocr = {}
def ocr_lines(v, scan, head=False):
    """OCR line boxes of a page, in the pixels of the full image; the page at half size, or its top tenth only (head)."""
    if (v, scan, head) in _ocr: return _ocr[(v, scan, head)]
    from PIL import Image
    pix = render(v, scan); d = tempfile.mkdtemp(); f = os.path.join(d, 'p.png')
    im = Image.frombytes('L', (pix.width, pix.height), pix.samples)
    if head: im = im.crop((0, 0, pix.width, pix.height // 10))
    im.resize((im.width // 2, im.height // 2)).save(f)
    try: subprocess.run(['tesseract', f, os.path.join(d, 'p'), '--psm', '4', 'tsv'], capture_output=True, timeout=90,
                        env=dict(os.environ, OMP_THREAD_LIMIT='1'))
    except subprocess.TimeoutExpired: pass
    L = {}
    tsv = os.path.join(d, 'p.tsv')
    for r in (csv.DictReader(open(tsv), delimiter='\t', quoting=csv.QUOTE_NONE) if os.path.exists(tsv) else []):
        if r['level'] == '5' and r['text'].strip():
            k = (r['block_num'], r['par_num'], r['line_num']); x = L.setdefault(k, [10 ** 6, 0, []])
            x[0] = min(x[0], 2 * int(r['top'])); x[1] = max(x[1], 2 * (int(r['top']) + int(r['height']))); x[2].append(r['text'])
    out = sorted(([t, b, ' '.join(w)] for t, b, w in L.values()), key=lambda x: x[0])
    _ocr[(v, scan, head)] = (out, pix.width, pix.height); return _ocr[(v, scan, head)]
def naples_scan(page):
    """The Naples scan whose running head prints the page number."""
    for s in [page + 34, page + 33, page + 35]:
        if not (1 <= s <= len(PDF['HEI38N'])): continue
        lines, w, h = ocr_lines('HEI38N', s, head=True)
        head = ' '.join(t for top, b, t in lines)
        if re.search(r'(?<!\d)%d(?!\d)' % page, head): return s
    return page + 34
def body_lines(p): return [l for l in p.get('body', '').split('\n')]
def place_lines(v, scan, idx):
    """OCR boxes for page-file lines idx (indices into the body lines, markers left out)."""
    lines, w, h = ocr_lines(v, scan); L = body_lines(P[(v, scan)]) if (v, scan) in P else None
    return lines, w, h
def match(lines, target):
    best = (0, None)
    for i, (t, b, s) in enumerate(lines):
        r = difflib.SequenceMatcher(None, letters(s), letters(target)).ratio()
        if r > best[0]: best = (r, i)
    return best
def crop(v, scan, L, js, name, to_bottom=False):
    """The crop of page-file lines js (L: the lines of the page file of that page; the Naples page has the Getty setting).
    Every line of L is matched to the OCR lines; lines that match well (the Latin) are anchors. The crop runs from the second
    anchor above the place to the second anchor below it, so that Greek the OCR cannot read stands whole between them."""
    lines, w, h = ocr_lines(v, scan)
    anchors = []
    for j, l in enumerate(L):
        if len(letters(l)) < 8: continue
        r, i = match(lines, l)
        if i is not None and r >= 0.6 and (not anchors or i > anchors[-1][1]): anchors.append((j, i))
    above = [i for j, i in anchors if j < min(js)]; below = [i for j, i in anchors if j > max(js)]
    y0 = max(0, lines[above[-2] if len(above) > 1 else above[-1]][0] - 12) if above else 0
    y1 = min(h, lines[below[1] if len(below) > 1 else below[0]][1] + 12) if below else h
    if to_bottom: y1 = h
    pix = render(v, scan)
    from PIL import Image
    im = Image.frombytes('L', (pix.width, pix.height), pix.samples).crop((0, y0, pix.width, y1))
    f = os.path.join(OUT, 'img', name + '.jpg'); im.save(f, quality=88)
    return {'image': f, 'copy': v, 'scan': scan, 'y': [y0, y1], 'anchors': [len(above), len(below)], 'whole_page': not above and not below}
items = []
# the marks of doubt
for k, d in enumerate(O['doubt']):
    v, s = d['vol'], d['scan']; L = body_lines(P[(v, s)])
    before = letters(d['context'][:d['context'].index(d['mark'])])[-4:]   # the letters just before the mark pick its line
    i = next(j for j, l in enumerate(L) if d['mark'] in l and letters(' '.join(L[max(0, j - 1):j]) + ' ' + l[:l.index(d['mark'])]).endswith(before))
    items.append({'id': 'd%d' % (k + 1), 'kind': 'doubt', 'vol': v, 'scan': s, 'page': d['page'], 'lines': [[v, s, i]], 'mark': d['mark'], 'context': d['context']})
# the Greek the glosses call corrupt
for g in O['greek']:
    u = TX[g['unit']]; key = letters(g['text']); found = None
    pages = [(p['vol'], p['scan']) for p in u['pages']]
    seq = [(v, s, j, l) for v, s in pages for j, l in enumerate(body_lines(P[(v, s)])) if not re.match(r'\s*<<', l)]
    flat = ''; pos = []
    for n, (v, s, j, l) in enumerate(seq):
        t = letters(l); flat += t; pos += [n] * len(t)
    a = flat.find(key[:40]) if key else -1
    if a < 0: a = flat.find(key[:12])
    if a >= 0:
        b = min(len(pos) - 1, a + len(key) - 1); found = [seq[n][:3] for n in range(pos[a], pos[b] + 1)]
    items.append({'id': g['gloss'], 'kind': 'greek', 'unit': g['unit'], 'part': g['part'], 'text': g['text'], 'note': g['note'], 'lines': found or []})
# crops: the Getty page(s) and the Naples page(s) of each place
shared = {}
for it in items:
    it['images'] = []
    by = {}
    for v, s, j in it['lines']: by.setdefault((v, s), []).append(j)
    if it['id'] == 'g160':   # the last lines of Getty p. 189 (scan 225) with the line below them, before the Naples p. 190
        L = body_lines(P[('HEI38', 225)]); it['lines'] = [x for x in it['lines'] if x[:2] != ['HEI38', 225]]
        it['lines'] = [['HEI38', 225, j] for j in range(len(L) - 3, len(L))] + it['lines']
        by = {('HEI38', 225): [j for j in range(len(L) - 3, len(L))]}; by.update({(v, s): [j] for v, s, j in it['lines'] if v == 'HEI38N'})
    for (v, s), js in by.items():
        L = body_lines(P[(v, s)])
        prev = shared.get((v, s, min(js) // 6))   # two doubts close together on one page share their crops
        if prev and it['kind'] == 'doubt': it['images'] += prev; continue
        mine = [crop(v, s, L, js, '%s_%s%d' % (it['id'], 'G' if v == 'HEI38' else 'N', s), to_bottom=(it['id'] == 'g160' and s == 225))]
        if v == 'HEI38':
            pg = int(P[(v, s)]['page']) if str(P[(v, s)].get('page', '')).isdigit() else s - 36
            ns = naples_scan(pg)
            mine.append(dict(crop('HEI38N', ns, L, js, '%s_N%d' % (it['id'], ns), to_bottom=(it['id'] == 'g160')), printed=pg))
        it['images'] += mine
        if it['kind'] == 'doubt': shared[(v, s, min(js) // 6)] = mine
json.dump(items, open(os.path.join(OUT, 'items.json'), 'w'), ensure_ascii=False, indent=1)
def block(it):
    o = ['=============== ITEM %s (%s) ===============' % (it['id'], 'mark of doubt' if it['kind'] == 'doubt' else 'Greek')]
    if it['kind'] == 'doubt': o.append('The transcription has the mark %s: %s' % (it['mark'], it['context']))
    else: o.append('Unit %s. The gloss reads the Greek as: %s\nThe gloss note says: %s' % (it['unit'], it['text'], it['note']))
    o.append('LINES OF THE PAGE FILE (copy, scan, line number: text):')
    for v, s, j in it['lines']:
        o.append('  %s %d %d: %s' % (v, s, j, body_lines(P[(v, s)])[j]))
    o.append('IMAGES:')
    for im in it['images']:
        o.append('  %s  (%s copy, scan %d%s)' % (im['image'], 'Getty' if im['copy'] == 'HEI38' else 'Naples', im['scan'], ', the whole page' if im['whole_page'] else ''))
    return '\n'.join(o) + '\n'
# batches of about 24 images or fewer, filled evenly: each item to the batch with the fewest images so far
nimg = sum(len({im['image'] for im in it['images']}) for it in items); nb = -(-nimg // 24)
batches = [[] for _ in range(nb)]
for it in items:
    min(batches, key=lambda b: sum(len(x['images']) for x in b)).append(it)
for k, b in enumerate(batches):
    open(os.path.join(OUT, 'in', 'o%02d.txt' % k), 'w').write('\n'.join(block(it) for it in b))
    json.dump([it['id'] for it in b], open(os.path.join(OUT, 'in', 'o%02d.json' % k), 'w'))
print(len(items), 'items', nimg, 'images', len(batches), 'batches', [len(b) for b in batches], [sum(len(it['images']) for it in b) for b in batches])
for it in items:
    print(it['id'], it.get('unit', ''), [(im['copy'][-1], im['scan'], im['anchors'], im['y'][1] - im['y'][0]) for im in it['images']], len(it['lines']))
