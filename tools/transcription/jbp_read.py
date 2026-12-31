# jbp_read.py: the marks of doubt and the doubtful Greek of Grotius, De iure belli ac pacis (Amsterdam: Blaeu 1646; JBP46),
# read again on crops of the Naples scan (archive.org bub_gb_9GTcjhD3wRgC, work/scans/pdf/JBP46.pdf, 600 ppi).
# Usage:
#   python3 -I tools/transcription/jbp_read.py batches   items, crops and batches (work/jbp_read/): G, places of Greek for Claude Opus
#        (READ_PROMPT_JBP_GREEK.md): the lines of the 149 glosses whose note says the Greek is corrupt or cut off (provenance/open.json,
#        greek) and every line with a mark of doubt and Greek letters, each widened to the lines of every gloss on it; D, the other
#        lines and margin notes with a mark of doubt ([?], [...], [word?], [Hebrew]), Latin and Hebrew, for Claude Sonnet
#        (READ_PROMPT_JBP_DOUBT.md). Only the scans the edition uses (repeated scans left out).
#   python3 -I tools/transcription/jbp_read.py check   round 2 of D (work/jbp_read/in2): the lines Claude Sonnet changed or could
#        not read, with its reading, for Claude Opus (CHECK_PROMPT_JBP_DOUBT.md).
#   python3 -I tools/transcription/jbp_read.py apply [--write]   the accepted readings (G: Claude Opus; D: as Claude Opus checked
#        them, an unsure line kept) into the page files work/tr/JBP46 and editions/grotius-de-jure-belli-1646/provenance/readings.json;
#        then export_tr.py, jbp46_data.py, the converter, remap_text.py (version 1.5, 2026-12-30).
#   python3 -I tools/transcription/jbp_read.py glosses [--write]   layers/glosses.json after the corrections, from the glosses of 1.4
#        (work/jbp_changes/base/glosses_1.4.json on text_1.4.json) and the G readings; see glosses().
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

def write_check():
    """Round 2 of D (work/jbp_read/in2, out2): every D line with Claude Sonnet's reading (all 111 were changed or not read: read,
    partly or blot), for Claude Opus (CHECK_PROMPT_JBP_DOUBT.md), on the same images."""
    D = json.load(open(W + '/items.json'))['D']
    first = {}
    for f in sorted(glob.glob(W + '/out/d*.json')):
        for r in json.load(open(f))['items']: first[r['id']] = r
    items = [it for it in D if it['id'] in first and (first[it['id']]['text'] != it['old'] or first[it['id']]['status'] != 'read')]
    os.makedirs(W + '/in2', exist_ok=True); os.makedirs(W + '/out2', exist_ok=True)
    PER = 28; B = [items[k:k + PER] for k in range(0, len(items), PER)]
    if len(B) > 1 and len(B[-1]) < 14: last = B.pop(); B[-1] = B[-1] + last
    jobs = []
    for k, part in enumerate(B):
        name = 'k%02d' % (k + 1); txt = []
        for it in part:
            r = first[it['id']]
            txt.append('ITEM %s\nIMAGE: %s' % (it['head'], it['image']))
            for t, v in it['ctx']: txt.append('%s: %s' % (t, json.dumps(v, ensure_ascii=False) if t in ('LINE',) else v))
            if it['zone'] == 'margin': txt.append('NOTE: %s' % json.dumps(it['old'], ensure_ascii=False))
            for g in it['gloss']: txt.append('GLOSS: ' + gtext(g))
            txt.append('FIRST READING: %s' % json.dumps({'text': r['text'], 'status': r['status'], 'remark': r.get('remark', '')}, ensure_ascii=False))
            txt.append('')
        open('%s/in2/%s.txt' % (W, name), 'w').write('\n'.join(txt))
        jobs.append({'agent': len(jobs) + 1, 'model': 'Claude Opus', 'batch': name, 'items': len(part), 'images': len(part),
                     'in': '%s/in2/%s.txt' % (W, name), 'out': '%s/out2/%s.json' % (W, name),
                     'prompt': 'Read %s/tools/transcription/CHECK_PROMPT_JBP_DOUBT.md and follow it. Your batch: read %s/in2/%s.txt and write %s/out2/%s.json.' % (ROOT, W, name, W, name)})
    json.dump(jobs, open(W + '/jobs_doubt_check.json', 'w'), indent=1)
    print('D lines to check', len(items), 'batches', len(jobs), collections.Counter(first[i['id']]['status'] for i in items))

