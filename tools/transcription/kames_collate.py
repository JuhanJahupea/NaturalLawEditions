# kames_collate.py <key> [--stats]: the readings of the first edition of a book of Kames, from its keyed text (ECCO-TCP), for the
# variants layer of the edition of his last text. Keys:
#   kec  kames-criticism-1785   Elements of Criticism 1785 against Edinburgh 1762 (K035616.001-.003)
#   klt  kames-law-tracts-1792  Historical Law-Tracts 1792 against Edinburgh 1758 (K057665.001-.002)
#   km   kames-essays-1779      Essays 1779 against Edinburgh 1751 (K059833.000)
#   ksk  kames-sketches-1788    Sketches 1788 against the Dublin reprint of 1774-75 (K059867.001-.004)
# Run after the edition's data script (kec_data.py, klt_data.py, km_data.py, ksk_data.py) and before its converter. Like
# hoc_variants.py it marks work/<dir>/data.json in the collection's way: a span "v73" data-v=<id> on the words of an item, a span
# "d58" holding the first edition's words where the later text drops them, notes added later flagged "added". The items go to
# work/<dir>/collation.json; the converter puts them into layers/editions.json after the editor's items. Running it again gives
# the same file: the marks of earlier runs (ids "c...") are set aside, those of the editor's notes kept.
# Method. The keyed text is read as words (letters and digits, apostrophes inside a word; capitals, long s, accents, stops and
# italics set aside); its notes apart, each with the place of its call; its title page, contents, errata, index, headings and
# running matter left out. Each unit of the edition (its text, then each note) is found in the keyed text by its 5-grams and
# aligned word by word (difflib). Differences two equal words apart or less make one item. A difference of spelling or word
# division only (spell()) is not an item: they are counted. A difference that touches a letter the keyers could not read (a
# gap) is not an item. Words of the first edition that no unit takes (a passage dropped later) are an item of the unit that
# takes the word before them. An item that falls on the words of an editor's note (Harris, Moran) is not marked there: it is
# listed under its unit (placed false); a difference inside a passage the editor already reports as added or dropped is left out.
import collections, difflib, html, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from nle import Split, dump, load

DL = 'work/open_problems/dl/'
BIM = 'bim_eighteenth-century_'


def hocr(*ids): return [(DL + i + '/' + i + '_hocr_searchtext.txt.gz', DL + i + '/' + i + '_hocr_pageindex.json.gz') for i in ids]


# For each book: the edition, its work folder, the keyed first edition and its volumes, the years, the units left out (title
# pages, contents, index), the title of the older readings in data.json (the layer's otherTitle), the ECCO films of the keyed
# text on archive.org (page links), the editions between read by their OCR (mids), and what an item that falls on an editor's
# note becomes (overlap: 'skip' where the editor's items mark the passage they report, 'unplace' where they mark a paragraph).
CFG = {
    'kec': {'ed': 'kames-criticism-1785', 'dir': 'work/kames_criticism', 'tcp': ['K035616.001', 'K035616.002', 'K035616.003'],
            'year': '1762', 'base': '1785', 'vols': ['I', 'II', 'III'], 'skip': r'^(TitA|TitB|Cn|Ix\..*)$', 'old': 'reading of 1762',
            'films': [BIM + 'elements-of-criticism-i_kames-henry-home-lord_1762_%d' % k for k in (1, 2, 3)], 'mids': [], 'overlap': 'skip',
            'prefix': 'c62', 'titles': True},
    'klt': {'ed': 'kames-law-tracts-1792', 'dir': 'work/kames_tracts', 'tcp': ['K057665.001', 'K057665.002'],
            'year': '1758', 'base': '1792', 'vols': ['I', 'II'], 'skip': r'^(Tit)$', 'old': 'reading of 1758 and 1761',
            'films': [BIM + 'historical-law-tracts-_home-henry-lord-kames_1758_%d' % k for k in (1, 2)],
            'mids': [{'year': '1761', 'kind': 'djvu', 'files': ['work/kames_tracts/ia/historicallawtra00kame_djvu.xml'],
                      'film': ['historicallawtra00kame'], 'copy': 'the Boston copy'}], 'overlap': 'skip', 'prefix': 'c58'},
    'km': {'ed': 'kames-essays-1779', 'dir': 'work/kames', 'tcp': ['K059833.000'],
           'year': '1751', 'base': '1779', 'vols': [''], 'skip': r'^(Tit|Cn)$', 'old': 'reading of 1751 or 1758',
           'films': [BIM + 'essays-on-the-principles_kames-henry-home-lord_1751'],
           'mids': [{'year': '1758', 'kind': 'djvu', 'files': ['work/kames/ia/' + BIM + 'essays-on-the-principles_kames-henry-home-lord_1758_djvu.xml'],
                     'film': [BIM + 'essays-on-the-principles_kames-henry-home-lord_1758'], 'copy': 'the ECCO film'}],
           'overlap': 'unplace', 'prefix': 'c51', 'three': True},
    'ksk': {'ed': 'kames-sketches-1788', 'dir': 'work/kames_sketches', 'tcp': ['K059867.001', 'K059867.002', 'K059867.003', 'K059867.004'],
            'year': '1774', 'base': '1788', 'vols': ['I', 'II', 'III', 'IV'], 'skip': r'^(Tit\d|Cn)$',
            'old': 'reading of 1774 (or of 1774 and 1778) that the later text drops',
            'films': [BIM + 'sketches-of-the-history-_home-henry-lord-kaims_%s' % k for k in ('1775_1', '1775_2', '1774_3', '1774_4')],
            # the keyed text is the Dublin reprint: the Edinburgh print of 1774 is read in the OCR of two copies first
            'firsts': [{'year': '1774', 'kind': 'hocr', 'files': hocr(*[BIM + 'sketches-of-the-history-_kames-henry-home-lord_1774_%d' % k for k in (1, 2)]),
                        'film': [BIM + 'sketches-of-the-history-_kames-henry-home-lord_1774_%d' % k for k in (1, 2)], 'copy': 'the ECCO film'},
                       {'year': '1774', 'kind': 'hocr', 'files': hocr('b30413679_0001', 'b30413679_0002'),
                        'film': ['b30413679_0001', 'b30413679_0002'], 'copy': 'the Wellcome copy'}],
            'mids': [{'year': '1778', 'kind': 'hocr', 'files': hocr(*[BIM + 'sketches-of-the-history-_kames-henry-home-lord_1778_%d' % k for k in (1, 2, 3, 4)]),
                      'film': [BIM + 'sketches-of-the-history-_kames-henry-home-lord_1778_%d' % k for k in (1, 2, 3, 4)], 'copy': 'the ECCO film'}],
            'overlap': 'skip', 'prefix': 'c74', 'three': True},
}
WORD = re.compile(r"[^\W_]+(?:['’][^\W_]+)*")
WILD = '\x00'
SKIPDIV = {'title_page', 'table_of_contents', 'errata', 'index', 'half_title'}


def norm(w):
    w = w.lower().replace('’', "'").replace('ſ', 's').replace('ȝ', 'z').replace('æ', 'ae').replace('œ', 'oe').replace('ﬁ', 'fi').replace('ﬂ', 'fl')
    w = unicodedata.normalize('NFD', w)
    return ''.join(c for c in w if not unicodedata.combining(c))


# ---------- the keyed text ----------
TAG = re.compile(r'<(/?)([\w:]+)([^>]*?)(/?)>|([^<]+)', re.S)


