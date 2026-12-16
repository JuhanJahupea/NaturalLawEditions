# mlb09_data.py <out data.json>: Grotius, Mare liberum (Leiden: Elzevir, 1609), from the page transcription
# (texts/grotius-mare-liberum-1609/MLB09.json; work/tr/MLB09 before export) to a working-edition data.json for
# tools/convert_grotius_mare_liberum_1609.py.
#  - Units: Tit (the title page), Cap (the list of chapters), Ded.n (the dedication to the princes and free peoples of the
#    Christian world), I.n ... XIII.n (the chapters), App.n (the notice and the two letters of the king of Spain). The print sets
#    the dedication and each chapter as one paragraph: they are cut where Hakluyt's English (The Free Sea, ed. Armitage 2004)
#    begins a paragraph, at the Latin sentence aligned with that paragraph's first sentence, where both parts keep 300
#    characters or more. App: the notice and each letter.
#  - The chapter heading (CAPVT I. and its title) and the dedication's heading are titles, not text. The half-title on p. 1 is
#    the work's title. "FINIS." and the errata list (scan 23) are left out.
#  - The errata of the print (scan 23) are applied: sixteen readings.
#  - Side notes (Grotius's citations): all of a unit's, in order, as plain text joined by " | " (margin).
#  - Reading text: long s as s, J before a consonant as I (a swash capital: "Jndos", "Jtaque"), line-end hyphens joined, a space
#    after a comma, colon or semicolon and none before a colon, semicolon, question or exclamation mark; tildes, ligatures,
#    e caudata, "q;" and italics as printed. Ten places where the compositor set two words without a space are spaced (SPACING),
#    and a full stop between a lower-case letter and a capital gets a space.
#  - Page numbers as printed; the front matter has none (its scan in brackets); scan 89, printed "42", is p. 66.
import sys, os, re, json, glob, collections, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]
TID = 'grotius-mare-liberum-1609'
VOL = 'MLB09'
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
def _helpers(fn, names):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)).read(); ns = {'re': re, 'html': html}
    for name in names:
        m = re.search(r'^def %s\(.*?(?=^\S)' % name, src, re.S | re.M); exec(m.group(0), ns)
    return [ns[k] for k in names]
esc, _reading, balance = _helpers('off73_data.py', ('esc', 'reading', 'balance'))
flat_i, = _helpers('car24_data.py', ('flat_i',))
GREEK = r'[\u0370-\u03ff\u1f00-\u1fff]'
def ungreek_i(t):   # Greek is set in upright Greek type: no italics over it
    def f(m):
        inner = re.sub(r'(%s(?:[%s\u0300-\u036f\s,.;:·’\'()]*%s)?)' % (GREEK, '\u0370-\u03ff\u1f00-\u1fff', GREEK), r'</i>\1<i>', m.group(1))
        return '<i>' + inner + '</i>'
    return re.sub(r'<i>(.*?)</i>', f, t, flags=re.S).replace('<i></i>', '')
def reading(t):
    t = re.sub(r'(\w+)-\n<i>', r'<i>\1-\n', t); t = re.sub(r'-</i>\n(\w+)', r'-\n\1</i>', t)
    t = re.sub(r'\bJ(?=[bcdfghklmnpqrstvwxz])', 'I', t)
    t = t.replace('ç', 'c')   # a c with a mark below it (a damaged sort), five times on the last line of a page
    t = ungreek_i(flat_i(_reading(t)))
    t = re.sub(r' +([:;?!])', r'\1', t)
    t = re.sub(r'([,;:])(?=(?:<i>)?[A-Za-zæœÆŒ])', r'\1 ', t)
    return re.sub(r'([a-zæœ]\.)(?=(?:<i>)?[A-ZÆŒ][a-z])', r'\1 ', t)
ROM = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII']
ERRATA = [(23, 'ita nos aut', 'ita vos aut'), (26, 'probabiliores. Victoria', 'probabiliores Victoria'),
          (32, 'inter-\npretes affirmarunt', 'intre-\npide affirmarunt'), (37, 'nunc propri id', 'nunc proprium quid'),
          (41, 'gemina iſtius', 'genuina iſtius'), (44, 'Rudente ſervato', 'Rudente ſervo'), (48, 'aliquem prohibeant', 'aliquem prohibeam'),
          (48, 'mari portionem', 'maris portionem'), (49, 'mare ceſſerit', 'mare aſſerit'), (50, 'ut alios populos', 'at alios populos'),
          (54, 'maris ambitu,', 'maris, ambitu'), (69, 'iſtarum rationum', 'iſtarum nationum'), (86, 'τοῖς ἑτέροις', 'τοὺς ἑτέρους'),
          (87, 'κὶ ἐκ', 'καὶ ἐκ'), (87, 'Centaurcia', 'Centaurica'), (89, 'eos multos', 'eos inultos')]
