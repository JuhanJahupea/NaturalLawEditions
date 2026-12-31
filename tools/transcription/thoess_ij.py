# thoess_ij.py list|crops|fixes: the words written with a capital "I" in the four Fraktur essays of Thomasius (HNR07, MIT05,
# KIR25, REL24; open problem 25.7, J27, 2026-12-31). The transcription rule writes "J" for the one I/J capital of Fraktur and
# keeps roman and italic type as printed (tools/transcription/TRANSCRIBE_PROMPT_THOESS.md). A word in "I" is right where the
# print sets it in roman or italic type (a Latin word, a foreign word, a decorated initial) and wrong where it sets the Fraktur
# capital. Claude Opus reads each place on a crop of the page image (tools/transcription/IJ_PROMPT_THOESS.md).
#  - list: every word that begins with "I" in the page files (texts/<edition>/<VOL>.json: body, side notes, footnotes), Roman
#    numerals and marker lines left out. Writes work/open_problems/thoess_ij/places.json.
#  - crops: a band of the page image round the line of each place (work/scans/img/<VOL>/p<NNNN>.jpg), about six lines or more, as
#    JPEG under work/open_problems/thoess_ij/crops/; places on the same page within four lines share a crop. The line is found by
#    the rows of ink of the page (head line, body lines, footnote lines, catchword line), counted against the lines of the page
#    file; where the counts differ, by proportion. Batches work/open_problems/thoess_ij/in/b<k>.json and the jobs file
#    work/open_problems/readers/thomasius_j27.json (the batches of thoess_links.py are added there too).
#  - fixes: from the readers' files (work/open_problems/thoess_ij/out/b<k>.json), the corrections for FIXES in
#    tools/transcription/thoess_fix.py: "I" becomes "J" where the reader saw the Fraktur capital. Printed to stdout.
import sys, os, re, json, glob, collections
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
STEP = sys.argv[1]
VOLS = {'HNR07': 'thomasius-historie-naturrecht-1707', 'MIT05': 'thomasius-mitteldingen-1705', 'KIR25': 'thomasius-kirchengehen-1725',
        'REL24': 'thomasius-religionssachen-1724'}
D = os.path.join(WORK, 'open_problems', 'thoess_ij'); os.makedirs(D, exist_ok=True)
MARKER = re.compile(r'\s*<<[^>]*>>\s*$')
WORD = re.compile(r'(?<![\wſ])(I[\wſäöüÄÖÜ]*)')
def pages(v): return {p['scan']: p for p in json.load(open(os.path.join(ROOT, 'texts', VOLS[v], v + '.json')))['pages']}
def plain(s): return re.sub(r'</?i>', '', s)

if STEP == 'list':
    out = []
    for v in VOLS:
        for s, p in sorted(pages(v).items()):
            fields = [('body', p.get('body', ''))] + [('margin%d' % k, m['text']) for k, m in enumerate(p.get('margin', [])) if isinstance(m, dict)] \
                     + [('note%d' % k, n['text']) for k, n in enumerate(p.get('notes', []))]
            for f, t in fields:
                lines = t.split('\n')
                for li, ln in enumerate(lines):
                    if MARKER.match(ln): continue
                    for m in WORD.finditer(plain(ln)):
                        w = m.group(1)
                        if re.fullmatch(r'[IVXLCDM]+', w): continue
                        k = sum(1 for x in out if x['vol'] == v and x['scan'] == s)
                        out.append({'key': '%s-%d-%d' % (v, s, k + 1), 'vol': v, 'scan': s, 'printed': p.get('page', ''), 'field': f, 'line': li,
                                    'word': w, 'text': plain(ln).strip(), 'before': plain(lines[li - 1]).strip() if li else '',
                                    'after': plain(lines[li + 1]).strip() if li + 1 < len(lines) else ''})
    json.dump(out, open(os.path.join(D, 'places.json'), 'w'), ensure_ascii=False, indent=1)
    print('places', len(out), dict(collections.Counter(x['vol'] for x in out)), 'scans', len({(x['vol'], x['scan']) for x in out}))
    print('fields', dict(collections.Counter(re.sub(r'\d', '', x['field']) for x in out)))

