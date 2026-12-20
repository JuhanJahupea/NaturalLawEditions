# Build the data of the Essay on the Passions edition from Garrett's text in the Liberty Fund XML (OLL title 885, Hutcheson_0150.xml).
# Usage: python3 tools/transcription/pas_data.py <Hutcheson_0150.xml> <out dir>
# Writes <out>/data.json (sections, titles, vars) and <out>/report.json.
# The text is the first edition (London 1728, Garrett's 1a). Kept: the title page (Garrett's transcription of 1a), the preface, the
# contents, Treatise III (the Essay) and Treatise IV (the Illustrations), with Hutcheson's notes (* and †) and his marginal titles.
# Left out: Garrett's introduction, remarks, principles, acknowledgments, his notes (arabic numbers; his additions in double
# brackets inside Hutcheson's notes) and the index. His textual notes (the readings of 1742, by page/line of his edition) make the
# variants layer, placed by their lemma; the footnotes 1742 adds, which Garrett prints in the text, are items of that layer too.
# The 1728 page breaks are Garrett's italic [n]; his roman [n] (the pages of 1742) are dropped. The pages link to the ECCO film of
# 1728 on archive.org (bim_eighteenth-century_an-essay-on-the-nature-a_hutcheson-francis_1728).
import collections, html, json, os, re, sys, unicodedata

SRC, OUT = sys.argv[1], sys.argv[2]
s = open(SRC, encoding='utf-8').read()
report = collections.defaultdict(list)
LB, RB = '&#x005B;', '&#x005D;'

# ---------- the 1a title page, as Garrett gives it in his remarks on the editions ----------
m = re.search(r'<label id="lf0150_label_00\d">1<hi rend="sc">a</hi></label>(.*?)</p>', s, re.S)
TITLE = html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip()

A = s.find('>the preface<'); A = s.rfind('<div', 0, A); B = s.find('>Textual Notes<'); B = s.rfind('<div', 0, B)
BODY, TNX = s[A:B], s[B:s.find('>index<')]

# ---------- page markers ----------
def pb(m): return m.group(1) + '<pb ed="1728" n="%s"/>' % m.group(2)   # a line mark inside the brackets stays, before the page
# two of Garrett's 1728 page markers are wrong (checked against the ECCO film): a [265] inside p. 260, and [210] for [220]
for a, b in (('communicate</hi> &#x005B;<hi rend="ital">265</hi>&#x005D; ', 'communicate</hi> '),
             ('Rationals.</hi> &#x005B;<hi rend="ital">210</hi>&#x005D;', 'Rationals.</hi> &#x005B;<hi rend="ital">220</hi>&#x005D;')):
    assert BODY.count(a) == 1, a
    BODY = BODY.replace(a, b)
# normalize the page marks: a hair space before the closing bracket goes, a line mark inside the brackets moves before them
BODY = BODY.replace('&#x200A;' + RB, RB)
def lift(m):
    inner = m.group(1); ms = ''.join(re.findall(r'<milestone[^>]*/>', inner))
    if not ms or not re.fullmatch(r'(?:\d+|[ivxlc]+)(?:(?:&#x002F;|/)\w+)?', re.sub(r'<[^>]+>', '', inner).strip()): return m.group(0)
    report['line mark inside a page mark'] += 1
    return ms + LB + re.sub(r'<milestone[^>]*/>', '', inner) + RB
