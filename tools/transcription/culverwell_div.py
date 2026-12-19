# culverwell_div.py: the divergence layer of Culverwell's Discourse of the Light of Nature (1652): where Suárez (De legibus, 1612),
# Grotius (De iure belli ac pacis, 1646 text) or Aquinas (Summa theologiae I-II qq. 90-97) answer a question of the Discourse
# differently. No separate screen: the pairs are
#   - the pairs the parallel reader marked partly or diverges (<parallel dir>/flags.json, tools/transcription/culverwell_suarez.py);
#   - every pair of a Culverwell unit and a Grotius section or Aquinas article that a reuse row links (the passes), and the Grotius
#     sections Culverwell names without a row (NAMED below).
#   culverwell_div.py verify <parallel dir> <out dir>: batches of 8 for LEAN_DIV_VERIFY_PROMPT_CULVERWELL.md (Claude Opus), each with
#     the whole Culverwell unit and the whole source segment (cut at 15000 characters).
#   culverwell_div.py write <verify dir> <date> [--write]: the kept verdicts (confidence >= 0.5) ->
#     editions/culverwell-light-of-nature-1652/passes/divergences-<text id>.json.
import sys, os, re, json, glob, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
ED = 'culverwell-light-of-nature-1652'; MODE = sys.argv[1]
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
TID = {'LEG': 'suarez-de-legibus-1612', 'JBP': 'grotius-de-jure-belli-1646', 'STH': 'aquinas-summa-latin'}
NAME = {'LEG': 'Suárez, De legibus (Coimbra 1612)', 'JBP': 'Grotius, De iure belli ac pacis (Amsterdam 1646)', 'STH': 'Aquinas, Summa theologiae (Leonine text)'}
TITLE = {'LEG': 'De legibus', 'JBP': 'De iure belli ac pacis', 'STH': 'Summa theologiae'}
FAM = {'LEG': 'U', 'JBP': 'G', 'STH': 'T'}
# Grotius named in the Discourse where no reuse row links the place: VII.20 quotes the definition of ius gentium (JBP I.1.14);
# X.2 and X.21 the proof of natural law from the consent of nations (JBP I.1.12)
NAMED = [('VII.20', 'JBP:I.1.14'), ('X.2', 'JBP:I.1.12'), ('X.21', 'JBP:I.1.12')]
SEG = {}
for s in json.load(open(os.path.join(WORK, 'latlib', 'aquinas.json'))):
    m = re.match(r'ST (I+-II q\. \d+ a\. \d+) (.*)', s['locus'])
    if not m or not re.match(r'I-II q\. 9[0-7] ', m.group(1)): continue
    k = 'STH:' + m.group(1); SEG.setdefault(k, {'src': 'STH', 'locus': m.group(1), 'unit': '', 'url': s['url'], 'text': ''})
    SEG[k]['text'] += ('[%s] %s ' % (m.group(2), s['text']))
for k in ('LEG', 'JBP'):
    for u in json.load(open(os.path.join(ROOT, 'editions', TID[k], 'text.json')))['units']:
        if u.get('text') and u['kind'] == 'section':
            SEG['%s:%s' % (k, u['id'])] = {'src': k, 'locus': u['id'], 'unit': u['id'],
                                           'text': u['text'] + ''.join('\n[note %s] %s' % (x.get('mark', ''), x['text']) for x in u.get('notes', []))}
cap = lambda t, n: t if len(t) <= n else t[:n] + ' [... cut]'
def wrap(out): return '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
ORDER = list(U)

