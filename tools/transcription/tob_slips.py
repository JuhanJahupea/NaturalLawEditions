# tob_slips.py: slips of Moore's XML of Turnbull's Observations upon Liberal Education (a word split by a space, two words run
# together, a letter that leaves a non-word). Usage: python3 tools/transcription/tob_slips.py work/turnbull_obs [--batches]
# The screen: each word of data.json against a vocabulary made of the OCR of the ECCO film of 1742 (work/turnbull_obs/ia/) and the
# English editions of the collection; writes work/turnbull_obs/slips.json with each candidate in context, read by hand (the slips
# confirmed on the film go to FIX in tools/transcription/tob_data.py).
# --batches: the batch files for the reading of the whole text, work/turnbull_obs/slips/batch_NN.json, {"units": [{"id", "text",
# "notes": {"n0": ...}}]}, about 40,000 characters each, from editions/turnbull-observations-1742/text.json (title page, half-titles
# and contents left out). Each batch is read with tools/transcription/SLIPS_PROMPT_TOB.md; the answers go to
# work/turnbull_obs/slips/out_NN.json.
import collections, html, json, os, re, sys

D = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = 'turnbull-observations-1742'
IA = 'bim_eighteenth-century_observations-upon-libera_turnbull-george_1742'
if '--batches' in sys.argv:
    OUT = os.path.join(D, 'slips')
    T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']
    os.makedirs(OUT, exist_ok=True)
    batches, cur, size = [], [], 0
    for u in T:
        if u['kind'] in ('title', 'contents'): continue
        rec = {'id': u['id'], 'text': u['text']}
        if u.get('notes'): rec['notes'] = {'n%d' % i: n['text'] for i, n in enumerate(u['notes'])}
        n = len(u['text']) + sum(len(x['text']) for x in u.get('notes', []))
        if cur and size + n > 40000: batches.append(cur); cur, size = [], 0
        cur.append(rec); size += n
    if cur: batches.append(cur)
    for i, b in enumerate(batches, 1):
        with open(os.path.join(OUT, 'batch_%02d.json' % i), 'w', encoding='utf-8') as f: json.dump({'units': b}, f, ensure_ascii=False, indent=0)
    print(len(batches), 'batches', sum(len(b) for b in batches), 'units', [len(b) for b in batches])
    sys.exit()

DATA = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
V = collections.Counter()
for ed in ('hutcheson-inquiry-1726', 'hutcheson-passions-1728', 'hutcheson-system-1755', 'turnbull-principles-1740', 'fordyce-elements-1754',
           'kames-essays-1779', 'turnbull-ancient-painting-1740', 'turnbull-miracles-1739', 'turnbull-impartial-enquiry-1740'):
    f = os.path.join(ROOT, 'editions', ed, 'text.json')
    if not os.path.exists(f): continue
    for u in json.load(open(f, encoding='utf-8'))['units']:
        V.update(re.findall(r'[a-z]+', (u['text'] + ' '.join(n['text'] for n in u.get('notes', []))).lower()))
x = open(os.path.join(D, 'ia', IA + '_djvu.xml'), encoding='utf-8', errors='replace').read()
t = html.unescape(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', x)))
t = re.sub(r'(\w)[-¬]\s+(\w)', r'\1\2', t).replace('ſ', 's')
V.update(re.findall(r'[a-z]+', t.lower()))
V.update(re.findall(r'[a-z]+', t.lower().replace('f', 's')))   # the OCR reads long s as f
C = collections.Counter()
TX = {}
for s in DATA['sections']:
    if s['book'] in ('Tit', 'Cn', 'HT1', 'HT2', 'HT3'): continue
    t = html.unescape(re.sub(r'<span class="pb"[^>]*>[^<]*</span>', '', s['html']))
    t = re.sub(r'<[^>]+>', ' ', t)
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
