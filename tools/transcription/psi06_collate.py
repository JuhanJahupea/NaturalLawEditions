# psi06_collate.py [out.json]: collate the editio posthuma of De statu imperii Germanici (Berlin 1706, PSI06;
# work/pufendorf_statu/psi06/data.json from psi06_data.py) against the 1667 text of the edition
# (editions/pufendorf-de-statu-imperii-1667/text.json), unit by unit. Default out: work/pufendorf_statu/psi06/collation.json.
#  - Pairs: Tit with the 1706 title page; each § with the 1706 § of the same number (I.1 ... VIII.4). Ep, Index and VIII.5-10
#    have no 1706 counterpart: each is one item "dropped in 1706" over the whole unit.
#  - Words: runs of letters, numbers, "&". The printed § number at the head of a unit is left out. Compared in a folded form, so
#    that these differences do not count as changes: long s, u/v/w, i/j/y, æ/ae/e, œ/oe/e, accents, "q;" for "que", doubled
#    letters, a tilde for m or n, "&" for "et", letter case, ad- or its assimilation (adplico, applico), ti or ci before a vowel,
#    xs or x, mpt or mt, mq or nq, haud or haut, quicquid or quidquid. Punctuation is not compared. A word that differs only so is counted
#    as an orthographic difference, not listed.
#  - Changes: difflib over the folded words. Changes no more than GAP words apart are merged; so are changes up to WIDE words
#    apart when both are at least BIG words long (a few common words inside a rewritten passage). A unit of which less than
#    REWRITE of the words agree, of the 1667 words and of the 1706 words alike, is one change over the whole unit ("rewritten").
#  - Spacing and abbreviations: at the ends of a change, a word printed as two (nedum, ne dum) or the reverse, and a word cut
#    short with a stop after it and a lower-case word next (Rep. for republica, art. for artic.), are counted with the
#    orthographic differences and taken off the change; a change with nothing left is not listed.
#  - Types: "added in 1706" (1706 words with no 1667 words), "dropped in 1706" (1667 words with no 1706 words), "changed in
#    1706" (both), and "one letter otherwise in 1706": a one-word change where the folded words differ by one letter added,
#    dropped, replaced or two letters swapped, not in the last two letters, the shorter word having at least 4 letters and
#    neither being a number. It covers spellings, misprints of either print and some other words (valuisse, voluisse); a
#    change of ending stays a change. Offsets are into the 1667 unit text (UTF-16 code units = code points: the texts have no
#    astral characters).
import sys, os, re, json, difflib, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WORK, 'pufendorf_statu', 'psi06', 'collation.json')
ED = os.path.join(ROOT, 'editions', 'pufendorf-de-statu-imperii-1667')
GAP = 2
WIDE = 6
BIG = 10
REWRITE = 0.4
WORD = re.compile(r'(?:[^\W\d_]|[\u0300-\u036f])+|\d+|&')
HEAD = re.compile(r'^\s*§\s*\.?\s*\d+\s*\.?\s*')


SAME = {'haut': 'haud', 'hautquidquam': 'haudquidquam', 'quicquid': 'quidquid', 'quicquam': 'quidquam'}
TILDE = {'ã': 'a', 'ẽ': 'e', 'ĩ': 'i', 'õ': 'o', 'ũ': 'u'}


def fold(w, nxt=''):
    w = unicodedata.normalize('NFC', w)
    w = re.sub('[ãẽĩõũ]', lambda m: TILDE[m.group(0)] + ('m' if m.end() == len(w) or w[m.end()] in 'mbp' else 'n'), w)   # a tilde for m or n
    if w == '&': w = 'et'
    w = unicodedata.normalize('NFD', w)
    w = ''.join(c for c in w if not unicodedata.combining(c)).lower()
    if w.endswith('q') and nxt.startswith(';') and len(w) > 1: w += 'ue'
    w = w.replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('ę', 'ae').replace('j', 'i').replace('v', 'u').replace('y', 'i')
    w = w.replace('ae', 'e').replace('oe', 'e').replace('w', 'u')
    w = re.sub(r'^ad(?=[cfgklnprst])', 'a', w)   # adp-/app-, adf-/aff-, ads-/ass- ...
    w = re.sub(r'ti(?=[aeou])', 'ci', w).replace('xs', 'x').replace('mpt', 'mt').replace('mq', 'nq')
    w = SAME.get(w, w)
    return re.sub(r'(.)\1+', r'\1', w)