class Keyed:
    """The keyed text: main, the words of the text; notes, each with the words of the note and the index in main of the word after
    its call. A word: (norm, vol, page, eol, piece, start, end, image); eol: divided at a line end of the print (EOLhyphen);
    piece: the index of the run of letters and stops between spaces it stands in (PIECES), start and end its place there;
    image: the TCP page image. A word with a letter the keyers could not read has norm WILD."""
    def __init__(self, paths, vols):
        self.main, self.notes, self.pieces, self.heads = [], [], [], []
        for path, vol in zip(paths, vols): self.read(path, vol)
        self.first = set(); self.last = set()   # (word index) the first and last word of its piece
        for seq in [self.main] + [n['toks'] for n in self.notes]:
            for k, t in enumerate(seq):
                if k == 0 or seq[k - 1][4] != t[4]: self.first.add(id(t))
                if k == len(seq) - 1 or seq[k + 1][4] != t[4]: self.last.add(id(t))

    def read(self, path, vol):
        x = open(path, encoding='utf-8').read()
        x = x[x.find('<text'):]
        x = re.sub(r'<g ref="char:EOL(?:un)?hyphen"/>\s*', '\x01', x)
        x = re.sub(r'<gap\b[^>]*reason="illegible"[^>]*?(?:/>|>.*?</gap>)', '\x02', x, flags=re.S)
        x = re.sub(r'<gap\b[^>]*?(?:/>|>.*?</gap>)', ' ', x, flags=re.S)
        stack = []; page = ''; img = 0; skip = 0; note = None; carry = ''; hd = None
        for m in TAG.finditer(x):
            close, tag, attrs, selfc, txt = m.groups()
            if txt is not None:
                if hd is not None and not skip: hd['text'] += html.unescape(txt)
                if skip or any(t[0] in ('head', 'trailer', 'figDesc') for t in stack): continue
                t = html.unescape(txt)
                if carry: t = carry + t.lstrip(); carry = ''
                if t.rstrip().endswith('\x01'):
                    t = t.rstrip(); k = max(t.rfind(' '), t.rfind('\n'), t.rfind('\t')) + 1
                    carry, t = t[k:], t[:k]
                for w in re.finditer(r'\S+', t):
                    s = w.group(); dest = note['toks'] if note else self.main
                    if '\x02' in s:
                        pc = s.replace('\x02', '[?]').replace('\x01', '').replace('ſ', 's'); self.pieces.append(pc)
                        dest.append((WILD, vol, page, False, len(self.pieces) - 1, 0, len(pc), img)); continue
                    eol = [j - k for k, j in enumerate(i for i, c in enumerate(s) if c == '\x01')]
                    s2 = s.replace('\x01', '').replace('ſ', 's'); self.pieces.append(s2)
                    for ww in WORD.finditer(s2):
                        dest.append((norm(ww.group()), vol, page, any(ww.start() < q < ww.end() for q in eol),
                                     len(self.pieces) - 1, ww.start(), ww.end(), img))
                continue
            if tag == 'pb':
                n = re.search(r'\bn="([^"]*)"', attrs); page = n.group(1) if n else ''
                f = re.search(r'facs="tcp:\d+:(\d+)"', attrs); img = int(f.group(1)) if f else img
                continue
            if selfc or tag in ('g', 'lb', 'milestone'): continue
            if close:
                t = None
                while stack:
                    t = stack.pop()
                    if t[0] == tag: break
                if t and t[1]: skip -= 1
                if tag == 'note' and note is not None and not any(q[0] == 'note' for q in stack):
                    self.notes.append(note); note = None
                if tag == 'head' and hd is not None and not any(q[0] == 'head' for q in stack):
                    hd['text'] = re.sub(r'\s+', ' ', hd['text'].replace('\x01', '').replace('ſ', 's')).strip(); self.heads.append(hd); hd = None
                continue
            dt = re.search(r'\btype="([^"]*)"', attrs) if tag == 'div' else None
            sk = bool(dt and dt.group(1) in SKIPDIV)
            stack.append((tag, sk))
            if sk: skip += 1
            if tag == 'head' and hd is None and note is None and not skip:
                hd = {'pos': len(self.main), 'text': '', 'vol': vol, 'page': page, 'img': img}
            if tag == 'note' and note is None and not skip:
                mk = re.search(r'\bn="([^"]*)"', attrs)
                note = {'mark': mk.group(1) if mk else '', 'pos': len(self.main), 'vol': vol, 'page': page, 'toks': []}

    def surface(self, toks):
        """The words as printed, with the stops that stand with them, long s resolved."""
        out = []; i = 0
        while i < len(toks):
            j = i
            while j + 1 < len(toks) and toks[j + 1][4] == toks[i][4]: j += 1
            pc = self.pieces[toks[i][4]]
            a = 0 if id(toks[i]) in self.first else toks[i][5]
            b = len(pc) if id(toks[j]) in self.last else toks[j][6]
            out.append(pc[a:b]); i = j + 1
        return ' '.join(out)


# ---------- the edition ----------
def base_tokens(text, para=()):
    """[(norm, start, end)]: the words of a part; a line break of the text (a para offset) divides a word."""
    cut = sorted(p for p in para if 0 < p < len(text)); out = []
    for m in WORD.finditer(text):
        a, b = m.start(), m.end(); inner = [p for p in cut if a < p < b]
        for x, y in zip([a] + inner, inner + [b]):
            w = WORD.search(text, x, y)
            if w and w.end() <= y: out.append((norm(w.group()), w.start(), w.end()))
    return out


# ---------- alignment ----------
class Index:
    def __init__(self, words, n=5):
        self.n = n; self.ix = collections.defaultdict(list)
        for i in range(len(words) - n + 1): self.ix[tuple(words[i:i + n])].append(i)

    def region(self, words, span, lo=0, hi=None):
        """The stretch of the other text a part's words stand in: the densest cluster of its 5-gram hits (each 5-gram found at
        most three times). Returns (start, end, hits) or None."""
        n = self.n; hits = []; hi = span if hi is None else hi
        for i in range(len(words) - n + 1):
            js = self.ix.get(tuple(words[i:i + n]))
            if js and len(js) <= 3: hits += [(j, i) for j in js if lo <= j < hi]
        if not hits: return None
        hits.sort(); best = (0, 0, 0); a = 0
        win = max(200, int(1.6 * len(words)) + 100)
        for b in range(len(hits)):
            while hits[b][0] - hits[a][0] > win: a += 1
            if b - a + 1 > best[0]: best = (b - a + 1, a, b)
        cnt, a, b = best
        return max(0, hits[a][0] - hits[a][1] - 30), min(span, hits[b][0] + (len(words) - hits[b][1]) + 30), cnt


def opcodes(bw, ow):
    """difflib opcodes of two word lists, the other text's words outside the first and last equal block cut off."""
    ops = difflib.SequenceMatcher(None, bw, ow, autojunk=False).get_opcodes()
    while ops and ops[0][0] != 'equal': ops.pop(0)
    while ops and ops[-1][0] != 'equal': ops.pop()
    return ops


FUNC = {'the', 'this', 'that', 'these', 'those', 'then', 'than', 'they', 'there', 'their', 'who', 'which', 'whom', 'his', 'is',
        'it', 'in', 'on', 'an', 'a', 'of', 'to', 'at', 'as', 'or', 'and', 'but', 'by', 'for', 'from', 'with', 'be', 'he', 'we',
        'me', 'not', 'no', 'are', 'was', 'were', 'has', 'have', 'had', 'its', 'our', 'your', 'her', 'him', 'them', 'so', 'if', 'i'}
