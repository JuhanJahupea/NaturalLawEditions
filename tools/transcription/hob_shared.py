# hob_shared.py: shared readers for the Leviathan edition (hobbes-leviathan-1651). Run the scripts that import it with
# python3 -I: they read downloads.
#  - tcp_units(): the base text, EEBO-TCP A43998 (Wing H2246, the "Head" edition, London 1651, Yale copy), cut into the units of
#    the edition. A unit is a printed paragraph (<p>), numbered within its chapter; a list (<list>) goes with the paragraph before
#    it. Units: Tit (the title page), Ded (the dedication), Cn (the contents), Intr.n (the introduction), I.c.n to IV.c.n (the
#    four parts by chapter, chapters numbered 1-47 as printed), RC.n (A Review, and Conclusion). The engraved title page, the
#    bookplate (coat of arms, 1701) and the errata leaf are not units (the errata are the layer "errata").
#    Each unit is a list of items: ('c', char, italic), ('pb', page, facs), ('br',) a line break inside the unit, ('para',) a
#    paragraph break inside the unit, ('note', [items]) a margin note at its place. TCP gaps are kept as one placeholder char
#    each: GAP (illegible letters or words; the extent in the item's 4th field), FOREIGN (Greek, not keyed), PUNC (the keyers'
#    unreadable stop). A line-end hyphen the keyers marked (char:EOLhyphen) sets the flag 'eol' on the next char.
#  - oll_units(): the check text, the OLL XML of the Oxford reprint of 1909 (title 869), cut the same way (paragraph = <div
#    type="para">), with its [n] page breaks.
#  - leaves(key): the djvu OCR of an archive.org scan, a list of leaves, each a list of lines of words.
import collections, html, json, os, re, unicodedata, xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'hobbes')
ED = 'hobbes-leviathan-1651'
TCP = os.path.join(W, 'tcp', 'A43998.xml')
OLL = os.path.join(W, 'oll', 'Hobbes_0161.xml')
NS = '{http://www.tei-c.org/ns/1.0}'
GAP, FOREIGN, PUNC = '\u25ca', '\u25c8', '\u25aa'   # placeholders of TCP gaps in the text
IA = {'H1': 'bim_early-english-books-1641-1700_leviathan-or-the-matter_hobbes-thomas_1651',   # Head, EEBO film
      'H2': 'leviathan00hobba',                                                              # Head, Smithsonian (page links)
      'H3': 'leviathanormatte00hobb_3',                                                      # Head, Tufts
      'B': 'bim_early-english-books-1641-1700_leviathan-_hobbes-thomas_1651',                 # Bear, EEBO film
      'O': 'bim_early-english-books-1641-1700_leviathan-_hobbes-thomas_1651_0',               # Ornaments, EEBO film
      'X09': 'hobbessleviathan00hobbuoft'}                                                   # the Oxford reprint of 1909
