# sys_div.py: the divergence layer of Hutcheson's A System of Moral Philosophy (1755) against Pufendorf, De officio (Lund 1673: OFF73),
# Carmichael's own words in his edition of it (Edinburgh 1724: CAR24) and Hutcheson's own Institutio (1745: INST), as
# tools/transcription/hut_div.py does for the Institutio.
#   sys_div.py screen <out dir> <parallel dir> [items per batch]: screen batches (LEAN_DIV_SCREEN_PROMPT_SYS.md), OFF73 and CAR24 only.
#     Candidates of a System section: (parallel) the De officio or Carmichael segment of a divergence of the Institutio
#     (editions/hutcheson-institutio-1745/passes/divergences-*.json) on an Institutio section the parallel reader linked to it
#     (<parallel dir>, tools/transcription/sys_inst.py); (vocabulary) for the TOP sections with the highest score, the two De officio
#     sections and the Carmichael segment whose English (the collection's English layers: Tooke 1716, Silverthorne) is most like the
#     section (tf-idf of word stems, cosine). At most 3, each cut at 3000 characters, given in Latin.
#   sys_div.py verify <screen dir> <parallel dir> <out dir> [min confidence, default 0.4]: the flagged pairs of the screen and of the
#     parallel reader (Institutio: <parallel dir>/flags.json) in batches of 8 for LEAN_DIV_VERIFY_PROMPT_SYS.md, each with the
#     whole segment (cut at 15000 characters).
#   sys_div.py write <verify dir> <date> [--write]: the kept verdicts (confidence >= 0.5) ->
#     editions/hutcheson-system-1755/passes/divergences-<text id>.json.
import sys, os, re, json, glob, collections, textwrap, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
ED = 'hutcheson-system-1755'; MODE = sys.argv[1]; TOP = 100
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units'] if u['kind'] == 'section'}
TID = {'OFF73': 'pufendorf-de-officio-1673', 'CAR24': 'carmichael-supplementa-1724', 'INST': 'hutcheson-institutio-1745'}
NAME = {'OFF73': 'Pufendorf, De officio hominis et civis (Lund 1673, Latin)', 'CAR24': "Carmichael, observations and supplements on Pufendorf's De officio (Edinburgh 1724, Latin)",
        'INST': 'Hutcheson, Philosophiae moralis institutio compendiaria (Glasgow 1745, Latin)'}
TITLE = {'OFF73': 'De officio', 'CAR24': 'Carmichael', 'INST': 'Institutio'}
SEG = {}; EN = {}
def eng(ed): return json.load(open(os.path.join(ROOT, 'editions', ed, 'layers', 'english.json')))['units']
E_OFF, E_CAR = eng(TID['OFF73']), eng(TID['CAR24'])
for u in json.load(open(os.path.join(ROOT, 'editions', TID['OFF73'], 'text.json')))['units']:
    if u.get('text') and u['kind'] != 'heading':
        k = 'OFF73:%s' % u['id']; SEG[k] = {'src': 'OFF73', 'locus': u['id'], 'unit': u['id'], 'text': u['text']}
        EN[k] = ' '.join(E_OFF.get(u['id'], {}).get('sents', []))
for u in json.load(open(os.path.join(ROOT, 'editions', TID['CAR24'], 'text.json')))['units']:
    e = E_CAR.get(u['id'], {})
    if u['div'] in ('Praef', 'S1', 'S2', 'S3', 'S4', 'App') and u.get('text') and u['kind'] != 'heading':
        k = 'CAR24:%s' % u['id']; SEG[k] = {'src': 'CAR24', 'locus': u['id'], 'unit': u['id'], 'text': u['text']}; EN[k] = ' '.join(e.get('sents', []))
    for j, n in enumerate(u.get('notes', [])):
        if len(n['text']) > 200:
            k = 'CAR24:%s.n%d' % (u['id'], j)
            SEG[k] = {'src': 'CAR24', 'locus': '%s, observation %s' % (u['id'], n['mark']), 'unit': u['id'], 'note': j, 'text': n['text']}
            en = e.get('notes', []); EN[k] = en[j] if j < len(en) and isinstance(en[j], str) else ''
for u in json.load(open(os.path.join(ROOT, 'editions', TID['INST'], 'text.json')))['units']:
    if u['div'] in ('I', 'II', 'III'):
        SEG['INST:%s' % u['id']] = {'src': 'INST', 'locus': u['id'], 'unit': u['id'], 'text': u['text'] + ''.join('\n[note %s] %s' % (x['mark'], x['text']) for x in u.get('notes', []))}
