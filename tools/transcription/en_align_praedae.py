# en_align_praedae.py: the English layer of Grotius's De jure praedae commentarius from Prize and Booty (Liberty Fund 2006).
# Usage: python3 tools/transcription/en_align_praedae.py work/praedae/en/pb_units.json
# pb_units.json is written by en_extract_praedae.py from the print PDF. Each chapter is aligned whole (Latin sentences of all its
# units against the English sentences of all its paragraphs, praedae_align.py); every English sentence goes to the unit of the Latin
# sentence it is aligned with; a unit boundary that falls within two sentences of an English paragraph start is moved to it. Then
# each unit is aligned again on its own. The editors' folio marks ([5′], [12′a]) are removed; their bracketed words stay.
import collections, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from praedae_align import align, tidy, la_sentences, en_sentences
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = 'grotius-de-jure-praedae-1605'
EN = json.load(open(sys.argv[1]))
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
FOL = re.compile(r'\s?\[\d+\s*(?:[′a]\s*)*\]')
def clean(t):
    t = FOL.sub('', t).replace('ı´', 'í')
    t = re.sub(r'([A-Za-z])´', lambda m: unicodedata.normalize('NFC', m.group(1) + '\u0301'), t)
    return re.sub(r'\s+', ' ', t).strip()
def en_paras(paras):
    """-> sentences, paragraph index of each sentence, page of each paragraph"""
    S, P = [], []
    for k, p in enumerate(paras):
        t = clean(p['text'])
        for x, y in en_sentences(t):
            s = t[x:y].strip()
            if s: S.append(s); P.append(k)
    return S, P, [p['page'] for p in paras]
units = collections.defaultdict(list)
for u in T['units']: units[u['div']].append(u)
FR = {u['id']: la_sentences(u['text']) for u in T['units']}
chapters = [('I II III IV V VI VII VIII IX X XI XII XIII XIV XV'.split()[c['cap'] - 1], c['paras']) for c in EN['chapters']] + [('Doc', EN['documenta']['paras'])]
C = sum(len(clean(p['text'])) for _, ps in chapters for p in ps) / sum(y - x for F in FR.values() for x, y in F)
layer, st = {}, collections.Counter()
for div, paras in chapters:
    U = units[div]; E, EP, PG = en_paras(paras)
    F, FU = [], []
    for k, u in enumerate(U):
        for x, y in FR[u['id']]: F.append(y - x); FU.append(k)
    hard = {i for i in range(1, len(FU)) if FU[i] != FU[i - 1]}
    groups = align(F, [len(s) for s in E], C, hard=hard)
    owner = [None] * len(E); cur = 0
    for f, e in groups:
        if f: cur = FU[f[0]]
        for j in e: owner[j] = cur
    start = [None] * len(U)      # first English sentence of each unit
    for j in range(len(E) - 1, -1, -1): start[owner[j]] = j
    for k in range(1, len(U)):
        b = start[k]
        if b is None or (b and EP[b] != EP[b - 1]): continue
        lo = max(start[k - 1] + 1 if start[k - 1] is not None else 1, b - 2)
        nxt = next((start[q] for q in range(k + 1, len(U)) if start[q] is not None), len(E))
        cand = [j for j in range(lo, min(nxt - 1, b + 2) + 1) if j and EP[j] != EP[j - 1]]
        if cand: start[k] = min(cand, key=lambda j: (abs(j - b), j))
    bounds = [s for s in start if s is not None] + [len(E)]
    q = 0
    for k, u in enumerate(U):
        if start[k] is None: st['units without English'] += 1; continue
        q += 1; e0, e1 = start[k], bounds[q]
        S = E[e0:e1]; Fu = FR[u['id']]
        g = tidy(align([y - x for x, y in Fu], [len(s) for s in S], C))
        layer[u['id']] = {'page': PG[EP[e0]], 'sents': S, 'notes': [], 'fr': [[x, y] for x, y in Fu], 'align': g, 'flags': []}
        st['units'] += 1; st['groups'] += len(g); st['1-1'] += sum(1 for a, b in g if len(a) == 1 and len(b) == 1)
        st['la sents'] += len(Fu); st['en sents'] += len(S)
p = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
old = json.load(open(p))['units'] if os.path.exists(p) else {}
for k, u in layer.items():
    o = old.get(k)
    if o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr']: u['flags'] = o['flags']
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation',
     'source': "Hugo Grotius, Commentary on the Law of Prize and Booty, edited and with an introduction by Martine Julia van Ittersum "
               "(Indianapolis: Liberty Fund, 2006), from the text of the print PDF (1350_LFeBk.pdf). The translation is Gwladys L. Williams's "
               "with Walter H. Zeydel (Oxford: Clarendon Press, 1950), made from the manuscript and revised by van Ittersum. The "
               "bracketed words of the translators stand in the text; their folio marks of the manuscript ([5′]), side labels, note calls and "
               "notes are removed, and so are van Ittersum's introduction, note on the text, appendices and index. Grotius's lettered "
               "citations in the notes are not given in English. Grotius's list of the documents to be appended is the unit Doc.",
     'description': 'page: page of the Liberty Fund print where the English unit starts. sents: English sentences. '
                    'fr: spans of the Latin sentences in the unit text. align: groups [[Latin sentence indices], [English sentence indices]], '
                    'by sentence length, first per chapter (to divide the English among the units), then within each unit. flags: translation problems.',
     'units': layer}
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
print(dict(st), 'chars en/la %.2f' % C)
print('Latin units without English:', [u['id'] for u in T['units'] if u['id'] not in layer])
