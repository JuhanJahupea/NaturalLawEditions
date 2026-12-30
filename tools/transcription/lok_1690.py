# lok_1690.py stats | write: the readings of the first edition of the Two Treatises (London: Awnsham Churchill, 1690) against the
# text of 1764, from the keyed text of EEBO-TCP A48901, for the changes layer of locke-two-treatises-1764 (decision 7: Locke
# revised the book for the editions of 1694 and 1698 and in the copies behind those of 1713 and 1764).
# Run after lok_data.py (data.json) and lok_edition.py, and before tools/convert_locke.py, which puts the items into
# layers/editions.json and checks them against the marks in data.json (tools/kames_collation.py).
# Method: that of tools/transcription/kames_collate.py, imported as it is (keyed text, alignment, items, marks); what differs is
# here.
# - The keyed text: work/mackintosh/tcp/A48901.xml (saved for the Mackintosh edition), with the section number that opens each
#   paragraph taken out (the 1764 units carry their numbers apart): work/locke/tcp/A48901.xml. Its title page and contents are
#   left out (kames_collate.SKIPDIV), and its licence ("LICENSED. Aug. 23. 1689") gives no item.
# - Units compared: the preface and the sections of the two books, with their notes. Not compared: the title page, Hollis's note,
#   the half-title and the contents of 1764. The chapter headings are compared apart (titles()).
# - Differences two equal words apart or less are one item; differences of spelling, capitals, stops, italics and word division
#   only are not items (kames_collate.spell, as for Kames). Words of 1690 that no unit takes are an item of the unit that takes
#   the word before them. A unit not found (15 per cent of its words in order) is one item, added.
# - Dating, by the OCR of the editions between (archive.org, djvu): 1694 (the second edition, EEBO film), 1698 (the third, EEBO
#   film) and 1713 (the fourth, ECCO film). Each item is looked up there (kames_collate.Witness): the OCR reads as 1690 ('first'),
#   as 1764 ('last') or does not decide. type: "in 1694" (1694 reads as 1764); "in 1698" (1694 as 1690, 1698 as 1764); "by 1698"
#   (1698 as 1764, 1694 not decided); "after 1698" (1698 as 1690; 1713 as 1764 or not decided); "in 1764" (1698 and 1713 as
#   1690); "by 1713" (1713 as 1764, 1698 not decided); "after 1690" (no OCR decides). The OCR of 1694 is poor: few items are
#   decided there: its verdicts count only in a unit whose words it aligns with at half or more (a unit wholly added: the units
#   either side).
# - Checks: each item is also looked up in the OCR of two copies of 1690 (the EEBO film and the Illinois copy): where both read
#   as 1764 against the keyed text, the keyed text may have a slip; such places are read on the page images
#   (tools/transcription/lok_read.py) with a random sample of the items, and READINGS below gives what the print shows.
import collections, difflib, html, json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lok_shared as S
import kames_collate as kc
sys.path.insert(0, os.path.join(S.ROOT, 'tools'))
from nle import Split, dump, load

SRC = os.path.join(S.ROOT, 'work', 'mackintosh', 'tcp', 'A48901.xml')
TCP = os.path.join(S.W, 'tcp', 'A48901.xml')
OLD = 'reading of 1690'
PREFIX = 'c90'
SKIP = re.compile(r'^(Tit|Adv\.\d+|HT|CnI|CnII)$')
F90 = S.EDS['1690']; F90b = S.EDS['1690b']
WIT = [('1694', S.EDS['1694'], 'the EEBO film'), ('1698', S.EDS['1698'], 'the EEBO film'), ('1713', S.EDS['1713'], 'the ECCO film')]
FIRSTS = [('1690', F90, 'the EEBO film'), ('1690', F90b, 'the Illinois copy')]

