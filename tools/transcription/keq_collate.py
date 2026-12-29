# keq_collate.py: the readings of the second edition of Kames's Principles of Equity (Edinburgh 1767) against the text of the third
# (Edinburgh 1778), from the keyed text of 1767 (ECCO-TCP K057664.000), for the variants layer of kames-equity-1778.
# Usage: python3 -I tools/transcription/keq_collate.py stats      the collation, counts only
#        python3 -I tools/transcription/keq_collate.py write      work/kames_equity/collation.json and the marks in data.json
# The reading of the doubtful places and of a sample on the page images: tools/transcription/keq_c67read.py prepare.
# Run after keq_data.py (data.json) and keq_variants.py, and before tools/convert_kames_equity.py, which puts the items into
# layers/editions.json after Lobban's and checks them against the marks in data.json.
# Method: that of tools/transcription/kames_collate.py (J03: the Sketches, the Essays, the Criticism, the Law-Tracts), imported as
# it is; what differs for this book is here.
# - The keyed text: its words, notes and headings as kames_collate.Keyed reads them; its title page, contents, errata and index
#   left out, and with them its list of the decisions of the Court of Session quoted (an index; the edition leaves out the index
#   of 1778). The page numbers of its list of the principles founded on are set aside (the list of 1778 has none).
# - Units. Each unit of the edition (its text, then each note) is found in the keyed text by its 5-grams and aligned word by word
#   (kames_collate.Index, opcodes, groups, item: differences two equal words apart or less are one item; spelling and word
#   division only, and words the keyers could not read, are not items). Not items either: a word the keyers gave with a long s
#   where the print has f or the reverse (indesinite, impersect: the same word once s and f are one letter). The Preliminary
#   Discourse and the Notandum Bene are the text of 1767 itself: they are aligned only to take their words of the keyed text,
#   and give no items. Not compared: the title pages, the contents of 1778, 1760 and 1767, and the heading units (their
#   headings are compared as titles).
# - A unit is found where 15 per cent of its words stand in order in the stretch (kames_collate). A unit that stands out of the
#   order of 1778 (below) must also have 30 per cent of its words in order there, or 12 words in runs of five or more:
#   otherwise the stretch shares no more than phrases with it (for the use of his family, the court of session) and the unit
#   is not found. A unit not found is one item, added.
# - Dropped: words of the keyed text that no unit takes are an item of the unit that takes the word before them; the keyed notes
#   called inside them go with them.
# - Order (the rearrangement of 1778): a unit's place in 1767 is where its first aligned word stands in the keyed text. The units
#   whose places run in the order of 1778 are the longest such chain, weighted by words (a weighted longest increasing
#   subsequence; the Discourse and the Notandum Bene left out). A unit off that chain stands elsewhere in 1767: it gets an item
#   "moved in 1778", not placed, that names the 1767 page, the division of 1767 it stands in and the unit of this edition that
#   has the 1767 words just before it. Where two passages changed places, the shorter is the one called moved.
# - Titles: each heading of the edition against the headings of the keyed text near the first words of its first unit, the
#   labels and numbers (CHAP. IV, Section VII) set aside: the heading with most words in common, or, where none has 30 per cent
#   (difflib ratio), the one heading of the same rank (chapter, section, article) within 60 words, if the first unit is in the
#   order of 1778. A change of number alone is not an item: the numbers follow the order.
# - Lobban's items (L..., X...): an item of the collation that falls on the words one of his items marks is listed under its unit
#   (placed false), and the content names his item; a unit not found keeps its mark outside his words.
# - Checks by OCR (kames_collate.Witness): each item is looked up in the djvu OCR of the 1767 film (does the print read as the
#   keyed text?) and of the 1778 films (does the print read as the edition's text?). Where the 1767 OCR reads as 1778 against the
#   keyed text, or the 1778 OCR reads as 1767 against the edition's text, the place is doubtful: it is read on the page image
#   (tools/transcription/keq_c67read.py), and READINGS in that script gives what the print shows, for these places and for a
#   random sample of 50 items. write leaves out the items the page images show to be slips of the keyers, gives the 1767 words
#   as printed where the keyed text has a slip in them, and gives a type of its own to a place where the 1778 print reads as
#   1767 against this edition's text (which stays as it is).
# - Edges: a stray match of one or two words at either end of a unit's alignment, next to five keyed words or more that the unit
#   lacks, is set aside; the unit's words before its first and after its last equal word are aligned with the keyed words next to
#   them that no unit takes. Notes too changed to pair by likeness are paired in order between two paired notes.
import collections, difflib, html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import kames_collate as kc
import mil_collate
from nle import Split, dump, load

ED = 'kames-equity-1778'
W = os.path.join(ROOT, 'work', 'kames_equity')
TCP = os.path.join(W, 'tcp', 'K057664.000.xml')
BIM = 'bim_eighteenth-century_'
F67 = BIM + 'principles-of-equity_kames-henry-home-lord_1767'
F78 = [BIM + 'principles-of-equity-th_kames-henry-home-lord_1778_%d' % k for k in (1, 2)]
OLD = 'reading of 1760 or 1767'   # the layer's otherTitle: the title of the struck-through words in data.json
PREFIX = 'c67'
Y, BASE = '1767', '1778'
SKIP = re.compile(r'^(Tit1|Tit2|Cn|Cn60|Cn67)$')   # not compared (and the heading units)
CLAIM = re.compile(r'^(PD|NB)\.')                  # the text of 1767 itself: takes its words, gives no items
LONG = kc.LONG       # a dropped passage of more words is listed under its unit, not struck through in the text
kc.SKIPDIV = kc.SKIPDIV | {'list_of_decisions'}   # read by kames_collate.Keyed at run time; the module file is not changed
W67 = {'year': Y, 'kind': 'djvu', 'files': ['work/kames_equity/ia/%s_djvu.xml' % F67], 'film': [F67], 'copy': 'the ECCO film'}
W78 = {'year': BASE, 'kind': 'djvu', 'files': ['work/kames_equity/ia/%s_djvu.xml' % f for f in F78], 'film': F78, 'copy': 'the ECCO films'}


