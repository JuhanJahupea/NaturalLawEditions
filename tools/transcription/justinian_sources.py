# justinian_sources.py: the Corpus iuris civilis of The Latin Library (thelatinlibrary.com/justinian.html) cut into segments for the
# reuse passes of Grotius's De jure praedae and Mare liberum: the Digest by lex (D. 41.1.3, all its paragraphs), the Institutes by
# paragraph (Inst. 2.1.5; pr. = the paragraph before the first numbered one), the Codex by lex (C. 8.13.1, without the subscription).
# Fetches the 67 pages into work/latlib/raw/justinian/ (if missing) and writes work/latlib/justinian.json. Not kept in the repository.
import collections, html, json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
RAW = os.path.join(WORK, 'latlib', 'raw', 'justinian'); os.makedirs(RAW, exist_ok=True)
BASE = 'https://www.thelatinlibrary.com/justinian/%s.shtml'
PAGES = ['digest%d' % k for k in range(1, 51)] + ['institutes.proem'] + ['institutes%d' % k for k in range(1, 5)] + ['codex%d' % k for k in range(1, 13)]
for p in PAGES:
    f = os.path.join(RAW, p + '.shtml')
    if not os.path.exists(f): subprocess.run(['curl', '-s', '--max-time', '60', '-f', '-o', f, BASE % p], check=True); time.sleep(1)
def plain(f):
    t = open(os.path.join(RAW, f + '.shtml'), encoding='latin-1').read()
    t = re.sub(r'(?i)<br\s*/?>|</p>|<p[^>]*>', '\n', t)
    return html.unescape(re.sub(r'<[^>]+>', '', t)).replace('\xa0', ' ')
seg = []
ROMAN = {v: k for k, v in enumerate('I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV XXV XXVI XXVII XXVIII XXIX XXX'.split(), 1)}
for k in range(1, 51):
    t = plain('digest%d' % k); lex = collections.OrderedDict()
    for m in re.finditer(r'^Dig\. (\d+)\.(\d+)\.(\d+)(?:pr\.|\.\d+)?\s*\n\s*([^\n]*)\n(.*?)(?=^Dig\. \d|\Z)', t, re.S | re.M):
        key = '%s.%s.%s' % m.group(1, 2, 3)
        body = re.sub(r'\s+', ' ', m.group(5)).strip()
        if body: lex.setdefault(key, []).append(body)
    for key, parts in lex.items():
        seg.append({'src': 'DIG', 'work': 'Digest', 'locus': 'D. ' + key, 'text': ' '.join(parts), 'url': BASE % ('digest%d' % k)})
for name, b in [('institutes.proem', 0)] + [('institutes%d' % k, k) for k in range(1, 5)]:
    t = plain(name)
    if b == 0:
        body = re.sub(r'\s+', ' ', t[t.find('IN NOMINE'):] if 'IN NOMINE' in t else t).strip()
        seg.append({'src': 'INST', 'work': 'Institutes', 'locus': 'Inst. prooem.', 'text': body[:6000], 'url': BASE % name}); continue
    for m in re.finditer(r'LIB\. ([IVX]+), TIT\. ([IVXL]+)\.\s*\n(.*?)(?=LIB\. [IVX]+, TIT\.|\Z)', t, re.S):
        tit = ROMAN.get(m.group(2), 0)
        paras = [re.sub(r'\s+', ' ', x).strip() for x in m.group(3).split('\n\n')]
        paras = [x for x in paras if x and not re.fullmatch(r'[A-Z .,]+', x) and 'The Latin Library' not in x and x != 'Justinian']
        for n, x in enumerate(paras):
            seg.append({'src': 'INST', 'work': 'Institutes', 'locus': 'Inst. %d.%d.%s' % (b, tit, 'pr' if n == 0 else n), 'text': x, 'url': BASE % name})
for k in range(1, 13):
    t = plain('codex%d' % k); lex = collections.OrderedDict()
    for m in re.finditer(r'^CJ\.(\d+)\.(\d+)\.(\d+)(?:pr\.|\.\d+)?:[^\n]*\n(.*?)(?=^CJ\.\d+\.\d+\.\d+|\Z)', t, re.S | re.M):
        key = '%s.%s.%s' % m.group(1, 2, 3)
        body = re.sub(r'\s+', ' ', re.sub(r'\*[^*]*\*\s*<[^>]*>?', '', m.group(4))).strip()
        body = re.sub(r'\s*\*.*$', '', body)
        if body: lex.setdefault(key, []).append(body)
    for key, parts in lex.items():
        seg.append({'src': 'COD', 'work': 'Codex', 'locus': 'C. ' + key, 'text': ' '.join(parts), 'url': BASE % ('codex%d' % k)})
for i, s in enumerate(seg): s['id'] = i
json.dump(seg, open(os.path.join(WORK, 'latlib', 'justinian.json'), 'w'), ensure_ascii=False)
print(len(seg), dict(collections.Counter(s['src'] for s in seg)), 'chars', sum(len(s['text']) for s in seg))
for s in seg[:1] + [x for x in seg if x['locus'] in ('D. 41.1.3', 'Inst. 2.1.1', 'C. 8.13.1')]: print(s['locus'], s['text'][:150])
