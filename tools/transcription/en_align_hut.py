# en_align_hut.py <en_units.json> <text.json>: the English layer of Hutcheson, Philosophiae moralis institutio compendiaria (Glasgow 1745):
# A Short Introduction to Moral Philosophy (Glasgow 1747), in Turco's text (Liberty Fund 2007; tools/transcription/hut_data.py), aligned
# unit by unit with the Latin by sentence length (Gale-Church costs and priors, as in en_align_ele.py). Writes
# editions/hutcheson-institutio-1745/layers/english.json.
#  - Every English unit has the id of the Latin unit it translates (hut_data.py). The title page has no English.
#  - The 1747 English translates the whole 1745 Latin, freely: a group of Latin or English alone joins its neighbour (tidy).
#  - page: the OLL PDF page where the English unit starts.
import sys, os, re, json, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

# sentence splitter and aligner of en_align_ele.py
LA_ABBR = r'(?:§|L|N|l|lib|Lib|c|cap|Cap|p|pp|n|v|vid|Vid|seq|seqq|conf|cf|ibid|Ibid|Id|id|Tom|tom|Gen|Exod|Levit|Deut|Matth|Rom|Cor|Act|Joh|Luc|Marc|Hebr|Ps|Prov|Eccl|Cic|Off|Sen|Ep|Dig|Cod|Inst|Nov|tit|leg|art|sect|Sect|ult|pen|D|C|M|S|T|Q|Sam|Reg|Ezech|Jer|Esa|Philipp|Ephes|Gal|Col|Thess|Tim|Tit|Pet|Jac|Def|Obs|Ax|Δ|Τ|Θ)'
EN_ABBR = r'(?:§|§§|L|N|l|lib|Lib|c|cap|Cap|p|pp|n|no|v|ver|vid|seq|sequ|cf|viz|etc|Mr|St|Dr|vol|ch|chap|ff|Ibid|ibid|Id|Tom|Gen|Exod|Deut|Matth|Rom|Cor|Act|Joh|Luc|Marc|Hebr|Ps|Prov|Cic|Off|Sen|Ep|Dig|Cod|Inst|Nov|tit|art|sec|Sect|D|C|M|S|T|Sam|Reg|Ezek|Jer|Isa|Ephes|Gal|Col|Thess|Tim|Pet|e\.g|i\.e)'
def sentences(t, abbr):
    out, start, depth = [], 0, 0
    for i, ch in enumerate(t):
        if ch in '([': depth += 1
        elif ch in ')]': depth = max(0, depth - 1)
        if ch not in '.?!' or depth: continue
        m = re.match(r'[.?!]["»”’)]*\s+(?=(?:<[^>]+>)*[«"“A-ZÆŒ(])', t[i:])
        if not m: continue
        pre = t[max(0, i - 14):i + 1]
        if re.search(r'(?:^|[\s(>])' + abbr + r'\.$', pre) or re.search(r'\b\d+\.$', pre) or re.search(r'(?:^|\s)[IVXLC]+\.$', pre): continue
        end = i + 1
        while end < len(t) and t[end] in '"»”’)': end += 1
        if t[start:end].strip(): out.append((start, end))
        start = i + len(m.group(0))
    if t[start:].strip(): out.append((start, len(t.rstrip())))
    return out
