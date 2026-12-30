# fil_data.py: build work/filmer/data.json, the reading text of Filmer's Patriarcha (London: Walter Davis, 1680), from the
# EEBO-TCP keyed text A41308 (CC0), and work/filmer/report.json, work/filmer/corrections.json.
# Usage: python3 -I tools/transcription/fil_data.py
# Inputs (work/filmer/, not kept in the repository):
#   tcp/A41308/A41308.xml   the keyed text of the Bodleian copy (Wing F922, EEBO image set 46808)
#   ia/<DAVIS>/<DAVIS>_djvu.xml   archive.org OCR of the same film, for the page links (checked: leaf = page + 15)
#   fil_qc/fixes.json        (optional) the keying slips confirmed on the page images (tools/transcription/fil_qc.py merge)
# Units: Tit (frontispiece caption and title page), Let (Heylyn's letter), Cn (contents), Err (errata), and for each chapter
# I, II, III: the chapter's list of contents at its head (I.0 ...) and Filmer's numbered sections (I.1 ... III.18). Each section
# has the item of the chapter's list as its side title (margin). The print numbers two sections of chapter III wrongly
# ("(12.)" for 11 and "(15.)" for 14); the unit ids follow the lists.
import collections, html, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'filmer')
XML = os.path.join(W, 'tcp', 'A41308', 'A41308.xml')
DAVIS = 'bim_early-english-books-1641-1700_patriarcha-or-the-natu_filmer-sir-robert_1680'
VOL = 'P80'
ROMAN = {'1': 'I', '2': 'II', '3': 'III'}
# the leaves of the archive.org film (0-based) for the 15 page breaks of the front matter, in the order of the XML
FRONT_LEAVES = list(range(1, 16))
BODY_OFFSET = 15            # leaf = printed page + 15 for pp. 1-141 (checked by OCR word pairs, work/filmer/report.json)
PAGE_FIX = {110: '110'}     # the print numbers p. 110 "101"
MISNUMBERED = {('III', 11): 12, ('III', 14): 15}
# the Greek the keyers left out (<gap reason="foreign">), in the order of the gaps; read on the page images of the film
# (work/filmer/img_davis/crops/), ligatures and abbreviations expanded, accents as printed
GREEK = [
    ('II.1', 'δοκεῖ δέ τισιν οὐ κατὰ φύσιν εἶναι τὸ κύριον ἕνα πάντων εἶναι τῶν πολιτῶν, ὅπου συνέστηκεν ἐξ ὁμοίων ἡ πόλις', 27),
    ('II.1', 'τίσιν', 27),
    ('II.3', 'οἶκος', 34),
    ('II.17', 'οἱ πλειστοῖ φαῦλοι κριταὶ περὶ τῶν οἰκείων', 73),
    ('III.3', 'ἀπόδοτε', 89),
    ('III.3', 'ὑπερεχούσαις', 89),
    ('III.3', 'βασιλεῖ ὡς ὑπερέχοντι', 89),
]
# the readers' readings of the Greek on the page images (tools/transcription/fil_qc.py merge), where they differ from the above
_gk = os.path.join(W, 'fil_qc', 'greek.json')
if os.path.exists(_gk):
    for _k, _g in json.load(open(_gk, encoding='utf-8'))['greek'].items(): GREEK[int(_k)] = (GREEK[int(_k)][0], _g, GREEK[int(_k)][2])
# a misprint of the Greek kept as printed
GREEK_NOTE = {'οἱ πλειστοῖ φαῦλοι χειταὶ περὶ τῶν οἰκείων': ' The print has \u201cχειταὶ\u201d, a misprint for \u201cκριταὶ\u201d (judges): Aristotle, Politics III.9, 1280a15.'}
ERRATA = [('I.1', 'Calume', 'Calvin', 4, 'Page 4. line 3. for Calume read Calvin.')]
# line-end hyphens kept (compounds); every other line-end hyphen of the keyed text is joined
KEEPHY = set()
fixes_path = os.path.join(W, 'fil_qc', 'fixes.json')
# each fix: {unit, before, old, new, note}: the words before the slip (to find it), the keyed word, the word of the print
FIX = json.load(open(fixes_path, encoding='utf-8'))['fixes'] if os.path.exists(fixes_path) else []

report = collections.defaultdict(list)
src = open(XML, encoding='utf-8').read()
src = src[re.search(r'<text[\s>]', src).start():src.index('</text>')]

