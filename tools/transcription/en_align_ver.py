# en_align_ver.py: the English layer of Grotius, De veritate religionis christianae, ed. Le Clerc (The Hague 1724), from John
# Clarke's translation, The Truth of the Christian Religion, with Le Clerc's notes and additions, as printed in London (William
# Baynes) 1829 and keyed by the Christian Classics Ethereal Library (work/ver24/ccel/truth.xml, ThML).
# Usage: python3 tools/transcription/en_align_ver.py
#  - Units by number: the English section headings ("SECT. XI.") give the Latin § of the same number, also where the keyed text
#    sets a heading inside the section before it (III § X inside § IX, IV § XII inside § XI, V § VI inside § V). Le Clerc's two
#    books go with El and In; "To the Reader John Le Clerc wisheth all health" with Lect.1, "To the Reader" (1717) with Lect.2,
#    "The Original Dedication by Grotius" with Big; the testimonies' "To the Reader" with Test.0, Letters I-III with Test.1-3, and
#    "From another letter" (the extract at the end of the Latin Letter III) with Test.3.
#  - Notes: the translated notes (Grotius's annotations and Le Clerc's notes, signed "Le Clerc") go to the unit's notes.
#  - Left out: Le Clerc's dedication to Archbishop Tenison and Clarke's preface (no Latin in 1724), the contents, the book heads,
#    the indexes. The Latin dedication "Veritatis et virtutis amantibus", the 1724 paragraph of Lect.2 ("Idem de hac tertia"), the
#    Analysis, the Addenda of Book III, the printer's address and the Loca praetermissa have no English here.
#  - page: the page of the 1829 print where the English unit starts.
import collections, json, os, re, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from praedae_align import align, tidy, la_sentences, en_sentences
from paths import ROOT, WORK
ED = 'grotius-de-veritate-1724'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
X = open(os.path.join(WORK, 'ver24', 'ccel', 'truth.xml'), encoding='utf-8').read()
st = collections.Counter()
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
def rom(s): return sum(ROM[c] * (-1 if i + 1 < len(s) and ROM[s[i + 1]] > ROM[c] else 1) for i, c in enumerate(s))
def text(t):
    t = re.sub(r'<[^>]+>', '', t)
    return html.unescape(re.sub(r'\s+', ' ', t)).strip()
NOTES = []
def keep(m):
    NOTES.append(text(m.group(1))); return '\x03%d\x03' % (len(NOTES) - 1)
X = re.sub(r'<note\b[^>]*>(.*?)</note>', keep, X, flags=re.S)
def div(i):
    a = X.index('id="%s"' % i); a = X.rindex('<div', 0, a)
    m = re.compile(r'<div\d\b[^>]*\bid="(?!%s\.)' % re.escape(i)).search(X, a + 5)
    return a, (m.start() if m else len(X))
SECT = re.compile(r'^(?:SECTION|SECT|Section|Sect)\.?\s*([IVXL]+)\b')
def paras(i, numbered):
    """the paragraphs of div i as {'text', 'page', 'notes', 'n'}: n the number of the last section heading above it"""
    a, b = div(i); page = (re.findall(r'<pb\b[^>]*\bn="([^"]+)"', X[:a]) or [None])[-1]; n = None; out = []
    for m in re.finditer(r'<pb\b[^>]*\bn="([^"]+)"[^>]*/>|<(h\d|p)\b[^>]*>(.*?)</\2>', X[a:b], re.S):
        if m.group(1): page = m.group(1); continue
        raw = m.group(3); t = text(re.sub(r'\x03\d+\x03', '', raw))
        h = SECT.match(t)
        if numbered and h and (m.group(2).startswith('h') or len(t) < 400 and re.match(r'\s*<i>', raw)):   # a heading set as a paragraph
            n = rom(h.group(1)); st['headings'] += 1; continue
        if m.group(2).startswith('h'): continue
        notes = [NOTES[int(k)] for k in re.findall(r'\x03(\d+)\x03', raw)]
        if t: out.append({'text': t, 'page': page, 'notes': notes, 'n': n})
    return out
SECTIONS = collections.OrderedDict()   # Latin unit -> English paragraphs
def add(u, P):
    SECTIONS.setdefault(u, []).extend(P)
