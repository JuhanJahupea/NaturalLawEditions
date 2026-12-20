# en_align_hutlat.py <VOL>: the English layer of Hutcheson's Latin textbooks from the translation by Michael Silverthorne in
# Francis Hutcheson, Logic, Metaphysics, and the Natural Sociability of Mankind, ed. James Moore and Michael Silverthorne
# (Indianapolis: Liberty Fund, 2006), Online Library of Liberty title 1723 (work/logic/oll/Hutcheson_1351.xml).
# Usage: python3 tools/transcription/en_align_hutlat.py LOG78|MET44|SOC56
#  - The editors' notes, the note marks and Moore's introduction are left out; the translator's square brackets (in the Synopsis,
#    the additions of 1744 to the edition of 1742) stay. Headings are left out: in the Synopsis, the English section heads are
#    the side notes of the Latin, which stand as the units' margin text.
#  - Sections: LOG78: the title page with Tit, the dissertation with D.0 ... D.8, the Prolegomena with Prol, each chapter with
#    its unit (the translation's chapters 3 and 4 with I.3: the print has no chapter IV), the appendix chapters with App.1-3.
#    MET44: the title page with Tit, the arguments of the chapters with Arg, the opening of Part III with III.0.k, each chapter
#    with its paragraph groups. SOC56: the oration with O.1 ... O.n. Where a section of the English holds several Latin units,
#    it is aligned whole with them and divided where the alignment puts the unit boundaries.
#  - The English has no page marks of the Latin. page: the page of the 2006 edition where the English unit starts.
import collections, json, os, re, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from praedae_align import align, tidy, la_sentences, en_sentences
from paths import ROOT, WORK
VOL = sys.argv[1]
ED = {'LOG78': 'hutcheson-logicae-compendium-1778', 'MET44': 'hutcheson-synopsis-metaphysicae-1744',
      'SOC56': 'hutcheson-de-socialitate-1756'}[VOL]
XML = os.path.join(WORK, 'logic', 'oll', 'Hutcheson_1351.xml')
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
st = collections.Counter()
X = open(XML, encoding='utf-8').read()
X = re.sub(r'<note\b[^>]*>.*?</note>', '', X, flags=re.S)
X = re.sub(r'<ref type="footnote"[^>]*>.*?</ref>', '', X, flags=re.S)
# a side note set inside a paragraph: "[<hi>Communicable and incommunicable attributes</hi> ]" -> a paragraph break
INLINE = len(re.findall(r'&#x005B;<hi rend="ital">[^<]*</hi>\s*&#x005D;', X))
X = re.sub(r'\s*&#x005B;<hi rend="ital">[^<]*</hi>\s*&#x005D;\s*', '\x02', X)
# ---------- the divisions of the XML ----------
nodes = []; stack = []
for m in re.finditer(r'<div\b([^>]*)>|</div>', X):
    if m.group(0).startswith('</'):
        n = stack.pop(); n['end'] = m.end()
    else:
        ty = re.search(r'type="([^"]+)"', m.group(1)); n = {'type': ty.group(1) if ty else '', 'start': m.start(), 'depth': len(stack)}
        after = X[m.end():m.end() + 800]
        lab = re.match(r'\s*<label[^>]*>(.*?)</label>', after, re.S)
        hd = re.match(r'\s*(?:<label[^>]*>.*?</label>\s*)?<head[^>]*>(.*?)</head>', after, re.S)
        n['label'] = re.sub(r'<[^>]+>|\d+\s*$', '', lab.group(1)).strip() if lab else ''
        n['head'] = html.unescape(re.sub(r'<[^>]+>', '', hd.group(1))).strip() if hd else ''
        nodes.append(n); stack.append(n)
def inside(n, ty=None):
    return [c for c in nodes if c['start'] > n['start'] and c['end'] <= n['end'] and c['depth'] == n['depth'] + 1 and (ty is None or c['type'] == ty)]
def find(ty, head, after=0):
    return next(n for n in nodes if n['type'] == ty and n['head'].startswith(head) and n['start'] >= after)