# Slips of the keyed text of 1690, read on the EEBO film (lok_read.py, READ_PROMPT_LOK.md; Claude Sonnet, checked by Claude Opus):
# (old, new, reason), each old once in the TCP XML. The reading sample of 40 other changes found one more (I § 32: "&" read as
# "and"). The keyers' expansion of "q;" as "que" is undone where the print has "seseq;", as 1764 has it.
TCPFIX = [
    ('trouble by Reader', 'trouble my Reader', 'I § 9: the 1690 print reads "my" (e001)'),
    ('makes in those words immediately', 'makes in these words immediately', 'I § 69: the 1690 print reads "these" (e002)'),
    ('good things, aud advantages', 'good things, and advantages', 'I § 93: the 1690 print reads "and" (e003)'),
    ('countable to, father than', 'countable to, farther than', 'II § 152: the 1690 print reads "farther" (e004)'),
    ('greatest part of the Son of', 'greatest part of the Sons of', 'II § 202: the 1690 print reads "Sons" (e005)'),
    ('Sons, &amp; said unto them', 'Sons, and said unto them', 'I § 32: "&" is "and" (e041)'),
    ('Society, &amp; such a Charity', 'Society, and such a Charity', 'II: "&" is "and" in English, as 1764 prints it'),
]
SESEQ = re.compile(r'repellant, sese<expan>\s*<am>\s*<g ref="char:abque"/>\s*</am>\s*<ex>que</ex>\s*</expan>')
# The keyers left out the Greek and Hebrew (<gap reason="foreign">, 11 places). Each gap takes the Greek or Hebrew of 1764 at the
# same place, in order, so that the collation does not list it: the words of 1690 there are not compared.
NONLATIN = re.compile(r'[\u0370-\u03ff\u1f00-\u1fff\u0590-\u05ff]+(?:[\s]+[\u0370-\u03ff\u1f00-\u1fff\u0590-\u05ff]+)*')
FOREIGN = re.compile(r'<gap reason="foreign">\s*<desc>[^<]*</desc>\s*</gap>')
# The changes where both OCR copies of 1690 read as 1764 that the 1690 film shows as keyed (e007-e009): the doubt is cleared.
CONFIRMED = {('I.88', 'their'), ('I.33', '1/3,'), ('I.154', 'was')}


# Spelling of 1690 set aside (besides kames_collate.spell): i for j and u for v; ph, dg, sw, ew, ck, iz, -kt, -tient, -ye; then for than; the
# contractions 'twill, 'twas, 'twould, 'twere; the abbreviations of 1690 where 1764 has the word in full (A— for Author, A—s for
# Author's, O. for Observations, Sr. Rob. for Sir Robert, R. F. for Robert Filmer, Cha. for Ch.); roman numerals for arabic in
# references (xx. for 20.).
kc.ABBR.update({"'twill": 'it will', "'twas": 'it was', "'twould": 'it would', "'twere": 'it were', 'twill': 'it will', 'twas': 'it was',
                'twould': 'it would', 'twere': 'it were'})
ORIG = kc.spell
EXP = {'a': 'author', 'o': 'observations', 'sr': 'sir', 'rob': 'robert', 'robt': 'robert', 'robts': "robert's", "robt's": "robert's",
       'cha': 'ch', 'r': 'robert', 'f': 'filmer', 'obs': 'observations'}
RV = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100}


def roman(w):
    if not w or not re.fullmatch(r'[ivxlc]+', w): return None
    n = 0
    for k, ch in enumerate(w):
        v = RV[ch]; n += -v if k + 1 < len(w) and RV[w[k + 1]] > v else v
    return str(n)


def fold(w):
    w = w.replace('j', 'i').replace('v', 'u').replace('ph', 'f').replace('fansie', 'fancie').replace('dg', 'g').replace('sw', 'su').replace('ew', 'ue')
    w = re.sub(r'kt$', 'ked', w); w = w.replace('tient', 'cient').replace('ck', 'c').replace('iz', 'is').replace('fansy', 'fancy')
    w = re.sub(r'ye(d|s)?$', r'ie\1', w)
    return 'then' if w == 'than' else w


def lok_spell(B, O):
    if ORIG(B, O): return True
    b = [fold(x) for x in B]; o = [fold(x) for x in O]
    o2 = []; k = 0
    while k < len(o):
        if o[k] == 'a' and k + 1 < len(o) and o[k + 1] == 's' and "author's" in b: o2.append("author's"); k += 2; continue
        if o[k] in EXP and fold(EXP[o[k]]) in b: o2.append(fold(EXP[o[k]])); k += 1; continue
        o2.append(o[k]); k += 1
    if any(y.isdigit() for y in o2): b = [roman(x) or fold(x) for x in B]
    if b == o2: return True
    if len(b) == 2 and b[0] == 'one' and o2 == ['1', ORD.get(b[1])]: return True   # one thirtieth: 1/30
    return ORIG(b, o2)


