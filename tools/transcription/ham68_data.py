# ham68_data.py <out data.json>: Grotius, De jure praedae commentarius, ed. H. G. Hamaker (The Hague 1868), from the page
# transcription (texts/grotius-de-jure-praedae-1605/HAM68.json; work/tr/HAM68 before export) to a working-edition data.json for
# tools/convert_grotius_de_jure_praedae_1605.py.
#  - Units: <chapter>.<n> (I.1, XII.37), counted in each chapter. The print numbers nothing; a unit begins at a chapter's text, at
#    an indented paragraph (<<P>>), at a heading inside a chapter (<<H>>: PARS II., EPILOGUS.), and at a side note that marks one of
#    Grotius's divisions (Regula, Lex, Concl., Artic., Probl., Pars, Coroll., Dem., Prob., Nova declaratio, Paradoxon, Exord.,
#    Argum., Distrib., Method., Ordo, Epilogus). Such a side note opens its unit at the first sentence that begins in the line it
#    stands beside (at the line's start where the line before ends a sentence). Doc: Grotius's list of the documents he meant
#    to append (scan 369), without Hamaker's notes on where they are found.
#  - The heading lines that open a chapter (CAPUT ..., the chapter's title, the list of its questions and articles) are the
#    chapter's title, not text. A heading inside a chapter opens its unit's text.
#  - Footnotes: Grotius's citations, with the unit where their call stands (a note without a call goes with the unit that holds
#    the page's last line). Calls and marks as superior figures. Hamaker's bracketed additions are taken out of the notes.
#  - Side notes: all of a unit's side notes, in order, joined by " | " (margin); the first divisional one is the unit's label.
#  - Hamaker's errata (p. XII, scan 20) are applied: eleven readings and the side note "Probl. IV." (p. 242, line 32).
#  - Five letters the readers marked as unclear ([?]) are filled (DOUBT), from the item's OCR or the word.
#  - Reading text: line-end hyphens joined, italics kept (Greek taken out of italics), spelling, accents and punctuation as printed.
import sys, os, re, json, glob, collections, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]
TID = 'grotius-de-jure-praedae-1605'
VOL = 'HAM68'
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
def _helpers(fn, names):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)).read(); ns = {'re': re, 'html': html}
    for name in names:
        m = re.search(r'^def %s\(.*?(?=^\S)' % name, src, re.S | re.M); exec(m.group(0), ns)
    return [ns[k] for k in names]
esc, _reading, balance = _helpers('off73_data.py', ('esc', 'reading', 'balance'))
flat_i, = _helpers('car24_data.py', ('flat_i',))
SUP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')
def mark(m): return m.translate(SUP)
GREEK = r'[\u0370-\u03ff\u1f00-\u1fff]'
def ungreek_i(t):   # Greek is set in upright Greek type: no italics over it
    def f(m):
        inner = re.sub(r'(%s(?:[%s\u0300-\u036f\s,.;:·’\'()]*%s)?)' % (GREEK, '\u0370-\u03ff\u1f00-\u1fff', GREEK), r'</i>\1<i>', m.group(1))
        return '<i>' + inner + '</i>'
    return re.sub(r'<i>(.*?)</i>', f, t, flags=re.S).replace('<i></i>', '')
def reading(t):
    t = re.sub(r'(\w+)-\n<i>', r'<i>\1-\n', t); t = re.sub(r'-</i>\n(\w+)', r'-\n\1</i>', t)
    t = re.sub(r'\[\^([^\]]+)\]', lambda m: mark(m.group(1)), t)
    return ungreek_i(flat_i(_reading(t)))
ROM = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV']
DIV = re.compile(r'(Ordo|Regula|Lex|Exord|Argum|Distrib|Method|Dem\b|Dem\.|Demonstr|Prob\.|Probationes|Probl|Problema|Concl|Conclusio|'
                 r'Coroll|Corell|Artic|Pars|Nova declaratio|Paradoxon|Epilogus)')
def pages():
    f = os.path.join(ROOT, 'texts', TID, VOL + '.json')
    P = json.load(open(f))['pages'] if os.path.exists(f) else [json.load(open(x)) for x in sorted(glob.glob(WORK + '/tr/%s/s*.json' % VOL))]
    return sorted(P, key=lambda p: int(p['scan']))
def upper_share(s):
    L = [c for c in re.sub(r'<[^>]+>', '', s) if c.isalpha()]
    return sum(c.isupper() for c in L) / len(L) if L else 1
