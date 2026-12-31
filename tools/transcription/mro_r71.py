# The readings of London 1771 (the first edition, Observations concerning the Distinction of Ranks in Society) and of London 1773
# (the second, "greatly enlarged") where they differ from the text of millar-ranks-1806, for the changes layer of the edition.
# Usage: python3 -I tools/transcription/mro_r71.py stats   counts of the collation
#        python3 -I tools/transcription/mro_r71.py plan    what the script settles and what is read
#        python3 -I tools/transcription/mro_r71.py cands   the places, the crops and the batches of the first reading (Claude Sonnet,
#                                                          READ71_PROMPT_MRO.md): work/millar_ranks/r71/, jobs file
#                                                          work/open_problems/readers/millar_ranks_1771.json
#        python3 -I tools/transcription/mro_r71.py apply1  what round 1 read, by block (its outputs work/millar_ranks/r71/out/)
#        python3 -I tools/transcription/mro_r71.py round2  the batches of round 2 (Claude Opus, CHECK71_PROMPT_MRO.md): whole pages
#                                                          for the places round 1 did not find, and a sample of 30 of its readings
#        python3 -I tools/transcription/mro_r71.py write   the layer changes-1771-1779 (with the 179 items of mro_r79.py, which
#                                                          it asserts unchanged), its marks in work/millar_ranks/data.json and the
#                                                          record work/millar_ranks/r71/write.json. Run after mro_data.py and before
#                                                          convert_millar_ranks.py. Do not rerun cands or round2: they write the
#                                                          batches that were read.
# Reader blocks (cands): A word places where the Dublin reprint alone differs or the 1773 copies disagree; B a sample of 20 of the word
# places where the Dublin OCR has no reading and 1773 reads the text (the rest not compared); C places of four words or more; D
# passages of 1771 or 1773 that 1806 lacks whose OCRs do not agree; E samples for the error rates (15 places the script settled, 20 it
# set aside as OCR noise, 5 additions, 5 passages). The Introduction is not read: it is the 1779 rewriting of the Preface, which the
# edition prints as an appendix (P71). Section headings are not compared.
# Witnesses: L71 the ECCO film of London 1771 (its OCR is poor: the film shows the facing page through the paper); D71 the Dublin
# reprint of 1771 (another setting; its OCR is good); L73 the ECCO film of London 1773 and G73 the Michigan copy (Google) of the same
# printing; L79 the ECCO film of London 1779. The OCR of D71, L73, G73 and L79 is aligned word by word with each part of a unit of
# the Ranks (the Introduction and chapters I-VI; the text and each note) as mro_r79.py does (mil_collate.py: s and f one letter,
# accents dropped); a part that is not found whole is aligned sentence by sentence (a revised paragraph keeps some sentences of
# 1771). L71 is placed by leaf: each leaf of the London film is set on the Dublin stream by the 3-grams of words it shares with it.
# What the script settles (two OCRs that agree on real words): the reading of 1773 where its two copies agree; the reading of 1771
# where the Dublin reprint agrees with 1773 (London 1771 is the copy of both). Passages of 1806 that the Dublin reprint does not
# have and that are not found elsewhere in it are added after 1771 (in 1773 where the 1773 copies have them, in 1779 where they do
# not). Passages of the Dublin reprint that no part of 1806 takes are dropped after 1771. The rest is read on crops of the London
# film (and of 1773) by Claude Sonnet (round 1); Claude Opus read whole pages for the places round 1 did not find and checked a
# sample of 30 of its readings (round 2). The write step takes every difference from these sources, the more trusted first (round
# 2, round 1, the script), and drops what the OCR alone may have made (ocr_filter, noisy73, elsewhere).
import collections, difflib, glob, json, os, random, re, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mil_collate as mc
import mhv_early as mh   # weak(), lines_lost(): the OCR rules of the Historical View layer

ROOT = mc.ROOT
W = os.path.join(ROOT, 'work', 'millar_ranks'); R = os.path.join(W, 'r71')
ED = os.path.join(ROOT, 'editions', 'millar-ranks-1806')
IA = os.path.join(W, 'ia')
# witness: (djvu xml, archive.org item, image folder, image prefix)
WIT = {'L71': (os.path.join(IA, 'bim_eighteenth-century_observations-concerning-_millar-john_1771_djvu.xml'),
               'bim_eighteenth-century_observations-concerning-_millar-john_1771', 'img71', 'l71'),
       'D71': (os.path.join(IA, 'bim_eighteenth-century_observations-concerning-_millar-john-professsor_1771_djvu.xml'),
               'bim_eighteenth-century_observations-concerning-_millar-john-professsor_1771', 'imgd71', 'd71'),
       'L73': (os.path.join(IA, 'bim_eighteenth-century_observations-concerning-_millar-john_1773_djvu.xml'),
               'bim_eighteenth-century_observations-concerning-_millar-john_1773', 'img73', 'l73'),
       'G73': (os.path.join(W, 'dl_1773g', 'observationscon00millgoog_djvu.xml'), 'observationscon00millgoog', 'imgg73', 'g73'),
       'L79': (os.path.join(IA, 'bim_eighteenth-century_the-origin-of-the-distin_millar-john_1779_djvu.xml'),
               'bim_eighteenth-century_the-origin-of-the-distin_millar-john_1779', 'img79', 'r79')}
