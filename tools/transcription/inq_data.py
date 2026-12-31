# Build the data of the Inquiry edition from Leidhold's text in the Liberty Fund XML (OLL title 2462, Hutcheson_1458.xml).
# Usage: python3 tools/transcription/inq_data.py <Hutcheson_1458.xml> <out dir>
# Writes <out>/data.json (sections, titles, vars) and <out>/report.json.
# The text is the second edition (London 1726, Leidhold's B). Kept: the title page, the dedication, the preface, the contents,
# Treatise I and Treatise II with Hutcheson's notes (* and †) and his marginal titles. Left out: Leidhold's introduction, note on
# the text, acknowledgments, his explanatory notes (lower-case roman numerals) and the index. His textual notes (arabic numerals)
# make the variants layer: ∥n ... ∥ marks the 1726 words a note speaks of; a number without bars marks a place where another
# edition adds words; superscript letters pair the bars of variants inside variants.
# The 1726 page breaks are Leidhold's [n]; the pages link to the Boston copy on archive.org (inquiryintoorigi1726hutc).
import collections, html, json, os, re, sys

SRC, OUT = sys.argv[1], sys.argv[2]
s = open(SRC, encoding='utf-8').read()
# Leidhold's slips that the 1726 print corrects (tools/transcription/inq_qc.py and the scans)
FIX = [('M &#x2212;&#x003D; I,', 'M &#x2212; I,')]   # p. 184: "BA=M—SA=M—I"
for a, b in FIX:
    assert s.count(a) == 1, a; s = s.replace(a, b)
A = s.find('<div type="part"'); B = s.find('<div type="notes"')
BODY, NOTES = s[A:B], s[B:]
report = collections.defaultdict(list)

# ---------- the textual notes ----------
TN = {}
for m in re.finditer(r'<note type="endnote" id="(n\d+)">\s*<label[^>]*>([^<]*)</label>(.*?)</note>', NOTES, re.S):
    t = m.group(3).replace('&#x005B;', '[').replace('&#x005D;', ']')
    t = re.sub(r'<hi rend="ital">(.*?)</hi>', r'\1', t, flags=re.S)
    TN[m.group(1)] = {'n': m.group(2).strip().rstrip('.'), 'text': html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t))).strip()}
for v in TN.values(): v['text'] = re.sub(r'\s+([,.;:])', r'\1', v['text'])

YEAR = [(r'\bAlterations and Additions\b', 'Alterations and Additions 1726'), (r'\bB \[Errata', '1726 errata'),
        (r'\bA\d?\b', '1725'), (r'\bC\b', '1729'), (r'\bD\d?\b', '1738')]


def vtype(t):
    """The editions a textual note names, by year, in the order of the editions."""
    head = t.split(':')[0] if ':' in t[:120] else t[:160]
    if not any(re.search(pat, head) for pat, y in YEAR): head = t
    ys = []
    for pat, y in YEAR:
        if re.search(pat, head) and y not in ys: ys.append(y)
    order = ['1725', 'Alterations and Additions 1726', '1726 errata', '1729', '1738']
    ys.sort(key=order.index)
    return ', '.join(ys) or '1726'


# ---------- formulas: the XML gives images (lf1458_figure_eqNNN.jpg); read from the 1726 scans ----------
FORMULA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inq_formulas.json'), encoding='utf-8'))

# ---------- the stream ----------
EDNOTE = re.compile(r'^[ivxlc]+\.?\s*$')
TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)


class Para:
    def __init__(self, kind, where):
        self.kind = kind; self.where = where; self.items = []; self.margins = []; self.notes = []; self.label = None
        self.unplaced = []   # variant ids in the margin titles and heads of this paragraph


# Leidhold's text where its marks do not pair: a ref whose opening bar is missing; a variant whose closing bar is missing
# (closed at the end of its paragraph)
OPENS = {'n0237'}             # margin "Probability, Simily∥, Metaphor": the bar before "Simily" is missing
CLOSE_AT_PARA_END = {'n0789'}  # "∥: Or thus, in advantageous Virtue ... becomes positive." (omitted in D2, D3): no closing bar
COUNT = collections.Counter()  # characters each variant covers
POINT = set()   # notes without bars (a place where another edition adds words): 'point' in vars (tools/transcription/inq_changes.py)