ORD = {'tenth': '10', 'hundredth': '100', 'thirtieth': '30', 'thousandth': '1000', 'fifth': '5', 'twentieth': '20', 'fiftieth': '50'}
kc.ABBR.update({"t'is": 'it is'})


def lok_spell2(B, O):
    """Also set aside: a word that differs by s for f only (a keying slip of one of the two texts; listed apart: SF)."""
    if lok_spell(B, O): return True
    if len(B) == len(O) and B != O and all(kc.fs(x) == kc.fs(y) or lok_spell([x], [y]) for x, y in zip(B, O)):
        SF.append((list(B), list(O))); return True
    return False


SF = []; SFAT = []
kc.spell = lok_spell2
ORIG_ITEM = kc.item


def lok_item(u, part, B, i1, i2, j1, j2, seq, g, cnt):
    """kames_collate.item; a difference set aside for s and f is listed with its place (SFAT), for the reading of the 1764 print."""
    n = len(SF); r = ORIG_ITEM(u, part, B, i1, i2, j1, j2, seq, g, cnt)
    if r is None and len(SF) > n:
        text = u['text'] if part == 't' else u['notes'][int(part[1:])]['text']
        for op in g:
            if op[0] != 'replace': continue
            for k in range(op[2] - op[1]):
                b = B[op[1] + k]; o = seq[op[3] + k] if op[3] + k < op[4] else None
                if o and b[0] != o[0] and kc.fs(b[0]) == kc.fs(o[0]):
                    SFAT.append({'unit': u['id'], 'part': part, 'span': [b[1], b[2]], 'xml': text[b[1]:b[2]], 'tcp': o[0], 'page1690': o[2]})
    return r


kc.item = lok_item


def clean():
    """The keyed text without the section numbers that open its paragraphs and without the raised letters of ordinals; the slips of
    TCPFIX corrected; the gaps for Greek and Hebrew filled from 1764."""
    x = open(SRC, encoding='utf-8').read()
    y, n = re.subn(r'(<p n="[^"]*">\s*(?:<pb[^>]*/>\s*)*)(?:§\.?\s*)?\d+\.?(?=\s)', r'\1', x)
    y = re.sub(r'<hi rend="sup">[^<]*</hi>', '', y)   # 2o, 3d: the ordinal letters
    for old, new, why in TCPFIX:
        assert y.count(old) == 1, old
        y = y.replace(old, new)
    y, k = SESEQ.subn('repellant, seseq;', y); assert k == 1
    D = load(os.path.join(S.W, 'data.json'))
    runs = [m.group() for sec in D['sections'] for h in [sec['html']] + [nt['html'] for nt in sec['notes']]
            for m in NONLATIN.finditer(S.plain(h))]
    gaps = FOREIGN.findall(y); assert len(gaps) == len(runs) == 11, (len(gaps), len(runs))
    it = iter(runs); y = FOREIGN.sub(lambda m: next(it), y)
    os.makedirs(os.path.dirname(TCP), exist_ok=True)
    if not os.path.exists(TCP) or open(TCP, encoding='utf-8').read() != y: open(TCP, 'w', encoding='utf-8').write(y)
    return n


def spec(year, ident, copy):
    return {'year': year, 'kind': 'djvu', 'files': [os.path.relpath(os.path.join(S.W, 'ia', ident, ident + '_djvu.xml'), S.ROOT)],
            'film': [ident], 'copy': copy}


kc.CFG['lok'] = {'ed': S.ED, 'dir': os.path.relpath(S.W, S.ROOT), 'tcp': ['A48901'], 'year': '1690', 'base': '1764', 'vols': [''],
                 'skip': SKIP.pattern, 'old': OLD, 'films': [F90], 'mids': [], 'overlap': 'skip', 'prefix': PREFIX}


def leaf_of_page(film_ocr):
    """The 1690 page -> leaf of the EEBO film, from the TCP image numbers: the film shows one page a leaf."""
    return None


