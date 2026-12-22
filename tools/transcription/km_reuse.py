# km_reuse.py: the shared-wording screen of Kames's Essays on the Principles of Morality and Natural Religion (1779) against every
# edition of the collection, the Latin segments of Cicero and Seneca (work/latlib/segments.json) and the French corpora GRO24,
# PUF34, DEV56: the wider screen of tools/transcription/fd_reuse.py (content-word 4-grams, one shared 4-gram makes a candidate,
# runs of four words or more). It prints every candidate with both passages; with --write it writes the rows kept (KEEP below) to
# editions/kames-essays-1779/passes/<text id>.json.
# Verdict (2026-12-22, read by Claude Opus): 30 candidates. Kept 5: Cicero, De natura deorum 1.84 (II3.2, note) and De fato 13 and
# 28 (I3.36, note), which Kames names; Hutcheson's Inquiry (1726) II.7.1, his definition of obligation, which Kames quotes (I2.3.4),
# and II.0.0, his definition of moral goodness, which Kames gives in Hutcheson's words (I2.3.3). Dropped: Terence's lines in the
# Heautontimorumenos (I2.9.28), which Cicero also quotes; Horace's "naturam expellas furca" (also in Heineccius); Shaftesbury's "virtue
# is the good, and vice the ill of every one" (also in Turnbull); the title of Berkeley's Principles; set phrases ("sense of right and
# wrong", "a fortuitous concourse of atoms", "a law in the strictest sense").
import sys, os, re, json, difflib, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'kames-essays-1779'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']
U = {u['id']: u for u in T}
STOP = set('the a an and or of to in on at by for with from as is are be been was were it its this that these those which who whom whose '
           'not no nor but if so than then there their they them he his him she her we our us you your i my me all any some such '
           'can could may might must shall should will would do does did have has had what when where how also very more most '
           'into upon unto only own same other others one ever every each thus hath doth et in est non ad ut cum quod qui quae '
           'sed ab de ex quam etiam enim aut vel atque nec si'.split())
def norm(w):
    w = unicodedata.normalize('NFD', w.replace('ſ', 's')); return ''.join(c for c in w if not unicodedata.combining(c)).lower().replace('j', 'i').replace('v', 'u')
def toks(t): return [(norm(m.group()), m.start(), m.end()) for m in re.finditer(r'[^\W\d_]+', t)]
def grams(t, n=4):
    w = [x[0] for x in toks(t) if x[0] not in STOP and len(x[0]) > 2]
    return {' '.join(w[i:i + n]) for i in range(len(w) - n + 1)}
PARTS = lambda u: [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))] + ([('m', u['margin'])] if u.get('margin') else [])
B = collections.defaultdict(set)
for u in T:
    if u['div'] == 'Tit': continue
    for _, t in PARTS(u):
        for g in grams(t): B[g].add(u['id'])
def edition(e):
    for u in json.load(open(os.path.join(ROOT, 'editions', e, 'text.json')))['units']:
        yield u['id'], u['text'] + ' || ' + ' || '.join(n['text'] for n in u.get('notes', [])), u
SEG = json.load(open(os.path.join(WORK, 'latlib', 'segments.json')))
SRC = {'latin': ((s['id'], s['text'], s) for s in SEG)}
for sig in ('GRO24', 'PUF34', 'DEV56'):
    SRC[sig] = ((p['id'], p['text'], p) for p in json.load(open(os.path.join(WORK, 'corpus', sig + '.json')))['pages'])
for e in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
    if e != ED and os.path.exists(os.path.join(ROOT, 'editions', e, 'text.json')): SRC[e] = edition(e)
cands = []
for tid, it in SRC.items():
    for pid, t, rec in it:
        sh = [g for g in grams(t) if g in B]
        if len(sh) < 1: continue
        for uid, n in collections.Counter(u for g in sh for u in B[g]).most_common(3):
            if n >= 1: cands.append((tid, pid, uid, t, rec))


def runs(uid, t):
    # the runs of five words or more the unit shares with t: [(part, a0, a1, b0, b1, words)]
    Bt = toks(t); out = []
    for part, a in PARTS(U[uid]):
        A = toks(a)
        sm = difflib.SequenceMatcher(None, [x[0] for x in A], [x[0] for x in Bt], autojunk=False)
        bl = [m for m in sm.get_matching_blocks() if m.size >= 4]
        # runs closer than 12 words in both texts are one row
        grp = []
        for m in bl:
            if grp and m.a - (grp[-1].a + grp[-1].size) < 12 and 0 <= m.b - (grp[-1].b + grp[-1].size) < 40: grp.append(m)
            else:
                if grp: out.append(span(part, A, Bt, grp))
                grp = [m]
        if grp: out.append(span(part, A, Bt, grp))
    return out


def span(part, A, Bt, g):
    return (part, A[g[0].a][1], A[g[-1].a + g[-1].size - 1][2], Bt[g[0].b][1], Bt[g[-1].b + g[-1].size - 1][2], sum(m.size for m in g))