secs, titles, problems = [], {}, []
MBASE, NBASE = 0xF8000, 0xF0000   # private marks in the text: side notes and footnotes, taken out at the end
MARG, NREF, CALLS, HAMC = [], [], {}, []
cur = None; cap = 0; mode = None; n = collections.Counter(); head = ''
def new(kind='section', uid=None):
    global cur
    if uid is None: n[cap] += 1; uid = '%s.%d' % (ROM[cap], n[cap])
    cur = {'id': uid, 'div': ROM[cap] if cap else 'Doc', 'chap': '0', 'para': str(n[cap]) if cap else '0', 'kind': kind, 'raw': [], 'pages': [],
           'notes': [], 'margins': [], 'label': ''}
    if not cap: cur['unnumbered'] = True
    secs.append(cur); return cur
def put(x, text, s, printed):
    if not x['pages'] or x['pages'][-1]['scan'] != s:
        if x['raw']: x['raw'].append(('pb', VOL, s, printed))
        x['pages'].append({'vol': VOL, 'scan': s, 'printed': printed})
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][3] == s: x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, VOL, s)
    else: x['raw'].append(('t', text, VOL, s))
def text_len(x): return sum(len(r[1]) for r in x['raw'] if r[0] == 't')
SENT_END = re.compile(r'[.?!:](?:\[\^[^\]]+\]|</i>|[\U000F0000-\U000FFFFF])*\n')
def backsplit(x):
    """Start a new unit at the last sentence start of unit x that lies more than 60 characters past its heading; none, no split."""
    hl = x.get('hlen', 0); acc = text_len(x)
    for ri in range(len(x['raw']) - 1, -1, -1):
        r = x['raw'][ri]
        if r[0] != 't': continue
        acc -= len(r[1])
        cands = [c for c in [m.end() for m in SENT.finditer(r[1])] + [m.end() for m in SENT_END.finditer(r[1])] if acc + c - hl > 60]
        if cands:
            off = max(cands); sc = r[3]
            tail = [('t', r[1][off:].lstrip(), r[2], sc)] + x['raw'][ri + 1:]
            x['raw'] = x['raw'][:ri] + [('t', r[1][:off].rstrip(), r[2], sc)]
            pages = x['pages']; x['pages'] = [q for q in pages if q['scan'] <= sc]
            y = new(); y['raw'] = tail; y['pages'] = [q for q in pages if q['scan'] >= sc]
            return y
        if acc - hl <= 60: return None
    return None
SENT = re.compile(r'(?<=[.?!:])(?:\[\^[^\]]+\][\U000F0000-\U000FFFFF]?)?\s+(?=(?:<i>)?[A-Z])')
ERRATA = [(35, 'ultraque', 'ultroque'), (64, 'si habere non', 'si haberi non'), (67, 'invertuntur,', 'invertantur,'), (70, 'consilii est:', 'consilii est,'),
          (79, 'obscero', 'obsecro'), (138, 'juris satisf', 'juris sui satisf'), (170, 'Dolium', 'Doleum'), (177, 'Cidorum', 'Cidaeum'),
          (181, 'Rasalata', 'Rasalala'), (182, 'Rasalata', 'Rasalala'), (184, 'Rasalata', 'Rasalala'), (202, 'Tiamaor', 'Tiamaon'),
          (267, 'CAPUT XII.', 'CAPUT XIII.'), (267, 'INFERUNTUR', 'INSERUNTUR')]   # Rasalala "et passim": pp. 181, 182, 184
