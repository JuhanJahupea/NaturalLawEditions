# dlc_1775.py: the changes between De Lolme's first English edition (London 1775) and the text of delolme-constitution-1784
# (London 1784, the fourth edition), each dated by the editions between (London 1777 and London 1781): the variants layer
# "1775 edition" (layers/changes-1775.json).
# Usage: python3 -I tools/transcription/dlc_1775.py stats     the collation, its counts; nothing written
#        python3 -I tools/transcription/dlc_1775.py cands     the collation and round 1: crops, batch files, the jobs files
#        python3 -I tools/transcription/dlc_1775.py round2    after round 1: the checks by Claude Opus (crops, pages, jobs file)
#        python3 -I tools/transcription/dlc_1775.py writedry  the edits the readings give, for review; nothing written
#        python3 -I tools/transcription/dlc_1775.py write     after the readings: the layer and its marks in work/delolme/data.json
# Run `write` after dlc_data.py (data.json without marks) and before tools/convert_delolme.py (provenance/PLAN.md, build order).
#
# Prints (archive.org; their djvu OCR in work/delolme/ed/ia/):
#   1775  London: T. Spilsbury, sold by G. Kearsley, the first English edition: the ECCO film (F75) and the Google copy
#         constitutioneng07lolmgoog (G75), two OCRs of one print.
#   1777  London: G. Kearsley, "A new edition": the ECCO film (F77) and the California copy constitutionofe00lolmiala (A77).
#   1781  London, "The third edition": the ECCO film (F81).
#   1784  the three copies of the base (work/delolme/ia/), as controls: the New York and Bodleian copies and the ECCO film.
# Method. Each part of a unit (its text, then each note) is aligned word by word with the body of each print (mil_collate.py:
# long s and f one letter, accents dropped, running heads, catchwords and signatures left out). A part that neither 1775 OCR
# aligns with is not in 1775: an item "added". In a part both align with, the differences of the two OCRs are joined into
# places; at each place each OCR's words are read between the nearest words it shares with the text on either side.
#   - one OCR reads the text: an OCR fault of the other, not an item;
#   - both read the same other words, all words of the collection: 1775 reads so, confirmed by script, unless a 1784 copy reads
#     so too (then the base text or the OCR is at fault, and it is set aside);
#   - both read nothing where the text has words, and the words on either side follow each other in both OCRs: the words are
#     not in 1775 (an item "added"), confirmed by script;
#   - the rest, where mil_collate's rules do not set the difference aside as an OCR confusion, is read on crops of both copies
#     of 1775 by Claude Sonnet, and checked by Claude Opus.
# Words of 1775 that no part of the text takes (a passage that 1784 drops) are found as stretches of the 1775 OCR that no
# alignment covers, in both OCRs; Claude Sonnet transcribes them from the crops and Claude Opus checks.
# Dating. At each item each later print is read in its OCR between the same anchors: it reads as 1784, as 1775, or does not
# decide. A part is in a print where the print aligns with it. The two copies of 1777 decide together where they agree or one
# decides alone.
import collections, difflib, hashlib, json, os, pickle, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mil_collate as mc

ROOT = mc.ROOT
ED = 'delolme-constitution-1784'
EDD = os.path.join(ROOT, 'editions', ED)
W = os.path.join(ROOT, 'work', 'delolme')
R = os.path.join(W, 'ed')
IA = os.path.join(R, 'ia')
IA84 = os.path.join(W, 'ia')
RD = os.path.join(R, 'read')                                  # round 1: crops and batch files
JOBS = os.path.join(ROOT, 'work', 'open_problems', 'readers')  # the jobs files
TOOLS = os.path.join(ROOT, 'tools', 'transcription')
BIM = 'bim_eighteenth-century_'
PRINTS = {   # key: (archive.org item, djvu folder, year, copy)
    'F75': (BIM + 'constitution-de-langle_de-lolme-jean-louis_1775', IA, '1775', 'the ECCO film'),
    'G75': ('constitutioneng07lolmgoog', IA, '1775', 'the Google copy'),
    'F77': (BIM + 'the-constitution-of-engl_de-lolme-jean-louis_1777', IA, '1777', 'the ECCO film'),
    'A77': ('constitutionofe00lolmiala', IA, '1777', 'the California copy'),
    'F81': (BIM + 'the-constitution-of-engl_de-lolme-jean-louis_1781', IA, '1781', 'the ECCO film'),
    'N84': ('constitutioneng06lolmgoog', IA84, '1784', 'the New York copy'),
    'B84': ('constitutioneng05lolmgoog', IA84, '1784', 'the Bodleian copy'),
    'E84': (BIM + 'the-constitution-of-engl_de-lolme-jean-louis_1784', IA84, '1784', 'the ECCO film'),
}
FIRST = ('F75', 'G75')
MIDS = ('F77', 'A77', 'F81')
CONTROLS = ('N84', 'B84', 'E84')
SKIP = {'Tit', 'Cn'}   # the title page (an item from the readers) and the contents (not compared)
LONG = 6               # a place with more words than this on either side is a passage
LINK = 'https://archive.org/details/{item}/page/n{leaf}/mode/1up'
CACHE_V = 3            # bump when witnesses() or align_all() change


def witnesses(V, keys=None):
    out = {}
    for k, (item, d, year, copy) in PRINTS.items():
        if keys and k not in keys: continue
        out[k] = mc.Witness(os.path.join(d, item + '_djvu.xml'), item, os.path.join(R, 'img'), k, vocab=V)
    return out


def parts_of(u):
    return [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]


def part_text(u, p): return u['text'] if p == 't' else u['notes'][int(p[1:])]['text']


def span(T, al, a, b):
    """The stream indices (j1, j2) an alignment gives for text tokens a..b (b exclusive), between the nearest matched words on
    either side; None where it gives none."""
    if al is None: return None
    m = al[3]
    if a > 0 and (a - 1) not in m: return None
    if b < len(T) and b not in m: return None
    if a == 0 and b == len(T): return None
    if a == 0: j2 = m[b]; return (max(0, j2 - (b - a)), j2)
    if b == len(T): j1 = m[a - 1] + 1; return (j1, j1 + (b - a))
    return (m[a - 1] + 1, m[b])


def widen(T, al, a, b, steps=4):
    """a..b widened by up to `steps` words on either side until the alignment gives a span: (a, b, span or None)."""
    for _ in range(steps):
        sp = span(T, al, a, b)
        if sp is not None or al is None: return a, b, sp
        if a > 0 and (a - 1) not in al[3]: a -= 1
        if b < len(T) and b not in al[3]: b += 1
    return a, b, span(T, al, a, b)


def places(T, als):
    """The places where an OCR differs from the text: unions of the op ranges of the OCRs, widened (up to three words each side)
    until every aligned OCR has matched words on either side. [(a, b, {key: (j1, j2) or None})]."""
    rng = []
    for k, al in als.items():
        if al is None: continue
        for tag, i1, i2, j1, j2 in al[1]: rng.append([i1, i2])
    rng.sort()
    merged = []
    for a, b in rng:
        if merged and a <= merged[-1][1]: merged[-1][1] = max(merged[-1][1], b)
        else: merged.append([a, b])
    out = []
    for a, b in merged:
        for _ in range(4):
            sp = {k: span(T, al, a, b) for k, al in als.items()}
            if all(v is not None for k, v in sp.items() if als[k] is not None): break
            if any(v is None and als[k] is not None and a > 0 and (a - 1) not in als[k][3] for k, v in sp.items()): a = max(0, a - 1)
            if any(v is None and als[k] is not None and b < len(T) and b not in als[k][3] for k, v in sp.items()): b = min(len(T), b + 1)
        if out and a <= out[-1][1]:   # widened into the place before: one place
            pa, pb, _ = out.pop(); a = min(a, pa); b = max(b, pb)
            sp = {k: span(T, al, a, b) for k, al in als.items()}
        out.append((a, b, sp))
    return out


def align_all(Ws, units, keys):
    """For every part of every unit (SKIP aside) and every print in keys: the alignment of mil_collate, or None. Parts under six
    words are looked up as a whole in the stretch of the stream the unit's text takes: (1.0, [], set, {i: j}) where found."""
    A = {}
    for u in units:
        if u['id'].split('.')[0] in SKIP: continue
        for p, text in parts_of(u):
            T = [t[0] for t in mc.tokens(text)]
            for k in keys:
                A[(u['id'], p, k)] = mc.align(T, Ws[k]) if len(T) >= 6 else None
    for u in units:   # the short parts
        if u['id'].split('.')[0] in SKIP: continue
        for p, text in parts_of(u):
            T = [t[0] for t in mc.tokens(text)]
            if len(T) >= 6 or not T: continue
            for k in keys:
                al = A.get((u['id'], 't', k))
                if not al or not al[3]: continue
                lo, hi = min(al[3].values()) - 400, max(al[3].values()) + 400
                Wk = Ws[k].words; hits = [j for j in range(max(0, lo), min(len(Wk), hi) - len(T) + 1) if Wk[j:j + len(T)] == T]
                if hits:
                    c = (min(al[3].values()) + max(al[3].values())) / 2; j = min(hits, key=lambda j: abs(j - c))
                    A[(u['id'], p, k)] = (1.0, [], set(range(len(T))), {i: j + i for i in range(len(T))})
    return A


def setup():
    """The vocabulary, the witnesses and the alignments, kept in work/delolme/ed/cache.pkl while text.json is unchanged."""
    tx = os.path.join(EDD, 'text.json')
    key = hashlib.sha1(open(tx, 'rb').read() + str(CACHE_V).encode()).hexdigest()
    cf = os.path.join(R, 'cache.pkl')
    TX = json.load(open(tx, encoding='utf-8'))
    if os.path.exists(cf):
        C = pickle.load(open(cf, 'rb'))
        if C['key'] == key: return C['V'], C['Ws'], C['A'], TX['units']
    V = mc.vocabulary(); Ws = witnesses(V)
    A = align_all(Ws, TX['units'], list(PRINTS))
    pickle.dump({'key': key, 'V': V, 'Ws': Ws, 'A': A}, open(cf, 'wb'))
    return V, Ws, A, TX['units']


def windows(A, k):
    """(unit, part) -> (first, last) stream index of the matched words of its alignment with print k."""
    out = {}
    for (uid, p, kk), al in A.items():
        if kk != k or not al or not al[3]: continue
        out[(uid, p)] = (min(al[3].values()), max(al[3].values()))
    return out


def dense(A, k, run=4):
    """stream index -> the parts whose alignment with print k matches it inside a run of `run` or more stream words in a row."""
    out = collections.defaultdict(set)
    for (uid, p, kk), al in A.items():
        if kk != k or not al or not al[3]: continue
        js = sorted(set(al[3].values())); cur = [js[0]]
        for j in js[1:] + [None]:
            if j is not None and j == cur[-1] + 1: cur.append(j); continue
            if len(cur) >= run:
                for x in cur: out[x].add((uid, p))
            if j is not None: cur = [j]
    return out


class Owner:
    """Which stream words of print k a part's place may take: not those another part matches (runs of four words or more), nor
    those inside the window of a note nested in the part's window (a note of the print set in the middle of the text)."""
    def __init__(self, A, k):
        self.win = windows(A, k); self.cov = dense(A, k)
        self.nest = collections.defaultdict(list)
        notes = [(key, w) for key, w in self.win.items() if key[1] != 't']
        for key, me in self.win.items():
            for nk, w in notes:
                if nk != key and me[0] <= w[0] and w[1] <= me[1]: self.nest[key].append(w)

    def take(self, uid, p, j1, j2):
        """(the indices the part takes, the indices another part's words take)."""
        mine, other = [], []
        for j in range(j1, j2):
            if any(x != (uid, p) for x in self.cov.get(j, ())): other.append(j); continue
            if any(w[0] <= j <= w[1] for w in self.nest[(uid, p)]): continue
            mine.append(j)
        return mine, other


def blocks(a, b):
    """difflib opcodes of two token lists, without the equal ones."""
    return [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != 'equal']


def eqmap(a, b):
    """{index in b: index in a} for the equal tokens of two token lists."""
    m = {}
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == 'equal': m.update({j1 + x: i1 + x for x in range(j2 - j1)})
    return m


def junk(ws, V):
    """OCR debris: no word of the collection longer than one letter."""
    return not any(len(w) > 1 and V.get(w, 0) > 0 for w in ws)