def phi(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
PRIOR = {(1, 1): .89, (1, 0): .005, (0, 1): .005, (2, 1): .0445, (1, 2): .0445, (2, 2): .011, (3, 1): .003, (1, 3): .003, (3, 2): .002, (2, 3): .002,
         (4, 1): .0005, (1, 4): .0005, (5, 1): .0002, (1, 5): .0002, (4, 2): .0002, (2, 4): .0002}
def cost(lf, le, c, s2=6.8):
    if lf == 0 or le == 0: return 0.0
    m = (lf + le / c) / 2; d = (le - lf * c) / math.sqrt(m * s2)
    return -math.log(max(1e-12, 2 * (1 - phi(abs(d)))))
def align(F, E, C):   # F: Latin lengths, E: English lengths -> groups [[Latin indices], [English indices]]
    n, m = len(F), len(E); INF = float('inf')
    Dm = [[INF] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]; Dm[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if Dm[i][j] == INF: continue
            for (p, q), pr in PRIOR.items():
                if i + p > n or j + q > m: continue
                cc = Dm[i][j] - math.log(pr) + cost(sum(F[i:i + p]), sum(E[j:j + q]), C)
                if cc < Dm[i + p][j + q]: Dm[i + p][j + q] = cc; B[i + p][j + q] = (p, q)
    groups = []; i, j = n, m
    while i or j:
        p, q = B[i][j]; groups.append([list(range(i - p, i)), list(range(j - q, j))]); i -= p; j -= q
    groups.reverse()
    # a Latin-only group next to an English-only group: the lengths did not pair them; join them into one group
    k = 0
    while k + 1 < len(groups):
        g, h = groups[k], groups[k + 1]
        if (not g[1] and not h[0]) or (not g[0] and not h[1]): groups[k:k + 2] = [[g[0] + h[0], g[1] + h[1]]]; k = max(0, k - 1)
        else: k += 1
    if (n == 1 or m == 1) and n and m: groups = [[list(range(n)), list(range(m))]]
    return groups
def tidy(groups, keep_edges=False):
    # a group with no English or no Latin joins the group before it (the first, the group after it)
    out = []
    for k, (f, e) in enumerate(groups):
        if (not f or not e) and not (keep_edges and not e and k in (0, len(groups) - 1)):
            if out: out[-1] = [out[-1][0] + f, out[-1][1] + e]; continue
            if k + 1 < len(groups): groups[k + 1] = [f + groups[k + 1][0], e + groups[k + 1][1]]; continue
        out.append([f, e])
    return out

ef, tf = sys.argv[1:3]
EN = json.load(open(ef)); T = json.load(open(tf)); ED = 'hutcheson-institutio-1745'
U = [u for u in T['units'] if u['id'] in EN]
LA = {u['id']: sentences(u['text'], LA_ABBR) for u in U}
ES = {}
for uid, e in EN.items():
    t = ' '.join(p.strip() for p in e['paras'])
    ES[uid] = [t[x:y].strip() for x, y in sentences(t, EN_ABBR)]
C = sum(len(s) for E in ES.values() for s in E) / sum(y - x for F in LA.values() for x, y in F)
layer, st = {}, collections.Counter()
for u in U:
    uid = u['id']; F = LA[uid]; E = ES[uid]
    groups = tidy(align([y - x for x, y in F], [len(s) for s in E], C))
    layer[uid] = {'page': EN[uid]['pg'], 'sents': E, 'notes': EN[uid]['notes'], 'fr': [[x, y] for x, y in F], 'align': groups, 'flags': []}
    st['units'] += 1; st['groups'] += len(groups); st['1-1'] += sum(1 for f, e in groups if len(f) == 1 and len(e) == 1)
    st['la sents'] += len(F); st['en sents'] += len(E)
p = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
old = json.load(open(p))['units'] if os.path.exists(p) else {}
for k, u in layer.items():
    o = old.get(k)
    if o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr']: u['flags'] = o['flags']
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation',
     'source': "A Short Introduction to Moral Philosophy, in Three Books; Containing the Elements of Ethicks and the Law of Nature "
               "(Glasgow: Robert Foulis, 1747), the English of the 1745 Latin, in Luigi Turco's edition (Indianapolis: Liberty Fund, 2007), "
               "from the text of the OLL PDF (title 2059, Hutcheson_1417_EBk_v6.0.pdf). Turco marks where 1747 follows the 1742 or the "
               "1745 Latin; the text here is the 1747 reading. Hutcheson's notes, with the translator's, are kept as notes. Turco's note "
               "numbers are removed. Left out: Turco's introduction and notes, the 1747 title page and the index.",
     'description': 'page: OLL PDF page where the English unit starts. sents: English sentences. notes: English notes, not aligned. '
                    'fr: spans of the Latin sentences in the unit text. align: groups [[Latin sentence indices], [English sentence indices]], '
                    'by sentence length within each unit. flags: translation problems.',
     'units': layer}
with open(p, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
print(dict(st), 'chars en/la %.2f' % C)
print('Latin units without English:', [u['id'] for u in T['units'] if u['id'] not in layer])
