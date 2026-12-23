# suarez_data.py <VOL> <out data.json>: Suárez, the selections of Liberty Fund's Selections from Three Works, from the page
# transcriptions (texts/<id>/<VOL>.json) to a working-edition data.json for tools/convert_<id>.py.
#   LEG12  Tractatus de legibus ac Deo legislatore (Coimbra 1612)      suarez-de-legibus-1612
#   DFI13  Defensio fidei catholicae et apostolicae (Coimbra 1613)     suarez-defensio-fidei-1613
#   TRV21  Opus de triplici virtute theologica (Lyon 1621)             suarez-de-triplici-virtute-1621
#  - Units: Tit (the title page); Ded.n, Pro.n (LEG12's Prooemium), Lect.n (TRV21, Álvarez to the readers), BL.n (TRV21,
#    "Benevolo lectori"): the paragraphs of the front matter. <book>.<chapter>.<§> for the numbered paragraphs: I.2.7 = Book I,
#    chapter 2, § 7; in TRV21 XVIII.1.3 = De fide, disputation XVIII, section 1, § 3 (De charitate, disputation XIII, "Sectio
#    ultima" = section 9, as Carnegie numbers it). <book>.0.n: the paragraphs of a book's or a disputation's introduction.
#    <book>.<chapter>.0: the text a chapter or section prints before its § 1 (TRV21 XIII.4, XIII.6), unnumbered.
#    An unnumbered paragraph inside a § stays in that unit.
#  - Kept: the chapters Liberty Fund prints (KEEP). The leaves where a kept chapter begins or ends carry text of omitted
#    chapters: that text is left out. A gap in the scans also ends the current unit.
#  - Headings (LIBER, CAPVT, DISPVTATIO, SECTIO, the heads of the front matter) are titles, not text. A heading runs from its
#    marker to the first <<P>> or <<§ n>>, or to the first line that opens with a drop-cap word followed by lower case.
#    "FINIS LIBRI ..." and "LAVS DEO." are left out.
#  - Side notes (summaries and authorities): all of a unit's, in order, as plain text joined by " | " (margin). The paragraph
#    numbers are the unit numbers.
#  - Reading text: long s as s, line-end hyphens joined. The print often breaks a word at a line end without a hyphen: the two
#    parts are joined where the whole is a word of the three transcriptions (set within a line) and one part is not, or where
#    both are words, the whole occurs three times or more and the two never stand side by side within a line. A space after a
#    comma, colon or semicolon; none before a colon, semicolon, question or exclamation mark. Tildes, ligatures, e caudata,
#    q́ and "q;" as printed.
#  - Page numbers: printed page = scan - 13 (LEG12), scan - 19 (DFI13, TRV21). The four misprinted numbers (LEG12 792 "77",
#    799 "86", 819 "804"; DFI13 357 "344") are given their true number. The front matter has none (its scan in brackets).
import sys, os, re, json, collections, html, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
VOL, OUT = sys.argv[1], sys.argv[2]
CONF = {
    'LEG12': dict(tid='suarez-de-legibus-1612', item='tractatusdelegib00suar', off=13, first=14,
                  keep={'I': {0, 1, 2, 3, 4, 5, 6, 7, 9, 12, 18}, 'II': None, 'III': {0, 1, 2, 3, 4, 32, 33}, 'VI': {9}, 'VII': None},
                  bookat={677: 'VI'}, praef=[]),
    'DFI13': dict(tid='suarez-defensio-fidei-1613', item='defensiofideicat00suar', off=19, first=254,
                  keep={'III': {5, 23}, 'VI': {4}}, bookat={254: 'III', 733: 'VI'}, praef=[]),
    'TRV21': dict(tid='suarez-de-triplici-virtute-1621', item='rpfranciscisuare00suar_6', off=19, first=301,
                  keep={'XVIII': None, 'XIII': None}, bookat={}, praef=['Lect', 'BL']),
}[VOL]
TID = CONF['tid']
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
LINK = 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % CONF['item']
ROM = {n: r for n, r in enumerate('0 I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX'.split())}
def _helpers(fn, names):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)).read(); ns = {'re': re, 'html': html}
    for name in names:
        m = re.search(r'^def %s\(.*?(?=^\S)' % name, src, re.S | re.M); exec(m.group(0), ns)
    return [ns[k] for k in names]
