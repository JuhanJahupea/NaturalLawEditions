# djn_div.py: the divergence layer of Pufendorf, De jure naturae et gentium (Amsterdam 1688), against Grotius, De iure belli ac pacis
# (1646, Latin: JBP46), as tools/transcription/ele_div.py.
#   djn_div.py screen <out dir> [characters per batch, default 60000]: screen batches (LEAN_DIV_SCREEN_PROMPT_DJN.md). Candidates of a
#     §: the Grotius sections it cites by book, chapter and § ("Grotius l. 2. c. 2. § 6."; "d. l. § 11." takes the chapter last cited
#     in the same chapter of Pufendorf); for a citation of a chapter alone, the two sections of that chapter most like the § by
#     vocabulary; the sections of its reuse rows (the pass file); for a § that names Grotius with no citation that can be placed and no
#     other candidate, the two sections most like it; and, for the TOP §§ with the highest score that have no other
#     candidate, the Grotius section most like it by vocabulary (tf-idf of word stems, cosine; chapter heads left out). At most 3,
#     cited first, each cut at 3000 characters. Citations of Grotius's other works (the annotations on Scripture, De imperio, De
#     veritate, the Annales) are left out. Writes <out>/in/dNNN.txt and dNNN.json.
#   djn_div.py verify <screen dir> <out dir> [min confidence, default 0.4]: the flagged pairs in batches of 6 for
#     LEAN_DIV_VERIFY_PROMPT_DJN.md, each with the whole section (cut at 15000 characters).
#   djn_div.py write <verify dir> <date> [--write]: the kept verdicts (confidence >= 0.5) ->
#     editions/pufendorf-de-jure-naturae-1688/passes/divergences-grotius-de-jure-belli-1646.json.
import sys, os, re, json, glob, collections, textwrap, math, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
ED = 'pufendorf-de-jure-naturae-1688'; MODE = sys.argv[1]; TOP = 40
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units'] if u['kind'] in ('section', 'front')}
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
# "Grotius l. 1. c. 2. § 8.", "Grot. l. 3. cap. 7. §. 6.", "Grotius de J. B. & P. l. 1. c. 3. §. 8.", "Grotius l 2 c.4. §. 9.",
# "Grotius ponit l. 3. c. 20.", "Grotii leg. 2. capite 26."; up to two words may stand between the name and the citation
PRE = r'^\W{0,3}(?:(?:de\s+J(?:ur)?\.?\s*B(?:el)?\.?\s*(?:&|et)\s*P\.?|de\s+jure\s+belli(?:\s+ac\s+pacis)?)\s*,?\s*)?(?:[a-z]+\.?,?\s+){0,2}?'
SEC = r'(?:\s*,?\s*(?:§|sect)\.?\s*(\d+|ult))?'
LOC = re.compile(PRE + r'(?:in\s+)?(?:l(?:ib)?|leg)\.?\s*' + N + r'\s*\.?\s*,?\s*c(?:ap|apite)?\.?\s*' + N + r'\.?' + SEC, re.I)
BC = re.compile(PRE + r'l\.\s*c\.?\s*' + N + r'\.?' + SEC, re.I)                     # "l. c. 6. §. 7.": the book last cited
DL = re.compile(PRE + r'(?:d\.?\s*l(?:oc)?\.?|dict\.?\s*loc\.?|l\.\s*d\.|h\.\s*l\.)' + SEC, re.I)     # "d. l.", "l. d.", "h. l.": the chapter last cited
SL = re.compile(r'^\W{0,3}(?:§|sect)\.?\s*(\d+)', re.I)                                 # "Grotii §. 21.": a § of the chapter last cited
PRO = re.compile(PRE + r'(?:in\s+)?prolegom\w*\.?' + SEC, re.I)
OTHER = re.compile(r'^\W{0,3}(?:ad\s+(?:[A-Z0-9]|l\.|lib|h\.|d\.)|in\s+(?:not|annot|comment|flor|spars|Matth|Luc|Exod|Gen|Apolog)|de\s+(?:imper|verit|antiq|mari)|'
                   r'annal|hist|epist|flor|spars|apolog|p\.\s*\d)', re.I)