def titles(K, X, D):
    """The chapter headings of 1764 (data.json titles, the subtitles) against the headings of the keyed text: for each chapter, the
    keyed heading of the same book and chapter number. An item where the words differ beyond spelling."""
    out = []; cnt = collections.Counter()
    heads = []; book = None
    for h in K.heads:
        t = h['text']
        if re.match(r'^BOOK\.? ?I\.$', t): book = 'I'
        elif re.match(r'^BOOK\.? ?II\.$', t) or t.startswith('AN ESSAY'): book = 'II'
        m = re.match(r'^CHAP\. ([IVXL]+)\.\s*(.*)$', t)
        if m and book: heads.append((book, m.group(1), m.group(2).strip(), h))
    first = {}
    for u in X.units:
        k = '%s.%s' % (u['div'], u['chap'])
        if u['div'] in ('I', 'II') and k not in first: first[k] = u['id']
    for key, t in D['titles'].items():
        if '.' not in key: continue
        b, c = key.split('.')
        hs = [h for h in heads if h[0] == b and h[1] == c]
        if not hs: cnt['titles not compared'] += 1; continue
        tt = html.unescape(re.sub(r'<[^>]+>', '', t)); ht = hs[0][2]
        if c == 'I' and tt == 'The Introduction' and not ht: cnt['titles equal'] += 1; continue
        tw = [kc.norm(w) for w in kc.WORD.findall(tt)]; hw = [kc.norm(w) for w in kc.WORD.findall(ht)]
        if tw == hw or (len(tw) == len(hw) and kc.spell(tw, hw)): cnt['titles equal'] += 1; continue
        cnt['titles changed'] += 1
        out.append({'unit': first[key], 'part': 't', 'kind': 'title', 'title': tt, 'head': hs[0][3], 'headText': ht})
    return out, cnt


def page_of(tok):
    """(1690 page, TCP image) of a keyed word."""
    return (tok[2], tok[7]) if tok else (None, None)


class FilmPages:
    """The leaf of a 1690 page on a film: where the OCR's word stream holds the keyed words of that page (5-gram anchors), the
    commonest leaf."""
    def __init__(self, K, ident):
        self.ident = ident
        O = kc.OCR('djvu', [os.path.join(S.W, 'ia', ident, ident + '_djvu.xml')]); self.O = O
        pages = collections.defaultdict(list)
        for t in K.main: pages[t[2]].append(kc.fs(t[0]))
        self.leaf = {}
        for p, ws in pages.items():
            c = collections.Counter()
            for i in range(0, len(ws) - 4, 3):
                js = O.ix.ix.get(tuple(ws[i:i + 5]))
                if js and len(js) == 1: c[O.words[js[0]][2]] += 1
            if c: self.leaf[p] = c.most_common(1)[0][0]

    def url(self, page):
        lf = self.leaf.get(page)
        return 'https://archive.org/details/%s/page/n%d/mode/1up' % (self.ident, lf) if lf is not None else None


def date(vs):
    """type word and sentence from the verdicts of 1694, 1698, 1713 ('first' as 1690, 'last' as 1764, None)."""
    v94, v98, v13 = vs
    if v94 == 'last' and v98 != 'first': return 'in 1694'
    if v98 == 'last': return 'in 1698' if v94 == 'first' else 'by 1698'
    if v98 == 'first': return 'in 1764' if v13 == 'first' else 'after 1698'
    if v13 == 'last': return 'by 1713'
    return 'after 1690'


KW = {'changed': 'changed', 'added': 'added', 'dropped': 'dropped', 'note added': 'note added', 'note dropped': 'note dropped',
      'title': 'title changed'}
LONG = 40