esc, _reading, balance = _helpers('off73_data.py', ('esc', 'reading', 'balance'))
flat_i, = _helpers('car24_data.py', ('flat_i',))
def reading(t):
    t = re.sub(r'(\w)-\n<i>', r'<i>\1-\n', t); t = re.sub(r'-</i>\n(\w)', r'-\n\1</i>', t)
    t = flat_i(_reading(t))
    t = re.sub(r' +([:;?!])', r'\1', t)
    t = re.sub(r'([,;:])(?=(?:<i>)?[A-Za-zæœÆŒ])', r'\1 ', t)
    return re.sub(r'([a-zæœ]\.)(?=(?:<i>)?[A-ZÆŒ][a-z])', r'\1 ', t)
def load(vol, tid):
    return sorted(json.load(open(os.path.join(ROOT, 'texts', tid, vol + '.json')))['pages'], key=lambda p: int(p['scan']))
# ---------- vocabulary for unhyphenated line-end breaks ----------
def key(w):
    w = unicodedata.normalize('NFD', w.lower().replace('ſ', 's'))
    w = ''.join(c for c in w if not unicodedata.combining(c))
    return w.replace('æ', 'ae').replace('œ', 'oe').replace('ę', 'e').replace('v', 'u').replace('j', 'i')
WORD = r"[A-Za-zÀ-ÿſęĘ\u0100-\u017f\u1e00-\u1eff\u0300-\u036f]+"
VOC = collections.Counter(); BIG = collections.Counter()
for v, t in (('LEG12', 'suarez-de-legibus-1612'), ('DFI13', 'suarez-defensio-fidei-1613'), ('TRV21', 'suarez-de-triplici-virtute-1621')):
    for p in load(v, t):
        b = re.sub(r'<<[^>]*>>', '', re.sub(r'</?i>', '', p.get('body', '')))
        b = re.sub(r'(\w)-\n(\w)', r'\1\2', b)
        for ln in b.split('\n'):
            ws = re.findall(WORD, ln)
            for w in ws[1:-1]: VOC[key(w)] += 1
            for a, c in zip(ws, ws[1:]): BIG[key(a), key(c)] += 1
def joinable(a, b):
    ab = key(a + b)
    if not VOC[ab]: return False
    ka, kb = key(a), key(b)
    if (ka, kb) in (('qua', 'est'),): return False   # "quæſt." (quaestio) is not "qua eſt"
    if VOC[ka] < 3 or VOC[kb] < 3: return True
    return VOC[ab] >= 3 and not BIG[ka, kb]
NJOIN = [0]
def join_breaks(lines):
    out = list(lines)
    for i in range(len(out) - 1):
        a, b = out[i], out[i + 1]
        if re.search(r'-(</i>)?\s*$', a) or not b.strip(): continue
        ma = re.search(r'(%s)((?:</i>)?)\s*$' % WORD, a); mb = re.match(r'\s*(?:<i>)?(%s)' % WORD, b)
        if not ma or not mb or not mb.group(1)[:1].islower(): continue
        if joinable(ma.group(1), mb.group(1)):
            out[i] = a[:ma.end(1)] + '-' + a[ma.end(1):].rstrip(); NJOIN[0] += 1
    return out
# ---------- structure ----------
BODY = re.compile(r'^(?:<i>)?[A-ZÆŒ]{2,}[a-zſæœ]*[,.;:]?\s+(?:<i>)?[a-zſæœęàèìòùáéíóúãẽĩõũ&]')
# The units number the §§ of a chapter in order, as Carnegie does ("The Latin text incorrectly has '34'"; LEG12 II.6.19-24 and
# II.14.18-19 excepted, where Carnegie divides and joins §§: editions/suarez-de-legibus-1612/provenance/PLAN.md); the printed number,
# where it differs, opens the unit's margin. Paragraphs the print leaves unnumbered where a number is missing get one (PROMOTE:
# scan, body line of the <<P>> marker, counted from 0): LEG12 II.5 § 6, VII.3 § 4, VII.8 §§ 2-3; DFI13 III.5 § 13 (Carnegie's
# § 14 "The same point is proved in connexion with divine law" is the print's 13; its 13 begins at "Quę omnia rectê confirmant").
PROMOTE = {'LEG12': {(129, 109), (791, 44), (815, 36), (815, 96)}, 'DFI13': {(260, 63)}}
PRINTED = {}; NPROM = [0]; NPRE = []
blocks = collections.OrderedDict(); NUMBERED = set(); titles = {}; problems = []; MARG = []; MBASE = 0xF8000
def put(k, text, s, printed):
    x = blocks.setdefault(k, {'raw': [], 'pages': []})
    if not x['pages'] or x['pages'][-1]['scan'] != s:
        if x['raw']: x['raw'].append(('pb', VOL, s, printed))
        x['pages'].append({'vol': VOL, 'scan': s, 'printed': printed})
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][2] == s: x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, s)
    else: x['raw'].append(('t', text, s))
