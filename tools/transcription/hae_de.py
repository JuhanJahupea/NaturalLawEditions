# hae_de.py: the German of An haeresis sit crimen? (thomasius-an-haeresis-1697): "Ob Ketzerey ein straffbares Verbrechen sey?",
# no. III of Thomasius, Auserlesene und in Deutsch noch nie gedruckte Schriften (Halle 1705), pp. 211-307, in the Munich copy
# (BSB), archive.org 11129540bsb. Siglum HAE05. Scan = archive.org page image n + 1 (page/n<scan - 1>.jpg).
#  Scans 214 (the section title) to 311 (p. 307): the dialogue pp. 211-294 (scans 215-298), the "Inhalt dieses Tractats"
#  pp. 294-300 (scans 298-304), the praeses's "Erinnerung" to the respondent pp. 301-307 (scans 305-311).
# Steps, in this order (run from the repository root; it reads downloaded files, so run with python3 -I):
#   crops     page crops of the printed area for the readers (work/scans/img/HAE05/)
#   jobs      batches and the jobs file of the first reading (Claude Sonnet, TRANSCRIBE_PROMPT_HAE05.md) -> work/tr/HAE05/
#   longs     long s restored on scans 234-253, where the reader wrote round s
#   compare   the reading against the item's OCR, word by word (work/hae_de/compare.json)
#   check     pages and places for the second reading (Claude Opus, CHECK_PROMPT_HAE05.md) -> work/tr/HAE05_check/
#   apply     the second reading applied to the page files
#   qc        checks of the page files (work/hae_de/qc.json)
#   export    texts/thomasius-ketzerey-1705/HAE05.json and its README
#   layer     editions/thomasius-an-haeresis-1697/layers/german.json (work/hae_de/layer_report.json)
#   manifest  the edition's version and the layer's entry in edition.json
# Inputs: work/hae_de/bsb_img/n<i>.jpg (archive.org page/n<i>.jpg of 11129540bsb, full size) and
#   work/hae_de/bsb_djvu/11129540bsb_djvu.xml (the item's OCR, tesseract deu+Fraktur): the word boxes give the printed area.
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
VOL = 'HAE05'; IA = '11129540bsb'
FIRST, LAST = 214, 311
SCANS = list(range(FIRST, LAST + 1))
IMG = os.path.join(WORK, 'hae_de', 'bsb_img')
OCR = os.path.join(WORK, 'hae_de', 'bsb_djvu', IA + '_djvu.xml')
CROPS = os.path.join(WORK, 'scans', 'img', VOL)
TR = os.path.join(WORK, 'tr', VOL)
BATCH = os.path.join(WORK, 'hae_de', 'readers')
JOBS = os.path.join(WORK, 'open_problems', 'readers')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'TRANSCRIBE_PROMPT_HAE05.md')

def printed(scan):
    """The printed page of a scan: none on the section title (214); p. 211 on scan 215, and so on."""
    return '' if scan == FIRST else str(scan - 4)

def ocr_pages():
    """OCR objects in order: object i is page/n<i>.jpg. Returns {i: [(left, top, right, bottom, word)]}."""
    X = open(OCR, encoding='utf-8').read()
    out = {}
    for i, o in enumerate(X.split('<OBJECT ')[1:]):
        ws = []
        for c, w in re.findall(r'<WORD coords="([^"]*)"[^>]*>([^<]*)</WORD>', o):
            l, b, r, t = [int(v) for v in c.split(',')[:4]]
            ws.append((l, t, r, b, w))
        out[i] = ws
    return out

def area(ws, W, H):
    """The printed area: the box of the OCR words that look like text, away from the edges of the image."""
    keep = []
    for l, t, r, b, w in ws:
        letters = sum(ch.isalnum() for ch in w)
        if letters < 2 or not (8 <= b - t <= 120): continue
        if l < 0.03 * W or r > 0.985 * W or t < 0.01 * H or b > 0.985 * H: continue
        keep.append((l, t, r, b))
    if len(keep) < 5: return (0, 0, W, H)
    L = sorted(k[0] for k in keep); T = sorted(k[1] for k in keep); R = sorted(k[2] for k in keep); B = sorted(k[3] for k in keep)
    return (L[1], T[0], R[-2], B[-1])

def crops():
    from PIL import Image
    os.makedirs(CROPS, exist_ok=True)
    O = ocr_pages(); rep = []
    # where the OCR misses lines (pages it reads badly), the box of the pages of the same side (median of the others)
    MED = {0: (93, 13, 1121, 1774), 1: (50, 20, 1062, 1782)}
    for s in SCANS:
        im = Image.open(os.path.join(IMG, 'n%d.jpg' % (s - 1))); W, H = im.size
        l, t, r, b = area(O[s - 1], W, H); m = MED[s % 2]
        l, t, r, b = min(l, m[0]), min(t, m[1]), max(r, m[2]), max(b, m[3])
        pad = 40
        box = (max(0, l - pad), max(0, t - pad - 20), min(W, r + pad), min(H, b + pad + 10))
        if s == FIRST: box = (0, 0, W, H)
        c = im.crop(box)
        c.save(os.path.join(CROPS, 'p%04d.jpg' % s), quality=90)
        rep.append((s, box, c.size))
    for x in rep: print(*x)

def jobs():
    os.makedirs(os.path.join(BATCH, 'in'), exist_ok=True); os.makedirs(TR, exist_ok=True); os.makedirs(JOBS, exist_ok=True)
    # five agents of 19 or 20 pages
    cuts = [214, 234, 254, 274, 293, 312]
    J = []
    for k, (a, b) in enumerate(zip(cuts, cuts[1:]), 1):
        pages = [{'scan': s, 'printed': printed(s), 'image': os.path.join(CROPS, 'p%04d.jpg' % s), 'out': os.path.join(TR, 's%04d.json' % s)}
                 for s in range(a, b)]
        f = os.path.join(BATCH, 'in', 't%02d.json' % k)
        json.dump({'vol': VOL, 'batch': 't%02d' % k, 'pages': pages}, open(f, 'w'), ensure_ascii=False, indent=1)
        J.append({'task': 'HAE05-T%02d' % k, 'model': 'Claude Sonnet',
                  'prompt': 'Read %s and follow it. Input %s, output the page files named there (%s/s%04d.json to s%04d.json).'
                            % (PROMPT, f, TR, a, b - 1)})
    out = os.path.join(JOBS, 'hae05_round1.json')
    json.dump(J, open(out, 'w'), ensure_ascii=False, indent=1)
    print(out, len(J), 'agents', [len(range(a, b)) for a, b in zip(cuts, cuts[1:])])

