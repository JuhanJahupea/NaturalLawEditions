# tho_div.py: the divergence layer of Thomasius, Institutiones jurisprudentiae divinae (Frankfurt and Leipzig 1688), against Pufendorf,
# De officio hominis et civis (Lund 1673: OFF73) and Grotius, De iure belli ac pacis (Amsterdam 1646: JBP46), as
# tools/transcription/hut_div.py does for Hutcheson's Institutio.
#   tho_div.py screen <out dir> [units per batch]: screen batches (LEAN_DIV_SCREEN_PROMPT_THO.md). Candidates of an Institutiones
#     unit: the sections of its reuse rows (the pass files); and, for the TOP units with the highest score, the two De officio
#     sections and the Grotius section most like it by vocabulary (tf-idf of word stems, cosine). At most 3, each cut at 3000 characters.
#   tho_div.py verify <screen dir> <out dir> [min confidence, default 0.4]: the flagged pairs in batches of 8 for
#     LEAN_DIV_VERIFY_PROMPT_THO.md, each with the whole section (cut at 15000 characters).
#   tho_div.py write <verify dir> <date> [--write]: the kept verdicts (confidence >= 0.5) ->
#     editions/thomasius-institutiones-1688/passes/divergences-<text id>.json.
#   --djn (2026-12-30), with each mode: Pufendorf's De iure naturae et gentium in the Latin of 1688 (DJN88, the edition
#     pufendorf-de-jure-naturae-1688), and only the pairs on it. Candidates: the DJN §§ of the rows of the DJN pass
#     (passes/pufendorf-de-jure-naturae-1688.json, status match or possible); and, for the TOP units with the highest score, the DJN §
#     most like the unit by vocabulary. At most 3. A DJN § longer than 3000 characters is cut to the 3000 characters around the
#     source passages of the rows (or, for a vocabulary pair, the window most like the unit). De officio abridges De iure naturae: a
#     unit that has a De officio divergence (passes/divergences-pufendorf-de-officio-1673.json) shows it to the reader, who marks a
#     pair that repeats it (as_off); verify leaves those out. Prompts LEAN_DIV_SCREEN_PROMPT_THO_DJN.md and
#     LEAN_DIV_VERIFY_PROMPT_THO_DJN.md; one batch a reader (jobs file with --jobs <path>).
import sys, os, re, json, glob, collections, textwrap, math, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
DJN = '--djn' in sys.argv; sys.argv = [a for a in sys.argv if a != '--djn']
JOBS = sys.argv[sys.argv.index('--jobs') + 1] if '--jobs' in sys.argv else None
if JOBS: k = sys.argv.index('--jobs'); sys.argv = sys.argv[:k] + sys.argv[k + 2:]
ED = 'thomasius-institutiones-1688'; MODE = sys.argv[1]; TOP = 120
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units'] if u['div'] in ('Diss', 'I', 'II', 'III')}
TID = {'OFF73': 'pufendorf-de-officio-1673', 'JBP46': 'grotius-de-jure-belli-1646'}
NAME = {'OFF73': 'Pufendorf, De officio hominis et civis (Lund 1673, Latin)', 'JBP46': 'Grotius, De iure belli ac pacis (Amsterdam 1646, Latin)'}
TITLE = {'OFF73': 'De officio', 'JBP46': 'Grotius'}
if DJN:
    TID = {'DJN88': 'pufendorf-de-jure-naturae-1688'}; NAME = {'DJN88': 'Pufendorf, De iure naturae et gentium (Amsterdam 1688, Latin)'}
    TITLE = {'DJN88': 'De iure naturae et gentium'}
SEG = {}
for k in TID:
    for u in json.load(open(os.path.join(ROOT, 'editions', TID[k], 'text.json')))['units']:
        if u.get('text') and u['kind'] != 'heading': SEG['%s:%s' % (k, u['id'])] = {'src': k, 'locus': u['id'], 'unit': u['id'], 'text': u['text']}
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

