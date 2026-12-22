# Word-division slips in Moran's XML of Kames's Essays: a word split by a space ("in habitant", "sub stance") or two words run
# together ("condemnthe", "the selaws"). Usage: python3 tools/transcription/km_slips.py work/kames
# The vocabulary: 1751 (ECCO-TCP), the 1758 OCR, and the English editions of the collection. Writes work/kames/slips.json with each
# candidate in context; the list is read by hand and the slips go to FIX in tools/transcription/km_data.py.
import collections, html, json, os, re, sys

D = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
V = collections.Counter()
for ed in ('hutcheson-inquiry-1726', 'hutcheson-passions-1728', 'hutcheson-system-1755', 'turnbull-principles-1740', 'fordyce-elements-1754'):
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']:
        V.update(re.findall(r'[a-z]+', u['text'].lower()))
x = open(os.path.join(D, 'tcp', 'K059833.000.xml'), encoding='utf-8').read()
x = re.sub(r'<g ref="char:EOLhyphen"/>\s*', '', x[x.find('<text'):]); x = html.unescape(re.sub(r'<[^>]+>', ' ', x)).replace('ſ', 's')
V.update(re.findall(r'[a-z]+', x.lower()))
C = collections.Counter()
TX = {}
for s in DATA['sections']:
    t = html.unescape(re.sub(r'<[^>]+>', ' ', s['html']))
    t += ' ' + ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', n['html'])) for n in s['notes'])
    TX[s['id']] = t; C.update(re.findall(r'[a-z]+', t.lower()))
SHORT = {'a', 'i', 'o'}
out = []
for uid, t in TX.items():
    toks = list(re.finditer(r"[A-Za-z]+", t))
    for k, m in enumerate(toks):
        w = m.group().lower()
        # two words run together: w is unknown and splits into two known words
        if V[w] == 0 and C[w] <= 2 and len(w) > 3:
            sp = [(w[:i], w[i:]) for i in range(1, len(w)) if (V[w[:i]] > 20 or w[:i] in SHORT) and V[w[i:]] > 20 and (len(w[:i]) > 1 or w[:i] in SHORT)]
            if sp: out.append({'unit': uid, 'kind': 'joined', 'text': m.group(), 'new': ' '.join(sp[0]), 'ctx': t[max(0, m.start() - 40):m.end() + 40]})
            else: out.append({'unit': uid, 'kind': 'unknown', 'text': m.group(), 'ctx': t[max(0, m.start() - 40):m.end() + 40]})
        # a word split by a space: the two pieces joined are a known word, and one piece is not a word
        if k + 1 < len(toks) and t[m.end():toks[k + 1].start()] == ' ':
            w2 = toks[k + 1].group().lower(); j = w + w2
            if V[j] >= 2 and (V[w] == 0 or V[w2] == 0 or (V[j] > 5 * max(1, min(V[w], V[w2])) and min(V[w], V[w2]) < 50)):
                out.append({'unit': uid, 'kind': 'split', 'text': m.group() + ' ' + toks[k + 1].group(), 'new': m.group() + toks[k + 1].group(),
                            'ctx': t[max(0, m.start() - 40):toks[k + 1].end() + 40], 'freq': [V[w], V[w2], V[j]]})
json.dump(out, open(os.path.join(D, 'slips.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(collections.Counter(o['kind'] for o in out))
for o in out: print(o['unit'], o['kind'], '|', o['text'], '→', o.get('new', ''), '|', o['ctx'].replace('\n', ' '), o.get('freq', ''))