def consensus(tt, rF, rG, V):
    """The reading of 1775 at a place from its two OCRs: (tokens, sure). Where they differ: the one that reads the text there is
    followed (the other's fault) where most of its words are the text's, and any word of it that is not the text's is not sure;
    debris of one OCR (no word of the collection) is dropped where the other has nothing; otherwise (None, False): they differ,
    and neither reads the text."""
    mF, mG = eqmap(tt, rF), eqmap(tt, rG)
    out = []; sure = True
    for tag, x1, x2, y1, y2 in difflib.SequenceMatcher(None, rF, rG, autojunk=False).get_opcodes():
        if tag == 'equal': out += rF[x1:x2]; continue
        fx, gy = rF[x1:x2], rG[y1:y2]
        tf = sum(x in mF for x in range(x1, x2)); tg = sum(y in mG for y in range(y1, y2))
        if fx and tf >= 0.7 * len(fx) and (not gy or tg < 0.7 * len(gy)):   # F reads the text: G's fault
            out += fx; sure = sure and tf == len(fx); continue
        if gy and tg >= 0.7 * len(gy) and (not fx or tf < 0.7 * len(fx)):
            out += gy; sure = sure and tg == len(gy); continue
        if not fx and junk(gy, V): continue
        if not gy and junk(fx, V): continue
        return None, False
    return out, sure


def opkeys(tt, r):
    return [(i1, i2, tuple(r[j1:j2]), j1, j2) for tag, i1, i2, j1, j2 in blocks(tt, r)]


def kind(tt, ws, V, part, i1, notewords, strict):
    """mil_collate.classify for one difference: i1 is the index of its first word in the part; the words of the notes nearby
    are compared only for three words or more (a single word is found in any note)."""
    return mc.classify(list(tt), list(ws), V, ' '.join(tt), ' '.join(ws), part, i1, notewords if len(ws) >= 3 else '', False, strict)


def clean(tt, r, keep, V, part, notewords, off):
    """An OCR reading with its faults set back to the text: each difference from the text that mil_collate's rules (strict: every
    word a word of the collection or a period spelling) take for an OCR confusion, unless the other OCR has the same one. off:
    the index in the part of the place's first word."""
    out = []; pos = 0
    for i1, i2, ws, j1, j2 in opkeys(tt, r):
        out += r[pos:j1]; pos = j2
        if (i1, i2, ws) in keep: out += list(ws); continue
        k = kind(tt[i1:i2], ws, V, part, off + i1, notewords, True)
        out += tt[i1:i2] if k != 'read' else list(ws)
    return out + r[pos:]


def agreed(tt, cs, V, part, notewords, off):
    """The reading both OCRs give, with each difference from the text that is a confusion of letters by rule set back to the
    text, for the two OCRs may make the same one: a long s lost or misread inside a word (a final s is round: singular and
    plural are compared), single letters other than a, i, o (note marks, debris), a figure, word division, an accent."""
    out = []; pos = 0
    for i1, i2, ws, j1, j2 in opkeys(tt, cs):
        out += cs[pos:j1]; pos = j2
        a, b = tt[i1:i2], list(ws)
        k = kind(a, b, V, part, off + i1, notewords, False)
        if k == 'long s' and len(a) == len(b) == 1 and a[0] == b[0] + 'f': k = 'read'   # singular and plural
        if k == 'letters' and not any(len(w) == 1 and w not in 'aio' for w in a + b): k = 'read'
        if k == 'initial' and all(len(w) > 2 for w in b): k = 'read'
        if k in ('ocr letters', 'no word'): k = 'read'   # both OCRs read the same word not in the collection: read on the page
        if all(w in ('º', 'ª') for w in a + b): k = 'figure'   # 2º: the OCR drops the small o
        out += b if k == 'read' else a
    return out + cs[pos:]


MARK = re.compile(r'^\W*\(\s*[a-z]\s*\)?\W*$|^\W*[a-z]\s*\)\W*$')


def mark(Wk, j):
    """Stream word j is a note mark of the print, "(a)": the edition does not show the marks."""
    t = Wk.toks[j]
    return bool(MARK.match(Wk.leaves[t[1]][2][t[2]][t[3]][0]))


def notewords_of(units, ui):
    near = units[max(0, ui - 2):ui + 3]
    return ' | '.join(' '.join(t[0] for t in mc.tokens(n['text'])) for x in near for n in x.get('notes', []))


def pairfix(x, y, V):
    """Two OCR readings of one place, each word that the other reads as a word of the collection where it reads none (and
    the two words are alike) set to that word: the faults of one OCR that the rules do not catch ("fmalleil" for "fmalleft")."""
    x, y = list(x), list(y)
    for tag, x1, x2, y1, y2 in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
        if tag != 'replace' or x2 - x1 != y2 - y1: continue
        for i in range(x2 - x1):
            a, b = x[x1 + i], y[y1 + i]
            if difflib.SequenceMatcher(None, a, b).ratio() < 0.6: continue
            if V.get(a, 0) > 0 and V.get(b, 0) == 0: y[y1 + i] = a
            elif V.get(b, 0) > 0 and V.get(a, 0) == 0: x[x1 + i] = b
    return x, y


def reading(Ws, OW, k, uid, p, sp):
    """The words of print k a place takes (its own, without the note marks): (words, words of other parts inside) or None."""
    if sp is None: return None
    jj, oo = OW[k].take(uid, p, sp[0], sp[1])
    return [Ws[k].words[j] for j in jj if not mark(Ws[k], j)], len(oo)


def collate(Ws, A, units, V):
    """The places where 1775 differs from the text, in the parts one or both 1775 OCRs align with; the parts neither does.
    Each place keeps the readings of the 1777 and 1781 prints (for the dating) and is classed: ocr (no change), agree (a change
    the script confirms), read (for the readers)."""
    OW = {k: Owner(A, k) for k in FIRST + MIDS}
    out = []; absent = []; cnt = collections.Counter()
    for ui, u in enumerate(units):
        if u['id'].split('.')[0] in SKIP: continue
        notewords = notewords_of(units, ui)
        for p, text in parts_of(u):
            T = [t[0] for t in mc.tokens(text)]
            als = {k: A.get((u['id'], p, k)) for k in FIRST}
            if all(als[k] is None for k in FIRST):
                absent.append((u['id'], p)); continue
            for a, b, sp in places(T, als):
                tt = T[a:b]; rd = {}; js = {}; oth = {}
                for k in FIRST:
                    r = reading(Ws, OW, k, u['id'], p, sp.get(k))
                    rd[k] = r[0] if r else None; oth[k] = r[1] if r else 0
                    if r: js[k] = list(sp[k])
                mids = {}
                for k in MIDS:   # widened until the print has matched words on both sides
                    a2, b2, s2 = widen(T, A.get((u['id'], p, k)), a, b)
                    r = reading(Ws, OW, k, u['id'], p, s2)
                    mids[k] = None if r is None else {'i1': a2, 'i2': b2, 'r': r[0], 'j': list(s2)}
                c = {'unit': u['id'], 'part': p, 'i1': a, 'i2': b, 'tt': tt, 'r': rd, 'j': js, 'taken': oth, 'mids': mids}
                n = max([len(tt)] + [len(x) for x in rd.values() if x is not None])
                c['long'] = n > LONG
                c77 = []   # the 1777 readings of exactly this place, cleaned
                for k in ('F77', 'A77'):
                    m = mids[k]
                    if m and m['i1'] == a and m['i2'] == b: c77.append(clean(tt, m['r'], set(), V, p, notewords, a))
                if any(x == tt for x in rd.values() if x is not None): c['class'] = 'ocr'; c['why'] = 'one OCR reads the text'
                elif rd['F75'] is not None and rd['G75'] is not None:
                    kf = {x[:3] for x in opkeys(tt, rd['F75'])}; kg = {x[:3] for x in opkeys(tt, rd['G75'])}
                    both = kf & kg
                    cf = clean(tt, rd['F75'], both, V, p, notewords, a); cg = clean(tt, rd['G75'], both, V, p, notewords, a)
                    cf, cg = pairfix(cf, cg, V)
                    cs, sure = consensus(tt, cf, cg, V)
                    if cs is None and cf != cg:   # the 1777 print reads as one of them: that one
                        if cf in c77: cs, sure = cf, True; c['why77'] = True
                        elif cg in c77: cs, sure = cg, True; c['why77'] = True
                    if cs is not None:   # a difference both OCRs read alike that is a confusion of letters by rule: the text
                        cs = clean(tt, cs, set(), V, p, notewords, a) if not sure else agreed(tt, cs, V, p, notewords, a)
                    if cs is None: c['class'] = 'read'; c['why'] = 'the OCRs differ'
                    elif cs == tt: c['class'] = 'ocr'; c['why'] = 'OCR confusions, or each OCR reads the text where the other errs'
                    elif ''.join(cs) == ''.join(tt): c['class'] = 'ocr'; c['why'] = 'word division'
                    else:
                        c['cons'] = cs
                        bad = [w for o in blocks(tt, cs) for w in cs[o[3]:o[4]] if V.get(w, 0) == 0]
                        if not sure: c['class'] = 'read'; c['why'] = 'one OCR alone reads a word of the change'
                        elif bad: c['class'] = 'read'; c['why'] = 'both OCRs read a word not in the collection'
                        elif any(oth.values()): c['class'] = 'read'; c['why'] = 'words of another part inside the place'
                        else: c['class'] = 'agree'; c['why'] = 'the two OCRs of 1775' + (', and one of 1777' if c.get('why77') else '')
                else:
                    k = 'F75' if rd['F75'] is not None else 'G75'
                    c['one'] = k
                    cs = clean(tt, rd[k], set(), V, p, notewords, a)
                    if cs == tt or ''.join(cs) == ''.join(tt): c['class'] = 'ocr'; c['why'] = 'one OCR only: OCR confusions'
                    else:
                        c['class'] = 'read'; c['why'] = 'one OCR only'; c['cons'] = cs
                        bad = [w for o in blocks(tt, cs) for w in cs[o[3]:o[4]] if V.get(w, 0) == 0]
                        if cs in c77 and not bad and not oth[k]:   # an OCR of 1777 reads the same words: confirmed
                            c['class'] = 'agree'; c['why'] = 'one OCR of 1775 and one of 1777'
                cnt[c['class'] + (' (long)' if c['long'] else '')] += 1
                out.append(c)
    return out, absent, cnt


def controls(cands, Ws, A, units):
    """A place that a 1784 copy also reads as 1775 (the consensus): set aside (the base text or a shared OCR fault)."""
    U = {u['id']: u for u in units}; n = 0
    for c in cands:
        if c['class'] != 'agree': continue
        T = [t[0] for t in mc.tokens(part_text(U[c['unit']], c['part']))]
        for k in CONTROLS:
            al = A.get((c['unit'], c['part'], k)); sp = span(T, al, c['i1'], c['i2'])
            if sp and Ws[k].words[sp[0]:sp[1]] == c['cons']:
                c['class'] = 'control'; c['why'] = 'the %s of 1784 reads so too' % PRINTS[k][3]; n += 1; break
    return n


def stretches(Ws, A, units, V, k='F75', other='G75', least=6):
    """Stretches of the 1775 OCR between the windows of the parts, from the Introduction on: words of 1775 that no part of the
    text takes. Each with the part before and after it and whether the other OCR has the same words outside its windows."""
    win = windows(A, k); wo = windows(A, other)
    taken = [False] * len(Ws[k].words)
    for (uid, p), (a, b) in win.items():
        for j in range(a, b + 1): taken[j] = True
    first = win[('Int.1', 't')][0]; last = max(b for a, b in win.values())
    otaken = set()
    for (uid, p), (a, b) in wo.items(): otaken.update(range(a, b + 1))
    o5 = collections.defaultdict(list)
    for j in range(len(Ws[other].words) - 4): o5[tuple(Ws[other].words[j:j + 5])].append(j)
    ends = sorted((b, key) for key, (a, b) in win.items()); starts = sorted((a, key) for key, (a, b) in win.items())
    out = []; j = first
    while j <= last:
        if taken[j]: j += 1; continue
        j0 = j
        while j <= last and not taken[j]: j += 1
        ws = Ws[k].words[j0:j]
        real = [w for w in ws if len(w) > 1 and V.get(w, 0) > 0]
        if len(ws) < least or len(real) < 0.6 * len(ws): continue
        if re.search(r'\b(chap|chapter|book)\b', ' '.join(ws[:6])) and len(ws) <= 40: continue   # a heading of 1775
        hits = [o5[tuple(ws[i:i + 5])] for i in range(len(ws) - 4)]
        got = [h for h in hits if h]
        inside = sum(1 for h in got if any(x in otaken for x in h))
        prev = max((e for e in ends if e[0] < j0), default=None); nxt = min((s for s in starts if s[0] >= j), default=None)
        out.append({'j': [j0, j], 'n': len(ws), 'words': ' '.join(ws), 'other': round(len(got) / max(1, len(hits)), 2),
                    'other_inside': inside, 'prev': list(prev[1]) if prev else None, 'next': list(nxt[1]) if nxt else None,
                    'leaf': Ws[k].place(j0)[0][0]})
    return out