def build():
    n = clean()
    K, X, raw, cnt = kc.collate('lok')
    cnt['paragraph numbers taken out of the keyed text'] = n
    D = load(os.path.join(S.W, 'data.json'))
    tr, tc = titles(K, X, D); raw += tr; cnt.update(tc)
    U = {u['id']: u for u in X.units}; order = {u['id']: i for i, u in enumerate(X.units)}
    films = FilmPages(K, F90)
    wit = [kc.Witness(spec(*w)) for w in WIT]; firsts = [kc.Witness(spec(*w)) for w in FIRSTS]
    items = []; stat = collections.Counter(); Bc = {}
    # the OCR of 1694 is poor on many pages: its verdicts count only in a unit it aligns with at half its words or more (a unit
    # wholly added: the units either side)
    ids = [u['id'] for u in X.units]; q94 = {}
    for u in X.units:
        if SKIP.match(u['id']): continue
        q94[u['id']] = wit[0].O.align(kc.base_tokens(u['text'], u.get('para', [])))[1]
    whole = {r['unit'] for r in raw if r.get('unitWhole')}
    for uid in whole:
        k = ids.index(uid); near = [q94[ids[j]] for j in (k - 1, k + 1) if 0 <= j < len(ids) and ids[j] in q94 and ids[j] not in whole]
        q94[uid] = min(near) if near else 0.0
    for r in raw:
        u = U[r['unit']]; pk = r['part']
        text = u['text'] if pk == 't' else u['notes'][int(pk[1:])]['text']
        if (r['unit'], pk) not in Bc: Bc[(r['unit'], pk)] = kc.base_tokens(text, u.get('para', []) if pk == 't' else [])
        B = Bc[(r['unit'], pk)]
        if r['kind'] == 'title':
            vf = [(None, None)] * len(firsts); vm = [(None, None)] * len(wit)
        else:
            vf = [w.verdict((r['unit'], pk, 'f%d' % i), B, r) for i, w in enumerate(firsts)]
            vm = [w.verdict((r['unit'], pk, 'm%d' % i), B, r) for i, w in enumerate(wit)]
            if q94.get(r['unit'], 0) < 0.5 and vm[0][0]: vm[0] = (None, vm[0][1]); stat['1694 OCR set aside (poor)'] += 1
        it = describe(r, K, films, vf, vm, wit)
        it['unit'] = r['unit']
        stat[it['type']] += 1
        if [v for v, l in vf].count('last') == 2:
            if (r['unit'], it.get('otherPassage')) in CONFIRMED: stat['1690 OCR as 1764, the film read as keyed'] += 1
            else: it['doubt'] = 'both copies of 1690 read as 1764 (OCR)'; stat['doubt: 1690 OCR as 1764'] += 1
        if r['kind'] == 'changed' and longs(B, r):
            it['doubt'] = 'the two texts differ by s for f only: a slip of one of the keyed texts'; stat['doubt: s for f'] += 1
        items.append(it)

    def where(it):
        a = it.get('at') or it.get('otherReadings') or [['t', 0, 0]]
        return (order[it['unit']], a[0][0] != 't', int(a[0][0][1:]) if a[0][0] != 't' else 0, a[0][1])
    items.sort(key=where)
    for k, it in enumerate(items): it['id'] = '%s.%04d' % (PREFIX, k + 1)
    return K, X, items, cnt, stat


def longs(B, r):
    i1, i2 = r['bi']
    b = ' '.join(x[0] for x in B[i1:i2]); o = ' '.join(t[0] for t in r['ttoks'])
    return b != o and kc.fs(b) == kc.fs(o)


