# en_align_car.py <units_en.json>: the English layer of Carmichael's edition of Pufendorf, De officio, with his Supplementa and
# Observationes (Edinburgh 1724). Writes editions/carmichael-supplementa-1724/layers/english.json.
#  - Carmichael's text (dedication, preface, Supplements I-IV, appendix of theses): Silverthorne's translation (Liberty Fund 2002;
#    tools/transcription/en_extract_car.py), aligned unit by unit with the Latin by sentence length (Gale-Church, as in en_align_ele.py).
#    The preface is aligned as one sequence over Praef.1-15 and each group stands in the paragraph that holds most of its Latin; the
#    editors leave out the end of the preface (on the text of Pufendorf, the numbering of the paragraphs and the index: the end of
#    Praef.15 and Praef.16) and keep the date (Praef.17).
#  - Pufendorf's text (his preface, AP.0-9, and Books I-II): the English of 1716 (The Whole Duty of Man, as in the layer of De officio
#    1673), with its alignment and flags. Carmichael prints the text of 1673 (collation-1673.json: 406 differences of spelling and
#    408 of reading in 42,500 words), so the 1673 sentence spans are carried to his text by a character alignment of the two Latin
#    texts. His preface of Pufendorf's is ten §§ where 1673 has one text; his I.13 § 4 is 1673 §§ 4-10 and his § 5 is 1673 § 11. Each
#    group goes to the § that holds most of its Latin; a piece of its Latin in the next § stands there with no English.
#  - Carmichael's bracketed paragraphs on advocates and physicians in II.18.10: Silverthorne's English, aligned after the 1716 text.
#  - notes: Carmichael's observations in Silverthorne's English, each with the Latin mark ("(2) ..."); the editors leave out the
#    shorter observations (cross-references and elementary explanations). "…" marks an observation given in part.
import sys, os, re, json, math, collections, difflib, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = json.load(open(sys.argv[1])); EN, NO = D['units'], D['notes']
ED = 'carmichael-supplementa-1724'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'))); CU = {u['id']: u for u in T['units']}
OT = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', 'pufendorf-de-officio-1673', 'text.json')))['units']}
OE = json.load(open(os.path.join(ROOT, 'editions', 'pufendorf-de-officio-1673', 'layers', 'english.json')))['units']
LA_ABBR = r'(?:§|L|N|l|lib|Lib|c|cap|Cap|p|pp|n|v|vid|Vid|seq|seqq|conf|cf|ibid|Ibid|Id|id|Tom|tom|Gen|Exod|Levit|Deut|Matth|Rom|Cor|Act|Joh|Luc|Marc|Hebr|Ps|Prov|Eccl|Cic|Off|Sen|Ep|Dig|Cod|Inst|Nov|tit|leg|art|sect|Sect|ult|pen|D|C|M|S|T|Q|Sam|Reg|Ezech|Jer|Esa|Philipp|Ephes|Gal|Col|Thess|Tim|Tit|Pet|Jac|Obs|Supplem|Suppl|Append|Cl|Cel|V|Sc|sc|Lect|Exc|Ed|Edit|Observ|Not|Dissert)'
EN_ABBR = r'(?:§|§§|L|N|l|lib|Lib|c|cap|Cap|p|pp|n|nn|no|v|ver|vid|seq|sequ|cf|viz|etc|Mr|St|Dr|vol|ch|chs|chap|ff|Ibid|ibid|Id|Tom|Gen|Exod|Deut|Matth|Rom|Cor|Act|Joh|Luc|Marc|Hebr|Ps|Prov|Cic|Off|Sen|Ep|Dig|Cod|Inst|Nov|tit|art|sec|secs|Sect|bk|D|C|M|S|T|Sam|Reg|Ezek|Jer|Isa|Ephes|Gal|Col|Thess|Tim|Pet|e\.g|i\.e)'
def sentences(t, abbr):
    out, start, depth = [], 0, 0
    for i, ch in enumerate(t):
        if ch in '([': depth += 1
        elif ch in ')]': depth = max(0, depth - 1)
        if ch not in '.?!' or depth: continue
        m = re.match(r'[.?!]["»”’)]*\s+(?=(?:<<P>>|<[^>]+>)*[«"“A-ZÆŒ(])', t[i:])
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
    k = 0
    while k + 1 < len(groups):
        g, h = groups[k], groups[k + 1]
        if (not g[1] and not h[0]) or (not g[0] and not h[1]): groups[k:k + 2] = [[g[0] + h[0], g[1] + h[1]]]; k = max(0, k - 1)
        else: k += 1
    if (n == 1 or m == 1) and n and m: groups = [[list(range(n)), list(range(m))]]
    return groups
