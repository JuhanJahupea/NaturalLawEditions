# en_align_ele.py <units_en.json> <text.json>: the English layer of Pufendorf, Elementorum jurisprudentiae universalis (Cambridge 1672):
# Oldfather's translation (1931) of the Cambridge text, revised by Behme (Liberty Fund 2009; tools/transcription/en_extract_ele.py), aligned
# unit by unit with the Latin by sentence length (Gale-Church costs and priors, as in en_align_off.py). Writes
# editions/pufendorf-elementorum-1672/layers/english.json.
#  - Every English unit has the id of the Latin unit it translates; the §§ agree in number throughout.
#  - <Div>.<n>.0: the statement goes with the Latin heading and statement; the summary items, one English sentence each, go with the Latin
#    items "I." "II." ... one to one where the counts agree.
#  - The preface is one English text; the Latin units are its pages (Praef.1-6). The English is aligned with the six pages as one
#    sequence, and each English group stands in the page that holds most of its Latin; a Latin piece of the group on the next or the
#    page before stands there as Latin with no English.
#  - Behme translates all the Latin, so a group of Latin or English alone joins its neighbour (tidy). The lists numbered (1), (2) ...
#    in Def. XVIII § 6, Obs. I § 6 and Obs. IV § 30 are sentences in the English and parts of sentences in the Latin.
import sys, os, re, json, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
ef, tf = sys.argv[1:3]
EN = json.load(open(ef))['units']; T = json.load(open(tf)); ED = 'pufendorf-elementorum-1672'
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
    # Behme translates the whole Latin: a group with no English or no Latin is the aligner's, not the text's; it joins the group
    # before it (the first, the group after it). In the preface a Latin piece at the edge of a page stays alone: its sentence runs on.
    out = []
    for k, (f, e) in enumerate(groups):
        if (not f or not e) and not (keep_edges and not e and k in (0, len(groups) - 1)):
            if out: out[-1] = [out[-1][0] + f, out[-1][1] + e]; continue
            if k + 1 < len(groups): groups[k + 1] = [f + groups[k + 1][0], e + groups[k + 1][1]]; continue
        out.append([f, e])
    return out