def parse(xml, where, outer=()):
    """Parse a stretch of XML into paragraphs: lists of ('c', ch, ital, vars) / ('pb', n) / ('note', i) / ('br',) / ('ins', vid).
    outer: the variants open around a note call, which cover the whole note."""
    paras = []; cur = [None]
    stack_tags = []
    ital = [0]; sc = [0]
    vstack = []       # open variants: [id, letter]
    eat_bar = [False]
    last_open = [None]
    page = where.setdefault('page', None)

    def para(kind='p'):
        if cur[0] is not None:
            for v in [v for v in vstack if v[0] in CLOSE_AT_PARA_END]:
                vstack.remove(v); report['closed at the end of its paragraph'].append(v[0])
        if cur[0] is not None and not any(x[0] == 'c' and x[1].strip() for x in cur[0].items) and not cur[0].notes:
            # an empty paragraph: keep its page breaks, margins and variants for the next one
            p = Para(kind, dict(where)); p.items = [x for x in cur[0].items if x[0] != 'c']; p.margins = cur[0].margins
            p.unplaced = cur[0].unplaced; cur[0] = p; paras[-1] = p; return
        cur[0] = Para(kind, dict(where)); paras.append(cur[0])

    def emit(ch):
        if cur[0] is None: para()
        ids = tuple(outer) + tuple(v[0] for v in vstack)
        if ch.strip():
            for v in ids: COUNT[v] += 1
        cur[0].items.append(('c', ch, bool(ital[0]), ids))

    def close_var(idx):
        v = vstack.pop(idx)
        if not COUNT[v[0]]:   # nothing between the bars: a place, like a number without bars
            if cur[0] is None: para()
            cur[0].items.append(('ins', v[0])); POINT.add(v[0])

    toks = TOK.findall(xml); k = 0
    while k < len(toks):
        t = toks[k]; k += 1
        if t.startswith('<!--'): continue
        if t.startswith('<'):
            m = re.match(r'<(/?)(\w+)([^>]*?)(/?)>', t, re.S)
            close, tag, attrs, selfc = m.group(1), m.group(2), m.group(3), m.group(4)
            a = dict(re.findall(r'(\w+)="([^"]*)"', attrs))
            if tag == 'pb':
                if a.get('ed') == '1726':
                    # skip its content [n]
                    while not toks[k].startswith('</pb'): k += 1
                    k += 1
                    if cur[0] is None: para()
                    cur[0].items.append(('pb', a['n'])); where['page'] = a['n']
                continue
            if tag == 'note' and not close:
                # capture the whole note
                depth = 1; j = k; body = []
                while depth:
                    x = toks[j]; j += 1
                    if re.match(r'<note\b', x): depth += 1
                    elif x.startswith('</note'): depth -= 1
                    if depth: body.append(x)
                k = j; inner = ''.join(body)
                if a.get('type') == 'margin':
                    sub = parse(inner, dict(where))
                    txt = ''.join(x[1] for p in sub for x in p.items if x[0] == 'c').strip()
                    vids = sorted({v for p in sub for x in p.items if x[0] == 'c' for v in x[3]} | {v for p in sub for v in p.unplaced} |
                                  {x[1] for p in sub for x in p.items if x[0] == 'ins'})
                    if cur[0] is None: para()
                    cur[0].margins.append(txt); cur[0].unplaced += vids
                    continue
                lab = re.search(r'<label[^>]*>([^<]*)</label>', inner)
                lab = html.unescape(lab.group(1)).strip() if lab else ''
                if EDNOTE.match(lab) or lab in ('i', 'ii'): continue   # Leidhold's note
                inner = re.sub(r'<label[^>]*>[^<]*</label>', '', inner, count=1)
                sub = parse(inner, dict(where), outer=tuple(outer) + tuple(v[0] for v in vstack))
                if cur[0] is None: para()
                cur[0].notes.append({'mark': lab, 'paras': sub})
                cur[0].items.append(('note', len(cur[0].notes) - 1))
                continue
            if tag == 'ref':
                txt = toks[k] if not toks[k].startswith('<') else ''
                if txt: k += 1
                assert toks[k].startswith('</ref'), toks[k - 2:k + 2]; k += 1
                if a['type'] == 'footnote': continue   # the call: the note element that follows places it
                if a['type'] == 'tocpage': continue
                assert a['type'] == 'endnote'
                vid = a['target']
                # an opening bar right before?
                if vid in OPENS or (cur[0] is not None and cur[0].items and cur[0].items[-1][0] == 'c' and cur[0].items[-1][1] == '∥'):
                    if vid not in OPENS: cur[0].items.pop()
                    letter = None
                    m2 = re.match(r'<hi rend="sup">', toks[k]) if k < len(toks) else None
                    if m2 and re.fullmatch(r'[a-z]', toks[k + 1]):
                        letter = toks[k + 1]; k += 3
                    vstack.append([vid, letter]); last_open[0] = vid
                else:
                    # an insertion point: anchored later on the word before; a letter after it pairs nothing (n0631, n1177)
                    if k + 1 < len(toks) and toks[k] == '<hi rend="sup">' and re.fullmatch(r'[a-z]', toks[k + 1]):
                        report['letter after a number without bars'].append((vid, toks[k + 1])); k += 3
                    if cur[0] is None: para()
                    cur[0].items.append(('ins', vid)); POINT.add(vid)
                continue
            if tag == 'hi':
                if close:
                    r = stack_tags.pop()
                    if r == 'ital': ital[0] -= 1
                    elif r == 'sc': sc[0] -= 1
                    continue
                r = a.get('rend')
                if r == 'sup':
                    letters = toks[k]; k += 1; assert toks[k].startswith('</hi'); k += 1
                    assert re.fullmatch(r'[a-z]+', letters), letters
                    for L in letters:
                        idx = max((i for i, v in enumerate(vstack) if v[1] == L), default=None)
                        if idx is None:
                            # the opening has no letter (n1192): the closing letter closes the last variant without one
                            idx = max((i for i, v in enumerate(vstack) if v[1] is None), default=None)
                            report['closing letter without opening'].append((where.get('page'), letters, vstack[idx][0] if idx is not None else None))
                            if idx is None: continue
                        close_var(idx)
                    eat_bar[0] = True
                    continue
                stack_tags.append(r)
                if r == 'ital': ital[0] += 1
                elif r == 'sc': sc[0] += 1
                continue
            if tag == 'math':
                rid = re.search(r'target="([^"]+)"', ''.join(toks[k:k + 3])).group(1)
                while not toks[k].startswith('</math'): k += 1
                k += 1
                f = FORMULA.get(rid)
                if f is None: report['formula not read'].append(rid); f = '[formula]'
                for ch in f['text'] if isinstance(f, dict) else f: emit(ch)
                continue
            if tag == 'br':
                emit(' '); continue
            if tag in ('PlaceName', 'date'): continue
            if tag in ('div', 'p', 'l', 'item', 'head', 'label', 'salute', 'signed', 'trailer', 'bibl', 'closer', 'cit', 'lg', 'list',
                       'titlepage', 'doctitle', 'titlepart', 'docauthor', 'figure', 'resource', 'opener', 'dateline'):
                if tag == 'head' and not close:
                    para('head')
                elif tag == 'head' and close:
                    cur[0] = None
                elif tag == 'label' and not close and re.match(r'^[∥\s]*(TREATISE|SECTION)\b', html.unescape(re.sub(r'<ref[^>]*>[^<]*</ref>|<[^>]+>', '', ''.join(toks[k:k + 6])))):
                    para('label')
                elif tag == 'label' and close and cur[0] is not None and cur[0].kind == 'label':
                    cur[0] = None
                elif tag in ('p', 'item', 'salute', 'signed', 'trailer', 'opener', 'dateline') and not close:
                    para()
                elif tag == 'l' and not close:
                    if cur[0] is not None and cur[0].kind == 'verse' and any(x[0] == 'c' for x in cur[0].items): cur[0].items.append(('br',))
                    else: para('verse')
                elif tag == 'bibl' and not close:
                    if cur[0] is None or cur[0].kind != 'verse': para()
                    else: cur[0].items.append(('br',))
                continue
            report['tag'].append(tag)
            continue
        # text
        txt = html.unescape(t)
        if sc[0]: txt = txt.upper()
        for i, ch in enumerate(txt):
            if ch == '∥':
                nxt = txt[i + 1:] if i + 1 < len(txt) else ''
                if not nxt and k < len(toks) and toks[k].startswith('<ref type="endnote"'):
                    emit('∥'); continue   # an opening bar: the ref takes it
                if eat_bar[0]: eat_bar[0] = False; continue
                idx = max((i2 for i2, v in enumerate(vstack) if v[1] is None), default=None)
                if idx is None:
                    if vstack: idx = len(vstack) - 1; report['bar closes a lettered variant'].append((where.get('page'), vstack[idx][0]))
                    else: report['stray bar'].append(where.get('page')); continue
                close_var(idx)
                continue
            if ch == '\n': ch = ' '
            if cur[0] is None:
                if not ch.strip(): continue
                para()
            emit(ch)
    if vstack: report['variants left open'].append((where.get('page'), [v[0] for v in vstack]))
    return paras


