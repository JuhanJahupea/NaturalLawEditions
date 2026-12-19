# culverwell_tounit.py: after tools/link_editions.py, give the rows of Culverwell's tables against the collection's editions
# back the unit their pass names (the shared-word pass found the source unit itself; link_editions.py re-points a row
# whose words stand in several units).
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
ED = 'culverwell-light-of-nature-1652'
for t in ('suarez-de-legibus-1612', 'grotius-de-jure-belli-1646'):
    P = {r['id']: r for r in json.load(open(os.path.join(ROOT, 'editions', ED, 'passes', t + '.json')))['rows']}
    p = os.path.join(ROOT, 'reuse', '%s__%s.json' % (ED, t)); T = json.load(open(p)); n = 0
    for r in T['rows']:
        want = P.get(r['id'], {}).get('toUnit')
        if want and r.get('toUnit') != want: r['toUnit'] = want; n += 1
    if n: open(p, 'w').write(json.dumps(T, ensure_ascii=False, separators=(',', ':')) + '\n')
    print(t, n, 'rows given back their unit')
