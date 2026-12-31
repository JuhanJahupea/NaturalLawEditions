# ele_div.py: the divergence layer of Pufendorf, Elementorum jurisprudentiae universalis (Cambridge 1672), against Grotius,
# De iure belli ac pacis (1646, Latin: JBP46), as tools/transcription/cum_div.py does for Cumberland.
#   ele_div.py screen <out dir> [units per batch]: screen batches (LEAN_DIV_SCREEN_PROMPT_ELE.md). Candidates of an Elementorum unit:
#     the Grotius sections it cites by book and chapter; the sections of its reuse rows (the pass file); and, for the TOP units with
#     the highest score, the Grotius section most like it by vocabulary (tf-idf of word stems, cosine; chapter heads left out).
#     At most 3, each cut at 3000 characters. Writes <out>/in/dNNN.txt and dNNN.json.
#   ele_div.py verify <screen dir> <out dir> [min confidence, default 0.4] [--skip <earlier verify dir>] [--follows <max>]: the
#     flagged pairs in batches of 8 for LEAN_DIV_VERIFY_PROMPT_ELE.md, each with the whole section (cut at 15000 characters);
#     --skip leaves out the pairs an earlier verification holds; --follows adds the pairs the first reader judged `follows`
#     with a confidence of at most <max> (the second screen, 2026-12-30: 0.45).
#     --all --skip <earlier screen dir> (2026-12-30, open problem 31.6): every unit instead, each with the Grotius section that
#     shares the most vocabulary with it, unless the earlier screen holds that pair. The preface is one item, "Praef" (its six page
#     units joined, while the units are pages). The Latin cut at 6000 characters, each section at 2500.
#   ele_div.py write <verify dir>[,<verify dir>...] <date> [--write]: the kept verdicts (confidence >= 0.5) ->
#     editions/pufendorf-elementorum-1672/passes/divergences-grotius-de-jure-belli-1646.json. Several verify dirs: the first
#     screen's, then the second's. A passage the texts no longer hold word for word is placed by its first and last words
#     (a later correction of the Grotius text: II.12.13 "recipit" read "recepit", 2026-12-30).
import sys, os, re, json, glob, collections, textwrap, math, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
ED = 'pufendorf-elementorum-1672'; MODE = sys.argv[1]; TOP = 40
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units'] if u['kind'] in ('section', 'front', 'page')}
# the preface, while its units are the six printed pages, is one item of the screen: the pages joined, a word cut at a page end made whole
PAGES = [u for u in U.values() if u['kind'] == 'page' and u['id'].startswith('Praef.')]
PRAEF = None
if PAGES:
    t = ''
    for u in PAGES: t = t[:-1] + u['text'] if t.endswith('-') and u['text'][:1].islower() else (t + ' ' + u['text']).strip()
    PRAEF = {'id': 'Praef', 'kind': 'front', 'text': t}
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
    best = {uid: max((x for x in VEC if not x.endswith('.0')), key=lambda x: cos(UV[uid], VEC[x])) for uid in U if len(U[uid]['text']) > 300}
    top = sorted(best, key=lambda uid: -cos(UV[uid], VEC[best[uid]]))[:TOP]
    for uid in top: cand[uid][best[uid]] += 1; why[(uid, best[uid])].add('vocabulary %.2f' % cos(UV[uid], VEC[best[uid]]))
    CAPL, CAPS, ORD = 10 ** 6, 3000, ORDER
    if '--all' in sys.argv:
        # every unit (2026-12-30, open problem 31.6): the section of Grotius with the most words in common, unless the earlier screen
        # (--skip <its dir>) holds that pair; the preface pages as one item
        old = {(it['unit'], c['key']) for f in glob.glob(sys.argv[sys.argv.index('--skip') + 1] + '/in/d*.json') for it in json.load(open(f))
               for c in it['candidates']} if '--skip' in sys.argv else set()
        if PRAEF:
            for u in PAGES: del U[u['id']]
            U = dict([('Praef', PRAEF)] + list(U.items())) if 'Ded' not in U else dict(sum(([(k, v)] + ([('Praef', PRAEF)] if k == 'Ded' else []) for k, v in U.items()), []))
        ORD = list(U); UV = {uid: vec(collections.Counter(stems(full(u)))) for uid, u in U.items()}
        keys = [x for x in VEC if not x.endswith('.0')]
        cand = collections.defaultdict(collections.Counter); why = collections.defaultdict(set)
        for uid in ORD:
            k = max(keys, key=lambda x: cos(UV[uid], VEC[x]))
            if (uid, k) in old: continue
            cand[uid][k] = 1; why[(uid, k)] = {'vocabulary %.2f' % cos(UV[uid], VEC[k])}
        CAPL, CAPS = 6000, 2500
    items = [{'unit': uid, 'candidates': [{'key': c, 'why': sorted(why[(uid, c)])} for c, _ in cand[uid].most_common(3)]} for uid in ORD if cand.get(uid)]
    for b in range(0, len(items), per):
        its = items[b:b + per]; name = 'd%03d' % (b // per); o = []
        for k, it in enumerate(its):
            o.append('=============== ITEM %d: %s ===============\nPUFENDORF, ELEMENTORUM JURISPRUDENTIAE UNIVERSALIS (Latin, 1672), the §:\n%s\n' % (k + 1, it['unit'], cap(full(U[it['unit']]), CAPL)))
            for c in it['candidates']: o.append(seg_block(c['key'], CAPS).replace('\n', ' (%s)\n' % '; '.join(c['why']), 1))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(len(items), 'items;', sum(len(x['candidates']) for x in items), 'pairs', dict(collections.Counter(c['key'].split(':')[0] for x in items for c in x['candidates'])),
          ';', (len(items) + per - 1) // per, 'batches; citations to sections not found', dict(unknown))
    sys.exit()

if MODE == 'verify':
    OPT = {'--skip', '--follows'}; A = [a for i, a in enumerate(sys.argv) if a not in OPT and sys.argv[i - 1] not in OPT]
    sd, out = A[2:4]; MINC = float(A[4]) if len(A) > 4 else 0.4; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    FOL = float(sys.argv[sys.argv.index('--follows') + 1]) if '--follows' in sys.argv else -1
    items, st = [], collections.Counter()
    # --skip <verify dir>: the pairs an earlier verification already holds
    seen = {(it['unit'], it['source_ref']) for i, a in enumerate(sys.argv) if a == '--skip' for f in glob.glob(sys.argv[i + 1] + '/in/v*.json') for it in json.load(open(f))}
    for f in sorted(glob.glob(sd + '/out/d*.json')):
        for it in json.load(open(f))['items']:
            uid = it.get('unit')
            for pr in it.get('pairs', []):
                st[pr.get('relation') if pr.get('same_question') else 'other'] += 1
                if not pr.get('same_question'): continue
                c = float(pr.get('confidence', 0))
                if not (pr.get('relation') in ('diverges', 'partly') and c >= MINC or pr.get('relation') == 'follows' and c <= FOL): continue
                if pr.get('key') not in SEG or uid not in U or (uid, pr['key']) in seen: continue
                seen.add((uid, pr['key']))
                items.append({'unit': uid, 'source_ref': pr['key'], 'screen': {x: pr.get(x, '') for x in ('relation', 'source_answer', 'pufendorf_answer')} | {'question': it.get('question', '')}})
    for b in range(0, len(items), 8):
        its = items[b:b + 8]; name = 'v%03d' % (b // 8); o = []
        for k, it in enumerate(its):
            sc = it['screen']
            o.append('=============== ITEM %d: %s × %s ===============\nPUFENDORF, ELEMENTORUM JURISPRUDENTIAE UNIVERSALIS (Latin, 1672), the §:\n%s\n' % (k + 1, it['unit'], it['source_ref'], full(U[it['unit']])))
            o.append(seg_block(it['source_ref'], 15000))
            o.append('FIRST READER (check it; do not trust it): question: %s | relation: %s\nsource answer: %s\nPufendorf answer: %s\n' % (
                sc.get('question', ''), sc.get('relation', ''), sc.get('source_answer', ''), sc.get('pufendorf_answer', '')))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(dict(st), ';', len(items), 'flagged;', (len(items) + 7) // 8, 'batches')
    sys.exit()

vd, DATE = sys.argv[2:4]; VD = vd.split(',')   # several verify dirs, comma-separated (the first screen's, then the second's)
def place(hay, needle):
    """find(), then (a later correction of the text inside the passage) its first and last words (up to six each, leaving at least
    one word between them), the span at most 15% longer or shorter than the passage."""
    r = find(hay, needle)
    if r or not needle: return r
    w = needle.split(); k = min(6, (len(w) - 1) // 2)
    if k < 3: return None
    a, b = ' '.join(w[:k]), ' '.join(w[-k:]); i = hay.find(a); j = hay.find(b, i + 1) if i >= 0 else -1
    if i < 0 or j < 0 or abs((j + len(b) - i) - len(needle)) > 0.15 * len(needle): return None
    return [i, j + len(b), 0.9]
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
        a = place(full(u), v.get('pufendorf_passage', '')); b = place(s['text'], v.get('source_passage', ''))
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
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': DATE,
             'source': '%s: pairs screened by Claude Sonnet on the §§ that cite the section or chapter, reuse it, or share the most vocabulary with it (%d §§), kept or rejected by Claude Opus%s' % (
                 SRC[k], TOP, '; then (2026-12-30) every unit, the preface as one, against the section of Grotius with the most vocabulary in '
                 'common, unless the first screen held that pair (299 pairs), screened by Claude Sonnet; its pairs marked diverges or partly, '
                 'and those marked follows with a confidence of 0.45 or less, kept or rejected by Claude Opus' if len(VD) > 1 else ''), 'items': its}
        json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-%s.json' % tid), 'w'), ensure_ascii=False, indent=1)
    print('written')
