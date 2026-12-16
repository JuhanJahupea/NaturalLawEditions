# en_align_cum.py <text.json>: the English layer of Cumberland, De legibus naturae (London 1672): A Treatise of the Laws of Nature
# (London 1727), John Maxwell's translation, from the page transcription (texts/cumberland-de-legibus-1672/MAX27.json; work/tr/MAX27
# before export), aligned with the Latin by sentence length (Gale-Church costs and priors, as in en_align_hei.py).
# Writes editions/cumberland-de-legibus-1672/layers/english.json.
#  - English units: the Introduction's §§ 1-30 (the Latin Prolegomena) and each chapter's §§; a chapter's text before its first
#    numbered § is its § 1. The two heading lines of a chapter, the § numerals, Maxwell's footnotes and marginal summaries are left out.
#  - Maxwell numbers most §§ as the Latin. Where he does not, a block of Latin §§ is aligned with a block of his (BLOCKS): he splits
#    Latin II § 28 into his §§ 28-29, joins Latin VIII §§ 12-17 into his §§ 12-13, and Latin IX §§ 10-23 into his §§ 9-14
#    (the 1672 print has no IX § 9). The English sentences of a block go to the Latin § of the sentences they align with.
#  - The dedication and the Alloquium have no English: Maxwell did not translate them. Maxwell's remarks after Chapters I-V and the
#    half-title before Chapter I are left out.
import sys, os, re, json, math, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
tf = sys.argv[1]
T = json.load(open(tf)); ED = 'cumberland-de-legibus-1672'
ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX']
def mpages():
    f = os.path.join(ROOT, 'texts', ED, 'MAX27.json')
    P = json.load(open(f))['pages'] if os.path.exists(f) else [json.load(open(x)) for x in sorted(glob.glob(WORK + '/tr/MAX27/s*.json'))]
    return sorted(P, key=lambda p: int(p['scan']))
# Maxwell's own remarks after Chapters I-V ("REMARK on Chap. I.", "General Remarks on Chap. II.", with an extract of Wollaston
# after Chapter III) run to the next chapter: they are left out, § markers inside them too.
EN = {}; cur = None; skip = 0; div = None; remark = False
for p in mpages():
    head = int(p['scan']) == 243
    for ln in p.get('body', '').split('\n'):
        st = ln.strip(); m = re.match(r'<<(CONTENTS|CONT|INTRODUCTION|CHAP|§)(?: (\d+))?>>$', st)
        if re.match(r'(?i)(general\s+)?remarks?\s+on\s+chap', re.sub(r'<[^>]+>', '', st)): remark = True; continue
        if remark and not (m and m.group(1) in ('CHAP', 'CONTENTS', 'CONT', 'INTRODUCTION')): continue
        if m: head = False
        if head: continue   # scan 243: the half-title before Chap. I
        remark = False
        if m:
            k, n = m.group(1), int(m.group(2)) if m.group(2) else None
            if k in ('CONTENTS', 'CONT'): div = None; cur = None
            elif k == 'INTRODUCTION': div = 'Prol'; cur = None; skip = 1
            elif k == 'CHAP': div = ROM[n - 1]; skip = 2; cur = EN.setdefault('%s.1' % div, {'page': None, 'parts': []})
            elif div: cur = EN.setdefault('%s.%d' % (div, n), {'page': p['page'], 'parts': []})
            continue
        if not st or div is None: continue
        if skip: skip -= 1; continue
        if cur is None: continue
        if cur['page'] is None: cur['page'] = p['page']
        cur['parts'].append(st)
for k, e in EN.items():
    t = ' '.join(e.pop('parts')); t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'^\s*§\.?\s*[IVXLC]+\.\s*', '', t)          # the § numeral
    t = re.sub(r'\s+([;:,.?!])', r'\1', t)                   # a space the 1727 print sets before a stop
    e['text'] = re.sub(r'\s+', ' ', t).strip()
