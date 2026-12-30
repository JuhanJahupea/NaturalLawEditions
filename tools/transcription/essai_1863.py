# essai_1863.py: the reprint of Vattel's Essai sur le fondement du droit naturel and of the Dissertation (Le loisir philosophique,
# Dresde 1747, the base of vattel-essai-1747) in Pradier-Fodéré's edition of Le droit des gens (Paris: Guillaumin, 1863), t. I,
# pp. 1-46: the changes between the two, as the edition's layer changes-1863 (job 24 of docs/handoff-open-problems/CHANGES_LAYERS.md).
# Liberty Fund's English (Hochstrasser, 2008) translates the 1863 text. 1863 does not print a text Vattel revised: its avant-propos
# says the text follows the editions of Hoffmanns (1835, 1838) and d'Hauterive (1838), "précédée d'un Essai de l'auteur sur le
# droit naturel" (pp. xiv, xviii); Vattel died in 1767.
# Witness of 1863: three Google scans of t. I on archive.org, three djvu OCRs of one setting:
#   F ledroitdesgenso01fodgoog (University of California), H bub_gb_hz4YI9IV6_QC, C bub_gb_2iie98wAuX0C (Complutense)
# The method is that of tools/transcription/vat_1758.py (Vattel 1758 against 1773); its rules are copied here, not imported.
#   streams: parse the OCRs of pp. 1-46 (main text and notes apart) -> work/essai1863/streams/<siglum>.pkl
#   collate: each part of each unit E.* and Diss.* against the three OCRs -> work/essai1863/places.json
#   judge:   the vote at each place -> work/essai1863/votes.json
#   batches: crops of the places to read, reader batches and the jobs file
# Usage: python3 -I tools/transcription/essai_1863.py streams|collate|judge|batches
import collections, difflib, html, json, os, pickle, re, statistics, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
import mil_collate as mc

ED = 'vattel-essai-1747'
W63 = os.path.join(WORK, 'essai1863')
SCANS = {'F': 'ledroitdesgenso01fodgoog', 'H': 'bub_gb_hz4YI9IV6_QC', 'C': 'bub_gb_2iie98wAuX0C'}
ORDER = 'FHC'
TOKRE = re.compile(r"[^\W_]+|&")
FIRST_PAGE = 1; LAST_PAGE = 46   # the half-title of the Essai to the last page of the Dissertation
OPENINGS = {3, 35}               # the first text page of the Essai and of the Dissertation: their first line is the title
NOTE_PAGES = {46}                # p. 46 holds the end of Pradier-Fodéré's note to Diss. § 20 only
# printed pages that page_numbers.json gives wrong: C has no image of the blank pp. 2 and 34
PAGEFIX = {'C': {37: '', 38: '1', 70: '35'}}


def fold(s):
    """The form in which words are compared: accents dropped, lower case, the ligatures as ae and oe; & is et. Unlike
    mil_collate.fold, s stays s: neither text has a long s (the 1747 reading text resolves it)."""
    if s == '&': return 'et'
    s = unicodedata.normalize('NFD', s)
    return ''.join(c for c in s if not unicodedata.combining(c)).lower().replace('æ', 'ae').replace('œ', 'oe')


ROMAN = re.compile(r'^[ivxlc]+$')


def roman(s):
    """The value of a roman numeral (folded: i v x l c), or None."""
    if not ROMAN.match(s): return None
    v = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100}; n = 0
    for k, ch in enumerate(s):
        x = v[ch]; n += -x if k + 1 < len(s) and v[s[k + 1]] > x else x
    return n


def key(w):
    """The form in which words are aligned: the folded word with the spellings 1863 modernizes made one (oi and ai, a final x
    and s, doubled letters, y and i, -mens and -ments, sç and s, tems and temps). Both sides take the same key."""
    w = w.replace('oi', 'ai').replace('y', 'i').replace('sc', 's').replace('mps', 'ms')
    w = re.sub(r'(.)\1', r'\1', w)
    w = re.sub(r'[xz]$', 's', w); w = re.sub(r'nts$', 'ns', w)
    return w


CALL = re.compile(r'\(\s*(?:[a-z]|\d|\*+)\s*\)')


def toks(text):
    """[(folded token, start, end)]: words and figures of a 1747 part; & is et. The note calls, (a), (1) or (*), are left out."""
    calls = [m.span() for m in CALL.finditer(text)]
    return [(fold(m.group()), m.start(), m.end()) for m in TOKRE.finditer(text) if not any(a <= m.start() < b for a, b in calls)]


FOOT = re.compile(r'Digi[a-z]*ed|VjOOQ|Google|Go\s*ogle', re.I)
# a guillemet at the start of a line of a quotation, as the OCR reads it: », )», ]», I», x>, r>, )i>, D, n, 9
QUOTE = re.compile(r'^(?:[\)\]\(1Il|ïiTtxyr]?[»>]|\)i>|[»«<]+|D|n|9|[a-zA-Z]?[»>]|«|<x)$')


class Stream(mc.Witness):
    """The djvu OCR of one scan of 1863, pp. 1-46, as two streams: the main text (running head and the Google line left out, the
    guillemets at the start of the lines of a quotation left out) and the notes (the lines below a gap at the foot of a page,
    set closer or in a smaller type). toks: (folded token, leaf, line, word[, leaf2, line2, word2]) as in mil_collate.Witness;
    words and ix hold the keys of the tokens (key()), for the alignment."""

    def __init__(self, siglum):
        self.siglum = siglum; self.item = SCANS[siglum]
        self.imgdir = os.path.join(W63, 'img'); self.prefix = siglum
        d = os.path.join(W63, 'dl_' + self.item)
        x = open(os.path.join(d, self.item + '_djvu.xml'), encoding='utf-8', errors='replace').read()
        pn = json.load(open(os.path.join(d, self.item + '_page_numbers.json'), encoding='utf-8'))
        self.printed = {p['leafNum']: p['pageNumber'] for p in pn['pages'] if p.get('pageNumber')}
        self.printed.update(PAGEFIX.get(siglum, {}))
        self.leaves = []
        for obj in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
            wd = int(re.search(r'width="(\d+)"', obj).group(1)); ht = int(re.search(r'height="(\d+)"', obj).group(1))
            lines = []
            for l in re.findall(r'<LINE[^>]*>(.*?)</LINE>', obj, re.S):
                ws = []
                for c, t in re.findall(r'<WORD coords="([^"]*)"[^>]*>([^<]*)</WORD>', l):
                    a = list(map(int, c.split(',')[:4]))
                    ws.append((html.unescape(t), (a[0], min(a[1], a[3]), a[2], max(a[1], a[3]))))
                if ws: lines.append(ws)
            self.leaves.append((wd, ht, lines))
        pages = {lf: int(p) for lf, p in self.printed.items() if p.isdigit()}
        self.range = sorted(lf for lf, p in pages.items() if FIRST_PAGE <= p <= LAST_PAGE)
        assert self.range == list(range(self.range[0], self.range[-1] + 1)), (siglum, self.range)
        assert {pages[lf] for lf in self.range} | {2, 34} == set(range(FIRST_PAGE, LAST_PAGE + 1)), siglum
        self.split()
        self.head_disagree = []   # running heads whose figure is not the printed page (an OCR misreading, 10 for 16)
        for lf, t in self.head.items():
            ns = re.findall(r'\b(\d{1,2})\b', t)
            if len(ns) == 1 and ns[0] != self.page_of(lf): self.head_disagree.append((lf, self.page_of(lf), t))
        assert len(self.head_disagree) <= 4, (siglum, self.head_disagree)

    def page_of(self, lf): return self.printed.get(lf, '')

    def page_numbers(self): return {lf: int(p) for lf, p in self.printed.items() if p.isdigit()}

    def split(self):
        self.head = {}; self.kind = {}
        for lf in self.range:
            wd, ht, lines = self.leaves[lf]
            k = ['body'] * len(lines)
            for li, l in enumerate(lines):
                if FOOT.search(' '.join(w for w, _ in l)) or l[0][1][1] > 0.94 * ht: k[li] = 'foot'
            bl = [li for li in range(len(lines)) if k[li] == 'body']
            if not bl: self.kind[lf] = k; continue
            # running head: the first line, short, with figures or capitals (not on the first page of a piece)
            t = ' '.join(w for w, _ in lines[bl[0]]); letters = [c for c in t if c.isalpha()]
            up = sum(c.isupper() for c in letters) / max(1, len(letters))
            if int(self.page_of(lf)) not in OPENINGS and len(lines[bl[0]]) <= 8 and (re.search(r'\d', t) or up > 0.6):
                k[bl[0]] = 'head'; self.head[lf] = t; y0 = lines[bl[0]][0][1][1]; bl = bl[1:]
                lh = statistics.median([b[3] - b[1] for _, b in lines[bl[0]]]) if bl else 0
                # the OCR at times reads the head as two lines (DU DROIT NATUREL. and 9): a line beside it is head too
                while bl and abs(lines[bl[0]][0][1][1] - y0) < 0.5 * lh and len(lines[bl[0]]) <= 6:
                    k[bl[0]] = 'head'; self.head[lf] += ' ' + ' '.join(w for w, _ in lines[bl[0]]); bl = bl[1:]
            # notes: the lines below the widest gap of the lower part of the page, set closer or smaller than the text, or
            # opening with a note mark
            if int(self.page_of(lf)) in NOTE_PAGES:
                for li in bl: k[li] = 'note'
                bl = []
            if len(bl) >= 3 and int(self.page_of(lf)) not in OPENINGS:   # the first pages of the pieces have no notes
                top = [lines[li][0][1][1] for li in bl]; hs = [statistics.median([b[3] - b[1] for _, b in lines[li]]) for li in bl]
                gaps = [top[i + 1] - top[i] for i in range(len(bl) - 1)]
                # the spacing and the height of the text lines: those above the gap (the whole page where few are above)
                above = lambda c: (statistics.median(gaps[:c - 1]), statistics.median(hs[:c])) if c >= 4 else (statistics.median(gaps), statistics.median(hs))
                cands = [i + 1 for i, g in enumerate(gaps) if g > 1.2 * above(i + 1)[0] and top[i + 1] > ht * 0.25]
                for c in cands[::-1]:
                    sp, bh = above(c); rest = bl[c:]
                    rsp = statistics.median([top[i + 1] - top[i] for i in range(c, len(bl) - 1)]) if len(rest) > 1 else None
                    rh = statistics.median(hs[c:])
                    first = lines[rest[0]][0][0]
                    mark = bool(re.match(r'^[*\'^>»«%\d]|^[a-z]$', first))
                    if (rsp is not None and rsp < 0.9 * sp) or rh < 0.88 * bh or (len(rest) <= 3 and mark and gaps[c - 1] > 1.45 * sp):
                        for li in rest: k[li] = 'note'
                        break
            self.kind[lf] = k
        self.build()

    def build(self):
        self.streams = {}
        for part in ('body', 'note'):
            T = []
            for lf in self.range:
                lines = self.leaves[lf][2]
                for li, l in enumerate(lines):
                    if self.kind[lf][li] != part: continue
                    for wi, (w, _) in enumerate(l):
                        if wi == 0 and QUOTE.match(w.strip()): continue
                        for m in TOKRE.finditer(w): T.append((fold(m.group()), lf, li, wi))
            # words divided at a line end: joined (the 1747 reading text joins them)
            out = []; i = 0
            while i < len(T):
                t = T[i]; line = self.leaves[t[1]][2][t[2]]; w = line[t[3]][0]
                endw = all(not re.search(r'[^\W\d_]', line[k][0]) for k in range(t[3] + 1, len(line)))
                nxt = T[i + 1] if i + 1 < len(T) else None
                if nxt and endw and re.search(r'[-¬]\W*$', w) and (nxt[1], nxt[2]) != (t[1], t[2]) \
                        and re.match(r'[a-zà-ÿ]', self.leaves[nxt[1]][2][nxt[2]][nxt[3]][0]):
                    out.append((t[0] + nxt[0], t[1], t[2], t[3], nxt[1], nxt[2], nxt[3])); i += 2; continue
                out.append(t); i += 1
            self.streams[part] = out
        self.use('body')

    def use(self, part):
        if not hasattr(self, '_ix'): self._ix = {}
        if part not in self._ix:
            words = [key(t[0]) for t in self.streams[part]]; ix = collections.defaultdict(list)
            for i in range(len(words) - 4): ix[tuple(words[i:i + 5])].append(i)
            self._ix[part] = (words, ix)
        self.toks = self.streams[part]; self.words, self.ix = self._ix[part]
        self.folded = [t[0] for t in self.toks]