def window(text, n, centers=(), uv=None):
    """text cut to n characters: around the centers (offsets of matched passages), or the window most like the vector uv."""
    if len(text) <= n: return text
    if centers: c = sorted(centers)[len(centers) // 2]; a = max(0, min(len(text) - n, c - n // 2))
    elif uv is not None: a = max(range(0, len(text) - n + 1, 500), key=lambda a: cos(uv, vec(collections.Counter(stems(text[a:a + n])))))
    else: a = 0
    a = text.rfind(' ', 0, a) + 1 if a else 0; b = text.find(' ', min(len(text), a + n)); b = len(text) if b < 0 else b
    return ('[cut ...] ' if a else '') + text[a:b] + (' [... cut]' if b < len(text) else '')
def jobs(out, names, prompt, model):
    if not JOBS: return
    json.dump([{'task': 'THO DJN divergences %s' % n, 'model': model, 'prompt': 'Read %s and follow it. Input %s, output %s.' % (
        os.path.join(ROOT, 'tools', 'transcription', prompt), os.path.abspath('%s/in/%s.txt' % (out, n)), os.path.abspath('%s/out/%s.json' % (out, n)))} for n in names],
        open(JOBS, 'w'), ensure_ascii=False, indent=1)
    print('jobs', JOBS, len(names))
OFFDIV = collections.defaultdict(list)
if DJN:
    fn = os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-pufendorf-de-officio-1673.json')
    for d in json.load(open(fn))['items'] if os.path.exists(fn) else []: OFFDIV[d['unit']].append(d)

if MODE == 'screen' and DJN:
    out = sys.argv[2]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 20; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    cand = collections.defaultdict(collections.Counter); why = collections.defaultdict(set); cen = collections.defaultdict(list)
    UV = {uid: vec(collections.Counter(stems(full(u)))) for uid, u in U.items()}
    for r in json.load(open(os.path.join(ROOT, 'editions', ED, 'passes', TID['DJN88'] + '.json')))['rows']:
        key = 'DJN88:%s' % r.get('toUnit', '')
        if r['status'] not in ('match', 'possible') or key not in SEG or r['unit'] not in U: continue
        cand[r['unit']][key] += 2; why[(r['unit'], key)].add('reuse: ' + r['label'])
        f = find(SEG[key]['text'], r.get('source', ''))
        if f: cen[(r['unit'], key)].append((f[0] + f[1]) // 2)
    def best(uid): return max(VEC, key=lambda x: cos(UV[uid], VEC[x]))
    bk = {uid: best(uid) for uid in U if len(U[uid]['text']) > 300}
    score = {uid: cos(UV[uid], VEC[x]) for uid, x in bk.items()}
    for uid in sorted(score, key=lambda uid: -score[uid])[:TOP]:
        x = bk[uid]; cand[uid][x] += 1; why[(uid, x)].add('vocabulary %.2f' % score[uid])
    items = [{'unit': uid, 'candidates': [{'key': c, 'why': sorted(why[(uid, c)])} for c, _ in cand[uid].most_common(3)]} for uid in ORDER if cand.get(uid)]
    names = []
    for b in range(0, len(items), per):
        its = items[b:b + per]; name = 'j%03d' % (b // per); o = []; names.append(name)
        for k, it in enumerate(its):
            o.append('=============== ITEM %d: %s ===============\nTHOMASIUS, INSTITUTIONES JURISPRUDENTIAE DIVINAE (Latin, 1688), the section:\n%s\n' % (k + 1, it['unit'], full(U[it['unit']])))
            for d in OFFDIV.get(it['unit'], []):
                o.append('DE OFFICIO DIVERGENCE ALREADY IN THE LAYER for this section (%s): question: %s | %s\n' % (d['locus'], d['question'], d['comment']))
            for c in it['candidates']:
                sg = SEG[c['key']]
                o.append('--- SEGMENT %s --- (%s)\n[%s, %s]\n%s\n' % (c['key'], '; '.join(c['why']), NAME['DJN88'], sg['locus'],
                                                                   window(sg['text'], 3000, cen.get((it['unit'], c['key']), ()), UV[it['unit']])))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    npairs = sum(len(x['candidates']) for x in items)
    print(len(items), 'items;', npairs, 'pairs;', sum(1 for x in items for c in x['candidates'] if len(SEG[c['key']]['text']) > 3000), 'pairs cut;',
          sum(1 for x in items if x['unit'] in OFFDIV), 'items with a De officio divergence;', len(names), 'batches')
    jobs(out, names, 'LEAN_DIV_SCREEN_PROMPT_THO_DJN.md', 'Claude Sonnet')
    sys.exit()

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
        for x in best(uid, 'OFF73', 2) + best(uid, 'JBP46', 1): cand[uid][x] += 1; why[(uid, x)].add('vocabulary %.2f' % cos(UV[uid], VEC[x]))
    items = [{'unit': uid, 'candidates': [{'key': c, 'why': sorted(why[(uid, c)])} for c, _ in cand[uid].most_common(3)]} for uid in ORDER if cand.get(uid)]
    for b in range(0, len(items), per):
        its = items[b:b + per]; name = 'd%03d' % (b // per); o = []
        for k, it in enumerate(its):
            o.append('=============== ITEM %d: %s ===============\nTHOMASIUS, INSTITUTIONES JURISPRUDENTIAE DIVINAE (Latin, 1688), the section:\n%s\n' % (k + 1, it['unit'], full(U[it['unit']])))
            for c in it['candidates']: o.append(seg_block(c['key'], 3000).replace('\n', ' (%s)\n' % '; '.join(c['why']), 1))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(len(items), 'items;', sum(len(x['candidates']) for x in items), 'pairs', dict(collections.Counter(c['key'].split(':')[0] for x in items for c in x['candidates'])),
          ';', (len(items) + per - 1) // per, 'batches; citations to sections not found', dict(unknown))
    sys.exit()

if MODE == 'verify':
    sd, out = sys.argv[2:4]; MINC = float(sys.argv[4]) if len(sys.argv) > 4 else 0.4; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    items, seen, st = [], set(), collections.Counter()
    for f in sorted(glob.glob(sd + ('/out/j*.json' if DJN else '/out/d*.json'))):
        for it in json.load(open(f))['items']:
            uid = it.get('unit')
            for pr in it.get('pairs', []):
                st[pr.get('relation') if pr.get('same_question') else 'other'] += 1
                if not pr.get('same_question') or pr.get('relation') not in ('diverges', 'partly'): continue
                if DJN and pr.get('as_off'): st['as De officio'] += 1; continue
                if float(pr.get('confidence', 0)) < MINC or pr.get('key') not in SEG or uid not in U or (uid, pr['key']) in seen: continue
                seen.add((uid, pr['key']))
                items.append({'unit': uid, 'source_ref': pr['key'], 'screen': {x: pr.get(x, '') for x in ('relation', 'source_answer', 'thomasius_answer')} | {'question': it.get('question', '')}})
    for b in range(0, len(items), 8):
        its = items[b:b + 8]; name = 'v%03d' % (b // 8); o = []
        for k, it in enumerate(its):
            sc = it['screen']
            o.append('=============== ITEM %d: %s × %s ===============\nTHOMASIUS, INSTITUTIONES JURISPRUDENTIAE DIVINAE (Latin, 1688), the section:\n%s\n' % (k + 1, it['unit'], it['source_ref'], full(U[it['unit']])))
            o.append(seg_block(it['source_ref'], 15000))
            o.append('FIRST READER (check it; do not trust it): question: %s | relation: %s\nsource answer: %s\nThomasius answer: %s\n' % (
                sc.get('question', ''), sc.get('relation', ''), sc.get('source_answer', ''), sc.get('thomasius_answer', '')))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(dict(st), ';', len(items), 'flagged;', (len(items) + 7) // 8, 'batches')
    if DJN: jobs(out, ['v%03d' % (b // 8) for b in range(0, len(items), 8)], 'LEAN_DIV_VERIFY_PROMPT_THO_DJN.md', 'Claude Opus')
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
        a = find(full(u), v.get('thomasius_passage', '')); b = find(s['text'], v.get('source_passage', ''))
        if not a: fails['Latin passage'] += 1; continue
        if not b: fails['source passage'] += 1; continue
        k = s['src']
        items.append({'unit': u['id'], 'text': TID[k], 'locus': '%s, %s' % (TITLE[k], s['locus']), 'sourceId': source_id(key[1]),
                      'relation': v['relation'], 'severity': int(v['severity']), 'question': (v.get('question') or ins[key]['screen']['question']).strip(),
                      'comment': v['comment'].strip(), 'passage': full(u)[a[0]:a[1]], 'sourcePassage': s['text'][b[0]:b[1]],
                      'confidence': round(float(v['confidence']), 2), 'family': 'P' if k in ('OFF73', 'DJN88') else 'G', 'links': links(key[1], b[0])})
order = {uid: i for i, uid in enumerate(ORDER)}
items.sort(key=lambda d: (order[d['unit']], -d['severity']))
print(len(items), 'items', dict(collections.Counter(d['relation'] for d in items)), 'severity', dict(collections.Counter(d['severity'] for d in items)),
      'by source', dict(collections.Counter(d['text'] for d in items)), 'dropped', dict(fails))
if '--write' in sys.argv:
    SRC = {'OFF73': "Pufendorf, De officio hominis et civis (Lund 1673), the collection's Latin edition",
           'JBP46': "Grotius, De iure belli ac pacis (Amsterdam 1646), the collection's Latin edition",
           'DJN88': "Pufendorf, De iure naturae et gentium (Amsterdam 1688), the collection's Latin edition"}
    for k, tid in TID.items():
        its = [d for d in items if d['text'] == tid]
        if not its: continue
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': DATE,
             'source': ('%s: pairs screened by Claude Sonnet on %d sections (those with a row of the De jure naturae table and the %d that share the most vocabulary with it), kept or rejected by Claude Opus; a pair that repeats a De officio divergence of the same section is left out' % (
                 SRC[k], len({it['unit'] for f in glob.glob(os.path.join(os.path.dirname(vd.rstrip('/')), 'screen', 'in', 'j*.json')) for it in json.load(open(f))}), TOP)) if k == 'DJN88' else
                       '%s: pairs screened by Claude Sonnet on the sections that reuse it or share the most vocabulary with De officio and Grotius (%d sections), kept or rejected by Claude Opus' % (SRC[k], TOP), 'items': its}
        json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-%s.json' % tid), 'w'), ensure_ascii=False, indent=1)
    print('written')
