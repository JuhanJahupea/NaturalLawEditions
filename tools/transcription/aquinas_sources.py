# aquinas_sources.py: Thomas Aquinas, Summa theologiae, the questions Suárez's selections work through, from the Corpus
# Thomisticum (corpusthomisticum.org: the Leonine text, Rome 1891-1892, keyed by Roberto Busa SJ and revised by Enrique Alarcón),
# cut into segments for the reuse passes of the Suárez editions: one segment per article part (prooemium, arg., s. c., co., ad).
#   I-II qq. 90-97 (law), II-II qq. 1-16 (faith and unbelief), 34-43 (charity's opposites: war, strife, sedition), 57-60 (right,
#   justice, judgment).
# Fetches the pages into work/latlib/raw/aquinas/ (if missing) and writes work/latlib/aquinas.json. Not kept in the repository.
import html, json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
RAW = os.path.join(WORK, 'latlib', 'raw', 'aquinas'); os.makedirs(RAW, exist_ok=True)
BASE = 'https://www.corpusthomisticum.org/%s.html'
PAGES = ['sth2090', 'sth2093', 'sth2094', 'sth2095', 'sth3001', 'sth3034', 'sth3057']
for p in PAGES:
    f = os.path.join(RAW, p + '.html')
    if not os.path.exists(f): subprocess.run(['curl', '-s', '--max-time', '60', '-f', '-o', f, BASE % p], check=True); time.sleep(1)
seg = []
for p in PAGES:
    t = open(os.path.join(RAW, p + '.html'), encoding='latin-1').read()
    for m in re.finditer(r'<P TITLE="([^"]+)">(.*?)</P>', t, re.S | re.I):
        locus = m.group(1).strip()
        body = re.sub(r'<SPAN CLASS="ref">.*?</SPAN>', '', m.group(2), flags=re.S | re.I)
        body = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', body))).strip()
        if not body or not re.match(r'I+-II q\. \d+', locus): continue
        anchor = re.search(r'NAME="(\d+)"', m.group(2))
        seg.append({'src': 'STH', 'work': 'Summa theologiae ' + locus.split(' q.')[0], 'locus': 'ST ' + locus, 'text': body,
                    'url': BASE % p + ('#' + anchor.group(1) if anchor else '')})
for i, s in enumerate(seg): s['id'] = i
json.dump(seg, open(os.path.join(WORK, 'latlib', 'aquinas.json'), 'w'), ensure_ascii=False, indent=0)
import collections
print(len(seg), 'segments', dict(collections.Counter(s['work'] for s in seg)), sum(len(s['text']) for s in seg), 'characters')
print(seg[0]['locus'], seg[0]['text'][:120])