# ---------- after the first reading: QC and the comparison with the BSB OCR ----------
def pages():
    """The page files of the readers (work/tr/HAE05/s<scan>.json), or texts/thomasius-ketzerey-1705/HAE05.json once exported."""
    import glob
    f = os.path.join(ROOT, 'texts', 'thomasius-ketzerey-1705', VOL + '.json')
    if os.path.exists(f): return {p['scan']: p for p in json.load(open(f))['pages']}
    return {json.load(open(x))['scan']: json.load(open(x)) for x in sorted(glob.glob(os.path.join(TR, 's*.json')))}

def norm(w):
    """A word for the comparison: long s as s, J as I (one letter in Fraktur), umlauts with a small e as two dots, no marks, no case."""
    w = w.replace('ſ', 's').replace('ꝛc', 'rc').lower().replace('j', 'i')
    w = re.sub(r'[aou]\u0364', lambda m: {'a': 'ä', 'o': 'ö', 'u': 'ü'}[m.group(0)[0]], w)
    return re.sub(r'[^\wäöüß]', '', w)

def words_tr(p):
    """The reader's words in order (body without markers, then the notes), line-end hyphens joined."""
    body = '\n'.join(l for l in p.get('body', '').split('\n') if not l.strip().startswith('<<'))
    t = body + '\n\n' + '\n\n'.join(n.get('text', '') for n in p.get('notes', []))
    t = re.sub(r'</?i>', '', t)
    t = re.sub(r'[-=⸗][ \t]*\n(?!\n)[ \t]*', '', t)
    return [w for w in (norm(x) for x in re.split(r'[\s/]+', t)) if w]

def words_ocr(ws):
    """The OCR's words in order, line-end hyphens joined (OCR lines from the djvu XML)."""
    out = []
    for w in ws: out.append(w[4])
    t = ' '.join(out)
    t = re.sub(r'(\w)[⸗=-]\s+(?=[a-zäöüſß])', r'\1', t)
    return [w for w in (norm(x) for x in re.split(r'[\s/]+', t)) if w]

def lev(a, b):
    if a == b: return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1): cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]

def vocab():
    """Word counts of the reading of all pages and of MIT05 (the same volume, read twice), for telling a known word from an odd one."""
    import collections
    V = collections.Counter()
    for p in pages().values(): V.update(words_tr(p))
    for p in json.load(open(os.path.join(ROOT, 'texts', 'thomasius-mitteldingen-1705', 'MIT05.json')))['pages']: V.update(words_tr(p))
    return V

def compare():
    """Per page: the reader's words confirmed by the OCR (the same word at the same place) and the doubts: places where the OCR
    has a known word one or two letters from the reader's rarer one, or where the reader's word is odd (known nowhere else) and
    the OCR does not have it. Pages where the OCR reads less than 60% of the words give no check. Writes work/hae_de/compare.json."""
    import difflib, statistics
    P = pages(); O = ocr_pages(); V = vocab(); rep = {}
    deum = lambda a, b: re.sub('[äöü]', lambda m: 'aou'['äöü'.index(m.group(0))], a) == re.sub('[äöü]', lambda m: 'aou'['äöü'.index(m.group(0))], b)
    for s in SCANS:
        A = words_tr(P[s]); B = words_ocr(O[s - 1])
        sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
        same = 0; doubts = []; odd_ok = []
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == 'equal':
                same += i2 - i1
                odd_ok += [A[k] for k in range(i1, i2) if V[A[k]] <= 1 and len(A[k]) > 2]
                continue
            for k in range(i1, i2):
                a = A[k]; cands = B[j1:j2] if op == 'replace' else []
                best = min(cands, key=lambda b: lev(a, b)) if cands else ''
                d = lev(a, best) if best else 99
                if best and (deum(a, best) or a.replace('f', 's') == best.replace('f', 's')): continue   # umlaut or f/s: the OCR is weak there
                if 0 < d <= 2 and V[best] >= 3 and V[best] > V[a]: doubts.append([a, best, 'ocr known'])
                elif V[a] <= 1 and len(a) > 2: doubts.append([a, best, 'odd'])
        rep[s] = {'words': len(A), 'confirmed': same, 'share': round(same / max(1, len(A)), 3), 'doubts': doubts, 'odd confirmed': odd_ok,
                  'score': round(len(doubts) / max(1, len(A)) * 100 + (100 if same / max(1, len(A)) < 0.6 else 0), 2)}
    json.dump(rep, open(os.path.join(WORK, 'hae_de', 'compare.json'), 'w'), ensure_ascii=False, indent=1)
    sh = [r['share'] for r in rep.values()]
    print('words', sum(r['words'] for r in rep.values()), 'confirmed', sum(r['confirmed'] for r in rep.values()),
          'share median %.2f min %.2f' % (statistics.median(sh), min(sh)), 'doubts', sum(len(r['doubts']) for r in rep.values()),
          'odd words confirmed by the OCR', sum(len(r['odd confirmed']) for r in rep.values()))
    for s, r in sorted(rep.items(), key=lambda kv: -kv[1]['score']):
        print(s, r['words'], r['share'], r['score'], len(r['doubts']), r['doubts'][:10])

# ---------- the Claude Opus check: about 30 whole pages and some places on line crops ----------
CHECK = os.path.join(WORK, 'hae_de', 'check')
CHECK_PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'CHECK_PROMPT_HAE05.md')
# places on pages that are not checked whole (from the comparison): a misprint the reader reports that the OCR does not have,
# or a near miss where the OCR has a common word. (scan, the word as normalized by norm(), what to look at)
PLACES = [(242, 'lauteis', 'misprint reported'), (254, 'ausleguug', 'misprint reported'), (260, 'sreitfrage', 'misprint reported'),
          (262, 'ketzeryen', 'misprint reported'), (263, 'quise', 'reported as printed run together'), (265, 'ἁμαρτεία', 'Greek, reported as printed'),
          (240, 'mehres', 'OCR not usable here'), (248, 'ihren', 'OCR: ihre'), (256, 'mir', 'OCR: mit'), (276, 'theologos', 'OCR: Theologen'),
          (278, 'aller', 'OCR: alle'), (279, 'zum', 'OCR: im'), (282, 'sich', 'OCR: sie'), (296, 'parti', 'OCR: Part'), (302, 'seyn', 'OCR: den'),
          (274, 'mich', 'OCR: nicht'), (223, 'sich', 'OCR: ich'), (222, 'oder', 'OCR: der'), (243, 'ein', 'OCR: in'), (243, 'im', 'OCR: in'),
          (217, 'wie', 'OCR: ein'),
          (290, 'anch', 'misprint reported'), (309, 'sulcitabulo', 'reading reported uncertain'), (244, 'entweber', 'misprint reported')]
# The catchwords that differ from the next page (234 "ſpre-" before "der ſprecher", 251 "noch" before "doch") were seen on the crops: the print has them.

