# fr_align.py: shared steps of the French translation layers (fr_off.py; later Grotius and De jure naturae).
#  - align(F, E, c, head, tail): Gale-Church by sentence length, with the costs and priors of the English layers (off_map.align).
#    head / tail: the French lacks the start / the end of the unit (a page missing in the scan), so Latin sentences before the first
#    / after the last French sentence cost nothing; they stand as Latin-only groups.
#  - sents(text, pb): French sentences (off_map.sentences, FR_ABBR) with the page numbers of the print put in as <page>: a break
#    between two words as " <p> ", inside a word as "<p>", at a sentence start as "<p> ".
#  - group_cost(...): the cost of each group, for the list of doubtful groups.
import re, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import off_map as M
PRIOR = M.PRIOR
def _cost(lf, le, c): return M._cost(lf, le, c)
def align(F, E, c, head=False, tail=False):
    n, m = len(F), len(E); INF = float('inf')
    if not n or not m: return [[list(range(n)), list(range(m))]] if n or m else []
    D = [[INF] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]; D[0][0] = 0
    if head:
        for i in range(1, n + 1): D[i][0] = 0; B[i][0] = ('skip', i)
    for i in range(n + 1):
        for j in range(m + 1):
            if D[i][j] == INF: continue
            for (p, q), pr in PRIOR.items():
                if i + p > n or j + q > m: continue
                cc = D[i][j] - math.log(pr) + _cost(sum(F[i:i + p]), sum(E[j:j + q]), c)
                if cc < D[i + p][j + q]: D[i + p][j + q] = cc; B[i + p][j + q] = (p, q)
    end = n
    if tail: end = min(range(n + 1), key=lambda i: (D[i][m], -i))
    g = []; i, j = end, m
    while i or j:
        b = B[i][j]
        if b[0] == 'skip': g.append([list(range(0, i)), []]); i = 0; continue
        p, q = b; g.append([list(range(i - p, i)), list(range(j - q, j))]); i -= p; j -= q
    g.reverse()
    if end < n: g.append([list(range(end, n)), []])
    k = 0
    while k + 1 < len(g):
        a, b = g[k], g[k + 1]
        if ((not a[1] and not b[0]) or (not a[0] and not b[1])) and not (head and k == 0 and not a[1]) and not (tail and k + 2 == len(g) and not b[1]):
            g[k:k + 2] = [[a[0] + b[0], a[1] + b[1]]]; k = max(0, k - 1)
        else: k += 1
    if (n == 1 or m == 1) and not head and not tail: g = [[list(range(n)), list(range(m))]]
    return g
def group_cost(g, F, E, c):
    """-log probability of the group's length match, as in the alignment (0 for a group with one side empty)."""
    return _cost(sum(F[i] for i in g[0]), sum(E[j] for j in g[1]), c)
def sents(text, pb):
    """text: the French of a unit; pb: [[offset, printed]]. Returns (sentences with page markers, spans in text)."""
    sp = M.sentences(text, M.FR_ABBR)
    out = []
    for k, (a, b) in enumerate(sp):
        s = text[a:b]; ins = []
        for off, pg in pb:
            nxt = sp[k + 1][0] if k + 1 < len(sp) else len(text) + 1
            prev_end = sp[k - 1][1] if k else -1
            if (k == 0 and off <= a) or (prev_end < off <= a) or (a <= off < b and off == a): ins.append((0, '<%s> ' % pg))
            elif a < off < b: ins.append((off - a, ' <%s> ' % pg if text[off - 1] == ' ' else '<%s>' % pg))
        for lo, mk in sorted(ins, reverse=True):
            if mk.startswith(' '): s = s[:lo - 1] + mk + s[lo:]
            else: s = s[:lo] + mk + s[lo:]
        out.append(s)
    return out, sp
