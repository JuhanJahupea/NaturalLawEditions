# off_map.py: helpers for the reuse and divergence passes of Pufendorf, De officio (Lund 1673; edition pufendorf-de-officio-1673).
#  - dev56(uid): the loci of Barbeyrac's French (DEV56, Les devoirs de l'homme et du citoyen, 1756) that translate a Latin unit.
#    DEV56 follows Barbeyrac's French of 1707: in I.5 it inserts §§ 3-9 (from De jure naturae et gentium II.iv) and moves Latin
#    § 10 to its § 19, as the 1716 English does. Its loci mark only §§ 1-5 of I.13: Latin §§ 5-11 share its § 5.
#  - latin_of_en(eid): the Latin unit of an English § (tools/transcription/en_align_off.py).
#  - sentences(text, abbr), align(F, E, ratio): sentence split and Gale-Church alignment (as en_align_off.py).
import re, math
def _rom(n):
    out = ''
    for v, s in ((100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += s; n -= v
    return out
I5 = {1: [1], 2: [2], 10: [19], 11: [17], 12: [18]}
I5.update({l: [l + 7] for l in range(3, 10)}); I5.update({l: [l + 7] for l in range(13, 25)})
def dev56(uid):
    if uid == 'Praef': return ["Préface de l'auteur § %d" % i for i in range(1, 10)]
    m = re.fullmatch(r'(I|II)\.(\d+)\.(\d+)', uid)
    if not m or m.group(3) == '0': return []
    b, c, n = m.group(1), int(m.group(2)), int(m.group(3))
    if (b, c) == ('I', 5): ns = I5[n]
    elif (b, c) == ('I', 13) and n >= 5: ns = [5]
    else: ns = [n]
    return ['Liv. %s ch. %s § %d' % (b, _rom(c), x) for x in ns]
EN_I5 = {1: 1, 2: 2, **{e: 2 for e in range(3, 10)}, **{e: e - 7 for e in range(10, 17)}, 19: 10, 17: 11, 18: 12, **{e: e - 7 for e in range(20, 32)}}
def latin_of_en(eid):
    m = re.fullmatch(r'(I|II)\.(\d+)\.(\d+)', eid)
    if not m: return eid
    b, c, n = m.group(1), int(m.group(2)), int(m.group(3))
    if (b, c) == ('I', 5): return 'I.5.%d' % EN_I5[n]
    if (b, c) == ('II', 3) and n in (9, 10): return 'II.3.%d' % (n - 1)
    return eid
LA_ABBR = r'(?:§|L|N|l|lib|Lib|c|cap|Cap|p|pp|n|v|vid|Vid|seq|seqq|conf|cf|ibid|Ibid|Id|id|Tom|tom|Gen|Exod|Levit|Deut|Matth|Rom|Cor|Act|Joh|Luc|Marc|Hebr|Ps|Prov|Eccl|Cic|Off|Sen|Ep|Dig|Cod|Inst|Nov|tit|leg|art|sect|Sect|ult|pen|D|C|M|S|T|Q|Sam|Reg)'
FR_ABBR = r'(?:§|Liv|Ch|Chap|chap|Art|art|Mr|M|Mrs|St|Dr|p|pp|v|vol|n|Voy|Sect|sect|Lib|lib|cap|Cap|Tom|tom|ib|Ib|Id|id|ver|Ps|Matth|Rom|Cor|Gen|Exod|Deut|Prov|Eccl|Heb|Jac|Act|Joh|Luc|Marc|Epit|Vid|vid|viz|&c|ch|liv|L|T|S|Advers)'
def sentences(t, abbr):
    out, start, depth = [], 0, 0
    for i, ch in enumerate(t):
        if ch in '([': depth += 1
        elif ch in ')]': depth = max(0, depth - 1)
        if ch not in '.?!' or depth: continue
        m = re.match(r'[.?!]["»”’)]*\s+(?=(?:<[^>]+>)*[«"“A-ZÆŒÀ-Ý(])', t[i:])
        if not m: continue
        pre = t[max(0, i - 14):i + 1]
        if re.search(r'(?:^|[\s(>])' + abbr + r'\.$', pre) or re.search(r'\b\d+\.$', pre) or re.search(r'(?:^|\s)[IVXLC]+\.$', pre): continue
        end = i + 1
        while end < len(t) and t[end] in '"»”’)': end += 1
        if t[start:end].strip(): out.append((start, end))
        start = i + len(m.group(0))
    if t[start:].strip(): out.append((start, len(t.rstrip())))
    return out
def _phi(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
PRIOR = {(1, 1): .89, (1, 0): .005, (0, 1): .005, (2, 1): .0445, (1, 2): .0445, (2, 2): .011, (3, 1): .003, (1, 3): .003, (3, 2): .002, (2, 3): .002,
         (4, 1): .0005, (1, 4): .0005, (5, 1): .0002, (1, 5): .0002, (4, 2): .0002, (2, 4): .0002}
def _cost(lf, le, c, s2=6.8):
    if lf == 0 or le == 0: return 0.0
    m = (lf + le / c) / 2; d = (le - lf * c) / math.sqrt(m * s2)
    return -math.log(max(1e-12, 2 * (1 - _phi(abs(d)))))
def align(F, E, c):
    """F, E: lists of lengths. Returns groups [[F indices], [E indices]]."""
    n, m = len(F), len(E); INF = float('inf')
    if not n or not m: return [[list(range(n)), list(range(m))]] if n or m else []
    if n == 1 or m == 1: return [[list(range(n)), list(range(m))]]
    D = [[INF] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]; D[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if D[i][j] == INF: continue
            for (p, q), pr in PRIOR.items():
                if i + p > n or j + q > m: continue
                cc = D[i][j] - math.log(pr) + _cost(sum(F[i:i + p]), sum(E[j:j + q]), c)
                if cc < D[i + p][j + q]: D[i + p][j + q] = cc; B[i + p][j + q] = (p, q)
    g = []; i, j = n, m
    while i or j:
        p, q = B[i][j]; g.append([list(range(i - p, i)), list(range(j - q, j))]); i -= p; j -= q
    g.reverse()
    k = 0
    while k + 1 < len(g):
        a, b = g[k], g[k + 1]
        if (not a[1] and not b[0]) or (not a[0] and not b[1]): g[k:k + 2] = [[a[0] + b[0], a[1] + b[1]]]; k = max(0, k - 1)
        else: k += 1
    return g