PARTS = {1: 'I', 2: 'II', 3: 'III', 4: 'IV'}
PART_OF = {c: ('I' if c <= 16 else 'II' if c <= 31 else 'III' if c <= 43 else 'IV') for c in range(1, 48)}
ROMAN = {}
for _n in range(1, 50):
    _s = ''; _v = _n
    for a, r in ((40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while _v >= a: _s += r; _v -= a
    ROMAN[_n] = _s


def url(key, leaf): return 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA[key], leaf)


def img(key, leaf, w=1800): return 'https://archive.org/download/%s/page/n%d_w%d.jpg' % (IA[key], leaf, w)


# ---------- TCP ----------
class Unit:
    def __init__(self, uid, div, chap, n, kind='section'):
        self.id, self.div, self.chap, self.n, self.kind = uid, div, chap, n, kind
        self.items = []

    def text(self, items=None):
        return ''.join(x[1] for x in (self.items if items is None else items) if x[0] == 'c')

    def last_char(self):
        for x in reversed(self.items):
            if x[0] == 'c': return x[1]
            if x[0] in ('para', 'br'): return None
        return None


def _walk(el, out, ital, eol):
    """Flatten a TCP element into items: ('c', ch, ital, eol?), ('pb', n, facs), ('note', items), ('gap', placeholder, info),
    ('open', tag, attrs), ('close', tag)."""
    tag = el.tag.replace(NS, '')
    def text(s, it):
        if not s: return
        s = re.sub(r'\s+', ' ', s)
        for ch in s:
            if eol[0] and ch == ' ': continue      # the line break after a line-end hyphen
            out.append(('c', ch, it, eol[0])); eol[0] = False
    if tag == 'g':
        ref = el.get('ref', '')
        if ref == 'char:EOLhyphen': eol[0] = True
        elif ref == 'char:punc': out.append(('c', PUNC, ital, eol[0])); eol[0] = False
        else: text(el.text, ital)
        text(el.tail, ital); return
    if tag == 'gap':
        r = el.get('reason', '')
        if r == 'duplicate': text(el.tail, ital); return
        ch = FOREIGN if r == 'foreign' else GAP
        out.append(('c', ch, ital, eol[0], el.get('extent', ''))); eol[0] = False
        text(el.tail, ital); return
    if tag == 'pb':
        out.append(('pb', el.get('n'), el.get('facs'))); text(el.tail, ital); return
    if tag == 'note':
        sub = []; e2 = [False]
        text_n = lambda s, it: [sub.append(('c', ch, it, False)) for ch in re.sub(r'\s+', ' ', s or '')]
        _walk_children(el, sub, False, e2)
        out.append(('note', sub)); text(el.tail, ital); return
    if tag == 'hi':
        r = el.get('rend', '')
        it = ital if r == 'sup' else (not ital)
        text(el.text, it)
        for c in el: _walk(c, out, it, eol)
        text(el.tail, ital); return
    if tag == 'figure' and not len(el):   # the picture of a figure; the words of the engraved title page are <p> inside it
        text(el.tail, ital); return
    out.append(('open', tag, dict(el.attrib)))
    text(el.text, ital)
    for c in el: _walk(c, out, ital, eol)
    out.append(('close', tag))
    text(el.tail, ital)


def _walk_children(el, out, ital, eol):
    s = re.sub(r'\s+', ' ', el.text or '')
    for ch in s: out.append(('c', ch, ital, False))
    for c in el: _walk(c, out, ital, eol)


def tcp_events():
    root = ET.parse(TCP).getroot()
    text = root.find(NS + 'text')
    out = []; _walk(text, out, False, [False])
    return out


def clean_items(items):
    """Collapse spaces: no space at the start or end of a block, one space between words."""
    res = []
    for x in items:
        if x[0] == 'c' and x[1] == ' ':
            if not res or (res[-1][0] == 'c' and res[-1][1] == ' ') or res[-1][0] in ('para', 'br'): continue
        if x[0] in ('para', 'br') and res and res[-1][0] == 'c' and res[-1][1] == ' ': res.pop()
        res.append(x)
    while res and res[-1][0] == 'c' and res[-1][1] == ' ': res.pop()
    while res and res[-1][0] in ('para', 'br'): res.pop()
    return res


def tcp_units():
    """The units of the base text. Returns (units, titles, report)."""
    ev = tcp_events()
    units = []; titles = {}; report = collections.defaultdict(list)
    divs = []          # stack of (type, n)
    cur = [None]; part = [None]; chap = [None]; counter = collections.Counter()
    head = [None]; in_list = [0]; pending_pb = []
    in_front = {'engraved_title_page': 'Fr', 'title_page': 'Tit', 'dedication': 'Ded', 'table_of_contents': 'Cn'}
    skip = [0]

    def new(uid, div, ch, n, kind='section'):
        u = Unit(uid, div, ch, n, kind); units.append(u); cur[0] = u
        u.items.extend(pending_pb); pending_pb.clear()
        return u

    def where():
        types = [d[0] for d in divs]
        return types

    for x in ev:
        k = x[0]
        if k == 'open':
            tag, at = x[1], x[2]
            if tag == 'div':
                t = at.get('type'); divs.append((t, at.get('n')))
                if t in ('coat_of_arms', 'errata'): skip[0] += 1; continue
                if t in in_front:
                    new(in_front[t], in_front[t], '0', '', 'front')
                    continue
                if t == 'part' and 'table_of_contents' not in where()[:-1]:
                    part[0] = PARTS[int(at['n'])]; chap[0] = None; continue
                if t == 'chapter':
                    chap[0] = int(at['n']); assert PART_OF[chap[0]] == part[0], (chap[0], part[0]); cur[0] = None; continue
                if t == 'introduction': part[0] = 'Intr'; chap[0] = None; cur[0] = None; continue
                if t == 'conclusion': part[0] = 'RC'; chap[0] = None; cur[0] = None; continue
                continue
            if skip[0]: continue
            if tag == 'head':
                if 'table_of_contents' in where():
                    if cur[0] is not None and cur[0].items: cur[0].items.append(('para',))
                    continue
                head[0] = []; continue
            if tag == 'p' or tag == 'trailer':
                if 'table_of_contents' in where() or 'engraved_title_page' in where() or where()[-1:] in (['title_page'], ['dedication']):
                    if cur[0] is not None and cur[0].items and in_list[0] == 0: cur[0].items.append(('para',))
                    continue
                if in_list[0]: continue
                if tag == 'trailer':
                    cur[0].items.append(('para',)); continue
                div = part[0]
                if div in ('Intr', 'RC'):
                    counter[div] += 1; n = counter[div]; new('%s.%d' % (div, n), div, '0', str(n))
                else:
                    counter[chap[0]] += 1; n = counter[chap[0]]
                    new('%s.%d.%d' % (div, chap[0], n), div, str(chap[0]), str(n))
                continue
            if tag == 'list':
                in_list[0] += 1
                if 'table_of_contents' not in where() and in_list[0] == 1:
                    if cur[0] is None: report['list without a paragraph'].append(chap[0])
                continue
            if tag in ('item', 'label'):
                if cur[0] is not None and cur[0].items:
                    if 'table_of_contents' in where():
                        if tag == 'label': cur[0].items.append(('para',))
                        else: cur[0].items.append(('c', ' ', False, False))
                    else: cur[0].items.append(('para',))
                continue
            if tag in ('opener', 'closer', 'salute', 'signed', 'dateline', 'date', 'lg', 'l', 'seg', 'unclear', 'q', 'figure'):
                if tag in ('opener', 'closer', 'signed', 'dateline', 'l') and cur[0] is not None and cur[0].items:
                    cur[0].items.append(('para',))
                continue
            report['tag'].append(tag); continue
        if k == 'close':
            tag = x[1]
            if tag == 'div':
                t, n = divs.pop()
                if t in ('coat_of_arms', 'errata'): skip[0] -= 1
                if t in in_front: cur[0] = None
                continue
            if skip[0]: continue
            if tag == 'head' and head[0] is not None:
                h = re.sub(r'\s+', ' ', ''.join(c[1] for c in head[0] if c[0] == 'c')).strip(); head[0] = None
                if 'conclusion' in where(): titles['RC'] = h
                elif 'introduction' in where(): titles['Intr'] = h
                elif chap[0] is not None: titles['%s.%d' % (part[0], chap[0])] = h
                elif part[0] in PARTS.values(): titles[part[0]] = h
                elif 'dedication' in where(): titles['Ded'] = h
                continue
            if tag == 'list': in_list[0] -= 1; continue
            continue
        if skip[0]: continue
        if k == 'pb':
            if head[0] is not None or cur[0] is None: pending_pb.append(x)
            else: cur[0].items.append(x)
            continue
        if head[0] is not None:
            if k == 'c': head[0].append(x)
            elif k == 'note': report['note in a head'].append(''.join(c[1] for c in x[1] if c[0] == 'c'))
            continue
        if cur[0] is None:
            if k == 'c' and x[1].strip(): report['text outside a unit'].append(x[1])
            continue
        cur[0].items.append(x)
    for u in units: u.items = clean_items(u.items)
    # a paragraph of the TCP text that starts in lower case goes on with the one before (the keyers start a new <p> after a
    # verse quotation, III.38.6); the binder's note on the folded table of chapter 9 goes with the table (I.9.3)
    out = []
    for u in units:
        t = u.text().lstrip()
        if out and u.div in PARTS.values() and out[-1].div == u.div and out[-1].chap == u.chap and (
                (t[:1].islower()) or t.startswith('Place this Table')):
            report['TCP paragraph joined to the one before'].append((out[-1].id, t[:40]))
            out[-1].items += [('para',)] + u.items; continue
        out.append(u)
    cnt = collections.Counter()
    for u in out:
        if u.div in PARTS.values():
            cnt[u.chap] += 1; u.n = str(cnt[u.chap]); u.id = '%s.%s.%s' % (u.div, u.chap, u.n)
    return out, titles, report


# ---------- the OLL XML (1909) ----------
TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)