# ---------- split the body into its parts ----------
def region(start_pat, end_pat=None, base=BODY):
    i = base.find(start_pat); assert i >= 0, start_pat
    j = base.find(end_pat, i + len(start_pat)) if end_pat else len(base)
    return base[i:j]


where = {'page': None}
title_xml = BODY[:BODY.find('<div type="dedication"')]
ded_xml = region('<div type="dedication"', '<div type="preface"')
pref_xml = region('<div type="preface"', '<div type="toc"')
toc_xml = region('<div type="toc"', '<div type="section" id="lf1458_div_024">')
t1_xml = region('<div type="section" id="lf1458_div_024">', '<div type="section" id="lf1458_div_033">')
t2_xml = region('<div type="section" id="lf1458_div_033">')

P = {}
START = {'Tit': 'i', 'Ded': 'iii', 'Pref': 'ix', 'Cont': 'xxiv', 'I': '1', 'II': '110'}   # the page each part begins on (II: its half-title, p. [110])
for name, x in (('Tit', title_xml), ('Ded', ded_xml), ('Pref', pref_xml), ('Cont', toc_xml), ('I', t1_xml), ('II', t2_xml)):
    where['page'] = START[name]
    P[name] = parse(x, where)


def plain(items): return ''.join(x[1] for x in items if x[0] == 'c')


