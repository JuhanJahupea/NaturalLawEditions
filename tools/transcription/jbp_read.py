# jbp_read.py: the marks of doubt and the doubtful Greek of Grotius, De iure belli ac pacis (Amsterdam: Blaeu 1646; JBP46),
# read again on crops of the Naples scan (archive.org bub_gb_9GTcjhD3wRgC, work/scans/pdf/JBP46.pdf, 600 ppi).
# Usage:
#   python3 -I tools/transcription/jbp_read.py batches   items, crops and batches (work/jbp_read/): G, places of Greek for Claude Opus
#        (READ_PROMPT_JBP_GREEK.md): the lines of the 149 glosses whose note says the Greek is corrupt or cut off (provenance/open.json,
#        greek) and every line with a mark of doubt and Greek letters, each widened to the lines of every gloss on it; D, the other
#        lines and margin notes with a mark of doubt ([?], [...], [word?], [Hebrew]), Latin and Hebrew, for Claude Sonnet
#        (READ_PROMPT_JBP_DOUBT.md). Only the scans the edition uses (repeated scans left out).
#   Not yet written (work/open_problems/RESUME_J15.md): check (after D, the lines Claude Sonnet changed or could not read, for
#        Claude Opus); apply (the readings, as provenance/readings.json, into the page files work/tr/JBP46; then export_tr.py,
#        jbp46_data.py, the converter, remap_text.py); glosses (the glosses layer after the corrections).
# Lines on the image: the words of the scan's OCR layer (the PDF's text layer) are grouped into printed lines by height; the
# printed lines of the page file (marker lines left out; the running head first) are aligned with them by their letters
# (dynamic programming); a line the OCR does not match (Greek, mostly) is placed between its matched neighbours.
# Each item's image: the lines (with the line before and after) across the whole printed area at the scan's resolution, then the
# item's lines in two halves (left, right; overlapping) at twice that, one strip each.
import sys, os, re, json, glob, collections, unicodedata, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'grotius-de-jure-belli-1646'
EDD = os.path.join(ROOT, 'editions', ED)
W = os.path.join(WORK, 'jbp_read')
PDF = os.path.join(WORK, 'scans', 'pdf', 'JBP46.pdf')
CLIPS = os.path.join(WORK, 'scans', 'img', 'JBP46', 'clips.json')
TR = os.path.join(WORK, 'tr', 'JBP46')
Z = 2500 / 300   # pixels per PDF point: the scan's resolution
GR = 'Ͱ-Ͽἀ-῿'
MARK = re.compile(r'\[[^\]\n]{0,40}\]')
MARKER = re.compile(r'^<<[^>]+>>$')