def words_ocr_boxes(ws):
    """The OCR's words with their boxes, as words_ocr joins them (a word hyphenated at a line end keeps the box of its first part)."""
    out = []; hold = None
    for l, t, r, b, w in ws:
        if hold is not None:
            hw, hb = hold; hold = None
            if re.match(r'[a-zäöüſß]', w): w = hw + w; box = hb
            else: out += [(x, hb) for x in [norm(hw)] if x]; box = (l, t, r, b)
        else: box = (l, t, r, b)
        if re.search(r'\w[⸗=-]$', w): hold = (w[:-1], box); continue
        for x in re.split(r'[\s/]+', w):
            x = norm(x)
            if x: out.append((x, box))
    if hold: out += [(x, hold[1]) for x in [norm(hold[0])] if x]
    return out

def locate(scan, word, O, P):
    """The OCR box nearest the reader's word (its occurrence that the OCR does not confirm), through the word alignment."""
    import difflib
    A = words_tr(P[scan]); WB = words_ocr_boxes(O[scan - 1]); B = [w for w, _ in WB]
    sm = difflib.SequenceMatcher(None, A, B, autojunk=False); ops = sm.get_opcodes()
    occ = [k for k, a in enumerate(A) if a == word]
    assert occ, (scan, word)
    def op_of(k): return next(o for o in ops if o[1] <= k < o[2] or (o[1] == o[2] == k))
    pick = next((k for k in occ if op_of(k)[0] != 'equal'), occ[0])
    op, i1, i2, j1, j2 = op_of(pick)
    j = j1 + (pick - i1) * max(0, (j2 - j1 - 1)) // max(1, (i2 - i1 - 1)) if op != 'equal' else j1 + pick - i1
    if j >= len(B) or j2 == j1: j = min(len(B) - 1, j1)
    return WB[j][1], pick

def tr_lines(p):
    """The reader's lines (body without markers, then the notes) and, for each word of words_tr(p), the line it starts on."""
    body = [l for l in p.get('body', '').split('\n') if not l.strip().startswith('<<')]
    blocks = [body] + [n.get('text', '').split('\n') for n in p.get('notes', [])]
    lines, idx = [], []
    for bl in blocks:
        carry = False
        for ln in bl:
            n0 = len(lines); lines.append(ln)
            t = re.sub(r'</?i>', '', ln)
            ws = [w for w in (norm(x) for x in re.split(r'[\s/]+', t)) if w]
            if carry and ws: ws = ws[1:]   # the end of a word hyphenated on the line before
            idx += [n0] * len(ws)
            carry = bool(re.search(r'[-=⸗]\s*$', t))
    return lines, idx

