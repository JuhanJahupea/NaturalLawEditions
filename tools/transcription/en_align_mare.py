# en_align_mare.py: the English layer of Grotius's Mare liberum (1609) from Richard Hakluyt's translation, The Free Sea, ed. David
# Armitage (Liberty Fund, 2004), Online Library of Liberty PDF.
# Usage: python3 tools/transcription/en_align_mare.py work/praedae/en/fs_units.json
# fs_units.json is written by en_extract_freesea.py. Each section (the dedication, chapters I-XIII, the appendix) is aligned whole
# with the Latin of its units (praedae_align.py), the English divided among the units, a unit boundary moved to an English paragraph
# start within two sentences, and each unit aligned again on its own, as en_align_praedae.py does for De jure praedae.
# Greek: the PDF lacks the letters with breathings and some accents and prints "?" or a Latin letter for them (τ?ν, ?μπορικ?ν,
# τη?ς, πρôτον). Each Greek passage of the English is matched, word by word, with the passages of the Latin of the same section;
# where the best window of Latin words is close enough (mean similarity of the letters 0.6, one word 0.75) the English takes it. Hakluyt translates the text of 1609 before its errata.
import collections, difflib, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from praedae_align import align, tidy, la_sentences, en_sentences
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = 'grotius-mare-liberum-1609'
EN = json.load(open(sys.argv[1]))
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
G = '\u0370-\u03ff\u1f00-\u1fff'
FALL = str.maketrans({'ô': 'ω', 'î': 'ι', 'û': 'υ', 'â': 'α', 'ê': 'η', '˛': ''})   # the PDF's stand-ins for ῶ ῖ ῦ ᾶ ῆ and the iota subscript
RUN = re.compile(r'[%s?](?:[%s?\u0300-\u036fôîûâê˛]|[\s,.;:·’\']+(?=[%s?]))*' % (G, G, G))
LRUN = re.compile(r'[%s](?:[%s\u0300-\u036f]|[\s,.;:·’\']+(?=[%s]))*' % (G, G, G))
def base(w): return ''.join(c for c in unicodedata.normalize('NFD', w.translate(FALL)) if not unicodedata.combining(c)).lower().replace('ς', 'σ')
def words(run, rx=r'[%s?\u0300-\u036fôîûâê˛]+' % G): return [(m.start(), m.end(), m.group(0)) for m in re.finditer(rx, run)]
def sim(e, l):
    e, l = base(e), base(l)
    if '?' in e:
        if re.fullmatch(''.join('.?' if c == '?' else re.escape(c) for c in e), l): return 1.0
        e = e.replace('?', '')
    return difflib.SequenceMatcher(None, e, l).ratio()
units = collections.defaultdict(list)
for u in T['units']: units[u['div']].append(u)
stat = collections.Counter()
def regreek(text, latin_runs):
    """each Greek passage of the English takes the form of the best matching passage of the same section's Latin"""
    def fix(m):
        run = m.group(0)
        if not re.search('[%s]' % G, run): return run
        ew = words(run); best = None
        for lr in latin_runs:
            lw = words(lr, r'[%s\u0300-\u036f]+' % G)
            for off in range(0, len(lw) - len(ew) + 1):
                seg = lw[off:off + len(ew)]
                sc = sum(sim(a[2], b[2]) for a, b in zip(ew, seg)) / len(ew)
                if best is None or sc > best[0]: best = (sc, lr[seg[0][0]:seg[-1][1]])
        need = 0.75 if len(ew) == 1 else 0.6
        if best is None or best[0] < need:   # the passages differ in length: word by word, in order, in the Latin passage that fits best
            bad = [w for w in ew if '?' in w[2] or w[2] != w[2].translate(FALL)]
            if not bad: return run
            lw = [w for r in latin_runs for w in words(r, r'[%s\u0300-\u036f]+' % G)]
            def follow(k0):   # English words matched in order to the Latin words from k0 on, at most three words apart
                m, k = [], k0
                for a in ew:
                    j = next((q for q in range(k, min(len(lw), k + 4)) if sim(a[2], lw[q][2]) >= (1.0 if '?' in a[2] else 0.75)), None)
                    m.append(j)
                    if j is not None: k = j + 1
                return m
            starts = [q for q in range(len(lw)) if sim(ew[0][2], lw[q][2]) >= 0.75] or [0]
            M = max((follow(q) for q in starts), key=lambda m: sum(j is not None for j in m))
            out, at = [], 0
            for a, j in zip(ew, M):
                out.append(run[at:a[0]]); at = a[1]
                out.append(a[2] if j is None else unicodedata.normalize('NFC', lw[j][2]))
            out.append(run[at:]); new = ''.join(out)
            if any('?' in w[2] for w in words(new)): stat['greek passages not wholly restored'] += 1
            else: stat['greek passages from the Latin, word by word'] += 1
            return new
        new = unicodedata.normalize('NFC', best[1])
        if new != unicodedata.normalize('NFC', run): stat['greek passages from the Latin'] += 1
        return new
    return RUN.sub(fix, text)
