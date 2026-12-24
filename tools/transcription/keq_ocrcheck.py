# The places where archive.org's OCR of the films alone differs from the text of the Principles of Equity edition (printOnly in
# work/kames_equity/qc.json, tools/transcription/keq_qc.py: 480 places), read on the page images; and the first lines of the four
# pages that keq_data.py places on their leaves by the second OCR only (vol. I pp. 104, 108, 256; vol. II p. 1).
# Usage: python3 -I tools/transcription/keq_ocrcheck.py work/kames_equity prepare
#        python3 -I tools/transcription/keq_ocrcheck.py work/kames_equity check     (after the first reading)
#        python3 -I tools/transcription/keq_ocrcheck.py work/kames_equity apply     (after the check)
# prepare: the leaves are fetched from archive.org at half size (w2400; the djvu coordinates are of the full image) into
# work/kames_equity/j11/film_<vol>/; each place is cut out as the line that holds it with a line above and below, the words of
# the OCR at the place (or the words either side of a gap) underlined in red, into j11/crops/; a page item is the head of the
# page with its first lines (the whole page for vol. II, p. 1). Writes j11/items.json, the batches j11/in/rNN.txt (Claude
# Sonnet, tools/transcription/OCRCHECK_PROMPT_KEQ.md) and j11/jobs_read.json.
# check: every item a first reader found to differ from the text, could not read, or whose line does not show the text's words,
# every 23rd place the first reader found the same as the text, and the places in DOUBT and ALSO (below), go to a second reader
# (Claude Opus, OCRCHECK2_PROMPT_KEQ.md): j11/in2/cNN.txt, j11/check.json and j11/jobs_check.json. The labels of the contents
# (label_only) do not.
# apply: j11/result.json, one verdict per item: the second reader's where there is one, else the first reader's. A place in the
# contents where the print has the numeral without the CHAP., SECT. or ART. of the text is final 'label': Lobban's labels stay.
import collections, difflib, html, json, os, re, sys, time, urllib.request

D = os.path.abspath(sys.argv[1]); CMD = sys.argv[2]
J = os.path.join(D, 'j11'); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FILMS = {'1767': 'bim_eighteenth-century_principles-of-equity_kames-henry-home-lord_1767',
         'I': 'bim_eighteenth-century_principles-of-equity-th_kames-henry-home-lord_1778_1',
         'II': 'bim_eighteenth-century_principles-of-equity-th_kames-henry-home-lord_1778_2'}
PAGES = [('I', '104'), ('I', '108'), ('I', '256'), ('II', '1')]   # placed by the second OCR only (keq_data.py)
PER = 40   # items a batch


def fold(t):
    return t.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")


def plain(h):
    h = re.sub(r'<span class="pb"[^>]*>[^<]*</span>', '', h)
    h = h.replace('<span class="para"></span>', ' ')
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()


def tidy(t): return re.sub(r'\s+([,.;:?!)])', r'\1', t).replace('( ', '(')


def word_spans(t):
    """The words of keq_qc.words(t), each with its span in t."""
    f = []; src = []
    for k, ch in enumerate(t):
        g = fold(ch); f.append(g); src += [k] * len(g)
    f = ''.join(f)
    return [(m.group(), src[m.start()], src[m.end() - 1] + 1) for m in re.finditer(r'[a-z]+', f)]