def check():
    import random
    from PIL import Image
    C = {int(k): v for k, v in json.load(open(os.path.join(WORK, 'hae_de', 'compare.json'))).items()}
    claims = {s for s, w, why in PLACES if why.startswith('misprint')}
    A = sorted(s for s, r in C.items() if r['share'] < 0.6)
    def score(s, r):
        k = sum(1 for d in r['doubts'] if d[2] == 'ocr known' and len(d[0]) >= 4)
        return k * 2 + len(r['doubts']) / max(1, r['words']) * 100
    B = [s for _, s in sorted(((score(s, r), s) for s, r in C.items() if s not in A), reverse=True)[:10]]
    rest = sorted(s for s in C if s not in A and s not in B)
    random.seed(1705); S = sorted(random.sample(rest, 8))
    # and two more pages of scans 234-253, where long s was restored by longs()
    L2 = sorted(random.sample([s for s in LONGS if s not in A + B + S], 2)); S = sorted(S + L2)
    pg = sorted(A + B + S)
    P = pages(); O = ocr_pages()
    os.makedirs(os.path.join(CHECK, 'places'), exist_ok=True); os.makedirs(os.path.join(CHECK, 'in'), exist_ok=True)
    os.makedirs(os.path.join(WORK, 'tr', VOL + '_check'), exist_ok=True)
    places = []
    for n, (s, w, why) in enumerate(PLACES, 1):
        if s in pg: continue   # the page is checked whole
        (l, t, r, b), k = locate(s, w, O, P)
        im = Image.open(os.path.join(IMG, 'n%d.jpg' % (s - 1))); W, H = im.size
        # the reader's line that holds the word (the occurrence located), and its neighbours
        lines, idx = tr_lines(P[s])
        i = idx[k] if k < len(idx) else 0
        # where the OCR box is far from the place of that line on the page (the body lines spread over the printed area), the line's place
        x0, y0, x1, y1 = area(O[s - 1], W, H); m = {0: (93, 13, 1121, 1774), 1: (50, 20, 1062, 1782)}[s % 2]
        y0, y1 = min(y0, m[1]), max(y1, m[3]); nb = len([x for x in P[s]['body'].split('\n') if not x.startswith('<<')])
        h = 55; ey = y0 + 60 + (min(i, nb - 1) + 0.5) * (y1 - y0 - 60) / max(1, nb + len(P[s].get('notes', [])) * 0.6)
        # the OCR box is trusted where its line shares a word with the reader's line, else the line's place
        cy = (t + b) / 2; mine = {norm(x) for x in re.split(r'[\s/]+', re.sub(r'</?i>', '', lines[i]))} - {w, ''}
        theirs = {norm(x[4]) for x in O[s - 1] if abs((x[1] + x[3]) / 2 - cy) < h / 2}
        if not (mine & theirs) and abs(cy - ey) > 2 * h: t, b = int(ey - h / 2), int(ey + h / 2)
        box = (max(0, 40), max(0, t - int(2.2 * h)), min(W, W - 20), min(H, b + int(2.2 * h)))
        f = os.path.join(CHECK, 'places', 'q%02d.jpg' % n); im.crop(box).save(f, quality=92)
        orig = next((x for x in re.split(r'[\s/]+', re.sub(r'</?i>', '', lines[i])) if norm(x) == w), w)
        orig = re.sub(r'^[^\w]+|[^\w]+$', '', orig) or orig
        places.append({'id': 'q%02d' % n, 'scan': s, 'image': f, 'word': orig, 'why': why,
                       'lines': lines[max(0, i - 1): i + 2], 'line': lines[i]})
    # three agents: ten pages and about seven places each
    J = []; nb = 3
    for k in range(1, nb + 1):
        part = pg[(k - 1) * len(pg) // nb: k * len(pg) // nb]
        pl = places[k - 1::nb]
        out = os.path.join(WORK, 'tr', VOL + '_check', 'c%02d.json' % k)
        bf = os.path.join(CHECK, 'in', 'c%02d.json' % k)
        json.dump({'vol': VOL, 'batch': 'c%02d' % k, 'out': out,
                   'pages': [{'scan': s, 'image': os.path.join(CROPS, 'p%04d.jpg' % s), 'file': os.path.join(TR, 's%04d.json' % s)} for s in part],
                   'places': [{k2: q[k2] for k2 in ('id', 'scan', 'image', 'lines', 'word')} for q in pl]},
                  open(bf, 'w'), ensure_ascii=False, indent=1)
        J.append({'task': 'HAE05-C%02d' % k, 'model': 'Claude Opus',
                  'prompt': 'Read %s and follow it. Input %s, output %s.' % (CHECK_PROMPT, bf, out)})
        print(bf, len(part), 'pages', len(pl), 'places')
    json.dump({'no OCR check': A, 'most doubts': B, 'sample': S, 'long s sample': L2, 'places': places}, open(os.path.join(CHECK, 'selection.json'), 'w'), ensure_ascii=False, indent=1)
    jf = os.path.join(JOBS, 'hae05_round2.json'); json.dump(J, open(jf, 'w'), ensure_ascii=False, indent=1)
    print(jf, 'A', A, 'B', B, 'S', S)

def qc():
    """Checks of the page files: every scan has a file; printed pages in sequence; the markers in order; § numbers in sequence;
    catchwords against the next page; footnote calls and notes on each page; marks of doubt. Writes work/hae_de/qc.json."""
    P = pages(); out = {'missing': [s for s in SCANS if s not in P], 'pages': [], 'markers': [], 'catch': [], 'calls': [], 'doubts': []}
    seq = []
    for s in SCANS:
        p = P.get(s)
        if not p: continue
        if (p.get('page') or '') != printed(s): out['pages'].append([s, p.get('page'), printed(s)])
        body = p.get('body', '')
        for m in re.finditer(r'<<([A-ZÄÖÜ§]+)(?: (\d+))?>>', body): seq.append((s, m.group(1), m.group(2)))
        nxt = P.get(s + 1)
        if p.get('catch') and nxt:
            first = next((l for l in nxt.get('body', '').split('\n') if l.strip() and not l.startswith('<<')), '')
            c = norm(p['catch'].rstrip('-')); f = norm(first.split(' ')[0].rstrip('-')) if first else ''
            if not (f.startswith(c) or c.startswith(f)): out['catch'].append([s, p['catch'], first[:30]])
        calls = re.findall(r'\(([a-z])\)', re.sub(r'<[^>]+>', '', body))
        marks = [re.sub(r'[()]', '', n.get('mark', '')) for n in p.get('notes', []) if n.get('mark') != '+']
        if sorted(calls) != sorted(marks): out['calls'].append([s, calls, marks])
        for m in re.finditer(r'\[[^\]]*\?\]|\[\.\.\.\]', body + ' '.join(n.get('text', '') for n in p.get('notes', []))):
            out['doubts'].append([s, m.group(0)])
    nums = [int(n) for s, k, n in seq if k == '§']
    out['markers'] = [' '.join(k + (' ' + n if n else '') for s, k, n in seq if k != 'P'), 'P: %d' % sum(1 for x in seq if x[1] == 'P')]
    out['sections in sequence'] = nums == list(range(1, len(nums) + 1))
    json.dump(out, open(os.path.join(WORK, 'hae_de', 'qc.json'), 'w'), ensure_ascii=False, indent=1)
    for k, v in out.items(): print(k, v)

# ---------- long s on scans 234-253 ----------
# The second reader of round 1 (scans 234-253) wrote round s for long s throughout. The print sets long s at the start and in the
# middle of words, round s at the end of a word or of a part of a compound. longs() restores long s on those pages: a word takes the
# form most often found for it on the other 78 pages and in MIT05 (the same volume); a word known nowhere takes long s for every s
# but a final one, one that ends the prefix aus-, and one that ends a first part of a compound found as a word. Each page records the words changed and the words guessed.
LONGS = range(234, 254)

def longs(write=True):
    import collections, glob
    W = re.compile(r'([A-Za-zÄÖÜäöüßſ\u0364]+)')
    V = collections.defaultdict(collections.Counter); K = collections.Counter()
    def feed(t):
        t = re.sub(r'([A-Za-zäöüßſ])[-=⸗][ \t]*\n[ \t]*([a-zäöüßſ])', r'\1\2', t)
        for w in W.findall(t):
            K[w.replace('ſ', 's').lower()] += 1
            if 'ſ' in w or 's' in w: V[w.replace('ſ', 's')][w] += 1
    for x in sorted(glob.glob(os.path.join(TR, 's*.json'))):
        q = json.load(open(x))
        if q['scan'] not in LONGS: feed(q.get('body', '') + '\n\n' + '\n\n'.join(n.get('text', '') for n in q.get('notes', [])))
    for q in json.load(open(os.path.join(ROOT, 'texts', 'thomasius-mitteldingen-1705', 'MIT05.json')))['pages']:
        feed(q.get('body', '') + '\n\n' + '\n\n'.join(n.get('text', '') for n in q.get('notes', [])))
    low = collections.defaultdict(collections.Counter)
    for k, c in V.items():
        for f, n in c.items(): low[k.lower()][f.lower()] += n
    def rule(w):
        out = list(w)
        for i, ch in enumerate(w):
            if ch != 's' or i == len(w) - 1: continue
            a, b = w[:i + 1].lower(), w[i + 1:].lower()
            if b in ('t', 'te', 'ten', 'tem', 'ter', 'tes', 'tens'): out[i] = 'ſ'; continue   # superlatives and the like
            if a in ('aus', 'aufs', 'eins', 'bis') and len(b) >= 3: continue          # a prefix
            if len(a) >= 5 and len(b) >= 3 and K[a] >= 3 and b[0] != 's': continue   # a first part found as a word three times
            if len(a) >= 3 and len(b) >= 3 and K[a] and K[b]: continue              # two known words
            out[i] = 'ſ'
        return ''.join(out)
    def fixer(guess):
        def fix(w):
            if 's' not in w: return w
            if w in V: return V[w].most_common(1)[0][0]
            if w.lower() in low:
                f = low[w.lower()].most_common(1)[0][0]
                return ''.join(c.upper() if o.isupper() else c for c, o in zip(f, w))
            g = rule(w); guess.append((w, g)); return g
        return fix
    def restore(t, fix):
        P = W.split(t); i = 1
        while i < len(P):
            w = P[i]; sep = P[i + 1] if i + 1 < len(P) else ''
            if re.fullmatch(r'[-=⸗][ \t]*\n[ \t]*', sep) and i + 2 < len(P) and P[i + 2][:1].islower():
                f = fix(w + P[i + 2]); P[i], P[i + 2] = f[:len(w)], f[len(w):]; i += 4
            else: P[i] = fix(w); i += 2
        return ''.join(P)
    tot = collections.Counter()
    for sc in LONGS:
        fn = os.path.join(TR, 's%04d.json' % sc); q = json.load(open(fn))
        if q.get('longs'): continue
        guess = []; fix = fixer(guess); before = json.dumps(q, ensure_ascii=False)
        for zone in ('body', 'catch'):
            q[zone] = restore(q.get(zone) or '', fix)
        for n in q.get('notes', []): n['text'] = restore(n.get('text', ''), fix)
        n_s = sum(1 for a, b in zip(before, json.dumps(q, ensure_ascii=False)) if a != b)
        q['longs'] = {'by': 'hae_de.py longs', 'letters': n_s, 'guessed': ['%s>%s' % g for g in guess]}
        tot['pages'] += 1; tot['letters'] += n_s; tot['guessed'] += len(guess)
        if write: json.dump(q, open(fn, 'w'), ensure_ascii=False, indent=1)
        print(sc, n_s, len(guess), ' '.join('%s>%s' % g for g in guess[:14]))
    print(dict(tot))

# ---------- the Claude Opus check applied ----------
def apply_check(write=True):
    """The checker's logs (work/tr/HAE05_check/c*.json) applied to the page files: a body line is replaced where it still reads as
    the checker's "old" (at its line, or once elsewhere on the page); head, page, catch and sig where they still read as "old"; a
    page entry with "notes" replaces the page's notes; a place marked wrong replaces the reader's line with the checker's. A page
    is marked "checked" and a place "places_checked", and is not done twice. Writes work/hae_de/check/applied.json."""
    import glob, collections, unicodedata
    nfc = lambda x: unicodedata.normalize('NFC', x or '')
    ins = {}
    for f in glob.glob(os.path.join(CHECK, 'in', 'c*.json')):
        d = json.load(open(f)); ins[d['batch']] = d
    sel = json.load(open(os.path.join(CHECK, 'selection.json'))); sample = set(sel['sample'])
    kinds = collections.Counter(); st = collections.Counter(); miss = []; remarks = []; per = {}
    for f in sorted(glob.glob(os.path.join(WORK, 'tr', VOL + '_check', 'c*.json'))):
        d = json.load(open(f)); qmap = {q['id']: q for q in sel['places']}
        for pg in d['pages']:
            sc = int(pg['scan']); fn = os.path.join(TR, 's%04d.json' % sc); q = json.load(open(fn))
            ch = pg.get('changes', []); w = int(pg.get('words') or 0)
            st['pages'] += 1; st['words'] += w
            per[sc] = {'words': w, 'changes': [c.get('kind', 'other') + ':' + c.get('zone', 'body') for c in ch] + (['word:notes'] if 'notes' in pg else []),
                       'sample': sc in sample}
            if pg.get('remark'): remarks.append([sc, pg['remark']])
            for c in ch: kinds[c.get('kind', 'other')] += 1; st['changes'] += 1
            if 'notes' in pg: st['notes lists'] += 1
            if q.get('checked'): continue
            for c in sorted(ch, key=lambda c: -int(c.get('line') or 0)):
                z = c.get('zone', 'body'); old, new = c.get('old', ''), c.get('new', '')
                if z == 'body':
                    L = q['body'].split('\n'); i = int(c.get('line') or 0) - 1
                    if old == '': L.insert(i + 1, new)
                    else:
                        if 0 <= i < len(L) and nfc(L[i]) == nfc(old): j = i
                        elif [nfc(x) for x in L].count(nfc(old)) == 1: j = [nfc(x) for x in L].index(nfc(old))
                        else: miss.append([sc, c.get('line'), old[:50]]); continue
                        if new == '': del L[j]
                        else: L[j] = new
                    q['body'] = '\n'.join(L)
                elif nfc(q.get(z, '')) == nfc(old): q[z] = new
                else: miss.append([sc, z, old[:50]]); continue
            if 'notes' in pg: q['notes'] = [{'mark': n.get('mark', ''), 'text': n.get('text', '')} for n in pg['notes']]
            q['checked'] = 'Claude Opus, ' + d['batch']
            if write: json.dump(q, open(fn, 'w'), ensure_ascii=False, indent=1)
        for r in d.get('places', []):
            st['places'] += 1
            if r.get('right', True): continue
            st['places wrong'] += 1
            src = qmap[r['id']]; sc = src['scan']; fn = os.path.join(TR, 's%04d.json' % sc); q = json.load(open(fn))
            if r['id'] in q.get('places_checked', []): continue
            L = q['body'].split('\n'); hit = [k for k, x in enumerate(L) if nfc(x) == nfc(src['line'])]
            if len(hit) == 1: L[hit[0]] = r['line']; q['body'] = '\n'.join(L)
            else: miss.append([sc, r['id'], src['line'][:50]]); continue
            # the reader's remark on the word, now wrong, gives way to the checker's
            ns = [x for x in re.split(r'(?<=[.)])\s+', q.get('notes_scan', '')) if x and src['word'] not in x]
            q['notes_scan'] = ' '.join(ns + ['Second reading (Claude Opus): %s' % (r.get('remark') or 'line corrected')])
            q.setdefault('places_checked', []).append(r['id'])
            if write: json.dump(q, open(fn, 'w'), ensure_ascii=False, indent=1)
    # the error measured on the sample pages (drawn at random): the checker's changes per 100 words
    sw = sum(v['words'] for v in per.values() if v['sample']); sc_ = [c for v in per.values() if v['sample'] for c in v['changes']]
    text_ch = [c for c in sc_ if not c.endswith((':sig', ':catch', ':page', ':head'))]
    out = {'stats': dict(st), 'kinds': dict(kinds), 'not applied': miss, 'remarks': remarks, 'pages': per,
           'sample': {'pages': sorted(s for s, v in per.items() if v['sample']), 'words': sw, 'changes': sc_, 'in the text': len(text_ch),
                      'per 100 words': round(100 * len(text_ch) / max(1, sw), 3)}}
    json.dump(out, open(os.path.join(CHECK, 'applied.json'), 'w'), ensure_ascii=False, indent=1)
    print(dict(st), dict(kinds), 'not applied', miss); print('sample', out['sample'])

# ---------- export: texts/thomasius-ketzerey-1705/HAE05.json ----------
TID = 'thomasius-ketzerey-1705'
SCANNOTE = ('scan = archive.org page image n + 1 (https://archive.org/download/<item>/page/n<scan - 1>.jpg); printed page = scan - 4 '
            'from scan 215 (p. 211) to 311 (p. 307); p. 230 (scan 234) is printed "203"; scan 214, the section title, has no number')
KEYS = ['scan', 'kind', 'page', 'head', 'margin', 'body', 'notes', 'catch', 'catch_notes', 'sig', 'notes_scan']   # as export_tr.py

def export():
    """The page files as one volume file in the format of tools/transcription/export_tr.py, and the README of texts/<id>/."""
    import collections
    pages = []
    for sc in SCANS:
        d = json.load(open(os.path.join(TR, 's%04d.json' % sc)))
        q = {k: d.get(k, '' if k not in ('margin', 'notes') else []) for k in KEYS}; q['scan'] = sc
        q['margin'] = [m if isinstance(m, dict) else {'mark': '', 'text': str(m)} for m in q['margin']]
        q['notes'] = [{'mark': n.get('mark', ''), 'sec': n.get('sec', ''), 'by': n.get('by', ''), 'text': n.get('text', '')} for n in q['notes']]
        pages.append(q)
    out = {'format': 'nle-transcription/1', 'text': TID, 'volume': VOL,
           'scan': {'source': 'archive.org', 'item': IA, 'url': 'https://archive.org/details/' + IA, 'pages': len(pages), 'scans': SCANS, 'note': SCANNOTE},
           'pages': pages}
    d = os.path.join(ROOT, 'texts', TID); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, VOL + '.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
    C = json.load(open(os.path.join(WORK, 'hae_de', 'compare.json'))); A = json.load(open(os.path.join(CHECK, 'applied.json')))
    words = sum(r['words'] for r in C.values()); conf = sum(r['confirmed'] for r in C.values())
    shares = sorted(r['share'] for r in C.values()); med = shares[len(shares) // 2]
    L = [json.load(open(os.path.join(TR, 's%04d.json' % s))).get('longs') for s in LONGS]
    nl = sum(x['letters'] for x in L if x); ng = sum(len(x['guessed']) for x in L if x)
    st, kd, sm = A['stats'], A['kinds'], A['sample']
    marks = sum(len(re.findall(r'\[[^\]]*\?\]|\[\.\.\.\]', p['body'] + ' '.join(n['text'] for n in p['notes']))) for p in pages)
    readme = """# Thomasius, *Ob Ketzerey ein straffbares Verbrechen sey?* (Halle, 1705)

Page transcription made for the German translation layer of the edition `thomasius-an-haeresis-1697` (`tools/transcription/hae_de.py`).

| File | Scans | Copy | Contents |
|---|---|---|---|
| `HAE05.json` | %d | archive.org %s (scans %d–%d), Munich copy (BSB), colour scans | No. III of Thomasius, *Auserlesene und in Deutsch noch nie gedruckte Schriften* (Halle 1705), the German of *An haeresis sit crimen?* (1697): the section title (scan 214), the dialogue between Orthodoxus and Christianus in twelve sections (pp. 211–294, scans 215–298), the "Inhalt dieses Tractats" (pp. 294–300, scans 298–304), and the praeses's "Erinnerung" to the respondent, dated 11 July 1697 (pp. 301–307, scans 305–311). |

%s.

## Method

- Page crops of the printed area (`hae_de.py crops`), from the item's full-size page images.
- First reading: Claude Sonnet subagents read each crop by `tools/transcription/TRANSCRIBE_PROMPT_HAE05.md`, in 5 batches of 19 or 20 scans. Diplomatic: long s as ſ, line breaks and line-end hyphens kept, misprints as printed.
- Long s: the reader of scans 234–253 wrote round s throughout. `hae_de.py longs` restored long s there: %d letters, each word by its most frequent form on the other pages and in MIT05 (the same volume), and %d words found nowhere by rule. The checker found no fault in s and ſ on three of these pages (234, 248, 252).
- Comparison of the first reading with the item's OCR (`hae_de.py compare`): %s of %s words (%d%%) are the same word at the same place in the OCR; median page share %.2f. 12 pages have a share under 0.6 and get no check from the OCR.
- Second reading (`tools/transcription/CHECK_PROMPT_HAE05.md`, `hae_de.py check`): Claude Opus read %d whole pages against the image: the 12 pages the OCR does not check, the 10 with the most doubts, and 10 drawn at random (8 from all pages, 2 from scans 234–253). It also read %d single places on other pages: misprints the readers report that the OCR lacks, and near misses where the OCR has a common word. %d changes on the pages (%s), %d footnote corrected, %d of %d places wrong. Applied by `hae_de.py apply`.
- Error measured on the 10 pages drawn at random (%s words): %d changes in the text, %d in the signatures.
- Checks (`hae_de.py qc`): every scan has a file; printed pages in sequence; the markers in order (§§ 1–12 in sequence); catchwords; footnote calls; marks of doubt (%d).

## The print

- Scan 234: p. 230 is printed "203".
- Scan 230: note (e) is printed with no call in the text.
- Catchwords that differ from the next page, as printed: scan 234 "ſpre-" before "der ſprecher"; 251 "noch" before "doch"; 278 "Aber" before "Wer".
- Scan 229: the signature is read "R"; by the gatherings p. 225 is P 1. The Fraktur letter is not clear in the scan. Left as read.
- Misprints confirmed by the OCR or by the checker stay as printed (for example "Gottesläſternng", scan 217; "Rechgläubigkeit", 244; "anch", 290; "Sreitfrage", 260).
""" % (len(pages), IA, SCANS[0], SCANS[-1], SCANNOTE[0].upper() + SCANNOTE[1:], nl, ng, '{:,}'.format(conf), '{:,}'.format(words), round(100 * conf / words), med,
       len(per_pages := A['pages']), st['places'], st['changes'], ', '.join('%s %d' % kv for kv in sorted(kd.items())),
       st.get('notes lists', 0), st.get('places wrong', 0), st['places'], '{:,}'.format(sm['words']), sm['in the text'], len(sm['changes']) - sm['in the text'], marks)
    open(os.path.join(d, 'README.md'), 'w').write(readme)
    print('exported', len(pages), 'pages', sum(len(p['notes']) for p in pages), 'notes; marks of doubt', marks)

# ---------- the German translation layer ----------
ED = 'thomasius-an-haeresis-1697'
DE_ABBR = (r'(?:Ew|Durchl|Fürstl|Churfürstl|Sächs|Hr|Hn|Dn|St|Cap|cap|lib|Lib|p|pag|vid|sc|etc|Jtem|Herr|Dr|D|M|seel|'
           r'l|n|q|qu|c|d|v|f|fol|Part|part|P|Tom|tom|seq|seqq|Conf|conf|Pr|Crim|Exam|Concil|Trident|Hist|Inquisit|dissert|'
           r'select|disp|error|ad|Lanc|Lancell|Ziegl|Carpz|Pomar|Chemnit|Farin|Voet|Limborch|Apost|Gesch|Matth|Rom|Cor|Gal|'
           r'Galat|Tit|Tim|Act|Joh|Luc|Marc|Hebr|Pet|Jac|Jud|Ps|Eph|Phil|Col|Thess|Gen|Exod|Deut|Anton|Jehn|ibid|ib|Id|id|'
           r'ult|art|Art|sect|tit|Cod|Dig|leg|Can|can|Decret|Sont|Trinit|Evang|Ev|gl|z|e|i|u|[A-ZÄÖÜ])')
GERMAN_PAGE_LINK = {'url': 'https://archive.org/details/{item}/page/n{leaf}/mode/1up',
                    'title': 'Open the scan of this page of the German (p. {printed})'}

def _reading():
    """thoess_data.reading, the reading text of the six essays (long s as s, line-end hyphens joined, the virgule spaced), taken
    from tools/transcription/thoess_data.py without running that script."""
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'thoess_data.py')).read(); ns = {'re': re}
    exec(re.search(r"^LOW = r'.*?'$", src, re.M).group(0), ns)
    exec(re.search(r'^def reading\(.*?(?=^\S)', src, re.S | re.M).group(0), ns)
    return ns['reading']

