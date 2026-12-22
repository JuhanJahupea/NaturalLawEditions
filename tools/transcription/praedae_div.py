# praedae_div.py: the divergence layers of Grotius's Mare liberum (Leiden 1609; base ml) against his De jure praedae
# (1604-1605, ed. Hamaker 1868: DJP), and of his De iure belli ac pacis (Amsterdam 1646; base jbp) against both, as
# tools/transcription/tho_div.py does for Thomasius; and of De veritate religionis christianae (1724; base ver, Books I-VI with
# Grotius's and Le Clerc's notes) against De iure belli ac pacis (prompts LEAN_DIV_SCREEN_PROMPT_VER.md, LEAN_DIV_VERIFY_PROMPT_VER.md). The question is where Grotius answers a question of his earlier work differently.
#   praedae_div.py <base> screen <out dir> [units per batch]: screen batches (LEAN_DIV_SCREEN_PROMPT_PRAEDAE.md). Candidates of a unit:
#     the source sections of its reuse rows (the pass files); and, for the TOP units most like a source section by vocabulary
#     (tf-idf of word stems, cosine; every unit for ml), the source section most like it. At most 3, each cut at 4000 characters.
#   praedae_div.py <base> verify <screen dir> <out dir> [min confidence, default 0.4]: the flagged pairs in batches of 8 for
#     LEAN_DIV_VERIFY_PROMPT_PRAEDAE.md, each with the whole source section (cut at 15000 characters).
#   praedae_div.py <base> write <verify dir> <date> [--write]: the kept verdicts (confidence >= 0.5) ->
#     editions/<base edition>/passes/divergences-<text id>.json.
import sys, os, re, json, glob, collections, textwrap, math, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
BASE, MODE = sys.argv[1], sys.argv[2]
CONF = {'ml': {'ed': 'grotius-mare-liberum-1609', 'src': ('DJP',), 'top': 10 ** 6, 'skip': ('Tit', 'Cap'),
               'name': 'GROTIUS, MARE LIBERUM (Leiden 1609)', 'short': 'Mare liberum'},
        'jbp': {'ed': 'grotius-de-jure-belli-1646', 'src': ('DJP', 'ML'), 'top': 100, 'skip': (),
                'name': 'GROTIUS, DE IURE BELLI AC PACIS (Amsterdam 1646)', 'short': 'De iure belli ac pacis'},
        'ver': {'ed': 'grotius-de-veritate-1724', 'src': ('JBP',), 'top': 40, 'skip': ('Tit', 'Ded', 'Lect', 'Big', 'Anal', 'Typ', 'Loca', 'El', 'In', 'Test'),
                'name': "GROTIUS, DE VERITATE RELIGIONIS CHRISTIANAE (Le Clerc's edition, The Hague 1724)", 'short': 'De veritate'}}[BASE]
ED = CONF['ed']
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']
     if u.get('text') and u['kind'] not in ('heading', 'front') and u['div'] not in CONF['skip']}
TID = {'DJP': 'grotius-de-jure-praedae-1605', 'ML': 'grotius-mare-liberum-1609', 'JBP': 'grotius-de-jure-belli-1646'}
NAME = {'DJP': 'Grotius, De jure praedae commentarius (manuscript of 1604-1605, ed. Hamaker 1868)', 'ML': 'Grotius, Mare liberum (Leiden 1609)',
        'JBP': 'Grotius, De iure belli ac pacis (Amsterdam 1646)'}
TITLE = {'DJP': 'De jure praedae', 'ML': 'Mare liberum', 'JBP': 'De iure belli ac pacis'}
SEG = {}
for k in CONF['src']:
    for u in json.load(open(os.path.join(ROOT, 'editions', TID[k], 'text.json')))['units']:
        if u.get('text') and u['kind'] not in ('heading', 'front') and u['div'] not in ('Tit', 'Cap'):
            SEG['%s:%s' % (k, u['id'])] = {'src': k, 'locus': u['id'], 'unit': u['id'], 'text': u['text']}
def norm(t):
    t = t.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('j', 'i').replace('v', 'u')
    t = unicodedata.normalize('NFD', t); return ''.join(c for c in t if not unicodedata.combining(c))