report['line mark inside a page mark'] = 0
BODY = re.sub(re.escape(LB) + r'((?:(?!' + re.escape(RB) + r').){1,160}?)' + re.escape(RB), lift, BODY)
n0 = BODY.count(LB)
BODY = re.sub(LB + r'((?:<milestone[^>]*/>)?)<hi rend="ital">(\d+|[ivxlc]+)</hi>(?:&#x002F;|/)\w+' + RB, pb, BODY)
BODY = re.sub(LB + r'((?:<milestone[^>]*/>)?)<hi rend="ital">(\d+|[ivxlc]+)</hi>(?:\s|&#x200A;)*' + RB, pb, BODY)
n1742 = len(re.findall(LB + r'(?:\d+|[ivxlc]+)\s*' + RB, BODY))
BODY = re.sub(LB + r'(?:\d+|[ivxlc]+)\s*' + RB, '<pb ed="1742"/>', BODY)
# a marker inside a word, with a space after it ("re[xii] ceiv'd"): the space goes
BODY, nj = re.subn(r'(?<=[A-Za-z\-‐])(<pb ed="17\d\d"(?: n="\w+")?/>) (?=[a-z])', r'\1', BODY)
report['page markers inside a word, space dropped'] = nj
BODY = BODY.replace('<pb ed="1742"/>', '')
# Garrett's XML drops the space between an italic run and the next word ("Good</hi>is"); every case is a word boundary
BODY = BODY.replace('Publick.</hi>Page 15', 'Publick.</hi> Page 15')
BODY = BODY.replace('as the flaking the burning', 'as the slaking the burning')   # the XML's misreading of the long s (1728: ſlaking)
BODY = BODY.replace('&#x1E30;&#x03BF;&#x03B9;&#x03BD;', '&#x039A;&#x03BF;&#x03B9;&#x03BD;')   # Greek capital kappa, not Latin K with acute
BODY = BODY.replace('Naturam expellas surca licet', 'Naturam expellas furca licet')   # the same misreading (1728: furca)
BODY = BODY.replace('named-entity="ioxgr" codepoints="1">&#x1F17;', 'named-entity="ioxgr" codepoints="1">&#x1F77;')   # iota with oxia: the XML's code point is unassigned
BODY = BODY.replace('named-entity="evargr" codepoints="1">&#x1FC3;', 'named-entity="evargr" codepoints="1">&#x1F72;')   # epsilon with varia, not eta with iota
BODY, nsp = re.subn(r'(?<=[A-Za-z])</hi>(?=[A-Za-z])', '</hi> ', BODY)
BODY, nsp3 = re.subn(r'(?<=[a-z])<hi rend="csc">(?=[A-Z])', ' <hi rend="csc">', BODY)
report['space restored before a small-capitals run'] = nsp3
TNX, nsp2 = re.subn(r'(?<=[A-Za-z])</hi>(?=[A-Za-z])', '</hi> ', TNX)
TNX = TNX.replace('&#x1F17;', '&#x1F77;').replace('named-entity="evargr" codepoints="1">&#x1FC3;', 'named-entity="evargr" codepoints="1">&#x1F72;')
report['space restored after an italic run'] = nsp
report['space restored after an italic run, textual notes'] = nsp2
# Garrett's additions inside Hutcheson's notes: [[ ... ]]; those that say the note was added in 1742 mark it
ADDED = '\x01ADDED1742\x01'
def garrett(m):
    t = html.unescape(re.sub(r'<[^>]+>', '', m.group(1)))
    return ADDED if re.search(r'(?:note|footnote)(?:, added| was added) in the third edition', t) else ''
BODY, ng = re.subn(LB + LB + r'((?:(?!</note>).)*?)(?:' + RB + RB + r'|(?:' + RB + r')?(?=(?:\s|</p>)*</note>))', garrett, BODY, flags=re.S)
report['Garrett additions in notes removed'] = ng
assert LB + LB not in BODY, BODY[BODY.find(LB + LB) - 200:BODY.find(LB + LB) + 200]

# ---------- the stream ----------
TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)
ROMAN = {r: i for i, r in enumerate('I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX'.split(), 1)}


class Para:
    def __init__(self, kind, where):
        self.kind = kind; self.where = where; self.items = []; self.margins = []; self.notes = []


def norm(t):
    t = t.replace('\u0311', '\u0342').replace('\u0315', '’')
    t = unicodedata.normalize('NFC', t)
    return t.replace('‐', '-').replace('\u200a', '').replace('\u2009', ' ').replace('\xa0', ' ')