def fold(s):
    """Letters only, lower case, accents off; ſ, f and s as one letter, u/v, i/j (the OCR reads ſ as f)."""
    s = unicodedata.normalize('NFD', re.sub(r'<[^>]+>', '', s).lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = s.replace('ſ', 's').replace('f', 's').replace('v', 'u').replace('j', 'i').replace('æ', 'ae').replace('œ', 'oe').replace('ς', 'σ')
    return re.sub(r'[^a-zα-ω]', '', s)

def load_pages():
    return {int(json.load(open(f))['scan']): json.load(open(f)) for f in sorted(glob.glob(TR + '/s*.json'))}

_doc = None
def doc():
    global _doc
    if _doc is None:
        import pymupdf
        _doc = pymupdf.open(PDF)
    return _doc

def ocr_lines(s):
    """The printed lines of the OCR layer of scan s: [(y centre, y0, y1, x0, x1, text)] in PDF points, main column and margin."""
    words = doc()[s - 1].get_text('words')
    words = [w for w in words if w[4].strip() and (w[3] - w[1]) < 12]
    if not words: return [], 5.0
    hs = sorted(w[3] - w[1] for w in words); h = hs[len(hs) // 2]
    words.sort(key=lambda w: (w[1] + w[3]) / 2)
    lines = []
    for w in words:
        yc = (w[1] + w[3]) / 2
        if lines and abs(yc - lines[-1]['yc']) < 0.42 * h:
            L = lines[-1]; L['w'].append(w); L['yc'] = sum((v[1] + v[3]) / 2 for v in L['w']) / len(L['w'])
        else: lines.append({'yc': yc, 'w': [w]})
    out = []
    for L in lines:
        ws = sorted(L['w'], key=lambda w: w[0])
        out.append((L['yc'], min(w[1] for w in ws), max(w[3] for w in ws), min(w[0] for w in ws), max(w[2] for w in ws), ' '.join(w[4] for w in ws)))
    ycs = [l[0] for l in out]
    gaps = sorted(b - a for a, b in zip(ycs, ycs[1:]) if b - a > 0.6 * h)
    pitch = gaps[len(gaps) // 3] if gaps else h
    return out, pitch

_cols = {}
def columns(s):
    """(x0, x1) of the main column and (x0, x1) of the whole printed area (margins included) of scan s, in PDF points."""
    if s not in _cols:
        words = [w for w in doc()[s - 1].get_text('words') if len(w[4].strip()) >= 2 and (w[3] - w[1]) < 12]
        O, _ = ocr_lines(s)
        span = max((o[4] - o[3] for o in O), default=100)
        wide = sorted(o for o in O if o[4] - o[3] > 0.7 * span)
        if wide:
            a = sorted(o[3] for o in wide); b = sorted(o[4] for o in wide)
            col = (a[len(a) // 4] - 2, b[3 * len(b) // 4] + 2)
        else: col = (10, 150)
        words = [w for w in words if sum(c.isalnum() for c in w[4]) >= 2]
        full = (min([col[0]] + [w[0] for w in words]) - 2, max([col[1]] + [w[2] for w in words]) + 2)
        _cols[s] = (col, full)
    return _cols[s]

def printed_lines(p):
    """The page file's printed lines: [(kind, index, text)], kind head / body (index = 0-based body line) / catch."""
    out = []
    if (p.get('head') or p.get('page')): out.append(('head', -1, (p.get('head') or '') + ' ' + (p.get('page') or '')))
    for i, ln in enumerate(p['body'].split('\n')):
        if MARKER.match(ln.strip()) or not ln.strip(): continue
        out.append(('body', i, ln))
    if p.get('catch'): out.append(('catch', -2, p['catch']))
    return out

def sim(a, b):
    if not a or not b: return 0.0
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()

_place = {}
def place(p):
    """{body line index: (y centre, pitch)} for the page's printed lines, in PDF points."""
    s = int(p['scan'])
    if s in _place: return _place[s]
    O, pitch = ocr_lines(s); T = printed_lines(p)
    fo = [fold(o[5]) for o in O]; ft = [fold(t[2]) for t in T]
    n, m = len(T), len(O)
    S = [[0.0] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(m + 1):
            if i == 0 and j == 0: continue
            best = (-1e9, None)
            if i > 0 and S[i - 1][j] > best[0]: best = (S[i - 1][j], 'up')
            if j > 0 and S[i][j - 1] > best[0]: best = (S[i][j - 1], 'left')
            if i > 0 and j > 0:
                v = sim(ft[i - 1], fo[j - 1])
                if v >= 0.45 and S[i - 1][j - 1] + v > best[0]: best = (S[i - 1][j - 1] + v, 'diag')
            S[i][j], B[i][j] = best
    i, j, match = n, m, {}
    while i > 0 or j > 0:
        b = B[i][j]
        if b == 'diag': match[i - 1] = j - 1; i -= 1; j -= 1
        elif b == 'up': i -= 1
        else: j -= 1
    ys = {}
    for k in range(n):
        if k in match: ys[k] = O[match[k]][0]; continue
        lo = max([q for q in match if q < k], default=None); hi = min([q for q in match if q > k], default=None)
        if lo is not None and hi is not None:
            ys[k] = O[match[lo]][0] + (O[match[hi]][0] - O[match[lo]][0]) * (k - lo) / (hi - lo)
        elif lo is not None: ys[k] = O[match[lo]][0] + (k - lo) * pitch
        elif hi is not None: ys[k] = O[match[hi]][0] - (hi - k) * pitch
        else: ys[k] = 20 + k * pitch
    res = {T[k][1]: (ys[k], pitch, k in match) for k in range(n) if T[k][0] == 'body'}
    _place[s] = res
    return res

def crop(s, lines, out, margin=False, zoomlines=None):
    """The image of body lines `lines` (indices) of scan s: the band of the lines with one line above and below at the scan's
    resolution, then each line in two halves at twice the resolution."""
    import pymupdf
    from PIL import Image, ImageDraw
    p = PAGES[s]; pl = place(p); C = json.load(open(CLIPS))[str(s)]
    (c0, c1), (x0, x1) = columns(s)
    ys = [pl[i][0] for i in lines if i in pl]; pitch = pl[lines[0]][1]
    top = max(C[1], min(ys) - 1.6 * pitch); bot = min(C[3], max(ys) + 1.6 * pitch)
    pg = doc()[s - 1]
    def render(r, z):
        pm = pg.get_pixmap(matrix=pymupdf.Matrix(z, z), clip=pymupdf.Rect(*r), colorspace=pymupdf.csGRAY, annots=False)
        return Image.frombytes('L', (pm.width, pm.height), pm.samples)
    parts = [render((x0, top, x1, bot), Z)]
    if margin:   # a margin note: the margin beside its lines, at twice the resolution
        m0, m1 = (x0, c0 + 4) if c0 - x0 > x1 - c1 else (c1 - 4, x1)
        parts.append(render((m0, min(ys) - 0.9 * pitch, m1, max(ys) + 0.9 * pitch), 2 * Z))
    wd = c1 - c0
    for i in ([] if margin else (lines if zoomlines is None else zoomlines)):
        y = pl[i][0]
        for a, b in ((0, 0.56), (0.44, 1)):
            parts.append(render((c0 + a * wd, y - 0.8 * pitch, c0 + b * wd, y + 0.8 * pitch), 2 * Z))
    Wd = max(im.width for im in parts); H = sum(im.height for im in parts) + 6 * (len(parts) - 1)
    canvas = Image.new('L', (Wd, H), 255); y = 0; d = ImageDraw.Draw(canvas)
    for k, im in enumerate(parts):
        canvas.paste(im, (0, y)); y += im.height
        if k < len(parts) - 1: d.rectangle([0, y, Wd, y + 5], fill=0); y += 6
    canvas.save(out, quality=88)
    return canvas.size

PAGES = {}
def ordered():
    import qc_jbp46
    return [int(p['scan']) for p in qc_jbp46.in_order([p for p in PAGES.values() if not p.get('repeat_of')])]

_stream = None
def stream():
    """The letters of the body lines of every page in book order, folded (fold), with the (scan, line) of each letter; the margin
    notes after them, with (scan, 'm<k>')."""
    global _stream
    if _stream is None:
        letters, where = [], []
        for s in ordered():
            p = PAGES[s]
            for i, ln in enumerate(p['body'].split('\n')):
                if MARKER.match(ln.strip()): continue
                f = fold(ln); letters.append(f); where += [(s, i)] * len(f)
        for s in ordered():
            for k, m in enumerate(PAGES[s].get('margin', [])):
                f = fold(m['text']); letters.append(f); where += [(s, 'm%d' % k)] * len(f)
        _stream = (''.join(letters), where)
    return _stream

def locate(text, before, after):
    """The (scan, line) of each letter of `text` in the page files, found with the words around it; None if not found once."""
    S, where = stream()
    ft, fb, fa = fold(text), fold(before), fold(after)
    for k, (pre, post) in enumerate(((fb[-30:], fa[:30]), (fb[-15:], fa[:15]), ('', fa[:30]), (fb[-30:], ''), (fb[-8:], fa[:8]))):
        key = pre + ft + post
        if len(key) < 6: continue
        hits = [m.start() for m in re.finditer(re.escape(key), S)]
        if len(hits) == 1:
            a = hits[0] + len(pre); return where[a:a + len(ft)]
    return None

def ptext(T, u, p): return T[u]['text'] if p == 't' else T[u]['notes'][int(p[1:])]['text']

def gloss_lines(T, gl):
    """{gloss id: [(scan, line)]} for the glosses `gl`, in book order."""
    order = {s: k for k, s in enumerate(ordered())}; out = {}
    for g in gl:
        p, a, b = g['at'][0]; t = ptext(T, g['unit'], p)
        w = locate(g['text'], t[max(0, a - 60):a], t[b:b + 60])
        if w: out[g['id']] = sorted(set(w), key=lambda x: (order[x[0]], x[1] if isinstance(x[1], int) else 999))
    return out

def show(p, i):
    """Body line i of page p (0-based), or '' if out of range."""
    L = p['body'].split('\n')
    return L[i] if 0 <= i < len(L) else ''

def near(p, i, d):
    """The printed line d lines from body line i (markers skipped): (index, text) or None."""
    L = p['body'].split('\n'); k = i
    while True:
        k += 1 if d > 0 else -1
        if not 0 <= k < len(L): return None
        if not MARKER.match(L[k].strip()):
            d -= 1 if d > 0 else -1
            if d == 0: return (k, L[k])

def label(p): return 'scan %d%s' % (p['scan'], ', p. %s' % p['page'] if p.get('page') else '')

def batches():
    T = {u['id']: u for u in json.load(open(EDD + '/text.json'))['units']}
    GL = json.load(open(EDD + '/layers/glosses.json'))['items']; GI = {g['id']: g for g in GL}
    bad = [o['gloss'] for o in json.load(open(EDD + '/provenance/open.json'))['greek']]
    where = gloss_lines(T, GL)
    assert all(b in where for b in bad)
    order = {s: k for k, s in enumerate(ordered())}
    online = collections.defaultdict(list)   # (scan, line) -> glosses on it
    for gid, ls in where.items():
        for x in ls: online[x].append(gid)
    # G: places. Seeds: the lines of each of the 149 glosses, and each line with a mark of doubt and Greek letters (or "[Greek]").
    # A place takes in the lines of every gloss on its lines, until no gloss adds a line; places that share a line are joined.
    key = lambda x: (order[x[0]], x[1] if isinstance(x[1], int) else 999)
    seeds = [({gid}, set(where[gid])) for gid in bad]
    for s in ordered():
        for i, ln in enumerate(PAGES[s]['body'].split('\n')):
            if MARK.search(ln) and (re.search('[' + GR + ']', ln) or '[Greek]' in ln): seeds.append((set(), {(s, i)}))
    places = []
    for gs, ls in seeds:
        ls = set(ls)
        while True:
            add = {x for l in ls for g in online.get(l, []) for x in where[g]} - ls
            hit = [pl for pl in places if pl['lines'] & (ls | add)]
            for pl in hit: places.remove(pl); add |= pl['lines']; gs = gs | pl['bad']
            if not add - ls: break
            ls |= add
        places.append({'bad': set(gs), 'lines': ls})
    for pl in places: pl['glosses'] = sorted({g for x in pl['lines'] for g in online.get(x, [])}, key=lambda x: int(x[1:]))
    places.sort(key=lambda pl: key(min(pl['lines'], key=key)))
    gl_set = set().union(*[pl['lines'] for pl in places])
    # D: lines with a mark of doubt, not in a place
    D = []
    for s in ordered():
        p = PAGES[s]
        for i, ln in enumerate(p['body'].split('\n')):
            if MARK.search(ln) and (s, i) not in gl_set: D.append((s, i))
        for k, m in enumerate(p.get('margin', [])):
            if MARK.search(m['text']): D.append((s, 'm%d' % k))
    os.makedirs(W + '/img/D', exist_ok=True); os.makedirs(W + '/img/G', exist_ok=True)
    for d in ('in', 'out'): os.makedirs(W + '/' + d, exist_ok=True)
    items = []
    for n, (s, i) in enumerate(D):
        p = PAGES[s]; iid = 'D%03d' % (n + 1); img = '%s/img/D/%s.jpg' % (W, iid)
        if isinstance(i, str):
            m = p['margin'][int(i[1:])]; bl = (m.get('line') or 1) - 1
            nl = len(m['text'].split('\n')); lines = [x for x in range(bl, bl + nl) if x in place(p)] or [bl]
            crop(s, lines, img, margin=True)
            items.append({'id': iid, 'scan': s, 'zone': 'margin', 'k': int(i[1:]), 'old': m['text'], 'image': img,
                          'head': '%s | %s, margin note beside body line %d' % (iid, label(p), bl + 1),
                          'ctx': [('BESIDE', show(p, bl))], 'gloss': []})
            continue
        crop(s, [i], img)
        ctx = [(t, x[1]) for t, x in (('ABOVE', near(p, i, -2)), ('ABOVE', near(p, i, -1))) if x] + [('LINE', show(p, i))] + \
              [(t, x[1]) for t, x in (('BELOW', near(p, i, 1)), ('BELOW', near(p, i, 2))) if x]
        items.append({'id': iid, 'scan': s, 'zone': 'body', 'line': i + 1, 'old': show(p, i), 'image': img,
                      'head': '%s | %s, body line %d' % (iid, label(p), i + 1), 'ctx': ctx,
                      'gloss': [GI[g] for g in online.get((s, i), [])]})
    gitems = []
    for n, pl in enumerate(places):
        iid = 'G%03d' % (n + 1); ls = sorted(pl['lines'], key=key); imgs = []
        byscan = collections.OrderedDict()
        for s, i in ls: byscan.setdefault(s, []).append(i)
        for s, L in byscan.items():
            L = [i for i in L if isinstance(i, int)]
            for c in range(0, len(L), 6):
                ch = L[c:c + 6]; img = '%s/img/G/%s_%d.jpg' % (W, iid, len(imgs) + 1)
                zoom = ch if len(ls) <= 4 else [i for i in ch if MARK.search(show(PAGES[s], i))][:6]
                crop(s, ch, img, zoomlines=zoom); imgs.append(img)
        lines = [{'scan': s, 'line': i + 1, 'old': show(PAGES[s], i)} for s, i in ls if isinstance(i, int)]
        s0, i0 = ls[0]; s1, i1 = ls[-1]
        before = near(PAGES[s0], i0, -1); after = [near(PAGES[s1], i1, d) for d in (1, 2)]
        gitems.append({'id': iid, 'glosses': [GI[g] for g in pl['glosses']], 'bad': sorted(pl['bad'], key=lambda x: int(x[1:])),
                       'lines': lines, 'images': imgs, 'before': before[1] if before else '', 'after': [a[1] for a in after if a],
                       'unit': GI[pl['glosses'][0]]['unit'] if pl['glosses'] else '', 'part': GI[pl['glosses'][0]]['at'][0][0] if pl['glosses'] else ''})
    json.dump({'D': items, 'G': gitems}, open(W + '/items.json', 'w'), ensure_ascii=False, indent=0)
    return T, GI, items, gitems

def gtext(g):
    return 'gloss %s: "%s" | English: %s%s%s' % (g['id'], g['text'], g['translation'], ' | source: ' + g['source'] if g.get('source') else '',
                                              ' | note: ' + g['note'] if g.get('note') else '')

def write_batches(items, gitems):
    jobs = []
    PER = 31; B = [items[k:k + PER] for k in range(0, len(items), PER)]
    if len(B) > 1 and len(B[-1]) < 15: last = B.pop(); B[-1] = B[-1] + last
    for k, part in enumerate(B):
        name = 'd%02d' % (k + 1); txt = []
        for it in part:
            txt.append('ITEM %s\nIMAGE: %s' % (it['head'], it['image']))
            for t, v in it['ctx']: txt.append('%s: %s' % (t, json.dumps(v, ensure_ascii=False) if t in ('LINE',) else v))
            if it['zone'] == 'margin': txt.append('NOTE: %s' % json.dumps(it['old'], ensure_ascii=False))
            for g in it['gloss']: txt.append('GLOSS: ' + gtext(g))
            txt.append('')
        open('%s/in/%s.txt' % (W, name), 'w').write('\n'.join(txt))
        jobs.append({'agent': len(jobs) + 1, 'model': 'Claude Sonnet', 'batch': name, 'items': len(part), 'images': len(part),
                     'in': '%s/in/%s.txt' % (W, name), 'out': '%s/out/%s.json' % (W, name),
                     'prompt': 'Read %s/tools/transcription/READ_PROMPT_JBP_DOUBT.md and follow it. Your batch: read %s/in/%s.txt and write %s/out/%s.json.' % (ROOT, W, name, W, name)})
    json.dump(jobs, open(W + '/jobs_doubt.json', 'w'), indent=1)
    jobs = []
    PER = 22; B = [gitems[k:k + PER] for k in range(0, len(gitems), PER)]
    if len(B) > 1 and len(B[-1]) < 12: last = B.pop(); B[-1] = B[-1] + last
    for k, part in enumerate(B):
        name = 'g%02d' % (k + 1); txt = []
        for it in part:
            where = '%s, %s' % (it['unit'], 'the text' if it['part'] == 't' else 'a note') if it['unit'] else 'no gloss'
            txt.append('PLACE %s | %s | %d line(s)\nIMAGES: %s' % (it['id'], where, len(it['lines']), ' ; '.join(it['images'])))
            for g in it['glosses']: txt.append('GLOSS: ' + gtext(g))
            if it['before']: txt.append('LINE BEFORE: %s' % it['before'])
            for l in it['lines']: txt.append('LINE scan %d line %d: %s' % (l['scan'], l['line'], json.dumps(l['old'], ensure_ascii=False)))
            for a in it['after']: txt.append('LINE AFTER: %s' % a)
            txt.append('')
        open('%s/in/%s.txt' % (W, name), 'w').write('\n'.join(txt))
        jobs.append({'agent': len(jobs) + 1, 'model': 'Claude Opus', 'batch': name, 'items': len(part), 'images': sum(len(i['images']) for i in part),
                     'in': '%s/in/%s.txt' % (W, name), 'out': '%s/out/%s.json' % (W, name),
                     'prompt': 'Read %s/tools/transcription/READ_PROMPT_JBP_GREEK.md and follow it. Your batch: read %s/in/%s.txt and write %s/out/%s.json.' % (ROOT, W, name, W, name)})
    json.dump(jobs, open(W + '/jobs_greek.json', 'w'), indent=1)

if __name__ == '__main__':
    PAGES.update(load_pages())
    if sys.argv[1] == 'batches':
        T, GI, items, gitems = batches(); write_batches(items, gitems)
        print('D lines', len(items), 'marks', sum(len(MARK.findall(i['old'])) for i in items), '| G places', len(gitems), 'glosses',
              sum(len(g['glosses']) for g in gitems), 'lines', sum(len(g['lines']) for g in gitems), 'images', sum(len(g['images']) for g in gitems),
              'marks in G', sum(len(MARK.findall(l['old'])) for g in gitems for l in g['lines']))
