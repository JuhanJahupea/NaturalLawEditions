# mam_1749.py: the changes of wording of the second edition of Hutcheson and Moor's Meditations (Glasgow: R. and A. Foulis,
# 1749, two volumes) against the text of aurelius-meditations-1742 (Glasgow 1742, the first), dated by the third (1752).
# Usage: python3 -I tools/transcription/mam_1749.py collate   the collation only: counts, work/aurelius/c1749/places.json
#        python3 -I tools/transcription/mam_1749.py cands     the collation, the crops and the batches of the first reading
#                                                             (work/aurelius/c1749/img/, in/; jobs:
#                                                             work/open_problems/readers/aurelius_1749_round1.json)
#        python3 -I tools/transcription/mam_1749.py round2    the crops and batches of the second reading (img2/, in2/, keys2.json,
#                                                             jobs2.json; mam_j23.py round2 writes the one jobs file)
#        python3 -I tools/transcription/mam_1749.py write     after the readings (out/, out2/): editions/<ed>/layers/changes-1749.json
#                                                             and its marks in work/aurelius/data.json (run after mam_data.py)
# Witnesses (work/aurelius/ia/, archive.org djvu OCR): of 1749, F the ECCO film (bim_eighteenth-century_the-meditations-of-the-
# e_marcus-aurelius-emperor_1749_1 and _2) and G the Google scan of another copy (meditationsempe00gatagoog, vol. 1;
# meditationsempe02gatagoog, vol. 2); of 1752, the film (..._1752) and the Google scan (meditationsempe03gatagoog). Volume 1 of
# 1749 holds the introduction and Books I-VI, volume 2 Books VII-XII, the Maxims and the Apology. The title page, the errata leaf
# and the advertisement of 1742 are not compared (1749 has no errata leaf and no advertisement).
# Method (collate). Each part of a unit (the text, each note of six words or more) is aligned word by word with the body of each
# 1749 copy (mil_collate.py: s and f one letter, accents and capitals aside; 1749 sets a small letter after a full stop). The
# differences of the two copies are put together into places: a place is a stretch of the text where one copy or both read
# otherwise, between words both copies read as the text. At each place:
#   - one copy reads the text (or the same letters divided otherwise): an OCR fault of the other, no change;
#   - both copies read the same other words: a change, confirmed by the two OCRs, where every word is a word of the collection's
#     texts; where the two readings differ only by period spellings (mil_collate.spelling, SPELL), a change of spelling, not
#     listed;
#   - words that both copies add where a page ends, and that are words of a note of the 1742 text nearby, are the 1749 footnotes
#     in the OCR stream, not a change; so are words of the 1742 text nearby that a note's stream holds (a note run over a page);
#   - else the difference of each copy is sorted as in mro_r79.py (mil_collate.classify): where both are OCR confusions, no
#     change; the other places go to the readers.
# The readers (READ49_PROMPT_MAM.md) copy what 1749 prints at each place from crops of the lines of both copies. Round 1: Claude
# Sonnet the places for the readers, Claude Opus a sample of the script's decisions (SAMPLE). Round 2: Claude Sonnet the places
# whose first crop was faulty, every settled place of the kinds in ALLREAD and a sample of the others (SAMPLE2); Claude Opus a third
# of the Sonnet places of round 1 and the faulty places again.
# write: Claude Opus's reading over Claude Sonnet's; each difference at a place sorted (spelling, word division, contraction,
# change), the rest decided one by one (DECIDE); every contraction of 1742 looked up in the readings and the OCR of the 1749
# copies; 1752 dates each item by script: the 1752 OCRs (film, Google copy) read the 1749 words, or the 1742 words, between the
# same words before and after.
import collections, difflib, glob, json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mil_collate as mc

ROOT = mc.ROOT
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from nle import Split

ED = 'aurelius-meditations-1742'
EDD = os.path.join(ROOT, 'editions', ED)
W = os.path.join(ROOT, 'work', 'aurelius')
IA = os.path.join(W, 'ia')
R = os.path.join(W, 'c1749')
DATA = os.path.join(W, 'data.json')
JOBS = os.path.join(ROOT, 'work', 'open_problems', 'readers')
PROMPTS = os.path.join(ROOT, 'tools', 'transcription')
FILM = 'bim_eighteenth-century_the-meditations-of-the-e_marcus-aurelius-emperor_'
# key: (djvu file, archive.org item, image folder, file prefix, label)
WIT = {'F1': (FILM + '1749_1', FILM + '1749_1', 'img49', 'f49a', '1749, film, vol. 1'),
       'F2': (FILM + '1749_2', FILM + '1749_2', 'img49', 'f49b', '1749, film, vol. 2'),
       'G1': ('meditationsempe00gatagoog', 'meditationsempe00gatagoog', 'img49', 'g49a', '1749, Google copy, vol. 1'),
       'G2': ('meditationsempe02gatagoog', 'meditationsempe02gatagoog', 'img49', 'g49b', '1749, Google copy, vol. 2'),
       'H1': ('meditationsempe01gatagoog', 'meditationsempe01gatagoog', 'img49', 'h49a', '1749, Michigan copy, vol. 1'),
       'C': (FILM + '1752', FILM + '1752', 'img52', 'f52', '1752, film'),
       'D': ('meditationsempe03gatagoog', 'meditationsempe03gatagoog', 'img52', 'g52', '1752, Google copy')}