def parse(xml, where):
    """XML -> paragraphs of ('c', ch, ital, vars, (lfpage, line)) / ('pb', n) / ('note', i) / ('br',)."""
    paras = []; cur = [None]; stack = []; ital = [0]; sc = [0]; lab_sc = []; in_p = [0]; hsc = []

    def para(kind='p'):
        if cur[0] is not None and cur[0].kind == 'lab' and kind == 'p': cur[0].kind = 'p'; return
        if cur[0] is not None and not any(x[0] == 'c' and x[1].strip() for x in cur[0].items) and not cur[0].notes:
            p = Para(kind, dict(where)); p.items = [x for x in cur[0].items if x[0] != 'c']; p.margins = cur[0].margins
            cur[0] = p; paras[-1] = p; return
        cur[0] = Para(kind, dict(where)); paras.append(cur[0])

    def emit(ch):
        if cur[0] is None: para()
        cur[0].items.append(('c', ch, bool(ital[0]), (), (where['lf'], where['line'])))

    toks = TOK.findall(xml); k = 0
    while k < len(toks):
        t = toks[k]; k += 1
        if t.startswith('<!--'): continue
        if t.startswith('<'):
            m = re.match(r'<(/?)(\w+)([^>]*?)(/?)>', t, re.S)
            close, tag, attrs = m.group(1), m.group(2), m.group(3)
            a = dict(re.findall(r'(\w+)="([^"]*)"', attrs))
            if tag == 'pb':
                if a.get('ed') == 'current': where['lf'] = a['n']; where['line'] = 0
                elif a.get('ed') == '1728':
                    if cur[0] is None: para()
                    cur[0].items.append(('pb', a['n'])); where['page'] = a['n']
                continue
            if tag == 'milestone':
                if a.get('unit') == 'line': where['line'] = int(a['n'])
                continue
            if tag == 'note' and not close:
                depth = 1; j = k; body = []
                while depth:
                    x = toks[j]; j += 1
                    if re.match(r'<note\b', x): depth += 1
                    elif x.startswith('</note'): depth -= 1
                    if depth: body.append(x)
                k = j; inner = ''.join(body)
                if a.get('type') == 'margin':
                    sub = parse(inner, dict(where))
                    txt = re.sub(r'\s+', ' ', ''.join(x[1] for p in sub for x in p.items if x[0] == 'c')).strip()
                    if cur[0] is None: para()
                    cur[0].margins.append(txt); continue
                lab = re.search(r'<label[^>]*>(.*?)</label>', inner, re.S)
                lab = html.unescape(re.sub(r'<[^>]+>', '', lab.group(1))).strip() if lab else ''
                if re.match(r'^\d+\.?$', lab): continue   # Garrett's note
                added = ADDED in inner
                inner = re.sub(r'<label[^>]*>.*?</label>', '', inner, count=1, flags=re.S).replace(ADDED, '')
                sub = parse(inner, dict(where))
                if cur[0] is None: para()
                cur[0].notes.append({'mark': lab, 'paras': sub, 'added': added, 'lf': where['lf']})
                cur[0].items.append(('note', len(cur[0].notes) - 1))
                continue
            if tag == 'ref':
                txt = toks[k] if not toks[k].startswith('<') else ''
                if txt: k += 1
                if toks[k].startswith('</ref'): k += 1
                continue   # note calls: the note element that follows places it; toc page refs
            if tag == 'hi':
                if close:
                    r = stack.pop()
                    if r == 'ital': ital[0] -= 1
                    elif r in ('sc', 'csc'): sc[0] -= 1
                    continue
                r = a.get('rend', ''); stack.append(r)
                if r == 'ital': ital[0] += 1
                elif r in ('sc', 'csc'): sc[0] += 1
                continue
            if tag == 'br': emit(' '); continue
            if tag in ('CharCode',): continue
            if tag == 'label' and not close and a.get('rend') == 'sc':
                para('label'); sc[0] += 1; lab_sc.append(True); continue
            if tag == 'label' and not close:
                lab_sc.append(False)
                if not in_p[0]: para('lab')
            if tag in ('p', 'item'): in_p[0] += -1 if close else 1
            if tag == 'label' and close and lab_sc and lab_sc.pop():
                sc[0] -= 1; cur[0] = None; continue
            if tag in ('div', 'p', 'l', 'item', 'head', 'subhead', 'label', 'trailer', 'bibl', 'closer', 'cit', 'lg', 'list', 'figure', 'resource', 'quote'):
                if tag in ('head', 'subhead') and not close:
                    para('head'); hsc.append(int(a.get('rend') == 'sc') if tag == 'head' else -int(bool(hsc) and hsc[-1] == 1)); sc[0] += hsc[-1]
                elif tag in ('head', 'subhead') and close: cur[0] = None; sc[0] -= hsc.pop() if hsc else 0
                elif tag in ('p', 'item') and not close and not (cur[0] is not None and cur[0].kind == 'verse'): para()
                elif tag == 'l' and not close:
                    if cur[0] is not None and cur[0].kind == 'verse' and any(x[0] == 'c' for x in cur[0].items): cur[0].items.append(('br',))
                    else: para('verse')
                elif tag == 'lg' and close: cur[0] = None
                continue
            report['tag'].append(tag); continue
        txt = norm(html.unescape(t))
        if sc[0]: txt = txt.upper()
        for ch in txt:
            if ch == '\n': ch = ' '
            if cur[0] is None:
                if not ch.strip(): continue
                para()
            emit(ch)
    return paras


def region(start_pat, end_pat=None):
    i = BODY.find(start_pat); assert i >= 0, start_pat
    j = BODY.find(end_pat, i + len(start_pat)) if end_pat else len(BODY)
    assert j >= 0, end_pat
    return BODY[i:j]


where = {'page': 'iii', 'lf': '3', 'line': 0}
pref_xml = region('<div type="preface"', '<div type="toc"')
toc_xml = region('<div type="toc"', '<div type="chapter"')
i3 = BODY.find('<div type="chapter"'); i4 = BODY.find('<div type="chapter"', i3 + 10)
t3_xml, t4_xml = BODY[i3:i4], BODY[i4:]
P = {}
for name, x, pg in (('Pref', pref_xml, 'iii'), ('Cont', toc_xml, 'xxiii'), ('III', t3_xml, '1'), ('IV', t4_xml, '205')):
    where['page'] = pg
    P[name] = parse(x, where)