def tidy(groups, keep_edges=False):   # a group with no English or no Latin joins its neighbour (Silverthorne translates the whole text)
    out = []
    for k, (f, e) in enumerate(groups):
        if (not f or not e) and not (keep_edges and not e and k in (0, len(groups) - 1)):
            if out: out[-1] = [out[-1][0] + f, out[-1][1] + e]; continue
            if k + 1 < len(groups): groups[k + 1] = [f + groups[k + 1][0], e + groups[k + 1][1]]; continue
        out.append([f, e])
    return out
def la_spans(t):
    F = sentences(t, LA_ABBR)
    if len(F) > 1 and re.fullmatch(r'\s*(?:§\.?\s*)?[IVXL\d]+\.\s*', t[F[0][0]:F[0][1]]): F = [(F[0][0], F[1][1])] + F[2:]
    return F
def en_sents(t): return [t[x:y].strip() for x, y in sentences(t, EN_ABBR)]
def en_page(e, off):
    p = e['page']
    for o, q in e.get('pages', []):
        if o <= off: p = q
    return p
layer, st = {}, collections.Counter()
def put(uid, page, E, F, groups):
    layer[uid] = {'page': page, 'sents': E, 'notes': [], 'fr': [[x, y] for x, y in F], 'align': groups, 'flags': []}
# ---- Carmichael's text: Silverthorne
SIL = [u['id'] for u in T['units'] if u['id'] == 'Ded' or u['id'].startswith(('S1.', 'S2.', 'S3.', 'S4.', 'App.'))]
C = sum(len(s) for k in SIL if k in EN for s in en_sents(EN[k]['text'])) / sum(len(CU[k]['text']) for k in SIL if k in EN)
for uid in SIL:
    if uid not in EN: print('no English:', uid); continue
    F = la_spans(CU[uid]['text']); E = en_sents(EN[uid]['text'])
    put(uid, EN[uid]['page'], E, F, tidy(align([y - x for x, y in F], [len(s) for s in E], C)))
# the preface: the English paragraphs that begin the Latin paragraphs Praef.1-15 (the Latin sometimes joins two English paragraphs);
# the Latin from the paragraph on the text of Pufendorf on (the end of Praef.15) has no English
P = ['Praef.%d' % i for i in range(1, 16)]
START = ['No one with the least tincture', 'For more than fifty years', 'When this treatise was published', 'For all writers on ethics',
         'Nor should it be objected', 'No one who cares sincerely', 'The importance of keeping moral philosophy', 'They are therefore merely dabblers',
         'Some understanding of the nature', 'It has been for a long time', 'I have attempted to take particular care',
         'Whether I have contributed anything', 'I have tried not to overlook', 'I will not delay to speak', 'I am not ignorant of the fact']
e = EN['Praef']; et = e['text']; at = [et.index(x) for x in START] + [len(et)]
cutp = CU['Praef.15']['text'].index('<<P>>In Auctoris Textu edendo')
for k, p in enumerate(P):
    lt = CU[p]['text']; F = la_spans(lt)
    tail = [n for n, (x, y) in enumerate(F) if p == 'Praef.15' and x >= cutp]
    Fa = [x for n, x in enumerate(F) if n not in tail]; E = en_sents(et[at[k]:at[k + 1]])
    groups = tidy(align([y - x for x, y in Fa], [len(s) for s in E], C)) + [[[n], []] for n in tail]
    put(p, en_page(e, at[k]), E, F, groups)