ERRATA_MARGIN = {(242, 32): 'Probl. IV.'}
DOUBT = [('successo[?]es', 'successores'), ('accipe[?]et', 'acciperet'), ('frust[?]a', 'frustra'), ('Hype[?]bole', 'Hyperbole'), ('peccat[?]', 'peccata')]
# letters the readers marked as unclear in the text, read from the item's OCR (acciperet, successo.es, peccata) or certain from the word
nerr = ndoubt = 0
for p in pages():
    s = int(p['scan']); printed = (p.get('page') or '').strip(); body = p.get('body', '')
    for pg, a0, b0 in ERRATA:
        if s == pg + 24 and a0 in body: body = body.replace(a0, b0); nerr += 1
    for a0, b0 in DOUBT:
        if a0 in body: body = body.replace(a0, b0); ndoubt += 1
    p = dict(p, margin=list(p.get('margin', [])))
    for (pg, vs), t in ERRATA_MARGIN.items():
        if s == pg + 24:   # printed line vs: count the text lines, not the marker lines
            k = [i for i, l in enumerate(body.split('\n'), 1) if not l.startswith('<<')][vs - 1]
            p['margin'].append({'line': k, 'text': t}); nerr += 1
    if s < 25 or (s > 365 and s != 369): continue
    lines = body.split('\n')
    margins = collections.defaultdict(list)
    for m in p.get('margin', []):
        if isinstance(m, dict): margins[int(m.get('line') or 0)].append(m['text'].replace('\n', ' ').strip())
    owner = {}   # call mark -> unit, on this page
    last_unit = None
    for i, ln in enumerate(lines, 1):
        st = ln.strip()
        if s == 369:   # Grotius's list of documents: from "Sequitur exemplum" to the last letter
            if st.startswith('<<') or not st: continue
            if st.startswith('Sequitur'): cap = 0; new('section', 'Doc')
            elif cur is not None and cur['id'] == 'Doc' and '<i>' in st: cur = None   # Hamaker's notes on the documents follow
            if cur is not None and cur['id'] == 'Doc': put(cur, ln, s, printed or '345')
            continue
        m = re.match(r'<<(TITULUS|CAP|H|P)(?: (\d+))?>>$', st)
        if m:
            k = m.group(1)
            if k == 'TITULUS': mode = 'TIT'; continue
            if k == 'CAP': cap = int(m.group(2)); mode = 'CHEAD'; titles[ROM[cap]] = ''; cur = None; continue
            if k == 'H':
                if mode in ('CHEAD', 'TIT', 'H'): continue   # a heading after a heading: one block (PARS II. and its articles)
                mode = 'H'; new(); continue
            if k == 'P':
                if mode in ('CHEAD', 'TIT'): mode = 'TEXT'; new(); continue
                if mode == 'H': mode = 'TEXT'; cur['hlen'] = text_len(cur); put(cur, '\x01', s, printed); continue   # the text under a heading stays in the heading's unit
                mode = 'TEXT'
                if cur is not None and (cur['kind'] == 'section') and text_len(cur) == 0: continue
                new(); continue
        if mode == 'TIT':
            titles['Work'] = (titles.get('Work', '') + ' ' + re.sub(r'<[^>]+>', '', st)).strip(); continue
        if mode == 'CHEAD':
            if upper_share(st) >= 0.7 and st != 'FINIS.':
                titles[ROM[cap]] = (titles[ROM[cap]] + '\n' + re.sub(r'<[^>]+>', '', st)).strip(); continue
            mode = 'TEXT'; new()
        if mode == 'H' and upper_share(st) < 0.7: mode = 'TEXT'; cur['hlen'] = text_len(cur); put(cur, '\x01', s, printed)
        if st == 'FINIS.' and s == 365: mode = None; cur = None; continue
        if cur is None: problems.append('scan %d line %d: text outside a unit: %s' % (s, i, st[:40])); continue
        # side notes beside this line
        def callmark(m):
            c = m.group(1); key = (s, c)
            if key in CALLS: return m.group(0)
            CALLS[key] = len(NREF); NREF.append(None); return m.group(0) + chr(NBASE + CALLS[key])
        ln = re.sub(r'\[\^([^\]]+)\]', callmark, ln)
        notes_here = margins.get(i, [])
        divs = [t for t in notes_here if DIV.match(t)]
        if divs and mode != 'H' and text_len(cur) - cur.get('hlen', 0) > 60:
            k = None
            mm = SENT.search(ln)
            prev = cur['raw'][-1][1].rstrip() if cur['raw'] and cur['raw'][-1][0] == 't' else ''
            prev = re.sub(r'(\[\^[^\]]+\]|</i>|[\U000F0000-\U000FFFFF])+$', '', prev)
            if re.search(r'[.?!:]$', prev): k = 0
            elif mm: k = mm.end()
            else: k = None   # the label stands beside a sentence that began above: the unit starts with that sentence
            if k: put(cur, ln[:k].rstrip(), s, printed)
            if k is not None: new(); ln = ln[k:]
            else: backsplit(cur)
        if notes_here:   # a mark for each side note, after the line's first word
            ids = ''.join(chr(MBASE + len(MARG) + q) for q in range(len(notes_here)))
            MARG.extend(notes_here)
            ln = re.sub(r'^(\S+)', lambda m: m.group(1) + ids, ln, count=1) if re.match(r'\S', ln) else ids + ln
        put(cur, ln, s, printed); last_unit = cur
    tail = ''; rest = []
    for nt in p.get('notes', []):   # first pass: notes whose figure matches a call of the page
        t = re.sub(r'\s*\[[^\]]*\]', '', nt['text']).strip()
        t = re.sub(r'\s+([.,;:])', r'\1', t)
        key = (s, nt.get('mark'))
        if not t or re.fullmatch(r'[.,;:\s]*', t):   # a note that is all Hamaker's: his call goes too
            if key in CALLS and NREF[CALLS[key]] is None: NREF[CALLS[key]] = 'HAM'
            continue
        if key in CALLS and NREF[CALLS[key]] is None: NREF[CALLS[key]] = {'mark': mark(nt.get('mark', '')), 'text': t}; continue
        rest.append((nt, t))
    for nt, t in rest:   # second pass: a note whose figure is misprinted answers the page's call that has no note (scan 257)
        if last_unit is None: problems.append('scan %d: note %s without a unit' % (s, nt.get('mark'))); continue
        free = [v for (sc, c), v in sorted(CALLS.items(), key=lambda kv: kv[1]) if sc == s and NREF[v] is None]
        if free:
            NREF[free[0]] = {'mark': mark(nt.get('mark', '')), 'text': t}
            problems.append('scan %d: note %s answers the call that has no note' % (s, nt.get('mark'))); continue
        NREF.append({'mark': mark(nt.get('mark', '')), 'text': t}); tail += chr(NBASE + len(NREF) - 1)
        problems.append('scan %d: note %s has no call; with the unit that holds the last line of the page (%s)' % (s, nt.get('mark'), last_unit['id']))
    if tail:   # notes without a call: their marks at the end of the page's last line
        r = last_unit['raw'][-1]; last_unit['raw'][-1] = ('t', r[1] + tail, r[2], r[3])