def plain(items): return ''.join(x[1] for x in items if x[0] == 'c')


units = []; titles = {}


def new_unit(uid, book, chap, n, kind, paras, unnum=False):
    u = {'id': uid, 'book': book, 'chap': chap, 'para': n, 'kind': kind, 'paras': paras}
    if unnum: u['unnumbered'] = True
    units.append(u); return u


# title page: one paragraph of Garrett's transcription
tp = Para('p', {'page': 'i', 'lf': '0', 'line': 0}); tp.items = [('c', ch, False, (), ('0', 0)) for ch in TITLE]
new_unit('Tit', 'Tit', '0', '0', 'title', [tp]); titles['Tit'] = 'Title page'
# preface: one unit a paragraph; a paragraph under 200 characters joins the one before
groups = []
for p in [p for p in P['Pref'] if p.kind != 'head']:
    if groups and len(plain(p.items).strip()) < 200: groups[-1].append(p)
    else: groups.append([p])
for n, g in enumerate(groups, 1): new_unit('Pref.%d' % n, 'Pref', '0', str(n), 'section', g)
titles['Pref'] = 'The Preface'
cont = [p for p in P['Cont'] if plain(p.items).strip().lower() != 'the contents']   # the section heads stay, as lines
for p in cont: p.kind = 'p'
if plain(cont[0].items).lower().startswith('the contents'):   # Garrett's label, run into the first line
    k = 0; n = 0
    while n < len('the contents') or cont[0].items[k][1] == ' ':
        if cont[0].items[k][0] == 'c': n += 1
        k += 1
    cont[0].items = cont[0].items[k:]
new_unit('Cont', 'Cont', '0', '0', 'contents', cont); titles['Cont'] = 'The Contents'


def treatise(book, paras, by_para):
    """Sections, and in them articles (a paragraph that opens with 'Art. I.' or a roman numeral and a stop) or, for the sections
    in by_para, paragraphs (one under 200 characters joins the one before). The text before section I is section 0."""
    sec = None; cur = None; lead = []; tparts = []
    for p in paras:
        txt = re.sub(r'\s+', ' ', plain(p.items)).strip()
        if p.kind in ('head', 'label'):
            m = re.match(r'^(TREATISE|SECTION)\s+([IVX]+)$', txt.upper())
            if m and m.group(1) == 'SECTION': sec = ROMAN[m.group(2)]; cur = None
            elif m: tparts.append(txt)
            elif sec is None: tparts.append(txt)
            else: titles.setdefault('%s.%d' % (book, sec), txt)
            continue
        if sec is None:
            if book == 'IV' and txt and not txt.startswith(('TREATISE', 'ILLUSTRATIONS')): sec = 0; titles['IV.0'] = 'Introduction'
            else: lead.append(p); continue
        bk = book
        if sec in by_para:
            if cur is not None and cur['chap'] == str(sec) and len(txt) < 200: cur['paras'].append(p); continue
            n = sum(1 for u in units if u['book'] == book and u['chap'] == str(sec)) + 1
            cur = new_unit('%s.%d.%d' % (book, sec, n), book, str(sec), str(n), 'section', [p]); continue
        bk = book + str(sec) if book == 'IV' else book
        m = re.match(r'^(?:Art\.\s*)?([IVXL]+)\.\s?', txt)
        if m and m.group(1) in ROMAN:
            n = ROMAN[m.group(1)]
            cur = new_unit('%s.%d.%d' % (book, sec, n), bk, str(sec), str(n), 'section', [p])
        elif cur is None:
            cur = new_unit('%s.%d.0' % (book, sec), bk, str(sec), '0', 'section', [p], unnum=True)
        else:
            cur['paras'].append(p)
    return tparts, lead


t3parts, t3lead = treatise('III', P['III'], ())
t4parts, t4lead = treatise('IV', P['IV'], (0, 1, 2, 3, 4, 5))
report['treatise III lead'] = t3parts; report['treatise IV lead'] = t4parts
titles['III'] = 'Treatise III: An Essay on the Nature and Conduct of the Passions'
titles['IV'] = 'Treatise IV: Illustrations upon the Moral Sense'
titles['IV6'] = 'Treatise IV: Illustrations upon the Moral Sense'
titles['IV6.6'] = titles.get('IV.6', '')
for book, lead in (('III', t3lead), ('IV', t4lead)):
    first = next(u for u in units if u['id'].startswith(book + '.'))
    first['paras'] = [p for p in lead if p.kind != 'head'] + first['paras']