CHAPFIX = {('II', 30): ('II', 20)}   # VIII.3.14 "Grot. l. 2. c. 30. §. 19." (both 1688 copies): Grotius's book II has 26 chapters; II.20 is on punishment
def cites(units):
    """{unit: [(source, section key or chapter key 'JBP46:II.2.*')]}: the citations of Grotius by book and chapter, a "d. l." taking the
    chapter last cited in the same chapter of Pufendorf."""
    out = collections.defaultdict(list); last = {}
    def add(uid, b, c, sec):
        b, c = CHAPFIX.get((b, c), (b, c)); last[uid.rsplit('.', 1)[0]] = (b, c)
        if sec == 'ult': sec = str(max(int(x.rsplit('.', 1)[1]) for x in SEG if x.startswith('JBP46:%s.%d.' % (b, c)))) if any(x.startswith('JBP46:%s.%d.' % (b, c)) for x in SEG) else None
        out[uid].append(('JBP46', 'JBP46:%s.%d.%s' % (b, c, sec or '*')))
    for uid, u in units.items():
        ch = uid.rsplit('.', 1)[0]
        for m in re.finditer(r'\bGrot\w*', u['text']):
            rest = u['text'][m.end():m.end() + 80]
            if OTHER.match(rest): continue
            l = LOC.match(rest)
            if l: add(uid, roman(num(l.group(1).upper())), num(l.group(2).upper()), l.group(3)); continue
            p = PRO.match(rest)
            if p: out[uid].append(('JBP46', 'JBP46:Prol.%s' % (p.group(1) if p.group(1) and p.group(1) != 'ult' else '*'))); continue
            if ch not in last: continue
            l = BC.match(rest)
            if l: add(uid, last[ch][0], num(l.group(1).upper()), l.group(2)); continue
            d = DL.match(rest) or SL.match(rest)
            if d: add(uid, last[ch][0], last[ch][1], d.group(1))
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
def full(u): return u['text']
def head(u): return '[side title: %s]\n' % u['margin'] if u.get('margin') else ''
ORDER = list(U)
UNITLAB = ('(I.1.2 = Book I, chapter 1, § 2; Praef1 = the preface of 1672; Praef2 = the preface of 1684.)')