# ---------- units ----------
units = []   # {'id', 'book', 'chap', 'para', 'kind', 'paras': [Para], 'unplaced': [vid]}
titles = {}


def new_unit(uid, book, chap, n, kind, paras, unnum=False):
    u = {'id': uid, 'book': book, 'chap': chap, 'para': n, 'kind': kind, 'paras': paras, 'unplaced': []}
    if unnum: u['unnumbered'] = True
    units.append(u); return u


def heads_vars(p): return sorted({v for x in p.items if x[0] == 'c' for v in x[3]} | {x[1] for x in p.items if x[0] == 'ins'} | set(p.unplaced))


# title page: all its paragraphs; the variants in it are marked in the text
new_unit('Tit', 'Tit', '0', '0', 'title', [p for p in P['Tit'] if p.kind != 'head'])
titles['Tit'] = 'Title page'
# dedication
ded = [p for p in P['Ded'] if p.kind != 'head']
dh = [p for p in P['Ded'] if p.kind == 'head']
u = new_unit('Ded', 'Ded', '0', '0', 'section', dh + ded)
titles['Ded'] = re.sub(r'\s+', ' ', plain(dh[0].items)).strip()
# preface: one unit a paragraph; a paragraph under 200 characters joins the one before
pp = [p for p in P['Pref'] if p.kind != 'head']
groups = []
for p in pp:
    if groups and len(plain(p.items).strip()) < 200: groups[-1].append(p)
    else: groups.append([p])
for n, g in enumerate(groups, 1):
    new_unit('Pref.%d' % n, 'Pref', '0', str(n), 'section', g)
