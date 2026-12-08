# en_align_off.py <units_en.json> <text.json>: the English layer of Pufendorf, De officio (Lund 1673): Tooke's translation in its 1716
# text (London 1735, ed. Hunter and Saunders, Liberty Fund 2003; tools/transcription/en_extract_off.py), aligned unit by unit with the
# Latin by sentence length (Gale-Church costs and priors, as in en_align_jg.py). Writes editions/pufendorf-de-officio-1673/layers/english.json.
#  - The English §§ pair with the Latin §§ of the same number, except where the 1716 text departs from the 1673 order (MAP below):
#    in I.5 the 1716 text inserts §§ II (from "The Care of the Soul") to IX, taken from De jure naturae et gentium II.iv through
#    Barbeyrac's French of 1707, and moves Latin § 10 to its § XIX; in I.15 the Latin §§ 15-16 are one English §; in II.3 the Latin
#    § 10 is the second half of English § VII. It moves §§ in I.12, I.15, I.16, II.1 and II.3 (off_map.EN).
#  - English text with no Latin (the I.5 insertion) stands in the unit it follows as English-only groups.
#  - notes: the 1716 notes, as "<mark> <text>". The bracketed comment that Hunter and Saunders add to some of them is left out, as are
#    their own notes and introduction.
import sys, os, re, json, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
ef, tf = sys.argv[1:3]
D = json.load(open(ef)); EN = D['units']; T = json.load(open(tf)); ED = 'pufendorf-de-officio-1673'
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
# English text for each Latin unit: list of (text, aligned?) and the English units whose notes go with it
SRC = collections.defaultdict(list); NOTES = collections.defaultdict(list); PAGE = {}
def put(lid, eid, text=None, aligned=True):
    SRC[lid].append((EN[eid]['text'] if text is None else text, aligned)); NOTES[lid].append(eid); PAGE.setdefault(lid, EN[eid]['page'])
a, b = cut('I.5.2', 'The Care of the Soul consists')
put('I.5.1', 'I.5.1'); put('I.5.2', 'I.5.2', a); put('I.5.2', 'I.5.2', b, False)
for e in range(3, 10): put('I.5.2', 'I.5.%d' % e, None, False)
for l, e in [(3, 10), (4, 11), (5, 12), (6, 13), (7, 14), (8, 15), (9, 16), (10, 19), (11, 17), (12, 18)] + [(l, l + 7) for l in range(13, 25)]:
    put('I.5.%d' % l, 'I.5.%d' % e)
a, b = cut('I.15.15', 'And thus what the Duties'); put('I.15.15', 'I.15.15', a); put('I.15.16', 'I.15.15', b); NOTES['I.15.16'].remove('I.15.15')
a, b = cut('II.3.7', 'And as the Father ought not'); put('II.3.7', 'II.3.7', a); put('II.3.10', 'II.3.7', b); NOTES['II.3.10'].remove('II.3.7')
from off_map import EN as REORDER   # §§ the 1716 text moves (the order of Barbeyrac's French of 1707)
for l, e in REORDER.items(): put(l, e)
DONE = {'I.5.%d' % e for e in range(1, 32)} | {'I.15.15', 'II.3.7'} | set(REORDER.values())
for k in EN:
    if k not in DONE: assert k not in SRC, k; put(k, k)
def note_text(x):
    t = x['text'].strip()
    if t.startswith('See Julius Rondinus'): t = t[:t.index('p. 46, 47.') + len('p. 46, 47.')]   # an editors' note runs on in the extraction
    m = re.search(r'\s*\[[^\[]*\]\s*$', t)
    if m: t = t[:m.start()].rstrip()
    return '%s %s' % (x['mark'], t)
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
    notes = [note_text(x) for e in dict.fromkeys(NOTES[u['id']]) for x in D['notes'].get(e, [])]
    layer[u['id']] = {'page': PAGE[u['id']], 'sents': E + extra, 'notes': notes, 'fr': [[x, y] for x, y in F], 'align': groups, 'flags': []}
    st['units'] += 1; st['groups'] += len(groups); st['1-1'] += sum(1 for f, e in groups if len(f) == 1 and len(e) == 1)
    st['la only'] += sum(1 for f, e in groups if not e); st['en only'] += sum(1 for f, e in groups if not f); st['notes'] += len(notes)
p = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
old = json.load(open(p))['units'] if os.path.exists(p) else {}
for k, u in layer.items():
    o = old.get(k)
    if o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr']: u['flags'] = o['flags']
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation',
     'source': "Samuel Pufendorf, The Whole Duty of Man, According to the Law of Nature, translated by Andrew Tooke (1691), in the text of the "
               "fourth edition (London 1716) as printed in the fifth (London 1735), edited by Ian Hunter and David Saunders (Indianapolis: Liberty "
               "Fund, 2003). The 1716 editors revised Tooke from Barbeyrac's French of 1707. In I.5 they insert §§ II (from \"The Care of the "
               "Soul\") to IX, from De jure naturae et gentium II.iv; these stand as English with no Latin after Latin § 2, and Latin § 10 is "
               "their § XIX. Latin I.15 §§ 15-16 are one English §, and Latin II.3 § 10 is the second half of English § VII: each is split at "
               "the Latin break. The 1716 text also moves §§ in I.12 (§ 15 first), I.15 (§§ 3-4 after 5-7), I.16 (§§ 8-9), II.1 (§§ 10-11) and "
               "II.3 (§§ 8-10): each English § stands with the Latin § it translates. notes: the 1716 notes. Hunter and Saunders's introduction, notes and bracketed comments are left out.",
     'description': 'page: Liberty Fund page. sents: English sentences. fr: spans of the Latin sentences in the unit text. align: groups '
                    '[[Latin sentence indices], [English sentence indices]], by sentence length within each §; a group with no Latin is English '
                    'the 1716 text adds. notes: the 1716 notes. flags: translation problems.',
     'units': layer}
json.dump(L, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
print(dict(st), 'chars en/la %.2f' % C, 'Latin units without English:', [u['id'] for u in T['units'] if u['id'] not in SRC and u['kind'] != 'heading'])