SPACING = [(14, 'perſuadereco-', 'perſuadere co-'), (32, 'multaChriſtum', 'multa Chriſtum'), (34, 'iuspoſitivum', 'ius poſitivum'),
           (49, 'omniumcommunia', 'omnium communia'), (54, 'nobisGeometræ', 'nobis Geometræ'), (58, 'Venetisqui', 'Venetis qui'),
           (67, 'natu-\nræcum', 'natu-\nræ cum'), (71, 'applicationemadmit-', 'applicationem admit-'), (90, 'ſedeoſdem', 'ſed eoſdem'),
           (19, 'Adutrumq;', 'Ad utrumq;')]
# words the compositor set without a space between them (found by splitting words the collection's Latin lacks into two it has)
# "In praefat. lin. antep. scribe vos": the dedication's "ita nos aut etiam magis" (Hakluyt: "so you will much more befriend us").
def pages():
    f = os.path.join(ROOT, 'texts', TID, VOL + '.json')
    P = json.load(open(f))['pages'] if os.path.exists(f) else [json.load(open(x)) for x in sorted(glob.glob(WORK + '/tr/%s/s*.json' % VOL))]
    return sorted(P, key=lambda p: int(p['scan']))
MBASE = 0xF8000; MARG = []
blocks = collections.OrderedDict(); titles = {}; problems = []
def put(key, text, s, printed):
    x = blocks.setdefault(key, {'raw': [], 'pages': []})
    if not x['pages'] or x['pages'][-1]['scan'] != s:
        if x['raw']: x['raw'].append(('pb', VOL, s, printed))
        x['pages'].append({'vol': VOL, 'scan': s, 'printed': printed})
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][3] == s: x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, VOL, s)
    else: x['raw'].append(('t', text, VOL, s))
nerr = nsp = 0; key = None; mode = None; app = 0; done = False
for p in pages():
    s = int(p['scan']); body = p.get('body', '')
    printed = '66' if s == 89 else (p.get('page') or '').strip() or '[%d]' % s
    for sc, a0, b0 in ERRATA:
        if s == sc:
            if a0 in body: body = body.replace(a0, b0); nerr += 1
            else: problems.append('scan %d: erratum %r not found' % (s, a0))
    for sc, a0, b0 in SPACING:
        if s == sc:
            if a0 in body: body = body.replace(a0, b0); nsp += 1
            else: problems.append('scan %d: spacing %r not found' % (s, a0))
    lines = body.split('\n')
    margins = collections.defaultdict(list)
    for m in p.get('margin', []):
        if isinstance(m, dict): margins[min(len(lines), max(1, int(m.get('line') or 1)))].append(m['text'])
    for i, ln in enumerate(lines, 1):
        st = ln.strip()
        m = re.match(r'<<([A-Z]+)(?: (\d+))?>>$', st)
        if m:
            k = m.group(1)
            if k == 'TITULUS': key = 'Tit'; mode = 'TEXT'
            elif k == 'CAPITA': key = 'Cap'; mode = 'CAPH'
            elif k == 'DEDICATIO': key = 'Ded'; mode = 'H'; titles['Ded'] = ''
            elif k == 'ERRATA': key = None; mode = None
            elif k == 'CAP': key = ROM[int(m.group(2))]; mode = 'CHEAD'; titles[key] = ''
            elif k == 'FINIS': key = None; mode = None
            elif k == 'APPENDIX': app = 1; key = 'App.1'; mode = 'TEXT'
            elif k == 'P':
                if mode in ('H', 'CHEAD'): mode = 'TEXT'
                elif key and key.startswith('App'):
                    if blocks.get(key): app += 1; key = 'App.%d' % app
                elif key == 'Cap' and mode == 'TEXT': put(key, '\x01', s, printed)
                elif key == 'Cap': mode = 'TEXT'
                elif key: put(key, '\x01', s, printed)
            continue
        if not st: continue
        if s == 24 and key is None: titles['Work'] = (titles.get('Work', '') + '\n' + ln).strip(); continue   # the half-title
        if key is None: continue
        if mode == 'CAPH': titles['Cap'] = ln; continue
        if mode == 'H': titles[key] += '\n' + ln; continue
        if mode == 'CHEAD':
            if not titles[key] or ln.lstrip().startswith('<i>') or (titles[key].count('<i>') > titles[key].count('</i>')):
                titles[key] += '\n' + ln; continue
            mode = 'TEXT'
        if margins.get(i):
            ids = ''.join(chr(MBASE + len(MARG) + q) for q in range(len(margins[i])))
            MARG.extend(margins[i])
            ln = re.sub(r'^(\S+)', lambda mm: mm.group(1) + ids, ln, count=1)
        put(key, ln, s, printed)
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
    out = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*\x01', '\x01' + r'\1', out)
    return re.sub(r'\x01+', '<span class="para"></span>', out)