def film_url(leaf): return 'https://archive.org/details/%s/page/n%d/mode/1up' % (F67, leaf)


def leaf67(img):
    """The leaf of the 1767 film for an image of the keyed text. The film has two leaves more before the text: the page heads its
    OCR reads give leaf = page + 11 on all 173 pages read, and the keyed text has image = page + 9 on all 373 numbered pages."""
    return img + 2


def where67(tok):
    return 'p. %s' % tok[2] if tok[2] else 'an unnumbered page'


def fsame(a, b):
    """Two runs of words the same once long s and f are one letter (the keyers' indesinite for indefinite)."""
    return len(a) == len(b) and all(kc.fs(x) == kc.fs(y) for x, y in zip(a, b))


# ---------- the keyed text ----------
def keyed():
    K = kc.Keyed([TCP], [''])
    pr = next(h['pos'] for h in K.heads if h['text'].startswith('PRINCIPLES founded on'))
    assert not any(n['pos'] > pr for n in K.notes) and not any(h['pos'] > pr for h in K.heads)
    K.main = K.main[:pr] + [t for t in K.main[pr:] if not re.fullmatch(r'\d+', t[0])]   # the page numbers of the list of principles
    K.paths = paths(K)
    return K


RANK = [(r'^(?:PRINCIPLES OF EQUITY\.\s*)?BOOK\s+([IVX]+)', 0, 'Book %s'), (r'^PART\s+([IVX]+)', 1, 'Part %s'),
        (r'^CHAP\.?\s+([IVX]+)', 2, 'chap. %s'), (r'^SECT(?:ION)?\.?\s+([IVX]+)', 3, 'sect. %s'), (r'^ART(?:ICLE)?\.?\s+([IVX]+)', 4, 'art. %s'),
        (r'^APPENDIX to Chap\. ([IVX]+)', 3, 'appendix to chap. %s'), (r'^CONCLUSION of BOOK ([IVX]+)', 2, 'conclusion of Book %s'),
        (r'^PRELIMINARY DISCOURSE', 0, 'Preliminary Discourse'), (r'^INTRODUCTION', 0, 'Introduction'), (r'^NOTANDUM', 0, 'Notandum Bene'),
        (r'^LETTER to Lord', 0, 'letter to Lord Mansfield'), (r'^PREFACE', 0, 'preface'), (r'^EXPLANATION', 0, 'explanation of Scotch law terms'),
        (r'^PRINCIPLES founded', 0, 'principles founded on in this work')]


def rank(text):
    for rx, lv, lab in RANK:
        m = re.match(rx, text)
        if m: return lv, (lab % m.group(1)) if '%s' in lab else lab
    return None, None


def paths(K):
    """For each heading of the keyed text: the division of 1767 it opens, as a path (Book I, Part I, chap. IV, sect. VII), and its
    words without the label."""
    out = []; cur = {}
    for h in K.heads:
        lv, lab = rank(h['text'])
        if lv is None: continue
        if lv == 0: cur = {}
        cur = {k: v for k, v in cur.items() if k < lv}; cur[lv] = (lab, h['text'])
        if lv >= 2 and 0 not in cur and 1 not in cur: pass
        out.append({'pos': h['pos'], 'path': ', '.join(cur[k][0] for k in sorted(cur)), 'head': h['text'], 'rank': lv, 'page': h['page'], 'img': h['img']})
    return out


def division(K, pos):
    """The division of 1767 that the keyed word pos stands in: (path, its heading)."""
    d = [p for p in K.paths if p['pos'] <= pos]
    return (d[-1]['path'], d[-1]['head']) if d else ('the front matter', '')


# ---------- the collation ----------
def chain(order, starts, words):
    """The units whose 1767 places run in the order of 1778: the weighted longest increasing subsequence."""
    S = [starts[u] for u in order]; Wt = [words[u] for u in order]; n = len(S)
    best = [0] * n; prv = [-1] * n
    for i in range(n):
        best[i] = Wt[i]
        for j in range(i):
            if S[j] < S[i] and best[j] + Wt[i] > best[i]: best[i] = best[j] + Wt[i]; prv[i] = j
    i = max(range(n), key=lambda k: best[k]) if n else -1; out = set()
    while i >= 0: out.add(order[i]); i = prv[i]
    return out


def strength(bw, ow):
    """(share of the words in order, words in equal runs of five or more)."""
    bl = difflib.SequenceMatcher(None, bw, ow, autojunk=False).get_matching_blocks()
    return sum(b.size for b in bl) / max(1, len(bw)), sum(b.size for b in bl if b.size >= 5)


def mkitem(u, part, B, i1, i2, j1, j2, seq, g, cnt, base0=0):
    """kames_collate.item, with the s/f slips of the keyers set aside and the place in the keyed words kept (jj, absolute where
    seq is the main text)."""
    tw = [t[0] for t in seq[j1:j2]]
    if kc.WILD not in tw and all(op[0] == 'replace' and fsame([b[0] for b in B[op[1]:op[2]]], [t[0] for t in seq[op[3]:op[4]]]) for op in g):
        cnt['long s and f'] += 1; return None
    r = kc.item(u, part, B, i1, i2, j1, j2, seq, g, cnt)
    if r: r['jj'] = [j1 + base0, j2 + base0]
    return r


