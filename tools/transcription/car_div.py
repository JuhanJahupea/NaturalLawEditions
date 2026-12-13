# car_div.py: the divergence layer of Carmichael's edition of Pufendorf's De officio (Edinburgh 1724): places where an observation
# of Carmichael rejects, corrects or qualifies what Pufendorf holds in the section it comments on. Pufendorf's text is the one
# Carmichael printed (the unit's text); the link goes to the same section of the first edition (pufendorf-de-officio-1673).
#   car_div.py screen <out dir> [units per batch, default 25]: every unit with observations (Pufendorf's preface and Libri I-II),
#     the section cut at 4000 characters and each observation at 3000 (LEAN_DIV_SCREEN_PROMPT_CAR.md). Writes <out>/in/dNNN.txt, .json.
#   car_div.py verify <screen dir> <out dir> [min confidence, default 0.5]: the flagged observations in batches of 10 for
#     LEAN_DIV_VERIFY_PROMPT_CAR.md, with the whole section and the whole observation.
#   car_div.py write <verify dir> <date> [--write]: the kept verdicts (confidence >= 0.5) ->
#     editions/carmichael-supplementa-1724/passes/divergences-pufendorf-de-officio-1673.json.
import sys, os, re, json, glob, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
from merge_find import find
ED = 'carmichael-supplementa-1724'; MODE = sys.argv[1]
UNITS = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']
U = {u['id']: u for u in UNITS}
ORDER = [u['id'] for u in UNITS]
OFF = {u['id'] for u in json.load(open(os.path.join(ROOT, 'editions', 'pufendorf-de-officio-1673', 'text.json')))['units']}
MAP = {'I.13.5': 'I.13.11'}   # the 1724 print numbers I.13 in 5 §§ against 11: its § V is § 11 of 1673; § IV holds §§ 4-10
def off_id(uid): return 'Praef' if uid.startswith('AP.') else MAP.get(uid, uid)
def wrap(lines):
    t = '\n'.join(lines)
    return '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in t.split('\n'))
cap = lambda t, n: t if len(t) <= n else t[:n] + ' [... cut]'
if MODE == 'screen':
    out = sys.argv[2]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 25; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    todo = [u for u in UNITS if u.get('notes') and u['div'] in ('AP', 'I', 'II')]
    for b in range(0, len(todo), per):
        name = 'd%03d' % (b // per); o = []; its = []
        for u in todo[b:b + per]:
            o.append('UNIT %s\nPUFENDORF (the section as Carmichael printed it):\n%s\nOBSERVATIONS:' % (u['id'], cap(u['text'], 4000)))
            for k, n in enumerate(u['notes']):
                o.append('[%s n%d] (%s) %s' % (u['id'], k, n['mark'], cap(n['text'], 3000))); its.append({'unit': u['id'], 'note': k})
            o.append('')
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'))
    print(len(todo), 'units', sum(len(u['notes']) for u in todo), 'observations;', (len(todo) + per - 1) // per, 'batches')
    sys.exit()
if MODE == 'verify':
    sd, out = sys.argv[2], sys.argv[3]; mc = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
    os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    V = [v for f in sorted(glob.glob(sd + '/out/d*.json')) for v in json.load(open(f))['items']]
    st = collections.Counter(v.get('relation') for v in V)
    flag = [v for v in V if v.get('relation') in ('diverges', 'partly') and float(v.get('confidence', 0)) >= mc and v.get('unit') in U]
    flag.sort(key=lambda v: (ORDER.index(v['unit']), v.get('note', 0)))
    for b in range(0, len(flag), 10):
        name = 'v%03d' % (b // 10); o = []; its = []
        for v in flag[b:b + 10]:
            u = U[v['unit']]; k = int(re.sub(r'\D', '', str(v['note'])) or 0); n = u['notes'][k]
            o.append('ITEM %s n%d\nPUFENDORF %s (the section as Carmichael printed it):\n%s\nOBSERVATION n%d (%s):\n%s' % (u['id'], k, u['id'], cap(u['text'], 15000), k, n['mark'], cap(n['text'], 15000)))
            o.append('FIRST READER (check it; do not trust it): question: %s | relation: %s\nPufendorf: %s\nCarmichael: %s\n' % (
                v.get('question', ''), v.get('relation', ''), v.get('pufendorf_answer', ''), v.get('carmichael_answer', '')))
            its.append({'unit': u['id'], 'note': k, 'screen': v})
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print('screened', len(V), dict(st), ';', len(flag), 'flagged;', (len(flag) + 9) // 10, 'batches')
    sys.exit()
vd, DATE = sys.argv[2:4]
ins = {(it['unit'], it['note']): it for f in sorted(glob.glob(vd + '/in/v*.json')) for it in json.load(open(f))}
items, fails, seen = [], collections.Counter(), set()
for f in sorted(glob.glob(vd + '/out/v*.json')):
    for v in json.load(open(f))['items']:
        if v.get('verdict') != 'keep': fails['rejected'] += 1; continue
        if float(v.get('confidence', 0)) < 0.5: fails['below 0.5'] += 1; continue
        key = (v.get('unit'), int(re.sub(r'\D', '', str(v.get('note', ''))) or 0))
        if key not in ins or key in seen: fails['unknown or repeated item'] += 1; continue
        seen.add(key); u = U[key[0]]; n = u['notes'][key[1]]
        a = find(n['text'], v.get('carmichael_passage', '')); b = find(u['text'], v.get('source_passage', ''))
        if not a: fails['Carmichael passage'] += 1; continue
        if not b: fails['Pufendorf passage'] += 1; continue
        oid = off_id(u['id'])
        if oid not in OFF: fails['no 1673 section'] += 1; continue
        items.append({'unit': u['id'], 'text': 'pufendorf-de-officio-1673', 'locus': 'De officio, %s' % oid, 'sourceId': 'OFF73.%s' % oid,
                      'relation': v['relation'], 'severity': int(v['severity']), 'question': (v.get('question') or ins[key]['screen'].get('question', '')).strip(),
                      'comment': v['comment'].strip(), 'passage': n['text'][a[0]:a[1]], 'sourcePassage': u['text'][b[0]:b[1]],
                      'confidence': round(float(v['confidence']), 2), 'family': 'P',
                      'links': [['De officio %s' % oid, '?ed=pufendorf-de-officio-1673#%s' % oid]]})
order = {uid: i for i, uid in enumerate(ORDER)}
items.sort(key=lambda d: (order[d['unit']], -d['severity']))
print(len(items), 'items in', len({d['unit'] for d in items}), 'units', dict(collections.Counter(d['relation'] for d in items)),
      'severity', dict(collections.Counter(d['severity'] for d in items)), 'dropped', dict(fails))
if '--write' in sys.argv:
    P = {'format': 'nle-pass/1', 'edition': ED, 'text': 'pufendorf-de-officio-1673', 'date': DATE,
         'source': "Pufendorf's text as Carmichael printed it (1724), linked to the same section of the first edition (Lund 1673; the collection's edition pufendorf-de-officio-1673): every observation of Carmichael screened by Claude Sonnet against the section it comments on, the flagged ones kept or rejected by Claude Opus (tools/transcription/car_div.py)",
         'items': items}
    json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-pufendorf-de-officio-1673.json'), 'w'), ensure_ascii=False, indent=1)
    print('written')
