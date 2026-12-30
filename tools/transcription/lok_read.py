# lok_read.py prepare: the page-image readings of the Locke edition (locke-two-treatises-1764), for lean readers (Read and Write
# only). Each item is a crop of the line or lines of a place, cut from the archive.org scan at w2400, the words the OCR read at the
# place (or the words either side of it) underlined in red. Model: tools/transcription/keq_ocrcheck.py.
#  P1 (READ_PROMPT_LOK.md), the 1764 print, copy J (John Carter Brown Library, lok_shared.COPIES):
#   - s or f: the XML words that no English text of the collection has and whose form with s for f (or f for s) they have
#     (qc.json sf), and the s/f differences between the XML and the keyed 1690 text (collation.json sf);
#   - votes: two or three copies' OCR agree on another reading (qc.json votes);
#   - non-words of the XML that fewer than two copies confirm (qc.json nonwords; the title page left out);
#   - the readings of the changes layer dated "in 1764": the 1764 text differs from 1690 and 1713 (and 1698) reads as 1690, so an
#     XML slip would stand there as a change of 1764.
#  P2 (GLYPH_PROMPT_LOK.md), the 1764 print, copy J: the Greek and Hebrew of I §§ 6, 25-27, which the XML gives in wrong letters.
#  P3 (READ_PROMPT_LOK.md), the other editions:
#   - 1690 (EEBO film): the 9 changes where both OCR copies of 1690 read as 1764, and a sample of 40 other changes: does the
#     keyed text of 1690 (EEBO-TCP A48901) give the print?
#   - 1694, 1698, 1713 (films): samples of 20, 30 and 15 changes whose date rests on the OCR verdict of that edition.
# Usage: python3 -I tools/transcription/lok_read.py prepare   -> work/locke/read/{crops,in,out}/, items.json, jobs_read.json
import collections, difflib, glob, html, json, os, random, re, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lok_shared as S

R = os.path.join(S.W, 'read'); CMD = sys.argv[1] if len(sys.argv) > 1 else ''
T = S.load(os.path.join(S.ROOT, 'editions', S.ED, 'text.json'))['units']; U = {u['id']: u for u in T}
QC = S.load(os.path.join(S.W, 'qc.json')); COL = S.load(os.path.join(S.W, 'collation.json'))
J = S.COPIES['J']['id']
PRINT = {J: '1764 (London: Millar and others), the John Carter Brown Library copy',
         S.EDS['1690']: 'first edition, 1690 (London: Awnsham Churchill), EEBO film',
         S.EDS['1694']: 'second edition, 1694, EEBO film', S.EDS['1698']: 'third edition, 1698, EEBO film',
         S.EDS['1713']: 'fourth edition, 1713, ECCO film'}
PER = 20   # crops a batch


def part_text(u, part): return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']


def wspans(t):
    """The words of lok_shared.words(t) with their spans in t: hyphens join (as words() joins them)."""
    keep = [k for k, ch in enumerate(t) if ch not in '-¬']
    t2 = ''.join(t[k] for k in keep)
    return [(w, keep[a], keep[b - 1] + 1) for w, a, b in S.word_spans(t2)]


def leaves_at(u, part, off):
    """The J leaves of a place: the page of the offset (from the page breaks of the unit), one either side; a note: all the
    leaves of its unit, one either side."""
    pages = u['pages']
    if part != 't': return list(range(pages[0]['leaf'] - 1, pages[-1]['leaf'] + 2))
    lf = pages[0]['leaf']
    for o, vol, scan, printed in u.get('pb', []):
        if o <= off: lf = next(p['leaf'] for p in pages if p['scan'] == scan)
    return [lf - 1, lf, lf + 1]