def trim(ops):
    """The alignment of a unit without a stray match at either end: an equal run of one or two words next to five keyed words or
    more that the unit does not have (the end of the paragraph before, the start of the one after) is set aside, with them."""
    ops = list(ops)
    while len(ops) >= 2 and ops[0][0] == 'equal' and ops[0][2] - ops[0][1] <= 2 and ops[1][0] in ('delete', 'replace') \
            and ops[1][4] - ops[1][3] >= 5 and ops[1][4] - ops[1][3] > 2 * (ops[1][2] - ops[1][1]):
        ops = ops[2:]
        while ops and ops[0][0] != 'equal': ops.pop(0)
    while len(ops) >= 2 and ops[-1][0] == 'equal' and ops[-1][2] - ops[-1][1] <= 2 and ops[-2][0] in ('delete', 'replace') \
            and ops[-2][4] - ops[-2][3] >= 5 and ops[-2][4] - ops[-2][3] > 2 * (ops[-2][2] - ops[-2][1]):
        ops = ops[:-2]
        while ops and ops[-1][0] != 'equal': ops.pop()
    return ops


def weak_ok(e, n):
    """An alignment of a unit's edge is kept where 30 per cent of its words are equal, or the edge is of three words or fewer."""
    return n <= 3 or sum(b - a for op, a, b, c, d in e if op == 'equal') >= 0.3 * n


def edges(B, ops, MW, claim, cnt, count=True):
    """The unit's words before its first equal word and after its last, aligned with the keyed words next to them that no unit
    takes (at most ten more than the unit's words there). Where there are none, or the edge has more than three words and fewer
    than 30 per cent of them are equal there, the words are not in 1767 at that place (added). Keyed words beyond the unit's
    first or last word are left to the passages dropped between units."""
    bw = [b[0] for b in B]; out = list(ops)
    i0, j0 = ops[0][1], ops[0][3]
    if i0 > 0:
        g = j0
        while g > 0 and (g - 1) not in claim and j0 - g < i0 + 10: g -= 1
        e = difflib.SequenceMatcher(None, bw[:i0], MW[g:j0], autojunk=False).get_opcodes() if g < j0 else [('insert', 0, i0, 0, 0)]
        e = [(op, a, b, c + g, d + g) for op, a, b, c, d in e]
        if not weak_ok(e, i0): e = [('insert', 0, i0, j0, j0)]
        while e and e[0][0] == 'delete': e.pop(0)
        if e and e[0][0] == 'replace' and e[0][4] - e[0][3] > e[0][2] - e[0][1]:
            op, a, b, c, d = e[0]; e[0] = (op, a, b, d - (b - a), d)
        if e and e[0][0] == 'insert': e[0] = ('insert', e[0][1], e[0][2], e[0][4], e[0][4])
        out = e + out
        if count: cnt['edge words before'] += i0
    i1, j1 = ops[-1][2], ops[-1][4]
    if i1 < len(bw):
        g = j1
        while g < len(MW) and g not in claim and g - j1 < len(bw) - i1 + 10: g += 1
        e = difflib.SequenceMatcher(None, bw[i1:], MW[j1:g], autojunk=False).get_opcodes() if g > j1 else [('insert', 0, len(bw) - i1, 0, 0)]
        e = [(op, a + i1, b + i1, c + j1, d + j1) for op, a, b, c, d in e]
        if not weak_ok(e, len(bw) - i1): e = [('insert', i1, len(bw), j1, j1)]
        while e and e[-1][0] == 'delete': e.pop()
        if e and e[-1][0] == 'replace' and e[-1][4] - e[-1][3] > e[-1][2] - e[-1][1]:
            op, a, b, c, d = e[-1]; e[-1] = (op, a, b, c, c + (b - a))
        if e and e[-1][0] == 'insert': e[-1] = ('insert', e[-1][1], e[-1][2], e[-1][3], e[-1][3])
        out = out + e
        if count: cnt['edge words after'] += len(bw) - i1
    return out


