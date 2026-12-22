# en_align_bay.py: the English layer of Bayle's Commentaire philosophique, from the translation of London 1708 as Liberty Fund
# prints it: A Philosophical Commentary on These Words of the Gospel, Luke 14.23, "Compel Them to Come In, That My House May Be
# Full", ed. John Kilcullen and Chandran Kukathas (Indianapolis: Liberty Fund, 2005), Online Library of Liberty XML (title 163;
# work/bayle/oll/Bayle_1302.xml).
#  - Groups: the Preliminary Discourse gives Disc; each part's heading gives its chapter 0 (I.0, II.0, IV.0; III.0 with Part III's
#    introduction); each chapter of Parts I, II and the Supplement gives a chapter; in Part III "St. Austin's Words" gives unit 1
#    of the extract and the "Answer" its units 2 ...; the Supplement's title (its head and the summary under it) gives TitD and
#    its Preface PrD.
#  - Each group is aligned whole with the French of its units (praedae_align.py), the English divided among the units, a unit
#    boundary moved to an English paragraph start within six sentences, and each unit aligned again on its own (as
#    en_align_bel.py does).
#  - No English: the title pages of 1686 and 1687, Le Libraire au lecteur, the letter to the publisher and the preface of Part
#    III (the translation of 1708 lacks them) and the tables (the translation has its own contents).
#  - Left out: the editors' introduction, their note on the translation, notes, note calls and appendixes, the English
#    publisher's advertisement (no French) and the chapter titles (not in the units). Bayle's own notes are left out with the
#    editors'.
#  - page: the page of the Liberty Fund edition where the English unit starts.
import collections, html, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from praedae_align import align, tidy, sentences, en_sentences
from paths import ROOT, WORK
ED = 'bayle-commentaire-1686'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
X = open(os.path.join(WORK, 'bayle', 'oll', 'Bayle_1302.xml'), encoding='utf-8').read()
FR_ABBR = r'(?:§|L|N|l|lig|p|pag|pp|n|v|ver|c|ch|chap|Chap|art|Art|liv|Liv|Lettr|lettr|tom|Tom|ibid|Ibid|M|S|J|C|D|Mr|Mrs|Matth|Luc|Marc|Joh|Rom|Cor|Gal|Ephes|Prov|Ps|Deut|Gen|Exod|Esa|Jer|Act|Hebr|Tim|Tit|Pet|Jac)'
def fr_sentences(t): return sentences(t, FR_ABBR)
X = re.sub(r'<note type="footnote"[^>]*>.*?</note>', '', X, flags=re.S)
X = re.sub(r'<ref type="footnote"[^>]*>.*?</ref>', '', X, flags=re.S)
X = re.sub(r'<pb ed="1708ed"[^>]*>.*?</pb>', '', X, flags=re.S)
def cut(a, b): return X[X.index('id="%s"' % a):X.index(b if b.startswith('<') else 'id="%s"' % b)]
REG = [('Disc', cut('lfBayle_div_065', 'lfBayle_div_066')), ('I', cut('lfBayle_div_066', 'lfBayle_div_078')), ('II', cut('lfBayle_div_078', 'lfBayle_div_091')),
       ('III', cut('lfBayle_div_092', 'lfBayle_div_174')), ('TitD', cut('lfBayle_div_174', 'lfBayle_div_175')), ('PrD', cut('lfBayle_div_175', 'lfBayle_div_176')),
       ('IV', cut('lfBayle_div_176', '<div type="appendix"'))]
