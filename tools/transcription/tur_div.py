# tur_div.py: the divergence layer of Turnbull's Principles of Moral and Christian Philosophy (turnbull-principles-1740) against
# Hutcheson's Inquiry into the Original of our Ideas of Beauty and Virtue (hutcheson-inquiry-1726: HUT26) and his Essay on the Nature
# and Conduct of the Passions, with Illustrations on the Moral Sense (hutcheson-passions-1728: HUT28) (TRIAGE J33, item 21.6).
# Turnbull names Hutcheson as "the writer from whom I have borrowed most" (Pref.14) and copies him at length. The System (1755) is
# left out: it was printed after Turnbull's death (1748) and cannot be a source of the Principles.
#   tur_div.py screen [units a batch, default 8]: screen batches (LEAN_DIV_SCREEN_PROMPT_TUR.md, Claude Sonnet). Candidates of a
#     paragraph: (copied) the Hutcheson section of each of its reuse rows (passes/hutcheson-*.json), cut around the words Turnbull
#     takes; (named) where Turnbull names Hutcheson, the two sections of the work he names (both works where he names none) whose
#     words are most like the paragraph's (tf-idf of word stems, cosine); (vocabulary) for the TOP paragraphs most like a section
#     of either work, the nearest section of each (cosine 0.15 or more). At most 3, each cut at 3000 characters. The dedications
#     are left out. The paragraph is cut at 6000 characters
#     around the words Turnbull takes or the mention.
#     Writes work/open_problems/tur_div/screen/in/dNN.txt, .json.
#   tur_div.py verify [follows max confidence, default 1] [per batch, default 6] [cut, default 8000]: the pairs where the screen
#     found the same question (diverges, partly, and follows at that confidence or less) for LEAN_DIV_VERIFY_PROMPT_TUR.md
#     (Claude Opus), with the paragraph and the Hutcheson section, each cut at that many characters around the words Turnbull
#     takes (around the mention, or from the start, where he takes none).
#   tur_div.py write <date> [min confidence, default 0.5] [--write]: the kept verdicts ->
#     editions/turnbull-principles-1740/passes/divergences-<text id>.json.
import sys, os, re, json, glob, collections, textwrap, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
from merge_find import find
ED = 'turnbull-principles-1740'; MODE = sys.argv[1] if len(sys.argv) > 1 else ''; TOP = 30
W = os.path.join(ROOT, 'work', 'open_problems', 'tur_div')
TU = [u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units'] if u['kind'] == 'section' and u.get('text')]
U = {u['id']: u for u in TU}; ORDER = [u['id'] for u in TU]
TID = {'HUT26': 'hutcheson-inquiry-1726', 'HUT28': 'hutcheson-passions-1728'}
NAME = {'HUT26': 'Hutcheson, An Inquiry into the Original of our Ideas of Beauty and Virtue (2nd ed., London 1726)',
        'HUT28': 'Hutcheson, An Essay on the Nature and Conduct of the Passions and Affections, with Illustrations on the Moral Sense (London 1728)'}
TITLE = {'HUT26': 'Inquiry', 'HUT28': 'Essay on the Passions'}
SEG = {}
for k, tid in TID.items():
    for u in json.load(open(os.path.join(ROOT, 'editions', tid, 'text.json')))['units']:
        if u.get('text') and u['kind'] == 'section' and u['id'] not in ('Ded', 'Tit'):   # the dedication is no source of doctrine
            SEG['%s:%s' % (k, u['id'])] = {'src': k, 'unit': u['id'], 'text': u['text'] + ''.join('\n[note] ' + n['text'] for n in u.get('notes', []))}
STOP = set('the and of to in a that is as be it by for or not are which this with their our his from have they all any we its but so these those such '
           'more than other own may can will shall very most what when where there whose some each one upon them been were also has had he him who '
           'would should could must into an no nor yet if then only even much many same itself us do does did being was tho though thus how whom let tis'.split())
def bag(t): return collections.Counter(w.lower().replace('’', '').replace("'", '')[:6] for w in re.findall(r"[A-Za-z’']+", t) if w.lower() not in STOP and len(w) > 2)
DOCS = {k: bag(s['text']) for k, s in SEG.items()}
DF = collections.Counter(w for c in DOCS.values() for w in c)
def vec(c):
    v = {w: (1 + math.log(n)) * math.log(len(DOCS) / DF[w]) for w, n in c.items() if DF.get(w)}
    z = math.sqrt(sum(x * x for x in v.values())) or 1; return {w: x / z for w, x in v.items()}
VEC = {k: vec(c) for k, c in DOCS.items()}
def cos(a, b): return sum(x * b.get(w, 0) for w, x in a.items())
def full(u): return u['text'] + ''.join('\n[note %s] %s' % (x['mark'], x['text']) for x in u.get('notes', []))
def wrap(out): return '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
def cut(t, at, n):
    """t cut to n characters around offset at (a third before it)."""
    if len(t) <= n: return t
    a = max(0, min(at - n // 3, len(t) - n)); b = a + n
    return ('[...] ' if a else '') + t[a:b] + (' [... cut]' if b < len(t) else '')
HEAD = 'TURNBULL, THE PRINCIPLES OF MORAL AND CHRISTIAN PHILOSOPHY (London 1740), the paragraph:'
NAMED_RE = re.compile(r'Hutche|Hutchin', re.I)
ROWS = collections.defaultdict(list)   # unit -> [(segment key, offset in full(), Hutcheson offset)]
for k, tid in TID.items():
    P = json.load(open(os.path.join(ROOT, 'editions', ED, 'passes', tid + '.json')))
    for r in P['rows']:
        u = U[r['unit']]; part, a, b = r['at'][0]
        off = a if part == 't' else len(u['text']) + sum(len('\n[note %s] ' % x['mark']) + len(x['text']) for x in u['notes'][:int(part[1:])]) + len('\n[note %s] ' % u['notes'][int(part[1:])]['mark']) + a
        key = '%s:%s' % (k, r['toUnit']); h = find(SEG[key]['text'], r['source'][:80])
        ROWS[r['unit']].append((key, off, h[0] if h else 0, len(r['passage'].split())))


def which(mention):
    m = mention.lower()
    if re.search(r'passion|conduct', m): return ['HUT28']
    if re.search(r'beauty|virtue|inquiry|enquiry|origine|moral sense|illustration', m):
        return ['HUT26', 'HUT28'] if 'illustration' in m else ['HUT26']
    return ['HUT26', 'HUT28']


if MODE == 'screen':
    per = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    out = os.path.join(W, 'screen'); os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    cand = collections.defaultdict(dict); focus = {}
    UV = {uid: vec(bag(full(u))) for uid, u in U.items()}
    def best(uid, src, n): return sorted((x for x in VEC if SEG[x]['src'] == src), key=lambda x: -cos(UV[uid], VEC[x]))[:n]
    for uid, rows in ROWS.items():
        for key, off, hoff, nw in rows:
            c = cand[uid].setdefault(key, {'why': set(), 'at': hoff, 'rank': 0})
            c['why'].add('copied: Turnbull takes %d words of this section' % nw); c['rank'] = max(c['rank'], 3)
        focus[uid] = rows[0][1]
    for uid, u in U.items():
        f = full(u)
        for m in NAMED_RE.finditer(f):
            ctx = f[m.start():m.start() + 120]
            for src in which(ctx):
                if any(k.startswith(src) for k in cand[uid] if cand[uid][k]['rank'] == 3): continue
                for x in best(uid, src, 2):
                    c = cand[uid].setdefault(x, {'why': set(), 'at': 0, 'rank': 0})
                    c['why'].add('named: Turnbull names Hutcheson here (%s); vocabulary %.2f' % (re.sub(r'\s+', ' ', ctx[:60]), cos(UV[uid], VEC[x]))); c['rank'] = max(c['rank'], 2)
            focus.setdefault(uid, m.start())
    score = {uid: max(cos(UV[uid], VEC[best(uid, s, 1)[0]]) for s in TID) for uid in U
             if len(U[uid]['text']) > 300 and not uid.startswith(('Ep.', 'Ded'))}   # the epistle dedicatory treats no question
    for uid in sorted(score, key=lambda uid: -score[uid])[:TOP]:
        for s in TID:
            x = best(uid, s, 1)[0]
            if cos(UV[uid], VEC[x]) < 0.15: continue   # too few words in common to be a candidate
            c = cand[uid].setdefault(x, {'why': set(), 'at': 0, 'rank': 0})
            c['why'].add('vocabulary %.2f' % cos(UV[uid], VEC[x])); c['rank'] = max(c['rank'], 1)
    items = []
    for uid in ORDER:
        if not cand.get(uid): continue
        cs = sorted(cand[uid].items(), key=lambda kv: (-kv[1]['rank'], kv[0]))[:3]
        items.append({'unit': uid, 'focus': focus.get(uid, 0), 'candidates': [{'key': k, 'why': sorted(v['why']), 'at': v['at']} for k, v in cs]})
    nb = 0
    for b in range(0, len(items), per):
        its = items[b:b + per]; name = 'd%02d' % (b // per); o = []
        for k, it in enumerate(its):
            o.append('=============== ITEM %d: %s ===============\n%s\n%s\n' % (k + 1, it['unit'], HEAD, cut(full(U[it['unit']]), it['focus'], 6000)))
            for c in it['candidates']:
                s = SEG[c['key']]
                o.append('--- SEGMENT %s --- (%s)\n[%s, %s]\n%s\n' % (c['key'], '; '.join(c['why']), NAME[s['src']], s['unit'], cut(s['text'], c['at'], 3000)))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False); nb += 1
    print(len(items), 'items;', sum(len(x['candidates']) for x in items), 'pairs', dict(collections.Counter(c['key'].split(':')[0] for x in items for c in x['candidates'])),
          'by why', dict(collections.Counter(w.split(':')[0].split(' ')[0] for x in items for c in x['candidates'] for w in c['why'])),
          'by part', dict(collections.Counter(x['unit'].split('.')[0] for x in items)), ';', nb, 'batches',
          'characters', sum(os.path.getsize(f) for f in glob.glob(out + '/in/d*.txt')))
    sys.exit()

if MODE == 'verify':
    FMAX = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0      # follows: the pairs at this confidence or less
    PER = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    CUT = int(sys.argv[4]) if len(sys.argv) > 4 else 8000
    sd = os.path.join(W, 'screen'); out = os.path.join(W, 'verify'); os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    items, seen, st = [], set(), collections.Counter()
    for f in sorted(glob.glob(sd + '/out/d*.json')):
        for it in json.load(open(f))['items']:
            uid = it.get('unit')
            for pr in it.get('pairs', []):
                st[pr.get('relation') if pr.get('same_question') else 'other'] += 1
                if not pr.get('same_question') or pr.get('relation') not in ('diverges', 'partly', 'follows'): continue
                if pr['relation'] == 'follows' and float(pr.get('confidence', 0)) > FMAX: continue
                if pr.get('key') not in SEG or uid not in U or (uid, pr['key']) in seen: continue
                seen.add((uid, pr['key']))
                items.append({'unit': uid, 'source_ref': pr['key'], 'screen': {x: pr.get(x, '') for x in ('relation', 'hutcheson_answer', 'turnbull_answer')} | {'question': it.get('question', '')}})
    items.sort(key=lambda it: (ORDER.index(it['unit']), it['source_ref']))
    scr = {(it['unit'], c['key']): (it['focus'], c['at']) for f in sorted(glob.glob(sd + '/in/d*.json')) for it in json.load(open(f)) for c in it['candidates']}
    for f in glob.glob(out + '/in/v*'): os.remove(f)
    for b in range(0, len(items), PER):
        its = items[b:b + PER]; name = 'v%02d' % (b // PER); o = []
        for k, it in enumerate(its):
            sc = it['screen']; foc, hat = scr.get((it['unit'], it['source_ref']), (0, 0))
            foc = next((r[1] for r in ROWS.get(it['unit'], []) if r[0] == it['source_ref']), foc)
            o.append('=============== ITEM %d: %s × %s ===============\n%s\n%s\n' % (k + 1, it['unit'], it['source_ref'], HEAD, cut(full(U[it['unit']]), foc, CUT)))
            s = SEG[it['source_ref']]
            o.append('--- SEGMENT %s ---\n[%s, %s]\n%s\n' % (it['source_ref'], NAME[s['src']], s['unit'], cut(s['text'], hat, CUT)))
            o.append('FIRST READER (check it; do not trust it): question: %s | relation: %s\nHutcheson answer: %s\nTurnbull answer: %s\n' % (
                sc.get('question', ''), sc.get('relation', ''), sc.get('hutcheson_answer', ''), sc.get('turnbull_answer', '')))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(dict(st), ';', len(items), 'to verify', dict(collections.Counter(it['screen']['relation'] for it in items)), dict(collections.Counter(it['source_ref'].split(':')[0] for it in items)),
          ';', (len(items) + PER - 1) // PER, 'batches;', sum(os.path.getsize(f) for f in glob.glob(out + '/in/v*.txt')), 'characters')
    sys.exit()

if MODE == 'write':
    DATE = sys.argv[2]; vd = os.path.join(W, 'verify')
    MINC = float(next((a for a in sys.argv[3:] if not a.startswith('--')), 0.5))
    def links(key): s = SEG[key]; return [['%s %s' % (TITLE[s['src']], s['unit']), '?ed=%s#%s' % (TID[s['src']], s['unit'])]]
    ins = {(it['unit'], it['source_ref']): it for f in sorted(glob.glob(vd + '/in/v*.json')) for it in json.load(open(f))}
    items, fails, seen = [], collections.Counter(), set()
    for f in sorted(glob.glob(vd + '/out/v*.json')):
        for v in json.load(open(f))['items']:
            if v.get('verdict') != 'keep': fails['rejected'] += 1; continue
            if float(v.get('confidence', 0)) < MINC: fails['below %g' % MINC] += 1; continue
            key = (v.get('unit'), v.get('source_ref'))
            if key not in ins or key in seen: fails['unknown or repeated pair'] += 1; continue
            seen.add(key); u = U[key[0]]; s = SEG[key[1]]
            a = find(full(u), v.get('turnbull_passage', '')); b = find(s['text'], v.get('source_passage', ''))
            if not a: fails['Turnbull passage not found'] += 1; print('  not found (Turnbull):', key, v.get('turnbull_passage', '')[:80]); continue
            if not b: fails['Hutcheson passage not found'] += 1; print('  not found (Hutcheson):', key, v.get('source_passage', '')[:80]); continue
            k = s['src']
            items.append({'unit': u['id'], 'text': TID[k], 'locus': '%s, %s' % (TITLE[k], s['unit']), 'sourceId': '%s.%s' % (k, s['unit']),
                          'relation': v['relation'], 'severity': int(v['severity']), 'question': (v.get('question') or ins[key]['screen']['question']).strip(),
                          'comment': v['comment'].strip(), 'passage': full(u)[a[0]:a[1]], 'sourcePassage': s['text'][b[0]:b[1]],
                          'confidence': round(float(v['confidence']), 2), 'family': 'H', 'links': links(key[1])})
    order = {uid: i for i, uid in enumerate(ORDER)}
    items.sort(key=lambda d: (order[d['unit']], -d['severity']))
    print(len(items), 'items', dict(collections.Counter(d['relation'] for d in items)), 'severity', dict(collections.Counter(d['severity'] for d in items)),
          'by source', dict(collections.Counter(d['text'] for d in items)), 'dropped', dict(fails))
    if '--write' in sys.argv:
        SRC = {k: "%s, the collection's edition: pairs screened by Claude Sonnet on the paragraphs where Turnbull copies or names Hutcheson and the %d "
                  "paragraphs nearest the Inquiry or the Essay by vocabulary; the pairs it found to treat the same question kept or "
                  "rejected by Claude Opus" % (NAME[k].split(' (')[0], TOP) for k in TID}
        for k, tid in TID.items():
            its = [d for d in items if d['text'] == tid]
            f = os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-%s.json' % tid)
            if not its:
                if os.path.exists(f): os.remove(f)
                continue
            P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': DATE, 'source': SRC[k], 'items': its}
            json.dump(P, open(f, 'w'), ensure_ascii=False, indent=1)
        print('written')
