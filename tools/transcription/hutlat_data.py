# hutlat_data.py <VOL> <out data.json>: Hutcheson's Latin textbooks from the page transcription (texts/<edition>/<VOL>.json;
# work/tr/<VOL> before export) to a working-edition data.json for tools/convert_hutcheson_latin.py.
#  LOG78, Logicae compendium (Glasgow 1778): Tit (half-title and title); D.0 ... D.8 (the dissertation De philosophiae origine: the
#    opening, then its sects I-VIII); Prol (the Prolegomena); I.1 ... III.8 (the chapters of the three parts; Part I has no
#    chapter IV in the print); App.1 ... App.3 (the appendix De locis, fallaciis et methodo).
#  MET44, Synopsis metaphysicae (Glasgow 1744): Tit; Arg (Capitum argumenta); Err (the errata); I.1.0 ... III.5.k: part, chapter
#    and paragraph group. Group 0 is the text before the chapter's first side note; each side note opens a group, at the start of
#    the sentence it stands beside. The Roman numbers of the print stay in the text.
#  SOC56, De naturali hominum socialitate oratio inauguralis (Glasgow 1756): O.1 ... O.n, the paragraphs of the oration.
#  - Two-column passages (LOG78): the left column, then the right; a passage that runs over a page is joined, its page break in
#    the left column.
#  - Reading text: long s as s, line-end hyphens joined, the quotation marks the print sets at the line starts of a quotation
#    dropped, no space before a comma, colon, semicolon, question or exclamation mark; accents and italics as printed. Side notes
#    (MET44) as the unit's margin text. Headings go to the titles.
#  - MET44: pp. 119-120 are bound between pp. 110 and 111 (scans 119-120); the units follow the printed pages.
import sys, os, re, json, glob, collections, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
VOL, OUT = sys.argv[1], sys.argv[2]
TID = {'LOG78': 'hutcheson-logicae-compendium-1778', 'MET44': 'hutcheson-synopsis-metaphysicae-1744',
       'SOC56': 'hutcheson-de-socialitate-1756'}[VOL]
IA = {'LOG78': 'bim_eighteenth-century_logicae-compendium-prae_hutcheson-francis_1778',
      'MET44': 'bim_eighteenth-century_synopsis-metaphysicae-o_hutcheson-francis_1744',
      'SOC56': 'bim_eighteenth-century_de-naturali-hominum-soci_hutcheson-francis_1756'}[VOL]
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
def _helpers(fn, names):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)).read(); ns = {'re': re, 'html': html}
    for name in names:
        m = re.search(r'^def %s\(.*?(?=^\S)' % name, src, re.S | re.M); exec(m.group(0), ns)
    return [ns[k] for k in names]
esc, _reading, balance = _helpers('off73_data.py', ('esc', 'reading', 'balance'))
flat_i, = _helpers('car24_data.py', ('flat_i',))
def reading(t):
    t = re.sub(r'(\w+)-\n<i>', r'<i>\1-\n', t); t = re.sub(r'-</i>\n(\w+)', r'-\n\1</i>', t)
    t = flat_i(_reading(t))
    t = re.sub(r'“\s+', '“', t); t = re.sub(r'\s+”', '”', t)
    t = re.sub(r' +([,:;?!])', r'\1', t)
    return re.sub(r'([,;:])(?=(?:<i>)?[A-Za-zæœÆŒ])', r'\1 ', t)
