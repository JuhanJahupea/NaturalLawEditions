# culverwell_suarez.py: the parallels between Culverwell's Discourse of the Light of Nature (1652, English) and Suárez's De legibus
# (1612, Latin), books I and II, where Culverwell gives Suárez's doctrine of law, eternal law, natural law and the law of nations
# in his own English. The verbatim Latin rows are found by suarez_shared.py (step S); this pass reads the English against the Latin.
#   culverwell_suarez.py batches <dir> [items per batch]: batches for LEAN_PARALLEL_PROMPT_CULVERWELL.md. The items: the units of
#     chapters IV-X. Candidates of a unit: the three De legibus sections of its range (below) nearest by vocabulary (tf-idf of
#     5-letter word stems of words of six letters or more: Culverwell's Latin quotations and the Latin roots of his English), and
#     the sections the S rows of the unit point to; at most four.
#   culverwell_suarez.py write <dir> <date> [--write]: the rows join the S rows in
#     editions/culverwell-light-of-nature-1652/passes/suarez-de-legibus-1612.json as step P (a row over an S row's stretch is
#     dropped); the pairs the reader marked partly or diverges -> <dir>/flags.json, for the divergence check.
import sys, os, re, json, glob, collections, math, textwrap, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
from merge_find import find
ED = 'culverwell-light-of-nature-1652'; LEG = 'suarez-de-legibus-1612'; MODE, D = sys.argv[1], sys.argv[2]
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
L = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', LEG, 'text.json')))['units'] if u['kind'] == 'section'}
PASS = os.path.join(ROOT, 'editions', ED, 'passes', LEG + '.json')
TITLE = {d['key']: d.get('chapterTitle', '') for d in json.load(open(os.path.join(ROOT, 'editions', LEG, 'edition.json')))['divisions']}
# Culverwell's chapter -> the De legibus chapters it may draw on
RANGE = {'IV': ['I.%d' % k for k in range(1, 19)], 'V': ['II.%d' % k for k in range(1, 5)], 'VI': ['II.%d' % k for k in range(5, 21)],
         'VII': ['II.%d' % k for k in range(5, 21)], 'VIII': ['II.%d' % k for k in range(5, 9)], 'IX': ['II.%d' % k for k in range(5, 9)],
         'X': ['II.%d' % k for k in range(17, 21)]}