t17 = CU['Praef.17']['text']; d = t17.index('Ex Ædibus')   # "Vale, Lector ..." has no English; the date has
put('Praef.17', EN['Praef.17']['page'], [EN['Praef.17']['text']], [(0, len(t17[:d].rstrip())), (d, len(t17.rstrip()))], [[[0], []], [[1], [0]]])
# ---- Pufendorf's text: the English of 1716, carried from the layer of De officio 1673
FOLD = str.maketrans({'j': 'i', 'v': 'u', 'æ': 'e', 'œ': 'e', 'ſ': 's', 'y': 'i'})
def fold(t):
    out = []
    for ch in t:
        b = unicodedata.normalize('NFD', ch.lower())[0]
        out.append(b.translate(FOLD) if len(b.translate(FOLD)) == 1 else b)
    return ''.join(out)
def charmap(a, b):   # position in a -> position in b
    sm = difflib.SequenceMatcher(None, fold(a), fold(b), autojunk=False); M = sm.get_matching_blocks()
    def f(p):
        prev = (0, 0)
        for i, j, n in M:
            if i <= p < i + n: return j + p - i
            if p < i:   # in a gap: in proportion between the blocks on either side
                (pi, pj), span_a, span_b = prev, i - prev[0], j - prev[1]
                return pj + (round((p - pi) * span_b / span_a) if span_a else 0)
            prev = (i + n, j + n)
        return len(b)
    return f
def snap(t, p, lo, hi):   # the nearest word start to p within [lo, hi)
    best = None
    for q in range(max(lo, p - 25), min(hi, p + 26)):
        if (q == lo or t[q - 1].isspace()) and not t[q].isspace() and (best is None or abs(q - p) < abs(best - p)): best = q
    return p if best is None else best