secs = [x for x in secs if any(r[0] == 't' and r[1].strip() for r in x['raw'])]
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
for x in secs:
    out = ''; pbs = []
    for r in x.pop('raw'):
        if r[0] == 'pb':
            pbs.append(PB % (r[1], r[2], r[3] or '[%s]' % r[2]))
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
    out = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*\x01', '\x01' + r'\1', out)
    x['html'] = re.sub(r'\x01+', '<span class="para"></span>', out)
titles = {k: v.strip() for k, v in titles.items()}

# ---------- Hamaker's longest paragraphs: cut where the English of 2006 begins a paragraph ----------
PRIV = re.compile('[\U000F0000-\U000FFFFF]')
def walk(h):
    """plain text of an html string (tags and page breaks out, entities read) and, for each plain character, its html index"""
    out, idx, i = [], [], 0
    while i < len(h):
        if h.startswith('<span class="pb"', i): i = h.index('</span>', i) + 7; continue
        if h[i] == '<': i = h.index('>', i) + 1; continue
        if h[i] == '&':
            j = h.index(';', i); out.append(html.unescape(h[i:j + 1])); idx.append(i); i = j + 1; continue
        out.append(h[i]); idx.append(i); i += 1
    return ''.join(out), idx
def clean(t):
    """t without the private marks and the superior figures, and for each kept character its index in t"""
    keep = [i for i, c in enumerate(t) if not PRIV.match(c) and c not in '⁰¹²³⁴⁵⁶⁷⁸⁹']
    return ''.join(t[i] for i in keep), keep
EN_FILE = os.path.join(WORK, 'praedae', 'en', 'pb_units.json')
LONG, PART = 6000, 1500
cuts = collections.defaultdict(list)   # unit id -> html offsets
if os.path.exists(EN_FILE):
    import praedae_align as A
    EN = json.load(open(EN_FILE))
    for cap in range(1, 16):
        us = [x for x in secs if x['div'] == ROM[cap]]
        ch = [c for c in EN['chapters'] if c['cap'] == cap]
        if not us or not ch: continue
        F, Fat = [], []   # Latin sentence lengths; (unit index, html offset of the sentence start, clean offset in the unit)
        for ui, x in enumerate(us):
            pt, pidx = walk(x['html']); ct, cidx = clean(pt)
            for a0, b0 in A.la_sentences(ct):
                F.append(b0 - a0); Fat.append((ui, pidx[cidx[a0]], a0, len(ct)))
        E, Epara = [], []
        for pi, para in enumerate(ch[0]['paras']):
            for k, (a0, b0) in enumerate(A.en_sentences(para['text'])): E.append(b0 - a0); Epara.append(k == 0)
        G = A.align(F, E, sum(E) / max(1, sum(F)))
        for f, e in G:
            if not f or not e or not Epara[e[0]]: continue
            ui, hoff, coff, clen = Fat[f[0]]
            if clen > LONG and coff > 0: cuts[us[ui]['id']].append((coff, hoff, clen))