book = None; chap = None; para = 0; cur = None; mode = None; tkey = None; prev = None; npraef = 0; pend = []
def kept(b, c):
    k = CONF['keep'].get(b, set())
    return k is None or c in k
def heading_start(tk, kind):
    global mode, tkey
    mode = 'H'; tkey = tk; titles[tk] = ''
for p in load(VOL, TID):
    s = int(p['scan'])
    if prev is not None and s != prev + 1: cur = None; mode = None
    prev = s
    if s in CONF['bookat']: book = CONF['bookat'][s]; chap = None; cur = None; mode = None
    pg = (p.get('page') or '').strip()
    if s >= CONF['first']:
        printed = str(s - CONF['off'])
        if pg != printed: problems.append('scan %d: printed "%s", page %s' % (s, pg, printed))
    else: printed = '[%d]' % s
    lines = join_breaks(p.get('body', '').split('\n'))
    margins = collections.defaultdict(list)
    for m in p.get('margin', []):
        if isinstance(m, dict) and m.get('text', '').strip():
            margins[min(len(lines), max(1, int(m.get('line') or 1)))].append(m['text'])
    for i, ln in enumerate(lines, 1):
        pend += margins.get(i, [])
        st = ln.strip()
        m = re.match(r'<<([A-Z§]+)(?: (\w+))?>>$', st)
        if m and m.group(1) == 'P' and (s, i - 1) in PROMOTE.get(VOL, ()): m = re.match(r'<<(§)()>>', '<<§>>'); NPROM[0] += 1
        if m:
            k, n = m.group(1), m.group(2)
            if k == 'TITULUS': cur = 'Tit'; mode = 'TEXT'; blocks.setdefault('Tit', {'raw': [], 'pages': []})
            elif k == 'DEDICATIO': book = 'Ded'; para = 1; cur = 'Ded.1'; heading_start('Ded', k)
            elif k == 'PROOEMIUM': book = 'Pro'; para = 1; cur = 'Pro.1'; heading_start('Pro', k)
            elif k == 'PRAEFATIO':
                book = CONF['praef'][npraef]; npraef += 1; para = 1; cur = book + '.1'; heading_start(book, k)
            elif k in ('LIBER', 'DISP'):
                book = ROM[int(n)]; chap = 0; para = 0
                if kept(book, 0): cur = '%s.0.1' % book; heading_start(book, k)
                else: cur = None; mode = None
            elif k in ('CAP', 'SECT'):
                chap = 9 if n == 'ultima' else int(n); para = 0
                if kept(book, chap): cur = None; heading_start('%s.%d' % (book, chap), k)
                else: cur = None; mode = None
            elif k == 'FINIS': cur = None; mode = None
            elif k == '§':
                if chap is None or not kept(book, chap): cur = None; continue
                para += 1; cur = '%s.%d.%d' % (book, chap, para); mode = 'TEXT'; NUMBERED.add(cur)
                if n != str(para): PRINTED[cur] = n
            elif k == 'P':
                if mode == 'H': mode = 'TEXT'
                elif cur and cur.count('.') == 1 or (cur and cur.split('.')[1] == '0'):   # front matter or an introduction
                    if blocks.get(cur):
                        para += 1; cur = cur.rsplit('.', 1)[0] + '.%d' % para
                elif cur: put(cur, '\x01', s, printed)
            else: problems.append('scan %d: marker %s' % (s, st))
            continue
        if not st: continue
        if cur is None and mode == 'TEXT' and chap and para == 0 and kept(book, chap):   # text before § 1: unit <chapter>.0
            cur = '%s.%d.0' % (book, chap); NPRE.append(cur)
        if cur is None and mode != 'H': pend = []; continue
        if mode == 'H':
            if BODY.match(st) and titles[tkey]: mode = 'TEXT'
            else:
                titles[tkey] += '\n' + ln
                if titles[tkey].count('\n') > 8: problems.append('scan %d: heading %s runs long' % (s, tkey))
                continue
        if mode == 'TEXT' and cur is None:
            if chap and para == 0 and kept(book, chap): cur = '%s.%d.0' % (book, chap); NPRE.append(cur)
            else:
                if chap is not None and kept(book, chap): problems.append('scan %d: text before § 1 of %s.%s: %s' % (s, book, chap, st[:40]))
                pend = []; continue
        if cur == 'Tit': put(cur, ln, s, printed); continue
        if pend:
            ids = ''.join(chr(MBASE + len(MARG) + q) for q in range(len(pend)))
            MARG.extend(pend); pend = []
            ln = re.sub(r'^(\s*(?:<i>)?\S)', lambda mm: mm.group(1) + ids, ln, count=1)
        put(cur, ln, s, printed)
