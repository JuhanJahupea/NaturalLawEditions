# en_align_habitu.py: the English layer of Pufendorf's De habitu religionis (1687) from Jodocus Crull's translation, Of the Nature
# and Qualification of Religion, in Reference to Civil Society (London 1698), as keyed by EEBO-TCP (A56257, CC0;
# texts/pufendorf-de-habitu-1687/A56257.xml).
# Usage: python3 tools/transcription/en_align_habitu.py
#  - The keyed text: long s as s, the keyers' "Ʋ" as V, line-end hyphens joined, italics out. Crull's side notes (his English of
#    Pufendorf's and his own Bible references) go to the unit's notes. The keyers' gaps take the readings of the 1698 print in
#    texts/pufendorf-de-habitu-1687/crull_gaps.json (habitu_gaps.py); a gap with no reading stays "[?]".
#  - Sections: Crull's contents with the Epitome; his paragraphs before § 1 with S.0; his §§ with S.1 ... S.54 (his § 35, like the
#    Latin, holds § 36); his appendix paragraphs with App.0 ... App.9 (APP below). His 7th appendix paragraph holds App.5 and App.6:
#    it is aligned whole with the two units and divided where the alignment puts the unit boundary.
#  - Crull's own dedication to Lord Craven, his title page and the publisher's list are left out. Pufendorf's dedication has no
#    English in Crull.
import collections, json, os, re, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from praedae_align import align, tidy, la_sentences, en_sentences
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = 'pufendorf-de-habitu-1687'
XML = os.path.join(ROOT, 'texts', ED, 'A56257.xml')
GAPS = os.path.join(ROOT, 'texts', ED, 'crull_gaps.json')
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
R = json.load(open(GAPS)) if os.path.exists(GAPS) else {}
st = collections.Counter()
src = open(XML).read(); body = src[src.index('<text'):]
# G57 and G182: the print has no letter there. FIX: where a reading of the print and the keyers' letters next to the gap overlap
# or disagree, the words as the print has them. G57: the Google copy reads "where he, by [the, lost in the gutter] force of Truth";
# the keyers' "o" before the gap is the y of "by". G121, G219-220, G227, G255, G148: the readers' notes.
NONE = {'G57', 'G182'}
FIX = [('where he, o the force', 'where he, by the force'), ('Sove reign Right of Jurisdi cation', 'Sovereign Right of Jurisdiction'),
       ('such a Tradition, as h as not', 'such a Tradition, as has not'), ('it will obe no', 'it will be no'),
       ('controulued', 'controuled'), ('c. 34, 28', 'c. 34, 29')]
gid = [0]
def gap(m):
    gid[0] += 1; k = 'G%d' % gid[0]; r = R.get(k, {})
    if r.get('reading'): st['gaps filled'] += 1; return r['reading']
    if k in NONE: st['gaps empty in the print'] += 1; return ''
    st['gaps left'] += 1; return '[?]'
body = re.sub(r'<gap [^>]*>.*?</gap>|<gap [^>]*/>', gap, body, flags=re.S)
body = body.replace('<g ref="char:EOLhyphen"/>', '').replace('ſ', 's')
body = re.sub(r'<g ref="char:[^"]*">([^<]*)</g>', lambda m: m.group(1).replace('Ʋ', 'V').replace('ʋ', 'v'), body)
for a, b in FIX:
    rx = r'\s+'.join(map(re.escape, a.split(' ')))
    assert len(re.findall(rx, body)) == 1, a
    body = re.sub(rx, b, body); st['fixes'] += 1
def div(kind, n=None):
    a = body.index('<div n="%d" type="section">' % n) if n is not None else body.index('<div type="%s">' % kind)
    d, i = 0, a
    for m in re.finditer(r'<div\b|</div>', body[a:]):
        d += 1 if m.group(0) == '<div' else -1
        if d == 0: return body[a:a + m.end()]
