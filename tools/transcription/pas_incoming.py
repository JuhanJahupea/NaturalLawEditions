# pas_incoming.py <date>: move the System's rows on the Essay on the Passions from the archive.org OCR of 1730
# (editions/hutcheson-system-1755/passes/hutcheson-passions-1730.json) to the hutcheson-passions-1728 edition
# (passes/hutcheson-passions-1728.json). The edition of 1730 is the sheets of London 1728 with a new title page: the pages are
# the same. Each row's OCR source is found again in the units of its page or the page before (s and f as one letter, word
# alignment); the row takes the unit (toUnit), the edition's words for the source, and the unit as its locus. The row's link to
# the archive.org page of 1730 stays. Burlamaqui 1747's rows on the 1730 text are not moved.
import difflib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

DATE = sys.argv[1]
SYS, OLD, NEW = 'hutcheson-system-1755', 'hutcheson-passions-1730', 'hutcheson-passions-1728'
src_path = os.path.join(ROOT, 'editions', SYS, 'passes', OLD + '.json')
out_path = os.path.join(ROOT, 'editions', SYS, 'passes', NEW + '.json')
P = json.load(open(src_path if os.path.exists(src_path) else out_path, encoding='utf-8'))
units = json.load(open(os.path.join(ROOT, 'editions', NEW, 'text.json'), encoding='utf-8'))['units']
RN = {r: i for i, r in enumerate('i ii iii iv v vi vii viii ix x xi xii xiii xiv xv xvi xvii xviii xix xx xxi xxii xxiii xxiv'.split(), 1)}


def norm(w): return w.lower().replace('ſ', 's').replace('s', 'f')


def toks(t): return [(m.start(), m.end(), norm(m.group())) for m in re.finditer(r"[A-Za-zſ]+", t)]


def pnum(p):
    p = p.lower()
    return ('r', RN[p]) if p in RN else ('a', int(p))


def unit_pages(u):
    return {pnum(p['printed']) for p in u.get('pages', []) if p.get('printed')}


done = []
for r in P['rows']:
    loc = r.get('page', '').split('.p')[-1] if r.get('page') else re.match(r'p\. (\w+)$', r['locus']).group(1)
    k, n = pnum(loc)
    cand = [u for u in units if (k, n) in unit_pages(u) or (k, n - 1) in unit_pages(u)]
    src = [w for _, _, w in toks(r['source'])]
    best = (0, None)
    for u in cand:
        T = toks(u['text']); W = [w for _, _, w in T]; m = len(src)
        for i in range(0, max(1, len(W) - m + 1)):
            sc = difflib.SequenceMatcher(None, src, W[i:i + m]).ratio()
            if sc > best[0]: best = (sc, (u, T, i, m))
    sc, hit = best
    assert hit and sc >= 0.6, (r['id'], r['source'], sc, [u['id'] for u in cand])
    u, T, i, m = hit
    a, b = T[i][0], T[min(i + m, len(T)) - 1][1]
    r['toUnit'] = u['id']; r['source'] = u['text'][a:b]; r['locus'] = u['id']
    r['work'] = 'Hutcheson, Essay on the Passions (1728)'; r['page'] = 'HUT28.p' + loc
    done.append((r['id'], r['unit'], u['id'], round(sc, 2), r['source'][:60]))
P['text'] = NEW; P['date'] = DATE
P['textLayer'] = "The collection's edition hutcheson-passions-1728: Garrett's text of London 1728 (Liberty Fund 2002) from the OLL XML (editions/hutcheson-passions-1728/)."
P['table']['pass'] = 'editions/%s/passes/%s.json' % (SYS, NEW)
P['table']['description'] = ("Hutcheson's own earlier wording, from his Essay on the Nature and Conduct of the Passions and Affections (London 1728), in the System (1755). "
                             "status match: confidence >= 0.5; possible: 0.3-0.5. The rows were found against the archive.org OCR of the edition of 1730, the sheets of 1728 "
                             "with a new title page; their sources are given in the words of the hutcheson-passions-1728 edition and link to its units "
                             "(tools/transcription/pas_incoming.py, %s)." % DATE)
json.dump(P, open(out_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
if os.path.exists(src_path) and src_path != out_path: os.remove(src_path)
for d in done: print(*d)