def otsu(g):
    hist = np.bincount(g.ravel(), minlength=256).astype(float); tot = hist.sum(); sm = np.dot(np.arange(256), hist)
    wb = 0.0; sb = 0.0; best = (0, 128)
    for t in range(256):
        wb += hist[t]
        if wb == 0 or wb == tot: continue
        sb += t * hist[t]; mb = sb / wb; mf = (sm - sb) / (tot - wb)
        v = wb * (tot - wb) * (mb - mf) ** 2
        if v > best[0]: best = (v, t)
    return best[1]
def ink_lines(im):
    g = np.asarray(im); h, w = g.shape
    a = g < min(otsu(g[:, int(w * 0.2):int(w * 0.8)]), 160)
    rows = a[:, int(w * 0.3):int(w * 0.7)].sum(1)
    th = max(2, int(0.4 * w * 0.03))
    runs = []; s0 = None
    for y, x in enumerate(list(rows) + [0]):
        if x > th and s0 is None: s0 = y
        elif x <= th and s0 is not None:
            if runs and s0 - runs[-1][1] <= 2: runs[-1] = (runs[-1][0], y)
            else: runs.append((s0, y))
            s0 = None
    runs = [r for r in runs if r[1] - r[0] >= 8]
    if not runs: return []
    med = float(np.median([r[1] - r[0] for r in runs]))
    runs = [r for r in runs if r[1] - r[0] >= 0.45 * med]   # rules and ornaments out
    out = []
    for a0, b0 in runs:   # a run of two or more lines that touch: split it evenly
        k = max(1, int(round((b0 - a0) / (med * 1.15))))
        out += [(a0 + (b0 - a0) * j // k, a0 + (b0 - a0) * (j + 1) // k) for j in range(k)]
    return out

if STEP == 'crops':
    places = json.load(open(os.path.join(D, 'places.json')))
    cd = os.path.join(D, 'crops'); os.makedirs(cd, exist_ok=True)
    for f in glob.glob(os.path.join(cd, '*.jpg')): os.remove(f)
    items = []; report = collections.Counter()
    by = collections.defaultdict(list)
    for x in places: by[(x['vol'], x['scan'])].append(x)
    for (v, s), xs in sorted(by.items()):
        p = pages(v)[s]
        im = Image.open(os.path.join(WORK, 'scans', 'img', v, 'p%04d.jpg' % s)).convert('L')
        L = ink_lines(im)
        body = [ln for ln in p.get('body', '').split('\n') if not MARKER.match(ln)]
        nlines = [len(n['text'].split('\n')) for n in p.get('notes', [])]
        top = 1 if (p.get('head') or p.get('page')) else 0
        bot = 1 if (p.get('catch') or p.get('sig')) else 0
        want = len(body) + sum(nlines)
        got = L[top:len(L) - bot] if bot else L[top:]
        exact = len(got) == want
        report['pages with the line count matched' if exact else 'pages placed by proportion'] += 1
        def index(x):
            if x['field'] == 'body':
                lines = p['body'].split('\n')
                return sum(1 for ln in lines[:x['line']] if not MARKER.match(ln))
            if x['field'].startswith('note'):
                k = int(x['field'][4:]); return len(body) + sum(nlines[:k]) + x['line']
            m = p['margin'][int(x['field'][6:])]   # a side note: the body line beside which it begins
            lines = p['body'].split('\n'); ln0 = max(0, int(m.get('line') or 1) - 1)
            return sum(1 for ln in lines[:ln0] if not MARKER.match(ln)) + x['line']
        # where the counts differ: the lines spread evenly over the extent of the ink in the middle of the page
        g = np.asarray(im); h, w = g.shape
        r = (g[:, int(w * 0.3):int(w * 0.7)] < min(otsu(g[:, int(w * 0.2):int(w * 0.8)]), 160)).sum(1)
        ys = np.where(r > 0.1 * r.max())[0]; y0, y1 = (int(ys[0]), int(ys[-1])) if len(ys) else (0, h)
        ntot = top + want + bot; pitch = (y1 - y0) / max(1, ntot)
        def where(i):   # the band of line i: (centre, pitch)
            if exact: a0, b0 = got[min(i, len(got) - 1)]; return ((a0 + b0) / 2, (b0 - a0))
            return (y0 + (top + i + 0.5) * pitch, pitch)
        groups = []
        if re.search(r'<<(?:CAP|INHALT|UEBERSCHRIFT|BEGRIFF|TITULUS|ZEUGNISSE|SUMMARIA|VORREDE)', p.get('body', '')):
            exact = None; groups = [[xs[0], h / 2, sorted(xs, key=index), h / 2, h]]   # headings in large type: the whole page
            report['pages given whole (headings)'] += 1
        for x in ([] if groups else sorted(xs, key=index)):
            yc, pt = where(index(x))
            if groups and yc - groups[-1][3] <= 4 * pt: groups[-1][2].append(x); groups[-1][3] = yc
            else: groups.append([x, yc, [x], yc, pt])
        for g, (x0, ya, gx, yb, pt) in enumerate(groups):
            span = 2.5 if exact else 3.6
            box = (0, max(0, int(ya - span * pt)), im.width, min(im.height, int(yb + span * pt))) if exact is not None else (0, 0, im.width, im.height)
            c = im.crop(box); f = min(1.4, 1250 / c.width)
            if f > 1 and exact is not None: c = c.resize((round(c.width * f), round(c.height * f)), Image.LANCZOS)
            name = '%s_s%04d_%d.jpg' % (v, s, g + 1); c.save(os.path.join(cd, name), quality=88)
            for x in gx:
                items.append({'key': x['key'], 'vol': v, 'scan': s, 'image': os.path.join(cd, name),
                              'where': 'footnote' if x['field'].startswith('note') else 'side note' if x['field'].startswith('margin') else 'text',
                              'word': x['word'], 'line': x['text'], 'before': x['before'], 'after': x['after']})
    crops = sorted({it['image'] for it in items})
    # batches of whole crops, about 35 places each
    nb = max(1, round(len(items) / 35)); per = -(-len(crops) // nb)
    order = {c: i for i, c in enumerate(crops)}
    ind = os.path.join(D, 'in'); os.makedirs(ind, exist_ok=True); os.makedirs(os.path.join(D, 'out'), exist_ok=True)
    for f in glob.glob(os.path.join(ind, '*.json')): os.remove(f)
    jobs = []
    for b in range(nb):
        its = [it for it in items if order[it['image']] // per == b]
        fn = os.path.join(ind, 'b%02d.json' % (b + 1))
        json.dump({'items': its}, open(fn, 'w'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'J27 I/J b%02d: Thomasius, Fraktur essays, %d words in "I" on %d page crops' % (b + 1, len(its), len({i['image'] for i in its})),
                     'model': 'Claude Opus',
                     'prompt': 'Read %s and follow it. Input %s, output %s.' % (os.path.join(ROOT, 'tools', 'transcription', 'IJ_PROMPT_THOESS.md'), fn,
                                                                            os.path.join(D, 'out', 'b%02d.json' % (b + 1)))})
    jf = os.path.join(WORK, 'open_problems', 'readers', 'thomasius_j27.json')
    old = [j for j in (json.load(open(jf)) if os.path.exists(jf) else []) if not j['task'].startswith('J27 I/J')]
    json.dump(jobs + old, open(jf, 'w'), ensure_ascii=False, indent=1)
    print('items', len(items), 'crops', len(crops), 'batches', nb, dict(report))

if STEP == 'fixes':
    places = {x['key']: x for x in json.load(open(os.path.join(D, 'places.json')))}
    R = {}
    for f in sorted(glob.glob(os.path.join(D, 'out', 'b*.json'))):
        for r in json.load(open(f))['readings']: R[r['key']] = r
    miss = [k for k in places if k not in R]
    st = collections.Counter(); fixes = []
    for k, x in places.items():
        r = R.get(k)
        if not r: continue
        face = (r.get('face') or '').lower(); st[face] += 1
        if face == 'fraktur':
            new = 'J' + x['word'][1:]
            fixes.append((x['vol'], x['scan'], x['field'], x['line'], x['word'], new, 'image read: the Fraktur capital I/J (Claude Opus)' + ('; ' + r['note'] if r.get('note') else '')))
        elif face not in ('roman', 'italic', 'initial'):
            print('to see:', k, x['word'], '|', x['text'], '|', r)
    print('readings', len(R), 'missing', miss, dict(st))
    for fx in fixes: print('    (%r, %d, %r, %d, %r, %r, %r),' % fx)
