# en_align_tho.py <units_en.json> <text.json>: the English layer of Thomasius, Institutiones jurisprudentiae divinae (Frankfurt and
# Leipzig 1688): Thomas Ahnert's translation (Liberty Fund 2011; tools/transcription/en_extract_tho.py), aligned unit by unit with
# the Latin by sentence length (Gale-Church costs and priors, as in en_align_ele.py). Writes
# editions/thomasius-institutiones-1688/layers/english.json.
#  - The English units have the ids of the Latin §§ (Diss.<n>, <book>.<c>.<n>). II.0, the motto of Book II, goes with the title page
#    of Liber II (Tit2); III.0, the motto of Book III and the dedication to Heiland, is cut after the motto: Tit3 and Ded3.
#  - Ahnert leaves out the general title, the dedications to von Rhez and Bachoff von Echt and the misprint list (Diss. 55).
#  - A group of Latin or English alone joins its neighbour (tidy). The "§. n." that opens a Latin § joins its first sentence.
#  - page: the page of the print PDF where the English unit starts.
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
EN = json.load(open(ef))['units']; T = json.load(open(tf)); ED = 'thomasius-institutiones-1688'
EN = dict(EN)
EN['Tit2'] = EN.pop('II.0')
m3 = EN.pop('III.0'); cut = m3['text'].index('chap. 5') + len('chap. 5')
EN['Tit3'] = {'page': m3['page'], 'text': m3['text'][:cut].strip()}; EN['Ded3'] = {'page': m3['page'], 'text': m3['text'][cut:].strip()}
def la_spans(t):
    F = sentences(t, LA_ABBR)
    if len(F) > 1 and re.fullmatch(r'\s*§\.?\s*\d+\.?\s*', t[F[0][0]:F[0][1]]): F = [(F[0][0], F[1][1])] + F[2:]
    return F
def en_page(e): return e.get('page') or next((q for o, q in e.get('pages', []) if q), None)
U = [u for u in T['units'] if u['id'] in EN]
LA = {u['id']: la_spans(u['text']) for u in U}
ES = {uid: [e['text'][x:y].strip() for x, y in sentences(e['text'], EN_ABBR)] for uid, e in EN.items()}
C = sum(len(s) for E in ES.values() for s in E) / sum(y - x for F in LA.values() for x, y in F)
layer, st = {}, collections.Counter()
for u in U:
    uid = u['id']; F = LA[uid]; E = ES[uid]
    groups = tidy(align([y - x for x, y in F], [len(s) for s in E], C))
    layer[uid] = {'page': en_page(EN[uid]), 'sents': E, 'notes': [], 'fr': [[x, y] for x, y in F], 'align': groups, 'flags': []}
    st['units'] += 1; st['groups'] += len(groups); st['1-1'] += sum(1 for f, e in groups if len(f) == 1 and len(e) == 1)
    st['la sents'] += len(F); st['en sents'] += len(E)
p = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
old = json.load(open(p))['units'] if os.path.exists(p) else {}
for k, u in layer.items():
    o = old.get(k)
    if o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr']: u['flags'] = o['flags']
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation',
     'source': "Christian Thomasius, Institutes of Divine Jurisprudence, with Selections from Foundations of the Law of Nature and Nations, "
               "edited and translated by Thomas Ahnert (Indianapolis: Liberty Fund, 2011), from the text of the print PDF "
               "(Thomasius_1590_LFeBk.pdf). Ahnert translates the Latin of 1688, checked against 1730 and the German of 1709; at I.1.75 he "
               "follows the later editions (his note 10), and he translates the sentences the later editions add at II.11.86 (his note "
               "124) and II.11.148 (his note 136). His bracketed Latin words stand in the text; his note numbers are removed. Left "
               "out: his introduction, note on the text, notes and index, and the selections from the Fundamenta (1705). He does not "
               "translate the general title, the dedications to von Rhez and Bachoff von Echt, or the misprint list (Dissertatio § 55).",
     'description': 'page: page of the Liberty Fund print where the English unit starts. sents: English sentences. '
                    'fr: spans of the Latin sentences in the unit text. align: groups [[Latin sentence indices], [English sentence indices]], '
                    'by sentence length within each unit. flags: translation problems.',
     'units': layer}
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
print(dict(st), 'chars en/la %.2f' % C)
print('Latin units without English:', [u['id'] for u in T['units'] if u['id'] not in layer])
print('English units without Latin:', [k for k in EN if k not in layer])
