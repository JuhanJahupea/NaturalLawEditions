# vat_1758.py: the small changes between the first edition of Vattel's Droit des gens (Londres [Neuchâtel] 1758, 2 vols 4°) and
# the base of vattel-1773 (Neuchâtel 1773), added to the edition's layer changes-1773 (job 21 of
# docs/handoff-open-problems/CHANGES_LAYERS.md). The layer's first 67 items, found by the working edition (changes of 8 tokens or
# more), keep their wording; they get the facsimile's 1758 pages, and some their notes marked whole.
# Witness of 1758: the facsimile of the Classics of International Law (Washington: Carnegie Institution, 1916), vol. 1 (Préface,
# Préliminaires, Livres I-II) and vol. 2 (Livres III-IV), "reproduction of the edition of 1758" (Londres, 4°, v. 1 xxvi, 541 p.;
# v. 2 375 p.). Three scans of each volume on archive.org, three djvu OCRs:
#   vol. 1: ledroitdesgensou01vattuoft (T), ledroitdesgensou0001parm (P), ledroitdesgenso00laprgoog (G)
#   vol. 2: ledroitdesgensou02vattuoft (T), ledroitdesgensou0002parm (P), ledroitdesgenso00fenwgoog (G)
# The job named two other scans: bub_gb_92U8AAAAcAAJ is t. I (to II.2) of the 12° edition of 1758, ledroitdesgensou00vatt the
# Leide edition of 1758 (2 vols 4°, 228 and 162 pp.); both are other settings, not the first edition.
#   streams: parse the OCRs (main column, notes, margins apart) -> work/vattel1758/streams/<siglum>.pkl
#   collate: each part of each unit of 1773 against the three OCRs -> work/vattel1758/places.json, unaligned.json
#   judge:   the word-level vote at each place -> work/vattel1758/votes.json
#   batches: round 1 of the readers (Claude Sonnet; Claude Opus for a sample) -> work/vattel1758/read/in/, the jobs file
#   round2:  round 2 (Claude Opus): checks of a third of round 1, new places, notes again -> read/in/, the jobs file
#   relink:  the 1758 pages (facsimile on archive.org) of the first 67 items -> work/vattel1758/relink.json
#   apply:   the readings applied to the places, each change classed -> work/vattel1758/applied.json
#   record:  the decisions (DECIDE) applied -> editions/vattel-1773/provenance/changes-1758.json, the record of the layer's changes
#   layer:   the layer: its first items with the record merged in -> editions/vattel-1773/layers/changes-1773.json
#   mark <data.json> [--as-built]: the record written into the working edition's data.json (for tools/convert_vattel_1773.py)
# Usage: python3 -I tools/transcription/vat_1758.py streams|collate|judge|batches|round2|relink|apply|record|layer|mark
import collections, difflib, html, json, os, re, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
import mil_collate as mc

ED = 'vattel-1773'
W58 = os.path.join(WORK, 'vattel1758')
SCANS = {'T1': 'ledroitdesgensou01vattuoft', 'P1': 'ledroitdesgensou0001parm', 'G1': 'ledroitdesgenso00laprgoog',
         'T2': 'ledroitdesgensou02vattuoft', 'P2': 'ledroitdesgensou0002parm', 'G2': 'ledroitdesgenso00fenwgoog'}
TOKRE = re.compile(r"[^\W_]+|&")


def fold(s): return 'et' if s == '&' else mc.fold(s)


CALL = re.compile(r'\(\s*(?:[a-z]|\*+)\s*\)')


def toks(text):
    """[(folded token, start, end)]: words and figures; & is et. The note calls of 1773, (a) or (*), are left out."""
    calls = [m.span() for m in CALL.finditer(text)]
    return [(fold(m.group()), m.start(), m.end()) for m in TOKRE.finditer(text) if not any(a <= m.start() < b for a, b in calls)]


OCR_CALL = re.compile(r'[(\[{]\s*[a-zA-Z*«»]\s*[)\]}]?[,.;:]?|[a-zA-Z*]\s*[)\]}][,.;:]?')   # a note call (a), as the OCR reads it


class Stream(mc.Witness):
    """The djvu OCR of one scan of the facsimile, as two streams: the main column (running head, catchword and signature left
    out) and the notes (lines of the smaller type below the main column). Margin words (the § numbers and side titles of 1758)
    are left out by their place. toks: (folded token, leaf, line, word[, leaf2, line2, word2]) as in mil_collate.Witness."""

    def __init__(self, siglum):
        self.siglum = siglum; self.item = SCANS[siglum]
        self.imgdir = os.path.join(W58, 'img'); self.prefix = siglum
        x = open(os.path.join(W58, 'dl_' + self.item, self.item + '_djvu.xml'), encoding='utf-8', errors='replace').read()
        self.leaves = []; self.paras = []
        for obj in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
            wd = int(re.search(r'width="(\d+)"', obj).group(1)); ht = int(re.search(r'height="(\d+)"', obj).group(1))
            lines = []; para = []
            for pi, p in enumerate(re.findall(r'<PARAGRAPH>(.*?)</PARAGRAPH>', obj, re.S)):
                for l in re.findall(r'<LINE[^>]*>(.*?)</LINE>', p, re.S):
                    ws = []
                    for c, t in re.findall(r'<WORD coords="([^"]*)"[^>]*>([^<]*)</WORD>', l):
                        a = list(map(int, c.split(',')[:4]))
                        ws.append((html.unescape(t), (a[0], min(a[1], a[3]), a[2], max(a[1], a[3]))))
                    if ws: lines.append(ws); para.append(pi)
            self.leaves.append((wd, ht, lines)); self.paras.append(para)
        self.split()

    def split(self):
        self.head = {}; self.kind = []   # per leaf, per line: 'head', 'body', 'catch', 'note'; per word: margin or not
        self.margin = []
        for lf, (wd, ht, lines) in enumerate(self.leaves):
            k = ['body'] * len(lines); mg = [[False] * len(l) for l in lines]
            if not lines: self.kind.append(k); self.margin.append(mg); continue
            hs = [statistics.median([b[3] - b[1] for _, b in l]) for l in lines]
            # the main column: the left edge most lines start at, the right edge most long lines end at
            starts = [l[0][1][0] for l in lines if len(l) >= 5]
            L = statistics.median(starts) if starts else min(l[0][1][0] for l in lines)
            body_h = statistics.median([h for h, l in zip(hs, lines) if len(l) >= 5] or hs)
            # justified lines end at one place: the median end of the long lines; a word that starts past it is in the margin
            ends = [l[-1][1][2] for l in lines if len(l) >= 5]
            R = statistics.median(ends) if ends else wd
            for li, l in enumerate(lines):
                for wi, (w, b) in enumerate(l):
                    if b[0] > R + 0.15 * body_h or b[2] < L - 0.15 * body_h: mg[li][wi] = True
            # running head: the first line, short, with figures or capitals
            t = ' '.join(w for w, _ in lines[0]); letters = [c for c in t if c.isalpha()]
            up = sum(c.isupper() for c in letters) / max(1, len(letters))
            if len(lines[0]) <= 14 and (re.search(r'\d', t) or up > 0.6): k[0] = 'head'; self.head[lf] = t
            # notes: from the first line of small type after which every line is small, below the middle of the page
            small = [hs[li] < 0.8 * body_h and not all(mg[li]) for li in range(len(lines))]
            first_note = None
            for li in range(len(lines) - 1, 0, -1):
                if all(mg[li]): continue
                if small[li]: first_note = li
                else: break
            if first_note is not None and lines[first_note][0][1][1] > ht * 0.3:
                for li in range(first_note, len(lines)): k[li] = 'note'
            # catchword and signature: the last body line, of three words or fewer
            bl = [li for li in range(len(lines)) if k[li] == 'body' and not all(mg[li])]
            if bl:
                last = bl[-1]; ws = [w for (w, _), m in zip(lines[last], mg[last]) if not m]
                if len(ws) <= 3: k[last] = 'catch'
            self.kind.append(k); self.margin.append(mg)
        self.build()

    def build(self):
        self.streams = {}
        for part in ('body', 'note'):
            T = []
            for lf, (wd, ht, lines) in enumerate(self.leaves):
                if lf < FIRST.get(self.siglum, 0): continue   # the editor's introduction of 1916 quotes Vattel
                for li, l in enumerate(lines):
                    if self.kind[lf][li] != part: continue
                    for wi, (w, _) in enumerate(l):
                        if self.margin[lf][li][wi] or OCR_CALL.fullmatch(w.strip()): continue
                        for m in TOKRE.finditer(w): T.append((fold(m.group()), lf, li, wi))
            # words divided at a line end: joined (the 1773 text joins them)
            out = []; i = 0
            while i < len(T):
                t = T[i]; w = self.leaves[t[1]][2][t[2]][t[3]][0]; line = self.leaves[t[1]][2][t[2]]
                endw = all(self.margin[t[1]][t[2]][k] or not re.search(r'[^\W\d_]', line[k][0]) for k in range(t[3] + 1, len(line)))
                if i + 1 < len(T) and endw and re.search(r'[-¬]\W*$', w) and (T[i + 1][1], T[i + 1][2]) != (t[1], t[2]) \
                        and re.match(r'[a-zà-ÿſ]', self.leaves[T[i + 1][1]][2][T[i + 1][2]][T[i + 1][3]][0]):
                    out.append((t[0] + T[i + 1][0], t[1], t[2], t[3], T[i + 1][1], T[i + 1][2], T[i + 1][3])); i += 2; continue
                out.append(t); i += 1
            self.streams[part] = out
        self.use('body')

    def page_numbers(self):
        """leaf -> printed page of 1758 (an int, or a roman numeral as a string in the preface), from the running heads. A figure
        read wrong in a head (^33 for 533) gives an offset leaf - page that few heads share, or one far from the median of the
        volume: only offsets three heads or more give, within 20 of the median, are used, the most frequent within eight leaves."""
        if getattr(self, '_pn', None) is not None: return self._pn
        f0 = FIRST.get(self.siglum, 0); out = {}
        for roman in (False, True):
            got = {}
            for lf, t in self.head.items():
                if lf < f0: continue
                if roman:
                    ns = [roman_int(x) for x in re.findall(r'\b([ivxlcIVXLC]{1,6})\b', t) if 'PREF' in t.upper()]
                    ns = [n for n in ns if n]
                else: ns = [int(n) for n in re.findall(r'\b(\d{1,3})\b', t)]
                if len(ns) == 1: got[lf] = ns[0]
            off = collections.Counter(lf - n for lf, n in got.items())
            med = statistics.median(lf - n for lf, n in got.items()) if got else 0
            # a head far from the run of the volume (a figure lost: 33 for 533) is not used
            good = {lf: n for lf, n in got.items() if off[lf - n] >= 3 and abs(lf - n - med) <= 20}
            for lf in range(f0, len(self.leaves)):
                if lf in out: continue
                near = [(abs(k - lf), k - good[k]) for k in good if abs(k - lf) <= 8]
                if not near: continue
                cn = collections.Counter(o for _, o in near)
                c = max(cn, key=lambda o: (cn[o], -min(d for d, oo in near if oo == o)))
                n = lf - c
                if n >= 1 and (not roman or n <= 40): out[lf] = int_roman(n) if roman else n
        self._pn = out
        return out

    def use(self, part):
        if not hasattr(self, '_ix'): self._ix = {}
        if part not in self._ix:
            words = [t[0] for t in self.streams[part]]; ix = collections.defaultdict(list)
            for i in range(len(words) - 4): ix[tuple(words[i:i + 5])].append(i)
            self._ix[part] = (words, ix)
        self.toks = self.streams[part]; self.words, self.ix = self._ix[part]


