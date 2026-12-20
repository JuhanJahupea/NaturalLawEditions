# inq_incoming.py <date>: link the System's rows on the Inquiry (editions/hutcheson-system-1755/passes/hutcheson-inquiry-1726.json)
# to the units of the Inquiry edition. The rows were found against the archive.org OCR of 1726 (one segment a page; long s read
# as f). Each row's OCR source is found again in the units of its page (s and f as one letter, word alignment); the row takes the
# unit (toUnit), the edition's words for the source, and the unit as its locus. The row's link to the archive.org page stays.
# Burlamaqui 1747's four rows on the Inquiry are not relinked: its converter's input is not in this repository.
import difflib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

DATE = sys.argv[1]
SYS, INQ = 'hutcheson-system-1755', 'hutcheson-inquiry-1726'
pp = os.path.join(ROOT, 'editions', SYS, 'passes', INQ + '.json')
P = json.load(open(pp, encoding='utf-8'))
units = json.load(open(os.path.join(ROOT, 'editions', INQ, 'text.json'), encoding='utf-8'))['units']
FRONT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inq_front_leaves.json')))


def norm(w): return w.lower().replace('ſ', 's').replace('s', 'f')


def toks(t): return [(m.start(), m.end(), norm(m.group())) for m in re.finditer(r"[A-Za-zſ]+", t)]


def leaf_of(loc):
    m = re.match(r'leaf (\d+)$', loc)
    if m: return int(m.group(1))
    m = re.match(r'p\. (\d+)$', loc)
    return int(m.group(1)) + 33


def unit_leaves(u):
    out = set()
    for p in u.get('pages', []): out.add(p['leaf'])
    for b in u.get('pb', []): out.add(b[2] - 1)
    return out


done = []
for r in P['rows']:
    lf = leaf_of(r['locus'])
    cand = [u for u in units if lf in unit_leaves(u) or (lf - 1) in unit_leaves(u)]
    src = [w for _, _, w in toks(r['source'])]
    best = (0, None)
    for u in cand:
        T = toks(u['text']); W = [w for _, _, w in T]; n = len(src)
        for i in range(0, max(1, len(W) - n + 1)):
            sc = difflib.SequenceMatcher(None, src, W[i:i + n]).ratio()
            if sc > best[0]: best = (sc, (u, T, i, n))
    sc, hit = best
    assert hit and sc >= 0.6, (r['id'], r['source'], sc)
    u, T, i, n = hit
    a, b = T[i][0], T[min(i + n, len(T)) - 1][1]
    r['toUnit'] = u['id']; r['source'] = u['text'][a:b]; r['locus'] = u['id']
    done.append((r['id'], r['unit'], u['id'], round(sc, 2), r['source'][:60]))
P['date'] = DATE
P['textLayer'] = "The collection's edition hutcheson-inquiry-1726: Leidhold's text of London 1726 (Liberty Fund 2008) from the OLL XML (editions/hutcheson-inquiry-1726/)."
P['table']['description'] = P['table']['description'] + " The rows were found against the archive.org OCR of 1726; their sources are given in the words of the hutcheson-inquiry-1726 edition and link to its units (tools/transcription/inq_incoming.py, %s)." % DATE
json.dump(P, open(pp, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for d in done: print(*d)
