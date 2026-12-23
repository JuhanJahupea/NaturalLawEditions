# pei_qc.py [VOL] [--json out]: checks of the PEI82 page files (work/pufendorf_einleitung/tr/<VOL>/, default PEI82: the DTA
# text converted by pei_dta.py; PEI82V: a vision transcription by TRANSCRIBE_PROMPT_PEI82.md) against archive.org's djvu OCR of
# two other copies: the Passau copy of 1682 (11343463bsb) and the Augsburg copy of the "zum andernmal gedruckt und verbessert"
# edition of 1684 (11246842bsb), both in work/pufendorf_einleitung/ocr/. For each text page (pp. 1-895, scan = page + 30) the
# share of its 8-letter sequences (every 4th; long s, u/v, i/j, r rotunda folded) found in the OCR of the best leaf of the
# window page + 24 ... page + 31. Prints the median and the lowest pages for each copy; the pages where the 1684 OCR falls far
# below the 1682 OCR (a screen for the 1684 revision); and, for PEI82V, the pages that differ from PEI82 most.
import os, sys, re, json, glob, html, statistics, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'pufendorf_einleitung')
VOL = next((a for a in sys.argv[1:] if not a.startswith('--') and not a.endswith('.json')), 'PEI82')
def fold(s):
    s = re.sub(r'<<[^>]*>>|<[^<>\n]{0,20}>|\[[^\[\]\n]{0,40}\]', '', s); out = []
    for ch in unicodedata.normalize('NFD', s.lower()):
        c = {'ſ': 's', 'f': 's', 'v': 'u', 'j': 'i', 'ꝛ': 'r'}.get(ch, ch)
        if 'a' <= c <= 'z': out.append(c)
    return ''.join(out)
def ocr(item):
    X = open(os.path.join(W, 'ocr', item + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    return [fold(html.unescape(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', o)))) for o in re.split(r'<OBJECT ', X)[1:]]
def share(a, b):
    if len(a) < 300: return None
    S = {b[i:i + 8] for i in range(len(b) - 7)}
    M = [a[i:i + 8] for i in range(0, len(a) - 7, 4)]
    return sum(m in S for m in M) / len(M)
P = {}
for f in sorted(glob.glob(os.path.join(W, 'tr', VOL, 's*.json'))):
    p = json.load(open(f)); P[int(p['scan'])] = p
O82, O84 = ocr('11343463bsb'), ocr('11246842bsb')
res = {}
for s, p in P.items():
    if p.get('kind') != 'text': continue
    page = s - 30
    t = fold(p.get('body', '') + ' ' + ' '.join(m['text'] for m in p.get('margin', [])))
    r = {}
    for name, O in (('1682', O82), ('1684', O84)):
        best = max(((share(t, O[l]) or 0, l) for l in range(page + 24, page + 32) if 0 <= l < len(O)), default=(0, None))
        r[name] = (round(best[0], 3), best[1])
    res[s] = r
for name in ('1682', '1684'):
    v = sorted((r[name][0], s) for s, r in res.items())
    print('%s %s OCR: %d pages, median %.2f; lowest %s' % (VOL, name, len(v), statistics.median(x for x, _ in v), v[:12]))
drop = sorted((r['1684'][0] - r['1682'][0], s, r['1682'][0], r['1684'][0]) for s, r in res.items() if r['1682'][0] >= 0.6)
print('pages where the 1684 OCR falls 0.3 or more below the 1682 OCR:', [(s, a, b) for d, s, a, b in drop if d <= -0.3])
if VOL != 'PEI82':
    import difflib
    rows = []
    for s, p in P.items():
        f = os.path.join(W, 'tr', 'PEI82', 's%04d.json' % s)
        if not os.path.exists(f): continue
        q = json.load(open(f)); a, b = p.get('body', '').split('\n'), q.get('body', '').split('\n')
        sm = difflib.SequenceMatcher(None, ''.join(b), ''.join(a), autojunk=False)
        rows.append((round(sm.ratio(), 4), s, sum(1 for x, y in zip(a, b) if x != y)))
    print('%s against PEI82 (character ratio of the bodies, lines that differ):' % VOL, sorted(rows)[:20])
if '--json' in sys.argv:
    json.dump(res, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=0)