def en_paras(paras, latin_runs):
    S, P = [], []
    for k, p in enumerate(paras):
        t = regreek(re.sub(r'\s+', ' ', p['text']).strip(), latin_runs)
        for x, y in en_sentences(t):
            s = t[x:y].strip()
            if s: S.append(s); P.append(k)
    return S, P, [p['page'] for p in paras]
FR = {u['id']: la_sentences(u['text']) for u in T['units']}
secs = [(s['key'], s['paras']) for s in EN['sections']]
C = sum(len(p['text']) for _, ps in secs for p in ps) / sum(y - x for k, F in FR.items() if k.split('.')[0] not in ('Tit', 'Cap') for x, y in F)
layer, st = {}, collections.Counter()
for div, paras in secs:
    U = units[div]
    if not U: print('no Latin for', div); continue
    latin_runs = [m.group(0) for u in U for m in LRUN.finditer(unicodedata.normalize('NFC', u['text']))]
    E, EP, PG = en_paras(paras, latin_runs)
    F, FU = [], []
    for k, u in enumerate(U):
        for x, y in FR[u['id']]: F.append(y - x); FU.append(k)
    hard = {i for i in range(1, len(FU)) if FU[i] != FU[i - 1]}
    groups = align(F, [len(s) for s in E], C, hard=hard)
    owner = [None] * len(E); cur = 0
    for f, e in groups:
        if f: cur = FU[f[0]]
        for j in e: owner[j] = cur
    start = [None] * len(U)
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
     'source': "Hugo Grotius, The Free Sea, translated by Richard Hakluyt, with William Welwod's Critique and Grotius's Reply, edited and with "
               "an introduction by David Armitage (Indianapolis: Liberty Fund, 2004), from the Online Library of Liberty PDF (PLL v6.0, 2011); "
               "page: the page number of that PDF. Hakluyt's fair copy is Inner Temple Library, MS Petyt 529; Armitage modernizes spelling and "
               "punctuation and supplies Grotius's side notes from the print of 1609 as notes. His notes, his note calls, the introduction, "
               "the note on the texts and the texts of Welwod and Grotius's reply are left out. Hakluyt does not translate the title page "
               "or the list of chapters; he adds \"Soli Deo Laus et Gloria\" after Finis (left out). Greek passages are taken from the Latin of 1609 "
               "where they match, since the PDF lacks many Greek letters.",
     'description': 'page: page of the OLL PDF where the English unit starts. sents: English sentences. '
                    'fr: spans of the Latin sentences in the unit text. align: groups [[Latin sentence indices], [English sentence indices]], '
                    'by sentence length, first per section (to divide the English among the units), then within each unit. flags: translation problems.',
     'units': layer}
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
print(dict(st), dict(stat), 'chars en/la %.2f' % C)
print('Latin units without English:', [u['id'] for u in T['units'] if u['id'] not in layer])