def words(t):
    h = HEAD.match(t); start = h.end() if h else 0
    out = []
    for m in WORD.finditer(t, start):
        out.append((m.start(), m.end(), m.group(0), fold(m.group(0), t[m.end():m.end() + 1])))
    return out


def tail(t, e):   # the punctuation that closes a word
    while e < len(t) and not t[e].isspace() and not WORD.match(t, e): e += 1
    return e


def page_of(sec, off):
    pg = sec['pages'][0]['printed']; leaf = sec['pages'][0]['scan']
    for o, scan, printed in sec['pb']:
        if o <= off: pg, leaf = printed, scan
    return pg, leaf


def pages_of(sec, a, b):
    (p1, l1), (p2, l2) = page_of(sec, a), page_of(sec, max(a, b - 1))
    return ('p. %s' % p1 if p1 == p2 else 'pp. %s-%s' % (p1, p2)), l1


def collate(A, B):
    """A: 1667 text; B: 1706 text. Returns (changes, ortho, ratio)."""
    wa, wb = words(A), words(B)
    sm = difflib.SequenceMatcher(None, [w[3] for w in wa], [w[3] for w in wb], autojunk=False)
    ops = sm.get_opcodes(); ratio = sm.ratio()
    ortho = sum(1 for tag, i1, i2, j1, j2 in ops if tag == 'equal' for k in range(i2 - i1) if wa[i1 + k][2] != wb[j1 + k][2])
    m = sum(b.size for b in sm.get_matching_blocks())
    share = max(m / max(1, len(wa)), m / max(1, len(wb)))
    if share < REWRITE:
        return [(0, len(wa), 0, len(wb))], ortho, share
    regs = [(i1, i2, j1, j2) for tag, i1, i2, j1, j2 in ops if tag != 'equal']
    size = lambda r: max(r[1] - r[0], r[3] - r[2])
    changed = True
    while changed:
        changed = False; out = []
        for r in regs:
            if out:
                q = out[-1]; gap = max(r[0] - q[1], r[2] - q[3])
                if gap <= GAP or (gap <= WIDE and min(size(q), size(r)) >= BIG):
                    out[-1] = (q[0], r[1], q[2], r[3]); changed = True; continue
            out.append(r)
        regs = out
    return regs, ortho, share


def damerau1(a, b):
    """The position of the one edit that turns a into b, or None."""
    if a == b: return None
    if len(a) == len(b):
        d = [k for k in range(len(a)) if a[k] != b[k]]
        if len(d) == 1: return d[0]
        if len(d) == 2 and d[1] == d[0] + 1 and a[d[0]] == b[d[1]] and a[d[1]] == b[d[0]]: return d[0]
        return None
    if abs(len(a) - len(b)) != 1: return None
    s, l = (a, b) if len(a) < len(b) else (b, a)
    k = 0
    while k < len(s) and s[k] == l[k]: k += 1
    return k if s[k:] == l[k + 1:] else None


def abbrev(A, B, wa, wb):
    """wa, wb: one word each, as (start, end, raw, folded). One is the other cut short, a stop after it, a lower-case word next."""
    def cut(t, w, other):
        m = re.match(r'\.\s*(\S)', t[w[1]:])
        return other[3].startswith(w[3]) and len(other[3]) > len(w[3]) and bool(m) and m.group(1).islower()
    return cut(A, wa, wb) or cut(B, wb, wa)


def trim(A, B, wa, wb, r):
    """Take off the ends of a change what is only spacing (nedum, ne dum) or an abbreviation; returns the region and the count."""
    i1, i2, j1, j2 = r; n = 0
    f = lambda w, a, b: ''.join(x[3] for x in w[a:b])
    while True:
        if i1 < i2 and j1 < j2 and abbrev(A, B, wa[i1], wb[j1]): i1 += 1; j1 += 1
        elif i1 < i2 and j1 + 1 < j2 and f(wa, i1, i1 + 1) == f(wb, j1, j1 + 2): i1 += 1; j1 += 2
        elif i1 + 1 < i2 and j1 < j2 and f(wa, i1, i1 + 2) == f(wb, j1, j1 + 1): i1 += 2; j1 += 1
        elif i1 < i2 and j1 < j2 and abbrev(A, B, wa[i2 - 1], wb[j2 - 1]): i2 -= 1; j2 -= 1
        elif i1 < i2 and j1 + 1 < j2 and f(wa, i2 - 1, i2) == f(wb, j2 - 2, j2): i2 -= 1; j2 -= 2
        elif i1 + 1 < i2 and j1 < j2 and f(wa, i2 - 2, i2) == f(wb, j2 - 1, j2): i2 -= 2; j2 -= 1
        else: return (i1, i2, j1, j2), n
        n += 1


