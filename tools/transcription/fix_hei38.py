# fix_hei38.py [--write]: corrections to the page files of Heineccius, Elementa iuris naturae et gentium (Halle 1738;
# work/tr/HEI38). Without --write it lists them. A correction already made is skipped.
#  - § markers: where the reader's number breaks the sequence of the book and the value of the printed numeral on the next
#    line continues it, the numeral's value ("§. LXXXXVII." is 97: the readers misvalued some long additive numerals).
#    Other breaks are listed, not changed.
#  - Greek: a final sigma inside a word is the στ ligature ("ἀποςραφῆναι" → "ἀποστραφῆναι").
#  - "sſ" for "ſſ".
#  - Leaves the Getty scan holds twice (REPEAT): the second scan gets repeat_of and is not read.
#  - FIXES: single corrections, each with its reason.
import os, re, sys, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
WRITE = '--write' in sys.argv
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500}
def rom(s): return sum(ROM[c] * (-1 if i + 1 < len(s) and ROM[s[i + 1]] > ROM[c] else 1) for i, c in enumerate(s))
REPEAT = {234: 232, 235: 233}   # pp. 198-199 scanned twice
FIXES = [   # (scan, field, old, new, why)
]
P = {int(os.path.basename(f)[1:5]): json.load(open(f)) for f in sorted(glob.glob(WORK + '/tr/HEI38/s*.json'))}
counts = collections.Counter(); log = []; changed = set()
prev = 0
for s, p in P.items():
    b0 = p.get('body', ''); L = b0.split('\n')
    if p.get('repeat_of') or s in REPEAT: continue
    for i, ln in enumerate(L[:-1]):
        if ln.startswith('<<LIBER'): prev = 0
        m = re.match(r'<<§ (\d+)>>$', ln.strip()); r = re.match(r'§\.?\s*([IVXLCDG]+)\s*\.?', L[i + 1].strip().replace(' ', ''))
        if not m: continue
        n = int(m.group(1)); v = rom(r.group(1).replace('G', 'C')) if r else None
        if n == prev and i == 0: continue   # a § printed again at the top of a page
        if n != prev + 1 and v == prev + 1: L[i] = '<<§ %d>>' % v; counts['§ marker'] += 1; log.append((s, '§', n, '->', v)); n = v
        elif n != prev + 1: log.append((s, '§ out of sequence', prev, n, 'numeral', v))
        prev = n
    b = '\n'.join(L)
    b = re.sub(r'ς(?=[α-ωἀ-῾])', 'στ', b)
    b = b.replace('sſ', 'ſſ')
    if b != b0:
        counts['Greek στ'] += len(re.findall(r'ς(?=[α-ωἀ-῾])', b0)); counts['sſ'] += b0.count('sſ')
        p['body'] = b; changed.add(s)
for s, o in REPEAT.items():
    if s in P and P[s].get('repeat_of') != o: P[s]['repeat_of'] = o; changed.add(s); counts['repeat'] += 1
for scan, field, old, new, why in FIXES:
    p = P[scan]; v = p.get(field, '')
    if old not in v or (old in new and new in v): log.append((scan, 'skip', repr(old)[:40])); continue
    p[field] = v.replace(old, new, 1); changed.add(scan); counts['single'] += 1; log.append((scan, why[:80], repr(old)[:40], '->', repr(new)[:40]))
for x in log: print(*x)
print(dict(counts), len(changed), 'pages changed', '' if WRITE else '(not written)')
if WRITE:
    for s in changed: json.dump(P[s], open(WORK + '/tr/HEI38/s%04d.json' % s, 'w'), ensure_ascii=False)