ABBR = {'thro': 'through', 'tho': 'though', 'thorow': 'thorough', "'tis": 'it is', 'tis': 'it is', '&c': 'etc', 'viz': 'videlicet'}


def skel(w):
    return re.sub(r'(.)\1+', r'\1', re.sub(r"[aeiouy']", '', w))


def ortho(w):
    """A word with the spellings of the time set aside: -ick, -our, doubled letters, y for i, a final e, an apostrophe."""
    w = re.sub(r"'d$", 'ed', w).replace("'", '').replace('our', 'or').replace('ie', 'i').replace('y', 'i')
    w = re.sub(r'ick$', 'ic', w); w = re.sub(r'(.)\1+', r'\1', w)
    return re.sub(r'e$', '', w) if len(w) > 3 else w


def plural(x, y):
    return any(a + 's' == b or a + 'es' == b or (a.endswith('y') and a[:-1] + 'ies' == b) for a, b in ((x, y), (y, x)))


def spell1(x, y):
    """Two forms of one word: the same once the spellings of the time are set aside (ortho), or close in letters (difflib ratio
    0.7) with the same consonants, four letters or more, not singular and plural, not two words of grammar (the, his, on ...),
    and not begun with two different vowels other than e and i (affect, effect)."""
    if x == y or ortho(x) == ortho(y): return True
    if x in FUNC or y in FUNC or min(len(x), len(y)) < 4 or plural(x, y): return False
    if x[0] != y[0] and {x[0], y[0]} != {'e', 'i'}: return False
    return difflib.SequenceMatcher(None, x, y).ratio() >= 0.7 and skel(x) == skel(y) and len(skel(x)) >= 2


def spell(B, O):
    """True when two runs of words differ in spelling or word division only: the same letters once spaces, apostrophes and the
    spellings of the time are set aside (thro, tho, 'tis written out), or word for word two forms of one word (spell1). Numbers
    must agree."""
    b = [ABBR.get(x, x) for x in B]; o = [ABBR.get(x, x) for x in O]
    bj, oj = re.sub(r"[' ]", '', ' '.join(b)), re.sub(r"[' ]", '', ' '.join(o))
    if bj == oj or ortho(bj) == ortho(oj): return True
    if re.sub(r'\D', '', bj) != re.sub(r'\D', '', oj): return False
    if len(b) != len(o): return False
    return all(spell1(x, y) for x, y in zip(b, o))


def groups(ops, gap=2):
    """The differences of an alignment as items: neighbouring differences with at most gap equal words between them are one."""
    out = []
    for op in ops:
        if op[0] == 'equal': continue
        if out and op[1] - out[-1][-1][2] <= gap and op[3] - out[-1][-1][4] <= gap: out[-1].append(op)
        else: out.append([op])
    return [(g[0][1], g[-1][2], g[0][3], g[-1][4], g) for g in out]