def locate(ident, leaves, before, target, after):
    """Find the context (before + target + after, folded words) in the OCR of the leaves: the offset that most of its longer words
    vote for, then a word alignment. Returns ([(leaf, element)] of the target, or of the words either side where the target has no
    OCR words; gap: True in that case), share of context words matched."""
    ws, pos = S.stream(ident, set(leaves))
    ctx = before + target + after; n = len(ctx)
    if not ws or not ctx: return [], False, 0
    at = {}
    for q, w in enumerate(ws): at.setdefault(w, []).append(q)
    votes = {}
    for k, w in enumerate(ctx):
        if len(w) < 4: continue
        for q in at.get(w, ()): votes[(q - k) // 3] = votes.get((q - k) // 3, 0) + 1
    if not votes: return [], False, 0
    off = max(votes, key=votes.get) * 3
    a = max(0, off - 6); b = min(len(ws), off + n + 6); win = ws[a:b]
    sm = difflib.SequenceMatcher(None, ctx, win, autojunk=False)
    t0, t1 = len(before), len(before) + len(target)
    hit = []; prev = nxt = None; matched = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal': matched += i2 - i1
        for i in range(i1, i2):
            j = j1 + (i - i1) if tag == 'equal' else (j1 + (i - i1) * max(0, j2 - j1) // max(1, i2 - i1) if j2 > j1 else None)
            if j is None: continue
            if t0 <= i < t1: hit.append(a + j)
            elif i < t0 and tag == 'equal': prev = a + j
            elif i >= t1 and tag == 'equal' and nxt is None: nxt = a + j
        if tag in ('replace', 'insert') and i1 <= t1 and i2 >= t0 and t1 > t0:
            hit += [a + j for j in range(j1, j2)]
    hit = sorted(set(hit)); gap = False
    if not hit:
        gap = True; hit = [q for q in (prev, nxt) if q is not None]
    return [pos[q] for q in hit], gap, matched / n


def fetch(ident, leaf):
    d = os.path.join(S.W, 'img', ident); os.makedirs(d, exist_ok=True)
    f = os.path.join(d, 'n%d.jpg' % leaf)
    if os.path.exists(f) and os.path.getsize(f) > 10000: return f
    url = 'https://archive.org/download/%s/page/n%d_w2400.jpg' % (ident, leaf)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=90) as r: data = r.read()
            open(f, 'wb').write(data); time.sleep(0.2); return f
        except Exception as e:
            print('retry', ident, leaf, e, flush=True); time.sleep(5 * (attempt + 1))
    raise SystemExit('failed %s %d' % (ident, leaf))


def crop_one(ident, leaf, els, out, above=1.2, below=1.0):
    """The lines of the elements, a line above and below, across the column the lines stand in; the elements underlined."""
    from PIL import Image, ImageDraw
    lf = S.leaf_lines(ident)[leaf]
    boxes = [lf['words'][e]['box'] for e in els]
    lines = [lf['lines'][lf['words'][e]['line']]['box'] for e in els]
    hs = sorted(L[3] - L[1] for L in (x['box'] for x in lf['lines'] if x['box'] and x['n'] >= 3))
    pitch = hs[len(hs) // 2] * 1.35 if hs else 60
    y0 = min(L[1] for L in lines) - above * pitch; y1 = max(L[3] for L in lines) + below * pitch
    wl = min(b[0] for b in boxes); wr = max(b[2] for b in boxes)
    near = [x['box'] for x in lf['lines'] if x['box'] and x['box'][3] > y0 and x['box'][1] < y1 and x['box'][2] > wl and x['box'][0] < wr]
    x0 = min(L[0] for L in near + lines); x1 = max(L[2] for L in near + lines); pad = 0.06 * (x1 - x0) + 20
    im = Image.open(fetch(ident, leaf)); s = im.width / lf['w']
    box = [max(0, int((x0 - pad) * s)), max(0, int(y0 * s)), min(im.width, int((x1 + pad) * s)), min(im.height, int(y1 * s))]
    c = im.crop(box).convert('RGB'); dr = ImageDraw.Draw(c)
    for (l, t, r, b) in boxes:
        y = int(b * s) - box[1] + 5
        dr.line([(int(l * s) - box[0], y), (int(r * s) - box[0], y)], fill=(220, 0, 0), width=4)
    if c.width > 1600: c = c.resize((1600, int(c.height * 1600 / c.width)), Image.LANCZOS)
    c.save(out, quality=88)


def crop(ident, at, out, **kw):
    from PIL import Image
    parts = []
    for leaf in sorted({L for L, _ in at}):
        f = out + '.%d.jpg' % leaf; crop_one(ident, leaf, [e for L, e in at if L == leaf], f, **kw); parts.append(f)
    if len(parts) == 1: os.replace(parts[0], out); return
    ims = [Image.open(f) for f in parts]; w = max(i.width for i in ims)
    c = Image.new('RGB', (w, sum(i.height for i in ims) + 16 * (len(ims) - 1)), (150, 150, 150)); y = 0
    for i in ims: c.paste(i, (0, y)); y += i.height + 16
    c.save(out, quality=88)
    for f in parts: os.remove(f)


def context(t, a, b, n=10):
    ws = wspans(t)
    i0 = next((k for k, w in enumerate(ws) if w[2] > a), len(ws)); i1 = next((k for k, w in enumerate(ws) if w[1] >= b), len(ws))
    before = [w for w, _, _ in ws[max(0, i0 - n):i0]]; target = [w for w, _, _ in ws[i0:i1]]; after = [w for w, _, _ in ws[i1:i1 + n]]
    lo = ws[max(0, i0 - n)][1] if ws and i0 else 0; hi = ws[min(len(ws), i1 + n) - 1][2] if ws else len(t)
    return before, target, after, (t[lo:a] + '⟦' + t[a:b] + '⟧' + t[b:hi]).strip()


def ix_span(t, ix, word):
    """The span of the words ix of lok_shared.words(t); checked against the word the QC gives."""
    ws = wspans(t); i1, i2 = ix
    if ' '.join(w for w, _, _ in ws[i1:i2]) != word: return None
    return ws[i1][1], ws[i2 - 1][2]


def p1_items():
    out = []; seen = set()
    def add(kind, unit, part, a, b, A, B, why):
        if (unit, part, a) in seen: return
        seen.add((unit, part, a)); out.append({'pass': 'P1', 'kind': kind, 'unit': unit, 'part': part, 'span': [a, b], 'A': A, 'B': B,
                                               'why': why, 'ident': J})
    for x in QC['sf']:
        add('sf', x['unit'], x['part'], x['span'][0], x['span'][1], x['text'], x['alt'][0], 'no English text of the collection has the word; it has "%s"' % x['alt'][0])
    for x in COL['sf']:
        add('sf', x['unit'], x['part'], x['span'][0], x['span'][1], x['xml'], x['tcp'], 'the keyed text of 1690 reads "%s"' % x['tcp'])
    for x in QC['votes'] + [y for y in QC['nonwords'] if y['unit'] != 'Tit']:
        t = part_text(U[x['unit']], x['part']); sp = ix_span(t, x['ix'], x['text'])
        if not sp: print('not placed', x['unit'], x['text']); continue
        if 'ocr' in x: B = x['ocr']; why = 'the OCR of %d copies reads "%s"' % (len(x['copies']), x['ocr'])
        else:
            rd = [v for v in x['reads'].values() if v != x['text']]
            B = max(set(rd), key=rd.count) if rd else ''; why = 'not a word of the collection; the OCR reads %s' % ', '.join('"%s"' % v for v in sorted(set(rd)))
        add('vote' if 'ocr' in x else 'nonword', x['unit'], x['part'], sp[0], sp[1], t[sp[0]:sp[1]], B, why)
    for x in COL['items']:
        if not x['type'].endswith('in 1764') or not x.get('at'): continue
        part, a, b = x['at'][0]
        add('c1764', x['unit'], part, a, b, part_text(U[x['unit']], part)[a:b], x.get('otherPassage', ''),
            '1690 reads "%s" and the films of 1698 and 1713 read as 1690 (OCR): a change of 1764 or a slip of the XML' % x.get('otherPassage', ''))
    return out


def p3_items():
    rnd = random.Random(1764); out = []
    items = [x for x in COL['items'] if x.get('at') and x.get('placed') and not x['type'].startswith(('title', 'note'))]
    doubt = [x for x in items if x.get('doubt')]
    rest = [x for x in items if not x.get('doubt')]
    pick = [('1690', x) for x in doubt] + [('1690', x) for x in rnd.sample(rest, 40)]
    for ed, k in (('1694', 20), ('1698', 30), ('1713', 15)):
        pool = [x for x in items if x['dating'].get(ed) in ('first', 'last') and x.get('leaves', {}).get(ed)]
        pick += [(ed, x) for x in rnd.sample(pool, k)]
    for ed, x in pick:
        part, a, b = x['at'][0]
        out.append({'pass': 'P3', 'kind': 'ed' + ed, 'unit': x['unit'], 'part': part, 'span': [a, b], 'A': part_text(U[x['unit']], part)[a:b],
                    'B': x.get('otherPassage', ''), 'id': x['id'], 'type': x['type'], 'ocr': x['dating'].get(ed) if ed != '1690' else None,
                    'ident': S.EDS[ed], 'leaf': (int(re.search(r'/n(\d+)/', x['otherLink']).group(1)) if ed == '1690' else x['leaves'][ed][1]),
                    'doubt': x.get('doubt', '')})
    return out


GLYPH = re.compile(r'[\u0370-\u03ff\u1f00-\u1fff\u0590-\u05ff]+(?:[\s,.;]+[\u0370-\u03ff\u1f00-\u1fff\u0590-\u05ff]+)*')


def p2_items():
    out = []
    for u in T:
        for m in GLYPH.finditer(u['text']):
            heb = bool(re.search(r'[\u0590-\u05ff]', m.group()))
            out.append({'pass': 'P2', 'kind': 'hebrew' if heb else 'greek', 'unit': u['id'], 'part': 't', 'span': [m.start(), m.end()],
                        'A': m.group(), 'B': '', 'ident': J})
    return out


def item_text(it):
    t = part_text(U[it['unit']], it['part'])
    where = 'section %s%s' % (it['unit'], ', in a note' if it['part'] != 't' else '')
    if it['pass'] == 'P2':
        script = 'Hebrew' if it['kind'] == 'hebrew' else 'Greek'
        return ('KEY %s (%s)\nIMAGE: %s\nPRINT: %s; %s; %s\nTEXT: %s\nIN QUESTION: the transcription has ⟦%s⟧ in wrong letters. Read '
                'the %s at the place letter by letter.\n' % (it['key'], script, it['image'], PRINT[it['ident']],
                'the red line marks the English words either side of the place' if it['gap'] else 'the red line marks the place', where,
                it['ctx'], it['A'], script))
    under = 'the red lines mark the words either side of the place' if it['gap'] else 'the red line marks the words the OCR read at the place'
    if it['pass'] == 'P1':
        q = 'A: ⟦%s⟧ (the transcription). B: ⟦%s⟧ (%s).' % (it['A'] or '(nothing)', it['B'] or '(nothing)', it['why'])
    else:
        q = ('A: ⟦%s⟧ (the 1764 text). B: ⟦%s⟧ (the keyed text of 1690). Which does this print read?' % (it['A'] or '(nothing)', it['B'] or '(nothing)'))
    return ('KEY %s\nIMAGE: %s\nPRINT: %s; %s; %s\nTEXT (1764): %s\nREADINGS: %s\n'
            % (it['key'], it['image'], PRINT[it['ident']], under, where, it['ctx'], q))


def write_batches(items, prefix, prompt, model, jobs):
    d_in = os.path.join(R, 'in'); d_out = os.path.join(R, 'out'); os.makedirs(d_in, exist_ok=True); os.makedirs(d_out, exist_ok=True)
    n = max(1, round(len(items) / PER)); size = -(-len(items) // n)
    for b in range(n):
        chunk = items[b * size:(b + 1) * size]
        if not chunk: continue
        name = '%s%02d' % (prefix, b + 1)
        fin = os.path.join(d_in, name + '.txt'); fout = os.path.join(d_out, name + '.json')
        with open(fin, 'w', encoding='utf-8') as f:
            f.write('BATCH %s: %d items\n\n' % (name, len(chunk)))
            for it in chunk: f.write(item_text(it) + '\n')
        jobs.append({'task': name, 'model': model, 'items': len(chunk), 'images': len(chunk), 'in': fin, 'out': fout,
                     'prompt': 'Read %s and follow it. Your batch: read %s and write %s.' % (prompt, fin, fout)})


if CMD == 'prepare':
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs(os.path.join(R, 'crops'), exist_ok=True)
    groups = [('r', p1_items()), ('g', p2_items()), ('e', p3_items())]
    allit = []; miss = []
    for prefix, items in groups:
        for k, it in enumerate(items, 1):
            it['key'] = '%s%03d' % (prefix, k)
            u = U[it['unit']]; t = part_text(u, it['part']); a, b = it['span']
            before, target, after, it['ctx'] = context(t, a, b)
            if it['pass'] == 'P3':
                leaves = [it['leaf'] - 1, it['leaf'], it['leaf'] + 1]
                tw = S.words(it['B']) if it['kind'] == 'ed1690' or it['ocr'] == 'first' else target
            else:
                leaves = leaves_at(u, it['part'], a); tw = [] if it['pass'] == 'P2' else target
            at, gap, share = locate(it['ident'], leaves, before, tw, after)
            it['at'] = at; it['gap'] = gap; it['share'] = round(share, 2)
            if not at or share < 0.3: miss.append((it['key'], it['unit'], it['A'], share)); continue
            it['image'] = os.path.join(R, 'crops', it['key'] + '.jpg')
        allit += items
    need = sorted({(it['ident'], L) for it in allit if it.get('image') for L, _ in it['at']})
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda x: fetch(*x), need))
    for it in allit:
        if it.get('image') and not os.path.exists(it['image']):
            kw = {'above': 1.5, 'below': 1.5} if it['pass'] == 'P2' else {}
            crop(it['ident'], it['at'], it['image'], **kw)
    jobs = []
    tp = os.path.join(S.ROOT, 'tools', 'transcription')
    write_batches([it for it in allit if it['pass'] == 'P1' and it.get('image')], 'r', os.path.join(tp, 'READ_PROMPT_LOK.md'), 'Claude Sonnet', jobs)
    write_batches([it for it in allit if it['pass'] == 'P2' and it.get('image')], 'g', os.path.join(tp, 'GLYPH_PROMPT_LOK.md'), 'Claude Opus', jobs)
    write_batches([it for it in allit if it['pass'] == 'P3' and it.get('image')], 'e', os.path.join(tp, 'READ_PROMPT_LOK.md'), 'Claude Sonnet', jobs)
    S.dump(allit, os.path.join(R, 'items.json')); S.dump(jobs, os.path.join(R, 'jobs_read.json'))
    print(len(allit), 'items', {p: sum(1 for it in allit if it['pass'] == p) for p in ('P1', 'P2', 'P3')}, 'not placed', len(miss))
    for m in miss: print('  not placed', m)
    print(len(jobs), 'batches', [(j['task'], j['items']) for j in jobs])


# ---------- check: Claude Opus reads again the places where the first reading (Claude Sonnet) disagrees with the text ----------
# lok_read.py check: the 1764 places whose first reading is not A (the transcription), and the places on the other films whose
# first reading is not what the collation expects (1690: the keyed text, B; 1694-1713: the OCR verdict, B for "first", A for
# "last"). RECROP: a place cut from the wrong leaf, cut again from the leaf given. Each item shows the first reading; the reader
# gives its own (CHECK_PROMPT_LOK.md). -> work/locke/read/check/in/kNN.txt, jobs_check.json
RECROP = {'r040': [55]}   # I § 35: the first crop showed the same quotation repeated at the head of § 37 (leaf 56)


def first_readings():
    V = {}
    for f in sorted(os.listdir(os.path.join(R, 'out'))):
        if f[0] in 're' and f.endswith('.json'):
            for v in S.load(os.path.join(R, 'out', f))['verdicts']: V[v['key']] = v
    return V


def expected(it):
    if it['pass'] == 'P1': return 'A'
    return 'B' if it['kind'] == 'ed1690' or it['ocr'] == 'first' else 'A'


if CMD == 'check':
    items = S.load(os.path.join(R, 'items.json')); V = first_readings(); todo = []
    for it in items:
        v = V.get(it['key'])
        if it['pass'] == 'P2' or not v: continue
        if it['key'] in RECROP:
            u = U[it['unit']]; t = part_text(u, it['part']); a, b = it['span']
            before, target, after, _ = context(t, a, b)
            it['at'], it['gap'], share = locate(it['ident'], RECROP[it['key']], before, target, after)
            it['image'] = os.path.join(R, 'crops', it['key'] + 'b.jpg'); crop(it['ident'], it['at'], it['image'])
        elif v['reads'] == expected(it): continue
        it['first'] = v; todo.append(it)
    d_in = os.path.join(R, 'check', 'in'); d_out = os.path.join(R, 'check', 'out'); os.makedirs(d_in, exist_ok=True); os.makedirs(d_out, exist_ok=True)
    n = max(1, round(len(todo) / PER)); size = -(-len(todo) // n); jobs = []
    for b in range(n):
        chunk = todo[b * size:(b + 1) * size]; name = 'k%02d' % (b + 1)
        fin = os.path.join(d_in, name + '.txt'); fout = os.path.join(d_out, name + '.json')
        with open(fin, 'w', encoding='utf-8') as f:
            f.write('BATCH %s: %d items\n\n' % (name, len(chunk)))
            for it in chunk:
                v = it['first']
                f.write(item_text(it) + 'FIRST READER: reads %s; print ⟦%s⟧%s\n\n' % (v['reads'], v.get('print', ''),
                        '; note: ' + v['note'] if v.get('note') else ''))
        jobs.append({'task': name, 'model': 'Claude Opus', 'items': len(chunk), 'images': len(chunk), 'in': fin, 'out': fout,
                     'prompt': 'Read %s and follow it. Your batch: read %s and write %s.'
                               % (os.path.join(S.ROOT, 'tools', 'transcription', 'CHECK_PROMPT_LOK.md'), fin, fout)})
    S.dump(todo, os.path.join(R, 'check', 'items.json')); S.dump(jobs, os.path.join(R, 'jobs_check.json'))
    print(len(todo), 'items', [(j['task'], j['items']) for j in jobs])


# ---------- merge: the second reading decides; -> work/locke/read/readings.json ----------
# lok_read.py merge: for every item read, the final verdict: the check of Claude Opus where there is one, else the first reading.
# readings.json: {key: {unit, kind, A, B, reads, print, by, agree}}. lok_data.py and lok_1690.py assert that each of their corrections
# rests on a final reading that supports it.
if CMD == 'merge':
    items = {it['key']: it for it in S.load(os.path.join(R, 'items.json'))}; V = first_readings(); C = {}
    for f in sorted(glob.glob(os.path.join(R, 'check', 'out', 'k*.json'))):
        for v in S.load(f)['verdicts']: C[v['key']] = v
    out = {}; st = collections.Counter()
    for k, it in items.items():
        if it['pass'] == 'P2': continue
        v = C.get(k) or V.get(k)
        if not v: st['not read'] += 1; continue
        by = 'Claude Opus (check)' if k in C else 'Claude Sonnet'
        out[k] = {'unit': it['unit'], 'kind': it['kind'], 'A': it['A'], 'B': it['B'], 'reads': v['reads'], 'print': v.get('print', ''), 'by': by}
        if k in C: out[k]['agree'] = C[k].get('agree'); st['checked, ' + ('agree' if C[k].get('agree') else 'differ')] += 1
        st[by] += 1
    S.dump(out, os.path.join(R, 'readings.json'))
    print(len(out), 'readings', dict(st))