_V = {}
def vocab(with_vattel=True):
    """Folded words of the French texts of the collection, with their counts: the French editions' text.json and the vision
    transcriptions of Barbeyrac's Grotius and Pufendorf. with_vattel=False leaves out the text of 1773 itself."""
    if with_vattel in _V: return _V[with_vattel]
    import glob
    C = collections.Counter()
    for f in sorted(glob.glob(os.path.join(ROOT, 'editions', '*', 'edition.json'))):
        e = json.load(open(f, encoding='utf-8'))
        if e.get('lang') != 'fr' or (e['id'] == ED and not with_vattel): continue
        for u in json.load(open(os.path.join(os.path.dirname(f), 'text.json'), encoding='utf-8'))['units']:
            for t in [u.get('text', '')] + [n.get('text', '') for n in u.get('notes', [])]: C.update(fold(m.group()) for m in TOKRE.finditer(t))
    for d in ('grotius-barbeyrac-1724', 'pufendorf-barbeyrac-1734'):
        for f in sorted(glob.glob(os.path.join(ROOT, 'texts', d, '*.json'))):
            C.update(fold(m.group()) for m in re.finditer(r'[^\W\d_]+', open(f, encoding='utf-8').read()))
    _V[with_vattel] = C
    return C


FIRST = {'T1': 78, 'P1': 78, 'G1': 80}   # the first leaf of the facsimile of 1758 (its title page); before it, Lapradelle's introduction
ROMAN_V = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100}


def roman_int(x):
    x = x.lower(); n = 0
    for k, ch in enumerate(x):
        v = ROMAN_V[ch]; n += -v if k + 1 < len(x) and ROMAN_V[x[k + 1]] > v else v
    return n if int_roman(n) == x else None