def describe(r, K, films, vf, vm, wit):
    kind, pk = r['kind'], r['part']
    tok = (r.get('ttoks') or [None])[0] or r.get('near')
    if kind == 'note dropped': tok = K.notes[r['tnote']]['toks'][0] if K.notes[r['tnote']]['toks'] else None
    if kind == 'title': h = r['head']; tok = (None, h['vol'], h['page'], False, 0, 0, 0, h['img'])
    it = {'placed': True}; src = ''
    if tok:
        page = tok[2]
        src = 'p. %s' % page if page else 'an unnumbered page'
        it['otherPages'] = '1690, ' + src
        u = films.url(page)
        if u: it['otherLink'] = u
    other = K.surface(r['ttoks']) if r.get('ttoks') else ''
    if kind == 'changed':
        it['at'] = [[pk, r['span'][0], r['span'][1]]]; it['otherPassage'] = other
        content = '1690: other words (keyed text, %s).' % src
    elif kind == 'added':
        it['at'] = [[pk, r['span'][0], r['span'][1]]]
        content = ('Not found in 1690: no passage of the keyed text has 15 per cent of its words in order.' if r.get('unitWhole')
                   else 'Not in 1690 (keyed text, %s).' % src)
    elif kind == 'note added':
        it['at'] = [[pk, r['span'][0], r['span'][1]]]; it['wholeNotes'] = [int(pk[1:])]
        content = 'This note is not in 1690.'
    elif kind == 'dropped' and len(r['ttoks']) > LONG:
        it['placed'] = False; it['otherPassage'] = other
        content = '1690 has here a passage of %d words that 1764 drops (keyed text, %s).' % (len(r['ttoks']), src)
    elif kind == 'dropped':
        it['otherPassage'] = other
        it['otherReadings'] = [[pk, r['pos'], (other + ' ') if r.get('before') else (' ' + other)]]
        content = '1690 has these words here (keyed text, %s).' % src
    elif kind == 'title':
        it['placed'] = False; it['otherPassage'] = r['headText']
        content = '1690 heads this chapter otherwise: %s (keyed text, %s).' % (r['head']['text'], src)
    else:
        n = K.notes[r['tnote']]; other = K.surface(n['toks']); it['otherPassage'] = other
        if len(n['toks']) > LONG: it['placed'] = False
        else: it['otherReadings'] = [['t', r['pos'], ' (note %s %s)' % (n['mark'], other)]]
        content = '1690 has a note here, %s (keyed text, %s).' % (n['mark'], src)
    vs = [v for v, l in vm]
    d = date(vs)
    said = []
    for (y, ident, copy), v in zip(WIT, vs):
        if v: said.append('%s reads as %s' % (y, '1690' if v == 'first' else '1764'))
    content += (' ' + '; '.join(said) + ' (OCR of the films).') if said else ' The OCR of 1694, 1698 and 1713 does not decide.'
    it['type'] = KW[kind] + ' ' + d
    it['content'] = content
    it['dating'] = dict(zip(['1694', '1698', '1713'], vs))
    it['leaves'] = {y: l for (y, ident, copy), (v, l) in zip(WIT, vm) if l}
    return it


def write():
    K, X, items, cnt, stat = build()
    path = os.path.join(S.W, 'data.json'); D = load(path)
    PB = load(os.path.join(S.ROOT, 'editions', S.ED, 'edition.json'))['viewer']['pageBreak']
    kc.CUR_OLD[0] = OLD
    byu = collections.defaultdict(list)
    for it in items: byu[it['unit']].append(it)
    for s, u in zip(D['sections'], X.units):
        vars_ = collections.defaultdict(list); old = collections.defaultdict(lambda: collections.defaultdict(list)); whole = set()
        for it in byu.get(u['id'], []):
            for p, a, b in it.get('at', []): vars_[p].append([a, b, it['id']])
            for p, q, txt in it.get('otherReadings', []): old[p][q].append((it['id'], txt))
            whole |= set(it.get('wholeNotes', []))
        h, notes = kc.compose(u, vars_, old, PB)
        s['html'] = h
        for i, nt in enumerate(s['notes']):
            nt['html'] = notes[i]; nt.pop('added', None)
            if i in whole: nt['added'] = True
    dump(D, path)
    Y = Split(D['sections'], kc.head, PB, OLD)
    assert [u['text'] for u in Y.units] == [u['text'] for u in X.units]
    for it in items:
        assert Y.var_at.get(it['id'], []) == it.get('at', []), (it['id'], Y.var_at.get(it['id']), it.get('at'))
        assert Y.older.get(it['id'], []) == it.get('otherReadings', []), it['id']
        assert Y.whole.get(it['id'], []) == it.get('wholeNotes', []), it['id']
    dump({'description': 'Readings of the first edition (1690) from the keyed text EEBO-TCP A48901, for the changes layer of %s: '
                         'tools/transcription/lok_1690.py write.' % S.ED,
          'counts': dict(cnt), 'kept': dict(stat), 'items': items, 'sf': SFAT}, os.path.join(S.W, 'collation.json'))
    print('items', len(items)); print(dict(stat)); print(dict(cnt))


if __name__ == '__main__':
    if sys.argv[1:] == ['stats']:
        K, X, items, cnt, stat = build()
        print('items', len(items)); print(dict(stat)); print(dict(cnt))
        dump({'counts': dict(cnt), 'kept': dict(stat), 'items': items, 'sf': SFAT}, os.path.join(S.W, 'collation_stats.json'))
    elif sys.argv[1:] == ['write']: write()
    else: raise SystemExit(__doc__)