def stems(t): return [w[:5] for w in re.findall(r'[a-z]{5,}', norm(t))]
DOCS = {k: collections.Counter(stems(s['text'])) for k, s in SEG.items()}
DF = collections.Counter(w for c in DOCS.values() for w in c)
def vec(c):
    v = {w: (1 + math.log(n)) * math.log(len(DOCS) / DF[w]) for w, n in c.items() if DF.get(w)}
    z = math.sqrt(sum(x * x for x in v.values())) or 1; return {w: x / z for w, x in v.items()}
VEC = {k: vec(c) for k, c in DOCS.items()}
def cos(a, b): return sum(x * b.get(w, 0) for w, x in a.items())
cap = lambda t, n: t if len(t) <= n else t[:n] + ' [... cut]'
def wrap(out): return '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
def seg_block(key, n): s = SEG[key]; return '--- SEGMENT %s ---\n[%s, %s]\n%s\n' % (key, NAME[s['src']], s['locus'], cap(s['text'], n))
def full(u): return u['text'] + ''.join('\n[note %s] %s' % (x.get('mark', ''), x['text']) for x in u.get('notes', []))
ORDER = list(U)

if MODE == 'screen':
    out = sys.argv[3]; per = int(sys.argv[4]) if len(sys.argv) > 4 else 8; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    cand = collections.defaultdict(collections.Counter); why = collections.defaultdict(set)
    UV = {uid: vec(collections.Counter(stems(u['text']))) for uid, u in U.items()}
    for k in CONF['src']:
        fn = os.path.join(ROOT, 'editions', ED, 'passes', TID[k] + '.json')
        if not os.path.exists(fn): continue
        for r in json.load(open(fn))['rows']:
            key = '%s:%s' % (k, r.get('toUnit'))
            if key in SEG and r['unit'] in U: cand[r['unit']][key] += 2; why[(r['unit'], key)].add('reuse: ' + r['label'])
    def best(uid, n): return sorted(VEC, key=lambda x: -cos(UV[uid], VEC[x]))[:n]
    score = {uid: cos(UV[uid], VEC[best(uid, 1)[0]]) for uid in U if len(U[uid]['text']) > 300}
    for uid in sorted(score, key=lambda uid: -score[uid])[:CONF['top']]:
        for x in best(uid, 1): cand[uid][x] += 1; why[(uid, x)].add('vocabulary %.2f' % cos(UV[uid], VEC[x]))
    items = [{'unit': uid, 'candidates': [{'key': c, 'why': sorted(why[(uid, c)])} for c, _ in cand[uid].most_common(3)]} for uid in ORDER if cand.get(uid)]
    for b in range(0, len(items), per):
        its = items[b:b + per]; name = 'd%03d' % (b // per); o = []
        for k, it in enumerate(its):
            o.append('=============== ITEM %d: %s ===============\n%s, the section:\n%s\n' % (k + 1, it['unit'], CONF['name'], cap(full(U[it['unit']]), 9000)))
            for c in it['candidates']: o.append(seg_block(c['key'], 4000).replace('\n', ' (%s)\n' % '; '.join(c['why']), 1))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(len(items), 'items;', sum(len(x['candidates']) for x in items), 'pairs', dict(collections.Counter(c['key'].split(':')[0] for x in items for c in x['candidates'])),
          ';', (len(items) + per - 1) // per, 'batches')
    sys.exit()

if MODE == 'verify':
    sd, out = sys.argv[3:5]; MINC = float(sys.argv[5]) if len(sys.argv) > 5 else 0.4; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    items, seen, st = [], set(), collections.Counter()
    for f in sorted(glob.glob(sd + '/out/d*.json')):
        for it in json.load(open(f))['items']:
            uid = it.get('unit')
            for pr in it.get('pairs', []):
                st[pr.get('relation') if pr.get('same_question') else 'other'] += 1
                if not pr.get('same_question') or pr.get('relation') not in ('diverges', 'partly'): continue
                if float(pr.get('confidence', 0)) < MINC or pr.get('key') not in SEG or uid not in U or (uid, pr['key']) in seen: continue
                seen.add((uid, pr['key']))
                items.append({'unit': uid, 'source_ref': pr['key'], 'screen': {x: pr.get(x, '') for x in ('relation', 'source_answer', 'later_answer')} | {'question': it.get('question', '')}})
    for b in range(0, len(items), 8):
        its = items[b:b + 8]; name = 'v%03d' % (b // 8); o = []
        for k, it in enumerate(its):
            sc = it['screen']
            o.append('=============== ITEM %d: %s × %s ===============\n%s, the section:\n%s\n' % (k + 1, it['unit'], it['source_ref'], CONF['name'], cap(full(U[it['unit']]), 15000)))
            o.append(seg_block(it['source_ref'], 15000))
            o.append('FIRST READER (check it; do not trust it): question: %s | relation: %s\nearlier answer: %s\nlater answer: %s\n' % (
                sc.get('question', ''), sc.get('relation', ''), sc.get('source_answer', ''), sc.get('later_answer', '')))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(dict(st), ';', len(items), 'flagged;', (len(items) + 7) // 8, 'batches')
    sys.exit()

vd, DATE = sys.argv[3:5]
def links(key): s = SEG[key]; return [['%s %s' % (TITLE[s['src']], s['locus']), '?ed=%s#%s' % (TID[s['src']], s['unit'])]]
def source_id(key): k, loc = key.split(':', 1); return '%s.%s' % (k, loc)
ins = {(it['unit'], it['source_ref']): it for f in sorted(glob.glob(vd + '/in/v*.json')) for it in json.load(open(f))}
items, fails, seen = [], collections.Counter(), set()
for f in sorted(glob.glob(vd + '/out/v*.json')):
    for v in json.load(open(f))['items']:
        if v.get('verdict') != 'keep': fails['rejected'] += 1; continue
        if float(v.get('confidence', 0)) < 0.5: fails['below 0.5'] += 1; continue
        key = (v.get('unit'), v.get('source_ref'))
        if key not in ins or key in seen: fails['unknown or repeated pair'] += 1; continue
        seen.add(key); u = U[key[0]]; s = SEG[key[1]]
        a = find(full(u), v.get('later_passage', '')); b = find(s['text'], v.get('source_passage', ''))
        if not a: fails['later passage'] += 1; continue
        if not b: fails['source passage'] += 1; continue
        k = s['src']
        items.append({'unit': u['id'], 'text': TID[k], 'locus': '%s, %s' % (TITLE[k], s['locus']), 'sourceId': source_id(key[1]),
                      'relation': v['relation'], 'severity': int(v['severity']), 'question': (v.get('question') or ins[key]['screen']['question']).strip(),
                      'comment': v['comment'].strip(), 'passage': full(u)[a[0]:a[1]], 'sourcePassage': s['text'][b[0]:b[1]],
                      'confidence': round(float(v['confidence']), 2), 'family': 'G', 'links': links(key[1])})
order = {uid: i for i, uid in enumerate(ORDER)}
items.sort(key=lambda d: (order[d['unit']], -d['severity']))
print(len(items), 'items', dict(collections.Counter(d['relation'] for d in items)), 'severity', dict(collections.Counter(d['severity'] for d in items)),
      'by source', dict(collections.Counter(d['text'] for d in items)), 'dropped', dict(fails))
if '--write' in sys.argv:
    SRC = {'DJP': "Grotius, De jure praedae commentarius (1604-1605, ed. Hamaker 1868), the collection's Latin edition",
           'ML': "Grotius, Mare liberum (Leiden 1609), the collection's Latin edition",
           'JBP': "Grotius, De iure belli ac pacis (Amsterdam 1646), the collection's Latin edition"}
    how = {'ml': 'every section of Mare liberum', 'jbp': 'the sections that reuse it and the %d sections that share the most vocabulary with it' % CONF['top'],
           'ver': 'the sections of Books I-VI that reuse it and the %d that share the most vocabulary with it' % CONF['top']}[BASE]
    for k in CONF['src']:
        its = [d for d in items if d['text'] == TID[k]]
        if not its: continue
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': TID[k], 'date': DATE,
             'source': '%s: pairs screened by Claude Sonnet on %s, kept or rejected by Claude Opus' % (SRC[k], how), 'items': its}
        json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-%s.json' % TID[k]), 'w'), ensure_ascii=False, indent=1)
    print('written')