if MODE == 'screen':
    out = sys.argv[2]; budget = int(sys.argv[3]) if len(sys.argv) > 3 else 60000; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    cand = collections.defaultdict(collections.Counter); why = collections.defaultdict(set); unknown = collections.Counter(); ncite = 0
    UV = {uid: vec(collections.Counter(stems(full(u)))) for uid, u in U.items()}
    for uid, cs in cites(U).items():
        for k, key in cs:
            ncite += 1
            if key.endswith('*'):
                ch = [x for x in SEG if x.startswith(key[:-1]) and not x.endswith('.0')]
                if not ch: unknown['chapter ' + key] += 1
                for x in sorted(ch, key=lambda x: -cos(UV[uid], VEC[x]))[:2]: cand[uid][x] += 2; why[(uid, x)].add('cited: chapter ' + key[6:-2])
            elif key in SEG: cand[uid][key] += 3; why[(uid, key)].add('cited')
            elif key.startswith('JBP46:Prol.') and 'JBP46:Prol.0' in SEG: unknown[key] += 1
            else: unknown[key] += 1
    fn = os.path.join(ROOT, 'editions', ED, 'passes', TID['JBP46'] + '.json')
    for r in json.load(open(fn))['rows']:
        key = 'JBP46:%s' % re.sub(r' note$', '', r.get('toUnit', ''))
        if key in SEG and r['unit'] in U: cand[r['unit']][key] += 1; why[(r['unit'], key)].add('reuse: ' + r['label'])
    # a § that names Grotius without a citation that could be placed, and has no other candidate: the two sections most like it
    named = [uid for uid in U if re.search(r'\bGrot', U[uid]['text']) and not cand.get(uid)]
    for uid in named:
        for x in sorted((x for x in VEC if not x.endswith('.0')), key=lambda x: -cos(UV[uid], VEC[x]))[:2]:
            cand[uid][x] += 1; why[(uid, x)].add('named, no place: vocabulary %.2f' % cos(UV[uid], VEC[x]))
    rest = [uid for uid in U if len(U[uid]['text']) > 300 and not cand.get(uid)]
    best = {uid: max((x for x in VEC if not x.endswith('.0')), key=lambda x: cos(UV[uid], VEC[x])) for uid in rest}
    top = sorted(best, key=lambda uid: -cos(UV[uid], VEC[best[uid]]))[:TOP]
    for uid in top: cand[uid][best[uid]] += 1; why[(uid, best[uid])].add('vocabulary %.2f' % cos(UV[uid], VEC[best[uid]]))
    items = [{'unit': uid, 'candidates': [{'key': c, 'why': sorted(why[(uid, c)])} for c, _ in cand[uid].most_common(3)]} for uid in ORDER if cand.get(uid)]
    batches, cur, size = [], [], 0
    for it in items:
        n = len(full(U[it['unit']])) + sum(min(3000, len(SEG[c['key']]['text'])) for c in it['candidates'])
        if cur and size + n > budget: batches.append(cur); cur, size = [], 0
        cur.append(it); size += n
    if cur: batches.append(cur)
    for b, its in enumerate(batches):
        name = 'd%03d' % b; o = []
        for k, it in enumerate(its):
            u = U[it['unit']]
            o.append('=============== ITEM %d: %s ===============\nPUFENDORF, DE JURE NATURAE ET GENTIUM (Latin, Amsterdam 1688), the §:\n%s%s\n' % (k + 1, it['unit'], head(u), full(u)))
            for c in it['candidates']: o.append(seg_block(c['key'], 3000).replace('\n', ' (%s)\n' % '; '.join(c['why']), 1))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(ncite, 'citations;', len(items), 'items;', sum(len(x['candidates']) for x in items), 'pairs', dict(collections.Counter(w.split(':')[0].split(' ')[0] for x in items for c in x['candidates'] for w in c['why'])),
          ';', len(batches), 'batches; citations to sections not found', sum(unknown.values()), sorted(unknown)[:12])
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
                items.append({'unit': uid, 'source_ref': pr['key'], 'screen': {x: pr.get(x, '') for x in ('relation', 'source_answer', 'pufendorf_answer')} | {'question': it.get('question', '')}})
    for b in range(0, len(items), 6):
        its = items[b:b + 6]; name = 'v%03d' % (b // 6); o = []
        for k, it in enumerate(its):
            sc = it['screen']; u = U[it['unit']]
            o.append('=============== ITEM %d: %s × %s ===============\nPUFENDORF, DE JURE NATURAE ET GENTIUM (Latin, Amsterdam 1688), the §:\n%s%s\n' % (k + 1, it['unit'], it['source_ref'], head(u), full(u)))
            o.append(seg_block(it['source_ref'], 15000))
            o.append('FIRST READER (check it; do not trust it): question: %s | relation: %s\nsource answer: %s\nPufendorf answer: %s\n' % (
                sc.get('question', ''), sc.get('relation', ''), sc.get('source_answer', ''), sc.get('pufendorf_answer', '')))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(dict(st), ';', len(items), 'flagged;', (len(items) + 5) // 6, 'batches')
    sys.exit()

vd, DATE = sys.argv[2:4]
def links(key, off):
    s = SEG[key]; return [['%s %s' % (TITLE[s['src']], s['locus']), '?ed=%s#%s' % (TID[s['src']], s['locus'])]]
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
        a = find(full(u), v.get('pufendorf_passage', '')); b = find(s['text'], v.get('source_passage', ''))
        if not a: fails['Latin passage'] += 1; continue
        if not b: fails['source passage'] += 1; continue
        k = s['src']
        items.append({'unit': u['id'], 'text': TID[k], 'locus': '%s, %s' % (TITLE[k], s['locus']), 'sourceId': source_id(key[1]),
                      'relation': v['relation'], 'severity': int(v['severity']), 'question': (v.get('question') or ins[key]['screen']['question']).strip(),
                      'comment': v['comment'].strip(), 'passage': full(u)[a[0]:a[1]], 'sourcePassage': s['text'][b[0]:b[1]],
                      'confidence': round(float(v['confidence']), 2), 'family': 'G', 'links': links(key[1], b[0])})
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
             'source': '%s: pairs screened by a first reader on the §§ that cite the section or chapter, reuse it, or share the most vocabulary with it (%d §§), kept or rejected by a second reader' % (SRC[k], TOP), 'items': its}
        json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-%s.json' % tid), 'w'), ensure_ascii=False, indent=1)
    print('written')