def oll_units():
    """The OLL text cut like the TCP units: (units, report). Each unit: id, items ('c', ch, ital) / ('pb', n) / ('note', text) /
    ('para',)."""
    s = open(OLL, encoding='utf-8').read()
    s = s[s.find('<div type="originalcontent"'):s.find('<div type="colophon"') if '<div type="colophon"' in s else len(s)]
    toks = TOK.findall(s)
    units = []; cur = None; part = None; chap = None; counter = collections.Counter(); ital = 0; sc = 0
    histack = []; skip = 0; in_head = False; in_note = None; report = collections.defaultdict(list); div = []
    errata = False; pend = []
    def new(uid):
        nonlocal cur
        cur = {'id': uid, 'items': list(pend)}; pend.clear(); units.append(cur)
    k = 0
    while k < len(toks):
        t = toks[k]; k += 1
        if not t.startswith('<'):
            txt = html.unescape(t).replace('\n', ' ')
            if skip or errata: continue
            if sc: txt = txt.upper()
            if in_note is not None: in_note.append(txt); continue
            if in_head or cur is None: continue
            for ch in txt: cur['items'].append(('c', ch, bool(ital)))
            continue
        m = re.match(r"<(/?)([\w:-]+)([^>]*?)(/?)>", t, re.S)
        if not m: continue
        cl, tag, attrs = m.group(1), m.group(2), m.group(3)
        at = dict(re.findall(r'([\w:-]+)\s*="([^"]*)"', attrs))
        if tag == 'pb':
            if at.get('ed') == 'Hobbes1651':
                while not toks[k].startswith('</pb'): k += 1
                k += 1
                if cur is not None and not in_head: cur['items'].append(('pb', at['n']))
                else: pend.append(('pb', at['n']))
            continue
        if tag == 'div':
            if cl:
                d = div.pop()
                if d == 'section': errata = False
                continue
            ty = at.get('type'); div.append(ty)
            if ty == 'originalcontent': new('Tit'); continue
            if ty == 'dedication': new('Ded'); continue
            if ty == 'toc': new('Cn'); continue
            if ty == 'section': errata = True; continue
            if ty == 'introduction': part = 'Intr'; chap = None; cur = None; continue
            if ty == 'part': part = None; continue
            if ty == 'chapter': chap = None; cur = None; continue
            if ty == 'para':
                if cur is not None and cur['id'] in ('Tit', 'Ded', 'Cn'):
                    if cur['items']: cur['items'].append(('para',))
                    continue
                if part in ('Intr', 'RC'):
                    counter[part] += 1; new('%s.%d' % (part, counter[part]))
                elif chap is not None:
                    counter[chap] += 1; new('%s.%d.%d' % (PART_OF[chap], chap, counter[chap]))
                else: report['para outside a chapter'].append(k)
            continue
        if tag == 'label':
            if in_note is not None: continue   # a number before a margin note ("1.") is text of the note
            if cl: skip -= 1; continue
            skip += 1
            j = k; lab = ''
            while not toks[j].startswith('</label'):
                if not toks[j].startswith('<'): lab += toks[j]
                j += 1
            mm = re.match(r'\s*CHAP\.\s*([XLVI]+)\.', re.sub(r'\[\d+\]|&#x005B;\d+&#x005D;', '', html.unescape(lab)))
            if mm:
                r = mm.group(1); v = {'I': 1, 'V': 5, 'X': 10, 'L': 50}; n = 0
                for i, c in enumerate(r): n += -v[c] if i + 1 < len(r) and v[r[i + 1]] > v[c] else v[c]
                chap = n; part = PART_OF[n]
            continue
        if tag == 'head':
            if cl:
                in_head = False
                if 'REVIEW' in ''.join(hbuf).upper() and 'CONCLUSION' in ''.join(hbuf).upper():
                    part = 'RC'; chap = None; cur = None; errata = False   # the Review is a section, like the errata
                continue
            in_head = True; hbuf = []
            j = k
            while not toks[j].startswith('</head'):
                if not toks[j].startswith('<'): hbuf.append(html.unescape(toks[j]))
                j += 1
            continue
        if tag == 'note':
            if cl:
                if in_note is not None and cur is not None:
                    cur['items'].append(('note', re.sub(r'\s+', ' ', ''.join(in_note)).strip()))
                in_note = None; continue
            if at.get('type') == 'margin': in_note = []
            else:
                while not toks[k].startswith('</note'): k += 1
                k += 1
            continue
        if tag == 'ref':
            if at.get('type') == 'footnote':
                while not toks[k].startswith('</ref'): k += 1
                k += 1
            continue
        if tag == 'hi':
            if cl:
                r = histack.pop()
                if r == 'ital': ital -= 1
                elif r in ('sc', 'csc'): sc -= 1
                continue
            r = at.get('rend', ''); histack.append(r)
            if r == 'ital': ital += 1
            elif r in ('sc', 'csc'): sc += 1
            continue
        if tag in ('p', 'item', 'l', 'salute', 'signed', 'dateline', 'closer', 'opener', 'br'):
            if cl or tag == 'br':
                if tag in ('p', 'item', 'l', 'salute', 'signed', 'dateline') and cur is not None and in_note is None and not in_head:
                    cur['items'].append(('c', ' ', False))
            continue
    return units, report