ROMAN = {v: i for i, v in enumerate('I II III IV V VI VII VIII IX X XI XII'.split(), 1)}
ROM = {i: v for v, i in ROMAN.items()}
problems = []
def pages():
    f = os.path.join(ROOT, 'texts', TID, VOL + '.json')
    P = json.load(open(f))['pages'] if os.path.exists(f) else [json.load(open(x)) for x in sorted(glob.glob(WORK + '/tr/%s/s*.json' % VOL))]
    P = sorted(P, key=lambda p: int(p['scan']))
    if VOL == 'MET44':   # pp. 119-120 (scans 119-120) after p. 118 (scan 128)
        moved = [p for p in P if int(p['scan']) in (119, 120)]; P = [p for p in P if int(p['scan']) not in (119, 120)]
        k = next(i for i, p in enumerate(P) if int(p['scan']) == 128); P[k + 1:k + 1] = moved
    # the printed page; a page of the numbered run without a number takes it in brackets; other pages the scan in brackets
    num = {int(p['scan']): int(p['page']) for p in P if (p.get('page') or '').strip().isdigit()}
    for p in P:
        s = int(p['scan']); pg = (p.get('page') or '').strip()
        if not pg:
            nb = [(t, n) for t, n in num.items() if 0 < abs(t - s) <= 2]
            pg = '[%d]' % (nb[0][1] - (nb[0][0] - s)) if nb and p.get('kind') == 'text' else '[%d]' % s
        p['_printed'] = pg
    return P
# ---------- the line stream: (scan, printed, line number, text); columns read left, then right ----------
MARKER = re.compile(r'<<([A-Z]+)(?: (\d+))?>>$')
def stream():
    P = [p for p in pages() if p.get('kind') != 'blank' or re.search(r'<<\w', p.get('body', ''))]
    out = []
    pend = None   # an open column passage: {'left': [...], 'right': [...]}
    for j, p in enumerate(P):
        s = int(p['scan']); pr = p['_printed']
        lines = p.get('body', '').rstrip().split('\n')
        nrm = lambda x: re.sub(r'<[^>]+>|\s', '', x).replace('ſ', 's')
        if len(lines) > 1 and p.get('catch') and nrm(lines[-1]) == nrm(p['catch']): lines = lines[:-1]; problems.append('scan %d: catchword in the body' % s)
        side = None
        for i, ln in enumerate(lines, 1):
            st = ln.strip(); rec = (s, pr, i, ln)
            if st == '<<COLS>>':
                if pend is None: pend = {'left': [], 'right': [], 'rscan': (s, pr)}
                side = 'left'; continue
            if st == '<<COL2>>': side = 'right'; continue
            if st == '<<COLEND>>':
                side = None
                rest = [x.strip() for x in lines[i:] if x.strip()]
                nxt = P[j + 1].get('body', '').strip().split('\n')[0].strip() if j + 1 < len(P) else ''
                if not rest and nxt == '<<COLS>>':
                    pend['rscan'] = (int(P[j + 1]['scan']), P[j + 1]['_printed']); continue   # runs over the page
                out.extend(pend['left'])
                out.extend((pend['rscan'][0], pend['rscan'][1], q[2], q[3]) for q in pend['right'])
                pend = None; continue
            if side: pend[side].append(rec); continue
            out.append(rec)
        # margins and notes of the page, keyed to its lines
        for m in p.get('margin') or []:
            out.append((s, pr, -int(m.get('line') or 1), {'margin': m['text']}))
        for nt in p.get('notes') or []:
            out.append((s, pr, -9999, {'note': nt}))
    return out
S = stream()
# side notes and footnotes go before the line they stand beside (MET44) or with the page (notes)
lines = []; extra = collections.defaultdict(list)
for r in S:
    if isinstance(r[3], dict): extra[r[0]].append(r)
    else: lines.append(r)
MARG = collections.defaultdict(list)   # (scan, line) -> side notes
for s, xs in extra.items():
    for r in xs:
        if 'margin' in r[3]: MARG[(s, -r[2])].append(r[3]['margin'])
NOTES = {s: [r[3]['note'] for r in xs if 'note' in r[3]] for s, xs in extra.items()}
# ---------- units ----------
blocks = collections.OrderedDict(); titles = {}; margins = collections.defaultdict(list); notes = collections.defaultdict(list)
def put(key, text, s, printed):
    x = blocks.setdefault(key, {'raw': [], 'pages': []})
    if not x['pages'] or x['pages'][-1]['scan'] != s:
        if x['raw']: x['raw'].append(('pb', VOL, s, printed))
        x['pages'].append({'vol': VOL, 'scan': s, 'printed': printed})
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][3] == s: x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, VOL, s)
    else: x['raw'].append(('t', text, VOL, s))