if MODE == 'verify':
    pd, out = sys.argv[2:4]; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    items, seen = [], set()
    for f in json.load(open(os.path.join(pd, 'flags.json'))):
        key = (f['unit'], f['source_ref'])
        if key[1] in SEG and key not in seen: seen.add(key); items.append({'unit': key[0], 'source_ref': key[1], 'screen': f['screen']})
    for k in ('JBP', 'STH'):
        for r in json.load(open(os.path.join(ROOT, 'editions', ED, 'passes', TID[k] + '.json')))['rows']:
            ref = '%s:%s' % (k, r['toUnit'] if k == 'JBP' else re.sub(r'^ST (I+-II q\. \d+ a\. \d+).*', r'\1', r['locus']))
            if ref in SEG and (r['unit'], ref) not in seen: seen.add((r['unit'], ref)); items.append({'unit': r['unit'], 'source_ref': ref, 'screen': {'row': r['label']}})
    for uid, ref in NAMED:
        if (uid, ref) not in seen: seen.add((uid, ref)); items.append({'unit': uid, 'source_ref': ref, 'screen': {'row': 'named'}})
    order = {u: i for i, u in enumerate(ORDER)}; items.sort(key=lambda it: (order[it['unit']], it['source_ref']))
    for b in range(0, len(items), 8):
        its = items[b:b + 8]; name = 'v%03d' % (b // 8); o = []
        for k, it in enumerate(its):
            s = SEG[it['source_ref']]; sc = it['screen']
            o.append('=============== ITEM %d: %s × %s ===============\nCULVERWELL, A DISCOURSE OF THE LIGHT OF NATURE (London 1652), chapter %s, the unit:\n%s\n' %
                     (k + 1, it['unit'], it['source_ref'], U[it['unit']]['div'], cap(U[it['unit']]['text'], 15000)))
            o.append('--- SEGMENT %s ---\n[%s, %s]\n%s\n' % (it['source_ref'], NAME[s['src']], s['locus'], cap(s['text'], 15000)))
            if 'row' in sc:
                o.append('FIRST READER: none. The pair comes from %s.\n' % ('a quotation of the source in the unit (%s)' % sc['row'] if sc['row'] != 'named' else 'Culverwell naming the source'))
            else:
                o.append('FIRST READER (check it; do not trust it): question: %s | relation: %s\nCulverwell: %s\nSuárez: %s\n' % (
                    sc.get('question', ''), sc.get('relation', ''), sc.get('culverwell_answer', ''), sc.get('source_answer', '')))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(len(items), 'pairs', dict(collections.Counter(it['source_ref'].split(':')[0] for it in items)), ';', (len(items) + 7) // 8, 'batches')
    sys.exit()

vd, DATE = sys.argv[2:4]
def links(key):
    s = SEG[key]
    if s['src'] == 'STH': return [['Corpus Thomisticum, %s' % s['locus'], s['url']]]
    return [['%s %s' % (TITLE[s['src']], s['locus']), '?ed=%s#%s' % (TID[s['src']], s['unit'])]]
ins = {(it['unit'], it['source_ref']): it for f in sorted(glob.glob(vd + '/in/v*.json')) for it in json.load(open(f))}
items, fails, seen = [], collections.Counter(), set()
for f in sorted(glob.glob(vd + '/out/v*.json')):
    for v in json.load(open(f))['items']:
        if v.get('verdict') != 'keep': fails['rejected'] += 1; continue
        if float(v.get('confidence', 0)) < 0.5: fails['below 0.5'] += 1; continue
        key = (v.get('unit'), v.get('source_ref'))
        if key not in ins or key in seen: fails['unknown or repeated pair'] += 1; continue
        seen.add(key); u = U[key[0]]; s = SEG[key[1]]
        a = find(u['text'], v.get('culverwell_passage', '')); b = find(s['text'], v.get('source_passage', ''))
        if not a: fails['Culverwell passage'] += 1; continue
        if not b: fails['source passage'] += 1; continue
        k = s['src']
        items.append({'unit': u['id'], 'text': TID[k], 'locus': '%s, %s' % (TITLE[k], s['locus']), 'sourceId': key[1].replace(':', '.', 1),
                      'relation': v['relation'], 'severity': int(v['severity']), 'question': (v.get('question') or '').strip(),
                      'comment': v['comment'].strip(), 'passage': u['text'][a[0]:a[1]], 'sourcePassage': s['text'][b[0]:b[1]],
                      'confidence': round(float(v['confidence']), 2), 'family': FAM[k], 'links': links(key[1])})
order = {uid: i for i, uid in enumerate(ORDER)}
items.sort(key=lambda d: (order[d['unit']], -d['severity']))
print(len(items), 'items', dict(collections.Counter(d['relation'] for d in items)), 'severity', dict(collections.Counter(d['severity'] for d in items)),
      'by source', dict(collections.Counter(d['text'] for d in items)), 'dropped', dict(fails))
if '--write' in sys.argv:
    SRC = {'LEG': "Suárez, De legibus (Coimbra 1612), the collection's Latin edition: the pairs the parallel reader (Claude Sonnet) marked partly or diverges",
           'JBP': "Grotius, De iure belli ac pacis (Amsterdam 1646), the collection's Latin edition: every place Culverwell quotes or names",
           'STH': "Aquinas, Summa theologiae, the Leonine text (Corpus Thomisticum), by article: every article Culverwell quotes"}
    for k in TID:
        fn = os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-%s.json' % TID[k])
        its = [d for d in items if d['text'] == TID[k]]
        if not its:
            if os.path.exists(fn): os.remove(fn)
            continue
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': TID[k], 'date': DATE, 'source': '%s; kept or rejected by Claude Opus' % SRC[k], 'items': its}
        json.dump(P, open(fn, 'w'), ensure_ascii=False, indent=1)
    print('written')