def plain(items, notes=False):
    out = []
    for x in items:
        if x[0] == 'c': out.append(x[1])
        elif x[0] in ('para', 'br'): out.append(' ')
    return re.sub(r'\s+', ' ', ''.join(out)).strip()


# ---------- OCR ----------
def leaves(key):
    """The djvu OCR of a scan: [[line words], ...] per leaf, cached in work/hobbes/ia/<id>/leaves.json."""
    d = os.path.join(W, 'ia', IA[key]); cache = os.path.join(d, 'leaves.json')
    if os.path.exists(cache): return json.load(open(cache, encoding='utf-8'))
    out = []
    for ev, el in ET.iterparse(os.path.join(d, IA[key] + '_djvu.xml'), events=('end',)):
        if el.tag == 'OBJECT':
            out.append([[(w.text or '') for w in ln.iter('WORD')] for ln in el.iter('LINE')])
            el.clear()
    json.dump(out, open(cache, 'w', encoding='utf-8'), ensure_ascii=False)
    return out


def fold(w):
    """A word folded for comparison across prints, OCR and keyed texts: lower case, long s as s, æ as ae, u/v and i/j as one,
    vv as w, letters and digits only."""
    w = unicodedata.normalize('NFKD', w.replace('ſ', 's').replace('æ', 'ae').replace('Æ', 'ae').replace('œ', 'oe').replace('Œ', 'oe'))
    w = ''.join(c for c in w if not unicodedata.combining(c)).lower()
    w = w.replace('vv', 'w').replace('v', 'u').replace('j', 'i')
    return re.sub(r'[^a-z0-9]', '', w)