ROM = [(10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')]
def roman(n):
    s = ''
    for v, r in [(50, 'L'), (40, 'XL')] + ROM:
        while n >= v: s += r; n -= v
    return s
def la_spans(u):
    t = u['text']
    if u['id'].endswith('.0') and u['id'] != 'App.0':   # heading and statement, then the summary items I. II. ...
        m = re.match(r'\s*(?:DEFINITIO|AXIOMA|OBSERVATIO)\s+[IVXL]+\.\s*', t); pos, starts, k = m.end(), [], 1
        while True:
            mm = re.compile(r'(?<=\s)(?:%s|%d)\.\s' % (roman(k), k)).search(t, pos)   # Def. VI prints "1."
            if not mm: break
            starts.append(mm.start()); pos = mm.end(); k += 1
        b = [0] + starts + [len(t)]
        return [(b[i], b[i] + len(t[b[i]:b[i + 1]].rstrip())) for i in range(len(b) - 1)]
    F = sentences(t, LA_ABBR)
    if len(F) > 1 and re.fullmatch(r'\s*§\.?\s*\d+\.\s*', t[F[0][0]:F[0][1]]): F = [(F[0][0], F[1][1])] + F[2:]
    return F
def en_sents(e):
    if 'sents' in e: return e['sents']
    return [e['text'][x:y].strip() for x, y in sentences(e['text'], EN_ABBR)]
def en_page(e, off):
    p = e['page']
    for o, q in e.get('pages', []):
        if o <= off and q: p = q
    return p
U = [u for u in T['units'] if u['kind'] != 'heading']
LA = {u['id']: la_spans(u) for u in U}
C = sum(len(t) for e in EN.values() for t in en_sents(e)) / sum(y - x for F in LA.values() for x, y in F)
layer, st = {}, collections.Counter()
def put(uid, E, groups, page):
    layer[uid] = {'page': page, 'sents': E, 'notes': [], 'fr': [[x, y] for x, y in LA[uid]], 'align': groups, 'flags': []}
    st['units'] += 1; st['groups'] += len(groups); st['1-1'] += sum(1 for f, e in groups if len(f) == 1 and len(e) == 1)
    st['la only'] += sum(1 for f, e in groups if not e); st['en only'] += sum(1 for f, e in groups if not f)
mism = []
for u in U:
    uid = u['id']
    if uid.startswith('Praef'): continue
    e = EN[uid]; E = en_sents(e); F = LA[uid]
    if uid.endswith('.0') and uid != 'App.0':
        if len(F) == len(E): groups = [[[k], [k]] for k in range(len(F))]
        else: mism.append('%s: %d Latin items, %d English' % (uid, len(F), len(E))); groups = align([y - x for x, y in F], [len(s) for s in E], C)
    else: groups = align([y - x for x, y in F], [len(s) for s in E], C)
    put(uid, E, tidy(groups), e['page'])
# the preface: six Latin pages, one English text
P = [u for u in U if u['id'].startswith('Praef')]
seq = [(u['id'], k, y - x) for u in P for k, (x, y) in enumerate(LA[u['id']])]
e = EN['Praef']; ES = sentences(e['text'], EN_ABBR); E = [e['text'][x:y].strip() for x, y in ES]
G = align([w for _, _, w in seq], [len(s) for s in E], C)
per = {u['id']: [] for u in P}; last = P[0]['id']
for f, g in G:
    share = collections.Counter()
    for i in f: share[seq[i][0]] += seq[i][2]
    home = share.most_common(1)[0][0] if share else last; last = home
    for pid in dict.fromkeys(seq[i][0] for i in f):
        if pid != home: per[pid].append(([seq[i][1] for i in f if seq[i][0] == pid], []))
    per[home].append(([seq[i][1] for i in f if seq[i][0] == home], g))
for u in P:
    js = [j for f, g in per[u['id']] for j in g]; base = min(js) if js else 0
    groups = tidy([[f, [j - base for j in g]] for f, g in per[u['id']]], True)
    put(u['id'], [E[j] for j in js], groups, en_page(e, ES[base][0]) if js else e['page'])
p = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
old = json.load(open(p))['units'] if os.path.exists(p) else {}
for k, u in layer.items():
    o = old.get(k)
    if o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr']: u['flags'] = o['flags']
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation',
     'source': "Samuel Pufendorf, Two Books of the Elements of Universal Jurisprudence, translated by William Abbott Oldfather (1931) from the "
               "Cambridge text of 1672, revised by Thomas Behme (Indianapolis: Liberty Fund, 2009), from the text of Liberty Fund's PDF "
               "(Online Library of Liberty, title 2220, generated September 2011). Behme checked Oldfather against the Latin of 1672 and made his "
               "terms consistent (potestas \"authority\", imperium \"sovereignty\"); where the Latin departs from his standard term he gives "
               "it in brackets, and these brackets stand in the text. The preface is one English text, cut at the Latin page breaks. The "
               "statements of the definitions, axioms and observations, in title case in the PDF, are put in sentence case. Greek letters the "
               "PDF text lost are restored from the Latin. Left out: Behme's introduction, note on the text and notes, the notes of "
               "Oldfather's that Behme keeps, and the title page.",
     'description': 'page: Liberty Fund PDF page. sents: English sentences. fr: spans of the Latin sentences in the unit text. align: groups '
                    '[[Latin sentence indices], [English sentence indices]], by sentence length within each unit; in the opening unit of '
                    'a definition, axiom or observation the summary items pair one to one. flags: translation problems.',
     'units': layer}
with open(p, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
print(dict(st), 'chars en/la %.2f' % C, 'mismatched summaries:', mism)
print('Latin units without English:', [u['id'] for u in U if u['id'] not in layer])