def text(t): return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<br/>', ' ', t)))).replace(' ,', ',').replace(' .', '.').strip()
secs = collections.OrderedDict(); page = None
TOK = re.compile(r'<pb ed="current" n="(\d+)"/>|<div type="(\w+)"[^>]*>|<label[^>]*>(.*?)</label>|<head[^>]*>(.*?)</head>|<p\b[^>]*>(.*?)</p>|<lg>(.*?)</lg>', re.S)
for key, R in REG:
    cur = key if key in ('Disc', 'TitD', 'PrD') else key + '.0'; nch = 0; title_next = False; aug = None
    for m in TOK.finditer(R):
        if m.group(1): page = int(m.group(1)); continue
        if m.group(2):
            if m.group(2) == 'chapter': nch += 1; cur = '%s.%d' % (key, nch); title_next = True
            continue
        if m.group(3) is not None:   # a label: "Part the First" belongs to the part's heading; "Chapter I" and "XII." are not text
            lab = text(m.group(3))
            if key == 'III' and re.fullmatch(r'[IVXL]+\.', lab): aug = lab.rstrip('.')
            elif cur.endswith('.0') and not title_next: secs.setdefault(cur, []).append({'text': lab, 'page': page})
            continue
        if m.group(4) is not None:
            h = text(m.group(4))
            if title_next: title_next = False; continue   # a chapter's title
            if key == 'III' and re.match(r"ST\. AUSTIN.S WORDS", h):   # the letter it is from, in a subhead from extract XXXIII on
                nch += 1; cur = 'III.%d.x' % nch; sub = re.search(r'<subhead[^>]*>(.*?)</subhead>', m.group(4), re.S)
                if sub: secs.setdefault(cur, []).append({'text': text(sub.group(1)), 'page': page})
                continue
            if key == 'III' and h == 'ANSWER': cur = 'III.%d' % nch; continue
            if key in ('PrD',) and h.startswith('THE PREFACE'): continue
            secs.setdefault(cur, []).append({'text': h, 'page': page}); continue   # a part's heading or a heading within the text
        raw = m.group(5) if m.group(5) is not None else re.sub(r'</l>', ' ', m.group(6))
        t = text(raw)
        if t: secs.setdefault(cur, []).append({'text': t, 'page': page})
        inner = re.findall(r'<pb ed="current" n="(\d+)"/>', raw)
        if inner: page = int(inner[-1])
STOP = {'this', 'that', 'thes', 'ther', 'then', 'when', 'what', 'with', 'from', 'such', 'they', 'thus', 'henc', 'more', 'most', 'none', 'neit',
        'neve', 'sinc', 'some', 'firs', 'seco', 'thir', 'acco', 'here', 'whil', 'alth', 'thou', 'whic', 'whos', 'wher', 'afte', 'befo', 'into', 'upon',
        'besi', 'mais', 'donc', 'dans', 'pour', 'comm', 'cett', 'ceux', 'elle', 'nous', 'vous', 'leur', 'tout', 'quan', 'puis', 'ains', 'enfi', 'voil',
        'voic', 'quel', 'quoi', 'sans', 'avec', 'apre', 'cela', 'ceci', 'celu', 'enco', 'auss', 'parc', 'jama', 'rien', 'part', 'chap', 'answ',
        'resp', 'repo', 'have', 'there', 'whom', 'thei', 'will', 'shou', 'woul', 'coul', 'must', 'very', 'even', 'only', 'whet', 'neith', 'chri', 'jesu'}
def anchors(t):
    """Proper names (a capital and three letters more) and numbers of two figures or more: the first four letters, unaccented, lower case."""
    t = unicodedata.normalize('NFD', t.replace('ſ', 's')); t = ''.join(c for c in t if not unicodedata.combining(c))
    out = {w[:4].lower() for w in re.findall(r'(?<![\w’\'])[A-Z][a-z]{3,}', t)}
    out |= set(re.findall(r'\b\d{2,}\b', t))
    return out - STOP
def grp(u):
    d = u['div']
    if d in ('I', 'II', 'III', 'IV'):
        return 'III.%s.x' % u['chap'] if d == 'III' and u['chap'] != '0' and u['n'] == '1' else '%s.%s' % (d, u['chap'])
    return d