def int_roman(n):
    out = ''
    for v, r in ((100, 'c'), (90, 'xc'), (50, 'l'), (40, 'xl'), (10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')):
        while n >= v: out += r; n -= v
    return out


def stream(sg):
    """The parsed stream of a scan, cached in work/vattel1758/streams/."""
    import pickle
    fn = os.path.join(W58, 'streams', sg + '.pkl')
    src = os.path.join(W58, 'dl_' + SCANS[sg], SCANS[sg] + '_djvu.xml')
    if os.path.exists(fn) and os.path.getmtime(fn) > max(os.path.getmtime(src), os.path.getmtime(__file__)):
        S = Stream.__new__(Stream); S.__dict__.update(pickle.load(open(fn, 'rb'))); return S
    S = Stream(sg); os.makedirs(os.path.dirname(fn), exist_ok=True)
    d = {k: v for k, v in S.__dict__.items() if k not in ('_ix', '_pn')}; pickle.dump(d, open(fn, 'wb'))
    return S


def cmd_streams():
    for sg in SCANS:
        S = stream(sg)
        n = collections.Counter(k for kk in S.kind for k in kk)
        mg = sum(sum(map(sum, m)) for m in S.margin)
        print(sg, S.item, 'leaves', len(S.leaves), dict(n), 'margin words', mg, 'body toks', len(S.streams['body']), 'note toks', len(S.streams['note']))


# ---------- collation ----------
def units():
    return json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']


def layer():
    """The layer's first 67 items (the collation of 8 tokens or more), which the collation here starts from; not the items this
    script adds (ids ~s). After `layer` they carry the record's pages and whole notes: `record` gives the same record from them."""
    L = json.load(open(os.path.join(ROOT, 'editions', ED, 'layers', 'changes-1773.json'), encoding='utf-8'))
    L['items'] = [it for it in L['items'] if not re.search(r'~s\d+$', it['id'])]
    return L


def vol_of(uid): return '2' if uid.split('.')[0] in ('III', 'IV') else '1'


def parts(u):
    yield 't', u['text']
    for k, n in enumerate(u.get('notes', [])): yield 'n%d' % k, n['text']


FR_SMALL = {fold(w) for w in 'a à au aux ce ces de des du en et il ils je la le les leur lui ma me mes ne ni nous on ou où par pas qu que qui sa se ses si son sur ta te tu un une vos y'.split()}
ELIDED = {fold(w) for w in 'l d s n j c m t qu lorsqu puisqu quoiqu jusqu presqu'.split()}
# the OCR of the facsimile reads & as 5, 8c or Se and à as 4: digits where 1773 has none are read as these
DIGIT_AS = {'4': 'a', '5': 'et', '8': 'et', '8c': 'et', '3c': 'et', '6c': 'et', '9c': 'et'}
ROMAN_IL = {'il', 'ii', 'li', 'll', 'l1', '1l', 'i1', '11', 'h', 'ix', 'it'}


def spelling_fr(a, b):
    """a and b (folded words or joined words) differ only by period spellings of French: a consonant doubled or single, y and
    i, oi and ai, ez and es, x and s at the end of a word, sç and s, temps and tems, an e or u or h more or less (encor,
    avanture), ck and c, garentie and garantie."""
    if a == b: return True
    if {a, b} in ({'liv', 'livre'}, {'chap', 'chapitre'}, {'ch', 'chap'}, {'tom', 'tome'}, {'pag', 'page'}, {'p', 'pag'}, {'n', 'num'},
                  {'differend', 'different'}, {'differendf', 'differentf'}, {'guere', 'gueref'}, {'meme', 'memef'}, {'cent', 'centf'},
                  {'fond', 'fondf'}, {'jufqu', 'jufquef'}, {'neuchatel', 'neufchatel'}, {'penchant', 'panchant'}): return True
    for x, y in (('cenfe', 'fenfe'), ('mocq', 'moq'), ('oe', 'ae'), ('cq', 'q')):
        a, b = a.replace(x, y), b.replace(x, y)
    if a == b: return True
    if len(a) >= 7 and len(a) == len(b) and a[:-3] == b[:-3] and {a[-3:], b[-3:]} == {'ent', 'ant'}: return True   # independent, independant
    for x, y in (('garent', 'garant'), ('quand', 'quant'), ('ndf', 'nf'), ('mn', 'nn'), ('ck', 'c'), ('ct', 't'), ('y', 'i'), ('ei', 'ai'), ('ai', 'oi'), ('ez', 'ef'),
                 ('z', 'f'), ('x', 'f'), ('fc', 'f'), ('mp', 'm'), ('nt', 'n'),
                 ('ff', 'f'), ('ll', 'l'), ('tt', 't'), ('pp', 'p'), ('rr', 'r'), ('mm', 'm'), ('nn', 'n'), ('cc', 'c'), ('dd', 'd'), ('gg', 'g'),
                 ('bb', 'b'), ('ph', 'f'), ('th', 't')):
        a, b = a.replace(x, y), b.replace(x, y)
    if a == b: return True
    for tag, i1, i2, j1, j2 in mc.ops_of(a, b):
        x, y = a[i1:i2], b[j1:j2]
        if tag in ('insert', 'delete') and (x + y) in ('e', 'u', 'h'): continue
        return False
    return True


def kind1(a, b, V):
    """One word of 1773 (a) and of an OCR (b), folded: 'same', a kind of OCR confusion, or 'read' (a real difference)."""
    if a == b: return 'same'
    if spelling_fr(a, b): return 'spelling'
    if a in ROMAN_IL and b in ROMAN_IL: return 'letters'
    if a.isdigit() and b.isdigit(): return 'figure'
    if re.search(r'\d', a + b): return 'digit'
    if len(b) == 1 or len(a) == 1: return 'letters' if V.get(b, 0) == 0 or b not in FR_SMALL or a not in FR_SMALL else 'read'
    if mc.longs(a, b): return 'long s'
    if V.get(b, 0) < 2: return 'no word'
    if (mc.ocr_letters(a, b) or mc.longs(b, a)) and V.get(b, 0) * 100 < max(1, V.get(a, 0)): return 'ocr letters'
    return 'read'


def merge_elided(tt):
    """1773 tokens with an elided article or pronoun joined to the next word (l etat -> letat): the OCR often reads l' as one
    letter of the next word (petat, tetat)."""
    out = []; i = 0
    while i < len(tt):
        if tt[i] in ELIDED and i + 1 < len(tt): out.append(tt[i] + tt[i + 1]); i += 2
        else: out.append(tt[i]); i += 1
    return out


def kind(tt, wt, V, margin=()):
    """tt: 1773 tokens, wt: an OCR's tokens (folded). '=' where they are the same words (word division, period spelling,
    figures the OCR makes of & and à); 'read' (real words that differ) or 'figure' (figures that differ); else a kind of OCR
    confusion."""
    if tt == wt or ''.join(tt) == ''.join(wt) or (tt and wt and spelling_fr(''.join(tt), ''.join(wt))): return '='
    if not any(c.isdigit() for c in ''.join(tt)):
        wt = [DIGIT_AS.get(w, w) for w in wt if not (w.isdigit() and w not in DIGIT_AS)]
        if tt == wt or ''.join(tt) == ''.join(wt): return '='
    if not wt: return 'letters' if all(t in ELIDED for t in tt) else 'read'   # the OCR has no words where 1773 has some
    if not tt:
        if all(w in margin for w in wt): return 'margin'
        if all((len(w) <= 2 and w not in FR_SMALL) or w in ELIDED for w in wt): return 'letters'
        return 'read' if all(V.get(w, 0) >= 2 for w in wt) else 'no word'
    for x in (tt, merge_elided(tt)):
        if len(x) == len(wt):
            ks = [kind1(a, b, V) for a, b in zip(x, wt)]
            if x is not tt:   # an elided letter read as another letter: petat for l etat
                ks = ['same' if k != 'same' and len(a) == len(b) and a[1:] == b[1:] else k for k, a, b in zip(ks, x, wt)]
            if 'read' in ks: return 'read'
            if 'figure' in ks: return 'figure'
            ks = [k for k in ks if k not in ('same', 'spelling')]
            return sorted(ks)[0] if ks else '='
    a, b = ''.join(tt), ''.join(wt)
    if mc.ocr_letters(a, b) or mc.longs(a, b) or mc.longs(b, a): return 'ocr letters'
    if any(V.get(w, 0) < 2 for w in wt): return 'no word'
    if mc.lev(a, b) <= max(1, len(a) // 8) and all(len(w) <= 2 for w in set(wt) ^ set(tt)): return 'letters'
    return 'read'


def judge(pl):
    """The outcome of a place from the readings of the three OCRs: 'same' (no change: two OCRs read the 1773 words, or one does
    and no two agree on others), 'noise' (no OCR reads other real words), 'ocr' (a change: two or three OCRs agree on the same
    other real words, and none reads the 1773 words), 'read' (to be read on the page image)."""
    rs = [r for r in pl['reads'] if r]
    if not rs: return 'unaligned'
    E = sum(1 for r in rs if r['k'] == '=')
    real = [r for r in rs if r['k'] in ('read', 'figure')]
    grp = collections.Counter(r['w'] for r in real)
    top = max(grp.values()) if grp else 0
    if E >= 2: return 'same'
    if top >= 2: return 'read' if E else 'ocr'
    if E == 1: return 'same'
    if not real: return 'noise'
    return 'read'


HEADING = re.compile(r'(?:CHAPITRE [IVXL]+\.|LIVRE [IVX]+\b|FIN DU (?:TOME|PREMIER|SECOND))')


def regions(n, als):
    """The stretches of the 1773 tokens (0..n) where some OCR differs: [(a, b)], an insertion is (i, i)."""
    sp = sorted({(i1, i2) for al in als if al for _, i1, i2, _, _ in al[1]})
    out = []
    for a, b in sp:
        if out and a <= out[-1][1]: out[-1] = (out[-1][0], max(out[-1][1], b))
        else: out.append((a, b))
    return out


def align_window(T, W, leaves):
    """mil_collate.align within the stream tokens of the given leaves (no search by five-word runs)."""
    js = [j for j, t in enumerate(W.toks) if t[1] in leaves]
    if not js: return None
    a0, a1 = js[0], js[-1] + 1
    sm = difflib.SequenceMatcher(None, T, W.words[a0:a1], autojunk=False)
    bl = [b for b in sm.get_matching_blocks() if b.size >= 2]
    if not bl or sum(b.size for b in bl) < 0.4 * len(T): return None
    s0 = a0 + bl[0].b - bl[0].a; s1 = a0 + bl[-1].b + bl[-1].size + (len(T) - bl[-1].a - bl[-1].size)
    a0, a1 = max(a0, s0 - 3), min(a1, s1 + 3)
    win = W.words[a0:a1]
    sm = difflib.SequenceMatcher(None, T, win, autojunk=False)
    ops = []; eq = set(); m = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            eq.update(range(i1, i2)); m.update({i: a0 + j1 + (i - i1) for i in range(i1, i2)}); continue
        if i1 == 0 and tag == 'insert': continue
        if i2 == len(T) and tag == 'insert': continue
        if i1 == 0 and j2 - j1 > i2 - i1: j1 = j2 - (i2 - i1)
        if i2 == len(T) and j2 - j1 > i2 - i1: j2 = j1 + (i2 - i1)
        ops.append(('delete' if j1 == j2 else tag, i1, i2, a0 + j1, a0 + j2))
    return len(eq) / max(1, len(T)), ops, eq, m


def reading(al, W, a, b, n):
    """What an aligned OCR reads at 1773 tokens a..b: (tokens, j1, j2), or None where an end has no anchor."""
    if al is None: return None
    m = al[3]
    if a > 0 and a - 1 not in m: return None
    if b < n and b not in m: return None
    j1 = m[a - 1] + 1 if a > 0 else (m[b] - (b - a) if b < n else None)
    j2 = m[b] if b < n else (m[a - 1] + 1 + (b - a) if a > 0 else None)
    if j1 is None or j2 is None or j2 < j1: return None
    if j2 - j1 > 3 * (b - a) + 12: return None   # the stream runs off (a page of notes, a lost line)
    return W.words[j1:j2], j1, j2


def cmd_collate():
    V = vocab(); U = units(); L = layer()
    ST = {sg: stream(sg) for sg in SCANS}
    # what the first 67 items cover: the 1773 words they mark, the notes they add whole, the places of their 1758 readings
    cover = collections.defaultdict(set); whole = set(); oldpos = collections.defaultdict(set)
    for it in L['items']:
        for p, a, b in it.get('at', []): cover[(it['unit'], p)].update(range(a, b))
        for k in it.get('wholeNotes', []): whole.add((it['unit'], 'n%d' % k))
        for p, pos, _ in it.get('otherReadings', []): oldpos[(it['unit'], p)].add(pos)
    out = []; stat = collections.Counter(); used = collections.defaultdict(set); places = []; unal = []
    for u in U:
        v = vol_of(u['id']); Ws = [ST[s + v] for s in 'TPG']
        mtoks = {t for t, _, _ in toks(u.get('margin', ''))}
        for p, text in parts(u):
            if (u['id'], p) in whole: stat['parts added whole in 1773'] += 1; continue
            # a heading of the next chapter or book at the end of a unit's text (text.json keeps them there) is not compared
            m = HEADING.search(text); cut = m.start() if m and p == 't' else len(text)
            T = [t for t in toks(text) if t[1] < cut]; tt = [t[0] for t in T]
            if len(tt) < 5: stat['parts under 5 tokens'] += 1; continue
            als = []
            if p == 't': tleaves = {}
            for W in Ws:
                al = None
                for which in (('body', 'note') if p == 't' else ('note', 'body')):
                    W.use(which); al = mc.align(tt, W)
                    if al and al[0] >= 0.5: break
                    al = None
                if al is None and p != 't' and tleaves.get(W.siglum):   # a short or garbled note: on the leaves of its unit's text
                    lv = tleaves[W.siglum]
                    for which in ('note', 'body'):
                        W.use(which); al = align_window(tt, W, set(range(min(lv) - 1, max(lv) + 3)))
                        if al and al[0] >= 0.4: stat['notes aligned on their leaves'] += 1; break
                        al = None
                if al and p == 't': tleaves[W.siglum] = {W.toks[j][1] for j in al[3].values()}
                als.append((al, which if al else None))
                if al: used[(W.siglum, which)].update(al[3].values())
            stat['parts'] += 1; stat['parts aligned %d of 3' % sum(1 for a, _ in als if a)] += 1
            if not any(a for a, _ in als):
                unal.append({'unit': u['id'], 'part': p, 'tokens': len(tt), 'text': text,
                             'leaves': sorted(tleaves.get(Ws[0].siglum, set())) if p != 't' else []}); continue
            for a, b in regions(len(tt), [a for a, _ in als]):
                rd = []
                for (al, which), W in zip(als, Ws):
                    if al is None: rd.append(None); continue
                    W.use(which); r = reading(al, W, a, b, len(tt))
                    # a word divided otherwise at the edge of the stretch (pro mettre / promettre)
                    eq = r is not None and 0 < a and b < len(tt) and r[1] > 0 and ''.join(tt[a - 1:b + 1]) == ''.join(W.words[r[1] - 1:r[2] + 1])
                    rd.append(None if r is None else (r[0], r[1], r[2], which, eq))
                ca = T[a][1] if a < len(T) else len(text); cb = T[b - 1][2] if b > a else ca
                if a == b and a > 0: ca = cb = T[a - 1][2]
                cov = (u['id'], p) in cover and (any(q in cover[(u['id'], p)] for q in range(ca, cb)) or (a == b and ca in cover[(u['id'], p)]))
                if a == b and any(abs(ca - q) <= 2 for q in oldpos[(u['id'], p)]): cov = True
                ks = [None if r is None else '=' if r[4] else kind(tt[a:b], r[0], V, mtoks) for r in rd]
                places.append({'unit': u['id'], 'part': p, 'a': a, 'b': b, 'ca': ca, 'cb': cb, 'y1773': text[ca:cb], 'covered': cov,
                               'tt': tt[a:b], 'offs': [[t[1], t[2]] for t in T[a:b]],
                               'reads': [None if r is None else {'w': ' '.join(r[0]), 'j': [r[1], r[2]], 's': r[3], 'k': k} for r, k in zip(rd, ks)]})
    json.dump(places, open(os.path.join(W58, 'places.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(unal, open(os.path.join(W58, 'unaligned.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, n in sorted(stat.items()): print(k, n)
    print('places', len(places))


# ---------- the vote: each OCR's reading of a place aligned word by word with the 1773 words ----------
NEAR = {'same': 0.0, 'spelling': 0.0, 'letters': 0.2, 'long s': 0.2, 'ocr letters': 0.2, 'digit': 0.3}


def pair_cost(a, b, V):
    k = kind1(a, b, V)
    if k in NEAR: return NEAR[k], k
    if k == 'no word': return 0.3 + 0.5 * (1 - difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()), k
    return 1.0, k


def word_ops(tt, wt, V):
    """The steps that turn the 1773 words tt into an OCR's words wt at least cost: a word matched to a word (or two to one, one to
    two, for a word divided otherwise), dropped or added. Returns (ops, near): ops [(i1, i2, [OCR words])] where the OCR reads other
    real words, or none (i2 > i1, no words) or adds real words (i1 == i2); near: the positions of tt that the OCR reads as the 1773
    words, or as an OCR confusion of them."""
    n, m = len(tt), len(wt)
    INF = float('inf')
    C = [[INF] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]
    C[0][0] = 0.0
    real = lambda w: is_word(w, V)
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
            if j < m: steps.append((i, j + 1, 1.0 if real(wt[j]) else 0.3, 'add' if real(wt[j]) else 'noise'))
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


HEAD = {'le', 'droit', 'def', 'genf', 'liv', 'chap'}
ROMAN = re.compile(r'^[ivxlc]+$')


def is_word(w, V):
    """A word of the French texts (three times or more), with a vowel, or a figure."""
    return w.isdigit() or (re.search(r'[aeiouy]', w) is not None and (len(w) >= 2 or w in ('a', 'y')) and V.get(w, 0) >= 3)


def drop_head(wt):
    """OCR words with the running head of a page (LE DROIT DES GENS, LIV. I. CHAP. XI.) taken out."""
    out = []; i = 0
    while i < len(wt):
        if wt[i:i + 4] == ['le', 'droit', 'def', 'genf']: i += 4; continue
        if wt[i] in ('liv', 'chap') and i + 1 < len(wt) and ROMAN.match(wt[i + 1]) and i + 2 < len(wt) and wt[i + 2] in ('chap', 'ch'):
            i += 3 + (i + 3 < len(wt) and bool(ROMAN.match(wt[i + 3]))); continue
        out.append(wt[i]); i += 1
    return out


def same_words(x, y, V):
    if x == y: return True
    if len(x) == len(y): return all(a == b or pair_cost(a, b, V)[0] <= 0.3 or pair_cost(b, a, V)[0] <= 0.3 for a, b in zip(x, y))
    return difflib.SequenceMatcher(None, ''.join(x), ''.join(y), autojunk=False).ratio() >= 0.85


def vote(pl, V):
    """The changes the OCRs show at a place: [(i1, i2, words, support, against, outcome)]. outcome: 'ocr' (two or three OCRs
    read the same other real words for 1773 words, and none reads the 1773 words), 'read' (to be read on the page image: a word
    more or less in 1758, or OCRs that disagree), 'same' (one OCR only, and another reads the 1773 words; or two read a usual
    confusion of letters and the third the 1773 word), 'noise' (one OCR only, or no real word)."""
    tt = pl['tt']; per = []
    for r in pl['reads']:
        if r is None: per.append(None); continue
        wt = r['w'].split() if r['w'] else []
        if not any(c.isdigit() for c in ''.join(tt)): wt = [w for w in wt if not w.isdigit()]
        wt = drop_head(wt)
        per.append(([], set(range(len(tt)))) if r['k'] == '=' else word_ops(tt, wt, V))
    n_al = sum(1 for x in per if x)
    found = []
    for w, x in enumerate(per):
        if not x: continue
        for i1, i2, words in x[0]:
            if any(f[0] == i1 and f[1] == i2 and same_words(f[2], words, V) for f in found): continue
            sup = [v for v, y in enumerate(per) if y and any(o[0] == i1 and o[1] == i2 and same_words(o[2], words, V) for o in y[0])]
            if i1 < i2: ag = [v for v, y in enumerate(per) if y and v not in sup and all(q in y[1] for q in range(i1, i2))]
            else: ag = [v for v, y in enumerate(per) if y and v not in sup and not any(o[0] <= i1 <= o[1] for o in y[0])]
            # the words of the OCR that reads them all as real words, the first such in T, P, G
            best = next((o[2] for v in sup for o in per[v][0] if o[0] == i1 and o[1] == i2 and all(is_word(t, V) for t in o[2])), words)
            if words and not all(is_word(t, V) for t in best): out = 'same' if ag else 'noise'
            elif len(sup) >= 2 and not ag and words and i1 < i2:
                # other words: confirmed, unless the OCRs may share a misreading (one usual confusion of letters, a word cut short)
                # or the words do not match one for one; those, and a word more or less, are read
                a1 = tt[i1:i2]
                if len(a1) != len(best) or (len(a1) == 1 and (confusable(a1[0], best[0]) or cut_short(a1[0], best[0]))): out = 'read'
                else: out = 'ocr'
            elif len(sup) >= 2 and len(ag) == 1 and i2 - i1 == 1 and len(best) == 1 and confusable(tt[i1], best[0]): out = 'same'
            elif len(sup) >= 2: out = 'read'
            elif ag: out = 'same'
            else: out = 'noise'   # one OCR alone; the others read neither the 1773 words nor these
            found.append((i1, i2, best, sup, ag, out))
    return found


CONF = mc.PAIRS | {('u', 'i'), ('i', 'u'), ('n', 'u'), ('u', 'n'), ('e', 'i'), ('i', 'e'), ('o', 'a'), ('a', 'o'), ('f', 'l'), ('l', 'f'), ('l', 't'),
                   ('t', 'l'), ('u', 'ii'), ('ii', 'u'), ('u', 'ri'), ('m', 'in'), ('in', 'm')}


def cut_short(a, b):
    """One word the start or end of the other, two letters or more shorter (dans, da)."""
    return a != b and abs(len(a) - len(b)) > 1 and (a.startswith(b) or b.startswith(a) or a.endswith(b) or b.endswith(a))


def confusable(a, b):
    """One word read as another by one usual OCR confusion of letters (fut, fit)."""
    ops = mc.ops_of(a, b)
    return len(ops) == 1 and ops[0][0] == 'replace' and (a[ops[0][1]:ops[0][2]], b[ops[0][3]:ops[0][4]]) in CONF


def part_tokens(u, p):
    """The compared tokens of a part: a heading of the next chapter at the end of a unit's text is left out."""
    text = part_text(u, p); T = toks(text)
    m = HEADING.search(text); cut = m.start() if m and p == 't' else len(text)
    return [t for t in T if t[1] < cut]


def cmd_judge():
    """votes.json: the vote at each place. A change at the first or last word of a section or note is not compared ('edge'):
    the OCRs lose the large initial letter of a section ("ous" for Nous), and words divided between two sections of 1773."""
    V = vocab(); P = json.load(open(os.path.join(W58, 'places.json'), encoding='utf-8'))
    U = {u['id']: u for u in units()}; N = {}
    out = []; c = collections.Counter()
    for k, pl in enumerate(P):
        if pl['covered']: c['covered'] += 1; continue
        key = (pl['unit'], pl['part'])
        if key not in N: N[key] = len(part_tokens(U[pl['unit']], pl['part']))
        for i1, i2, words, sup, ag, o in vote(pl, V):
            if o in ('ocr', 'read') and (pl['a'] + i1 == 0 or pl['a'] + i2 == N[key]): o = 'edge'
            c[o] += 1
            out.append({'place': k, 'unit': pl['unit'], 'part': pl['part'], 'i': [pl['a'] + i1, pl['a'] + i2],
                        'y1773': ' '.join(pl['tt'][i1:i2]), 'y1758': ' '.join(words), 'support': sup, 'against': ag, 'outcome': o})
    # a confirmed change with another difference of any OCR next to it is read: the OCRs may have read only part of the change
    byp = collections.defaultdict(list)
    for x in out: byp[x['place']].append(x)
    for x in out:
        if x['outcome'] == 'ocr' and any(y is not x and y['i'][0] <= x['i'][1] + 1 and y['i'][1] >= x['i'][0] - 1 for y in byp[x['place']]):
            x['outcome'] = 'read'; c['ocr'] -= 1; c['read'] += 1
    json.dump(out, open(os.path.join(W58, 'votes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(dict(c))


# ---------- reader batches ----------
RD = os.path.join(W58, 'read')
JOBS = os.path.join(WORK, 'open_problems', 'readers')
PROMPT_READ = os.path.join(ROOT, 'tools', 'transcription', 'READ_PROMPT_V58.md')
PROMPT_NOTES = os.path.join(ROOT, 'tools', 'transcription', 'NOTES_PROMPT_V58.md')
SAMPLE = 40   # script-confirmed changes read again by Claude Opus, to measure the error of the vote


def part_text(u, p): return u['text'] if p == 't' else u['notes'][int(p[1:])]['text']


def context(pl, text, k=6):
    """before, words, after: the 1773 text at a place, k words either side."""
    T = toks(text)
    m = HEADING.search(text); cut = m.start() if m and pl['part'] == 't' else len(text)
    T = [t for t in T if t[1] < cut]
    a, b = pl['a'], pl['b']; ca, cb = pl['ca'], pl['cb']
    s0 = T[max(0, a - k)][1] if a > 0 else ca
    e1 = T[min(len(T), b + k) - 1][2] if b < len(T) else cb
    return text[s0:ca].strip(), text[ca:cb].strip(), text[cb:e1].strip()


def leaf_label(W, lf):
    pg = W.page_numbers().get(lf)
    return ('1758, t. %s, p. %s' % ('I' if W.siglum.endswith('1') else 'II', pg)) if pg else ('1758, scan %d' % lf)


def crop_place(pl, ST, out, k=6):
    """Crops of the lines of a place in the first OCR that reads it (T, else P, else G), and in a second scan of the same print."""
    v = vol_of(pl['unit']); got = []
    order = [w for w in range(3) if pl['reads'][w]]
    for w in (order[:2] if not os.path.exists(out) else []):
        r = pl['reads'][w]; W = ST['TPG'[w] + v]; W.use(r['s'])
        j1, j2 = r['j']; idx = list(range(max(0, j1 - k), min(len(W.toks), max(j2, j1 + 1) + k)))
        for lf, c in W.crop(idx, pad_lines=0, below=0):
            got.append(('%s (%s scan)' % (leaf_label(W, lf), 'first' if not got else 'second'), c))
    if got: mc.stack(got, out)
    w = order[0]; W = ST['TPG'[w] + v]; W.use(pl['reads'][w]['s'])
    lf = W.toks[pl['reads'][w]['j'][0] if pl['reads'][w]['j'][0] < len(W.toks) else -1][1]
    return lf, W


def link(W, lf): return 'https://archive.org/details/%s/page/n%d/mode/1up' % (W.item, lf)


def cmd_batches():
    import random
    U = {u['id']: u for u in units()}
    P = json.load(open(os.path.join(W58, 'places.json'), encoding='utf-8'))
    # round 1 was built from the vote before cut_short, confusable and next-to rules sent 104 more places to readers (round 2)
    VT = json.load(open(os.path.join(W58, 'votes_round1.json'), encoding='utf-8'))
    ST = {sg: stream(sg) for sg in SCANS}
    os.makedirs(os.path.join(RD, 'img'), exist_ok=True); os.makedirs(os.path.join(RD, 'in'), exist_ok=True)
    os.makedirs(os.path.join(RD, 'out'), exist_ok=True); os.makedirs(JOBS, exist_ok=True)
    read = sorted({x['place'] for x in VT if x['outcome'] == 'read'})
    ocr = sorted({x['place'] for x in VT if x['outcome'] == 'ocr'} - set(read))
    random.seed(1758); sample = sorted(random.sample(ocr, SAMPLE))
    items = {'r': [], 's': []}
    for tag, places in (('r', read), ('s', sample)):
        for n, k in enumerate(places):
            pl = P[k]; text = part_text(U[pl['unit']], pl['part'])
            key = '%s%03d' % (tag, n); img = os.path.join(RD, 'img', key + '.jpg')
            for t in range(4):   # archive.org at times gives an empty reply
                try: lf, W = crop_place(pl, ST, img); break
                except Exception as e:
                    if t == 3: raise
                    import time; time.sleep(20)
            before, words, after = context(pl, text)
            items[tag].append({'key': key, 'place': k, 'unit': pl['unit'], 'where': 'text' if pl['part'] == 't' else 'note',
                               'image': img, 'before': before, 'words': words, 'after': after, 'leaf': lf, 'scan': W.item})
    # notes of 1773 that no OCR found: present on the 1758 pages of their section, or not?
    L = layer(); unal = json.load(open(os.path.join(W58, 'unaligned.json'), encoding='utf-8'))
    cont = continuations(U, L, unal)
    notes = []
    for n, x in enumerate([x for x in unal if (x['unit'], x['part']) not in cont and x['part'] != 't']):
        u = U[x['unit']]; W = ST['T' + vol_of(x['unit'])]; key = 'n%03d' % n
        pages = []
        for lf in x['leaves'][:4]:
            fn = os.path.join(RD, 'img', '%s_p%d.jpg' % (key, lf)); W.page(lf, 1400).save(fn, quality=80); pages.append(fn)
        t = x['text']; w = t.split()
        notes.append({'key': key, 'unit': x['unit'], 'part': x['part'], 'mark': u['notes'][int(x['part'][1:])]['mark'],
                      'section_start': ' '.join(u['text'].split()[:12]), 'first': ' '.join(w[:10]), 'last': ' '.join(w[-8:]),
                      'words': len(w), 'pages': pages, 'leaves': x['leaves'][:4]})
    batches = []
    def split(xs, size):
        n = max(1, round(len(xs) / size)); q, r = divmod(len(xs), n); cut = [i * q + min(i, r) for i in range(n + 1)]
        return [xs[cut[i]:cut[i + 1]] for i in range(n)]
    jobs_s, jobs_o = [], []
    for b, xs in enumerate(split(items['r'], 25)):
        name = 'r%02d' % b; json.dump({'items': xs}, open(os.path.join(RD, 'in', name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs_s.append({'task': 'V58 %s: Vattel, Droit des gens, Londres 1758, read on the page, %d places' % (name, len(xs)), 'model': 'Claude Sonnet',
                       'prompt': 'Read %s and follow it. Read %s and write %s.' % (PROMPT_READ, os.path.join(RD, 'in', name + '.json'), os.path.join(RD, 'out', name + '.json'))})
    for b, xs in enumerate(split(notes, 6)):
        name = 'n%02d' % b; json.dump({'items': xs}, open(os.path.join(RD, 'in', name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs_s.append({'task': 'V58 %s: Vattel, Droit des gens, Londres 1758, notes looked for on the pages, %d notes' % (name, len(xs)), 'model': 'Claude Sonnet',
                       'prompt': 'Read %s and follow it. Read %s and write %s.' % (PROMPT_NOTES, os.path.join(RD, 'in', name + '.json'), os.path.join(RD, 'out', name + '.json'))})
    for b, xs in enumerate(split(items['s'], 20)):
        name = 's%02d' % b; json.dump({'items': xs}, open(os.path.join(RD, 'in', name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs_o.append({'task': 'V58 %s: Vattel, Droit des gens, Londres 1758, check of changes the OCRs agree on, %d places' % (name, len(xs)), 'model': 'Claude Opus',
                       'prompt': 'Read %s and follow it. Read %s and write %s.' % (PROMPT_READ, os.path.join(RD, 'in', name + '.json'), os.path.join(RD, 'out', name + '.json'))})
    json.dump(jobs_s + jobs_o, open(os.path.join(JOBS, 'vattel_1758_round1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('reader places', len(items['r']), 'sample', len(items['s']), 'notes', len(notes), 'continuations', len(cont),
          'jobs Sonnet', len(jobs_s), 'Opus', len(jobs_o))


def continuations(U, L, unal):
    """Unfound notes of 1773 that continue (mark 'cont') a note the first 67 items give as added in 1773, whole or to its end:
    {(unit, part): item id}."""
    out = {}
    for x in unal:
        if x['part'] == 't': continue
        k = int(x['part'][1:]); u = U[x['unit']]
        if u['notes'][k]['mark'] != 'cont' or k == 0: continue
        prev = len(u['notes'][k - 1]['text'])
        for it in L['items']:
            if it['unit'] != x['unit']: continue
            if k - 1 in it.get('wholeNotes', []) or any(p == 'n%d' % (k - 1) and b >= prev - 2 for p, a, b in it.get('at', [])):
                out[(x['unit'], x['part'])] = it['id']
    return out


PROMPT_CHECK = os.path.join(ROOT, 'tools', 'transcription', 'CHECK_PROMPT_V58.md')
SAMPLE2 = 25   # a second sample of the confirmed changes, after the stricter vote
AGAIN = ('n000', 'n001', 'n002', 'n009', 'n012')
PROBLEM = ('not in', 'not found', 'not visible', 'cut', 'cannot', 'illegible', 'wrong crop', 'catchword')


def load_round(tags):
    """{key: (input item, output record)} for the batches of round 1 whose names start with the given letters."""
    out = {}
    for fn in sorted(os.listdir(os.path.join(RD, 'in'))):
        if fn[0] not in tags or not fn.endswith('.json'): continue
        I = json.load(open(os.path.join(RD, 'in', fn), encoding='utf-8'))['items']
        op = os.path.join(RD, 'out', fn)
        O = json.load(open(op, encoding='utf-8')) if os.path.exists(op) else {}
        O = {r['key']: r for r in O.get('readings', O.get('notes', O.get('checks', [])))}
        for x in I: out[x['key']] = (x, O.get(x['key']))
    return out


def text_leaves(P, unit):
    """The leaves of the first scan where the OCR reads the text of a section."""
    got = set()
    for pl in P:
        if pl['unit'] == unit and pl['part'] == 't' and pl['reads'][0]: got.add(pl['reads'][0]['j'][0])
    return got


def save_pages(W, key, leaves):
    fns = []
    for lf in leaves:
        if lf < 0 or lf >= len(W.leaves): continue
        fn = os.path.join(RD, 'img', '%s_p%d.jpg' % (key, lf))
        if not os.path.exists(fn): W.page(lf, 1400).save(fn, quality=80)
        fns.append(fn)
    return fns


def cmd_round2():
    """Round 2, all Claude Opus: a third of the Claude Sonnet readings, every unsure or troubled one, checked on the image
    (c batches); the places the stricter vote sends to readers, read (q batches); the notes looked for on too few pages,
    looked for again on more (m batch)."""
    import random
    U = {u['id']: u for u in units()}
    P = json.load(open(os.path.join(W58, 'places.json'), encoding='utf-8'))
    VT = json.load(open(os.path.join(W58, 'votes.json'), encoding='utf-8'))
    ST = {sg: stream(sg) for sg in SCANS}
    R1 = load_round('r'); S1 = load_round('s'); N1 = load_round('n')
    # checks
    trouble = sorted(k for k, (x, r) in R1.items() if r is None or r['same'] == 'unsure' or not r['reads'].strip()
                     or '[?]' in r['reads'] or any(w in (r.get('note') or '').lower() for w in PROBLEM))
    rest = sorted(set(R1) - set(trouble)); random.seed(58)
    pick = []
    for same in ('yes', 'no'):
        xs = [k for k in rest if R1[k][1]['same'] == same]; pick += random.sample(xs, round(len(xs) / 3))
    checks = []
    for k in sorted(set(pick) | set(trouble)):
        x, r = R1[k]; it = {f: x[f] for f in ('key', 'unit', 'where', 'image', 'before', 'words', 'after')}
        it['reading'] = r['reads'] if r else ''; it['reader_note'] = (r.get('note') or '') if r else ''
        if k in trouble:
            W = ST['T' + vol_of(x['unit'])]
            lv = sorted({x['leaf'], x['leaf'] + 1} | set(sorted(text_leaves(P, x['unit']))[:2]))[:4]
            it['pages'] = save_pages(W, 'c' + k, lv)
        checks.append(it)
    # new places to read
    done = {x['place'] for x, _ in list(R1.values()) + list(S1.values())}
    new = sorted({x['place'] for x in VT if x['outcome'] == 'read'} - done)
    # and a second sample of the changes the stricter vote confirms, never read yet
    conf = sorted({x['place'] for x in VT if x['outcome'] == 'ocr'} - {x['place'] for x in VT if x['outcome'] == 'read'} - done)
    random.seed(59); sample2 = sorted(random.sample(conf, SAMPLE2))
    reads = []
    for n, k in enumerate(new + sample2):
        pl = P[k]; text = part_text(U[pl['unit']], pl['part']); key = ('q%03d' % n) if n < len(new) else ('p%03d' % (n - len(new)))
        img = os.path.join(RD, 'img', key + '.jpg')
        for t in range(4):
            try: lf, W = crop_place(pl, ST, img); break
            except Exception:
                if t == 3: raise
                import time; time.sleep(20)
        before, words, after = context(pl, text)
        reads.append({'key': key, 'place': k, 'unit': pl['unit'], 'where': 'text' if pl['part'] == 't' else 'note',
                      'image': img, 'before': before, 'words': words, 'after': after, 'leaf': lf, 'scan': W.item})
    # notes again: those the readers judged absent or unsure only on the pages given, while the section runs on (the
    # coordinator's list from the first readers' notes)
    again = []
    for k, (x, r) in sorted(N1.items()):
        if k not in AGAIN: continue
        W = ST['T' + vol_of(x['unit'])]; lv = x['leaves']
        it = dict(x); it['key'] = 'm' + k[1:]
        it['pages'] = save_pages(W, 'm' + k[1:], list(range(lv[0], lv[-1] + 5)))
        it['first_reader'] = r.get('note', ''); again.append(it)
    def split(xs, size):
        n = max(1, round(len(xs) / size)); q, r = divmod(len(xs), n); cut = [i * q + min(i, r) for i in range(n + 1)]
        return [xs[cut[i]:cut[i + 1]] for i in range(n)]
    jobs = []
    sam = [x for x in reads if x['key'][0] == 'p']; reads = [x for x in reads if x['key'][0] == 'q']
    for tag, xs, size, prompt, what in (('c', checks, 25, PROMPT_CHECK, 'check of first readings'), ('q', reads, 25, PROMPT_READ, 'read on the page'),
                                        ('p', sam, 25, PROMPT_READ, 'check of changes the OCRs agree on'),
                                        ('m', again, 10, PROMPT_NOTES, 'notes looked for again on more pages')):
        for b, ys in enumerate(split(xs, size) if xs else []):
            name = '%s%02d' % (tag, b)
            json.dump({'items': ys}, open(os.path.join(RD, 'in', name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            jobs.append({'task': 'V58 %s: Vattel, Droit des gens, Londres 1758, %s, %d %s' % (name, what, len(ys), 'notes' if tag == 'm' else 'places'),
                         'model': 'Claude Opus',
                         'prompt': 'Read %s and follow it. Read %s and write %s.' % (prompt, os.path.join(RD, 'in', name + '.json'), os.path.join(RD, 'out', name + '.json'))})
    json.dump(jobs, open(os.path.join(JOBS, 'vattel_1758_round2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('checks', len(checks), '(trouble %d)' % len(trouble), 'new reads', len(new), 'second sample', len(sam), 'of', len(conf),
          'notes again', len(again), 'jobs', len(jobs),
          'pages', sum(len(x.get('pages', [])) for x in checks + again))


# ---------- pages of 1758 for the items: the facsimile on archive.org ----------
CALLS = re.compile(r'[\(\[]\s*(?:[a-z]|\*+)\s*[\)\]]')
_AL = {}


def aligned(u, p, W):
    """{1773 token index: stream index} of a part of a unit in a scan's OCR (main column for the text, notes for a note), or {}."""
    key = (u['id'], p, W.siglum)
    if key not in _AL:
        T = part_tokens(u, p); tt = [t[0] for t in T]; m = {}
        for which in (('body', 'note') if p == 't' else ('note', 'body')):
            W.use(which); al = mc.align(tt, W) if len(tt) >= 3 else None
            if al and al[0] >= 0.4: m = {i: (which, j) for i, j in al[3].items()}; break
        _AL[key] = (T, m)
    return _AL[key]


def leaf_at(u, p, pos, ST):
    """(scan, leaf) of 1758 where the 1773 character pos of a part stands: the nearest word the OCR matches; for a note 1758 lacks,
    where its call stands in the text. None if no OCR finds the place."""
    if p != 't':
        T, m = aligned(u, p, ST['P' + vol_of(u['id'])])
        if not m: T, m = aligned(u, p, ST['T' + vol_of(u['id'])])
        if not m:   # a note 1758 lacks: its call in the text (a note marked cont goes with the call of the note before)
            k = int(p[1:]); notes = u['notes']
            while k > 0 and notes[k]['mark'] in ('cont', ''): k -= 1
            n = sum(1 for x in notes[:k] if x['mark'] not in ('cont', ''))
            calls = [c.start() for c in CALLS.finditer(u['text'])]
            pos = calls[n] if n < len(calls) else len(u['text']); p = 't'
    for sg in 'PTG':   # the Parma scan first: its running heads give the pages without a gap
        W = ST[sg + vol_of(u['id'])]; T, m = aligned(u, p, W)
        if not m: continue
        i = next((k for k, t in enumerate(T) if t[2] > pos), len(T) - 1)
        best = min(m, key=lambda k: (abs(k - i), k))
        which, j = m[best]; W.use(which)
        return W, W.toks[j][1]
    return None


def page_ref(W, lf, lf2=None):
    """otherPages and otherLink of a place of 1758: printed page(s) by the running heads, and the leaf of the scan on archive.org."""
    tome = 'I' if W.siglum.endswith('1') else 'II'
    pn = W.page_numbers(); a = pn.get(lf); b = pn.get(lf2) if lf2 is not None else None
    if a is None: pages = '1758, t. %s, scan %d' % (tome, lf)
    elif b is not None and b != a: pages = '1758, t. %s, pp. %s-%s' % (tome, a, b)
    else: pages = '1758, t. %s, p. %s' % (tome, a)
    return pages, 'https://archive.org/details/%s/page/n%d/mode/1up' % (W.item, lf)


def cmd_relink():
    """The pages of 1758 for the first 67 items, which linked a PDF on one computer (zotero://): from the alignment of the item's
    place with the OCR of the facsimile. -> work/vattel1758/relink.json"""
    U = {u['id']: u for u in units()}; L = layer(); ST = {sg: stream(sg) for sg in SCANS}
    out = {}
    for it in L['items']:
        u = U[it['unit']]
        if it.get('at'): p, a, b = it['at'][0]; p2, _, b2 = it['at'][-1]
        elif it.get('otherReadings'): p, a, _ = it['otherReadings'][0]; b = a; p2, b2 = p, a
        else: p, a, b, p2, b2 = 't', 0, 0, 't', 0
        r1 = leaf_at(u, p, a, ST); r2 = leaf_at(u, p2, max(0, b2 - 1), ST)
        if r1 is None: out[it['id']] = None; continue
        W, lf = r1; lf2 = r2[1] if r2 and r2[0] is W and 0 <= r2[1] - lf <= 6 else None
        pages, link = page_ref(W, lf, lf2)
        out[it['id']] = {'otherPages': pages, 'otherLink': link, 'old': it['otherPages']}
    json.dump(out, open(os.path.join(W58, 'relink.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, v in out.items(): print(k, v and (v['old'], '->', v['otherPages']))


# ---------- applying the readings ----------
def clean_reading(r):
    """A reader's copy as one line: a word divided at a line end joined, other line ends as spaces, note calls out."""
    r = re.sub(r'-\s*\|\s*', '', r); r = r.replace('|', ' ')
    r = CALL.sub('', r)
    return re.sub(r'\s+', ' ', r).strip()


def rtoks(r):
    return [(fold(m.group()), m.start(), m.end()) for m in TOKRE.finditer(r)]


def same_word(a, b):
    return a == b or (a.isdigit() and b.isdigit() and a == b) or spelling_fr(a, b)


def diff_words(tt, rt):
    """The changes between the 1773 words tt and a reading's words rt, at least cost: [(i1, i2, j1, j2)]. Words equal in the
    spelling of the period match; a word divided otherwise (celui ci, celuici) matches."""
    n, m = len(tt), len(rt); INF = float('inf')
    C = [[INF] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]; C[0][0] = 0.0
    for i in range(n + 1):
        for j in range(m + 1):
            c = C[i][j]
            if c == INF: continue
            st = []
            if i < n and j < m:
                st.append((i + 1, j + 1, 0.0 if same_word(tt[i], rt[j]) else 0.9 + 0.1 * (1 - difflib.SequenceMatcher(None, tt[i], rt[j]).ratio()), 'm'))
            if i + 1 < n and j < m and same_word(tt[i] + tt[i + 1], rt[j]): st.append((i + 2, j + 1, 0.1, 'j'))
            if i < n and j + 1 < m and same_word(tt[i], rt[j] + rt[j + 1]): st.append((i + 1, j + 2, 0.1, 'j'))
            if i < n: st.append((i + 1, j, 1.0, 'd'))
            if j < m: st.append((i, j + 1, 1.0, 'a'))
            for i2, j2, x, k in st:
                if c + x < C[i2][j2] - 1e-9: C[i2][j2] = c + x; B[i2][j2] = (i, j, x)
    path = []; i, j = n, m
    while (i, j) != (0, 0):
        pi, pj, x = B[i][j]; path.append((pi, i, pj, j, x)); i, j = pi, pj
    path.reverse(); ops = []; cur = None
    for i1, i2, j1, j2, x in path:
        if x >= 0.5:
            if cur and cur[1] == i1 and cur[3] == j1: cur[1] = i2; cur[3] = j2
            else: cur = [i1, i2, j1, j2]; ops.append(cur)
        else: cur = None
    return [tuple(o) for o in ops]


PLURAL_DET = {fold(w) for w in 'les des ces mes tes ses nos vos leurs aux plusieurs tous toutes quelques certains certaines ils elles'.split()}


def lev1(a, b):
    """One letter added, dropped or changed."""
    if a == b or abs(len(a) - len(b)) > 1: return False
    ops = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
    bad = [o for o in ops if o[0] != 'equal']
    return len(bad) == 1 and max(o[2] - o[1] for o in bad) <= 1 and max(o[4] - o[3] for o in bad) <= 1


HOMOPHONE = [{'ce', 'fe'}, {'cef', 'fef'}, {'ceft', 'feft'}, {'et', 'eft'}, {'on', 'ont'}, {'fon', 'font'}, {'leur', 'leurf'},
             {'par', 'paf'}, {'ou', 'au'}, {'fi', 'ci'}]


SING_INV = {fold(w) for w in 'tems temps corps pays cas bras fois progrès succès dos poids prix choix avis repos procès'.split()}


def classify(t73, t58, before, after, V0, V):
    """What a change is: ('change', ''), ('correction', why) where 1758 is misprinted and 1773 right, ('misprint', why) where 1773
    is a clear slip of the press and 1758 has the right word, ('doubt', why) where it may be either."""
    word = lambda w: w.isdigit() or V0.get(w, 0) >= 2 or V.get(w, 0) >= 3
    if not t58:   # 1773 has words more: a doubled word is a slip
        if (before and t73[0] == before[-1]) or (after and t73[-1] == after[0]) or (len(t73) == 2 and t73[0] == t73[1]):
            return 'misprint', 'doubled word in 1773'
        return 'change', ''
    if not t73: return 'change', ''
    if any(not word(w) for w in t73) and all(word(w) for w in t58) and len(''.join(t73)) >= 2:
        return 'misprint', 'no such word in 1773'
    if any(not word(w) for w in t58) and all(word(w) for w in t73): return 'correction', 'no such word in 1758'
    if len(t73) == 1 and len(t58) == 1:
        a, b = t73[0], t58[0]; nxt = after[0] if after else ''; prv = before[-1] if before else ''
        noun_pl = re.search(r'[fx]$', nxt) is not None and nxt not in SING_INV
        verb_pl = re.search(r'(ent|ont)$', nxt) is not None and nxt != 'dont'
        if b in (a + 'f', a + 'x'):
            # an article, a possessive or a pronoun in the singular before a plural; a singular after a plural article
            if (a in ('le', 'leur') and noun_pl) or (a in ('il', 'elle') and verb_pl) or (prv in PLURAL_DET and prv not in ('ilf', 'ellef')):
                return 'misprint', 'agreement in 1773'
            return 'doubt', 'singular or plural'
        if a in (b + 'f', b + 'x') and ((b in ('le', 'leur') and noun_pl) or (b in ('il', 'elle') and verb_pl)): return 'correction', 'agreement in 1758'
        if lev1(a, b) or {a, b} in HOMOPHONE: return 'doubt', 'one letter or a word of like sound'
    return 'change', ''


def disp_forms():
    """folded word -> its most frequent spelling in the French texts of the collection (accents kept, long s as s)."""
    if 'forms' in _V: return _V['forms']
    import glob
    C = collections.defaultdict(collections.Counter)
    for f in sorted(glob.glob(os.path.join(ROOT, 'editions', '*', 'edition.json'))):
        e = json.load(open(f, encoding='utf-8'))
        if e.get('lang') != 'fr' or e['id'] == ED: continue
        for u in json.load(open(os.path.join(os.path.dirname(f), 'text.json'), encoding='utf-8'))['units']:
            for t in [u.get('text', '')] + [n.get('text', '') for n in u.get('notes', [])]:
                for m in TOKRE.finditer(t): C[fold(m.group())][m.group().lower()] += 1
    _V['forms'] = {k: c.most_common(1)[0][0] for k, c in C.items()}
    return _V['forms']


def readings():
    """The 1758 reading of each place read: {place (index in places_round1.json): (reading, who, note)}. A Claude Sonnet reading
    stands where Claude Opus checked it right; Claude Opus's stands where it corrected it or read the place itself. None where
    the readers were unsure or the place was not found."""
    out = {}; stat = collections.Counter()
    R1 = load_round('r'); C = load_round('c'); S = load_round('s'); Q = load_round('q'); PP = load_round('p')
    for k, (x, r) in R1.items():
        chk = C.get(k)
        if chk and chk[1]:
            c = chk[1]; stat['checked ' + c['verdict']] += 1
            if c['verdict'] == 'right': out[x['place']] = (r['reads'], 'Claude Sonnet, checked by Claude Opus', r.get('note', ''))
            elif c['verdict'] == 'corrected': out[x['place']] = (c['reads'], 'Claude Opus (correcting Claude Sonnet)', c.get('note', ''))
            elif c['verdict'] == 'absent': out[x['place']] = ('', 'Claude Opus', c.get('note', ''))
            else: out[x['place']] = None
        elif r is None or r['same'] == 'unsure' or not r['reads'].strip(): out[x['place']] = None; stat['sonnet unsure'] += 1
        else: out[x['place']] = (r['reads'], 'Claude Sonnet', r.get('note', '')); stat['sonnet only'] += 1
    for src in (S, Q, PP):
        for k, (x, r) in src.items():
            if r is None or r['same'] == 'unsure' or not r['reads'].strip(): out[x['place']] = None; stat['opus unsure'] += 1
            else: out[x['place']] = (r['reads'], 'Claude Opus', r.get('note', '')); stat['opus read'] += 1
    return out, stat


def place_leaf(pl, ST, end=False):
    """(scan, leaf) of a place: the Parma scan first, else Toronto, else Google."""
    v = vol_of(pl['unit'])
    for w in (1, 0, 2):
        r = pl['reads'][w]
        if not r: continue
        W = ST['TPG'[w] + v]; W.use(r['s']); j = (max(r['j'][1] - 1, r['j'][0]) if end else r['j'][0])
        if j < len(W.toks): return W, W.toks[j][1]
    return None


# Decisions on the changes the rules leave doubtful, or class otherwise, made on the 1773 context and both readings (Claude Opus,
# 2026-12-30), keyed unit|part|first token|end token: M a clear slip of the press in 1773 where 1758 has the right word (listed for
# docs/OPEN_PROBLEMS.md, not an item), K a change, D a change that may be a slip of 1773 (an item that says so), C a misprint of 1758
# that 1773 corrects, S a difference of spelling or figures only (no item), X a reading of the OCRs only that may be their misreading
# (no item).
DECIDE = {
    'IV.68|t|589|590': 'S',
    'I.119|t|96|97': 'K', 'I.128|t|222|223': 'X', 'I.133|t|450|452': 'M', 'I.134|t|133|134': 'K', 'I.135|t|52|53': 'K',
    'I.139|t|13|14': 'M', 'I.141|t|20|21': 'K', 'I.143|t|205|206': 'K', 'I.146|n4|15|16': 'M', 'I.146|t|256|257': 'M',
    'I.150|t|74|75': 'M', 'I.153|t|47|48': 'K', 'I.154|t|407|408': 'K', 'I.156|t|44|45': 'M', 'I.171|t|422|423': 'M',
    'I.172|t|200|201': 'M', 'I.179|t|454|455': 'K', 'I.180|t|219|220': 'K', 'I.183|t|36|37': 'M', 'I.190|t|160|161': 'M',
    'I.191|t|52|53': 'K', 'I.202|t|97|98': 'K', 'I.214|t|47|48': 'D', 'I.261|t|72|73': 'C', 'I.264|t|101|103': 'K',
    'I.282|t|61|62': 'K', 'I.285|t|34|35': 'M', 'I.3|t|58|59': 'D', 'I.48|t|90|91': 'D', 'I.51|t|1137|1138': 'X',
    'I.69|t|250|251': 'M', 'I.96|t|127|128': 'K', 'II.117|t|80|81': 'M', 'II.119|t|96|97': 'K', 'II.121|t|103|104': 'C',
    'II.122|t|186|187': 'S', 'II.128|t|42|43': 'M', 'II.136|t|288|289': 'K', 'II.141|t|558|559': 'K', 'II.149|t|131|132': 'M',
    'II.152|t|100|101': 'K', 'II.160|t|113|114': 'K', 'II.163|t|241|242': 'K', 'II.166|t|32|33': 'K', 'II.16|t|474|475': 'K',
    'II.174|t|106|107': 'K', 'II.175|t|12|13': 'M', 'II.175|t|871|872': 'M', 'II.186|t|98|99': 'K', 'II.195|t|21|22': 'K',
    'II.197|t|108|109': 'K', 'II.197|t|321|322': 'K', 'II.200|t|20|21': 'C', 'II.201|t|142|143': 'D', 'II.202|t|107|108': 'M',
    'II.211|t|1206|1207': 'D', 'II.211|t|30|31': 'M', 'II.212|t|20|21': 'K', 'II.218|t|141|142': 'C', 'II.221|t|35|37': 'M',
    'II.226|t|45|46': 'K', 'II.235|t|88|89': 'C', 'II.249|t|294|295': 'M', 'II.249|t|427|428': 'M', 'II.253|t|109|110': 'K',
    'II.268|t|168|169': 'M', 'II.277|t|140|141': 'M', 'II.277|t|166|167': 'M', 'II.280|t|435|436': 'K', 'II.284|t|99|100': 'K',
    'II.290|n0|20|21': 'X', 'II.296|t|374|375': 'K', 'II.297|t|84|85': 'M', 'II.299|t|199|199': 'D', 'II.299|t|63|64': 'M',
    'II.309|t|101|102': 'M', 'II.309|t|644|645': 'M', 'II.310|t|28|29': 'M', 'II.311|t|113|114': 'D', 'II.317|t|57|58': 'D',
    'II.326|t|48|49': 'M', 'II.329|t|601|602': 'M', 'II.330|t|85|86': 'M', 'II.331|t|166|167': 'K', 'II.332|t|415|416': 'K',
    'II.339|t|69|70': 'K', 'II.344|t|5|6': 'D', 'II.350|t|56|57': 'K', 'II.37|t|140|141': 'M', 'II.37|t|144|144': 'M',
    'II.40|t|98|99': 'K', 'II.41|n0|6|7': 'K', 'II.45|n0|9|10': 'K', 'II.48|t|56|57': 'K', 'II.58|t|270|271': 'M',
    'II.5|t|265|266': 'K', 'II.5|t|282|283': 'K', 'II.61|t|117|118': 'K', 'II.62|t|180|181': 'M', 'II.78|t|168|169': 'K',
    'II.9|t|44|45': 'D', 'III.108|t|4|5': 'K', 'III.109|t|146|147': 'D', 'III.112|t|146|148': 'S', 'III.112|t|206|207': 'D',
    'III.128|t|16|17': 'K', 'III.129|t|102|103': 'K', 'III.130|t|51|52': 'K', 'III.13|t|288|289': 'K', 'III.143|t|835|836': 'M',
    'III.151|t|545|546': 'M', 'III.155|t|6|7': 'K', 'III.158|t|150|151': 'X', 'III.190|t|55|56': 'M', 'III.19|t|319|322': 'K',
    'III.201|t|145|146': 'D', 'III.209|t|45|46': 'M', 'III.213|t|88|89': 'D', 'III.244|t|128|129': 'S',
    'III.244|t|195|196': 'S', 'III.244|t|536|537': 'S', 'III.247|t|160|161': 'C', 'III.276|t|23|25': 'M',
    'III.281|t|178|179': 'K', 'III.281|t|221|222': 'K', 'III.287|t|3|4': 'M', 'III.295|t|353|354': 'K', 'III.30|t|205|207': 'M',
    'III.31|t|105|106': 'M', 'III.35|t|66|67': 'M', 'III.36|t|75|76': 'M', 'III.43|t|48|49': 'K', 'III.4|t|240|241': 'M',
    'III.50|t|592|593': 'K', 'III.60|t|120|121': 'M', 'III.68|t|92|93': 'D', 'III.95|t|60|61': 'X', 'IV.101|t|71|72': 'M',
    'IV.110|t|306|307': 'K', 'IV.11|t|330|331': 'K', 'IV.126|t|132|133': 'K', 'IV.22|t|66|67': 'M', 'IV.31|t|353|354': 'S',
    'IV.34|t|272|274': 'S', 'IV.42|t|22|23': 'M', 'IV.44|t|13|14': 'D', 'IV.70|t|108|109': 'D', 'IV.74|t|171|172': 'M',
    'IV.79|t|381|382': 'C', 'IV.87|t|144|145': 'K', 'Pref.23|n0|37|38': 'X', 'Pref.3|t|90|91': 'M', 'Prelim.19|t|22|23': 'M',
    'Prelim.23|t|97|98': 'K',
}


def cmd_apply():
    """The changes of 1758 at the places read and the places the vote confirms -> work/vattel1758/applied.json: items for the
    layer, 1773 misprints, places left out. Decisions on doubtful places: DECIDE."""
    U = {u['id']: u for u in units()}; V0 = vocab(False); V = vocab(); F = disp_forms()
    P0 = json.load(open(os.path.join(W58, 'places_round1.json'), encoding='utf-8'))
    P1 = json.load(open(os.path.join(W58, 'places.json'), encoding='utf-8'))
    VT = json.load(open(os.path.join(W58, 'votes.json'), encoding='utf-8'))
    ST = {sg: stream(sg) for sg in SCANS}
    RD_, rstat = readings()
    key = lambda p: (p['unit'], p['part'], p['ca'], p['cb'])
    readkeys = {key(P0[k]) for k in RD_}
    ops = []; stat = collections.Counter(rstat); left = []
    # 1. the places read
    for k, rd in sorted(RD_.items()):
        pl = P0[k]; u = U[pl['unit']]; text = part_text(u, pl['part']); T = part_tokens(u, pl['part'])
        if rd is None: left.append({'unit': pl['unit'], 'part': pl['part'], 'y1773': pl['y1773'], 'why': 'readers unsure'}); stat['left: unsure'] += 1; continue
        r = clean_reading(rd[0]); R = rtoks(r)
        s0 = max(0, pl['a'] - 6); e0 = min(len(T), pl['b'] + 6); ctx = T[s0:e0]
        found = diff_words([t[0] for t in ctx], [t[0] for t in R])
        a1, b1 = pl['a'] - s0, pl['b'] - s0; hit = False
        for i1, i2, j1, j2 in found:
            if not (i1 <= b1 and i2 >= a1): continue
            hit = True
            w58 = r[R[j1][1]:R[j2 - 1][2]] if j2 > j1 else ''
            if '?' in w58: left.append({'unit': pl['unit'], 'part': pl['part'], 'y1773': pl['y1773'], 'why': 'a letter not read'}); stat['left: [?]'] += 1; continue
            ops.append({'unit': pl['unit'], 'part': pl['part'], 'i': [s0 + i1, s0 + i2], 't73': [t[0] for t in ctx[i1:i2]],
                        't58': [t[0] for t in R[j1:j2]], 'w58': w58, 'reading': r, 'who': rd[1], 'note': rd[2], 'place': k, 'src': 'read',
                        'before': [t[0] for t in ctx[max(0, i1 - 1):i1]], 'after': [t[0] for t in ctx[i2:i2 + 1]]})
        stat['read: change' if hit else 'read: same'] += 1
    # 2. the places the vote confirms and no reader read: the words of the OCRs, in the spelling the collection's texts use
    done = set()
    for x in VT:
        if x['outcome'] != 'ocr': continue
        pl = P1[x['place']]
        if key(pl) in readkeys or (x['place'], tuple(x['i'])) in done: continue
        if any(y['place'] == x['place'] and y['outcome'] == 'read' for y in VT if y['unit'] == x['unit']): continue
        done.add((x['place'], tuple(x['i'])))
        u = U[pl['unit']]; T = part_tokens(u, pl['part']); i1, i2 = x['i']
        t58 = x['y1758'].split()
        if not all(t in F for t in t58): left.append({'unit': pl['unit'], 'part': pl['part'], 'y1773': x['y1773'], 'why': 'OCR words not known'}); stat['left: ocr word unknown'] += 1; continue
        w58 = ' '.join(F[t] for t in t58)
        ops.append({'unit': pl['unit'], 'part': pl['part'], 'i': [i1, i2], 't73': [t[0] for t in T[i1:i2]], 't58': t58, 'w58': w58,
                    'reading': '', 'who': 'two or three OCRs agree', 'note': '', 'place1': x['place'], 'src': 'ocr',
                    'before': [t[0] for t in T[max(0, i1 - 1):i1]], 'after': [t[0] for t in T[i2:i2 + 1]]})
        stat['ocr: change'] += 1
    # one change found at two places: once
    seen = {}; out = []
    for o in ops:
        kk = (o['unit'], o['part'], o['i'][0], o['i'][1], ' '.join(o['t58']))
        if kk in seen: stat['dup'] += 1; continue
        seen[kk] = 1
        o['class'], o['why'] = classify(o['t73'], o['t58'], o['before'], o['after'], V0, V)
        out.append(o)
    stat.update('class ' + o['class'] for o in out)
    json.dump({'ops': out, 'left': left}, open(os.path.join(W58, 'applied.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k2, n in sorted(stat.items()): print(k2, n)


# ---------- the record: provenance/changes-1758.json ----------
RECORD = os.path.join(ROOT, 'editions', ED, 'provenance', 'changes-1758.json')
OTHER = 'Londres [Neuchâtel] 1758, the first edition, in the facsimile of the Carnegie Classics of International Law (Washington 1916; archive.org)'
DESCRIPTION = ('Changes between the first edition (1758) and 1773. The 67 items of 8 tokens or more came from a collation of OCR against '
               'the 1773 transcription (method log, step 7). The small changes (ids ~s) come from a collation of three OCRs of the '
               'facsimile of 1758 with the 1773 text, word by word, the places in doubt read on the page images by Claude Sonnet and '
               'Claude Opus (tools/transcription/vat_1758.py). Differences of spelling, accents, capitals and punctuation are not items. '
               'Clear slips of the press in 1773 are not items. The 1773 pages were not read again. Items whose 1758 words come from the '
               'OCRs alone say so: of 25 such places read by Claude Opus, 3 showed no change. otherReadings are 1758 readings '
               'dropped in 1773 (for the first 67 items cleaned by hand from the OCR). Each item links the 1758 page on archive.org.')
# notes 1758 lacks, which the first items describe but mark only in part (their spans stopped at the first note or the first unit):
# read on the 1758 pages by Claude Sonnet and Claude Opus. The continuations (mark 'cont') of a note a first item gives as added,
# which no OCR of 1758 has (continuations()), are marked whole too.
NOTES_WHOLE = {'I.61~0': [0, 1], 'I.151~0': [0, 3], 'III.142~0': [0, 1], 'III.158~0': [0, 3, 4], 'III.178~0': [0, 1]}
NOTES_NEW = [('I.51', [0, 1, 2], "the rest of the note added at I.50: Mariana on deposing a prince, the letter of the Scottish barons "
              "of 1320 for Robert Bruce, Grotius's Annales on the Dutch deposing Philip II, and Mariana again")]


def item_type(cls, t73, t58):
    if cls == 'C': return 'correction'
    if not t58: return 'added word' if len(t73) == 1 else 'added phrase'
    if not t73: return 'deleted word' if len(t58) == 1 else 'deleted phrase'
    return 'changed word' if len(t73) == 1 and len(t58) == 1 else 'rewording'


def cmd_record():
    """applied.json and the decisions -> the record of the layer's changes: new items, the first items' pages and notes, the 1773
    misprints."""
    U = {u['id']: u for u in units()}; L = layer(); ST = {sg: stream(sg) for sg in SCANS}
    A = json.load(open(os.path.join(W58, 'applied.json'), encoding='utf-8'))
    P0 = json.load(open(os.path.join(W58, 'places_round1.json'), encoding='utf-8'))
    P1 = json.load(open(os.path.join(W58, 'places.json'), encoding='utf-8'))
    RL = json.load(open(os.path.join(W58, 'relink.json'), encoding='utf-8'))
    key = lambda p: (p['unit'], p['part'], p['ca'], p['cb']); K1 = {key(p): n for n, p in enumerate(P1)}
    stat = collections.Counter(); new = []; mis = []
    for o in A['ops']:
        k = '%s|%s|%d|%d' % (o['unit'], o['part'], o['i'][0], o['i'][1])
        d = DECIDE.get(k) or {'misprint': 'M', 'doubt': 'D', 'change': 'K', 'correction': 'C'}[o['class']]
        stat['decision ' + d] += 1
        u = U[o['unit']]; text = part_text(u, o['part']); T = part_tokens(u, o['part']); i1, i2 = o['i']
        # the stream indices of places_round1.json are those of the streams before the introduction of 1916 was left out
        pl = P1[K1[key(P0[o['place']])]] if o['src'] == 'read' else P1[o['place1']]
        W, lf = place_leaf(pl, ST); pages, link = page_ref(W, lf)
        y73 = text[T[i1][1]:T[i2 - 1][2]] if i2 > i1 else ''
        if d == 'M':
            mis.append({'unit': o['unit'], 'part': o['part'], 'at': [T[i1][1], T[i2 - 1][2]] if i2 > i1 else [T[i1 - 1][2]] * 2,
                        'y1773': y73, 'y1758': o['w58'],
                        'why': 'ß for ss in the transcription' if 'ß' in y73 else o['why'] if o['class'] == 'misprint' else 'slip of the press in 1773',
                        'otherPages': pages, 'otherLink': link, 'source': o['who']})
            continue
        if d in ('S', 'X'): continue
        typ = item_type(d, o['t73'], o['t58'])
        if not o['t58']: content = '1773 adds "%s"' % y73
        elif not o['t73']: content = '1773 drops "%s"' % o['w58']
        elif d == 'C': content = '1773 "%s" corrects the misprint of 1758, "%s"' % (y73, o['w58'])
        else: content = '1773 "%s" for 1758 "%s"' % (y73, o['w58'])
        if d == 'D': content += '; perhaps a slip of the press in 1773 (the 1773 page was not read again)'
        if o['src'] != 'read': content += '; the 1758 words from the OCRs, not read on the page'
        c0 = T[max(0, i1 - 6)][1]; c1 = T[min(len(T), i2 + 6) - 1][2]
        it = {'unit': o['unit'], 'type': typ, 'content': content, 'placed': True, 'passage': text[c0:c1],
              'otherPassage': o['reading'] or o['w58'], 'otherPages': pages, 'otherLink': link}
        if i2 > i1: it['at'] = [[o['part'], T[i1][1], T[i2 - 1][2]]]
        if o['t58']:
            if i1 < len(T): it['otherReadings'] = [[o['part'], T[i1][1], o['w58'] + ' ']]
            else: it['otherReadings'] = [[o['part'], T[-1][2], ' ' + o['w58']]]
        it['_k'] = (o['part'], T[i1][1] if i1 < len(T) else T[-1][2]); it['_src'] = o['who']
        new.append(it); stat['item ' + typ] += 1
    # notes 1758 lacks
    for uid, ks, content in NOTES_NEW:
        u = U[uid]; r = leaf_at(u, 'n%d' % ks[0], 0, ST); pages, link = page_ref(*r)
        new.append({'unit': uid, 'type': 'added note', 'content': content, 'placed': True,
                    'passage': ' || '.join(u['notes'][k]['text'] for k in ks), 'otherPassage': '', 'otherPages': pages, 'otherLink': link,
                    'at': [['n%d' % k, 0, len(u['notes'][k]['text'])] for k in ks], 'wholeNotes': ks, '_k': ('n%d' % ks[0], 0), '_src': 'Claude Sonnet, Claude Opus'})
        stat['item added note'] += 1
    order = {u['id']: n for n, u in enumerate(units())}
    pk = lambda p: -1 if p == 't' else int(p[1:])
    new.sort(key=lambda it: (order[it['unit']], pk(it['_k'][0]), it['_k'][1]))
    per = collections.Counter()
    for it in new:
        per[it['unit']] += 1; it['id'] = '%s~s%d' % (it['unit'], per[it['unit']])
    # one place, one item: two items marking the same 1773 words are merged into neither
    seen = collections.Counter((it['unit'], json.dumps(it.get('at'))) for it in new if it.get('at'))
    assert all(n == 1 for n in seen.values()), [k for k, n in seen.items() if n > 1]
    unal = json.load(open(os.path.join(W58, 'unaligned.json'), encoding='utf-8'))
    whole = collections.defaultdict(set)
    for iid, ks in NOTES_WHOLE.items(): whole[iid] |= set(ks)
    for (uid, part), iid in continuations(U, L, unal).items(): whole[iid].add(int(part[1:]))
    replace = {}
    for iid, ks in sorted(whole.items()):
        it = next(x for x in L['items'] if x['id'] == iid); u = U[it['unit']]
        ks = sorted(ks | set(it.get('wholeNotes', [])))
        # a note that is added only in part (added to note) keeps its span; the notes added whole are marked whole
        at = [x for x in it.get('at', []) if x[0] == 't' or int(x[0][1:]) not in ks]
        at += [['n%d' % k, 0, len(u['notes'][k]['text'])] for k in ks]
        at.sort(key=lambda x: (-1 if x[0] == 't' else int(x[0][1:]), x[1]))
        replace[iid] = {'at': at, 'wholeNotes': ks}
        stat['first items with their notes whole'] += 1; stat['notes they mark whole'] += len(ks)
    relink = {k: {'otherPages': v['otherPages'], 'otherLink': v['otherLink']} for k, v in RL.items() if v}
    assert len(relink) == len(L['items'])
    rec = {'about': 'Changes of 1758 for the layer changes-1773, beyond its first 67 items: written by tools/transcription/vat_1758.py '
                    'record; tools/transcription/vat_1758.py layer and mark, and tools/convert_vattel_1773.py, read it.',
           'other': OTHER, 'description': DESCRIPTION,
           'relink': relink, 'replace': replace,
           'items': [{k: v for k, v in it.items() if not k.startswith('_')} for it in new],
           'source': {it['id']: it['_src'] for it in new},
           'misprints1773': mis}
    with open(RECORD, 'w', encoding='utf-8') as f: json.dump(rec, f, ensure_ascii=False, indent=1); f.write('\n')
    for k2, n in sorted(stat.items()): print(k2, n)
    print('items', len(new), 'misprints', len(mis))


def merged_items(old_items):
    """The layer's items: the first items with the 1758 pages of the facsimile and their notes whole, then, unit by unit after
    them, the new items of the record. Used by `layer` here and by tools/convert_vattel_1773.py."""
    rec = json.load(open(RECORD, encoding='utf-8'))
    old = [dict(it) for it in old_items if not re.search(r'~s\d+$', it['id'])]
    for it in old:
        it.update(rec['relink'][it['id']])
        if it['id'] in rec['replace']: it.update(rec['replace'][it['id']])
    order = {u['id']: n for n, u in enumerate(units())}
    byu = collections.defaultdict(list); oldby = collections.defaultdict(list)
    for it in rec['items']: byu[it['unit']].append(it)
    for it in old: oldby[it['unit']].append(it)
    res = []
    for u in sorted(set(oldby) | set(byu), key=lambda u: order[u]): res += oldby[u] + byu[u]   # new items after the old ones of their unit
    return res


FIELDS = ('unit', 'type', 'content', 'placed', 'passage', 'otherPassage', 'otherPages', 'otherLink', 'at', 'otherReadings', 'wholeNotes')


def check_items(items):
    """For tools/convert_vattel_1773.py: the items it read from data.json carry the record as the record gives it (the first items'
    pages and whole notes, and the new items). data.json gets them from `vat_1758.py mark <data.json>`."""
    rec = json.load(open(RECORD, encoding='utf-8')); by = {it['id']: it for it in items}
    for it in rec['items']:
        assert it['id'] in by, (it['id'], 'not in data.json: run tools/transcription/vat_1758.py mark on it first')
        for k in FIELDS: assert by[it['id']].get(k) == it.get(k), (it['id'], k)
    for iid, v in rec['relink'].items():
        for k, x in v.items(): assert by[iid].get(k) == x, (iid, k)
    for iid, v in rec['replace'].items():
        for k, x in v.items(): assert by[iid].get(k) == x, (iid, k)
    print('changes of 1758: %d new items, %d first items relinked, %d with their notes whole, as provenance/changes-1758.json gives them'
          % (len(rec['items']), len(rec['relink']), len(rec['replace'])))
    return order_items(items)


def order_items(items):
    """The layer's order: units in text order, the first items of a unit before its new ones (~s), each in number order."""
    order = {u['id']: n for n, u in enumerate(units())}
    def k(it):
        a, b = it['id'].split('~')
        return (order[it['unit']], b.startswith('s'), int(b.lstrip('s')))
    return sorted(items, key=k)


def cmd_mark(path, as_built=False):
    """Write the record into a data.json of the working edition: the variants entries (new items; the first items' pages), the
    notes 1758 lacks as added, and the marks of all items (mil_collate.mark_data). The working edition numbers the notes before
    corrections.json moves them; the layer numbers them after: the marks are put back in data.json's numbering. With --as-built
    the data.json is the stand-in tools/transcription/vat_1758_data.js makes from the built viewer, numbered as the layer."""
    import copy
    sys.path.insert(0, os.path.join(ROOT, 'tools')); from nle import apply_note_moves
    rec = json.load(open(RECORD, encoding='utf-8')); MAN = json.load(open(os.path.join(ROOT, 'editions', ED, 'edition.json'), encoding='utf-8'))
    lay = next(l for l in MAN['layers'] if l['kind'] == 'variants')
    D = json.load(open(path, encoding='utf-8')); by = {x['id']: x for x in D['sections']}
    back = {}
    if not as_built:
        moves = json.load(open(os.path.join(ROOT, 'editions', ED, 'corrections.json'), encoding='utf-8')).get('noteMoves', [])
        S2 = copy.deepcopy(D['sections']); R2 = copy.deepcopy(D['rows'])
        _, nmap = apply_note_moves(S2, R2, moves)
        back = {v: k for k, v in nmap.items()}
    L = json.load(open(os.path.join(ROOT, 'editions', ED, 'layers', 'changes-1773.json'), encoding='utf-8'))
    items = order_items(merged_items(L['items'])); marks = []; home = {}
    for it in items:
        # the item's parts in data.json's numbering, and the section whose vars hold it
        m = dict(it); us = set()
        def loc(part):
            if part == 't': us.add(it['unit']); return it['unit'], 't'
            u, k = back.get((it['unit'], int(part[1:])), (it['unit'], int(part[1:]))); us.add(u); return u, 'n%d' % k
        at = [(loc(p), a, b) for p, a, b in it.get('at', [])]; old = [(loc(p), q, x) for p, q, x in it.get('otherReadings', [])]
        whole = [loc('n%d' % k) for k in it.get('wholeNotes', [])]
        assert len(us) == 1, (it['id'], us)   # a note moved to another section takes the items marked only inside it
        u = us.pop(); home[it['id']] = u
        m['unit'] = u; m['at'] = [[q, a, b] for (_, q), a, b in at]; m['otherReadings'] = [[q, pos, x] for (_, q), pos, x in old]
        for _, q in whole: by[u]['notes'][int(q[1:])]['added'] = True
        marks.append(m)
    old = []
    for sct in D['sections']:
        if 'vars' not in sct: continue
        sct['vars'] = [v for v in sct['vars'] if not re.search(r'~s\d+$', v['id'])]
        for v in sct['vars']:
            r = rec['relink'][v['id']]; v['pages1758'] = r['otherPages']; v['link1758'] = r['otherLink']
            old.append(v['id'])
    assert sorted(old) == sorted(rec['relink']), 'data.json does not hold the first 67 items'
    for it in rec['items']:
        by[home[it['id']]].setdefault('vars', []).append(
            {'id': it['id'], 'type': it['type'], 'content': it['content'], 'placed': it['placed'], 'p1773': it['passage'],
             'p1758': it['otherPassage'], 'pages1758': it['otherPages'], 'link1758': it['otherLink']})
    with open(path, 'w', encoding='utf-8') as f: json.dump(D, f, ensure_ascii=False, indent=1)
    mc.mark_data(path, marks, lay['otherTitle'], MAN['viewer']['pageBreak'])
    print('marked', path, len(marks), 'items')


def cmd_layer():
    """layers/changes-1773.json: the present layer with the record merged in (what the converter writes from a marked data.json)."""
    fn = os.path.join(ROOT, 'editions', ED, 'layers', 'changes-1773.json')
    L = json.load(open(fn, encoding='utf-8')); rec = json.load(open(RECORD, encoding='utf-8'))
    L['items'] = order_items(merged_items(L['items'])); L['other'] = rec['other']; L['description'] = rec['description']
    sys.path.insert(0, os.path.join(ROOT, 'tools')); from nle import dump
    dump(L, fn)
    print('changes-1773:', len(L['items']), 'items')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'streams': cmd_streams()
    elif cmd == 'collate': cmd_collate()
    elif cmd == 'judge': cmd_judge()
    elif cmd == 'batches': cmd_batches()
    elif cmd == 'round2': cmd_round2()
    elif cmd == 'relink': cmd_relink()
    elif cmd == 'apply': cmd_apply()
    elif cmd == 'record': cmd_record()
    elif cmd == 'layer': cmd_layer()
    elif cmd == 'mark': cmd_mark(sys.argv[2], '--as-built' in sys.argv[3:])
    else: sys.exit('usage: vat_1758.py streams|collate|judge|batches|round2|relink|apply|record|layer|mark <data.json> [--as-built]')