def text(t):
    t = re.sub(r'<lb/>', ' ', t)
    t = re.sub(r'<[^>]+>', '', t)
    return html.unescape(re.sub(r'\s+', ' ', t)).strip()
def paras(a, b, centred=False):
    """the paragraphs (p, item, l) of X[a:b] as {'text', 'page'}; heads left out, centred lines only if asked"""
    seg = X[a:b]; out = []
    page = [(re.findall(r'<pb\b[^>]*\bn="([^"]+)"', X[:a]) or [None])[-1]]
    seg = re.sub(r'<head\b[^>]*>.*?</head>|<label\b[^>]*>.*?</label>', ' ', seg, flags=re.S)
    for m in re.finditer(r'<pb [^>]*/>|<(p|item|l)\b([^>]*)>(.*?)</\1>', seg, re.S):
        if m.group(0).startswith('<pb'):
            n = re.search(r'\bn="([^"]+)"', m.group(0))
            if n: page[0] = n.group(1)
            continue
        if not centred and 'indent="center"' in (m.group(2) or ''): st['centred lines left out'] += 1; continue
        pg = page[0]
        last = re.findall(r'<pb\b[^>]*\bn="([^"]+)"', m.group(3))
        if last: page[0] = last[-1]
        for t in m.group(3).split('\x02'):
            t = text(t)
            if t: out.append({'text': t, 'page': pg})
    return out
def toc_paras(a, b):
    """the arguments of the chapters: each item a paragraph, the 2006 edition's page references left out"""
    seg = re.sub(r'<ref type="tocpage">.*?</ref>|<head\b[^>]*>.*?</head>', '', X[a:b], flags=re.S)
    page = (re.findall(r'<pb\b[^>]*\bn="([^"]+)"', X[:a]) or [None])[-1]
    seg = re.sub(r'<item\b[^>]*>|<p\b[^>]*>', '\n', seg)
    return [{'text': t, 'page': page} for t in (text(x) for x in seg.split('\n')) if t]
SECTIONS = []
units = [u['id'] for u in T['units']]
if VOL == 'LOG78':
    L = [n for n in nodes if n['type'] == 'part' and n['head'].startswith('A Compend of Logic')][-1]
    secs = inside(L)
    diss = next(n for n in secs if n['head'].startswith('Dissertation'))
    SECTIONS.append(('Tit', ['Tit'], paras(L['start'], diss['start'], centred=True)))
    SECTIONS.append(('D', ['D.%d' % k for k in range(9)], paras(diss['start'], diss['end'])))
    prol = next(n for n in secs if n['head'].startswith('Prolegomena'))
    SECTIONS.append(('Prol', ['Prol'], paras(prol['start'], prol['end'])))
    for P, key in zip([n for n in secs if n['type'] == 'part'], ['I', 'II', 'III']):
        ch = inside(P, 'chapter')
        for k, c in enumerate(ch, 1):
            if key == 'I' and k == 4: continue
            if key == 'I' and k == 3:   # the translation's chapter 4 is in the print's chapter III
                SECTIONS.append(('I.3', ['I.3'], paras(c['start'], c['end']) + paras(ch[3]['start'], ch[3]['end']))); continue
            SECTIONS.append(('%s.%d' % (key, k), ['%s.%d' % (key, k)], paras(c['start'], c['end'])))
    app = next(n for n in nodes if n['type'] == 'appendix')
    for k, c in enumerate(inside(app, 'chapter'), 1): SECTIONS.append(('App.%d' % k, ['App.%d' % k], paras(c['start'], c['end'])))