def one_letter(wa, wb):
    x, y = wa[3], wb[3]
    if x.isdigit() or y.isdigit(): return False
    k = damerau1(x, y)
    return k is not None and min(len(x), len(y)) >= 4 and k < max(len(x), len(y)) - 2


def main():
    T = {u['id']: u for u in json.load(open(os.path.join(ED, 'text.json')))['units']}
    D = json.load(open(os.path.join(WORK, 'pufendorf_statu', 'psi06', 'data.json')))
    S = {s['id']: s for s in D['sections']}
    items = []; stats = collections.Counter(); per = {}
    for uid, u in T.items():
        A = u['text']
        if uid not in S:
            items.append({'unit': uid, 'kind': 'dropped', 'whole': True, 'a': 0, 'b': len(A), 'passage': A}); stats['units dropped'] += 1
            continue
        s = S[uid]; B = s['text']
        regs, ortho, ratio = collate(A, B)
        wa, wb = words(A), words(B)
        per[uid] = {'ratio': round(ratio, 3), 'ortho': ortho, 'changes': len(regs)}
        stats['orthographic'] += ortho
        for r in regs:
            (i1, i2, j1, j2), k = trim(A, B, wa, wb, r) if ratio >= REWRITE else (r, 0)
            if k: stats['orthographic'] += k; stats['spacing or abbreviation'] += k; per[uid]['ortho'] += k
            if i1 == i2 and j1 == j2: continue
            it = {'unit': uid}
            if i2 - i1 == 1 and j2 - j1 == 1 and one_letter(wa[i1], wb[j1]):
                it.update(kind='letter', a=wa[i1][0], b=wa[i1][1], ba=wb[j1][0], bb=wb[j1][1]); it['pos'] = it['b']
            elif i2 > i1 and j2 > j1:
                it.update(kind='changed', a=wa[i1][0], b=wa[i2 - 1][1], ba=wb[j1][0], bb=wb[j2 - 1][1])
                it['pos'] = it['b']
            elif i2 > i1:
                it.update(kind='dropped', a=wa[i1][0], b=wa[i2 - 1][1])
            else:   # an addition: after the 1667 word before it, with its punctuation; the 1706 words with theirs
                pa = tail(A, wa[i1 - 1][1]) if i1 else 0
                pb = tail(B, wb[j1 - 1][1]) if j1 else (HEAD.match(B).end() if HEAD.match(B) else 0)
                it.update(kind='added', pos=pa, ba=pb, bb=tail(B, wb[j2 - 1][1]))
            if 'a' in it: it['passage'] = A[it['a']:it['b']]
            if 'ba' in it:
                it['other'] = B[it['ba']:it['bb']]; it['pages'], it['leaf'] = pages_of(s, it['ba'], it['bb'])
            else:
                # the 1706 page where the dropped words would stand
                k = j1 if j1 < len(wb) else len(wb) - 1
                it['pages'], it['leaf'] = pages_of(s, wb[k][0], wb[k][1])
            if ratio < REWRITE: it['rewritten'] = True
            it['words'] = [i2 - i1, j2 - j1]
            items.append(it); stats[it['kind']] += 1
    json.dump({'format': 'psi06-collation/1', 'gap': GAP, 'wide': WIDE, 'big': BIG, 'rewrite': REWRITE, 'stats': stats, 'units': per, 'items': items},
              open(OUT, 'w'), ensure_ascii=False, indent=1)
    print(dict(stats), len(items), 'items')
    low = sorted(per.items(), key=lambda x: x[1]['ratio'])[:12]; print('lowest agreement', [(k, v['ratio']) for k, v in low])


if __name__ == '__main__':
    main()