BLOCKS = [(['Praef'], ['AP.%d' % i for i in range(10)]), (['I.13.%d' % i for i in range(4, 11)], ['I.13.4']), (['I.13.11'], ['I.13.5'])]
inblock = {x for s, t in BLOCKS for x in s}
BLOCKS += [([k], [k]) for k in OE if k not in inblock]
cut_ins = CU['II.18.10']['text'].index(' * [')
lost = collections.Counter()
for src, tgt in BLOCKS:
    # the 1673 side: one text, its sentence spans, the English and the groups
    S, so, FR, ES, GR, FL = '', {}, [], [], [], []
    for k in src:
        o = OE[k]; base, ebase, gbase = len(S) + (1 if S else 0), len(ES), len(GR)
        S += ('\n' if S else '') + OT[k]['text']; so[k] = base
        fb = len(FR); FR += [(base + x, base + y) for x, y in o['fr']]; ES += o['sents']
        GR += [[[fb + i for i in f], [ebase + j for j in e]] for f, e in o['align']]
        FL += [dict(fl, k=gbase + fl['k'], src=k, srcbase=base) for fl in o['flags']]
        page = OE[src[0]]['page']
    Tt, to = '', {}
    for k in tgt:
        to[k] = len(Tt) + (1 if Tt else 0); Tt += ('\n' if Tt else '') + (CU[k]['text'][:cut_ins] if k == 'II.18.10' else CU[k]['text'])
    ends = {k: to[k] + len(CU[k]['text'][:cut_ins] if k == 'II.18.10' else CU[k]['text']) for k in tgt}
    f = charmap(S, Tt)
    # sentence starts in the 1724 text; unit starts cut a sentence that runs over two §§
    cuts = sorted({snap(Tt, f(x), 0, len(Tt)) for x, _ in FR[1:]} | {to[k] for k in tgt})
    starts = [0] + [snap(Tt, f(x), 0, len(Tt)) for x, _ in FR[1:]]
    pieces = []   # (unit, start, end, 1673 sentence index)
    for a, b in zip(cuts, cuts[1:] + [len(Tt)]):
        u = next(k for k in reversed(tgt) if to[k] <= a)
        b = min(b, ends[u]); s = Tt[a:b]
        if not s.strip(): continue
        a2 = a + len(s) - len(s.lstrip()); b2 = a + len(s.rstrip())
        i = max([n for n, x in enumerate(starts) if x <= a] or [0])
        if pieces and pieces[-1][4] and pieces[-1][0] == u: pieces[-1] = (u, pieces[-1][1], b2 - to[u], i, False); continue   # after a § label
        pieces.append((u, a2 - to[u], b2 - to[u], i, bool(re.fullmatch(r'§\.?\s*[IVXL]+\.(?:\s*\d+\.)?', s.strip()))))
    # each group goes to the unit that holds most of its Latin
    out = {k: [] for k in tgt}; where = {}; last = tgt[0]
    for gi, (fs, es) in enumerate(GR):
        mine = [p for p in pieces if p[3] in fs]
        share = collections.Counter()
        for p in mine: share[p[0]] += p[2] - p[1]
        home = share.most_common(1)[0][0] if share else last; last = home
        for u in dict.fromkeys(p[0] for p in mine):
            ps = [p for p in mine if p[0] == u]
            out[u].append((min(p[1] for p in ps), ps, es if u == home else [], gi if u == home else None))
        if not mine: out[home].append((out[home][-1][0] if out[home] else 0, [], es, gi))
    for u in tgt:
        items = sorted(out[u], key=lambda x: x[0])   # stable: English-only groups keep their place
        F, E, groups, gmap = [], [], [], {}
        for _, ps, es, gi in items:
            fi = list(range(len(F), len(F) + len(ps))); F += [(p[1], p[2]) for p in ps]
            ei = list(range(len(E), len(E) + len(es))); E += [ES[j] for j in es]
            if gi is not None: gmap[gi] = len(groups)
            groups.append([fi, ei])
        # flags: the Latin phrase carried to the 1724 text
        flags = []
        for fl in FL:
            if fl['k'] not in gmap: continue
            gk = gmap[fl['k']]; x = dict(fl); del x['src'], x['srcbase']; x['k'] = gk
            if fl['fr']:
                ut = CU[u]['text']; la = ' '.join(ut[F[i][0]:F[i][1]] for i in groups[gk][0])
                if fl['fr'] not in la:
                    p0 = S.find(fl['fr'], fl['srcbase'])
                    if p0 >= 0:
                        a, b = f(p0) - to[u], f(p0 + len(fl['fr']) - 1) + 1 - to[u]
                        if 0 <= a < b <= len(ut): x['fr'] = ut[a:b].strip()
                    if x['fr'] not in la: lost['flag phrase'] += 1
            flags.append(x)
        # the English of the 1716 text for this unit: its page is that of the first 1673 unit whose English it holds
        put(u, page + ' (Whole Duty)', E, F, groups); layer[u]['flags'] = flags
        st['1716 units'] += 1
# Carmichael's paragraphs in II.18.10, after the 1716 text
u = layer['II.18.10']; ut = CU['II.18.10']['text']
F2 = [(cut_ins + 1 + x, cut_ins + 1 + y) for x, y in la_spans(ut[cut_ins + 1:])]; E2 = en_sents(EN['II.18.10/ins']['text'])
G2 = tidy(align([y - x for x, y in F2], [len(s) for s in E2], C))
n0, m0 = len(u['fr']), len(u['sents'])
u['fr'] += [[x, y] for x, y in F2]; u['sents'] += E2; u['align'] += [[[n0 + i for i in f], [m0 + j for j in e]] for f, e in G2]
# ---- notes: Carmichael's observations
for uid, ns in NO.items():
    marks = [n['mark'] for n in CU[uid].get('notes') or []]
    if uid not in layer: print('notes with no English unit:', uid); continue
    for n, x in sorted(ns.items(), key=lambda kv: int(kv[0])):
        mk = ' '.join(marks[i - 1] or '*' for i in x.get('marks', [int(n)]))
        layer[uid]['notes'].append('%s %s%s' % (mk, '… ' if x['part'] else '', x['text']))
        st['notes'] += 1