add('Lect.1', paras('ii.ii', False)); add('Lect.2', paras('ii.iii', False)); add('Big', paras('ii.v', False))
for k, b in enumerate(['I', 'II', 'III', 'IV', 'V', 'VI'], 1):
    for p in paras('iii.%s' % ['i', 'ii', 'iii', 'iv', 'v', 'vi'][k - 1], True):
        if p['n'] is None: st['book heads left out'] += 1; continue
        add('%s.%d' % (b, p['n']), [p])
for d, b in (('iv.i', 'El'), ('iv.ii', 'In')):
    for p in paras(d, True):
        if p['n'] is None: st['book heads left out'] += 1; continue
        add('%s.%d' % (b, p['n']), [p])
for d, u in (('v.i', 'Test.0'), ('v.ii', 'Test.1'), ('v.iii', 'Test.2'), ('v.iv', 'Test.3'), ('v.v', 'Test.3')): add(u, paras(d, False))
units = {u['id']: u for u in T['units']}
missing = [u for u in SECTIONS if u not in units]
assert not missing, missing
FR = {u: la_sentences(units[u]['text']) for u in SECTIONS}
def unmatched(t):
    t = list(t); open_ = []
    for i, c in enumerate(t):
        if c == '(': open_.append(i)
        elif c == ')' and open_: open_.pop()
    for i in open_: t[i] = ' '
    return ''.join(t)
C = sum(len(p['text']) for P in SECTIONS.values() for p in P) / sum(y - x for u in SECTIONS for x, y in FR[u])
layer = {}
for u, P in SECTIONS.items():
    S, SP = [], []
    for k, p in enumerate(P):
        for x, y in en_sentences(unmatched(p['text'])):
            s = p['text'][x:y].strip()
            if s: S.append(s); SP.append(k)
    if not S: st['units without English'] += 1; continue
    Fu = FR[u]
    g = tidy(align([y - x for x, y in Fu], [len(s) for s in S], C))
    pg = P[0]['page']
    layer[u] = {'page': int(pg) if pg and pg.isdigit() else (pg or 'unpaged'), 'sents': S, 'notes': [n for p in P for n in p['notes']],
                'fr': [[x, y] for x, y in Fu], 'align': g, 'flags': []}
    st['units'] += 1; st['groups'] += len(g); st['1-1'] += sum(1 for a, b in g if len(a) == 1 and len(b) == 1)
    st['la sents'] += len(Fu); st['en sents'] += len(S); st['notes'] += len(layer[u]['notes'])
p = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
old = json.load(open(p))['units'] if os.path.exists(p) else {}
for k, u in layer.items():
    o = old.get(k)
    if o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr']: u['flags'] = o['flags']
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation',
     'source': "Hugo Grotius, The Truth of the Christian Religion, in Six Books, corrected and illustrated with notes by Mr. Le Clerc, to "
               "which is added a seventh book concerning this question, what Christian church we ought to join ourselves to, by the said "
               "Mr. Le Clerc, translated by John Clarke (London: William Baynes, 1829), as keyed by the Christian Classics Ethereal Library "
               "(ccel.org/ccel/grotius/truth). The Liberty Fund edition (2012, ed. Maria Rosa Antognazza) prints Clarke's text of 1743. page: the page of the 1829 print where the English unit "
               "starts. Notes: Clarke's translation of Grotius's annotations and Le Clerc's notes. Le Clerc's dedication to Archbishop "
               "Tenison, Clarke's preface and the contents are left out. Le Clerc's Latin dedication of 1724, the 1724 paragraph of his "
               "address to the reader, the Analysis, the Addenda of Book III, the printer's address and the Loca praetermissa have no English.",
     'description': 'page: page of the 1829 print where the English unit starts. sents: English sentences. notes: the translated notes. '
                    'fr: spans of the Latin sentences in the unit text. align: groups [[Latin sentence indices], [English sentence indices]], '
                    'by sentence length. flags: translation problems.',
     'units': layer}
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
print(dict(st), 'chars en/la %.2f' % C)
print('Latin units without English:', [u['id'] for u in T['units'] if u['id'] not in layer])