titles['Pref'] = 'The Preface'
# contents
new_unit('Cont', 'Cont', '0', '0', 'contents', [p for p in P['Cont'] if p.kind != 'head'])
titles['Cont'] = 'The Contents'

ROMAN = {r: i for i, r in enumerate('I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV XXV'.split(), 1)}


def treatise(book, paras):
    """Sections and articles. A paragraph that opens with a roman numeral and a stop (or 'Art. I.') begins an article."""
    sec = None; cur = None; lead = []; pending_vars = []
    tparts = []
    for p in paras:
        txt = re.sub(r'\s+', ' ', plain(p.items)).strip()
        if p.kind == 'label':
            m = re.match(r'^(TREATISE|SECTION)\s+([IVX]+)', txt)
            if m.group(1) == 'SECTION':
                sec = ROMAN[m.group(2)]; cur = None
            pending_vars += heads_vars(p); continue
        if p.kind == 'head':
            pending_vars += heads_vars(p)
            if sec is None: tparts.append(txt)
            else: titles.setdefault('%s.%d' % (book, sec), txt)
            if txt.startswith('Introduction'):
                sec = 0; cur = None; titles['%s.0' % book] = 'Introduction'
            continue
        if sec is None:
            tparts.append(txt); pending_vars += heads_vars(p) if False else []
            lead.append(p); continue
        m = re.match(r'^(?:Art\.\s*)?([IVXL]+)\.\s', txt)
        if m and m.group(1) in ROMAN:
            n = ROMAN[m.group(1)]
            cur = new_unit('%s.%d.%d' % (book, sec, n), book, str(sec), str(n), 'section', [p])
        elif cur is None:
            cur = new_unit('%s.%d.0' % (book, sec), book, str(sec), '0', 'section', [p], unnum=True)
        else:
            cur['paras'].append(p)
        if pending_vars: cur['unplaced'] += pending_vars; pending_vars = []
    return tparts, lead, pending_vars


t1parts, t1lead, rest1 = treatise('I', P['I'])
t2parts, t2lead, rest2 = treatise('II', P['II'])
report['treatise I lead'] = t1parts; report['treatise II lead'] = t2parts
titles['I'] = 'Treatise I: An Inquiry Concerning Beauty, Order, &c.'
titles['II'] = 'Treatise II: An Inquiry Concerning Moral Good and Evil'
# the lead paragraphs of each treatise (its half-title, the motto of Treatise II): the first unit of the treatise takes them
for book, lead in (('I', t1lead), ('II', t2lead)):
    first = next(u for u in units if u['book'] == book)
    first['paras'] = lead + first['paras']
if rest1 or rest2: report['variants after the last unit'].append(rest1 + rest2)

# ---------- pages and scans ----------
PN = json.load(open(os.path.join(os.path.dirname(SRC), '..', 'ia', 'page_numbers.json')))['pages']
LEAF = {}
for q in PN:
    if q['pageNumber']: LEAF.setdefault(q['pageNumber'], q['leafNum'] - 1)
FRONT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inq_front_leaves.json')))
SCAN = 'https://archive.org/details/inquiryintoorigi1726hutc/page/n%d/mode/1up'


def leaf_of(pg):
    if pg is None: return None
    if pg in FRONT: return FRONT[pg]
    if pg == '110': return 142   # the half-title of Treatise II, before p. 111
    if pg.isdigit():
        n = int(pg)
        if str(n) in LEAF and LEAF[str(n)] == n + 33: return n + 33
        return n + 33
    report['page without leaf'].append(pg); return None


# ---------- HTML ----------
INNER = collections.defaultdict(collections.Counter)   # variant -> the innermost variants of its characters