def stream(sg):
    """The parsed stream of a scan, cached in work/essai1863/streams/."""
    fn = os.path.join(W63, 'streams', sg + '.pkl')
    src = os.path.join(W63, 'dl_' + SCANS[sg], SCANS[sg] + '_djvu.xml')
    if os.path.exists(fn) and os.path.getmtime(fn) > max(os.path.getmtime(src), os.path.getmtime(__file__)):
        S = Stream.__new__(Stream); S.__dict__.update(pickle.load(open(fn, 'rb'))); S.use('body'); return S
    S = Stream(sg); os.makedirs(os.path.dirname(fn), exist_ok=True)
    d = {k: v for k, v in S.__dict__.items() if k not in ('_ix', 'toks', 'words', 'ix', 'folded')}
    pickle.dump(d, open(fn, 'wb'))
    return S


def cmd_streams():
    for sg in ORDER:
        S = stream(sg)
        n = collections.Counter(k for lf in S.range for k in S.kind[lf])
        print(sg, S.item, 'leaves', S.range[0], '-', S.range[-1], dict(n), 'body toks', len(S.streams['body']), 'note toks', len(S.streams['note']),
              'heads not the page', S.head_disagree)
        for lf in S.range:
            nl = [li for li, k in enumerate(S.kind[lf]) if k == 'note']
            if nl: print('   p.%s notes:' % S.page_of(lf), ' | '.join(' '.join(w for w, _ in S.leaves[lf][2][li])[:60] for li in nl))


# ---------- the vocabulary ----------
_V = {}
def vocab():
    """Folded words of the French texts of the collection (the French editions' text.json, the vision transcriptions of Barbeyrac's
    Grotius and Pufendorf), and of the three OCRs of the whole volume of 1863: a word of 1863 that the three OCRs read twice or more
    each is a word (modern spellings, était, lois)."""
    if 'V' in _V: return _V['V']
    import glob
    C = collections.Counter()
    for f in sorted(glob.glob(os.path.join(ROOT, 'editions', '*', 'edition.json'))):
        e = json.load(open(f, encoding='utf-8'))
        if e.get('lang') != 'fr' or e['id'] == ED: continue
        for u in json.load(open(os.path.join(os.path.dirname(f), 'text.json'), encoding='utf-8'))['units']:
            for t in [u.get('text', '')] + [n.get('text', '') for n in u.get('notes', [])]: C.update(fold(m.group()) for m in TOKRE.finditer(t))
    for d in ('grotius-barbeyrac-1724', 'pufendorf-barbeyrac-1734'):
        for f in sorted(glob.glob(os.path.join(ROOT, 'texts', d, '*.json'))):
            C.update(fold(m.group()) for m in re.finditer(r'[^\W\d_]+', open(f, encoding='utf-8').read()))
    vols = []
    for sg in ORDER:
        t = open(os.path.join(W63, 'dl_' + SCANS[sg], SCANS[sg] + '_djvu.txt'), encoding='utf-8', errors='replace').read()
        vols.append(collections.Counter(fold(m.group()) for m in re.finditer(r'[^\W\d_]+', t)))
    for w in set(vols[0]) & set(vols[1]) & set(vols[2]):
        if min(v[w] for v in vols) >= 2: C[w] += min(v[w] for v in vols)
    _V['V'] = C
    return C


# ---------- the kind of a difference (the rules of vat_1758.py, with the modern spellings of 1863) ----------
def spelling_fr(a, b):
    """a and b (folded words or joined words) differ only by period spellings of French: a consonant doubled or single, y and
    i, oi and ai, ez and es, x and s at the end of a word, sç and s, temps and tems, -mens and -ments, an e or u or h more or less
    (encor, avanture), ck and c."""
    if a == b: return True
    if {a, b} in ({'liv', 'livre'}, {'chap', 'chapitre'}, {'ch', 'chap'}, {'tom', 'tome'}, {'pag', 'page'}, {'p', 'pag'}, {'n', 'num'},
                  {'differend', 'different'}, {'neuchatel', 'neufchatel'}, {'penchant', 'panchant'}, {'leibnitz', 'leibniz'}): return True
    for x, y in (('cense', 'sense'), ('mocq', 'moq'), ('oe', 'ae')):
        a, b = a.replace(x, y), b.replace(x, y)
    if a == b: return True
    for x, y in (('garent', 'garant'), ('nds', 'ns'), ('mn', 'nn'), ('ck', 'c'), ('ct', 't'), ('y', 'i'), ('ei', 'ai'), ('ai', 'oi'), ('ez', 'es'),
                 ('z', 's'), ('x', 's'), ('sc', 's'), ('mp', 'm'), ('nt', 'n'),
                 ('ff', 'f'), ('ss', 's'), ('ll', 'l'), ('tt', 't'), ('pp', 'p'), ('rr', 'r'), ('mm', 'm'), ('nn', 'n'), ('cc', 'c'), ('dd', 'd'), ('gg', 'g'),
                 ('bb', 'b'), ('ph', 'f'), ('th', 't')):
        a, b = a.replace(x, y), b.replace(x, y)
    if a == b: return True
    for tag, i1, i2, j1, j2 in mc.ops_of(a, b):
        x, y = a[i1:i2], b[j1:j2]
        if tag in ('insert', 'delete') and (x + y) in ('e', 'u', 'h'): continue
        return False
    return True


FR_SMALL = {fold(w) for w in 'a à au aux ce ces de des du en et il ils je la le les leur lui ma me mes ne ni nous on ou où par pas qu que qui sa se ses si son sur ta te tu un une vos y'.split()}
ELIDED = {fold(w) for w in 'l d s n j c m t qu lorsqu puisqu quoiqu jusqu presqu'.split()}


def figure(a, b):
    """A figure of 1747 against a word of 1863: 'same' where 1863 has it in roman figures (§ 18 and § XVIII), 'figure' where it
    has other figures, 'digit' where the OCR's word is no clean figure (an OCR confusion)."""
    if a.isdigit() and b.isdigit(): return 'same' if a == b else 'figure'
    x, y = (a, b) if a.isdigit() else (b, a)
    r = roman(y)
    if r is None: return 'digit'
    return 'same' if r == int(x) else 'figure'


def kind1(a, b, V):
    """One word of 1747 (a) and of an OCR of 1863 (b), folded: 'same', a kind of OCR confusion, 'spelling', or 'read' (a real
    difference)."""
    if a == b: return 'same'
    if a.isdigit() or b.isdigit(): return figure(a, b)
    if re.search(r'\d', a + b): return 'digit'
    if spelling_fr(a, b): return 'spelling'
    if len(b) == 1 or len(a) == 1: return 'letters' if V.get(b, 0) == 0 or b not in FR_SMALL or a not in FR_SMALL else 'read'
    if V.get(b, 0) < 2 or b in NOT_WORDS: return 'no word'
    if (mc.ocr_letters(a, b) or mc.longs(b, a)) and V.get(b, 0) * 100 < max(1, V.get(a, 0)): return 'ocr letters'
    return 'read'


NOT_WORDS = {'mome'}   # même as the OCR reads it (môme): 1863 does not print the word


def is_word(w, V):
    """A word of the French texts or of the 1863 volume (three times or more), with a vowel, or a figure."""
    return w.isdigit() or (w not in NOT_WORDS and re.search(r'[aeiouy]', w) is not None and (len(w) >= 2 or w in ('a', 'y')) and V.get(w, 0) >= 3)


