# pas_div.py: the divergence layer of Hutcheson's Essay on the Passions with Illustrations on the Moral Sense (1728) against Pufendorf,
# De officio (Lund 1673: OFF73) and Cumberland, De legibus naturae (London 1672: CUM72), the writers on natural law he names (IV.4.2), and
# whose doctrines of obligation and of speech he takes up through Barbeyrac's notes (IV.1.28, IV.3.8). The authors the Illustrations
# answer (Clarke, Wollaston, Burnet, Balguy) and Shaftesbury are not in the collection. Adapted from inq_div.py.
#   pas_div.py screen <out dir> [items per batch]: screen batches (LEAN_DIV_SCREEN_PROMPT_PAS.md). Candidates of a section:
#     (named) the De officio and Cumberland sections on the doctrines Hutcheson names them for (NAMED below); (vocabulary) for the
#     TOP sections with the highest score, the two De officio sections and the two Cumberland sections whose English (the collection's
#     English layers: Tooke 1716, Maxwell 1727) is most like the section (tf-idf of word stems, cosine). At most 4, each cut at
#     3000 characters, given in Latin.
#   pas_div.py verify <screen dir> <out dir> [min confidence, default 0.4]: the flagged pairs in batches of 8 for
#     LEAN_DIV_VERIFY_PROMPT_PAS.md, each with the whole segment (cut at 15000 characters).
#   pas_div.py write <verify dir> <date> [--write]: the kept verdicts (confidence >= 0.5) ->
#     editions/hutcheson-passions-1728/passes/divergences-<text id>.json.
import sys, os, re, json, glob, collections, textwrap, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
from merge_find import find
ED = 'hutcheson-passions-1728'; MODE = sys.argv[1]; TOP = 60
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units'] if u['kind'] == 'section'}
TID = {'OFF73': 'pufendorf-de-officio-1673', 'CUM72': 'cumberland-de-legibus-1672'}
NAME = {'OFF73': 'Pufendorf, De officio hominis et civis (Lund 1673, Latin)', 'CUM72': 'Cumberland, De legibus naturae (London 1672, Latin)'}
TITLE = {'OFF73': 'De officio', 'CUM72': 'Cumberland'}
NAMED = {  # IV.4.2 virtue shown to be the agent's interest "by Dr. Cumberland, Puffendorf, Grotius"; IV.1.28 obligation as Barbeyrac
           # explains it (from a superior: Pufendorf's doctrine); IV.3.8 the "Moralists of late" on speech, from Barbeyrac's note on Pufendorf
    'IV.4.2': ['OFF73:I.3.9', 'CUM72:V.27'], 'IV.1.28': ['OFF73:I.2.5', 'CUM72:V.27'], 'IV.3.8': ['OFF73:I.10.7', 'OFF73:I.10.8']}
SEG = {}; EN = {}
for k, tid in TID.items():
    E = json.load(open(os.path.join(ROOT, 'editions', tid, 'layers', 'english.json')))['units']
    for u in json.load(open(os.path.join(ROOT, 'editions', tid, 'text.json')))['units']:
        if u.get('text') and u['kind'] == 'section':
            key = '%s:%s' % (k, u['id']); SEG[key] = {'src': k, 'locus': u['id'], 'unit': u['id'], 'text': u['text']}
            EN[key] = ' '.join(E.get(u['id'], {}).get('sents', []))
STOP = set('the and of to in a that is as be it by for or not are which this with their our his from have they all any we its but so these those such '
           'more than other own may can will shall very most what when where there whose some each one upon them been were also has had he him who '
           'would should could must into an no nor yet if then only even much many same itself us do does did being was tho though thus how whom let tis'.split())
def bag(t): return collections.Counter(w.lower().replace('’', '').replace("'", '')[:6] for w in re.findall(r"[A-Za-z’']+", t) if w.lower() not in STOP and len(w) > 2)
DOCS = {k: bag(t) for k, t in EN.items() if t}
DF = collections.Counter(w for c in DOCS.values() for w in c)
def vec(c):
    v = {w: (1 + math.log(n)) * math.log(len(DOCS) / DF[w]) for w, n in c.items() if DF.get(w)}
    z = math.sqrt(sum(x * x for x in v.values())) or 1; return {w: x / z for w, x in v.items()}
