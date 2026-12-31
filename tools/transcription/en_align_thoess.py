# en_align_thoess.py <VOL>: the English layers of the six Thomasius essays from Christian Thomasius, Essays on Church, State, and
# Politics, ed. and trans. Ian Hunter, Thomas Ahnert and Frank Grunert (Indianapolis: Liberty Fund, 2007), Online Library of
# Liberty title 1926 (work/thoess/oll/Thomasius_1394.xml).
# Usage: python3 tools/transcription/en_align_thoess.py HNR07|MIT05|KIR25|REL24|HAE97|MAG01
#  - The editors' notes (numbered), the note marks, the introduction and the essay heads are left out. Thomasius's own notes
#    (lettered "a.", "b." ...) and his side notes, which the translation sets as margin notes, go to the unit's notes. The
#    translator's square brackets stay; italics out. In Essay 4 each speech begins with the speaker's name ("Orthodox:").
#  - Units: by the numbers of the translation (Essay 1: "1." ... "31."; Essay 2: the Inhalt and the §§ of chapters I and II, the
#    letter to Brenneisen (its opening, then "2." ... "20."), the corollaries ("I", "2." ...); Essay 3: "§I." ... "§VIII.";
#    Essay 4: sections I ... XII and the summary; Essay 5: "1." ... "56."; Essay 6: the foreword and "1." ... "98.").
#    The German and Latin title pages, the Kurtzer Begriff of 1707 (the translation sets its heads as the side notes of the
#    paragraphs), the Summaria of 1701 and the letters of the praeses of 1697 and 1701 have no English.
#  - The English has no page marks of the originals. page: the page of the 2007 edition where the English unit starts.
#  - Essay 5 (MAG01): Liberty Fund sets each item of the Summaria of 1701 as the side note of its thesis. The Summaria unit (Sum)
#    takes these side notes as its English, one sentence for each item: its Latin is split into the 56 items, each the summary
#    with the "§. n." that follows it (the print sets the number after the summary: "INtroitus. §. I."), and item n is aligned
#    with the side note of thesis n. The heading "SVMMARIA." has no English. The side notes stay as the notes of the theses too
#    (open problem 25.4, J27, 2026-12-31).
import collections, json, os, re, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from praedae_align import align, tidy, la_sentences, en_sentences
from paths import ROOT, WORK
VOL = sys.argv[1]
ED = {'HNR07': 'thomasius-historie-naturrecht-1707', 'MIT05': 'thomasius-mitteldingen-1705', 'KIR25': 'thomasius-kirchengehen-1725',
      'REL24': 'thomasius-religionssachen-1724', 'HAE97': 'thomasius-an-haeresis-1697', 'MAG01': 'thomasius-de-crimine-magiae-1701'}[VOL]
ESSAY = {'HNR07': 1, 'MIT05': 2, 'KIR25': 3, 'HAE97': 4, 'MAG01': 5, 'REL24': 6}[VOL]
XML = os.path.join(WORK, 'thoess', 'oll', 'Thomasius_1394.xml')
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
units = [u['id'] for u in T['units']]
st = collections.Counter()
X = open(XML, encoding='utf-8').read()
def text(t):
    t = re.sub(r'<lb/>|<br/>', ' ', t)
    t = re.sub(r'<[^>]+>', '', t)
    return html.unescape(re.sub(r'\s+', ' ', t)).strip()
# ---------- notes: the editors' out, Thomasius's lettered notes and the side notes kept as \x03k\x03 ----------
NOTES = []
def keep(t):
    NOTES.append(t); return '\x03%d\x03' % (len(NOTES) - 1)
def footnote(m):
    lab = re.match(r'\s*<label[^>]*>([^<]*)</label>', m.group(1))
    if lab and re.match(r'[a-z]\.\s*$', lab.group(1).strip()):
        st['notes of Thomasius'] += 1; return keep(text(m.group(1)))
    st['editors\' notes left out'] += 1; return ''
X = re.sub(r'<note type="footnote"[^>]*>(.*?)</note>', footnote, X, flags=re.S)
X = re.sub(r'<ref type="footnote"[^>]*>.*?</ref>', '', X, flags=re.S)
MARG = set()   # the indices in NOTES of the side notes
def margin(m):
    st['side notes'] += 1; k = keep(text(re.sub(r'\x03\d+\x03', '', m.group(1)))); MARG.add(len(NOTES) - 1); return k