def collate():
    K = keyed(); MW = [t[0] for t in K.main]
    D = load(os.path.join(W, 'data.json')); MAN = load(os.path.join(ROOT, 'editions', ED, 'edition.json'))
    X = Split(D['sections'], kc.head, MAN['viewer']['pageBreak'], OLD); X.starts = {}; X.ends = {}; X.titles = D['titles']
    IX = kc.Index(MW)
    raw = []; cnt = collections.Counter(); claim = {}; used_notes = set(); X.words = {}; X.strength = {}
    # pass 1: the stretch of the keyed text each unit stands in
    AL = {}
    for u in X.units:
        if SKIP.match(u['id']) or u['kind'] == 'heading': continue
        B = kc.base_tokens(u['text'], u.get('para', [])); bw = [b[0] for b in B]; X.words[u['id']] = len(bw)
        r = IX.region(bw, len(MW)) if len(bw) >= 5 else None
        ops = kc.opcodes(bw, MW[r[0]:r[1]]) if r and r[2] >= 2 else []
        eq = sum(i2 - i1 for op, i1, i2, j1, j2 in ops if op == 'equal')
        if not ops or eq < max(5, 0.15 * len(bw)): AL[u['id']] = (B, None); continue
        lo = r[0]; ops = trim([(op, i1, i2, j1 + lo, j2 + lo) for op, i1, i2, j1, j2 in ops])
        if not ops: AL[u['id']] = (B, None); continue
        AL[u['id']] = (B, ops); X.starts[u['id']] = ops[0][3]; X.ends[u['id']] = ops[-1][4]
        X.strength[u['id']] = strength(bw, MW[ops[0][3]:ops[-1][4]])
    order = [u['id'] for u in X.units if u['id'] in X.starts and not CLAIM.match(u['id'])]
    X.chain = chain(order, X.starts, X.words)
    for uid in order:
        sh, runs = X.strength[uid]
        if uid not in X.chain and sh < 0.3 and runs < 12:
            cnt['units out of order sharing phrases only'] += 1
            AL[uid] = (AL[uid][0], None); del X.starts[uid]; del X.ends[uid]
    X.chain = chain([u for u in order if u in X.starts], X.starts, X.words)
    # pass 2: the keyed words each unit takes: first the stretch its first and last equal words bound; then its words before and
    # after that stretch (edges), against the keyed words next to it that no unit takes, in the order of 1767
    def take(uid, B, ops):
        for op, i1, i2, j1, j2 in ops:
            for t in range(j2 - j1):
                if op == 'equal': claim.setdefault(j1 + t, (uid, 't', B[i1 + t][2]))
                else: claim.setdefault(j1 + t, (uid, 't', B[i2 - 1][2] if i2 > i1 else (B[i1 - 1][2] if i1 else 0)))
    for u in X.units:
        if AL.get(u['id'], (0, None))[1]: take(u['id'], *AL[u['id']])
    for uid in sorted([u for u in AL if AL[u][1]], key=lambda u: X.starts[u]):
        B, ops = AL[uid]; ops = edges(B, ops, MW, claim, cnt, not CLAIM.match(uid)); AL[uid] = (B, ops); take(uid, B, ops)
    # pass 3: the items
    for u in X.units:
        if u['id'] not in AL: continue
        B, ops = AL[u['id']]; mine = bool(CLAIM.match(u['id']))
        if ops is None:
            if mine: cnt['1767 units not found'] += 1; continue
            cnt['units not found'] += 1; cnt['words of units not found'] += len(B)
            raw.append({'unit': u['id'], 'part': 't', 'kind': 'added', 'span': [0, len(u['text'])], 'unitWhole': True, 'bi': [0, len(B)]})
            for k, n in enumerate(u.get('notes', [])):
                raw.append({'unit': u['id'], 'part': 'n%d' % k, 'kind': 'note added', 'span': [0, len(n['text'])]})
            continue
        ja, jb = X.starts[u['id']], X.ends[u['id']]
        eq = sum(i2 - i1 for op, i1, i2, j1, j2 in ops if op == 'equal')
        if mine: cnt['1767 units'] += 1; cnt['1767 words'] += len(B); cnt['1767 equal words'] += eq
        else: cnt['units'] += 1; cnt['words'] += len(B); cnt['equal words'] += eq
        if not mine:
            for i1, i2, j1, j2, g in kc.groups(ops):
                raw.append(mkitem(u, 't', B, i1, i2, j1, j2, K.main, g, cnt))
        cand = [k for k, n in enumerate(K.notes) if ja - 3 <= n['pos'] <= jb + 3 and k not in used_notes]
        pairs = []
        NBs = [kc.base_tokens(nt['text']) for nt in u.get('notes', [])]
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
        # notes whose words changed too much to pair them so (Ibid. p. 518. for Abridg. of the law, vol. 3. p. 518.; p. 201. for
        # Vol. 1. p. 395.): between two paired notes, or before the first or after the last, as many notes of 1778 unpaired as
        # notes of 1767 called in the unit are paired in order
        mine_c = [c for c in cand if c not in gotc and (claim.get(K.notes[c]['pos'] - 1) or ('',))[0] == u['id']]
        anchors = sorted(got.items())
        if all(a[1] < b[1] for a, b in zip(anchors, anchors[1:])) and all(K.notes[a[1]]['pos'] <= K.notes[b[1]]['pos'] for a, b in zip(anchors, anchors[1:])):
            bounds = [(-1, -1)] + [(k, K.notes[c]['pos']) for k, c in anchors] + [(len(NBs), float('inf'))]
            for (ka, pa), (kb, pb) in zip(bounds, bounds[1:]):
                bk = [k for k in range(ka + 1, kb) if k not in got]
                bc = sorted([c for c in mine_c if pa < K.notes[c]['pos'] < pb or (pa == pb == K.notes[c]['pos'])], key=lambda c: K.notes[c]['pos'])
                if bk and len(bk) == len(bc):
                    for k, c in zip(bk, bc): got[k] = c; gotc.add(c); cnt['notes paired by order'] += 1
        for k, NB in enumerate(NBs):
            nw = [b[0] for b in NB]
            if k not in got:
                if mine: cnt['1767 notes not found'] += 1; continue
                cnt['notes not found'] += 1
                raw.append({'unit': u['id'], 'part': 'n%d' % k, 'kind': 'note added', 'span': [0, len(u['notes'][k]['text'])]}); continue
            c = got[k]; used_notes.add(c); seq = K.notes[c]['toks']
            if mine: continue
            ops2 = difflib.SequenceMatcher(None, nw, [t[0] for t in seq], autojunk=False).get_opcodes()
            cnt['notes'] += 1
            for i1, i2, j1, j2, g in kc.groups(ops2):
                r = mkitem(u, 'n%d' % k, NB, i1, i2, j1, j2, seq, g, cnt)
                if r: r['note'] = c
                raw.append(r)
        for c in cand:
            if c in gotc: continue
            n = K.notes[c]; pos = n['pos']
            at = claim.get(pos - 1)
            if not at or at[0] != u['id']: continue
            used_notes.add(c)
            if mine: continue
            cnt['notes dropped'] += 1
            raw.append({'unit': u['id'], 'part': 't', 'kind': 'note dropped', 'pos': at[2], 'tnote': c, 'ttoks': n['toks'], 'jj': [pos, pos]})
    # words of 1767 no unit takes: dropped later; the notes called inside them go with them
    j = 0
    while j < len(MW):
        if j in claim: j += 1; continue
        k = j
        while k < len(MW) and k not in claim: k += 1
        prev = claim.get(j - 1)
        if prev and not CLAIM.match(prev[0]):
            notes = [c for c, n in enumerate(K.notes) if j < n['pos'] <= k and c not in used_notes]
            used_notes |= set(notes)
            raw.append({'unit': prev[0], 'part': prev[1], 'kind': 'dropped', 'pos': prev[2], 'ttoks': K.main[j:k], 'between': True,
                        'jj': [j, k], 'tnotes': notes})
            cnt['words dropped between units'] += k - j
        elif prev: cnt['words of 1767 not taken, after the Discourse or the Notandum Bene'] += k - j
        else: cnt['words not placed'] += k - j
        j = k
    cnt['notes of 1767 not placed'] = len(K.notes) - len(used_notes)
    X.claim = claim
    raw = notes_moved(K, X, [r for r in raw if r], cnt)
    raw += titles(K, X, cnt)
    return K, X, raw, cnt