LINK = 'https://archive.org/details/%s/page/n%d/mode/1up'
RANKS = ('Int', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6')
PER = 25     # crops per reader
MINRUN = 4   # a passage of 1806 of this many words or more that 1771 lacks is an addition; shorter ones are places


def load_witnesses(V):
    return {k: mc.Witness(x, item, os.path.join(W, d), p, vocab=V) for k, (x, item, d, p) in WIT.items()}


# ---------- alignment
def align_lo(T, Wk, thr):
    """mil_collate.align with a threshold of its own."""
    r = mc.locate(T, Wk)
    if not r or r[2] < thr: return None
    a0, a1, _ = r
    sm = difflib.SequenceMatcher(None, T, Wk.words[a0:a1], autojunk=False)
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


def sentences(text, tk):
    """Token ranges of the sentences of a part."""
    ends = [m.end() for m in re.finditer(r'[.!?][”’"]?(?=\s)', text)] + [len(text)]
    out = []; i = 0
    for e in ends:
        j = i
        while j < len(tk) and tk[j][1] < e: j += 1
        if j > i: out.append((i, j)); i = j
    if i < len(tk): out.append((i, len(tk)))
    return out


def align_part(T, text, tk, Wk):
    """The alignment of a part with a witness, as mil_collate.align gives it, with how it was found: (share, ops, eq, m, how) or
    None. A part that is not found whole is aligned sentence by sentence."""
    al = align_lo(T, Wk, 0.4)
    if al: return al + ('whole',)
    ops = []; eq = set(); m = {}; got = 0
    for s0, s1 in sentences(text, tk):
        sub = T[s0:s1]
        if len(sub) < 6: continue
        a = align_lo(sub, Wk, 0.5)
        if not a: continue
        got += 1
        ops += [(t, i1 + s0, i2 + s0, j1, j2) for t, i1, i2, j1, j2 in a[1]]
        eq |= {i + s0 for i in a[2]}; m.update({i + s0: j for i, j in a[3].items()})
    if not got: return None
    return len(eq) / max(1, len(T)), ops, eq, m, 'sentences'


def status(al, n):
    """Per text token: 'eq', 'sub' (in a replace), 'del' (the witness has nothing for it), 'na' (not aligned)."""
    st = ['na'] * n
    if not al: return st
    for i in al[2]: st[i] = 'eq'
    for tag, i1, i2, j1, j2 in al[1]:
        for i in range(i1, i2): st[i] = 'sub' if tag == 'replace' else 'del'
    return st


def span_reading(al, i1, i2, n):
    """The witness tokens (j1, j2) that stand for text tokens i1..i2, from the matched words on either side; None where the
    witness is not aligned there."""
    if not al: return None
    m = al[3]
    if i1 > 0 and i1 - 1 in m and i2 < n and i2 in m:
        j1, j2 = m[i1 - 1] + 1, m[i2]
        if j1 <= j2 <= j1 + (i2 - i1) + 60: return j1, j2
        return None
    if i1 == 0 and i2 < n and i2 in m: return max(0, m[i2] - (i2 - i1)), m[i2]
    if i2 == n and i1 > 0 and i1 - 1 in m: return m[i1 - 1] + 1, m[i1 - 1] + 1 + (i2 - i1)
    return None


def clusters(p, keys=('D71', 'L73', 'G73')):
    """Spans of text tokens where any of the witnesses differs from the text, overlapping spans joined: [(i1, i2)]."""
    sp = []
    for k in keys:
        al = p['al'].get(k)
        if not al: continue
        for tag, i1, i2, j1, j2 in al[1]: sp.append((i1, i2))
    sp.sort(); out = []
    for a, b in sp:
        if out and (a < out[-1][1] or a == out[-1][1] == b or (a == out[-1][1] and out[-1][0] == out[-1][1])):
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else: out.append((a, b))
    return out


def collate(Ws):
    TX = json.load(open(os.path.join(ED, 'text.json'), encoding='utf-8'))
    units = [u for u in TX['units'] if u['div'] in RANKS]
    parts = []
    for ui, u in enumerate(units):
        near = units[max(0, ui - 2):ui + 3]
        nw = ' | '.join(' '.join(t[0] for t in mc.tokens(n['text'])) for x in near for n in x.get('notes', []))
        for part, text in [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]:
            tk = mc.tokens(text); T = [t[0] for t in tk]
            p = {'unit': u['id'], 'part': part, 'text': text, 'tk': tk, 'T': T, 'al': {}, 'notewords': nw}
            if len(T) >= 6:
                for k in ('D71', 'L73', 'G73', 'L79'): p['al'][k] = align_part(T, text, tk, Ws[k])
            parts.append(p)
    # for a part the Dublin reprint does not have: the last Dublin word matched before it (or the first after it)
    last = None
    for p in parts:
        al = p['al'].get('D71')
        if al and al[3]: last = max(al[3].values())
        else: p['jnear'] = last
    nxt = None
    for p in reversed(parts):
        al = p['al'].get('D71')
        if al and al[3]: nxt = min(al[3].values())
        elif p.get('jnear') is None: p['jnear'] = nxt
    return units, parts


# ---------- London 1771: each leaf of the film on the Dublin stream; the printed pages
def l71_anchors(Ws, V):
    """leaf of L71 -> median index of the D71 stream where its words stand (3-grams of words found once or twice in D71)."""
    L, D = Ws['L71'], Ws['D71']
    ix = collections.defaultdict(list)
    for i in range(len(D.words) - 2): ix[tuple(D.words[i:i + 3])].append(i)
    byleaf = collections.defaultdict(list)
    for t in L.toks: byleaf[t[1]].append(t[0])
    anc = {}
    for lf, ws in byleaf.items():
        hits = []
        for i in range(len(ws) - 2):
            g = tuple(ws[i:i + 3])
            if all(V.get(w, 0) > 0 for w in g) and sum(len(w) for w in g) >= 10:
                js = ix.get(g, [])
                if 1 <= len(js) <= 2: hits += js
        if len(hits) >= 3:
            med = statistics.median(hits); good = sorted(h for h in hits if abs(h - med) < 600)
            if len(good) >= 3: anc[lf] = (good[0], int(statistics.median(good)), good[-1])
    # keep an increasing chain; the duplicate frames 191-192 (pp. 168-169 again) are left out
    out = {}; last = -1
    for lf in sorted(anc):
        if lf in L71_DUP: continue
        if anc[lf][1] > last: out[lf] = anc[lf]; last = anc[lf][1]
    return out


L71_DUP = {191, 192}


def l71_page(lf):
    """The printed page of a leaf of the London film: the Preface (pp. i-xv) on leaves 4-18, the text from leaf 22 (p. 1); leaves
    191 and 192 photograph pp. 168 and 169 a second time (read from the running heads)."""
    if 4 <= lf <= 18: return ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii', 'xiii', 'xiv', 'xv'][lf - 4]
    if 22 <= lf <= 190: return str(lf - 21)
    if lf in L71_DUP: return str(lf - 23)
    if 193 <= lf <= 265: return str(lf - 23)
    return None


def l71_leaf(anc, j):
    """The leaf of the London film that holds D71 stream index j (between the anchors of the leaves around it)."""
    ks = sorted(anc)
    best = None
    for a, b in zip(ks, ks[1:]):
        ja, jb = anc[a][1], anc[b][1]
        if ja <= j <= jb:
            if b - a == 1: return a if j - ja < (jb - ja) / 2 else b
            return a + round((j - ja) / max(1, jb - ja) * (b - a))
    if ks and j < anc[ks[0]][1]: return ks[0]
    return ks[-1] if ks else None


def page73(Ws):
    """leaf -> printed page of the 1773 film (the running heads), the Preface in roman figures."""
    pn = Ws['L73'].page_numbers()
    return {lf: str(n) for lf, n in pn.items() if n >= 1}


# ---------- the readings of a place
def words_of(Wk, r): return Wk.words[r[0]:r[1]] if r else None


def real(ws, V, tt=()):
    """Every word is a word of the collection, or a period spelling of the text's word at the same place."""
    for k, w in enumerate(ws):
        if V.get(w, 0) > 0: continue
        if k < len(tt) and mc.spelling(tt[k], w): continue
        return False
    return True


REFW = set(mc.fold(w) for w in ('chap ver lib cap ibid vol tom vide tacit herodot caes hist voy lett memoires sur de la le les des '
                                   'du et in vita sect art book see also part p pp liv tit leg cod dig hist gener ff').split())
HEADW = [['diftinction', 'of'], ['rankf', 'in', 'fociety'], ['rankf', 'in'], ['in', 'fociety']]


def note_ish(ws, notewords):
    """Words that read as a note: half their 2-grams stand in the notes of 1806 near the place, or a third of them are words of
    references (chap, ver, lib, ibid, vide ...)."""
    if len(ws) < 3: return False
    g = [' '.join(ws[i:i + 2]) for i in range(len(ws) - 1)]
    return sum(x in notewords for x in g) >= 0.5 * len(g) or sum(w in REFW for w in ws) >= 0.3 * len(ws)


def clean(Wk, r, notewords, idx=False):
    """The words of a witness at a place, without what does not belong to the text: the lines of a note (the notes of the films
    run into the text at the foot of a page), lines of garbage (show-through, ornaments), a running head the OCR kept, a
    catchword at the foot of a leaf."""
    if r is None: return None
    j1, j2 = r
    if j2 <= j1: return []
    leaf = lambda j: Wk.toks[j][1] if len(Wk.toks[j]) <= 4 else Wk.toks[j][4]
    line = lambda j: (Wk.toks[j][1], Wk.toks[j][2]) if len(Wk.toks[j]) <= 4 else (Wk.toks[j][4], Wk.toks[j][5])
    lines = collections.OrderedDict()
    for j in range(j1, j2): lines.setdefault(line(j), []).append(j)
    keys = list(lines); drop = set()
    for n, key in enumerate(keys):
        js = lines[key]; ws = [Wk.words[j] for j in js]
        full = [mc.fold(m.group()) for w, _ in Wk.leaves[key[0]][2][key[1]] for m in mc.WORDRE.finditer(w)]
        if sum(V_.get(w, 0) == 0 or len(w) == 1 for w in full) >= 0.5 * max(1, len(full)) and len(full) >= 2: drop.update(js); continue
        if any(full[:len(h)] == h and len(full) <= len(h) + 2 for h in HEADW): drop.update(js); continue
    # blocks of whole lines that read as a note
    n = 0
    while n < len(keys):
        best = None
        for e in range(n + 1, len(keys) + 1):
            ws = [Wk.words[j] for k in keys[n:e] for j in lines[k] if j not in drop]
            if len(ws) >= 3 and note_ish(ws, notewords): best = e
        if best: drop.update(j for k in keys[n:best] for j in lines[k]); n = best
        else: n += 1
    keep = [j for j in range(j1, j2) if j not in drop]
    # a catchword: a word alone on the last line of a leaf, the same as the next word kept, on the next leaf
    out = []
    for x, j in enumerate(keep):
        nx = keep[x + 1] if x + 1 < len(keep) else (j2 if j2 < len(Wk.toks) else None)
        if nx is not None and leaf(nx) > leaf(j) and Wk.words[j] == Wk.words[nx] and len(lines.get(line(j), [j])) == 1: continue
        out.append(j)
    if idx: return out
    return [Wk.words[j] for j in out]


V_ = {}


def vote(seqs, V):
    """One reading from the OCR of two or three witnesses of the same words (folded word lists), or None. Words where all agree
    are taken; where they differ, the word that two give, or the one word of the collection against a word that is none and looks
    like it (an OCR fault). Any other difference leaves the reading open."""
    seqs = [x for x in seqs if x is not None]
    if len(seqs) < 2: return None
    base = seqs[0]; out = list(base)
    alts = [[[w] for w in base]]
    for o in seqs[1:]:
        sm = difflib.SequenceMatcher(None, base, o, autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal': continue
            if tag == 'replace' and i2 - i1 == j2 - j1:
                for k in range(i2 - i1): alts[0][i1 + k].append(o[j1 + k])
            elif ''.join(base[i1:i2]) == ''.join(o[j1:j2]) and i2 > i1:
                for k in range(i1, i2): alts[0][k].append(base[k])   # word division only
            else: return None
    for k, a in enumerate(alts[0]):
        cnt = collections.Counter(a)
        w, n = cnt.most_common(1)[0]
        if n >= 2 and (len(cnt) == 1 or n > len(a) / 2): out[k] = w; continue
        realw = [x for x in cnt if V.get(x, 0) > 0]
        if len(realw) == 1 and all(x == realw[0] or (V.get(x, 0) == 0 and difflib.SequenceMatcher(None, x, realw[0]).ratio() >= 0.6) for x in cnt):
            out[k] = realw[0]; continue
        return None
    return out


def J(ws): return None if ws is None else ''.join(ws)


def agree(a, b, V):
    """Two OCR readings of one passage (folded word lists, five words or more) that agree but for OCR faults: four words in five
    the same, and each difference a word that is no word of the collection (or of one letter) on one side. Returns the merged
    reading (the real word where one side has one), or None."""
    if a is None or b is None or min(len(a), len(b)) < 5: return None
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    same = sum(x.size for x in sm.get_matching_blocks())
    if same < 0.8 * max(len(a), len(b)): return None
    out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal': out += a[i1:i2]; continue
        x, y = a[i1:i2], b[j1:j2]
        if ''.join(x) == ''.join(y): out += x; continue
        bad = lambda ws: all(V.get(w, 0) == 0 or len(w) == 1 for w in ws)
        if x and bad(x) and (not y or not bad(y)) and len(y) <= len(x) + 1: out += y; continue
        if y and bad(y) and (not x or not bad(x)) and len(x) <= len(y) + 1: out += x; continue
        if not x and bad(y): continue
        if not y and bad(x): continue
        return None
    return out


def decide73(c, Ws, V):
    """The reading of 1773 at a place: (words or '=', how). how: 'two' (the copies agree), 'one' (one copy aligned), 'noise' (one
    copy reads the text and the other differs by an OCR fault), 'copy' (one copy reads the text), 'with71' (a copy agrees with
    the Dublin reprint), 'vote' (the OCR words merged, mil vote()), 'conflict', 'na' (neither copy aligned). Words are compared by
    their letters (word division aside)."""
    tt = c['tt']; L = c['ws']['L73']; G = c['ws']['G73']; D = c['ws']['D71']
    jt = J(tt)
    short = c['size'] <= 3
    if L is not None and G is not None:
        if J(L) == J(G): return ('=' if J(L) == jt else L), 'two'
        if J(L) == jt or J(G) == jt: return '=', 'copy'   # two copies of one setting: the copy that reads the text is right
        if D is not None and J(D) in (J(L), J(G)): return D, 'with71'
        if J(D) == jt and not real(L, V, tt) and not real(G, V, tt): return '=', 'noise'   # both copies garbled; the Dublin reprint reads the text
        v = vote([L, G], V) or agree(L, G, V)
        if v is not None: return ('=' if J(v) == jt else v), 'vote'
        if D is not None:
            v = vote([L, G, D], V)
            if v is not None: return ('=' if J(v) == jt else v), 'vote71'
        return None, 'conflict'
    one, k = (L, 'L73') if L is not None else (G, 'G73')
    if one is None: return None, 'na'
    if J(one) == jt: return '=', 'one'
    if D is not None and J(D) == J(one): return one, 'with71'
    if short and mh.weak(tt, one, V, Ws[k], *c['rd'][k]): return '=', 'noise'
    return one, 'one'


def decide71(c, r73, Ws, V):
    """The reading of 1771 from the Dublin reprint: (words or '=', how). how: 'text' (it reads the text), 'with73' (it agrees with
    1773), 'one' (it alone differs: to be read), 'noise' (an OCR fault by rule, the 1773 copies reading the text), 'na'."""
    tt = c['tt']; D = c['ws']['D71']
    if D is None: return None, 'na'
    if J(D) == J(tt): return '=', 'text'
    if isinstance(r73, list):
        if J(D) == J(r73): return D, 'with73'
        v = vote([D, r73], V)
        if v is not None and J(v) == J(r73): return r73, 'with73'
        v = vote([D, c['ws']['L73'], c['ws']['G73']], V)
        if v is not None and J(v) == J(r73): return r73, 'with73'
        v = agree(D, r73, V)
        if v is not None: return v, 'with73'
        for k in ('L73', 'G73'):
            v = agree(D, c['ws'][k], V)
            if v is not None and c['ws'][k] is not None: return v, 'with73'
    elif r73 is None:
        for k in ('L73', 'G73'):
            v = agree(D, c['ws'][k], V)
            if v is not None: return v, 'with73'
    if not D and c['rd'].get('D71') and r73 == '=' and mh.gap_lost(Ws['D71'], c['rd']['D71'][0]): return '=', 'noise'
    if c['size'] <= 3 and r73 == '=':
        if mh.weak(tt, D, V, Ws['D71'], *c['rd']['D71']): return '=', 'noise'
        k = mc.classify(tt, D, V, c['text'], Ws['D71'].original(*c['rd']['D71']), c['part'], c['i1'], c['notewords'], False, True)
        if k != 'read': return '=', 'noise'
    return D, 'one'


def note_like(ws, notewords):
    """Words of the witness that belong to a note of 1806 near the place (the notes of the films run into the text at the page
    foot): half their 3-grams or more stand in the nearby notes."""
    g = [' '.join(ws[i:i + 3]) for i in range(len(ws) - 2)]
    return bool(g) and sum(x in notewords for x in g) >= 0.5 * len(g)


def offsets(p, i1, i2):
    tk = p['tk']
    if i2 > i1: return tk[i1][1], tk[i2 - 1][2]
    a = tk[i1 - 1][2] if i1 > 0 else 0
    return a, a


def ctx(p, i1, i2, k=4):
    tk, text = p['tk'], p['text']
    before = text[tk[max(0, i1 - k)][1]:tk[i1 - 1][2]] if i1 > 0 else ''
    after = text[tk[i2][1]:tk[min(len(tk), i2 + k) - 1][2]] if i2 < len(tk) else ''
    return before, after


def places(parts, Ws, V):
    """The places where 1771 or 1773 differs from the text: runs of 1806 words that 1771 lacks (kind 'added'), word places
    (kind 'words', one to three words on either side) and longer ones (kind 'long'). Each with the readings of the witnesses."""
    out = []
    used = {k: set() for k in ('D71', 'L73', 'G73')}   # witness tokens that a part of 1806 takes
    for p in parts:
        T = p['T']; n = len(T)
        if n < 6: continue
        for k in used:
            al = p['al'].get(k)
            if not al: continue
            used[k].update(al[3].values())
            for tag, i1, i2, j1, j2 in al[1]:
                if tag == 'replace': used[k].update(range(j1, j2))
        st = {k: status(p['al'].get(k), n) for k in ('D71', 'L73', 'G73', 'L79')}
        in71 = [s in ('eq', 'sub') for s in st['D71']]
        in73 = [st['L73'][i] in ('eq', 'sub') or st['G73'][i] in ('eq', 'sub') for i in range(n)]
        # 1. runs of words 1771 lacks
        runs = []; i = 0
        while i < n:
            if in71[i]: i += 1; continue
            j = i
            while j < n and not in71[j]: j += 1
            if j - i >= MINRUN: runs.append((i, j))
            i = j
        inrun = set()
        moved = {}
        for i1, i2 in runs:
            inrun.update(range(i1, i2))
            # a passage that stands elsewhere in 1771 (or 1773) was moved, not added
            if i2 - i1 >= 8:
                for k in ('D71', 'L73', 'G73'):
                    a = align_lo(T[i1:i2], Ws[k], 0.6)
                    if a and not (set(a[3].values()) & used[k]):
                        used[k].update(a[3].values()); moved.setdefault((i1, i2), {})[k] = [min(a[3].values()), max(a[3].values()) + 1]
                        if k == 'D71':
                            for i in range(i1, i2): in71[i] = True
                        else:
                            for i in range(i1, i2): in73[i] = True
        for (i1, i2), mv in moved.items():
            if 'D71' in mv:
                a, b = offsets(p, i1, i2)
                out.append({'kind': 'moved', 'unit': p['unit'], 'part': p['part'], 'i1': i1, 'i2': i2, 'at': [a, b], 'text': p['text'][a:b],
                            'moved': mv, 'in73': in73[i1], 'n': i2 - i1, '_p': p})
        runs = [r for r in runs if 'D71' not in moved.get(r, {})]
        for i1, i2 in runs:
            # split by 1773: the stretches 1773 has and those it lacks
            k = i1
            while k < i2:
                h = in73[k]; e = k
                while e < i2 and in73[e] == h: e += 1
                a, b = offsets(p, k, e)
                out.append({'kind': 'added', 'unit': p['unit'], 'part': p['part'], 'i1': k, 'i2': e, 'at': [a, b], 'text': p['text'][a:b],
                            'in73': h, 'whole': (k, e) == (0, n), 'how71': p['al']['D71'][4] if p['al'].get('D71') else None,
                            'n': e - k, '_p': p})
                k = e
        # 2. places of words
        for i1, i2 in clusters(p):
            if i2 > i1 and all(i in inrun for i in range(i1, i2)): continue
            rd = {k: span_reading(p['al'].get(k), i1, i2, n) for k in ('D71', 'L73', 'G73', 'L79')}
            for k in used:   # the witness words a place takes are not a dropped passage
                if rd[k]: used[k].update(range(*rd[k]))
            tt = T[i1:i2]
            ws = {k: words_of(Ws[k], rd[k]) for k in rd}
            size = max([i2 - i1] + [len(v) for v in ws.values() if v is not None])
            a, b = offsets(p, i1, i2)
            c = {'kind': 'words' if size <= 3 else 'long', 'unit': p['unit'], 'part': p['part'], 'i1': i1, 'i2': i2, 'at': [a, b],
                 'text': p['text'][a:b], 'tt': tt, 'rd': rd, 'size': size, 'notewords': p['notewords'], '_p': p}
            # the notes of the films run into the text at the foot of a page; running heads and catchwords
            c['ws'] = {k: (clean(Ws[k], rd[k], p['notewords']) if p['part'] == 't' else ws[k]) for k in rd}
            c['size'] = max([i2 - i1] + [len(v) for v in c['ws'].values() if v is not None])
            c['kind'] = 'words' if c['size'] <= 3 else 'long'
            r73, h73 = decide73(c, Ws, V)
            r71, h71 = decide71(c, r73, Ws, V)
            if h71 == 'with73' and not isinstance(r73, list): r73, h73 = r71, 'with71'
            c.update({'r73': r73, 'how73': h73, 'r71': r71, 'how71': h71})
            w79 = c['ws']['L79']; c['r79'] = None if w79 is None else ('=' if w79 == tt else w79)
            out.append(c)
    return out, used


def dropped(parts, Ws, V, used, key='D71', minlen=6):
    """Runs of the stream of a witness that no part of 1806 takes: passages that the later text drops. Each is set after the last
    word before it that a part takes. The Preface of 1771 (an appendix of the edition) and the front and back matter are left out."""
    Wk = Ws[key]
    # from the first word of chapter I (the Preface of 1771 is an appendix of the edition; the Introduction of 1806 keeps only
    # some of the Prefaces' words) to the last word a part takes
    c1 = [j for p in parts if p['unit'] == 'C1.1.1' and p['part'] == 't' and p['al'].get(key) for j in p['al'][key][3].values()]
    first = min(c1) if c1 else min(used[key]); last = max(used[key])
    where = {}
    for p in parts:
        al = p['al'].get(key)
        if not al: continue
        for i, j in al[3].items(): where[j] = (p, i)
    out = []; j = first
    while j <= last:
        if j in used[key]: j += 1; continue
        e = j
        while e <= last and e not in used[key]: e += 1
        ws = Wk.words[j:e]
        if len(ws) >= minlen and sum(V.get(w, 0) > 0 and len(w) > 1 for w in ws) >= 0.8 * len(ws):
            k = j - 1
            while k >= 0 and k not in where: k -= 1
            if k >= 0:
                p, i = where[k]
                out.append({'kind': 'dropped', 'wit': key, 'j': [j, e], 'words': ws, 'unit': p['unit'], 'part': p['part'], 'i1': i + 1,
                            'i2': i + 1, 'ocr': Wk.original(j, e), '_p': p})
        j = e
    return out


def cmd_stats():
    V = mc.vocabulary(); V_.update(V); Ws = load_witnesses(V)
    units, parts = collate(Ws)
    P, used = places(parts, Ws, V)
    D = dropped(parts, Ws, V, used, 'D71')
    E = dropped(parts, Ws, V, used, 'L73')
    c = collections.Counter()
    for x in P:
        if x['kind'] == 'added': c[('added', 'in73' if x['in73'] else 'not73', 'whole' if x['whole'] else 'part')] += 1; continue
        if x['kind'] == 'moved': c[('moved', x['n'] >= 20)] += 1; continue
        r71 = 'na' if x['r71'] is None else '=' if x['r71'] == '=' else 'X'
        r73 = 'na' if x['r73'] is None else '=' if x['r73'] == '=' else 'X'
        c[(x['kind'], r71, x['how71'], r73, x['how73'])] += 1
    for k in sorted(c, key=str): print(k, c[k])
    print('dropped D71', len(D), sum(len(x['words']) for x in D), 'L73', len(E), sum(len(x['words']) for x in E))
    for x in D[:15]: print('  D', x['unit'], x['part'], ' '.join(x['words'])[:150])
    for x in E[:10]: print('  E', x['unit'], x['part'], ' '.join(x['words'])[:150])



def l71_settle(c, Ws, anc, words):
    """The London film's OCR at a place: 'X' if it has the Dublin reading with two words of context on either side that match,
    'T' if it has the text's words so, None if it shows neither. words: the reading to test (the Dublin reprint's)."""
    p = c['_p']; T = p['T']; i1, i2 = c['i1'], c['i2']
    L = Ws['L71']; D = Ws['D71']
    j = c['rd']['D71'][0] if c['rd'].get('D71') else None
    if j is None: return None
    lf = l71_leaf(anc, j)
    if lf is None: return None
    toks = [t[0] for t in L.toks if lf - 1 <= t[1] <= lf + 1]
    bef = T[max(0, i1 - 3):i1]; aft = T[i2:i2 + 3]
    def has(mid):
        seq = bef + list(mid) + aft
        n = len(seq)
        if n < 3: return False
        need = list(mid)
        for s in range(0, max(1, len(toks) - n + 1)):
            win = toks[s:s + n + 2]
            sm = difflib.SequenceMatcher(None, seq, win, autojunk=False)
            blocks = sm.get_matching_blocks()
            # the middle must be matched whole and joined to at least two context words on each side
            hit = [b for b in blocks if b.a <= len(bef) and b.a + b.size >= len(bef) + len(need) and b.size >= len(need) + min(2, len(bef)) + min(2, len(aft))]
            if hit: return True
        return False
    hx = has(words); ht = has(c['tt'])
    if hx and not ht: return 'X'
    if ht and not hx: return 'T'
    return None


def l71_index(c):
    """A D71 stream index near a place: its own reading, or the nearest matched word of the part."""
    if c.get('rd', {}).get('D71'): return c['rd']['D71'][0]
    al = c['_p']['al'].get('D71')
    if not al or not al[3]: return c['_p'].get('jnear')
    i = min(al[3], key=lambda i: abs(i - c['i1']))
    return al[3][i]


def l71_has(Ws, anc, T, j):
    """Share of the 3-grams of words T (folded, of real words) that the London film's OCR has on the leaves near D71 index j."""
    lf = l71_leaf(anc, j)
    if lf is None: return None
    ws = [t[0] for t in Ws['L71'].toks if lf - 1 <= t[1] <= lf + 1]
    have = {tuple(ws[i:i + 3]) for i in range(len(ws) - 2)}
    g = [tuple(T[i:i + 3]) for i in range(len(T) - 2)]
    return sum(x in have for x in g) / len(g) if g else None


def settle71(c, Ws, anc, V):
    """For a place where the Dublin reprint alone differs (or is not aligned): what the London film's OCR shows. 'X' its reading is
    the Dublin one, 'T' it is the text's, None not shown."""
    j = l71_index(c)
    if j is None: return None
    c2 = dict(c); c2['rd'] = dict(c['rd'])
    if not c2['rd'].get('D71'):
        c2['rd']['D71'] = (j, j)
    words = c['ws']['D71'] if c['ws'].get('D71') is not None else (c['r73'] if isinstance(c['r73'], list) else None)
    if words is None: words = []
    r = l71_settle(c2, Ws, anc, words)
    if r is None and max(len(words), len(c['tt'])) >= 5:
        # a longer place: the share of its 3-grams (with two words of context) that the London OCR has
        T = c['_p']['T']; bef = T[max(0, c['i1'] - 2):c['i1']]; aft = T[c['i2']:c['i2'] + 2]
        hx = l71_has(Ws, anc, bef + list(words) + aft, j) if words else 0
        ht = l71_has(Ws, anc, bef + list(c['tt']) + aft, j) if c['tt'] else 0
        if hx is not None and ht is not None:
            if hx >= 0.4 and ht <= 0.15: r = 'X'
            elif ht >= 0.4 and hx <= 0.15: r = 'T'
    return r


def plan(P, Ws, V, anc, L79layer):
    """The decision on each place: x['do'] is 'item' (settled by script, an item of the layer), 'none' (no item), or a set of the
    prints to read ('71', '73')."""
    for x in P:
        if x['kind'] == 'added':
            x['do'] = 'item'; continue
        if x['kind'] == 'moved':
            x['do'] = 'item'; continue
        r71, r73, h71, h73 = x['r71'], x['r73'], x['how71'], x['how73']
        need = set()
        if r71 == '=' or (r71 is None and r73 == '='):
            if r71 is None:
                s = settle71(x, Ws, anc, V); x['l71'] = s
                if s != 'T': need.add('71')
            if isinstance(r73, list) and h73 in ('one', 'with71') and r71 == '=' and x['r79'] == '=':
                x['r73'] = '='; x['how73'] = 'one-alone'   # one 1773 copy against the Dublin reprint and 1779: an OCR fault
            elif isinstance(r73, list):
                if h73 in ('two', 'vote') and real(r73, V, x['tt']): pass
                elif real(r73, V, x['tt']) and not (x['size'] <= 3 and x['rd'].get('L73') and mh.weak(x['tt'], x['ws']['L73'] or [], V, Ws['L73'], *x['rd']['L73'])): need.add('73')
                else: x['r73'] = '='; x['how73'] = 'noise'
            x['do'] = need or ('item' if isinstance(x['r73'], list) else 'none')
            continue
        if isinstance(r71, list) and h71 == 'with73':
            x['do'] = 'item'; continue
        # the Dublin reprint alone differs, or is not aligned and 1773 differs
        s = settle71(x, Ws, anc, V); x['l71'] = s
        if s == 'X' and r71 is not None: pass
        elif s == 'T' and r71 is not None: x['r71'] = '='; x['how71'] = 'l71'
        else: need.add('71')
        if not isinstance(r73, list) and r73 != '=': need.add('73')
        x['do'] = need or ('item' if (isinstance(x['r71'], list) or isinstance(x['r73'], list)) else 'none')
    return P


def cmd_plan():
    V = mc.vocabulary(); V_.update(V); Ws = load_witnesses(V)
    units, parts = collate(Ws)
    P, used = places(parts, Ws, V)
    anc = l71_anchors(Ws, V)
    plan(P, Ws, V, anc, None)
    c = collections.Counter(); w = collections.Counter()
    for x in P:
        d = x['do'] if isinstance(x['do'], str) else '+'.join(sorted(x['do']))
        c[(x['kind'], d)] += 1; w[(x['kind'], d)] += x.get('size', x.get('n', 0))
    for k in sorted(c): print(k, c[k], w[k])


# ---------- crops
def l71_offsets(Ws, anc):
    """D71 stream index -> the London page minus the Dublin page at the nearest anchored London leaves (the Dublin reprint follows
    London nearly page for page and line for line, a page or two behind or ahead): a sorted list [(D71 index, offset)]."""
    D = Ws['D71']; pn = D.page_numbers(); out = []
    for lf, (a, m, b) in sorted(anc.items()):
        pl = l71_page(lf); pd = pn.get(D.toks[m][1])
        if pl and pl.isdigit() and pd: out.append((m, int(pl) - pd))
    return out


def l71_span(Ws, anc, offs, j1, j2, ctxw, pad=2):
    """Where the London film has D71 stream tokens j1..j2. Returns (spans, how): spans [(leaf, first line, last line)] of the London
    OCR lines when the London lines can be matched to the Dublin lines around the place (the Dublin reprint follows London line
    for line on most pages) and the crop then holds a word of the context (ctxw: folded words of four letters or more around the
    place); else [(leaf, fraction)]: the London page (the Dublin page and the page offset of the nearest anchored leaves) and the
    height on it where the place stands (the Dublin line on its page), for a crop of half a page."""
    L, D = Ws['L71'], Ws['D71']
    j1 = max(0, min(j1, len(D.toks) - 1)); j2 = max(j1 + 1, min(j2, len(D.toks)))
    dl = D.lines_of(range(j1, j2), 0)
    rows = []
    for lf, lo, hi in dl:
        b = D.body[lf]
        for li in range(lo - 3, hi + 4):
            if li in b: rows.append((lf, li, lo <= li <= hi))
    place = [(dlf, dli) for dlf, dli, inp in rows if inp]
    lf0 = l71_leaf(anc, j1)
    leaves = [x for x in (lf0 - 1, lf0, lf0 + 1, lf0 + 2) if (4 <= x <= 18 or 22 <= x <= 265) and x not in L71_DUP]
    hits = []
    for dlf, dli, inplace in rows:
        t = D.line_text(dlf, dli)
        if len(t) < 15: continue
        best = (0, None)
        for lb in leaves:
            for k in L.body[lb]:
                sm = difflib.SequenceMatcher(None, t, L.line_text(lb, k), autojunk=False)
                if sm.real_quick_ratio() > best[0] and sm.quick_ratio() > best[0]:
                    r = sm.ratio()
                    if r > best[0]: best = (r, (lb, k))
        if best[0] >= 0.55: hits.append((dlf, dli, best[0]) + best[1])
    if hits and place:
        # the shift London line - Dublin line that most hits give (or one good hit)
        sh = collections.Counter((h[0], h[3], h[4] - h[1]) for h in hits)
        (dlf, lb, delta), n = sh.most_common(1)[0]
        if n >= 2 or max(h[2] for h in hits) >= 0.75:
            if n < 2: h = max(hits, key=lambda h: h[2]); dlf, lb, delta = h[0], h[3], h[4] - h[1]
            got = collections.defaultdict(set)
            for pf, pl in place:
                k = pl + delta if pf == dlf else None
                if k is None: continue
                body = L.body[lb]
                if body and body[0] <= k <= body[-1]: got[lb].add(k)
                elif body and k > body[-1] and L.body.get(lb + 1): got[lb + 1].add(L.body[lb + 1][0] + (k - body[-1] - 1))
                elif body and k < body[0] and L.body.get(lb - 1): got[lb - 1].add(L.body[lb - 1][-1] - (body[0] - k - 1))
            if got:
                out = []
                for x in sorted(got):
                    n2 = len(L.leaves[x][2]) - 1
                    lo, hi = max(0, min(got[x]) - pad), min(n2, max(got[x]) + pad)
                    if 0 <= lo <= hi: out.append((x, lo, hi))
                words = {mc.fold(m.group()) for x, lo, hi in out for li in range(lo, hi + 1) for w, _ in L.leaves[x][2][li] for m in mc.WORDRE.finditer(w)}
                if out and words & set(ctxw): return out, 'lines'
    # half a page
    dlf, dli = place[0] if place else (D.toks[j1][1], D.toks[j1][2])
    pd = D.page_numbers().get(dlf)
    off = min(offs, key=lambda o: abs(o[0] - j1))[1] if offs else 0
    lb = None
    if pd and lf0 >= 22:   # the Preface (leaves 4-18) has roman figures: its leaf is the anchored one
        for x in range(22, 266):
            if x not in L71_DUP and l71_page(x) == str(pd + off): lb = x; break
    if lb is None: lb = lf0
    db = D.body[dlf]; frac = (db.index(dli) + 0.5) / max(1, len(db)) if dli in db else 0.5
    return [(lb, frac)], 'page'


def trim(im):
    """A page image cut to its printed area: the rows and columns that hold some dark pixels, without the black edges of the film
    and the empty margins (a PIL image, greyscale)."""
    import numpy as np
    a = np.asarray(im.convert('L')) < 110
    rows = a.mean(axis=1); cols = a.mean(axis=0)
    ry = [i for i, v in enumerate(rows) if 0.004 < v < 0.5]; cx = [i for i, v in enumerate(cols) if 0.004 < v < 0.5]
    if len(ry) < 10 or len(cx) < 10: return im
    pad = 12
    y0, y1 = max(0, ry[0] - pad), min(im.height, ry[-1] + pad); x0, x1 = max(0, cx[0] - pad), min(im.width, cx[-1] + pad)
    if (y1 - y0) < 0.2 * im.height or (x1 - x0) < 0.3 * im.width: return im
    return im.crop((x0, y0, x1, y1))


def page_img(Wk, lf, width=1300):
    from PIL import Image
    im = trim(Image.open(Wk.image(lf)).convert('L'))
    if im.width > width: im = im.resize((width, int(im.height * width / im.width)))
    return im


def half_page(Wk, lf, frac, width=1300):
    """The part of the page image of a leaf from 0.32 above to 0.32 below the height frac of its text (taken as 6 to 96 per cent of
    the image): a PIL image; with the foot or head of the next or previous page where the place is near the end or start of the
    page ([(leaf, image)])."""
    from PIL import Image
    out = []
    def band(x, y0, y1):
        im = trim(Image.open(Wk.image(x)).convert('L'))
        h = im.height; t0, t1 = 0, h
        c = im.crop((0, int(t0 + y0 * (t1 - t0)), im.width, int(t0 + y1 * (t1 - t0))))
        if c.width > width: c = c.resize((width, int(c.height * width / c.width)))
        return c
    if frac < 0.15 and lf - 1 >= 4: out.append((lf - 1, band(lf - 1, 0.8, 1.0)))
    out.append((lf, band(lf, max(0.0, frac - 0.32), min(1.0, frac + 0.32))))
    if frac > 0.85 and lf + 1 <= 268: out.append((lf + 1, band(lf + 1, 0.0, 0.22)))
    return out


def w73_span(Ws, c):
    """The 1773 witness and its token range at a place: its own reading, else the nearest matched words of the part."""
    for k in ('L73', 'G73'):
        r = c['rd'].get(k)
        if r: return k, r
    for k in ('L73', 'G73'):
        al = c['_p']['al'].get(k)
        if al and al[3]:
            i = min(al[3], key=lambda i: abs(i - c['i1'])); j = al[3][i]
            return k, (max(0, j - 2), j + 3)
    return None, None


LAB = {'L71': 'London 1771', 'L73': 'London 1773', 'G73': 'London 1773 (another copy)'}


def passages(parts, Ws, V, used):
    """Passages of 1771 (the Dublin stream) and of 1773 (the London 1773 stream) that no part of 1806 takes, without notes,
    running heads and garbage. Each: wit, j (stream range), words (cleaned), unit, part, i1 (the place after the last word a part
    takes), and how: 'D in73' (1773 has it: share of its words aligned in a 1773 copy 0.8 or more, 'D in73?' 0.5 to 0.8),
    'D not73', 'L only73' (1773 only; 'G' if the other copy has it too), 'L in71' (the 1771 passage again: not listed)."""
    out = []
    TX = json.load(open(os.path.join(ED, 'text.json'), encoding='utf-8'))
    heads = [set(t[0] for t in mc.tokens(v)) for k, v in TX['titles'].items() if k.split('.')[0] in RANKS]
    for key in ('D71', 'L73'):
        for x in dropped(parts, Ws, V, used, key):
            ws = clean(Ws[key], x['j'], x['_p']['notewords'])
            if len(ws) < 6 or note_ish(ws, x['_p']['notewords']): continue
            # a heading of a section (the headings are not compared)
            if len(ws) <= 25 and any(sum(w in h for w in ws) >= 0.5 * len(ws) for h in heads): continue
            x['words'] = ws
            if key == 'D71':
                alk = {k2: align_lo(ws, Ws[k2], 0.5) for k2 in ('L73', 'G73')}
                al = [a for a in alk.values() if a]
                if al:
                    best = max(al, key=lambda a: a[0]); x['share73'] = best[0]
                    x['how'] = 'D in73' if best[0] >= 0.8 else 'D in73?'
                    # the words are settled where the Dublin OCR and a 1773 copy agree but for OCR faults
                    x['merged'] = None
                    for k2, a in alk.items():
                        if a is None: continue
                        j1, j2 = min(a[3].values()), max(a[3].values()) + 1
                        x['merged'] = x['merged'] or agree(ws, clean(Ws[k2], (j1, j2), x['_p']['notewords']), V)
                    if x['how'] == 'D in73' and not x['merged']: x['how'] = 'D in73?'
                else: x['how'] = 'D not73'
            else:
                if align_lo(ws, Ws['D71'], 0.5): continue
                g = align_lo(ws, Ws['G73'], 0.5)
                # without the other copy, a short or garbled run is an OCR misreading of a place (read with the places), not a passage
                if not g and (len(ws) < 10 or sum(V.get(w, 0) > 0 for w in ws) < 0.9 * len(ws)): continue
                x['how'] = 'L only73 G' if g else 'L only73'
                if g:
                    x['g73'] = [min(g[3].values()), max(g[3].values()) + 1]
                    x['merged'] = agree(ws, clean(Ws['G73'], tuple(x['g73']), x['_p']['notewords']), V)
                    if not x['merged']: x['how'] = 'L only73'
            out.append(x)
    return out


def draft(Wk, j1, j2, keep=None):
    """The OCR words of stream tokens j1..j2 (only those of keep, if given), long s as s."""
    if keep is None: t = Wk.original(j1, j2)
    else:
        out = []; seen = set()
        for j in keep:
            tk = Wk.toks[j]
            for k in ((tk[1], tk[2], tk[3]),) + (((tk[4], tk[5], tk[6]),) if len(tk) > 4 else ()):
                if k not in seen: seen.add(k); out.append(Wk.leaves[k[0]][2][k[1]][k[2]][0])
        t = ' '.join(out)
    return re.sub(r'\s+', ' ', t.replace('ſ', 's')).strip()


def fetch(Ws, need):
    """Download the page images (archive.org) that are not on disk yet, retrying on any error, before mil_collate reads them."""
    import subprocess
    from concurrent.futures import ThreadPoolExecutor
    def one(kl):
        k, lf = kl; Wk = Ws[k]
        fn = os.path.join(Wk.imgdir, '%s_n%d.jpg' % (Wk.prefix, lf))
        if os.path.exists(fn) and os.path.getsize(fn) >= 1000: return
        os.makedirs(Wk.imgdir, exist_ok=True)
        url = 'https://archive.org/download/%s/page/n%d_w2000.jpg' % (Wk.item, lf)
        subprocess.run(['curl', '-sfL', '--retry', '6', '--retry-all-errors', '--retry-delay', '2', '-o', fn, url], check=True)
    with ThreadPoolExecutor(4) as ex: list(ex.map(one, sorted(need)))


def save_images(parts, base, width=1300, maxh=1500):
    """parts [(label, PIL image)] packed into JPEG files of at most maxh pixels high (each part no wider than width; a part
    taller than that is cut into pieces that overlap by a line or two), base_1.jpg, base_2.jpg ...: the list of paths. A reader's
    image is scaled down when it is much taller than wide, so a whole page goes in two halves."""
    pieces = []
    for lab, im in parts:
        if im.width > width: im = im.resize((width, int(im.height * width / im.width)))
        if im.height + 40 <= maxh: pieces.append((lab, im)); continue
        n = 0; y = 0; step = maxh - 140
        while y < im.height:
            n += 1
            pieces.append(('%s, part %d' % (lab, n), im.crop((0, y, im.width, min(im.height, y + maxh - 40)))))
            if y + maxh - 40 >= im.height: break
            y += step
    groups = [[]]; h = 0
    for lab, im in pieces:
        if groups[-1] and h + im.height + 40 > maxh: groups.append([]); h = 0
        groups[-1].append((lab, im)); h += im.height + 40
    out = []
    for n, g in enumerate(groups, 1):
        fn = '%s_%d.jpg' % (base, n)
        mc.stack(g, fn, width=width); out.append(fn)
    return out


def batches(items, cap):
    """Items in order, cut into batches of weight cap or less."""
    out = [[]]; w = 0
    for it in items:
        if out[-1] and w + it['_w'] > cap: out.append([]); w = 0
        out[-1].append(it); w += it['_w']
    if len(out) > 1 and sum(it['_w'] for it in out[-1]) < cap / 3:   # a small last batch joins the one before
        last = out.pop(); out[-1] += last
    return out


def cmd_cands():
    for d in ('img', 'in', 'out', 'in2', 'out2'): os.makedirs(os.path.join(R, d), exist_ok=True)
    V = mc.vocabulary(); V_.update(V); Ws = load_witnesses(V)
    units, parts = collate(Ws)
    P, used = places(parts, Ws, V)
    anc = l71_anchors(Ws, V); offs = l71_offsets(Ws, anc)
    plan(P, Ws, V, anc, None)
    PS = passages(parts, Ws, V, used)
    order = {u['id']: n for n, u in enumerate(units)}
    rnd = random.Random(1771)
    todo = []
    def dna(x): return x['ws']['D71'] is None and x['r73'] == '='
    # The Introduction of 1806 is Millar's rewriting (1779) of the Preface of 1771 and 1773; the 1771 Preface is an appendix of the
    # edition (units P71). Its places are not read: the layer points from Int.1, Int.2, Int.15 and Int.16 to the Preface.
    P = [x for x in P if not x['unit'].startswith('Int.')]
    words = [x for x in P if x['kind'] == 'words' and not isinstance(x['do'], str)]
    longs = [x for x in P if x['kind'] == 'long' and not isinstance(x['do'], str)]
    todo += [('A', x) for x in words if not dna(x)]
    B = [x for x in words if dna(x)]
    todo += [('B', x) for x in rnd.sample(B, 20)]
    todo += [('C', x) for x in longs]
    settled = [x for x in P if x['kind'] in ('words', 'long') and x['do'] == 'item' and isinstance(x['r71'], list)]
    noise = [x for x in P if x['kind'] == 'words' and x['how71'] == 'noise' and x['do'] == 'none']
    added = [x for x in P if x['kind'] == 'added' and x['n'] <= 25]
    todo += [('E-settled', x) for x in rnd.sample(settled, 15)]
    todo += [('E-noise', x) for x in rnd.sample(noise, 20)]
    todo += [('E-added', x) for x in rnd.sample(added, 5)]
    PD = [x for x in PS if x['how'] in ('D in73?', 'D not73', 'L only73')]
    PE = rnd.sample([x for x in PS if x['how'] in ('D in73', 'L only73 G')], 5)
    todo += [('D', x) for x in PD] + [('E-passage', x) for x in PE]
    todo.sort(key=lambda bx: (order[bx[1]['unit']], bx[1]['part'] != 't', bx[1]['part'], bx[1]['i1']))
    # page images
    need = set()
    for blk, x in todo:
        if x['kind'] == 'dropped':
            k = x['wit']; j1, j2 = x['j']
            if k == 'L73':
                for i in range(j1, j2): need.update(('L73', lf) for lf, _ in Ws['L73'].place(i))
                continue
            for lf in range(l71_leaf(anc, j1) - 1, l71_leaf(anc, j2) + 2): need.add(('L71', lf))
            continue
        j = l71_index(x)
        if j is not None:
            lf = l71_leaf(anc, j)
            need.update(('L71', y) for y in (lf - 1, lf, lf + 1, lf + 2))
        if x['kind'] != 'added':
            k, r = w73_span(Ws, x)
            if k:
                for i in range(r[0], max(r[1], r[0] + 1)): need.update((k, lf) for lf, _ in Ws[k].place(min(i, len(Ws[k].toks) - 1)))
    need = {(k, lf) for k, lf in need if 0 <= lf < len(Ws[k].leaves) and (k != 'L71' or 4 <= lf <= 268)}
    fetch(Ws, need)
    print('page images', len(need))
    items = []; cands = []; how = collections.Counter()
    for n, (blk, x) in enumerate(todo):
        key = 'q%04d' % (n + 1)
        p = x['_p']
        where = 'text' if p['part'] == 't' else 'footnote %d' % (int(p['part'][1:]) + 1)
        imgs = []
        if x['kind'] == 'dropped':
            k = x['wit']; j1, j2 = x['j']
            if k == 'L73':
                for lf, im in Ws['L73'].crop(range(j1, j2), pad_lines=1): imgs.append(('%s   London 1773   leaf %d' % (key, lf), im))
                found = 'lines'
            else:
                # the first and the last lines of the passage; one strip if both stand on one leaf, else the whole pages
                ws4 = [w for w in x['words'] if len(w) >= 4]
                s1, f1 = l71_span(Ws, anc, offs, j1, min(j2, j1 + 8), ws4[:8], pad=1)
                s2, f2 = l71_span(Ws, anc, offs, max(j1, j2 - 8), j2, ws4[-8:], pad=1)
                found = 'lines' if f1 == f2 == 'lines' else 'page'
                if found == 'lines' and s1[0][0] == s2[-1][0]:
                    lf = s1[0][0]
                    for y, im in Ws['L71'].crop(None, spans=[(lf, s1[0][1], max(s1[0][2], s2[-1][2]))]):
                        imgs.append(('%s   London 1771   leaf %d' % (key, y), im))
                else:
                    a, b = s1[0][0], s2[-1][0]
                    if b < a or b - a > 3: b = a + 1
                    for y in range(a, b + 1):
                        imgs.append(('%s   London 1771   leaf %d (whole page)' % (key, y), page_img(Ws['L71'], y)))
                    found = 'page'
            ws_ = x['words']
            dr = draft(Ws[k], j1, j2, clean(Ws[k], (j1, j2), x['_p']['notewords'], idx=True))
            it = {'key': key, 'kind': 'passage', 'unit': x['unit'], 'where': where, 'images': [], 'print': '1773' if k == 'L73' else '1771',
                  'start': ' '.join(dr.split()[:4]), 'end': ' '.join(dr.split()[-4:]), 'draft': dr}
            it['_w'] = 2 + len(ws_) / 40 + (1 if found != 'lines' else 0)
            cands.append({'key': key, 'block': blk, 'kind': 'passage', 'wit': k, 'j': x['j'], 'unit': x['unit'], 'part': x['part'],
                          'i1': x['i1'], 'how': x['how'], 'words': ws_, 'crop': found})
        else:
            j = l71_index(x)
            if x['kind'] == 'added': jj = (j, j + 1) if j is not None else None
            else: jj = x['rd']['D71'] if x['rd'].get('D71') else ((j, j + 1) if j is not None else None)
            T = p['T']; ctxw = [w for w in T[max(0, x['i1'] - 6):x['i2'] + 6] if len(w) >= 4]
            found = 'none'
            if jj is not None:
                sp, found = l71_span(Ws, anc, offs, jj[0], jj[1], ctxw)
                if found == 'lines':
                    for lf, im in Ws['L71'].crop(None, spans=sp): imgs.append(('%s   London 1771   leaf %d' % (key, lf), im))
                else:
                    for lf, im in half_page(Ws['L71'], *sp[0]): imgs.append(('%s   London 1771   leaf %d' % (key, lf), im))
            read = ['1771']
            if x['kind'] != 'added' and not isinstance(x['do'], str) and '73' in x['do']:
                k, r = w73_span(Ws, x)
                if k:
                    read.append('1773')
                    for lf, im in Ws[k].crop(range(r[0], max(r[1], r[0] + 1)), pad_lines=1):
                        imgs.append(('%s   London 1773   leaf %d' % (key, lf), im))
            b, a = ctx(p, x['i1'], x['i2'])
            it = {'key': key, 'kind': 'place', 'unit': x['unit'], 'where': where, 'images': [], 'before': b, 'words': x['text'], 'after': a,
                  'read': read}
            if x['kind'] == 'long' and x['ws'].get('D71'):
                it['draft'] = draft(Ws['D71'], *x['rd']['D71'])
            it['_w'] = (1.5 if x['kind'] == 'long' else 1) + (0.5 if '1773' in read else 0) + (0.5 if found != 'lines' else 0)
            c = {k2: v for k2, v in x.items() if not k2.startswith('_') and k2 not in ('notewords',)}
            c.update({'key': key, 'block': blk, 'read': read, 'crop': found, 'do': sorted(x['do']) if isinstance(x['do'], set) else x['do']})
            cands.append(c)
        how[(blk, found)] += 1
        if imgs: it['images'] = save_images(imgs, os.path.join(R, 'img', key))
        else: it['note'] = 'no image'
        it['_w'] += 0.5 * max(0, len(it['images']) - 1)
        items.append(it)
    json.dump(cands, open(os.path.join(R, 'cands.json'), 'w'), ensure_ascii=False, indent=0, default=list)
    for k in sorted(how): print(k, how[k])
    bs = batches(items, 30)
    jobs = []
    for n, b in enumerate(bs):
        fi = os.path.join(R, 'in', 'b%02d.json' % n); fo = os.path.join(R, 'out', 'b%02d.json' % n)
        json.dump({'items': [{k: v for k, v in it.items() if k != '_w'} for it in b]}, open(fi, 'w'), ensure_ascii=False, indent=1)
        kinds = collections.Counter(it['kind'] for it in b)
        jobs.append({'task': 'MRO71 b%02d: Millar, Ranks, London 1771 and 1773, read on the page, %d places, %d passages'
                             % (n, kinds['place'], kinds['passage']),
                     'model': 'Claude Sonnet',
                     'prompt': 'Read %s and follow it. Read %s and write %s.' % (os.path.join(ROOT, 'tools', 'transcription', 'READ71_PROMPT_MRO.md'), fi, fo)})
    os.makedirs(os.path.join(ROOT, 'work', 'open_problems', 'readers'), exist_ok=True)
    json.dump(jobs, open(os.path.join(ROOT, 'work', 'open_problems', 'readers', 'millar_ranks_1771.json'), 'w'), ensure_ascii=False, indent=1)
    print('items', len(items), collections.Counter(b for b, _ in todo), 'batches', len(bs))


# ---------- round 1 (Claude Sonnet): what it settles
def load_round1():
    C = {c['key']: c for c in json.load(open(os.path.join(R, 'cands.json'), encoding='utf-8'))}
    IT = {i['key']: i for f in sorted(glob.glob(os.path.join(R, 'in', 'b*.json'))) for i in json.load(open(f, encoding='utf-8'))['items']}
    RD = {x['key']: x for f in sorted(glob.glob(os.path.join(R, 'out', 'b*.json'))) for x in json.load(open(f, encoding='utf-8'))['readings']}
    return C, IT, RD


def place_loose(reads, before, words, after):
    """The words of a reading that stand where the text has `words`, where the reading does not begin with the first word of
    `before` or end with the last word of `after` (1771 words the stretch otherwise): what stands between the last word of
    `before` and the first word of `after` that the reading has. (text, anchors) with anchors 'both', 'before' or 'after'; None if
    neither side is found."""
    s = mc.join_lines(reads)
    Rt = [(mc.fold(m.group()), m.start(), m.end()) for m in mc.WORDRE.finditer(s)]
    B, M, A = ([t[0] for t in mc.tokens(x)] for x in (before, words, after))
    if not Rt: return None
    nb, nm = len(B), len(M)
    sm = difflib.SequenceMatcher(None, B + M + A, [r[0] for r in Rt], autojunk=False)
    bm, am = [], []
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            e, r = blk.a + k, blk.b + k
            if e < nb: bm.append(r)
            elif e >= nb + nm: am.append(r)
    if not bm and not am: return None
    rb = max(bm) + 1 if bm else 0
    later = [r for r in am if r >= rb]
    ra = min(later) if later else len(Rt)
    anchors = 'both' if bm and later else ('before' if bm else 'after')
    if ra <= rb: return '', anchors
    return s[Rt[rb][1]:Rt[ra - 1][2]], anchors


NOTFOUND = re.compile(r'not (?:in|shown in) (?:the|this item.s) (?:image|strip|crop)|not found|not visible|not shown', re.I)


def reading_of(reads, it, note):
    """(status, text): 'read' (the reading holds the stretch), 'loose' (place_loose, both anchors), 'one-side', 'notfound'."""
    if not reads: return 'notfound', None
    pt = mc.place_text(reads, it['before'], it['words'], it['after'])
    if pt is not None: return 'read', pt
    lo = place_loose(reads, it['before'], it['words'], it['after'])
    if lo is None: return 'notfound', None
    return ('loose' if lo[1] == 'both' else 'one-side'), lo[0]


def apply1():
    """The result of round 1 for each item: work/millar_ranks/r71/round1.json. For a place: per print read, status and the words of
    the print where 1806 has the place's words. A place a reader did not find is looked for in the readings of the other places of
    its part (a reader often copied a neighbour's stretch)."""
    C, IT, RD = load_round1()
    out = {}
    for k, c in C.items():
        it = IT[k]; x = RD.get(k, {})
        r = {'key': k, 'block': c['block'], 'kind': it['kind'], 'note': x.get('note', '')}
        if it['kind'] == 'passage':
            t = x.get('reads1771') or x.get('reads1773') or ''
            r['status'] = 'read' if t.strip() else 'notfound'; r['text'] = mc.join_lines(t) if t.strip() else None
            out[k] = r; continue
        for pr in it['read']:
            st, tx = reading_of(x.get('reads' + pr) or '', it, x.get('note', ''))
            sm = x.get('same' + pr, '')
            if st != 'notfound' and sm == 'unsure': st = 'unsure'
            r['s' + pr] = st; r['t' + pr] = tx
        out[k] = r
    # neighbours: a stretch copied for another place of the same part that holds this place's before, words and after
    byp = collections.defaultdict(list)
    for k, c in C.items():
        if IT[k]['kind'] == 'place': byp[(c['unit'], c['part'])].append(k)
    rescued = 0
    for k, r in out.items():
        if r['kind'] != 'place': continue
        for pr in IT[k]['read']:
            if r['s' + pr] in ('read', 'loose'): continue
            for k2 in byp[(C[k]['unit'], C[k]['part'])]:
                if k2 == k: continue
                rd = RD.get(k2, {}).get('reads' + pr) or ''
                pt = mc.place_text(rd, IT[k]['before'], IT[k]['words'], IT[k]['after']) if rd else None
                if pt is not None:
                    r['s' + pr] = 'read'; r['t' + pr] = pt; r['from'] = k2; rescued += 1; break
    json.dump(out, open(os.path.join(R, 'round1.json'), 'w'), ensure_ascii=False, indent=0)
    return C, IT, RD, out, rescued


def cmd_apply1():
    C, IT, RD, out, rescued = apply1()
    c = collections.Counter()
    for k, r in out.items():
        if r['kind'] == 'passage': c[(r['block'], 'passage', r['status'])] += 1; continue
        for pr in IT[k]['read']:
            t = r['t' + pr]
            same = None if t is None else (mc.letters(t) == mc.letters(C[k]['text']))
            c[(r['block'], pr, r['s' + pr], same)] += 1
    for k in sorted(c, key=str): print(k, c[k])
    print('rescued from neighbours', rescued)


# ---------- round 2 (Claude Opus): the places round 1 did not find, and a sample of its readings
def leaf_of_page(pg):
    """The leaf of the London film for an arabic page (the inverse of l71_page)."""
    return pg + 21 if pg <= 169 else pg + 23


def full():
    """The collation, the places with their plan, the passages, and for each key of cands.json its place (or passage) object."""
    V = mc.vocabulary(); V_.update(V); Ws = load_witnesses(V)
    units, parts = collate(Ws)
    P, used = places(parts, Ws, V)
    anc = l71_anchors(Ws, V); offs = l71_offsets(Ws, anc)
    plan(P, Ws, V, anc, None)
    PS = passages(parts, Ws, V, used)
    xm = {(x['unit'], x['part'], x['i1'], x['i2'], x['kind']): x for x in P}
    pm = {(x['wit'], x['j'][0], x['j'][1]): x for x in PS}
    C, IT, RD = load_round1()
    X = {}
    for k, c in C.items():
        X[k] = pm.get((c['wit'], c['j'][0], c['j'][1])) if c['kind'] == 'passage' else xm.get((c['unit'], c['part'], c['i1'], c['i2'], c['kind']))
    return dict(V=V, Ws=Ws, units=units, parts=parts, P=P, used=used, anc=anc, offs=offs, PS=PS, C=C, IT=IT, RD=RD, X=X)


def rebuild():
    """The collation again, and for each key of cands.json its place (or passage) object (round 2)."""
    S = full()
    return tuple(S[k] for k in ('V', 'Ws', 'units', 'parts', 'anc', 'offs', 'C', 'IT', 'RD', 'X'))


def place_leaves(Ws, anc, offs, x):
    """The London leaves of the crop round 1 gave a place, the D71 index it was set by, and how ('lines' or 'page')."""
    j = l71_index(x)
    if x['kind'] == 'added': jj = (j, j + 1) if j is not None else None
    else: jj = x['rd']['D71'] if x['rd'].get('D71') else ((j, j + 1) if j is not None else None)
    if jj is None: return [], None, 'none'
    T = x['_p']['T']; ctxw = [w for w in T[max(0, x['i1'] - 6):x['i2'] + 6] if len(w) >= 4]
    sp, found = l71_span(Ws, anc, offs, jj[0], jj[1], ctxw)
    return [s[0] for s in sp], jj[0], found


def cmd_round2():
    """Round 2 (Claude Opus, CHECK71_PROMPT_MRO.md): (1) the places of 1771 that round 1 did not find, on the whole London pages
    where the Dublin page and the page offset of the nearest place round 1 found set them (several places of a page in one task),
    as many as the budget allows, the places with the strongest sign of a 1771 reading first; (2) the 1773 readings round 1 did not
    find, where the 1771 reading differs from the text, on a larger strip; (3) a random sample of round 1's readings, read again on
    the same images, for the error rate. The rest is not read."""
    for d in ('img2', 'in2', 'out2'): os.makedirs(os.path.join(R, d), exist_ok=True)
    V, Ws, units, parts, anc, offs, C, IT, RD, X = rebuild()
    O = json.load(open(os.path.join(R, 'round1.json'), encoding='utf-8'))
    D = Ws['D71']; pnD = D.page_numbers()
    order = {u['id']: n for n, u in enumerate(units)}
    keys = sorted(C, key=lambda k: (order[C[k]['unit']], C[k]['part'] != 't', C[k]['part'], C[k]['i1']))
    # reference points: places round 1 read whose crop stands on one leaf
    ref = []; LV = {}
    for k in keys:
        x = X[k]
        if x is None or IT[k]['kind'] != 'place': continue
        lv, j, how = place_leaves(Ws, anc, offs, x); LV[k] = (lv, j, how)
        if O[k].get('s1771') == 'read' and len(set(lv)) == 1 and j is not None and l71_page(lv[0]) and l71_page(lv[0]).isdigit():
            pd = pnD.get(D.toks[j][1])
            if pd: ref.append((j, int(l71_page(lv[0])) - pd, k))
    ref.sort()
    def estimate(k):
        lv, j, how = LV[k]
        if j is None: return None
        pd = pnD.get(D.toks[j][1])
        if not pd or not ref: return None
        near = min(ref, key=lambda r: abs(r[0] - j))
        return leaf_of_page(pd + near[1])
    def score(k):
        c = C[k]
        if c['block'] not in ('A', 'C') or 'ws' not in c: return 0
        Dw = c['ws']['D71']
        dreal = bool(Dw) and all(V.get(w, 0) > 0 and len(w) > 1 for w in Dw)
        if c['block'] not in ('A', 'C'): return 0
        if dreal: return 3 if c['block'] == 'C' else 2
        if isinstance(c['r73'], list): return 2
        return 1
    # (1) 1771 not found
    nf = [k for k in keys if IT[k]['kind'] == 'place' and O[k].get('s1771') == 'notfound']
    tasks = collections.defaultdict(list)
    for k in nf:
        if score(k) == 0: continue
        e = estimate(k)
        if e is None: continue
        lv = LV[k][0]
        leaves = sorted({e} | ({lv[0]} if lv and abs(lv[0] - e) == 1 else set()))
        tasks[tuple(leaves)].append(k)
    rnd = random.Random(1773)
    # (3) the sample: places read in round 1 (A, C) and passages (D)
    pool = [k for k in keys if (IT[k]['kind'] == 'place' and O[k].get('s1771') == 'read' and C[k]['block'] in ('A', 'C'))
            or (IT[k]['kind'] == 'passage' and O[k].get('status') == 'read' and C[k]['block'] == 'D')]
    sample = sorted(rnd.sample(pool, SAMPLE2), key=keys.index)
    # (2) 1773 not found or unsure where the 1771 reading differs from the text
    def differs71(k):
        t = O[k].get('t1771')
        return t is not None and mc.letters(t) != mc.letters(C[k]['text'])
    s73 = [k for k in keys if IT[k]['kind'] == 'place' and '1773' in IT[k]['read'] and O[k].get('s1773') in ('notfound', 'unsure', 'one-side')
           and differs71(k)]
    # the budget: Claude Opus about $0.013 for an item of the size of round 1's (about 1,700 image tokens); a whole page in two
    # halves counts 2.6 such items, each place on it 0.3 more
    cost = lambda units_: round(units_ * OPUS_UNIT, 2)
    # first the sample, then the pages of 1771 (most sign of a reading for the cost first), then the 1773 strips with what is left
    def check_images(k):
        ims = list(IT[k]['images'])
        for k2 in re.findall(r'q\d{4}', RD.get(k, {}).get('note', '')):
            if k2 in IT and k2 != k: ims += [f for f in IT[k2]['images'] if f not in ims]
        return ims
    used_ = sum(1.2 + 0.5 * max(0, len(check_images(k)) - 1) for k in sample)
    chosen = []
    for leaves, ks in sorted(tasks.items(), key=lambda t: -sum(score(k) for k in t[1]) / (2.6 * len(t[0]) + 0.3 * len(t[1]))):
        u = 2.6 * len(leaves) + 0.3 * len(ks)
        if cost(used_ + u) > BUDGET2: continue
        chosen.append((leaves, ks)); used_ += u
    s73 = [k for k in s73 if O[k].get('s1773') == 'notfound']
    keep73 = []
    for k in s73:
        if cost(used_ + 1.0) > BUDGET2: break
        keep73.append(k); used_ += 1.0
    s73 = keep73
    items = []
    # page tasks
    for leaves, ks in chosen:
        key = 'p%03d' % (leaves[0]) + ('-%03d' % leaves[-1] if len(leaves) > 1 else '')
        imgs = []
        for y in leaves: imgs.append(('%s   London 1771   leaf %d (whole page)' % (key, y), page_img(Ws['L71'], y)))
        it = {'key': key, 'kind': 'find', 'images': save_images(imgs, os.path.join(R, 'img2', key)),
              'places': [{'key': k, 'unit': C[k]['unit'], 'where': IT[k]['where'], 'before': IT[k]['before'], 'words': IT[k]['words'],
                          'after': IT[k]['after'], **({'draft': IT[k]['draft']} if IT[k].get('draft') else {})} for k in ks]}
        it['_w'] = 2.6 * len(leaves) + 0.3 * len(ks)
        items.append(it)
    # 1773 strips
    for k in s73:
        x = X[k]; kk, r = w73_span(Ws, x)
        if not kk: continue
        imgs = [('%s   London 1773   leaf %d' % (k, lf), im) for lf, im in Ws[kk].crop(range(r[0], max(r[1], r[0] + 1)), pad_lines=4)]
        it = {'key': k, 'kind': 'find73', 'images': save_images(imgs, os.path.join(R, 'img2', k + '_73')), 'unit': C[k]['unit'],
              'where': IT[k]['where'], 'before': IT[k]['before'], 'words': IT[k]['words'], 'after': IT[k]['after']}
        it['_w'] = 1.0; items.append(it)
    # the sample
    for k in sample:
        it = dict(IT[k]); it['kind'] = 'check-' + IT[k]['kind']
        x = RD.get(k, {})
        it['reading1771'] = x.get('reads1771', ''); it['reading1773'] = x.get('reads1773', '') if '1773' in IT[k].get('read', []) else ''
        it['reader_note'] = x.get('note', '')
        # a reader who read the place on another place's image says so: that image goes with the check
        it['images'] = check_images(k)
        it['_w'] = 1.2 + 0.5 * max(0, len(it['images']) - 1); items.append(it)
    bs = batches(items, 14)
    jobs = []
    for n, b in enumerate(bs):
        fi = os.path.join(R, 'in2', 'c%02d.json' % n); fo = os.path.join(R, 'out2', 'c%02d.json' % n)
        json.dump({'items': [{k: v for k, v in it.items() if k != '_w'} for it in b]}, open(fi, 'w'), ensure_ascii=False, indent=1)
        kinds = collections.Counter(it['kind'].split('-')[0] for it in b)
        jobs.append({'task': 'MRO71 c%02d: Millar, Ranks, London 1771 and 1773, check and find, %d page tasks, %d 1773 strips, %d checks'
                             % (n, kinds['find'], kinds['find73'], kinds['check']),
                     'model': 'Claude Opus',
                     'prompt': 'Read %s and follow it. Read %s and write %s.' % (os.path.join(ROOT, 'tools', 'transcription', 'CHECK71_PROMPT_MRO.md'), fi, fo)})
    json.dump(jobs, open(os.path.join(ROOT, 'work', 'open_problems', 'readers', 'millar_ranks_1771_r2.json'), 'w'), ensure_ascii=False, indent=1)
    notread = [k for k in nf if not any(k in ks for _, ks in chosen)]
    json.dump({'chosen': [[list(l), ks] for l, ks in chosen], 's73': s73, 'sample': sample, 'notread71': notread,
               'tasks_all': len(tasks), 'nf': len(nf)}, open(os.path.join(R, 'round2.json'), 'w'), indent=0)
    print('not found', len(nf), 'page tasks possible', len(tasks), 'places on them', sum(len(v) for v in tasks.values()))
    print('chosen pages', len(chosen), 'places', sum(len(ks) for _, ks in chosen), '1773 strips', len(s73), 'sample', len(sample))
    print('units', round(used_, 1), 'cost', cost(used_), 'check of the weights', round(sum(it['_w'] for it in items), 1),
          'batches', len(bs), 'not read (1771)', len(notread))


# ---------- the layer (2026-12-31): editions/millar-ranks-1806/layers/changes-1771-1779.json
# One variants layer for the three earlier prints: the 179 items of 1779 (mro_r79.py layer_items, ids c79.NNNN, as the layer
# changes-1779 of 1.1 held them) and the items of 1771 and 1773 (c71.NNNN). Where a reading of 1771 falls on an item of 1779, the
# item of 1779 keeps its fields and its card says what 1771 and 1773 have there. The sources of a reading of 1771, in order of
# trust: the whole pages read by Claude Opus in round 2 (R2READ); the readers' copies of round 1 (Claude Sonnet), as the check of
# round 2 left them; the script (the Dublin reprint and 1773 agreeing on real words, or the London film's OCR). Item edges come
# from a word diff of each copy with the part of 1806 it covers: the copy covers the stretch between its first and its last words
# that match the part (two words, or one of four letters or more); differences with two words or fewer of the part between them
# make one item; a difference of capitals, accents, long s, punctuation or word division only is no item.
LAYER = 'changes-1771-1779'
OLD_TITLE = 'reading of 1771, 1773 or 1779 (the card names the print)'   # the otherTitle of the layer, the title of its spans d58
H79 = 'c188f839abcf36c1e047d8a9ad09325a43eda931a3aeb14f2613853e8662153a'   # sha256 of the 179 items of changes-1779 (1.1, at HEAD 2026-12-31)
LINK71 = LINK.replace('%s', WIT['L71'][1], 1)
SKIP = {'q0465'}   # round 2 left it unsure: whether "It" after "8vo." is the note going on or the catchword of the text (1771)
# Round 2 (Claude Opus, whole pages): places where 1771 words the passage otherwise ("absent" and "found"). The 1806 stretch runs
# from the first words of `from` to the last of `to`; w71 is what the reader gives as the 1771 text there; leaf is the London leaf.
R2READ = [
    {'keys': ['q0189', 'q0190', 'q0191'], 'unit': 'C1.4.7', 'part': 't', 'from': 'In all parts of the world', 'to': 'appropriation of landed estates,',
     'w71': 'The acquisition of extensive property in land, the jealousy arising from the distinction of ranks, and the animosities and feuds '
            'which are apt to be produced by the neighbourhood of great independent families,', 'leaf': 70,
     'tail': 'The sentence goes on overleaf, not read.'},
    {'keys': ['q0309', 'q0310'], 'unit': 'C1.6.4', 'part': 't', 'from': 'endeavours to gratify, and to pervert', 'to': 'purposes of animal enjoyment.',
     'w71': 'endeavours to gratify; and in opulent and luxurious nations, the free intercourse of the sexes gives rise to licentious and '
            'dissolute manners, inconsistent with the good order, and with the more important interests of society.', 'leaf': 98,
     'tail': 'A new paragraph follows in 1771.'},
    {'keys': ['q0406', 'q0407', 'q0408', 'q0409', 'q0410', 'q0411'], 'unit': 'C2.1.27', 'part': 't', 'from': 'But whatever might be the conduct',
     'to': 'with such immoderate severity.',
     'w71': 'This was determined by a positive statute; the authority of which appears to have had the effect of retaining the ancient usage '
            'longer than could have been expected from the later and more improved circumstances of the Roman people.', 'leaf': 122},
    {'keys': ['q0476', 'q0477'], 'unit': 'C3.1.11', 'part': 't', 'from': 'The effect of these circumstances', 'to': 'intercourse of polished society.',
     'w71': 'The effect of these circumstances, to raise and support the authority of a leader or chief, is sufficiently obvious, and is fully '
            'illustrated by the history of all nations, not only the most rude and barbarous, but those also which are advanced in civilization '
            'and refinement.', 'leaf': 146},
    {'keys': ['q0542', 'q0543'], 'unit': 'C3.2.3', 'part': 't', 'from': 'in which, from considerations of expediency', 'to': 'unprejudiced member of the society.',
     'w71': 'and at length, obtaining a full and complete power of enforcing his sentences, he is established as their judge, and invested '
            'with supreme jurisdiction in all cases, both civil and criminal.', 'leaf': 160,
     'tail': 'The sentence begins on the page before, not read.'},
    {'keys': ['q0544'], 'unit': 'C3.2.3', 'part': 't', 'from': 'Having been accustomed to determine causes', 'to': 'averse to such determination,',
     'w71': 'When such references have afterwards become more frequent, and when those persons by whom they are made become more afraid of '
            'disobliging him, he ventures to make use of authority;', 'leaf': 160},
    {'keys': ['q0549'], 'unit': 'C3.2.6', 'part': 't', 'from': 'In some of the American tribes', 'to': 'to represent upon earth.',
     'w71': 'Among the Hurons and Natchez, the chiefs carry the name of the Sun, from whom they are supposed to be descended, and whom they '
            'are understood to represent upon earth.', 'leaf': 163, 'tail': '1771 has this sentence in a note.'},
]
# Round 2: places the reader found absent where the collation has the passage as added after 1771 already (the 1771 note to
# "military tenants" has only its last sentence): no item of their own
R2ADDED = ['q0639', 'q0640', 'q0641', 'q0642', 'q0643', 'q0644', 'q0645', 'q0646']
# Round 2: q0668 and q0669 are absent from the page because the order of the paragraphs differs (c03): one item, not placed
R2ORDER = {'keys': ['q0668', 'q0669'], 'unit': 'C4.2.13', 'leaf': 193,
           'content': '1771 goes on from the end of this paragraph ("divided between him and his vassals*") straight to the passage that begins '
                      '"The same circumstances, by which the estates of different proprietors were united in one barony, contributed afterwards '
                      'to incorporate these larger districts" (1771, p. 170). The paragraphs that follow here in 1806 (C4.2.14 to C4.2.22, '
                      'the feudal incidents) do not stand at this place in 1771, and the OCR of the Dublin reprint has none of them. Read on '
                      'the page image by Claude Opus.'}
# The Introduction of 1806 is Millar's rewriting (1779) of the Preface of 1771, which the edition prints whole as an appendix (P71).
INTRO = {'Int.1': 'P71.1', 'Int.2': 'P71.2', 'Int.15': 'P71.5', 'Int.16': 'P71.12'}
FORMS = {}


def forms():
    """folded word -> the commonest spelling of it in the English texts of the collection (lower case)."""
    if FORMS: return FORMS
    cnt = collections.defaultdict(collections.Counter)
    for f in sorted(glob.glob(os.path.join(ROOT, 'editions', '*', 'edition.json'))):
        if json.load(open(f, encoding='utf-8')).get('lang') != 'en': continue
        for u in json.load(open(os.path.join(os.path.dirname(f), 'text.json'), encoding='utf-8'))['units']:
            for t in [u.get('text', '')] + [n.get('text', '') for n in u.get('notes', [])]:
                for m_ in mc.WORDRE.finditer(t): cnt[mc.fold(m_.group())][m_.group().lower()] += 1
    FORMS.update({k: v.most_common(1)[0][0] for k, v in cnt.items()})
    return FORMS


def fixword(w):
    """An OCR word as printed: long s as s; a word that is none of the collection takes the spelling of the collection with the
    same letters (the OCR reads some long s as f)."""
    w = w.replace('ſ', 's'); F = forms()
    if not FV: FV.update(F.values())
    if w.lower() in FV: return w
    f = F.get(mc.fold(w))
    if not f or len(f) != len(w): return w
    return f.upper() if w.isupper() and len(w) > 1 else (f[0].upper() + f[1:] if w[0].isupper() else f)


FV = set()


def ocr_text(Wk, idx):
    """The OCR of the stream tokens idx as text: each word box once, a word divided at a line end joined, long s as s."""
    out = []; seen = set()
    for j in idx:
        tk = Wk.toks[j]
        ks = [(tk[1], tk[2], tk[3])] + ([(tk[4], tk[5], tk[6])] if len(tk) > 4 else [])
        if ks[0] in seen: continue
        seen.update(ks)
        bx = [Wk.leaves[k[0]][2][k[1]][k[2]][0] for k in ks]
        s = re.sub(r'[-¬]$', '', bx[0]) + bx[1] if len(bx) > 1 else bx[0]
        out.append(mc.WORDRE.sub(lambda m_: fixword(m_.group()), s))
    return ' '.join(out)


def show(ws, srcs):
    """A reading of folded words as text: each word as one of the sources prints it (srcs: [(witness, stream indices)], in order),
    else in the spelling of the collection."""
    F = forms(); have = {}
    for Wk, idx in srcs:
        for j in idx:
            if j is None: continue
            t = ocr_text(Wk, [j]); w = [m_.group() for m_ in mc.WORDRE.finditer(t)]
            if len(w) == 1: have.setdefault(Wk.words[j], t)
            for x in w: have.setdefault(mc.fold(x), fixword(x))
    return ' '.join(have.get(w) or F.get(w) or w for w in ws)


def prep(reads):
    """A reader's copy as text: a word divided at a line end without a hyphen ("senti|ments") joined where the joined word is a
    word of the collection and its halves are not; then the line ends taken out (mil_collate.join_lines)."""
    def j(m_):
        a, b = m_.group(1), m_.group(2)
        if V_.get(mc.fold(a + b), 0) > 0 and not (V_.get(mc.fold(a), 0) > 0 and V_.get(mc.fold(b), 0) > 0): return a + '-|' + b
        return m_.group()
    s = re.sub(r'\[\?+\]', ' zzunread ', reads or '')   # a word the reader could not read
    return mc.join_lines(re.sub(r'([^\W\d_]+)\|([^\W\d_]+)', j, s))


class Reading:
    """A copy of a stretch of a part of 1806 in another print, aligned word by word with the part (folded words): the range of the
    part it covers (from its first to its last words that match the part: two words, or one of four letters or more; with
    whole=True the given range and the whole copy), the differences inside it ([part i1, i2, copy r1, r2], joined where two words
    of the part or fewer stand between them, without those of letters only) and the copy's words for a range of the part."""
    def __init__(self, p, text, lo, hi, whole=False):
        self.p, self.s = p, text
        self.R = [(mc.fold(m_.group()), m_.start(), m_.end()) for m_ in mc.WORDRE.finditer(text)]
        T = p['T']; lo, hi = max(0, lo), min(len(T), hi)
        E = T[lo:hi]; Rw = [r[0] for r in self.R]
        self.ok, self.m, self.ops, self.unread = False, {}, [], []
        if whole: ea, ra, eb, rb = 0, 0, len(E), len(Rw)
        else:
            sm = difflib.SequenceMatcher(None, E, Rw, autojunk=False)
            bl = [b for b in sm.get_matching_blocks() if b.size and (b.size >= 2 or len(E[b.a]) >= 4)]
            if not bl: return
            ea, ra, eb, rb = bl[0].a, bl[0].b, bl[-1].a + bl[-1].size, bl[-1].b + bl[-1].size
        self.lo, self.hi, self.ra, self.rb, self.whole = lo + ea, lo + eb, ra, rb, whole
        ops = []
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, E[ea:eb], Rw[ra:rb], autojunk=False).get_opcodes():
            if tag == 'equal':
                for k in range(i2 - i1): self.m[self.lo + i1 + k] = ra + j1 + k
            else: ops.append([self.lo + i1, self.lo + i2, ra + j1, ra + j2])
        out = []
        for o in ops:
            if out and o[0] - out[-1][1] <= 2: out[-1][1], out[-1][3] = o[1], o[3]
            else: out.append(o)
        self.ops = [tuple(o) for o in out if mc.letters(self.words(o[2], o[3])) != mc.letters(ptext(p, o[0], o[1]))
                    and 'zzunread' not in self.words(o[2], o[3])]
        self.unread = [(o[0], o[1]) for o in out if 'zzunread' in self.words(o[2], o[3])]
        self.ok = True

    def words(self, r1, r2):
        return self.s[self.R[r1][1]:self.R[r2 - 1][2]] if r2 > r1 else ''

    def covers(self, i1, i2):
        if not self.ok: return False
        if self.whole: return self.lo <= i1 and i2 <= self.hi
        return self.lo <= i1 and i2 <= self.hi and (i2 > i1 or self.lo < i1 < self.hi)

    def at(self, i1, i2):
        """(the copy's words, a, b) for part tokens a..b, the range i1..i2 widened to the differences that cross its bounds; None
        where the copy does not cover it."""
        if not self.covers(i1, i2): return None
        a, b = i1, i2
        while a > self.lo and (a - 1) not in self.m: a -= 1
        while b < self.hi and b not in self.m: b += 1
        r1 = self.m[a - 1] + 1 if a > self.lo else self.ra
        r2 = self.m[b] if b < self.hi else self.rb
        return self.words(r1, r2), a, b


def ptext(p, i1, i2):
    tk = p['tk']
    return p['text'][tk[i1][1]:tk[i2 - 1][2]] if i2 > i1 else ''


def ppos(p, i1, i2):
    """The character range of part tokens i1..i2; for an empty range the end of the word before."""
    tk = p['tk']
    if i2 > i1: return tk[i1][1], tk[i2 - 1][2]
    a = tk[i1 - 1][2] if i1 > 0 else 0
    return a, a


def ocr_at(S, p, keys, i1, i2, w71):
    """What the OCR of the witnesses keys has at part tokens i1..i2: '=' (the text's words, in one copy at least), 'as71' (the words
    w71, folded), None (no reading, or other words)."""
    got = []
    for k in keys:
        al = p['al'].get(k)
        r = span_reading(al, i1, i2, len(p['T'])) if al else None
        if r is None: continue
        ws = S['Ws'][k].words[r[0]:r[1]]
        if J(ws) == J(p['T'][i1:i2]): got.append('=')
        elif w71 is not None and (J(ws) == J(w71) or (min(len(ws), len(w71)) >= 5 and agree(ws, w71, S['V']))): got.append('as71')
    return '=' if '=' in got else ('as71' if 'as71' in got else None)


def leaf_note(note):
    m_ = re.search(r'\bleaf (\d+)', note or '')
    return int(m_.group(1)) if m_ else None


def page71(lf):
    if lf is None: return '1771'
    pg = l71_page(lf)
    return '1771, p. %s' % pg if pg else '1771, leaf %d of the film' % lf


def pages_smooth(W):
    """leaf -> printed page from the figures of the running heads, which the OCR of the 1773 film often misreads (36 for 86, 53 for
    93, seven leaves in a row): only an offset leaf - page that three heads in a row give is taken; a leaf between two such runs
    takes their offset if they agree, or else that of the nearest head that gives one of the two."""
    got = {}
    for lf, t in W.head.items():
        ns = [int(n) for n in re.findall(r'\b(\d{1,3})\b', t)]
        if len(ns) == 1: got[lf] = lf - ns[0]
    runs = []
    for lf, o in sorted(got.items()):
        if runs and runs[-1][0] == o: runs[-1][2] = lf; runs[-1][3] += 1
        else: runs.append([o, lf, lf, 1])
    runs = [r for r in runs if r[3] >= 3]
    out = {}
    for lf in range(len(W.leaves)):
        o = None
        inside = [r for r in runs if r[1] <= lf <= r[2]]
        if inside: o = inside[0][0]
        else:
            a = max((r for r in runs if r[2] < lf), key=lambda r: r[2], default=None)
            b = min((r for r in runs if r[1] > lf), key=lambda r: r[1], default=None)
            if a and b and a[0] == b[0]: o = a[0]
            elif a and b:   # the nearest head (within six leaves) that gives one of the two
                near = sorted((abs(k - lf), v) for k, v in got.items() if v in (a[0], b[0]) and abs(k - lf) <= 6)
                o = near[0][1] if near else None
            elif a and lf - a[2] <= 15: o = a[0]
            elif b and b[1] - lf <= 15: o = b[0]
        if o is not None and lf - o >= 1: out[lf] = lf - o
    return out


def page73(S, k73, lf):
    if k73 is None or lf is None: return None
    pn = S.setdefault('pn73', {})
    if k73 not in pn: pn[k73] = pages_smooth(S['Ws'][k73])
    pg = pn[k73].get(lf)
    return '1773, p. %s' % pg if pg and pg >= 1 else None


def leaf73(S, x):
    k, r = w73_span(S['Ws'], x) if x.get('rd') is not None else (None, None)
    if not k: return None, None
    Wk = S['Ws'][k]
    return k, Wk.place(min(r[0], len(Wk.toks) - 1))[0][0]


CONF = set('ceonuarilthbfjvyks')   # letters the OCR of the films takes for one another (f for the long s)


def noise73(a, b):
    """b (a word of the 1773 OCR, folded) differs from a (the text's word, folded) as the OCR misreads: letters lost at the start or
    end of the word or within it (hen for when, distin for distinct, fill for still), or one or two letters taken for others (he for
    be, fife for rise). Period spellings (publick, intitled) are not noise: they add letters or are spelling() variants."""
    if a == b or mc.spelling(a, b): return False
    if not b: return True
    if len(b) < len(a) and (a.startswith(b) or a.endswith(b)): return True
    sub = 0
    for tag, i1, i2, j1, j2 in mc.ops_of(a, b):
        if tag == 'insert': return False
        if tag == 'replace':
            if i2 - i1 != j2 - j1 or not set(a[i1:i2]) <= CONF or not set(b[j1:j2]) <= CONF: return False
            sub += i2 - i1
    return sub <= 2


def noisy73(text, w73, V):
    """A reading of 1773 alone that the OCR may have made: words that are not words, a word broken at a line end, or words that
    differ from the text's, one for one, only as noise73 allows."""
    a = [t[0] for t in mc.tokens(text)]; b = [t[0] for t in mc.tokens(w73)]
    if re.search(r'[^\W\d_]- ', w73) or not real(b, V): return True
    return len(a) == len(b) and all(x == y or noise73(x, y) for x, y in zip(a, b))


def near_grams(S):
    """unit -> the 3-grams of the text of that unit and of the three units on either side (all their parts)."""
    if 'near3' not in S:
        bu = collections.OrderedDict()
        for p in S['parts']: bu.setdefault(p['unit'], []).extend(p['T'] + ['|'])
        us = list(bu); g = {u: {tuple(T[i:i + 3]) for i in range(len(T) - 2)} for u, T in bu.items()}
        S['near3'] = {u: set().union(*(g[v] for v in us[max(0, k - 3):k + 4])) for k, u in enumerate(us)}
    return S['near3']


def elsewhere(S, p, i1, i2, w71):
    """The words 1771 has at a place stand in 1806 near the place (two thirds of their 3-grams, outside the place itself): then the
    OCR's lines (two columns read as one, a note run into the text) or the order of the passage, not a change, made the difference."""
    ws = [t[0] for t in mc.tokens(w71)]
    if len(ws) < 4: return False
    T = p['T']; own = {tuple(T[i:i + 3]) for i in range(max(0, i1 - 2), min(len(T) - 2, i2))}
    g = [tuple(ws[i:i + 3]) for i in range(len(ws) - 2)]
    near = near_grams(S)[p['unit']]
    return sum(x in near and x not in own for x in g) >= 2 / 3 * len(g)


def d71_state(S, p):
    """Per token of a part, whether the Dublin OCR reads the text there, and the positions where it has words more."""
    if '_d71' not in p:
        al = p['al'].get('D71')
        p['_d71'] = (status(al, len(p['T'])), {i1 for tag, i1, i2, j1, j2 in (al[1] if al else []) if tag == 'insert'})
    return p['_d71']


def touches(o, a, b):
    """A difference (part range o[0]..o[1]) that touches the part range a..b."""
    return o[0] <= b and o[1] >= a


def evidence(S):
    """The differences of 1771 and 1773 from the text, from every source, before the overlaps are settled: a list of dicts (p, i1,
    i2, w71: the 1771 words there or None where 1771 reads as 1806, s73: '=', 'as71', ('other', words) or None, w73: the 1773 words
    of an item of 1773 alone, lf71, k73, lf73, pri, src, key) and the vetoes (part, a, b, pri: a reader saw the text's words there).
    Also the counts and lists for the records."""
    V, Ws, P, PS, C, IT, RD, X = (S[k] for k in ('V', 'Ws', 'P', 'PS', 'C', 'IT', 'RD', 'X'))
    O1 = json.load(open(os.path.join(R, 'round1.json'), encoding='utf-8'))
    CH = {x['key']: x for f in sorted(glob.glob(os.path.join(R, 'out2', 'c*.json'))) for x in json.load(open(f, encoding='utf-8'))['checks']}
    pp = {(p['unit'], p['part']): p for p in S['parts']}
    rec = collections.Counter(); lists = collections.defaultdict(list)
    ev = []; veto = []
    leafc = {}

    def leaf_of(x, note=''):
        lf = leaf_note(note)
        if lf is not None: return lf
        if id(x) not in leafc:
            lv, j, how = place_leaves(Ws, anc, offs, x) if x.get('kind') != 'dropped' else ([], None, 'none')
            leafc[id(x)] = lv[0] if lv else None
        return leafc[id(x)]
    anc, offs = S['anc'], S['offs']

    def src_idx(x, keys):
        out = []
        for k in keys:
            r = x['rd'].get(k)
            if r: out.append((Ws[k], clean(Ws[k], r, x['notewords'], idx=True) if x['part'] == 't' else list(range(*r))))
        return out

    def add(p, i1, i2, w71, s73, pri, src, key, lf71, k73=None, lf73=None, w73=None, extra=None):
        d = {'p': p, 'i1': i1, 'i2': i2, 'w71': w71, 's73': s73, 'w73': w73, 'pri': pri, 'src': src, 'key': key, 'lf71': lf71,
             'k73': k73, 'lf73': lf73}
        if extra: d.update(extra)
        ev.append(d)

    def s73_from(R73, R71, i1, i2, w71):
        """The 1773 reading at a 1771 difference, from a copy of 1773 (R73) and the copy of 1771 (R71)."""
        got = R73.at(i1, i2) if R73 is not None else None
        if got is None: return None
        t73, a, b = got
        if mc.letters(t73) == mc.letters(ptext(R73.p, a, b)): return '='
        t71 = w71 if (a, b) == (i1, i2) else (R71.at(a, b)[0] if R71 is not None and R71.at(a, b) else None)
        if t71 is not None and mc.letters(t73) == mc.letters(t71): return 'as71'
        if mc.letters(t73) == mc.letters(w71 or ''): return 'as71'
        if not mc.letters(t73) or not real([t[0] for t in mc.tokens(t73)], V): return None   # what the OCR has is not words
        return ('other', t73)

    # (1) the places the script settles
    readers = {id(X[k]) for k in C if X[k] is not None and C[k]['block'] != 'E-settled'}
    for x in P:
        if x['unit'].startswith('Int.'): continue
        if x['kind'] in ('words', 'long') and x['do'] == 'item' and id(x) not in readers:
            p = x['_p']; i1, i2 = x['i1'], x['i2']
            k73, lf73 = leaf73(S, x); lf = leaf_of(x)
            s71 = src_idx(x, ('D71', 'L73', 'G73')); s73src = src_idx(x, ('L73', 'G73', 'D71'))
            r71, r73 = x['r71'], x['r73']
            if isinstance(r71, list):
                R71 = Reading(p, show(r71, s71), i1, i2, whole=True)
                R73 = None
                if isinstance(r73, list) and J(r73) != J(r71) and x['how73'] in ('two', 'vote') and real(r73, V, x['tt']):
                    R73 = Reading(p, show(r73, s73src), i1, i2, whole=True)
                for o in R71.ops:
                    w = R71.words(o[2], o[3])
                    if elsewhere(S, p, o[0], o[1], w): rec['script places: 1771 words that stand in 1806 nearby (not an item)'] += 1; continue
                    if isinstance(r73, list) and J(r73) == J(r71): s = 'as71'
                    elif r73 == '=': s = '='
                    elif R73 is not None: s = s73_from(R73, R71, o[0], o[1], w)
                    elif isinstance(r73, list): s = None   # one 1773 copy, or copies that disagree: not read
                    else: s = ocr_at(S, p, ('L73', 'G73'), o[0], o[1], [t[0] for t in mc.tokens(w)])
                    add(p, o[0], o[1], w, s, 1, 'ocr', None, lf, k73, lf73, extra={'cls': (x['how71'], x['how73'], x.get('l71'))})
                rec['script places 1771'] += 1
            elif isinstance(r73, list):
                R73 = Reading(p, show(r73, s73src), i1, i2, whole=True)
                for o in R73.ops:
                    w3 = R73.words(o[2], o[3])
                    if x['how73'] not in ('two', 'vote') or noisy73(ptext(p, o[0], o[1]), w3, V):
                        rec['script places 1773 alone: OCR noise or one copy (not an item)'] += 1; continue
                    add(p, o[0], o[1], None, None, 1, 'ocr', None, lf, k73, lf73, w73=w3,
                        extra={'w71src': 'london' if x['how71'] == 'l71' else 'dublin', 'cls': (x['how71'], x['how73'], x.get('l71'))})
                rec['script places 1773 alone'] += 1
        elif x['kind'] == 'added' and id(x) not in readers:
            p = x['_p']
            # the London film's OCR or the Dublin stream elsewhere may have the words: then 1771 has them and the collation missed them
            j = l71_index(x)
            T = p['T']; run = T[x['i1']:x['i2']]
            hx = l71_has(Ws, anc, T[max(0, x['i1'] - 1):x['i2'] + 1], j) if j is not None and len(run) >= 3 else None
            g = [tuple(run[i:i + 3]) for i in range(len(run) - 2)]
            dsh = sum(t in S['D3'] for t in g) / len(g) if len(g) >= 3 else 0
            if (hx is not None and hx >= 0.4) or dsh >= 0.6:
                rec['added runs that 1771 has (London OCR or Dublin elsewhere)'] += 1; lists['added_kept71'].append((x['unit'], x['part'], ptext(p, x['i1'], x['i2'])[:60])); continue
            k73, lf73 = leaf73(S, x) if x.get('rd') else (None, None)
            add(p, x['i1'], x['i2'], '', '=' if x['in73'] else 'as71', 1, 'ocr', None, None if x['unit'].startswith('Int.') else leaf_of(x),
                extra={'intro': x['unit'].startswith('Int.')})
            rec['added runs'] += 1
        elif x['kind'] == 'moved':
            lists['moved'].append((x['unit'], x['part'], x['text'][:80], x['moved']))
    for x in P:   # the added runs of the Introduction (Int.3-14: 1779 wrote them)
        if x['unit'].startswith('Int.') and x['kind'] == 'added':
            add(x['_p'], x['i1'], x['i2'], '', '=' if x['in73'] else 'as71', 1, 'ocr', None, None, extra={'intro': True})
            rec['added runs (Introduction)'] += 1
    # (2) the passages the script settles (the Dublin OCR and a 1773 copy agree; the two 1773 copies agree)
    for x in PS:
        if id(x) in readers: continue
        p = x['_p']
        if x['how'] == 'D in73' and x.get('merged'):
            lf = l71_span(Ws, anc, offs, x['j'][0], min(x['j'][1], x['j'][0] + 8), [w for w in x['words'] if len(w) >= 4][:8], pad=1)[0][0][0]
            add(p, x['i1'], x['i1'], show(x['merged'], [(Ws['D71'], range(*x['j']))]), 'as71', 1, 'ocr', None, lf, extra={'passage': x})
            rec['script passages 1771'] += 1
        elif x['how'] == 'L only73 G' and x.get('merged'):
            lf73 = Ws['L73'].place(x['j'][0])[0][0]
            add(p, x['i1'], x['i1'], None, None, 1, 'ocr', None, None, 'L73', lf73, w73=show(x['merged'], [(Ws['L73'], range(*x['j']))]),
                extra={'passage': x, 'w71src': 'dublin'})
            rec['script passages 1773'] += 1
    # (3) the passages read (round 1; round 2 checked a sample)
    for k, c in C.items():
        if IT[k]['kind'] != 'passage' or k in SKIP: continue
        x = X[k]; it = IT[k]; rd = RD.get(k, {})
        t = rd.get('reads1771') or rd.get('reads1773') or ''
        if CH.get(k, {}).get('verdict') == 'corrected': t = CH[k].get('reads1771') or CH[k].get('reads1773') or t
        t = prep(t)
        if not t: rec['passages not read'] += 1; lists['passages_notread'].append(k); continue
        t = re.sub(r'\s*CHAP\.\s*[IVXL]+\..*$', '', t).strip()   # a chapter heading after the passage (headings are not compared)
        p = x['_p']; i1 = x['i1']; T = p['T']
        w0 = mc.tokens(t)
        if w0 and i1 < len(T) and w0[0][0] == T[i1]: t = t[w0[1][1]:] if len(w0) > 1 else ''; i1 += 1   # its first word ends the paragraph before
        if it['print'] == '1771':
            if x['how'] == 'D in73': s = 'as71'
            elif x['how'] == 'D not73': s = '='
            else:
                f = [w[0] for w in mc.tokens(t)]; g = [tuple(f[i:i + 3]) for i in range(len(f) - 2)]
                sh = max(sum(q in S['L3'][kk] for q in g) / max(1, len(g)) for kk in ('L73', 'G73'))
                s = 'as71' if sh >= 0.8 else ('=' if sh <= 0.2 else None)
            lf = l71_span(Ws, anc, offs, x['j'][0], min(x['j'][1], x['j'][0] + 8), [w for w in x['words'] if len(w) >= 4][:8], pad=1)[0][0][0]
            add(p, i1, i1, t, s, 2, 'read', k, leaf_note(rd.get('note')) or lf, extra={'passage': x})
        else:
            add(p, i1, i1, None, None, 2, 'read', k, None, 'L73', Ws['L73'].place(x['j'][0])[0][0], w73=t, extra={'passage': x, 'w71src': 'dublin'})
        rec['passages read'] += 1
    # (4) the places read in round 1, as the check of round 2 left them
    r2keys = {k for g in R2READ for k in g['keys']} | set(R2ADDED) | set(R2ORDER['keys'])
    for k, c in C.items():
        it = IT[k]
        if it['kind'] != 'place' or k in SKIP or k in r2keys: continue
        x = X[k]; p = x['_p']; o1 = O1[k]; rd = RD.get(k, {})
        reads71 = RD.get(o1['from'], {}).get('reads1771') if o1.get('from') else rd.get('reads1771')
        reads73 = rd.get('reads1773')
        ch = CH.get(k, {})
        if ch.get('verdict') == 'corrected':
            reads71 = ch.get('reads1771') or reads71; reads73 = ch.get('reads1773') or reads73
        ok71 = o1.get('s1771') in ('read', 'loose', 'one-side') or (ch.get('verdict') == 'corrected' and ch.get('reads1771'))
        ok73 = '1773' in it['read'] and (o1.get('s1773') in ('read', 'loose', 'one-side') or (ch.get('verdict') == 'corrected' and ch.get('reads1773')))
        a, b = x['i1'], x['i2']
        R71 = Reading(p, prep(reads71), a - 40, b + 40) if ok71 else None
        R73 = Reading(p, prep(reads73), a - 40, b + 40) if ok73 else None
        if R71 is not None and not R71.ok: R71 = None
        if R73 is not None and not R73.ok: R73 = None
        if R71 is None and R73 is None:
            rec['places not read (round 1, %s)' % c['block']] += 1
            lists['notread'].append((k, c['block'], x['unit'], x['part'], ptext(p, x['i1'], x['i2'])[:40], o1.get('s1771'), o1.get('note', '')[:100]))
            continue
        st, ins = d71_state(S, p)
        lf = leaf_of(x, rd.get('note', '')); k73, lf73 = leaf73(S, x) if x.get('rd') else (None, None)
        r73 = x.get('r73')
        kept = []
        if R71 is not None:
            for o in R71.ops:
                own = touches(o, a, b)
                if not own and (all(st[i] == 'eq' for i in range(o[0], o[1])) and (o[1] > o[0] or o[0] not in ins)):
                    rec['reader differences dropped (context, the Dublin OCR reads the text)'] += 1; continue
                w = R71.words(o[2], o[3])
                if R73 is not None and R73.covers(o[0], o[1]): s = s73_from(R73, R71, o[0], o[1], w)
                elif own and a <= o[0] and o[1] <= b and r73 == '=': s = '='
                elif own and (o[0], o[1]) == (a, b) and isinstance(r73, list):
                    s = 'as71' if mc.letters(show(r73, src_idx(x, ('L73', 'G73')))) == mc.letters(w) else ('other', show(r73, src_idx(x, ('L73', 'G73'))))
                else: s = ocr_at(S, p, ('L73', 'G73'), o[0], o[1], [t[0] for t in mc.tokens(w)])
                add(p, o[0], o[1], w, s, 2, 'read', k, lf, k73, lf73, extra={'how73': 'read' if R73 is not None and R73.covers(o[0], o[1]) else 'ocr'})
                kept.append(o)
            if R71.covers(a, b) and not R71.unread: veto.append((p, a, b, 2))
        if R73 is not None:
            for o in R73.ops:
                if not touches(o, a, b) or any(touches(o, q[0], q[1]) for q in kept): continue
                if R71 is not None and R71.covers(o[0], o[1]): w71ok = True
                else: w71ok = all(st[i] == 'eq' for i in range(o[0], o[1])) and o[0] not in ins
                if not w71ok: continue
                add(p, o[0], o[1], None, None, 2, 'read', k, lf, k73, lf73, w73=R73.words(o[2], o[3]),
                    extra={'w71src': 'reader' if R71 is not None and R71.covers(o[0], o[1]) else 'dublin'})
        rec['places read (%s)' % c['block']] += 1
    # (5) round 2: whole pages read by Claude Opus
    for g in R2READ:
        p = pp[(g['unit'], g['part'])]; t = p['text']
        a = t.index(g['from']); b = t.index(g['to'], a) + len(g['to'])
        tk = p['tk']; i1 = min(i for i, x in enumerate(tk) if x[2] > a); i2 = max(i for i, x in enumerate(tk) if x[1] < b) + 1
        Rd = Reading(p, g['w71'], i1, i2, whole=True)
        for o in Rd.ops:
            w = Rd.words(o[2], o[3])
            add(p, o[0], o[1], w, ocr_at(S, p, ('L73', 'G73'), o[0], o[1], [x[0] for x in mc.tokens(w)]), 3, 'opus', g['keys'][0], g['leaf'],
                extra={'tail': g.get('tail'), 'how73': 'ocr'})
        veto.append((p, i1, i2, 3))
        rec['round 2 readings (groups)'] += 1
    return ev, veto, rec, lists, CH


def overlap(o, q):
    """Two differences of one part that cannot both be items: their ranges overlap, or a difference without words of the text
    (1771 has words more) stands inside or at the edge of the other."""
    if o['p'] is not q['p']: return False
    a1, b1, a2, b2 = o['i1'], o['i2'], q['i1'], q['i2']
    if a1 == b1 or a2 == b2: return a2 <= a1 <= b2 if a1 == b1 else a1 <= a2 <= b1
    return a1 < b2 and a2 < b1


def same(o, q):
    return (o['p'] is q['p'] and (o['i1'], o['i2']) == (q['i1'], q['i2']) and mc.letters(o['w71'] or '') == mc.letters(q['w71'] or '')
            and (o['w71'] is None) == (q['w71'] is None) and mc.letters(o['w73'] or '') == mc.letters(q['w73'] or ''))


def settle(ev, veto, rec):
    """The differences that become items: by trust (round 2, the readers, the script), a difference that overlaps one more trusted
    is dropped; one inside a stretch a reader copied as the text has it is dropped too (a veto)."""
    out = []
    for o in sorted(ev, key=lambda o: (-o['pri'], o['p']['unit'], o['p']['part'], o['i1'], o['i2'])):
        d = next((q for q in out if overlap(o, q)), None)
        if d is not None:
            if same(o, d):
                d['also'] = d.get('also', []) + [o['src']]
                if d.get('s73') is None and o.get('s73') is not None: d['s73'] = o['s73']
                rec['the same difference from another source'] += 1
            else: rec['dropped: overlaps a difference more trusted (%s under %s)' % (o['src'], d['src'])] += 1
            continue
        if any(o['p'] is p and a <= o['i1'] and o['i2'] <= b and o['pri'] < pr for p, a, b, pr in veto):
            rec['dropped: a reader copied the text there (%s)' % o['src']] += 1; continue
        out.append(o)
    return out


def c79_merge(items79, ops, S, rec):
    """The 1779 items keep their fields; where a difference of 1771 falls on one, its card says what 1771 and 1773 have there,
    and the 1771 item, if it covers more, keeps the rest of its range."""
    pp = {(p['unit'], p['part']): p for p in S['parts']}
    by = collections.defaultdict(list)
    for o in ops: by[(o['p']['unit'], o['p']['part'])].append(o)
    out79 = []
    for it in items79:
        it = dict(it); add = []
        spans = [(p, a, b) for p, a, b in it.get('at', [])] or [(p, pos, pos) for p, pos, _ in it.get('otherReadings', [])]
        for part, a, b in spans:
            p = pp.get((it['unit'], part))
            if p is None: continue
            for o in by[(it['unit'], part)]:
                ca, cb = ppos(p, o['i1'], o['i2'])
                hit = (ca < b and a < cb) if (b > a and cb > ca) else ((a <= ca <= b) if cb == ca else (ca <= a <= cb))
                if not hit or o.get('gone'): continue
                if o['w71'] is None:   # 1773 alone differs there
                    pg3 = page73(S, o.get('k73'), o.get('lf73')) or '1773'
                    if (ca, cb) == (a, b) and o['w73'] and it.get('otherPassage') is not None and mc.letters(o['w73']) == mc.letters(it['otherPassage']):
                        add.append('1773 reads as 1779 (%s). %s' % (pg3, w71_as06(o)))
                    elif o['w73'] and cb > ca and a <= ca and cb <= b:
                        add.append('1773: %s%s (%s). %s' % (o['w73'], '' if (ca, cb) == (a, b) else ' where 1806 has "%s"' % p['text'][ca:cb], pg3, w71_as06(o)))
                    else: continue
                    o['gone'] = True; rec['1779 items: 1773 alone differs there'] += 1
                    continue
                pg = page71(o['lf71'])
                s73 = o['s73']
                both = s73 == 'as71'
                if (ca, cb) == (a, b) and o['w71'] and it.get('otherPassage') is not None and mc.letters(o['w71']) == mc.letters(it['otherPassage']):
                    add.append('1771 and 1773 read as 1779 (%s).' % pg if both else '1771 reads as 1779 (%s). %s' % (pg, s73_words(s73)))
                    o['gone'] = True; rec['1779 items: 1771 reads as 1779'] += 1
                elif (ca, cb) == (a, b) or (a <= ca and cb <= b and cb > ca):
                    who = '1771 and 1773' if both else '1771'
                    if o['w71']: add.append('%s: %s%s (%s).%s' % (who, o['w71'], '' if (ca, cb) == (a, b) else ' where 1806 has "%s"' % p['text'][ca:cb], pg,
                                                                 '' if both else ' ' + s73_words(s73)))
                    else: add.append('Not in %s (%s).%s' % (who, pg, '' if both else ' ' + s73_words(s73)))
                    o['gone'] = True; rec['1779 items: 1771 differs from 1779 there'] += 1
                else:
                    # the 1771 difference covers more: the 1771 item keeps its range but for the 1779 item's
                    o.setdefault('cut', []).append((a, b)); o.setdefault('near79', []).append(it['id'])
                    ref = '{%d}' % id(o)
                    if not o['w71']: add.append(('Not in 1771 and 1773: see %s.' if both else 'Not in 1771: see %s.') % ref)
                    else: add.append(('1771 and 1773 have other words here: see %s.' if both else '1771 has other words here: see %s.') % ref)
                    rec['1779 items: inside a longer 1771 item'] += 1
        if add: it['content'] = it['content'] + ' ' + ' '.join(add)
        out79.append(it)
    return out79


def w71_as06(o):
    """How 1771 is known to read as 1806 at a difference of 1773 alone."""
    src = o.get('w71src') or ('dublin' if o['src'] == 'ocr' else 'reader')
    if src == 'reader': return '1771 reads as 1806.'
    return ('1771 reads as 1806 on the London film.' if src == 'london' else 'The Dublin reprint of 1771 reads as 1806.') + ' (OCR)'


def s73_words(s73):
    if s73 == '=': return '1773 reads as 1806.'
    if s73 == 'as71': return '1773 reads as 1771.'
    if isinstance(s73, tuple): return '1773: %s.' % s73[1].rstrip('.,;:')
    return '1773 not read.'


def ocr79(S, o):
    """1779 at a difference of 1771 that no 1779 item covers: 'as71' where the OCR of the 1779 film has the 1771 reading, else
    '=' (the 1779 collation, mro_r79.py, read every place of one to three words where that OCR differs)."""
    p = o['p']
    if o['i1'] == o['i2'] and o.get('passage') is not None:
        ws = o['passage']['words']
        a = align_lo(ws, S['Ws']['L79'], 0.6)
        return 'as71' if a and not (set(a[3].values()) & S['used79']) else '='
    w = None if o['w71'] is None else [t[0] for t in mc.tokens(o['w71'])]
    r = ocr_at(S, p, ('L79',), o['i1'], o['i2'], w)
    return 'as71' if r == 'as71' else '='


def ocr_filter(ops, V, rec):
    """The differences the script found that the OCR, not the print, may have made. (a) Word for word, each word of 1771 differs from
    that of 1806 only as OCR misreadings do (noise71), unless the same pair of words stands at two places or more (coalier for
    collier, Guiney for Guinea: the spelling of the print). (b) A difference that the Dublin OCR gives with no 1773 copy to agree,
    only the London film's poor OCR (settle71 'X'), with words that are not words (more than one in ten), a word broken at a line
    end, or five words that another
    difference of the unit also has (the OCR read the lines of the page out of order)."""
    def pairs(o):
        a = [t[0] for t in mc.tokens(ptext(o['p'], o['i1'], o['i2']))]; b = [t[0] for t in mc.tokens(o['w71'] or '')]
        return [(x, y, o['i1'] + k) for k, (x, y) in enumerate(zip(a, b)) if x != y] if len(a) == len(b) and a else None

    def noise71(x, y, i):
        """y, which is no word of the collection, is x as the OCR misreads it (noise73, or the end of a word lost at a line end); or
        y is x without the first letter, at the head of a part (the large initial of a chapter)."""
        if i == 0 and x.endswith(y) and len(x) - len(y) == 1: return True
        if V.get(y, 0) > 0 or mc.spelling(x, y): return False
        return noise73(x, y) or (len(y) >= 3 and x.startswith(y))
    rec_ = collections.Counter(pr[:2] for o in ops if o['src'] == 'ocr' and o['w71'] for pr in (pairs(o) or []))
    g5 = collections.defaultdict(collections.Counter)
    for o in ops:
        if o['w71']:
            ws = [t[0] for t in mc.tokens(o['w71'])]
            for g in {tuple(ws[i:i + 5]) for i in range(len(ws) - 4)}: g5[o['p']['unit']][g] += 1
    out = []
    for o in ops:
        if o['src'] == 'ocr' and o['w71']:
            pr = pairs(o)
            if pr and all(noise71(x, y, i) and rec_[(x, y)] < 2 for x, y, i in pr):
                rec['script differences that OCR misreading explains (not an item)'] += 1; continue
            if (o.get('cls') or ('', '', ''))[2] == 'X':
                ws = [t[0] for t in mc.tokens(o['w71'])]
                if (sum(V.get(w, 0) == 0 for w in ws) > max(0, len(ws) // 10) or re.search(r'[^\W\d_]- ', o['w71'])
                        or any(g5[o['p']['unit']][tuple(ws[i:i + 5])] > 1 for i in range(len(ws) - 4))):
                    rec['script differences from the Dublin OCR alone, lines out of order or not words (not an item)'] += 1
                    o['p'].setdefault('_unread', []).append((o['i1'], o['i2'])); continue
        out.append(o)
    return out


def kind_of(o):
    if o['w71'] is None: return 'otherwise' if o['i2'] > o['i1'] and o['w73'] else ('not73' if o['i2'] > o['i1'] else 'only73')
    if o['i2'] == o['i1']: return 'dropped'
    return 'changed' if o['w71'] else 'added'


def item_of(o, S):
    """A difference as an item of the layer (without its id)."""
    p = o['p']; a, b = ppos(p, o['i1'], o['i2']); k = kind_of(o)
    pg71 = page71(o['lf71']) if not o.get('intro') else None
    pg73 = page73(S, o.get('k73'), o.get('lf73'))
    s73, s79 = o['s73'], o.get('s79', '=')
    it = {'id': '', 'unit': p['unit'], 'placed': True}
    if k in ('otherwise', 'not73', 'only73'):
        w = pg73 or '1773'
        r71 = w71_as06(o)
        if k == 'otherwise': it.update({'type': '1773 reads otherwise', 'content': '1773: %s (%s). %s' % (o['w73'], w, r71), 'otherPassage': o['w73']})
        elif k == 'not73': it.update({'type': 'not in 1773', 'content': 'Not in 1773 (%s). %s' % (w, r71.replace('reads as 1806', 'has these words'))})
        else: it.update({'type': 'in 1773 only', 'content': '1773 has these words here (%s). %s' % (w, r71.replace('reads as 1806', 'has not'))})
        if k == 'only73': it['otherPassage'] = o['w73']
        pages = w; link = LINK % (S['Ws'][o['k73']].item, o['lf73']) if o.get('k73') and o.get('lf73') is not None else None
    else:
        when = {'=': 'after 1771', 'as71': 'after 1779' if s79 == 'as71' else 'after 1773', None: 'after 1771 or 1773'}.get(s73, 'after 1771 and after 1773') if not isinstance(s73, tuple) else 'after 1771 and after 1773'
        who = {'=': '1771', 'as71': '1771, 1773 and 1779' if s79 == 'as71' else '1771 and 1773'}.get(s73, '1771') if not isinstance(s73, tuple) else '1771'
        rest = '' if s73 == 'as71' else ' ' + s73_words(s73)
        if o.get('how73') == 'ocr' and s73 in ('=', 'as71') and o['src'] != 'ocr' and rest: rest = rest[:-1] + ' (OCR).'
        if o.get('intro'):
            it.update({'type': 'added after 1773', 'content': 'Not in 1771 and 1773: the Introduction is Millar\'s rewriting (1779) of the Preface of 1771 and 1773, which has not this paragraph (the Preface of 1771 is in the appendix).'})
            pages, link = '1771, Preface, pp. i-xv', LINK71 % 4
        else:
            pages = pg71 + ('; ' + pg73 if pg73 and s73 not in ('=', None) else '')
            link = LINK71 % o['lf71'] if o['lf71'] is not None else None
            if k == 'changed':
                it.update({'type': 'changed ' + when, 'content': '%s: %s (%s).%s' % (who, o['w71'], pages, rest), 'otherPassage': o['w71']})
            elif k == 'added':
                it.update({'type': 'added ' + when, 'content': 'Not in %s (%s).%s' % ({'1771': '1771'}.get(who, who.replace(', 1773 and', ', 1773 or').replace(' and ', ' and ')), pages,
                                                                                       ' 1773 has these words.' if s73 == '=' else rest)})
            else:
                it.update({'type': 'dropped ' + when, 'content': '%s %s these words here (%s).%s' % (who, 'has' if who == '1771' else 'have', pages,
                                                                                                    ' 1773 has not.' if s73 == '=' else rest),
                           'otherPassage': o['w71']})
        if o['src'] == 'ocr' and not o.get('intro'): it['content'] += ' (OCR)'
        if o.get('tail'): it['content'] += ' ' + o['tail']
    if k in ('changed', 'added', 'otherwise', 'not73'):
        cut = sorted(o.get('cut', []))
        rng = []; x = a
        for ca, cb in cut:
            if cb <= ca: continue   # a word of 1779 that 1806 drops, inside the stretch: its mark stands within this one's
            if ca > x: rng.append([p['part'], x, ca])
            x = max(x, cb)
        if x < b: rng.append([p['part'], x, b])
        it['passage'] = p['text'][a:b]; it['at'] = rng
    else:
        it['otherReadings'] = [[p['part'], a, ' ' + (o['w71'] if o['w71'] is not None else o['w73'])]]
    it['otherPages'] = pages
    if link: it['otherLink'] = link
    it['_o'] = o
    return it


def build_layer():
    """The items of the layer changes-1771-1779: the 1779 items (merged) and those of 1771 and 1773, in text order."""
    import hashlib, mro_r79
    S = full(); V, Ws = S['V'], S['Ws']
    S['D3'] = {tuple(Ws['D71'].words[i:i + 3]) for i in range(len(Ws['D71'].words) - 2)}
    S['L3'] = {k: {tuple(Ws[k].words[i:i + 3]) for i in range(len(Ws[k].words) - 2)} for k in ('L73', 'G73')}
    S['used79'] = set()
    for p in S['parts']:
        al = p['al'].get('L79')
        if al:
            S['used79'].update(al[3].values())
            for tag, i1, i2, j1, j2 in al[1]:
                if tag == 'replace': S['used79'].update(range(j1, j2))
    # the 1779 items, as the layer of 1.1 held them
    W79 = mro_r79.load_witnesses(V)
    items79, rep79 = mro_r79.layer_items(W79)
    assert hashlib.sha256(json.dumps(items79, ensure_ascii=False, sort_keys=True).encode()).hexdigest() == H79, 'the 1779 items changed'
    ev, veto, rec, lists, CH = evidence(S)
    ops = ocr_filter(settle(ev, veto, rec), S['V'], rec)
    for o in ops: o['s79'] = ocr79(S, o) if o['w71'] is not None else '='
    items79m = c79_merge(items79, ops, S, rec)
    for a, b in zip(items79, items79m):
        assert {k: v for k, v in a.items() if k != 'content'} == {k: v for k, v in b.items() if k != 'content'} and b['content'].startswith(a['content'])
    its = [item_of(o, S) for o in ops if not o.get('gone')]
    TX = json.load(open(os.path.join(ED, 'text.json'), encoding='utf-8'))
    U = {u['id']: u for u in TX['units']}
    # not placed: the Introduction (Int.1, 2, 15, 16) and the order of C4.2.13
    for uid, pid in INTRO.items():
        pr, lf = U[pid]['pages'][0]['printed'], U[pid]['pages'][0]['leaf']   # the first page of the paragraph in the appendix
        its.append({'id': '', 'unit': uid, 'placed': False, 'type': 'in the Preface of 1771',
                    'content': '1771 has this paragraph, worded otherwise, in its Preface: see the appendix, %s (1771, p. %s). The Introduction is Millar\'s '
                               'rewriting (1779) of the Preface of 1771 and 1773; the two were not compared word by word.' % (pid, pr),
                    'otherPages': '1771, p. %s' % pr, 'otherLink': LINK71 % lf, '_o': {'p': {'unit': uid, 'part': 't'}, 'i1': -1}})
    its.append({'id': '', 'unit': R2ORDER['unit'], 'placed': False, 'type': 'order changed after 1771', 'content': R2ORDER['content'],
                'otherPages': page71(R2ORDER['leaf']), 'otherLink': LINK71 % R2ORDER['leaf'], '_o': {'p': {'unit': R2ORDER['unit'], 'part': 't'}, 'i1': 10 ** 6}})
    order = {u['id']: n for n, u in enumerate(TX['units'])}
    its.sort(key=lambda i: (order[i['unit']], i['_o']['p']['part'] != 't', i['_o']['p']['part'], i['_o']['i1']))
    ids = {}
    for n, it in enumerate(its, 1):
        it['id'] = 'c71.%04d' % n; ids[id(it['_o'])] = it['id']
    for it in items79m:
        it['content'] = re.sub(r'\{(\d+)\}', lambda m_: ids[int(m_.group(1))], it['content'])
    S['meta'] = {it['id']: {k: it['_o'].get(k) for k in ('src', 'cls', 'key', 'also', 'pri')} for it in its}
    for it in its: it.pop('_o')
    allit = items79m + its
    allit.sort(key=lambda i: (order[i['unit']], (i.get('at') or i.get('otherReadings') or [['t', 10 ** 6]])[0][0] != 't',
                              (i.get('at') or i.get('otherReadings') or [['t', 10 ** 6]])[0][0], (i.get('at') or i.get('otherReadings') or [['t', 10 ** 6]])[0][1]))
    # no two items mark the same characters
    sp = collections.defaultdict(list)
    for i in allit:
        for p, a, b in i.get('at', []): sp[(i['unit'], p)].append((a, b, i['id']))
    over = [(k, x, y) for k, v in sp.items() for x, y in zip(sorted(v), sorted(v)[1:]) if y[0] < x[1]]
    if over:
        byid = {i['id']: i for i in allit}
        for k, x, y in over: print('OVERLAP', k, json.dumps(byid[x[2]], ensure_ascii=False)[:400], '\n   ', json.dumps(byid[y[2]], ensure_ascii=False)[:400])
    assert not over, over[:5]
    for i in allit:
        u = U[i['unit']]
        for p, a, b in i.get('at', []):
            t = u['text'] if p == 't' else u['notes'][int(p[1:])]['text']
            assert 0 <= a < b <= len(t)
    S['rec'], S['lists'] = rec, lists
    return S, allit, items79m, its, rep79


# measured in round 1 and round 2 (mro_r71.py apply1 and the check of round 2, work/millar_ranks/r71/out2/)
RATES = {'sample': 30, 'right': 27, 'corrected': 2, 'unsure': 1,   # the check: the 2 corrections change no word the layer uses
         'settled': (15, 13, 13),   # E-settled: sampled, read, confirm the script
         'noise': (20, 3),          # E-noise: sampled, at least so many hold a reading of 1771
         'B': (20, 12, 11), 'B_rest': 167,   # B: sampled, read, read as 1806; the word places of the class not sampled
         'noise_all': 631}          # the places the script set aside as OCR noise (none is an item)


def r2_missed():
    """Round 2: the places it was given and those it did not find on its pages (key -> its note)."""
    out, tried = {}, set()
    for f in sorted(glob.glob(os.path.join(R, 'out2', 'c*.json'))):
        for c in json.load(open(f, encoding='utf-8'))['checks']:
            if c['verdict'] in ('absent', 'found', 'not on these pages'):
                tried.add(c['key'])
                if c['verdict'] == 'not on these pages': out[c['key']] = c.get('note', '')
    return tried, out


def description(S, items):
    rec = S['rec']; nread = sum(v for k, v in rec.items() if k.startswith('places read ('))
    tried, missed = r2_missed()
    nr = len(S['lists']['notread']) + len(SKIP) + len(S['lists']['passages_notread'])
    R_ = RATES
    return ('The readings of London 1771 (the first edition), London 1773 (the second) and London 1779 (the third, Millar\'s last '
            'revision) where they differ from this text. Each card names the print and its page. The items c79 are those of the 1779 '
            'collation (tools/transcription/mro_r79.py), unchanged but for a sentence on 1771 and 1773 where their reading there is known. '
            'The items c71 are those of 1771 and 1773. A type "after 1773" means that 1771 and 1773 have the reading and 1779 has this '
            'text; "after 1771" means that 1773 has this text; "after 1779" means that 1771, 1773 and 1779 have the reading; "after 1771 '
            'or 1773" means that 1773 was not read there. '
            'How they were found: the OCR of the Dublin reprint of 1771 (another setting of the same text), of two copies of London 1773 '
            'and of the 1779 film was aligned word by word with each paragraph and note of this text. Where the Dublin reprint agrees on '
            'real words with 1773, or with the OCR of the London film, the script took the reading; those cards end in "(OCR)" and may '
            'keep a fault of the OCR. The other places '
            '(%d places and %d passages) were read on the page images of the London 1771 film, and of 1773 where needed, by Claude Sonnet. '
            'Claude Opus checked a sample of %d of these readings and read %d whole pages for %d places that the first reading did not '
            'find. The edges of an item come from a word diff of each stretch read, so a rewritten passage gives several cards. '
            'Error measured: of the %d readings checked, %d were right, %d were corrected without a change to any word the layer uses, and '
            '%d stayed unsure (it is not in the layer). Of %d places the script settled, %d were read and %d confirm it. Of %d places the '
            'script set aside as OCR noise, at least %d hold a reading of 1771. Of %d word places where the Dublin OCR has no reading and '
            '1773 has this text, %d were read and %d of them read as this text. Of the %d places the second reading was given, %d (%d%%) '
            'were not on its pages. '
            'Not compared: capitals, accents, punctuation, italics, word division and section headings; the Introduction against the '
            'Preface of 1771 and 1773 (the edition prints the Preface of 1771 as an appendix, P71); the order of paragraphs (one change of '
            'order is given, in C4.2.13); the %d places the script set aside as OCR noise; %d word places where the Dublin OCR has no '
            'reading and 1773 has this text; and %d places that were not read, or read only in part, or left unsure (docs/OPEN_PROBLEMS.md '
            'lists them). The 1779 reading at a '
            'difference of 1771 is that of the 1779 OCR. Misprints of every print stay as printed. tools/transcription/mro_r71.py.'
            % (nread, rec['passages read'], R_['sample'], len(json.load(open(os.path.join(R, 'round2.json'), encoding='utf-8'))['chosen']),
               len(tried), R_['sample'], R_['right'], R_['corrected'], R_['unsure'], *R_['settled'], *R_['noise'], *R_['B'],
               len(tried), len(missed), round(100 * len(missed) / len(tried)), R_['noise_all'], R_['B_rest'], nr))


def cmd_write():
    """The layer changes-1771-1779 (it replaces changes-1779) and its marks in work/millar_ranks/data.json. Run after mro_data.py
    (a fresh data.json) and before convert_millar_ranks.py."""
    S, items, i79, its, rep79 = build_layer()
    L = {'format': 'nle-layer/1', 'edition': 'millar-ranks-1806', 'layer': LAYER, 'kind': 'variants',
         'base': 'Edinburgh 1806, the fourth edition (Garrett 2006)',
         'other': ('London 1771, the first edition, read on the ECCO film (archive.org %s) with the Dublin reprint of 1771 (%s); London '
                   '1773, the second edition, read on the ECCO film (%s) and the Michigan copy (%s); London 1779, the third edition, read on '
                   'the ECCO film (%s) and its reissue of 1781' % (WIT['L71'][1], WIT['D71'][1], WIT['L73'][1], WIT['G73'][1], WIT['L79'][1])),
         'description': description(S, items), 'items': items}
    with open(os.path.join(ED, 'layers', LAYER + '.json'), 'w', encoding='utf-8') as f:
        json.dump(L, f, ensure_ascii=False, indent=1); f.write('\n')
    old = os.path.join(ED, 'layers', 'changes-1779.json')
    if os.path.exists(old): os.remove(old)   # the 1779 items are in this layer now
    PBT = json.load(open(os.path.join(ED, 'edition.json'), encoding='utf-8'))['viewer']['pageBreak']
    mc.mark_data(os.path.join(W, 'data.json'), items, OLD_TITLE, PBT)
    tried, missed = r2_missed()
    with open(os.path.join(R, 'write.json'), 'w', encoding='utf-8') as f:
        json.dump({'counts': dict(sorted(S['rec'].items())), 'types': collections.Counter(i['type'] for i in items),
                   'notread': S['lists']['notread'], 'skip': sorted(SKIP), 'passages_notread': S['lists']['passages_notread'],
                   'round2_tried': sorted(tried), 'round2_missed': missed, 'added_kept71': S['lists']['added_kept71'],
                   'moved': S['lists']['moved']}, f, ensure_ascii=False, indent=1)
    print('items', len(items), '(c79 %d, of them with a sentence on 1771 or 1773 %d; c71 %d)' % (
        len(i79), sum(1 for a in i79 if '1771' in a['content'] or '1773' in a['content']), len(its)))
    print(collections.Counter(i['type'] for i in its).most_common())
    print('not read', len(S['lists']['notread']), '+ skip', len(SKIP), '+ passages', len(S['lists']['passages_notread']),
          '; round 2 tried', len(tried), 'missed', len(missed))
    print(L['description'])


SAMPLE2 = 30        # round 2: the sample of round 1's readings (the coordinator's rule: 30 where 50 would pass the budget)
OPUS_UNIT = 0.013   # dollars for Claude Opus on an item of round 1's size
BUDGET2 = 1.5       # dollars for round 2: $7 in all, round 1 about $5.5 at the rates of CHANGES_LAYERS.md


if __name__ == '__main__':
    {'stats': cmd_stats, 'plan': cmd_plan, 'cands': cmd_cands, 'apply1': cmd_apply1, 'round2': cmd_round2, 'write': cmd_write}[sys.argv[1]]()
