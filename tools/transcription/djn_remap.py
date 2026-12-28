# djn_remap.py OLD_TEXT [--write]: carry the offsets ("at") of the reuse rows and divergence items of the passes of Pufendorf, De jure
# naturae et gentium (1688) (editions/pufendorf-de-jure-naturae-1688/passes/*.json) over a change of the Latin text, as
# djn_fr_remap.py does for the English layer: each offset is mapped through a character diff of the old and the new unit text
# (OLD_TEXT: a copy of text.json before the change). A row whose passage no longer stands at its offsets is reported and left as
# it was. Used for the marks of doubt settled on 2026-12-28 (djn_data.py, DOUBTS), which change five units by a letter or two;
# rerunning djn_shared.py would also pick up the changes of the other editions since. Without --write it only counts.
import difflib, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
ED = 'pufendorf-de-jure-naturae-1688'
A = {u['id']: u.get('text', '') for u in json.load(open(sys.argv[1]))['units']}
B = {u['id']: u.get('text', '') for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
OPS = {k: difflib.SequenceMatcher(None, A[k], B[k], autojunk=False).get_opcodes() for k in B if k in A and A[k] != B[k]}


def m(ops, p, end, n):
    for op, i1, i2, j1, j2 in ops:
        if i1 <= p < i2 or (p == i2 and op == 'equal' and end):
            return j1 + (p - i1) if op == 'equal' else (j2 if end else j1)
    return n


moved = bad = 0
for fn in sorted(glob.glob(os.path.join(ROOT, 'editions', ED, 'passes', '*.json'))):
    P = json.load(open(fn)); n = 0
    for r in P.get('rows', []) + P.get('items', []):
        u = r.get('unit')
        if u not in OPS or not r.get('at'): continue
        at = [[p, m(OPS[u], s, False, len(B[u])), m(OPS[u], e, True, len(B[u]))] if p == 't' else [p, s, e] for p, s, e in r['at']]
        if at == r['at']: continue
        if 'passage' in r and r['passage'] != ' || '.join(B[u][s:e] for p, s, e in at if p == 't'):
            print('passage changed, left:', os.path.basename(fn), r.get('id'), u); bad += 1; continue
        r['at'] = at; n += 1
    if n:
        moved += n; print(os.path.basename(fn), n, 'carried over')
        if '--write' in sys.argv:
            with open(fn, 'w', encoding='utf-8') as f: json.dump(P, f, ensure_ascii=False, indent=1); f.write('\n')
print(moved, 'carried over,', bad, 'left', '' if '--write' in sys.argv else '(dry run)')