# ---------- streams and collation ----------
def units():
    return [u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units'] if u['div'] in ('E', 'Diss')]


def parts(u):
    yield 't', u['text']
    for k, n in enumerate(u.get('notes', [])): yield 'n%d' % k, n['text']


def part_text(u, p): return u['text'] if p == 't' else u['notes'][int(p[1:])]['text']


def part_tokens(u, p):
    """The compared tokens of a part: the paragraph number at the start of a section is left out (1747 prints 1., 1863 I.)."""
    T = toks(part_text(u, p))
    if p == 't' and u['kind'] == 'section' and T and T[0][0] == str(u['n']): T = T[1:]
    return T


def regions(n, als):
    """The stretches of the 1747 tokens (0..n) where some OCR differs: [(a, b)], an insertion is (i, i)."""
    sp = sorted({(i1, i2) for al in als if al for _, i1, i2, _, _ in al[1]})
    out = []
    for a, b in sp:
        if out and a <= out[-1][1]: out[-1] = (out[-1][0], max(out[-1][1], b))
        else: out.append((a, b))
    return out


def reading(al, W, a, b, n):
    """What an aligned OCR reads at 1747 tokens a..b: (folded tokens, j1, j2), or None where an end has no anchor."""
    if al is None: return None
    m = al[3]
    if a > 0 and a - 1 not in m: return None
    if b < n and b not in m: return None
    j1 = m[a - 1] + 1 if a > 0 else (m[b] - (b - a) if b < n else None)
    j2 = m[b] if b < n else (m[a - 1] + 1 + (b - a) if a > 0 else None)
    if j1 is None or j2 is None or j2 < j1: return None
    if j2 - j1 > 3 * (b - a) + 12: return None   # the stream runs off (a page of notes, a lost line)
    return W.folded[j1:j2], j1, j2


def kind(tt, wt, V):
    """tt: 1747 tokens, wt: an OCR's tokens (folded). '=' where they are the same words (word division, period spelling, roman
    figures for arabic); 'read' (real words that differ) or 'figure' (figures that differ); else a kind of OCR confusion."""
    if tt == wt or ''.join(tt) == ''.join(wt) or (tt and wt and spelling_fr(''.join(tt), ''.join(wt))): return '='
    if not wt: return 'letters' if all(t in ELIDED for t in tt) else 'read'   # the OCR has no words where 1747 has some
    if not tt:
        if all((len(w) <= 2 and w not in FR_SMALL) or w in ELIDED for w in wt): return 'letters'
        return 'read' if all(V.get(w, 0) >= 2 for w in wt) else 'no word'
    if len(tt) == len(wt):
        ks = [kind1(a, b, V) for a, b in zip(tt, wt)]
        if 'read' in ks: return 'read'
        if 'figure' in ks: return 'figure'
        ks = [k for k in ks if k not in ('same', 'spelling')]
        return sorted(ks)[0] if ks else '='
    a, b = ''.join(tt), ''.join(wt)
    if mc.ocr_letters(a, b) or mc.longs(a, b) or mc.longs(b, a): return 'ocr letters'
    if any(V.get(w, 0) < 2 for w in wt): return 'no word'
    if mc.lev(a, b) <= max(1, len(a) // 8) and all(len(w) <= 2 for w in set(wt) ^ set(tt)): return 'letters'
    return 'read'


def cmd_collate():
    V = vocab(); U = units(); ST = {sg: stream(sg) for sg in ORDER}
    places = []; stat = collections.Counter(); unal = []; spell = collections.Counter(); spell_ex = collections.Counter()
    for u in U:
        if u['kind'] == 'heading': continue   # the titles are read on the pages (cmd_batches)
        for p, text in parts(u):
            T = part_tokens(u, p); tt = [t[0] for t in T]; tk = [key(t) for t in tt]
            if len(tt) < 5 and u['kind'] != 'heading': stat['parts under 5 tokens'] += 1
            als = []
            for sg in ORDER:
                W = ST[sg]; al = None
                for which in (('body', 'note') if p == 't' else ('note', 'body')):
                    W.use(which); al = mc.align(tk, W) if len(tk) >= 5 else None
                    if al and al[0] >= 0.5: break
                    al = None
                als.append((al, which if al else None))
            stat['parts'] += 1; stat['parts aligned %d of 3' % sum(1 for a, _ in als if a)] += 1
            if not any(a for a, _ in als):
                unal.append({'unit': u['id'], 'part': p, 'tokens': len(tt), 'text': text}); continue
            # spellings: aligned words whose keys agree and folded forms differ, where two OCRs read the same form
            fm = collections.defaultdict(list)
            for (al, which), sg in zip(als, ORDER):
                if not al: continue
                W = ST[sg]; W.use(which)
                for i, j in al[3].items():
                    if W.folded[j] != tt[i]: fm[i].append(W.folded[j])
            for i, ws in fm.items():
                c = collections.Counter(ws).most_common(1)[0]
                if c[1] >= 2 and kind1(tt[i], c[0], V) == 'spelling': spell[(tt[i], c[0])] += 1
            for a, b in regions(len(tt), [a for a, _ in als]):
                rd = []
                for (al, which), sg in zip(als, ORDER):
                    if al is None: rd.append(None); continue
                    W = ST[sg]; W.use(which); r = reading(al, W, a, b, len(tt))
                    rd.append(None if r is None else (r[0], r[1], r[2], which))
                ca = T[a][1] if a < len(T) else len(text); cb = T[b - 1][2] if b > a else ca
                if a == b and a > 0: ca = cb = T[a - 1][2]
                ks = [None if r is None else kind(tt[a:b], r[0], V) for r in rd]
                places.append({'unit': u['id'], 'part': p, 'a': a, 'b': b, 'ca': ca, 'cb': cb, 'y1747': text[ca:cb],
                               'tt': tt[a:b], 'offs': [[t[1], t[2]] for t in T[a:b]],
                               'reads': [None if r is None else {'w': ' '.join(r[0]), 'j': [r[1], r[2]], 's': r[3], 'k': k} for r, k in zip(rd, ks)]})
    json.dump(places, open(os.path.join(W63, 'places.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(unal, open(os.path.join(W63, 'unaligned.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump({' '.join(k): n for k, n in spell.most_common()}, open(os.path.join(W63, 'spellings.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    for k, n in sorted(stat.items()): print(k, n)
    print('places', len(places), 'unaligned parts', len(unal), 'spellings (two OCRs agree)', sum(spell.values()), 'kinds', len(spell))


# ---------- the vote: each OCR's reading of a place aligned word by word with the 1747 words ----------
NEAR = {'same': 0.0, 'spelling': 0.0, 'letters': 0.2, 'long s': 0.2, 'ocr letters': 0.2, 'digit': 0.3}


def pair_cost(a, b, V):
    k = kind1(a, b, V)
    if k in NEAR: return NEAR[k], k
    if k == 'no word': return 0.3 + 0.5 * (1 - difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()), k
    return 1.0, k


def word_ops(tt, wt, V):
    """The steps that turn the 1747 words tt into an OCR's words wt at least cost (vat_1758.word_ops): ops [(i1, i2, [OCR words])]
    where the OCR reads other real words, or none, or adds real words (i1 == i2); near: the positions of tt that the OCR reads as
    the 1747 words, or as an OCR confusion of them."""
    n, m = len(tt), len(wt)
    INF = float('inf')
    C = [[INF] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]
    C[0][0] = 0.0
    for i in range(n + 1):
        for j in range(m + 1):
            c = C[i][j]
            if c == INF: continue
            steps = []
            if i < n and j < m:
                x, k = pair_cost(tt[i], wt[j], V); steps.append((i + 1, j + 1, x, k))
            if i + 1 < n and j < m:
                x, k = pair_cost(tt[i] + tt[i + 1], wt[j], V); steps.append((i + 2, j + 1, x + 0.05, k))
            if i < n and j + 1 < m:
                x, k = pair_cost(tt[i], wt[j] + wt[j + 1], V); steps.append((i + 1, j + 2, x + 0.05, k))
            if i < n: steps.append((i + 1, j, 0.3 if tt[i] in ELIDED else 1.0, 'drop'))
            if j < m: steps.append((i, j + 1, 1.0 if is_word(wt[j], V) else 0.3, 'add' if is_word(wt[j], V) else 'noise'))
            for i2, j2, x, k in steps:
                if c + x < C[i2][j2] - 1e-9: C[i2][j2] = c + x; B[i2][j2] = (i, j, k)
    path = []; i, j = n, m
    while (i, j) != (0, 0):
        pi, pj, k = B[i][j]; path.append((pi, i, pj, j, k)); i, j = pi, pj
    path.reverse()
    ops = []; near = set(); cur = None
    for i1, i2, j1, j2, k in path:
        bad = k in ('read', 'figure', 'add') or (k == 'drop' and tt[i1] not in ELIDED)
        if bad:
            if cur and cur[1] == i1: cur[1] = i2; cur[2] += wt[j1:j2]
            else:
                cur = [i1, i2, list(wt[j1:j2])]; ops.append(cur)
        else:
            cur = None if k != 'noise' else cur
            near.update(range(i1, i2))
    return [tuple(o[:2]) + (o[2],) for o in ops], near


def drop_head(wt):
    """OCR words with the running heads of 1863 (ESSAI SUR LE FONDEMENT, DU DROIT NATUREL, DISSERTATION) taken out."""
    out = []; i = 0
    while i < len(wt):
        if wt[i:i + 4] == ['essai', 'sur', 'le', 'fondement']: i += 4; continue
        if wt[i:i + 3] == ['du', 'droit', 'naturel'] and i + 3 < len(wt) and wt[i + 3].isdigit(): i += 4; continue
        out.append(wt[i]); i += 1
    return out


def same_words(x, y, V):
    if x == y: return True
    if len(x) == len(y): return all(a == b or pair_cost(a, b, V)[0] <= 0.3 or pair_cost(b, a, V)[0] <= 0.3 for a, b in zip(x, y))
    return difflib.SequenceMatcher(None, ''.join(x), ''.join(y), autojunk=False).ratio() >= 0.85


CONF = mc.PAIRS | {('u', 'i'), ('i', 'u'), ('n', 'u'), ('u', 'n'), ('e', 'i'), ('i', 'e'), ('o', 'a'), ('a', 'o'), ('f', 'l'), ('l', 'f'), ('l', 't'),
                   ('t', 'l'), ('u', 'ii'), ('ii', 'u'), ('u', 'ri'), ('m', 'in'), ('in', 'm')}


def cut_short(a, b):
    """One word the start or end of the other, two letters or more shorter (dans, da)."""
    return a != b and abs(len(a) - len(b)) > 1 and (a.startswith(b) or b.startswith(a) or a.endswith(b) or b.endswith(a))


def confusable(a, b):
    """One word read as another by one usual OCR confusion of letters (fut, fit)."""
    ops = mc.ops_of(a, b)
    return len(ops) == 1 and ops[0][0] == 'replace' and (a[ops[0][1]:ops[0][2]], b[ops[0][3]:ops[0][4]]) in CONF


def vote(pl, V):
    """The changes the OCRs show at a place: [(i1, i2, words, support, against, outcome)], as vat_1758.vote. outcome: 'ocr'
    (two or three OCRs read the same other real words for 1747 words, and none reads the 1747 words), 'read' (to be read on the
    page image: a word more or less in 1863, or OCRs that disagree), 'same' (one OCR only, and another reads the 1747 words; or two
    read a usual confusion of letters and the third the 1747 word), 'noise' (one OCR only, or no real word)."""
    tt = pl['tt']; per = []
    for r in pl['reads']:
        if r is None: per.append(None); continue
        wt = r['w'].split() if r['w'] else []
        wt = drop_head(wt)
        per.append(([], set(range(len(tt)))) if r['k'] == '=' else word_ops(tt, wt, V))
    found = []
    for w, x in enumerate(per):
        if not x: continue
        for i1, i2, words in x[0]:
            if any(f[0] == i1 and f[1] == i2 and same_words(f[2], words, V) for f in found): continue
            sup = [v for v, y in enumerate(per) if y and any(o[0] == i1 and o[1] == i2 and same_words(o[2], words, V) for o in y[0])]
            if i1 < i2: ag = [v for v, y in enumerate(per) if y and v not in sup and all(q in y[1] for q in range(i1, i2))]
            else: ag = [v for v, y in enumerate(per) if y and v not in sup and not any(o[0] <= i1 <= o[1] for o in y[0])]
            best = next((o[2] for v in sup for o in per[v][0] if o[0] == i1 and o[1] == i2 and all(is_word(t, V) for t in o[2])), words)
            exact = collections.Counter(tuple(o[2]) for v in sup for o in per[v][0] if o[0] == i1 and o[1] == i2)
            if words and not all(is_word(t, V) for t in best):
                # words no text of the collection has: noise, unless two OCRs read them letter for letter and none the 1747 words
                out = 'read' if (not ag and exact and max(exact.values()) >= 2 and all(len(t) >= 3 for t in best)) else ('same' if ag else 'noise')
            elif len(sup) >= 2 and not ag and words and i1 < i2:
                a1 = tt[i1:i2]
                if len(a1) != len(best) or (len(a1) == 1 and (confusable(a1[0], best[0]) or cut_short(a1[0], best[0]))): out = 'read'
                else: out = 'ocr'
            elif len(sup) >= 2 and len(ag) == 1 and i2 - i1 == 1 and len(best) == 1 and confusable(tt[i1], best[0]): out = 'same'
            elif len(sup) >= 2: out = 'read'
            elif ag: out = 'same'
            else: out = 'noise'
            found.append((i1, i2, best, sup, ag, out))
    return found


QMARK = re.compile(r'[„"“”«»]')


def quote_letter(pl, i1, i2, words, text):
    """An added letter where 1747 has a quotation mark: the OCR's reading of a guillemet of 1863 (« read as a, » as d)."""
    if i1 != i2 or len(words) != 1 or words[0] not in ('a', 'd', 'x', 'f', 'i', 'l', 't', 'y', 'n', 'o', 'u', 'v'): return False
    offs = pl['offs']
    k = pl['ca'] if not offs else (offs[i1][0] if i1 < len(offs) else offs[-1][1])
    return bool(QMARK.search(text[max(0, k - 4):k + 4]))


def cmd_judge():
    """votes.json: the vote at each place. A change at the first or last word of a part is 'edge'."""
    V = vocab(); P = json.load(open(os.path.join(W63, 'places.json'), encoding='utf-8'))
    U = {u['id']: u for u in units()}; N = {}
    out = []; c = collections.Counter()
    for k, pl in enumerate(P):
        key_ = (pl['unit'], pl['part'])
        if key_ not in N: N[key_] = len(part_tokens(U[pl['unit']], pl['part']))
        text = part_text(U[pl['unit']], pl['part'])
        for i1, i2, words, sup, ag, o in vote(pl, V):
            if o in ('ocr', 'read') and quote_letter(pl, i1, i2, words, text): o = 'quote'
            if o in ('ocr', 'read') and (pl['a'] + i1 == 0 or pl['a'] + i2 == N[key_]): o = 'edge'
            c[o] += 1
            out.append({'place': k, 'unit': pl['unit'], 'part': pl['part'], 'i': [pl['a'] + i1, pl['a'] + i2],
                        'y1747': ' '.join(pl['tt'][i1:i2]), 'y1863': ' '.join(words), 'support': sup, 'against': ag, 'outcome': o})
    # a stretch of three 1747 words or more that no OCR reads, where the vote found nothing to read: read (the OCRs read
    # other words each, as where 1863 moves a reference into a note)
    got = {x['place'] for x in out if x['outcome'] in ('ocr', 'read', 'edge')}
    for k, pl in enumerate(P):
        rs = [r for r in pl['reads'] if r]
        if k in got or len(pl['tt']) < 3 or not rs or any(r['k'] == '=' for r in rs) or len(rs) < 2: continue
        near = sum(1 for r in rs if difflib.SequenceMatcher(None, ''.join(pl['tt']), r['w'].replace(' ', ''), autojunk=False).ratio() >= 0.7)
        if all(r['k'] in ('read', 'no word') for r in rs) and near < 2:   # two OCRs near the 1747 letters: noise (Latin in italics)
            c['read'] += 1
            out.append({'place': k, 'unit': pl['unit'], 'part': pl['part'], 'i': [pl['a'], pl['b']], 'y1747': ' '.join(pl['tt']),
                        'y1863': '', 'support': [], 'against': [], 'outcome': 'read', 'why': 'no OCR reads the 1747 words'})
    byp = collections.defaultdict(list)
    for x in out: byp[x['place']].append(x)
    for x in out:   # a confirmed change with another difference next to it is read: the OCRs may have read only part of it
        if x['outcome'] == 'ocr' and any(y is not x and y['i'][0] <= x['i'][1] + 1 and y['i'][1] >= x['i'][0] - 1 for y in byp[x['place']]):
            x['outcome'] = 'read'; c['ocr'] -= 1; c['read'] += 1
    json.dump(out, open(os.path.join(W63, 'votes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(dict(c))


# ---------- reader batches ----------
RD = os.path.join(W63, 'read')
JOBS = os.path.join(WORK, 'open_problems', 'readers')
PROMPT_READ = os.path.join(ROOT, 'tools', 'transcription', 'READ_PROMPT_E63.md')
PROMPT_PAGES = os.path.join(ROOT, 'tools', 'transcription', 'PAGES_PROMPT_E63.md')
SAMPLE = 10    # script-confirmed changes ('ocr') read blind by Claude Opus, to measure the error of the vote
SECOND = 13    # places of the first readers read blind by Claude Opus as well
TITLE_PAGES = {1: 'all', 3: 'title', 33: 'all', 35: 'title'}   # the half-titles whole; on the first text pages the lines above § I


def context(pl, u, k=6):
    """before, words, after: the 1747 text at a place, k tokens either side."""
    text = part_text(u, pl['part']); T = part_tokens(u, pl['part']); a, b = pl['a'], pl['b']; ca, cb = pl['ca'], pl['cb']
    s0 = T[max(0, a - k)][1] if a > 0 else ca
    e1 = T[min(len(T), b + k) - 1][2] if b < len(T) else cb
    return text[s0:ca].strip(), text[ca:cb].strip(), text[cb:e1].strip()


def crop_place(pl, ST, out, k=6):
    """Crops of the lines of a place in the first two OCRs that read it (two scans of the same 1863 page)."""
    got = []; order = [w for w in range(3) if pl['reads'][w]]
    for w in order[:2]:
        r = pl['reads'][w]; W = ST[ORDER[w]]; W.use(r['s'])
        j1, j2 = r['j']; idx = list(range(max(0, j1 - k), min(len(W.toks), max(j2, j1 + 1) + k)))
        for lf, c in W.crop(idx, pad_lines=0, below=0):
            got.append(('1863, p. %s (%s scan)' % (W.page_of(lf), 'first' if w == order[0] else 'second'), c))
    if not os.path.exists(out): mc.stack(got, out)
    r = pl['reads'][order[0]]; W = ST[ORDER[order[0]]]; W.use(r['s'])
    lf = W.toks[min(r['j'][0], len(W.toks) - 1)][1]
    W.use('body')
    return lf, W


def link(W, lf): return 'https://archive.org/details/%s/page/n%d/mode/1up' % (W.item, lf)


def call_pages(U, W):
    """The printed pages of 1863 where the calls of the 1747 notes fall: the page of the aligned F token nearest each call."""
    out = set()
    for u in U:
        if not u.get('notes'): continue
        T = part_tokens(u, 't'); tk = [key(t[0]) for t in T]
        W.use('body'); al = mc.align(tk, W) if len(tk) >= 5 else None
        if not al: continue
        for m in CALL.finditer(u['text']):
            i = min(range(len(T)), key=lambda i: abs(T[i][2] - m.start()))
            j = min(al[3], key=lambda q: abs(q - i))
            out.add(int(W.page_of(W.toks[al[3][j]][1])))
    W.use('body')
    return out


def cmd_batches():
    import random
    U = units(); UD = {u['id']: u for u in U}
    P = json.load(open(os.path.join(W63, 'places.json'), encoding='utf-8'))
    VT = json.load(open(os.path.join(W63, 'votes.json'), encoding='utf-8'))
    ST = {sg: stream(sg) for sg in ORDER}
    for d in ('img', 'in', 'out'): os.makedirs(os.path.join(RD, d), exist_ok=True)
    os.makedirs(JOBS, exist_ok=True)
    read = sorted({x['place'] for x in VT if x['outcome'] in ('read', 'edge')})
    ocr = sorted({x['place'] for x in VT if x['outcome'] == 'ocr'} - set(read))
    random.seed(1863); sample = sorted(random.sample(ocr, SAMPLE)); second = sorted(random.sample(read, SECOND))
    items = {}
    for tag, places in (('r', read), ('s', sample)):
        for n, k in enumerate(places):
            pl = P[k]
            key_ = '%s%03d' % (tag, n); img = os.path.join(RD, 'img', key_ + '.jpg')
            for t in range(4):   # archive.org at times gives an empty reply
                try: lf, W = crop_place(pl, ST, img); break
                except Exception:
                    if t == 3: raise
                    import time; time.sleep(20)
            before, words, after = context(pl, UD[pl['unit']])
            items[key_] = {'key': key_, 'place': k, 'unit': pl['unit'], 'where': 'text' if pl['part'] == 't' else 'note',
                           'image': img, 'before': before, 'words': words, 'after': after, 'leaf': lf, 'scan': W.item}
    # pages: the half-titles and titles, and every page where two OCRs find footnotes or where a unit with 1747 notes stands
    F = ST['F']; notep = collections.Counter()
    for sg in ORDER:
        W = ST[sg]; notep.update({int(W.page_of(lf)) for lf in {t[1] for t in W.streams['note']}})
    pages = {p for p, n in notep.items() if n >= 2} | call_pages(U, F)
    pages = sorted(pages - {2, 34} - set(TITLE_PAGES))
    leaf = {int(F.page_of(lf)): lf for lf in F.range if F.page_of(lf).isdigit()}
    pitems = []
    for p in sorted(TITLE_PAGES):
        lf = leaf[p]; fn = os.path.join(RD, 'img', 'p%02d.jpg' % p)
        if not os.path.exists(fn):
            lines = F.leaves[lf][2]; body = [li for li in range(len(lines)) if F.kind[lf][li] in ('body', 'head')]
            if TITLE_PAGES[p] == 'title':   # the lines above the first line of § I (a line that opens with I.)
                first = next(li for li in body if re.match(r'^I\.?$', lines[li][0][0].strip()))
                body = [li for li in body if li <= first]
            mc.stack([('1863, p. %d' % p, c) for _, c in F.crop([], spans=[(lf, body[0], body[-1])])], fn)
        pitems.append({'key': 'p%02d' % p, 'page': p, 'what': 'titles', 'images': [fn], 'leaf': lf, 'scan': F.item})
    for p in pages:
        lf = leaf[p]; fn = os.path.join(RD, 'img', 'p%02d.jpg' % p); fn2 = os.path.join(RD, 'img', 'p%02d_notes.jpg' % p)
        if not os.path.exists(fn): F.page(lf, 1100).save(fn, quality=80)
        lines = F.leaves[lf][2]; nl = [li for li in range(len(lines)) if F.kind[lf][li] == 'note']
        if not nl: nl = [li for li in range(len(lines)) if F.kind[lf][li] == 'body'][-8:]   # no notes found: the foot of the page
        if not os.path.exists(fn2): mc.stack([('1863, p. %d, foot of the page' % p, c) for _, c in F.crop([], spans=[(lf, nl[0], nl[-1])])], fn2)
        pitems.append({'key': 'p%02d' % p, 'page': p, 'what': 'notes', 'images': [fn, fn2], 'leaf': lf, 'scan': F.item})

    def split(xs, size):
        n = max(1, round(len(xs) / size)); q, r = divmod(len(xs), n); cut = [i * q + min(i, r) for i in range(n + 1)]
        return [xs[cut[i]:cut[i + 1]] for i in range(n)]
    jobs = []
    def job(name, xs, model, prompt, what):
        json.dump({'items': xs}, open(os.path.join(RD, 'in', name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'E63 %s: Vattel, Essai, Paris 1863, %s, %d %s' % (name, what, len(xs), 'pages' if prompt == PROMPT_PAGES else 'places'),
                     'model': model, 'prompt': 'Read %s and follow it. Read %s and write %s.' % (prompt, os.path.join(RD, 'in', name + '.json'), os.path.join(RD, 'out', name + '.json'))})
    rs = [items[k] for k in sorted(items) if k[0] == 'r']
    for b, xs in enumerate(split(rs, 21)): job('r%02d' % b, xs, 'Claude Sonnet', PROMPT_READ, 'read on the page')
    for b, xs in enumerate(split(pitems, 14)): job('p%02d' % b, xs, 'Claude Sonnet', PROMPT_PAGES, 'titles and footnotes')
    ox = [items[k] for k in sorted(items) if k[0] == 's'] + [x for x in rs if x['place'] in second]
    job('o00', ox, 'Claude Opus', PROMPT_READ, 'read on the page, a check')
    json.dump(jobs, open(os.path.join(JOBS, 'essai_1863_round1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('read places', len(rs), 'sample', SAMPLE, 'second readings', len(second), 'pages', len(pitems), [x['page'] for x in pitems],
          'jobs', collections.Counter(j['model'] for j in jobs))


# ---------- the layer: write ----------
LAYER = os.path.join(ROOT, 'editions', ED, 'layers', 'changes-1863.json')
OLD_TITLE = '1863 reading'    # the manifest's otherTitle: the title of the spans of 1863 words in data.json
GAP = 2                       # changes no more than two 1747 words apart are one item
# folded pairs (1747, 1863) taken as spelling, not listed: forms the spelling rules do not know
SPELLING_MORE = {('fonds', 'fond'), ('gueres', 'guere'), ('eguillon', 'aiguillon'), ('socrates', 'socrate'), ('vj', 'vi')}
# 1747 misprints that 1863 corrects; the base keeps them (ruling of 2026-12-30)
MISPRINTS = {'propros': 'propos', 'diviendroit': 'deviendrait', 'lorqu': 'lorsqu'}
# base words that may be misreadings of the 1747 transcription (long s for f); not checked against a copy of 1747 (ruling of 2026-12-30)
BASE_DOUBT = {'preserer': 'préférer', 'disferens': 'différens'}
BASE_DOUBT_AT = {('Diss.14', 'a'): 'La'}   # 1747 p. 83 as transcribed: "1°. a plupart"; 1863 and the sense have "La plupart"
# the notes of 1863 that the script cannot place or compare by itself: [unit, what, page, 1863 note (1-based, on that page), ...]
#   'added': a note 1863 adds, at the end of the 1747 words `after` (their first occurrence in the unit's text)
#   'part':  1747 note words (`base`) that 1863 changes, with the 1863 words (`other`, which the 1863 note must hold)
#   'whole': a 1747 note 1863 rewrites (the 1863 note whole)
NOTES = [
    ['E.16', 'part', 9, 2, {'part': 'n0', 'base': "La différence qui se trouve entre les actions libres, par rapport à cettè rectitude, est ce qu'on appelle la moralité des actions.",
                            'other': '', 'type': 'dropped in 1863', 'say': '1863 prints this sentence as a note of its own, in § XVII (see there).'}],
    ['E.17', 'added', 9, 2, {'after': "de l'être qui la produit", 'say': 'The second sentence of note (a) of § 16 in 1747, which 1863 prints here as a note of its own.'}],
    ['E.26', 'added', 14, 1, {'after': 'les pensées de M. Gastrell', 'say': ''}],
    ['E.29', 'whole', 15, 1, {'part': 'n0', 'say': '1863 rewrites the note: the date goes, and the note says that Barbeyrac was still alive when this was written.'}],
    ['E.30', 'added', 21, 1, {'after': 'conformes au Droit naturel', 'say': "1863 adds a note naming Barbeyrac's Pufendorf as the source of the quotation."}],
    ['E.30', 'part', 22, 3, {'part': 'n2', 'base': 'p. 98.', 'other': '', 'type': 'dropped in 1863', 'say': '1863 leaves out the page: "Sat. 3, lib. I."'}],
    ['E.31', 'added', 22, 4, {'after': "L'Anonyme", 'say': '1863 adds a note naming the Anonyme.'}],
    ['E.31', 'part', 22, 5, {'part': 'n0', 'base': 'quatrieme Edition , à Amsterdam chez P. de Coup', 'other': '4e édition publiée à Amsterdam, en',
                             'type': 'changed in 1863', 'say': '1863 leaves out the bookseller (P. de Coup).'}],
    ['E.34', 'added', 25, 1, {'after': 'Il avance (p. 141', 'say': '1863 adds a note naming the edition it cites.'}],
    ['E.41', 'part', 32, 1, {'part': 'n1', 'base': 'Timoth. 1. 8.', 'other': 'Thimoth. i, 9.', 'type': 'changed in 1863', 'say': '1863 cites verse 9 for verse 8.'}],
    ['Diss.7', 'part', 37, 1, {'part': 'n0', 'base': 'l. I.', 'other': 'I, 1.', 'type': 'changed in 1863', 'say': '1863 reads "I, 1" for "l. I."'}],
]
# the 1747 notes the script compares with no item: reference styling only (abbreviations written out, roman for arabic figures, the order of
# book and chapter, "Ibid." for the page it stands for). E.29 n1: 1863 prints "p. ," with no figure (two OCRs; the third reads "p. I,"): not listed.
NOTES_SAME = {('E.6', 0): (5, 1), ('E.12', 1): (8, 2), ('E.13', 0): (8, 3), ('E.14', 0): (8, 4), ('E.14', 1): (8, 5), ('E.17', 0): (9, 3),
              ('E.26', 0): (13, 1), ('E.29', 1): (16, 1), ('E.29', 2): (16, 2), ('E.30', 0): (22, 1), ('E.30', 1): (22, 2), ('E.31', 1): (23, 1),
              ('E.31', 2): (23, 2), ('E.31', 3): (23, 3), ('E.35', 0): (25, 2), ('E.36', 0): (26, 1), ('E.37', 0): (27, 1), ('E.39', 0): (29, 1),
              ('E.40', 0): (31, 1), ('E.41', 0): (31, 2), ('Diss.19', 0): (44, 1), ('Diss.20', 0): (44, 2), ('Diss.20', 1): (45, 1), ('Diss.20', 2): (45, 2)}
# notes compared by the script: E.12 n0 (the vote), E.16 n0 (its first sentence), E.31 n0 and Diss.9 n0 (read on crops as well)


def roman_pg(p): return '1863, t. I, p. %s' % p


def reader_cost(a, b):
    """The cost of 1747 word a against a reader's word b: 0 where they are the same word (spelling, accents, roman for arabic figures),
    1 where they differ. Words of one or two letters must be the same (l' and le differ)."""
    if a == b or (a, b) in SPELLING_MORE or a.replace('v', 'u') == b.replace('v', 'u'): return 0.0, 'same'   # 1747 sets U as V in capitals
    if a.isdigit() or b.isdigit(): return (0.0, 'same') if figure(a, b) == 'same' else (1.0, 'read')
    if min(len(a), len(b)) <= 2: return 1.0, 'read'
    return (0.0, 'spelling') if spelling_fr(a, b) else (1.0, 'read')


def align_j(tt, wt, V, free_tail=True, reader=True, lead=None, tail=0):
    """word_ops with the positions of both sides: [(i1, i2, j1, j2)] where wt has other words than tt, none, or more; spelling,
    word division and roman for arabic figures are the same. reader: wt is a reader's copy (every difference counts), else an OCR's
    words (pair_cost). 1747 words before the first and after the last word of wt cost nothing (the reader copied a shorter stretch),
    unless free_tail is False (the copy runs to the end of the part)."""
    n, m = len(tt), len(wt)
    INF = float('inf')
    cost = (lambda a, b: reader_cost(a, b)) if reader else (lambda a, b: pair_cost(a, b, V))
    C = [[INF] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]
    lead = n if lead is None else lead
    C[0][0] = 0.0
    for i in range(1, lead + 1): C[i][0] = 0.0; B[i][0] = (i - 1, 0, 'free')
    for i in range(n + 1):
        for j in range(m + 1):
            c = C[i][j]
            if c == INF: continue
            steps = []
            if i < n and j < m:
                x, k = cost(tt[i], wt[j]); steps.append((i + 1, j + 1, x, k))
            # word division: two words of 1747 one word in 1863, or the other way round (for a reader, with a spelling only where both
            # parts have three letters or more: nous se is not nous)
            if i + 1 < n and j < m:
                x, k = cost(tt[i] + tt[i + 1], wt[j])
                if x <= 0.2 and (not reader or k == 'same' or min(len(tt[i]), len(tt[i + 1])) >= 3): steps.append((i + 2, j + 1, x + 0.05, k))
            if i < n and j + 1 < m:
                x, k = cost(tt[i], wt[j] + wt[j + 1])
                if x <= 0.2 and (not reader or k == 'same' or min(len(wt[j]), len(wt[j + 1])) >= 3): steps.append((i + 1, j + 2, x + 0.05, k))
            fr = j == m and free_tail and i >= tail
            if i < n: steps.append((i + 1, j, 0.0 if fr else (1.0 if reader or tt[i] not in ELIDED else 0.3), 'free' if fr else 'drop'))
            if j < m: steps.append((i, j + 1, 1.0, 'add'))
            for i2, j2, x, k in steps:
                if c + x < C[i2][j2] - 1e-9: C[i2][j2] = c + x; B[i2][j2] = (i, j, k)
    path = []; i, j = n, m
    while (i, j) != (0, 0):
        pi, pj, k = B[i][j]; path.append((pi, i, pj, j, k)); i, j = pi, pj
    path.reverse()
    ops = []; cur = None
    for i1, i2, j1, j2, k in path:
        a, b = ''.join(tt[i1:i2]), ''.join(wt[j1:j2])
        if reader: bad = k in ('read', 'add', 'drop')
        else: bad = (k in ('read', 'figure', 'add') or (k == 'drop' and tt[i1] not in ELIDED)) and (a, b) not in SPELLING_MORE
        if bad:
            if cur and cur[1] == i1 and cur[3] == j1: cur[1] = i2; cur[3] = j2
            else: cur = [i1, i2, j1, j2]; ops.append(cur)
        else: cur = None
    return [tuple(o) for o in ops]


def reader_toks(s):
    """A reader's copy: (the string with | and the note calls [n] blanked, its tokens [(folded, start, end)], the calls [(n, offset)])."""
    s = re.sub(r'\|\s*[»«]\s*', '|', s)   # the guillemets 1863 sets at the start of each line of a quotation
    s = re.sub(r'-\|(?=[a-zà-ÿ])', '', s).replace('|', ' ')
    calls = [(m.group(1), m.start()) for m in re.finditer(r'\[(\d+)\]', s)]
    s = re.sub(r'\[\d+\]', lambda m: ' ' * len(m.group()), s)
    return s, [(fold(m.group()), m.start(), m.end()) for m in TOKRE.finditer(s)], calls


def raw_span(s, T, j1, j2, insert=False):
    """The 1863 words of tokens j1..j2 of a copy, with the punctuation inside them and a bracket or § that opens or closes them
    (and, for an insertion, the hyphen that joins it to the word before: bien-être)."""
    if j2 <= j1: return ''
    a, b = T[j1][1], T[j2 - 1][2]
    lo = T[j1 - 1][2] if j1 > 0 else 0; hi = T[j2][1] if j2 < len(T) else len(s)
    while a > lo and s[a - 1] in ('(§ -' if insert else '(§ ') and s[lo:a].strip(): a -= 1
    while b < hi and s[b] in ')': b += 1
    return re.sub(r'\s+', ' ', s[a:b]).strip()


def ocr_raw(W, j1, j2):
    """The words of stream tokens j1..j2 as the OCR prints them (accents included), one word per token; a word divided at a line end
    joined."""
    out = []
    for t in W.toks[j1:j2]:
        parts = [(t[1], t[2], t[3])] + ([(t[4], t[5], t[6])] if len(t) > 4 else [])
        runs = [m.group() for lf, li, wi in parts for m in TOKRE.finditer(W.leaves[lf][2][li][wi][0])]
        hit = next((r for r in runs if fold(r) == t[0]), None)
        if hit is None and len(parts) == 2:   # the two halves: the last run of the first word and the first of the second
            r1 = [m.group() for m in TOKRE.finditer(W.leaves[parts[0][0]][2][parts[0][1]][parts[0][2]][0])][-1]
            r2 = [m.group() for m in TOKRE.finditer(W.leaves[parts[1][0]][2][parts[1][1]][parts[1][2]][0])][0]
            hit = r1 + r2
        out.append(hit or t[0])
    return ' '.join(out)


def cmd_write():
    V = dict(vocab()); U = units(); UD = {u['id']: u for u in U}; order = {u['id']: k for k, u in enumerate(U)}
    P = json.load(open(os.path.join(W63, 'places.json'), encoding='utf-8'))
    VT = json.load(open(os.path.join(W63, 'votes.json'), encoding='utf-8'))
    ST = {sg: stream(sg) for sg in ORDER}; F = ST['F']
    fleaf = {int(F.page_of(lf)): lf for lf in F.range if F.page_of(lf).isdigit()}
    flink = lambda p: 'https://archive.org/details/%s/page/n%d/mode/1up' % (F.item, fleaf[p])
    IN, OUT = {}, collections.defaultdict(dict)
    for n in sorted(os.listdir(os.path.join(RD, 'in'))):
        for x in json.load(open(os.path.join(RD, 'in', n), encoding='utf-8'))['items']: IN[x['key']] = x
        o = os.path.join(RD, 'out', n)
        d = json.load(open(o, encoding='utf-8'))
        for x in d.get('readings', []): OUT[x['key']]['opus' if n.startswith('o') else 'sonnet'] = x
        for x in d.get('pages', []): OUT[x['key']]['sonnet'] = x
    for x in OUT.values():   # the readers' words count as words
        for r in x.values():
            for t in TOKRE.findall(r.get('reads', '')): V[fold(t)] = max(V.get(fold(t), 0), 3)
    pagenum = lambda sg, lf: int(ST[sg].page_of(lf))
    ops = []   # {unit, part, i1, i2 (part tokens), other (1863 words), pos, src, page, ...}
    check = collections.Counter(); notes_out = []

    # 1. the places read on the page: the reader's copy against the 1747 words around the place
    def from_copy(u, part, a0, a1, copy, src, page, extra=None, given=None):
        T = part_tokens(u, part) if part is not None else None
        tt = [t[0] for t in T[a0:a1]]
        g0, g1 = given or (a0, a1)   # the 1747 words the reader was given (before, words, after): free only outside them
        s, RT, calls = reader_toks(copy)
        free = True
        num = lambda t: roman(t[0]) if s[t[1]:t[2]].isupper() and s[t[2]:t[2] + 1] == '.' else None   # a paragraph number: XXII.
        if RT and a1 == len(T) and num(RT[-1]) and len(RT) > 1: RT = RT[:-1]; free = False   # the copy runs into the next §
        if RT and a0 == 0 and num(RT[0]) and part == 't' and u['kind'] == 'section' and num(RT[0]) == u['n']: RT = RT[1:]
        out = []
        for i1, i2, j1, j2 in align_j(tt, [t[0] for t in RT], V, free, True, g0 - a0, g1 - a0):
            if i1 == i2 and i1 > 0 and j1 > 0 and s[RT[j1 - 1][2]:RT[j1][1]] == '-':   # bien-être for bien, peut-elle for peut: a change of the word
                i1 -= 1; j1 -= 1
            gap = s[RT[j1 - 1][2]:RT[j1][1]].strip() if i1 == i2 and j1 > 0 else ''
            out.append(dict(unit=u['id'], part=part, i1=a0 + i1, i2=a0 + i2, words=[t[0] for t in RT[j1:j2]], src=src, page=page,
                            other=raw_span(s, RT, j1, j2, False), copy=(s, RT, j1, j2), punct=gap, **(extra or {})))
        return out
    seen_r = {}
    for k in sorted(IN):
        if k[0] not in 'rs': continue
        it = IN[k]; pl = P[it['place']]; u = UD[pl['unit']]; T = part_tokens(u, pl['part'])
        a0, a1 = max(0, pl['a'] - 30), min(len(T), pl['b'] + 30)
        sg = next(g for g in ORDER if SCANS[g] == it['scan']); page = pagenum(sg, it['leaf'])
        rd = OUT[k].get('sonnet') if k[0] == 'r' else OUT[k].get('opus')
        given = (max(0, pl['a'] - 6), min(len(T), pl['b'] + 6))   # context(): six tokens either side
        got = from_copy(u, pl['part'], a0, a1, rd['reads'], 'Claude Sonnet' if k[0] == 'r' else 'Claude Opus', page, given=given)
        if k[0] == 'r' and 'opus' in OUT[k]:
            g2 = from_copy(u, pl['part'], a0, a1, OUT[k]['opus']['reads'], 'Claude Opus', page, given=given)
            A = {(o['i1'], o['i2'], tuple(o['words'])) for o in got}; B = {(o['i1'], o['i2'], tuple(o['words'])) for o in g2}
            check['second readings'] += 1
            if A != B: check['second readings that differ'] += 1; print('second reading differs', k, A ^ B)
            for o in got: o['checked'] = True
        for o in got: o['key'] = k
        ops += got
    # 2. the changes the three OCRs agree on (the vote's 'ocr'), where no reader read the place
    covered = collections.defaultdict(set)
    for o in ops: covered[(o['unit'], o['part'])].update(range(o['i1'] - 1, max(o['i2'], o['i1'] + 1) + 1))
    sampled = {IN[k]['place'] for k in IN if k[0] == 's'}
    for x in VT:
        if x['outcome'] != 'ocr' or x['place'] in sampled: continue
        pl = P[x['place']]; i1, i2 = x['i']
        if any(i in covered[(x['unit'], x['part'])] for i in range(i1, max(i2, i1 + 1))):
            check['ocr changes inside a read place'] += 1; continue
        a, b = ''.join(pl['tt'][i1 - pl['a']:i2 - pl['a']]), ''.join(x['y1863'].split())
        if (a, b) in SPELLING_MORE: check['taken as spelling'] += 1; continue
        q = None
        for w in x['support']:   # the OCR words at the change: the op of the alignment, else the vote's words found in the reading
            r = pl['reads'][w]; W = ST[ORDER[w]]; W.use(r['s']); j1, j2 = r['j']; wt = W.folded[j1:j2]
            al = [y for y in align_j(pl['tt'], wt, V, False, False) if y[0] == i1 - pl['a'] and y[1] == i2 - pl['a']]
            ws = x['y1863'].split()
            if al and wt[al[0][2]:al[0][3]] == ws: q = al[0]; break
            hit = [j for j in range(len(wt) - len(ws) + 1) if wt[j:j + len(ws)] == ws]
            if len(hit) == 1: q = (i1, i2, hit[0], hit[0] + len(ws)); break
        assert q, (x['place'], x)
        raw = ocr_raw(W, j1 + q[2], j1 + q[3])
        ops.append(dict(unit=x['unit'], part=x['part'], i1=i1, i2=i2, words=x['y1863'].split(), src='ocr%d' % len(x['support']), other=raw,
                        page=pagenum(ORDER[w], W.toks[j1 + q[2]][1] if q[3] > q[2] else W.toks[min(j1 + q[2], len(W.toks) - 1)][1])))
        W.use('body')
    # 3. titles: the readers' lines against the 1747 titles
    lines = {k: OUT[k]['sonnet']['lines'] for k in ('p01', 'p03', 'p33', 'p35')}
    m = next(i for i, l in enumerate(lines['p03']) if l.startswith('«'))
    ops += from_copy(UD['E.0'], 't', 0, len(part_tokens(UD['E.0'], 't')), ' '.join(lines['p03'][:m]), 'Claude Sonnet', 3, {'title': True})
    motto = ' '.join(lines['p03'][m:next(i for i, l in enumerate(lines['p03']) if l.startswith("L'Auteur")) + 1])
    e = next(i for i, l in enumerate(lines['p35']) if re.match(r'^I\. ', l))
    ops += from_copy(UD['Diss.0'], 't', 0, len(part_tokens(UD['Diss.0'], 't')), ' '.join(lines['p35'][:e]), 'Claude Sonnet', 35, {'title': True})
    # p. 33: the crop cut the end of "sans" (the reader: "sa[?][?]"); the OCRs of the two other scans read the word
    for sg in 'HC':
        W = ST[sg]; lf = next(l for l in W.range if W.page_of(l) == '33')
        assert 'sans' in fold(' '.join(w for l in W.leaves[lf][2] for w, _ in l)).split(), sg
    lines['p33'] = [l.replace('sa[?][?]', 'sans') for l in lines['p33']]

    # 4. notes: the 1863 notes on the pages, matched with the NOTES and NOTES_SAME tables
    pages = {int(k[1:]): v['sonnet'] for k, v in OUT.items() if k.startswith('p') and 'notes' in v.get('sonnet', {})}
    def note(p, n): return pages[p]['notes'][n - 1]   # n: the place of the note on its page, Pradier-Fodéré's counted
    def ocr_has(text):   # how many OCRs hold the note: the letters of its words of three letters or more in a stretch of their streams (ratio 0.8)
        tk = [key(fold(t)) for t in TOKRE.findall(text) if len(t) >= 3 and not t.isdigit() and roman(fold(t)) is None]; n = 0
        for sg in ORDER:   # the note stream, and the text stream (where the OCR's lines did not show the note apart)
            best = 0
            for part in ('note', 'body'):
                W = ST[sg]; W.use(part); w = [x for x in W.words if len(x) >= 3 and not x.isdigit() and roman(x) is None]
                for i in range(0, max(1, len(w) - len(tk) + 1)):
                    if i == 0 or difflib.SequenceMatcher(None, w[i], tk[0], autojunk=False).ratio() >= 0.6:
                        best = max(best, difflib.SequenceMatcher(None, ''.join(tk), ''.join(w[i:i + len(tk)]), autojunk=False).ratio())
            n += best >= 0.8; ST[sg].use('body')
        return n
    for (uid, k), (p, n) in NOTES_SAME.items():
        a = UD[uid]['notes'][k]['text']; b = note(p, n)['text'].split(' — ')[0]   # p. 45: Pradier-Fodéré's note follows Vattel's after a dash
        assert a.startswith('Ibid') or difflib.SequenceMatcher(None, key(fold(a)), key(fold(b)), autojunk=False).ratio() > 0.4, (uid, k, a, b)
        check['notes the same but for reference styling'] += 1
    for uid, what, p, n, d in NOTES:
        u = UD[uid]; nt = note(p, n); src = 'Claude Sonnet'
        c = ocr_has(nt['text']); assert c >= 2, (uid, nt); check['1863 notes held by %d OCRs' % c] += 1
        if what == 'added':
            T = part_tokens(u, 't'); tk = [key(t[0]) for t in T]; ak = [key(t) for t in toks(d['after'])[0:0]] or [key(fold(t)) for t in TOKRE.findall(d['after'])]
            i = next(i for i in range(len(tk) - len(ak) + 1) if tk[i:i + len(ak)] == ak) + len(ak)
            ops.append(dict(unit=uid, part='t', i1=i, i2=i, words=['(note)'], src=src, page=p, other='(note: %s)' % nt['text'], kind='note added in 1863', say=d['say'], note=True, after=d['after']))
        elif what == 'whole':
            T = part_tokens(u, d['part'])
            ops.append(dict(unit=uid, part=d['part'], i1=0, i2=len(T), words=nt['text'].split(), src=src, page=p, other=nt['text'], kind='note changed in 1863', say=d['say'], note=True))
        else:
            text = part_text(u, d['part']); a = text.index(d['base']); T = part_tokens(u, d['part'])
            i1 = next(i for i, t in enumerate(T) if t[1] >= a); i2 = max(i for i, t in enumerate(T) if t[2] <= a + len(d['base'])) + 1
            if d['other']: assert d['other'] in nt['text'], (uid, d['other'], nt['text'])
            ops.append(dict(unit=uid, part=d['part'], i1=i1, i2=i2, words=d['other'].split(), src=src, page=p, other=d['other'], kind=d['type'], say=d['say'], note=True))
        notes_out.append((uid, what, p, n))

    # 5. the items: ops of one part no more than GAP words apart are one item (the paragraph divisions and the notes stay apart)
    special = lambda o: o.get('note') or (o['words'] and len(o['words']) == 1 and roman(o['words'][0]) in (28, 32) and o['i1'] == o['i2'])
    ops.sort(key=lambda o: (order[o['unit']], o['part'] != 't', o['part'], o['i1'], o['i2']))
    keep, seen = [], set()
    for o in ops:   # one change read at two places (the places overlap)
        k = (o['unit'], o['part'], o['i1'], o['i2'], tuple(o['words']))
        if k in seen: check['ops read twice (two places, one change)'] += 1; continue
        seen.add(k); keep.append(o)
    ops = keep
    def moved(a, b):   # words dropped and the same words added a few words on (or the other way round): one change
        if not ('copy' in a and 'copy' in b and a.get('key') == b.get('key') and b['i1'] - a['i2'] <= 6): return False
        T = part_tokens(UD[a['unit']], a['part'])
        wa = a['words'] or [T[i][0] for i in range(a['i1'], a['i2'])]; wb = b['words'] or [T[i][0] for i in range(b['i1'], b['i2'])]
        return bool(set(wa) & set(wb)) and ((not a['words'] and not b['i2'] - b['i1']) or (not b['words'] and not a['i2'] - a['i1']))
    groups = []
    for o in ops:
        g = groups[-1] if groups else None
        if g and not special(o) and not special(g[-1]) and (g[-1]['unit'], g[-1]['part']) == (o['unit'], o['part']) \
                and (o['i1'] - max(q['i2'] for q in g) <= GAP or moved(g[-1], o)) \
                and (o.get('copy') is None) == (g[-1].get('copy') is None) and (o.get('key') == g[-1].get('key') or o['i1'] >= max(q['i2'] for q in g)):
            if o.get('key') != g[0].get('key') and o['i1'] <= max(q['i2'] for q in g):   # read again from another place: the first reading stands
                check['ops read twice (two places, one change)'] += 1; continue
            g.append(o); continue
        if g and (g[-1]['unit'], g[-1]['part']) == (o['unit'], o['part']) and o['i1'] < max(q['i2'] for q in g):
            check['ops read twice (two places, one change)'] += 1; continue
        groups.append([o])
    items = []
    for g in groups:
        o0 = g[0]; u = UD[o0['unit']]; part = o0['part']; T = part_tokens(u, part); text = part_text(u, part)
        i1, i2 = o0['i1'], max(o['i2'] for o in g)
        at = [[part, T[i1][1], T[i2 - 1][2]]] if i2 > i1 else []
        pos = T[i2 - 1][2] if i2 > i1 else (T[i1 - 1][2] if i1 > 0 else (T[0][1] if T else 0))
        if i2 == i1 and o0.get('punct') and text[pos:pos + len(o0['punct'])] == o0['punct']: pos += len(o0['punct'])   # M. de Leibnitz: after the point
        if 'copy' in o0 and len(g) > 1 and all('copy' in o and o['copy'][1] is o0['copy'][1] for o in g):
            s, RT, j1, _ = o0['copy']; j2 = max(o['copy'][3] for o in g); other = raw_span(s, RT, j1, j2, i1 == i2)
        elif len(g) > 1:
            other = ' '.join(o['other'] for o in g if o['other'])
            if any(o['i1'] > g[k]['i2'] for k, o in enumerate(g[1:])):   # words between the changes: the 1747 words, in 1863 as in 1747
                other = ''
                for k, o in enumerate(g):
                    if k: other += ' ' + text[T[g[k - 1]['i2'] - 1][2]:T[o['i1']][1]].strip() if o['i1'] > g[k - 1]['i2'] else ''
                    other += (' ' if other else '') + o['other']
        else: other = o0['other']
        other = other.strip(' ,;:.!?»«„“”—–') if not o0.get('note') else other
        base = ' '.join(''.join(tt) for tt in [[T[i][0] for i in range(i1, i2)]])
        words = [w for o in g for w in o['words']]
        if o0.get('kind'): typ = o0['kind']
        elif special(o0) and not o0.get('note'): typ = 'paragraph divided in 1863'
        elif i2 == i1: typ = 'added in 1863'
        elif not other: typ = 'dropped in 1863'
        else: typ = 'changed in 1863'
        say = o0.get('say', '')
        b1 = [T[i][0] for i in range(i1, i2)]
        if len(b1) == 1 and b1[0] in MISPRINTS:
            typ = '1747 misprint corrected in 1863'; say = 'The 1747 print has the misprint "%s"; the text keeps it.' % text[T[i1][1]:T[i1][2]]
        if len(b1) == 1 and b1[0] in BASE_DOUBT or (len(b1) > 1 and any(b in BASE_DOUBT for b in b1)):
            w = next(b for b in b1 if b in BASE_DOUBT)
            say = ('The text has "%s" here, which may be a misreading of "%s" in the 1747 transcription (a long s for an f); it was not checked '
                   'against a copy of 1747.' % (text[T[i1][1]:T[i2 - 1][2]], BASE_DOUBT[w]))
        if len(b1) == 1 and (o0['unit'], b1[0]) in BASE_DOUBT_AT:
            say = ('The text has "%s" here, where 1863 and the sense have "%s"; the capital may be lost in the 1747 transcription. It was not checked '
                   'against a copy of 1747.' % (text[T[i1][1]:T[i1][2]], BASE_DOUBT_AT[(o0['unit'], b1[0])]))
        if typ == 'paragraph divided in 1863':
            say = ('1863 begins § %s here. 1747 has no § %d: its numbers run from %d to %d, and 1863 fills the gap, so that its §§ are numbered as '
                   "those of 1747 from here on. Liberty Fund's English follows 1863." % (o0['other'].rstrip('.').strip(), roman(o0['words'][0]),
                                                                                       roman(o0['words'][0]) - 1, roman(o0['words'][0]) + 1))
        lead = {'changed in 1863': 'Other words in 1863.', 'dropped in 1863': '1863 leaves these words out.', 'added in 1863': '1863 adds these words.',
                'note added in 1863': '1863 adds a note here.', 'note changed in 1863': 'Other words in 1863.',
                '1747 misprint corrected in 1863': '1863 corrects a misprint of 1747.', 'paragraph divided in 1863': ''}[typ]
        if o0.get('title'): lead = {'changed in 1863': 'The title of 1863 has other words.', 'dropped in 1863': 'The title of 1863 leaves these words out.',
                                    'added in 1863': 'The title of 1863 adds these words.'}[typ]
        srcs = {o['src'] for o in g}
        if any(s.startswith('ocr') for s in srcs): how = 'All three OCRs of 1863 read these words.' if 'ocr3' in srcs else 'Two OCRs of 1863 read these words, and the third does not read the 1747 words.'
        elif srcs == {'Claude Opus'}: how = 'The three OCRs of 1863 read these words; read on the page image by Claude Opus.'
        elif o0.get('note'): how = 'Read on the page image by Claude Sonnet; the OCRs of two scans or more read the same words.'
        elif o0.get('title'): how = 'Read on the page image by Claude Sonnet; the three OCRs read the same words.'
        elif any(o.get('checked') for o in g): how = 'Read on the page image by Claude Sonnet and checked by Claude Opus.'
        else: how = 'Read on the page image by Claude Sonnet.'
        item = {'id': '', 'unit': o0['unit'], 'type': typ, 'content': ' '.join(x for x in (lead, say, how) if x), 'placed': True,
                'passage': text[at[0][1]:at[0][2]] if at else ''}
        if at: item['at'] = at
        if other:
            item['otherPassage'] = other.replace('(note: ', '').rstrip(')') if typ == 'note added in 1863' and False else other
            item['otherReadings'] = [[part if typ not in ('note added in 1863',) else 't', pos, ('' if other.startswith('-') else ' ') + other]]
        item['otherPages'] = roman_pg(o0['page']); item['otherLink'] = flink(o0['page'])
        if o0.get('after'): item['after'] = o0['after']; item['say'] = say
        items.append(item)
    # the motto and the half-titles
    items.append({'id': '', 'unit': 'E.0', 'type': 'added in 1863', 'placed': True, 'passage': '',
                  'content': '1863 sets a motto under the title, signed "L\'Auteur". Its words are those of § 33 ("quel est le but de ceux qui enseignent le Droit '
                             'naturel, & la morale ? ..."). Read on the page image by Claude Sonnet; the three OCRs read the same words.',
                  'otherPassage': motto, 'otherReadings': [['t', len(part_text(UD['E.0'], 't')), ' ' + motto]], 'otherPages': roman_pg(3), 'otherLink': flink(3)})
    for uid, k, p in (('E.0', 'p01', 1), ('Diss.0', 'p33', 33)):
        items.append({'id': '', 'unit': uid, 'type': 'half-title in 1863', 'placed': False,
                      'content': 'The half-title of 1863 (p. %d), not in 1747. Read on the page image by Claude Sonnet; the three OCRs read the same words%s.'
                                 % (p, '' if p == 1 else ' (the crop cut the end of "sans", which the OCRs of two scans read)'),
                      'otherPassage': ' / '.join(lines[k]), 'otherPages': roman_pg(p), 'otherLink': flink(p)})
    # a reference 1863 moves into a note (E.26) is one item: the words dropped and the note added next to them; a note added at the end of
    # changed words (E.34) joins that change
    out = []; gone = set()
    for k, it in enumerate(items):
        if it['type'] != 'note added in 1863': continue
        pos = it['otherReadings'][0][1]; nt = it['otherReadings'][0][2]
        for q in items:
            if q is it or q['unit'] != it['unit'] or not q.get('at') or q['at'][0][0] != 't' or id(q) in gone: continue
            near = 0 <= q['at'][0][1] - pos <= 4 or q['at'][0][2] == pos
            if q['type'] == 'dropped in 1863' and near and difflib.SequenceMatcher(None, key(fold(q['passage'])), key(fold(nt)), autojunk=False).ratio() > 0.6:
                q['type'] = 'moved into a note in 1863'; q['otherReadings'] = it['otherReadings']; q['otherPassage'] = it['otherPassage']
                q['content'] = ('1863 moves this reference into a note, called after "%s". Read on the page image by Claude Sonnet; the OCRs of two '
                                'scans or more read the note.' % it['after'])
                gone.add(id(it)); check['moved into a note'] += 1; break
            if q['type'] == 'changed in 1863' and q['at'][0][2] == pos:
                q['otherReadings'][0][2] += ' ' + nt.strip(); q['otherPassage'] += ' ' + it['otherPassage']
                q['content'] = q['content'].replace('Other words in 1863.', 'Other words in 1863, and a note after them. ' + it['say'])
                gone.add(id(it)); check['note joined to the change at its call'] += 1; break
    items = [it for it in items if id(it) not in gone]
    for it in items: it.pop('after', None); it.pop('say', None)
    rank = {'t': 0}
    items.sort(key=lambda it: (order[it['unit']], not it['placed'], rank.get((it.get('at') or it.get('otherReadings') or [['t']])[0][0], 1),
                               (it.get('at') or [[0, 0]])[0][1] if it.get('at') else (it.get('otherReadings') or [[0, 0]])[0][1]))
    for k, it in enumerate(items): it['id'] = 'e63.%03d' % (k + 1)
    # no two items mark the same words; the readings stand inside their parts
    for uid in {it['unit'] for it in items}:
        sp = sorted((p, a, b, it['id']) for it in items if it['unit'] == uid for p, a, b in it.get('at', []))
        for x, y in zip(sp, sp[1:]): assert not (x[0] == y[0] and y[1] < x[2]), (x, y)
    c = collections.Counter(it['type'] for it in items)
    L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'changes-1863', 'kind': 'variants',
         'base': 'Le loisir philosophique, Dresde 1747, pp. 3–94 (the BCU Lausanne copy)',
         'other': "Vattel, Le droit des gens, ed. P. Pradier-Fodéré (Paris: Guillaumin, 1863), t. I, pp. 1–46, in three scans on archive.org "
                  "(ledroitdesgenso01fodgoog, bub_gb_hz4YI9IV6_QC, bub_gb_2iie98wAuX0C)",
         'description': DESCRIPTION % dict(n=len(items), types='; '.join('%s %d' % kv for kv in sorted(c.items(), key=lambda kv: -kv[1])),
                                           sp=SPELL_COUNT, spk=SPELL_KINDS),
         'items': items}
    json.dump(L, open(LAYER, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('items', len(items), dict(c)); print(dict(check))


SPELL_COUNT, SPELL_KINDS = 213, 81   # spellings.json: 1747 words that two OCRs of 1863 read in another spelling (tokens, kinds)
DESCRIPTION = (
    "The reprint of the Essai and the Dissertation in Pradier-Fodéré's edition of Le droit des gens (Paris: Guillaumin, 1863), t. I, pp. 1–46, "
    "against this text (Dresde 1747). 1863 is not a text Vattel revised: Vattel died in 1767, and the avant-propos of 1863 says that its text "
    "follows the editions of Hoffmanns (1835, 1838) and of d'Hauterive (Paris 1838), whose edition is \"précédée d'un Essai de l'auteur sur le "
    "droit naturel\". 1863 reprints that Paris text of 1838. The layer exists because Liberty Fund's English (Hochstrasser, 2008), the "
    "edition's English layer, translates the 1863 text: it shows where the source of the English layer differs from this text. The Dialogue is "
    "not in 1863. Found by a collation of the three OCRs of 1863 with this text, part by part (text and notes), word by word "
    "(tools/transcription/essai_1863.py): where the three OCRs read the same other real words, the script takes them; the other places were "
    "read on crops of two scans by Claude Sonnet, and a third of them read again, blind, by Claude Opus. The titles and the footnotes were read "
    "on the page images by Claude Sonnet, and each note checked against the OCRs. at: the 1747 words; otherReadings: the 1863 words, after the "
    "1747 words they replace or at the place of an addition; a note at its call, as \"(note: ...)\". Changes no more than two words apart are "
    "one item: %(n)s items (%(types)s). Error measured: of 10 changes the script confirmed, read blind by Claude Opus, none was wrong (one, "
    "Socrate for Socrates, is spelling and is not listed); of 13 places read by both readers, the two readings give the same changes. Not "
    "listed: spelling (%(sp)s words of 1747 that two OCRs of 1863 read in a modern spelling, %(spk)s kinds; also fonds and fond, guères and "
    "guère, éguillon and aiguillon, Socrates and Socrate), accents, capitals, punctuation, italics, the paragraph numbers in roman figures, "
    "and the styling of references in the notes (abbreviations written out, roman for arabic figures, \"Ibid.\" for the page it stands for). "
    "1863 numbers the paragraphs I–XLI: it begins §§ XXVIII and XXXII inside §§ 27 and 31 of 1747, which has no §§ 28 and 32. The notes of "
    "Pradier-Fodéré, signed P. P. F. (pp. 38, 45–46), are left out. Not found: changes that all three OCRs misread in the same way, and "
    "differences the OCR rules set aside as noise. Three words of the base may be misreadings of the 1747 transcription: présérer (E.26) and "
    "disférens (Diss.14), a long s for an f, and \"a plupart\" (Diss.14), where 1863 has \"La plupart\". They are listed as 1863 changes; the "
    "base was not checked against a copy of 1747. The misprints of 1747 that 1863 corrects stay in the text (propros, diviendroit, lorqu'elle).")


def mark(data_path):
    """Write the marks of the layer into a data.json of the edition (tools/transcription/essai_data.py calls this)."""
    L = json.load(open(LAYER, encoding='utf-8'))
    pb = json.load(open(os.path.join(ROOT, 'editions', ED, 'edition.json'), encoding='utf-8'))['viewer']['pageBreak']
    # only the Essai and the Dissertation, which 1863 reprints: the Dialogue (Dial.*) is not in 1863, and some of its sections open with a
    # paragraph mark at offset 0, which mark_data does not render back. The other sections are passed on as they stand.
    D0 = json.load(open(data_path, encoding='utf-8'))
    mine = lambda x: x['id'].startswith(('E.', 'Diss.'))
    assert {it['unit'] for it in L['items']} <= {x['id'] for x in D0['sections'] if mine(x)}
    tmp = data_path + '.e63.tmp'
    json.dump(dict(D0, sections=[x for x in D0['sections'] if mine(x)]), open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    M = {x['id']: x for x in mc.mark_data(tmp, L['items'], OLD_TITLE, pb)['sections']}
    os.remove(tmp)
    D = dict(D0, sections=[M.get(x['id'], x) for x in D0['sections']])
    json.dump(D, open(data_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    h = ' '.join(s['html'] + ' '.join(n['html'] for n in s['notes']) for s in D['sections'])
    return 'marked %s: %d items, %d spans of 1747 words, %d of 1863 words' % (os.path.relpath(data_path), len(L['items']), h.count('class="v73"'),
                                                                            h.count('class="d58"'))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'streams': cmd_streams()
    elif cmd == 'collate': cmd_collate()
    elif cmd == 'judge': cmd_judge()
    elif cmd == 'batches': cmd_batches()
    elif cmd == 'write': cmd_write()
    elif cmd == 'mark': mark(sys.argv[2])
    else: sys.exit('usage: essai_1863.py streams|collate|judge|batches|write|mark <data.json>')
