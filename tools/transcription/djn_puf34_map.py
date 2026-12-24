# djn_puf34_map.py: the map from the §§ of Barbeyrac's French (Le droit de la nature et des gens, 1734; texts/pufendorf-barbeyrac-1734)
# to the Latin units of pufendorf-de-jure-naturae-1688, and how the rows of the tables that point to Barbeyrac resolve
# -> work/djng/puf34_map.json. The map and the row rule are those of tools/transcription/djn_map.py, which tools/link_editions.py
# applies (python tools/link_editions.py --to pufendorf-barbeyrac-1734). This script only reports.
import sys, os, re, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
import djn_map
T = json.load(open(os.path.join(ROOT, 'editions', 'pufendorf-de-jure-naturae-1688', 'text.json'), encoding='utf-8'))
inv = {}; without = []
for u in T['units']:
    loci = djn_map.puf34(u['id'])
    for loc in loci: inv[loc] = u['id']
    if u['kind'] == 'section' and not loci and re.fullmatch(r'[IVX]+\.\d+\.[1-9]\d*', u['id']): without.append(u['id'])
def fid(loc):
    m = djn_map.LOCUS.fullmatch(loc); return '%s.%d.%s' % (m.group(1), djn_map._int(m.group(2)), m.group(3))
order = {u['id']: i for i, u in enumerate(T['units'])}
M = collections.OrderedDict((fid(loc), uid) for loc, uid in sorted(inv.items(), key=lambda x: (order[x[1]], x[0])))
per = collections.OrderedDict(); placed = []; refused = []
for f in sorted(glob.glob(os.path.join(ROOT, 'reuse', '*__pufendorf-barbeyrac-1734.json'))):
    tb = json.load(open(f, encoding='utf-8')); c = collections.Counter()
    for r in tb['rows']:
        loc, uid, why = djn_map.resolve(r)
        if uid and not djn_map.row(f, r, inv)[0]: uid, why = None, 'row on a heading unit of its own edition'
        if uid: c['linked'] += 1
        else: c['passage Barbeyrac took from De officio' if why.startswith('Barbeyrac took') else why] += 1
        if uid and loc != r['locus']: placed.append({'table': tb['from'], 'row': r['id'], 'locus': r['locus'], 'standsIn': loc, 'unit': uid})
        if not uid and loc: refused.append({'table': tb['from'], 'row': r['id'], 'locus': r['locus'], 'why': why})
    per[tb['from']] = dict(c, rows=len(tb['rows']))
out = {'format': 'nle-map/1', 'from': 'pufendorf-barbeyrac-1734', 'to': 'pufendorf-de-jure-naturae-1688',
       'description': "Barbeyrac's § (book.chapter.§ in the Latin edition's id form, from his printed numbers) -> the Latin unit, and how the rows "
                      "of the tables on Barbeyrac's French resolve (tools/transcription/djn_map.py; set in the tables by tools/link_editions.py).",
       'differ': {'%s.%d' % k: {str(f): '%s.%d.%d' % (k[0], k[1], l) for f, l in v.items()} for k, v in djn_map.FR.items()},
       'latinWithoutFrench': without, 'rowsByTable': per, 'placedInAnotherSection': placed, 'notLinkedWithSection': refused, 'map': M}
json.dump(out, open(os.path.join(WORK, 'djng', 'puf34_map.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(M), 'French §§ mapped; Latin without French', without)
for k, v in per.items(): print(k, v)
print(len(placed), 'rows placed in another §;', len(refused), 'rows with a § and no link')