# ---------- pre-pass: line-end hyphens, abbreviations, gaps ----------
def hy(m):
    pb = m.group(1)
    return '\x01' + (pb[:-2] + ' inword="1"/>' if pb else '')
src = re.sub(r'<g ref="char:EOLhyphen"/>\s*(<pb [^>]*/>)?\s*', hy, src)
n_que = len(re.findall(r'<expan>\s*<am>\s*<g ref="char:abque"/>\s*</am>\s*<ex>que</ex>\s*</expan>', src))
src = re.sub(r'<expan>\s*<am>\s*<g ref="char:abque"/>\s*</am>\s*<ex>que</ex>\s*</expan>', 'que', src)
report['abbreviation q; expanded as que (as the TCP)'] = n_que
gaps = iter(range(len(GREEK)))
src = re.sub(r'<gap reason="foreign">\s*<desc>[^<]*</desc>\s*</gap>', lambda m: '\x02%d\x02' % next(gaps), src)
assert next(gaps, None) is None, 'fewer gaps than GREEK'
assert '<gap' not in src and '<g ' not in src and '<expan' not in src, 'unhandled TEI'

# ---------- walk the XML into blocks ----------
TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)
BLOCK = {'head', 'p', 'l', 'bibl', 'salute', 'trailer'}
blocks = []; divs = []; cur = None; note = None; ital = 0; pending = []
front_pb = 0; body_pb = 0


def page_token(attrs):
    global front_pb, body_pb
    if divs and divs[0][0] == 'body':
        body_pb += 1; n = re.search(r'n="([^"]*)"', attrs).group(1)
        printed = PAGE_FIX.get(body_pb, n)
        if printed != n: report['page number of the print corrected'].append((n, printed))
        if printed != str(body_pb): report['page number other than its place'].append((body_pb, printed))
        return (body_pb + BODY_OFFSET, printed)
    leaf = FRONT_LEAVES[front_pb]; front_pb += 1
    return (leaf, '[%d]' % (leaf + 1))


for t in TOK.findall(src):
    if t.startswith('<!--'): continue
    if t.startswith('<'):
        m = re.match(r'<(/?)([\w:]+)([^>]*?)(/?)>', t); close, tag, attrs, empty = m.groups()
        if tag in ('front', 'body', 'back'):
            divs = [] if close else [(tag, '')]; continue
        if tag == 'div':
            if close: divs.pop()
            else:
                ty = re.search(r'type="([^"]*)"', attrs); n = re.search(r'n="([^"]*)"', attrs)
                divs.append((ty.group(1) if ty else '', n.group(1) if n else ''))
            continue
        if tag == 'pb':
            leaf, printed = page_token(attrs)
            it = ('pb', leaf, printed, 'inword' in attrs)
            (note or cur or {'items': pending})['items'].append(it)
            continue
        if tag == 'note':
            if close: cur['notes'].append(note); note = None
            else: note = {'items': [], 'place': re.search(r'place="([^"]*)"', attrs).group(1)}
            continue
        if tag == 'hi':
            ital += -1 if close else 1; continue
        if tag in BLOCK:
            if not close and cur is None:
                cur = {'tag': tag, 'divs': list(divs), 'items': pending, 'notes': []}; pending = []
                cur['depth'] = 1
            elif cur is not None and not close: cur['depth'] += 1
            elif cur is not None and close:
                cur['depth'] -= 1
                if cur['depth'] == 0: blocks.append(cur); cur = None
            continue
        if tag in ('text', 'figure', 'opener', 'q', 'am', 'ex', 'desc'): continue
        raise AssertionError('tag ' + t)
    else:
        txt = html.unescape(t)
        if cur is None and note is None:
            assert not txt.strip(), ('text outside a block', txt[:60]); continue
        tgt = note or cur
        for ch in txt: tgt['items'].append(('c', ch, ital % 2 == 1, ''))
assert cur is None and note is None and not ital
assert front_pb == len(FRONT_LEAVES), front_pb

