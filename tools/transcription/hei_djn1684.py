# hei_djn1684.py [rows.json ...]: which reuse rows of Heineccius, Elementa iuris naturae et gentium (Halle 1738), against Pufendorf,
# De iure naturae et gentium (the Latin of 1688), stand on a passage that Lund 1672 lacks: the 1684 changes layer of that edition
# (editions/pufendorf-de-jure-naturae-1688/layers/additions-1684.json; items "added in 1684", "§ added in 1684", "changed in 1684").
#  - Rows: the DJN pass (editions/heineccius-elementa-1738/passes/pufendorf-de-jure-naturae-1688.json), or the files named (the
#    candidates of tools/transcription/hei_shared.py --src DJN, work/j16/reuse_djn/rows_S.json). The source passage is placed in its
#    unit of the 1688 text by its wording (toUnit).
#  - A row stands on an addition when half of its source passage's letters or more lie in items of the layer; it touches one when
#    fewer do. Heineccius wrote after 1684: such a row shows only that he read the enlarged text (1684, 1688 or later), so the rows
#    get no mark. The script prints the counts and the rows.
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
ED, DJN = 'heineccius-elementa-1738', 'pufendorf-de-jure-naturae-1688'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', DJN, 'text.json')))['units']}
L = json.load(open(os.path.join(ROOT, 'editions', DJN, 'layers', 'additions-1684.json')))['items']
ADD = collections.defaultdict(list)
for it in L:
    if it['type'] in ('added in 1684', '§ added in 1684', 'changed in 1684'):
        for part, a, b in it.get('at', []): ADD[(it['unit'], part)].append((a, b, it['id'], it['type']))
files = sys.argv[1:] or [os.path.join(ROOT, 'editions', ED, 'passes', DJN + '.json')]
def rows_of(f):
    d = json.load(open(f)); return d['rows'] if isinstance(d, dict) else d
def stand(r):
    """(share of the source passage's letters in the layer's items, the item ids), or None if the passage is not found."""
    t = U.get(r.get('toUnit'), {}).get('text', ''); i = t.find(r['source'])
    if i < 0: return None
    a, b = i, i + len(r['source']); inside = set(); ids = []
    for x, y, iid, ty in ADD.get((r['toUnit'], 't'), []):
        if x < b and a < y: inside |= set(range(max(a, x), min(b, y))); ids.append(iid)
    letters = [k for k in range(a, b) if t[k].isalpha()]
    return (sum(1 for k in letters if k in inside) / max(1, len(letters)), ids)
for f in files:
    st = collections.Counter(); on = []
    for r in rows_of(f):
        s = stand(r)
        if s is None: st['source passage not placed'] += 1; continue
        share, ids = s
        st['on an addition' if share >= 0.5 else 'touches one' if ids else 'in Lund 1672'] += 1
        if ids: on.append((r.get('id', ''), r['unit'], r.get('toUnit'), r.get('step', 'S'), round(share, 2), ids, r['source'][:70]))
    print(os.path.relpath(f, ROOT), dict(st))
    for x in on: print('  ', *x)
