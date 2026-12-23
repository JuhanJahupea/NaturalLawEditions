# Word-division slips in Harris's XML of Kames's Sketches: a word split by a space ("in habitant") or two words run together
# ("condemnthe"). Usage: python3 tools/transcription/ksk_slips.py work/kames_sketches
# The vocabulary: the Dublin reprint of 1774-75 (ECCO-TCP), the OCR of the ECCO films of 1788 (long s read as s), and the English
# editions of the collection. Writes work/kames_sketches/slips.json with each candidate in context; the list is read by hand and the
# slips go to FIX in tools/transcription/ksk_data.py. Words run together are listed only where both pieces are common words.
import collections, html, json, os, re, sys

D = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
V = collections.Counter()
for ed in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
    if ed == 'kames-sketches-1788': continue
    try:
        E = json.load(open(os.path.join(ROOT, 'editions', ed, 'edition.json'), encoding='utf-8'))
        if E.get('lang') != 'en': continue
        for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']:
            V.update(re.findall(r'[a-z]+', (u['text'] + ' ' + ' '.join(n['text'] for n in u.get('notes', []))).lower()))
    except (FileNotFoundError, json.JSONDecodeError, KeyError): continue
for k in range(1, 5):
    x = open(os.path.join(D, 'tcp', 'K059867.%03d.xml' % k), encoding='utf-8').read()
    x = re.sub(r'<g ref="char:EOLhyphen"/>\s*', '', x[x.find('<text'):]); x = html.unescape(re.sub(r'<[^>]+>', ' ', x)).replace('ſ', 's')
    V.update(re.findall(r'[a-z]+', x.lower()))
    o = open(os.path.join(D, 'ia', 'bim_eighteenth-century_sketches-of-the-history-_kames-henry-home-lord_1788_%d_djvu.txt' % k), encoding='utf-8', errors='replace').read()
    o = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', o).replace('ſ', 's')
    V.update(re.findall(r'[a-z]+', o.lower()))
C = collections.Counter(); TX = {}
for s in DATA['sections']:
    h = re.sub(r'<span class="(?:pb|d58)"[^>]*>[^<]*</span>', '', s['html'])
    t = html.unescape(re.sub(r'<[^>]+>', ' ', h))
    t += ' ' + ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<span class="d58"[^>]*>[^<]*</span>', '', n['html']))) for n in s['notes'])
    TX[s['id']] = t; C.update(re.findall(r'[a-z]+', t.lower()))
SHORT = {'a', 'i', 'o'}
out = []
for uid, t in TX.items():
    toks = list(re.finditer(r"[A-Za-z]+", t))
    for k, m in enumerate(toks):
        w = m.group().lower()
        if V[w] == 0 and C[w] <= 2 and len(w) > 3:
            sp = [(w[:i], w[i:]) for i in range(1, len(w)) if (V[w[:i]] > 50 or w[:i] in SHORT) and V[w[i:]] > 50 and (len(w[:i]) > 1 or w[:i] in SHORT)]
            if sp: out.append({'unit': uid, 'kind': 'joined', 'text': m.group(), 'new': ' '.join(sp[0]), 'ctx': t[max(0, m.start() - 40):m.end() + 40]})
            else: out.append({'unit': uid, 'kind': 'unknown', 'text': m.group(), 'ctx': t[max(0, m.start() - 40):m.end() + 40]})
        if k + 1 < len(toks) and t[m.end():toks[k + 1].start()] == ' ':
            w2 = toks[k + 1].group().lower(); j = w + w2
            if V[j] >= 3 and (V[w] == 0 or V[w2] == 0 or (V[j] > 5 * max(1, min(V[w], V[w2])) and min(V[w], V[w2]) < 50)):
                out.append({'unit': uid, 'kind': 'split', 'text': m.group() + ' ' + toks[k + 1].group(), 'new': m.group() + toks[k + 1].group(),
                            'ctx': t[max(0, m.start() - 40):toks[k + 1].end() + 40], 'freq': [V[w], V[w2], V[j]]})
json.dump(out, open(os.path.join(D, 'slips.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(collections.Counter(o['kind'] for o in out))
for o in out:
    if o['kind'] != 'unknown': print(o['unit'], o['kind'], '|', o['text'], '→', o.get('new', ''), '|', o['ctx'].replace('\n', ' '), o.get('freq', ''))
