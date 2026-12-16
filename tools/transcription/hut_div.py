# hut_div.py: the divergence layer of Hutcheson, Philosophiae moralis institutio compendiaria (Glasgow 1745), against Pufendorf,
# De officio hominis et civis (Lund 1673: OFF73) and Carmichael's own words in his edition of it (Edinburgh 1724: CAR24, the
# observations and Supplementa), as tools/transcription/ele_div.py does for the Elementorum and Grotius.
#   hut_div.py screen <out dir> [units per batch]: screen batches (LEAN_DIV_SCREEN_PROMPT_HUT.md). Candidates of an Institutio unit:
#     the sections of its reuse rows (the pass files); and, for the TOP units with the highest score, the two De officio sections and
#     the Carmichael segment most like it by vocabulary (tf-idf of word stems, cosine). At most 3, each cut at 3000 characters.
#   hut_div.py verify <screen dir> <out dir> [min confidence, default 0.4]: the flagged pairs in batches of 8 for
#     LEAN_DIV_VERIFY_PROMPT_HUT.md, each with the whole section (cut at 15000 characters).
#   hut_div.py write <verify dir> <date> [--write]: the kept verdicts (confidence >= 0.5) ->
#     editions/hutcheson-institutio-1745/passes/divergences-<text id>.json.
import sys, os, re, json, glob, collections, textwrap, math, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
ED = 'hutcheson-institutio-1745'; MODE = sys.argv[1]; TOP = 70
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units'] if u['div'] in ('I', 'II', 'III')}
TID = {'OFF73': 'pufendorf-de-officio-1673', 'CAR24': 'carmichael-supplementa-1724'}
NAME = {'OFF73': 'Pufendorf, De officio hominis et civis (Lund 1673, Latin)', 'CAR24': "Carmichael, observations and supplements on Pufendorf's De officio (Edinburgh 1724, Latin)"}
TITLE = {'OFF73': 'De officio', 'CAR24': 'Carmichael'}
SEG = {}
for u in json.load(open(os.path.join(ROOT, 'editions', TID['OFF73'], 'text.json')))['units']:
    if u.get('text') and u['kind'] != 'heading': SEG['OFF73:%s' % u['id']] = {'src': 'OFF73', 'locus': u['id'], 'unit': u['id'], 'text': u['text']}
for u in json.load(open(os.path.join(ROOT, 'editions', TID['CAR24'], 'text.json')))['units']:
    if u['div'] in ('Praef', 'S1', 'S2', 'S3', 'S4', 'App') and u.get('text') and u['kind'] != 'heading':
        SEG['CAR24:%s' % u['id']] = {'src': 'CAR24', 'locus': u['id'], 'unit': u['id'], 'text': u['text']}
    for k, n in enumerate(u.get('notes', [])):
        if len(n['text']) > 200:
            SEG['CAR24:%s.n%d' % (u['id'], k)] = {'src': 'CAR24', 'locus': '%s, observation %s' % (u['id'], n['mark']), 'unit': u['id'], 'note': k, 'text': n['text']}
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
def num(s):
    if s.isdigit(): return int(s)
    n = 0
    for i, c in enumerate(s):
        v = ROM[c]; n += -v if i + 1 < len(s) and ROM[s[i + 1]] > v else v
    return n
