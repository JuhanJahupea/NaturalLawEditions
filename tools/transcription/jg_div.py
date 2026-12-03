# jg_div.py: the divergence layer of Wolff's Jus gentium (1749) against Grotius's De jure belli ac pacis (Barbeyrac's French, 1724).
#   jg_div.py screen <out dir> [units per batch]: screen batches (JG_DIV_SCREEN_PROMPT.md). Items: the §§ of Wolff with a Grotius
#     reuse row (match or possible). Candidates: the Grotius sections of the §'s own rows, then those of the §§ on each side; at
#     most 8, each cut at 3000 characters. Grotius's text only, as in the reuse pass (Wolff read the Latin; Barbeyrac's notes are
#     left out). Every section, whole: <work>/jg_reuse/segments.json.
#   jg_div.py verify <screen dir> <out dir>: the flagged pairs (same question, diverges or partly, confidence >= 0.5) in batches of 8
#     for JG_DIV_VERIFY_PROMPT.md, each with the whole section (cut at 15000 characters).
#   jg_div.py write <verify dir> <date> [--write]: the kept verdicts (confidence >= 0.5) ->
#     editions/wolff-jus-gentium-1749/passes/divergences-grotius-barbeyrac-1724.json (nle-pass/1, items of the comments layer).
import sys, os, re, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
ED = 'wolff-jus-gentium-1749'; MODE = sys.argv[1]
SEG = json.load(open(os.path.join(WORK, 'jg_reuse', 'segments.json'))); PAGES = json.load(open(os.path.join(WORK, 'jg_reuse', 'pages.json')))
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
ORDER = list(U)
cap = lambda t, n: t if len(t) <= n else t[:n] + ' [...]'

