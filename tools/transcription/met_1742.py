# met_1742.py <mode>: the changes between the first edition of Hutcheson's Synopsis metaphysicae (Glasgow 1742, "Metaphysicae
# synopsis") and the second, "editio altera auctior" (Glasgow 1744), the base of hutcheson-synopsis-metaphysicae-1744. The 1742
# text is read from the ECCO film (archive.org bim_eighteenth-century_metaphysicae-synopsis-o_hutcheson-francis_1742; leaf n holds
# p. n-3, pp. 1-89 on leaves 4-92) through two OCRs of its page images: archive.org's djvu OCR and Tesseract (mvg_tess.py,
# work/met42/tess.json). Run with python3 -I (the OCR is downloaded data).
#   collate   the alignment of the 1744 text with both OCRs, the places (work/met42/places.json) and the check list of
#             Silverthorne's square brackets
#   read      the readers' batches: crops of the 1742 lines at each place (work/met42/read/), the jobs file (round 1: Claude
#             Sonnet reads the places, Claude Opus a sample of the places the script settles)
#   round2    the check of the round 1 readings by Claude Opus on new crops or whole pages (work/met42/read/in2/, the jobs file)
#   layer     the layer from the places and the readings (editions/<ed>/layers/changes-1742.json) and its marks in data.json;
#             then tools/convert_hutcheson_latin.py MET44 reads the marks back
# Method (layer). Each reading is aligned word by word (letters only, spelling folded) with the 1744 words of its stretch; its
# differences are the changes (a change of word order a few words long is one change). A reading of Claude Opus, or one it found
# right, weighs more than one of Claude Sonnet, and both more than the OCR's words at a place both OCRs agree on; a change at
# the reader's place more than one in its context. The additions the collation found stand where no reader saw the place.
# Method (collate). Each OCR: the words of the text column of each page (side notes and the strip of the facing page stand
# outside it and are left out), without the running head and the catchword or signature. Both texts are read as letters only,
# as in djn_1672.py: lower case, accents off, long s and f as s, t as c, l as i, j and y as i, v as u (the letters the OCR
# confuses), ae and oe for the ligatures; figures and stops left out; the 1744 section numbers left out. Anchors: 10-letter
# sequences found once in each text, kept in order, then 7- and 5-letter sequences between them (djn_1672.py). The 1744 words
# not matched in both OCRs make regions; a region is compared word by word with the words each OCR has there (a word divided at
# a line end joined, & as et, specks of one to three letters that are no Latin word left out; OCR errors of a letter in five
# allowed, of a letter in three in words in capitals, which 1742 sets in small capitals):
#   - both OCRs read the 1744 words (with OCR errors): no change;
#   - both OCRs have nothing for 1744 words (or no Latin words for a stretch of 20 letters or more): added in 1744. An addition
#     of 500 letters or more whose letters both OCRs have elsewhere (40 per cent or more) was moved;
#   - both OCRs read the same other words, real Latin words or words of four letters or more: the 1742 words, confirmed by the
#     two OCRs; where they differ by a letter in a word and only one reads Latin words, that reading;
#   - else the place goes to the readers.
# A stretch of 1742 words that no 1744 word is matched with, in both OCRs (25 letters of Latin words or more, not a heading in
# capitals), is a 1742 passage 1744 lacks; it goes to the readers. "&" and "et" are one word.
import bisect, collections, difflib, glob, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
import mil_collate as mc

ED = 'hutcheson-synopsis-metaphysicae-1744'
IA = 'bim_eighteenth-century_metaphysicae-synopsis-o_hutcheson-francis_1742'
W = os.path.join(WORK, 'met42')
XML = os.path.join(W, 'dl', IA + '_djvu.xml')
TEXT = os.path.join(ROOT, 'editions', ED, 'text.json')
DATA = os.path.join(WORK, 'hutlat', 'MET44.json')
LINK = 'https://archive.org/details/%s/page/n%%d/mode/1up' % IA
LEAF0 = 3            # leaf n holds p. n-3
TEXT_LEAVES = range(4, 93)
MAP = {'f': 's', 't': 'c', 'l': 'i', 'j': 'i', 'y': 'i', 'v': 'u'}
MIN_ADD = 20
SPLIT_MAX = 300  # an addition up to this size (letters) where the OCRs have words is compared word by word
MERGE = 3  # stretches fewer words apart than this are one place
DROP_MIN = 25  # the least content (letters of Latin words) of a 1742 passage that 1744 lacks
MOVED_MIN = 500  # the least size of a moved passage (letters)
MOVED = 0.4      # the share of an addition that both OCRs place elsewhere in 1742, for it to count as moved
OUT_UNITS = ('Tit', 'Arg', 'Err')


def fold(s):
    """the letters of s, folded, with the index in s of each"""
    out, pos = [], []
    for i, ch in enumerate(s):
        c = ch.lower()
        if c == 'æ': cs = 'ae'
        elif c == 'œ': cs = 'oe'
        elif c == 'ſ': cs = 's'
        else:
            c = unicodedata.normalize('NFD', c)[0]
            if not 'a' <= c <= 'z': continue
            cs = c
        for c in cs: out.append(MAP.get(c, c)); pos.append(i)
    return ''.join(out), pos


# ---------- the 1742 OCR: archive.org's (djvu) and Tesseract's (tools/transcription/mvg_tess.py on the page images) ----------
def witness():
    return mc.Witness(XML, IA, os.path.join(W, 'img'), 'm42', vocab=None, head=False, notes=True)


def ocr_djvu(Wt):
    """leaf -> (width, height, lines [[(word, box)]]) of the djvu OCR"""
    return {lf: Wt.leaves[lf] for lf in TEXT_LEAVES}


def ocr_tess():
    D = json.load(open(os.path.join(W, 'tess.json'), encoding='utf-8'))
    out = {}
    for lf in TEXT_LEAVES:
        lines = []; key = None
        for w, l, t, r, b, k in D['leaves'].get(str(lf), []):
            if k != key: lines.append([]); key = k
            lines[-1].append((w, (l, t, r, b)))
        out[lf] = (D['size'][str(lf)][0], D['size'][str(lf)][1], lines)
    return out