# ---------- the textual notes: placed by lemma, in the pages and lines Garrett gives ----------
TN = []; COMMENTS = []
for m in re.finditer(r'<note type="other" id="lf0150_other_nt_(\d+)">\s*<label[^>]*>(.*?)</label>(.*?)</note>', TNX, re.S):
    lab = html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip()
    body = m.group(3)
    body = re.sub(r'(?<=[a-z])<pb [^>]*/>\s*(?=[a-z])', '', body)   # "commu<pb/> nicating"
    body = re.sub(r'<pb [^>]*/>', '', body)
    t = norm(html.unescape(re.sub(r'<[^>]+>', '', body))).strip()
    t = re.sub(r'\s+', ' ', t)
    # the lemma ends at the first ] outside brackets
    depth = 0; cut = None
    for i, ch in enumerate(t):
        if ch == '[': depth += 1
        elif ch == ']':
            if depth: depth -= 1
            else: cut = i; break
    mm = re.match(r'^(\d+)/(\d+)(?:–(?:(\d+)/)?(\d+))?$', lab.replace('-', '–'))
    if cut is None or not mm:
        # a note that describes a change (a marginal title added or dropped, a passage moved): an item without a place
        report['textual note without lemma or line'].append((m.group(1), lab, t[:70]))
        COMMENTS.append({'id': 'tn%03d' % int(m.group(1)), 'label': lab, 'p1': int(re.match(r'\d+', lab).group(0)), 'text': t}); continue
    lemma, reading = t[:cut].strip(), t[cut + 1:].strip()
    # Garrett's comments in the reading ([See ...]) and the pages of 1742 ([208]) go
    reading2 = re.sub(r'\s*\[(?:\d+|[ivxlc]+)\s*\]\s*', ' ', reading)
    reading3 = re.sub(r'\s*\[[^\[\]]{20,}\]', '', reading2)
    if reading3 != reading2: report['Garrett comments in readings removed'].append(m.group(1))
    reading = re.sub(r'\s+', ' ', reading3).strip()
    p1, l1 = int(mm.group(1)), int(mm.group(2)); p2 = int(mm.group(3) or p1); l2 = int(mm.group(4) or l1)
    TN.append({'id': 'tn%03d' % int(m.group(1)), 'label': lab, 'p1': p1, 'l1': l1, 'p2': p2, 'l2': l2, 'lemma': lemma, 'reading': reading})

# the streams: every character of every unit (text and notes) with its unit, part and place
STREAM = []   # (unit index, part, para index, item index, item)
for ui, u in enumerate(units):
    for pi, p in enumerate(u['paras']):
        for ii, x in enumerate(p.items):
            if x[0] == 'c': STREAM.append((ui, 't', pi, ii, x))
        for ni, n in enumerate(p.notes):
            if n['added']: continue
            for qi, q in enumerate(n['paras']):
                for ii, x in enumerate(q.items):
                    if x[0] == 'c': STREAM.append((ui, 'n', (pi, ni, qi), ii, x))


def foldc(t):
    t = unicodedata.normalize('NFD', t)
    t = ''.join(c for c in t if not unicodedata.combining(c)).replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'[\s*†]', '', t)


def fold(t): return foldc(t).lower()


# matching ignores spaces (Garrett's lemmas and text space quotation marks differently) and note marks
FLAT = []; IDX = []; FLATC = []
for k, e in enumerate(STREAM):
    f = foldc(e[4][1])
    if f: FLAT.append(f[0].lower()); FLATC.append(f[0]); IDX.append(k)
FLAT = ''.join(FLAT); FLATC = ''.join(FLATC)
LFPOS = [STREAM[IDX[i]][4][4] for i in range(len(FLAT))]


def lfnum(x):
    try: return int(x)
    except ValueError: return -1


# the line of each character: between two of Garrett's line numbers (every fifth line), by its place in the stretch
EST = [0.0] * len(FLAT); i = 0
while i < len(FLAT):
    j = i
    while j < len(FLAT) and LFPOS[j] == LFPOS[i]: j += 1
    ms = LFPOS[i][1]
    for q in range(i, j): EST[q] = (ms if ms else 1) + (5 if ms else 4) * (q - i) / max(1, j - i)
    i = j


def find_in(lo, hi, pat):
    out = []; i = FLAT.find(pat, lo)
    while 0 <= i < hi:
        out.append(i); i = FLAT.find(pat, i + 1)
    return out


def word_start(i, pat):
    # the match begins a word: the character before it in the stream is no letter or digit
    k = IDX[i]
    return not pat[0].isalnum() or k == 0 or not STREAM[k - 1][4][1].isalnum() or STREAM[k - 1][0] != STREAM[k][0]