READERS = {'G': 'Claude Opus', 'D': 'Claude Sonnet, checked by Claude Opus'}

def accepted():
    """The readings to apply: [(item id, scan, zone, line or k, old, new, reader, status, remark)]. G: Claude Opus's lines
    (work/jbp_read/out/g*.json) that differ from the page file. D: Claude Sonnet's reading (out/d*.json) as Claude Opus checked it
    (out2/k*.json): "right" and "corrected" give the checked text; "unsure" keeps the line as it is."""
    I = json.load(open(W + '/items.json'))
    out, kept = [], collections.Counter()
    g = {}
    for f in sorted(glob.glob(W + '/out/g*.json')):
        for p in json.load(open(f))['places']: g[p['id']] = p
    for it in I['G']:
        new = {(l['scan'], l['line']): l['text'] for l in g[it['id']]['lines']}
        for l in it['lines']:
            t = new[(l['scan'], l['line'])]
            if t != l['old']: out.append((it['id'], l['scan'], 'body', l['line'], l['old'], t, READERS['G'], '', g[it['id']].get('remark', '')))
            else: kept['G unchanged'] += 1
    d1, d2 = {}, {}
    for f in sorted(glob.glob(W + '/out/d*.json')):
        for r in json.load(open(f))['items']: d1[r['id']] = r
    for f in sorted(glob.glob(W + '/out2/k*.json')):
        for r in json.load(open(f))['items']: d2[r['id']] = r
    for it in I['D']:
        c = d2.get(it['id'])
        if c is None or c['verdict'] not in ('right', 'corrected'): kept['D %s' % (c or {}).get('verdict', 'not checked')] += 1; continue
        if c['text'] == it['old']: kept['D unchanged'] += 1; continue
        ln = it['line'] if it['zone'] == 'body' else it['k']
        out.append((it['id'], it['scan'], it['zone'], ln, it['old'], c['text'], READERS['D'], c.get('status', ''), c.get('remark', '')))
    return out, kept