def column(lines):
    """the x bounds of the text column of a page: the median start and end of the lines of five words or more"""
    xs0, xs1 = [], []
    for ln in lines:
        ws = [b for w, b in ln if re.search(r'[^\W\d_]{2}', w)]
        if len(ws) >= 5: xs0.append(min(b[0] for b in ws)); xs1.append(max(b[2] for b in ws))
    if len(xs0) < 4: return None
    xs0.sort(); xs1.sort()
    return xs0[len(xs0) // 2], xs1[len(xs1) // 2]


def body(L):
    """per text leaf: the lines of the column, each (line index, [(word index in the line, word)]); the running head (the first
    line) and a catchword or signature (a last line of one or two words) left out"""
    out = {}
    for lf in TEXT_LEAVES:
        wd, ht, lines = L[lf]
        col = column(lines)
        if not col: out[lf] = []; continue
        x0, x1 = col; tol = 0.011 * (x1 - x0)
        keep = []
        for li, ln in enumerate(lines):   # a word that starts at the right edge of the column or ends at its left edge is not of the text
            ws = [(wi, w) for wi, (w, b) in enumerate(ln) if b[0] < x1 - tol and b[2] > x0 + tol]
            if ws: keep.append((li, ws))
        for k, (li, ws) in enumerate(keep[:3]):   # the running head: the first line with letters, short, with a figure or in capitals
            t = ' '.join(w for _, w in ws); let = [c for c in t if c.isalpha()]
            if len(let) < 3: continue
            if len(ws) <= 7 and (re.search(r'\d', t) or sum(c.isupper() for c in let) >= 0.5 * len(let)):
                keep = keep[k + 1:]
            break
        while keep and len(keep[-1][1]) <= 2 and len(''.join(w for _, w in keep[-1][1])) <= 12: keep = keep[:-1]
        out[lf] = keep
    return out


class Ocr:
    """an OCR of the 1742 text: its words in reading order (leaf, line, word index, word), and its folded letters with the
    word of each"""
    def __init__(self, L, name):
        self.L, self.name = L, name
        self.B = body(L)
        self.words = []; S = []; self.wof = []; self.wl = []; n = 0
        for lf in TEXT_LEAVES:
            for li, ws in self.B[lf]:
                for wi, w in ws:
                    f, pos = fold(w)
                    S.append(f); self.wof += [len(self.words)] * len(f); self.wl.append((n, n + len(f))); n += len(f)
                    self.words.append((lf, li, wi, w))
        self.S = ''.join(S)

    def raw(self, k1, k2):
        return ' '.join(w[3] for w in self.words[k1:k2])

    def box(self, k):
        lf, li, wi, w = self.words[k]
        return self.L[lf][2][li][wi][1]


WORD = re.compile(r'[^\W\d_]+')


class Text44:
    """the 1744 text (text.json, the sections; not the title, the contents or the errata): its words in order, part by part,
    (unit id, part, start, end, word), and its folded letters with the word of each"""
    def __init__(self):
        T = json.load(open(TEXT, encoding='utf-8'))
        self.units = T['units']; self.U = {u['id']: u for u in self.units}
        self.words = []; S = []; self.wof = []; self.lstart = []; self.lend = []; n = 0
        for u in self.units:
            if u['id'] in OUT_UNITS: continue
            for part, t in [('t', u['text'])] + [('n%d' % i, n_['text']) for i, n_ in enumerate(u.get('notes', []))]:
                ms = list(WORD.finditer(t)); i = 0
                while i < len(ms):
                    m = ms[i]; a, b = m.start(), m.end(); i += 1
                    while i < len(ms) and re.fullmatch(r'- ', t[b:ms[i].start()]):   # a word the transcription divides at a line end
                        b = ms[i].end(); i += 1
                    w = t[a:b]; f, _ = fold(w)
                    if not f: continue   # Greek: not compared
                    if re.fullmatch(r'[IVXL]{1,5}', w) and t[b:b + 1] == '.': continue   # the section numbers of 1744
                    self.lstart.append(n); S.append(f); n += len(f); self.lend.append(n); self.wof += [len(self.words)] * len(f)
                    self.words.append((u['id'], part, a, b, w))
        self.S = ''.join(S)

    def text(self, uid, part):
        u = self.U[uid]; return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']


def latin_vocabulary():
    """the folded words (as mil_collate folds them) of the Latin editions' texts, with their counts"""
    skip = [os.path.basename(os.path.dirname(f)) for f in glob.glob(os.path.join(ROOT, 'editions', '*', 'edition.json'))
            if json.load(open(f, encoding='utf-8')).get('lang') != 'la']
    return mc.vocabulary(skip=skip)


# ---------- the alignment (as djn_1672.py) ----------
def lis(pairs):
    tails, tidx, prev = [], [], [-1] * len(pairs)
    for n, (i, j) in enumerate(pairs):
        k = bisect.bisect_left(tails, j)
        if k == len(tails): tails.append(j); tidx.append(n)
        else: tails[k] = j; tidx[k] = n
        prev[n] = tidx[k - 1] if k > 0 else -1
    out = []; n = tidx[-1] if tidx else -1
    while n >= 0: out.append(pairs[n]); n = prev[n]
    return out[::-1]


def anchors(A, B, i1, i2, j1, j2, k, cluster):
    ca = collections.Counter(A[i:i + k] for i in range(i1, i2 - k + 1))
    cb = {}
    for j in range(j1, j2 - k + 1):
        g = B[j:j + k]
        if ca.get(g) == 1: cb[g] = -1 if g in cb else j
    pairs = [(i, cb[A[i:i + k]]) for i in range(i1, i2 - k + 1) if ca[A[i:i + k]] == 1 and cb.get(A[i:i + k], -1) >= 0]
    ch = lis(pairs)
    if cluster:
        keep = []
        for n, (i, j) in enumerate(ch):
            c = sum(1 for m in range(max(0, n - 30), min(len(ch), n + 31))
                    if m != n and abs(ch[m][0] - i) < 300 and abs((ch[m][0] - ch[m][1]) - (i - j)) < 40)
            if c >= 3: keep.append((i, j))
        ch = keep
    blocks = []
    for i, j in ch:
        if blocks and i - blocks[-1][0] == j - blocks[-1][1] and i <= blocks[-1][0] + blocks[-1][2]:
            blocks[-1][2] = max(blocks[-1][2], i + k - blocks[-1][0])
        else: blocks.append([i, j, k])
    out = []
    for n, (i, j, m) in enumerate(blocks):
        lo_i = out[-1][0] + out[-1][2] if out else i1; lo_j = out[-1][1] + out[-1][2] if out else j1
        while i > lo_i and j > lo_j and A[i - 1] == B[j - 1]: i -= 1; j -= 1; m += 1
        hi_i = blocks[n + 1][0] if n + 1 < len(blocks) else i2; hi_j = blocks[n + 1][1] if n + 1 < len(blocks) else j2
        while i + m < hi_i and j + m < hi_j and A[i + m] == B[j + m]: m += 1
        if out and (i < out[-1][0] + out[-1][2] or j < out[-1][1] + out[-1][2]): continue
        out.append([i, j, m])
    return out


def align(A, B):
    blocks = anchors(A, B, 0, len(A), 0, len(B), 10, True)
    for k in (7, 5):
        new = []; prev = (0, 0)
        for i, j, m in blocks + [[len(A), len(B), 0]]:
            if i - prev[0] >= 2 * k and j - prev[1] >= 2 * k: new += anchors(A, B, prev[0], i, prev[1], j, k, False)
            if m: new.append([i, j, m])
            prev = (i + m, j + m)
        blocks = new
    return blocks


def amap(blocks, n):
    m = [-1] * n
    for i, j, k in blocks:
        for q in range(k): m[i + q] = j + q
    return m


def matched(X, M):
    """per 1744 word: its letters stand in order and unbroken in the OCR (word division aside); a word without letters (Greek) counts"""
    out = []
    for a, b in zip(X.lstart, X.lend):
        out.append(all(M[i] >= 0 for i in range(a, b)) and all(M[i + 1] == M[i] + 1 for i in range(a, b - 1)))
    return out


def ocr_words(O, jp, jn):
    """the OCR words between letter jp and letter jn (exclusive): those that hold a letter of the stretch, and those without
    letters between them (&, figures)"""
    kp = O.wof[jp] if jp >= 0 else -1
    kn = O.wof[jn] if jn < len(O.S) else len(O.words)
    ks = list(range(kp + 1, kn))
    if jp >= 0 and jp + 1 < jn and jp + 1 < len(O.S) and O.wof[jp + 1] == kp: ks = [kp] + ks
    if jn < len(O.S) and jn - 1 > jp and jn - 1 >= 0 and O.wof[jn - 1] == kn and kn not in ks: ks = ks + [kn]
    return ks


def amp(raw):
    """& standing alone is et; inside a word it is the ct ligature as Tesseract reads it"""
    return re.sub(r'&', ' et ', re.sub(r'(?<=[^\W\d_])&(?=[^\W\d_])', 'ct', raw))


def mtoks(raw):
    """the words of OCR text as mil_collate folds them, & as et"""
    return [t[0] for t in mc.tokens(amp(raw))]


def judge(tt, wt, a, b, raw, V):
    """one OCR's reading of a place: tt the 1744 words, wt the OCR words (folded as mil_collate), a and b the letters of each
    (folded here). 'same': the OCR reads the 1744 words; 'read': real words that differ; otherwise the kind of OCR noise."""
    if a == b or tt == wt: return 'same'
    if ''.join(tt) == ''.join(wt): return 'same'
    if re.search(r'\d', raw): return 'figure'
    return mc.classify(tt, wt, V, '', raw, 't', 1, '', False, True, ())


def regions(X, MD, MT, okD, okT):
    """runs of 1744 words not matched in both OCRs, each bounded by words matched in both: [(t1, t2)]"""
    out = []; t = 0; n = len(X.words)
    while t < n:
        if okD[t] and okT[t]: t += 1; continue
        t1 = t
        while t < n and not (okD[t] and okT[t]): t += 1
        out.append((t1, t))
    return out


def side(X, O, M, t1, t2):
    """what OCR O (map M) has where the 1744 words t1..t2 stand: (letters, OCR word indices), or None if the words around do
    not stand in order"""
    jp = max([M[i] for i in range(X.lstart[t1 - 1], X.lend[t1 - 1])] + [-1]) if t1 > 0 else -1   # the last letter matched
    jn = min([M[i] for i in range(X.lstart[t2], X.lend[t2]) if M[i] >= 0] or [-1]) if t2 < len(X.words) else len(O.S)
    if jn <= jp or (t1 > 0 and jp < 0) or jn < 0: return None
    return O.S[jp + 1:jn], ocr_words(O, jp, jn), jp, jn


def lev(a, b):
    if len(a) < len(b): a, b = b, a
    d = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, cb in enumerate(b, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (ca != cb))
    return d[-1]


def letters_of(raw):
    return fold(re.sub(r'&', ' et ', raw))[0]


def kind_of(a, tt, rd, V):
    """the kind of a place: a the 1744 letters, tt its words (mil_collate folding), rd the reading of each OCR
    ({'letters', 'raw', 'wt'} or None where its words around the place do not stand in order)"""
    rs = [r for r in rd.values() if r]
    if len(rs) < 2:
        return 'order'
    lt = [letters_of(r['raw']) if r['raw'] else r['letters'] for r in rs]
    if any(x == a for x in lt) or any(r['wt'] == tt for r in rs) or any(''.join(r['wt']) == ''.join(tt) and tt for r in rs): return 'slip'
    content = [sum(len(w) for w in r['wt'] if len(w) >= 2 and V.get(w, 0) > 0) for r in rs]
    if len(a) >= MIN_ADD and max(content) <= 0.25 * len(a) + 4 and all(len(x) <= 0.5 * len(a) + 8 for x in lt): return 'added'
    if lt[0] == lt[1]:
        return 'both' if (lt[0] == '' or any(len(w) >= 2 for w in rs[0]['wt'])) else 'noise'
    # the OCRs differ: noise where each is near the 1744 letters (OCR errors), else a reader
    near = [lev(a, x) <= max(1, len(a) // 5) for x in lt]
    if all(near): return 'noise'
    cls = [judge(tt, r['wt'], a, x, r['raw'], V) for r, x in zip(rs, lt)]
    if any(c == 'read' for c in cls) or max(content) >= 4: return 'reader'
    return 'noise'


def otoks(raw):
    """the words of OCR text, folded here (as the alignment folds letters), a word divided at a line end joined, & as et"""
    raw = re.sub(r'(?<=[^\W\d_])[-¬—]\s+(?=[^\W\d_])', '', raw.replace('&', ' et '))
    return [f for f in (fold(w)[0] for w in WORD.findall(raw)) if f]


def near_eq(x, y):
    return x == y or (len(x) >= 4 and lev(x, y) <= max(1, len(x) // 5))


def word_ops(tt, wt):
    """difflib opcodes of the 1744 words tt and the OCR words wt (both folded here); a replace of words that are near (OCR
    errors) or that differ only in word division is equal"""
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, tt, wt, autojunk=False).get_opcodes():
        if tag == 'replace' and (''.join(tt[i1:i2]) == ''.join(wt[j1:j2]) or
                                 (i2 - i1 == j2 - j1 and all(near_eq(x, y) for x, y in zip(tt[i1:i2], wt[j1:j2])))
                                 or near_eq(''.join(tt[i1:i2]), ''.join(wt[j1:j2]))):
            tag = 'equal'
        if tag == 'replace':   # words at the edges of a block that the OCR reads with its errors: equal
            pre = []; post = []
            while i1 < i2 and j1 < j2 and near_eq(tt[i1], wt[j1]): pre.append(('equal', i1, i1 + 1, j1, j1 + 1)); i1 += 1; j1 += 1
            while i1 < i2 and j1 < j2 and near_eq(tt[i2 - 1], wt[j2 - 1]): post.insert(0, ('equal', i2 - 1, i2, j2 - 1, j2)); i2 -= 1; j2 -= 1
            mid = [] if (i1 == i2 and j1 == j2) else [('replace' if i1 < i2 and j1 < j2 else 'delete' if i1 < i2 else 'insert', i1, i2, j1, j2)]
            out += pre + mid + post; continue
        out.append((tag, i1, i2, j1, j2))
    return out


def subplaces(tt, wts):
    """the stretches of the region where no OCR reads the 1744 words: [(i1, i2, {ocr: (j1, j2)})], i the 1744 words, j the words
    of each OCR. Stretches less than MERGE words apart are one (a change of word order)."""
    ops = {k: word_ops(tt, wt) for k, wt in wts.items()}
    bad = {k: set() for k in ops}; ins = {k: set() for k in ops}
    for k, oo in ops.items():
        for tag, i1, i2, j1, j2 in oo:
            if tag == 'equal': continue
            if i1 == i2: ins[k].add(i1)
            bad[k].update(range(i1, i2))
    cand = sorted(set.intersection(*bad.values()))
    spans = []
    for i in cand:
        if spans and spans[-1][1] == i: spans[-1][1] = i + 1
        else: spans.append([i, i + 1])
    for i in sorted(set.intersection(*ins.values())):   # words both OCRs have more, between two 1744 words
        if not any(a <= i <= b for a, b in spans): spans.append([i, i])
    spans.sort()
    wide = []
    for sp in spans:
        while True:   # widen to the edges of each OCR's differing blocks
            a, b = sp
            for k, oo in ops.items():
                for tag, i1, i2, j1, j2 in oo:
                    if tag == 'equal': continue
                    if (i1 < b and i2 > a) or (a == b and i1 <= a <= i2) or (i1 == i2 and a < i1 < b):
                        sp = [min(sp[0], i1), max(sp[1], i2)]
            if sp == [a, b]: break
        if wide and sp[0] - wide[-1][1] < MERGE: wide[-1][1] = max(wide[-1][1], sp[1])
        else: wide.append(sp)
    out = []
    for sp in wide:
        js = {}
        for k, oo in ops.items():
            if sp[0] == sp[1]:
                insx = [(j1, j2) for tag, i1, i2, j1, j2 in oo if i1 == i2 == sp[0] and tag != 'equal']
                js[k] = insx[0] if insx else None; continue
            j1 = j2 = None
            for tag, i1, i2, a1, a2 in oo:
                if i1 <= sp[0] < i2 or (i1 == i2 == sp[0] and tag != 'equal'):
                    c = a1 + (sp[0] - i1) if tag == 'equal' else a1
                    j1 = c if j1 is None else min(j1, c)
                if i1 < sp[1] <= i2 or (i1 == i2 == sp[1] and tag != 'equal'):
                    c = a1 + (sp[1] - i1) if tag == 'equal' else a2
                    j2 = c if j2 is None else max(j2, c)
            js[k] = (j1, j2) if j1 is not None and j2 is not None else None
        out.append((sp[0], sp[1], js))
    return out, ops


def classify_region(X, D, T, MD, MT, t1, t2, V, split=False, okWords=None):
    a = X.S[X.lstart[t1]:X.lend[t2 - 1]]
    tt = [mc.fold(X.words[t][4]) for t in range(t1, t2)]
    rd = {}
    for O, M in ((D, MD), (T, MT)):
        sd = side(X, O, M, t1, t2)
        if sd is None or sd[3] - sd[2] > 3 * len(a) + 60: rd[O.name] = None; continue
        b, ks, jp, jn = sd
        raw = O.raw(ks[0], ks[-1] + 1) if ks else ''
        rd[O.name] = {'letters': b, 'raw': raw, 'wt': mtoks(raw), 'k': [ks[0], ks[-1] + 1] if ks else [O.wof[jp] + 1] * 2 if jp >= 0 else [0, 0], 'j': [jp, jn]}
    kind = kind_of(a, tt, rd, V)
    if kind == 'order' and len(a) >= MIN_ADD:   # at the edge of a moved passage: added if neither OCR has its letters anywhere
        got = []
        for O in (D, T):
            mm = amap(anchors(X.S, O.S, X.lstart[t1], X.lend[t2 - 1], 0, len(O.S), 8, False), len(X.S))
            got.append(sum(1 for i in range(X.lstart[t1], X.lend[t2 - 1]) if mm[i] >= 0) / len(a))
        if max(got) < 0.2: kind = 'added'
    for r in rd.values():
        if r: r.pop('wt')
    if kind == 'added':   # words at its edges that one OCR reads are in 1742
        oks = (okWords[0], okWords[1]) if okWords else None
        if oks:
            while t1 < t2 and (oks[0][t1] or oks[1][t1]): t1 += 1
            while t2 > t1 and (oks[0][t2 - 1] or oks[1][t2 - 1]): t2 -= 1
        a = X.S[X.lstart[t1]:X.lend[t2 - 1]] if t2 > t1 else ''
    base = {'t': [t1, t2], 'kind': kind, 'unit': X.words[t1][0], 'text': ' '.join(X.words[t][4] for t in range(t1, t2)),
            'letters': len(a), 'djvu': rd['djvu'], 'tess': rd['tesseract']}
    if kind not in ('reader', 'both', 'noise') and not (kind == 'added' and split and len(a) <= SPLIT_MAX): return [base]
    if not (rd['djvu'] and rd['tesseract']): return [base]
    # the region word by word: the stretches where neither OCR reads the 1744 words
    T44 = [fold(X.words[t][4])[0] for t in range(t1, t2)]
    O = {'djvu': D, 'tesseract': T}
    wds = {k: [(kk, w) for kk in range(*rd[k]['k']) for w in [O[k].words[kk][3]]] for k in rd}
    # per OCR: its words in the region, each with the OCR word index it comes from (a word divided at a line end joined)
    toks = {}
    for k in rd:
        out = []; carry = None
        for kk, w in wds[k]:
            w2 = amp(w)
            for m in WORD.finditer(w2):
                f = fold(m.group())[0]
                if not f: continue
                if carry is not None: out[-1] = (out[-1][0] + f, out[-1][1], kk); carry = None; continue
                if len(m.group()) <= 3 and not V.get(mc.fold(m.group()), 0) and not re.search(r'[^\W\d_][-¬—]$', w2): continue   # junk
                out.append((f, kk, kk))
            if re.search(r'[^\W\d_][-¬—]$', w2) and out: carry = True
        toks[k] = out
    if kind == 'added' and not all(toks.values()): return [base]
    sps, ops = subplaces(T44, {k: [x[0] for x in toks[k]] for k in toks})
    res = []
    for i1, i2, js in sps:
        sub = {'t': [t1 + i1, t1 + i2], 'unit': X.words[t1 + i1][0] if t1 + i1 < len(X.words) else X.words[-1][0],
               'text': ' '.join(X.words[t][4] for t in range(t1 + i1, t1 + i2)), 'letters': len(''.join(T44[i1:i2]))}
        if i1 == i2: sub['after'] = X.words[t1 + i1 - 1][4] if t1 + i1 > 0 else ''
        lt = {}
        for k in ('djvu', 'tesseract'):
            jj = js.get(k)
            if not jj or None in jj: sub['djvu' if k == 'djvu' else 'tess'] = None; continue
            ws = toks[k][jj[0]:jj[1]]
            lt[k] = ''.join(x[0] for x in ws)
            k1 = ws[0][1] if ws else (toks[k][jj[0]][1] if jj[0] < len(toks[k]) else rd[k]['k'][1])
            k2 = ws[-1][2] + 1 if ws else k1
            sub['djvu' if k == 'djvu' else 'tess'] = {'raw': O[k].raw(k1, k2), 'k': [k1, k2], 'letters': lt[k]}
        a2 = ''.join(T44[i1:i2])
        caps = any(len(X.words[t][4]) >= 2 and X.words[t][4].isupper() for t in range(t1 + i1, t1 + i2))
        if len(lt) == 2:   # junk of one or two letters that is no word (side-note remnants, specks) is left out
            for k, x in (('djvu', 'djvu'), ('tesseract', 'tess')):
                ws = [w for w in WORD.findall(amp(sub[x]['raw'])) if not (len(w) <= 3 and not V.get(mc.fold(w), 0) and w.lower() not in ('et',))]
                lt[k] = ''.join(fold(w)[0] for w in ws)
        ext = None
        if len(lt) == 2 and lt['djvu'] != lt['tesseract']:
            # the OCRs differ in a word or two by a letter: where only one of them reads Latin words there, its reading is taken
            wd, wt_ = mtoks(sub['djvu']['raw']), mtoks(sub['tess']['raw'])
            wd = [w for w in wd if V.get(w, 0) or len(w) > 3]; wt_ = [w for w in wt_ if V.get(w, 0) or len(w) > 3]
            if len(wd) == len(wt_) and wd and all(x == y or (lev(x, y) <= 1 and (V.get(x, 0) > 0) != (V.get(y, 0) > 0)) for x, y in zip(wd, wt_)):
                good = 'djvu' if sum(V.get(w, 0) > 0 for w in wd) >= sum(V.get(w, 0) > 0 for w in wt_) else 'tesseract'
                if all(V.get(w, 0) > 0 for w in (wd if good == 'djvu' else wt_)):
                    ext = good; lt['djvu' if good == 'tesseract' else 'tesseract'] = lt[good]
        content = {k: sum(len(w) for w in mtoks(sub[x]['raw']) if len(w) >= 3 and V.get(w, 0) > 0) for k, x in (('djvu', 'djvu'), ('tesseract', 'tess')) if sub.get(x)}
        if len(lt) < 2: kind2 = 'reader'
        elif len(a2) >= MIN_ADD and all(len(lt[k]) <= 2 or content[k] <= 0.25 * len(a2) - 6 for k in lt): kind2 = 'added'
        elif a2 and all(near_eq(a2, lt[k]) for k in lt): kind2 = 'noise'
        elif a2 and min(len(lt[k]) for k in lt) == 0 and any(lt[k] and (near_eq(a2, lt[k]) or (caps and lev(a2, lt[k]) <= len(a2) // 3)) for k in lt):
            kind2 = 'noise'   # one OCR lost the line, the other reads the 1744 words with its errors
        elif a2 and caps and all(lev(a2, lt[k]) <= len(a2) // 3 for k in lt) and min(lev(a2, lt[k]) for k in lt) <= max(1, len(a2) // 5):
            kind2 = 'noise'   # words in capitals, which 1742 sets in small capitals that the OCRs garble
        elif lt['djvu'] == lt['tesseract']:
            wt = mtoks(sub['djvu']['raw'])
            if a2 and lt['djvu'] and lev(a2, lt['djvu']) <= max(1, len(a2) // 6) and not all(V.get(w, 0) for w in wt): kind2 = 'noise'
            elif not lt['djvu'] or all(V.get(w, 0) or len(w) >= 4 for w in wt): kind2 = 'both'   # two OCRs agree on real words, or on words of four letters or more
            else: kind2 = 'reader'
        else:
            wts = [mtoks(sub[x]['raw']) for x in ('djvu', 'tess')]
            near = [a2 and lev(a2, lt[k]) <= max(1, len(a2) // 5) for k in lt]
            content = [sum(len(w) for w in wt if len(w) >= 2 and V.get(w, 0) > 0) for wt in wts]
            if all(near): kind2 = 'noise'
            elif max(content) >= 2 or a2: kind2 = 'reader'
            else: kind2 = 'noise'
        if ext: sub['taken'] = ext
        if kind2 == 'added':   # the words at its edges that an OCR reads there are in 1742
            jj = {k: list(js[k]) for k in lt}
            near = lambda x, y: near_eq(x, y) or (len(x) >= 4 and lev(x, y) <= len(x) // 3)
            while i1 < i2 and any(jj[k][0] < jj[k][1] and near(T44[i1], toks[k][jj[k][0]][0]) for k in jj):
                for k in jj:
                    if jj[k][0] < jj[k][1] and near(T44[i1], toks[k][jj[k][0]][0]): jj[k][0] += 1
                i1 += 1
            while i2 > i1 and any(jj[k][0] < jj[k][1] and near(T44[i2 - 1], toks[k][jj[k][1] - 1][0]) for k in jj):
                for k in jj:
                    if jj[k][0] < jj[k][1] and near(T44[i2 - 1], toks[k][jj[k][1] - 1][0]): jj[k][1] -= 1
                i2 -= 1
            sub.update({'t': [t1 + i1, t1 + i2], 'unit': X.words[t1 + i1][0], 'text': ' '.join(X.words[t][4] for t in range(t1 + i1, t1 + i2)),
                        'letters': len(''.join(T44[i1:i2]))})
            if len(sub['letters'] if False else ''.join(T44[i1:i2])) < MIN_ADD: kind2 = 'reader'
        sub['kind'] = kind2
        res.append(sub)
    return res


def insertions(X, D, T, MD, MT, okD, okT, coverD, coverT, V):
    """places between two 1744 words matched in both OCRs where both OCRs have letters more (1742 words that 1744 lacks, or noise)"""
    out = []
    for t in range(len(X.words) - 1):
        if not (okD[t] and okT[t] and okD[t + 1] and okT[t + 1]): continue
        if X.words[t][:2] != X.words[t + 1][:2] and False: continue
        rd = {}
        for O, M, cov in ((D, MD, coverD), (T, MT, coverT)):
            jp = max([M[i] for i in range(X.lstart[t], X.lend[t])] + [-1])
            jn = min([M[i] for i in range(X.lstart[t + 1], X.lend[t + 1]) if M[i] >= 0] or [-1])
            if jp < 0 or jn < 0: rd[O.name] = None; continue
            if jn - jp <= 1 or jn - jp > 4000: rd[O.name] = None; continue
            ks = [k for k in ocr_words(O, jp, jn) if not any(cov[j] for j in range(*O.wl[k]))]   # words no 1744 word is matched with
            if not ks: rd[O.name] = None; continue
            raw = ' '.join(O.words[k][3] for k in ks)
            rd[O.name] = {'letters': letters_of(raw), 'raw': raw, 'k': [ks[0], ks[-1] + 1], 'j': [jp, jn],
                          'class': judge([], mtoks(raw), '', letters_of(raw), raw, V)}
        if not (rd['djvu'] and rd['tesseract']): continue
        rs = list(rd.values()); lt = [letters_of(r['raw']) for r in rs]
        wts = [mtoks(r['raw']) for r in rs]
        content = [sum(len(w) for w in wt if len(w) >= 2 and V.get(w, 0) > 0) for wt in wts]
        if min(len(x) for x in lt) == 0: kind = 'noise'
        elif all(len(x) >= MIN_ADD for x in lt) and min(content) >= MIN_ADD: kind = 'only42'
        elif lt[0] == lt[1] and any(len(w) >= 2 for w in wts[0]): kind = 'both'
        elif any(r['class'] == 'read' for r in rs) or min(content) >= 4: kind = 'reader'
        else: kind = 'noise'
        out.append({'t': [t + 1, t + 1], 'kind': kind, 'unit': X.words[t + 1][0], 'text': '', 'letters': 0,
                    'after': X.words[t][4], 'djvu': rd['djvu'], 'tess': rd['tesseract']})
    return out


def joined(ws):
    """OCR words, a word divided at a line end joined, folded here, junk of one or two letters left out"""
    out = []; carry = False
    for w in ws:
        for m in WORD.finditer(amp(w)):
            f = fold(m.group())[0]
            if not f: continue
            if carry: out[-1] += f; carry = False; continue
            out.append(f)
        if re.search(r'[^\W\d_][-¬—]$', w): carry = True
    return [f for f in out if len(f) >= 2]


def order_same(X, D, T, MD, MT, p):
    """an 'order' place (the words around it stand elsewhere in the OCR): the same in 1742 where an OCR has its words right after
    the 1744 word before it, or right before the 1744 word after it"""
    t1, t2 = p['t']; tt = [fold(X.words[t][4])[0] for t in range(t1, t2)]
    if not tt: return False
    near = lambda x, y: near_eq(x, y) or (len(x) >= 4 and lev(x, y) <= len(x) // 3)
    for O, M in ((D, MD), (T, MT)):
        jp = max([M[i] for i in range(X.lstart[t1 - 1], X.lend[t1 - 1])] + [-1]) if t1 > 0 else -1
        jn = min([M[i] for i in range(X.lstart[t2], X.lend[t2]) if M[i] >= 0] or [-1]) if t2 < len(X.words) else -1
        if t1 == 0 and jn >= 0:   # the first word, under a large initial the OCR leaves out
            k = O.wof[jn]; prev = joined([O.words[k - 1][3]]) if k > 0 else []
            if prev and len(tt) == 1 and tt[0].endswith(prev[-1]) and len(prev[-1]) >= len(tt[0]) - 1: return True
        if jp >= 0:
            k = O.wof[jp] + 1; ws = joined([O.words[q][3] for q in range(k, min(len(O.words), k + len(tt) + 6))])
            if len(ws) >= len(tt) and all(near(a, b) for a, b in zip(tt, ws)): return True
        if jn >= 0:
            k = O.wof[jn]; ws = joined([O.words[q][3] for q in range(max(0, k - len(tt) - 6), k)])
            if len(ws) >= len(tt) and all(near(a, b) for a, b in zip(tt, ws[-len(tt):])): return True
    return False


def free_runs(X, O, M, places, V, key):
    """the stretches of OCR words that no 1744 letter is matched with and that no place reads: [(k1, k2, content letters)]"""
    cov = [False] * len(O.S)
    for j in M:
        if j >= 0: cov[j] = True
    used = set()
    for p in places:
        r = p.get(key)
        if r and 'k' in r and p['kind'] != 'added': used.update(range(*r['k']))
    free = lambda k: not any(cov[slice(*O.wl[k])]) and k not in used
    out = []; k = 0; n = len(O.words)
    while k < n:
        if O.wl[k][1] > O.wl[k][0] and free(k):
            k1 = k
            while k < n and (free(k) or O.wl[k][1] == O.wl[k][0]): k += 1
            raw = O.raw(k1, k)
            ws = [w[0] for w in mc.tokens(amp(raw))]
            content = sum(len(w) for w in ws if len(w) >= 3 and V.get(w, 0) > 0)
            let = [c for c in raw if c.isalpha()]
            if content >= DROP_MIN and sum(c.isupper() for c in let) < 0.6 * len(let):   # not a heading in capitals
                out.append((k1, k, content))
        else: k += 1
    return out


def dropped(X, D, T, MD, MT, places, V):
    """1742 passages that 1744 lacks: stretches of 1742 words that no 1744 word is matched with, in both OCRs (their words
    shared), placed in 1744 after the 1744 word matched last before them"""
    rD = free_runs(X, D, MD, places, V, 'djvu'); rT = free_runs(X, T, MT, places, V, 'tess')
    inv = {}
    for i, j in enumerate(MD):
        if j >= 0: inv[j] = i
    out = []
    for k1, k2, c in rD:
        wd = set(w for w in joined(D.words[k][3] for k in range(k1, k2)) if len(w) >= 3)
        lf = D.words[k1][0]
        best = None
        for q1, q2, c2 in rT:
            if abs(T.words[q1][0] - lf) > 0: continue
            wt = set(w for w in joined(T.words[q][3] for q in range(q1, q2)) if len(w) >= 3)
            sh = len(wd & wt) / max(1, min(len(wd), len(wt)))
            if sh >= 0.5 and (best is None or sh > best[0]): best = (sh, q1, q2)
        if not best: continue
        j = D.wl[k1][0] - 1
        while j >= 0 and j not in inv: j -= 1
        i = inv.get(j, -1); t = X.wof[i] + 1 if i >= 0 else 0
        if any(p['kind'] == 'reader' and p['t'][0] - 2 <= t <= p['t'][1] + 2 for p in places): continue   # a reader reads it there
        out.append({'t': [t, t], 'kind': 'dropped', 'unit': X.words[min(t, len(X.words) - 1)][0], 'text': '', 'letters': 0,
                    'after': X.words[t - 1][4] if t > 0 else '', 'leaf': lf,
                    'djvu': {'raw': D.raw(k1, k2), 'k': [k1, k2]}, 'tess': {'raw': T.raw(best[1], best[2]), 'k': [best[1], best[2]]}})
    return out


def collate():
    Wt = witness()
    X = Text44()
    D = Ocr(ocr_djvu(Wt), 'djvu'); T = Ocr(ocr_tess(), 'tesseract')
    V = latin_vocabulary()
    print('letters: 1744 %d, djvu %d, tesseract %d' % (len(X.S), len(D.S), len(T.S)))
    res = {}
    for O in (D, T):
        bl = align(X.S, O.S); M = amap(bl, len(X.S))
        res[O.name] = [bl, M, matched(X, M)]
        print(O.name, 'blocks', len(bl), 'words matched %.3f' % (sum(res[O.name][2]) / len(X.words)))
    (_, MD, okD), (_, MT, okT) = res['djvu'], res['tesseract']
    first = [q for t1, t2 in regions(X, MD, MT, okD, okT) for q in classify_region(X, D, T, MD, MT, t1, t2, V, False, (okD, okT))]
    # moved passages: an addition of 60 letters or more aligned anew with the whole of each OCR; the letters both OCRs place
    # elsewhere were moved
    MD2, MT2 = list(MD), list(MT); moved = [False] * len(X.S)
    for p in first:
        if p['kind'] != 'added' or p['letters'] < MOVED_MIN: continue
        a0, a1 = X.lstart[p['t'][0]], X.lend[p['t'][1] - 1]
        sub = {}
        for O in (D, T):
            bl = [b for b in anchors(X.S, O.S, a0, a1, 0, len(O.S), 10, True)]
            sub[O.name] = bl
        mD = amap(sub['djvu'], len(X.S)); mT = amap(sub['tesseract'], len(X.S))
        for O, mm in ((D, mD), (T, mT)):   # only the run of leaves that holds the passage: chance matches elsewhere left out
            lv = collections.Counter(O.words[O.wof[mm[i]]][0] for i in range(a0, a1) if mm[i] >= 0)
            if not lv: continue
            tot = sum(lv.values()); keep = {l for l, c in lv.items() if c >= 0.05 * tot}
            lo, hi = min(keep), max(keep)
            for i in range(a0, a1):
                if mm[i] >= 0 and not lo <= O.words[O.wof[mm[i]]][0] <= hi: mm[i] = -1
        both = sum(1 for i in range(a0, a1) if mD[i] >= 0 and mT[i] >= 0)
        p['moved share'] = round(both / (a1 - a0), 3)
        if both < MOVED * (a1 - a0): continue
        for i in range(a0, a1):
            if mD[i] >= 0: MD2[i] = mD[i]
            if mT[i] >= 0: MT2[i] = mT[i]
            if mD[i] >= 0 or mT[i] >= 0: moved[i] = True
    okD2, okT2 = matched(X, MD2), matched(X, MT2)
    coverD = [False] * len(D.S); coverT = [False] * len(T.S)
    for M, cov in ((MD2, coverD), (MT2, coverT)):
        for j in M:
            if j >= 0: cov[j] = True
    places = [q for t1, t2 in regions(X, MD2, MT2, okD2, okT2) for q in classify_region(X, D, T, MD2, MT2, t1, t2, V, True, (okD2, okT2))]
    places += insertions(X, D, T, MD2, MT2, okD2, okT2, coverD, coverT, V)
    # runs of moved words
    mv = []; t = 0
    while t < len(X.words):
        if X.lend[t] > X.lstart[t] and moved[X.lstart[t]]:
            t1 = t
            while t < len(X.words) and (X.lend[t] == X.lstart[t] or moved[X.lstart[t]] or not (okD2[t] and okT2[t])): t += 1
            while t > t1 and not moved[X.lstart[t - 1]]: t -= 1
            mv.append((t1, t))
        else: t += 1
    for t1, t2 in mv:
        lv = collections.Counter(D.words[D.wof[MD2[i]]][0] for i in range(X.lstart[t1], X.lend[t2 - 1]) if MD2[i] >= 0)
        keep = [l for l, c in lv.items() if c >= 0.05 * sum(lv.values())]
        places.append({'t': [t1, t2], 'kind': 'moved', 'unit': X.words[t1][0], 'text': ' '.join(X.words[t][4] for t in range(t1, t2)),
                       'letters': X.lend[t2 - 1] - X.lstart[t1], 'leaves': [min(keep), max(keep)] if keep else None})
    for p in places:
        if p['kind'] == 'order' and order_same(X, D, T, MD2, MT2, p): p['kind'] = 'order same'
    places += dropped(X, D, T, MD2, MT2, places, V)
    places.sort(key=lambda p: (p['t'][0], p['t'][1]))
    return {'X': X, 'D': D, 'T': T, 'MD': MD2, 'MT': MT2, 'okD': okD2, 'okT': okT2, 'moved': moved, 'places': places, 'first': first, 'V': V, 'Wt': Wt}


# ---------- the check list: Silverthorne's square brackets (the additions of 1744 in the English) ----------
OLL = os.path.join(WORK, 'logic', 'oll', 'Hutcheson_1351.xml')
ENG = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')


def brackets():
    """the bracketed passages of six words or more of the translation (the OLL XML, notes left out), each with the 1744 unit
    and the spans of the Latin sentences the English layer aligns with its first and last sentences"""
    import html as H
    x = open(OLL, encoding='utf-8').read()
    a = x.index('Comprehending ONTOLOGY'); b = re.compile(r'<head[^>]*>(?:<hi[^>]*>)?On the Natural Sociability').search(x, a).start()
    x = re.sub(r'<note .*?</note>|<ref [^>]*>.*?</ref>|<pb[^>]*/>', '', x[a:b], flags=re.S)
    x = re.sub(r'\[(?:cp|cb)[^\]]*\]', '', H.unescape(x))
    full = ''
    for tag, t in re.findall(r'<(head|p)[^>]*>(.*?)</\1>', x, re.S):
        full += ('\n#H ' if tag == 'head' else '\n') + re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', t)).strip()
    depth = 0; out = []
    for i, ch in enumerate(full):
        if ch == '[':
            depth += 1
            if depth == 1: s0 = i
        elif ch == ']':
            depth -= 1
            if depth == 0: out.append(('#H ' if full[:s0].endswith('#H ') else '') + full[s0 + 1:i])
    E = json.load(open(ENG, encoding='utf-8'))['units']
    norm = lambda t: re.sub(r'[^a-z]', '', t.lower())
    sents = [(uid, k, norm(s)) for uid, u in E.items() for k, s in enumerate(u['sents'])]
    res = []
    for br in out:
        if len(br.split()) < 6: continue
        paras = [p for p in br.split('\n') if p.strip()]
        body = [p for p in paras if not p.startswith('#H')] or paras
        first, last = norm(body[0])[:60], norm(body[-1])[-60:]
        hit = lambda key, end: next(((uid, k) for uid, k, s in sents if (s.endswith(key) or key in s) if key), None)
        f = next(((uid, k) for uid, k, s in sents if first[:40] and first[:40] in s), None)
        l = next(((uid, k) for uid, k, s in sents if last[-40:] and last[-40:] in s), None)
        spans = []
        for got in (f, l):
            if not got: spans.append(None); continue
            uid, k = got; u = E[uid]
            lat = [i for g in u['align'] if k in g[1] for i in g[0]]
            spans.append((uid, u['fr'][min(lat)][0], u['fr'][max(lat)][1]) if lat else (uid, None, None))
        res.append({'words': len(br.split()), 'head': paras[0][3:] if paras[0].startswith('#H') else '', 'start': body[0][:80],
                    'first': spans[0], 'last': spans[1]})
    return res


def check_list(C):
    """per bracketed passage: the share of the Latin of its first and last sentences that the collation finds added or moved"""
    X = C['X']; cov = collections.defaultdict(set)
    for p in C['places']:
        if p['kind'] not in ('added', 'moved'): continue
        for t in range(*p['t']):
            u, part, a, b, w = X.words[t]
            cov[u].update(range(a, b))
    out = []
    for br in brackets():
        sh = []
        for sp in (br['first'], br['last']):
            if not sp or sp[1] is None: sh.append(None); continue
            uid, a, b = sp; t = C['X'].text(uid, 't')
            letters = [q for q in range(a, b) if t[q].isalpha()]
            sh.append(round(sum(1 for q in letters if q in cov[uid]) / max(1, len(letters)), 2))
        out.append(dict(br, share=sh))
    return out


def collate_mode():
    C = collate(); places, first = C['places'], C['first']
    print(collections.Counter(p['kind'] for p in places))
    for k, br in enumerate(check_list(C), 1):
        print('bracket %2d' % k, br['words'], br['first'], br['last'], br['share'], br['head'][:30], '|', br['start'][:50])
    print('added letters', sum(p['letters'] for p in places if p['kind'] == 'added'), 'moved letters', sum(p['letters'] for p in places if p['kind'] == 'moved'))
    json.dump({'places': places, 'first': first}, open(os.path.join(W, 'places.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)


# ---------- the readers' batches ----------
RD = os.path.join(W, 'read')
JOBS = os.path.join(WORK, 'open_problems', 'readers', 'met42_round1.json')
PROMPT_READ = os.path.join(ROOT, 'tools', 'transcription', 'READ42_PROMPT_MET.md')
PER_AGENT = 21
SAMPLE_SEED = 1742


def img_boxes(O, k1, k2):
    """per leaf, the boxes (image pixels) of the OCR words k1..k2 and the column bounds"""
    from PIL import Image
    out = collections.defaultdict(list)
    for k in range(max(0, k1), min(len(O.words), k2)):
        lf = O.words[k][0]; wd, ht, lines = O.L[lf]
        f = Image.open(os.path.join(W, 'img', 'm42_n%d.jpg' % lf)).width / wd
        b = O.box(k); out[lf].append(tuple(int(v * f) for v in b))
    return out


def crop_lines(O, D, T, kd, kt, pad=1):
    """a crop per leaf of the full lines of the 1742 column that hold the OCR words kd (djvu) and kt (Tesseract), pad lines above
    and below: [(leaf, PIL image)]"""
    from PIL import Image
    by = collections.defaultdict(list)
    for Oc, kk in ((D, kd), (T, kt)):
        if not kk: continue
        for lf, bs in img_boxes(Oc, *kk).items(): by[lf] += bs
    out = []
    for lf in sorted(by):
        im = Image.open(os.path.join(W, 'img', 'm42_n%d.jpg' % lf)).convert('L')
        wd, ht, lines = T.L[lf]; col = column(lines)
        x0, x1 = (col if col else (0, im.width))
        bs = by[lf]; y0 = min(b[1] for b in bs); y1 = max(b[3] for b in bs)
        hs = sorted(b[3] - b[1] for b in bs); lh = max(30, hs[len(hs) // 2] * 1.25)
        box = (max(0, int(x0 - 0.04 * (x1 - x0))), max(0, int(y0 - (pad + 0.3) * lh)), min(im.width, int(x1 + 0.04 * (x1 - x0))),
               min(im.height, int(y1 + (pad + 0.3) * lh)))
        out.append((lf, im.crop(box)))
    return out


def ocr_range(p, key, O, n=1, X=None, M=None):
    """the OCR words of a place, or the words around it where it has none (from the words matched around it, map M)"""
    r = p.get(key)
    if r and 'k' in r:
        k1, k2 = r['k']
        return [k1 - (n if k1 == k2 else 0), k2 + (n if k1 == k2 else 0)]
    if X is None: return None
    t1, t2 = p['t']
    jp = max([M[i] for i in range(X.lstart[t1 - 1], X.lend[t1 - 1])] + [-1]) if t1 > 0 else -1
    jn = min([M[i] for i in range(X.lstart[t2], X.lend[t2]) if M[i] >= 0] or [-1]) if t2 < len(X.words) else -1
    if jp >= 0 and jn > jp and O.wof[jn] - O.wof[jp] <= 40: return [O.wof[jp], O.wof[jn] + 1]
    if jp >= 0: return [O.wof[jp], O.wof[jp] + 6]
    if jn >= 0: return [max(0, O.wof[jn] - 5), O.wof[jn] + 1]
    return None


def text_of(X, t1, t2):
    """the 1744 text of words t1..t2 as printed (a new unit begins after ' ¶ ')"""
    out = []; t = t1
    while t < t2:
        u, part = X.words[t][:2]; a = X.words[t]
        while t < t2 and X.words[t][:2] == (u, part): t += 1
        out.append(X.text(u, part)[a[2]:X.words[t - 1][3]])
    return ' ¶ '.join(out)


def ctx(X, t, n, side):
    """n words of 1744 before word t (side -1) or from word t on (side +1), within the unit"""
    if side < 0:
        t0 = t - 1
        if t0 < 0: return ''
        u = X.words[t0][:2]; t1 = t0
        while t1 > 0 and t0 - t1 < n - 1 and X.words[t1 - 1][:2] == u: t1 -= 1
        return X.text(*u)[X.words[t1][2]:X.words[t0][3]]
    if t >= len(X.words): return ''
    u = X.words[t][:2]; t1 = t
    while t1 + 1 < len(X.words) and t1 - t < n - 1 and X.words[t1 + 1][:2] == u: t1 += 1
    return X.text(*u)[X.words[t][2]:X.words[t1][3]]


def page_of(lf): return 'p. %d' % (lf - LEAF0)


def short(X, t1, t2, n=12):
    """the words of a long passage: its first and last n words"""
    if t2 - t1 <= 2 * n + 4: return text_of(X, t1, t2)
    return text_of(X, t1, t1 + n) + ' … [%d words] … ' % (t2 - t1 - 2 * n) + text_of(X, t2 - n, t2)


def read_mode():
    import random
    C = collate(); X, D, T = C['X'], C['D'], C['T']; P = C['places']
    for d in ('in', 'out', 'img'): os.makedirs(os.path.join(RD, d), exist_ok=True)
    items = []
    def image(key, parts):
        parts = [(lf, c) for lf, c in parts if c.width > 10 and c.height > 10]
        if not parts: return None
        mc.stack([('1742, %s' % page_of(lf), c) for lf, c in parts], os.path.join(RD, 'img', key + '.jpg'))
        return os.path.join(RD, 'img', key + '.jpg')
    def text_item(key, ps, where='text', pad=1):
        t1 = min(p['t'][0] for p in ps); t2 = max(p['t'][1] for p in ps)
        kd = [min(r[0] for r in rs), max(r[1] for r in rs)] if (rs := [x for x in (ocr_range(p, 'djvu', D, 1, X, C['MD']) for p in ps) if x]) else None
        kt = [min(r[0] for r in rs), max(r[1] for r in rs)] if (rs := [x for x in (ocr_range(p, 'tess', T, 1, X, C['MT']) for p in ps) if x]) else None
        parts = crop_lines(None, D, T, kd, kt, pad)
        im = image(key, parts)
        if im is None: print('no crop', key, [p['t'] for p in ps], kd, kt)
        it = {'key': key, 'unit': X.words[min(t1, len(X.words) - 1)][0], 'where': where, 'image': im,
              'before': ctx(X, t1, 6, -1), 'words': text_of(X, t1, t2), 'after': ctx(X, t2, 6, +1),
              'places': [[p['t'][0], p['t'][1], p['kind']] for p in ps], 'leaves': sorted({lf for lf, _ in parts})}
        return it
    # 1. the places no script can settle, near places together
    rp = sorted([p for p in P if p['kind'] in ('reader', 'only42')], key=lambda p: p['t'])
    groups = []
    for p in rp:
        g = groups[-1] if groups else None
        if g and p['t'][0] - g[-1]['t'][1] <= 8 and X.words[min(p['t'][0], len(X.words) - 1)][0] == X.words[min(g[0]['t'][0], len(X.words) - 1)][0] \
                and p['t'][1] - g[0]['t'][0] <= 60:
            g.append(p)
        else: groups.append([p])
    for n, g in enumerate(groups):
        items.append(text_item('r%03d' % n, g))
    # 2. 1742 passages that 1744 lacks
    for n, p in enumerate([p for p in P if p['kind'] == 'dropped']):
        it = text_item('d%02d' % n, [p], 'text', 2); it['ocr'] = p['djvu']['raw'].replace('ſ', 's')
        items.append(it)
    # 3. places where the words around stand elsewhere in 1742: the lines after the 1742 place of `before`, and before that of `after`
    for n, p in enumerate([p for p in P if p['kind'] == 'order']):
        t1, t2 = p['t']; parts = []
        for O, M in ((D, C['MD']), (T, C['MT'])):
            jp = max([M[i] for i in range(X.lstart[t1 - 1], X.lend[t1 - 1])] + [-1]) if t1 > 0 else -1
            jn = min([M[i] for i in range(X.lstart[t2], X.lend[t2]) if M[i] >= 0] or [-1]) if t2 < len(X.words) else -1
            if O is T:
                if jp >= 0: parts += [('after', c) for c in crop_lines(None, D, T, None, [O.wof[jp], O.wof[jp] + 12], 1)]
                if jn >= 0: parts += [('before', c) for c in crop_lines(None, D, T, None, [O.wof[jn] - 12, O.wof[jn] + 1], 1)]
        key = 'o%02d' % n
        a = [(lf, c) for w, (lf, c) in parts if w == 'after']; b = [(lf, c) for w, (lf, c) in parts if w == 'before']
        it = {'key': key, 'unit': X.words[t1][0], 'where': 'order', 'before': ctx(X, t1, 6, -1), 'words': text_of(X, t1, t2),
              'after': ctx(X, t2, 6, +1), 'places': [[t1, t2, 'order']]}
        if a: it['image'] = image(key, a)
        if b: it['image2'] = image(key + 'b', b)
        it['leaves'] = sorted({lf for lf, _ in a + b})
        items.append(it)
    # 4. the title page
    items.append({'key': 'tp', 'unit': 'Tit', 'where': 'title page', 'pages': [C['Wt'].image(2)],
                  'text1744': X.U['Tit']['text'], 'leaves': [2]})
    # the Claude Opus sample: places the script settled, read afresh (the error of the rules)
    rnd = random.Random(SAMPLE_SEED); sample = []
    both = [p for p in P if p['kind'] == 'both']; add = [p for p in P if p['kind'] == 'added']
    small = [p for p in add if p['letters'] < 100]; big = [p for p in add if p['letters'] >= 100]
    for kind, ps, k in (('both', both, 20), ('added', small, 10), ('added', big, 10), ('noise', [p for p in P if p['kind'] == 'noise'], 8),
                        ('slip', [p for p in P if p['kind'] == 'slip'], 8), ('order same', [p for p in P if p['kind'] == 'order same'], 7)):
        for p in rnd.sample(ps, min(k, len(ps))):
            key = 's%02d' % len(sample)
            it = text_item(key, [p])
            if p['kind'] == 'added' and p['t'][1] - p['t'][0] > 28: it['words'] = short(X, *p['t'])
            sample.append(it)
    # batches and the jobs file
    jobs = []
    def batches(its, name, model, task):
        nb = -(-len(its) // PER_AGENT); size = -(-len(its) // nb)   # batches of even size, PER_AGENT at most
        for b in range(nb):
            bn = '%s%02d' % (name, b); part = its[b * size:(b + 1) * size]
            fi = os.path.join(RD, 'in', bn + '.json'); fo = os.path.join(RD, 'out', bn + '.json')
            json.dump({'items': [{k: v for k, v in it.items() if k not in ('places', 'leaves')} for it in part]},
                      open(fi, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            jobs.append({'task': '%s %s: %s, %d places' % ('MET42', bn, task, len(part)), 'model': model,
                         'prompt': 'Read %s and follow it. Read %s and write %s.' % (PROMPT_READ, fi, fo)})
    batches(items, 'r', 'Claude Sonnet', 'Synopsis metaphysicae, Glasgow 1742, read on the page')
    batches(sample, 's', 'Claude Opus', 'Synopsis metaphysicae, Glasgow 1742, read on the page (a sample of the places the script settled)')
    json.dump(jobs, open(JOBS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump({'items': items, 'sample': sample}, open(os.path.join(RD, 'items.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('items', len(items), collections.Counter(it['where'] for it in items), 'sample', len(sample))
    print('jobs', collections.Counter(j['model'] for j in jobs), JOBS)


# ---------- the readings: what 1742 has at each place ----------
JOBS2 = os.path.join(WORK, 'open_problems', 'readers', 'met42_round2.json')
PROMPT_CHECK = os.path.join(ROOT, 'tools', 'transcription', 'CHECK42_PROMPT_MET.md')
# items whose crops the first readers found too small (the coordinator's list from their notes), read again on whole pages
RECROP = set('r003 r005 r009 r020 r029 r045 r049 r052 r061 r068 r075 r076 r085 r089 r092 r113 r119 r126 r132 r133 r141 r155 '
             'r157 r164 r176 r183 r184 r192 r198 r208 r209 r213 r218 r226 r237 r249 r250 o02 o03 o04 o05 o07 o09 d01 d07 d08 '
             's16 s23 s24 s39 s40 s44 s50'.split())
CROP_WORDS = re.compile(r'not in (the )?(image|crop)|outside|cut|above the crop|below the crop|next page|previous page|'
                        r'not imaged|partly|catchword|foot of|beyond the crop|clipped', re.I)


def reading_words(s):
    """the words of a reader's copy: a word divided at a line end joined, & as et"""
    s = s.replace('ſ', 's')
    s = re.sub(r'(?<=[^\W\d_])-?\|\s*(?=[^\W\d_])', '', s)
    s = s.replace('|', ' ').replace('¶', ' ')
    return [m.group() for m in WORD.finditer(amp(s))]


def stretch(X, t1, t2, n=6):
    """the 1744 word indices of an item: before (n words at most, within the unit), the words, after"""
    b = []; t0 = t1 - 1
    if t0 >= 0:
        u = X.words[t0][:2]; t = t0
        while t > 0 and t0 - t < n - 1 and X.words[t - 1][:2] == u: t -= 1
        b = list(range(t, t1))
    a = []
    if t2 < len(X.words):
        u = X.words[t2][:2]; t = t2
        while t + 1 < len(X.words) and t - t2 < n - 1 and X.words[t + 1][:2] == u: t += 1
        a = list(range(t2, t + 1))
    return b, list(range(t1, t2)), a


def segments(X, idx, words):
    """the differences between the 1744 words idx and a reader's 1742 words: [(i1, i2, j1, j2)] in positions of idx and
    words, with the edges where the copy starts late or stops early left out"""
    tt = [fold(X.words[t][4])[0] for t in idx]; ww = [fold(w)[0] for w in words]
    ops = word_ops(tt, ww)
    out = [(i1, i2, j1, j2) for tag, i1, i2, j1, j2 in ops if tag != 'equal']
    if out and out[0][0] == 0 and out[0][2] == out[0][3] == 0: out = out[1:]          # the copy starts later
    if out and out[-1][1] == len(tt) and out[-1][2] == out[-1][3] == len(ww): out = out[:-1]   # or stops earlier
    return out


def ocr_bag(C, places, extra=12):
    """the folded words of both OCRs near the places"""
    bag = []
    for p in places:
        for key, O in (('djvu', C['D']), ('tess', C['T'])):
            r = ocr_range(p, key, O, 1, C['X'], C['MD'] if key == 'djvu' else C['MT'])
            if r: bag += joined([O.words[k][3] for k in range(max(0, r[0] - extra), min(len(O.words), r[1] + extra))])
    return bag


def found(w, bag):
    return any(near_eq(w, b) or (len(w) >= 4 and lev(w, b) <= len(w) // 3) for b in bag)


def load_readings(prefix=''):
    R = {}
    for f in sorted(glob.glob(os.path.join(RD, 'out', prefix + '*.json'))):
        for r in json.load(open(f, encoding='utf-8'))['readings']: R[r['key']] = r
    return R


# pages the readers' notes point to without naming them, and crops that show another passage (left out of round 2)
EXTRA_PAGES = {'o02': [26, 27], 'o04': [30], 'r003': [5], 'r089': [34, 35, 36], 's16': [48], 's23': [26, 27, 29], 's39': [81], 's40': [26, 27]}
BAD_CROPS = {'o02': ('image', 'image2'), 'o03': ('image2',), 'o04': ('image', 'image2'), 's23': ('image',), 's39': ('image',), 's40': ('image',)}
SAMPLE2 = 20   # readings the OCR supports, checked at random (the error of the first readings)
NEXT_PAGE = re.compile(r'next page|catchword|foot of|page ends|image ends|crop ends|runs? (past|from)|spans pp|p\. \d+ to p|not imaged', re.I)
PREV_PAGE = re.compile(r'previous page|starts? on p|not imaged|before p\.|above the crop|line above|top of', re.I)


def round2_mode():
    import random
    C = collate(); X = C['X']
    I = json.load(open(os.path.join(RD, 'items.json'), encoding='utf-8'))
    IT = {it['key']: it for it in I['items'] + I['sample']}
    R = load_readings()
    for d in ('pages', 'in2', 'out2'): os.makedirs(os.path.join(RD, d), exist_ok=True)
    def page(lf):
        fn = os.path.join(RD, 'pages', 'n%d.jpg' % lf)
        if not os.path.exists(fn): C['Wt'].page(lf, 1500).save(fn, quality=85)
        return fn
    pidx = {(p['t'][0], p['t'][1], p['kind']): p for p in C['places']}
    def neighbour_leaves(t1, t2):
        out = set()
        for O, M in ((C['D'], C['MD']), (C['T'], C['MT'])):
            for t in (t1 - 1, t2):
                if 0 <= t < len(X.words):
                    out |= {O.words[O.wof[M[i]]][0] for i in range(X.lstart[t], X.lend[t]) if M[i] >= 0}
        return out
    why = {}; supported = []
    for key, it in IT.items():
        r = R.get(key, {}); w = []
        ps = [pidx[tuple(x)] for x in it.get('places', []) if tuple(x) in pidx]
        if key in RECROP or CROP_WORDS.search(r.get('note', '')): w.append('crop')
        if key.startswith('s'):
            if w: why[key] = w
            continue   # the Claude Opus sample is not checked again, save where its crop failed
        if r.get('same') == 'unsure': w.append('unsure')
        if it['where'] == 'order': w.append('order')
        if it['where'] == 'title page': w.append('title page')
        if key.startswith('d'): w.append('dropped')
        if it['where'] == 'text' and not w and ps:
            t1 = min(p['t'][0] for p in ps); t2 = max(p['t'][1] for p in ps)
            b, ww, a = stretch(X, t1, t2); idx = b + ww + a
            words = reading_words(r.get('reads', '')); bag = ocr_bag(C, ps); sup = True
            for i1, i2, j1, j2 in segments(X, idx, words):
                new = [fold(x)[0] for x in words[j1:j2]]; gone = [fold(X.words[idx[i]][4])[0] for i in range(i1, i2)]
                if not all(found(x, bag) for x in new if len(x) >= 2): sup = False
                if not new and any(found(x, bag) for x in gone if len(x) >= 4): sup = False
            if not sup: w.append('not in the OCR')
            else: supported.append(key)
        if w: why[key] = w
    for key in random.Random(SAMPLE_SEED + 2).sample(supported, min(SAMPLE2, len(supported))): why[key] = ['sample']
    checks = []
    for key, it in IT.items():
        if key not in why: continue
        r = R.get(key, {}); note = r.get('note', '')
        ch = {k: v for k, v in it.items() if k not in ('places', 'leaves', 'image', 'image2')}
        for k in ('image', 'image2'):
            if it.get(k) and k not in BAD_CROPS.get(key, ()): ch[k] = it[k]
        ch['reading'] = '' if key.startswith('s') else r.get('reads', '')
        if it['where'] == 'order': ch['reading2'] = r.get('reads2', '')
        ch['reader_note'] = '' if key.startswith('s') else note
        lv = set(it.get('leaves', [])); ext = set()
        if 'crop' in why[key] or it['where'] == 'order' or key.startswith('d'):
            ext |= lv
            if NEXT_PAGE.search(note): ext |= {lf + 1 for lf in lv}
            if PREV_PAGE.search(note): ext |= {lf - 1 for lf in lv}
            for m_ in re.finditer(r'\bpp?\. ?(\d+)(?:\s*(?:-|–|to p\.)\s*(\d+))?', note):   # pages the note names
                ext |= {int(g) + LEAF0 for g in m_.groups() if g}
            ext |= set(EXTRA_PAGES.get(key, []))
            if it['where'] == 'order' or key.startswith('s'): ext |= neighbour_leaves(*it['places'][0][:2])
            ch['pages'] = [page(lf) for lf in sorted(ext) if 4 <= lf <= 92]
        checks.append((why[key][0], ch))
    jobs = []
    light = [c for w, c in checks if 'pages' not in c]; heavy = [c for w, c in checks if 'pages' in c]
    for name, its, per in (('c', light, 21), ('p', heavy, 12)):
        if not its: continue
        nb = -(-len(its) // per); size = -(-len(its) // nb)
        for b in range(nb):
            bn = '%s%02d' % (name, b); part = its[b * size:(b + 1) * size]
            fi = os.path.join(RD, 'in2', bn + '.json'); fo = os.path.join(RD, 'out2', bn + '.json')
            json.dump({'items': part}, open(fi, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            jobs.append({'task': 'MET42 %s: Synopsis metaphysicae, Glasgow 1742, readings checked on the page, %d places' % (bn, len(part)),
                         'model': 'Claude Opus', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (PROMPT_CHECK, fi, fo)})
    json.dump(jobs, open(JOBS2, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump({k: v for k, v in why.items()}, open(os.path.join(RD, 'why2.json'), 'w'), indent=0)
    print('checks', len(checks), collections.Counter(w for w, c in checks), 'not checked', len(IT) - len(checks),
          'light', len(light), 'with pages', len(heavy), 'pages', sum(len(c.get('pages', [])) for c in heavy), 'jobs', len(jobs))


# ---------- the layer: editions/<ed>/layers/changes-1742.json and its marks in data.json ----------
# The 1742 text at each place, in this order of authority: the Claude Opus check of round 2 (work/met42/read/out2: "corrected",
# "absent"), the Claude Opus readings of the sample (round 1, s..), the Claude Sonnet readings (round 1, r.., o.., d.., tp). A
# reading is compared word by word with the 1744 words of its stretch (spelling aside: j and i, u and v, ae and e, double letters,
# -cumque and -cunque, quum and cum; & as et; capitals, accents, punctuation and word division not compared); changes fewer than
# two words apart are one. Places no reader saw: the two OCRs' words ('both'), and the additions the collation found ('added').
LAYER = os.path.join(ROOT, 'editions', ED, 'layers', 'changes-1742.json')
OLD_TITLE = 'reading of 1742'   # the otherTitle of the layer entry (tools/convert_hutcheson_latin.py) and the title of its d58 spans
MERGE_GAP = 1      # changes this many 1744 words apart or fewer are one item
CHANCE_GAP = 3     # additions this many words apart or fewer are one where the OCR matched the words between on another page
SMALL = 8          # the most words of a change merged with its neighbour (a change of word order)
RD2 = os.path.join(RD, 'out2')


def sp(w):
    """a word for comparison: letters only, spelling variants of the period made one"""
    w = unicodedata.normalize('NFD', w.replace('ſ', 's'))
    w = ''.join(c for c in w if not unicodedata.combining(c)).lower().replace('æ', 'ae').replace('œ', 'oe')
    if w == '&': return 'et'
    w = re.sub(r'[^a-z]', '', w)
    if not w: return ''
    w = w.replace('j', 'i').replace('v', 'u').replace('mq', 'nq')
    w = re.sub(r'(ae|oe)', 'e', w); w = re.sub(r'(.)\1+', r'\1', w)
    return 'cum' if w == 'qum' else w


RTOK = re.compile(r'&|[^\W\d_]+(?:(?:-\s*\||\|(?=[^\W\d_]))\s*[^\W\d_]+)*')


def rclean(s):
    """a reading with marks of doubt and readers' brackets left out, long s as s"""
    return re.sub(r'\[[^\]]*\]', ' ', s.replace('ſ', 's'))


def rtoks(s):
    """the words of a reading: [(word for comparison, start, end)] in rclean(s); a word divided at a line end is one, & is et,
    Greek and the section numbers (a Roman figure with a stop) left out"""
    out = []
    for m in RTOK.finditer(s):
        w = m.group()
        if re.fullmatch(r'[IVXL]{1,5}', w) and s[m.end():m.end() + 1] == '.': continue
        f = sp(re.sub(r'[-|\s]', '', w))
        if f: out.append((f, m.start(), m.end()))
    return out


def rtext(s):
    """reading text as shown: line ends joined, spaces made one, stops at the edges left out"""
    s = re.sub(r'(?<=[^\W\d_])(?:-\s*\||\|(?=[^\W\d_]))\s*', '', s)
    s = re.sub(r'\s+', ' ', s.replace('|', ' ')).strip()
    return s.strip(' ,;:.')


def peel(a, b):
    """a replace of words a by b: the words at its edges that are the same letters across a word division, peeled off:
    (p, q, p2, q2) words of a and b equal at the start and at the end"""
    A, B = ''.join(a), ''.join(b)
    ca = {sum(len(x) for x in a[:k]): k for k in range(len(a) + 1)}; cb = {sum(len(x) for x in b[:k]): k for k in range(len(b) + 1)}
    L = 0
    while L < min(len(A), len(B)) and A[L] == B[L]: L += 1
    pre = max([c for c in ca if c in cb and c <= L])
    p, q = ca[pre], cb[pre]
    A2, B2 = A[pre:], B[pre:]
    ra = {len(A) - c: len(a) - k for c, k in ca.items() if c >= pre}; rb = {len(B) - c: len(b) - k for c, k in cb.items() if c >= pre}
    L = 0
    while L < min(len(A2), len(B2)) and A2[-1 - L] == B2[-1 - L]: L += 1
    suf = max([c for c in ra if c in rb and c <= L])
    return p, q, ra[suf], rb[suf]


def lcs_pairs(E, R):
    """the word pairs of a longest common subsequence of E and R; a pair alone (no pair next to it) with three words or more
    unpaired on each side, in both lists, is left out (a common word met by chance in a recast passage)"""
    n, m = len(E), len(R)
    L = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        Li, Li1, Ei = L[i], L[i + 1], E[i]
        for j in range(m - 1, -1, -1):
            Li[j] = Li1[j + 1] + 1 if Ei == R[j] else max(Li1[j], Li[j + 1])
    pairs = []; i = j = 0
    while i < n and j < m:
        if E[i] == R[j] and L[i][j] == L[i + 1][j + 1] + 1: pairs.append((i, j)); i += 1; j += 1
        elif L[i + 1][j] >= L[i][j + 1]: i += 1
        else: j += 1
    keep = []
    for k, (i, j) in enumerate(pairs):
        pi, pj = pairs[k - 1] if k else (-1, -1); ni, nj = pairs[k + 1] if k + 1 < len(pairs) else (n, m)
        alone = not (pi == i - 1 and pj == j - 1) and not (ni == i + 1 and nj == j + 1)
        if alone and min(i - pi, j - pj) > 3 and min(ni - i, nj - j) > 3: continue
        keep.append((i, j))
    return keep


def opcodes(E, R, pairs=None):
    """difflib-like opcodes from lcs_pairs (or the pairs given)"""
    out = []; i = j = 0
    for a, b in (lcs_pairs(E, R) if pairs is None else pairs) + [(len(E), len(R))]:
        if a > i or b > j: out.append(('replace' if a > i and b > j else 'delete' if a > i else 'insert', i, a, j, b))
        if a < len(E): out.append(('equal', a, a + 1, b, b + 1))
        i, j = a + 1, b + 1
    return out


def matched_pairs(E, R):
    return lcs_pairs(E, R)


def split_pairs(E, R, nb):
    """the pairs where the reading has words that 1744 lacks before E[nb]: the words from E[nb] on matched from the end of the
    reading, those before from its start"""
    after = lcs_pairs(E[nb:][::-1], R[::-1])
    pa = sorted((len(E) - 1 - i, len(R) - 1 - j) for i, j in after)
    jmin = min([j for i, j in pa] or [len(R)])
    return lcs_pairs(E[:nb], R[:jmin]) + pa


MOVE_GAP = 8


def ops_of(E, R, pairs=None):
    """the differences of the 1744 words E and the reading's words R: [(i1, i2, j1, j2)], those fewer than MERGE_GAP+1 words
    apart joined (each of SMALL words or fewer); words that 1744 has some words later or earlier (MOVE_GAP or fewer) one
    change of word order; a stretch the same in letters across a word division is no difference"""
    raw = []
    for tag, i1, i2, j1, j2 in opcodes(E, R, pairs):
        if tag == 'equal': continue
        if tag == 'replace':
            p, q, p2, q2 = peel(E[i1:i2], R[j1:j2])
            i1, j1, i2, j2 = i1 + p, j1 + q, i2 - p2, j2 - q2
            if i1 >= i2 and j1 >= j2: continue
            i2, j2 = max(i1, i2), max(j1, j2)
        raw.append([i1, i2, j1, j2])
    k = 0
    while k + 1 < len(raw):
        a, b = raw[k], raw[k + 1]
        wa = E[a[0]:a[1]] if a[3] == a[2] else R[a[2]:a[3]] if a[1] == a[0] else None
        wb = R[b[2]:b[3]] if a[3] == a[2] and b[1] == b[0] else E[b[0]:b[1]] if a[1] == a[0] and b[3] == b[2] else None
        if wa and wb and ''.join(wa) == ''.join(wb) and b[0] - a[1] <= MOVE_GAP:
            raw[k:k + 2] = [[a[0], b[1], a[2], b[3]]]
            continue
        k += 1
    out = []
    for o in raw:
        if out and o[0] - out[-1][1] <= MERGE_GAP and o[0] - out[-1][1] == o[2] - out[-1][3] and \
                max(o[1] - o[0], o[3] - o[2], out[-1][1] - out[-1][0], out[-1][3] - out[-1][2]) <= SMALL:
            out[-1][1], out[-1][3] = o[1], o[3]
        else: out.append(o)
    return [tuple(o) for o in out]


def final_readings():
    """key -> (item, reading {'reads', 'reads2', 'absent', 'unsure', 'by', 'checked'})"""
    I = json.load(open(os.path.join(RD, 'items.json'), encoding='utf-8'))
    IT = {it['key']: it for it in I['items'] + I['sample']}
    R1 = load_readings()
    R2 = {c['key']: c for f in sorted(glob.glob(os.path.join(RD2, '*.json'))) for c in json.load(open(f, encoding='utf-8'))['checks']}
    out = {}
    for key, it in IT.items():
        r = {k: R1.get(key, {}).get(k, '') for k in ('reads', 'reads2', 'note', 'same')}
        r['by'] = 'Claude Opus' if key.startswith('s') else 'Claude Sonnet'; r['checked'] = ''
        c = R2.get(key)
        if c:
            r['checked'] = c['verdict']; r['note2'] = c.get('note', '')
            if c['verdict'] == 'corrected':
                r['reads'] = c['reads']; r['by'] = 'Claude Opus'
                if c.get('reads2'): r['reads2'] = c['reads2']
            elif c['verdict'] == 'absent': r['absent'] = True; r['by'] = 'Claude Opus'
            elif c['verdict'] == 'unsure': r['unsure'] = c.get('note', '')
        out[key] = (it, r)
    return out


def leaf_of(C, t):
    """the 1742 leaf of 1744 word t: where either OCR has it, else the nearest word it has before or after"""
    X = C['X']
    for d in range(0, 40):
        for tt in (t - d, t + d):
            if 0 <= tt < len(X.words):
                for O, M in ((C['D'], C['MD']), (C['T'], C['MT'])):
                    js = [M[i] for i in range(X.lstart[tt], X.lend[tt]) if M[i] >= 0]
                    if js: return O.words[O.wof[js[0]]][0]
    return None


def vocab_s():
    """the words of the Latin editions' texts, long s and f apart (as the OCR confuses them), with their counts"""
    def norm(w):
        w = unicodedata.normalize('NFD', w.replace('ſ', 's'))
        return ''.join(c for c in w if not unicodedata.combining(c)).lower().replace('æ', 'ae').replace('œ', 'oe')
    V = collections.Counter()
    for f in glob.glob(os.path.join(ROOT, 'editions', '*', 'edition.json')):
        if json.load(open(f, encoding='utf-8')).get('lang') != 'la': continue
        t = os.path.join(os.path.dirname(f), 'text.json')
        if not os.path.exists(t): continue
        for u in json.load(open(t, encoding='utf-8'))['units']:
            for x in [u.get('text', '')] + [n.get('text', '') for n in u.get('notes', [])]:
                for w in WORD.findall(x): V[norm(w)] += 1
    return V, norm


SHORT = {'a', 'ab', 'ac', 'ad', 'an', 'at', 'de', 'e', 'ea', 'eo', 'et', 'ex', 'hi', 'id', 'ii', 'in', 'is', 'me', 'ne', 'ob', 're', 'se',
         'si', 'te', 'ut', 'vi'}


def ocr_reading(p, VS, norm):
    """the words of 1742 at a 'both' place from the two OCRs: per word the form a Latin text has (long s or f, as either OCR
    reads it), a word divided at a line end joined (also where the OCR lost the hyphen), specks of one or two letters left
    out, & kept"""
    def words(raw):
        raw = re.sub(r'(?<=[^\W\d_])[-¬—]\s+(?=[^\W\d_])', '', raw.replace('ſ', 's'))
        ws = re.findall(r'&|[^\W\d_]+', raw)
        out = []
        for w in ws:
            if out and out[-1] != '&' and w != '&' and VS.get(norm(out[-1] + w)) and not (VS.get(norm(out[-1])) and VS.get(norm(w))):
                out[-1] += w; continue
            out.append(w)
        return [w for w in out if w == '&' or len(w) > 2 or w.lower() in SHORT]
    key = p.get('taken')
    wd = words((p['djvu'] or {}).get('raw', '')); wt = words((p['tess'] or {}).get('raw', ''))
    if key == 'tesseract': wd, wt = wt, wd
    out = []
    for k, w in enumerate(wd):
        if w == '&': out.append(w); continue
        cands = [w] + ([wt[k]] if k < len(wt) and len(wd) == len(wt) else [])
        cands += [c.replace('f', 's') for c in cands] + [c.replace('s', 'f') for c in cands]
        cands += [re.sub(r'f', 's', c, count=1) for c in cands]
        best = max(cands, key=lambda c: VS.get(norm(c), 0))
        out.append(best if VS.get(norm(best), 0) else w)
    return out


def ocr_items_of(X, p, E_all, VS, vnorm):
    """the changes at a 'both' place, from the OCR words: [{'ts', 'ins', 'other'}]; none where an OCR word that no Latin text
    has is near a 1744 word of the place (an error both OCRs share) and nothing else is left, or where the words 1742 has more
    are a 1744 word next to the place (read twice)"""
    t1, t2 = p['t']
    words = ocr_reading(p, VS, vnorm)
    E = [E_all[t] for t in range(t1, t2)]
    keep = []; noise = False
    for w in words:
        f = sp(w)
        if w != '&' and not VS.get(vnorm(w)) and (any(lev(f, e) <= max(1, len(e) // 4) for e in E) or len(f) <= 4):
            noise = True; continue
        keep.append(w)
    if noise and not keep: return []
    if t1 == t2:
        nb = [E_all[t] for t in (t1 - 1, t1) if 0 <= t < len(E_all)]
        j = sp(''.join(keep))
        if not keep or any(lev(j, e) <= max(1, len(e) // 4) for e in nb): return []
    out = []
    for i1, i2, j1, j2 in ops_of(E, [sp(w) for w in keep]):
        ts = list(range(t1 + i1, t1 + i2))
        out.append({'ts': ts, 'ins': None if ts else t1 + i1, 'other': ' '.join(keep[j1:j2]), 'src': 'OCR', 'key': 'both', 'prio': 0})
    return out


HEADING = {'caput', 'cap', 'pars', 'prima', 'secunda', 'tertia', 'de', 'finis'}


def added_gap(C, p, VS, vnorm):
    """an addition the collation found: the OCR words of 1742 between the words matched before and after it. Words at an
    edge of the addition that the OCR has there (a word or two of 1742 that the OCR misread, often a capital or a word at a
    page end) are not part of the addition. Returns (first word, end word, the other Latin words of the gap)"""
    X, D, MD = C['X'], C['D'], C['MD']
    t1, t2 = p['t']
    def dword(t):
        js = [MD[i] for i in range(X.lstart[t], X.lend[t]) if MD[i] >= 0]
        return D.wof[js[0]] if js else None
    a = t1 - 1
    while a >= 0 and dword(a) is None: a -= 1
    b = t2
    while b < len(X.words) and dword(b) is None: b += 1
    ja = dword(a) if a >= 0 else -1; jb = dword(b) if b < len(X.words) else len(D.words)
    dm = set(D.wof[j] for j in MD if j >= 0)   # the 1742 words matched to 1744 words (a passage 1744 moved among them)
    raw = ' '.join(D.words[j][3] for j in range(ja + 1, jb) if j not in dm) if jb - ja < 400 else ''
    # where 1742 has a passage here that 1744 moved, the OCR's other words are that passage's, misread
    mv = set()
    for q in C['places']:
        if q['kind'] == 'moved':
            mv.update(D.wof[MD[i]] for i in range(X.lstart[q['t'][0]], X.lend[q['t'][1] - 1]) if MD[i] >= 0)
    moved_here = any(j in mv for j in range(ja + 1, jb))
    raw = re.sub(r'(?<=[^\W\d_])-\s+(?=[^\W\d_])', '', raw.replace('ſ', 's'))
    G = [w for w in re.findall(r'&|[^\W\d_]+', raw) if w == '&' or len(w) > 1 or w.lower() in SHORT]
    gs = [sp(w) for w in G]
    def near(e, g): return e == g or (len(e) > 3 and lev(e, g) <= max(1, len(e) // 4))
    # the first edge word may follow one stray token of the OCR; each next one, up to two
    lo, k = t1, 0
    while lo < t2 and k < len(gs):
        e = sp(X.words[lo][4])
        hit = next((q for q in range(k, min(k + (2 if lo == t1 else 3), len(gs))) if near(e, gs[q])), None)
        if hit is None: break
        lo += 1; k = hit + 1
    hi, k2 = t2, len(gs)
    while hi > lo and k2 > k:
        e = sp(X.words[hi - 1][4])
        hit = next((q for q in range(k2 - 1, max(k2 - (3 if hi == t2 else 4), k - 1), -1) if near(e, gs[q])), None)
        if hit is None: break
        hi -= 1; k2 = hit
    rest = [w for w in G[k:k2] if VS.get(vnorm(w)) and len(w) > 3 and vnorm(w) not in HEADING] if not moved_here else []
    return lo, hi, rest


def layer_mode():
    C = collate(); X, D, T = C['X'], C['D'], C['T']; P = C['places']
    FR = final_readings()
    VS, vnorm = vocab_s()
    E_all = [sp(w[4]) for w in X.words]
    pidx = {(p['t'][0], p['t'][1], p['kind']): p for p in P}
    order = {u['id']: n for n, u in enumerate(X.units)}
    cands = []   # [{'ts': [1744 words], 'ins': t or None, 'other': 1742 text, 'src', 'key', 'prio', 'note'}]
    log = collections.Counter(); notes = []
    claimed = []   # the reading words of the read items other than the 1742 passages 1744 lacks (for d.. items)
    interior = set()   # 1744 words a reading covers between its first and its last agreement with 1744

    def stretch_of(it):
        ps = [tuple(x) for x in it.get('places', [])]
        if not ps: return None
        t1 = min(p[0] for p in ps); t2 = max(p[1] for p in ps)
        b, w, a = stretch(X, t1, t2)
        return t1, t2, b + w + a

    def add_op(key, by, idx, R, s, o, prio):
        i1, i2, j1, j2 = o
        ts = [idx[i] for i in range(i1, i2)]
        other = rtext(s[R[j1][1]:R[j2 - 1][2]]) if j2 > j1 else ''
        ins = None if ts else (idx[i1] if i1 < len(idx) else idx[-1] + 1)
        cands.append({'ts': ts, 'ins': ins, 'other': other, 'src': by, 'key': key, 'prio': prio})

    keys = sorted((k for k in FR if FR[k][0].get('places')), key=lambda k: ('dosr'.index(k[0]), k))
    for key in keys:
        it, r = FR[key]
        if key[0] != 'd':
            claimed.extend(x[0] for x in rtoks(rclean(r['reads'] + ' ' + r.get('reads2', ''))))
    claimed_s = ' %s ' % ' '.join(claimed)
    for key in keys:
        it, r = FR[key]
        t1, t2, idx = stretch_of(it)
        nb = idx.index(t1) if t1 in idx else len(stretch(X, t1, t2)[0])
        prio = 2 if (r['by'] == 'Claude Opus' or r['checked'] == 'right') else 1
        reads = r['reads'] or ''
        if it['where'] == 'order':
            Rt = rtoks(rclean(reads))
            ends = bool(Rt) and any(x[0] == E_all[idx[-1]] for x in Rt[-3:])
            if r.get('absent') or not ends:
                # The words around the place stand apart in 1742. `reads` (from `before` to the end of its 1742 sentence) is
                # compared with `before` and the words, `reads2` (from the start of the 1742 sentence of `after`) with the words and
                # `after`; the reading's words past the place (the rest of a 1742 sentence) are not compared. A word of the place
                # that neither reading has is added in 1744.
                nbf = idx.index(t1) if t1 in idx else 0
                nw = t2 - t1; got = set()
                halves = [] if r.get('absent') else [(reads, idx[:nbf + nw], 'tail'), (r.get('reads2', ''), idx[nbf:], 'head')]
                for rd, sub, cut_side in halves:
                    s_ = rclean(rd); R = rtoks(s_)
                    if not R or not sub: continue
                    E = [E_all[t] for t in sub]
                    got |= {sub[i] for i, j in matched_pairs(E, [x[0] for x in R])}
                    for o in ops_of(E, [x[0] for x in R]):
                        i1, i2, j1, j2 = o
                        lead = i1 == 0 and j1 == 0; trail = i2 == len(E) and j2 == len(R)
                        if (cut_side == 'tail' and trail) or (cut_side == 'head' and lead):
                            # the part of the 1742 sentence that reaches the place: its words like those of the place are theirs
                            ew = list(range(i1, i2)); rw = list(range(j1, j2))
                            sm = [(i, j) for i in ew for j in rw if difflib.SequenceMatcher(None, E[i], R[j][0]).ratio() >= 0.6]
                            used_j = set()
                            for i, j in sm:
                                if j in used_j or sub[i] in got or not (t1 <= sub[i] < t2): continue
                                used_j.add(j); got.add(sub[i])
                                add_op(key, r['by'], sub, R, s_, (i, i + 1, j, j + 1), prio + 1)
                            continue
                        if lead or trail: continue
                        add_op(key, r['by'], sub, R, s_, o, prio + 1)
                        got |= {sub[i] for i in range(i1, i2)}
                interior.update(got)
                ts = [t for t in range(t1, t2) if t not in got]
                if ts: cands.append({'ts': ts, 'ins': None, 'other': '', 'src': r['by'], 'key': key, 'prio': 3})
                log['order: words not in 1742'] += bool(ts)
                continue
        if not reads.strip(): log['no reading'] += 1; continue
        s_ = rclean(reads); R = rtoks(s_); E = [E_all[t] for t in idx]
        if not R: log['no reading'] += 1; continue
        pairs = split_pairs(E, [x[0] for x in R], nb) if key[0] == 'd' else None
        ops = ops_of(E, [x[0] for x in R], pairs)
        eqi = [i for i, j in (pairs if pairs is not None else matched_pairs(E, [x[0] for x in R]))]
        if eqi: interior.update(idx[i] for i in range(min(eqi), max(eqi) + 1))
        for o in ops:
            i1, i2, j1, j2 = o
            lead = i1 == 0 and j1 == 0; trail = i2 == len(E) and j2 == len(R)
            # a replace at an edge is a difference where its first (last) words are alike; else the reader began (stopped) elsewhere
            if lead and i2 > i1 and j2 > j1 and E[i1][:4] == R[j1][0][:4]: lead = False
            if trail and i2 > i1 and j2 > j1 and E[i2 - 1][:4] == R[j2 - 1][0][:4]: trail = False
            edge = lead or trail
            if key[0] == 'd' and i1 <= nb <= i2 and j2 - j1 >= 3:
                # the 1742 passage that 1744 lacks: the reading's words at the place, cut where they run into the words of another
                # reading (a passage 1744 moved); the 1744 words of the difference, where not at an edge of the reading
                words = [x[0] for x in R[j1:j2]]; cut = len(words)
                for k in range(len(words) - 4):
                    if ' %s %s %s %s %s ' % tuple(words[k:k + 5]) in claimed_s: cut = k; break
                if cut < len(words):
                    notes.append('%s: 1742 words from "%s" on are in another reading' % (key, ' '.join(words[cut:cut + 4])))
                    if cut <= 2: cut = 0
                if cut:
                    add_op(key, r['by'], idx, R, s_, (nb, nb, j1, j1 + cut), prio + 1)
                    claimed_s += ' '.join(words[:cut]) + ' '
                if i2 > i1 and not edge: add_op(key, r['by'], idx, R, s_, (i1, i2, j2, j2), prio)
                continue
            ta = idx[i1] if i1 < len(idx) else idx[-1] + 1; tb = idx[i2 - 1] + 1 if i2 > i1 else ta
            at_place = (i2 > i1 and ta < max(t2, t1 + 1) and tb > t1) or (i2 == i1 and t1 <= ta <= t2)
            if edge and not at_place: continue    # the reader started later or stopped earlier, or copied beyond the stretch
            if edge and i2 == i1 and not t1 == t2: continue
            add_op(key, r['by'], idx, R, s_, o, prio + (1 if at_place else 0))
    # 2. the title page
    it, r = FR['tp']
    tp = re.sub(r'\s*/\s*', ' / ', r['reads']).strip()
    # 3. the places no reader saw
    covered = set(interior)
    for key, (it, r) in FR.items():
        for p in it.get('places', []): covered.update(range(p[0], p[1]))
    ocr_items = {}
    for p in P:
        t1, t2 = p['t']
        if p['kind'] == 'both':
            its = ocr_items_of(X, p, E_all, VS, vnorm)
            ocr_items[(t1, t2)] = its
            if not any(t in covered for t in range(t1, max(t2, t1 + 1))) and not (t1 == t2 and t1 in covered and t1 - 1 in covered):
                cands.extend(its); log['both'] += 1
        elif p['kind'] == 'added':
            lo, hi, rest = added_gap(C, p, VS, vnorm)
            if (lo, hi) != (t1, t2): log['added: edge words the OCR has'] += (lo - t1) + (t2 - hi)
            ts = [t for t in range(lo, hi) if t not in covered]
            if ts:
                cands.append({'ts': ts, 'ins': None, 'other': '', 'src': 'collation', 'key': 'added', 'prio': 0,
                              'gap': rest if len(rest) >= 2 else []})
                log['added'] += 1
    return C, FR, cands, ocr_items, tp, log, notes


def resolve(X, cands):
    """one candidate per change: where candidates overlap (1744 words in common, or the same place of words 1742 has more), the
    one of most weight stands (Claude Opus before Claude Sonnet before the OCR, a change at the reader's place before one in
    its context); an addition (no 1742 words) that loses keeps its words the winner does not cover"""
    def span(c): return set(c['ts'])
    rank = lambda c: (c['prio'], {'Claude Opus': 3, 'Claude Sonnet': 2, 'OCR': 1, 'collation': 0}[c['src']], len(c['ts']) + len(c['other']))
    out = []
    for c in sorted(cands, key=rank, reverse=True):
        ws = span(c)
        clash = False
        for o in out:
            if ws & span(o): clash = True; break
            if not ws and not o['ts'] and o['ins'] == c['ins']: clash = True; break
            if not ws and o['ts'] and o['ts'][0] < c['ins'] <= o['ts'][-1]: clash = True; break
            if ws and not o['ts'] and c['ts'][0] < o['ins'] <= c['ts'][-1]: clash = True; break
        if not clash: out.append(c); continue
        if c['other']: continue
        rest = sorted(ws - set().union(*[span(o) for o in out]))
        if rest:
            runs = []
            for t in rest:
                if runs and runs[-1][-1] == t - 1: runs[-1].append(t)
                else: runs.append([t])
            for rn in runs: out.append(dict(c, ts=rn))
    return out


def chance_merge(C, items):
    """additions next to each other are one; additions a few words apart are one where the OCR matched the words between them
    on another page than the words around (a chance match): the items, and [(t1, t2)] of the additions merged by chance"""
    X = C['X']; MD = C['MD']; D = C['D']
    def leaf(t):
        js = [MD[i] for i in range(X.lstart[t], X.lend[t]) if MD[i] >= 0]
        return D.words[D.wof[js[0]]][0] if js else None
    merged = []
    while True:
        adds = sorted([c for c in items if c['ts'] and not c['other']], key=lambda c: c['ts'][0])
        done = True
        for a, b in zip(adds, adds[1:]):
            g1, g2 = a['ts'][-1] + 1, b['ts'][0]
            if not 0 <= g2 - g1 <= CHANCE_GAP or X.words[a['ts'][-1]][:2] != X.words[b['ts'][0]][:2]: continue
            if g2 > g1:
                if any(c is not a and c is not b and (set(c['ts']) & set(range(g1, g2)) or (c['ins'] is not None and g1 < c['ins'] < g2)) for c in items):
                    continue
                gl = {leaf(t) for t in range(g1, g2)} - {None}
                ctx = {leaf(t) for t in (a['ts'][0] - 1, b['ts'][-1] + 1) if 0 <= t < len(X.words)} - {None}
                if not (gl and ctx and all(min(abs(l - c) for c in ctx) >= 2 for l in gl)): continue
                merged.append((a['ts'][0], b['ts'][-1] + 1))
            a['ts'] = list(range(a['ts'][0], b['ts'][-1] + 1)); a['prio'] = max(a['prio'], b['prio'])
            items = [c for c in items if c is not b]; done = False; break
        if done: break
    return items, merged


def order_merge(X, items):
    """the OCR's changes fewer than MERGE_GAP+1 words apart, each of SMALL words or fewer, are one (a change of word order): the
    1742 words of the first, the words between (as 1744 has them), those of the second"""
    def bounds(c): return (c['ts'][0], c['ts'][-1] + 1) if c['ts'] else (c['ins'], c['ins'])
    ocr = sorted([c for c in items if c['src'] == 'OCR'], key=bounds)
    rest = [c for c in items if c['src'] != 'OCR']
    out = []
    for c in ocr:
        if out:
            a = out[-1]; a1, a2 = bounds(a); c1, c2 = bounds(c)
            if 0 <= c1 - a2 <= MERGE_GAP and len(a['ts']) <= SMALL and len(c['ts']) <= SMALL and a1 < len(X.words) and c2 <= len(X.words) \
                    and len({X.words[min(t, len(X.words) - 1)][:2] for t in range(a1, max(c2, c1 + 1))}) == 1:
                gap = ' '.join(X.words[t][4] for t in range(a2, c1))
                other = ' '.join(x for x in (a['other'], gap, c['other']) if x)
                ts = list(range(a1, c2))
                out[-1] = dict(a, ts=ts, ins=None if ts else a1, other=other); continue
        out.append(c)
    return rest + out


def move_merge(X, items):
    """a word that one source has 1744 add and another has 1744 drop, MOVE_GAP words or fewer apart in one part, with no other
    change between: one change of word order (the words between as 1744 has them); where the two are at one place, none"""
    E_all = [sp(w[4]) for w in X.words]
    def letters(s): return ''.join(sp(w) for w in RTOK.findall(s))
    def part(t): return X.words[min(t, len(X.words) - 1)][:2]
    def between(c, a, b):
        return any((set(c['ts']) & set(range(a, b))) or (not c['ts'] and a < c['ins'] < b) for c in [c])
    while True:
        done = True
        drops = [c for c in items if not c['ts'] and c['other']]
        adds = [c for c in items if c['ts'] and not c['other']]
        for d in drops:
            for a in adds:
                if letters(d['other']) != ''.join(E_all[t] for t in a['ts']) or part(a['ts'][0]) != part(d['ins']): continue
                if d['ins'] <= a['ts'][0]: lo, hi, gap = d['ins'], a['ts'][-1] + 1, a['ts'][0] - d['ins']
                else: lo, hi, gap = a['ts'][0], d['ins'], d['ins'] - a['ts'][-1] - 1
                if gap > MOVE_GAP or part(hi - 1) != part(lo): continue
                if any(between(c, lo, hi) for c in items if c is not d and c is not a): continue
                items = [c for c in items if c is not d and c is not a]
                if gap:
                    u, pt = part(lo)
                    mid = X.text(u, pt)[X.words[lo + (len(a['ts']) if d['ins'] > a['ts'][0] else 0)][2]:X.words[hi - 1 - (len(a['ts']) if d['ins'] <= a['ts'][0] else 0)][3]]
                    other = d['other'] + ' ' + mid if d['ins'] <= a['ts'][0] else mid + ' ' + d['other']
                    items.append(dict(a, ts=list(range(lo, hi)), ins=None, other=other, src=max(a['src'], d['src'], key=lambda x: x != 'OCR')))
                done = False; break
            if not done: break
        if done: return items


def dupes(L):
    """items whose 1742 words share four words in a row with another item's in the same or the next unit: printed for review"""
    out = []
    def grams(s):
        w = [sp(x) for x in RTOK.findall(s)]
        return {tuple(w[k:k + 4]) for k in range(len(w) - 3)}
    G = [(i, grams(i.get('otherPassage') or '')) for i in L]
    for k, (i, g) in enumerate(G):
        for j, h in G[k + 1:k + 12]:
            if g & h: out.append((i['unit'], i['_key'], j['_key'], (i['otherPassage'] or '')[:60], (j['otherPassage'] or '')[:60]))
    return out


def text_part(X, uid, part):
    return X.text(uid, part)


def build_items(C, cands, tp):
    """the layer's items from the candidates"""
    X = C['X']
    items = []
    def page(t):
        lf = leaf_of(C, min(max(t, 0), len(X.words) - 1))
        return lf
    for c in cands:
        ts, other = c['ts'], c['other']
        if ts:
            runs = []
            for t in ts:
                if runs and runs[-1][-1] == t - 1 and X.words[t][:2] == X.words[runs[-1][-1]][:2]: runs[-1].append(t)
                else: runs.append([t])
            gi = 0
            if other and len(runs) > 1:
                o = sp(other)
                gi = max(range(len(runs)), key=lambda k: difflib.SequenceMatcher(None, ''.join(sp(X.words[t][4]) for t in runs[k]), o).ratio())
            for k, rn in enumerate(runs):
                uid, part = X.words[rn[0]][:2]; text = X.text(uid, part)
                a, b = X.words[rn[0]][2], X.words[rn[-1]][3]
                it = {'unit': uid, 'part': part, 'a': a, 'b': b, 'other': other if k == gi else '', 'leaf': page(rn[0]), 'src': c['src'], 'key': c['key'], 'n': len(rn),
                      'gap': c.get('gap') if k == 0 else None}
                # the whole unit (its first to its last word)
                ws = [t for t, w in enumerate(X.words) if w[:2] == (uid, part)]
                it['whole'] = rn[0] == ws[0] and rn[-1] == ws[-1] and part == 't'
                items.append(it)
        else:
            t = c['ins']
            if t < len(X.words) and (t == 0 or X.words[t - 1][:2] == X.words[t][:2]):
                uid, part = X.words[t][:2]; pos = X.words[t][2]; txt = other + ' '
            else:
                uid, part = X.words[t - 1][:2]; text = X.text(uid, part); pos = X.words[t - 1][3]
                while pos < len(text) and text[pos] in '.,;:?!)]': pos += 1
                txt = ' ' + other
            items.append({'unit': uid, 'part': part, 'a': pos, 'b': pos, 'other': other, 'txt': txt, 'leaf': page(t - 1 if t > 0 else 0),
                          'src': c['src'], 'key': c['key'], 'n': 0})
    out = []
    for it in items:
        text = X.text(it['unit'], it['part']); lf = it['leaf']
        where = '1742, p. %d' % (lf - LEAF0) if lf else '1742'
        o = {'id': '', 'unit': it['unit'], 'placed': True}
        short_other = it['other'] if len(it['other']) <= 160 else it['other'][:150].rsplit(' ', 1)[0] + ' …'
        if it['b'] > it['a'] and it['other']:
            o.update({'type': 'changed in 1744', 'content': '1742: %s (%s).' % (short_other, where), 'passage': text[it['a']:it['b']],
                      'at': [[it['part'], it['a'], it['b']]], 'otherPassage': it['other'], 'otherReadings': [[it['part'], it['a'], it['other'] + ' ']]})
        elif it['b'] > it['a']:
            nw = len(WORD.findall(text[it['a']:it['b']]))
            o.update({'type': '¶ added in 1744' if it['whole'] else 'added in 1744',
                      'content': ('The whole ¶ is not in 1742 (%d words).' if it['whole'] else 'Not in 1742 (%d word%s; %s).') %
                                 ((nw,) if it['whole'] else (nw, '' if nw == 1 else 's', where)),
                      'passage': text[it['a']:it['b']], 'at': [[it['part'], it['a'], it['b']]], 'otherPassage': ''})
        else:
            o.update({'type': 'dropped in 1744', 'content': '1742 has here: %s (%s).' % (short_other, where), 'passage': '',
                      'otherPassage': it['other'], 'otherReadings': [[it['part'], it['a'], it['txt']]]})
        if it.get('gap'): o['content'] += ' The OCR of 1742 has a few other words here; they were not read on the page.'
        if it['key'] in NOTES: o['content'] += NOTES[it['key']]
        if o['type'] == '¶ added in 1744' and it['unit'] in NOTES: o['content'] += NOTES[it['unit']]
        o['otherPages'] = where
        if lf: o['otherLink'] = LINK % lf
        o['_order'] = (it['unit'], it['part'], it['a'], it['b']); o['_src'] = it['src']; o['_key'] = it['key']
        out.append(o)
    return out


MOVED_FIRST_LEAF = {
    'II.3.0': 30,   # o07 (Claude Sonnet, checked by Claude Opus): 'Celebris, tamen, est quaestio' stands on 1742 p. 27
}


def moved_items(C):
    """a card for each passage 1744 moved: where 1742 has it, after which 1744 words"""
    X, D, MD = C['X'], C['D'], C['MD']
    inv = {}
    for i, j in enumerate(MD):
        if j >= 0: inv[j] = i
    out = []
    for p in C['places']:
        if p['kind'] != 'moved': continue
        t1, t2 = p['t']
        mv = set(range(X.lstart[t1], X.lend[t2 - 1]))
        js = [MD[i] for i in mv if MD[i] >= 0]
        j0 = min(js); j = j0 - 1
        # the 1742 word before the passage that 1744 has elsewhere (a word next to the passage in 1744 stands with it in 1742)
        while j >= 0 and (j not in inv or t1 - 3 <= X.wof[inv[j]] < t2 + 3): j -= 1
        tp = X.wof[inv[j]] if j >= 0 else None
        lo, hi = p['leaves']
        lo = MOVED_FIRST_LEAF.get(p['unit'], lo)
        prev = ctx(X, tp + 1, 7, -1) if tp is not None else ''
        u2 = X.words[t2 - 1][0]
        out.append({'id': '', 'unit': p['unit'], 'placed': True, 'type': 'moved in 1744',
                    'content': '1744 moved this passage (%s to %s). In 1742 it stands on pp. %d–%d, after the words “%s” (here %s).' %
                               (p['unit'], u2, lo - LEAF0, hi - LEAF0, prev, X.words[tp][0] if tp is not None else '?'),
                    'passage': short(X, t1, t2, 8), 'otherPassage': '', 'otherPages': '1742, pp. %d–%d' % (lo - LEAF0, hi - LEAF0),
                    'otherLink': LINK % lo, '_order': (p['unit'], 't', -1, -1), '_src': 'collation', '_key': 'moved'})
    return out


RECAST = [
    # (unit, first and last 1744 words, reading, first and last 1742 words): a passage 1744 recast that two readings share; the
    # layer gives it as one change, the 1742 words from the reading named
    ('III.3.3', 'Sensationes', 'primo perspexerat', 'r208', 'Ab omni aevo', 'notissimis'),
]
NOTES = {
    # more words for an item's card: by the reading's key, or by unit for an addition of a whole ¶
    'd09': ' 1744 has these two paragraphs in other words as III.4.12 and III.4.14.',
    'III.4.12': ' 1742 has it in other words on p. 87, at the end of III.5.7 (see the card there).',
    'III.4.14': ' 1742 has it in other words on p. 87, at the end of III.5.7 (see the card there).',
}


def recast(C, FR, items):
    X = C['X']; out = items
    for uid, w1, w2, key, r1, r2 in RECAST:
        ts = [t for t, w in enumerate(X.words) if w[0] == uid]
        a = next(t for t in ts if X.words[t][4] == w1)
        w2 = w2.split()   # the last word of the passage, and the words after it
        b = next(t for t in ts if t > a and [X.words[t + k][4] for k in range(len(w2))] == w2)
        rd = rclean(FR[key][1]['reads'])
        other = rtext(rd[rd.index(r1):rd.index(r2) + len(r2)])
        span = set(range(a, b + 1))
        out = [c for c in out if not (set(c['ts']) & span) and not (not c['ts'] and a < c['ins'] <= b)]
        out.append({'ts': sorted(span), 'ins': None, 'other': other, 'src': FR[key][1]['by'], 'key': key, 'prio': 9})
    return out


def ocr_moves(C, ocr):
    """the other half of a change of word order that the OCR's changes show as an addition or a drop of a few words: the same
    words a few words off, in 1742 (or 1744), that the collation left unmatched. Returned as drops (or additions), for
    move_merge to join"""
    X, D, MD = C['X'], C['D'], C['MD']
    E_all = [sp(w[4]) for w in X.words]
    dmatch = collections.Counter(D.wof[j] for j in MD if j >= 0)
    inv = {}
    for i, j in enumerate(MD):
        if j >= 0 and D.wof[j] not in inv: inv[D.wof[j]] = X.wof[i]
    xm = [any(MD[i] >= 0 for i in range(X.lstart[t], X.lend[t])) for t in range(len(X.words))]
    used = {t for c in ocr for t in c['ts']}
    drops = collections.defaultdict(str)
    for c in ocr:
        if not c['ts']: drops[c['ins']] += ''.join(sp(w) for w in RTOK.findall(c['other']))
    def dword(t):   # the 1742 word matched to 1744 word t
        js = [MD[i] for i in range(X.lstart[t], X.lend[t]) if MD[i] >= 0]
        return D.wof[js[0]] if js else None
    out = []
    for c in ocr:
        if c['ts'] and not c['other'] and len(c['ts']) <= 3:
            L = ''.join(E_all[t] for t in c['ts'])
            t0 = c['ts'][0] - 1
            while t0 >= 0 and dword(t0) is None and c['ts'][0] - t0 < 6: t0 -= 1
            dj = dword(t0) if t0 >= 0 else None
            if dj is None: continue
            for j1 in range(dj - 6, dj + 9):
                for n in (1, 2, 3):
                    run = list(range(j1, j1 + n))
                    if run[0] < 0 or run[-1] >= len(D.words) or any(dmatch.get(j) for j in run): continue
                    if ''.join(sp(D.words[j][3]) for j in run) != L: continue
                    jn = run[-1] + 1
                    while jn < len(D.words) and jn not in inv: jn += 1
                    if jn >= len(D.words): continue
                    tn = inv[jn]
                    if c['ts'][0] <= tn <= c['ts'][-1] + 1 or X.words[tn][:2] != X.words[c['ts'][0]][:2]: continue
                    if any(L in drops.get(tn + d, '') for d in (-1, 0, 1)): break
                    txt = ' '.join(D.words[j][3].replace('ſ', 's') for j in run).strip(' ,;:.')
                    out.append({'ts': [], 'ins': tn, 'other': txt, 'src': 'OCR', 'key': 'both', 'prio': 0})
                    break
                else: continue
                break
        elif not c['ts'] and c['other'] and len(c['other'].split()) <= 3:
            L = ''.join(sp(w) for w in RTOK.findall(c['other']))
            for t1 in range(c['ins'] - 6, c['ins'] + 7):
                for n in (1, 2, 3):
                    run = list(range(t1, t1 + n))
                    if run[0] < 0 or run[-1] >= len(X.words) or any(xm[t] or t in used for t in run): continue
                    if ''.join(E_all[t] for t in run) != L or X.words[run[0]][:2] != X.words[min(c['ins'], len(X.words) - 1)][:2]: continue
                    if run[0] <= c['ins'] <= run[-1] + 1: continue
                    out.append({'ts': run, 'ins': None, 'other': '', 'src': 'OCR', 'key': 'both', 'prio': 0}); used.update(run)
                    break
                else: continue
                break
    return out


def implied(X, items, lo, hi):
    """the letters of 1742 over the 1744 words lo..hi-1 that the items give"""
    out = []; t = lo
    by_t = {c['ts'][0]: c for c in items if c['ts']}
    ins = collections.defaultdict(list)
    for c in items:
        if not c['ts']: ins[c['ins']].append(c)
    while t < hi:
        for c in ins.get(t, []): out.append(c['other'])
        if t in by_t: out.append(by_t[t]['other']); t = by_t[t]['ts'][-1] + 1; continue
        out.append(X.words[t][4]); t += 1
    for c in ins.get(hi, []): out.append(c['other'])
    return ''.join(sp(w) for w in RTOK.findall(' '.join(out)))


def measure(C, FR, ocr_items, cands):
    """the error of what the script takes without a reader on the page, from the readings of the Claude Opus sample (round 1)
    and the Claude Opus checks of a sample of the Claude Sonnet readings (round 2). For a place of the sample, the 1742 words
    that the reading gives between the nearest words it has as 1744 has them, before and after the place, are compared with
    those that the script gives there without it (the OCR's changes, the collation's addition, or no change); where a change of
    the script reaches past those words, the next ones are taken"""
    X = C['X']; VS, vnorm = vocab_s()
    I = json.load(open(os.path.join(RD, 'items.json'), encoding='utf-8'))
    allocr = [c for v in ocr_items.values() for c in v]
    allocr = move_merge(X, allocr + ocr_moves(C, allocr))
    def span(c): return (c['ts'][0], c['ts'][-1] + 1) if c['ts'] else (c['ins'], c['ins'])
    res = collections.defaultdict(list)
    for it in I['sample']:
        (t1, t2, kind), = it['places']
        r = FR[it['key']][1]
        b_, w_, a_ = stretch(X, t1, t2); idx = b_ + w_ + a_
        R = [x[0] for x in rtoks(rclean(r['reads'] + ' ' + r.get('reads2', '')))]
        E = [sp(X.words[t][4]) for t in idx]
        pairs = lcs_pairs(E, R)
        script = list(allocr)
        script += [c for c in cands if c['key'][0] in 'rodt' and c['src'] != 'OCR']
        lo_k = len(b_); hi_k = len(b_) + len(w_)
        bi = max([k for k, (i, j) in enumerate(pairs) if i < lo_k], default=None)
        ai = min([k for k, (i, j) in enumerate(pairs) if i >= hi_k], default=None)
        while True:
            lo = idx[pairs[bi][0]] if bi is not None else idx[0] - 1
            hi = idx[pairs[ai][0]] if ai is not None else idx[-1] + 1
            cross = [c for c in script if span(c)[0] <= hi and span(c)[1] > lo and (span(c)[0] <= lo or span(c)[1] > hi)]
            moved = False
            for c in cross:
                if span(c)[0] <= lo and bi is not None: bi = bi - 1 if bi > 0 else None; moved = True; break
                if span(c)[1] > hi and ai is not None: ai = ai + 1 if ai + 1 < len(pairs) else None; moved = True; break
            if not moved: break
        jb = pairs[bi][1] + 1 if bi is not None else 0
        ja = pairs[ai][1] if ai is not None else len(R)
        opus = ''.join(R[jb:ja])
        inside = [c for c in script if span(c)[0] > lo and span(c)[1] <= hi or (not c['ts'] and lo < c['ins'] <= hi)]
        mine = implied(X, inside, lo + 1, hi)
        if kind == 'added':
            # the words of the addition that 1742 has (Claude Opus), those of them the script now leaves out of it, and
            # whether 1742 has other words in place of part of it
            has = [idx[i] for i, j in pairs if lo_k <= i < hi_k] if not r.get('absent') else []
            lo_, hi_, _ = added_gap(C, {'t': [t1, t2]}, VS, vnorm)
            kept = [t for t in has if lo_ <= t < hi_]
            pb = max([q for q in pairs if q[0] < lo_k], default=(-1, -1)); pa = min([q for q in pairs if q[0] >= hi_k], default=(len(E), len(R)))
            inner = [q for q in pairs if lo_k <= q[0] < hi_k]
            js = set(j for i, j in inner)
            other = [R[j] for j in range(pb[1] + 1, pa[1]) if j not in js] if not r.get('absent') else []
            res['added'].append((it['key'], not has and not other, len(has), len(kept), len(other), t2 - t1))
            continue
        ok = opus == mine
        res[kind if kind == 'both' else 'no change'].append((it['key'], ok, opus, mine))
    sonnet = collections.defaultdict(collections.Counter)
    W = json.load(open(os.path.join(RD, 'why2.json'), encoding='utf-8'))
    R1 = load_readings()
    for key, why in W.items():
        if key not in FR or not FR[key][1]['checked']: continue
        v = FR[key][1]['checked']
        if v == 'corrected':
            x = [w[0] for w in rtoks(rclean(R1.get(key, {}).get('reads', '') + ' ' + R1.get(key, {}).get('reads2', '')))]
            y = [w[0] for w in rtoks(rclean(FR[key][1]['reads'] + ' ' + FR[key][1].get('reads2', '')))]
            v = 'corrected (line ends or stops only)' if x == y else 'corrected (words)'
        sonnet[why[0]][v] += 1
    return res, sonnet


def layer_items():
    C, FR, cands, ocr_items, tp, log, notes = layer_mode()
    X = C['X']
    extra = ocr_moves(C, [c for c in cands if c['src'] == 'OCR'])
    print('OCR word-order halves found:', len(extra))
    items = resolve(X, cands + extra)
    items = recast(C, FR, items)
    items, merged = chance_merge(C, items)
    items = order_merge(X, items)
    items = move_merge(X, items)
    L = build_items(C, items, tp)
    L += moved_items(C)
    # the title page and the Capitum argumenta
    tit = X.U['Tit']['text']
    L.append({'id': '', 'unit': 'Tit', 'placed': True, 'type': 'changed in 1744', 'content': 'The title page of 1742: %s' % tp,
              'passage': tit, 'at': [['t', 0, len(tit)]], 'otherPassage': tp, 'otherReadings': [['t', 0, tp + ' ']],
              'otherPages': '1742, title page', 'otherLink': LINK % 2, '_order': ('Tit', 't', 0, 0), '_src': 'Claude Sonnet', '_key': 'tp'})
    arg = X.U['Arg']['text']
    L.append({'id': '', 'unit': 'Arg', 'placed': True, 'type': '¶ added in 1744', 'content': '1742 has no Capitum argumenta.',
              'passage': arg, 'at': [['t', 0, len(arg)]], 'otherPassage': '', 'otherPages': '1742',
              '_order': ('Arg', 't', 0, 0), '_src': 'collation', '_key': 'arg'})
    order = {u['id']: n for n, u in enumerate(X.units)}
    L.sort(key=lambda i: (order[i['_order'][0]], i['_order'][1], i['_order'][2], i['_order'][3]))
    sp_ = collections.defaultdict(list)
    for i in L:
        for p, a, b in i.get('at', []): sp_[(i['unit'], p)].append((a, b))
    over = [(k, x, y) for k, v in sp_.items() for x, y in zip(sorted(v), sorted(v)[1:]) if y[0] < x[1]]
    assert not over, over[:10]
    for n, it in enumerate(L, 1): it['id'] = 'c42.%04d' % n
    return C, FR, L, ocr_items, log, notes, merged


BRACKETS_UNMARKED = {
    # the bracketed passages of the English layer that have no item here, and why
    6: 'an addition of 1749 (an editors\' note)', 29: 'an addition of 1749 (an editors\' note)',
    21: 'a side note', 33: 'a side note', 38: 'a side note',
}
NEXT_TO_DROPPED = {
    # places of the sample that the script took as unchanged where the reading of Claude Opus runs on into a 1742 passage
    # that 1744 dropped and another reader gave: the place itself is right
    's57': 'the sentence after it is the dropped place d02',
    's59': 'the two paragraphs after it are the dropped place d09',
}


def bracket_check(C, L):
    """per bracketed passage of the English layer: the share of the Latin of its first and last sentences that the layer
    marks (added or changed)"""
    X = C['X']; cov = collections.defaultdict(set)
    for i in L:
        for p_, a, b in i.get('at', []):
            if p_ == 't': cov[i['unit']].update(range(a, b))
    out = []
    for br in brackets():
        sh = []
        for sp_ in (br['first'], br['last']):
            if not sp_ or sp_[1] is None: sh.append(None); continue
            uid, a, b = sp_; t = X.text(uid, 't')
            letters = [q for q in range(a, b) if t[q].isalpha()]
            sh.append(round(sum(1 for q in letters if q in cov[uid]) / max(1, len(letters)), 2))
        out.append(dict(br, share=sh))
    return out


def layer_write(dry=False):
    C, FR, L, ocr_items, log, notes, merged = layer_items()
    print(log); print('\n'.join(notes)); print('chance merges', merged)
    print('items', len(L), collections.Counter(i['type'] for i in L), collections.Counter(i['_src'] for i in L))
    for d in dupes(L): print('shared 1742 words:', d)
    if dry:
        return C, FR, L, ocr_items
    X = C['X']
    C2, FR2, cands, ocr_items2, tp, log2, notes2 = layer_mode()
    res, sonnet = measure(C2, FR2, ocr_items2, cands)
    for k, v in res.items(): print('measure', k, sum(bool(x[1]) for x in v), 'of', len(v), [x[0] for x in v if not x[1]])
    ad = res['added']; ad_words = sum(x[5] for x in ad); ad_has = sum(x[2] for x in ad); ad_kept = sum(x[3] for x in ad)
    print('additions: words %d, 1742 has %d, of these still in the layer %d; places with 1742 words %d, with other 1742 words only %d' %
          (ad_words, ad_has, ad_kept, sum(1 for x in ad if x[2]), sum(1 for x in ad if x[4] and not x[2])))
    for k, v in sonnet.items(): print('round 2', k, dict(v))
    chk = collections.Counter(r['checked'] for it, r in FR2.values() if r['checked'])
    bars = sum(v['corrected (line ends or stops only)'] for v in sonnet.values())
    I = json.load(open(os.path.join(RD, 'items.json'), encoding='utf-8'))
    nc = res['no change']; nc_ok = sum(1 for x in nc if x[1] or x[0] in NEXT_TO_DROPPED)
    br = bracket_check(C, L)
    marked = [k for k, b in enumerate(br, 1) if any(x and x >= 0.3 for x in b['share'])]
    assert set(range(1, len(br) + 1)) - set(marked) == set(BRACKETS_UNMARKED), set(range(1, len(br) + 1)) - set(marked)
    assert br[22]['share'][1] == 0.0   # bracket 23: both OCRs have its last sentence
    print('brackets', len(br), 'marked', len(marked), 'not marked', [(k, b['share'], b['start'][:40]) for k, b in enumerate(br, 1) if k not in marked])
    n = collections.Counter(i['type'] for i in L)
    readers = collections.Counter(i['_src'] for i in L)
    desc = (
        'The changes of the second edition (Glasgow 1744, this text) against the first (Glasgow 1742, archive.org %s). '
        'Green: the words 1744 added or changed. Struck through: the words of 1742 that 1744 changed or dropped. '
        'Found by a collation of two OCRs of the 1742 scan (its djvu text and a Tesseract reading) with this text, as letters only, '
        'unit by unit (tools/transcription/met_1742.py). Where both OCRs agree on a difference, the layer takes their words. '
        'Where they disagree, where a difference is long, and where words stand in another order, Claude Sonnet read the 1742 page '
        'images (%d places). Claude Opus checked %d of these readings on new crops or whole pages: it found the words right in %d, '
        'corrected %d (%d of them in line ends or stops only) and found %d passages absent; %d is unsure. Where Claude Opus '
        'corrected a reading, its reading is taken. Claude Opus also read a sample of %d places that the script settled alone. '
        'The measured error of what the layer takes without a reader: the words of both OCRs, %d of %d places right (19 of 20 '
        'before a rule for a word both OCRs misread); the additions the collation found, %d of %d right as found, %d with 1 to 6 '
        'words that 1742 has (%d of %d words), mostly at an edge (a capital, or a line at a page end that the OCR lost), and %d with '
        'other 1742 words in place of a part; the places the script took as unchanged, %d of %d right (one word more in 1742, one '
        'word longer, and a chance match inside an addition); the readings of Claude Sonnet that the OCR supports, %d of %d right '
        'and %d unsure: 1742 p. 38 (II.1.16) may print diccbantur for dicebantur, a faint letter, and the layer gives no change '
        'there. Where the OCR of 1742 has a few other words beside an addition that no reader saw, the card says so. '
        '1744 moved two passages, I.4.3 to I.4.7 (1742 pp. 23 to 25) and II.3.0 (1742 pp. 27 to 32): a card marks each. The 1742 '
        'paragraphs on God\'s justice and veracity (p. 87) are rewritten in 1744 as III.4.12 and III.4.14. The title page is given '
        'as 1742 prints it. 1742 has no Capitum argumenta. Silverthorne\'s square brackets in the English layer mark the 1744 '
        'additions in the English: of the %d bracketed passages of six words or more, %d have an item here; two are additions of '
        '1749 (brackets 6 and 29, editors\' notes) and three are side notes (not compared). Bracket 23 is marked only in part: '
        'both OCRs have its last sentence on 1742 p. 47. Not compared: capitals, accents, punctuation, italics, word division, spelling (i and j, u and v, ae and e, '
        'double letters, quum and cum), Greek, the side notes of 1742, headings, the errata of both prints. Misprints of either print stay as '
        'printed (1742 voluptatnm, stimumulare). Items: %s.' % (
            IA, len(I['items']), sum(chk.values()), chk['right'], chk['corrected'], bars, chk['absent'], chk['unsure'], len(I['sample']),
            sum(bool(x[1]) for x in res['both']), len(res['both']), sum(bool(x[1]) for x in ad), len(ad),
            sum(1 for x in ad if x[2]), ad_has, ad_words, sum(1 for x in ad if x[4] and not x[2]),
            nc_ok, len(nc), sonnet['sample']['right'], sum(sonnet['sample'].values()), sonnet['sample']['unsure'],
            len(br), len(marked), ', '.join('%d %s' % (v, k) for k, v in sorted(n.items(), key=lambda kv: -kv[1]))))
    items = [{k: v for k, v in i.items() if not k.startswith('_')} for i in L]
    lay = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'changes-1742', 'kind': 'variants',
           'base': 'Glasgow 1744, the second edition ("Editio altera auctior")',
           'other': 'Glasgow 1742, the first edition (archive.org %s)' % IA,
           'description': desc, 'items': items}
    with open(LAYER, 'w', encoding='utf-8') as f: json.dump(lay, f, ensure_ascii=False, indent=1); f.write('\n')
    man = json.load(open(os.path.join(ROOT, 'editions', ED, 'edition.json'), encoding='utf-8'))
    mc.mark_data(DATA, items, OLD_TITLE, man['viewer']['pageBreak'])
    print('wrote', LAYER, len(items), 'items; marks in', DATA)


if __name__ == '__main__':
    {'collate': collate_mode, 'read': read_mode, 'round2': round2_mode, 'layer': lambda: layer_write()}[sys.argv[1]]()
