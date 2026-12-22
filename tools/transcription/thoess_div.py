# thoess_div.py: the divergence layers of the six Thomasius essays against Pufendorf, De habitu religionis christianae ad vitam
# civilem (1687: HAB87), Grotius, De iure belli ac pacis (1646: JBP46) and Thomasius's own Institutiones jurisprudentiae divinae
# (1688: THO88), as jfd_div.py.
#   thoess_div.py screen <out dir> [units per batch]: screen batches (LEAN_DIV_SCREEN_PROMPT_THOESS.md).
#     - REL24 §§ 19-51: the sections of De habitu that Thomasius's notes cite ("Pufend. de H. R. §. 3."), at most 3 a unit.
#     - Every essay: the TOP pairs of a unit and a source section whose English shares the most vocabulary (tf-idf of word stems
#       of the English layers, cosine), at most 2 a unit and 2 a source section; the German and Latin cannot be compared word for
#       word with the Latin sources. Then the 3 units closest to a section of Grotius II.20.44-51 (religion and the state; for
#       HNR07 the Prolegomena), that section.
#     Sources cut at 3000 characters. Writes <out>/in/dNNN.txt and dNNN.json.
#   thoess_div.py verify <screen dir> <out dir> [min confidence, default 0.4]: the flagged pairs in batches of 8 for
#     LEAN_DIV_VERIFY_PROMPT_THOESS.md, each with the whole section (cut at 15000 characters).
#   thoess_div.py write <verify dir> <date> [--write]: the kept verdicts (confidence >= 0.5) ->
#     editions/<essay>/passes/divergences-<text id>.json.
import sys, os, re, json, glob, collections, textwrap, math, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
MODE = sys.argv[1]; TOP = 12
ESS = {'HNR07': 'thomasius-historie-naturrecht-1707', 'MIT05': 'thomasius-mitteldingen-1705', 'KIR25': 'thomasius-kirchengehen-1725',
       'REL24': 'thomasius-religionssachen-1724', 'HAE97': 'thomasius-an-haeresis-1697', 'MAG01': 'thomasius-de-crimine-magiae-1701'}
ENAME = {'HNR07': 'Vorrede von der Historie des Rechts der Natur (German, Leipzig 1707)', 'MIT05': 'Recht evangelischer Fürsten in Mittel-Dingen (German, Halle 1705)',
         'KIR25': 'Von der Macht der weltlichen Obrigkeit … Kirchen-Gehen (German, Halle 1725)', 'REL24': 'Recht eines christlichen Fürsten in Religions-Sachen (German, Halle 1724)',
         'HAE97': 'An haeresis sit crimen? (Latin, Halle 1697)', 'MAG01': 'De crimine magiae (Latin, Halle 1701)'}
U, EN = {}, {}
for v, ed in ESS.items():
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
        U['%s:%s' % (v, u['id'])] = u
    p = os.path.join(ROOT, 'editions', ed, 'layers', 'english.json')
    for k, x in json.load(open(p))['units'].items(): EN['%s:%s' % (v, k)] = ' '.join(x['sents'])
TID = {'HAB87': 'pufendorf-de-habitu-1687', 'JBP46': 'grotius-de-jure-belli-1646', 'THO88': 'thomasius-institutiones-1688'}
NAME = {'HAB87': 'Pufendorf, De habitu religionis christianae ad vitam civilem (Bremen 1687)', 'JBP46': 'Grotius, De iure belli ac pacis (Amsterdam 1646, Latin)',
        'THO88': 'Thomasius, Institutiones jurisprudentiae divinae (Frankfurt and Leipzig 1688)'}
TITLE = {'HAB87': 'De habitu religionis', 'JBP46': 'De iure belli ac pacis', 'THO88': 'Institutiones jurisprudentiae divinae'}
SEG, SEN = {}, {}
for k in TID:
    for u in json.load(open(os.path.join(ROOT, 'editions', TID[k], 'text.json')))['units']:
        if u.get('text'): SEG['%s:%s' % (k, u['id'])] = {'src': k, 'locus': u['id'], 'text': u['text']}
    for uid, x in json.load(open(os.path.join(ROOT, 'editions', TID[k], 'layers', 'english.json')))['units'].items():
        SEN['%s:%s' % (k, uid)] = ' '.join(x['sents'])