# ---------- html ----------
def margin_text(t):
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
            w = re.match(r'(<i>)?([\w\u0300-\u036f\U000F8000-\U000FFFFF]+)(.*)', t.lstrip(), re.S)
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
def title(v): return re.sub(r'\s+', ' ', balance(esc(reading(v.strip())))).strip()
titles = {k: title(v) for k, v in titles.items()}
for k in list(titles):   # an introduction's title is its book's or disputation's heading
    if k in CONF['keep']: titles[k + '.0'] = titles[k]
PRIV = re.compile('[\U000F0000-\U000FFFFF]')
secs = []
for k, x in blocks.items():
    if not x['raw']: continue
    h = to_html(x)
    ms = []
    h = re.sub(r'<i></i>', '', PRIV.sub(lambda m: ms.append(MARG[ord(m.group(0)) - MBASE]) or '', h)).strip()
    h = re.sub(r'^(<span class="para"></span>)+', '', h)
    parts = k.split('.')
    if k == 'Tit': b, c, n, kind = 'Tit', '0', '0', 'title'
    elif len(parts) == 2: b, c, n, kind = parts[0], '0', parts[1], 'front'
    else: b, c, n = parts; kind = 'section'
    pg = []
    for q in x['pages']:
        if not pg or pg[-1]['scan'] != q['scan']: pg.append(dict(q, leaf=q['scan'], z=LINK.format(leaf=q['scan'])))
    secs.append({'id': k, 'book': b, 'chap': c, 'para': n, 'kind': kind, 'unnumbered': k not in NUMBERED,
                 'html': h, 'pages': pg, 'notes': [], 'citedBy': [], 'margin': ' | '.join(([('[printed § %s]' % PRINTED[k]) if PRINTED[k] else '[printed without number]'] if k in PRINTED else []) + [margin_text(t) for t in ms])})
# ---------- checks ----------
seq = collections.defaultdict(list)
for x in secs:
    if x['kind'] == 'section' and x['chap'] != '0' and x['para'] != '0': seq[x['book'] + '.' + x['chap']].append(int(x['para']))
for ch, ns in seq.items():
    if ns != list(range(1, len(ns) + 1)): problems.append('%s: § %s' % (ch, ns))
for x in secs:
    if re.search(r'&lt;&lt;|<<', x['html']): problems.append('%s: marker left in text' % x['id'])
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
json.dump({'sections': secs, 'rows': [], 'titles': titles, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(VOL, len(secs), 'units', dict(collections.Counter(x['book'] for x in secs)), 'duplicates', dup)
print('chapters', sorted(seq, key=lambda c: (c.split('.')[0], int(c.split('.')[1]))))
print('side notes', len(MARG), 'joined breaks', NJOIN[0], 'titles', len(titles), 'promoted', NPROM[0], 'renumbered', len(PRINTED), 'before § 1', NPRE)
L = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in secs); print('length min/median/max', L[0], L[len(L) // 2], L[-1])
print('problems:', len(problems)); [print(' ', m) for m in problems]