def apply(write):
    """The accepted readings into the page files (work/tr/JBP46/s*.json: a body line, or the whole text of a margin note, whose old
    text must match exactly) and editions/<ed>/provenance/readings.json."""
    out, kept = accepted(); done = collections.Counter(); skipped = []
    pages = {}
    # the single corrections of fix_jbp46.py, which runs after this: a line it has corrected since counts as applied
    _ns = {}; exec(re.search(r'^FIXES = \[.*?^\]\n', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fix_jbp46.py')).read(), re.S | re.M).group(0), _ns)
    FIX = collections.defaultdict(list)
    for f in _ns['FIXES']:
        if f[1] == 'body': FIX[f[0]].append(f[2:4])
    for iid, s, zone, ln, old, new, reader, st, rem in out:
        p = pages.setdefault(s, json.load(open('%s/s%04d.json' % (TR, s))))
        if zone == 'body':
            L = p['body'].split('\n')
            if L[ln - 1] == new: done['already'] += 1; continue
            if L[ln - 1] != old:
                b = '\n'.join(L[:ln - 1] + [new] + L[ln:])
                for a, c in FIX[s]: b = b.replace(a, c, 1)
                if b == p['body']: done['already, corrected since by fix_jbp46.py'] += 1; continue
            if L[ln - 1] != old: skipped.append((iid, s, ln)); continue
            L[ln - 1] = new; p['body'] = '\n'.join(L)
        else:
            m = p['margin'][ln]
            if m['text'] == new: done['already'] += 1; continue
            if m['text'] != old: skipped.append((iid, s, 'm%d' % ln)); continue
            m['text'] = new
        done[iid[0]] += 1
    assert not skipped, skipped
    assert all(ord(c) <= 0xFFFF for r in out for c in r[5])
    rec = [{'id': iid, 'scan': s, 'zone': zone, ('line' if zone == 'body' else 'note'): ln, 'old': old, 'new': new, 'reader': reader,
            **({'status': st} if st else {}), **({'remark': rem} if rem else {})} for iid, s, zone, ln, old, new, reader, st, rem in out]
    M = re.compile(r'\[[^\]\n]{0,40}\]')
    print('readings', len(out), dict(collections.Counter(r[0][0] for r in out)), 'applied', dict(done), 'kept', dict(kept),
          'marks before', sum(len(M.findall(r[4])) for r in out), 'after', sum(len(M.findall(r[5])) for r in out))
    if write:
        for s, p in pages.items(): json.dump(p, open('%s/s%04d.json' % (TR, s), 'w', encoding='utf-8'), ensure_ascii=False)
        with open(EDD + '/provenance/readings.json', 'w', encoding='utf-8') as f:
            json.dump({'edition': ED, 'description': ('Lines of the page transcription (texts/grotius-de-jure-belli-1646/JBP46.json) read again '
                       'on crops of the Naples scan (TRIAGE J15, 2026-12-30; tools/transcription/jbp_read.py): G, the lines of Greek with a mark of '
                       'doubt or a gloss that called the Greek corrupt, read by Claude Opus; D, the other lines and margin notes with a mark of '
                       'doubt, read by Claude Sonnet and checked by Claude Opus. old: the line before; new: the line after. A margin note is '
                       'given whole (note: its index on the page).'), 'readings': rec}, f, ensure_ascii=False, indent=1)
            f.write('\n')

RUN = re.compile(r'(?:[Ͱ-Ͽἀ-῿][Ͱ-Ͽἀ-῿̀-ͯ’᾽\'·;:,.\s{}]*)+')   # as tools/transcription/jbp_gloss.py runs()

def runs(T):
    out = []
    for u in T['units']:
        for part, t in [('t', u.get('text', ''))] + [('n%d' % k, n['text']) for k, n in enumerate(u.get('notes', []))]:
            for m in RUN.finditer(t):
                s = m.group(); a = m.start() + len(s) - len(s.lstrip()); s = s.strip().rstrip(',:;·.').strip(); b = a + len(s)
                if len(re.findall('[' + GR + ']', s)) < 3: continue
                out.append({'unit': u['id'], 'part': part, 'at': [a, b], 'text': s})
    return out

def gnorm(s):
    """Greek letters only, accents and breathings off, final sigma as sigma."""
    s = unicodedata.normalize('NFD', s.lower())
    return ''.join(c for c in s if 'α' <= c <= 'ω' or c == 'ς').replace('ς', 'σ')

# Greek that the D lines first read (J15): four runs with no gloss, glossed by the builder (Claude Opus) instead of a Claude Sonnet batch
SELF_GLOSS = {
    'προφυλακὴν': {'translation': 'safeguard, fence (Grotius: "præmunimentum")'},
    'γάμου': {'translation': 'of marriage'},
    'εὕρετρον': {'translation': "a finder's reward (Grotius: \"præmium inventionis\")"},
    'εὐχερέστερόν γε ἄνθρωπος τὰς περὶ ἄλλα συνηθείας, κἂν δυσαποσπάστως αὐτῶν ἔχῃ, καταλείψαι ἂν, ἢ τὰς περὶ τὰ δόγματα':
        {'translation': 'A man would more easily give up his habits in other things, even if he holds to them in a way hard to tear away, '
                        'than those concerning doctrines.', 'source': 'Origen'},
}

def base_glosses(T):
    """The glosses of version 1.4 (work/jbp_changes/base/glosses_1.4.json, on text_1.4.json), their ranges moved to the text as it is
    now through a character diff of each part, as remap_text.py moves them: so that a second run starts from the same glosses."""
    B = os.path.join(WORK, 'jbp_changes', 'base')
    O = {u['id']: u for u in json.load(open(B + '/text_1.4.json'))['units']}; N = {u['id']: u for u in T['units']}
    def txt(X, u, p): return X[u]['text'] if p == 't' else X[u]['notes'][int(p[1:])]['text']
    maps = {}
    def mv(u, p, x, end):
        if (u, p) not in maps:
            a, b = txt(O, u, p), txt(N, u, p)
            maps[(u, p)] = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if a != b else [('equal', 0, len(a), 0, len(a))]
        ops = maps[(u, p)]
        for tag, i1, i2, j1, j2 in ops:
            if tag == 'equal' and ((i1 < x <= i2) if end else (i1 <= x < i2)): return j1 + x - i1
        for tag, i1, i2, j1, j2 in ops:
            if tag == 'equal' and i1 <= x <= i2: return j1 + x - i1
            if i1 <= x <= i2 and tag != 'equal': return j2 if end else j1
        raise ValueError((u, p, x))
    out = []
    for o in json.load(open(B + '/glosses_1.4.json'))['items']:
        o = dict(o); o['at'] = [[p, mv(o['unit'], p, a, False), mv(o['unit'], p, b, True)] for p, a, b in o['at']]; out.append(o)
    return out

def glosses(write):
    """layers/glosses.json after the corrections. The Greek runs of the new text (as jbp_gloss.py runs()); a run in the unit of a G
    place (any unit for a place that had no gloss) whose Greek is that of a passage Claude Opus glossed there (letters, accents aside,
    85% alike or more) takes that gloss; another run keeps the gloss whose range (moved by remap_text.py) it overlaps, if their Greek is
    60% alike or more, else the gloss of the same Greek in the unit (or the only one in the book): its text is read from the new range.
    A passage of a G place may stand as several runs (a mark of doubt splits a run): the gloss then spans them; passages glossed
    apart that stand as one run share it, their English joined; a run that holds most of a passage takes its gloss. A passage that
    is only part of a longer run leaves the run its old gloss.
    A run with none takes SELF_GLOSS, else is listed (to be glossed by Claude Sonnet, GLOSS_PROMPT_JBP.md). Ids renumbered as jbp_gloss.py numbers them."""
    T = json.load(open(EDD + '/text.json')); U = {u['id']: u for u in T['units']}
    L = json.load(open(os.path.join(WORK, 'jbp_changes', 'base', 'glosses_1.4.json'))); old = base_glosses(T)   # the layer of 1.4: its description and glosses
    I = json.load(open(W + '/items.json'))['G']
    g = {}
    for f in sorted(glob.glob(W + '/out/g*.json')):
        for p in json.load(open(f))['places']: g[p['id']] = p
    new = []
    for it in I:
        us = {o['unit'] for o in it['glosses']}   # the units of the place's glosses (none known for a place without one)
        for x in g[it['id']]['glosses']:
            if gnorm(x['greek']): new.append(dict(x, place=it['id'], units=us, n=gnorm(x['greek'])))
    byold = collections.defaultdict(list)
    for o in old: byold[(o['unit'], o['at'][0][0])].append(o)
    R = runs(T); items = []; st = collections.Counter(); none = []; used = set(); taken = set()
    seq = collections.defaultdict(list)   # the runs of each part in order
    for k, r in enumerate(R): seq[(r['unit'], r['part'])].append(k)
    def ptext(r): u = U[r['unit']]; return u['text'] if r['part'] == 't' else u['notes'][int(r['part'][1:])]['text']
    def spans(units):
        """Stretches of 1-6 runs of a part with no Latin letter between them (a mark of doubt splits a run): (run indices, letters)."""
        for key, ks in seq.items():
            if units and key[0] not in units: continue
            for i in range(len(ks)):
                n = ''
                for j in range(i, min(i + 6, len(ks))):
                    if j > i and re.search(r'[A-Za-zſæœ]', ptext(R[ks[j]])[R[ks[j - 1]]['at'][1]:R[ks[j]]['at'][0]]): break
                    n += gnorm(R[ks[j]]['text']); yield ks[i:j + 1], n
    def score(a, b):
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        return sm.ratio() if sm.quick_ratio() >= 0.85 else 0
    def put(ks, xs):
        r0, r1 = R[ks[0]], R[ks[-1]]; t = ptext(r0)
        it = {'unit': r0['unit'], 'at': [[r0['part'], r0['at'][0], r1['at'][1]]], 'lang': 'grc', 'text': t[r0['at'][0]:r1['at'][1]],
              'translation': ' '.join(x['translation'].strip() for x in xs)}
        src = '; '.join(dict.fromkeys(x['source'].strip() for x in xs if (x.get('source') or '').strip()))
        note = ' '.join(x['note'].strip() for x in xs if (x.get('note') or '').strip())
        if src: it['source'] = src
        if note: it['note'] = note
        items.append(it); taken.update(ks)
    # 1. each passage Claude Opus glossed: the stretch of runs whose Greek it is
    cand = []
    for k, x in enumerate(new):
        for ks, n in spans(x['units']):
            v = score(n, x['n'])
            if v >= 0.85: cand.append((v, k, tuple(ks)))
    for v, k, ks in sorted(cand, key=lambda c: (-c[0], c[1])):
        if k in used or taken & set(ks): continue
        used.add(k); put(list(ks), [new[k]]); st['from the G readings'] += 1
    # 2. passages glossed apart (in one place or in places that follow each other) that stand as one run: two to four glosses, in
    #    order, on one stretch
    cand = []
    for i in range(len(new)):
        for j in range(i + 2, min(i + 5, len(new) + 1)):
            grp = list(range(i, j))
            if used & set(grp): continue
            us = set().union(*[new[k]['units'] for k in grp]) if all(new[k]['units'] for k in grp) else set()
            n = ''.join(new[k]['n'] for k in grp)
            for ks, m in spans(us):
                if taken & set(ks): continue
                v = score(m, n)
                if v >= 0.85: cand.append((v, tuple(grp), tuple(ks)))
    for v, grp, ks in sorted(cand, key=lambda c: -c[0]):
        if used & set(grp) or taken & set(ks): continue
        used.update(grp); put(list(ks), [new[k] for k in grp]); st['from the G readings, joined'] += 1
    # 2b. a run that holds most of a passage but not all of it (the rest cut off by a mark of doubt or a hyphen): the passage's gloss
    for k, x in enumerate(new):
        if k in used: continue
        best = None
        for key, ks in seq.items():
            if x['units'] and key[0] not in x['units']: continue
            for q in ks:
                if q in taken: continue
                rn = gnorm(R[q]['text'])
                if len(rn) < 6 or len(rn) < 0.6 * len(x['n']) or len(rn) > len(x['n']): continue
                m = sum(b.size for b in difflib.SequenceMatcher(None, rn, x['n'], autojunk=False).get_matching_blocks())
                if m >= 0.9 * len(rn) and (best is None or m > best[0]): best = (m, q)
        if best: used.add(k); put([best[1]], [x]); st['from the G readings, run shorter'] += 1
    # 2c. a passage still not placed: where its Greek stands as printed once in its units, on no run (a word broken by marks of
    #     doubt, too short for a run), it is glossed there; where it opens or closes a run whose rest is an old gloss's Greek
    #     (I.5.2: two sentences now one run), the run is split between the two glosses
    def gl(x): return {q: x[q].strip() for q in ('translation', 'source', 'note') if (x.get(q) or '').strip()}
    for k, x in enumerate(new):
        if k in used: continue
        g = x['greek'].strip().rstrip(',:;·.').strip()
        hits = [(uid, part, m.start()) for uid in (x['units'] or U) for part, t in
                [('t', U[uid].get('text', ''))] + [('n%d' % j, n['text']) for j, n in enumerate(U[uid].get('notes', []))]
                for m in re.finditer(re.escape(g), t)]
        if len(hits) != 1: continue
        uid, part, a = hits[0]; b = a + len(g)
        on = [q for q in seq.get((uid, part), []) if R[q]['at'][0] < b and a < R[q]['at'][1]]
        t = ptext(R[on[0]]) if on else (U[uid]['text'] if part == 't' else U[uid]['notes'][int(part[1:])]['text'])
        if not on:
            items.append(dict({'unit': uid, 'at': [[part, a, b]], 'lang': 'grc', 'text': g}, **gl(x))); used.add(k); st['from the G readings, no run'] += 1
            continue
        if len(on) != 1 or on[0] in taken: continue
        r = R[on[0]]; ra, rb = r['at']
        if a == ra and b < rb: rest = (b, rb)
        elif b == rb and a > ra: rest = (ra, a)
        else: continue
        m0 = re.search(r'\S.*\S', t[rest[0]:rest[1]].strip(' .,:;·'))
        if not m0: continue
        rs = t.find(m0.group(), rest[0]); re_ = rs + len(m0.group())
        o = [o for o in byold[(uid, part)] if difflib.SequenceMatcher(None, gnorm(m0.group()), gnorm(o['text']), autojunk=False).ratio() >= 0.85]
        if len(o) != 1: continue
        items.append(dict({'unit': uid, 'at': [[part, a, b]], 'lang': 'grc', 'text': g}, **gl(x)))
        items.append(dict({'unit': uid, 'at': [[part, rs, re_]], 'lang': 'grc', 'text': t[rs:re_]}, **gl(o[0])))
        used.add(k); taken.add(on[0]); st['from the G readings, run split'] += 1
    # 3. the other runs keep their gloss
    for k, r in enumerate(R):
        if k in taken: continue
        rn = gnorm(r['text'])
        it = {'unit': r['unit'], 'at': [[r['part'], r['at'][0], r['at'][1]]], 'lang': 'grc', 'text': r['text']}
        ov = [o for o in byold[(r['unit'], r['part'])] if o['at'][0][1] < r['at'][1] and r['at'][0] < o['at'][0][2]
              and difflib.SequenceMatcher(None, rn, gnorm(o['text']), autojunk=False).ratio() >= 0.6]
        if not ov:   # a note that moved (I.1.16: its first annotation, whose lemma is now read, went to I.1.9): the same Greek
            ov = [o for o in old if o['unit'] == r['unit'] and gnorm(o['text']) == rn] or \
                 [o for o in old if gnorm(o['text']) == rn and sum(gnorm(q['text']) == rn for q in old) == 1]
            if ov: st['kept, found by its Greek'] += 1
        if not ov and r['text'] in SELF_GLOSS:
            it.update(SELF_GLOSS[r['text']]); items.append(it); st['glossed by the builder'] += 1; continue
        if not ov: none.append(r); st['no gloss'] += 1; continue
        o = max(ov, key=lambda o: min(o['at'][0][2], r['at'][1]) - max(o['at'][0][1], r['at'][0]) if o['at'][0][0] == r['part'] else 0)
        for q in ('translation', 'source', 'note'):
            if o.get(q): it[q] = o[q]
        st['kept' if o['text'] == r['text'] else 'kept, text re-read'] += 1
        items.append(it)
    order = {u['id']: i for i, u in enumerate(T['units'])}
    items.sort(key=lambda g: (order[g['unit']], g['at'][0][0] != 't', g['at'][0][0], g['at'][0][1]))
    items = [dict({'id': 'g%d' % (i + 1)}, **{k: v for k, v in x.items() if k != 'by'}) for i, x in enumerate(items)]
    unplaced = [x for k, x in enumerate(new) if k not in used]
    print('runs', len(R), dict(st), 'glosses', len(items), 'before', len(old), '| G glosses not placed', len(unplaced))
    for x in unplaced[:40]: print('  not placed', x['place'], repr(x['greek'][:70]))
    for r in none: print('  no gloss', r['unit'], r['part'], repr(r['text'][:70]))
    if write:
        L['date'] = '2026-12-30'
        L['description'] = L['description'].replace('Found by script; translated by Claude Sonnet; not checked by hand.',
            'Found by script; translated by Claude Sonnet; not checked by hand. The Greek of 201 places in doubt (TRIAGE J15) was read again on '
            'the page images by Claude Opus, who glossed it anew; four passages of Greek first read in lines with a mark of doubt were '
            'glossed by Claude Opus too (2026-12-30; tools/transcription/jbp_read.py glosses).')
        L['items'] = items
        with open(EDD + '/layers/glosses.json', 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':'))
    return none

if __name__ == '__main__':
    PAGES.update(load_pages())
    if sys.argv[1] == 'check': write_check(); sys.exit()
    if sys.argv[1] == 'apply': apply('--write' in sys.argv); sys.exit()
    if sys.argv[1] == 'glosses': glosses('--write' in sys.argv); sys.exit()
    if sys.argv[1] == 'batches':
        T, GI, items, gitems = batches(); write_batches(items, gitems)
        print('D lines', len(items), 'marks', sum(len(MARK.findall(i['old'])) for i in items), '| G places', len(gitems), 'glosses',
              sum(len(g['glosses']) for g in gitems), 'lines', sum(len(g['lines']) for g in gitems), 'images', sum(len(g['images']) for g in gitems),
              'marks in G', sum(len(MARK.findall(l['old'])) for g in gitems for l in g['lines']))