def moved(A, units, k='F75'):
    """Parts whose place in 1775 is far from where their neighbours put them: [(unit, part, the unit after which 1775 has it)]."""
    win = windows(A, k)
    seq = [(u['id'], win[(u['id'], 't')][0]) for u in units if (u['id'], 't') in win]
    out = []
    for i, (uid, j) in enumerate(seq):
        nb = [x[1] for x in seq[max(0, i - 3):i] + seq[i + 1:i + 4]]
        if len(nb) < 4: continue
        lo, hi = sorted(nb)[1], sorted(nb)[-2]
        if j < lo - 3000 or j > hi + 3000:
            after = max((x for x in seq if x[1] < j and x[0] != uid), key=lambda x: x[1], default=None)
            out.append((uid, after[0] if after else None, j))
    return out


def stats():
    V, Ws, A, units = setup()
    cands, absent, cnt = collate(Ws, A, units, V)
    nc = controls(cands, Ws, A, units)
    for k, v in sorted(cnt.items()): print('%6d  %s' % (v, k))
    print('set aside by the 1784 controls', nc)
    print('parts absent', len(absent), collections.Counter(re.sub(r'\.\d+$', '', u) for u, p in absent))
    why = collections.Counter((c['class'], c.get('why')) for c in cands if c['class'] != 'ocr')
    for k, v in why.most_common(): print('%6d  %s' % (v, k))
    S = stretches(Ws, A, units, V)
    print('stretches', len(S), sum(s['n'] for s in S))
    for s in S[:60]: print('  ', s['n'], s['other'], s['other_inside'], s['prev'], s['next'], s['words'][:150])
    print('moved', moved(A, units))
    random.seed(1)
    ex = collections.defaultdict(list)
    for c in cands:
        if c['class'] == 'ocr': continue
        k = c['class'] + (' (long)' if c['long'] else '') + ' / ' + c.get('why', '')
        ex[k].append((c['unit'], c['part'], ' '.join(c['tt']), {kk: ' '.join(v) if v is not None else None for kk, v in c['r'].items()}, ' '.join(c.get('cons') or [])))
    for k, v in ex.items():
        print('==', k, len(v))
        for x in random.sample(v, min(12, len(v))): print('  ', str(x)[:300])


# ---------- round 1: the readings (Claude Sonnet) and the checks (Claude Opus)
LABEL = {'F75': '1775 film', 'G75': '1775 Google', 'F81': '1781 film', 'N84': '1784 New York', 'B84': '1784 Bodleian', 'E84': '1784 film'}
PER = 20          # places a reader
SAMPLE = 36       # places the script confirms, read blind by Claude Opus to measure the script's error
PROMPT = os.path.join(TOOLS, 'READ_1775_PROMPT_DLC.md')
PROMPT_SAILED = os.path.join(TOOLS, 'SAILED_PROMPT_DLC.md')
PROMPT_FR = os.path.join(TOOLS, 'GLOSS_FR_PROMPT_DLC.md')
FRENCH = [   # the French of the text and notes (found by search for French words; see PLAN.md): unit, part, passage
    ('B1.1.9', 'n1', 'Non pas vous, mais ceux qui vous ont fait Roi.'),
    ('B1.1.18', 'n0', 'Pays de Droit écrit'),
    ('B1.2.10', 'n1', 'Qui veut le Roy, si veut la Loy.'),
    ('B1.4.18', 't', 'le Roy le veut'),
    ('B1.4.18', 't', 'soit fait comme il est désiré'),
    ('B1.4.18', 't', 'le Roy remercie ses loyaux Subjects, accepte leur bénévolence, & aussi le veut'),
    ('B1.4.18', 't', 'le Roy s’advisera'),
    ('B1.9.8', 'n0', 'Purce que le roialme d’Engleterre n’étoit devant ces heures, ne à l’entent du Roy notre Seignior, & Seigniors du '
                     'Parlement, unques ne sera, rulé ne governé par la loy civil.'),
    ('B2.20.11', 'n0', 'Ce n’est pas que nous soyons riches; mais nous sommes honnêtes, nous avons du courage, & entre midi & une heure, '
                       'nous ne savons rien refuser à nos amis.'),
    ('B2.21.3', 't', 'le Roy s’advisera'),
]
SAILED = ('B2.20.19', 'n0', 'solemn Commission that sailed for the purpose')


def context(text, a, b, n=4):
    """The text before, at and after tokens a..b of a part, as it stands: (before, words, after), n tokens on either side."""
    tk = mc.tokens(text)
    before = text[tk[max(0, a - n)][1]:tk[a - 1][2]] if a > 0 else ''
    words = text[tk[a][1]:tk[b - 1][2]] if b > a else ''
    after = text[tk[b][1]:tk[min(len(tk), b + n) - 1][2]] if b < len(tk) else ''
    return before, words, after


def ngram_share(T, Wk, n=4):
    """The share of the n-grams of tokens T found anywhere in the stream of Wk."""
    if len(T) < n: return 0.0
    have = set(tuple(Wk.words[j:j + n]) for j in range(len(Wk.words) - n + 1))
    g = [tuple(T[i:i + n]) for i in range(len(T) - n + 1)]
    return sum(x in have for x in g) / len(g)


def present(Ws, A, uid, p, T, k):
    """Whether print k has the part: it aligns, or a third of its four-word runs stand in the print."""
    return bool(A.get((uid, p, k))) or (len(T) >= 8 and ngram_share(T, Ws[k]) >= 0.33)


def real(s, V):
    """A stretch of 1775 words that no part takes and that is not a chapter heading (headings are not compared)."""
    ws = s['words'].split()
    if s['n'] < 15 or sum(1 for w in ws if len(w) > 1 and V.get(w, 0) > 0) < 0.6 * len(ws): return False
    if s['n'] <= 60 and (re.search(r'\bchap', s['words']) or (s['next'] and s['next'][1] == 't' and s['next'][0].endswith('.1'))): return False
    return True


def collect():
    """Everything the collation finds: (V, Ws, A, units, cands, absent, stretches, moved)."""
    V, Ws, A, units = setup()
    cands, absent, cnt = collate(Ws, A, units, V)
    controls(cands, Ws, A, units)
    S = [x for x in stretches(Ws, A, units, V) if real(x, V)]
    return V, Ws, A, units, cands, absent, S, moved(A, units)


def spans_of(Ws, k, j1, j2, pad=3, lines=0):
    lo = max(0, j1 - pad); hi = min(len(Ws[k].toks), max(j2, j1 + 1) + pad)
    return Ws[k].lines_of(range(lo, hi), lines)


def both_spans(Ws, js, off, pad=3, lines=0, n=None):
    """The lines of the two copies of 1775 that hold a place: {key: spans}; a copy without the place's words gets the lines
    that best match the other's (two copies of one setting). n: the words of the place in the text; where a copy's stretch
    between the anchors is far longer (other words of the page between them), the lines of each anchor apart."""
    out = {}
    for k, (j1, j2) in js.items():
        if n is not None and j2 - j1 > n + 40:
            out[k] = spans_of(Ws, k, j1, j1, pad, lines) + spans_of(Ws, k, j2, j2, pad, lines)
        else: out[k] = spans_of(Ws, k, j1, j2, pad, lines)
    for k in FIRST:
        if k in out: continue
        o = [x for x in FIRST if x in out]
        if not o: continue
        sp = mc.match_lines(Ws[o[0]], out[o[0]], Ws[k], off[(o[0], k)])
        if sp: out[k] = sp
    return out


def crop_file(Ws, spans, key, fn, keys=FIRST):
    parts = []
    for k in keys:
        for lf, im in Ws[k].crop(None, spans=spans.get(k, [])):
            parts.append(('%s   %s   leaf %d' % (key, LABEL[k], lf), im))
    if parts: mc.stack(parts, fn)
    return bool(parts)


def fetch(Ws, need):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda kl: Ws[kl[0]].image(kl[1]), sorted(need)))


