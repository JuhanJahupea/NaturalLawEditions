# en_align_bel.py <VOL>: the English layer of Bellarmine's De laicis (LAI20) or his Tractatus de potestate summi pontificis
# (POT10), from Stefania Tutino's translation, On Temporal and Spiritual Authority (Liberty Fund, 2012), Online Library of Liberty
# XML (title 2788; work/bellarmine/oll/Bellarmine_1607.xml).
#  - Divisions: "On Laymen or Secular People", chapters 1-22, give De laicis I-XXII; "On the Temporal Power of the Pope" gives
#    the Preface (Praef), the six sections of opinions (S1-S6), chapters 1-42 (I-XLII) and the Epilogue (Epil). The Primary Duty
#    of the Supreme Pontiff has no Latin here.
#  - Each division is aligned whole with the Latin of its units (praedae_align.py), the English divided among the units, a unit
#    boundary moved to an English paragraph start within two sentences, and each unit aligned again on its own (as
#    en_align_mare.py does).
#  - Left out: Tutino's introduction, notes, note calls, biographical notes and indexes. Her square brackets (corrected
#    quotations, Latin words) are kept.
#  - Tutino translates the Vivès edition (Opera omnia, 1870-1874), which prints the passages Bellarmine added by hand to his copy
#    of the Venice edition of 1599; she sets them in italics with a note. De laicis of 1620 lacks them: each is flagged
#    ("addition") at its first words.
#  - page: the page of the Liberty Fund edition where the English unit starts.
#  - START: four unit boundaries the alignment set wrong, fixed by hand (2026-12-30, OPEN_PROBLEMS 23.6): the English sentence
#    each of these units begins with, read against the Latin. Where the alignment of such a unit then gives one short Latin
#    sentence many English ones, the unit is one group.
#  - The sentence on the second reading of the flags (flags_second.py) at the end of the layer's description is kept.
import collections, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from praedae_align import align, tidy, la_sentences, en_sentences
from paths import ROOT, WORK
VOL = sys.argv[1]
ED = {'LAI20': 'bellarmine-de-laicis-1620', 'POT10': 'bellarmine-de-potestate-1610'}[VOL]
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
X = open(os.path.join(WORK, 'bellarmine', 'oll', 'Bellarmine_1607.xml'), encoding='utf-8').read()
o = X.index('ON TEMPORAL AND SPIRITUAL AUTHORITY</head>')   # the text, after the introduction
a = X.index('<hi rend="ital">On Laymen or Secular People</hi>', o); b = X.index('<hi rend="ital">On the Temporal Power of the Pope. Against William Barclay</hi>', o)
c = X.index('<hi rend="ital">On the Primary Duty of the Supreme Pontiff</hi>', b)
X = X[a:b] if VOL == 'LAI20' else X[b:c]
ADD = {   # note id: (the first words of the passage in italics, its last words, the note's place in Bellarmine's copy of 1599)
    'lf1607_footnote_nt063': ('Therefore even if Christ properly said about Himself', 'De clericis, chapter 25', 'APUG 1364, col. 460'),
    'lf1607_footnote_nt130': ('These passages demonstrate sufficiently what we want', 'scorn the majesty of God', 'APUG 1364, cols. 473–74'),
    'lf1607_footnote_nt230': ('In addition, we have nothing of Pelagius under his name', 'taste of the Pelagian heresy', 'APUG 1364, col. 496'),
    'lf1607_footnote_nt274': ('which St. Jerome approves more in our version', 'as did St. Athanasius, according to him', 'APUG 1364, col. 504')}
START = {   # (volume, unit): the first words of its first English sentence
    ('POT10', 'III.13'): 'I reply that Christ did not come to destroy the law',
    ('LAI20', 'XIX.3'): 'Cassander says that it is sufficient',
    ('LAI20', 'XXII.14'): 'Therefore this is a general parable',
    ('LAI20', 'XXII.21'): 'But it is not against the mildness of the Church'}
seen = []
def note(m):
    if m.group(1) in ADD: seen.append(m.group(1)); return '\x02%s\x02' % m.group(1)
    return ''
