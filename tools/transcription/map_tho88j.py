# map_tho88j.py: each scan of the base copy of Thomasius 1688 (THO88, BSB Ph.u. 503) mapped to the image of the same page in the
# check copy (THO88J1-3, BSB 999/Jur.202, three volumes) by the overlap of their OCR word sets (work/scans/ocr). Writes
# work/tho/jmap.json: {"<scan>": ["J1", <canvas>, <score>]}; a score under 0.35 is left out (the title of Liber II, which the check copy lacks, scores 0.26 against that of Liber III). The second readers use it on
# pages damaged in the base copy.
import os, re, json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
W = lambda t: {w for w in re.findall(r'[a-zA-ZſæœÆŒ]{4,}', t.lower().replace('ſ', 's'))}
def ocr(v):
    d = WORK + '/scans/ocr/' + v; out = {}
    for f in os.listdir(d):
        out[int(f[:4])] = W(open(os.path.join(d, f), encoding='utf-8', errors='ignore').read())
    return out
A = ocr('THO88'); J = {v: ocr('THO88' + v) for v in ('J1', 'J2', 'J3')}
res = {}; low = []
for s, a in sorted(A.items()):
    if len(a) < 15: continue
    best = (0, None, None)
    for v, d in J.items():
        for c, b in d.items():
            if not b: continue
            sc = len(a & b) / len(a | b)
            if sc > best[0]: best = (sc, v, c)
    if best[0] >= 0.35: res[s] = [best[1], best[2], round(best[0], 2)]
    else: low.append((s, round(best[0], 2)))
json.dump(res, open(WORK + '/tho/jmap.json', 'w'), indent=0)
print('mapped %d of %d; low %d %s' % (len(res), len(A), len(low), low[:30]))