VEC = {k: vec(c) for k, c in DOCS.items()}
def cos(a, b): return sum(x * b.get(w, 0) for w, x in a.items())
cap = lambda t, n: t if len(t) <= n else t[:n] + ' [... cut]'
def wrap(out): return '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
def seg_block(key, n): s = SEG[key]; return '--- SEGMENT %s ---\n[%s, %s]\n%s\n' % (key, NAME[s['src']], s['locus'], cap(s['text'], n))
def full(u): return u['text'] + ''.join('\n[note %s] %s' % (x['mark'], x['text']) for x in u.get('notes', []))
def shown(u):
    t = u['text']
    for a in sorted(u.get('para', []), reverse=True): t = t[:a] + '\n' + t[a:]
    return t + ''.join('\n[note %s] %s' % (x['mark'], x['text']) for x in u.get('notes', []))
ORDER = list(U)
HEAD = 'HUTCHESON, AN ESSAY ON THE NATURE AND CONDUCT OF THE PASSIONS AND AFFECTIONS, WITH ILLUSTRATIONS ON THE MORAL SENSE (English, 1728), the section:'

if MODE == 'screen':
    out = sys.argv[2]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 8; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    cand = collections.defaultdict(collections.Counter); why = collections.defaultdict(set)
    UV = {uid: vec(bag(full(u))) for uid, u in U.items()}
    for uid, keys in NAMED.items():
        for key in keys: assert key in SEG, key; cand[uid][key] += 3; why[(uid, key)].add('named: Hutcheson names the author, or Barbeyrac\'s notes on the doctrine, here')
    def best(uid, src, n): return sorted((x for x in VEC if SEG[x]['src'] == src), key=lambda x: -cos(UV[uid], VEC[x]))[:n]
    score = {uid: max(cos(UV[uid], VEC[best(uid, s, 1)[0]]) for s in TID) for uid in U if len(U[uid]['text']) > 300}
    for uid in sorted(score, key=lambda uid: -score[uid])[:TOP]:
        for x in best(uid, 'OFF73', 2) + best(uid, 'CUM72', 2): cand[uid][x] += 1; why[(uid, x)].add('vocabulary %.2f' % cos(UV[uid], VEC[x]))
    items = [{'unit': uid, 'candidates': [{'key': c, 'why': sorted(why[(uid, c)])} for c, _ in cand[uid].most_common(4)]} for uid in ORDER if cand.get(uid)]
    for b in range(0, len(items), per):
        its = items[b:b + per]; name = 'd%03d' % (b // per); o = []
        for k, it in enumerate(its):
            o.append('=============== ITEM %d: %s ===============\n%s\n%s\n' % (k + 1, it['unit'], HEAD, shown(U[it['unit']])))
            for c in it['candidates']: o.append(seg_block(c['key'], 3000).replace('\n', ' (%s)\n' % '; '.join(c['why']), 1))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(len(items), 'items;', sum(len(x['candidates']) for x in items), 'pairs', dict(collections.Counter(c['key'].split(':')[0] for x in items for c in x['candidates'])),
          'by part', dict(collections.Counter(U[x['unit']]['div'] for x in items)), ';', (len(items) + per - 1) // per, 'batches')
    sys.exit()

if MODE == 'verify':
    sd, out = sys.argv[2:4]; MINC = float(sys.argv[4]) if len(sys.argv) > 4 else 0.4; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    items, seen, st = [], set(), collections.Counter()
    for f in sorted(glob.glob(sd + '/out/d*.json')):
        for it in json.load(open(f))['items']:
            uid = it.get('unit')
            for pr in it.get('pairs', []):
                st[pr.get('relation') if pr.get('same_question') else 'other'] += 1
                if not pr.get('same_question') or pr.get('relation') not in ('diverges', 'partly'): continue
                if float(pr.get('confidence', 0)) < MINC or pr.get('key') not in SEG or uid not in U or (uid, pr['key']) in seen: continue
                seen.add((uid, pr['key']))
                items.append({'unit': uid, 'source_ref': pr['key'], 'screen': {x: pr.get(x, '') for x in ('relation', 'source_answer', 'hutcheson_answer')} | {'question': it.get('question', '')}})
    items.sort(key=lambda it: (ORDER.index(it['unit']), it['source_ref']))
    for b in range(0, len(items), 8):
        its = items[b:b + 8]; name = 'v%03d' % (b // 8); o = []
        for k, it in enumerate(its):
            sc = it['screen']
            o.append('=============== ITEM %d: %s × %s ===============\n%s\n%s\n' % (k + 1, it['unit'], it['source_ref'], HEAD, shown(U[it['unit']])))
            o.append(seg_block(it['source_ref'], 15000))
            o.append('FIRST READER (check it; do not trust it): question: %s | relation: %s\nsource answer: %s\nHutcheson answer: %s\n' % (
                sc.get('question', ''), sc.get('relation', ''), sc.get('source_answer', ''), sc.get('hutcheson_answer', '')))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(dict(st), ';', len(items), 'flagged', dict(collections.Counter(it['source_ref'].split(':')[0] for it in items)), ';', (len(items) + 7) // 8, 'batches')
    sys.exit()

vd, DATE = sys.argv[2:4]
def links(key):
    s = SEG[key]; return [['%s %s' % (TITLE[s['src']], s['locus']), '?ed=%s#%s' % (TID[s['src']], s['unit'])]]
def source_id(key): k, loc = key.split(':', 1); return '%s.%s' % (k, loc)
ins = {(it['unit'], it['source_ref']): it for f in sorted(glob.glob(vd + '/in/v*.json')) for it in json.load(open(f))}
items, fails, seen = [], collections.Counter(), set()
FAM = {'OFF73': 'P', 'CUM72': 'Cu'}
for f in sorted(glob.glob(vd + '/out/v*.json')):
    for v in json.load(open(f))['items']:
        if v.get('verdict') != 'keep': fails['rejected'] += 1; continue
        if float(v.get('confidence', 0)) < 0.5: fails['below 0.5'] += 1; continue
        key = (v.get('unit'), v.get('source_ref'))
        if key not in ins or key in seen: fails['unknown or repeated pair'] += 1; continue
        seen.add(key); u = U[key[0]]; s = SEG[key[1]]
        a = find(full(u), v.get('hutcheson_passage', '')); b = find(s['text'], v.get('source_passage', ''))
        if not a: fails['Essay passage'] += 1; continue
        if not b: fails['source passage'] += 1; continue
        k = s['src']
        items.append({'unit': u['id'], 'text': TID[k], 'locus': '%s, %s' % (TITLE[k], s['locus']), 'sourceId': source_id(key[1]),
                      'relation': v['relation'], 'severity': int(v['severity']), 'question': (v.get('question') or ins[key]['screen']['question']).strip(),
                      'comment': v['comment'].strip(), 'passage': full(u)[a[0]:a[1]], 'sourcePassage': s['text'][b[0]:b[1]],
                      'confidence': round(float(v['confidence']), 2), 'family': FAM[k], 'links': links(key[1])})
order = {uid: i for i, uid in enumerate(ORDER)}
items.sort(key=lambda d: (order[d['unit']], -d['severity']))
print(len(items), 'items', dict(collections.Counter(d['relation'] for d in items)), 'severity', dict(collections.Counter(d['severity'] for d in items)),
      'by source', dict(collections.Counter(d['text'] for d in items)), 'dropped', dict(fails))
if '--write' in sys.argv:
    SRC = {k: "%s, the collection's Latin edition: pairs screened by Claude Sonnet on the sections where Hutcheson names the author and the %d sections "
              "nearest De officio or Cumberland by vocabulary, kept or rejected by Claude Opus" % (NAME[k].split(' (')[0], TOP) for k in TID}
    for k, tid in TID.items():
        its = [d for d in items if d['text'] == tid]
        if not its: continue
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': DATE, 'source': SRC[k], 'items': its}
        json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-%s.json' % tid), 'w'), ensure_ascii=False, indent=1)
    print('written')