COPIES = 'FGH'   # the 1749 copies (H: volume 1 only)
VOL2 = {'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'Max', 'Apol'}
SKIP = {'Tit', 'Err', 'Adv'}
PB = '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>'   # edition.json viewer.pageBreak
TITLE = 'reading of 1749'   # the layer's otherTitle: the title of the d58 spans
PER = 30   # places per reader
# period spellings of one word that mil_collate.spelling does not take: (1742, 1749), folded (s as f)
SPELL = {('pronunciation', 'pronuntiation'), ('cefar', 'caefar'), ('facrififing', 'facrificing'), ('fuffife', 'fuffice'),
         ('publick', 'public'), ('inacceffable', 'inacceffible'), ('vitiouf', 'viciouf'), ('feperate', 'feparate'),
         ('fupreme', 'fupream'), ('knowlege', 'knowledge'), ('poffefff', 'poffeff'), ('eighthly', 'eightly'),
         ('pompeij', 'pompeii'), ('furprifed', 'furprized'), ('preceeding', 'preceding'), ('intire', 'entire'),
         ('organifation', 'organization'), ('organifed', 'organized'), ('denyed', 'denied'), ('fatiffyed', 'fatiffied')}


HEADW = {mc.fold(w) for w in 'the meditations of m antoninus b maxims stoics gatakers gataker apology'.split()}


def even(xs, most):
    """xs cut into the fewest batches of at most most items, of even sizes."""
    n = -(-len(xs) // most) if xs else 0
    return [xs[len(xs) * i // n:len(xs) * (i + 1) // n] for i in range(n)]


def line_y(line):
    ys = sorted((b[1] + b[3]) / 2 for w, b in line)
    return ys[len(ys) // 2]


def rows_of(lines, body, P):
    """The body lines of a leaf in rows: lines whose middles stand within a third of the text's line pitch P (the Google copies
    give each column of a row a line of its own)."""
    rows = []
    for li in sorted(body, key=lambda li: line_y(lines[li])):
        y = line_y(lines[li])
        if rows and y - rows[-1][0] < P / 3: rows[-1][1].append(li)
        else: rows.append([y, [li]])
    return rows


def pitch(Wt):
    """The line pitch of the text of a copy: the median distance between rows."""
    ds = []
    for lf, (_, _, lines) in enumerate(Wt.leaves):
        ys = sorted(line_y(lines[li]) for li in Wt.body[lf])
        ds += [b - a for a, b in zip(ys, ys[1:]) if b - a > 0]
    ds.sort()
    return ds[len(ds) // 2] if ds else 0


def columns(Wt, lf, lines, P):
    """The lines of a leaf in reading order, as lists of word indices. The notes of 1749 and 1752 are set in smaller type in two
    columns at the foot of the page; the OCR of the film reads each line across both, the OCR of the Google copies reads the
    right column first. The notes are the rows at the foot of the page set closer than 0.72 of the text's line pitch (two
    pitches in three, and the first two); where most of their lines are divided at the gutter (a gap near the middle of the
    text block, or a rule the OCR reads as |) or stand in one half, the words left of the gutter are read first, then those
    right of it."""
    body = Wt.body[lf]
    plain = [[(li, wi) for wi in range(len(lines[li]))] for li in body]
    if not body or not P: return plain
    real = lambda w: re.search(r'[^\W_]', w[0])
    ends = [(min(w[1][0] for w in lines[li] if real(w)), max(w[1][2] for w in lines[li] if real(w))) for li in body if any(real(w) for w in lines[li])]
    if not ends: return plain
    x0 = sorted(a for a, b in ends)[len(ends) // 2]; x1 = sorted(b for a, b in ends)[len(ends) // 2]   # the margins
    wd = Wt.leaves[lf][0]; mid = (x0 + x1) / 2
    # lines of the film's edge or of a stain: outside the text block, or taller than two lines
    junk = {li for li in body if all(w[1][0] > x1 + 0.01 * wd or w[1][2] < x0 - 0.01 * wd for w in lines[li])
            or max(w[1][3] - w[1][1] for w in lines[li]) > 2 * P}
    rows = rows_of(lines, [li for li in body if li not in junk], P)
    ys = [r[0] for r in rows]; d = [b - a for a, b in zip(ys, ys[1:])]
    zone = None
    for r in range(1, len(rows)):
        rest = d[r:]
        if len(rest) >= 2 and rest[0] < 0.72 * P and rest[1] < 0.72 * P and sum(x < 0.72 * P for x in rest) >= 2 * len(rest) / 3:
            zone = r; break
    if zone is None: return plain
    zl = [li for y, lis in rows[zone:] for li in lis]

    def divided(li):
        ws = sorted((w[1][0], w[1][2], w[0]) for w in lines[li])
        if any(not real((w, None)) and abs((a + b) / 2 - mid) <= 0.04 * wd for a, b, w in ws if '|' in w): return True
        rw = [(a, b) for a, b, w in ws if real((w, None))]
        if all(b <= mid + 0.02 * wd for a, b in rw) or all(a >= mid - 0.02 * wd for a, b in rw): return True
        return any(b0 - a1 >= 0.008 * wd and abs((a1 + b0) / 2 - mid) <= 0.04 * wd for (_, a1), (b0, _) in zip(rw, rw[1:]))
    if sum(map(divided, zl)) < 0.6 * len(zl) or not any(any(real(w) and (w[1][0] + w[1][2]) / 2 >= mid for w in lines[li]) for li in zl):
        return plain
    zs = set(zl) | junk
    out = [[(li, wi) for wi in range(len(lines[li]))] for li in body if li not in zs]
    left, right = [], []
    for li in zl:
        l = [(li, wi) for wi, w in enumerate(lines[li]) if (w[1][0] + w[1][2]) / 2 < mid]
        r = [(li, wi) for wi, w in enumerate(lines[li]) if (w[1][0] + w[1][2]) / 2 >= mid]
        if l: left.append(l)
        if r: right.append(r)
    Wt.split_leaves = getattr(Wt, 'split_leaves', 0) + 1
    return out + left + right + [[(li, wi) for wi in range(len(lines[li]))] for li in body if li in junk]


def clean(Wt, V):
    """The stream of a copy rebuilt: the running heads the Witness kept dropped (a first line of a leaf with THE MEDITATIONS,
    ANTONINUS, MAXIMS, GATAKER'S or APOLOGY in it), the notes read column by column (columns()), and words divided at a line
    end joined where the joined form is a known word (as mil_collate.Witness does)."""
    vlines = []
    P = pitch(Wt)
    for lf, (_, _, lines) in enumerate(Wt.leaves):
        b = Wt.body[lf]
        if b:
            ws = [mc.fold(x) for w, _ in lines[b[0]] for x in mc.WORDRE.findall(w)]
            if len(ws) <= 10 and any(w in ('meditationf', 'antoninuf', 'maximf', 'apology', 'gatakerf') for w in ws):
                Wt.dropped_heads = getattr(Wt, 'dropped_heads', 0) + 1; Wt.body[lf] = b[1:]
        for vl in columns(Wt, lf, lines, P): vlines.append((lf, vl))
    toks = []
    for lf, vl in vlines:
        n = len(toks)
        for li, wi in vl:
            for m in mc.WORDRE.finditer(lines_of(Wt, lf)[li][wi][0]): toks.append((mc.fold(m.group()), lf, li, wi))
        if len(toks) > n: toks[-1] = toks[-1] + ('end',)
    out = []; i = 0
    while i < len(toks):
        t = toks[i]
        w = lines_of(Wt, t[1])[t[2]][t[3]][0]
        if len(t) == 5 and i + 1 < len(toks) and re.search(r'[-¬]\W*$', w) and mc.WORDRE.findall(w) \
                and mc.fold(mc.WORDRE.findall(w)[-1]) == t[0] and V.get(t[0] + toks[i + 1][0], 0) > 0:
            u = toks[i + 1]; out.append((t[0] + u[0], t[1], t[2], t[3], u[1], u[2], u[3])); i += 2; continue
        out.append(t[:4]); i += 1
    Wt.toks = out
    Wt.words = [t[0] for t in Wt.toks]
    Wt.ix = collections.defaultdict(list)
    for i in range(len(Wt.words) - 4): Wt.ix[tuple(Wt.words[i:i + 5])].append(i)
    return Wt


def lines_of(Wt, lf): return Wt.leaves[lf][2]


IAD = {'H1': os.path.join(W, 'ia49m')}   # the folder of each download


def witnesses(V, keys=WIT):
    return {k: clean(mc.Witness(os.path.join(IAD.get(k, IA), WIT[k][0] + '_djvu.xml'), WIT[k][1], os.path.join(W, WIT[k][2]), WIT[k][3], vocab=V), V) for k in keys}


def text_units():
    """The units of work/aurelius/data.json as the converter splits them (the text of text.json); the marks of an earlier run
    of this script set aside."""
    D = json.load(open(DATA, encoding='utf-8'))
    return [u for u in Split(D['sections'], lambda s: {'id': s['id'], 'div': s['book']}, PB, TITLE).units]


def parts_of(u):
    return [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]


OCRBAD = 'fltijbhrdmkcn'   # what the OCR of these films makes of a long s or of a ligature with it (mhv_early.py)
LOOK = set('ceonuarilthbfjvyk')   # letters the OCR takes for one another (mhv_early.py)


def noise(a, b):
    """b (an OCR reading, folded letters) differs from a (the text) only as the OCR of these films goes wrong: a letter for a
    like letter (mil_collate.PAIRS), or one to three letters the OCR makes of a long s or a ligature (ct, st, fi, ff) where a has
    an f (long s folded), c or t (mhv_early.noise). Letters b adds where a has none are not noise."""
    ops = [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != 'equal']
    if not ops: return False
    for tag, i1, i2, j1, j2 in ops:
        x, y = a[i1:i2], b[j1:j2]
        if tag == 'replace' and len(x) == 1 and len(y) == 1 and (x, y) in mc.PAIRS: continue
        if x and set(x) & set('fct') and len(x) <= 3 and len(y) <= 3 and all(ch in OCRBAD for ch in y): continue
        return False
    return True


def is_spelling(tt, wt):
    if len(tt) != len(wt): return False
    for a, b in zip(tt, wt):
        if a == b: continue
        if (a, b) in SPELL: continue
        if not mc.spelling(a, b): return False
    return True


def align_full(T, Wk, near=None):
    """The alignment of the text tokens T with the stream of a copy, as mil_collate.align, with the equal blocks kept:
    (share of T matched, ops [(tag, i1, i2, j1, j2)] covering T, j absolute) or None. near: a stretch of the stream (the
    unit's text) where a note too short or too garbled for mil_collate.locate is looked for (from 100 tokens before it to 400
    after it)."""
    r = mc.locate(T, Wk)
    if (not r or r[2] < 0.4) and near:
        r = locate_near(T, Wk, max(0, near[0] - 100), min(len(Wk.words), near[1] + 400))
    if not r or r[2] < 0.4: return None
    a0, a1, _ = r
    sm = difflib.SequenceMatcher(None, T, Wk.words[a0:a1], autojunk=False)
    ops = []; got = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal': got += i2 - i1; ops.append((tag, i1, i2, a0 + j1, a0 + j2)); continue
        if tag == 'insert' and (i1 == 0 or i2 == len(T)): continue   # the window runs on into the text around
        if i1 == 0 and j2 - j1 > i2 - i1: j1 = j2 - (i2 - i1)
        if i2 == len(T) and j2 - j1 > i2 - i1: j2 = j1 + (i2 - i1)
        ops.append(('delete' if j1 == j2 else tag, i1, i2, a0 + j1, a0 + j2))
    if got / max(1, len(T)) < 0.4: return None
    return got / max(1, len(T)), ops


def locate_near(T, Wk, lo, hi):
    """The window of the stream within [lo, hi) that best holds the tokens T (share of the letters matched, fuzzy): (a0, a1,
    share) or None."""
    n = len(T); best = None; tl = ''.join(T)
    for s0 in range(lo, max(lo + 1, hi - n + 1)):
        win = Wk.words[s0:s0 + n]
        if not win or win[0] != T[0] and win[-1] != T[-1] and not set(win) & set(T): continue
        sc = sum(1 for w in set(win) if w in T and len(w) > 2)
        if best is None or sc > best[0]: best = (sc, s0)
    if not best or best[0] < max(2, n // 4): return None
    s0 = best[1]; a0, a1 = max(0, s0 - 3), min(len(Wk.words), s0 + n + 3)
    sm = difflib.SequenceMatcher(None, T, Wk.words[a0:a1], autojunk=False)
    got = sum(b.size for b in sm.get_matching_blocks())
    return a0, a1, got / n


def grams(ws, k=3): return {tuple(ws[i:i + k]) for i in range(len(ws) - k + 1)}


def strip_pool(w, pool, keep):
    """The indices of w without the runs of four tokens or more whose 3-grams are in pool and not in keep: the words of the 1749
    footnotes in the stream of the text, or of the text in the stream of a note (a note run over a page)."""
    n = len(w); cov = [False] * n
    for i in range(n - 2):
        g = tuple(w[i:i + 3])
        if g in pool and g not in keep: cov[i] = cov[i + 1] = cov[i + 2] = True
    out = []; i = 0
    while i < n:
        j = i + 1
        while j < n and cov[j] == cov[i]: j += 1
        if not (cov[i] and j - i >= 4): out.extend(range(i, j))
        i = j
    return out


def offsets(ws):
    """Letter offsets of each token in the joined string."""
    out = []; k = 0
    for w in ws: out.append((k, k + len(w))); k += len(w)
    return out


class Reading:
    """A copy's reading of one part: its tokens (stream indices; words of notes or text in the stream set aside), their words,
    and the letter opcodes of the text against them."""
    def __init__(self, T, Wk, ops, pool, keep, count, key):
        toff = offsets(T); tlen = toff[-1][1] if T else 0
        self.W = Wk; self.idx = []; self.lops = []; c = 0
        for tag, i1, i2, j1, j2 in ops:
            if tag == 'equal': js = list(range(j1, j2))
            else:
                js = [j1 + q for q in strip_pool(Wk.words[j1:j2], pool, keep)]
                if len(js) < j2 - j1: count['note or text words set aside (%s)' % key] += 1
            ta = toff[i1][0] if i1 < len(T) else tlen
            tb = toff[i2 - 1][1] if i2 > i1 else ta
            xs = ''.join(Wk.words[j] for j in js)
            if tag == 'equal': self.lops.append(('equal', ta, tb, c, c + len(xs)))
            else:
                for t2, a, b, x, y in difflib.SequenceMatcher(None, ''.join(T[i1:i2]), xs, autojunk=False).get_opcodes():
                    self.lops.append((t2, ta + a, ta + b, c + x, c + y))
            self.idx += js; c += len(xs)
        self.words = [Wk.words[j] for j in self.idx]; self.off = offsets(self.words)
        self.inv = [({'insert': 'delete', 'delete': 'insert'}.get(t2, t2), x, y, a, b) for t2, a, b, x, y in self.lops]
        self.touched = set()
        for t2, a, b, x, y in self.lops:
            if t2 == 'equal': continue
            if t2 == 'insert': self.touched.add(('g', a)); continue
            self.touched.update(('p', i) for i in range(a, b)); self.touched.update(('g', i) for i in range(a + 1, b))


def at_op(ops, x, side):
    """The position on the other side for letter position x: for side 'a' the first, for side 'b' the last of the positions
    the ops give it (a change at x, an insertion at x included)."""
    got = []
    for tag, i1, i2, j1, j2 in ops:
        if not (i1 <= x <= i2): continue
        if tag == 'equal': got.append(j1 + (x - i1))
        elif tag == 'insert' or i1 < x < i2 or (x == i1 and side == 'a') or (x == i2 and side == 'b'): got.append(j1 if side == 'a' else j2)
    if not got: return 0 if side == 'a' or not ops else ops[-1][4]
    return min(got) if side == 'a' else max(got)


def tok_span(offs, a, b):
    """The tokens whose letters meet [a, b) (for an empty stretch, the token it falls inside, or none between tokens)."""
    if a == b:
        inside = [i for i, (x, y) in enumerate(offs) if x < a < y]
        if inside: return inside[0], inside[0] + 1
        k = sum(1 for x, y in offs if y <= a); return k, k
    got = [i for i, (x, y) in enumerate(offs) if x < b and y > a]
    if got: return got[0], got[-1] + 1
    k = sum(1 for x, y in offs if y <= a); return k, k


def bounds(offs, ta, tb, at):
    """The letter bounds of tokens [ta, tb); an empty span stands at letter position at."""
    return (offs[ta][0], offs[tb - 1][1]) if tb > ta else (at, at)


def cores(rds):
    """The stretches of the text's letters that every reading changes, widened to the ops that touch them in every reading."""
    tch = None
    for r in rds.values(): tch = set(r.touched) if tch is None else tch & r.touched
    if not tch: return []
    merged = []
    for a, b in sorted((i, i + 1) if kind == 'p' else (i, i) for kind, i in tch):
        if merged and a <= merged[-1][1]: merged[-1][1] = max(merged[-1][1], b)
        else: merged.append([a, b])
    out = []
    for a, b in merged:
        while True:
            a0, b0 = a, b
            for r in rds.values():
                for tag, i1, i2, j1, j2 in r.lops:
                    if tag == 'equal': continue
                    if (i1 < b and i2 > a) or (i1 == i2 and a <= i1 <= b) or (a == b and i1 <= a <= i2): a, b = min(a, i1), max(b, i2)
            if (a, b) == (a0, b0): break
        if out and a <= out[-1][1]: out[-1][1] = max(out[-1][1], b); continue
        out.append([a, b])
    return out


def widen(toff, a, b, rds):
    """The text tokens of a core [a, b) and the tokens of each reading at them, widened until both sides hold whole tokens:
    (ta, tb, {k: (xa, xb)})."""
    ta, tb = tok_span(toff, a, b)
    for _ in range(8):
        A, B = bounds(toff, ta, tb, a)
        xs = {}; na, nb = ta, tb
        for k, r in rds.items():
            fa, fb = at_op(r.lops, A, 'a'), at_op(r.lops, B, 'b')
            xa, xb = tok_span(r.off, fa, fb); xs[k] = (xa, xb)
            RA, RB = bounds(r.off, xa, xb, fa)
            sa, sb = tok_span(toff, at_op(r.inv, RA, 'a'), at_op(r.inv, RB, 'b'))
            if sb > sa:
                if nb > na: na, nb = min(na, sa), max(nb, sb)
                else: na, nb = sa, sb
        if (na, nb) == (ta, tb): return ta, tb, xs
        ta, tb = na, nb
    return ta, tb, xs


WEIRD = re.compile(r'[^\W\d_][^A-Za-zſæœÆŒ’\'\-\s.,;:!?]+[^\W\d_]|^[(\[{<]|[(\[{<][^\W\d_]')


def collate():
    V = mc.vocabulary()
    Ws = witnesses(V)
    units = [u for u in text_units() if u['div'] not in SKIP]
    places = []; share = collections.defaultdict(list); count = collections.Counter()
    ALL.clear()
    for x in units:
        ALL.update(grams([t[0] for t in mc.tokens(x['text'])]))
        for nt in x.get('notes', []): ALL.update(grams([t[0] for t in mc.tokens(nt['text'])]))
    for ui, u in enumerate(units):
        v = '2' if u['div'] in VOL2 else '1'
        near = units[max(0, ui - 2):ui + 3]
        notepool = set(); textpool = set(); NEARW.clear()
        for x in near:
            textpool |= grams([t[0] for t in mc.tokens(x['text'])])
            for nt in x.get('notes', []):
                nw = [t[0] for t in mc.tokens(nt['text'])]; notepool |= grams(nw); NEARW.update(nw)
        for part, text in parts_of(u):
            tk = mc.tokens(text); T = [t[0] for t in tk]
            if len(T) < 6: count['parts under six words'] += 1; continue
            if part == 't': here = {}
            al = {k: align_full(T, Ws[k + v], here.get(k)) for k in COPIES if k + v in Ws}
            if part == 't': here = {k: (x[1][0][3], x[1][-1][4]) for k, x in al.items() if x}
            for k in al: share[(part == 't', k)].append(al[k][0] if al[k] else 0)
            al = {k: x for k, x in al.items() if x}
            for k, x in al.items():
                for tag, i1, i2, j1, j2 in x[1]: COVER[k + v].update(range(j1, j2))
            if not al:
                count['parts not aligned in 1749'] += 1
                places.append({'unit': u['id'], 'vol': v, 'part': part, 'i1': 0, 'i2': len(T), 'at': [0, len(text)], 'text': text,
                               'tt': T, 'before': '', 'after': '', 'class': 'part not aligned', 'copies': {}})
                continue
            pool = notepool if part == 't' else textpool; keep = grams(T)
            rds = {k: Reading(T, Ws[k + v], x[1], pool, keep, count, k) for k, x in al.items()}
            # 1752: the film (C) and the Google copy (D), for dating and as a tie-break
            if part == 't': here52 = {}
            a52 = {k: align_full(T, Ws[k], here52.get(k)) for k in ('C', 'D')}
            if part == 't': here52 = {k: (x[1][0][3], x[1][-1][4]) for k, x in a52.items() if x}
            for k in a52: share[(part == 't', k)].append(a52[k][0] if a52[k] else 0)
            r52 = {k: Reading(T, Ws[k], x[1], pool, keep, collections.Counter(), k) for k, x in a52.items() if x}
            places += sort_part(u, part, text, tk, T, rds, v, V, count, r52)
    extra = extras(Ws, V)
    for key in sorted(share): print('text' if key[0] else 'notes', key[1], 'mean share', round(sum(share[key]) / len(share[key]), 3), len(share[key]))
    return places, Ws, units, V, count, extra


ALL = set()   # the 3-grams of the whole text and notes
NEARW = set()   # the words of the notes of the units around the one collated
COVER = collections.defaultdict(set)   # the stream tokens of each copy that the parts align with
SETTLED = []   # the places settled as OCR, with why (for the sample)


def extras(Ws, V):
    """Runs of eight words or more of a copy's stream that no part of the text aligns with, mostly known words, three words of
    which in a row also stand in another copy and nowhere in the edition: words 1749 may have added (a note, a sentence)."""
    out = []
    for key, Wk in Ws.items():
        if len(key) != 2: continue
        cov = COVER[key]; n = len(Wk.words); i = 0
        others = [Ws[k] for k in Ws if len(k) == 2 and k != key and k[1] == key[1]]
        og = [set(zip(o.words, o.words[1:], o.words[2:])) for o in others]
        while i < n:
            if i in cov: i += 1; continue
            j = i
            while j < n and j not in cov: j += 1
            ws = Wk.words[i:j]
            if len(ws) >= 8 and sum(1 for w in ws if V.get(w, 0) and len(w) > 1) >= 0.6 * len(ws):
                gs = [g for g in zip(ws, ws[1:], ws[2:]) if all(len(w) > 1 and V.get(w, 0) for w in g) and g not in ALL]
                shared = [g for g in gs if any(g in x for x in og)]
                if len(shared) >= 2:
                    out.append({'copy': key, 'j': [i, j], 'leaf': Wk.toks[i][1], 'words': ' '.join(ws), 'shared': len(shared),
                                'ocr': Wk.original(i, j)})
            i = j
    return out


def sort_part(u, part, text, tk, T, rds, v, V, count, r52):
    """The places of one part: its cores (the letters every aligned copy changes), each with its class."""
    toff = offsets(T); t = ''.join(T)

    def place(ta, tb, cls, xs, use):
        if tb > ta: a, b = tk[ta][1], tk[tb - 1][2]
        else: a = b = tk[ta - 1][2] if ta > 0 else 0
        c = {'unit': u['id'], 'vol': v, 'part': part, 'i1': ta, 'i2': tb, 'at': [a, b], 'text': text[a:b], 'tt': T[ta:tb],
             'before': text[tk[max(0, ta - 4)][1]:tk[ta - 1][2]] if ta > 0 else '',
             'after': text[tk[tb][1]:tk[min(len(tk), tb + 4) - 1][2]] if tb < len(tk) else '', 'class': cls, 'copies': {}}
        for k in use:
            r = rds[k]; xa, xb = xs[k]; js = r.idx[xa:xb]
            at = js[0] if js else (r.idx[xa] if xa < len(r.idx) else (r.idx[-1] + 1 if r.idx else 0))
            c['copies'][k] = {'words': r.words[xa:xb], 'j': [js[0], js[-1] + 1] if js else [at, at],
                              'ocr': r.W.original(js[0], js[-1] + 1) if js else ''}
        return c
    out = []; seen = set()

    def settle(why):
        count[why] += 1
        c = place(ta, tb, why, xs, sorted(rds))
        SETTLED.append({'unit': u['id'], 'vol': v, 'part': part, 'i1': ta, 'i2': tb, 'text': ' '.join(tw), 'at': c['at'],
                        'before': c['before'], 'words': c['text'], 'after': c['after'],
                        'copies': {k: ' '.join(rw[k]) for k in rw}, 'j': {k: x['j'] for k, x in c['copies'].items()}, 'why': why})
    def shared_new():
        """The copies share a run of three words that the edition does not have anywhere (words 1749 may have added)."""
        gs = [{g for g in grams(rw[k]) if all(len(w) > 1 and V.get(w, 0) for w in g)} for k in rw]
        return bool(set.intersection(*gs) - ALL) if gs else False
    for a, b in cores(rds):
        ta, tb, xs = widen(toff, a, b, rds)
        # an elided word is one place: you’ll, don’t, ’tis
        ea, eb = ta, tb
        while ea > 0 and ea < len(tk) and text[tk[ea - 1][2]:tk[ea][1]] in ('’', "'"): ea -= 1
        while 0 < eb < len(tk) and text[tk[eb - 1][2]:tk[eb][1]] in ('’', "'"): eb += 1
        if (ea, eb) != (ta, tb) and eb > ea: ta, tb, xs = widen(toff, toff[ea][0], toff[eb - 1][1], rds)
        if (ta, tb) in seen: continue
        seen.add((ta, tb))
        tw = T[ta:tb]; tl = ''.join(tw)
        rw = {k: rds[k].words[xs[k][0]:xs[k][1]] for k in rds}
        rl = {k: ''.join(x) for k, x in rw.items()}
        if not tl and not any(rl.values()): count['empty'] += 1; continue
        if any(x == tl for x in rl.values()): settle('ocr (a copy reads the text)'); continue
        if any(divided(tw, rw[k]) for k in rds): settle('ocr (a copy reads the text: a word divided, notes or a head between)'); continue
        if not tw and all(note_words(rw[k]) for k in rds): settle('ocr (the copies add words of the notes around)'); continue
        if ta == 0 and all(initial(tl, rl[k]) for k in rds): settle('ocr (the first word: its initial letter)'); continue
        orig = {k: rds[k].W.original(rds[k].idx[xs[k][0]], rds[k].idx[xs[k][1] - 1] + 1) if xs[k][1] > xs[k][0] else '' for k in rds}
        seg = text[tk[ta][1] - (1 if tk[ta][1] > 0 and text[tk[ta][1] - 1] in "’'" else 0):tk[tb - 1][2]] if tb > ta else ''
        cls, why, cand, votes = vote(tw, seg, rw, rl, orig, V)
        lost = [k for k in rds if not rw[k] and tw and gap_lost(rds[k], xs[k][0])]
        if cls is not None and lost and len(lost) == sum(1 for k in rds if not rw[k]) and len(lost) < len(rds) and \
                all(votes[k] in (0, None) for k in rds if k not in lost):
            settle('ocr (a copy loses words where its OCR leaves a gap)'); continue
        if cls is not None and cls.startswith('read'):
            # a copy that reads none of the candidates, or a reading no other copy has, may be aligned wrongly here (notes or a
            # page end between): the text is looked for in its stream near the place, with three words on either side
            again = False
            for k in rds:
                vk = votes[k]
                if vk == 0 or (vk is not None and cand[vk] and sum(1 for x in votes.values() if x == vk) > 1): continue
                r = rds[k]; xa = xs[k][0]
                jh = r.idx[min(xa, len(r.idx) - 1)] if r.idx else 0
                if found_near(r.W, jh, T[max(0, ta - 3):ta], tw, T[tb:tb + 3], V):
                    votes[k] = 0; again = True; count['a copy reads the text a little way off'] += 1
            if again:
                got = {x for x in votes.values() if x is not None}
                if got == {0}: settle('ocr (the copies read the text, one of them a little way off)'); continue
        if cls is None:
            if why == 'garbled' and (len(tw) > 2 or shared_new()): cls = 'read'
            else: settle('ocr (%s)' % why); continue
        bef, aft = T[max(0, ta - 3):ta], T[tb:tb + 3]
        hint = {k: hint52(r, toff[ta][0] if ta < len(toff) else (toff[-1][1] if toff else 0)) for k, r in r52.items()}
        in52 = lambda c: {k: found_near(r52[k].W, hint[k], bef, c, aft, V) for k in r52}
        other = [cand[i] for i in set(votes.values()) if i not in (None, 0)]
        if not other and any(y52['text'].values() for y52 in [{'text': in52(tw)}]):
            settle('ocr (1749 garbled; 1752 reads the text)'); continue
        weak = cls in ('read', 'read (one copy or one engine)') and len(other) == 1 and \
            not (any(k.startswith('F') and votes[k] not in (None, 0) for k in votes) and any(k[0] in 'GH' and votes[k] not in (None, 0) for k in votes))
        y52 = {'text': in52(tw)}
        if other: y52['other'] = in52(other[0])
        if weak and any(y52['text'].values()) and not any(y52.get('other', {}).values()):
            settle('ocr (one copy or engine of 1749 reads otherwise; 1752 reads the text)'); continue
        use = sorted(k for k in rds if votes.get(k) is not None) or sorted(rds)
        out.append(place(ta, tb, cls, xs, use))
        out[-1]['votes'] = {k: (' '.join(cand[i]) if i is not None else None) for k, i in votes.items()}
        out[-1]['y1752'] = {w: {k: bool(x) for k, x in d.items()} for w, d in y52.items()}
        out[-1]['other'] = other[0] if other else None
    # places that overlap are one place
    out.sort(key=lambda c: (c['i1'], c['i2']))
    merged = []
    for c in out:
        near = merged and (c['i1'] < merged[-1]['i2'] or (c['i1'] <= merged[-1]['i2'] + 2 and 'read' in c['class'] + merged[-1]['class']))
        if near:
            m = merged[-1]
            if c['i2'] > m['i2']:
                count['places joined'] += 1
                m['i2'] = c['i2']; m['tt'] = T[m['i1']:m['i2']]; m['at'][1] = c['at'][1]; m['text'] = text[m['at'][0]:m['at'][1]]
                m['after'] = c['after']; m['class'] = 'read'
                for k, x in c['copies'].items():
                    if k in m['copies']:
                        y = m['copies'][k]; j1, j2 = min(y['j'][0], x['j'][0]), max(y['j'][1], x['j'][1])
                        y['j'] = [j1, j2]; y['words'] = rds[k].W.words[j1:j2]; y['ocr'] = rds[k].W.original(j1, j2)
            else: count['places inside another'] += 1
            continue
        merged.append(c)
    return merged


EXPAND = [("don’t", "do not"), ("can’t", "cannot"), ("won’t", "will not"), ("shan’t", "shall not"), ("isn’t", "is not"),
          ("doesn’t", "does not"), ("didn’t", "did not"), ("’tis", "it is"), ("’twas", "it was"), ("’twill", "it will"),
          ("t’other", "the other"), ("you’ll", "you will"), ("we’ll", "we will"), ("they’ll", "they will"), ("i’ll", "i will"),
          ("what’s", "what is"), ("there’s", "there is"), ("it’s", "it is"), ("that’s", "that is"), ("he’s", "he is"),
          ("here’s", "here is"), ("who’s", "who is")]


def expanded(seg, elide=False):
    """The text of a place with its contractions written out (don’t, do not; ’tis, it is), as folded tokens; None if it has none.
    elide: with its elisions written out too (elided())."""
    x = seg.lower().replace("'", '’')
    y = x
    for a, b in EXPAND: y = re.sub(r'(?<![^\W\d_])' + re.escape(a) + r'(?![^\W\d_])', b, y)
    if y == x: return None
    return elided(y) if elide and elided(y) else [t[0] for t in mc.tokens(y)]


def elided(seg):
    """The text of a place with its elisions written out (form’d, formed; cou’d, could; heav’n, heaven), as folded tokens: a
    spelling, counted and not listed; None if it has none."""
    x = seg.replace("'", '’')
    y = re.sub(r'ou’d\b', 'ould', x)
    y = re.sub(r'([^\W\d_])’d\b', r'\1ed', y)
    y = re.sub(r'([^\W\d_])’n\b', r'\1en', y)
    y = re.sub(r'([^\W\d_])’st\b', r'\1est', y)
    return [t[0] for t in mc.tokens(y)] if y != x else None


def spelling_tokens(tw, c):
    """Words of the same number, each the same or a period spelling of the other (SPELL, mil_collate.spelling, spell_pair)."""
    if len(tw) != len(c) or list(tw) == list(c): return False
    return all(a == b or (a, b) in SPELL or is_spelling([a], [b]) or spell_pair([a], [b], '') for a, b in zip(tw, c))


def ratio(a, b): return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


VE = collections.Counter()   # the folded words of the editions in English


def english():
    """The vocabulary of the editions whose text is English (the and and a twentieth of its words or more)."""
    if VE: return VE
    for f in sorted(glob.glob(os.path.join(ROOT, 'editions', '*', 'text.json'))):
        c = collections.Counter()
        for u in json.load(open(f, encoding='utf-8'))['units']:
            for t in [u.get('text', '')] + [n.get('text', '') for n in u.get('notes', [])]:
                c.update(mc.fold(m.group()) for m in mc.WORDRE.finditer(t))
        tot = sum(c.values())
        if tot and (c['the'] + c['and']) / tot > 0.05: VE.update(c)
    return VE


def clean_word(ws, orig, V):
    """A reading of real English words (five times or more in the English editions; no single stray letter but a, i and o)
    whose OCR has no stray marks."""
    E = english()
    return bool(ws) and all(E.get(w, 0) >= 5 and (len(w) > 1 or w in ('a', 'i', 'o')) for w in ws) and not WEIRD.search(orig)


def vote(tw, seg, rw, rl, orig, V):
    """The class of a place from the copies' readings. The candidates are the text, the text with its contractions written out,
    and each copy's reading where it is real words with no stray marks in its OCR. Each copy votes for the candidate its
    letters come nearest (a ratio of 0.7 or more; the text first where two are as near), or for none (garbled). Returns
    (class or None, why, candidates, votes): None where the script settles the place as the OCR's.
    The film (F) and the Google copies (G, H) are read by different OCR engines; G and H by the same one."""
    tl = ''.join(tw)
    cand = [list(tw)]
    el = elided(seg); ex = expanded(seg); exel = expanded(seg, True)
    for c in (el, ex, exel):
        if c and c not in cand: cand.append(c)
    for k in sorted(rw):
        if clean_word(rw[k], orig[k], V) and rw[k] not in cand: cand.append(list(rw[k]))
    if tw and any(not rw[k] for k in rw) and [] not in cand: cand.append([])   # words left out
    votes = {}
    for k in rw:
        x = rl[k]; best = None
        for i, c in enumerate(cand):
            cl = ''.join(c)
            r = 1.0 if x == cl else ratio(cl, x) if (cl and x) else 0.0
            if i == 0 and x and (noise(tl, x) or mc.longs(tl, x) or mc.ocr_letters(tl, x)):
                r = max(r, 0.95 if clean_word(rw[k], orig[k], V) else 1.0)
            if r >= 0.7 and (best is None or r > best[1] + 1e-9): best = (i, r)
        votes[k] = best[0] if best else None
    got = collections.Counter(v for v in votes.values() if v is not None)
    if not got: return None, 'garbled', cand, votes
    if set(got) == {0}: return None, 'the copies read the text, with the OCR\'s errors', cand, votes
    if 0 in got: return 'read', '', cand, votes      # one copy reads the text, another something else
    if len(got) > 1: return 'read', '', cand, votes  # the copies read different things
    i = next(iter(got)); c = cand[i]
    exact = {k for k in rw if votes[k] == i and rw[k] == c}
    indep = any(k.startswith('F') for k in exact) and any(k[0] in 'GH' for k in exact)
    if c == el or spelling_tokens(tw, c) or is_spelling(tw, c) or (len(tw) == 1 and is_spelling(tw, [''.join(c)])) or spell_pair(tw, c, seg):
        return ('spelling (copies agree)' if len(exact) >= 2 else 'spelling (one copy)'), '', cand, votes
    if c in (ex, exel): return ('change (contraction written out, copies agree)' if exact and len([k for k in rw if votes[k] == i]) >= 2
                                else 'read (contraction written out, one copy)'), '', cand, votes
    if indep: return 'read (film and Google agree)', '', cand, votes
    return 'read (one copy or one engine)', '', cand, votes


def hint52(r, A):
    """The stream position in a 1752 copy of letter position A of the text, by its reading's letter ops."""
    if not r.idx: return 0
    x = at_op(r.lops, A, 'a')
    q = sum(1 for a, b in r.off if b <= x)
    return r.idx[min(q, len(r.idx) - 1)]


def found_near(Wk, jh, bef, tw, aft, V):
    """The text tokens tw, with the tokens before and after them, stand in the copy's stream within 250 tokens of jh: each of
    tw matched (the same letters, or letters the OCR confuses), and most of the tokens around."""
    ctx = list(bef) + list(tw) + list(aft); n = len(ctx)
    if n < 3: return False
    lo, hi = max(0, jh - 250), min(len(Wk.words), jh + 250)
    want = set(ctx)
    for s0 in range(lo, max(lo + 1, hi - n + 1)):
        win = Wk.words[s0:s0 + n + 2]
        if sum(1 for w in win if w in want) < 0.5 * n: continue
        ok = [False] * n; at = [None] * n
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ctx, win, autojunk=False).get_opcodes():
            if tag == 'equal':
                for i, j in zip(range(i1, i2), range(j1, j2)): ok[i] = True; at[i] = j
            elif tag == 'replace' and i2 - i1 == j2 - j1:
                for i, j in zip(range(i1, i2), range(j1, j2)):
                    if noise(ctx[i], win[j]) or mc.longs(ctx[i], win[j]): ok[i] = True; at[i] = j
        b = len(bef); core = ok[b:b + len(tw)]
        around = ok[:b] + ok[b + len(tw):]
        # nothing added inside the place or at its edges: the words matched stand next to one another
        span = [at[i] for i in range(max(0, b - 1), min(n, b + len(tw) + 1)) if at[i] is not None]
        if tw and (len(span) < 2 or any(y - x != 1 for x, y in zip(span, span[1:]))) and not (len(span) == len(tw) == 1): continue
        if not tw:
            # nothing between the words before and after
            if b and aft and ok[b - 1] and ok[b] and sum(around) >= 0.7 * len(around):
                sm = difflib.SequenceMatcher(None, ctx, win, autojunk=False)
                if any(m.a <= b - 1 and m.a + m.size >= b + 1 for m in sm.get_matching_blocks()): return True
            continue
        if all(core) and sum(around) >= 0.6 * max(1, len(around)): return True
    return False


def divided(tw, rw):
    """A copy's reading holds the letters of the text in order, in two pieces, with other words between them, and the text is
    divided inside a word (whi- [See B. II.] ther; with- [THE MEDITATIONS] stands): a word divided at a line or page end, with
    a note or a running head between its parts."""
    if len(rw) < 3: return False
    tl, x = ''.join(tw), ''.join(rw)
    bl = [b for b in difflib.SequenceMatcher(None, tl, x, autojunk=False).get_matching_blocks() if b.size]
    if len(bl) != 2 or bl[0].a != 0 or bl[0].b != 0 or bl[1].a != bl[0].size or bl[1].a + bl[1].size != len(tl) or bl[1].b + bl[1].size != len(x): return False
    cut = bl[0].size; k = 0
    for w in tw:
        if k < cut < k + len(w): return True
        k += len(w)
    return False


def note_words(ws):
    """Words a copy adds where the text has none, half or more of them (of three letters or more) words of the notes of the
    units around, or the words are fewer than three: the notes of a page read into the text."""
    long = [w for w in ws if len(w) > 2]
    if len(ws) < 3: return False
    return not long or sum(1 for w in long if w in NEARW) >= len(long) / 2


def initial(tl, x):
    """The first word of a part as the OCR reads it under a large initial: the letters after the initial, or a few letters."""
    return len(x) <= len(tl) and (tl.endswith(x) or len(x) <= 3 or difflib.SequenceMatcher(None, tl[1:], x[1:], autojunk=False).ratio() >= 0.75)


def spell_pair(tw, rw, text):
    """Period spellings of one word that mil_collate.spelling does not take (folded letters): SPELL; ou and u (pronouncing,
    pronuncing), c and t (pronunciation), ae and e (Caesar); an elided word written out (form’d formed, cou’d could)."""
    a, b = ''.join(tw), ''.join(rw)
    if len(rw) != 1: return False
    if len(tw) == 1:
        if (a, b) in SPELL: return True
        for tag, i1, i2, j1, j2 in mc.ops_of(a, b):
            x, y = a[i1:i2], b[j1:j2]
            if tag == 'replace' and {x, y} in ({'c', 't'}, {'ou', 'u'}, {'ae', 'e'}, {'z', 'f'}): continue
            if tag in ('insert', 'delete') and (x + y) in ('e', 'u'): continue
            if tag == 'delete' and x == 'o' and a[i2:i2 + 1] == 'u': continue   # pronouncing, pronuncing
            return False
        return True
    # an elision: two tokens of the text divided by an apostrophe, one word of the copy with e (or l) where it stands
    if len(tw) == 2 and re.fullmatch(r"[^\W\d_]+[’'][^\W\d_]+", text.strip()):
        k = len(tw[0])
        return b in (tw[0] + 'e' + tw[1], tw[0] + 'l' + tw[1])
    return False


def gap_lost(r, q):
    """Where a copy has no word for a word of the text (before its reading's token q): True if the OCR words on either side
    stand on one line with a gap of a word or more between them, or on two lines (the word is printed, the OCR lost it)."""
    if q <= 0 or q >= len(r.idx): return True
    a, b = r.W.toks[r.idx[q - 1]], r.W.toks[r.idx[q]]
    la = (a[4], a[5], a[6]) if len(a) > 4 else (a[1], a[2], a[3])
    if (la[0], la[1]) != (b[1], b[2]): return True
    line = r.W.leaves[b[1]][2][b[2]]
    ba, bb = line[la[2]][1], line[b[3]][1]
    lh = max(1, sorted(w[1][3] - w[1][1] for w in line)[len(line) // 2])
    return bb[0] - ba[2] > 1.1 * lh


def cmd_collate():
    os.makedirs(R, exist_ok=True)
    places, Ws, units, V, count, extra = collate()
    print('runs of words no part aligns with, shared by another copy:', collections.Counter(x['copy'] for x in extra))
    print('settled without a place:'); [print('  ', k, n) for k, n in sorted(count.items())]
    cnt = collections.Counter(c['class'] for c in places)
    print('places', len(places)); [print('  ', k, n) for k, n in cnt.most_common()]
    json.dump({'places': places, 'count': dict(count), 'settled': SETTLED, 'extra': extra}, open(os.path.join(R, 'places.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return places, Ws, units, V


LABEL = {'F': '1749, film', 'G': '1749, Google copy', 'H': '1749, second Google copy'}
SONNET = 25   # places a Claude Sonnet reader
SAMPLE = {'ocr (one copy or engine of 1749 reads otherwise; 1752 reads the text)': 12, 'ocr (1749 garbled; 1752 reads the text)': 4,
          'ocr (the copies read the text, one of them a little way off)': 4, 'ocr (the copies read the text, with the OCR\'s errors)': 4,
          'change (contraction written out, copies agree)': 6}   # the script's decisions Claude Opus reads again (a sample)


def crop_place(Ws, v, copies, out, region=None):
    """A stack of crops of the 1749 copies at a place (each copy's lines, one line more above and below), saved as out."""
    parts = []
    for k in 'FGH':
        if k not in copies or k + v not in Ws: continue
        Wk = Ws[k + v]; j1, j2 = copies[k]
        idx = list(range(j1, min(j2, j1 + 40))) or [max(0, j1 - 1), min(len(Wk.toks) - 1, j1)]
        for lf, im in Wk.crop(idx, pad_lines=1, maxw=1400):
            parts.append(('%s, leaf %d' % (LABEL[k], lf), im))
        if parts and k == 'F' or len({x[0].split(',')[1] for x in parts}) >= 2: break_g = True
    # the film and one Google copy (the second where it has the place): the same setting, two prints of it
    keep = [x for x in parts if x[0].startswith(LABEL['F'])]
    g = [x for x in parts if x[0].startswith(LABEL['H'])] or [x for x in parts if x[0].startswith(LABEL['G'] + ',')]
    parts = keep + g if keep or g else parts
    if not parts: return None
    mc.stack(parts, out, width=800)
    return out


def region_of(Ws, v, units, uid, part):
    """For a part that the collation could not align: the stretch of each copy between the units around it."""
    ix = [u['id'] for u in units].index(uid)
    got = {}
    for k in 'FG':
        if k + v not in Ws: continue
        Wk = Ws[k + v]; a = b = None
        for d in (-1, 1):
            for st in range(1, 5):
                if not 0 <= ix + d * st < len(units): break
                T = [t[0] for t in mc.tokens(units[ix + d * st]['text'])]
                al = align_full(T, Wk) if len(T) >= 6 else None
                if al:
                    if d < 0: a = al[1][-1][4]
                    else: b = al[1][0][3]
                    break
        if a is not None or b is not None:
            a = a if a is not None else b - 60; b = b if b is not None else a + 60
            if part != 't': b = min(b + 250, len(Wk.toks)); a = max(0, a)
            got[k] = [a, min(b, a + 120)]
    return got


def item_of(p, key, img):
    return {'key': key, 'unit': p['unit'], 'where': 'text' if p['part'] == 't' else 'note', 'image': img,
            'before': p['before'], 'words': p.get('text', p.get('words', '')), 'after': p['after']}


def cmd_cands():
    D = json.load(open(os.path.join(R, 'places.json'), encoding='utf-8'))
    V = mc.vocabulary(); Ws = witnesses(V, [k for k in WIT if len(k) == 2])
    units = [u for u in text_units() if u['div'] not in SKIP]
    U = {u['id']: u for u in units}
    for d in ('img', 'in', 'out'): os.makedirs(os.path.join(R, d), exist_ok=True)
    items = []; keys = {}
    reads = [p for p in D['places'] if p['class'].startswith('read') or p['class'] == 'part not aligned']
    for n, p in enumerate(reads):
        key = 'm%03d' % n
        if p['class'] == 'part not aligned':
            copies = region_of(Ws, p['vol'], units, p['unit'], p['part'])
            p = dict(p, before='', after='')
        else: copies = {k: c['j'] for k, c in p['copies'].items()}
        img = crop_place(Ws, p['vol'], copies, os.path.join(R, 'img', key + '.jpg'))
        if not img: print('no crop', key, p['unit'], p['part']); continue
        items.append(item_of(p, key, img)); keys[key] = {'place': n, 'unit': p['unit'], 'part': p['part'], 'i1': p['i1'], 'i2': p['i2']}
    # the sample of the script's decisions, for Claude Opus
    rnd = random.Random(1749); sample = []
    pool = collections.defaultdict(list)
    for x in D['settled']: pool[x['why']].append(('s', x))
    for x in D['places']: pool[x['class']].append(('p', x))
    for why, n in SAMPLE.items():
        for kind, x in rnd.sample(pool[why], min(n, len(pool[why]))):
            copies = x['j'] if kind == 's' else {k: c['j'] for k, c in x['copies'].items()}
            key = 'o%03d' % len(sample)
            img = crop_place(Ws, x['vol'], copies, os.path.join(R, 'img', key + '.jpg'))
            if not img: continue
            sample.append(item_of(x, key, img)); keys[key] = {'why': why, 'unit': x['unit'], 'part': x['part'], 'i1': x['i1'], 'i2': x['i2']}
    rnd.shuffle(sample)
    jobs = []
    batches = even(items, SONNET)
    for b, its in enumerate(batches):
        f = os.path.join(R, 'in', 'r%02d.json' % b)
        json.dump({'items': its}, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'MAM49 r%02d: the Meditations, Glasgow 1749, read on the page, %d places' % (b, len(its)), 'model': 'Claude Sonnet',
                     'prompt': 'Read %s and follow it. Read %s and write %s.' % (os.path.join(PROMPTS, 'READ49_PROMPT_MAM.md'), f,
                                                                               os.path.join(R, 'out', 'r%02d.json' % b))})
    f = os.path.join(R, 'in', 'o00.json')
    json.dump({'items': sample}, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    jobs.append({'task': 'MAM49 o00: the Meditations, Glasgow 1749, a sample of the script\'s decisions read on the page, %d places' % len(sample),
                 'model': 'Claude Opus', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (os.path.join(PROMPTS, 'READ49_PROMPT_MAM.md'), f,
                                                                                                   os.path.join(R, 'out', 'o00.json'))})
    json.dump(keys, open(os.path.join(R, 'keys.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    os.makedirs(JOBS, exist_ok=True)
    json.dump(jobs, open(os.path.join(JOBS, 'aurelius_1749_round1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('reader places', len(items), 'in', len(batches), 'batches; sample', len(sample), '; jobs', os.path.join(JOBS, 'aurelius_1749_round1.json'))



# ---------- round 2: the places the crops of round 1 missed, all the places the 1752 tie-break settled, the places settled "a
# little way off", a sample of the other settled places (Claude Sonnet); Claude Opus reads a third of the Sonnet places of both
# rounds and every place of round 1 that was unsure or off its crop
FAULTY = ['o005', 'o006', 'o008', 'o012', 'o013', 'o014', 'o017', 'm007', 'm013', 'm026', 'm031', 'm036', 'm040', 'm064', 'm070',
          'm085', 'm092', 'm098', 'm111', 'm121', 'm122', 'm123']   # round 1: the place not in the crop, running off it, or unsure
GONE = {'m056'}   # IX.37 n1: the editors' note made from the third erratum, left out of the text in 1.1 (mam_data.py)
ALLREAD = ['ocr (one copy or engine of 1749 reads otherwise; 1752 reads the text)', 'ocr (1749 garbled; 1752 reads the text)',
           'ocr (the copies read the text, one of them a little way off)']   # the o00 sample: 2 errors in 17 settled places read
SAMPLE2 = {"ocr (the copies read the text, with the OCR's errors)": 14, 'ocr (garbled)': 12,
           'ocr (a copy reads the text: a word divided, notes or a head between)': 6, 'ocr (the first word: its initial letter)': 5,
           'ocr (the copies add words of the notes around)': 5, 'ocr (a copy loses words where its OCR leaves a gap)': 6}
OPUS = 25   # places a Claude Opus reader


def anchor(Wk, T, j, wide):
    """The stretch of a copy's stream that holds T, the 1742 words at a place and eight each side: the window of as many tokens
    (one fewer or more) within wide tokens of the place as the collation found it whose letters are likest T (a share of 0.65 or
    more; the nearer window on a tie): (a0, a1) or None."""
    if not T: return None
    tl = ''.join(T); n = len(T); best = (0.65, None, None, 0)
    lo, hi = max(0, j[0] - wide), min(len(Wk.words), j[1] + wide)
    for L in sorted({max(1, n - 1), n, n + 1}):
        for s0 in range(lo, max(lo + 1, hi - L + 1)):
            sm = difflib.SequenceMatcher(None, tl, ''.join(Wk.words[s0:s0 + L]), autojunk=False)
            if sm.real_quick_ratio() < best[0] or sm.quick_ratio() < best[0]: continue
            r = sm.ratio(); d = -abs(s0 - j[0])
            if (r, d) > (best[0], best[3]): best = (r, s0, s0 + L, d)
    return (best[1], best[2]) if best[1] is not None else None


def crop_context(Ws, x, js, T, out, wide=150, trust=True):
    """A stack of crops of the 1749 copies at a place, with the lines of the 1742 words before and after it (across a page
    break where they run over); the film and one Google copy. Where the words are not found in a copy, the place as the
    collation aligned it (trust), else the whole pages round it (two at most): (path, how) or (None, '')."""
    parts = []; got = []; how = 'lines'
    for pass_ in ('anchor', 'collation'):
        if pass_ == 'collation' and (got or not trust): break
        for k in 'FHG':
            if k not in js or k + x['vol'] not in Ws or (k == 'G' and 'H' in got) or k in got: continue
            Wk = Ws[k + x['vol']]
            r = anchor(Wk, T, js[k], wide) if pass_ == 'anchor' else (js[k][0], max(js[k][1], js[k][0] + 1))
            if r and pass_ == 'collation':   # the collation's place, if a third of the 1742 words are round it
                tw = {t for t in T if len(t) > 2}
                if len(tw & set(Wk.words[max(0, r[0] - 10):r[1] + 10])) < len(tw) / 3: r = None
            if not r: continue
            got.append(k); how = 'lines' if pass_ == 'anchor' else 'collation'
            a0, a1 = max(0, r[0] - 6), min(len(Wk.toks), r[1] + 6, r[0] + 130)   # a few words more each side: the lines round the place
            for lf, im in Wk.crop(list(range(a0, a1)), pad_lines=1, maxw=1400):
                parts.append(('%s, leaf %d' % (LABEL[k], lf), im))
            if len(got) == 2: break
    if parts:
        mc.stack(parts, out, width=900); return out, how
    k = 'F' if 'F' in js else next(iter(js), None)
    if k is None or k + x['vol'] not in Ws: return None, ''
    Wk = Ws[k + x['vol']]; j0, j1 = js[k]
    lfs = sorted({lf for i in range(max(0, j0 - 15), min(len(Wk.toks), max(j1, j0 + 1) + 5)) for lf, _ in Wk.place(i)})
    lf0 = Wk.place(min(j0, len(Wk.toks) - 1))[0][0]
    lfs = sorted(sorted(lfs, key=lambda f: abs(f - lf0))[:2])   # the leaves round the place (the collation may be a page off)
    side([('%s, leaf %d (the whole page)' % (LABEL[k], f), Wk.page(f, 900)) for f in lfs], out)
    return out, 'page'


def side(parts, out):
    """Whole pages side by side, each under its red label (a page image read whole stays legible): saved as JPEG."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(size=26)
    H = max(c.height for _, c in parts) + 40; Wd = sum(c.width + 10 for _, c in parts)
    im = Image.new('RGB', (Wd, H), 'white'); d = ImageDraw.Draw(im); x = 0
    for lab, c in parts:
        d.text((x + 8, 6), lab, fill='red', font=font); im.paste(c.convert('RGB'), (x, 40)); x += c.width + 10
    im.save(out, quality=82)


def cmd_round2():
    D = json.load(open(os.path.join(R, 'places.json'), encoding='utf-8'))
    K1 = json.load(open(os.path.join(R, 'keys.json'), encoding='utf-8'))
    V = mc.vocabulary(); Ws = witnesses(V, [k for k in WIT if len(k) == 2])
    U = {u['id']: u for u in text_units()}
    I1 = {}; O1 = {}
    for f in sorted(glob.glob(os.path.join(R, 'in', '*.json'))):
        for it in json.load(open(f, encoding='utf-8'))['items']: I1[it['key']] = it
    for f in sorted(glob.glob(os.path.join(R, 'out', '*.json'))):
        for r in json.load(open(f, encoding='utf-8'))['readings']: O1[r['key']] = r
    at = lambda x: (x['unit'], x['part'], x['i1'], x['i2'])
    P = {at(x): ('p', x) for x in D['places']}
    for x in D['settled']: P.setdefault(at(x), ('s', x))
    done = {at(K1[k]) for k in K1 if k.startswith('o') and k not in FAULTY}   # read by Claude Opus in round 1
    for d in ('img2', 'in2', 'out2'): os.makedirs(os.path.join(R, d), exist_ok=True)
    todo = [('faulty', k, P[at(K1[k])]) for k in FAULTY]
    seen = done | {at(K1[k]) for k in FAULTY}
    for why in ALLREAD:
        todo += [('settled', why, ('s', x)) for x in D['settled'] if x['why'] == why and at(x) not in seen]
    rnd = random.Random(17492)
    for why, n in SAMPLE2.items():
        pool = [x for x in D['settled'] if x['why'] == why and at(x) not in seen]
        todo += [('sample', why, ('s', x)) for x in rnd.sample(pool, min(n, len(pool)))]
    items = []; keys = {}; how = collections.Counter()
    for n, (kind, src, (pk, x)) in enumerate(todo):
        key = 'n%03d' % n
        js = {k: c['j'] for k, c in x['copies'].items()} if pk == 'p' else x['j']
        tk = [t[0] for t in mc.tokens(dict(parts_of(U[x['unit']]))[x['part']])]
        T = tk[max(0, x['i1'] - 8):x['i2'] + 8]
        img, h = crop_context(Ws, x, js, T, os.path.join(R, 'img2', key + '.jpg'), 400, kind != 'faulty')
        if not img: print('no crop', key, x['unit'], x['part']); continue
        how[kind, h] += 1
        items.append(item_of(dict(x, text=x['words']) if pk == 's' else x, key, img))   # a settled place: its words as 1742 prints them
        keys[key] = {'kind': kind, 'from': src, 'unit': x['unit'], 'part': x['part'], 'i1': x['i1'], 'i2': x['i2'], 'crop': h}
    print('round 2 places', len(items), dict(how))
    rnd.shuffle(items)
    jobs = []
    for b, its in enumerate(even(items, SONNET)):
        f = os.path.join(R, 'in2', 's%02d.json' % b)
        json.dump({'items': its}, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'MAM49 s%02d: the Meditations, Glasgow 1749, read on the page, %d places (round 2)' % (b, len(its)),
                     'model': 'Claude Sonnet', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (
                         os.path.join(PROMPTS, 'READ49_PROMPT_MAM.md'), f, os.path.join(R, 'out2', 's%02d.json' % b))})
    # Claude Opus: (a) a third of the Sonnet places of round 1 (as many of each answer), on their crops, and every faulty place
    # on its new crop; (b) a third of the other places of round 2, on the crops Claude Sonnet reads
    r1 = [k for k in sorted(O1) if k.startswith('m') and k not in FAULTY and k not in GONE]
    third = []
    for ans in ('yes', 'no', 'unsure'):
        ks = [k for k in r1 if O1[k].get('same') == ans]
        third += rnd.sample(ks, round(len(ks) / 3))
    qa = [I1[k] for k in sorted(third)] + [it for it in items if keys[it['key']]['kind'] == 'faulty']
    rest = [it for it in items if keys[it['key']]['kind'] != 'faulty']
    qb = rnd.sample(rest, round(len(rest) / 3))
    nb = 0
    for part, its in (('a', qa), ('b', qb)):
        rnd.shuffle(its)
        for its_ in even(its, OPUS):
            f = os.path.join(R, 'in2', 'q%02d.json' % nb)
            json.dump({'items': its_}, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            what = 'round 1 places and the faulty places' if part == 'a' else 'round 2 places'
            jobs.append({'task': 'MAM49 q%02d: the Meditations, Glasgow 1749, a check of %d %s (round 2)' % (nb, len(its_), what),
                         'model': 'Claude Opus', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (
                             os.path.join(PROMPTS, 'READ49_PROMPT_MAM.md'), f, os.path.join(R, 'out2', 'q%02d.json' % nb))})
            nb += 1
    for k in third: keys[k] = dict(K1[k], kind='check of round 1')
    json.dump(keys, open(os.path.join(R, 'keys2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('Claude Opus: round 1 third', len(third), '+ faulty', len(qa) - len(third), '; round 2 third', len(qb))
    return jobs


# ---------- write: the layer of the changes of 1749, and its marks in work/aurelius/data.json ----------
LINK = 'https://archive.org/details/{item}/page/n{leaf}/mode/1up'
LAYER = os.path.join(EDD, 'layers', 'changes-1749.json')
# spellings and an abbreviation the readers found that the tests below do not take (folded, s as f): 1742, 1749
ALSO = {('then', 'than'), ('quidquid', 'quicquid'), ('horace', 'hor')}
# the readings of round 1 and 2 that differ from the text at the place by more than spelling, word division and contractions,
# each decided on the reading and the image
DECIDE = {
    'm000': 'change', 'm001': 'change', 'm022': 'change', 'm032': 'change', 'm035': 'change', 'm044': 'change', 'm053': 'change',
    'm061': 'change', 'm081': 'change', 'm110': 'change', 'm113': 'change', 'm117': 'change', 'o016': 'change', 'n106': 'change',
    'm065': 'numbers', 'm066': 'numbers', 'm067': 'numbers', 'm068': 'numbers',   # X.8 n3: the fourth erratum of 1742, carried out
    'm020': 'misprint of 1749',   # "for-|with" for "forthwith", both copies
    'n172': 'misprint of 1749',   # "reasonabla"
    'm048': 'as 1742 prints',     # VIII.37 "there masters": 1742 prints "there" too; the text keeps the editors' "their"
    'm078': 'cut',                # the crop begins at the page: the words before stand on the page before; the contraction is read
}
GOT49 = {'change': 0}


def verdicts():
    """Each place read on the page: (unit, part, i1, i2) -> (key, reader, reading). Claude Opus over Claude Sonnet; a place of
    round 1 whose crop was faulty by its reading of round 2."""
    K1 = json.load(open(os.path.join(R, 'keys.json'), encoding='utf-8'))
    K2 = json.load(open(os.path.join(R, 'keys2.json'), encoding='utf-8'))
    def outs(pat):
        o = {}
        for f in sorted(glob.glob(os.path.join(R, pat))):
            for r in json.load(open(f, encoding='utf-8'))['readings']: o[r['key']] = r
        return o
    S1, O1, S2, O2 = outs('out/r*.json'), outs('out/o*.json'), outs('out2/s*.json'), outs('out2/q*.json')
    at = lambda x: (x['unit'], x['part'], x['i1'], x['i2'])
    fromfaulty = {v['from']: k for k, v in K2.items() if v.get('kind') == 'faulty'}
    V = {}; both = []
    for k, x in K1.items():
        if k in GONE: continue
        if k in fromfaulty: n = fromfaulty[k]; V[at(x)] = (n, 'Claude Opus' if n in O2 else 'Claude Sonnet', O2.get(n) or S2.get(n), 'faulty')
        elif k.startswith('o'): V[at(x)] = (k, 'Claude Opus', O1.get(k), 'o00')
        else: V[at(x)] = (k, 'Claude Opus' if k in O2 else 'Claude Sonnet', O2.get(k) or S1.get(k), 'round 1')
    for k, x in K2.items():
        if x.get('kind') in ('faulty', 'check of round 1'): continue
        V[at(x)] = (k, 'Claude Opus' if k in O2 else 'Claude Sonnet', O2.get(k) or S2.get(k), x['kind'])
    # Claude Sonnet against Claude Opus on the same places (q00-q02: a third of round 1, and the faulty places of round 2)
    for k in O2:
        s = S2.get(k) or S1.get(k)
        if s: both.append((k, s, O2[k]))
    return V, both, K1, K2


def clean_reading(s):
    s = re.sub(r'-\|\s*', '', s); s = s.replace('|', ' ')
    return s


def window(text, tk, i1, i2, reads):
    """The reading aligned with the text around the place (ten tokens each side): the region the reading covers, and the
    opcodes (tag, g1, g2, b1, b2) on the text's token indices g and the reading's tokens b."""
    lo, hi = max(0, i1 - 10), min(len(tk), i2 + 10)
    A = [t[0] for t in tk[lo:hi]]; rt = mc.tokens(reads); B = [t[0] for t in rt]
    sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
    bl = [m for m in sm.get_matching_blocks() if m.size]
    if not bl: return None
    first, last = lo + bl[0].a, lo + bl[-1].a + bl[-1].size
    ops = [(tag, lo + a1, lo + a2, b1, b2) for tag, a1, a2, b1, b2 in sm.get_opcodes() if tag != 'equal']
    # a reading that begins (or ends) with other words in place of the text's first (or last) words covers them
    for tag, g1, g2, b1, b2 in ops:
        if tag == 'replace' and b1 == 0 and g2 == first and g2 - g1 <= b2 - b1 + 1: first = g1
        if tag == 'replace' and b2 == len(B) and g1 == last and g2 - g1 <= b2 - b1 + 1: last = g2
    return {'first': first, 'last': last, 'ops': ops, 'rt': rt, 'B': B}


def contraction_of(word):
    return expanded(word)


def sort_op(text, tk, g1, g2, Bt, rt, b1, b2, reads):
    """What a difference of the reading from the text is: division, contraction, spelling or change."""
    A = [t[0] for t in tk[g1:g2]]; B = Bt[b1:b2]
    ta = text[tk[g1][1]:tk[g2 - 1][2]] if g2 > g1 else ''
    if ''.join(A) == ''.join(B): return 'division'
    ex = expanded(ta) if ta else None
    if ex and (ex == B or ''.join(ex) == ''.join(B)): return 'contraction'
    if ta:   # a part of a contraction (the "ll" of "You’ll"): the whole word, less the tokens both share at the start
        a0, a1 = tk[g1][1], tk[g2 - 1][2]
        while a0 > 0 and (text[a0 - 1].isalpha() or text[a0 - 1] in "’'"): a0 -= 1
        while a1 < len(text) and (text[a1].isalpha() or text[a1] in "’'"): a1 += 1
        ex = expanded(text[a0:a1]); full = [t[0] for t in mc.tokens(text[a0:a1])]
        if ex:
            k = 0
            while k < min(len(ex), len(full)) and ex[k] == full[k]: k += 1
            if full[k:] == A and ex[k:] == B: return 'contraction'
    el = elided(ta) if ta else None
    if el and (el == B or ''.join(el) == ''.join(B)): return 'spelling'
    if A and B and len(A) == len(B) and (is_spelling(A, B) or all((a, b) in ALSO or a == b for a, b in zip(A, B))): return 'spelling'
    if A and B and spell_pair(A, B, ta): return 'spelling'
    a, b = ''.join(A), ''.join(B)
    if len(a) > 3 and a and b and mc.spelling(a, b): return 'spelling'
    if not A and B == ['et']:
        p0 = tk[g1 - 1][2] if g1 > 0 else 0; p1 = tk[g1][1] if g1 < len(tk) else len(text)
        if '&' in text[p0:p1]: return 'spelling'
    return 'change'


def written_out(word):
    """A contraction of 1742 written out (Don’t, Do not; ’Tis, It is), with its capital."""
    x = word.replace("'", '’'); low = x.lower()
    for a, b in EXPAND:
        if low == a: return b[0].upper() + b[1:] if any(ch.isupper() for ch in x[:2]) else b
    raise ValueError(word)


def stream_index(Wk):
    d = collections.defaultdict(list)
    for i, t in enumerate(Wk.words): d[t].append(i)
    return d


def same_tok(a, b): return a == b or (len(a) > 3 and len(b) > 3 and (noise(a, b) or mc.spelling(a, b)))


def find_in(Wk, ix, bef, aft, gap=6, want=0):
    """Where the tokens bef and aft stand in a copy's stream with at most gap tokens between (all but one of each matched, all but
    two in all): (stream index after bef, the tokens between); the best match (most tokens matched, then a gap nearest want), or
    None."""
    w = Wk.words; best = None
    cands = set()
    for t in bef + aft:
        if len(t) > 3: cands.update(ix.get(t, ()))
    for c in cands:
        for s in range(max(0, c - 14), c + 1):
            if bef:
                nb = sum(same_tok(a, b) for a, b in zip(bef, w[s:s + len(bef)]))
                if nb < max(1, len(bef) - 1): continue
            else: nb = 0
            for g in range(gap + 1):
                e = s + len(bef) + g
                na = sum(same_tok(a, b) for a, b in zip(aft, w[e:e + len(aft)]))
                if na >= max(1, len(aft) - 1) and nb + na >= len(bef) + len(aft) - 2:
                    sc = (nb + na, -abs(g - want))
                    if best is None or sc > best[0]: best = (sc, s + len(bef), w[s + len(bef):e])
    return (best[1], best[2]) if best else None


def reads_as(got, x49, x42, tail=False):
    """'1749', '1742' or None: which of the two readings the tokens got stand for (tail: the tokens may begin with others, as a
    heading or the section's number). The same tokens, else the same first tokens, else letters far nearer one than the other."""
    if got is None or x49 == x42: return None
    if tail:
        e49 = got[len(got) - len(x49):] == x49 if x49 else False; e42 = got[len(got) - len(x42):] == x42 if x42 else False
        return '1749' if e49 and not e42 else '1742' if e42 and not e49 else None
    e49, e42 = got == x49, got == x42
    if e49 != e42: return '1749' if e49 else '1742'
    p49 = bool(x49) and got[:len(x49)] == x49; p42 = bool(x42) and got[:len(x42)] == x42
    if p49 != p42 and len(got) <= max(len(x49), len(x42)) + 1: return '1749' if p49 else '1742'
    r49 = ratio(''.join(got), ''.join(x49)); r42 = ratio(''.join(got), ''.join(x42))
    if max(r49, r42) >= 0.75 and abs(r49 - r42) >= 0.15: return '1749' if r49 > r42 else '1742'
    return None


def pages_of(Wk):
    """leaf -> printed page, by the offset (leaf - page) of the nearest run of two or more running heads that agree (the heads'
    figures are often misread: mil_collate.Witness.page_numbers takes them one by one)."""
    got = {}
    for lf, t in Wk.head.items():
        ns = [int(n) for n in re.findall(r'\b(\d{1,3})\b', t)]
        if len(ns) == 1: got[lf] = ns[0]
    runs = []
    for lf in sorted(got):
        o = lf - got[lf]
        if runs and runs[-1][2] == o: runs[-1][1] = lf; runs[-1][3] += 1
        else: runs.append([lf, lf, o, 1])
    runs = [r for r in runs if r[3] >= 2]
    out = {}
    for lf in range(len(Wk.leaves)):
        if not runs: break
        r = min(runs, key=lambda r: (0 if r[0] <= lf <= r[1] else min(abs(lf - r[0]), abs(lf - r[1])), -r[3]))
        if lf - r[2] > 0: out[lf] = lf - r[2]
    return out


def build_items():
    D = json.load(open(os.path.join(R, 'places.json'), encoding='utf-8'))
    V, both, K1, K2 = verdicts()
    units = text_units(); U = {u['id']: dict(parts_of(u)) for u in units}
    order = {u['id']: n for n, u in enumerate(units)}
    Vc = mc.vocabulary(); Ws = witnesses(Vc, [k for k in WIT if len(k) == 2 or k in 'CD'])
    IX = {k: stream_index(w) for k, w in Ws.items()}
    PN = {k: pages_of(Ws[k]) for k in ('F1', 'F2', 'G1', 'G2')}
    vol_of = lambda uid: '2' if uid.split('.')[0] in VOL2 else '1'
    toks = {}
    def tk_of(uid, part):
        if (uid, part) not in toks: toks[(uid, part)] = mc.tokens(U[uid][part])
        return toks[(uid, part)]
    prev_tail = {}
    for a, b in zip(units, units[1:]):
        ta = dict(parts_of(a)).get('t', ''); prev_tail[b['id']] = [t[0] for t in mc.tokens(ta)][-4:]

    def context(uid, part, i1, i2):
        T = [t[0] for t in tk_of(uid, part)]
        bef, aft = T[max(0, i1 - 4):i1], T[i2:i2 + 4]; tail = False
        if len(bef) < 2 and part == 't': bef = (prev_tail.get(uid, []) + bef)[-4:]; tail = i1 < 2
        return bef, aft, tail

    def look(keys, uid, part, i1, i2, x49, x42):
        """The reading of each copy at the place: (copy, stream index, '1749' or '1742' or None)."""
        bef, aft, tail = context(uid, part, i1, i2)
        out = []
        for k in keys:
            f = find_in(Ws[k], IX[k], bef, aft, gap=max(len(x49), len(x42)) + (6 if tail else 1), want=len(x49))
            out.append((k, f[0] if f else None, reads_as(f[1], x49, x42, tail) if f else None))
        return out

    def copies49(uid): v = vol_of(uid); return ['F' + v, 'G' + v] + (['H1'] if v == '1' else [])

    def page49(uid, part, i1, i2, x49, x42, js=None):
        """The page of 1749 (the film, else the Google copy) where the place stands, and its link."""
        v = vol_of(uid)
        for k in ('F' + v, 'G' + v):
            j = (js or {}).get(k[0])
            if j is None:
                f = look([k], uid, part, i1, i2, x49, x42)[0]; j = f[1]
            if j is None or j >= len(Ws[k].toks): continue
            lf = Ws[k].toks[j][1]; pg = PN[k].get(lf)
            name = '1749' if k[0] == 'F' else '1749 (Google copy)'
            return ('%s, vol. %s, p. %s' % (name, v, pg) if pg else '%s, vol. %s, leaf %d of the scan' % (name, v, lf)), LINK.format(item=WIT[k][1], leaf=lf)
        return '1749, vol. %s' % v, None

    def date52(uid, part, i1, i2, x49, x42):
        got = [g for _, _, g in look(['C', 'D'], uid, part, i1, i2, x49, x42) if g]
        if got and all(g == '1749' for g in got): return '1752 reads as 1749.'
        if got and all(g == '1742' for g in got): return '1752 reads as 1742.'
        if got: return 'The two 1752 copies disagree.'
        return '1752 not found by the script.'

    stats = collections.Counter(); notes = collections.defaultdict(list); outcome = {}
    items = []

    # (1) the contractions of 1742 (don't, 'tis, won't, you'll ...): written out in 1749 or kept, by the readings, by the
    # collation (both 1749 OCRs read the words written out) or by the OCR of the 1749 copies at the place
    pat = re.compile(r'(?<![^\W\d_])(' + '|'.join(re.escape(a) for a, b in EXPAND) + r')(?![^\W\d_])', re.I)
    win = {}   # the readings, aligned
    for (uid, part, i1, i2), (key, who, r, kind) in V.items():
        if not r or r.get('same') == 'unsure' or uid not in U or part not in U[uid]: continue
        w = window(U[uid][part], tk_of(uid, part), i1, i2, clean_reading(r['reads']))
        if w: win[(uid, part, i1, i2)] = (key, who, w)
    cplace = {(x['unit'], x['part'], x['i1'], x['i2']): x for x in D['places'] if x['class'].startswith('change (contraction')}
    P = {}
    for x in D['places'] + D['settled']: P.setdefault((x['unit'], x['part'], x['i1'], x['i2']), x)

    def js_of(rec):
        """The stream positions of a place in the 1749 copies (F, G, H)."""
        if not rec: return {}
        if rec.get('copies') and isinstance(next(iter(rec['copies'].values())), dict): return {k: c['j'][0] for k, c in rec['copies'].items()}
        return {k: v[0] for k, v in rec.get('j', {}).items()}
    for u in units:
        if u['id'].split('.')[0] in SKIP: continue
        for part, text in parts_of(u):
            tk = tk_of(u['id'], part)
            for m in pat.finditer(text.replace("'", '’')):
                ti = [i for i, t in enumerate(tk) if t[1] < m.end() and t[2] > m.start()]
                c1, c2 = ti[0], ti[-1] + 1
                x42 = [t[0] for t in tk[c1:c2]]; x49 = expanded(m.group(0))
                how = None; by = None; how_by = None; found = None
                for (uid, p, i1, i2), (key, who, w) in win.items():
                    if (uid, p) != (u['id'], part) or not (w['first'] <= c1 and c2 <= w['last']): continue
                    ov = [o for o in w['ops'] if o[1] < c2 and o[2] > c1 or (o[1] == o[2] and c1 < o[1] < c2)]
                    if not ov: how, by, how_by = '1742', who, 'reader'; rp = (uid, p, i1, i2); break
                    if any(set(x49) & set(w['B'][o[3]:o[4]]) - set(x42) for o in ov): how, by, how_by = '1749', who, 'reader'; rp = (uid, p, i1, i2); break
                pl = next((x for k, x in cplace.items() if k[0] == u['id'] and k[1] == part and k[2] <= c1 and c2 <= k[3]), None)
                if how is None and pl: how, how_by = '1749', 'ocrs'
                if how is None or how == '1749':
                    found = look(copies49(u['id']), u['id'], part, c1, c2, x49, x42)
                if how is None:
                    got = [g for _, _, g in found if g]
                    if got and all(g == '1749' for g in got): how, how_by = '1749', 'ocr' if len(got) == 1 else 'ocrs'
                    elif got and all(g == '1742' for g in got): how, how_by = '1742', 'ocr' if len(got) == 1 else 'ocrs'
                if how: stats['contraction decided by: %s' % how_by] += 1
                word = m.group(0).lower()
                stats['contraction %s: %s' % (word, {'1749': 'written out', '1742': 'kept', None: 'not established'}[how])] += 1
                if how is None: notes['contraction not established'].append('%s %s' % (u['id'], part))
                if how != '1749': continue
                js = {k[0]: j for k, j, g in (found or []) if j is not None and g == '1749'}
                if pl: js.update({k: c['j'][0] for k, c in pl['copies'].items()})
                elif how_by == 'reader': js.update(js_of(P.get(rp)))
                pages, link = page49(u['id'], part, c1, c2, x49, x42, js)
                d52 = date52(u['id'], part, c1, c2, x49, x42)
                if d52 == '1752 not found by the script.' and pl and pl.get('y1752'):
                    y = pl['y1752']['other']; d52 = '1752 reads as 1749.' if any(y.values()) else d52
                stats['1752: ' + d52] += 1
                other = written_out(m.group(0))
                src = {'reader': 'Read on the page by %s.' % by, 'ocrs': 'The 1749 OCRs read it so.', 'ocr': 'The 1749 OCR of one copy reads it so.'}[how_by]
                it = {'id': '', 'unit': u['id'], 'type': 'contraction written out in 1749', 'placed': True,
                      'content': '1749: “%s”. %s %s' % (other, d52, src), 'passage': text[m.start():m.end()],
                      'at': [[part, m.start(), m.end()]], 'otherPassage': other,
                      'otherReadings': [[part, m.end(), other]], 'otherPages': pages}
                if link: it['otherLink'] = link
                it['_o'] = (order[u['id']], part, tk[c1][1]); items.append(it)

    # (2) the other changes: the places read on the page whose reading differs from the text by more than spelling
    numbers = []
    for (uid, part, i1, i2), (key, who, r, kind) in sorted(V.items(), key=lambda kv: (order.get(kv[0][0], 0), kv[0][1], kv[0][2])):
        if not r: stats['place not read'] += 1; outcome[key] = 'not read'; continue
        stats['read: %s' % r['same']] += 1
        outcome[key] = {'yes': 'same', 'unsure': 'unsure'}.get(r['same'], 'same letters')
        if r['same'] == 'unsure': notes['unsure'].append('%s %s' % (uid, part)); continue
        if r['same'] != 'no' or (uid, part, i1, i2) not in win: continue
        text = U[uid][part]; tk = tk_of(uid, part); w = win[(uid, part, i1, i2)][2]
        at_place = [o for o in w['ops'] if w['first'] <= o[1] and o[2] <= w['last'] and o[2] >= i1 and o[1] <= i2]
        kinds = [sort_op(text, tk, o[1], o[2], w['B'], w['rt'], o[3], o[4], r['reads']) for o in at_place]
        real = [o for o, kd in zip(at_place, kinds) if kd == 'change']
        if kinds: outcome[key] = 'contraction' if 'contraction' in kinds else 'spelling' if 'spelling' in kinds else 'division' if 'division' in kinds else outcome[key]
        if not real:
            stats['reading: ' + ('/'.join(sorted(set(kinds))) or 'same letters (figures, stops, capitals)')] += 1; continue
        dec = DECIDE.get(key)
        assert dec, ('a reading not decided', key, uid, part, [(text[tk[o[1]][1]:tk[o[2] - 1][2]] if o[2] > o[1] else '', w['B'][o[3]:o[4]]) for o in real])
        stats['decided: ' + dec] += 1; outcome[key] = dec
        if dec == 'numbers': numbers.append((key, who)); continue
        if dec != 'change': notes[dec].append('%s %s' % (uid, part)); continue
        g1 = min(o[1] for o in real); g2 = max(o[2] for o in real); b1 = min(o[3] for o in real); b2 = max(o[4] for o in real)
        reads = clean_reading(r['reads']); rt = w['rt']
        old = text[tk[g1][1]:tk[g2 - 1][2]] if g2 > g1 else ''
        new = reads[rt[b1][1]:rt[b2 - 1][2]] if b2 > b1 else ''
        x42 = [t[0] for t in tk[g1:g2]]; x49 = w['B'][b1:b2]
        pages, link = page49(uid, part, g1, g2, x49, x42, js_of(P.get((uid, part, i1, i2))))
        d52 = date52(uid, part, g1, g2, x49, x42)
        stats['1752: ' + d52] += 1
        it = {'id': '', 'unit': uid, 'placed': True, 'otherPages': pages}
        if old and new:
            it.update({'type': 'changed in 1749', 'content': '1749: “%s”. %s Read on the page by %s.' % (new, d52, who), 'passage': old,
                       'at': [[part, tk[g1][1], tk[g2 - 1][2]]], 'otherPassage': new, 'otherReadings': [[part, tk[g2 - 1][2], new]]})
        elif old:
            it.update({'type': 'dropped in 1749', 'content': '1749 drops “%s”. %s Read on the page by %s.' % (old, d52, who), 'passage': old,
                       'at': [[part, tk[g1][1], tk[g2 - 1][2]]]})
        else:
            pos = tk[g1 - 1][2] if g1 > 0 else 0
            it.update({'type': 'words added in 1749', 'content': '1749 adds “%s”. %s Read on the page by %s.' % (new, d52, who), 'passage': '',
                       'otherPassage': new, 'otherReadings': [[part, pos, new]]})
        if link: it['otherLink'] = link
        it['_o'] = (order[uid], part, tk[g1][1] if g2 > g1 else 0); items.append(it)

    # (3) the note to X.8 with the letters (a) to (f): numbers in 1749, as the fourth erratum of 1742 asks ("239. ... read
    # numbers for these references by the small letters")
    if numbers:
        text = U['X.8']['n3']; ls = [(m.start(1), m.group(1)) for m in re.finditer(r'\(([a-f])\)', text)]
        assert [l for _, l in ls] == list('abcdef'), ls
        tk = tk_of('X.8', 'n3'); i = next(n for n, t in enumerate(tk) if t[1] == ls[0][0])
        pages, link = page49('X.8', 'n3', i, i + 1, [], ['a'])
        d52 = date52('X.8', 'n3', i, i + 1, [], ['a']); stats['1752: ' + d52] += 1
        who = sorted({w for _, w in numbers})
        it = {'id': '', 'unit': 'X.8', 'type': 'changed in 1749', 'placed': True,
              'content': 'The references by small letters, (a) to (f), are numbers in 1749, (1) to (6), as the fourth erratum of 1742 asks '
                         '(“read numbers for these references by the small letters”). %s Read on the page at (a), (b), (c) and (e) by %s; (d) and (f) not read.' % (d52, ' and '.join(who)),
              'passage': ' '.join('(%s)' % l for _, l in ls), 'at': [['n3', a, a + 1] for a, _ in ls],
              'otherPassage': ' '.join('(%d)' % n for n in range(1, 7)), 'otherReadings': [['n3', a + 1, str(n)] for n, (a, _) in enumerate(ls, 1)],
              'otherPages': pages}
        if link: it['otherLink'] = link
        it['_o'] = (order['X.8'], 'n3', ls[0][0]); items.append(it)

    items.sort(key=lambda i: i['_o'])
    sp = collections.defaultdict(list)
    for i in items:
        for p, a, b in i.get('at', []): sp[(i['unit'], p)].append((a, b))
    overlap = [(k, x, y) for k, v in sp.items() for x, y in zip(sorted(v), sorted(v)[1:]) if y[0] < x[1]]
    assert not overlap, overlap
    for n, it in enumerate(items, 1): it['id'] = 'c49.%04d' % n; it.pop('_o')
    return items, stats, notes, outcome, D, V, both, K1, K2, (Ws, IX, look, copies49, U, tk_of)


def cmd_write():
    items, stats, notes, outcome, D, V, both, K1, K2, (Ws, IX, look, copies49, U, tk_of) = build_items()
    T = collections.Counter(i['type'] for i in items)
    cw = collections.Counter(i['passage'].lower().replace("'", '’') for i in items if i['type'] == 'contraction written out in 1749')
    kept = {w: n for w, n in ((k.split(' ')[1].rstrip(':'), v) for k, v in stats.items() if k.startswith('contraction ') and k.endswith(': kept'))}
    unk = sum(v for k, v in stats.items() if k.startswith('contraction ') and k.endswith('not established'))
    unkw = {k.split(' ')[1].rstrip(':'): v for k, v in stats.items() if k.startswith('contraction ') and k.endswith('not established')}
    where = lambda x: x.split()[0] if x.split()[1] == 't' else '%s note %d' % (x.split()[0], int(x.split()[1][1:]) + 1)
    d52 = collections.Counter(re.search(r'(1752 [^.]*\.|The two 1752 copies disagree\.)', i['content']).group(1) for i in items)
    # the errata of 1742 that this text takes in (TRIAGE 18.3): what 1749 prints there
    def at49(uid, w42, w49):
        text = U[uid]['t']; tk = tk_of(uid, 't'); a = text.index(w42)
        g1 = next(n for n, t in enumerate(tk) if t[1] >= a); g2 = g1 + len(mc.tokens(w42))
        got = {g for _, _, g in look(copies49(uid), uid, 't', g1, g2, [t[0] for t in mc.tokens(w42)], [t[0] for t in mc.tokens(w49)]) if g}
        return got
    e1 = at49('I.7', 'arguing', 'confirming'); e2 = at49('IX.30', 'who perhaps', 'perhaps')
    assert e1 == {'1749'} and e2 == {'1749'}, (e1, e2)   # '1749' here: the first words given, the text's
    # the script's settlements read on the page: the kinds read in full, and the sample of the others
    samp = collections.Counter(); full = collections.Counter()
    S = {(x['unit'], x['part'], x['i1'], x['i2']): x for x in D['settled']}
    for at_, (key, who, r, kind) in V.items():
        if at_ not in S: continue
        if S[at_]['why'] in ALLREAD: full[outcome.get(key)] += 1
        else: samp[outcome.get(key)] += 1   # drawn at random: Claude Opus in round 1, the readers in round 2
    nsett = len(D['settled']); nfull = sum(1 for x in D['settled'] if x['why'] in ALLREAD)
    assert sum(full.values()) == nfull, (dict(full), nfull)
    agree = sum(1 for k, s, o in both if s['same'] == o['same']); nb = len(both); bunsure = sum(1 for k, s, o in both if s['same'] == o['same'] == 'unsure')
    nS1 = len([k for k in K1 if k.startswith('m')]); nS2 = len([k for k in K2 if k.startswith('n')])
    nO1 = len([k for k in K1 if k.startswith('o')])
    fmt = lambda c: ', '.join('%s %d' % (w, n) for w, n in sorted(c.items(), key=lambda x: -x[1]))
    desc = ('The second edition (Glasgow: R. and A. Foulis, 1749, two volumes), revised by the translators, against this text, and dated by '
            'the third (Glasgow 1752). 1749 was collated by script (tools/transcription/mam_1749.py) with the OCR of two copies: the ECCO film '
            '(archive.org %s and %s) and the Google copy (meditationsempe00gatagoog, meditationsempe02gatagoog; for volume 1 also '
            'meditationsempe01gatagoog). Where the OCRs could not settle a place, it was read on crops of the page images: Claude Sonnet '
            'read %d places (%d, then %d); Claude Opus read %d places the script had settled (24 as OCR errors, 6 as contractions written out) and, again, %d of Claude Sonnet\'s places. '
            'Every contraction of 1742 was also looked up in the OCR of the 1749 copies. '
            'Listed: %d contractions written out (%s), %d words changed and %d dropped. 1749 keeps %d contractions (%s); %d are not established '
            '(%s), where the OCR of the 1749 copies is garbled or not found. A change is given as the words that differ. Pages are those of the film, '
            'else of the Google copy. '
            'Not listed: spelling (denied for denyed, vicious for vitious), elisions written out (formed for form’d), word division '
            '(thyself for thy self), stops, capitals, italics and figures; HOR. for HORACE. and et for & (V.27); two misprints of 1749 '
            '(“for-with” for “forthwith”, V.2; “reasonabla”, Apol.4); VIII.37, where 1749 prints “there masters” as 1742 does (this text '
            'keeps the editors’ “their”). '
            '1752 (the film, archive.org %s1752, and the Google copy meditationsempe03gatagoog) dates each item by script: %s. '
            'Measured error. Of the %d places the script settled as OCR errors, the readers read all %d of three kinds (one 1749 copy reads '
            'otherwise, or 1749 is garbled, where 1752 reads the text; the copies read the text a little way off) and a random sample of '
            '%d of the other %d. In the kinds read in full %d hide a change (IX.27, “those” for “these”; the note to X.8, “such” for '
            '“these”). In the sample: %d the same, %d spelling, %d a misprint of 1749, '
            '%d unsure, and %d next to a contraction the collation missed (VII.16), which the look-up of the contractions finds. '
            'Claude Opus read %d of Claude Sonnet\'s places again: the two give the same answer at %d (%d unsure in both); at the other '
            '%d they read the same words and differ on figures that the item left out. '
            'Not compared: the %d places the readers marked unsure (%s), most of them where the crop ends at the foot of a page; there the '
            'OCR of the copies shows only the notes, the running head and the catchword, or the words of this text. The %d parts the '
            'script could not align (XI.30, XI.31 and XI.32, the verse lines, and XII.25); the parts under six words; the title page; the '
            'errata leaf and the advertisement (1749 has neither). Glasgow 1764, the fourth edition, is not compared. Not checked by hand. '
            'Errata of 1742. 1742 prints four errata on its last leaf. This text takes in the first two, as Moore and Silverthorne do: I.7 '
            '“arguing”, where 1742 prints “confirming”, and IX.30 “who perhaps”, where 1742 prints “perhaps”. 1749 prints both as '
            'corrected (its OCR). The third gives the words of a note on IX.37 (“Others thus read the text”) that no page of 1742 prints; '
            'this text leaves it out, and so does 1749. The fourth (numbers for the small letters of the note to X.8) 1749 carries out: '
            'it is an item here.') % (
        WIT['F1'][1], WIT['F2'][1], nS1 + nS2, nS1, nS2, nO1, nb,
        T['contraction written out in 1749'], fmt(cw), T['changed in 1749'], T['dropped in 1749'], sum(kept.values()), fmt(kept), unk, fmt(unkw),
        FILM, '; '.join('%s at %d' % (k.rstrip('.'), n) for k, n in d52.most_common()),
        nsett, nfull, sum(samp.values()), nsett - nfull, full['change'], samp['same'] + samp['same letters'], samp['spelling'],
        samp['misprint of 1749'], samp['unsure'], samp['contraction'],
        nb, agree, bunsure, nb - agree,
        len(notes['unsure']), ', '.join(where(x) for x in notes['unsure']), sum(1 for x in D['places'] if x['class'] == 'part not aligned') - 1)
    L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'changes-1749', 'kind': 'variants',
         'base': 'Glasgow 1742, the first edition, as this edition reads it (Moore and Silverthorne’s text, checked against the film)',
         'other': 'Glasgow 1749, the second edition, two volumes (the ECCO film, archive.org %s and %s; the Google copy, meditationsempe00gatagoog and meditationsempe02gatagoog)' % (WIT['F1'][1], WIT['F2'][1]),
         'description': desc, 'items': items}
    os.makedirs(os.path.dirname(LAYER), exist_ok=True)
    with open(LAYER, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, indent=1); f.write('\n')
    mc.mark_data(DATA, items, TITLE, PB)
    print(LAYER, len(items), dict(T))
    for k, v in sorted(stats.items()): print(' ', v, k)
    print('settled read in full', dict(full), 'sample', dict(samp), 'Sonnet and Opus', agree, 'of', nb)


if __name__ == '__main__':
    cmd = sys.argv[1:] and sys.argv[1]
    if cmd == 'collate': cmd_collate()
    elif cmd == 'cands': cmd_cands()
    elif cmd == 'round2':
        jobs = cmd_round2()
        f = os.path.join(R, 'jobs2.json'); json.dump(jobs, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(f)
    elif cmd == 'write': cmd_write()
    else: sys.exit('usage: mam_1749.py collate|cands|round2|write')