def head(s):
    return {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind'], 'pages': []}


def collate(key):
    """The raw differences of the edition's text from the keyed first edition, unit by unit. Returns (K, X, raw, counts)."""
    C = CFG[key]; W = os.path.join(ROOT, C['dir'])
    K = Keyed([os.path.join(W, 'tcp', t + '.xml') for t in C['tcp']], C['vols'])
    MW = [t[0] for t in K.main]
    D = load(os.path.join(W, 'data.json')); MAN = load(os.path.join(ROOT, 'editions', C['ed'], 'edition.json'))
    X = Split(D['sections'], head, MAN['viewer']['pageBreak'], C['old']); X.starts = {}; X.ends = {}; X.titles = D['titles']
    IX = Index(MW); skip = re.compile(C['skip'])
    raw = []; cnt = collections.Counter()
    claim = {}          # index in main -> (unit, part, offset in the part where words dropped after it would stand)
    used_notes = set()
    for u in X.units:
        if skip.match(u['id']): continue
        B = base_tokens(u['text'], u.get('para', [])); bw = [b[0] for b in B]
        r = IX.region(bw, len(MW)) if len(bw) >= 5 else None
        ops = opcodes(bw, MW[r[0]:r[1]]) if r and r[2] >= 2 else []
        eq = sum(i2 - i1 for op, i1, i2, j1, j2 in ops if op == 'equal')
        if not ops or eq < max(5, 0.15 * len(bw)):
            cnt['units not found'] += 1; cnt['words of units not found'] += len(bw)
            raw.append({'unit': u['id'], 'part': 't', 'kind': 'added', 'span': [0, len(u['text'])], 'unitWhole': True})
            for k, n in enumerate(u.get('notes', [])):
                raw.append({'unit': u['id'], 'part': 'n%d' % k, 'kind': 'note added', 'span': [0, len(n['text'])]})
            continue
        lo = r[0]; ops = [(op, i1, i2, j1 + lo, j2 + lo) for op, i1, i2, j1, j2 in ops]
        ja, jb = ops[0][3], ops[-1][4]; X.starts[u['id']] = ja; X.ends[u['id']] = jb
        cnt['units'] += 1; cnt['words'] += len(bw); cnt['equal words'] += eq
        for op, i1, i2, j1, j2 in ops:
            for t in range(j2 - j1):
                if op == 'equal': claim.setdefault(j1 + t, (u['id'], 't', B[i1 + t][2]))
                else: claim.setdefault(j1 + t, (u['id'], 't', B[i2 - 1][2] if i2 > i1 else (B[i1 - 1][2] if i1 else 0)))
        for i1, i2, j1, j2, g in groups(ops):
            raw.append(item(u, 't', B, i1, i2, j1, j2, K.main, g, cnt))
        # the notes: each note of the unit against the notes of the keyed text called inside the stretch the unit stands in
        cand = [k for k, n in enumerate(K.notes) if ja - 3 <= n['pos'] <= jb + 3 and k not in used_notes]
        pairs = []
        NBs = [base_tokens(nt['text']) for nt in u.get('notes', [])]
        for k, NB in enumerate(NBs):
            nw = [b[0] for b in NB]
            for c in cand:
                cw = [t[0] for t in K.notes[c]['toks']]
                r2 = difflib.SequenceMatcher(None, nw, cw, autojunk=False).ratio() if nw and cw else 0
                if r2 >= 0.4: pairs.append((r2, k, c))
        pairs.sort(reverse=True); got = {}; gotc = set()
        for r2, k, c in pairs:
            if k in got or c in gotc: continue
            got[k] = c; gotc.add(c)
        for k, NB in enumerate(NBs):
            nw = [b[0] for b in NB]
            if k not in got:
                cnt['notes not found'] += 1
                raw.append({'unit': u['id'], 'part': 'n%d' % k, 'kind': 'note added', 'span': [0, len(u['notes'][k]['text'])]}); continue
            c = got[k]; used_notes.add(c); seq = K.notes[c]['toks']
            ops2 = difflib.SequenceMatcher(None, nw, [t[0] for t in seq], autojunk=False).get_opcodes()
            cnt['notes'] += 1
            for i1, i2, j1, j2, g in groups(ops2):
                raw.append(item(u, 'n%d' % k, NB, i1, i2, j1, j2, seq, g, cnt))
        for c in cand:
            if c in gotc: continue
            n = K.notes[c]; pos = n['pos']
            at = claim.get(pos - 1)
            if not at or at[0] != u['id']: continue
            used_notes.add(c); cnt['notes dropped'] += 1
            raw.append({'unit': u['id'], 'part': 't', 'kind': 'note dropped', 'pos': at[2], 'tnote': c, 'ttoks': n['toks']})
    # words of the first edition no unit takes: dropped later
    j = 0
    while j < len(MW):
        if j in claim: j += 1; continue
        k = j
        while k < len(MW) and k not in claim: k += 1
        prev = claim.get(j - 1)
        if prev:
            raw.append({'unit': prev[0], 'part': prev[1], 'kind': 'dropped', 'pos': prev[2], 'ttoks': K.main[j:k], 'between': True})
            cnt['words dropped between units'] += k - j
        else: cnt['words not placed'] += k - j
        j = k
    cnt['notes of the first edition not placed'] = len(K.notes) - len(used_notes)
    if C.get('titles'): raw += titles(K, X, skip, cnt)
    return K, X, [r for r in raw if r], cnt


NUM = re.compile(r'^(?:(?:appendix to )?(?:chapter|chap|sect|section|part|book)\.?\s+[ivxlc\d]+[.,]?\s*|appendix\b\.?\s*)+', re.I)


def titles(K, X, skip, cnt):
    """The headings of the first edition against the edition's titles: each title against the headings of the keyed text that stand
    just before the first words of its first unit (the numbers of chapters and sections set aside). A heading of other words is one
    item, not placed, on that unit."""
    out = []; X.uncompared = []
    for key, t in X.titles.items():
        first = next((u for u in X.units if u['id'].startswith(key + '.') and not skip.match(u['id'])), None)
        if not first or first['id'] not in X.starts: cnt['titles not compared'] += 1; X.uncompared.append(key); continue
        st = X.starts[first['id']]; k = X.units.index(first)
        prev = max([X.starts[u['id']] for u in X.units[:k] if u['id'] in X.starts and X.starts[u['id']] < st] or [st - 80])
        near = [h for h in K.heads if max(prev, st - 400) < h['pos'] <= st + 60]
        tt = html.unescape(re.sub(r'<[^>]+>', '', t)); tw = [norm(w) for w in WORD.findall(NUM.sub('', tt))]
        best = None
        for h in near:
            hw = [norm(w) for w in WORD.findall(NUM.sub('', h['text']))]
            r = difflib.SequenceMatcher(None, tw, hw, autojunk=False).ratio() if tw and hw else 0
            if hw == tw or (len(hw) == len(tw) and spell(tw, hw)): r = 2
            if not best or r > best[0]: best = (r, h)
        if not best or best[0] < 0.3: cnt['titles not compared'] += 1; X.uncompared.append(key); continue
        if best[0] == 2: cnt['titles equal'] += 1; continue
        h = best[1]; cnt['titles changed'] += 1
        out.append({'unit': first['id'], 'part': 't', 'kind': 'title', 'title': tt, 'head': h})
    return out


def item(u, part, B, i1, i2, j1, j2, seq, g, cnt):
    """One raw difference: base words B[i1:i2] against the keyed words seq[j1:j2]."""
    tw = [t[0] for t in seq[j1:j2]]
    if WILD in tw: cnt['gap'] += 1; return None
    if all(op[0] == 'replace' and spell([b[0] for b in B[op[1]:op[2]]], [t[0] for t in seq[op[3]:op[4]]]) for op in g):
        cnt['spelling'] += 1; return None
    if i1 == i2:
        pos = B[i1 - 1][2] if i1 else (B[0][1] if B else 0)
        cnt['dropped'] += 1
        return {'unit': u['id'], 'part': part, 'kind': 'dropped', 'pos': pos, 'ttoks': seq[j1:j2], 'before': not i1, 'bi': [i1, i2]}
    span = [B[i1][1], B[i2 - 1][2]]
    if j1 == j2:
        cnt['added'] += 1
        return {'unit': u['id'], 'part': part, 'kind': 'added', 'span': span, 'near': seq[j1 - 1] if j1 else seq[0], 'bi': [i1, i2]}
    cnt['changed'] += 1
    return {'unit': u['id'], 'part': part, 'kind': 'changed', 'span': span, 'ttoks': seq[j1:j2], 'bi': [i1, i2]}


# ---------- the editions between: OCR ----------
def fs(w): return w.replace('s', 'f')   # long s and f are one letter in the OCR


class OCR:
    """The words of a film's OCR, a hyphen at a line end joined: words [(fs-folded norm, volume, leaf, box or None)].
    src: ('djvu', [path]) with word boxes, or ('hocr', [(searchtext.gz, pageindex.gz)]) without."""
    def __init__(self, kind, files):
        self.words = []; self.raw = []   # raw: the word as the OCR has it (long s kept where it reads one)
        for vol, f in enumerate(files):
            if kind == 'djvu': self.djvu(vol, f)
            else: self.hocr(vol, *f)
        self.ix = Index([w[0] for w in self.words])

    def add(self, vol, leaf, t, box=None):
        for m in WORD.finditer(t): self.words.append((fs(norm(m.group())), vol, leaf, box)); self.raw.append(m.group())

    def djvu(self, vol, path):
        x = open(path, encoding='utf-8', errors='replace').read()
        for leaf, o in enumerate(re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)):
            el = [(html.unescape(w), tuple(int(c) for c in b.split(',')[:4]) + (int(cf) if cf else -1,)) for b, cf, w in
                  re.findall(r'<WORD coords="([\d,]+)"(?: x-confidence="(\d+)")?[^>]*>([^<]*)</WORD>', o)]
            i = 0
            while i < len(el):
                t, box = el[i]
                while t.endswith(('-', '¬')) and i + 1 < len(el):
                    i += 1; t = t[:-1] + el[i][0]; box = box[:4] + (min(box[4], el[i][1][4]),)
                self.add(vol, leaf, t, box); i += 1

    def hocr(self, vol, st, pi):
        import gzip
        text = gzip.open(st).read().decode('utf-8'); idx = json.load(gzip.open(pi))
        for leaf, p in enumerate(idx):
            t = re.sub(r'(\w)[-¬]\s+(\w)', r'\1\2', text[p[0]:p[1]])
            self.add(vol, leaf, t)

    def align(self, B):
        """Map base word index -> OCR word index for the words the two share in order, for one part's words B."""
        bw = [fs(b[0]) for b in B]
        r = self.ix.region(bw, len(self.words)) if len(bw) >= 5 else None
        if not r or r[2] < 2: return {}, 0.0
        ow = [w[0] for w in self.words[r[0]:r[1]]]
        m = {}
        for a, b, n in difflib.SequenceMatcher(None, bw, ow, autojunk=False).get_matching_blocks():
            for t in range(n): m[a + t] = r[0] + b + t
        return m, len(m) / max(1, len(bw))

    def reading(self, m, B, i1, i2, reach=3):
        """The OCR's words where the base has B[i1:i2] (empty: the place between B[i1-1] and B[i1]), between the nearest words
        both share (at most reach words out). Returns (ocr words, base words left out, base words right out) or None."""
        for kl in range(1, reach + 1):
            if i1 - kl < 0: kl = None; break
            if i1 - kl in m: break
        else: kl = None
        for kr in range(0, reach):
            if i2 + kr >= len(B): kr = None; break
            if i2 + kr in m: break
        else: kr = None
        if kl is None and i1 == 0: lo = None
        elif kl is None: return None
        else: lo = m[i1 - kl]
        if kr is None and i2 >= len(B): hi = None
        elif kr is None: return None
        else: hi = m[i2 + kr]
        if lo is None and hi is None: return None
        if lo is None: lo = hi - (i2 - i1) - 1
        if hi is None: hi = lo + (i2 - i1) + 1
        if hi <= lo or hi - lo > 3 * (i2 - i1) + 12: return None
        return self.words[lo + 1:hi], (kl or 1) - 1, kr or 0


def lig(w): return re.sub(r'[cf]t', 'd', w)   # the ct and st ligatures read as d