STOP = set('the and of to in a that is as be it by for or not are which this with their our his from have they all any we its but so these those such '
           'more than other own may can will shall very most what when where there whose some each one upon them been were also has had he him who '
           'would should could must into an no nor yet if then only even much many same itself us do does did being was tho though thus how whom let tis'.split())
def bag(t): return collections.Counter(w.lower().replace('’', '')[:6] for w in re.findall(r"[A-Za-z’]+", t) if w.lower() not in STOP and len(w) > 2)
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
HEAD = 'HUTCHESON, A SYSTEM OF MORAL PHILOSOPHY (English, 1755), the section:'

def parallels(pd):
    """System unit -> the Institutio sections the parallel reader linked to it."""
    g = collections.defaultdict(set)
    for f in glob.glob(os.path.join(pd, 'out', 'p*.json')):
        for it in json.load(open(f))['items']:
            for pr in it.get('pairs', []):
                if pr.get('parallel'): g[it.get('unit')].add(pr.get('key'))
    return g

if MODE == 'screen':
    out, pd = sys.argv[2:4]; per = int(sys.argv[4]) if len(sys.argv) > 4 else 8; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    cand = collections.defaultdict(collections.Counter); why = collections.defaultdict(set)
    UV = {uid: vec(bag(full(u))) for uid, u in U.items()}
    PAR = parallels(pd); idiv = collections.defaultdict(list)
    for f in glob.glob(os.path.join(ROOT, 'editions', TID['INST'], 'passes', 'divergences-*.json')):
        for d in json.load(open(f))['items']:
            src, loc = d['sourceId'].split('.', 1)
            key = '%s:%s' % (src, loc)
            if key in SEG: idiv[d['unit']].append(key)
    for uid in U:
        for x in PAR.get(uid, ()):
            for key in idiv.get(x, []): cand[uid][key] += 3; why[(uid, key)].add('parallel: the Institutio %s diverges from it' % x)
    def best(uid, src, n): return sorted((x for x in VEC if SEG[x]['src'] == src), key=lambda x: -cos(UV[uid], VEC[x]))[:n]
    score = {uid: cos(UV[uid], VEC[best(uid, 'OFF73', 1)[0]]) for uid in U if len(U[uid]['text']) > 300}
    for uid in sorted(score, key=lambda uid: -score[uid])[:TOP]:
        for x in best(uid, 'OFF73', 2) + best(uid, 'CAR24', 1): cand[uid][x] += 1; why[(uid, x)].add('vocabulary %.2f' % cos(UV[uid], VEC[x]))
    items = [{'unit': uid, 'candidates': [{'key': c, 'why': sorted(why[(uid, c)])} for c, _ in cand[uid].most_common(3)]} for uid in ORDER if cand.get(uid)]
    for b in range(0, len(items), per):
        its = items[b:b + per]; name = 'd%03d' % (b // per); o = []
        for k, it in enumerate(its):
            o.append('=============== ITEM %d: %s ===============\n%s\n%s\n' % (k + 1, it['unit'], HEAD, shown(U[it['unit']])))
            for c in it['candidates']: o.append(seg_block(c['key'], 3000).replace('\n', ' (%s)\n' % '; '.join(c['why']), 1))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(len(items), 'items;', sum(len(x['candidates']) for x in items), 'pairs', dict(collections.Counter(c['key'].split(':')[0] for x in items for c in x['candidates'])),
          'from parallels', sum(1 for x in items for c in x['candidates'] if any(w.startswith('parallel') for w in c['why'])), ';', (len(items) + per - 1) // per, 'batches')
    sys.exit()

if MODE == 'verify':
    sd, pd, out = sys.argv[2:5]; MINC = float(sys.argv[5]) if len(sys.argv) > 5 else 0.4; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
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
    for fl in json.load(open(os.path.join(pd, 'flags.json'))):
        st['INST ' + fl['screen'].get('relation', '')] += 1
        if float(fl['screen'].get('confidence') or 0) < MINC or fl['source_ref'] not in SEG or (fl['unit'], fl['source_ref']) in seen: continue
        seen.add((fl['unit'], fl['source_ref']))
        items.append({'unit': fl['unit'], 'source_ref': fl['source_ref'], 'screen': {'relation': fl['screen']['relation'], 'question': fl['screen'].get('question', ''),
                      'source_answer': fl['screen'].get('source_answer', ''), 'hutcheson_answer': fl['screen'].get('system_answer', '')}})
    items.sort(key=lambda it: (ORDER.index(it['unit']), it['source_ref']))
    for b in range(0, len(items), 8):
        its = items[b:b + 8]; name = 'v%03d' % (b // 8); o = []
        for k, it in enumerate(its):
            sc = it['screen']
            o.append('=============== ITEM %d: %s × %s ===============\n%s\n%s\n' % (k + 1, it['unit'], it['source_ref'], HEAD, shown(U[it['unit']])))
            o.append(seg_block(it['source_ref'], 15000))
            o.append('FIRST READER (check it; do not trust it): question: %s | relation: %s\nsource answer: %s\nSystem answer: %s\n' % (
                sc.get('question', ''), sc.get('relation', ''), sc.get('source_answer', ''), sc.get('hutcheson_answer', '')))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(dict(st), ';', len(items), 'flagged', dict(collections.Counter(it['source_ref'].split(':')[0] for it in items)), ';', (len(items) + 7) // 8, 'batches')
    sys.exit()

vd, DATE = sys.argv[2:4]
def links(key):
    s = SEG[key]; return [['%s %s' % (TITLE[s['src']], s['locus']), '?ed=%s#%s' % (TID[s['src']], s['unit'])]]
def source_id(key): k, loc = key.split(':', 1); return '%s.%s' % (k, loc)
def locus(s): return 'Institutio, %s' % s['locus'] if s['src'] == 'INST' else '%s, %s' % (TITLE[s['src']], s['locus'])
ins = {(it['unit'], it['source_ref']): it for f in sorted(glob.glob(vd + '/in/v*.json')) for it in json.load(open(f))}
items, fails, seen = [], collections.Counter(), set()
FAM = {'OFF73': 'P', 'CAR24': 'Cm', 'INST': 'H'}
for f in sorted(glob.glob(vd + '/out/v*.json')):
    for v in json.load(open(f))['items']:
        if v.get('verdict') != 'keep': fails['rejected'] += 1; continue
        if float(v.get('confidence', 0)) < 0.5: fails['below 0.5'] += 1; continue
        key = (v.get('unit'), v.get('source_ref'))
        if key not in ins or key in seen: fails['unknown or repeated pair'] += 1; continue
        seen.add(key); u = U[key[0]]; s = SEG[key[1]]
        a = find(full(u), v.get('hutcheson_passage', '')); b = find(s['text'], v.get('source_passage', ''))
        if not a: fails['System passage'] += 1; continue
        if not b: fails['source passage'] += 1; continue
        k = s['src']
        items.append({'unit': u['id'], 'text': TID[k], 'locus': locus(s), 'sourceId': source_id(key[1]),
                      'relation': v['relation'], 'severity': int(v['severity']), 'question': (v.get('question') or ins[key]['screen']['question']).strip(),
                      'comment': v['comment'].strip(), 'passage': full(u)[a[0]:a[1]], 'sourcePassage': s['text'][b[0]:b[1]],
                      'confidence': round(float(v['confidence']), 2), 'family': FAM[k], 'links': links(key[1])})
order = {uid: i for i, uid in enumerate(ORDER)}
items.sort(key=lambda d: (order[d['unit']], -d['severity']))
print(len(items), 'items', dict(collections.Counter(d['relation'] for d in items)), 'severity', dict(collections.Counter(d['severity'] for d in items)),
      'by source', dict(collections.Counter(d['text'] for d in items)), 'dropped', dict(fails))
if '--write' in sys.argv:
    SRC = {'OFF73': "Pufendorf, De officio hominis et civis (Lund 1673), the collection's Latin edition: pairs screened by Claude Sonnet on the sections whose Institutio parallel diverges from it and the %d sections nearest De officio by vocabulary, kept or rejected by Claude Opus" % TOP,
           'CAR24': "Carmichael's observations and supplements on De officio (Edinburgh 1724), the collection's Latin edition: pairs screened by Claude Sonnet on the sections whose Institutio parallel diverges from it and the %d sections nearest De officio by vocabulary, kept or rejected by Claude Opus" % TOP,
           'INST': "Hutcheson's Institutio (1745), the collection's Latin edition: pairs the parallel reader (Claude Sonnet) marked partly or diverges, kept or rejected by Claude Opus. The System was written before the compend and printed after it."}
    for k, tid in TID.items():
        its = [d for d in items if d['text'] == tid]
        if not its: continue
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': DATE, 'source': SRC[k], 'items': its}
        json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-%s.json' % tid), 'w'), ensure_ascii=False, indent=1)
    print('written')