units = collections.defaultdict(list)
for u in T['units']: units[grp(u)].append(u)
missing = [k for k in secs if k not in units]
assert not missing, missing
FR = {u['id']: fr_sentences(u['text']) for u in T['units']}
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
        # a French unit begins a paragraph: so does its English, as a rule
        cand = [j for j in range(lo, min(nxt - 1, b0 + 6) + 1) if EP[j] != EP[j - 1]]
        if not cand: cand = list(range(max(lo, b0 - 3), min(nxt - 1, b0 + 3) + 1))
        a1, a0 = anchors(' '.join(LS[k][:2])), anchors(' '.join(LS[k - 1][-2:]))
        def score(j):   # names and numbers shared across the boundary; a paragraph start; nearness
            e1, e0 = anchors(' '.join(E[j:j + 2])), anchors(' '.join(E[max(0, j - 2):j]))
            return len(a1 & e1) - len(a1 & e0) + len(a0 & e0) - len(a0 & e1) + 0.5 * (EP[j] != EP[j - 1]) - 0.2 * abs(j - b0)
        if cand: start[k] = max(cand, key=lambda j: (score(j), -abs(j - b0)))
    bounds = [s for s in start if s is not None] + [len(E)]
    q = 0
    for k, u in enumerate(U):
        if start[k] is None: st['units without English'] += 1; continue
        q += 1; e0, e1 = start[k], bounds[q]
        S = E[e0:e1]; Fu = FR[u['id']]
        g = tidy(align([y - x for x, y in Fu], [len(s) for s in S], C, FA=[anchors(u['text'][x:y]) for x, y in Fu], EA=[anchors(x) for x in S]))
        st['English starts a paragraph'] += EP[e0] != EP[e0 - 1] if e0 else 1
        layer[u['id']] = {'page': PG[EP[e0]], 'sents': S, 'notes': [], 'fr': [[x, y] for x, y in Fu], 'align': g, 'flags': []}
        st['units'] += 1; st['groups'] += len(g); st['1-1'] += sum(1 for a1, b1 in g if len(a1) == 1 and len(b1) == 1)
        st['fr sents'] += len(Fu); st['en sents'] += len(S)
p = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
old = json.load(open(p))['units'] if os.path.exists(p) else {}
for k, u in layer.items():
    o = old.get(k)
    if o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr']: u['flags'] = o['flags']
SRC = ('Pierre Bayle, A Philosophical Commentary on These Words of the Gospel, Luke 14.23, "Compel Them to Come In, That My House May Be '
       'Full", edited, with an introduction, by John Kilcullen and Chandran Kukathas (Indianapolis: Liberty Fund, 2005), from the Online '
       'Library of Liberty XML (title 163); page: the page of that edition. Liberty Fund prints the anonymous English translation of London '
       '1708, amended by the editors in some places (listed in their appendix). The editors\' introduction, notes and appendixes, the notes of the '
       'translation and the English publisher\'s advertisement are left out. The translation of 1708 lacks Le Libraire au lecteur and the letter '
       'and preface of Part III; the title pages and tables have no English here.')
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation', 'source': SRC,
     'description': 'page: page of the Liberty Fund edition where the English unit starts. sents: English sentences. '
                    'fr: spans of the French sentences in the unit text. align: groups [[French sentence indices], [English sentence indices]], '
                    'by sentence length, first per chapter (to divide the English among the units), then within each unit. flags: translation problems.',
     'units': layer}
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
E = json.load(open(os.path.join(ROOT, 'editions', ED, 'edition.json')))
NOTE = ('A Philosophical Commentary on These Words of the Gospel, Luke 14.23, ed. John Kilcullen and Chandran Kukathas (Indianapolis: '
        'Liberty Fund, 2005), from the Online Library of Liberty, p. {page}: the English translation of London 1708, amended by the editors. '
        'Their introduction and notes are left out. Sentence alignment by machine.')
E['layers'] = [{'id': 'english', 'file': 'layers/english.json', 'kind': 'translation', 'label': 'English', 'panelNote': NOTE, 'toggle': False}] + \
              [l for l in E['layers'] if l['id'] != 'english']
with open(os.path.join(ROOT, 'editions', ED, 'edition.json'), 'w') as f: json.dump(E, f, ensure_ascii=False, indent=1); f.write('\n')
print(dict(st), 'chars en/fr %.2f' % C, 'groups', len(secs))
print('French units without English:', [u['id'] for u in T['units'] if u['id'] not in layer and not u['div'].startswith(('Tab', 'Tit'))])