X = re.sub(r'<note type="footnote" id="([^"]+)">.*?</note>', note, X, flags=re.S)
X = re.sub(r'<ref type="footnote"[^>]*>.*?</ref>', '', X, flags=re.S)
def text(t): return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', t))).strip()
ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX', 'XXI', 'XXII', 'XXIII',
       'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII', 'XXIX', 'XXX', 'XXXI', 'XXXII', 'XXXIII', 'XXXIV', 'XXXV', 'XXXVI', 'XXXVII', 'XXXVIII', 'XXXIX', 'XL', 'XLI', 'XLII']
secs = collections.OrderedDict(); cur = None; page = None; nsec = 0; nch = 0; adds = {}; who = ''
# paragraphs: <p>; the items of the list of testimonies (chapter 42); the lines of verse, run on; a speaker of the dialogue (chapter 31)
# goes before his paragraph
for m in re.finditer(r'<pb ed="current" n="(\d+)"/>|<div type="(chapter|section|preface)"[^>]*>|<p\b[^>]*>(.*?)</p>|<item>(.*?)</item>|<lg>(.*?)</lg>'
                     r'|<speaker>(.*?)</speaker>', X, re.S):
    if m.group(1): page = int(m.group(1)); continue
    if m.group(6): who = text(m.group(6)) + ' '; continue
    if m.group(2):
        if m.group(2) == 'chapter': cur = ROM[nch]; nch += 1
        elif m.group(2) == 'preface': cur = 'Praef'
        elif VOL == 'LAI20': continue   # the section that opens the next work
        else:
            h = text(X[m.end():m.end() + 300].split('</head>')[0])
            if not h: cur = None; continue   # the section that opens the next work
            if h == 'Epilogue': cur = 'Epil'
            else: nsec += 1; cur = 'S%d' % nsec
        secs[cur] = []; continue
    if cur is None: continue
    raw = m.group(3) or m.group(4) or re.sub(r'<l>\s*[. ]+</l>', '', m.group(5) or '').replace('</l>', ' ')
    if who: raw = who + raw; who = ''
    for nid in re.findall(r'\x02([^\x02]+)\x02', raw): adds[nid] = cur
    t = text(raw.replace('\x02', ' \x02').replace('\x02', '')) if '\x02' not in raw else text(re.sub(r'\x02[^\x02]+\x02', '', raw))
    if t: secs[cur].append({'text': t, 'page': page})
    inner = re.findall(r'<pb ed="current" n="(\d+)"/>', raw)   # a page that begins inside the paragraph
    if inner: page = int(inner[-1])
import unicodedata
STOP = {'sed ', 'quod', 'quae', 'quia', 'nam ', 'neque', 'atqu', 'item', 'ergo', 'ideo', 'quin', 'quid', 'cum ', 'hoc ', 'haec', 'this', 'that',
        'thes', 'ther', 'then', 'when', 'what', 'with', 'from', 'such', 'they', 'thus', 'henc', 'more', 'most', 'none', 'neit', 'neve', 'sinc',
        'some', 'quis', 'quam', 'quan', 'unde', 'nunc', 'tame', 'etia', 'enim', 'nisi', 'cert', 'deni', 'prim', 'firs', 'seco', 'thir', 'acco',
        'here', 'whil', 'alth', 'thou', 'whic', 'whos', 'wher', 'afte', 'befo', 'into', 'upon', 'resp', 'deus', 'chri', 'deni', 'fina', 'quar',
        'quin', 'sext', 'fift', 'four', 'sixt', 'ulti', 'tert', 'besi', 'prae', 'prat', 'post', 'ante', 'iste', 'ipse', 'dico', 'deni'}
def anchors(t):
    """Proper names (a capital and three letters more) and numbers of two figures or more: the first four letters, unaccented, lower
    case; a paragraph number at the start of a sentence as '#n'."""
    t = unicodedata.normalize('NFD', t.replace('ſ', 's')); t = ''.join(c for c in t if not unicodedata.combining(c))
    out = {w[:4].lower().replace('j', 'i').replace('v', 'u') for w in re.findall(r'(?<![\w’\'])[A-Z][a-z]{3,}', t)}
    out |= set(re.findall(r'\b\d{2,}\b', t))
    m = re.match(r'\s*(\d{1,2})\.?\s+[A-Z“]', t)
    if m: out.add('#' + m.group(1))
    if re.match(r'\s*(?:\d+\.?\s+)?(?:Respondeo|Resp\.|I (?:reply|respond|answer))', t): out.add('#resp')   # the start of an answer
    return out - STOP