LA_ABBR = r'(?:§|L|N|l|lib|Lib|c|cap|Cap|p|pp|n|v|vid|Vid|seq|seqq|conf|cf|ibid|Ibid|Id|id|Tom|tom|Gen|Exod|Levit|Deut|Matth|Rom|Cor|Act|Joh|Luc|Marc|Hebr|Ps|Prov|Eccl|Cic|Off|Sen|Ep|Dig|Cod|Inst|Nov|tit|leg|art|sect|Sect|ult|pen|D|C|M|S|T|Q|Sam|Reg|Ezech|Jer|Esa|Philipp|Ephes|Gal|Col|Thess|Tim|Tit|Pet|Jac|Civ|Leviath|Ang|Lat|Dn|Dr|Ed)'
EN_ABBR = r'(?:§|§§|L|N|l|lib|Lib|c|cap|Cap|p|pp|n|no|v|ver|vid|seq|sequ|cf|viz|etc|Mr|St|Dr|vol|ch|chap|Chap|ff|Ibid|ibid|Id|Tom|Gen|Exod|Deut|Matth|Rom|Cor|Act|Joh|Luc|Marc|Hebr|Ps|Prov|Cic|Off|Sen|Ep|Dig|Cod|Inst|Nov|tit|art|sec|sect|Sect|D|C|M|S|T|Sam|Reg|Ezek|Jer|Isa|Ephes|Gal|Col|Thess|Tim|Pet|Civ|Leviath|Ed|Cant|Exercit)'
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
def align(F, E, C):
    """Gale-Church over Latin spans F (lengths) and English sentences E: groups [[latin idx], [english idx]]."""
    n, m = len(F), len(E); INF = float('inf')
    Dm = [[INF] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]; Dm[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if Dm[i][j] == INF: continue
            for (p, q), pr in PRIOR.items():
                if i + p > n or j + q > m: continue
                lf = sum(F[x] for x in range(i, i + p)); le = sum(len(E[y]) for y in range(j, j + q))
                cc = Dm[i][j] - math.log(pr) + cost(lf, le, C)
                if cc < Dm[i + p][j + q]: Dm[i + p][j + q] = cc; B[i + p][j + q] = (p, q)
    groups = []; i, j = n, m
    while i or j:
        p, q = B[i][j]; groups.append([list(range(i - p, i)), list(range(j - q, j))]); i -= p; j -= q
    groups.reverse(); k = 0
    while k + 1 < len(groups):
        g, h = groups[k], groups[k + 1]
        if (not g[1] and not h[0]) or (not g[0] and not h[1]): groups[k:k + 2] = [[g[0] + h[0], g[1] + h[1]]]; k = max(0, k - 1)
        else: k += 1
    if (n == 1 or m == 1) and n and m: groups = [[list(range(n)), list(range(m))]]
    return groups
U = {u['id']: u for u in T['units'] if u['kind'] != 'heading'}
def r(div, a, b): return ['%s.%d' % (div, k) for k in range(a, b + 1)]
BLOCKS = [(['II.28'], r('II', 28, 29)), (['II.29'], ['II.30']), (['II.30'], ['II.31']),
          (r('VIII', 12, 17), r('VIII', 12, 13)),
          (r('IX', 10, 11), ['IX.9']), (r('IX', 12, 13), ['IX.10']), (r('IX', 14, 16), ['IX.11']), (['IX.17'], ['IX.12']),
          (r('IX', 18, 22), ['IX.13']), (['IX.23'], ['IX.14'])]
inblock = {x for b in BLOCKS for x in b[0]}; eblock = {x for b in BLOCKS for x in b[1]}
for uid in U:
    if uid in inblock or uid.split('.')[0] in ('Ded', 'Allo'): continue
    if uid in EN and uid not in eblock: BLOCKS.append(([uid], [uid]))
used = {e for b in BLOCKS for e in b[1]}
assert not set(EN) - used, sorted(set(EN) - used)
missing = [e for b in BLOCKS for e in b[1] if e not in EN]; assert not missing, missing
C = sum(len(EN[e]['text']) for b in BLOCKS for e in b[1]) / sum(len(U[l]['text']) for b in BLOCKS for l in b[0])
def lspans(uid):
    lt = U[uid]['text']; F = sentences(lt, LA_ABBR)
    if len(F) > 1 and re.fullmatch(r'\s*(<i>)?§\.?\s*[IVXLC\d]+\.\s*', lt[F[0][0]:F[0][1]]): F = [[F[0][0], F[1][1]]] + F[2:]
    return [list(x) for x in F]
ASSIGN = collections.defaultdict(list); PAGE = {}
for L, E in BLOCKS:
    S = [EN[e]['text'][x:y].strip() for e in E for x, y in sentences(EN[e]['text'], EN_ABBR)]
    if len(L) == 1: ASSIGN[L[0]] += S; PAGE[L[0]] = EN[E[0]]['page']; continue
    F, owner = [], []
    for l in L:
        for x, y in lspans(l): F.append(y - x); owner.append(l)
    last = L[0]
    for f, e in align(F, S, C):   # an English-only group goes with the Latin § before it
        l = owner[f[0]] if f else last
        for j in e: ASSIGN[l].append(S[j])
        last = l
    # the English page of a Latin § in a block: that of the English § where its first sentence stands
    starts = {}
    for e in E:
        for x, y in sentences(EN[e]['text'], EN_ABBR): starts.setdefault(EN[e]['text'][x:y].strip(), EN[e]['page'])
    for l in L: PAGE[l] = starts.get(ASSIGN[l][0], EN[E[0]]['page']) if ASSIGN[l] else EN[E[0]]['page']
layer, st = {}, collections.Counter()
for uid, E in ASSIGN.items():
    F = lspans(uid)
    groups = align([y - x for x, y in F], E, C) if E else [[list(range(len(F))), []]]
    layer[uid] = {'page': PAGE[uid], 'sents': E, 'notes': [], 'fr': F, 'align': groups, 'flags': []}
    st['units'] += 1; st['groups'] += len(groups); st['1-1'] += sum(1 for f, e in groups if len(f) == 1 and len(e) == 1)
    st['la only'] += sum(1 for f, e in groups if not e); st['en only'] += sum(1 for f, e in groups if not f)
order = {u['id']: i for i, u in enumerate(T['units'])}
layer = dict(sorted(layer.items(), key=lambda kv: order[kv[0]]))
p = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
old = json.load(open(p))['units'] if os.path.exists(p) else {}
for k, u in layer.items():
    o = old.get(k)
    if o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr']: u['flags'] = o['flags']
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation',
     'source': "Richard Cumberland, A Treatise of the Laws of Nature, made English from the Latin by John Maxwell (London: R. Phillips, 1727), "
               "the Introduction and Chapters I-IX, transcribed from the York University copy (archive.org treatiseoflawsof00cumbuoft). "
               "Maxwell's dedication, preface, introductory essays, remarks after Chapters I-V, footnotes, marginal summaries, appendices and index are left out.",
     'description': 'page: page of the 1727 print where the English § begins. sents: English sentences. fr: spans of the Latin sentences in the unit text. '
                    'align: groups [[Latin sentence indices], [English sentence indices]], by sentence length within each §, or within a block of §§ '
                    'where Maxwell numbers them otherwise (Latin II §§ 28-30, VIII §§ 12-17, IX §§ 10-23). flags: translation problems.',
     'units': layer}
json.dump(L, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
print(dict(st), 'chars en/la %.2f' % C, 'English units', len(EN), 'Latin units without English:', [u for u in U if u not in layer])
print('block sentences:', {tuple(b[0])[0] + '-' + b[0][-1]: [len(ASSIGN[l]) for l in b[0]] for b in BLOCKS if len(b[0]) > 1})