if MODE == 'screen':
    out = sys.argv[2]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 8; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    R = json.load(open(os.path.join(ROOT, 'reuse', '%s__grotius-barbeyrac-1724.json' % ED)))['rows']
    own = collections.defaultdict(list); lab = collections.defaultdict(list)
    for r in R:
        sid = 'GRO24:' + r['locus']
        if sid in SEG and sid not in own[r['unit']]: own[r['unit']].append(sid)
        lab[(r['unit'], sid)].append(r['label'])
    items = []
    for uid in ORDER:
        if uid not in own: continue
        i = ORDER.index(uid); cand = list(own[uid]); why = {c: 'own rows' for c in cand}
        for nb in (ORDER[i - 1] if i else None, ORDER[i + 1] if i + 1 < len(ORDER) else None):
            for c in own.get(nb, []):
                if c not in why: cand.append(c); why[c] = 'rows of a neighbouring §'
        cand = cand[:8]; u = U[uid]
        items.append({'wolff_id': uid, 'wolff_margin': u.get('margin', ''), 'wolff_text': u['text'],
                      'candidates': [{'key': c, 'locus': SEG[c]['locus'], 'text': cap(SEG[c]['text'], 3000), 'reuse': lab.get((uid, c), []), 'why': why[c]} for c in cand]})
    for b in range(0, len(items), per): json.dump(items[b:b + per], open('%s/in/d%03d.json' % (out, b // per), 'w'), ensure_ascii=False)
    print(len(items), 'items;', sum(len(x['candidates']) for x in items), 'pairs;', (len(items) + per - 1) // per, 'batches')
    sys.exit()

if MODE == 'verify':
    sd, out = sys.argv[2:4]; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    items, seen, st = [], set(), collections.Counter()
    for f in sorted(glob.glob(sd + '/out/d*.json')):
        for it in json.load(open(f))['items']:
            for pr in it.get('pairs', []):
                st[pr.get('relation') if pr.get('same_question') else 'other'] += 1
                if not pr.get('same_question') or pr.get('relation') not in ('diverges', 'partly'): continue
                if float(pr.get('confidence', 0)) < 0.5 or pr.get('key') not in SEG or (it['wolff_id'], pr['key']) in seen: continue
                seen.add((it['wolff_id'], pr['key'])); u = U[it['wolff_id']]
                items.append({'wolff_sec': u['id'], 'wolff_margin': u.get('margin', ''), 'wolff_text': u['text'], 'source_ref': pr['key'],
                              'source_text': cap(SEG[pr['key']]['text'], 15000),
                              'screen': {x: pr.get(x, '') for x in ('relation', 'source_answer', 'wolff_answer', 'source_passage', 'wolff_passage')} | {'question': it.get('question', '')}})
    for b in range(0, len(items), 8): json.dump(items[b:b + 8], open('%s/in/v%03d.json' % (out, b // 8), 'w'), ensure_ascii=False)
    print(dict(st), ';', len(items), 'flagged;', (len(items) + 7) // 8, 'batches')
    sys.exit()

vd, DATE = sys.argv[2:4]
ZOT = {'GRO24T1': 'S9FQXVJC', 'GRO24T2': 'LL8RR8X3'}
IA = {'GRO24T1': 'le-droit-de-la-guerre-t-1-grotius', 'GRO24T2': 'le-droit-de-la-guerre-t-2'}
def page_of(sid, off):
    pg = PAGES[sid][0][1]
    for o, pid in PAGES[sid]:
        if o <= off: pg = pid
    return pg
def links(pg):
    vol, scan = pg.split('.p'); scan = int(scan)
    return [['Zotero p. %d' % scan, 'zotero://open-pdf/library/items/%s?page=%d' % (ZOT[vol], scan)],
            ['archive.org', 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA[vol], scan - 1)]]
def source_id(loc):
    m = re.match(r'Liv\. (I+) ch\. ([IVXLC]+) § (\d+)$', loc)
    if m: return 'GRO24.%d.%s.%s' % (len(m.group(1)), m.group(2), m.group(3))
    m = re.match(r'Discours préliminaire § (\d+)$', loc)
    return 'GRO24.Prol.%s' % m.group(1) if m else 'GRO24.' + loc
ins = {(it['wolff_sec'], it['source_ref']): it for f in sorted(glob.glob(vd + '/in/v*.json')) for it in json.load(open(f))}
items, fails, seen = [], collections.Counter(), set()
for f in sorted(glob.glob(vd + '/out/v*.json')):
    for v in json.load(open(f))['items']:
        if v.get('verdict') != 'keep': fails['rejected'] += 1; continue
        if float(v.get('confidence', 0)) < 0.5: fails['below 0.5'] += 1; continue
        key = (v['wolff_sec'], v['source_ref'])
        if key not in ins or key in seen: fails['unknown or repeated pair'] += 1; continue
        seen.add(key); u = U[v['wolff_sec']]; s = SEG[v['source_ref']]
        a = find(u['text'], v.get('wolff_passage', '')); b = find(s['text'], v.get('source_passage', ''))
        if not a: fails['wolff passage'] += 1; continue
        if not b: fails['source passage'] += 1; continue
        pg = page_of(v['source_ref'], b[0])
        items.append({'unit': u['id'], 'text': 'grotius-barbeyrac-1724', 'locus': 'Droit de la guerre et de la paix, ' + s['locus'], 'sourceId': source_id(s['locus']),
                      'relation': v['relation'], 'severity': int(v['severity']), 'question': (v.get('question') or ins[key]['screen']['question']).strip(),
                      'comment': v['comment'].strip(), 'passage': u['text'][a[0]:a[1]], 'sourcePassage': s['text'][b[0]:b[1]],
                      'confidence': round(float(v['confidence']), 2), 'family': 'G', 'links': links(pg)})
order = {uid: i for i, uid in enumerate(ORDER)}
items.sort(key=lambda d: (order[d['unit']], -d['severity']))
print(len(items), 'items', dict(collections.Counter(d['relation'] for d in items)), 'severity', dict(collections.Counter(d['severity'] for d in items)), 'dropped', dict(fails))
if '--write' in sys.argv:
    P = {'format': 'nle-pass/1', 'edition': ED, 'text': 'grotius-barbeyrac-1724', 'date': DATE,
         'source': "Grotius, Le droit de la guerre et de la paix, trad. Barbeyrac (Amsterdam 1724), the author's text without Barbeyrac's notes, "
                   'from the transcription: pairs screened by Claude Sonnet on the §§ with a Grotius reuse row, kept or rejected by Claude Opus',
         'items': items}
    json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-grotius-barbeyrac-1724.json'), 'w'), ensure_ascii=False, indent=1)
    print('written')