X = re.sub(r'<note type="margin"[^>]*>(.*?)</note>', margin, X, flags=re.S)
# ---------- the essay ----------
starts = [X.find('id="lfThomasius_label_%s"' % k) for k in ('025', '057', '118', '127', '140', '197')] + [X.find('id="lfThomasius_head_033"')]
A, B = starts[ESSAY - 1], starts[ESSAY]
A = X.find('</head>', A) + len('</head>')   # the essay head left out
page = (re.findall(r'<pb\b[^>]*\bn="([^"]+)"', X[:A]) or [None])[-1]
TOK = re.compile(r'<pb\b[^>]*\bn="([^"]+)"[^>]*/>|<head\b[^>]*>(.*?)</head>|<speaker>(.*?)</speaker>|<(list)\b|</(list)>'
                 r'|<(p|item|l|salute|trailer)\b([^>]*)>(.*?)</\6>', re.S)
P = []   # {'text', 'page', 'label', 'head', 'notes', 'kind'}
speaker = None; inlist = False; head = None
for m in TOK.finditer(X, A, B):
    if m.group(1): page = m.group(1); continue
    if m.group(2) is not None: head = text(m.group(2)); P.append({'kind': 'head', 'text': head, 'page': page}); continue
    if m.group(3) is not None: speaker = text(m.group(3)); continue
    if m.group(4): inlist = True; continue
    if m.group(5): inlist = False; continue
    body = m.group(8); pg = page
    last = re.findall(r'<pb\b[^>]*\bn="([^"]+)"', body)
    if last: page = last[-1]
    notes = [NOTES[int(k)] for k in re.findall(r'\x03(\d+)\x03', body)]
    side = [NOTES[int(k)] for k in re.findall(r'\x03(\d+)\x03', body) if int(k) in MARG]
    body = re.sub(r'\x03\d+\x03', ' ', body)
    lab = re.match(r'\s*<label[^>]*>(.*?)</label>', body, re.S)
    t = text(body)
    if speaker and m.group(6) == 'p' and not inlist: t = speaker + ': ' + t; speaker = None
    if not t and not notes: continue
    P.append({'kind': 'item' if inlist else m.group(6), 'text': t, 'page': pg, 'label': text(lab.group(1)) if lab else '',
              'centred': 'indent="center"' in (m.group(7) or ''), 'notes': notes, 'side': side})