def layer():
    """editions/thomasius-an-haeresis-1697/layers/german.json: the German of 1705 aligned with the Latin unit by unit and sentence by
    sentence, as tools/transcription/fr_off.py aligns Barbeyrac's French with De officio. Writes work/hae_de/layer_report.json.
     - Units: the section title (scan 214) with the Latin title page (Tit); the dialogue's §§ I-XII (S.1-S.12); the "Inhalt dieses
       Tractats" with the Summaria (Sum); the "Erinnerung des Herrn PRAESIDIS" with the praeses's letter (Ep). The heading of the
       dialogue (scan 215) and the heading "Jnhalt dieses Tractats." have no Latin in the unit text: each stands as German with no
       Latin at the head of S.1 and Sum.
     - Latin sentences: the spans of the English layer (S.1-S.12, Sum), so both translations split the Latin alike; for Tit and Ep,
       which have no English, the same splitter (praedae_align.la_sentences).
     - German sentences: off_map.sentences with DE_ABBR (the speakers' "O." and "C." do not end a sentence), page numbers of the
       print as <page> (fr_align.sents); a bracket the print leaves open does not join the sentences after it. Alignment:
       fr_align.align, by sentence length.
     - notes: the German footnotes with their marks as printed, in the order of their calls; a note with no call (scan 230, (e))
       goes with the unit that holds the page's text. pages: the printed pages of the German of the unit, with their scans."""
    import collections
    import fr_align as A, off_map as M
    from praedae_align import la_sentences
    reading = _reading()
    P = [p for p in json.load(open(os.path.join(ROOT, 'texts', TID, VOL + '.json')))['pages']]
    T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'))); TU = {u['id']: u for u in T['units']}
    EN = json.load(open(os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')))['units']
    pr = lambda p: (p.get('page') or '').strip() or '[%d]' % (p['scan'] - 4)
    U = collections.OrderedDict(); HEAD = {}; problems = []
    def unit(k): return U.setdefault(k, {'chunks': [], 'pages': [], 'notes': []})
    cur = None; want_head = None; lastnote = None
    for p in P:
        s = p['scan']; lines = p['body'].rstrip().split('\n'); on = collections.defaultdict(list)   # unit -> its lines on this page
        nrm = lambda x: re.sub(r'<[^>]+>|\W', '', x).replace('ſ', 's')
        if len(lines) > 1 and p.get('catch') and nrm(lines[-1]) == nrm(p['catch']): lines = lines[:-1]
        for ln in lines:
            m = re.match(r'<<([A-ZÄÖÜ§]+)(?: (\d+))?>>$', ln.strip())
            if m:
                k, n = m.group(1), m.group(2)
                if k == 'TITULUS': cur = 'Tit'
                elif k == 'UEBERSCHRIFT': cur = 'S.1'; want_head = 'S.1'
                elif k == '§':
                    if want_head == 'S.1': want_head = None
                    cur = 'S.%d' % int(n)
                elif k == 'SUMMARIA': cur = 'Sum'; want_head = 'Sum'
                elif k == 'EPISTOLA': cur = 'Ep'
                continue
            if not ln.strip(): continue
            if want_head and cur == want_head:
                HEAD[cur] = (HEAD.get(cur, '') + '\n' + ln).strip()
                if cur == 'Sum': want_head = None
                continue
            on[cur].append(ln)
        for k, L in on.items():
            x = unit(k); x['chunks'].append((p, '\n'.join(L)))
            x['pages'].append({'vol': VOL, 'scan': s, 'printed': pr(p), 'leaf': s - 1})
        # footnotes: with the unit whose lines on this page hold the call ("(a)" not inside a word)
        for nt in p.get('notes', []):
            mk = nt.get('mark', '')
            if mk in ('', '+') and lastnote: lastnote['text'] += '\n' + nt['text']; continue
            ks = [k for k, L in on.items() if re.search(r'(?<![\w(])' + re.escape(mk), '\n'.join(L))]
            k = ks[0] if ks else list(on)[-1]
            if not ks: problems.append('scan %d: note %s without its call, put with %s' % (s, mk, k))
            lastnote = {'mark': mk, 'text': nt['text'], 'scan': s}; unit(k)['notes'].append(lastnote)
    def text_of(x):
        """The unit's German as one reading text, and its page breaks [[offset, printed]] (a break inside a word stands in it)."""
        raw = ''
        for i, (p, t) in enumerate(x['chunks']):
            if i:
                if re.search(r'[\w\u0300-\u036f]-$', raw) and re.match(r'[a-zäöüßſ]', t): t = t[0] + '\x02' + t[1:]
                else: t = '\x02' + t
                raw += '\n'
            raw += t
        r = reading(raw).strip(); pb = []; out = ''; k = 1
        for j, ch in enumerate(r):
            if ch == '\x02':
                o = len(out)
                if o and out[-1].isalpha() and j + 1 < len(r) and r[j + 1].isalpha() and len(out) >= 2 and out[-2].isalpha(): o -= 1
                pb.append([o, pr(x['chunks'][k][0])]); k += 1
            else: out += ch
        return re.sub(r'\s+', ' ', out), pb
    def de_sents(t, pb):
        # fr_align.sents with the German abbreviations; a bracket the print does not close within 400 letters (S.5, scan 241
        # "(wie ein jeder Christ"; Sum, scan 302 "Kunst (oder Wissenschafft.") does not hold the sentences after it together
        t2 = list(t)
        for i, ch in enumerate(t):
            if ch in '([':
                d = 0
                for j in range(i, min(len(t), i + 400)):
                    d += t[j] in '([' ; d -= t[j] in ')]'
                    if d == 0: break
                if d: t2[i] = '¦'
        t2 = ''.join(t2); orig = M.sentences
        M.sentences = lambda text, abbr: orig(t2, DE_ABBR)
        try: return A.sents(t, pb)
        finally: M.sentences = orig
    def latin(u):
        if u in EN: return [tuple(x) for x in EN[u]['fr']]
        return la_sentences(TU[u]['text'])
    built = {u: text_of(x) for u, x in U.items()}
    C = sum(len(t) for t, _ in built.values()) / sum(len(TU[u]['text']) for u in built)
    units = {}; st = collections.Counter(); rep = {'units': [], 'problems': problems}
    for u, x in U.items():
        t, pb = built[u]
        sents, spans = de_sents(t, pb)
        F = latin(u); lt = TU[u]['text']
        Fl = [b - a for a, b in F]; El = [b - a for a, b in spans]
        machine = A.align(Fl, El, C)
        costs = [(round(A.group_cost(g, Fl, El, C), 2), k) for k, g in enumerate(machine) if g[0] and g[1]]
        groups = machine
        if u in HEAD:   # the heading: German with no Latin, at the head of the unit
            hs = reading(HEAD[u]).strip(); sents = [hs] + sents
            groups = [[[], [0]]] + [[f, [j + 1 for j in e]] for f, e in machine]
            costs = [(c, k + 1) for c, k in costs]
        notes = ['%s %s' % (n['mark'], reading(n['text']).strip()) for n in x['notes']]
        rec = {'page': x['pages'][0]['printed'], 'pages': x['pages'], 'sents': sents, 'notes': notes, 'fr': [list(f) for f in F],
               'align': groups, 'flags': []}
        units[u] = rec
        st['units'] += 1; st['german sentences'] += len(sents); st['latin sentences'] += len(F); st['groups'] += len(groups)
        st['1-1'] += sum(1 for f, e in groups if len(f) == 1 and len(e) == 1)
        st['merged'] += sum(1 for f, e in groups if f and e and (len(f) > 1 or len(e) > 1))
        st['latin only'] += sum(1 for f, e in groups if not e); st['german only'] += sum(1 for f, e in groups if not f)
        st['notes'] += len(notes); st['pages'] += len(x['pages'])
        worst = sorted(costs, reverse=True)[:3]
        rep['units'].append({'unit': u, 'latin': len(F), 'german': len(sents), 'ratio': round(sum(El) / max(1, sum(Fl)) / C, 3),
                             'groups': len(groups), '1-1': sum(1 for f, e in groups if len(f) == 1 and len(e) == 1),
                             'maxcost': worst[0][0] if worst else 0, 'mean cost': round(sum(c for c, k in costs) / max(1, len(costs)), 2),
                             'worst groups': [{'k': k, 'cost': c, 'latin': [lt[F[i][0]:F[i][1]][:90] for i in groups[k][0]],
                                               'german': [sents[j][:90] for j in groups[k][1]]} for c, k in worst]})
    for u in T['units']:
        if u['id'] not in units: rep.setdefault('latin units without german', []).append(u['id'])
    order = {u['id']: i for i, u in enumerate(T['units'])}
    L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'german', 'kind': 'translation', 'lang': 'de',
         'source': 'Christian Thomasius, "Ob Ketzerey ein straffbares Verbrechen sey?", no. III of his Auserlesene und in Deutsch noch nie '
                   'gedruckte Schriften (Halle 1705), pp. 211-307, in the Munich copy (archive.org 11129540bsb, scans 214-311): the '
                   'page transcription texts/thomasius-ketzerey-1705 (HAE05), read by Claude Sonnet and checked in part by Claude Opus. '
                   'The German has the dialogue, the Summaria as "Inhalt dieses Tractats" and the praeses\'s letter as "Erinnerung des '
                   'Herrn PRAESIDIS an den Respondenten". It gives whole the passages lost in the copy of 1697: the end of note (a) and '
                   'notes (b) to (d) of S.12 (the foot of p. 39 is cut) and the two gaps in the letter (scan 47). Liberty Fund\'s English '
                   'follows this German principally.',
         'description': 'page: printed page of the German. pages: the printed pages of the German of the unit with their scans (vol, scan, '
                        'printed, leaf; [210]: the section title, printed without a number; p. 230 is printed "203"). sents: German '
                        'sentences, with the page numbers of the print as <page>. fr: spans of the Latin sentences in the unit text (those '
                        'of the English layer; for Tit and Ep, which have no English, the same splitter). align: groups [[Latin sentence '
                        'indices], [German sentence indices]], by sentence length within each unit; a group with no Latin is German with no '
                        'Latin (the headings of the dialogue and of the Inhalt). notes: the German footnotes with their marks as printed, '
                        'in the order of their calls; not aligned. flags: none. Reading text of the transcription as in the Latin: long s '
                        'as s, line-end hyphens joined (a hyphen before a capital kept), no space before a comma, colon, semicolon, '
                        'question or exclamation mark or before a virgule; spelling, misprints, umlauts and ꝛc. as printed; catchwords '
                        'left out. Built by tools/transcription/hae_de.py.',
         'units': dict(sorted(units.items(), key=lambda kv: order[kv[0]]))}
    with open(os.path.join(ROOT, 'editions', ED, 'layers', 'german.json'), 'w', encoding='utf-8') as f:
        json.dump(L, f, ensure_ascii=False, separators=(',', ':'))
    rep['stats'] = dict(st); rep['ratio'] = round(C, 3)
    json.dump(rep, open(os.path.join(WORK, 'hae_de', 'layer_report.json'), 'w'), ensure_ascii=False, indent=1)
    print(dict(st), 'chars de/la %.2f' % C, problems)
    for r in rep['units']: print(r['unit'], r['latin'], r['german'], r['groups'], r['1-1'], r['ratio'], r['maxcost'], r['mean cost'])

def manifest():
    """editions/thomasius-an-haeresis-1697/edition.json: version 1.1 of 2026-12-30 and the German layer's entry after the English."""
    f = os.path.join(ROOT, 'editions', ED, 'edition.json'); M = json.load(open(f))
    R = json.load(open(os.path.join(WORK, 'hae_de', 'layer_report.json')))['stats']
    if M['version'] == '1.0': M['version'] = '1.1'; M['changed'] = '2026-12-30'
    entry = {'id': 'german', 'file': 'layers/german.json', 'kind': 'translation', 'lang': 'de', 'label': 'German',
             'panelNote': 'Thomasius\'s German of 1705, "Ob Ketzerey ein straffbares Verbrechen sey?", no. III of his Auserlesene und in '
                          'Deutsch noch nie gedruckte Schriften (Halle 1705), p. {page}. It has the letter of the praeses as the "Erinnerung" '
                          'and the passages lost in the copy of 1697. Liberty Fund\'s English follows this German principally. Page '
                          'transcription read by Claude Sonnet, checked in part by Claude Opus. Sentence alignment by machine.',
             'pageLink': GERMAN_PAGE_LINK, 'volumes': {VOL: {'item': IA, 'pageMark': ''}}, 'toggle': False}
    L = [l for l in M['layers'] if l['id'] != 'german']
    k = next(i for i, l in enumerate(L) if l['id'] == 'english'); L.insert(k + 1, entry); M['layers'] = L
    with open(f, 'w', encoding='utf-8') as g: g.write(json.dumps(M, ensure_ascii=False, indent=1) + '\n')
    print('edition.json', M['version'], M['changed'], [l['id'] for l in M['layers']], R['units'])

if __name__ == '__main__':
    {'crops': crops, 'jobs': jobs, 'compare': compare, 'check': check, 'qc': qc, 'longs': longs, 'apply': apply_check, 'export': export, 'layer': layer, 'manifest': manifest}[sys.argv[1]]()
