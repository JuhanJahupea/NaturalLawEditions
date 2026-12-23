# Word-division slips in Lobban's XML of Kames's Principles of Equity: a word split by a space or two words run together. Usage:
# python3 -I tools/transcription/keq_slips.py work/kames_equity [--batches]
# The vocabulary: 1767 (ECCO-TCP), the two OCRs of the 1778 films and the OCR of the 1767 film (archive.org's djvu, Tesseract's),
# the OCR of 1825, and the English editions of the collection. Writes work/kames_equity/slips.json with each candidate in context;
# the list is read by hand (with the OCRs and, where needed, the page image) and the slips go to FIX in
# tools/transcription/keq_data.py. Model: klt_slips.py.
import collections, html, json, os, re, sys

D = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = 'kames-equity-1778'
# --batches: the batch files for the reading of the whole text by a model (docs/HANDOFF_ENGLISH_OLL.md, step 5):
# work/kames_equity/slips/batch_NN.json, {"units": [{"id", "text"}]}, the paragraph breaks inside a unit as new lines, the notes
# appended to the text as "[n0] ...", "[n1] ...", about 40,000 characters a batch, from editions/kames-equity-1778/text.json (the
# title pages left out). Each batch is read with tools/transcription/SLIPS_PROMPT_KEQ.md; the answers go to
# work/kames_equity/slips/out_NN.json.
if '--batches' in sys.argv:
    OUT = os.path.join(D, 'slips')
    T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if re.fullmatch(r'batch_\d+\.json', f): os.remove(os.path.join(OUT, f))
    batches, cur, size = [], [], 0
    for u in T:
        if u['kind'] == 'title': continue
        t = u['text']   # a paragraph break inside a unit becomes a new line: the text has no space there
        for p in sorted(u.get('para', []), reverse=True): t = t[:p].rstrip(' ') + '\n' + t[p:].lstrip(' ')
        t += ''.join('\n\n[n%d] %s' % (i, n['text']) for i, n in enumerate(u.get('notes', [])))
        if cur and size + len(t) > 40000: batches.append(cur); cur, size = [], 0
        cur.append({'id': u['id'], 'text': t}); size += len(t)
    if cur: batches.append(cur)
    for i, b in enumerate(batches, 1):
        with open(os.path.join(OUT, 'batch_%02d.json' % i), 'w', encoding='utf-8') as f:
            json.dump({'units': b}, f, ensure_ascii=False, indent=0); f.write('\n')
    print(len(batches), 'batches', sum(len(b) for b in batches), 'units', [sum(len(x['text']) for x in b) for b in batches])
    sys.exit()
DATA = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
V = collections.Counter()
for ed in ('hutcheson-inquiry-1726', 'hutcheson-passions-1728', 'hutcheson-system-1755', 'turnbull-principles-1740', 'fordyce-elements-1754',
           'kames-essays-1779', 'kames-criticism-1785', 'kames-law-tracts-1792', 'kames-sketches-1788', 'millar-ranks-1806',
           'millar-historical-view-1803', 'delolme-constitution-1784'):
    f = os.path.join(ROOT, 'editions', ed, 'text.json')
    if not os.path.exists(f): continue
    for u in json.load(open(f, encoding='utf-8'))['units']:
        V.update(re.findall(r'[a-z]+', u['text'].lower()))
x = open(os.path.join(D, 'tcp', 'K057664.000.xml'), encoding='utf-8').read()
x = re.sub(r'<g ref="char:EOLhyphen"/>\s*', '', x[x.find('<text'):]); x = html.unescape(re.sub(r'<[^>]+>', ' ', x)).replace('ſ', 's')
V.update(re.findall(r'[a-z]+', x.lower()))
for ia in ('bim_eighteenth-century_principles-of-equity-th_kames-henry-home-lord_1778_1', 'bim_eighteenth-century_principles-of-equity-th_kames-henry-home-lord_1778_2',
           'bim_eighteenth-century_principles-of-equity_kames-henry-home-lord_1767', 'principlesequit00kamegoog'):
    x = open(os.path.join(D, 'ia', ia + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    t = html.unescape(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', x))).replace('ſ', 's')
    V.update(re.findall(r'[a-z]+', re.sub(r'(\w)[-¬]\s+(\w)', r'\1\2', t).lower()))
for vol in ('I', 'II', '1767'):
    for f in os.listdir(os.path.join(D, 'tess', vol)):
        t = open(os.path.join(D, 'tess', vol, f), encoding='utf-8', errors='replace').read().replace('ſ', 's')
        V.update(re.findall(r'[a-z]+', re.sub(r'(\w)[-¬]\s*\n\s*(\w)', r'\1\2', t).lower()))
C = collections.Counter()
TX = {}
for s in DATA['sections']:
    h = re.sub(r'<span class="pb"[^>]*>[^<]*</span>', '', s['html'])
    t = html.unescape(re.sub(r'<[^>]+>', ' ', h))
    t += ' ' + ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', n['html'])) for n in s['notes'])
    TX[s['id']] = t; C.update(re.findall(r'[a-z]+', t.lower()))
SHORT = {'a', 'i', 'o'}
out = []
for uid, t in TX.items():
    toks = list(re.finditer(r"[A-Za-z]+", t))
    for k, m in enumerate(toks):
        w = m.group().lower()
        if V[w] == 0 and C[w] <= 2 and len(w) > 3:
            sp = [(w[:i], w[i:]) for i in range(1, len(w)) if (V[w[:i]] > 20 or w[:i] in SHORT) and V[w[i:]] > 20 and (len(w[:i]) > 1 or w[:i] in SHORT)]
            if sp: out.append({'unit': uid, 'kind': 'joined', 'text': m.group(), 'new': ' '.join(sp[0]), 'ctx': t[max(0, m.start() - 40):m.end() + 40]})
            else: out.append({'unit': uid, 'kind': 'unknown', 'text': m.group(), 'ctx': t[max(0, m.start() - 40):m.end() + 40]})
        if k + 1 < len(toks) and t[m.end():toks[k + 1].start()] == ' ':
            w2 = toks[k + 1].group().lower(); j = w + w2
            if V[j] >= 2 and (V[w] == 0 or V[w2] == 0 or (V[j] > 5 * max(1, min(V[w], V[w2])) and min(V[w], V[w2]) < 50)):
                out.append({'unit': uid, 'kind': 'split', 'text': m.group() + ' ' + toks[k + 1].group(), 'new': m.group() + toks[k + 1].group(),
                            'ctx': t[max(0, m.start() - 40):toks[k + 1].end() + 40], 'freq': [V[w], V[w2], V[j]]})
json.dump(out, open(os.path.join(D, 'slips.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(collections.Counter(o['kind'] for o in out))
for o in out: print(o['unit'], o['kind'], '|', o['text'], '→', o.get('new', ''), '|', o['ctx'].replace('\n', ' '), o.get('freq', ''))