def heading(t):   # "DE\nDIVISIONIBUS APPREHENSIONIS." -> "De divisionibus apprehensionis"
    t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', reading(t.strip()))).strip().rstrip('.').strip()
    w = t.split(' ')
    if sum(1 for x in w if x.isupper() and len(x) > 1) * 2 >= len(w):   # capitals: the first word and a word after a stop capitalized
        w = [x if re.fullmatch(r'[IVXL]+[.,]?', x) else (x[0] + x[1:].lower() if (not k or w[k - 1].endswith('.')) else x.lower())
             for k, x in enumerate(w)]
    return ' '.join(w)
SENT = re.compile(r'[.?!:](?:</i>)?”?\)?\s+(?=(?:<i>)?“?(?:[A-ZÆŒ]|\d+\.\s))')
key = None; mode = None; head = None; quote = False; part = None; chap = 0; sect = 0; grp = 0; para = False; lastkey = None
def new(k, m='TEXT'):
    global key, mode, quote, para
    key = k; mode = m; quote = False; para = False
def structure(k, n, s, i):
    """a marker: returns True when it opens a heading"""
    global part, chap, sect, grp, head
    if VOL == 'LOG78':
        if k == 'DISS': new('D.0', 'HEAD'); head = 'D'; titles[head] = ''; sect = 0; return
        if k == 'LOGICA': new('Prol', 'HEAD'); head = 'Prol'; titles[head] = ''; return
        if k == 'PARS': part = ROM[n]; chap = 0; new(None, 'HEAD'); head = part; titles[head] = ''; return
        if k == 'CAP':
            new('%s.%d' % (part, n), 'HEAD'); head = key; titles[head] = ''
            if part != 'App' and n != chap + 1 and not (part == 'I' and n == 5 and chap == 3): problems.append('scan %d: %s after cap. %d' % (s, key, chap))
            chap = n; return
    if VOL == 'MET44':
        if k == 'ARGUMENTA': new('Arg', 'HEAD'); head = 'Arg'; titles[head] = ''; return
        if k == 'ERRATA': new('Err', 'HEAD'); head = 'Err'; titles[head] = ''; return
        if k == 'TEXTUS': new(None, 'HEAD'); head = 'Text'; titles[head] = ''; return
        if k == 'PARS': part = ROM[n]; chap = 0; grp = 0; new('%s.0.0' % part, 'HEAD'); head = part; titles[head] = ''; return
        if k == 'CAP':
            if n != chap + 1: problems.append('scan %d: %s cap. %d after cap. %d' % (s, part, n, chap))
            chap = n; grp = 0; new('%s.%d.0' % (part, n), 'HEAD'); head = '%s.%d' % (part, n); titles[head] = ''; return
    if VOL == 'SOC56':
        if k == 'ORATIO': new(None, 'HEAD'); head = 'O'; titles[head] = ''; sect = 0; return
    problems.append('scan %d line %d: marker %s %s not expected' % (s, i, k, n))