def roman(n):
    out = ''
    for v, r in ((100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += r; n -= v
    return out
N = r'([IVXLC]+|\d+)'
# "Grotium de jure belli,lib. 1. c. 2.", "Grotius de Jur. Belli lib. 2. cap. 2. sect. 2."
LOC = re.compile(r'lib\.\s*' + N + r'\.?\s*,?\s*c(?:ap)?\.\s*' + N + r'\.?(?:\s*,?\s*(?:sect|§)\.?\s*' + N + r')?', re.I)
def cites(text):
    """(source, section key or chapter key 'JBP46:II.2.*') for each citation of Grotius by book and chapter in the text."""
    out = []
    for m in re.finditer(r'\bGrot\w*', text):
        l = LOC.search(text, m.end(), m.end() + 60)
        if not l: continue
        b, c = num(l.group(1)), num(l.group(2))
        out.append(('JBP46', 'JBP46:%s.%d.%s' % (roman(b), c, l.group(3) and num(l.group(3)) or '*')))
    return out
# vocabulary: word stems (first five letters of the normalized word, words of five letters or more), tf-idf, cosine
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
def full(u): return u['text'] + ''.join('\n[note %s] %s' % (x['mark'], x['text']) for x in u.get('notes', []))
ORDER = list(U)

if MODE == 'screen':
    out = sys.argv[2]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 8; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    cand = collections.defaultdict(collections.Counter); why = collections.defaultdict(set); unknown = collections.Counter()
    UV = {uid: vec(collections.Counter(stems(full(u)))) for uid, u in U.items()}
    for k, tid in TID.items():
        fn = os.path.join(ROOT, 'editions', ED, 'passes', tid + '.json')
        if not os.path.exists(fn): continue
        for r in json.load(open(fn))['rows']:
            keys = [x for x, sg in SEG.items() if sg['src'] == k and sg['unit'] == r.get('toUnit')]
            if keys and r['unit'] in U:
                key = max(keys, key=lambda x: cos(UV[r['unit']], VEC[x])); cand[r['unit']][key] += 2; why[(r['unit'], key)].add('reuse: ' + r['label'])
    def best(uid, src, n): return sorted((x for x in VEC if SEG[x]['src'] == src), key=lambda x: -cos(UV[uid], VEC[x]))[:n]
    score = {uid: cos(UV[uid], VEC[best(uid, 'OFF73', 1)[0]]) for uid in U if len(U[uid]['text']) > 300}
    for uid in sorted(score, key=lambda uid: -score[uid])[:TOP]:
        for x in best(uid, 'OFF73', 2) + best(uid, 'CAR24', 1): cand[uid][x] += 1; why[(uid, x)].add('vocabulary %.2f' % cos(UV[uid], VEC[x]))
    items = [{'unit': uid, 'candidates': [{'key': c, 'why': sorted(why[(uid, c)])} for c, _ in cand[uid].most_common(3)]} for uid in ORDER if cand.get(uid)]
    for b in range(0, len(items), per):
        its = items[b:b + per]; name = 'd%03d' % (b // per); o = []
        for k, it in enumerate(its):
            o.append('=============== ITEM %d: %s ===============\nHUTCHESON, PHILOSOPHIAE MORALIS INSTITUTIO COMPENDIARIA (Latin, 1745), the section:\n%s\n' % (k + 1, it['unit'], full(U[it['unit']])))
            for c in it['candidates']: o.append(seg_block(c['key'], 3000).replace('\n', ' (%s)\n' % '; '.join(c['why']), 1))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(len(items), 'items;', sum(len(x['candidates']) for x in items), 'pairs', dict(collections.Counter(c['key'].split(':')[0] for x in items for c in x['candidates'])),
          ';', (len(items) + per - 1) // per, 'batches; citations to sections not found', dict(unknown))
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
    for b in range(0, len(items), 8):
        its = items[b:b + 8]; name = 'v%03d' % (b // 8); o = []
        for k, it in enumerate(its):
            sc = it['screen']
            o.append('=============== ITEM %d: %s × %s ===============\nHUTCHESON, PHILOSOPHIAE MORALIS INSTITUTIO COMPENDIARIA (Latin, 1745), the section:\n%s\n' % (k + 1, it['unit'], it['source_ref'], full(U[it['unit']])))
            o.append(seg_block(it['source_ref'], 15000))
            o.append('FIRST READER (check it; do not trust it): question: %s | relation: %s\nsource answer: %s\nHutcheson answer: %s\n' % (
                sc.get('question', ''), sc.get('relation', ''), sc.get('source_answer', ''), sc.get('hutcheson_answer', '')))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(dict(st), ';', len(items), 'flagged;', (len(items) + 7) // 8, 'batches')
    sys.exit()

vd, DATE = sys.argv[2:4]
def links(key, off):
    s = SEG[key]; return [['%s %s' % (TITLE[s['src']], s['locus']), '?ed=%s#%s' % (TID[s['src']], s['unit'])]]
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
        a = find(full(u), v.get('hutcheson_passage', '')); b = find(s['text'], v.get('source_passage', ''))
        if not a: fails['Latin passage'] += 1; continue
        if not b: fails['source passage'] += 1; continue
        k = s['src']
        items.append({'unit': u['id'], 'text': TID[k], 'locus': '%s, %s' % (TITLE[k], s['locus']), 'sourceId': source_id(key[1]),
                      'relation': v['relation'], 'severity': int(v['severity']), 'question': (v.get('question') or ins[key]['screen']['question']).strip(),
                      'comment': v['comment'].strip(), 'passage': full(u)[a[0]:a[1]], 'sourcePassage': s['text'][b[0]:b[1]],
                      'confidence': round(float(v['confidence']), 2), 'family': 'P' if k == 'OFF73' else 'Cm', 'links': links(key[1], b[0])})
order = {uid: i for i, uid in enumerate(ORDER)}
items.sort(key=lambda d: (order[d['unit']], -d['severity']))
print(len(items), 'items', dict(collections.Counter(d['relation'] for d in items)), 'severity', dict(collections.Counter(d['severity'] for d in items)),
      'by source', dict(collections.Counter(d['text'] for d in items)), 'dropped', dict(fails))
if '--write' in sys.argv:
    SRC = {'OFF73': "Pufendorf, De officio hominis et civis (Lund 1673), the collection's Latin edition",
           'CAR24': "Carmichael's observations and supplements on De officio (Edinburgh 1724), the collection's Latin edition"}
    for k, tid in TID.items():
        its = [d for d in items if d['text'] == tid]
        if not its: continue
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': DATE,
             'source': '%s: pairs screened by Claude Sonnet on the sections that reuse it or share the most vocabulary with De officio (%d sections), kept or rejected by Claude Opus' % (SRC[k], TOP), 'items': its}
        json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-%s.json' % tid), 'w'), ensure_ascii=False, indent=1)
    print('written')