def build(items, var_ids, notes=None, part_notes=None):
    """items -> html with <i>, <span class="v73">, page breaks, paragraph marks, note calls."""
    out = []; open_v = []; ital = False
    # insertion points: the word before (or after) takes the variant
    chars = [list(x) for x in items]
    for i, x in enumerate(chars):
        if x[0] != 'ins': continue
        j = i - 1
        while j >= 0 and not (chars[j][0] == 'c' and chars[j][1].isalnum()): j -= 1
        end = j
        while j >= 0 and chars[j][0] == 'c' and (chars[j][1].isalnum() or chars[j][1] in "’'-"): j -= 1
        if end < 0:
            j = i + 1
            while j < len(chars) and not (chars[j][0] == 'c' and chars[j][1].isalnum()): j += 1
            st = j
            while j < len(chars) and chars[j][0] == 'c' and chars[j][1].isalnum(): j += 1
            rng = range(st, j)
        else: rng = range(j + 1, end + 1)
        for q in rng: chars[q][3] = tuple(chars[q][3]) + (x[1],)
    # hyphen at a page break: the break goes after the word
    for i, x in enumerate(chars):
        if x[0] == 'pb' and i > 0 and chars[i - 1][0] == 'c' and chars[i - 1][1] == '-' and i + 1 < len(chars) and chars[i + 1][0] == 'c' and chars[i + 1][1].isalpha():
            j = i + 1
            while j < len(chars) and chars[j][0] == 'c' and (chars[j][1].isalnum() or chars[j][1] in "’'"): j += 1
            pb = chars[i]; del chars[i]; del chars[i - 1]
            chars.insert(j - 2, pb)
    # whitespace: one space; none at the ends or next to a paragraph mark; a space takes the marks its two neighbours share
    seq = []
    for x in chars:
        if x[0] in ('note', 'ins'): continue
        if x[0] == 'br': x = ['c', ' ', False, ()]
        if x[0] == 'c' and x[1] in '\n\t\r': x = ['c', ' '] + list(x[2:])
        if x[0] == 'c' and x[1] == ' ' and (not seq or (seq[-1][0] == 'c' and seq[-1][1] == ' ') or seq[-1][0] == 'para'): continue
        if x[0] == 'para':
            while seq and seq[-1][0] == 'c' and seq[-1][1] == ' ': seq.pop()
            k = len(seq)
            while k and seq[k - 1][0] == 'pb': k -= 1   # a paragraph mark goes before the page breaks at the same place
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
    # runs of the same marks, as viewer/compose.js builds them: the variant outside the italics
    out = []; run = None
    def flush():
        if not run: return
        h = ''.join(ESC.get(c, c) for c in run[2])
        if run[1]: h = '<i>%s</i>' % h
        if run[0]: h = '<span class="v73" data-v="%s">%s</span>' % (run[0], h)
        out.append(h)
    for x in seq:
        if x[0] == 'c':
            # one variant a character, the innermost: an outer variant keeps the characters around the inner one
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


