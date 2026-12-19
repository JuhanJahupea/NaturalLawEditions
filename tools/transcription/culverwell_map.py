# culverwell_map.py: which archive.org image of the 1652 print (bim_..._culverwell-nathaniel_1652) holds each page of the TCP text.
# Words of each TCP page (long s as s, lower case, 5 letters or more) against the archive's hOCR text of each image; the best image
# within 4 of the running offset. Writes work/culverwell/pagemap.json {tcp page: image}.
import sys, os, re, json, gzip, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
from culverwell_gaps import pages
W = os.path.join(WORK, 'culverwell')
pi = json.load(gzip.open(os.path.join(W, 'arch_pageindex.json.gz')))
st = gzip.open(os.path.join(W, 'arch_searchtext.txt.gz')).read().decode('utf-8')
def words(t): return set(w for w in re.findall(r'[a-z]{5,}', t.lower().replace('ſ', 's')))
A = [words(st[p[0]:p[1]]) for p in pi]
M = {}; off = -1
for k, (pb, xml) in enumerate(pages()):
    tw = words(re.sub(r'<[^>]+>', ' ', xml))
    if len(tw) < 5: M[k] = k + off; continue
    cand = [(len(tw & A[n]) / len(tw), n) for n in range(max(0, k + off - 4), min(len(A), k + off + 5))]
    sc, n = max(cand)
    if sc > 0.3: off = n - k
    M[k] = k + off
print(collections.Counter(M[k] - k for k in M))
json.dump(M, open(os.path.join(W, 'pagemap.json'), 'w'))
