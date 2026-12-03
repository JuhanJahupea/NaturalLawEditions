# en_align_pdp.py <units_en.json> <text.json> <out layer>: sentence alignment of Nugent's English (London 1763, ed. Korkman, Liberty
# Fund 2006) with Burlamaqui's Principes du droit politique (Amsterdam 1751), unit by unit: the French and the English §§ pair one
# to one (tools/transcription/en_extract_pdp.py), and each § is aligned on its own by sentence length (Gale-Church costs and
# priors, as in en_align_essai.py). Sentences end at . ? ! followed by a capital, outside parentheses, after no abbreviation or
# number. The printed "§. XIV." at the head of a French § is not a sentence. Writes the translation layer in the format of the
# Vattel edition (page, sents, notes, fr, align, flags); "fr" holds the spans of the French sentences in the unit's text.
import sys, re, json, math, collections
ef, tf, out = sys.argv[1:4]
EN = json.load(open(ef))['units']; T = json.load(open(tf))
LA_ABBR = r'(?:§|Liv|Ch|Chap|chap|Art|art|Mr|M|Mrs|St|Dr|p|pp|v|vol|n|Voy|Sect|sect|Lib|lib|cap|Cap|Tom|tom|ib|Ib|Id|id|ver|Ps|Matth|Rom|Cor|Gen|Exod|Deut|Prov|Eccl|Heb|Jac|Act|Joh|Luc|Marc|Epit|Vid|vid|viz|&c|ch|liv|L|T|S|Advers)'
EN_ABBR = r'(?:§|§§|part|Jus|Nat|Phil|Pract|Univ|Ontol|Cosmol|Psych|Emp|Rat|Theol|Log|cf|e\.g|i\.e|viz|etc|Mr|St|p|pp|vol|ch|chap|n|no|ff|Ibid|ibid|L|C|D|M|S|T|art|sec|Sect|Inst|Dig|Cod)'
def sentences(t, abbr):
    out, start, depth = [], 0, 0
    for i, ch in enumerate(t):
        if ch in '([': depth += 1
        elif ch in ')]': depth = max(0, depth - 1)
        if ch not in '.?!' or depth: continue
        m = re.match(r'[.?!]["»”’)]*\s+(?=[«"“A-ZÆŒ(])', t[i:])
        if not m: continue
        pre = t[max(0, i - 14):i + 1]
        if re.search(r'(?:^|[\s(])' + abbr + r'\.$', pre) or re.search(r'\b\d+\.$', pre) or re.search(r'(?:^|\s)[IVXLC]+\.$', pre): continue
        end = i + 1
        while end < len(t) and t[end] in '"»”’)': end += 1
        if t[start:end].strip(): out.append((start, end))
        start = i + len(m.group(0))
    if t[start:].strip(): out.append((start, len(t.rstrip())))
    return out
def phi(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
PRIOR = {(1, 1): .89, (1, 0): .005, (0, 1): .005, (2, 1): .0445, (1, 2): .0445, (2, 2): .011, (3, 1): .003, (1, 3): .003, (3, 2): .002, (2, 3): .002}
def cost(lf, le, c, s2=6.8):
    if lf == 0 or le == 0: return 0.0
    m = (lf + le / c) / 2; d = (le - lf * c) / math.sqrt(m * s2)
    return -math.log(max(1e-12, 2 * (1 - phi(abs(d)))))
units = [u for u in T['units'] if u['id'] in EN and u.get('kind') == 'section']
# English characters per Latin character, over the whole text
C = sum(len(EN[u['id']]['text']) for u in units) / max(1, sum(len(u['text']) for u in units))
layer, st = {}, collections.Counter()
for u in units:
    lt = u['text']; F = sentences(lt, LA_ABBR)
    # the printed number "§. XIV." opens the first French sentence; it is not a sentence of its own
    if len(F) > 1 and re.fullmatch(r'\s*§?\.?\s*[IVXLC]+\.\s*', lt[F[0][0]:F[0][1]]): F = [[F[0][0], F[1][1]]] + F[2:]
    et = EN[u['id']]['text']; E = [et[a:b].strip() for a, b in sentences(et, EN_ABBR)]
    n, m = len(F), len(E); INF = float('inf')
    D = [[INF] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]; D[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if D[i][j] == INF: continue
            for (a, b), pr in PRIOR.items():
                if i + a > n or j + b > m: continue
                lf = sum(F[x][1] - F[x][0] for x in range(i, i + a)); le = sum(len(E[y]) for y in range(j, j + b))
                cc = D[i][j] - math.log(pr) + cost(lf, le, C)
                if cc < D[i + a][j + b]: D[i + a][j + b] = cc; B[i + a][j + b] = (a, b)
    groups = []; i, j = n, m
    while i or j:
        a, b = B[i][j]; groups.append([list(range(i - a, i)), list(range(j - b, j))]); i -= a; j -= b
    groups.reverse()
    layer[u['id']] = {'page': EN[u['id']]['page'], 'sents': E, 'notes': [], 'fr': [[a, b] for a, b in F], 'align': groups, 'flags': []}
    st['units'] += 1; st['groups'] += len(groups); st['1-1'] += sum(1 for f, e in groups if len(f) == 1 and len(e) == 1)
    st['la only'] += sum(1 for f, e in groups if not e); st['en only'] += sum(1 for f, e in groups if not f)
json.dump(layer, open(out, 'w'), ensure_ascii=False)
print(dict(st), 'chars en/la %.2f' % C)