def words(s): return re.findall(r"[^\s]+", s)


def tcp_pages(units):
    """The text of each page of the base: [(page token, facs, [folded words])], in order. The page token is the printed number,
    or 'f<facs image>' for an unnumbered page."""
    pages = []; cur = None
    for u in units:
        for x in u.items:
            if x[0] == 'pb':
                tok = x[1] or 'f' + (x[2] or '').split(':')[-1]
                if cur is not None and cur[0] == tok: continue
                cur = [tok, x[2], []]; pages.append(cur)
            elif x[0] == 'c' and cur is not None: cur[2].append(x[1])
            elif x[0] == 'note' and cur is not None: cur[2].append(' ' + ''.join(c[1] for c in x[1] if c[0] == 'c') + ' ')
    return [(t, f, [w for w in (fold(v) for v in ''.join(cs).split()) if w]) for t, f, cs in pages]


def place_pages(key, pages, start=0):
    """Place each page of the base on a leaf of the scan `key` by shared word 3-grams, in order. Returns {page index: (leaf,
    score)}; the score is the share of the page's 3-grams found on the leaf."""
    L = leaves(key)
    lw = [[w for w in (fold(v) for ln in lf for v in ln) if w] for lf in L]
    lg = [set(zip(ws, ws[1:], ws[2:])) for ws in lw]
    out = {}; prev = start - 1
    for i, (tok, facs, ws) in enumerate(pages):
        g = set(zip(ws, ws[1:], ws[2:]))
        if len(g) < 3: continue
        best = None
        for lf in range(prev + 1, min(len(L), prev + 9)):
            s = len(g & lg[lf]) / len(g)
            if best is None or s > best[1]: best = (lf, s)
        if best and best[1] >= 0.12:
            out[i] = best; prev = best[0]
    return out


def leaves_xy(key):
    """The djvu OCR with word boxes: per leaf {'w', 'h', 'lines': [[[word, left, top, right, bottom], ...], ...]}, cached in
    work/hobbes/ia/<id>/leaves_xy.json."""
    d = os.path.join(W, 'ia', IA[key]); cache = os.path.join(d, 'leaves_xy.json')
    if os.path.exists(cache): return json.load(open(cache, encoding='utf-8'))
    out = []
    for ev, el in ET.iterparse(os.path.join(d, IA[key] + '_djvu.xml'), events=('end',)):
        if el.tag == 'OBJECT':
            lines = []
            for ln in el.iter('LINE'):
                ws = []
                for w in ln.iter('WORD'):
                    c = [int(v) for v in (w.get('coords') or '0,0,0,0').split(',')[:4]]
                    ws.append([w.text or '', c[0], c[3], c[2], c[1]])
                lines.append(ws)
            out.append({'w': int(el.get('width', 0)), 'h': int(el.get('height', 0)), 'lines': lines})
            el.clear()
    json.dump(out, open(cache, 'w', encoding='utf-8'), ensure_ascii=False)
    return out