# order as in the text
layer = {u['id']: layer[u['id']] for u in T['units'] if u['id'] in layer}
for u in layer.values():
    st['units'] += 1; st['groups'] += len(u['align']); st['1-1'] += sum(1 for f, e in u['align'] if len(f) == 1 and len(e) == 1)
    st['la only'] += sum(1 for f, e in u['align'] if not e); st['en only'] += sum(1 for f, e in u['align'] if not f); st['flags'] += len(u['flags'])
    assert sorted(i for f, e in u['align'] for i in f) == list(range(len(u['fr']))), u
    assert sorted(j for f, e in u['align'] for j in e) == list(range(len(u['sents'])))
p = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
old = json.load(open(p))['units'] if os.path.exists(p) else {}
for k, u in layer.items():
    o = old.get(k)
    if k in SIL + P + ['Praef.17'] and o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr']: u['flags'] = o['flags']
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation',
     'source': "Carmichael's text and observations: Michael Silverthorne's translation, in Natural Rights on the Threshold of the Scottish "
               "Enlightenment: The Writings of Gershom Carmichael, edited by James Moore and Michael Silverthorne (Indianapolis: Liberty Fund, "
               "2002), Part I, from the text of Liberty Fund's PDF (Online Library of Liberty, title 1707, generated September 2011). "
               "Pufendorf's text: The Whole Duty of Man, According to the Law of Nature, translated by Andrew Tooke (1691), in the text of the "
               "fourth edition (London 1716) as printed in the fifth (London 1735), edited by Ian Hunter and David Saunders (Indianapolis: "
               "Liberty Fund, 2003), aligned with the Latin of 1673 in the layer of De officio 1673 and carried to Carmichael's text, which is "
               "that of 1673. The editors of 2002 arrange the observations by subject and leave out the shorter ones; each observation stands "
               "here under the § it belongs to, with Carmichael's mark. Brackets in Silverthorne's text are the translator's. Carmichael's "
               "references to his own pages and notes are given as pages of the 2002 edition. Left out: the editors' introduction, notes, "
               "chapter titles and subheadings, and their bracketed paragraphs that report Pufendorf's text; the end of Carmichael's preface "
               "(on the text of Pufendorf, the numbering of the paragraphs and the index), which they do not translate. The observation the "
               "1724 print heads \"§ II.\" in I.7 stands under § 2, as in the Latin of this edition.",
     'description': "page: the page of the Liberty Fund PDF of Carmichael (OLL title 1707), or, marked \"(Whole Duty)\", of Liberty Fund's "
                    "Whole Duty of Man. sents: English sentences. fr: spans of the Latin sentences in the unit text. align: groups [[Latin "
                    "sentence indices], [English sentence indices]]: Carmichael's text by sentence length within each unit; Pufendorf's "
                    "text as in the layer of De officio 1673, where a group with no Latin is English the 1716 text adds and a group with "
                    "no English is Latin it does not translate. notes: Carmichael's observations in Silverthorne's English, with the "
                    "Latin mark. flags: translation problems.",
     'units': layer}
with open(p, 'w', encoding='utf-8') as fo: json.dump(L, fo, ensure_ascii=False, separators=(',', ':')); fo.write('\n')
print(dict(st), dict(lost), 'chars en/la %.2f' % C)
print('Latin units without English:', [u['id'] for u in T['units'] if u['id'] not in layer and u['kind'] != 'heading'])