def ocrlike(B, O):
    """True when the OCR's words differ from the base's as the OCR misreads: word for word, close in letters once the ct and st
    ligatures are set aside (difflib ratio 0.6), or one letter apart in short words."""
    if len(B) != len(O): return False
    for x, y in zip(B, O):
        if x == y: continue
        x, y = lig(x), lig(y)
        if x == y: continue
        if difflib.SequenceMatcher(None, x, y).ratio() >= 0.6 and not (x in FUNC and y in FUNC): continue
        if len(x) <= 3 and len(y) <= 3 and len(x) == len(y) and sum(a != b for a, b in zip(x, y)) == 1 and not (x in FUNC and y in FUNC): continue
        return False
    return True


def verdict(O, Bw, Tw):
    """Which of the two texts the OCR words agree with: 'first', 'last', or None (not decided)."""
    o, b, t = ' '.join(w[0] for w in O), ' '.join(fs(x) for x in Bw), ' '.join(fs(x) for x in Tw)
    if o == t and o != b: return 'first'
    if o == b and o != t: return 'last'
    rb = difflib.SequenceMatcher(None, o, b).ratio() if (o or b) else 1.0
    rt = difflib.SequenceMatcher(None, o, t).ratio() if (o or t) else 1.0
    if rt >= 0.75 and rt - rb >= 0.2: return 'first'
    if rb >= 0.75 and rb - rt >= 0.2: return 'last'
    return None


def vocab(key):
    """Words known to be English (or Latin) of the time: the words of every English edition of the collection and of the keyed
    texts of the four books, folded with long s."""
    V = set()
    for e in os.listdir(os.path.join(ROOT, 'editions')):
        p = os.path.join(ROOT, 'editions', e, 'text.json')
        try: m = load(os.path.join(ROOT, 'editions', e, 'edition.json'))
        except Exception: continue
        if m.get('lang') != 'en' or not os.path.exists(p): continue
        for u in load(p)['units']:
            for t in [u['text']] + [n['text'] for n in u.get('notes', [])]:
                for w in WORD.finditer(t): V.add(fs(norm(w.group())))
    for k, C in CFG.items():
        K = Keyed([os.path.join(ROOT, C['dir'], 'tcp', t + '.xml') for t in C['tcp']], C['vols'])
        for t in K.main: V.add(fs(t[0]))
        for n in K.notes:
            for t in n['toks']: V.add(fs(t[0]))
    return V


def third(key, wkind, files):
    """Places where the OCR of the edition between reads real words, different from both the first and the last edition, where
    those two agree."""
    C = CFG[key]; W = os.path.join(ROOT, C['dir'])
    K = Keyed([os.path.join(W, 'tcp', t + '.xml') for t in C['tcp']], C['vols'])
    MW = [t[0] for t in K.main]; IX = Index(MW)
    D = load(os.path.join(W, 'data.json')); MAN = load(os.path.join(ROOT, 'editions', C['ed'], 'edition.json'))
    X = Split(D['sections'], head, MAN['viewer']['pageBreak'], C['old'])
    O = OCR(wkind, files); V = vocab(key); out = []
    skip = re.compile(C['skip'])
    for u in X.units:
        if skip.match(u['id']): continue
        B = base_tokens(u['text'], u.get('para', [])); bw = [b[0] for b in B]
        r = IX.region(bw, len(MW)) if len(bw) >= 5 else None
        if not r or r[2] < 2: continue
        ops = opcodes(bw, MW[r[0]:r[1]])
        same = {}
        for op, i1, i2, j1, j2 in ops:
            if op == 'equal': same.update({i1 + t: j1 + t for t in range(i2 - i1)})
        m, sh = O.align(B)
        if sh < 0.5: continue
        inv = sorted(m)
        for a, b in zip(inv, inv[1:]):
            if b - a > 4 or m[b] - m[a] > 6: continue
            if not all(i in same for i in range(a, b + 1)) or same[b] - same[a] != b - a: continue
            ow = O.words[m[a] + 1:m[b]]; bws = [fs(x[0]) for x in B[a + 1:b]]
            if [w[0] for w in ow] == bws or not ow: continue
            if not all(w[0] in V and len(w[0]) >= 2 for w in ow): continue
            if any(re.search(r'\d', w[0]) for w in ow): continue
            if spell(bws, [w[0] for w in ow]) or ocrlike(bws, [w[0] for w in ow]): continue
            if any(w[3] and 0 < w[3][4] < 60 for w in ow): continue
            out.append({'unit': u['id'], 'span': [B[a][1], B[b][2]], 'base': u['text'][B[a][1]:B[b][2]],
                        'ocr': ' '.join(O.raw[k] for k in range(m[a], m[b] + 1)), 'leaf': ow[0][2], 'vol': ow[0][1],
                        'boxes': [O.words[k][3] for k in range(m[a], m[b] + 1)]})
    return out


# ---------- page links ----------
def djvu_heads(path):
    """leaf -> page number, read from the first or last words of each page of the OCR (the head line or the foot), kept where two
    pages within six leaves have the same leaf less page. archive.org's page_numbers.json is off by two to six leaves on parts of
    some films (1762 vols. I and II, 1751, the Edinburgh 1774 vol. I, the 1758 Essays); the OCR of the page itself is not."""
    s = open(path, encoding='utf-8').read(); h = {}
    for n, o in enumerate(s.split('<OBJECT')[1:]):
        w = re.findall(r'<WORD[^>]*>([^<]*)</WORD>', o)
        for x in w[:8] + w[-3:]:
            x = x.strip('.,;:()[]*')
            if re.fullmatch(r'[0-9]+', x) and 0 < int(x) < 800: h[n] = int(x); break
    return {n: str(p) for n, p in h.items()
            if sum(1 for m in range(n - 6, n + 7) if m != n and m in h and m - h[m] == n - p) >= 2}


def film_heads(film):
    for p in (DL + film + '/' + film + '_djvu.xml', 'work/open_problems/dl_djvu/' + film + '/' + film + '_djvu.xml',
              'work/kames_tracts/ia/' + film + '_djvu.xml', 'work/kames/ia/' + film + '_djvu.xml'):
        if os.path.exists(os.path.join(ROOT, p)): return djvu_heads(os.path.join(ROOT, p))
    return {}


def page_numbers(film):
    for p in (DL + film + '/' + film + '_page_numbers.json','work/kames_tracts/ia/' + film + '_page_numbers.json',
              'work/kames_sketches/ia1774/' + film + '_page_numbers.json'):
        if os.path.exists(os.path.join(ROOT, p)): return {q['leafNum']: q.get('pageNumber') or '' for q in load(os.path.join(ROOT, p))['pages']}
    return {}