def notes_moved(K, X, raw, cnt):
    """A note of this edition not found in its unit's stretch (note added) and a note of 1767 that no unit's note took (note dropped,
    or a note called inside a dropped stretch), with half their words or more in order (difflib ratio 0.5): one note that stands
    elsewhere in 1767. The two items give way to the word differences of the two notes and an item "note moved", not placed."""
    U = {u['id']: u for u in X.units}
    added = [r for r in raw if r['kind'] == 'note added']
    free = [(r, r['tnote']) for r in raw if r['kind'] == 'note dropped'] + [(r, c) for r in raw if r.get('between') for c in r['tnotes']]
    pairs = []
    for a in added:
        nw = [b[0] for b in kc.base_tokens(part_text(U[a['unit']], a['part']))]
        for r, c in free:
            cw = [t[0] for t in K.notes[c]['toks']]
            q = difflib.SequenceMatcher(None, nw, cw, autojunk=False).ratio() if nw and cw else 0
            if q >= 0.5: pairs.append((q, id(a), c, a, r))
    pairs.sort(key=lambda p: -p[0]); done_a = set(); done_c = set(); out = []
    for q, ia, c, a, r in pairs:
        if ia in done_a or c in done_c: continue
        done_a.add(ia); done_c.add(c); cnt['notes moved'] += 1
        u = U[a['unit']]; NB = kc.base_tokens(part_text(u, a['part'])); seq = K.notes[c]['toks']
        for i1, i2, j1, j2, g in kc.groups(difflib.SequenceMatcher(None, [b[0] for b in NB], [t[0] for t in seq], autojunk=False).get_opcodes()):
            it = mkitem(u, a['part'], NB, i1, i2, j1, j2, seq, g, cnt)
            if it: it['note'] = c; out.append(it)
        out.append({'unit': a['unit'], 'part': a['part'], 'kind': 'note moved', 'tnote': c, 'pos67': K.notes[c]['pos'], 'from': r['unit']})
        if r.get('between'): r['tnotes'] = [x for x in r['tnotes'] if x != c]
    return [r for r in raw if not (r['kind'] == 'note added' and id(r) in done_a) and not (r['kind'] == 'note dropped' and r['tnote'] in done_c)] + out


class Elsewhere:
    """The words of this edition (text and notes of every unit compared), to find 1767 words that 1778 has in another place."""
    def __init__(self, X):
        self.words = []; self.where = []
        for u in X.units:
            if SKIP.match(u['id']) or CLAIM.match(u['id']) or u['kind'] == 'heading': continue
            for p in ['t'] + ['n%d' % k for k in range(len(u.get('notes', [])))]:
                for b in kc.base_tokens(part_text(u, p), u.get('para', []) if p == 't' else []):
                    self.words.append(b[0]); self.where.append((u['id'], p))
        self.ix = kc.Index(self.words)

    def find(self, words, not_in=()):
        """(unit, part, words in order) of the stretch of this edition with most of the words, or None."""
        if len(words) < 5: return None
        r = self.ix.region(words, len(self.words))
        if not r or r[2] < 2: return None
        bl = difflib.SequenceMatcher(None, words, self.words[r[0]:r[1]], autojunk=False).get_matching_blocks()
        n = sum(b.size for b in bl)
        at = collections.Counter(self.where[r[0] + b.b + k] for b in bl for k in range(b.size))
        if not at: return None
        (uid, p), _ = at.most_common(1)[0]
        return (uid, p, n) if uid not in not_in else None


NUM = re.compile(r'^(?:(?:appendix to )?(?:chapter|chap|sect|section|part|book|article|art)\.?\s+[ivxlc\d]+[.,]?\s*|appendix\b\.?\s*|'
                 r'principles of equity\.?\s*|conclusion of book [ivx]+\.?\s*)+', re.I)
TRANK = {'book': 0, 'part': 1, 'chapter': 2, 'section': 3, 'article': 4, 'conclusion': 2}


def titles(K, X, cnt):
    """Each heading of the edition against the headings of the keyed text near the first words of its first unit."""
    out = []; X.uncompared = []; heads = {u['id'] for u in X.units if u['kind'] == 'heading'}
    for key, t in X.titles.items():
        first = next((u for u in X.units if u['id'].startswith(key + '.') and u['id'] not in heads and not CLAIM.match(u['id'])
                      and not SKIP.match(u['id'])), None)
        if not first or first['id'] not in X.starts: cnt['titles not compared'] += 1; X.uncompared.append(key); continue
        st = X.starts[first['id']]; k = X.units.index(first)
        prev = max([X.starts[u['id']] for u in X.units[:k] if u['id'] in X.starts and X.starts[u['id']] < st] or [st - 80])
        near = [h for h in K.heads if max(prev, st - 400) < h['pos'] <= st + 60]
        tt = html.unescape(re.sub(r'<[^>]+>', '', t)); tw = [kc.norm(w) for w in kc.WORD.findall(NUM.sub('', tt))]
        best = None
        for h in near:
            hw = [kc.norm(w) for w in kc.WORD.findall(NUM.sub('', h['text']))]
            r = difflib.SequenceMatcher(None, tw, hw, autojunk=False).ratio() if tw and hw else 0
            if hw == tw or (len(hw) == len(tw) and (kc.spell(tw, hw) or fsame(tw, hw))): r = 2
            if not best or r > best[0]: best = (r, h)
        if not best or best[0] < 0.3:
            lv = TRANK.get(tt.split(' ')[0].lower().rstrip('.'))
            same = [h for h in K.heads if abs(h['pos'] - st) <= 60 and rank(h['text'])[0] == lv] if lv is not None else []
            if len(same) == 1 and first['id'] in X.chain: best = (1, same[0])
            else: cnt['titles not compared'] += 1; X.uncompared.append(key); continue
        if best[0] == 2: cnt['titles equal'] += 1; continue
        h = best[1]; cnt['titles changed'] += 1
        out.append({'unit': first['id'], 'part': 't', 'kind': 'title', 'title': tt, 'head': h})
    return out


