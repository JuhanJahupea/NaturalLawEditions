# check_collections.py: collections.json against catalogue.json (docs/FORMAT.md, Collections).
# Every id names an edition, no list repeats an id, and every edition is in exactly one tradition.
import collections, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
eds = {e['id'] for e in json.load(open(os.path.join(ROOT, 'catalogue.json')))['editions']}
C = json.load(open(os.path.join(ROOT, 'collections.json')))
bad, trad, ids = [], collections.Counter(), set()
for k in C['collections']:
    if k['id'] in ids: bad.append(f"collection id {k['id']} repeated")
    ids.add(k['id'])
    if k.get('kind') not in ('tradition', 'theme'): bad.append(f"{k['id']}: kind {k.get('kind')!r}")
    for f in ('label', 'description'):
        if not k.get(f): bad.append(f"{k['id']}: no {f}")
    if len(k['editions']) != len(set(k['editions'])): bad.append(f"{k['id']}: an edition listed twice")
    for e in k['editions']:
        if e not in eds: bad.append(f"{k['id']}: {e} is not an edition")
        if k.get('kind') == 'tradition': trad[e] += 1
bad += [f"{e}: in no tradition" for e in sorted(eds - set(trad))]
bad += [f"{e}: in {n} traditions" for e, n in sorted(trad.items()) if n > 1]
if bad: sys.exit('\n'.join(bad))
print(f"OK {len(C['collections'])} collections, {len(eds)} editions, each in one tradition")