def leaf_lines(name):
    """Per leaf: its size, and per WORD element (in order) its box (l, t, r, b) and line number."""
    x = open(os.path.join(D, 'ia', name + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = []
    for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
        w, h = (int(v) for v in re.search(r'width="(\d+)" height="(\d+)"', p).groups())
        words = []; lines = []
        for li, L in enumerate(re.findall(r'<LINE[^>]*>(.*?)</LINE>', p, re.S)):
            box = None; n = 0
            for c, t in re.findall(r'<WORD coords="([\d,]+)"[^>]*>([^<]*)</WORD>', L):
                l, b, r, tp = (int(v) for v in c.split(','))
                words.append({'box': (l, tp, r, b), 'line': li, 'text': html.unescape(t)})
                box = (l, tp, r, b) if box is None else (min(box[0], l), min(box[1], tp), max(box[2], r), max(box[3], b)); n += 1
            lines.append({'box': box, 'n': n})
        out.append({'w': w, 'h': h, 'words': words, 'lines': lines})
    return out


def block(lf):
    """The text block of a leaf: the left and right edges of its full lines, the line pitch, the top and bottom lines."""
    full = [L['box'] for L in lf['lines'] if L['box'] and L['n'] >= 4]
    if not full: return None
    ls = sorted(b[0] for b in full); rs = sorted(b[2] for b in full)
    left, right = ls[len(ls) // 10], rs[-1 - len(rs) // 10]
    tops = sorted(b[1] for b in full)
    pitch = sorted(b - a for a, b in zip(tops, tops[1:]) if b - a > 20)
    pitch = pitch[len(pitch) // 2] if pitch else 250
    real = [k for k, L in enumerate(lf['lines']) if L['box'] and L['box'][2] - L['box'][0] > (right - left) * 0.08]
    top = min(real, key=lambda k: lf['lines'][k]['box'][1]) if real else None
    bot = max(real, key=lambda k: lf['lines'][k]['box'][3]) if real else None
    return {'left': left, 'right': right, 'pitch': pitch, 'top': top, 'bot': bot}


def fetch(vol, leaf):
    """The leaf at w2400: from j11/film_<vol>/ if fetched for the places, else into j11/stops/film_<vol>/ (the stops reading)."""
    for sub in ('', 'stops'):
        f = os.path.join(J, sub, 'film_%s' % vol, 'n%d.jpg' % leaf)
        if os.path.exists(f) and os.path.getsize(f) > 10000: return f
    d = os.path.join(J, 'stops' if CMD.startswith('stops') else '', 'film_%s' % vol); os.makedirs(d, exist_ok=True)
    f = os.path.join(d, 'n%d.jpg' % leaf)
    url = 'https://archive.org/download/%s/page/n%d_w2400.jpg' % (FILMS[vol], leaf)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=90) as r: data = r.read()
            open(f, 'wb').write(data); time.sleep(0.2); return f
        except Exception as e:
            print('retry', vol, leaf, e, flush=True); time.sleep(5 * (attempt + 1))
    raise SystemExit('failed %s %d' % (vol, leaf))


def crop(vol, leaf, lf, y0, y1, marks, out, x0=None, x1=None):
    """Cut rows y0..y1 (full-size coordinates) across the text block; underline the boxes in marks in red."""
    from PIL import Image, ImageDraw
    im = Image.open(fetch(vol, leaf)); s = im.width / lf['w']
    bl = block(lf)
    x0 = bl['left'] - 120 if x0 is None else x0; x1 = bl['right'] + 120 if x1 is None else x1
    box = [max(0, int(x0 * s)), max(0, int(y0 * s)), min(im.width, int(x1 * s)), min(im.height, int(y1 * s))]
    c = im.crop(box).convert('RGB'); dr = ImageDraw.Draw(c)
    for (l, t, r, b) in marks:
        y = int(b * s) - box[1] + 5
        dr.line([(int(l * s) - box[0], y), (int(r * s) - box[0], y)], fill=(220, 0, 0), width=4)
    if c.width > 1600: c = c.resize((1600, int(c.height * 1600 / c.width)), Image.LANCZOS)
    c.save(out, quality=85)


def load_items():
    QC = json.load(open(os.path.join(D, 'qc.json'), encoding='utf-8'))
    DATA = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
    SEC = {s['id']: s for s in DATA['sections']}
    LL = {v: leaf_lines(n) for v, n in FILMS.items()}
    items = []
    for k, it in enumerate(QC['printOnly'], 1):
        s = SEC[it['unit']]; h = s['html'] if it['part'] == 't' else s['notes'][int(it['part'][1:])]['html']
        t = plain(h); ws = word_spans(t); i1, i2 = it['ix']
        assert ' '.join(w for w, _, _ in ws[i1:i2]) == it['C'], (it, ws[i1:i2])
        a = ws[i1][1] if i1 < i2 else (ws[i1 - 1][2] if i1 else 0)
        b = ws[i2 - 1][2] if i1 < i2 else a
        lo = ws[max(0, i1 - 12)][1] if ws else 0; hi = ws[min(len(ws), i2 + 12) - 1][2] if ws else len(t)
        place = tidy(t[a:b]) if i1 < i2 else ''
        ctx = (t[lo:a] + '⟦' + t[a:b] + '⟧' + t[b:hi]).strip()
        vol = it['vol']; leaf = it['at'][0][0] if it['at'] else None
        rec = {'key': 'o%03d' % k, 'kind': 'place', 'unit': it['unit'], 'part': it['part'], 'C': it['C'], 'W': it['W'], 'by': it['by'],
               'xml': place, 'ctx': ctx, 'vol': vol, 'gap': it['gap'], 'at': it['at']}
        items.append(rec)
    return items, LL, SEC, DATA




def place_crop(it, LL, out):
    """The line or lines of the place, a line above and below; two leaves (a gap at a page break) are stacked."""
    from PIL import Image
    parts = []
    for leaf in sorted({L for L, _ in it['at']}):
        lf = LL[it['vol']][leaf]; bl = block(lf); es = [e for L, ee in it['at'] if L == leaf for e in ee]
        marks = [lf['words'][e]['box'] for e in es]
        ys = []
        for e in es:
            lb = lf['lines'][lf['words'][e]['line']]['box']; wb = lf['words'][e]['box']
            ys.append(lb if lb[3] - lb[1] < 1.6 * bl['pitch'] else wb)
        y0 = min(b[1] for b in ys) - 1.15 * bl['pitch']; y1 = max(b[3] for b in ys) + 1.0 * bl['pitch']
        f = out + '.%d.jpg' % leaf
        crop(it['vol'], leaf, lf, y0, y1, marks, f); parts.append(f)
    if len(parts) == 1: os.replace(parts[0], out); return
    ims = [Image.open(f) for f in parts]; w = max(i.width for i in ims)
    c = Image.new('RGB', (w, sum(i.height for i in ims) + 16 * (len(ims) - 1)), (150, 150, 150)); y = 0
    for i in ims: c.paste(i, (0, y)); y += i.height + 16
    c.save(out, quality=85)
    for f in parts: os.remove(f)


def page_crop(vol, leaf, printed, LL, out):
    """The head of a page and its first lines; the whole page for the first page of a volume. The OCR of these leaves is noise:
    the text block is taken from the leaf before."""
    from PIL import Image
    lf = LL[vol][leaf]; nb = LL[vol][leaf - 1]; bl = block(nb)
    if printed == '1':
        im = Image.open(fetch(vol, leaf)).convert('RGB'); im = im.resize((1200, int(im.height * 1200 / im.width)), Image.LANCZOS)
        im.save(out, quality=85); return
    top = nb['lines'][bl['top']]['box'][1]
    crop(vol, leaf, lf, top - 2.5 * bl['pitch'], top + 4.5 * bl['pitch'], [], out, 0, lf['w'])


def write_batches(items, folder, prefix, per, prompt, model, jobs):
    os.makedirs(os.path.join(J, folder), exist_ok=True); os.makedirs(os.path.join(J, folder.replace('in', 'out')), exist_ok=True)
    n = max(1, round(len(items) / per)); size = -(-len(items) // n)
    out = []
    for b in range(n):
        chunk = items[b * size:(b + 1) * size]
        if not chunk: continue
        name = '%s%02d' % (prefix, b + 1)
        fin = os.path.join(J, folder, name + '.txt'); fout = os.path.join(J, folder.replace('in', 'out'), name + '.json')
        with open(fin, 'w', encoding='utf-8') as f:
            f.write('BATCH %s: %d items\n\n' % (name, len(chunk)))
            for it in chunk: f.write(it['_text'] + '\n')
        out.append({'agent': b + 1, 'model': model, 'batch': name, 'items': len(chunk), 'images': len(chunk),
                    'in': fin, 'out': fout,
                    'prompt': 'Read %s and follow it. Your batch: read %s and write %s.' % (prompt, fin, fout)})
    json.dump(out, open(os.path.join(J, jobs), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return out


def item_text(it):
    if it['kind'] == 'page':
        what = ('the heading of the page and the first line of the text under it' if it['printed'] == '1'
                else 'the head line (page number and running title) and the first line of the text under it')
        return ('KEY %s (page)\nIMAGE: %s\nVOLUME %s, PAGE %s. Give: %s.\nTEXT: the page should begin: "%s"\n'
                % (it['key'], it['image'], it['vol'], it['printed'], what, it['first']))
    film = {'1767': 'second edition, 1767', 'I': '1778, vol. I', 'II': '1778, vol. II'}[it['vol']]
    ocr = it['W'] if it['W'] else '(nothing)'
    q = 'the text has ⟦%s⟧ where the OCR reads ⟦%s⟧' % (it['xml'] or '(nothing)', ocr)
    under = ('the red lines mark the words either side of the place' if it['gap'] else 'the red line marks the words the OCR read at the place')
    return ('KEY %s\nIMAGE: %s\nPRINT: %s; %s%s\nTEXT: %s\nIN QUESTION: %s.\n'
            % (it['key'], it['image'], film, under, '; in a note' if it['part'] != 't' else '', it['ctx'], q))


if CMD == 'prepare':
    items, LL, SEC, DATA = load_items()
    os.makedirs(os.path.join(J, 'crops'), exist_ok=True)
    from concurrent.futures import ThreadPoolExecutor
    need = sorted({(it['vol'], L) for it in items for L, _ in it['at']})
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda x: fetch(*x), need))
    for it in items:
        it['image'] = os.path.join(J, 'crops', it['key'] + '.jpg')
        if not os.path.exists(it['image']): place_crop(it, LL, it['image'])
    first = {}
    for s in DATA['sections']:
        for k, pg in enumerate(s['pages']):
            first.setdefault((pg['vol'], pg['printed']), (s, k))
    for n, (vol, pg) in enumerate(PAGES, 1):
        s, k = first[(vol, pg)]
        h = s['html']; m = re.search(r'<span class="pb" data-pg="%s:%d"> p\. %s </span>' % (vol, s['pages'][k]['scan'], pg), h)
        t = plain(h[m.end():] if m else h)
        it = {'key': 'p%d' % n, 'kind': 'page', 'unit': s['id'], 'vol': vol, 'printed': pg, 'leaf': s['pages'][k]['leaf'],
              'first': ' '.join(t.split()[:14]) + ' …', 'image': os.path.join(J, 'crops', 'p%d.jpg' % n)}
        if not os.path.exists(it['image']): page_crop(vol, it['leaf'], pg, LL, it['image'])
        items.append(it)
    for it in items: it['_text'] = item_text(it)
    jobs = write_batches(items, 'in', 'r', PER, os.path.join(ROOT, 'tools', 'transcription', 'OCRCHECK_PROMPT_KEQ.md'),
                         'Claude Sonnet', 'jobs_read.json')
    json.dump([{k: v for k, v in it.items() if k != '_text'} for it in items], open(os.path.join(J, 'items.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(len(items), 'items;', len(jobs), 'batches', [j['items'] for j in jobs])


def norm_words(t):
    return re.findall(r'[a-z]+', fold(t).replace('ſ', 's'))


def verdicts(folder):
    out = {}
    for f in sorted(os.listdir(os.path.join(J, folder))):
        if not f.endswith('.json'): continue
        try: v = json.load(open(os.path.join(J, folder, f), encoding='utf-8'))
        except Exception as e: print('unreadable', f, e); continue
        for x in v.get('verdicts', []): out[x.get('key')] = x
    return out


def line_shows(it, v):
    """The first reader's line holds the text's words at the place (for a place where the text has words)."""
    w = norm_words(it['xml']); L = norm_words(v.get('line', ''))
    if not w: return True
    return any(L[k:k + len(w)] == w for k in range(len(L) - len(w) + 1))


SAMPLE = 23   # every 23rd place the first reader found the same as the text goes to the second reader as well
# Places the first readers doubted, or where they saw a stop near the place that differs from the text (the OCR comparison is of
# words only): these go to the second reader too. ALSO asks for the stop; RECROP cuts a new image (vol, leaf, the WORD elements
# to underline, rows y0..y1 of the full image) where the first crop missed the place.
DOUBT = {'o235': 'the first reader found the f of "of" badly broken: "of" or "or"',
         'o247': 'the first crop cut the left edge and missed the line above; the OCR\'s "if" is a speck in the margin'}
ALSO = {'o200': ('agreement', 'He', '?'), 'o289': ('deceased', 'and', ':'), 'o354': ('proprietor', 'takes', ',')}
RECROP = {'o247': ('I', 391, [152, 154], 5550, 6200)}


def label_only(it, v):
    """A place in the contents where the print has only the numeral and the text adds CHAP., SECT. or ART. The edition keeps
    Lobban's labels of the contents (provenance/PLAN.md), so these are settled by the first reading."""
    if not it['unit'].startswith('Cn') or v.get('print') != 'differs': return False
    seen = set(norm_words(v.get('reads', '')))
    rest = [w for w in norm_words(it['xml']) if w not in seen and not re.fullmatch('[ivxl]+', w)]
    return bool(rest) and all(w in ('chap', 'sect', 'art') for w in rest)


if CMD == 'check':
    items = json.load(open(os.path.join(J, 'items.json'), encoding='utf-8')); V1 = verdicts('out')
    todo = []; n_same = 0; n_label = 0
    for it in items:
        v = V1.get(it['key'])
        why = None
        if v is None: why = 'no first reading'
        elif label_only(it, v): n_label += 1
        elif v.get('print') != 'same': why = v.get('print')
        elif it['kind'] == 'place' and not line_shows(it, v): why = 'line'
        elif it['key'] in DOUBT: why = 'doubt'
        elif it['key'] in ALSO: why = 'stop'
        elif it['kind'] == 'place':
            n_same += 1
            if n_same % SAMPLE == 0: why = 'sample'
        if why:
            if it['key'] in RECROP:
                vol, leaf, es, y0, y1 = RECROP[it['key']]; lf = leaf_lines(FILMS[vol])[leaf]
                it['image'] = os.path.join(J, 'crops', it['key'] + 'b.jpg'); it['gap'] = True
                crop(vol, leaf, lf, y0, y1, [lf['words'][e]['box'] for e in es], it['image'])
            first = ('FIRST READER: print %s; reads "%s"; line "%s"%s' % (v.get('print'), v.get('reads', ''), v.get('line', ''),
                     '; note: ' + v['note'] if v.get('note') else '')) if v else 'FIRST READER: none'
            it['_text'] = item_text(it).rstrip('\n') + '\n' + first + '\n'
            if it['key'] in DOUBT: it['_text'] += 'DOUBT: %s.\n' % DOUBT[it['key']]
            if it['key'] in ALSO:
                a, b, stop = ALSO[it['key']]
                it['_text'] += ('ALSO: the stop between "%s" and "%s", near the place: the text has "%s"; the first reader saw otherwise.\n'
                                % (a, b, stop))
            it['why'] = why; todo.append(it)
    print('to check', len(todo), collections.Counter(i['why'] for i in todo), '; labels of the contents, kept:', n_label)
    write_batches(todo, 'in2', 'c', 25, os.path.join(ROOT, 'tools', 'transcription', 'OCRCHECK2_PROMPT_KEQ.md'), 'Claude Opus', 'jobs_check.json')
    json.dump([{'key': i['key'], 'why': i['why']} for i in todo], open(os.path.join(J, 'check.json'), 'w', encoding='utf-8'), indent=1)


if CMD == 'apply':
    items = json.load(open(os.path.join(J, 'items.json'), encoding='utf-8')); V1 = verdicts('out'); V2 = verdicts('out2')
    chk = {c['key']: c['why'] for c in json.load(open(os.path.join(J, 'check.json'), encoding='utf-8'))}
    res = []
    for it in items:
        v1 = V1.get(it['key']); v2 = V2.get(it['key'])
        if it['key'] in chk:
            assert v2, ('no second reading', it['key'])
            final = {'text': 'same', 'reader': (v1 or {}).get('print'), 'other': 'differs', 'unclear': 'unclear'}[v2['print']]
            reads = v2.get('reads', '') if v2['print'] == 'other' else (v1 or {}).get('reads', '') if v2['print'] == 'reader' else ''
            by = 'Claude Opus (%s)' % chk[it['key']]
        else:
            final = 'label' if label_only(it, v1) else v1['print']; reads = v1.get('reads', ''); by = 'Claude Sonnet'
        r = {k: it[k] for k in ('key', 'kind', 'unit') if k in it}
        r.update({'final': final, 'reads': reads, 'by': by, 'line1': (v1 or {}).get('line', ''), 'note1': (v1 or {}).get('note', ''),
                  'line2': (v2 or {}).get('line', ''), 'note2': (v2 or {}).get('note', '')})
        if it['key'] in ALSO: r['also'] = {'ask': ALSO[it['key']], 'print': (v2 or {}).get('also', '')}
        if it['kind'] == 'place': r.update({'part': it['part'], 'xml': it['xml'], 'ocr': it['W'], 'ctx': it['ctx']})
        else: r.update({'vol': it['vol'], 'printed': it['printed'], 'leaf': it['leaf']})
        res.append(r)
    json.dump(res, open(os.path.join(J, 'result.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(collections.Counter((r['kind'], r['final']) for r in res))
    for r in res:
        if 'also' in r: print(r['key'], r['unit'], 'stop', r['also'])
        if r['final'] not in ('same', 'label'): print(r['key'], r['unit'], r.get('part', ''), repr(r.get('xml')), '->', repr(r['reads']), '|', r.get('ctx', r.get('printed')), '|', r['by'], r['note1'], r['note2'])


# The stops: the places where the stop of the text (, ; : . ? ! or none) between two words differs from what both OCRs read, or where
# the two OCRs read two other stops (work/kames_equity/punct.json, tools/transcription/keq_punct.py). Two classes are left out: no
# stop in the text where both OCRs read a full stop (specks), and a full stop in the text where both read a comma (this fount's full
# stop); a sample of 8 read on the page images held no difference. The three stops the second reading of the places settled
# (o200, o289, o354) are left out too.
#        python3 -I tools/transcription/keq_ocrcheck.py work/kames_equity stops-prepare
#        python3 -I tools/transcription/keq_ocrcheck.py work/kames_equity stops-check   (after the first reading)
#        python3 -I tools/transcription/keq_ocrcheck.py work/kames_equity stops-apply   (after the check)
# Files under j11/stops/: crops/, in/ and out/ (Claude Sonnet, STOPS_PROMPT_KEQ.md), in2/ and out2/ (Claude Opus,
# STOPS2_PROMPT_KEQ.md), items.json, check.json, jobs_read.json, jobs_check.json, result.json.
NOISE = {('', '.'), ('.', ',')}
SETTLED = {('I1c4.4.8', 'agreement'), ('I1c8.2.4', 'deceased'), ('IIIc4.2', 'proprietor')}
SJ = os.path.join(J, 'stops')
NAMES = {',': 'a comma', ';': 'a semicolon', ':': 'a colon', '.': 'a full stop', '?': 'a question mark', '!': 'an exclamation mark',
         '': 'no stop'}


def stop_text(it):
    film = {'1767': 'second edition, 1767', 'I': '1778, vol. I', 'II': '1778, vol. II'}[it['vol']]
    a, b = it['words']
    return ('KEY %s\nIMAGE: %s\nPRINT: %s; the red lines mark "%s" and "%s"%s\nTEXT: %s\nIN QUESTION: the stop between "%s" and "%s": '
            'the text has %s.\n' % (it['key'], it['image'], film, a, b, '; in a note' if it['part'] != 't' else '', it['ctx'], a, b,
                                     NAMES[it['text']]))


def stop_read(it, reads):
    """The stop the reader's transcription has between the two words: None if the two words are not found in it."""
    a, b = (re.findall(r'[a-z]+', fold(x)) for x in it['words'])
    t = fold(reads).replace('ſ', 's')
    ma = None
    for m in re.finditer(r'[a-z]+', t):
        if ma is not None and m.group() == b[0]:
            gap = t[ma:m.start()]
            return next((c for c in reversed(gap) if c in ',;:.?!'), '')
        ma = m.end() if m.group() == a[-1] else None
    return None


if CMD == 'stops-prepare':
    PJ = json.load(open(os.path.join(D, 'punct.json'), encoding='utf-8'))
    rows = [r for r in PJ['rows'] if (r['text'], r['ocr']) not in NOISE] + PJ['split']
    rows = [r for r in rows if (r['unit'], r['words'][0]) not in SETTLED]
    rows.sort(key=lambda r: ({'1767': 0, 'I': 1, 'II': 2}[r['vol']], r['at'][0][0], r['at'][0][1]))
    LL = {v: leaf_lines(n) for v, n in FILMS.items()}
    os.makedirs(os.path.join(SJ, 'crops'), exist_ok=True)
    from concurrent.futures import ThreadPoolExecutor
    need = sorted({(r['vol'], L) for r in rows for L, _ in r['at']})
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda x: fetch(*x), need))
    items = []
    for k, r in enumerate(rows, 1):
        it = {'key': 's%03d' % k, 'kind': 'stop', 'unit': r['unit'], 'part': r['part'], 'vol': r['vol'], 'i': r['i'], 'words': r['words'],
              'text': r['text'], 'ocr': [r['ocr'], r['ocr2']], 'class': r['kind'], 'ctx': r['ctx'], 'at': r['at'],
              'image': os.path.join(SJ, 'crops', 's%03d.jpg' % k)}
        if not os.path.exists(it['image']): place_crop(it, LL, it['image'])
        it['_text'] = stop_text(it); items.append(it)
    write_batches(items, 'stops/in', 'r', PER, os.path.join(ROOT, 'tools', 'transcription', 'STOPS_PROMPT_KEQ.md'), 'Claude Sonnet',
                  'stops/jobs_read.json')
    json.dump([{k: v for k, v in it.items() if k != '_text'} for it in items], open(os.path.join(SJ, 'items.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(len(items), 'stops;', collections.Counter(it['class'] for it in items), len(need), 'leaves')


if CMD == 'stops-check':
    items = json.load(open(os.path.join(SJ, 'items.json'), encoding='utf-8')); V1 = verdicts('stops/out')
    todo = []; n_same = 0
    for it in items:
        v = V1.get(it['key']); why = None
        got = stop_read(it, v.get('reads', '')) if v else None
        if v is None: why = 'no first reading'
        elif v.get('print') != 'same': why = v.get('print')
        elif got is not None and got != it['text']: why = 'reads'
        else:
            n_same += 1
            if n_same % SAMPLE == 0: why = 'sample'
        if why:
            first = ('FIRST READER: print %s; reads "%s"%s' % (v.get('print'), v.get('reads', ''), '; note: ' + v['note'] if v.get('note') else '')
                     if v else 'FIRST READER: none')
            it['_text'] = stop_text(it).rstrip('\n') + '\n' + first + '\n'; it['why'] = why; todo.append(it)
    print('to check', len(todo), collections.Counter(i['why'] for i in todo))
    write_batches(todo, 'stops/in2', 'c', 25, os.path.join(ROOT, 'tools', 'transcription', 'STOPS2_PROMPT_KEQ.md'), 'Claude Opus',
                  'stops/jobs_check.json')
    json.dump([{'key': i['key'], 'why': i['why']} for i in todo], open(os.path.join(SJ, 'check.json'), 'w', encoding='utf-8'), indent=1)


if CMD == 'stops-apply':
    items = json.load(open(os.path.join(SJ, 'items.json'), encoding='utf-8')); V1 = verdicts('stops/out'); V2 = verdicts('stops/out2')
    chk = {c['key']: c['why'] for c in json.load(open(os.path.join(SJ, 'check.json'), encoding='utf-8'))}
    res = []
    for it in items:
        v1 = V1.get(it['key']); v2 = V2.get(it['key'])
        if it['key'] in chk:
            assert v2, ('no second reading', it['key'])
            if v2['print'] == 'text': stop = it['text']
            elif v2['print'] == 'reader': stop = stop_read(it, v1.get('reads', ''))
            elif v2['print'] == 'other': stop = stop_read(it, v2.get('reads', ''))
            else: stop = None
            by = 'Claude Opus (%s)' % chk[it['key']]
        else:
            stop = it['text'] if v1['print'] == 'same' else None; by = 'Claude Sonnet'
        r = {k: it[k] for k in ('key', 'unit', 'part', 'vol', 'i', 'words', 'text', 'ocr', 'class', 'ctx')}
        r.update({'print': stop, 'by': by, 'reads1': (v1 or {}).get('reads', ''), 'note1': (v1 or {}).get('note', ''),
                  'v2': (v2 or {}).get('print'), 'reads2': (v2 or {}).get('reads', ''), 'note2': (v2 or {}).get('note', '')})
        res.append(r)
    json.dump(res, open(os.path.join(SJ, 'result.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(collections.Counter('unclear' if r['print'] is None else 'same' if r['print'] == r['text'] else 'differs' for r in res))
    for r in res:
        if r['print'] != r['text']: print(r['key'], r['unit'], r['part'], r['words'], repr(r['text']), '->', repr(r['print']), '|', r['ctx'], '|', r['by'], r['note1'], r['note2'])


# The STOPS entries of keq_data.py for the stops of the print: (unit, old, new), old a stretch of the unit's html without tags or
# entities that holds the stop, unique in the unit and its notes. Written to j11/stops/stops_fix.txt for keq_data.py; a place where no
# such stretch is found is listed for a hand-made entry. ASIS: places left to such an entry (where the print differs in more
# than the stop).
ASIS = {'s016', 's208'}


def plain_map(h):
    """keq_punct.plain(h), with the index in h of each of its characters."""
    out = []; src = []; k = 0
    for m in re.finditer(r'<span class="pb"[^>]*>[^<]*</span>|<span class="para"></span>|<sup[^>]*>.*?</sup>|<[^>]+>|&[#\w]+;|.', h, re.S):
        g = m.group()
        if g.startswith('<span class="pb"'): continue
        if g == '<span class="para"></span>' or g.startswith('<sup'): out.append(' '); src.append(m.start()); continue
        if g.startswith('<'): continue
        t = html.unescape(g) if g.startswith('&') else g
        out.append(t); src += [m.start()] * len(t)
    return ''.join(out), src


def text_toks(t):
    f = []; src = []
    for k, ch in enumerate(t):
        g = fold(ch); f.append(g); src += [k] * len(g)
    f = ''.join(f); ms = list(re.finditer(r'[a-z]+', f))
    return [(src[m.start()], src[m.end() - 1] + 1) for m in ms]


if CMD == 'stops-apply':
    DATA = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8')); SEC = {s['id']: s for s in DATA['sections']}
    lines = []; hand = []
    for r in res:
        if r['print'] is None or r['print'] == r['text'] or r['key'] in ASIS: continue
        s = SEC[r['unit']]; parts = [s['html']] + [n['html'] for n in s['notes']]
        h = parts[0] if r['part'] == 't' else parts[int(r['part'][1:]) + 1]
        pt, mp = plain_map(h); sp = text_toks(pt); i = r['i']
        assert pt[sp[i][0]:sp[i][1]] == r['words'][0] and pt[sp[i + 1][0]:sp[i + 1][1]] == r['words'][1], (r['key'], pt[sp[i][0]:sp[i + 1][1]])
        b, c = sp[i][1], sp[i + 1][0]; X, Y = r['text'], r['print']
        if X:
            k = max(j for j in range(b, c) if pt[j] == X)
            assert h[mp[k]] == X, r['key']
            edit = (mp[k], mp[k] + 1, '' if (not Y or pt[k - 1] == Y) else Y)
        else:
            assert pt[b - 1] == h[mp[b - 1]], r['key']
            edit = (mp[b - 1] + 1, mp[b - 1] + 1, Y)
        done = None
        for back in range(1, 8):
            x0 = mp[sp[max(0, i - back)][0]]; x1 = mp[sp[i + 1][1] - 1] + 1
            old = h[x0:x1]
            if re.search(r'[<>&]', old): break
            if sum(p.count(old) for p in parts) == 1:
                new = h[x0:edit[0]] + edit[2] + h[edit[1]:x1]; done = (r['unit'], old, new); break
        if done: lines.append('    %r,  # %s' % (done, r['key']))
        else: hand.append((r['key'], r['unit'], r['part'], r['words'], X, Y, r['ctx']))
    open(os.path.join(SJ, 'stops_fix.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print(len(lines), 'entries written to stops_fix.txt;', len(hand), 'by hand')
    for x in hand: print('  hand', x)