def cut_at(s, i):
    """where the side note beside line i of scan s opens its group: (line index in `lines`, char offset). The sentence start
    nearest to the start of line i, within three lines and inside the chapter; a paragraph start counts as a sentence start."""
    k = IDX[(s, i)]
    if k and MARKER.match(lines[k - 1][3].strip()): return k, 0                     # the first line of a paragraph
    lo, hi = k, k
    while lo > 0 and k - lo < 3 and not re.match(r'<<(?!P>>)', lines[lo - 1][3].strip()): lo -= 1
    while hi + 1 < len(lines) and hi - k < 2 and not re.match(r'<<(?!P>>)', lines[hi + 1][3].strip()): hi += 1
    pos = {}; acc = 0
    for q in range(lo, hi + 1): pos[q] = acc; acc += len(lines[q][3]) + 1
    cands = []   # (line, offset, penalty): a sentence or paragraph start; a clause after a semicolon or colon counts 150 characters more
    prevtext = None if lo == 0 or MARKER.match(lines[lo - 1][3].strip()) else lines[lo - 1][3]
    for q in range(lo, hi + 1):
        t = lines[q][3]
        if MARKER.match(t.strip()): prevtext = None; continue
        if prevtext is None or (re.search(r'[.?!](</i>)?”?\)?\s*$', prevtext) and re.match(r'\s*(<i>)?“?[A-ZÆŒ]', t)): cands.append((q, 0, 0))
        elif re.search(r'[;:](</i>)?”?\)?\s*$', prevtext): cands.append((q, 0, 150))
        cands += [(q, m.end(), 0) for m in SENT.finditer(t) if not re.search(r'(^|[\s(>])([IVXLC]+|\d+)$', t[:m.start()])]   # not a number's stop
        cands += [(q, m.end(), 150) for m in re.finditer(r'[;:](?:</i>)?”?\)?\s+(?=\S)', t)]
        prevtext = t
    if not cands:
        problems.append('scan %d line %d: side note opens a group inside a sentence' % (s, i)); return k, 0
    d = lambda c: pos[c[0]] + c[1] - pos[k]   # a start after the side note's line counts half again
    q, off, _ = min(cands, key=lambda c: ((-d(c) if d(c) < 0 else 1.5 * d(c)) + c[2], d(c)))
    if abs(pos[q] + off - pos[k]) > 80: problems.append('scan %d line %d: side note group opens %+d characters off its line' % (s, i, pos[q] + off - pos[k]))
    return q, off
IDX = {(r[0], r[2]): k for k, r in enumerate(lines)}
CUTS = {}   # line index -> [(offset, side notes)]
# side notes set high beside the lines before their paragraph, for want of room: (scan, line) -> the line of the paragraph
MOVE = {('MET44', 67, 2): 5}
for (s0, i0), ms in list(MARG.items()):
    if (VOL, s0, i0) in MOVE: MARG[(s0, MOVE[(VOL, s0, i0)])] = MARG.pop((s0, i0))
for (s, i), ms in sorted(MARG.items(), key=lambda kv: IDX.get(kv[0], 0)):
    if (s, i) not in IDX:
        near = [q for (sc, q) in IDX if sc == s]
        if not near: problems.append('scan %d: side note on a page with no text' % s); continue
        i = min(near, key=lambda q: abs(q - i)); problems.append('scan %d: side note line moved to %d' % (s, i))
    k, off = cut_at(s, i)
    CUTS.setdefault(k, []).append((off, ms))