class Film:
    """The leaf of a printed page of the keyed text on its ECCO film. First the OCR of the page heads: the leaf whose head reads
    that number, or, between two pages whose heads were read with the same leaf less page, that difference. Else the leaf
    archive.org reads that page number on (page_numbers.json), nearest the image number plus the film's usual offset; else the
    image number plus that offset."""
    def __init__(self, film, K, vol):
        self.film = film; pn = page_numbers(film); self.pn = pn
        self.heads = sorted((int(p), l) for l, p in film_heads(film).items())
        byp = collections.defaultdict(list)
        for l, p in pn.items():
            if p: byp[p].append(l)
        imgs = {(t[2], t[7]) for t in K.main if t[1] == vol} | {(t[2], t[7]) for n in K.notes for t in n['toks'] if t[1] == vol}
        off = collections.Counter(l - img for p, img in imgs for l in byp.get(p, []))
        self.off = off.most_common(1)[0][0] if off else 0; self.byp = byp

    def leaf(self, page, img):
        if self.heads and page and re.fullmatch(r'[0-9]+', page):
            p = int(page); est = img + self.off
            at = [l for q, l in self.heads if q == p and abs(l - est) <= 12]
            if at: return min(at, key=lambda l: abs(l - est))
            lo = [(q, l) for q, l in self.heads if q < p and 0 <= est - l <= 2 * (p - q) + 12]
            hi = [(q, l) for q, l in self.heads if q > p and 0 <= l - est <= 2 * (q - p) + 12]
            if lo and hi:
                (q1, l1), (q2, l2) = max(lo), min(hi)
                if l1 - q1 == l2 - q2: return p + l1 - q1
        c = [l for l in self.byp.get(page, []) if abs(l - img - self.off) <= 6]
        return min(c, key=lambda l: abs(l - img - self.off)) if c else img + self.off

    def url(self, leaf): return 'https://archive.org/details/%s/page/n%d/mode/1up' % (self.film, leaf)


# ---------- the items ----------
def share(O, words):
    """The share of the words found in order in the OCR, in the stretch they stand in."""
    w = [fs(x) for x in words]
    r = O.ix.region(w, len(O.words)) if len(w) >= 5 else None
    if not r or r[2] < 2: return 0.0
    ow = [x[0] for x in O.words[r[0]:r[1]]]
    return sum(b.size for b in difflib.SequenceMatcher(None, w, ow, autojunk=False).get_matching_blocks()) / len(w)


def combine(vs):
    vs = [v for v in vs if v]
    if 'first' in vs and 'last' not in vs: return 'first'
    if 'last' in vs and 'first' not in vs: return 'last'
    return None


class Witness:
    """An edition between (or a copy of the first edition) read by its OCR, with the alignment of each part of the edition."""
    def __init__(self, spec):
        self.spec = spec; self.O = OCR(spec['kind'], [os.path.join(ROOT, f) if isinstance(f, str) else tuple(os.path.join(ROOT, g) for g in f)
                                                      for f in spec['files']])
        self.maps = {}; self.pn = [page_numbers(f) for f in spec['film']]

    def verdict(self, key, B, r):
        """'first': the OCR reads as the first edition; 'last': as the edition's text; None: not decided. With the OCR's words and
        their leaf."""
        if key not in self.maps: self.maps[key] = self.O.align(B)
        m, sh = self.maps[key]
        kind = r['kind']
        if r.get('unitWhole') or kind == 'note added':
            s = share(self.O, [b[0] for b in B]) if sh < 0.5 else sh
            return ('last' if s >= 0.5 else 'first' if s < 0.15 else None), None
        if kind == 'note dropped' or r.get('between'):
            s = share(self.O, [t[0] for t in r['ttoks']])
            return ('first' if s >= 0.5 else None), None
        i1, i2 = r['bi']; got = self.O.reading(m, B, i1, i2)
        if not got: return None, None
        ow, kl, kr = got
        Bw = [b[0] for b in B[i1 - kl:i2 + kr]]
        Tw = [b[0] for b in B[i1 - kl:i1]] + [t[0] for t in r.get('ttoks', [])] + [b[0] for b in B[i2:i2 + kr]]
        leaf = (ow[0][1], ow[0][2]) if ow else None
        if not leaf:
            near = [m[i] for i in (i1 - 1, i2) if i in m]
            if near: leaf = (self.O.words[near[0]][1], self.O.words[near[0]][2])
        return verdict(ow, Bw, Tw), leaf

    def url(self, leaf): return 'https://archive.org/details/%s/page/n%d/mode/1up' % (self.spec['film'][leaf[0]], leaf[1])


KW = {'changed': 'changed', 'added': 'added', 'dropped': 'dropped', 'note added': 'note added', 'note dropped': 'note dropped', 'title': 'title changed'}
LONG = 40   # a dropped passage of more words is listed under its unit, not struck through in the text


def build(key, write=True):
    C = CFG[key]; W = os.path.join(ROOT, C['dir'])
    K, X, raw, cnt = collate(key)
    U = {u['id']: u for u in X.units}; order = {u['id']: i for i, u in enumerate(X.units)}
    pre = re.compile(r'^%s\.' % re.escape(C['prefix']))
    # the editor's items (Harris, Moran): their marks are kept; the earlier runs' marks are set aside
    lay = os.path.join(ROOT, 'editions', C['ed'], 'layers', 'editions.json')
    ed_unit = {it['id']: it['unit'] for it in load(lay)['items'] if not pre.match(it['id'])} if os.path.exists(lay) else {}
    ed_ids = list(ed_unit)
    cover = collections.defaultdict(set)
    for vid, ats in X.var_at.items():
        if pre.match(vid): continue
        assert vid in ed_unit, vid
        for p, a, b in ats: cover[(ed_unit[vid], p)] |= set(range(a, b))
    for vid, ats in X.older.items():
        if pre.match(vid): continue
        for p, q, t in ats: cover[(ed_unit[vid], p)] |= {q}
    films = [Film(f, K, v) for f, v in zip(C['films'], C['vols'])]
    firsts = [Witness(w) for w in C.get('firsts', [])]; mids = [Witness(w) for w in C.get('mids', [])]
    items = []; stat = collections.Counter(); Bc = {}
    TP = {id(t): ['m', i] for i, t in enumerate(K.main)}
    for k, n in enumerate(K.notes): TP.update({id(t): ['n', k, j] for j, t in enumerate(n['toks'])})
    for r in raw:
        u = U[r['unit']]; pk = r['part']
        text = u['text'] if pk == 't' else u['notes'][int(pk[1:])]['text']
        if (r['unit'], pk) not in Bc: Bc[(r['unit'], pk)] = base_tokens(text, u.get('para', []) if pk == 't' else [])
        B = Bc[(r['unit'], pk)]
        cov = cover.get((r['unit'], pk), set())
        span = r.get('span'); pos = r.get('pos')
        hit = (span and cov & set(range(span[0], span[1]))) or (pos is not None and (pos in cov or pos - 1 in cov))
        if hit and C['overlap'] == 'skip': stat['inside an editor\'s item'] += 1; continue
        # the first edition's own print (the keyed text is a reprint): drop the reprint's own readings
        vf = [w.verdict((r['unit'], pk, i), B, r) for i, w in enumerate(firsts)]
        f = combine([v for v, l in vf]) if firsts else 'first'
        if f == 'last': stat['the reprint only'] += 1; continue
        vm = [w.verdict((r['unit'], pk, i), B, r) for i, w in enumerate(mids)]
        m = combine([v for v, l in vm]) if mids else None
        it = describe(C, r, K, films, f, vf, firsts, m, vm, mids)
        it['unit'] = r['unit']; tk = it.pop('_tok', None)
        if tk is not None and id(tk) in TP: it['tcp'] = TP[id(tk)] + [len(r.get('ttoks') or [])]   # the keyed text's place (kames_screens.py)
        if hit: it['placed'] = False; it.pop('at', None); it.pop('otherReadings', None); it.pop('wholeNotes', None); stat['unplaced on an editor\'s item'] += 1
        stat[it['type']] += 1
        items.append(it)
    # ids in text order
    def where(it):
        a = it.get('at') or it.get('otherReadings') or [['t', 0, 0]]
        return (order[it['unit']], a[0][0] != 't', int(a[0][0][1:]) if a[0][0] != 't' else 0, a[0][1])
    items.sort(key=where)
    for k, it in enumerate(items): it['id'] = '%s.%04d' % (C['prefix'], k + 1)
    return K, X, items, cnt, stat, ed_unit




