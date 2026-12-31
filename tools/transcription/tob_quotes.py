# tob_quotes.py: the quotation marks of Turnbull's Observations upon Liberal Education (turnbull-observations-1742), read on the
# ECCO film of London 1742 (TRIAGE J13, item 11.1). Moore says he supplies the marks Turnbull left open; the XML does not mark them.
# Each “ and ” of the text is read on the film, and the marks the print does not have are dropped (tob_data.py, MOORE_QM).
#   tob_quotes.py prep [per batch, default 24]: every mark of editions/turnbull-observations-1742/text.json, placed on its leaf of the
#     film by the djvu OCR (the word after an opening mark, the word before a closing mark; a word the alignment misses takes the
#     box of the nearest aligned word on its side). The OCR confirms a mark where its own token at that word carries a quotation
#     mark on the same side (an opening mark before the word, a closing mark after it): those are not read. The others are cut
#     from the page image (the line and two lines on each side, the word in a light yellow band that runs on to where the mark
#     should stand) for QUOTES_PROMPT_TOB.md (Claude Sonnet). Leaves not on disk go to work/open_problems/tob_quotes/leaves/.
#     Writes work/open_problems/tob_quotes/marks.json, crops/qNNN.jpg, in/rNN.json.
#   tob_quotes.py recrop: the placements checked by script (the leaf of the edition's page breaks; the sixteen words around the
#     mark in the OCR at the place). The marks that fail and were not read as present get a new crop: the line, or the page in two
#     halves. Adds the single marks of P1.40 (s000, s001), which the first reading of q011 showed. Rewrites marks.json.
#   tob_quotes.py check [per batch, default 24]: the marks the first reading gives as absent or unclear, and the single marks,
#     for Claude Opus with the same prompt (chk_in/cNN.json).
#   tob_quotes.py apply: the verdict of each mark -> editions/turnbull-observations-1742/provenance/quotes.json (read by
#     tob_data.py). A mark is Moore's when the print does not have it: the check (Claude Opus) says absent, after a first
#     reading (Claude Sonnet) of absent or unclear. A single mark is read once, by the check.
import difflib, glob, html, json, os, re, subprocess, sys, time, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

MODE = sys.argv[1] if len(sys.argv) > 1 else ''
ED = 'turnbull-observations-1742'
IA = 'bim_eighteenth-century_observations-upon-libera_turnbull-george_1742'
W = os.path.join(ROOT, 'work', 'open_problems', 'tob_quotes')
IMG_OLD = os.path.join(ROOT, 'work', 'turnbull_obs', 'img')          # leaves fetched for the sheets of 2026-12-22 (full size)
LEAVES = os.path.join(W, 'leaves')                                    # leaves fetched for this job
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'QUOTES_PROMPT_TOB.md')
QM = '“”"„«»'
OPEN = '“‘'   # opening marks, double and single (the single marks of P1.40: recrop)


def words(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)-\s+(\w)', r'\1\2', t).replace('-', '')
    return re.findall(r"[a-z]+", t)