first_scan = int(pages()[0]['scan'])
for k, (s, printed, i, ln) in enumerate(lines):
    st = ln.strip()
    if key is None and mode is None and s == first_scan and VOL != 'SOC56': new('Tit')
    m = MARKER.match(st)
    if m:
        kk, n = m.group(1), int(m.group(2)) if m.group(2) else None
        if kk == 'P':
            quote = False
            if mode == 'HEAD': mode = 'TEXT'
            para = True; continue
        if kk == 'H':
            nxt = lines[k + 1][3].strip() if k + 1 < len(lines) else ''
            prevm = MARKER.match(lines[k - 1][3].strip()) if k else None
            if VOL == 'LOG78' and nxt.startswith('APPENDIX'):
                part = 'App'; chap = 0; new(None, 'HEAD'); head = 'App'; titles[head] = ''; continue
            if mode == 'HEAD' and prevm and prevm.group(1) not in ('P', 'H'): continue   # the heading of a part, chapter or opening
            if mode == 'HEAD': mode = 'TEXT'   # a second heading after the opening's: the text begins
            para = 'H'; quote = False; continue   # a heading inside a unit: a paragraph of its text
        structure(kk, n, s, i); continue
    if not st: continue
    if mode == 'HEAD':
        titles[head] += '\n' + ln; continue
    # new units inside the text
    if VOL == 'LOG78' and key and key.startswith('D.') and para:
        r = re.match(r'([IVX]+)\.\s', st)
        if r and ROMAN.get(r.group(1)) == sect + 1: sect += 1; new('D.%d' % sect)
    if VOL == 'SOC56' and para is True and head == 'O': sect += 1; new('O.%d' % sect)
    if key is None and VOL == 'MET44' and head == 'Text': problems.append('scan %d: text before the first chapter' % s)
    if key is None: problems.append('scan %d line %d: text outside a unit: %s' % (s, i, st[:40])); continue
    # the contents: an entry a paragraph (after a page reference, or at a number, a chapter or a part)
    if key == 'Arg' and not para and key in blocks and (re.search(r'(\b[pP]\.?\s*)?\d+(\s*,\s*\d+)*\.?\s*$|\bib\.\s*$', lines[k - 1][3])
                                                    or re.match(r'(\d+(\s*,\s*\d+)*\.|CAP\.|PARS)', st)): para = True
    # quotation marks at the line starts of an open quotation
    if quote and re.match(r'\s*(<i>)?“', ln): ln = re.sub(r'^(\s*(?:<i>)?)“\s*', r'\1', ln)
    for c in re.findall(r'[“”]', ln): quote = (c == '“')
    segs = [(0, None)] + sorted(CUTS.get(k, []), key=lambda c: c[0])
    for q, (off, ms) in enumerate(segs):
        end = segs[q + 1][0] if q + 1 < len(segs) else len(ln)
        piece = ln[off:end]
        if ms is not None:
            grp += 1; new('%s.%d.%d' % (part, chap, grp)) if VOL == 'MET44' else None
            margins[key].extend(ms)
            if q == 0 and para: para = False
        if not piece.strip(): continue
        if para:
            if key in blocks: put(key, '\x01', s, printed)
            para = False
        put(key, piece, s, printed)
    # footnotes: with the unit that holds the call
    for nt in NOTES.get(s, []):
        mk = nt.get('mark', '')
        if mk and mk in ln and not nt.get('_done'):
            notes[key].append({'mark': mk, 'text': nt['text']}); nt['_done'] = True
    lastkey = key
for s, ns in NOTES.items():
    for nt in ns:
        if nt.get('_done'): continue
        if not nt.get('mark'):   # a note continued from the page before
            k2 = next((k for k, v in reversed(list(notes.items())) if v), None)
            if k2: notes[k2][-1]['text'] += '\n' + nt['text']; continue
        problems.append('scan %d: note %s without its call' % (s, nt.get('mark')))
# ---------- html ----------
def margin_text(t):   # side notes as plain text: hyphens joined, italics and long s out
    t = re.sub(r'</?i>', '', t).replace('ſ', 's')
    t = re.sub(r'(\w)-\s*\n\s*(?=[a-z])', r'\1', t)
    return re.sub(r'\s+', ' ', t).strip()
def to_html(x):
    out = ''; pbs = []
    for r in x['raw']:
        if r[0] == 'pb':
            pbs.append(PB % (r[1], r[2], r[3]))
            if re.search(r'(\w)-\s*(</i>)?\s*$', out): x['_hold'] = len(pbs) - 1
            else: out = out.rstrip() + ' \x00%d\x00 ' % (len(pbs) - 1)
            continue
        t = balance(esc(reading(r[1])))
        if '_hold' in x:
            k = x.pop('_hold'); m = re.search(r'(\w)-\s*(</i>)?\s*$', out)
            w = re.match(r'(<i>)?([\w\u0300-\u036f]+)(.*)', t.lstrip(), re.S)
            if w and w.group(2)[:1].islower():
                ital = bool(m.group(2) and w.group(1))
                close = '</i>' if m.group(2) and not w.group(1) else ''
                rest = w.group(3).lstrip()
                if w.group(1) and not m.group(2): rest = '<i>' + rest
                out = out[:m.start(1) + 1] + w.group(2) + close + ('</i> \x00%d\x00 <i>' if ital else ' \x00%d\x00 ') % k + rest; continue
            out = out.rstrip() + ' \x00%d\x00 ' % k
        out += t if out.endswith(' ') or not out else ' ' + t
    out = flat_i(re.sub(r'[ \t\n]+', ' ', out).strip())
    out = re.sub(r'<i></i>', '', re.sub(r'\s*\x00(\d+)\x00\s*', lambda m: ' ' + pbs[int(m.group(1))], out))
    out = re.sub(r'^[\s\x01]+|[\s\x01]+$', '', re.sub(r'\s*\x01\s*', '\x01', out))
    out = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*\x01', '\x01' + r'\1', out)   # a paragraph mark goes before a page break at the same place
    return re.sub(r'\x01+', '<span class="para"></span>', out)