ROM = {'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'VI': 6, 'VII': 7, 'VIII': 8, 'IX': 9, 'X': 10, 'XI': 11, 'XII': 12}
def num(lab):
    lab = lab.strip().lstrip('§').rstrip('.').strip()
    return int(lab) if lab.isdigit() else ROM.get(lab)
# ---------- the paragraphs of each unit ----------
G = collections.OrderedDict()
def add(u, p):
    if u not in units: st['English outside the units: ' + u] += 1; return
    G.setdefault(u, []).append(p)
cur = None
if VOL in ('HNR07', 'MAG01', 'REL24', 'KIR25'):
    cur = 'S.0' if VOL == 'REL24' else None
    for p in P:
        if p['kind'] == 'head': continue
        if p.get('label') and num(p['label']): cur = 'S.%d' % num(p['label'])
        if cur: add(cur, p)
if VOL == 'HAE97':
    for p in P:
        if p['kind'] == 'head':
            if p['text'] in ROM: cur = 'S.%d' % ROM[p['text']]
            elif p['text'].startswith('Summary'): cur = 'Sum'
            continue
        if cur: add(cur, p)
if VOL == 'MIT05':
    chap = 0; part = 'Zeug'
    for p in P:
        if p['kind'] == 'head':
            if part == 'Zeug' and not p['text'].startswith('On '): add('Zeug', p)
            if p['text'].startswith('Corollaries'): part = 'Z'; cur = 'Z.1'
            continue
        if p['kind'] == 'salute': part = 'E'; cur = 'E.0'
        if part == 'Zeug' and p['kind'] == 'item': part = 'H'; chap = 1
        if part == 'H' and p['kind'] == 'item':
            if cur != 'H.%d.0' % chap and cur and cur.startswith('H.%d.' % chap) and cur != 'H.%d.0' % chap: chap += 1
            cur = 'H.%d.0' % chap
        elif part == 'H' and p.get('label') and num(p['label']): cur = 'H.%d.%d' % (chap, num(p['label']))
        elif part in ('E', 'Z'):
            n = re.match(r'(\d+)\.\s', p['text'])
            if n: cur = '%s.%d' % (part, int(n.group(1)))
        if part == 'Zeug': cur = 'Zeug'
        add(cur, p)
SECTIONS = [(u, [u], ps) for u, ps in G.items()]
FR = {u['id']: la_sentences(u['text']) for u in T['units']}
def unmatched(t):
    """the text with each unclosed "(" and every "[" and "]" blanked (same length), so that the sentence splitter does not run past them"""
    t = list(t); open_ = []
    for i, c in enumerate(t):
        if c in '[]': t[i] = ' '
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
C = sum(len(p['text']) for _, _, P_ in SECTIONS for p in P_) / max(1, sum(y - x for _, U, _ in SECTIONS for u in U for x, y in FR[u]))
layer = {}
for key, U, PS in SECTIONS:
    E, EP = ensents(PS)
    u = U[0]; Fu = FR[u]
    if not E or not Fu: st['units without sentences'] += 1; continue
    g = tidy(align([y - x for x, y in Fu], [len(s) for s in E], C))
    pg = PS[0]['page']
    notes = [nt for p in PS for nt in p.get('notes', [])]
    layer[u] = {'page': int(pg) if pg and pg.isdigit() else (pg or 'unpaged'), 'sents': E, 'notes': notes, 'fr': [[x, y] for x, y in Fu],
                'align': g, 'flags': []}
    st['units'] += 1; st['groups'] += len(g); st['1-1'] += sum(1 for a, b in g if len(a) == 1 and len(b) == 1)
    st['source sents'] += len(Fu); st['en sents'] += len(E); st['notes'] += len(notes)
SUM_NOTE = ''
if VOL == 'MAG01':   # the Summaria: item n of the Latin with the side note of thesis n
    sx = next(u['text'] for u in T['units'] if u['id'] == 'Sum')
    hd = re.match(r'\s*SVMMARIA\.', sx)
    fr = [[hd.end() - len('SVMMARIA.'), hd.end()]] if hd else []
    prev = hd.end() if hd else 0
    for m in re.compile(r'§\s*\.?\s*([IVXLC]+|\d+)\s*[.,]?').finditer(sx, prev):
        a = prev + len(sx[prev:m.start()]) - len(sx[prev:m.start()].lstrip())
        fr.append([a, m.start() + len(m.group(0).rstrip())]); prev = m.end()
    assert not sx[prev:].strip(), 'text after the last item of the Summaria'
    off = 1 if hd else 0; n = len(fr) - off
    side = [[s for q in G.get('S.%d' % k, []) for s in q['side']] for k in range(1, n + 1)]
    assert n == 56 and all(len(s) == 1 for s in side), 'the items of the Summaria and the side notes of the theses do not pair'
    layer['Sum'] = {'page': layer['S.1']['page'], 'sents': [s[0] for s in side], 'notes': [], 'fr': fr,
                    'align': ([[[0], []]] if hd else []) + [[[k + off], [k]] for k in range(n)], 'flags': []}
    layer = {u: layer[u] for u in units if u in layer}
    st['Summaria items aligned with side notes'] = n
    SUM_NOTE = (" The Summaria (Sum) have no English of their own: Liberty Fund sets each item as the side note of its thesis. Their"
                " English is these side notes, one for each item, aligned item by item; page: the page of the first.")
p = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
old = json.load(open(p))['units'] if os.path.exists(p) else {}
for k, u in layer.items():
    o = old.get(k)
    if o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr']: u['flags'] = o['flags']
WHAT = {1: 'On the History of Natural Law Until Grotius',
        2: 'The Right of Protestant Princes Regarding Indifferent Matters or Adiaphora',
        3: 'On the Power of Secular Government to Command Its Subjects to Attend Church Diligently',
        4: 'Is Heresy a Punishable Crime?', 5: 'On the Crime of Sorcery',
        6: 'On the Right of a Christian Prince in Religious Matters'}[ESSAY]
LANG = 'German' if VOL in ('HNR07', 'MIT05', 'KIR25', 'REL24') else 'Latin'
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation',
     'source': "Essay %d, \u201c%s,\u201d translated by Ian Hunter, Thomas Ahnert and Frank Grunert, in Christian Thomasius, Essays on Church, "
               "State, and Politics, ed. Ian Hunter, Thomas Ahnert and Frank Grunert (Indianapolis: Liberty Fund, 2007), from the Online "
               "Library of Liberty (title 1926). The editors' notes and introduction are left out; Thomasius's own notes and side notes "
               "stand as the notes; the translator's square brackets stay. page: the page of the 2007 edition where the English unit starts."
               % (ESSAY, WHAT),
     'description': 'page: page of the 2007 edition where the English unit starts. sents: English sentences. notes: Thomasius\'s side notes '
                    'and lettered notes in English. fr: spans of the %s sentences in the unit text. align: groups [[%s sentence indices], '
                    '[English sentence indices]], by sentence length. flags: translation problems.' % (LANG, LANG) + SUM_NOTE,
     'units': layer}
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
print(VOL, dict(st), 'chars en/%s %.2f' % (LANG[:2].lower(), C))
print('units without English:', [u for u in units if u not in layer])