def describe(C, r, K, films, f, vf, firsts, m, vm, mids):
    """The layer item of a raw difference: type, content, the marks, the first edition's words, its page and link."""
    Y, base, kind, pk = C['year'], C['base'], r['kind'], r['part']
    tok = (r.get('ttoks') or [None])[0] or r.get('near')
    if kind == 'note dropped': tok = K.notes[r['tnote']]['toks'][0] if K.notes[r['tnote']]['toks'] else None
    if kind == 'title': h = r['head']; tok = (None, h['vol'], h['page'], False, 0, 0, 0, h['img'])
    src = ''; it = {'placed': True, '_tok': tok}
    if tok:
        vi = C['vols'].index(tok[1]); fl = films[vi]
        where = ('vol. %s, ' % tok[1] if tok[1] else '') + ('p. %s' % tok[2] if tok[2] else 'an unnumbered page')
        src = ('the Dublin reprint, ' if C.get('firsts') else '') + where
        it['otherPages'] = ('Dublin reprint, ' if C.get('firsts') else Y + ', ') + where
        it['otherLink'] = fl.url(fl.leaf(tok[2], tok[7]))
    for (v, leaf), w in zip(vf, firsts):   # the Edinburgh page, where the OCR places the words
        if leaf: it['otherLink'] = w.url(leaf); break
    other = K.surface(r['ttoks']) if r.get('ttoks') else ''
    if kind == 'changed':
        it['at'] = [[pk, r['span'][0], r['span'][1]]]; it['otherPassage'] = other
        content = '%s: other words (keyed text, %s).' % (Y, src)
    elif kind == 'added':
        it['at'] = [[pk, r['span'][0], r['span'][1]]]
        content = ('Not found in %s: no passage of the keyed text has 15 per cent of its words in order.' % Y) if r.get('unitWhole') else 'Not in %s (keyed text, %s).' % (Y, src)
    elif kind == 'note added':
        it['at'] = [[pk, r['span'][0], r['span'][1]]]; it['wholeNotes'] = [int(pk[1:])]
        content = 'This note is not in %s.' % Y
    elif kind == 'dropped' and len(r['ttoks']) > LONG:
        it['placed'] = False; it['otherPassage'] = other
        content = '%s has here a passage of %d words that %s drops (keyed text, %s).' % (Y, len(r['ttoks']), base, src)
    elif kind == 'dropped':
        it['otherPassage'] = other
        it['otherReadings'] = [[pk, r['pos'], (other + ' ') if r.get('before') else (' ' + other)]]
        content = '%s has these words here (keyed text, %s).' % (Y, src)
    elif kind == 'title':
        it['placed'] = False; it['otherPassage'] = r['head']['text']
        content = '%s heads this division otherwise: %s (keyed text, %s).' % (Y, r['head']['text'], src)
    else:   # a note of the first edition the later text drops
        n = K.notes[r['tnote']]; other = K.surface(n['toks']); it['otherPassage'] = other
        if len(n['toks']) > LONG: it['placed'] = False
        else: it['otherReadings'] = [['t', r['pos'], ' (note %s %s)' % (n['mark'], other)]]
        content = '%s has a note here, %s (keyed text, %s).' % (Y, n['mark'], src)
    if firsts:
        cps = [w.spec['copy'] for (v, l), w in zip(vf, firsts) if v == 'first']
        content += (' The Edinburgh print of %s reads so (OCR of %s).' % (Y, ' and '.join(cps)) if f == 'first' else
                    ' The Edinburgh print of %s was not read here: these are the words of the Dublin reprint.' % Y)
    t = KW[kind]
    if mids:
        M = mids[0].spec['year']; cp = mids[0].spec['copy']
        if m == 'last': t += ' in ' + M; content += ' %s reads as %s (OCR of %s).' % (M, base, cp)
        elif m == 'first': t += (' in ' + base) if C.get('three') else (' after ' + M); content += ' %s reads as %s (OCR of %s).' % (M, Y, cp)
        else: t += ' after ' + Y; content += ' The OCR of %s (%s) does not decide.' % (M, cp)
    else: t += ' after ' + Y
    it['type'] = t; it['content'] = content
    return it


# ---------- the marks in data.json, composed as the viewer composes a unit (viewer/compose.js) ----------
def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;').replace("'", '&#x27;')


def render(part, vars_, breaks):
    t = part['text']; n = len(t); ital = [0] * n; addv = [''] * n; ref = [''] * n
    for a, b in part.get('i', []):
        for q in range(a, min(b, n)): ital[q] = 1
    for a, b, x in part.get('xr', []):
        for q in range(a, min(b, n)): ref[q] = x
    for a, b, v in vars_:
        for q in range(a, min(b, n)): addv[q] = v
    out = []; i = 0
    while i < n:
        if i in breaks: out.append(breaks[i])
        j = i + 1
        while j < n and j not in breaks and (addv[j], ref[j], ital[j]) == (addv[i], ref[i], ital[i]): j += 1
        h = esc(t[i:j])
        if ital[i]: h = '<i>' + h + '</i>'
        if ref[i]: h = '<a class="xr" href="#%s">%s</a>' % (ref[i], h)
        if addv[i]: h = '<span class="v73" data-v="%s">%s</span>' % (addv[i], h)
        out.append(h); i = j
    if n in breaks: out.append(breaks[n])
    return ''.join(out)


def compose(u, vars_, old, page_break):
    """vars_: part -> [[a, b, id]]; old: part -> pos -> [(id, text)] in the layer's order."""
    tb = {}
    def add(pos, h): tb[pos] = tb.get(pos, '') + h
    for q in u.get('para', []):
        if 0 < q < len(u['text']): add(q, '<span class="para"></span>')
    pbat = {at: page_break.replace('{vol}', vol).replace('{scan}', str(scan)).replace('{printed}', esc(pr)) for at, vol, scan, pr in u.get('pb', [])}
    title = CUR_OLD[0]
    for q in sorted(set(old.get('t', {})) | set(pbat)):
        for vid, txt in old.get('t', {}).get(q, []): add(q, '<span class="d58" data-v="%s" title="%s">%s</span>' % (vid, esc(title), esc(txt)))
        if q in pbat: add(q, pbat[q])
    h = render(u, vars_.get('t', []), tb)
    notes = []
    for ni, nt in enumerate(u.get('notes', [])):
        nb = {}
        for q, xs in old.get('n%d' % ni, {}).items():
            nb[q] = ''.join('<span class="d58" data-v="%s" title="%s">%s</span>' % (vid, esc(title), esc(txt)) for vid, txt in xs)
        notes.append(render(nt, vars_.get('n%d' % ni, []), nb))
    return h, notes


CUR_OLD = ['']