def ocr():
    """The OCR as a stream of words: (word, leaf, box, element index on the leaf); and the elements of each leaf (text, box, line)."""
    x = open(os.path.join(ROOT, 'work', 'turnbull_obs', 'ia', IA + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    WS, POS, EL = [], [], []
    size = []
    for leaf, o in enumerate(re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)):
        m = re.search(r'width="(\d+)"', o); size.append((int(m.group(1)), int(re.search(r'height="(\d+)"', o).group(1))))
        els = []
        for ln, line in enumerate(re.findall(r'<LINE[^>]*>(.*?)</LINE>', o, re.S)):
            for c in re.findall(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)[^"]*"[^>]*>([^<]*)</WORD>', line):
                els.append((html.unescape(c[4]), tuple(int(v) for v in c[:4]), ln))
        EL.append(els); i = 0
        while i < len(els):
            t = els[i][0]; e0 = i
            while t.endswith('-') and i + 1 < len(els): i += 1; t = t[:-1] + els[i][0]
            for w in words(t): WS.append(w); POS.append((leaf, e0, i))
            i += 1
    return WS, POS, EL, size


def marks(T):
    """Every “ and ” of the text: unit, part, offset, mark, index of the mark among the marks of its kind in the part."""
    out = []
    for u in T['units']:
        for p, s in [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]:
            k = collections.Counter()
            for o, ch in enumerate(s):
                if ch in '“”':
                    out.append({'unit': u['id'], 'part': p, 'at': o, 'mark': ch, 'k': k[ch]}); k[ch] += 1
    return out


def place(T, M, WS, POS, EL):
    """The OCR word at each mark, and whether the OCR reads a mark there."""
    U = {u['id']: u for u in T['units']}
    FIRST = {}
    for i, p in enumerate(POS): FIRST.setdefault(p[0], i)
    cache = {}
    for m in M:
        u = U[m['unit']]; s = u['text'] if m['part'] == 't' else u['notes'][int(m['part'][1:])]['text']
        key = (m['unit'], m['part'])
        if key not in cache:
            A = words(s); lv = [q['leaf'] for q in u['pages'] if q.get('leaf') is not None]
            a = FIRST.get(min(lv), 0); b = min(FIRST.get(max(lv) + 2, len(WS)), len(WS))
            sm = difflib.SequenceMatcher(None, A, WS[a:b], autojunk=False); mp = {}
            for blk in sm.get_matching_blocks():
                for d in range(blk.size): mp[blk.a + d] = a + blk.b + d
            cache[key] = (A, mp, a, b)
        A, mp, a, b = cache[key]
        i = len(words(s[:m['at']])); i = i if m['mark'] in OPEN else i - 1
        i = max(0, min(i, len(A) - 1))
        j = mp.get(i)
        # the alignment can take a like word elsewhere ("give" two lines up): the word is placed where the OCR has most of the
        # seven words around it (each within a word of its place); the alignment decides a tie
        def score(p): return sum((A[i + d] in WS[max(a, p + d - 1):p + d + 2]) + (A[i + d] == WS[p + d]) for d in range(-3, 4)
                                 if 0 <= i + d < len(A) and a <= p + d < b) / 2
        need = min(4, sum(1 for d in range(-3, 4) if 0 <= i + d < len(A)) - 1)   # three at the start or end of a part
        best = max(range(a, b), key=lambda p: (score(p), -abs(p - j) if j is not None else 0))
        if (j is None or score(best) > score(j)) and score(best) >= need: j = best
        m['aligned'] = j is not None and score(j) >= need
        m['exact'] = j is not None and difflib.SequenceMatcher(None, A[i], WS[j]).ratio() >= 0.75   # the OCR word is the word
        if j is None:   # the nearest aligned word on the mark's side, then the other
            side = range(i + 1, len(A)) if m['mark'] in OPEN else range(i - 1, -1, -1)
            other = range(i - 1, -1, -1) if m['mark'] in OPEN else range(i + 1, len(A))
            j = next((mp[x] for x in side if x in mp), None)
            if j is None: j = next((mp[x] for x in other if x in mp), None)
        if j is None: m['where'] = None; continue
        leaf, e0, e1 = POS[j]; els = EL[leaf]
        box = els[e0][1] if m['mark'] in OPEN else els[e1][1]
        m['where'] = [leaf] + list(box); m['line'] = els[e0][2]
        m['word'] = els[e0][0] if m['mark'] in OPEN else els[e1][0]
        # the OCR reads a mark: on the word's own token, or on a token of marks and stops beside it in the same line
        seen = False
        if m['aligned'] and m['exact']:
            if m['mark'] in OPEN:
                t = els[e0][0]; prev = els[e0 - 1] if e0 > 0 else None
                seen = t[:1] in QM or t[:2] in ("''", ',,') or bool(prev and prev[2] == els[e0][2] and prev[0].strip() and all(c in QM + "'`,.;:" for c in prev[0]) and any(c in QM for c in prev[0]))
            else:
                t = els[e1][0].rstrip('.,;:?!)'); nxt = els[e1 + 1] if e1 + 1 < len(els) else None
                seen = t[-1:] in QM or t[-2:] in ("''",) or bool(nxt and nxt[2] == els[e1][2] and nxt[0].strip() and all(c in QM + "'`,.;:" for c in nxt[0]) and any(c in QM for c in nxt[0]))
        m['ocr_seen'] = seen
        m['before'] = s[max(0, m['at'] - 60):m['at']]; m['after'] = s[m['at'] + 1:m['at'] + 61]


def leaf_image(leaf):
    from PIL import Image
    for d in (IMG_OLD, LEAVES):
        p = os.path.join(d, 'n%d.jpg' % leaf)
        if os.path.exists(p) and os.path.getsize(p) > 1000:
            try:
                im = Image.open(p); im.load(); return im.convert('RGB')
            except OSError: pass
    os.makedirs(LEAVES, exist_ok=True); p = os.path.join(LEAVES, 'n%d.jpg' % leaf)
    for k in range(12):   # archive.org sometimes closes a transfer early: fetch again until the image loads whole
        subprocess.run(['curl', '-sL', '-o', p, 'https://archive.org/download/%s/page/n%d_w1800.jpg' % (IA, leaf)])
        try:
            im = Image.open(p); im.load(); return im.convert('RGB')
        except OSError: time.sleep(min(3 * k + 1, 12))
    raise SystemExit('leaf %d: no whole image' % leaf)


def crop(m, size, out, EL):
    """The whole width of the text, the line and two lines on each side (three where the OCR missed the word); the word in a light
    yellow band that runs on past it on the mark's side, where the mark would stand (a multiply blend: the ink stays black)."""
    from PIL import Image, ImageChops, ImageDraw
    leaf, l, b, r, t = m['where']             # djvu WORD coords: left, bottom, right, top
    im = leaf_image(leaf); W0, H0 = size[leaf]; s = im.size[0] / W0
    l, b, r, t = l * s, b * s, r * s, t * s
    lh = max(30, (b - t))                      # the height of the word box
    xs = sorted(e[1][0] for e in EL[leaf]); xe = sorted(e[1][2] for e in EL[leaf])
    tl, tr = xs[len(xs) // 50] * s, xe[-1 - len(xe) // 50] * s      # the text block, a stray mark or two aside
    x0, x1 = max(0, int(min(tl, l) - 40)), min(im.size[0], int(max(tr, r) + 40))
    k = 2.3 if m['exact'] else 3.3
    y0, y1 = max(0, int(t - k * lh)), min(im.size[1], int(b + k * lh))
    c = im.crop((x0, y0, x1, y1))
    band = Image.new('RGB', c.size, (255, 255, 255)); d = ImageDraw.Draw(band)
    ext = 0.9 * lh
    bx0, bx1 = (l - x0 - ext, r - x0 + 4) if m['mark'] in OPEN else (l - x0 - 4, r - x0 + ext)
    if m['exact']: d.rectangle([bx0, t - y0 - 0.15 * lh, bx1, b - y0 + 0.05 * lh], fill=(255, 236, 120))
    c = ImageChops.multiply(c, band)
    c = c.resize((1400, int(c.size[1] * 1400 / c.size[0])), Image.LANCZOS)
    c.save(out, quality=88)


def batches(items, per, sub, prefix):
    os.makedirs(os.path.join(W, sub), exist_ok=True); os.makedirs(os.path.join(W, sub.replace('in', 'out')), exist_ok=True)
    files = []
    for b in range(0, len(items), per):
        f = os.path.join(W, sub, '%s%02d.json' % (prefix, b // per))
        json.dump({'items': items[b:b + per]}, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); files.append(f)
    return files


def item(m):
    it = {'key': m['key'], 'unit': m['unit'], 'where': 'text' if m['part'] == 't' else 'note', 'image': m['image'],
          'mark': ('opening' if m['mark'] in OPEN else 'closing') + (' single' if m['mark'] in '‘’' else ''),
          'band': 'yes' if m['exact'] else 'no', 'before': m['before'], 'after': m['after'],
          'word': m['before'].split()[-1] if m['mark'] not in OPEN and m['before'].split() else (m['after'].split()[0] if m['after'].split() else '')}
    if m.get('image2'): it['image2'] = m['image2']   # the page in two halves (recrop): the OCR does not find the place
    return it


if MODE == 'prep':
    per = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))
    WS, POS, EL, size = ocr(); M = marks(T); place(T, M, WS, POS, EL)
    os.makedirs(os.path.join(W, 'crops'), exist_ok=True)
    seen = [m for m in M if m['ocr_seen']]
    for m in seen[::5]: m['sample'] = True   # a sample of the marks the OCR reads, read too: the error of the OCR's confirmation
    for n, m in enumerate(M):
        m['key'] = 'q%03d' % n
        if m['where'] and (not m['ocr_seen'] or m.get('sample')):
            m['image'] = os.path.join(W, 'crops', m['key'] + '.jpg')
            crop(m, size, m['image'], EL)
    json.dump(M, open(os.path.join(W, 'marks.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    todo = [item(m) for m in M if m.get('image')]
    files = batches(todo, per, 'in', 'r')
    print('marks', len(M), 'sample of the OCR-confirmed', sum(1 for m in M if m.get('sample')), 'aligned', sum(1 for m in M if m['aligned']), 'OCR word found', sum(1 for m in M if m.get('exact')), 'placed', sum(1 for m in M if m['where']),
          'OCR reads the mark', sum(1 for m in M if m.get('ocr_seen')), 'to read', len(todo), 'batches', len(files),
          'leaves fetched', len(glob.glob(os.path.join(LEAVES, '*.jpg'))))
    for m in M:
        if not m.get('exact'): print('  no band', m['key'], m['unit'], m['part'], m['mark'], m['before'][-30:], '|', m['after'][:30])
        if not m['where']: print('  not placed', m['key'], m['unit'], m['part'], m['mark'], m['before'][-30:], '|', m['after'][:30])
    sys.exit()


def readings(sub):
    R = {}
    for f in sorted(glob.glob(os.path.join(W, sub, '*.json'))):
        for r in json.load(open(f, encoding='utf-8')).get('readings', []): R[r['key']] = r
    return R


def ctx(A, i, p, WS, n=8):
    """The share of the sixteen words around the mark (eight on each side; word i is the first after it) that stand in the OCR at
    place p, each within two words of its place."""
    hit = tot = 0
    for d in range(-n, n):
        if 0 <= i + d < len(A) and 0 <= p + d < len(WS): tot += 1; hit += A[i + d] in WS[max(0, p + d - 2):p + d + 3]
    return hit / tot if tot else 0


def halves(leaf, size, EL, out):
    """The text block of a page in two halves that overlap, top and bottom (where the OCR does not find the place)."""
    from PIL import Image
    im = leaf_image(leaf); W0, H0 = size[leaf]; s = im.size[0] / W0
    xs = sorted(e[1][0] for e in EL[leaf]); xe = sorted(e[1][2] for e in EL[leaf])
    ys = sorted(e[1][3] for e in EL[leaf]); ye = sorted(e[1][1] for e in EL[leaf])
    x0, x1 = max(0, int(xs[len(xs) // 50] * s - 40)), min(im.size[0], int(xe[-1 - len(xe) // 50] * s + 40))
    y0, y1 = max(0, int(ys[0] * s - 40)), min(im.size[1], int(ye[-1] * s + 40))
    for f, a, b in ((out[0], y0, y0 + 0.56 * (y1 - y0)), (out[1], y0 + 0.44 * (y1 - y0), y1)):
        c = im.crop((x0, int(a), x1, int(b))); c.resize((1400, int(c.size[1] * 1400 / c.size[0])), Image.LANCZOS).save(f, quality=88)


if MODE == 'recrop':
    # Round 2 (2026-12-31). Each placed mark is checked by script: its leaf must be the leaf the page breaks of the edition give
    # (the note of a unit: one of the unit's leaves), and the sixteen words around it must stand in the OCR at the place. A mark
    # that fails (a share under 0.3, or another leaf) and was not read as present is placed again on its own leaf by those sixteen
    # words, with a new crop (crops/qNNN_2.jpg); where they do not reach half, the crop is the page in two halves (qNNN_2a, _2b).
    # Also the single marks of P1.40 (the first reading of q011: 1742 has one closing mark where the edition has ’”): s000 the
    # ‘ of "viz. ‘To form", s001 the ’ before the ” of "improvement.’”".
    T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8')); U = {u['id']: u for u in T['units']}
    WS, POS, EL, size = ocr(); M = json.load(open(os.path.join(W, 'marks.json'), encoding='utf-8')); R1 = readings('out')
    M = [m for m in M if not m['key'].startswith('s')]
    IX = {u['id']: k for k, u in enumerate(T['units'])}
    def text(m): u = U[m['unit']]; return u['text'] if m['part'] == 't' else u['notes'][int(m['part'][1:])]['text']
    def leaves_of(m):
        u = U[m['unit']]
        if m['part'] != 't': return [q['leaf'] for q in u['pages']]
        lf = u['pages'][0]['leaf']
        for off, vol, scan, pr in (u.get('pb') or []):
            if off <= m['at']: lf = scan - 1
        return [lf]
    BOX = collections.defaultdict(list)
    for j, (lf, e0, e1) in enumerate(POS): BOX[(lf, tuple(EL[lf][e0][1]), 'o')].append(j); BOX[(lf, tuple(EL[lf][e1][1]), 'c')].append(j)
    st = collections.Counter()
    for m in M:
        m.pop('image2', None); m.pop('recrop', None)
        if 'round1' in m: m.update(m.pop('round1'))   # run again: from the placement of the first round
        if not m['where']: continue
        s = text(m); A = words(s); i = len(words(s[:m['at']])); L = leaves_of(m)
        if m['part'] == 't':   # a mark at the start or end of a unit: the words of the units before and after it count too
            k = IX[m['unit']]; a0 = words(T['units'][k - 1]['text']) if k else []
            A = a0 + A + (words(T['units'][k + 1]['text']) if k + 1 < len(T['units']) else []); i += len(a0)
        js = BOX[(m['where'][0], tuple(m['where'][1:]), 'o' if m['mark'] in OPEN else 'c')]
        p = js[0] if m['mark'] in OPEN else js[-1] + 1
        sc = ctx(A, i, p, WS); ok = m['where'][0] in L
        m['check'] = {'context': round(sc, 2), 'leaf': ok}; st['checked'] += 1
        if sc >= 0.3 and ok: continue
        st['failed'] += 1
        if R1.get(m['key'], {}).get('mark') == 'present': st['failed, read as present: kept'] += 1; continue
        m['round1'] = {x: m.get(x) for x in ('where', 'line', 'word', 'exact', 'image')}
        rng = [q for q, ps in enumerate(POS) if ps[0] in L]
        def same(q): return sum(A[i + d] == WS[q + d] for d in range(-8, 8) if 0 <= i + d < len(A) and 0 <= q + d < len(WS))
        best = max(rng, key=lambda q: (ctx(A, i, q, WS), same(q)))   # most of the sixteen words, then most in their very places
        m['check']['again'] = round(ctx(A, i, best, WS), 2)
        if m['check']['again'] >= 0.5:
            j = best if m['mark'] in OPEN else best - 1; i0 = i if m['mark'] in OPEN else i - 1
            leaf, e0, e1 = POS[j]; els = EL[leaf]
            m['where'] = [leaf] + list(els[e0][1] if m['mark'] in OPEN else els[e1][1]); m['line'] = els[e0][2]
            m['word'] = els[e0][0] if m['mark'] in OPEN else els[e1][0]
            m['exact'] = difflib.SequenceMatcher(None, A[i0], WS[j]).ratio() >= 0.75
            m['image'] = os.path.join(W, 'crops', m['key'] + '_2.jpg'); crop(m, size, m['image'], EL); m['recrop'] = 'line'
        else:
            m['where'] = [L[0]] + m['where'][1:]; m['exact'] = False
            m['image'], m['image2'] = (os.path.join(W, 'crops', m['key'] + '_2%s.jpg' % x) for x in 'ab')
            halves(L[0], size, EL, (m['image'], m['image2'])); m['recrop'] = 'page'
        st['recrop ' + m['recrop']] += 1
        print('  ', m['key'], m['unit'], m['part'], m['mark'], m['check'], m['recrop'], R1.get(m['key'], {}).get('mark'), '|', m['before'][-25:], '|', m['after'][:25])
    S = []
    for uid, mk, k in (('P1.40', '‘', 0), ('P1.40', '’', 0)):
        s = U[uid]['text']; at = [o for o, c in enumerate(s) if c == mk][k]
        S.append({'unit': uid, 'part': 't', 'at': at, 'mark': mk, 'k': k, 'single': True})
    place(T, S, WS, POS, EL)
    for n, m in enumerate(S):
        m['key'] = 's%03d' % n; m['image'] = os.path.join(W, 'crops', m['key'] + '.jpg'); crop(m, size, m['image'], EL)
        print('  ', m['key'], m['unit'], m['mark'], m['k'], 'exact' if m['exact'] else 'no band', '|', m['before'][-25:], '|', m['after'][:25])
    json.dump(M + S, open(os.path.join(W, 'marks.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(dict(st), '; single marks', len(S))
    sys.exit()

if MODE == 'check':
    per = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    M = json.load(open(os.path.join(W, 'marks.json'), encoding='utf-8')); R = readings('out')
    todo = [item(m) for m in M if m.get('image')]
    miss = [x['key'] for x in todo if x['key'] not in R and not x['key'].startswith('s')]
    assert not miss, ('no first reading', miss[:10])
    chk = [x for x in todo if x['key'] not in R or R[x['key']]['mark'] != 'present']   # and the single marks (recrop): read once, here
    files = batches(chk, per, 'chk_in', 'c')
    print('first reading', collections.Counter(R[x['key']]['mark'] for x in todo if x['key'] in R), '; to check', len(chk), 'batches', len(files))
    sys.exit()

if MODE == 'apply':
    M = json.load(open(os.path.join(W, 'marks.json'), encoding='utf-8')); R1 = readings('out'); R2 = readings('chk_out')
    out, st = [], collections.Counter()
    for m in M:
        r1, r2 = R1.get(m['key']), R2.get(m['key'])
        if m.get('single'):   # read once, by Claude Opus (s001: Claude Sonnet's note at q011 says 1742 has one closing mark there)
            v, by = ({'absent': 'Moore', 'present': 'print'}.get((r2 or {}).get('mark'), 'unclear' if r2 else 'unread'), 'Claude Opus: %s' % (r2 or {}).get('mark', 'not read'))
            if v == 'print' and 'double' in r2.get('note', '').lower(): v = 'double'   # 1742 prints a double mark here: tob_data.py sets it
        elif m.get('ocr_seen') and not r1: v, by = 'print', 'the OCR reads the mark'
        elif not r1: v, by = 'unread', ''
        elif r1['mark'] == 'present': v, by = 'print', 'Claude Sonnet'
        elif not r2: v, by = 'unread', 'Claude Sonnet: %s; not checked' % r1['mark']
        elif r2['mark'] == 'present': v, by = 'print', 'Claude Sonnet: %s; Claude Opus: present' % r1['mark']
        elif r1['mark'] == r2['mark'] == 'absent': v, by = 'Moore', 'Claude Sonnet and Claude Opus: absent'
        elif r2['mark'] == 'absent': v, by = 'Moore', 'Claude Sonnet: %s; Claude Opus: absent' % r1['mark']
        else: v, by = 'unclear', 'Claude Sonnet: %s; Claude Opus: %s' % (r1['mark'], r2['mark'])
        st[v] += 1
        rec = {'unit': m['unit'], 'part': m['part'], 'mark': m['mark'], 'k': m['k'], 'context': m['before'][-25:] + m['mark'] + m['after'][:25],
               'before': m['before'][-25:], 'after': m['after'][:25],
               'leaf': m['where'][0] if m['where'] else None, 'verdict': v, 'by': by}
        notes = '; '.join(x for x in ((r1 or {}).get('note', ''), (r2 or {}).get('note', '')) if x)
        if notes: rec['note'] = notes
        out.append(rec)
    P = {'format': 'nle-quotes/1', 'edition': ED, 'description':
         "Each quotation mark of Moore's text read on the ECCO film of London 1742 (tools/transcription/tob_quotes.py). verdict: print (1742 has "
         "the mark), Moore (1742 has none: Moore supplies it; tools/transcription/tob_data.py drops it), double (a single mark of Moore's "
         "that 1742 prints double: tob_data.py sets it double), unclear (not settled: the mark stays), "
         "unread (not read: the mark stays). The single marks (‘ ’) were read only in P1.40; the other single marks are not compared. "
         "k: the index of the mark among the marks of its kind in the unit's text (t) or note (nK) "
         "of version 1.0 (before the drops); before and after: the text of 1.0 around the mark.",
         'marks': out}
    json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'provenance', 'quotes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(dict(st))
    smp = [m for m in M if m.get('sample')]
    print('OCR-confirmed marks read on the film:', len(smp), 'read as present by Claude Sonnet:', sum(1 for m in smp if R1.get(m['key'], {}).get('mark') == 'present'))
    KNOWN = {('P1.65', '“'), ('P1.66', '“'), ('P3.1.29', '“'), ('P3.3.18', '“'), ('P1.33', '”'), ('P1.43', '”'), ('P3.5.26', '”')}
    for m, r in zip(M, out):   # the sample of 2026-12-22: Moore's marks found then (the note of P3.4.23: its closing mark)
        if (m['unit'], m['mark']) in KNOWN or (m['unit'] == 'P3.4.23' and m['part'] != 't' and m['mark'] == '”'):
            print('  sample of 2026-12-22:', m['key'], m['unit'], m['part'], m['mark'], r['verdict'], '|', r['by'])