units = collections.defaultdict(list)
for u in T['units']: units[u['div']].append(u)
missing = [k for k in secs if k not in units]
assert not missing, missing
FR = {u['id']: la_sentences(u['text']) for u in T['units']}
def en_paras(paras):
    S, P = [], []
    for k, p in enumerate(paras):
        for x, y in en_sentences(p['text']):
            s = p['text'][x:y].strip()
            if s: S.append(s); P.append(k)
    return S, P, [p['page'] for p in paras]
C = sum(len(p['text']) for ps in secs.values() for p in ps) / sum(y - x for d in secs for u in units[d] for x, y in FR[u['id']])
layer, st = {}, collections.Counter()
for d, paras in secs.items():
    U = units[d]; E, EP, PG = en_paras(paras)
    F, FU, FA = [], [], []
    for k, u in enumerate(U):
        for x, y in FR[u['id']]: F.append(y - x); FU.append(k); FA.append(anchors(u['text'][x:y]))
    EA = [anchors(s) for s in E]
    hard = {i for i in range(1, len(FU)) if FU[i] != FU[i - 1]}
    groups = align(F, [len(s) for s in E], C, hard=hard, FA=FA, EA=EA, W=0.7)
    owner = [None] * len(E); k0 = 0
    for f, e in groups:
        if f: k0 = FU[f[0]]
        for j in e: owner[j] = k0
    start = [None] * len(U)
    for j in range(len(E) - 1, -1, -1): start[owner[j]] = j
    LS = [[u['text'][x:y] for x, y in FR[u['id']]] for u in U]
    for k in range(1, len(U)):
        b0 = start[k]
        if b0 is None or not LS[k] or not LS[k - 1]: continue
        lo = max(start[k - 1] + 1 if start[k - 1] is not None else 1, b0 - 6)
        nxt = next((start[q] for q in range(k + 1, len(U)) if start[q] is not None), len(E))
        h1 = {a for a in anchors(LS[k][0]) if a[0] == '#'}
        # a Latin unit begins a paragraph: so does its English, or a sentence that opens the same way (a number, "I reply")
        cand = [j for j in range(lo, min(nxt - 1, b0 + 6) + 1) if EP[j] != EP[j - 1] or h1 & anchors(E[j])]
        if not cand: cand = list(range(max(lo, b0 - 3), min(nxt - 1, b0 + 3) + 1))
        a1, a0 = anchors(' '.join(LS[k][:2])), anchors(' '.join(LS[k - 1][-2:]))
        def score(j):   # names and numbers shared across the boundary; a paragraph start; nearness
            e1, e0 = anchors(' '.join(E[j:j + 2])), anchors(' '.join(E[max(0, j - 2):j]))
            return len(a1 & e1) - len(a1 & e0) + len(a0 & e0) - len(a0 & e1) + 0.5 * (EP[j] != EP[j - 1]) - 0.2 * abs(j - b0)
        if cand: start[k] = max(cand, key=lambda j: (score(j), -abs(j - b0)))
    for k, u in enumerate(U):
        w = START.get((VOL, u['id']))
        if not w: continue
        js = [j for j, s in enumerate(E) if s.startswith(w)]
        assert len(js) == 1, (u['id'], w, js)
        prev = max([start[q] for q in range(k) if start[q] is not None] + [-1]); nxt = min([start[q] for q in range(k + 1, len(U)) if start[q] is not None] + [len(E)])
        assert prev < js[0] < nxt, (u['id'], prev, js[0], nxt)
        start[k] = js[0]; st['boundaries set by hand'] += 1
    bounds = [s for s in start if s is not None] + [len(E)]
    q = 0
    for k, u in enumerate(U):
        if start[k] is None: st['units without English'] += 1; continue
        q += 1; e0, e1 = start[k], bounds[q]
        S = E[e0:e1]; Fu = FR[u['id']]
        g = tidy(align([y - x for x, y in Fu], [len(s) for s in S], C, FA=[anchors(u['text'][x:y]) for x, y in Fu], EA=[anchors(x) for x in S]))
        if (VOL, u['id']) in START and any(len(b1) > 2 and sum(Fu[i][1] - Fu[i][0] for i in a1) < 20 for a1, b1 in g):
            g = [[list(range(len(Fu))), list(range(len(S)))]]   # a word ("Respondeo.") given many English sentences: one group
        st['English starts a paragraph'] += EP[e0] != EP[e0 - 1] if e0 else 1
        layer[u['id']] = {'page': PG[EP[e0]], 'sents': S, 'notes': [], 'fr': [[x, y] for x, y in Fu], 'align': g, 'flags': []}
        st['units'] += 1; st['groups'] += len(g); st['1-1'] += sum(1 for a1, b1 in g if len(a1) == 1 and len(b1) == 1)
        st['la sents'] += len(Fu); st['en sents'] += len(S)