def word_end(j, pat):
    k = IDX[j - 1]
    return not pat[-1].isalnum() or k + 1 >= len(STREAM) or not STREAM[k + 1][4][1].isalnum() or STREAM[k + 1][0] != STREAM[k][0]


PAGEPOS = collections.defaultdict(list); BODYMAX = {}
for i, (pg, ln) in enumerate(LFPOS):
    PAGEPOS[lfnum(pg)].append(i)
    if STREAM[IDX[i]][1] == 't': BODYMAX[lfnum(pg)] = max(BODYMAX.get(lfnum(pg), 0), EST[i])
placed = {}
for tn in TN:
    pages = [q for q in range(tn['p1'] - 1, tn['p2'] + 2) if PAGEPOS.get(q)]
    if not pages: report['textual note: page not found'].append(tn['id']); continue
    lo = min(PAGEPOS[q][0] for q in pages); hi = max(PAGEPOS[q][-1] for q in pages) + 1
    parts = [fold(x) for x in tn['lemma'].split('…')]; parts = [x for x in parts if x]
    if not parts: report['empty lemma'].append(tn['id']); continue
    p0c = [foldc(x) for x in tn['lemma'].split('…') if fold(x)][0]

    def score(i):
        pg = lfnum(LFPOS[i][0])
        d = 100 * (tn['p1'] - pg) if pg < tn['p1'] else 100 * (pg - tn['p1']) if pg > tn['p1'] else 0
        # a line below the last line of the text of the page: a footnote (Garrett numbers the lines of his notes on with the page)
        if tn['l1'] > BODYMAX.get(tn['p1'], 99) + 1:
            return d + (0.5 if STREAM[IDX[i]][1] == 'n' else 10)
        # a match in the lemma's case is better (Garrett's "that" is not the "That" of the next line)
        return d + abs(EST[i] - tn['l1']) + (0 if FLATC[i:i + len(p0c)] == p0c else 2)
    cands = []
    for i in find_in(lo, hi, parts[0]):
        if not word_start(i, parts[0]): continue
        j = i + len(parts[0]); ok = len(parts) == 1 or word_end(j, parts[0])
        for q in parts[1:]:
            j2 = FLAT.find(q, j)
            while j2 >= 0 and not (word_start(j2, q) and word_end(j2 + len(q), q)) and j2 - j <= 4000: j2 = FLAT.find(q, j2 + 1)
            if j2 < 0 or j2 - j > 4000: ok = False; break
            j = j2 + len(q)
        if ok and word_end(j, parts[-1]): cands.append((score(i), i, j))
    if not cands and len(parts) == 1:
        # Garrett's punctuation in the lemma may differ: without its last character, then its first ten letters
        for trim in (parts[0][:-1], parts[0][:10]):
            if len(trim) >= 4:
                cands = [(score(i), i, i + len(trim)) for i in find_in(lo, hi, trim)]
                if cands: report['lemma trimmed'].append((tn['id'], tn['lemma'][:50])); break
    if not cands: report['textual note not placed'].append((tn['id'], tn['label'], tn['lemma'][:60])); continue
    cands.sort(); sc, a, b = cands[0]
    if sc > 8: report['textual note far from its line'].append((tn['id'], tn['label'], LFPOS[a], round(sc, 1)))
    if len(cands) > 1 and cands[1][0] - sc < 1.5: report['textual note: two places within a line'].append(tn['id'])
    placed[tn['id']] = (a, b)
for tn in TN:
    if tn['id'] not in placed: continue
    a, b = placed[tn['id']]
    for k in range(IDX[a], IDX[b - 1] + 1):
        ui, part, pi, ii, x = STREAM[k]
        u = units[ui]
        if part == 't': items = u['paras'][pi].items
        else: items = u['paras'][pi[0]].notes[pi[1]]['paras'][pi[2]].items
        y = items[ii]; items[ii] = (y[0], y[1], y[2], y[3] + (tn['id'],), y[4])

# ---------- pages and scans ----------
SCAN = 'https://archive.org/details/bim_eighteenth-century_an-essay-on-the-nature-a_hutcheson-francis_1728/page/n%d/mode/1up'
RN = {'i': 1, 'ii': 2, 'iii': 3, 'iv': 4, 'v': 5, 'vi': 6, 'vii': 7, 'viii': 8, 'ix': 9, 'x': 10, 'xi': 11, 'xii': 12, 'xiii': 13, 'xiv': 14,
      'xv': 15, 'xvi': 16, 'xvii': 17, 'xviii': 18, 'xix': 19, 'xx': 20, 'xxi': 21, 'xxii': 22, 'xxiii': 23, 'xxiv': 24}