if VOL == 'MET44':
    M = find('part', 'A Synopsis of Metaphysics')
    toc = next(n for n in nodes if n['type'] == 'toc' and n['start'] > M['start'])
    parts = [n for n in inside(M, 'part')]
    first = min([toc['start']] + [p['start'] for p in parts])
    SECTIONS.append(('Tit', ['Tit'], paras(M['start'], first, centred=True)))
    SECTIONS.append(('Arg', ['Arg'], toc_paras(toc['start'], toc['end'])))
    for P, key in zip(parts, ['I', 'II', 'III']):
        ch = inside(P, 'chapter')
        intro = [u for u in units if u.startswith(key + '.0.')]
        if intro: SECTIONS.append((key + '.0', intro, paras(P['start'], ch[0]['start'])))
        for k, c in enumerate(ch, 1):
            U = [u for u in units if u.startswith('%s.%d.' % (key, k))]
            SECTIONS.append(('%s.%d' % (key, k), U, paras(c['start'], c['end'])))
if VOL == 'SOC56':
    O = [n for n in nodes if n['head'].startswith('On the Natural Sociability of Mankind')][-1]
    SECTIONS.append(('O', [u for u in units if u.startswith('O.')], paras(O['start'], O['end'])))
FR = {u['id']: la_sentences(u['text']) for u in T['units']}
def unmatched(t):
    """the text with each unclosed "(" and every "[" and "]" blanked (same length), so that the sentence splitter does not run past them"""
    t = list(t); open_ = []
    for i, c in enumerate(t):
        if c in '[]': t[i] = ' '   # the translator's brackets often hold several sentences
        elif c == '(': open_.append(i)
        elif c == ')' and open_: open_.pop()
    for i in open_: t[i] = ' '
    st['unclosed ('] += len(open_)
    return ''.join(t)
def ensents(P):
    S, SP = [], []
    for k, p in enumerate(P):
        for x, y in en_sentences(unmatched(p['text'])):
            s = p['text'][x:y].strip()
            if s: S.append(s); SP.append(k)
    return S, SP
C = sum(len(p['text']) for _, _, P in SECTIONS for p in P) / sum(y - x for _, U, _ in SECTIONS for u in U for x, y in FR[u])
layer = {}
for key, U, P in SECTIONS:
    E, EP = ensents(P)
    if not E: st['sections without English'] += 1; continue
    F, FU = [], []
    for k, u in enumerate(U):
        for x, y in FR[u]: F.append(y - x); FU.append(k)
    if not F: st['sections without Latin'] += 1; continue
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
        S = E[e0:e1]; Fu = FR[u]
        g = tidy(align([y - x for x, y in Fu], [len(s) for s in S], C))
        pg = P[EP[e0]]['page']
        layer[u] = {'page': int(pg) if pg and pg.isdigit() else (pg or 'unpaged'), 'sents': S, 'notes': [], 'fr': [[x, y] for x, y in Fu], 'align': g, 'flags': []}
        st['units'] += 1; st['groups'] += len(g); st['1-1'] += sum(1 for a, b in g if len(a) == 1 and len(b) == 1)
        st['la sents'] += len(Fu); st['en sents'] += len(S)
p = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
old = json.load(open(p))['units'] if os.path.exists(p) else {}
for k, u in layer.items():
    o = old.get(k)
    if o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr']: u['flags'] = o['flags']
WHAT = {'LOG78': "A Compend of Logic, with the Dissertation on the Origin of Philosophy", 'MET44': "A Synopsis of Metaphysics",
        'SOC56': "On the Natural Sociability of Mankind"}[VOL]
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation',
     'source': "%s, translated by Michael Silverthorne, in Francis Hutcheson, Logic, Metaphysics, and the Natural Sociability of "
               "Mankind, ed. James Moore and Michael Silverthorne (Indianapolis: Liberty Fund, 2006), from the Online Library of Liberty "
               "(title 1723). The editors' notes and introduction are left out; the translator's square brackets stay. page: the page "
               "of the 2006 edition where the English unit starts." % WHAT,
     'description': 'page: page of the 2006 edition where the English unit starts. sents: English sentences. notes: none. '
                    'fr: spans of the Latin sentences in the unit text. align: groups [[Latin sentence indices], [English sentence indices]], '
                    'by sentence length. flags: translation problems.',
     'units': layer}
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
print(VOL, dict(st), 'chars en/la %.2f' % C, 'side notes inside paragraphs', INLINE)
print('Latin units without English:', [u['id'] for u in T['units'] if u['id'] not in layer])