for k, x in blocks.items(): x['html'] = to_html(x)
def title(v): return re.sub(r'\s+', ' ', balance(esc(reading(v.strip())))).strip()
titles = {k: title(v) for k, v in titles.items()}
# ---------- cuts where Hakluyt begins a paragraph ----------
PRIV = re.compile('[\U000F0000-\U000FFFFF]')
def walk(h):
    out, idx, i = [], [], 0
    while i < len(h):
        if h.startswith('<span class="pb"', i): i = h.index('</span>', i) + 7; continue
        if h[i] == '<': i = h.index('>', i) + 1; continue
        if h[i] == '&':
            j = h.index(';', i); out.append(html.unescape(h[i:j + 1])); idx.append(i); i = j + 1; continue
        out.append(h[i]); idx.append(i); i += 1
    return ''.join(out), idx
def clean(t):
    keep = [i for i, c in enumerate(t) if not PRIV.match(c)]
    return ''.join(t[i] for i in keep), keep
EN_FILE = os.path.join(WORK, 'praedae', 'en', 'fs_units.json')
MIN = 300
import praedae_align as A
EN = {s['key']: s for s in json.load(open(EN_FILE))['sections']}
def pages_at(h): return [(m.start(), m.group(1), int(m.group(2)), m.group(3)) for m in re.finditer(r'<span class="pb" data-pg="([^:]*):(\d+)"> p\. ([^<]*?) </span>', h)]
secs = []; ncut = 0
def unit(uid, div, n, kind, h, pages):
    secs.append({'id': uid, 'book': div, 'chap': '0', 'para': n, 'kind': kind, 'html': h, 'pages': pages, 'notes': [], 'citedBy': []})
for k, x in blocks.items():
    if k in ('Tit', 'Cap'): unit(k, k, '0', 'title' if k == 'Tit' else 'contents', x['html'], x['pages']); continue
    if k.startswith('App'): unit(k, 'App', k[4:], 'section', x['html'], x['pages']); continue
    h = x['html']; chosen = []
    if k in EN:
        pt, pidx = walk(h); ct, cidx = clean(pt)
        F = A.la_sentences(ct)
        E, Epara = [], []
        for para in EN[k]['paras']:
            for j, (a0, b0) in enumerate(A.en_sentences(para['text'])): E.append(b0 - a0); Epara.append(j == 0)
        G = A.align([b - a for a, b in F], E, sum(E) / max(1, sum(b - a for a, b in F)))
        last = 0
        for f, e in G:
            if not f or not e or not Epara[e[0]] or e[0] == 0: continue
            coff = F[f[0]][0]
            if coff - last >= MIN and len(ct) - coff >= MIN: chosen.append(pidx[cidx[coff]]); last = coff
    bounds = [0] + chosen + [len(h)]; pbs = pages_at(h); first = x['pages'][0]
    for q in range(len(bounds) - 1):
        a0, b0 = bounds[q], bounds[q + 1]
        before = [pp for pp in pbs if pp[0] < a0]
        p0 = {'vol': before[-1][1], 'scan': before[-1][2], 'printed': before[-1][3]} if before else dict(first)
        pg = [p0] + [{'vol': pp[1], 'scan': pp[2], 'printed': pp[3]} for pp in pbs if a0 <= pp[0] < b0]
        unit('%s.%d' % (k, q + 1), k, str(q + 1), 'section', balance(h[a0:b0].strip()), pg)
    ncut += len(chosen)
LINK = 'https://archive.org/details/ned-kbn-all-00009105-001/page/n{leaf}/mode/1up'
for x in secs:
    ms = []
    x['html'] = re.sub(r'<i></i>', '', PRIV.sub(lambda m: ms.append(MARG[ord(m.group(0)) - MBASE]) or '', x['html'])).strip()
    x['html'] = re.sub(r'^(<span class="para"></span>)+', '', x['html'])
    x['margin'] = ' | '.join(margin_text(t) for t in ms)
    pg = []
    for p in x['pages']:
        if not pg or pg[-1]['scan'] != p['scan']: pg.append(p)
    x['pages'] = pg
    for p in x['pages']: p['leaf'] = p['scan'] - 1; p['z'] = LINK.format(leaf=p['leaf'])
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
json.dump({'sections': secs, 'rows': [], 'titles': titles, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'units', dict(collections.Counter(x['book'] for x in secs)), 'duplicates', dup)
print('errata applied', nerr, 'spaces', nsp, 'cuts', ncut, 'side notes', len(MARG), 'titles', list(titles))
L = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in secs); print('length min/median/max', L[0], L[len(L) // 2], L[-1])
print('problems:', len(problems)); [print(' ', m) for m in problems]