def cmd_cands():
    for d in ('img', 'in', 'out', 'pages'): os.makedirs(os.path.join(RD, d), exist_ok=True)
    os.makedirs(JOBS, exist_ok=True)
    V, Ws, A, units, cands, absent, S, M = collect()
    U = {u['id']: u for u in units}
    off = {('F75', 'G75'): mc.leaf_offset(Ws['F75'], Ws['G75'])}; off[('G75', 'F75')] = -off[('F75', 'G75')]
    keep = [c for c in cands if c['class'] != 'ocr']
    for n, c in enumerate(keep): c['key'] = 'p%04d' % n
    toread = [c for c in keep if c['class'] == 'read' or (c['class'] == 'agree' and c['long'])]
    random.seed(1775)
    pool = [c for c in keep if c['class'] == 'agree' and not c['long']]
    sample = sorted(random.sample(pool, min(SAMPLE, len(pool))), key=lambda c: c['key'])
    # the parts not in 1775: whole units (dated), and notes of units whose text is in 1775 (short ones are read)
    absent_items = []; notes_read = []
    for uid, p in absent:
        T = [t[0] for t in mc.tokens(part_text(U[uid], p))]
        x = {'unit': uid, 'part': p, 'n': len(T), 'in': {k: present(Ws, A, uid, p, T, k) for k in MIDS + CONTROLS}}
        textin = p != 't' and any(A.get((uid, 't', k)) for k in FIRST)
        x['share75'] = round(max(ngram_share(T, Ws[k]) for k in FIRST), 2)
        if textin and (len(T) < 30 or x['share75'] >= 0.1): notes_read.append(x)
        elif x['share75'] >= 0.33: notes_read.append(x)
        absent_items.append(x)
    # crops of the places
    need = set()
    for c in toread + sample:
        for k, (j1, j2) in c['j'].items():
            for i in range(max(0, j1 - 3), min(len(Ws[k].toks), max(j2, j1 + 1) + 3)): need.update((k, lf) for lf, _ in Ws[k].place(i))
    fetch(Ws, need)
    for c in toread + sample:
        T = part_text(U[c['unit']], c['part'])
        c['before'], c['words'], c['after'] = context(T, c['i1'], c['i2'])
        sp = both_spans(Ws, c['j'], off, n=len(c['tt']))
        need = {(k, lf) for k in sp for lf, _, _ in sp[k]}; fetch(Ws, need)
        c['image'] = os.path.join(RD, 'img', c['key'] + '.jpg')
        c['leaves'] = {k: [lf for lf, _, _ in v] for k, v in sp.items()}
        if not crop_file(Ws, sp, c['key'], c['image']): c['image'] = None
    # the stretches: crops of their lines, one image a leaf and copy
    for n, x in enumerate(S):
        x['key'] = 's%02d' % n
        j1, j2 = x['j']
        sp = both_spans(Ws, {'F75': (j1, j2)}, off, pad=0, lines=1)
        fetch(Ws, {(k, lf) for k in sp for lf, _, _ in sp[k]})
        x['images'] = []; x['leaves'] = {k: [lf for lf, _, _ in v] for k, v in sp.items()}
        for k in FIRST:
            for lf, lo, hi in sp.get(k, []):
                fn = os.path.join(RD, 'img', '%s_%s_n%d.jpg' % (x['key'], k, lf))
                if crop_file(Ws, {k: [(lf, lo, hi)]}, x['key'], fn, (k,)): x['images'].append(fn)
        x['start'] = Ws['F75'].original(j1, min(j2, j1 + 6)); x['end'] = Ws['F75'].original(max(j1, j2 - 6), j2)
        pv, nx = x['prev'], x['next']
        x['before1784'] = part_text(U[pv[0]], pv[1])[-200:] if pv else ''
        x['after1784'] = part_text(U[nx[0]], nx[1])[:200] if nx else ''
    # the notes: whole pages of 1775 where the unit's text stands
    pn = {k: Ws[k].page_numbers() for k in FIRST}
    for n, x in enumerate(notes_read):
        x['key'] = 'n%02d' % n
        lfs = set()
        for k in FIRST:
            al = A.get((x['unit'], 't', k))
            if al and al[3]:
                js = sorted(al[3].values())
                lfs |= {(k, Ws[k].place(js[0])[0][0]), (k, Ws[k].place(js[-1])[0][0])}
        x['images'] = []
        fetch(Ws, lfs)
        for k, lf in sorted(lfs):
            fn = os.path.join(RD, 'pages', '%s_n%d.jpg' % (k, lf))
            if not os.path.exists(fn): mc.stack([('%s   whole page, leaf %d' % (LABEL[k], lf), Ws[k].page(lf))], fn)
            x['images'].append(fn)
        x['text1784'] = part_text(U[x['unit']], x['part'])
        x['textcontext'] = U[x['unit']]['text'][:160]
    # the front: the title page and the dedication of 1775 (leaves 0 and 2 of the film, 5 and 7 of the Google copy)
    front = []
    for k, lf in (('F75', 0), ('G75', 5), ('F75', 2), ('G75', 7)):
        fn = os.path.join(RD, 'pages', '%s_n%d.jpg' % (k, lf)); Ws[k].image(lf)
        if not os.path.exists(fn): mc.stack([('%s   whole page, leaf %d' % (LABEL[k], lf), Ws[k].page(lf))], fn)
        front.append(fn)
    # J30: "sailed" in the note of II.20 ¶ 19, in the three copies of 1784 and in 1781
    T = [t[0] for t in mc.tokens(part_text(U[SAILED[0]], SAILED[1]))]
    W0 = [t[0] for t in mc.tokens(SAILED[2])]
    i0 = next(i for i in range(len(T)) if T[i:i + len(W0)] == W0)
    sailed = []
    for k in ('N84', 'B84', 'E84', 'F81'):
        al = A.get((SAILED[0], SAILED[1], k))
        got = mc.near(al, i0 + 3, i0 + 4, 3) if al else None
        if not got: print('sailed: not found in', k); continue
        Ws[k].image(Ws[k].place(got[0])[0][0])
        fn = os.path.join(RD, 'img', 'sailed_%s.jpg' % k)
        parts = [('%s   lines' % LABEL[k], im) for lf, im in Ws[k].crop(range(got[0], got[1]), 1)]
        # the word itself, enlarged
        jw = [j for j in range(got[0], got[1]) if Ws[k].words[j] in ('failed', 'sailed', 'faild', 'fajled')] or [got[0] + (got[1] - got[0]) // 2]
        t = Ws[k].toks[jw[0]]; lf, li, wi = t[1], t[2], t[3]
        from PIL import Image
        wd, ht, lines = Ws[k].leaves[lf]; b = lines[li][wi][1]
        im = Image.open(Ws[k].image(lf)); f = im.width / wd; h = b[3] - b[1]
        z = im.crop((int((b[0] - h) * f), int((b[1] - 0.5 * h) * f), int((b[2] + h) * f), int((b[3] + 0.5 * h) * f))).convert('L')
        z = z.resize((z.width * 4, z.height * 4))
        parts.append(('%s   the word, four times larger' % LABEL[k], z))
        mc.stack(parts, fn)
        sailed.append({'key': 'sailed_' + k, 'copy': LABEL[k], 'image': fn, 'leaf': lf, 'item': PRINTS[k][0]})
    # the French
    french = []
    for n, (uid, p, run) in enumerate(FRENCH, 1):
        t = part_text(U[uid], p); hits = [m.start() for m in re.finditer(re.escape(run), t)]
        assert len(hits) >= 1, (uid, run)
        a = hits[0]
        french.append({'id': 'f%d' % n, 'unit': uid, 'part': p, 'at': [a, a + len(run)], 'lang': 'fr', 'text': run,
                       'before': t[max(0, a - 300):a], 'after': t[a + len(run):a + len(run) + 400]})
    # the batch files
    jobs1, jobs2 = [], []
    def item(c):
        return {'key': c['key'], 'kind': 'place', 'unit': c['unit'], 'where': 'text' if c['part'] == 't' else 'note', 'image': c['image'],
                'before': c['before'], 'words': c['words'], 'after': c['after']}
    rd = [c for c in toread if c['image']]
    for f in os.listdir(os.path.join(RD, 'in')): os.remove(os.path.join(RD, 'in', f))
    for b in range(0, len(rd), PER):
        n = b // PER + 1
        fin = os.path.join(RD, 'in', 's%02d.json' % n); fout = os.path.join(RD, 'out', 's%02d.json' % n)
        json.dump({'items': [item(c) for c in rd[b:b + PER]]}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs1.append({'task': 'DLC75-S%02d' % n, 'model': 'Claude Sonnet', 'prompt': 'Read %s and follow it. Input %s, output %s.' % (PROMPT, fin, fout)})
    other = [{'key': x['key'], 'kind': 'passage', 'images': x['images'], 'start': x['start'], 'end': x['end'],
              'before1784': x['before1784'], 'after1784': x['after1784']} for x in S]
    other += [{'key': x['key'], 'kind': 'note', 'unit': x['unit'], 'images': x['images'], 'note1784': x['text1784'],
               'text1784': x['textcontext']} for x in notes_read]
    other.append({'key': 'front', 'kind': 'page', 'images': front, 'what': 'the title page (leaf 0 of the film, leaf 5 of the Google copy) and '
                  'the dedication (leaf 2 of the film, leaf 7 of the Google copy) of 1775: two copies of the same pages'})
    chunks = [[]]   # at most 30 images a reader
    for x in other:
        if chunks[-1] and sum(len(y['images']) for y in chunks[-1]) + len(x['images']) > 30: chunks.append([])
        chunks[-1].append(x)
    for n, part in enumerate(chunks, len(jobs1) + 1):
        fin = os.path.join(RD, 'in', 's%02d.json' % n); fout = os.path.join(RD, 'out', 's%02d.json' % n)
        json.dump({'items': part}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs1.append({'task': 'DLC75-S%02d' % n, 'model': 'Claude Sonnet', 'prompt': 'Read %s and follow it. Input %s, output %s.' % (PROMPT, fin, fout)})
    fr = os.path.join(W, 'gloss_fr'); os.makedirs(os.path.join(fr, 'in'), exist_ok=True); os.makedirs(os.path.join(fr, 'out'), exist_ok=True)
    txt = ['RUN %s | %s %s | French\nBEFORE: ...%s\nFRENCH: %s\nAFTER: %s...\n' % (r['id'], r['unit'], 'text' if r['part'] == 't' else 'note',
           r['before'], r['text'], r['after']) for r in french]
    open(os.path.join(fr, 'in', 'g000.txt'), 'w', encoding='utf-8').write('\n'.join(txt))
    json.dump(french, open(os.path.join(fr, 'in', 'g000.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    jobs1.append({'task': 'DLC-FR', 'model': 'Claude Sonnet', 'prompt': 'Read %s and follow it. Input %s, output %s.' % (
        PROMPT_FR, os.path.join(fr, 'in', 'g000.txt'), os.path.join(fr, 'out', 'g000.json'))})
    for b in range(0, len(sample), 18):
        n = b // 18 + 1
        fin = os.path.join(RD, 'in', 'o%02d.json' % n); fout = os.path.join(RD, 'out', 'o%02d.json' % n)
        json.dump({'items': [item(c) for c in sample[b:b + 18] if c['image']]}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs2.append({'task': 'DLC75-O%02d' % n, 'model': 'Claude Opus', 'prompt': 'Read %s and follow it. Input %s, output %s.' % (PROMPT, fin, fout)})
    fin = os.path.join(RD, 'in', 'sailed.json'); fout = os.path.join(RD, 'out', 'sailed.json')
    json.dump({'items': [{'key': x['key'], 'copy': x['copy'], 'image': x['image']} for x in sailed]}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    jobs2.append({'task': 'DLC-SAILED', 'model': 'Claude Opus', 'prompt': 'Read %s and follow it. Input %s, output %s.' % (PROMPT_SAILED, fin, fout)})
    json.dump(jobs1, open(os.path.join(JOBS, 'dlc_1775_round1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(jobs2, open(os.path.join(JOBS, 'dlc_1775_opus1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for c in keep: c.pop('_al', None)
    json.dump({'places': keep, 'sample': [c['key'] for c in sample], 'absent': absent_items, 'notes_read': [x['key'] for x in notes_read],
               'stretches': S, 'moved': M, 'front': front, 'sailed': sailed, 'french': french,
               'offset': off[('F75', 'G75')]}, open(os.path.join(RD, 'places.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('places', collections.Counter(c['class'] + (' (long)' if c['long'] else '') for c in keep))
    print('to read', len(rd), 'without image', len(toread) - len(rd), '; stretches', len(S), '; notes', len(notes_read), '; sample', len(sample),
          '; sailed', len(sailed), '; French', len(french))
    print('absent parts', len(absent_items), collections.Counter((x['in']['F77'] or x['in']['A77'], x['in']['F81']) for x in absent_items))
    print('jobs: Claude Sonnet', len(jobs1), '; Claude Opus', len(jobs2))


# ---------- round 2 (2026-12-30): the checks by Claude Opus
# Round 1 gave: the readings of Claude Sonnet (work/delolme/ed/read/out/s01-s14), a blind reading by Claude Opus of 36 places the
# script confirms (o01, o02; 2 of 36 wrong: a place at the end of a part, where mil_collate.align keeps as many OCR words as the
# text has, and a short word both OCRs drop), and "sailed" (four copies, long s). Round 2 reads, on the images:
#   - the places whose crop did not show the place or was cut (whole pages of 1775);
#   - the readings of Claude Sonnet that no OCR supports, and a sample of those that read as 1784;
#   - the places the script confirms at the start or end of a part;
#   - the places the script confirms where 1775 lacks only short words (two letters or fewer) and an OCR of 1777 has them;
#   - the note of 1784 not found on the pages shown (II.17 ¶46), and the whole 1775 note to I.3 ¶8.
R2 = os.path.join(R, 'read2')
RECROP = {'p0482', 'p0508', 'p0509', 'p0891', 'p0892', 'p1419', 'p1458'}   # round 1: the crop did not show the place
SAME_SAMPLE = 6
ENDED = {   # round 1: the readers found the 1775 note ending here; the rest of the 1784 note is not in 1775 (p1334-p1336)
    ('B2.17.27', 'n0'): 'The King names the Members of the Privy Council',
}
OCRLIKE = ('long s', 'ocr letters', 'cut short', 'letters')


def loose(reads, before, words, after):
    """The folded words of a reading at a place: between the last word of the reading matched to `before` and the first matched
    to `after` (mil_collate.place_tokens asks the reading to begin and end with the stretch; a crop often cuts it). None where
    the reading has no matched word on a side that has words."""
    Rt = [t[0] for t in mc.tokens(mc.join_lines(reads or ''))]
    B, M, Af = ([t[0] for t in mc.tokens(x)] for x in (before, words, after))
    E = B + M + Af; nb, nm = len(B), len(M)
    m = {}
    for blk in difflib.SequenceMatcher(None, E, Rt, autojunk=False).get_matching_blocks():
        for k in range(blk.size): m[blk.a + k] = blk.b + k
    left = [m[i] for i in m if i < nb]; right = [m[i] for i in m if i >= nb + nm]
    if (B and not left) or (Af and not right): return None
    lo = max(left) + 1 if left else 0; hi = min(right) if right else len(Rt)
    return Rt[lo:hi] if hi >= lo else None


def corroborated(got, v, V):
    """A reader's words and an OCR's reading of a place differ only by OCR confusions (or not at all)."""
    if v is None: return False
    if got == v or ''.join(got) == ''.join(v): return True
    if len(got) == len(v) and all(x == y or mc.classify1(x, y, V, '', '', False) in OCRLIKE for x, y in zip(got, v)): return True
    # the OCR garbles the reader's words: nearly the same letters, at most one word more or less ("kad operated", "can e afford")
    a, b = ''.join(got), ''.join(v)
    return len(a) >= 4 and abs(len(got) - len(v)) <= 1 and difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() >= 0.85


def outputs(d, prefix):
    out = {}
    for f in sorted(os.listdir(d)):
        if f.startswith(prefix) and f.endswith('.json'):
            for x in json.load(open(os.path.join(d, f), encoding='utf-8')).get('readings', []): out[x['key']] = dict(x, _file=f)
    return out


def part_len(U, c): return len(mc.tokens(part_text(U[c['unit']], c['part'])))


def ended(c):
    """The place lies in the part of a 1784 note that 1775 does not have (ENDED)."""
    return (c['unit'], c['part']) in ENDED


def verdicts1(P, V, U):
    """Round 1, per place read: ('words', the 1775 words, how) or ('check', why)."""
    S = outputs(os.path.join(RD, 'out'), 's'); out = {}
    for c in P['places']:
        x = S.get(c['key'])
        if x is None or not c['key'].startswith('p') or ended(c): continue
        got = loose(x['reads1775'], c['before'], c['words'], c['after'])
        if c['key'] in RECROP or got is None or x.get('same') == 'unsure': out[c['key']] = ('check', 'crop'); continue
        if got == c['tt'] or ''.join(got) == ''.join(c['tt']): out[c['key']] = ('words', c['tt'], 'sonnet: as 1784'); continue
        if any(corroborated(got, v, V) for v in list(c['r'].values()) + [c.get('cons')]): out[c['key']] = ('words', got, 'sonnet and an OCR'); continue
        out[c['key']] = ('check', 'sonnet alone')
    return out


def risky(c, U):
    """A place the script confirms that round 2 reads: at the start or end of its part, or 1775 lacking only short words that an
    OCR of 1777 has."""
    if c['class'] != 'agree' or c['long']: return None
    if c['i1'] == 0 or c['i2'] == part_len(U, c): return 'edge'
    ops = blocks(c['tt'], c['cons'])
    if ops and all(o[0] == 'delete' for o in ops) and all(len(w) <= 2 for o in ops for w in c['tt'][o[1]:o[2]]):
        T = [t[0] for t in mc.tokens(part_text(U[c['unit']], c['part']))]
        v = []
        for k in ('F77', 'A77'):
            m = c['mids'].get(k)
            if not m: continue
            exp75 = T[m['i1']:c['i1']] + c['cons'] + T[c['i2']:m['i2']]
            v.append('75' if m['r'] == exp75 else ('84' if m['r'] == T[m['i1']:m['i2']] else 'x'))
        if not ('75' in v and '84' not in v): return 'short'
    return None


def pages_for(Ws, A, U, c, keys=('G75', 'F75')):
    """Whole pages of 1775 where a place stands: the leaf of the nearest aligned word in the first copy that has one, and the next
    leaf where the place is in the last lines."""
    for k in keys:
        al = A.get((c['unit'], c['part'], k))
        for w in (6, 20, 60):
            got = mc.near(al, c['i1'], c['i2'], w) if al else None
            if got: break
        if not got: continue
        lf, li = Ws[k].place(got[0])[0]; out = [(k, lf)]
        if li >= len(Ws[k].leaves[lf][2]) - 5 or Ws[k].place(min(got[1], len(Ws[k].toks) - 1))[0][0] != lf: out.append((k, lf + 1))
        return out
    return []


def page_file(Ws, k, lf):
    fn = os.path.join(R2, 'pages', '%s_n%d.jpg' % (k, lf))
    if not os.path.exists(fn): Ws[k].image(lf); mc.stack([('%s   whole page, leaf %d' % (LABEL[k], lf), Ws[k].page(lf))], fn)
    return fn


def cmd_round2():
    for d in ('img', 'pages', 'in', 'out'): os.makedirs(os.path.join(R2, d), exist_ok=True)
    V, Ws, A, units = setup(); U = {u['id']: u for u in units}
    P = json.load(open(os.path.join(RD, 'places.json'), encoding='utf-8')); C = {c['key']: c for c in P['places']}
    off = {('F75', 'G75'): P['offset'], ('G75', 'F75'): -P['offset']}
    v1 = verdicts1(P, V, U)
    sample = set(P['sample'])
    items = []
    # 1. whole pages: the places the crops did not show
    for k, v in sorted(v1.items()):
        if v == ('check', 'crop'):
            c = C[k]; imgs = [page_file(Ws, kk, lf) for kk, lf in pages_for(Ws, A, U, c)]
            items.append({'key': k, 'kind': 'place', 'unit': c['unit'], 'where': 'text' if c['part'] == 't' else 'note', 'images': imgs,
                          'before': c['before'], 'words': c['words'], 'after': c['after'], '_why': 'crop'})
    # 2. the readings of Claude Sonnet that no OCR supports; a sample of those that read as 1784
    random.seed(1784)
    same = sorted(k for k, v in v1.items() if v[0] == 'words' and v[2] == 'sonnet: as 1784')
    for k in sorted(k for k, v in v1.items() if v == ('check', 'sonnet alone')) + sorted(random.sample(same, SAME_SAMPLE)):
        c = C[k]
        items.append({'key': k, 'kind': 'place', 'unit': c['unit'], 'where': 'text' if c['part'] == 't' else 'note', 'image': c['image'],
                      'before': c['before'], 'words': c['words'], 'after': c['after'], '_why': v1[k][1] if v1[k][0] == 'check' else 'sample of sonnet: as 1784'})
    # 3. the places the script confirms at a part's edge, or with short words that 1777 has
    for c in P['places']:
        why = risky(c, U)
        if not why or c['key'] in sample or ended(c): continue
        T = part_text(U[c['unit']], c['part'])
        c['before'], c['words'], c['after'] = context(T, c['i1'], c['i2'])
        sp = both_spans(Ws, c['j'], off, n=len(c['tt']))
        fetch(Ws, {(kk, lf) for kk in sp for lf, _, _ in sp[kk]})
        fn = os.path.join(R2, 'img', c['key'] + '.jpg')
        if not crop_file(Ws, sp, c['key'], fn): continue
        items.append({'key': c['key'], 'kind': 'place', 'unit': c['unit'], 'where': 'text' if c['part'] == 't' else 'note', 'image': fn,
                      'before': c['before'], 'words': c['words'], 'after': c['after'], '_why': why})
    # 4. the note of II.17 ¶46 (p. 403 of 1775 was not shown) and the whole 1775 note to I.3 ¶8
    n15 = [x for x in P['absent'] if (x['unit'], x['part']) == ('B2.17.46', 'n0')][0]
    items.append({'key': 'n15', 'kind': 'note', 'unit': 'B2.17.46', 'images': [page_file(Ws, 'F75', 412), page_file(Ws, 'G75', 411)],
                  'note1784': part_text(U['B2.17.46'], 'n0'), 'text1784': U['B2.17.46']['text'][:160], '_why': 'page 403 not shown'})
    items.append({'key': 's00', 'kind': 'page', 'images': [page_file(Ws, 'G75', lf) for lf in (61, 62, 63)],
                  'what': 'Transcribe only the footnote (a) that begins "As the fatal advantages which we have said to accrue" (leaf 61) '
                          'and runs on to the next page or pages, to its end. Leave out the main text.', '_why': 'the whole note'})
    PERI = 21
    jobs = []
    for f in os.listdir(os.path.join(R2, 'in')): os.remove(os.path.join(R2, 'in', f))
    chunks = [[]]
    for it in items:
        if chunks[-1] and sum(len(x.get('images') or [1]) for x in chunks[-1]) + len(it.get('images') or [1]) > PERI: chunks.append([])
        chunks[-1].append(it)
    for n, ch in enumerate(chunks, 1):
        fin = os.path.join(R2, 'in', 'c%02d.json' % n); fout = os.path.join(R2, 'out', 'c%02d.json' % n)
        json.dump({'items': [{k: v for k, v in it.items() if not k.startswith('_')} for it in ch]}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'DLC75-C%02d' % n, 'model': 'Claude Opus', 'prompt': 'Read %s and follow it. Input %s, output %s.' % (PROMPT, fin, fout)})
    json.dump(jobs, open(os.path.join(JOBS, 'dlc_1775_opus2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump({'items': [{k: v for k, v in it.items() if k in ('key', '_why')} for it in items]}, open(os.path.join(R2, 'items.json'), 'w'), indent=1)
    print('round 1 verdicts', collections.Counter(v[0] + ': ' + v[-1] if v[0] == 'check' else v[0] + ': ' + v[2] for v in v1.values()))
    print('round 2 items', len(items), collections.Counter(it['_why'] for it in items), 'images', sum(len(it.get('images') or [1]) for it in items),
          'agents', len(jobs))



# ---------- the write step (2026-12-30): the layer and its marks
# The 1775 reading at each place, by priority: a reading from the page images made in the write step (HAND), then Claude Opus
# in round 2 (its reading of the place and its neighbours, as far as it copies), then Claude Opus in round 1 (the blind sample),
# then Claude Sonnet in round 1 (the words of the place only, where an OCR supports them or they read as 1784), then the script
# (the two OCRs agree). A reading of higher priority sets aside every reading of lower priority in the words it covers.
OLD_TITLE = 'reading of 1775'
LAYER = os.path.join(EDD, 'layers', 'changes-1775.json')
PRIO = {'hand': 5, 'opus2': 4, 'opus1': 3, 'sonnet': 2, 'script': 1}
HAND = [   # read from the page images in the write step (G75 leaves 421-422 and 429-430, pp. 413-414 and 421-422): unit, part,
           # the first 1784 words of the stretch (None: the part's start), the 1775 text from there to the part's end, the leaf
    ('B2.18.6', 't', None,
     'In a word, Rome was destined to lose her Liberty when she lost her Empire; and she was destined to lose her Empire, '
     'whenever she should begin to enjoy it. But England forms a Society founded upon principles absolutely different. All '
     'liberty, and power, are not accumulated, as it were, in one point, so as to leave, every where else, only slavery and '
     'misery; consequently only seeds of division, and secret animosity. From the one end of the Island to the other the same '
     'laws take place, and the same interests prevail: the whole Nation, besides, equally concurs in the formation of the '
     'Government: no part, therefore, has cause to fear that the other parts will suddenly supply the necessary forces to '
     'destroy its liberty; and the whole have, of course, no occasion for those ferocious kinds of virtue which are '
     'indispensably necessary to those who, from the situation in which they have brought themselves, are continually exposed '
     'to such dangers.', 421),
    ('B2.18.7', 't', None,
     'The situation of the People of England, therefore, essentially differs from that of the Poople of Rome. The mode of the '
     'English Government does not differ less from that of the Roman Republic; and the great advantages it has over the latter '
     'for preserving the liberty of the People from ruin, have been described at length in the course of this Work.', 422),
    ('B2.18.16', 't', 'necessarily, on those to whom',
     'necessarily, on those to whom they trust the care of their interests, the great privilege we have before described, of '
     'debating among themselves whatever questions they think conducive to the good of their Constituents, and of framing '
     'whatever bills they think proper, and in what terms they chuse.', 429),
    ('B2.18.22', 't', None,
     'How long soever the People may have remained in a State of supineness as to their most valuable interests, whatever may '
     'have been the neglect and even the errors of their Representatives, the instant the latter come either to see those '
     'errors, or to have a sense of their duty, they begin, by means of the privilege we mention, effectually to repair the '
     'losses of public liberty; they inform both themselves and the body of the People with respect to the main and essential '
     'object of their interests; they take the necessary precautions for preventing those abuses of which they complain from '
     'being continued, and others of the same kind from being established; and the governing Power (whatever dangerous '
     'advantages it may at first sight appear to possess) is thus constantly, either confined, or brought back, to its ancient '
     'limits.', 429),
]
HAND_KEYS = {'p1419', 'p1458'}   # round 2 could not place these; HAND reads their pages
# where the reader's copy does not show the change by itself (it starts or stops at the change), the note says it: the 1784
# words at the place and the 1775 words for them
OVERRIDE = {
    'p0482': ('In the first place, they', 'They'),
    'p0617': ('so its bare will', 'its will alone'),
    'p1454': ('have never offered to violate without', 'never have offered to violate but with'),
    'p1136': ('It was grown to be a general complaint, so early as the times of the Gracchi',
              'The complaint was already grown general, in the times of the Gracchi'),
    'p0265': ('and for that reason prosecutions are to be carried on, in his name, in the Courts of law',
              'hence it is in his name that prosecutions are carried on in the Courts of law'),
}
NOTES_PRESENT = {'n00', 'n01', 'n02', 'n07', 'n08', 'n10', 'n11'}   # round 1: the note stands in 1775 (compared word by word)
NOTE_OTHER = {'n09': 'See the Note (a) page 192.'}                   # round 1: 1775 has another note at the place
S03_NOTE_END = 'Head of the State.'
S03_END = ' the Leaders of the People.'    # round 1: the sentence runs on beyond the stretch
S05_END = 'who are subject to it.'          # the chapter's end in 1775 (CHAPTER XVIII follows)
FRONT_GOOGLE = "BY HIS LORDSHIP'S MOST OBEDIENT HUMBLE SERVANT"
FRONT_FILM = 'BY HIS MOST OBEDIENT HUMBLE SERVANT'
INLINE = 80   # a dropped passage of more words than this is listed under its unit (placed: false), not shown in the text


def merged(a, b):
    """The differences of two token lists as (i1, i2, j1, j2): difflib's blocks, joined across one equal word, across up to three
    where a block on either side is long (six words or more: a passage rewritten), and across up to six where words that one
    side drops the other adds (the words moved)."""
    ops = [(o[1], o[2], o[3], o[4]) for o in blocks(a, b)]
    big = lambda x: max(x[1] - x[0], x[3] - x[2]) >= 6
    moved = lambda x, y: (x[1] > x[0] and x[2] == x[3] and y[0] == y[1] and a[x[0]:x[1]] == b[y[2]:y[3]]) or \
                         (x[0] == x[1] and y[2] == y[3] and b[x[2]:x[3]] == a[y[0]:y[1]])
    out = []
    for x in ops:
        if out:
            p = out[-1]; gap = x[0] - p[1]
            if gap <= 1 or (gap <= 3 and (big(p) or big(x))) or (gap <= 6 and moved(p, x)):
                out[-1] = (p[0], x[1], p[2], x[3]); continue
        out.append(x)
    return out


def region_edits(T84, r1, r2, text, Rt, src, key):
    """The edits of a reading (text, its tokens Rt) that stands for tokens r1..r2 of a part."""
    a = [t[0] for t in T84[r1:r2]]; b = [t[0] for t in Rt]; out = []
    for i1, i2, j1, j2 in merged(a, b):
        out.append({'i1': r1 + i1, 'i2': r1 + i2, 'w': b[j1:j2], 'disp': text[Rt[j1][1]:Rt[j2 - 1][2]] if j2 > j1 else '',
                    'src': src, 'key': key})
    return out


def find(T84, phrase, near=None):
    """The token index where the folded words of phrase begin in T84 (nearest to near, else the last)."""
    W0 = [t[0] for t in mc.tokens(phrase)]
    hits = [i for i in range(len(T84) - len(W0) + 1) if [t[0] for t in T84[i:i + len(W0)]] == W0]
    if not hits: return None
    return min(hits, key=lambda i: abs(i - near)) if near is not None else hits[-1]


def region_of(T84, i1, i2, reads, pad=12):
    """Where a reader's copy stands in the part: (r1, r2, text, its tokens there), between its first and last words that match
    the text near the place (a single word at either end, apart from the rest, is not an anchor: a short word three words
    away, any word eight away). At a part's start or end, a place outside the anchors takes the copy's words before or after
    them (the copy runs to the paragraph's edge). None where nothing matches."""
    text = mc.join_lines(reads or ''); Rt = mc.tokens(text)
    e0 = max(0, i1 - pad); e1 = min(len(T84), i2 + pad)
    E = [t[0] for t in T84[e0:e1]]; R = [t[0] for t in Rt]
    # the longest run the copy shares with the text, then the copy on either side of it against the text just beside it
    L = difflib.SequenceMatcher(None, E, R, autojunk=False).find_longest_match(0, len(E), 0, len(R))
    if not L.size: return None
    M = collections.namedtuple('M', 'a b size')
    lo = max(0, L.a - L.b - 6); hi = min(len(E), L.a + L.size + (len(R) - L.b - L.size) + 6)
    bl = [M(lo + x.a, x.b, x.size) for x in difflib.SequenceMatcher(None, E[lo:L.a], R[:L.b], autojunk=False).get_matching_blocks() if x.size]
    bl.append(M(L.a, L.b, L.size))
    bl += [M(L.a + L.size + x.a, L.b + L.size + x.b, x.size) for x in difflib.SequenceMatcher(
        None, E[L.a + L.size:hi], R[L.b + L.size:], autojunk=False).get_matching_blocks() if x.size]
    def far(x, y):   # x the lone block, y its neighbour inward
        ga, gb = abs(x.a - y.a) - (y.size if y.a < x.a else x.size), abs(x.b - y.b) - (y.size if y.b < x.b else x.size)
        return ga > 8 or gb > 8 or (len(E[x.a]) <= 3 and (ga > 3 or gb > 3))
    while len(bl) > 1 and bl[0].size == 1 and far(bl[0], bl[1]): bl.pop(0)
    while len(bl) > 1 and bl[-1].size == 1 and far(bl[-1], bl[-2]): bl.pop()
    if not bl: return None
    r1, r2 = e0 + bl[0].a, e0 + bl[-1].a + bl[-1].size; ja, jb = bl[0].b, bl[-1].b + bl[-1].size
    if i1 == 0 and r1 > 0 and i1 < r1: r1, ja = 0, 0
    if i2 == len(T84) and r2 < len(T84): r2, jb = len(T84), len(Rt)
    return r1, r2, text, Rt[ja:jb]


def loose2(reads, before, words, after):
    """loose(), with where the words stand: (the reading's tokens, the index in before+words+after of the first and of the end,
    the reading's text). None as loose()."""
    text = mc.join_lines(reads or ''); Rt = mc.tokens(text); R = [t[0] for t in Rt]
    B, M, Af = ([t[0] for t in mc.tokens(x)] for x in (before, words, after))
    E = B + M + Af; nb, nm = len(B), len(M); m = {}
    for blk in difflib.SequenceMatcher(None, E, R, autojunk=False).get_matching_blocks():
        for k in range(blk.size): m[blk.a + k] = blk.b + k
    left = [i for i in m if i < nb]; right = [i for i in m if i >= nb + nm]
    if (B and not left) or (Af and not right): return None
    el = max(left) + 1 if left else 0; eh = min(right) if right else len(E)
    lo = m[max(left)] + 1 if left else 0; hi = m[min(right)] if right else len(R)
    if hi < lo: return None
    return Rt[lo:hi], el, eh, text


def spellings():
    """{folded word: its spelling in the English editions of the collection, the commonest}: how a word that the two OCRs of 1775
    read (folded) is shown."""
    S = collections.defaultdict(collections.Counter)
    for d in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
        e = os.path.join(ROOT, 'editions', d, 'edition.json'); t = os.path.join(ROOT, 'editions', d, 'text.json')
        if not (os.path.exists(e) and os.path.exists(t)) or json.load(open(e, encoding='utf-8')).get('lang') != 'en': continue
        for u in json.load(open(t, encoding='utf-8'))['units']:
            for x in [u.get('text', '')] + [n.get('text', '') for n in u.get('notes', [])]:
                for m in mc.WORDRE.finditer(x): S[mc.fold(m.group())][m.group() if m.group()[1:].islower() else m.group().lower()] += 1
    out = {}
    for f, c in S.items():
        w, n = c.most_common(1)[0]
        lw = sum(v for k, v in c.items() if k.islower())
        out[f] = w if not w.islower() and n > lw else w.lower()
    return out


def show(ws, SP, cap):
    """Folded words of an OCR reading, spelt as the collection spells them; cap: the first word takes a capital."""
    out = [SP.get(w, w.replace('f', 's') if w not in SP else w) for w in ws]
    if out and cap: out[0] = out[0][:1].upper() + out[0][1:]
    return ' '.join(out)


def override(T84, c, k, src):
    """OVERRIDE[k]: the region of the 1784 words and one edit, the equal words at either end trimmed."""
    w84, w75 = OVERRIDE[k]; r1 = find(T84, w84, c['i1']); r2 = r1 + len(mc.tokens(w84)); Rt = mc.tokens(w75)
    x0, y0, x1, y1 = r1, 0, r2, len(Rt)
    while x0 < x1 and y0 < y1 and T84[x0][0] == Rt[y0][0]: x0 += 1; y0 += 1
    while x1 > x0 and y1 > y0 and T84[x1 - 1][0] == Rt[y1 - 1][0]: x1 -= 1; y1 -= 1
    return r1, r2, [{'i1': x0, 'i2': x1, 'w': [t[0] for t in Rt[y0:y1]], 'disp': w75[Rt[y0][1]:Rt[y1 - 1][2]] if y1 > y0 else '',
                     'src': src, 'key': k}]


def collect_edits():
    V, Ws, A, units = setup(); U = {u['id']: u for u in units}; order = {u['id']: n for n, u in enumerate(units)}
    P = json.load(open(os.path.join(RD, 'places.json'), encoding='utf-8')); C = {c['key']: c for c in P['places']}
    S1 = outputs(os.path.join(RD, 'out'), 's'); O1 = outputs(os.path.join(RD, 'out'), 'o'); O2 = outputs(os.path.join(R2, 'out'), 'c')
    v1 = verdicts1(P, V, U); SP = spellings()
    TK = {}
    def toks(uid, p):
        if (uid, p) not in TK: TK[(uid, p)] = mc.tokens(part_text(U[uid], p))
        return TK[(uid, p)]
    edits = []; regions = []; unread = []; log = collections.Counter(); used = collections.Counter()
    def region(prio, uid, p, r1, r2, key): regions.append((PRIO[prio], uid, p, r1, r2, key))
    # 1. the readings made in the write step
    for uid, p, start, text, lf in HAND:
        T84 = toks(uid, p); r1 = find(T84, start) if start else 0
        Rt = mc.tokens(text); r2 = len(T84)
        for e in region_edits(T84, r1, r2, text, Rt, 'hand', uid): e['leaf'] = ('G75', lf); edits.append(e)
        region('hand', uid, p, r1, r2, uid); used['hand'] += 1
    # 2. round 2, Claude Opus: the place and its neighbours, as far as the copy goes
    for k, x in sorted(O2.items()):
        c = C.get(k)
        if c is None or k in HAND_KEYS: continue
        T84 = toks(c['unit'], c['part'])
        if k in OVERRIDE: r1, r2, es = override(T84, c, k, 'opus2')
        else:
            g = region_of(T84, c['i1'], c['i2'], x['reads1775'])
            if g is None: unread.append(k); continue
            r1, r2, text, Rt = g
            es = region_edits(T84, r1, r2, text, Rt, 'opus2', k)
            if not (r1 <= c['i1'] and c['i2'] <= r2) and c['i2'] > c['i1']: log['opus2: place outside the copy ' + k] += 1
        edits += es; region('opus2', c['unit'], c['part'], r1, r2, k); used['opus2'] += 1
    # 3. round 1, Claude Opus (the blind sample): the place and its neighbours, as far as the copy goes
    for k, x in sorted(O1.items()):
        c = C.get(k)
        if c is None: continue
        T84 = toks(c['unit'], c['part'])
        if k in OVERRIDE: r1, r2, es = override(T84, c, k, 'opus1')
        else:
            g = region_of(T84, c['i1'], c['i2'], x['reads1775'])
            if g is None or not (g[0] <= c['i1'] and c['i2'] <= g[1]): log['opus1: place outside the copy ' + k] += 1; continue
            r1, r2, text, Rt = g; es = region_edits(T84, r1, r2, text, Rt, 'opus1', k)
        edits += es; region('opus1', c['unit'], c['part'], r1, r2, k); used['opus1'] += 1
    # 4. round 1, Claude Sonnet: the words of the place
    for src, R in (('sonnet', S1),):
        for k, x in sorted(R.items()):
            c = C.get(k)
            if c is None or (c['unit'], c['part']) in ENDED and c['i1'] >= find(toks(c['unit'], c['part']), ENDED[(c['unit'], c['part'])]): continue
            if src == 'sonnet' and (v1.get(k, ('',))[0] != 'words' and not ended(c)): continue
            T = part_text(U[c['unit']], c['part']); T84 = toks(c['unit'], c['part'])
            before, words, after = context(T, c['i1'], c['i2'])
            g = loose2(x['reads1775'], before, words, after)
            if g is None: log['%s: not placed %s' % (src, k)] += 1; continue
            Rt, el, eh, text = g; base = c['i1'] - len(mc.tokens(before))
            r1, r2 = base + el, base + eh
            edits += region_edits(T84, r1, r2, text, Rt, src, k); region(src, c['unit'], c['part'], r1, r2, k); used[src] += 1
    # the short notes that round 1 found in 1775: the whole note against the reader's copy (its mark left out)
    nr = {x['key']: x for x in P['absent'] if 'key' in x}
    for k in sorted(NOTES_PRESENT):
        x = nr[k]; T84 = toks(x['unit'], x['part'])
        text = re.sub(r'^\(\s*[a-z]\s*\)\s*', '', mc.join_lines(S1[k]['reads1775']).strip()); Rt = mc.tokens(text)
        for e in region_edits(T84, 0, len(T84), text, Rt, 'sonnet', k): e['unit'], e['part'] = x['unit'], x['part']; edits.append(e)
        region('sonnet', x['unit'], x['part'], 0, len(T84), k); used['sonnet notes'] += 1
    # 5. the script: the reading the two OCRs agree on (or one OCR and one of 1777)
    for c in P['places']:
        if c['class'] != 'agree': continue
        if (c['unit'], c['part']) in ENDED and c['i1'] >= find(toks(c['unit'], c['part']), ENDED[(c['unit'], c['part'])]): continue
        T84 = toks(c['unit'], c['part'])
        for i1, i2, j1, j2 in merged(c['tt'], c['cons']):
            cap = i2 > i1 and part_text(U[c['unit']], c['part'])[T84[c['i1'] + i1][1]].isupper()
            edits.append({'i1': c['i1'] + i1, 'i2': c['i1'] + i2, 'w': c['cons'][j1:j2], 'disp': show(c['cons'][j1:j2], SP, cap),
                          'src': 'script', 'key': c['key']})
        region('script', c['unit'], c['part'], c['i1'], c['i2'], c['key']); used['script'] += 1
    # the places nobody read
    seen = {r[5] for r in regions}
    for c in P['places']:
        if c['class'] == 'read' and c['key'] not in seen and not ((c['unit'], c['part']) in ENDED and c['i1'] >= find(toks(c['unit'], c['part']), ENDED[(c['unit'], c['part'])])):
            if c['key'] not in HAND_KEYS: unread.append(c['key'])
    # a reading of higher priority sets aside those of lower priority in the words it covers; the same edit twice is one
    byp = collections.defaultdict(list)
    for r in regions: byp[(r[1], r[2])].append(r)
    keep = []; gone = []
    ins = set()   # the points where a reading adds words: (unit, part, index, priority)
    for e in edits:
        if 'unit' not in e:
            c = C.get(e['key']); e['unit'], e['part'] = (c['unit'], c['part']) if c else next((h[0], h[1]) for h in HAND if h[0] == e['key'])
        uid, p = e['unit'], e['part']
        if e['i1'] == e['i2']: ins.add((uid, p, e['i1'], PRIO[e['src']]))
        if e['i1'] < e['i2']: ins.add((uid, p, e['i1'], PRIO[e['src']])); ins.add((uid, p, e['i2'], PRIO[e['src']]))
    for e in edits:
        uid, p = e['unit'], e['part']
        pr = PRIO[e['src']]
        def covers(r):
            if r[0] <= pr: return False
            if e['i1'] == e['i2']: return r[3] < e['i1'] < r[4] or r[3] == r[4] == e['i1'] or (uid, p, e['i1'], r[0]) in ins and r[3] <= e['i1'] <= r[4]
            return e['i1'] < r[4] and r[3] < e['i2']
        if any(covers(r) for r in byp[(uid, p)]): gone.append(e); continue
        keep.append(e)
    final = {}
    for e in sorted(keep, key=lambda e: -PRIO[e['src']]):
        k = (e['unit'], e['part'], e['i1'], e['i2'], tuple(e['w']))
        if k not in final: final[k] = e
    edits = sorted(final.values(), key=lambda e: (order[e['unit']], e['part'], e['i1'], e['i2']))
    # two edits of one priority that overlap: the one of the reading whose place it is
    clash = [(x['key'], y['key']) for x, y in zip(edits, edits[1:]) if (x['unit'], x['part']) == (y['unit'], y['part']) and
             (y['i1'] < x['i2'] or (x['i1'] == x['i2'] == y['i1']) or (y['i1'] == y['i2'] == x['i2'] and x['i1'] == x['i2']))]
    return V, Ws, A, units, U, P, C, S1, O2, edits, unread, log, used, gone, clash


def cmd_write_dry():
    V, Ws, A, units, U, P, C, S1, O2, edits, unread, log, used, gone, clash = collect_edits()
    print('edits', len(edits), collections.Counter(e['src'] for e in edits), 'used', dict(used))
    print('set aside', len(gone), collections.Counter(e['src'] for e in gone))
    print('unread', unread); print('log', dict(log)); print('clash', clash)
    for e in edits:
        if e['src'] in ('hand', 'opus2', 'opus1'):
            T84 = mc.tokens(part_text(U[e['unit']], e['part'])); t = part_text(U[e['unit']], e['part'])
            a = T84[e['i1']][1] if e['i1'] < len(T84) else len(t); b = T84[e['i2'] - 1][2] if e['i2'] > e['i1'] else a
            print(e['src'], e['key'], e['unit'], e['part'], '| 1784:', t[a:b][:120], '| 1775:', e['disp'][:160])

def pages_of(Wk, win=6):
    """leaf -> printed page of a copy of 1775: the offset leaf - page that most running heads within six leaves give (at least
    two, and half of those near; and the median of the offsets within eight leaves); a gap between two leaves of the same offset takes that offset. mil_collate's page_numbers
    takes a cluster of misread heads for an offset; this asks for a majority. Leaves without a page are named by their leaf."""
    got = {}
    for lf, t in Wk.head.items():
        ns = [int(n) for n in re.findall(r'\b(\d{1,3})\b', t)]
        if len(ns) == 1 and ns[0] > 0: got[lf] = ns[0]
    off = {}
    for lf in range(len(Wk.leaves)):
        near = [k - got[k] for k in got if abs(k - lf) <= win]
        if not near: continue
        o, n = collections.Counter(near).most_common(1)[0]
        if n >= 2 and n * 2 >= len(near) and lf - o >= 1: off[lf] = o
    # an offset that differs from the median of the offsets within eight leaves is a misread: dropped
    off = {lf: o for lf, o in off.items() if o == sorted(off[k] for k in off if abs(k - lf) <= 8)[len([k for k in off if abs(k - lf) <= 8]) // 2]}
    ks = sorted(off)   # pages rise with the leaves: a leaf whose page is out of step with both neighbours is dropped
    pg = {lf: lf - off[lf] for lf in ks}
    bad = {b for a, b, c in zip(ks, ks[1:], ks[2:]) if not (pg[a] < pg[b] < pg[c]) and pg[a] < pg[c]}
    off = {lf: o for lf, o in off.items() if lf not in bad}
    ks = sorted(off)
    for a, b in zip(ks, ks[1:]):
        if b - a > 1 and off[a] == off[b]:
            for lf in range(a + 1, b): off[lf] = off[a]
    return {lf: lf - o for lf, o in off.items()}

def dated(Ws, OW, A, V, T, uid, p, a, b, w75):
    """How each print between reads where the text has tokens a..b and 1775 has w75 (folded): {print: '84', '75' or None}, by
    its OCR between the nearest words it shares with the text: the words of one of the two, or letters far nearer one (a share
    of 0.85 or more of the letters in common, 0.1 more than the other's)."""
    out = {}
    close = lambda x, y: difflib.SequenceMatcher(None, ''.join(x), ''.join(y), autojunk=False).ratio()
    for k in MIDS:
        a2, b2, s2 = widen(T, A.get((uid, p, k)), a, b)
        r = reading(Ws, OW, k, uid, p, s2)
        if r is None: out[k] = None; continue
        r = r[0]; t84 = T[a2:b2]; t75 = T[a2:a] + list(w75) + T[b:b2]
        if t84 == t75: out[k] = None; continue
        r84, r75 = close(r, t84), close(r, t75)
        if r == t84 or (r != t75 and r84 >= 0.85 and r84 - r75 >= 0.1): out[k] = '84'
        elif r == t75 or (r75 >= 0.85 and r75 - r84 >= 0.1): out[k] = '75'
        else: out[k] = None
    return out


def when(d):
    """The dating of a change from the readings of the prints between: (when, sentence)."""
    a, b = d.get('F77'), d.get('A77')
    t77 = a if (a == b or b is None) else (b if a is None else None); t81 = d.get('F81')
    if t77 == '84' and t81 != '75': w = 'in 1777'
    elif t81 == '84' and t77 == '75': w = 'in 1781'
    elif t81 == '84' and t77 is None: w = 'by 1781'
    elif t81 == '75' and t77 != '84': w = 'in 1784'
    elif t77 == '75': w = 'after 1777'
    else: w = 'after 1775'
    say = lambda t: 'as 1784' if t == '84' else 'as 1775' if t == '75' else 'not decided'
    return w, 'Dated by the OCR: 1777 %s, 1781 %s.' % (say(t77), say(t81))


def when_present(inn):
    """The dating of a part 1775 lacks, from whether each print has it ({print: bool}; a False counts only where all three
    copies of 1784 are found to have the part, the test being otherwise too weak for it)."""
    sure = all(inn[k] for k in CONTROLS)
    t77 = inn['F77'] or inn['A77']; t81 = inn['F81']
    if t77: w = 'in 1777'
    elif t81: w = 'in 1781' if sure else 'by 1781'
    elif sure: w = 'in 1784'
    else: w = 'after 1775'
    yn = lambda x: 'has it' if x else ('lacks it' if sure else 'not decided')
    return w, 'By the OCR, 1777 %s, 1781 %s.' % (yn(t77), yn(t81))


def cmd_write():
    V, Ws, A, units, U, P, C, S1, O2, edits, unread, log, used, gone, clash = collect_edits()
    assert not clash and not unread, (clash, unread)
    order = {u['id']: n for n, u in enumerate(units)}
    OW = {k: Owner(A, k) for k in MIDS}
    pn = {k: pages_of(Ws[k]) for k in FIRST}
    def leaf(uid, p, a, b):
        """{copy: leaf} where tokens a..b of a part stand in each copy of 1775 (by the alignment, the nearest matched words)."""
        out = {}
        for k in ('G75', 'F75'):
            al = A.get((uid, p, k))
            for w in (6, 20, 60):
                got = mc.near(al, a, max(b, a + 1), w) if al else None
                if got: out[k] = Ws[k].place(got[0])[0][0]; break
        return out or None
    def where(kl):
        """(pages, link): the page from the film where its heads give one (its OCR reads them better), else from the Google
        copy; the link to the Google copy where the place is found in it."""
        if not kl: return '1775', None
        if isinstance(kl, tuple): kl = {kl[0]: kl[1]}
        n = next((pn[k].get(kl[k]) for k in ('F75', 'G75') if k in kl and pn[k].get(kl[k])), None)
        k = 'G75' if 'G75' in kl else 'F75'; lf = kl[k]
        name = {'F75': 'film', 'G75': 'Google copy'}[k]
        return ('1775, p. %s' % n if n else '1775, leaf %d of the %s' % (lf, name)), LINK.format(item=PRINTS[k][0], leaf=lf)
    items = []; stats = collections.Counter()
    def add(it, kl, o, pages=None):
        pg, ln = where(kl)
        it['otherPages'] = pages or pg
        if ln: it['otherLink'] = ln
        it['_o'] = o; items.append(it)
    # the edits
    for e in edits:
        uid, p = e['unit'], e['part']; text = part_text(U[uid], p); TT = mc.tokens(text); T = [t[0] for t in TT]
        i1, i2, w, disp = e['i1'], e['i2'], list(e['w']), e['disp']
        # a hyphened compound whose first half 1775 lacks ("re-union"): the compound changed
        if i2 > i1 and not w and i2 < len(TT) and text[TT[i2 - 1][2]:TT[i2][1]] == '-':
            w = [T[i2]]; disp = text[TT[i2][1]:TT[i2][2]]; i2 += 1
        kl = leaf(uid, p, i1, i2) or e.get('leaf')
        wn, say = when(dated(Ws, OW, A, V, T, uid, p, i1, i2, w))
        pg = where(kl)[0]; at = ' (%s)' % pg if kl else ''
        it = {'id': '', 'unit': uid, 'placed': True}
        if i2 > i1:
            a, b = TT[i1][1], TT[i2 - 1][2]
            said = '1775: %s' % disp if len(w) <= 12 else '1775 words this passage otherwise'   # a long reading: in the card only
            if w: it.update({'type': 'changed ' + wn, 'content': '%s%s. %s' % (said, at, say), 'passage': text[a:b], 'at': [[p, a, b]], 'otherPassage': disp})
            else: it.update({'type': 'added ' + wn, 'content': 'Not in 1775%s. %s' % (at, say), 'passage': text[a:b], 'at': [[p, a, b]]})
        else:
            a = TT[i1 - 1][2] if i1 > 0 else 0
            it.update({'type': 'dropped ' + wn, 'content': '1775 has these words here%s. %s' % (at, say), 'otherPassage': disp,
                       'otherReadings': [[p, a, (' ' + disp) if i1 > 0 else (disp + ' ')]]})
        it['_src'] = e['src']; add(it, kl, (uid, p, a)); stats[it['type'].split()[0]] += 1
    # the parts 1775 lacks: whole paragraphs and notes
    nr = {x['key']: x for x in P['absent'] if 'key' in x}
    for x in P['absent']:
        k = x.get('key')
        if k in NOTES_PRESENT: continue
        uid, p = x['unit'], x['part']; text = part_text(U[uid], p)
        if k in NOTE_OTHER:
            kl = leaf(uid, 't', len(mc.tokens(U[uid]['text'])) - 1, len(mc.tokens(U[uid]['text'])))
            it = {'id': '', 'unit': uid, 'placed': True, 'type': 'changed after 1775',
                  'content': '1775 has another note here: %s (%s).' % (NOTE_OTHER[k], where(kl)[0]),
                  'passage': text, 'at': [[p, 0, len(text)]], 'otherPassage': NOTE_OTHER[k]}
            add(it, kl, (uid, p, 0)); stats['changed'] += 1; continue
        wn, say = when_present(x['in'])
        what = 'the dedication to the King' if uid == 'Ded' else 'the whole paragraph' if p == 't' else 'the whole note'
        it = {'id': '', 'unit': uid, 'placed': True, 'type': 'added ' + wn, 'content': 'Not in 1775: %s. %s' % (what, say),
              'passage': text, 'at': [[p, 0, len(text)]]}
        if p != 't': it['wholeNotes'] = [int(p[1:])]
        kl = None
        if p != 't' and A.get((uid, 't', 'G75')) or A.get((uid, 't', 'F75')):
            n = len(mc.tokens(U[uid]['text'])); kl = leaf(uid, 't', 0, n)
        if kl: it['content'] = 'Not in 1775: %s (%s). %s' % (what, where(kl)[0], say)
        add(it, kl, (uid, p, 0)); stats['added (whole part)'] += 1
    # the end of the note of II.17 ¶ 27 that 1775 lacks
    for (uid, p), phrase in ENDED.items():
        text = part_text(U[uid], p); TT = mc.tokens(text); T = [t[0] for t in TT]; i1 = find(TT, phrase)
        wn, say = when(dated(Ws, OW, A, V, T, uid, p, i1, len(T), []))
        kl = leaf(uid, p, i1 - 3, i1)
        it = {'id': '', 'unit': uid, 'placed': True, 'type': 'added ' + wn,
              'content': 'Not in 1775: the note ends at "particular transactions." (%s). %s' % (where(kl)[0], say),
              'passage': text[TT[i1][1]:], 'at': [[p, TT[i1][1], len(text)]]}
        add(it, kl, (uid, p, TT[i1][1])); stats['added'] += 1
    # the passages of 1775 that 1784 drops
    S = {x['key']: x for x in P['stretches']}
    O2s00 = mc.join_lines(re.sub(r'\[leaf \d+\]\s*', '', O2['s00']['reads1775']))
    s03 = mc.join_lines(S1['s03']['reads1775']); s03 = re.sub(r'^NOTE:\s*', '', s03); cut = s03.index(S03_NOTE_END) + len(S03_NOTE_END)
    s0405 = mc.join_lines(S1['s04']['reads1775'].rstrip('|') + S1['s05']['reads1775'])
    s0405 = s0405[:s0405.index(S05_END) + len(S05_END)]
    s06 = mc.join_lines(S1['s06']['reads1775']); s06 = s06[s06.index('An essential'):]
    note22 = ('The Reader may remember that among the Acts of which the Parliament obtained the abolition in the beginning of the '
              'reign of Edward VI. that Act was comprised which had enacted, that the Proclamations of the Crown should have the force '
              'of Law. The Parliament who had passed that Act, seemed to have done at that time, what the Danish Nation did a century '
              'afterwards.')   # read from the image in the write step (G75 leaf 430, p. 422)
    def gone_when(txt):
        T = [t[0] for t in mc.tokens(txt)]
        has = {k: ngram_share(T, Ws[k]) >= 0.33 for k in MIDS}
        t77 = has['F77'] or has['A77']
        w = 'in 1784' if has['F81'] else ('in 1781' if t77 else 'in 1777')
        yn = lambda x: 'has it' if x else 'lacks it'
        return w, 'By the OCR, 1777 %s, 1781 %s.' % (yn(t77), yn(has['F81']))
    def lf_of(key, last=False):
        return {kk: v[-1 if last else 0] for kk, v in S[key]['leaves'].items() if v} or None
    drops = [
        ('B1.3.8', 'note', O2s00, ('G75', 61), '1775 has a note to this paragraph, which 1784 drops; Book II, chapter XX takes up its argument'),
        ('B2.17.28', 'note', s03[:cut], lf_of('s03'), '1775 has another note here, which 1784 drops'),
        ('B2.17.28', 'text', s03[cut:].strip() + S03_END, lf_of('s03', True), '1775 goes on here with a paragraph that 1784 drops (where 1784 has ¶¶ 29-43; ¶ 43 takes up its argument)'),
        ('B2.17.50', 'text', s0405, lf_of('s04'), '1775 ends the chapter here with these paragraphs, which 1784 drops (where 1784 has ¶¶ 51-92; ¶¶ 90-92 take up their argument)'),
        ('B2.18.22', 'note', note22, ('G75', 430), '1775 has a note to this paragraph, which 1784 drops'),
    ]
    for uid, kind_, txt, kl, lead in drops:
        wn, say = gone_when(txt)
        pages = '1775, pp. 51-52' if uid == 'B1.3.8' else None
        it = {'id': '', 'unit': uid, 'placed': False, 'type': 'dropped ' + wn, 'content': '%s (%s). %s' % (lead, pages or where(kl)[0], say), 'otherPassage': txt}
        add(it, kl, (uid, 'z', 0), pages); stats['dropped (passage)'] += 1
    text = U['B2.18.16']['text']; wn, say = gone_when(s06); kl = lf_of('s06')
    it = {'id': '', 'unit': 'B2.18.16', 'placed': True, 'type': 'dropped ' + wn, 'content': '1775 has these words here (%s). %s' % (where(kl)[0], say),
          'otherPassage': s06, 'otherReadings': [['t', len(text), ' ' + s06]]}
    add(it, kl, ('B2.18.16', 't', len(text))); stats['dropped (passage)'] += 1
    # the front: the title page and the dedication
    fr = S1['front']['reads1775']; t1 = fr[fr.index('[leaf 0]') + 8:fr.index('[leaf 2]')]; t2 = fr[fr.index('[leaf 2]') + 8:]
    flat = lambda t: re.sub(r'\s+', ' ', re.sub(r'—+', '', t.replace(' / ', ' '))).strip()
    t = U['Tit']['text']
    add({'id': '', 'unit': 'Tit', 'placed': True, 'type': 'changed after 1775',
         'content': 'The title page of 1775 (London: T. Spilsbury, sold by G. Kearsley). The words of the two copies agree.',
         'passage': t, 'at': [['t', 0, len(t)]], 'otherPassage': flat(t1)}, ('G75', 5), ('Tit', 't', 0), '1775, the title page')
    wn, say = gone_when(flat(t2))
    add({'id': '', 'unit': 'Ded', 'placed': False, 'type': 'dropped ' + wn,
         'content': ('1775 is dedicated to Willoughby Bertie, Earl of Abingdon (1775, leaf 2 of the film). %s The two copies of 1775 '
                     'differ in its last lines, a press variant: the film reads "%s", the Google copy "%s" (leaf 7).') % (say, FRONT_FILM, FRONT_GOOGLE),
         'otherPassage': flat(t2)}, ('F75', 2), ('Ded', 'z', 0), '1775, the dedication (leaf 2 of the film, leaf 7 of the Google copy)')
    stats['front'] += 2
    # the two paragraphs 1775 has in Book I, chapter III
    for uid, after in (('B2.20.10', 'I.3 ¶ 7'), ('B2.20.11', 'the paragraph above (II.20 ¶ 10)')):
        n = len(mc.tokens(U[uid]['text'])); kl = leaf(uid, 't', 0, n)
        add({'id': '', 'unit': uid, 'placed': False, 'type': 'moved in 1781',
             'content': ('In 1775 this paragraph stands in Book I, chapter III, after %s (%s). 1777 has it there too; 1781 has it '
                         'here, in the chapter it adds (OCR). Its words are compared where 1775 has them.') % (after, where(kl)[0])},
            kl, (uid, 'z', 0))
        stats['moved'] += 1
    # p0110: the two copies of 1775 differ
    c = C['p0110']; text = part_text(U[c['unit']], c['part']); TT = mc.tokens(text)
    j = next(i for i in range(c['i1'], c['i2'] + 1) if TT[i][0] == 'publico'); a, b = TT[j][1], TT[j][2]
    kl = leaf(c['unit'], c['part'], j, j + 1)
    add({'id': '', 'unit': c['unit'], 'placed': True, 'type': 'copies of 1775 differ',
         'content': 'The film of 1775 reads as 1784; the Google copy reads Publica (%s).' % where(kl)[0],
         'passage': text[a:b], 'at': [[c['part'], a, b]], 'otherPassage': 'Publica (the Google copy)'}, kl, (c['unit'], c['part'], a))
    stats['copies differ'] += 1
    # order, overlaps, ids
    pk = lambda p: (0, 0) if p == 't' else (2, 0) if p == 'z' else (1, int(p[1:]))
    items.sort(key=lambda i: (order[i['_o'][0]], pk(i['_o'][1]), i['_o'][2]))
    sp = collections.defaultdict(list)
    for i in items:
        for p, a, b in i.get('at', []): sp[(i['unit'], p)].append((a, b, i['_src'] if '_src' in i else ''))
    overlap = [(k, x, y) for k, v in sp.items() for x, y in zip(sorted(v), sorted(v)[1:]) if y[0] < x[1]]
    assert not overlap, overlap[:10]
    srcs = collections.Counter(i.pop('_src', 'other') for i in items)
    for n, it in enumerate(items, 1): it['id'] = 'c75.%04d' % n; it.pop('_o')
    types = collections.Counter(i['type'] for i in items)
    L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'changes-1775', 'kind': 'variants',
         'base': 'London 1784, the fourth edition (Lieberman, Liberty Fund 2007)',
         'other': ('London 1775, the first English edition (T. Spilsbury, sold by G. Kearsley), read on two copies: the ECCO film '
                   '(archive.org %s) and the Google copy (%s); dated by London 1777 (%s, %s) and London 1781 (%s)') % (
                       PRINTS['F75'][0], PRINTS['G75'][0], PRINTS['F77'][0], PRINTS['A77'][0], PRINTS['F81'][0]),
         'description': DESCRIPTION, 'items': items}
    with open(LAYER, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, indent=1); f.write('\n')
    PBT = json.load(open(os.path.join(EDD, 'edition.json'), encoding='utf-8'))['viewer']['pageBreak']
    D = mc.mark_data(os.path.join(W, 'data.json'), items, OLD_TITLE, PBT)
    # a note 1775 lacks entire is flagged "added" in data.json (nle.Split reads the flag into wholeNotes; the viewer shows it so)
    whole = {(i['unit'], n) for i in items for n in i.get('wholeNotes', [])}
    for sec in D['sections']:
        for n, nt in enumerate(sec['notes']):
            if (sec['id'], n) in whole: nt['added'] = True
    with open(os.path.join(W, 'data.json'), 'w', encoding='utf-8') as f: json.dump(D, f, ensure_ascii=False, indent=1)
    print('items', len(items), 'by source', dict(srcs)); print('kinds', dict(stats), 'whole notes', len(whole))
    for t, n in sorted(types.items()): print('  %4d  %s' % (n, t))
    print('readings set aside by one of higher priority', len(gone), dict(collections.Counter(e['src'] for e in gone)))


DESCRIPTION = (
    "The readings of De Lolme's first English edition, London 1775, where its words differ from this text (London 1784), each dated "
    "by the editions between where their OCR decides: London 1777 (\"A new edition\") and London 1781 (\"The third edition\"). "
    "The type names the edition that first reads as 1784: \"changed in 1777\" (1777 reads as 1784), \"in 1781\" (1777 as 1775, 1781 as 1784), "
    "\"in 1784\" (1781 as 1775); \"by 1781\" and \"after 1777\" where one of them does not decide, \"after 1775\" where neither does. "
    "Paragraphs and notes that 1775 lacks are items \"added\": the chapters, paragraphs and notes of 1781 and 1784 (the advertisement "
    "and Book I, chapters X-XI, Book II, chapters XIX-XX in 1781; the dedication to the King, the postscript and much of Book II, "
    "chapters XVII and XVIII in 1784). Passages of 1775 that 1784 drops are listed under the paragraph they follow. "
    "Found by a collation of the OCR of each print with this text, part by part (text and each note): where the two OCRs of 1775 "
    "read the same words, other than this text's, the script takes them; the other places, and every place of more than six words, were "
    "read on crops of both copies by Claude Sonnet; Claude Opus checked the readings no OCR supports, the places the crops did not "
    "show, the places at the edge of a part, and a sample. Error measured: of 36 places the script confirms, read blind by Claude Opus, "
    "2 were wrong (5.6%); of the places it confirms at a part's edge, 3 of 14 were wrong, and where 1775 lacks only short words, "
    "4 of 30 (all read again and corrected). Not compared: capitals, punctuation, italics, figures, word division, the chapter "
    "headings and the contents. Not found: places where neither OCR of 1775 differs from this text, and differences the OCR rules "
    "set aside as noise. Misprints of 1775 stay as printed (\"regugular\", \"Poople\"). tools/transcription/dlc_1775.py.")

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'stats': stats()
    elif cmd == 'cands': cmd_cands()
    elif cmd == 'round2': cmd_round2()
    elif cmd == 'writedry': cmd_write_dry()
    elif cmd == 'write': cmd_write()
    else: sys.exit('usage: dlc_1775.py stats|cands|round2|write')