def chap(k): return '.'.join(k.split('.')[:2])
def fold(w):
    w = unicodedata.normalize('NFD', w.lower().replace('æ', 'ae').replace('œ', 'oe').replace('ſ', 's'))
    return ''.join(c for c in w if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u')
def bag(t): return collections.Counter(fold(w)[:5] for w in re.findall(r'[A-Za-zÀ-ÿæœſ]+', t) if len(w) >= 6)
DOCS = {k: bag(u['text']) for k, u in L.items()}
DF = collections.Counter(w for b in DOCS.values() for w in b); NDOC = len(DOCS)
def vec(b):
    v = {w: (1 + math.log(c)) * math.log(NDOC / (1 + DF[w])) for w, c in b.items() if DF.get(w)}
    z = math.sqrt(sum(x * x for x in v.values())) or 1; return {w: x / z for w, x in v.items()}
DV = {k: vec(b) for k, b in DOCS.items()}
def cos(a, b): return sum(x * b.get(w, 0) for w, x in a.items())
def wrap(out): return '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
def srows(): return [r for r in json.load(open(PASS))['rows'] if r.get('step') != 'P']

if MODE == 'batches':
    per = int(sys.argv[3]) if len(sys.argv) > 3 else 10; os.makedirs(D + '/in', exist_ok=True); os.makedirs(D + '/out', exist_ok=True)
    anchor = collections.defaultdict(list)
    for r in srows():
        if r['toUnit'] not in anchor[r['unit']]: anchor[r['unit']].append(r['toUnit'])
    items = []; st = collections.Counter()
    for uid, u in U.items():
        if u['div'] not in RANGE: continue
        pool = [k for k in L if chap(k) in RANGE[u['div']]]; v = vec(bag(u['text']))
        top = sorted(pool, key=lambda k: -cos(v, DV[k]))[:3]
        cands = [k for k in anchor.get(uid, []) if k in L] + [k for k in top if k not in anchor.get(uid, [])]
        cands = cands[:4]; st['anchored'] += len([k for k in anchor.get(uid, []) if k in cands]); st['pairs'] += len(cands)
        items.append({'unit': uid, 'candidates': cands})
    for b in range(0, len(items), per):
        its = items[b:b + per]; name = 'p%03d' % (b // per); o = []
        for k, it in enumerate(its):
            o.append('=============== ITEM %d: %s ===============\nCULVERWELL, A DISCOURSE OF THE LIGHT OF NATURE (English, 1652), %s\n%s\n' %
                     (k + 1, it['unit'], 'chapter ' + U[it['unit']]['div'], U[it['unit']]['text']))
            for c in it['candidates']:
                o.append('--- CANDIDATE %s ---\n[Suárez, De legibus (Latin, 1612), book %s, chapter %s, section %s: %s]\n%s\n' %
                         (c, *c.split('.'), TITLE.get(chap(c), ''), L[c]['text']))
        open('%s/in/%s.txt' % (D, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (D, name), 'w'), ensure_ascii=False)
    print(len(items), 'items;', dict(st), ';', (len(items) + per - 1) // per, 'batches;', sum(len(open(f).read()) for f in glob.glob(D + '/in/p*.txt')), 'characters')
    sys.exit()

DATE = sys.argv[3]
ins = {it['unit']: it['candidates'] for f in sorted(glob.glob(D + '/in/p*.json')) for it in json.load(open(f))}
order = {uid: i for i, uid in enumerate(U)}
rows, flags, fails, st = [], [], collections.Counter(), collections.Counter()
LABELS = {'translation', 'close paraphrase', 'loose paraphrase', 'shared argument'}
for f in sorted(glob.glob(D + '/out/p*.json')):
    for it in json.load(open(f))['items']:
        uid = it.get('unit')
        if uid not in ins: fails['unknown unit'] += 1; continue
        for pr in it.get('pairs', []):
            key = pr.get('key')
            if key not in ins[uid] or not pr.get('parallel'): st['not parallel'] += 1; continue
            st['parallel'] += 1
            for r in pr.get('rows', [])[:3]:
                a = find(U[uid]['text'], r.get('culverwell', '')); b = find(L[key]['text'], r.get('latin', ''))
                if not a: fails['Culverwell passage not found'] += 1; continue
                if not b: fails['Latin passage not found'] += 1; continue
                conf = round(min(0.95, max(0.3, float(r.get('confidence', 0.5)))), 2)
                lab = r.get('label') if r.get('label') in LABELS else 'shared argument'
                rows.append({'unit': uid, 'at': [['t', a[0], a[1]]], 'family': 'U', 'work': 'Suárez, De legibus (1612)', 'locus': key, 'page': '',
                             'inNote': False, 'label': lab, 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': 'P',
                             'passage': U[uid]['text'][a[0]:a[1]], 'source': L[key]['text'][b[0]:b[1]], 'links': [], 'toUnit': key})
            if pr.get('relation') in ('partly', 'diverges'):
                flags.append({'unit': uid, 'source_ref': 'LEG:' + key, 'screen': {x: pr.get(x, '') for x in ('relation', 'question', 'confidence')} |
                              {'source_answer': pr.get('suarez_answer', ''), 'culverwell_answer': pr.get('culverwell_answer', '')}})
            st[pr.get('relation') or 'none'] += 1
S = srows()
rows.sort(key=lambda r: (order[r['unit']], r['at'][0][1], -r['confidence']))
keep = []
for r in rows:
    if any(q['unit'] == r['unit'] and q['at'][0][1] < r['at'][0][2] and r['at'][0][1] < q['at'][0][2] for q in keep + S): fails['overlap'] += 1; continue
    keep.append(r)
json.dump(flags, open(os.path.join(D, 'flags.json'), 'w'), ensure_ascii=False, indent=0)
print('pairs', dict(st), '| rows', len(keep), dict(collections.Counter(r['label'] for r in keep)), dict(collections.Counter(r['status'] for r in keep)),
      'units', len({r['unit'] for r in keep}), '| flags', len(flags), '| dropped', dict(fails))
if '--write' in sys.argv:
    P = json.load(open(PASS)); P['date'] = DATE
    P['table']['steps']['P'] = ("Parallels, English against Latin: for each unit of chapters IV-X, the De legibus sections of the matching chapters nearest "
                                "by shared stems and those the S rows name; read by Claude Sonnet, who quotes both passages (tools/transcription/culverwell_suarez.py, "
                                "LEAN_PARALLEL_PROMPT_CULVERWELL.md)")
    keep = sorted(S + keep, key=lambda r: (order[r['unit']], r['at'][0][1]))
    base = max([r['id'] for r in S] + [0])
    n = 0
    for r in keep:
        if r['step'] == 'P': n += 1; r['id'] = 30000 + n
    P['rows'] = [dict({'id': r.pop('id')}, **r) for r in keep]
    json.dump(P, open(PASS, 'w'), ensure_ascii=False, indent=1)
    print('written', len(P['rows']))