# ---------- the items ----------
KW = {'changed': 'changed', 'added': 'added', 'dropped': 'dropped', 'note added': 'note added', 'note dropped': 'note dropped',
      'title': 'title changed', 'moved': 'moved', 'note moved': 'note moved'}


def part_text(u, p): return u['text'] if p == 't' else u['notes'][int(p[1:])]['text']


def neighbour(K, X, pos, uid):
    """The unit of this edition that has the 1767 words just before keyed word pos (not uid itself)."""
    j = pos - 1
    while j >= 0:
        c = X.claim.get(j)
        if c and c[0] != uid: return c[0]
        j -= 1
    return None


def describe(K, X, r):
    kind, pk = r['kind'], r['part']
    tok = (r.get('ttoks') or [None])[0] or r.get('near')
    if kind == 'note dropped': tok = K.notes[r['tnote']]['toks'][0] if K.notes[r['tnote']]['toks'] else None
    if kind == 'title': h = r['head']; tok = (None, '', h['page'], False, 0, 0, 0, h['img'])
    if kind == 'moved': tok = K.main[r['pos67']]
    if kind == 'note moved': tok = K.notes[r['tnote']]['toks'][0]
    it = {'placed': True}; src = ''
    if tok:
        src = where67(tok); it['otherPages'] = '%s, %s' % (Y, src); it['otherLink'] = film_url(leaf67(tok[7]))
    other = K.surface(r['ttoks']) if r.get('ttoks') else ''
    for c in r.get('tnotes', []):
        other += ' (note %s %s)' % (K.notes[c]['mark'], K.surface(K.notes[c]['toks']))
    if kind == 'changed':
        it['at'] = [[pk, r['span'][0], r['span'][1]]]; it['otherPassage'] = other
        content = '%s: other words (keyed text, %s).' % (Y, src)
    elif kind == 'added' and r.get('unitWhole'):
        it['at'] = [[pk, r['span'][0], r['span'][1]]]
        content = ('Not found in %s: no passage of the keyed text has 15 per cent of its words in order, or, out of the order of '
                   '%s, 30 per cent or 12 words in runs of five.' % (Y, BASE))
    elif kind == 'added':
        it['at'] = [[pk, r['span'][0], r['span'][1]]]
        content = 'Not in %s (keyed text, %s).' % (Y, src)
    elif kind == 'note added':
        it['at'] = [[pk, r['span'][0], r['span'][1]]]; it['wholeNotes'] = [int(pk[1:])]
        content = 'This note is not in %s.' % Y
    elif kind == 'dropped' and len(r['ttoks']) > LONG:
        it['placed'] = False; it['otherPassage'] = other
        content = '%s has here a passage of %d words that %s drops (keyed text, %s).' % (Y, len(r['ttoks']), BASE, src)
    elif kind == 'dropped':
        it['otherPassage'] = other
        it['otherReadings'] = [[pk, r['pos'], (other + ' ') if r.get('before') else (' ' + other)]]
        content = '%s has these words here (keyed text, %s).' % (Y, src)
    elif kind == 'title':
        it['placed'] = False; it['otherPassage'] = r['head']['text']
        content = '%s heads this division otherwise: %s (keyed text, %s).' % (Y, r['head']['text'], src)
    elif kind == 'moved':
        it['placed'] = False
        path, hd = division(K, r['pos67'])
        nb = neighbour(K, X, r['pos67'], r['unit'])
        content = ('%s has this paragraph in another place: %s, %s%s. There it follows the words that this edition has in %s. %d of '
                   'its %d words stand there in the same order; the differences are the items of this unit.' % (
                       Y, path, src, (' (%s)' % hd) if hd and r['pos67'] >= 0 else '', nb or 'none', r['eq'], r['n']))
        if nb and CLAIM.match(nb): content = content.replace('the words that this edition has in', 'the words of the Discourse that this edition has in')
        it['otherPassage'] = K.surface(K.main[r['pos67']:r['pos67'] + 30]) + ' …'
    elif kind == 'note moved':
        it['placed'] = False; n = K.notes[r['tnote']]
        path, hd = division(K, r['pos67']); nb = neighbour(K, X, r['pos67'] + 1, None)
        it['otherPassage'] = K.surface(n['toks'])
        content = ('%s has this note in another place: note %s, %s, %s, called in the words that this edition has in %s. The '
                   'differences are the items of this note.' % (Y, n['mark'], path, src, nb or 'none'))
    else:   # a note of 1767 that 1778 drops
        n = K.notes[r['tnote']]; other = K.surface(n['toks']); it['otherPassage'] = other
        if len(n['toks']) > LONG: it['placed'] = False
        else: it['otherReadings'] = [['t', r['pos'], ' (note %s %s)' % (n['mark'], other)]]
        content = '%s has a note here, %s (keyed text, %s).' % (Y, n['mark'], src)
    it['type'] = KW[kind] + ' in ' + BASE; it['content'] = content
    return it


