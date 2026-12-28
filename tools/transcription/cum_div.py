# cum_div.py: the divergence layer of Cumberland, De legibus naturae (London 1672), against Grotius, De iure belli ac pacis
# (1646, Latin: JBP46), as tools/transcription/hei_div.py does for Heineccius.
#   cum_div.py screen <out dir> [units per batch]: screen batches (LEAN_DIV_SCREEN_PROMPT_CUM.md). Candidates of a Cumberland unit:
#     the Grotius sections it cites ("Grotium de jure belli, lib. 1. c. 2." names a chapter: its two sections with the most words in
#     common with the unit; "lib. 2. cap. 2. sect. 2." names a section); the sections of its reuse rows (the pass file); and, for the
#     60 units with the highest score, the Grotius section most like it by vocabulary (tf-idf of word stems, cosine; chapter heads
#     left out); Prol.1, which names Grotius's proof from testimonies, gets Prolegomena § 41 and I.1.12. At most 3,
#     each cut at 3000 characters. Maxwell's English of the unit (1727) goes with it. Writes <out>/in/dNNN.txt and dNNN.json.
#     --all [--skip <earlier screen dir>] [--min <score>]: every unit with English instead, as the comment at --all says (the Latin
#     cut at 7000 characters, the English and each section at 2500); --min: no vocabulary pair below this cosine.
#   cum_div.py verify <screen dir> <out dir> [min confidence, default 0.4] [--skip <earlier verify dir>]: the flagged pairs in
#     batches of 8 for LEAN_DIV_VERIFY_PROMPT_CUM.md, each with the whole section (cut at 15000 characters); --skip leaves out the
#     pairs an earlier verification holds.
#   cum_div.py write <verify dir>[,<verify dir>...] <date> [--write]: the kept verdicts (confidence >= 0.5) ->
#     editions/cumberland-de-legibus-1672/passes/divergences-grotius-de-jure-belli-1646.json.
import sys, os, re, json, glob, collections, textwrap, math, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
ED = 'cumberland-de-legibus-1672'; MODE = sys.argv[1]
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units'] if u['kind'] in ('section', 'front')}
EN = {k: ' '.join(v['sents']) for k, v in json.load(open(os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')))['units'].items()}
TID = {'JBP46': 'grotius-de-jure-belli-1646'}
NAME = {'JBP46': 'Grotius, De iure belli ac pacis (Amsterdam 1646, Latin)'}
TITLE = {'JBP46': 'De iure belli ac pacis'}
SEG = {}
for k in ('JBP46',):
    for u in json.load(open(os.path.join(ROOT, 'editions', TID[k], 'text.json')))['units']:
        if u.get('text'): SEG['%s:%s' % (k, u['id'])] = {'src': k, 'locus': u['id'], 'text': u['text']}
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
    for uid, u in U.items():
        for k, key in cites(full(u)):
            if key.endswith('*'):
                ch = [x for x in SEG if x.startswith(key[:-1]) and not x.endswith('.0')]
                for x in sorted(ch, key=lambda x: -cos(UV[uid], VEC[x]))[:2]: cand[uid][x] += 2; why[(uid, x)].add('cited: chapter ' + key[6:-2])
            elif key in SEG: cand[uid][key] += 2; why[(uid, key)].add('cited')
            else: unknown[k] += 1
    fn = os.path.join(ROOT, 'editions', ED, 'passes', TID['JBP46'] + '.json')
    for r in json.load(open(fn))['rows']:
        key = 'JBP46:%s' % r.get('toUnit', '')
        if key in SEG and r['unit'] in U: cand[r['unit']][key] += 1; why[(r['unit'], key)].add('reuse: ' + r['label'])
    # Prol.1 names Grotius's proof of natural law from the testimonies of authors and the consent of nations (a posteriori)
    for uid, key in (('Prol.1', 'JBP46:Prol.41'), ('Prol.1', 'JBP46:I.1.12')): cand[uid][key] += 2; why[(uid, key)].add('named: method')
    best = {uid: max((x for x in VEC if not x.endswith('.0')), key=lambda x: cos(UV[uid], VEC[x])) for uid in U if EN.get(uid)}
    top = sorted(best, key=lambda uid: -cos(UV[uid], VEC[best[uid]]))[:60]
    for uid in top: cand[uid][best[uid]] += 1; why[(uid, best[uid])].add('vocabulary %.2f' % cos(UV[uid], VEC[best[uid]]))
    CAPL, CAPE, CAPS = 1000000, 4000, 3000
    if '--all' in sys.argv:
        # every § with English (2026-12-24, open problem 32.8): its section of Grotius with the most words in common and, for the
        # Prolegomena and Chapters I and V, the closest of Grotius's sections on the ground of natural law and its obligation
        # (Prolegomena §§ 6-16, I.1.9-I.1.17); the pairs of an earlier screen (--skip <its dir>) are left out
        old = {(it['unit'], c['key']) for f in glob.glob(sys.argv[sys.argv.index('--skip') + 1] + '/in/d*.json') for it in json.load(open(f))
               for c in it['candidates']} if '--skip' in sys.argv else set()
        MINV = float(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 0.0
        OBL = [x for x in VEC if re.match(r'JBP46:(Prol\.(?:[6-9]|1[0-6])|I\.1\.(?:9|1[0-7]))$', x)]
        cand = collections.defaultdict(collections.Counter)
        for uid in ORDER:
            if not EN.get(uid): continue
            ks = [(best[uid], 'vocabulary %.2f' % cos(UV[uid], VEC[best[uid]]))] if cos(UV[uid], VEC[best[uid]]) >= MINV else []
            if uid.split('.')[0] in ('Prol', 'I', 'V'):
                o = max(OBL, key=lambda x: cos(UV[uid], VEC[x])); ks.append((o, 'obligation sections %.2f' % cos(UV[uid], VEC[o])))
            for k, w in ks:
                if (uid, k) in old or k in cand[uid]: continue
                cand[uid][k] = 1; why[(uid, k)] = {w}
        CAPL, CAPE, CAPS = 7000, 2500, 2500
    items = [{'unit': uid, 'candidates': [{'key': c, 'why': sorted(why[(uid, c)])} for c, _ in cand[uid].most_common(3)]} for uid in ORDER if cand.get(uid)]
    for b in range(0, len(items), per):
        its = items[b:b + per]; name = 'd%03d' % (b // per); o = []
        for k, it in enumerate(its):
            o.append('=============== ITEM %d: %s ===============\nCUMBERLAND, DE LEGIBUS NATURAE (Latin, 1672), the §:\n%s\n' % (k + 1, it['unit'], cap(full(U[it['unit']]), CAPL)))
            o.append("MAXWELL'S ENGLISH OF THE § (1727; for orientation only, do not quote it; his § numbers can differ):\n%s\n" % cap(EN.get(it['unit'], ''), CAPE))
            for c in it['candidates']: o.append(seg_block(c['key'], CAPS).replace('\n', ' (%s)\n' % '; '.join(c['why']), 1))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(len(items), 'items;', sum(len(x['candidates']) for x in items), 'pairs', dict(collections.Counter(c['key'].split(':')[0] for x in items for c in x['candidates'])),
          ';', (len(items) + per - 1) // per, 'batches; citations to sections not found', dict(unknown))
    sys.exit()

if MODE == 'verify':
    A = [a for i, a in enumerate(sys.argv) if a != '--skip' and sys.argv[i - 1] != '--skip']
    SKIP = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == '--skip']
    sd, out = A[2:4]; MINC = float(A[4]) if len(A) > 4 else 0.4; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    items, st = [], collections.Counter()
    # --skip <verify dir>: the pairs an earlier verification already holds
    seen = {(it['unit'], it['source_ref']) for d in SKIP for f in glob.glob(d + '/in/v*.json') for it in json.load(open(f))}
    for f in sorted(glob.glob(sd + '/out/d*.json')):
        for it in json.load(open(f))['items']:
            uid = it.get('unit')
            for pr in it.get('pairs', []):
                st[pr.get('relation') if pr.get('same_question') else 'other'] += 1
                if not pr.get('same_question') or pr.get('relation') not in ('diverges', 'partly'): continue
                if float(pr.get('confidence', 0)) < MINC or pr.get('key') not in SEG or uid not in U or (uid, pr['key']) in seen: continue
                seen.add((uid, pr['key']))
                items.append({'unit': uid, 'source_ref': pr['key'], 'screen': {x: pr.get(x, '') for x in ('relation', 'source_answer', 'cumberland_answer')} | {'question': it.get('question', '')}})
    for b in range(0, len(items), 8):
        its = items[b:b + 8]; name = 'v%03d' % (b // 8); o = []
        for k, it in enumerate(its):
            sc = it['screen']
            o.append('=============== ITEM %d: %s × %s ===============\nCUMBERLAND, DE LEGIBUS NATURAE (Latin, 1672), the §:\n%s\n' % (k + 1, it['unit'], it['source_ref'], full(U[it['unit']])))
            o.append("MAXWELL'S ENGLISH OF THE § (1727; for orientation only, do not quote it; his § numbers can differ):\n%s\n" % cap(EN.get(it['unit'], ''), 4000))
            o.append(seg_block(it['source_ref'], 15000))
            o.append('FIRST READER (check it; do not trust it): question: %s | relation: %s\nsource answer: %s\nCumberland answer: %s\n' % (
                sc.get('question', ''), sc.get('relation', ''), sc.get('source_answer', ''), sc.get('cumberland_answer', '')))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(dict(st), ';', len(items), 'flagged;', (len(items) + 7) // 8, 'batches')
    sys.exit()

vd, DATE = sys.argv[2:4]; VD = vd.split(',')   # several verify dirs, comma-separated (the first screen's, then the second's)
def links(key, off):
    s = SEG[key]; return [['%s %s' % (TITLE[s['src']], s['locus']), '?ed=%s#%s' % (TID[s['src']], s['locus'])]]
def source_id(key): k, loc = key.split(':', 1); return '%s.%s' % (k, loc)
ins = {(it['unit'], it['source_ref']): it for d in VD for f in sorted(glob.glob(d + '/in/v*.json')) for it in json.load(open(f))}
items, fails, seen = [], collections.Counter(), set()
for f in [f for d in VD for f in sorted(glob.glob(d + '/out/v*.json'))]:
    for v in json.load(open(f))['items']:
        if v.get('verdict') != 'keep': fails['rejected'] += 1; continue
        if float(v.get('confidence', 0)) < 0.5: fails['below 0.5'] += 1; continue
        key = (v.get('unit'), v.get('source_ref'))
        if key not in ins or key in seen: fails['unknown or repeated pair'] += 1; continue
        seen.add(key); u = U[key[0]]; s = SEG[key[1]]
        a = find(full(u), v.get('cumberland_passage', '')); b = find(s['text'], v.get('source_passage', ''))
        if not a: fails['Latin passage'] += 1; continue
        if not b: fails['source passage'] += 1; continue
        k = s['src']
        items.append({'unit': u['id'], 'text': TID[k], 'locus': '%s, %s' % (TITLE[k], s['locus']), 'sourceId': source_id(key[1]),
                      'relation': v['relation'], 'severity': int(v['severity']), 'question': (v.get('question') or ins[key]['screen']['question']).strip(),
                      'comment': v['comment'].strip(), 'passage': full(u)[a[0]:a[1]], 'sourcePassage': s['text'][b[0]:b[1]],
                      'confidence': round(float(v['confidence']), 2), 'family': 'G' if k == 'JBP46' else 'P', 'links': links(key[1], b[0])})
order = {uid: i for i, uid in enumerate(ORDER)}
items.sort(key=lambda d: (order[d['unit']], -d['severity']))
print(len(items), 'items', dict(collections.Counter(d['relation'] for d in items)), 'severity', dict(collections.Counter(d['severity'] for d in items)),
      'by source', dict(collections.Counter(d['text'] for d in items)), 'dropped', dict(fails))
if '--write' in sys.argv:
    SRC = {'JBP46': "Grotius, De iure belli ac pacis (Amsterdam 1646), the collection's Latin edition"}
    for k, tid in TID.items():
        its = [d for d in items if d['text'] == tid]
        if not its: continue
        # many items of the second screen record one disagreement; each stays where Cumberland makes it (2026-12-28)
        ONE = ['Prol.4', 'Prol.15', 'Prol.16', 'I.12', 'IV.2', 'V.3', 'V.4', 'V.5', 'V.11', 'V.24', 'V.27', 'V.42', 'V.44', 'V.58']
        note = ''
        if len(VD) > 1:
            assert all(any(d['unit'] == x and d['locus'].endswith(' I.1.10') for d in its) for x in ONE), 'a § of the I.1.10 note has no item'
            note = ('. %d items (%s) record one disagreement with Grotius I.1.10, each where Cumberland makes it: Grotius marks a law of nature '
                    "by an act's agreement or disagreement with rational nature, which God therefore commands or forbids; Cumberland by the act's "
                    'effect on the common good, made a law by the rewards and punishments God has joined to it') % (len(ONE), ', '.join(ONE))
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': DATE,
             'source': '%s: pairs screened by Claude Sonnet on the §§ that cite the section or chapter, reuse it, or share the most vocabulary with it (60 §§)%s, kept or rejected by Claude Opus%s' % (
                 SRC[k], '; then (2026-12-28) every other § with English against the Grotius sections it cites or shares the most vocabulary with' if len(VD) > 1 else '', note), 'items': its}
        json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-%s.json' % tid), 'w'), ensure_ascii=False, indent=1)
    print('written')