def dropq(t):   # a note's text: the quotation marks at the line starts of an open quotation dropped
    out = []; q = False
    for ln in t.split('\n'):
        if q and re.match(r'\s*(<i>)?“', ln): ln = re.sub(r'^(\s*(?:<i>)?)“\s*', r'\1', ln)
        for c in re.findall(r'[“”]', ln): q = (c == '“')
        out.append(ln)
    return '\n'.join(out)
secs = []
for k, x in blocks.items():
    h = to_html(x)
    parts = k.split('.')
    if VOL == 'MET44' and len(parts) == 3: div, chp, n = parts
    else: div, chp, n = parts[0], '0', (parts[1] if len(parts) > 1 else '0')
    kind = {'Tit': 'title', 'Arg': 'contents', 'Err': 'errata'}.get(k, 'section')
    rec = {'id': k, 'book': div, 'chap': chp, 'para': n, 'kind': kind, 'html': h, 'pages': x['pages'],
           'notes': [{'mark': nt['mark'], 'html': balance(esc(reading(dropq(nt['text']))))} for nt in notes.get(k, [])],
           'margin': ' | '.join(margin_text(t) for t in margins.get(k, [])), 'citedBy': []}
    if VOL in ('MET44', 'SOC56') and kind == 'section' or k == 'D.0': rec['unnumbered'] = True
    secs.append(rec)
# ---------- titles ----------
T = {}
for k, v in titles.items():
    v = re.sub(r'^PARS\b', 'Pars', heading(v))
    T[k] = re.sub(r'^(?:CAP(?:UT)?|Cap(?:ut)?)\.?\s+[IVX]+\.?\s*', '', v)
def first_words(h, n=7):
    t = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<span class="pb"[^>]*>[^<]*</span>', ' ', h)))).strip()
    t = re.sub(r'^(?:[IVX]+|\d+)\.\s*', '', t)
    m = re.match(r'([^.]{3,60})\.', t)
    if m: return m.group(1)
    return ' '.join(t.split(' ')[:n]).rstrip(',;:') + ' …'
for x in secs:
    if VOL == 'LOG78' and x['book'] == 'D' and x['id'] != 'D.0': T[x['id']] = first_words(x['html'])
    if VOL == 'LOG78' and x['kind'] == 'section' and not T.get(x['id']): T[x['id']] = first_words(x['html'])   # the print gives most chapters no title
    if VOL == 'MET44' and x['kind'] == 'section':
        T[x['id']] = x['margin'].rstrip('.') if x['para'] != '0' else 'Introductio'
    if VOL == 'SOC56': T[x['id']] = first_words(x['html'])
if VOL == 'LOG78': T.update({'Tit': 'Titulus', 'D.0': 'Introductio', 'Prol': T.get('Prol', 'Prolegomena')})
if VOL == 'MET44': T.update({'Tit': 'Titulus', 'Arg': 'Capitum argumenta', 'Err': 'Errata'})
LINK = 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA
for x in secs:
    for p in x['pages']: p['leaf'] = p['scan'] - 1; p['z'] = LINK.format(leaf=p['leaf'])
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
json.dump({'sections': secs, 'rows': [], 'titles': T, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(VOL, len(secs), 'units', dict(collections.Counter(x['book'] for x in secs)), 'duplicates', dup)
print('side notes', sum(len(v) for v in margins.values()), 'notes', sum(len(v) for v in notes.values()), 'titles', len(T))
L = sorted((len(re.sub(r'<[^>]+>', '', x['html'])), x['id']) for x in secs); print('length min/median/max', L[0], L[len(L) // 2], L[-1])
print('problems:', len(problems)); [print(' ', m) for m in problems]
