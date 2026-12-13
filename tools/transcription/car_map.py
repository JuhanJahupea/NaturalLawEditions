# car_map.py: for each scan of Carmichael's Pufendorf, Edinburgh 1724 (CAR24), the scans of the Basel reprint of 1739 (CAR39, the
# Marroquín copy) that hold the same text, by shared 6-letter sequences (long s and f, u and v folded; the transcription of
# the CAR24 page where it exists, else the PDF's text layer; for CAR39 the PDF's text layer). Writes <WORK>/car_map.json:
# {"<CAR24 scan>": [[CAR39 scan, share], ...]} with the pages that hold at least 15% of the best page's share, at most three.
import os, sys, json, re, glob, unicodedata
import pymupdf as fitz
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK


def fold(t):
    t = re.sub(r'<<[^>]+>>|<[^>]+>|\[[^\]]{0,40}\]', ' ', t)
    t = re.sub(r'-\s*\n\s*', '', t)
    t = unicodedata.normalize('NFD', t.lower().replace('æ', 'ae').replace('œ', 'oe'))
    t = ''.join(c for c in t if not unicodedata.combining(c))
    t = t.replace('ſ', 's').replace('f', 's').replace('v', 'u').replace('j', 'i')
    return re.sub(r'[^a-z]', '', t)


def grams(t, k=6): return {t[i:i + k] for i in range(len(t) - k + 1)}


def page_text(p): return p.get('body', '') + '\n' + '\n'.join(n['text'] for n in p.get('notes', []))


A = fitz.open(WORK + '/scans/pdf/CAR24.pdf'); B = fitz.open(WORK + '/scans/pdf/CAR39.pdf')
G39 = [grams(fold(pg.get_text())) for pg in B]
DF = {}
for g in G39:
    for x in g: DF[x] = DF.get(x, 0) + 1
out = {}
for i, pg in enumerate(A, 1):
    f = WORK + '/tr/CAR24/s%04d.json' % i
    t = page_text(json.load(open(f))) if os.path.exists(f) else pg.get_text()
    g = {x for x in grams(fold(t)) if DF.get(x, 0) <= 3}
    if len(g) < 30: continue
    sc = sorted(((len(g & h) / len(g), j + 1) for j, h in enumerate(G39)), reverse=True)
    best = sc[0][0]
    out[str(i)] = [[j, round(s, 3)] for s, j in sc[:3] if s >= 0.15 * best and s > 0.02]
json.dump(out, open(WORK + '/car_map.json', 'w'))
print(len(out), 'pages mapped; weak (best share < 0.1):', [k for k, v in out.items() if not v or v[0][1] < 0.1][:60])