def lobban(X):
    """Lobban's items: id -> unit, and per (unit, part) the offsets his marks cover, each with his id."""
    lay = load(os.path.join(ROOT, 'editions', ED, 'layers', 'editions.json'))
    ed = {it['id']: it['unit'] for it in lay['items'] if not it['id'].startswith(PREFIX + '.')}
    cover = collections.defaultdict(dict)
    for vid, ats in X.var_at.items():
        if vid.startswith(PREFIX + '.'): continue
        assert vid in ed, vid
        for p, a, b in ats:
            for q in range(a, b): cover[(ed[vid], p)][q] = vid
    assert not [v for v in list(X.older) + list(X.whole) if not v.startswith(PREFIX + '.')]
    return ed, cover


def check(w, year, key, B, r):
    """What the OCR of a print (year) shows at an item: 'first' (it reads as 1767), 'last' (as this edition) or None. A note or a unit
    not found is looked up by the share of its words in the OCR (five words or more); a passage or note of 1767 that 1778 drops,
    likewise, in the 1767 OCR only; the rest by the OCR's words between the nearest words the place shares with it."""
    kind = r['kind']
    if kind == 'note added' or r.get('unitWhole'):
        if len(B) < 5: return None
        v, _ = w.verdict(key, B, r)
        return None if (year == BASE and v == 'first') else v
    if kind == 'note dropped' or r.get('between') or (kind == 'dropped' and len(r['ttoks']) >= 5):
        if year == BASE: return None
        return 'first' if kc.share(w.O, [t[0] for t in r['ttoks']]) >= 0.5 else None
    return w.verdict(key, B, r)[0]


def build():
    K, X, raw, cnt = collate()
    U = {u['id']: u for u in X.units}; order = {u['id']: i for i, u in enumerate(X.units)}
    ed, cover = lobban(X)
    w67 = kc.Witness(W67); w78 = kc.Witness(W78); E = Elsewhere(X)
    items = []; stat = collections.Counter(); Bc = {}
    # the moved units
    for uid in sorted(set(X.starts) - X.chain - {u for u in X.starts if CLAIM.match(u)}, key=lambda u: order[u]):
        B = kc.base_tokens(U[uid]['text'], U[uid].get('para', []))
        sh, _ = X.strength[uid]
        raw.append({'unit': uid, 'part': 't', 'kind': 'moved', 'pos67': X.starts[uid], 'eq': round(sh * len(B)), 'n': len(B)})
    for r in raw:
        u = U[r['unit']]; pk = r['part']; text = part_text(u, pk); tw = [t[0] for t in r.get('ttoks') or []]
        if r['unit'].startswith('Pr.') and r['kind'] == 'dropped' and all(re.fullmatch(r'\d+', t) for t in tw):
            stat['page numbers of the principles'] += 1; continue
        if r['kind'] == 'dropped' and tw == ['l'] and '£' in text[r['pos']:r['pos'] + 3]:
            stat['L. of the print for the edition\'s £'] += 1; continue
        if (r['unit'], pk) not in Bc: Bc[(r['unit'], pk)] = kc.base_tokens(text, u.get('para', []) if pk == 't' else [])
        B = Bc[(r['unit'], pk)]
        cov = cover.get((r['unit'], pk), {})
        span = r.get('span'); pos = r.get('pos')
        hits = sorted({cov[q] for q in range(span[0], span[1]) if q in cov}) if span else \
            sorted({cov[q] for q in (pos, pos - 1) if q in cov}) if pos is not None else []
        it = describe(K, X, r); it['unit'] = r['unit']
        v67 = v78 = None
        if r['kind'] in ('changed', 'added', 'dropped', 'note added', 'note dropped'):
            v67 = check(w67, Y, (r['unit'], pk), B, r); v78 = check(w78, BASE, (r['unit'], pk), B, r)
        if v67 == 'first': it['content'] += ' The OCR of the 1767 film reads so.'
        if v78 == 'last': it['content'] += ' The OCR of the 1778 film reads as this edition.'
        if r['kind'] in ('dropped', 'note dropped') and len(tw) >= 8:   # 1767 words that 1778 has in another place
            f = E.find(tw)
            if f and f[2] >= 0.5 * len(tw):
                it['type'] = 'moved in ' + BASE
                it['content'] += ' This edition has %d of these %d words, in order, %s.' % (
                    f[2], len(tw), 'elsewhere in this unit' if f[0] == r['unit'] else 'in ' + f[0] + ('' if f[1] == 't' else ', in a note'))
                stat['dropped words found in another place'] += 1
        it['_check'] = {'v67': v67, 'v78': v78}
        it['_raw'] = {k: r[k] for k in ('kind', 'part', 'jj', 'span', 'pos', 'bi', 'note', 'tnote', 'between', 'unitWhole', 'pos67') if k in r}
        if hits:
            if r.get('unitWhole'):
                keep = [q for q in range(span[0], span[1]) if q not in cov]
                it['at'] = [[pk, a, b] for a, b in mil_segments(keep)]
                it['content'] += ' The words of %s are left unmarked here: %s.' % (' and '.join(hits), 'his item' if len(hits) == 1 else 'his items')
                stat['not found, around Lobban\'s marks'] += 1
            else:
                it['placed'] = False
                for k in ('at', 'otherReadings', 'wholeNotes'): it.pop(k, None)
                it['content'] += ' It falls on the words of Lobban\'s item %s, and is listed under the unit.' % ', '.join(hits)
                stat['unplaced on Lobban\'s items'] += 1
        stat[it['type']] += 1
        items.append(it)

    def where(it):
        r = it['_raw']; k = r['kind']
        a = it.get('at') or it.get('otherReadings') or [[r['part'], (r.get('span') or [r.get('pos') or 0])[0]]]
        p = a[0][0]
        return (order[it['unit']], 0 if k in ('moved', 'title') else 1, p != 't', int(p[1:]) if p != 't' else 0, a[0][1], 0 if k == 'note moved' else 1)
    items.sort(key=where)
    for k, it in enumerate(items): it['id'] = '%s.%04d' % (PREFIX, k + 1)
    return K, X, items, cnt, stat, ed