def pages_at(h, start_page):
    """the page in effect at each page break of h, in order: [(html offset, page)]"""
    return [(m.start(), m.group(1), int(m.group(2)), m.group(3)) for m in re.finditer(r'<span class="pb" data-pg="([^:]*):(\d+)"> p\. ([^ ]*) </span>', h)]
out_secs, ncut = [], 0
for x in secs:
    cs = sorted(cuts.get(x['id'], []))
    chosen, last = [], 0
    for coff, hoff, clen in cs:
        if coff - last >= PART and clen - coff >= PART: chosen.append(hoff); last = coff
    if not chosen: out_secs.append(x); continue
    h = x['html']; bounds = [0] + chosen + [len(h)]
    pbs = pages_at(h, None); first = x['pages'][0]
    for k in range(len(bounds) - 1):
        a0, b0 = bounds[k], bounds[k + 1]
        y = dict(x); y['html'] = balance(h[a0:b0].strip())
        before = [p for p in pbs if p[0] < a0]
        p0 = {'vol': before[-1][1], 'scan': before[-1][2], 'printed': before[-1][3]} if before else dict(first)
        y['pages'] = [p0] + [{'vol': p[1], 'scan': p[2], 'printed': p[3]} for p in pbs if a0 <= p[0] < b0]
        if k: y['_cut'] = True
        out_secs.append(y)
    ncut += len(chosen)
secs = out_secs
# renumber in each chapter; take the marks out: notes, side notes
n = collections.Counter()
for x in secs:
    if x['div'] != 'Doc': n[x['div']] += 1; x['id'] = '%s.%d' % (x['div'], n[x['div']]); x['para'] = str(n[x['div']])
    x['notes'] = []; ms = []
    def take(m):
        o = ord(m.group(2))
        if o >= MBASE: ms.append(MARG[o - MBASE]); return m.group(1)
        nt = NREF[o - NBASE]
        if nt == 'HAM': HAMC.append(x['id']); return ''
        if nt is None: problems.append('%s: a call without a note' % x['id']); return m.group(1)
        x['notes'].append({'mark': nt['mark'], 'html': balance(esc(flat_i(ungreek_i(nt['text']))))}); return m.group(1)
    h = re.sub('([⁰¹²³⁴⁵⁶⁷⁸⁹†*]*)([\U000F0000-\U000FFFFF])', take, x['html'])
    x['html'] = re.sub(r'<i></i>', '', re.sub(r' +([,.;:])', r'\1', h)).strip()
    x['margin'] = ' | '.join(ms); x['label'] = next((t for t in ms if DIV.match(t)), '')
    x.pop('margins', None)
    pg = []
    for p in x['pages']:
        if not pg or pg[-1]['scan'] != p['scan']: pg.append(p)
    x['pages'] = pg
LINK = 'https://archive.org/details/HugonisGrotiiDeJurePraedaeCommentariusByH.G.Hamaker/page/n{leaf}/mode/1up'
for x in secs:
    x['book'] = x.pop('div'); x['citedBy'] = []
    for p in x['pages']: p['leaf'] = p['scan'] - 1; p['z'] = LINK.format(leaf=p['leaf'])
json.dump({'sections': secs, 'rows': [], 'titles': titles, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'units', dict(collections.Counter(x['book'] for x in secs)), 'duplicates', dup[:10])
print('errata applied', nerr, 'doubtful letters filled', ndoubt, 'Hamaker notes and calls taken out', len(HAMC), 'cuts', ncut, 'labelled', sum(1 for x in secs if x['label']), 'notes', sum(len(x['notes']) for x in secs), 'titles', len(titles))
L = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in secs); print('length min/median/max', L[0], L[len(L) // 2], L[-1])
print('problems:', len(problems)); [print(' ', m) for m in problems[:40]]