STOPEN = set('which their there these those would should could shall about other being after under great things thing'.split())
def stems(t): return [w[:5] for w in re.findall(r'[a-z]{5,}', t.lower()) if w not in STOPEN]
DOCS = {k: collections.Counter(stems(t)) for k, t in SEN.items() if k in SEG}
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
def hab_cites(u):
    """the sections of De habitu that a note of REL24 cites: "Pufend. de H. R. §. 3.", "Pufend. §. 9. 10. 12.", "th. 8." """
    out = []
    for n in u.get('notes', []):
        t = re.sub(r'<[^>]+>', '', n['text'])
        m = re.search(r'Pufend\w*\.?[^§]{0,30}?(?:§\.|th\.)\s*((?:\d+[\s.,&]*)+)', t)
        if m: out += ['HAB87:S.%s' % x for x in re.findall(r'\d+', m.group(1))]
    return [x for x in dict.fromkeys(out) if x in SEG]

if MODE == 'screen':
    out = sys.argv[2]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 8; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    cand = collections.defaultdict(list); why = collections.defaultdict(set)
    for key, u in U.items():
        if key.startswith('REL24:'):
            for x in hab_cites(u)[:3]: cand[key].append(x); why[(key, x)].add('cited in Thomasius\'s note')
    for v in ESS:
        pairs = []
        for key in U:
            if not key.startswith(v + ':') or key not in EN or len(U[key]['text']) <= 300: continue
            uv = vec(collections.Counter(stems(EN[key])))
            for x in VEC:
                if not x.endswith(('.0', ':Tit', ':Ded')): pairs.append((cos(uv, VEC[x]), key, x))
        per_unit, per_sec, n = collections.Counter(), collections.Counter(), 0
        for c, key, x in sorted(pairs, reverse=True):
            if per_unit[key] >= 2 or per_sec[x] >= 2 or x in cand[key]: continue
            cand[key].append(x); why[(key, x)].add('vocabulary of the English %.2f' % c); per_unit[key] += 1; per_sec[x] += 1; n += 1
            if n == TOP: break
        # Grotius's English (1738) shares little vocabulary with the translation of 2007: for the 3 units of each essay closest to
        # a section of Grotius on religion and the state (II.20.44-51) or, for the preface of 1707, of his Prolegomena, that section
        REL = [x for x in VEC if (re.match(r'JBP46:Prol\.', x) if v == 'HNR07' else re.match(r'JBP46:II\.20\.(4[4-9]|5[01])$', x))]
        near = []
        for key in U:
            if not key.startswith(v + ':') or key not in EN or len(U[key]['text']) <= 300: continue
            uv = vec(collections.Counter(stems(EN[key]))); x = max(REL, key=lambda x: cos(uv, VEC[x])); near.append((cos(uv, VEC[x]), key, x))
        for c, key, x in sorted(near, reverse=True)[:3]:
            if x in cand[key]: continue
            cand[key].append(x); why[(key, x)].add('topic: Grotius %s; vocabulary of the English %.2f' % ('Prolegomena' if v == 'HNR07' else 'on religion, II.20.44-51', c))
    items = [{'unit': key, 'candidates': [{'key': c, 'why': sorted(why[(key, c)])} for c in cand[key]]} for key in ORDER if cand.get(key)]
    for b in range(0, len(items), per):
        its = items[b:b + per]; name = 'd%03d' % (b // per); o = []
        for k, it in enumerate(its):
            v = it['unit'].split(':')[0]
            o.append('=============== ITEM %d: %s ===============\nTHOMASIUS, %s, the unit:\n%s\n' % (k + 1, it['unit'], ENAME[v], full(U[it['unit']])))
            for c in it['candidates']: o.append(seg_block(c['key'], 3000).replace('\n', ' (%s)\n' % '; '.join(c['why']), 1))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(len(items), 'items;', sum(len(x['candidates']) for x in items), 'pairs', dict(collections.Counter(c['key'].split(':')[0] for x in items for c in x['candidates'])),
          dict(collections.Counter(x['unit'].split(':')[0] for x in items)), ';', (len(items) + per - 1) // per, 'batches')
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
                items.append({'unit': uid, 'source_ref': pr['key'], 'screen': {x: pr.get(x, '') for x in ('relation', 'source_answer', 'thomasius_answer')} | {'question': it.get('question', '')}})
    for b in range(0, len(items), 8):
        its = items[b:b + 8]; name = 'v%03d' % (b // 8); o = []
        for k, it in enumerate(its):
            sc = it['screen']; v = it['unit'].split(':')[0]
            o.append('=============== ITEM %d: %s × %s ===============\nTHOMASIUS, %s, the unit:\n%s\n' % (k + 1, it['unit'], it['source_ref'], ENAME[v], full(U[it['unit']])))
            o.append(seg_block(it['source_ref'], 15000))
            o.append('FIRST READER (check it; do not trust it): question: %s | relation: %s\nsource answer: %s\nThomasius answer: %s\n' % (
                sc.get('question', ''), sc.get('relation', ''), sc.get('source_answer', ''), sc.get('thomasius_answer', '')))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(dict(st), ';', len(items), 'flagged;', (len(items) + 7) // 8, 'batches')
    sys.exit()

vd, DATE = sys.argv[2:4]
def links(key): s = SEG[key]; return [['%s %s' % (TITLE[s['src']], s['locus']), '?ed=%s#%s' % (TID[s['src']], s['locus'])]]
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
        a = find(full(u), v.get('thomasius_passage', '')); b = find(s['text'], v.get('source_passage', ''))
        if not a: fails['Thomasius passage'] += 1; continue
        if not b: fails['source passage'] += 1; continue
        k = s['src']
        items.append({'vol': key[0].split(':')[0], 'unit': u['id'], 'text': TID[k], 'locus': '%s, %s' % (TITLE[k], s['locus']), 'sourceId': source_id(key[1]),
                      'relation': v['relation'], 'severity': int(v['severity']), 'question': (v.get('question') or ins[key]['screen']['question']).strip(),
                      'comment': v['comment'].strip(), 'passage': full(u)[a[0]:a[1]], 'sourcePassage': s['text'][b[0]:b[1]],
                      'confidence': round(float(v['confidence']), 2), 'family': {'JBP46': 'G', 'HAB87': 'P', 'THO88': 'T'}[k], 'links': links(key[1])})
order = {uid: i for i, uid in enumerate(ORDER)}
items.sort(key=lambda d: (order['%s:%s' % (d['vol'], d['unit'])], -d['severity']))
print(len(items), 'items', dict(collections.Counter(d['relation'] for d in items)), 'severity', dict(collections.Counter(d['severity'] for d in items)),
      'by essay and source', dict(collections.Counter((d['vol'], d['text']) for d in items)), 'dropped', dict(fails))
if '--write' in sys.argv:
    SRC = {'HAB87': "Pufendorf, De habitu religionis christianae ad vitam civilem (Bremen 1687), the collection's edition",
           'JBP46': "Grotius, De iure belli ac pacis (Amsterdam 1646), the collection's Latin edition",
           'THO88': "Thomasius, Institutiones jurisprudentiae divinae (1688), the collection's edition"}
    for vol, ed in ESS.items():
        for k, tid in TID.items():
            its = [dict((x, y) for x, y in d.items() if x != 'vol') for d in items if d['text'] == tid and d['vol'] == vol]
            if not its: continue
            how = ('the sections Thomasius\'s notes cite, and ' if vol == 'REL24' and k == 'HAB87' else '') + 'the units whose English shares the most vocabulary with the English of a section'
            P = {'format': 'nle-pass/1', 'edition': ed, 'text': tid, 'date': DATE,
                 'source': '%s: pairs screened by Claude Sonnet (%s), kept or rejected by Claude Opus' % (SRC[k], how), 'items': its}
            pd = os.path.join(ROOT, 'editions', ed, 'passes'); os.makedirs(pd, exist_ok=True)
            json.dump(P, open(os.path.join(pd, 'divergences-%s.json' % tid), 'w'), ensure_ascii=False, indent=1)
    print('written')