def leaf_of(pg):
    if pg is None: return None
    if pg == 'i': return 1
    if pg in RN: return RN[pg] - 1
    if pg.isdigit():
        n = int(pg); return n + 23 if n <= 103 else n + 25
    report['page without leaf'].append(pg); return None


# ---------- HTML ----------
ESC = {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#x27;'}
INNER = collections.defaultdict(collections.Counter)


def build(items, var_ids):
    chars = [list(x) for x in items]
    # hyphen at a page break: the break goes after the word
    for i, x in enumerate(chars):
        if x[0] == 'pb' and i > 0 and chars[i - 1][0] == 'c' and chars[i - 1][1] == '-' and i + 1 < len(chars) and chars[i + 1][0] == 'c' and chars[i + 1][1].isalpha():
            j = i + 1
            while j < len(chars) and chars[j][0] == 'c' and (chars[j][1].isalnum() or chars[j][1] in "’'"): j += 1
            p = chars[i]; del chars[i]; chars.insert(j - 1, p)
    seq = []
    for x in chars:
        if x[0] == 'note': continue
        if x[0] == 'br': x = ['c', ' ', False, (), None]
        if x[0] == 'c' and x[1] in '\n\t\r': x = ['c', ' '] + list(x[2:])
        if x[0] == 'c' and x[1] == ' ' and (not seq or (seq[-1][0] == 'c' and seq[-1][1] == ' ') or seq[-1][0] == 'para'): continue
        if x[0] == 'para':
            while seq and seq[-1][0] == 'c' and seq[-1][1] == ' ': seq.pop()
            k = len(seq)
            while k and seq[k - 1][0] == 'pb': k -= 1
            if not k or seq[k - 1][0] == 'para': continue
            seq.insert(k, ['para']); continue
        seq.append(list(x))
    while seq and seq[-1][0] == 'c' and seq[-1][1] == ' ': seq.pop()
    while seq and seq[-1][0] == 'para': seq.pop()
    cs = [k for k, x in enumerate(seq) if x[0] == 'c']
    for n, k in enumerate(cs):
        if seq[k][1] != ' ': continue
        pv = seq[cs[n - 1]] if n else None; nx = seq[cs[n + 1]] if n + 1 < len(cs) else None
        if not pv or not nx: seq[k][2] = False; seq[k][3] = (); continue
        com = []
        for u, w in zip(pv[3], nx[3]):
            if u != w: break
            com.append(u)
        seq[k][2] = bool(pv[2] and nx[2]); seq[k][3] = tuple(com)
    out = []; run = None

    def flush():
        if not run: return
        h = ''.join(ESC.get(c, c) for c in run[2])
        if run[1]: h = '<i>%s</i>' % h
        if run[0]: h = '<span class="v73" data-v="%s">%s</span>' % (run[0], h)
        out.append(h)
    for x in seq:
        if x[0] == 'c':
            for v in x[3]:
                INNER[v][x[3][-1]] += 1
                if v not in var_ids: var_ids.append(v)
            sig = (x[3][-1] if x[3] else '', bool(x[2]))
            if run and (run[0], run[1]) == sig: run[2].append(x[1])
            else: flush(); run = [sig[0], sig[1], [x[1]]]
        else:
            flush(); run = None
            out.append('\x00PB%s\x00' % x[1] if x[0] == 'pb' else '\x00P\x00')
    flush()
    return ''.join(out)


TND = {t['id']: t for t in TN}


def content(tn):
    r = tn['reading']
    if r in ('om.', 'om'): return '1742 omits: %s Garrett, textual note %s.' % (tn['lemma'], tn['label'])
    return '1742: %s (1728: %s). Garrett, textual note %s.' % (r, tn['lemma'], tn['label'])


sections = []; vars_ = []; seen = set(); added = 0
for u in units:
    items = []; margins = []; notes = []
    for i, p in enumerate(u['paras']):
        if i and items: items.append(('para',))
        base = len(notes)
        for x in p.items: items.append(('note', x[1] + base) if x[0] == 'note' else x)
        notes += p.notes
        margins += [m for m in p.margins if m]
    vids = []
    h = build(items, vids)
    nrecs = []; addvars = []
    for n in notes:
        nitems = []
        for i, q in enumerate(n['paras']):
            if i: nitems.append(('para',))
            nitems += [x for x in q.items if x[0] != 'note']
        nh = build(nitems, [] if n['added'] else vids)
        nh = re.sub(r'\x00PB([^\x00]+)\x00', ' ', nh).replace('\x00P\x00', ' ')
        nh = re.sub(r'\s+', ' ', nh).strip()
        if n['added']:
            # a footnote of 1742: an item of the variants layer, not a note of the 1728 text
            added += 1
            txt = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', nh))).strip()
            addvars.append({'id': 'add%02d' % added, 'unit': u['id'], 'type': '1742',
                            'content': '1742 adds a footnote: %s %s' % (n['mark'], txt), 'placed': False})
            continue
        nrecs.append({'mark': n['mark'], 'html': nh})
    pages = []; first = u['paras'][0].where.get('page')

    def add_page(pg):
        lf = leaf_of(pg)
        rec = {'vol': '1728', 'scan': (lf + 1) if lf is not None else 0, 'printed': pg or '', 'leaf': lf if lf is not None else 0}
        if lf is not None: rec['z'] = SCAN % lf
        pages.append(rec)
    add_page(first)

    def pbsub(m):
        add_page(m.group(1)); q = pages[-1]
        return '<span class="pb" data-pg="1728:%d"> p. %s </span>' % (q['scan'], m.group(1))
    h = re.sub(r'\x00PB([^\x00]+)\x00', pbsub, h)
    h = h.replace('\x00P\x00', '<span class="para"></span>')
    h = re.sub(r'\s*(<span class="para"></span>)\s*', r'\1', h)
    h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)(<span class="para"></span>)', r'\2\1', h)
    m_end = re.search(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*$', h)
    if m_end: h = h[:m_end.start()]; pages.pop(); report['page break at the end of a unit, moved on'].append(u['id'])
    pseen = set(); pages[:] = [q for q in pages if not (q['printed'] in pseen or pseen.add(q['printed']))]
    rec = {'id': u['id'], 'book': u['book'], 'chap': u['chap'], 'para': u['para'], 'kind': u['kind'], 'html': h, 'notes': nrecs,
           'pages': pages, 'margin': ' · '.join(margins), 'citedBy': []}
    if u.get('unnumbered'): rec['unnumbered'] = True
    sections.append(rec)
    same = {v: INNER[v].most_common(1)[0][0] for v in dict.fromkeys(vids) if v not in INNER[v]}
    for v in dict.fromkeys(vids):
        tn = TND[v]
        if v in same:
            seen.add(v); vars_.append({'id': v, 'unit': u['id'], 'type': '1742', 'content': content(tn), 'same': same[v]})
            report['two notes on the same words'].append((v, same[v])); continue
        if v in seen:
            v2 = v + '.2'
            rec['html'] = rec['html'].replace('data-v="%s"' % v, 'data-v="%s"' % v2)
            for nr in rec['notes']: nr['html'] = nr['html'].replace('data-v="%s"' % v, 'data-v="%s"' % v2)
            report['variant in two units'].append(v)
            vars_.append({'id': v2, 'unit': u['id'], 'type': '1742', 'content': content(tn).replace('(Garrett', '(continued from the unit before; Garrett')})
            continue
        seen.add(v); vars_.append({'id': v, 'unit': u['id'], 'type': '1742', 'content': content(tn)})
    vars_ += addvars
# notes not placed: an item without a place, in the unit of their page
for tn in TN:
    if tn['id'] in seen: continue
    pg = str(tn['p1']); ui = next((STREAM[k][0] for k in range(len(STREAM)) if STREAM[k][4][4][0] == pg), None)
    if ui is None: report['textual note without unit'].append(tn['id']); continue
    vars_.append({'id': tn['id'], 'unit': units[ui]['id'], 'type': '1742', 'content': content(tn), 'placed': False})

for c in COMMENTS:
    pg = str(c['p1']); ui = next((e[0] for e in STREAM if e[4][4][0] == pg), None)
    if ui is None: report['textual note without unit'].append(c['id']); continue
    vars_.append({'id': c['id'], 'unit': units[ui]['id'], 'type': '1742', 'content': 'Garrett, textual note %s: %s' % (c['label'], c['text']), 'placed': False})
data = {'sections': sections, 'titles': titles, 'rows': [], 'vars': vars_}
os.makedirs(OUT, exist_ok=True)
json.dump(data, open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(report, open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
L = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in sections)
print(len(sections), 'units', dict(collections.Counter(x['book'] for x in sections)), 'notes', sum(len(x['notes']) for x in sections),
      'margins', sum(1 for x in sections if x['margin']))
print('textual notes', len(TN), 'placed', len(placed), '; variants', len(vars_), 'unplaced', sum(1 for v in vars_ if v.get('placed') is False), 'added footnotes', added)
print('length min/median/max', L[0], L[len(L) // 2], L[-1])
for k, v in report.items():
    if k in ('treatise III lead', 'treatise IV lead'): continue
    print(' ', k, len(v) if isinstance(v, list) else v, (v[:6] if isinstance(v, list) else ''))