# ---------- line-end hyphens: join, or keep where the print has the compound elsewhere ----------
def plain(items): return ''.join(x[1] for x in items if x[0] == 'c')
allwords = collections.Counter(re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", ' '.join(plain(b['items']) for b in blocks).replace('\x01', '')))
joined = []
for b in blocks + [n for b in blocks for n in b['notes']]:
    its = b['items']
    for k, x in enumerate(its):
        if x[0] == 'c' and x[1] == '\x01':
            L = ''.join(y[1] for y in its[max(0, k - 20):k] if y[0] == 'c'); R = ''.join(y[1] for y in its[k + 1:k + 21] if y[0] == 'c')
            l = re.search(r'[A-Za-z]*$', L).group(); r = re.match(r'[A-Za-z]*', R).group()
            keep = (l + '-' + r) in KEEPHY or (allwords[l + '-' + r] > 0 and allwords[l + r] == 0 and l and r)
            its[k] = ('c', '-', x[2], '') if keep else ('x',)
            joined.append((l, r, keep))
report['line-end hyphens joined'] = sum(1 for j in joined if not j[2])
report['line-end hyphens kept (the compound occurs elsewhere with a hyphen)'] = sorted({'%s-%s' % (l, r) for l, r, k in joined if k})
# the Greek of the gaps
for b in blocks:
    its = b['items']; out = []; k = 0
    while k < len(its):
        x = its[k]
        if x[0] == 'c' and x[1] == '\x02':
            j = k + 1; num = ''
            while its[j][1] != '\x02': num += its[j][1]; j += 1
            for ch in GREEK[int(num)][1]: out.append(('c', ch, False, 'G%d' % (int(num) + 1)))
            k = j + 1; continue
        out.append(x); k += 1
    b['items'] = [x for x in out if x[0] != 'x']
for b in blocks:
    for n in b['notes']: n['items'] = [x for x in n['items'] if x[0] != 'x']

# ---------- blocks into units ----------
titles = {}; units = []; byid = {}


def new_unit(uid, div, chap, n, kind, unnum=False):
    u = {'id': uid, 'book': div, 'chap': chap, 'para': n, 'kind': kind, 'blocks': [], 'unnum': unnum, 'margin': ''}
    units.append(u); byid[uid] = u; return u


def btext(b): return re.sub(r'\s+', ' ', plain(b['items'])).strip()


chap_lists = {}; expect = {}; stash = []


def title_of(b):
    # a heading goes to the titles; its page breaks to the next block
    stash.extend(x for x in b['items'] if x[0] == 'pb')
    return re.sub(r'\s+', ' ', plain(b['items'])).strip()


for b in blocks:
    if stash: b['items'] = stash + b['items']; stash.clear()
    d = [x for x in b['divs'] if x[0] not in ('front', 'body')]
    top = d[0][0] if d else ''
    if top in ('frontispiece', 'title_page'):
        u = byid.get('Tit') or new_unit('Tit', 'Tit', '0', '0', 'title'); u['blocks'].append(b); continue
    if top == 'letter':
        if b['tag'] == 'head': titles['Let'] = title_of(b); new_unit('Let', 'Let', '0', '0', 'front'); continue
        byid['Let']['blocks'].append(b); continue
    if top == 'table_of_contents':
        if b['tag'] == 'head' and len(d) == 1: titles['Cn'] = title_of(b); new_unit('Cn', 'Cn', '0', '0', 'contents'); continue
        byid['Cn']['blocks'].append(b); continue
    if top == 'errata':
        if b['tag'] == 'head': titles['Err'] = title_of(b); new_unit('Err', 'Err', '0', '0', 'front'); continue
        byid['Err']['blocks'].append(b); continue
    assert top == 'chapter', b['divs']
    R = ROMAN[d[0][1]]
    if b['tag'] == 'head': titles[R] = title_of(b); continue
    if R not in chap_lists:          # the list of the chapter's sections at its head
        chap_lists[R] = b; u = new_unit(R + '.0', R, '0', '0', 'section', True); u['blocks'].append(b); expect[R] = 1; continue
    t = btext(b)
    m = re.match(r'\((\d+)\.?\)', t)
    if (R + '.1') not in byid:
        new_unit(R + '.1', R, d[0][1], '1', 'section'); expect[R] = 2
        if m: assert m.group(1) == '1', t[:40]
    elif m and (int(m.group(1)) == expect[R] or MISNUMBERED.get((R, expect[R])) == int(m.group(1))):
        if int(m.group(1)) != expect[R]: report['section numbered wrongly in the print'].append((R, expect[R], m.group(0)))
        new_unit('%s.%d' % (R, expect[R]), R, d[0][1], str(expect[R]), 'section'); expect[R] += 1
    elif m: report['numbered paragraph inside a section'].append((units[-1]['id'], t[:50]))
    units[-1]['blocks'].append(b)
assert [expect[r] - 1 for r in ('I', 'II', 'III')] == [10, 18, 18], expect

# side titles: the items of each chapter's list
def margin_items(b):
    t = btext(b); parts = re.split(r'\((\d+)\.?\)\s*', t)
    out = {}
    for k in range(1, len(parts), 2):
        s = parts[k + 1].strip()
        s = re.sub(r'^([A-Z])([A-Z]+)\b', lambda m: m.group(1) + m.group(2).lower(), s)     # THE Tenent, ARistotle, REgal
        out[int(parts[k])] = s
    return out
for R, b in chap_lists.items():
    mi = margin_items(b); n = {'I': 10, 'II': 18, 'III': 18}[R]
    assert sorted(mi) == list(range(1, n + 1)), (R, sorted(mi))
    for k, s in mi.items(): byid['%s.%d' % (R, k)]['margin'] = s

# ---------- units into characters, breaks and HTML ----------
# A unit becomes a list of characters (ch, italic, variant id) and the breaks between them (paragraph, page), and its HTML is
# rendered as the viewer renders text.json (viewer/compose.js): runs of characters with the same marks, the breaks between them.
ESC = {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#x27;'}


def esc(t): return ''.join(ESC.get(c, c) for c in t)


def url(leaf): return 'https://archive.org/details/%s/page/n%d/mode/1up' % (DAVIS, leaf)


def pg(leaf, printed): return {'vol': VOL, 'scan': leaf + 1, 'printed': printed, 'leaf': leaf, 'z': url(leaf)}


def flatten(items):
    """items -> (chars, breaks): whitespace collapsed; no space at a paragraph break or at the ends; a space at a page break
    between words stays before the break; a space is italic, or in a variant, only between two such characters."""
    chars = []; breaks = collections.defaultdict(list)
    for x in items:
        if x[0] == 'c':
            if x[1].isspace():
                bl = breaks.get(len(chars))
                if chars and not chars[-1][0] == ' ' and not (bl and any(y[0] == 'para' for y in bl)):
                    if bl: del breaks[len(chars)]          # the space goes before the page break
                    chars.append([' ', x[2], x[3]])
                    if bl: breaks[len(chars)] = bl
            else: chars.append([x[1], x[2], x[3]])
        elif x[0] == 'para':
            if chars and chars[-1][0] == ' ': chars.pop()
            breaks[len(chars)].append(('para',))
        elif x[0] == 'pb':
            if x[3] and chars and chars[-1][0] == ' ': raise AssertionError('page break inside a word after a space')
            breaks[len(chars)].append(x)
    while chars and chars[-1][0] == ' ': chars.pop()
    assert not chars or chars[0][0] != ' '
    for k, c in enumerate(chars):
        if c[0] == ' ':
            a = chars[k - 1] if k else None; b = chars[k + 1] if k + 1 < len(chars) else None
            c[1] = bool(c[1] and a and b and a[1] and b[1]); c[2] = c[2] if (a and b and a[2] == c[2] == b[2]) else ''
    # a space before a page break that follows the space: the marker goes after the space (docs/FORMAT.md)
    out = {}
    for pos, bl in breaks.items():
        assert pos <= len(chars), pos
        out[pos] = bl
    return chars, out


def render(chars, breaks):
    def brk(bl):
        h = ''
        for x in sorted(bl, key=lambda x: {'para': 0, 'old': 1, 'pb': 2}[x[0]]):
            if x[0] == 'para': h += '<span class="para"></span>'
            elif x[0] == 'old': h += '<span class="d58" data-v="%s" title="%s">%s</span>' % (x[1], esc(C85['title']), esc(x[2]))
            else: h += '<span class="pb" data-pg="%s:%d"> p. %s </span>' % (VOL, x[1] + 1, esc(x[2]))
        return h
    out = ''; i = 0; n = len(chars)
    while i < n:
        if i in breaks: assert i > 0; out += brk(breaks[i])
        j = i + 1; sig = (chars[i][1], chars[i][2])
        while j < n and j not in breaks and (chars[j][1], chars[j][2]) == sig: j += 1
        h = esc(''.join(c[0] for c in chars[i:j]))
        if sig[0]: h = '<i>%s</i>' % h
        if sig[1]: h = '<span class="v73" data-v="%s">%s</span>' % (sig[1], h)
        out += h; i = j
    if n in breaks:
        assert all(x[0] == 'old' for x in breaks[n]), 'a break at the end of a unit'; out += brk(breaks[n])
    return out


cur_page = None; carry = []; corrections = []; fixed = []; U = []
for u in units:
    items = []
    for i, b in enumerate(u['blocks']):
        if i: items.append(('para',))
        items += b['items']
    items = carry + items; carry = []
    # leading page breaks: the unit's first page
    while items and (items[0][0] == 'pb' or (items[0][0] == 'c' and not items[0][1].strip()) or items[0][0] == 'para'):
        x = items.pop(0)
        if x[0] == 'pb': cur_page = (x[1], x[2])
    # trailing page breaks: the next unit's first page
    while items and (items[-1][0] == 'pb' or (items[-1][0] == 'c' and not items[-1][1].strip()) or items[-1][0] == 'para'):
        x = items.pop()
        if x[0] == 'pb': carry.insert(0, x); report['page break at the end of a unit, moved on'].append(u['id'])
    pages = [pg(*cur_page)]
    for x in items:
        if x[0] == 'pb': cur_page = (x[1], x[2]); pages.append(pg(*cur_page))
    seen = set(); pages = [q for q in pages if not ((q['leaf'], q['printed']) in seen or seen.add((q['leaf'], q['printed'])))]
    chars, breaks = flatten(items)
    notes = [flatten(n['items']) for b in u['blocks'] for n in b['notes']]
    U.append({'u': u, 'pages': pages, 'parts': [(chars, breaks)] + notes})
assert not carry
UB = {x['u']['id']: x for x in U}


def ptext(chars): return ''.join(c[0] for c in chars)


def replace(uid, old, new, vid, ital=None, before=''):
    """Replace the one occurrence of old (after the words before) in the unit (text or a note) by new, marked as variant vid."""
    x = UB[uid]; key = before + old
    hits = [(k, ptext(p[0]).find(key)) for k, p in enumerate(x['parts']) if ptext(p[0]).count(key) == 1]
    assert len(hits) == 1 and all(ptext(p[0]).count(key) == 0 for k, p in enumerate(x['parts']) if k != hits[0][0]), (uid, key)
    k, a = hits[0]; a += len(before); chars, breaks = x['parts'][k]; b = a + len(old)
    assert not any(a < q < b for q in breaks), ('break inside a correction', uid, old)
    it = [chars[a + m][1] if a + m < b else chars[b - 1][1] for m in range(len(new))] if ital is None else [ital] * len(new)
    chars[a:b] = [[ch, it[m], vid] for m, ch in enumerate(new)]
    d = len(new) - len(old)
    if d: x['parts'][k] = (chars, {(q + d if q >= b else q): v for q, v in breaks.items()})
    return 't' if k == 0 else 'n%d' % (k - 1)

# the errata of 1680, applied
for k, (uid, old, new, page, entry) in enumerate(ERRATA):
    part = replace(uid, old, new, 'E%d' % (k + 1))
    corrections.append({'id': 'E%d' % (k + 1), 'unit': uid, 'part': part, 'type': 'erratum of 1680',
                        'content': 'Corrected from the list of errata printed with the book: \u201c%s\u201d' % entry,
                        'passage': new, 'otherPassage': old, 'page': page})
# keying slips of the TCP text, confirmed on the page images (fil_qc.py)
for k, f in enumerate(FIX):
    part = replace(f['unit'], f['old'], f['new'], 'K%d' % (k + 1), before=f['before'])
    corrections.append({'id': 'K%d' % (k + 1), 'unit': f['unit'], 'part': part, 'type': 'keying slip corrected',
                        'content': f['note'], 'passage': f['new'], 'otherPassage': f['old'], 'page': f.get('page')})
    fixed.append(f)
# the Greek
for k, (uid, g, page) in enumerate(GREEK):
    t = ptext(UB[uid]['parts'][0][0]); assert t.count(g) == 1, (uid, g)
    assert ''.join(c[0] for c in UB[uid]['parts'][0][0] if c[2] == 'G%d' % (k + 1)) == g, (uid, g)
    corrections.append({'id': 'G%d' % (k + 1), 'unit': uid, 'part': 't', 'type': 'Greek read from the scan',
                        'content': 'Greek not in the TCP text, read from the scan of the 1680 print.' + GREEK_NOTE.get(g, ''),
                        'passage': g, 'otherPassage': '\u3008in non-Latin alphabet\u3009', 'page': page})

# the edition of 1685 (work/filmer/e1685/changes1685.json, tools/transcription/fil_1685.py): each item marked as the viewer
# composes it, a span v73 on the 1680 words it changes or drops, a span d58 with the 1685 words after them (or at the place of
# an addition), for the layer "1685 edition"
c85 = os.path.join(W, 'e1685', 'changes1685.json')
C85 = json.load(open(c85, encoding='utf-8')) if os.path.exists(c85) else None
if C85:
    for v in C85['items']:
        x = UB[v['unit']]; chars, breaks = x['parts'][0]; t = ptext(chars)
        key = v['before'] + v['passage']; assert t.count(key) == 1, (v['id'], key)
        a = t.index(key) + len(v['before']); b = a + len(v['passage'])
        for k in range(a, b):
            assert not chars[k][2], ('two variants on one word', v['id'], chars[k][2]); chars[k][2] = v['id']
        if v.get('reading'): breaks.setdefault(b, []).append(('old', v['id'], v['reading']))
    report['1685 items marked'] = len(C85['items'])

# the side titles again from the chapter lists as corrected (the keying slips of fil_qc/fixes.json included)
for R in ('I', 'II', 'III'):
    t0 = ptext(UB['%s.0' % R]['parts'][0][0])
    mi = margin_items({'items': [('c', t0)]})
    for k, s0 in mi.items():
        if byid['%s.%d' % (R, k)]['margin'] != s0: report['side title corrected'].append(('%s.%d' % (R, k), s0))
        byid['%s.%d' % (R, k)]['margin'] = s0

sections = []
for x in U:
    u = x['u']; (chars, breaks), notes = x['parts'][0], x['parts'][1:]
    rec = {'id': u['id'], 'book': u['book'], 'chap': u['chap'], 'para': u['para'], 'kind': u['kind'], 'html': render(chars, breaks),
           'notes': [{'mark': 'marg.', 'html': render(c, b)} for c, b in notes], 'pages': x['pages'], 'margin': u['margin'],
           'citedBy': []}
    if u['unnum']: rec['unnumbered'] = True
    sections.append(rec)
SEC = {s['id']: s for s in sections}


def text_of(h):
    h = re.sub(r'<span class="pb"[^>]*>[^<]*</span>', '', h); h = re.sub(r'<[^>]+>', '', h)
    return html.unescape(h)


# ---------- checks and output ----------
for s in sections:
    t = text_of(s['html'])
    assert '\x01' not in t and '\x02' not in t and '\x00' not in t, s['id']
    assert all(ord(c) <= 0xFFFF for c in t)
    if re.search(r'[A-Za-z]-\s', t): report['hyphen before a space'].append((s['id'], re.findall(r'\w+-\s\w+', t)[:3]))
    if '  ' in t: report['double space'].append(s['id'])
ids = [s['id'] for s in sections]; assert len(ids) == len(set(ids))
report['units'] = len(sections)
report['marginal notes'] = [(s['id'], n['html']) for s in sections for n in s['notes']]
report['keying slips corrected'] = fixed
titles.update({'Tit': 'Title page', 'Cn': 'The Contents', 'Err': 'Errata'})
data = {'sections': sections, 'titles': titles, 'rows': []}
json.dump(data, open(os.path.join(W, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({'format': 'fil-corrections/1', 'items': corrections}, open(os.path.join(W, 'corrections.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
json.dump(report, open(os.path.join(W, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
Ls = sorted(len(text_of(s['html'])) for s in sections)
print(len(sections), 'units', dict(collections.Counter(s['book'] for s in sections)), 'notes', sum(len(s['notes']) for s in sections),
      'pb', sum(s['html'].count('class="pb"') for s in sections), 'corrections', len(corrections))
print('length min/median/max', Ls[0], Ls[len(Ls) // 2], Ls[-1])
for k, v in report.items():
    print(' ', k, len(v) if isinstance(v, (list, dict)) else v, (v[:6] if isinstance(v, list) else ''))