ESC = {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#x27;'}


def tidy(h): return h


sections = []; vars_ = []; seen = set(); CONT = collections.Counter()
for u in units:
    items = []
    margins = []; unplaced = list(u['unplaced']); notes = []
    for i, p in enumerate(u['paras']):
        if i and items: items.append(('para',))
        base = len(notes)
        for x in p.items:
            items.append(('note', x[1] + base) if x[0] == 'note' else x)
        notes += p.notes
        margins += [m for m in p.margins if m]
        unplaced += p.unplaced
    vids = []
    h = build(items, vids)
    # notes
    nrecs = []
    for n in notes:
        nitems = []
        for i, p in enumerate(n['paras']):
            if i: nitems.append(('para',))
            nitems += [x for x in p.items if x[0] != 'note']
            unplaced += p.unplaced
        nh = tidy(build(nitems, vids))
        nh = re.sub(r'\x00PB([^\x00]+)\x00', lambda m: '\x00PB%s\x00' % m.group(1), nh)
        nrecs.append({'mark': n['mark'], 'html': nh})
    # pages: the unit's first page is the page current at its start
    pages = []
    first = u['paras'][0].where.get('page')
    def add_page(pg):
        lf = leaf_of(pg)
        rec = {'vol': '1726', 'scan': (lf + 1) if lf is not None else 0, 'printed': pg or '', 'leaf': lf if lf is not None else 0}
        if lf is not None: rec['z'] = SCAN % lf
        pages.append(rec)
    add_page(first)
    def pbsub(m):
        add_page(m.group(1)); q = pages[-1]
        return '<span class="pb" data-pg="1726:%d"> p. %s </span>' % (q['scan'], m.group(1))
    h = tidy(h)
    h = re.sub(r'\x00PB([^\x00]+)\x00', pbsub, h)
    h = re.sub(r'\x00N(\d+)\x00', lambda m: '', h)   # note calls: placed by the converter from the notes list
    h = h.replace('\x00P\x00', '<span class="para"></span>')
    h = re.sub(r'\s*(<span class="para"></span>)\s*', r'\1', h)
    h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)(<span class="para"></span>)', r'\2\1', h)
    m_end = re.search(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*$', h)
    if m_end: h = h[:m_end.start()]; pages.pop(); report['page break at the end of a unit, moved on'].append(u['id'])
    for nr in nrecs:
        nr['html'] = re.sub(r'\x00PB([^\x00]+)\x00', ' ', nr['html']).replace('\x00P\x00', ' ')
        nr['html'] = re.sub(r'\s+', ' ', nr['html']).strip()
    rec = {'id': u['id'], 'book': u['book'], 'chap': u['chap'], 'para': u['para'], 'kind': u['kind'], 'html': h, 'notes': nrecs,
           'pages': pages, 'margin': ' · '.join(margins), 'citedBy': []}
    if u.get('unnumbered'): rec['unnumbered'] = True
    sections.append(rec)
    # two notes on the same words: the outer one is never the innermost; it takes the inner one's place (same)
    same = {v: INNER[v].most_common(1)[0][0] for v in dict.fromkeys(vids) if v not in INNER[v]}
    for v in dict.fromkeys(vids):
        if v in same:
            seen.add(v)
            vars_.append({'id': v, 'unit': u['id'], 'type': vtype(TN[v]['text']), 'content': 'Leidhold, textual note %s: %s' % (TN[v]['n'], TN[v]['text']),
                          'same': same[v]})
            report['two notes on the same words'].append((v, same[v]))
            continue
        if v in seen:
            # a variant that runs on into the next unit: a second item, marked as continued (a third unit: .3)
            CONT[v] += 1; v2 = v + '.%d' % (CONT[v] + 1)
            rec['html'] = rec['html'].replace('data-v="%s"' % v, 'data-v="%s"' % v2)
            for nr in rec['notes']: nr['html'] = nr['html'].replace('data-v="%s"' % v, 'data-v="%s"' % v2)
            report['variant in two units'].append(v)
            vars_.append({'id': v2, 'unit': u['id'], 'type': vtype(TN[v]['text']),
                          'content': 'Leidhold, textual note %s (continued from the unit before): %s' % (TN[v]['n'], TN[v]['text'])})
            continue
        seen.add(v)
        vars_.append({'id': v, 'unit': u['id'], 'type': vtype(TN[v]['text']), 'content': 'Leidhold, textual note %s: %s' % (TN[v]['n'], TN[v]['text'])})
    for v in dict.fromkeys(unplaced):
        if v in seen or v in vids: continue
        seen.add(v)
        vars_.append({'id': v, 'unit': u['id'], 'type': vtype(TN[v]['text']), 'content': 'Leidhold, textual note %s: %s' % (TN[v]['n'], TN[v]['text']),
                      'placed': False})

for v in vars_:
    if v['id'] in POINT: v['point'] = True
missing = sorted(set(TN) - seen)
report['textual notes not placed'] = missing
data = {'sections': sections, 'titles': titles, 'rows': [], 'vars': vars_}
os.makedirs(OUT, exist_ok=True)
json.dump(data, open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(report, open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
L = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in sections)
print(len(sections), 'units', dict(collections.Counter(x['book'] for x in sections)), 'notes', sum(len(x['notes']) for x in sections),
      'margins', sum(1 for x in sections if x['margin']))
print('variants', len(vars_), 'unplaced', sum(1 for v in vars_ if v.get('placed') is False), 'of', len(TN), 'textual notes; not placed', len(missing))
print('types', collections.Counter(v['type'] for v in vars_).most_common(12))
print('length min/median/max', L[0], L[len(L) // 2], L[-1])
for k, v in report.items():
    if k in ('treatise I lead', 'treatise II lead'): continue
    print(' ', k, len(v) if isinstance(v, list) else v, (v[:8] if isinstance(v, list) else ''))