def write(key):
    C = CFG[key]; W = os.path.join(ROOT, C['dir'])
    K, X, items, cnt, stat, ed_unit = build(key)
    ed_ids = list(ed_unit); ed_unit_ok = lambda X, u, vid: ed_unit[vid] == u['id']
    path = os.path.join(W, 'data.json'); D = load(path)
    PB = load(os.path.join(ROOT, 'editions', C['ed'], 'edition.json'))['viewer']['pageBreak']
    CUR_OLD[0] = C['old']; pre = re.compile(r'^%s\.' % re.escape(C['prefix']))
    byu = collections.defaultdict(list)
    for it in items: byu[it['unit']].append(it)
    edpos = {vid: k for k, vid in enumerate(ed_ids)}
    fresh = not any(pre.match(v) for v in list(X.var_at) + list(X.older))
    for s, u in zip(D['sections'], X.units):
        vars_ = collections.defaultdict(list); old = collections.defaultdict(lambda: collections.defaultdict(list)); whole = set()
        for vid in sorted([v for v in X.var_at if not pre.match(v)], key=lambda v: edpos[v]):
            for p, a, b in X.var_at[vid]:
                if ed_unit_ok(X, u, vid): vars_[p].append([a, b, vid])
        for vid in sorted([v for v in X.older if not pre.match(v)], key=lambda v: edpos[v]):
            for p, q, txt in X.older[vid]:
                if ed_unit_ok(X, u, vid): old[p][q].append((vid, txt))
        for vid in ed_ids:
            if ed_unit_ok(X, u, vid): whole |= set(X.whole.get(vid, []))
        if fresh:   # the editor's marks alone give the html as it stands
            h0, n0 = compose(u, vars_, old, PB)
            assert h0 == s['html'] and n0 == [n['html'] for n in s['notes']], u['id']
        for it in byu.get(u['id'], []):
            for p, a, b in it.get('at', []): vars_[p].append([a, b, it['id']])
            for p, q, txt in it.get('otherReadings', []): old[p][q].append((it['id'], txt))
            whole |= set(it.get('wholeNotes', []))
        h, notes = compose(u, vars_, old, PB)
        s['html'] = h
        for i, nt in enumerate(s['notes']):
            nt['html'] = notes[i]; nt.pop('added', None)
            if i in whole: nt['added'] = True
    dump(D, path)
    # the marks read back as they were placed
    Y = Split(D['sections'], head, PB, C['old'])
    assert [u['text'] for u in Y.units] == [u['text'] for u in X.units]
    for it in items:
        assert Y.var_at.get(it['id'], []) == it.get('at', []), (it['id'], Y.var_at.get(it['id']), it.get('at'))
        assert Y.older.get(it['id'], []) == it.get('otherReadings', []), it['id']
        assert Y.whole.get(it['id'], []) == it.get('wholeNotes', []), it['id']
    dump({'description': 'Readings of the first edition (%s) from the keyed text, for the variants layer of %s: '
                         'tools/transcription/kames_collate.py %s.' % (C['year'], C['ed'], key),
          'counts': dict(cnt), 'kept': dict(stat), 'items': items}, os.path.join(W, 'collation.json'))
    print(key, 'items', len(items), dict(stat)); print('  ', dict(cnt))




def jones():
    """A check of the Criticism collation against Jones's notes on the first edition (Liberty Fund XML): for each note that names
    the first edition, the unit it stands in and the collation items there and in the units after it. Jones's words are not taken
    into the layer (his notes stay out of the layers); the readings he reports are the keyed text's."""
    C = load(os.path.join(ROOT, 'work/kames_criticism/collation.json'))['items']
    U = load(os.path.join(ROOT, 'editions/kames-criticism-1785/text.json'))['units']
    flat = lambda s: re.sub(r'[^a-z]', '', s.lower())
    texts = [(u['id'], flat(u['text'])) for u in U]; order = [u['id'] for u in U]
    out = []
    for f in ('Home_1252-01.xml', 'Home_1252-02.xml'):
        x = open(os.path.join(ROOT, 'work/kames_criticism/oll', f), encoding='utf-8').read()
        for m in re.finditer(r'<note[^>]*>(.*?)</note>', x, re.S):
            note = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', m.group(1)))).strip()
            if 'first edition' not in note.lower(): continue
            before = flat(html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<note[^>]*>.*?</note>', '', x[max(0, m.start() - 3000):m.start()], flags=re.S))))[-60:]
            after = flat(html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<note[^>]*>.*?</note>', '', x[m.end():m.end() + 3000], flags=re.S))))
            where = [uid for uid, t in texts if before[-40:] in t] or [uid for uid, t in texts if after[:40] in t]
            if not where:   # a note on a heading: the unit after it
                where = [uid for uid, t in texts if re.sub(r'^[a-z]{0,80}?(?=' + after[60:80] + ')', '', after[:120])[:30] in t][:1]
            uid = where[0] if where else None
            near = []
            if uid:
                k = order.index(uid)
                near = [(it['id'], it['unit'], it['type']) for it in C if it['unit'] in order[k:k + 3]]
            out.append((f[-6:-4], note[:110], uid, len(near), near[:4]))
    for o in out: print(o)
    return out


if __name__ == '__main__':
    if sys.argv[1:] == ['--jones']: jones()
    else:
        for key in sys.argv[1:]: write(key)


# ---------- compounds the edition's print divides at a line end ----------
def line_ends(path):
    """The words the print divides at a line end, from a djvu OCR: [(leaf, first part, second part)], letters only, f-folded."""
    x = open(path, encoding='utf-8', errors='replace').read(); out = []
    for leaf, o in enumerate(re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)):
        lines = [[html.unescape(w) for w in re.findall(r'<WORD[^>]*>([^<]*)</WORD>', l)] for l in re.findall(r'<LINE[^>]*>(.*?)</LINE>', o, re.S)]
        for a, b in zip(lines, lines[1:]):
            if a and b and re.search(r'[A-Za-zſ][-¬]$', a[-1]):
                x1 = fs(re.sub(r'[^a-z]', '', norm(a[-1].split('-')[-2] if a[-1].count('-') > 1 else a[-1][:-1])))
                x2 = fs(re.sub(r'[^a-z]', '', norm(b[0])))
                if x1 and x2: out.append((leaf, x1, x2))
    return out


def compounds(key, djvu):
    """Each compound of the edition (two words, hyphened or joined) that the print divides at a line end (djvu: {vol: path of the
    OCR of the edition's own film}), with the form the keyed first edition prints in mid-line in the unit's stretch."""
    C = CFG[key]; K, X, raw, cnt = collate(key)
    vocab_ = vocab(key)
    ends = collections.defaultdict(list)
    for vol, path in djvu.items():
        for leaf, a, b in line_ends(os.path.join(ROOT, path)): ends[(vol, leaf)].append((a, b))
    out = []; PG = {s['id']: s['pages'] for s in load(os.path.join(ROOT, C['dir'], 'data.json'))['sections']}
    for u in X.units:
        if u['id'] not in X.starts: continue
        leaves = {(p.get('vol'), p.get('leaf') + d) for p in PG.get(u['id'], []) if p.get('leaf') is not None for d in (-1, 0, 1)}
        cands = {ab for lv in leaves for ab in ends.get(lv, [])}
        if not cands: continue
        ja, jb = X.starts[u['id']], X.ends[u['id']]
        pieces = {}
        for t in K.main[max(0, ja - 20):jb + 20]:
            pc = K.pieces[t[4]]
            pieces.setdefault(t[4], (pc, t[3]))
        for part, text in [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]:
            for m in re.finditer(r"[A-Za-z]+(?:-[A-Za-z]+)*", text):
                w = m.group(); f = fs(norm(w.replace('-', '')))
                hit = [(a, b) for a, b in cands if a + b == f]
                if not hit: continue
                a, b = hit[0]
                if '-' not in w and not (a in vocab_ and b in vocab_ and len(a) > 2 and len(b) > 2): continue   # a simple word broken
                forms = []
                for pc, eol in pieces.values():
                    for pw in re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", pc):
                        if fs(norm(pw.replace('-', ''))) == f: forms.append('line end' if eol and '-' not in pw else pw)
                out.append({'unit': u['id'], 'part': part, 'at': m.start(), 'word': w, 'first': sorted(set(forms))})
    return out