# the passages of the Venice copy that the Latin of 1620 lacks
for nid, d in adds.items():
    first, last, where = ADD[nid]; hit = None
    for u in units[d]:
        L = layer.get(u['id'])
        if not L: continue
        for gi, (f, e) in enumerate(L['align']):
            if first in ' '.join(L['sents'][j] for j in e): hit = (u['id'], gi); break
        if hit: break
    if not hit: st['additions not found'] += 1; print('addition not found:', nid, first); continue
    layer[hit[0]]['flags'].append({'k': hit[1], 'fr': '—', 'en': first, 'type': 'addition', 'sev': 1,
        'note': "Not in the Latin of 1620. The English follows the Vivès edition (1870–1874), which prints the passage Bellarmine added by hand "
                "to his copy of the Venice edition of 1599 (%s); the Liberty Fund edition sets it in italics, from \u201c%s\u201d to \u201c%s\u201d." % (where, first, last)})
    st['additions flagged'] += 1
p = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
OLD = json.load(open(p)) if os.path.exists(p) else {}
old = OLD.get('units', {})
for k, u in layer.items():
    o = old.get(k)
    if o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr']:
        u['flags'] = [f for f in u['flags'] if f['type'] == 'addition'] + [f for f in o['flags'] if f['type'] != 'addition']
SRC = ("Robert Bellarmine, On Temporal and Spiritual Authority: On Laymen or Secular People; On the Temporal Power of the Pope, against William "
       "Barclay; On the Primary Duty of the Supreme Pontiff, edited, translated, and with an introduction by Stefania Tutino (Indianapolis: Liberty "
       "Fund, 2012), from the Online Library of Liberty XML (title 2788); page: the page of that edition. Tutino translates the Vivès edition of the "
       "Opera omnia (Paris 1870–1874). Her introduction, notes and note calls are left out; her square brackets are kept.")
if VOL == 'LAI20': SRC += " The passages Bellarmine added by hand to his copy of the Venice edition of 1599, which the Latin of 1620 lacks, are flagged."
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation', 'source': SRC,
     'description': 'page: page of the Liberty Fund edition where the English unit starts. sents: English sentences. '
                    'fr: spans of the Latin sentences in the unit text. align: groups [[Latin sentence indices], [English sentence indices]], '
                    'by sentence length, first per chapter (to divide the English among the units), then within each unit. flags: translation problems.',
     'units': layer}
i = OLD.get('description', '').find(' Second reading of the flags (')
if i >= 0: L['description'] += OLD['description'][i:]
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
E = json.load(open(os.path.join(ROOT, 'editions', ED, 'edition.json')))
NOTE = ("Robert Bellarmine, On Temporal and Spiritual Authority, edited and translated by Stefania Tutino (Indianapolis: Liberty Fund, 2012), "
        "from the Online Library of Liberty, p. {page}. Tutino translates the Vivès edition (Paris 1870–1874). Her introduction and notes are left out. "
        "Sentence alignment by machine.")
if VOL == 'LAI20': NOTE += " Four passages Bellarmine added by hand to his copy of 1599, which the Latin of 1620 lacks, are flagged."
E['layers'] = [{'id': 'english', 'file': 'layers/english.json', 'kind': 'translation', 'label': 'English', 'panelNote': NOTE, 'toggle': False}] + \
              [l for l in E['layers'] if l['id'] != 'english']
with open(os.path.join(ROOT, 'editions', ED, 'edition.json'), 'w') as f: json.dump(E, f, ensure_ascii=False, indent=1)
print(dict(st), 'chars en/la %.2f' % C, 'divisions', len(secs))
print('Latin units without English:', [u['id'] for u in T['units'] if u['id'] not in layer])