def mil_segments(pos):
    out = []
    for p in pos:
        if out and out[-1][1] == p: out[-1][1] = p + 1
        else: out.append([p, p + 1])
    return out


KEEP = ('id', 'unit', 'type', 'content', 'placed', 'at', 'wholeNotes', 'otherReadings', 'otherPassage', 'otherPages', 'otherLink')


def final(K, X, items, stat):
    """The items as the layer gives them, after the readings of the page images (keq_c67read.READINGS)."""
    import keq_c67read
    out = []
    for it in items:
        rd = keq_c67read.verdict(it)
        if rd == 'keyed slip':
            stat['keyed text wrong (read on the 1767 film)'] += 1; continue
        if rd:
            stat['read on the page images'] += 1
            if 'type' in rd: stat['this edition, not the 1778 print (read on the 1778 film)'] += 1; it['type'] = rd['type']
            if 'otherPassage' in rd:
                stat['1767 words corrected on the film'] += 1; it['otherPassage'] = rd['otherPassage']
                it['otherReadings'] = [[q, a, t.replace(*rd['fix'])] for q, a, t in it.get('otherReadings', [])]
            it['content'] += ' ' + rd['content']
        out.append(it)
    for k, it in enumerate(out): it['id'] = '%s.%04d' % (PREFIX, k + 1)
    return out


def reading(stat):
    """The sentences of the layer description on the readings of the page images."""
    import keq_c67read
    n, ok, fix = keq_c67read.sample_rate(); D = [r for r in keq_c67read.READINGS.values() if r[2].startswith('doubt')]
    both = sum(1 for r in D if 'S' in r[2] and 'O' in r[2])
    return ('Claude Opus read a random sample of %d items, drawn by type, on the page images of the 1767 film: %d of %d stand as '
            'the collation gives them (none false; at 95 per cent confidence, at most about %d per cent of such items are false). '
            'In %d of them the keyed text has a slip in the words of 1767 that does not touch the change (two names, a section sign); '
            'the item gives the words as printed. Items without words '
            'of 1767 (notes added, titles, units not found) were not in the sample. Claude Sonnet read on the page images the %d places '
            'where the OCR of the films disagrees with the keyed text; Claude Opus read %d of them again and agreed on all. %d were '
            'slips of the keyers and are left out; %d are places where the 1778 print reads as 1767 and this edition\'s text differs '
            '(type: this edition, not the 1778 print).' % (
                n, ok, n, round(300 / n), fix, len(D), both, stat.get('keyed text wrong (read on the 1767 film)', 0),
                stat.get('this edition, not the 1778 print (read on the 1778 film)', 0)))


def write():
    K, X, items, cnt, stat, ed = build()
    items = final(K, X, items, stat)
    path = os.path.join(W, 'data.json')
    PB = load(os.path.join(ROOT, 'editions', ED, 'edition.json'))['viewer']['pageBreak']
    lob = [{'id': vid, 'unit': ed[vid], 'at': X.var_at[vid]} for vid in ed if vid in X.var_at]
    texts = [u['text'] for u in X.units]
    D = mil_collate.mark_data(path, lob + [{k: it[k] for k in ('id', 'unit', 'at', 'otherReadings') if k in it} for it in items], OLD, PB)
    whole = collections.defaultdict(set)
    for it in items:
        for k in it.get('wholeNotes', []): whole[it['unit']].add(k)
    for s in D['sections']:
        for k, nt in enumerate(s['notes']):
            nt.pop('added', None)
            if k in whole.get(s['id'], ()): nt['added'] = True
    with open(path, 'w', encoding='utf-8') as f: json.dump(D, f, ensure_ascii=False, indent=1)
    # the marks read back as they were placed; the text and Lobban's marks as they were
    Y = Split(D['sections'], kc.head, PB, OLD)
    assert [u['text'] for u in Y.units] == texts
    for it in lob: assert Y.var_at.get(it['id']) == it['at'], it['id']
    for it in items:
        assert Y.var_at.get(it['id'], []) == it.get('at', []), (it['id'], Y.var_at.get(it['id']), it.get('at'))
        assert Y.older.get(it['id'], []) == it.get('otherReadings', []), it['id']
        assert Y.whole.get(it['id'], []) == it.get('wholeNotes', []), it['id']
    assert set(Y.var_at) | set(Y.older) | set(Y.whole) <= {i['id'] for i in lob + items}
    dump({'description': 'Readings of the second edition (1767) from the keyed text, for the variants layer of %s: '
                         'tools/transcription/keq_collate.py write.' % ED,
          'counts': dict(cnt), 'kept': dict(stat), 'reading': reading(stat), 'items': [{k: it[k] for k in KEEP if k in it} for it in items]},
         os.path.join(W, 'collation.json'))
    dump([dict({k: it[k] for k in ('id', 'unit', 'type', 'otherPassage', 'otherPages', 'otherLink') if k in it}, **{'check': it['_check'], 'raw': it['_raw']})
          for it in items], os.path.join(W, 'c67_places.json'))
    print('items', len(items), dict(stat)); print('  ', dict(cnt))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'stats'
    if cmd == 'write': write()
    if cmd == 'stats':
        K, X, items, cnt, stat, ed = build()
        print(dict(cnt)); print(dict(stat))
        print(collections.Counter((i['_check']['v67'], i['_check']['v78']) for i in items))
        json.dump(items, open(os.path.join(W, 'c67_stats.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
