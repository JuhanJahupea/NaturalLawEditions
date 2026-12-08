# en_align_jbp.py <text.json>: the English layer of Grotius, De iure belli ac pacis (Amsterdam 1646): The Rights of War and Peace
# (London 1738, from Barbeyrac's French of 1724; Liberty Fund 2005, ed. Richard Tuck; tools/transcription/en_jbp.py), aligned unit by
# unit with the Latin by sentence length (Gale-Church costs and priors, as in en_align_off.py). Writes
# editions/grotius-de-jure-belli-1646/layers/english.json.
#  - Ded and Prol.n pair by id (the Latin Prolegomena are divided as the English, tools/transcription/jbp46_data.py). B.C.S pairs with
#    the Latin § of the same number, except I.2: the Latin § IX is English §§ IX and X (MAP).
#  - notes: none. The 1738 notes are Barbeyrac's, with Grotius's annotations in them; Tuck's apparatus is left out.
import sys, os, re, json, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
tf = sys.argv[1]
EN = json.load(open(WORK + '/en/jbp/units.json')); T = json.load(open(tf)); ED = 'grotius-de-jure-belli-1646'
LA_ABBR = r'(?:§|L|N|l|lib|Lib|c|cap|Cap|p|pp|n|v|vid|Vid|seq|seqq|conf|cf|ibid|Ibid|Id|id|Tom|tom|Gen|Exod|Levit|Deut|Matth|Rom|Cor|Act|Joh|Luc|Marc|Hebr|Ps|Prov|Eccl|Cic|Off|Sen|Ep|Dig|Cod|Inst|Nov|tit|leg|art|sect|Sect|ult|pen|D|C|M|S|T|Q|Sam|Reg|Ezech|Jer|Esa|Philipp|Ephes|Gal|Col|Thess|Tim|Tit|Pet|Jac)'
EN_ABBR = r'(?:§|§§|L|N|l|lib|Lib|c|cap|Cap|p|pp|n|no|v|ver|vid|seq|sequ|cf|viz|etc|Mr|St|Dr|vol|ch|chap|ff|Ibid|ibid|Id|Tom|Gen|Exod|Deut|Matth|Rom|Cor|Act|Joh|Luc|Marc|Hebr|Ps|Prov|Cic|Off|Sen|Ep|Dig|Cod|Inst|Nov|tit|art|sec|Sect|D|C|M|S|T|Sam|Reg|Ezek|Jer|Isa|Ephes|Gal|Col|Thess|Tim|Pet)'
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
         (4, 1): .0005, (1, 4): .0005, (5, 1): .0002, (1, 5): .0002, (4, 2): .0002, (2, 4): .0002}   # wider groups: the 1716 text often joins or splits Latin periods
def cost(lf, le, c, s2=6.8):
    if lf == 0 or le == 0: return 0.0
    m = (lf + le / c) / 2; d = (le - lf * c) / math.sqrt(m * s2)
    return -math.log(max(1e-12, 2 * (1 - phi(abs(d)))))
def cut(uid, at):   # (text before the phrase, text from the phrase)
    t = EN[uid]['text']; i = t.find(at); assert i > 0, (uid, at); return t[:i].rstrip(), t[i:]
# English text for each Latin unit: list of (text, aligned?)
SRC = collections.defaultdict(list); PAGE = {}
R = {'I': 1, 'II': 2, 'III': 3}
MAP = {'I.2.9': ['1.2.9', '1.2.10']}
def en_ids(lid):
    if lid in MAP: return MAP[lid]
    p = lid.split('.')
    return [lid] if p[0] in ('Ded', 'Prol') else ['%d.%s.%s' % (R[p[0]], p[1], p[2])]
for u in T['units']:
    if u['kind'] == 'heading': continue
    for e in en_ids(u['id']):
        if e in EN: SRC[u['id']].append((EN[e]['text'], True)); PAGE.setdefault(u['id'], EN[e]['page'])
used = {e for k in SRC for e in en_ids(k)}
assert not set(EN) - used, sorted(set(EN) - used)
U = [u for u in T['units'] if u['id'] in SRC]
C = sum(len(t) for u in U for t, al in SRC[u['id']] if al) / max(1, sum(len(u['text']) for u in U))
layer, st = {}, collections.Counter()
for u in U:
    lt = u['text']; F = sentences(lt, LA_ABBR)
    if len(F) > 1 and re.fullmatch(r'\s*§\.?\s*\d+\.\s*', lt[F[0][0]:F[0][1]]): F = [[F[0][0], F[1][1]]] + F[2:]
    E, extra = [], []
    for t, al in SRC[u['id']]:
        S = [t[x:y].strip() for x, y in sentences(t, EN_ABBR)]
        (E if al else extra).extend(S)
    n, m = len(F), len(E); INF = float('inf')
    Dm = [[INF] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]; Dm[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if Dm[i][j] == INF: continue
            for (p, q), pr in PRIOR.items():
                if i + p > n or j + q > m: continue
                lf = sum(F[x][1] - F[x][0] for x in range(i, i + p)); le = sum(len(E[y]) for y in range(j, j + q))
                cc = Dm[i][j] - math.log(pr) + cost(lf, le, C)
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
    groups += [[[], [m + k]] for k in range(len(extra))]
    notes = []
    layer[u['id']] = {'page': PAGE[u['id']], 'sents': E + extra, 'notes': notes, 'fr': [[x, y] for x, y in F], 'align': groups, 'flags': []}
    st['units'] += 1; st['groups'] += len(groups); st['1-1'] += sum(1 for f, e in groups if len(f) == 1 and len(e) == 1)
    st['la only'] += sum(1 for f, e in groups if not e); st['en only'] += sum(1 for f, e in groups if not f); st['notes'] += len(notes)
p = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
old = json.load(open(p))['units'] if os.path.exists(p) else {}
for k, u in layer.items():
    o = old.get(k)
    if o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr']: u['flags'] = o['flags']
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation',
     'source': "Hugo Grotius, The Rights of War and Peace, in Three Books, translated from Jean Barbeyrac's French of 1724 (London 1738), "
               "edited by Richard Tuck (Indianapolis: Liberty Fund, 2005), 3 vols. Ded is the dedication to Louis XIII; the Prolegomena are "
               "the Preliminary Discourse, §§ I-LXII. Latin I.2 § IX is English §§ IX and X. Barbeyrac's notes, Tuck's introduction and "
               "apparatus, the translator's Life of Grotius and the indexes are left out.",
     'description': 'page: Liberty Fund page. sents: English sentences. fr: spans of the Latin sentences in the unit text. align: groups '
                    '[[Latin sentence indices], [English sentence indices]], by sentence length within each §. flags: translation problems.',
     'units': layer}
json.dump(L, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
print(dict(st), 'chars en/la %.2f' % C, 'Latin units without English:', [u['id'] for u in T['units'] if u['id'] not in SRC and u['kind'] != 'heading'])