def paras(x):
    """paragraphs (list items count as paragraphs) as {'text', 'page', 'notes'}; the page is the printed page at its start"""
    a = body.index(x); out = []; page = [(re.findall(r'<pb\b[^>]*\bn="([^"]+)"', body[:a]) or [None])[-1]]
    x = re.sub(r'<p>\s*<list>|</list>\s*</p>', '', x)   # Crull's contents: the list's items are taken one by one
    for m in re.finditer(r'<pb [^>]*/>|<(p|item|head)\b[^>]*>(.*?)</\1>', x, re.S):
        if m.group(0).startswith('<pb'):
            n = re.search(r'\bn="([^"]+)"', m.group(0))
            if n: page[0] = n.group(1)
            continue
        if m.group(1) == 'head': continue
        t = m.group(2)
        pg = page[0]
        notes = [re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', n)).strip() for n in re.findall(r'<note[^>]*>(.*?)</note>', t, re.S)]
        t = re.sub(r'<note[^>]*>.*?</note>', ' ', t, flags=re.S)
        last = re.findall(r'<pb\b[^>]*\bn="([^"]+)"', t)
        if last: page[0] = last[-1]
        t = re.sub(r'<[a-z][^>]*>|</[a-z]+>', '', t)
        t = html.unescape(re.sub(r'\s+', ' ', t)).strip()
        if t: out.append({'text': t, 'page': pg, 'notes': notes})
    return out
text_div = div('text')
opening = text_div[:text_div.index('<div n="1" type="section">')]
SECTIONS = [('Epit', ['Epit'], paras(div('table_of_contents'))), ('S.0', ['S.0'], paras(opening))]
for n in range(1, 55):
    if n == 36: continue
    SECTIONS.append(('S.%d' % n, ['S.%d' % n], paras(div('section', n))))
# Crull's 11 appendix paragraphs against the 10 Latin units: his 5th and 6th make App.4, his 7th holds App.5 and App.6, his 10th and
# 11th make App.9.
APP = paras(div('appendix'))
for U, E in [([0], [0]), ([1], [1]), ([2], [2]), ([3], [3]), ([4], [4, 5]), ([5, 6], [6]), ([7], [7]), ([8], [8]), ([9], [9, 10])]:
    SECTIONS.append(('App', ['App.%d' % k for k in U], [APP[e] for e in E]))
units = {u['id']: u for u in T['units']}
FR = {u['id']: la_sentences(u['text']) for u in T['units']}
def unmatched(t):
    """the text with each unclosed "(" blanked (same length), so that the sentence splitter does not run past it"""
    t = list(t); open_ = []
    for i, c in enumerate(t):
        if c == '(': open_.append(i)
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
        notes = [nt for pi in sorted(set(EP[e0:e1])) for nt in P[pi]['notes']]
        g = tidy(align([y - x for x, y in Fu], [len(s) for s in S], C))
        pg = P[EP[e0]]['page']
        layer[u] = {'page': int(pg) if pg and pg.isdigit() else (pg or 'unpaged'), 'sents': S, 'notes': notes, 'fr': [[x, y] for x, y in Fu], 'align': g, 'flags': []}
        st['units'] += 1; st['groups'] += len(g); st['1-1'] += sum(1 for a, b in g if len(a) == 1 and len(b) == 1)
        st['la sents'] += len(Fu); st['en sents'] += len(S); st['notes'] += len(notes)
p = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
old = json.load(open(p))['units'] if os.path.exists(p) else {}
for k, u in layer.items():
    o = old.get(k)
    if o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr']: u['flags'] = o['flags']
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation',
     'source': "Samuel Pufendorf, Of the Nature and Qualification of Religion, in Reference to Civil Society, translated by Jodocus Crull "
               "(London: D. E. for A. Roper and A. Bosvile, 1698), as keyed by EEBO-TCP (A56257, CC0), with the keyers' gaps read from "
               "the Google scan of the 1698 print (archive.org natureandqualif00crulgoog) and, where that copy lacks a page, from the EEBO "
               "film. page: the page of Crull's print where the English unit starts. "
               "Long s as s; line-end hyphens joined; italics out. Notes: Crull's side notes. Crull's dedication to Lord Craven, his title "
               "page and the publisher's list are left out. Crull has no English of Pufendorf's dedication.",
     'description': 'page: page of the 1698 print where the English unit starts. sents: English sentences. notes: side notes. '
                    'fr: spans of the Latin sentences in the unit text. align: groups [[Latin sentence indices], [English sentence indices]], '
                    'by sentence length. flags: translation problems.',
     'units': layer}
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
print(dict(st), 'chars en/la %.2f' % C, 'gaps', gid[0])
print('Latin units without English:', [u['id'] for u in T['units'] if u['id'] not in layer])