if '--write' not in sys.argv:
    seen = set()
    for tid, pid, uid, t, rec in cands:
        rr = [r for r in runs(uid, t) if r[5] >= 4]
        if not rr: continue
        for part, a0, a1, b0, b1, n in rr:
            a = dict(PARTS(U[uid]))[part]
            k = (tid, pid, uid, part, a0)
            if k in seen: continue
            seen.add(k)
            print('##', tid, pid, (rec.get('work', '') + ' ' + rec.get('locus', '')) if tid == 'latin' else '', '|', uid, part, n, 'words')
            print('   T:', a[max(0, a0 - 60):a0], '[[', a[a0:a1][:500], ']]')
            print('   S:', t[b0:b1][:300])

KEEP = {('latin', 7733, 'II3.2'), ('latin', 8523, 'I3.36'), ('latin', 8538, 'I3.36'),
        ('hutcheson-inquiry-1726', 'II.7.1', 'I2.3.4'), ('hutcheson-inquiry-1726', 'II.0.0', 'I2.3.3')}
if '--write' in sys.argv:
    FAM = {'CIC': ('cicero-latin', 'C', 'Cicero'), 'hutcheson-inquiry-1726': ('hutcheson-inquiry-1726', 'H', None)}
    rows = collections.defaultdict(list); seen = set()
    for tid, pid, uid, t, rec in cands:
        if (tid, pid, uid) not in KEEP: continue
        out, fam, auth = FAM[rec['src'] if tid == 'latin' else tid]
        for part, a0, a1, b0, b1, n in runs(uid, t):
            if n < 4 or (uid, part, a0) in seen: continue
            seen.add((uid, part, a0))
            a = dict(PARTS(U[uid]))[part]
            if tid == 'latin':
                work, locus = '%s, %s' % (auth, rec['work']), rec['locus']; conf = 0.95
                reason = '%d words of %s, %s %s, which Kames names.' % (n, auth, rec['work'], rec['locus'])
                links = [['Perseus', rec['url']]] if rec.get('url') else []
            else:
                work, locus = 'Hutcheson, An Inquiry into the Original of our Ideas of Beauty and Virtue (1726)', pid; conf = 0.95 if n >= 20 else 0.85
                reason = "%d words of Hutcheson's Inquiry %s in runs of four or more; Kames names Hutcheson." % (n, pid); links = []
            r = {'id': 0, 'unit': uid, 'at': [[part, a0, a1]], 'family': fam, 'work': work, 'locus': locus, 'page': '',
                 'inNote': part.startswith('n'), 'label': 'quotation', 'confidence': conf, 'status': 'match', 'step': 'S',
                 'passage': a[a0:a1], 'source': t[b0:b1], 'reason': reason, 'links': links,
                 'review': {'step': 'K', 'verdict': 'keep', 'confidence': conf, 'reason': 'Read with both passages: Kames quotes the text and names its author.', 'date': '2026-12-22'}}
            if tid != 'latin': r['toUnit'] = pid
            rows[out].append(r)
    STEPS = {'S': 'Shared wording, English and Latin: content-word 4-grams, then word alignment; runs of four words or more (tools/transcription/km_reuse.py)',
             'K': 'Read by Claude Opus, every candidate: keep or drop'}
    LAYER = {'cicero-latin': 'Perseus Digital Library (TEI, CC BY-SA 4.0); The Latin Library for De legibus (tools/transcription/latin_sources.py).',
             'hutcheson-inquiry-1726': "The collection's edition hutcheson-inquiry-1726 (editions/hutcheson-inquiry-1726/text.json)."}
    DESC = {'cicero-latin': "Kames's quotations of Cicero (De natura deorum, De fato), read against the Latin text.",
            'hutcheson-inquiry-1726': "Kames's quotations of Hutcheson's Inquiry into the Original of our Ideas of Beauty and Virtue."}
    SL = {'cicero-latin': 'source (Cicero)', 'hutcheson-inquiry-1726': 'source (Hutcheson)'}
    ORDER = {u['id']: i for i, u in enumerate(T)}
    os.makedirs(os.path.join(ROOT, 'editions', ED, 'passes'), exist_ok=True)
    for tid, R in sorted(rows.items()):
        R.sort(key=lambda r: (ORDER[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
        for i, r in enumerate(R): r['id'] = {'cicero-latin': 5000, 'hutcheson-inquiry-1726': 8000}[tid] + i
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': '2026-12-22', 'textLayer': LAYER[tid],
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, tid), 'steps': STEPS,
                       'description': DESC[tid] + ' status match: confidence >= 0.5.', 'sourceLabel': SL[tid]},
             'rows': R}
        with open(os.path.join(ROOT, 'editions', ED, 'passes', tid + '.json'), 'w', encoding='utf-8') as f: json.dump(P, f, ensure_ascii=False, indent=1); f.write('\n')
        print(tid, len(R), 'rows', [(r['unit'], r['locus'], r['passage'][:50]) for r in R])
