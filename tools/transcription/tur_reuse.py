# tur_reuse.py [--dump]: reuse rows of Turnbull's Principles of Moral and Christian Philosophy (1740) from shared wording, against
# every edition of the collection, the Latin segments of Cicero and Seneca (work/latlib/segments.json, tools/transcription/
# latin_sources.py) and the French corpora GRO24, PUF34, DEV56.
#  - Step S: content words (English and Latin function words left out; j as i, v as u) in 5-grams; a unit (text, notes and margin)
#    and a unit, page or segment of the other text that share two 5-grams or more are a candidate. The shared runs of five words or
#    more are found by word alignment (difflib); a row marks each run of the unit.
#  - Step K: Claude Opus read every candidate with both passages (--dump prints them). The verdicts are in KEEP below.
#  - Writes editions/turnbull-principles-1740/passes/<text id>.json.
import sys, os, re, json, difflib, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'turnbull-principles-1740'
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
def grams(t, n=5):
    w = [x[0] for x in toks(t) if x[0] not in STOP and len(x[0]) > 2]
    return {' '.join(w[i:i + n]) for i in range(len(w) - n + 1)}
PARTS = lambda u: [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))] + ([('m', u['margin'])] if u.get('margin') else [])
B = collections.defaultdict(set)
for u in T:
    if u['div'].startswith('Cn'): continue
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
        if len(sh) < 2: continue
        for uid, n in collections.Counter(u for g in sh for u in B[g]).most_common(3):
            if n >= 2: cands.append((tid, pid, uid, t, rec))


def runs(uid, t):
    # the runs of five words or more the unit shares with t: [(part, a0, a1, b0, b1, words)]
    Bt = toks(t); out = []
    for part, a in PARTS(U[uid]):
        A = toks(a)
        sm = difflib.SequenceMatcher(None, [x[0] for x in A], [x[0] for x in Bt], autojunk=False)
        bl = [m for m in sm.get_matching_blocks() if m.size >= 5]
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


if '--dump' in sys.argv:
    seen = set()
    for tid, pid, uid, t, rec in cands:
        rr = [r for r in runs(uid, t) if r[5] >= 5]
        if not rr: continue
        for part, a0, a1, b0, b1, n in rr:
            a = dict(PARTS(U[uid]))[part]
            k = (tid, pid, uid, part, a0)
            if k in seen: continue
            seen.add(k)
            print('##', tid, pid, (rec.get('work', '') + ' ' + rec.get('locus', '')) if tid == 'latin' else '', '|', uid, part, n, 'words')
            print('   T:', a[max(0, a0 - 60):a0], '[[', a[a0:a1][:500], ']]')
            print('   S:', t[b0:b1][:300])
    sys.exit()
# step K: the verdicts. Kept: every Latin candidate (Turnbull's quotations of Cicero and Seneca in his notes), but one letter
# that Perseus prints twice (Ad familiares 9.14 = Ad Atticum 14.17A); every run of Hutcheson's Inquiry and Essay on the Passions
# of eleven words or more. Dropped: verses and sentences both texts quote from a common source (Cicero's De re publica III.33 and
# Tusculans in Burlamaqui, Culverwell, Heineccius, Grotius; Persius, Horace, Juvenal, Petronius in Heineccius, Grotius, Bayle,
# Hutcheson; Cicero's De officiis I.14 on the title page of the Inquiry), and phrases under eleven words.
DROP_LATIN = {11594}
DROP_ED = {('hutcheson-inquiry-1726', 'Tit'), ('hutcheson-inquiry-1726', 'II.4.4')}   # Cicero's De officiis I.14 and Horace, Epistles I.6.15-16, quoted by both
LATER = {'hutcheson-institutio-1745', 'vattel-1773', 'burlamaqui-1747', 'burlamaqui-droit-politique-1751'}
KEEP_ED = {'hutcheson-passions-1728', 'hutcheson-inquiry-1726'}
FAM = {'CIC': ('cicero-latin', 'C', 'Cicero'), 'SEN': ('seneca-latin', 'S', 'Seneca'),
       'hutcheson-passions-1728': ('hutcheson-passions-1728', 'H', None), 'hutcheson-inquiry-1726': ('hutcheson-inquiry-1726', 'H', None)}
WORKN = {'hutcheson-passions-1728': 'Hutcheson, An Essay on the Nature and Conduct of the Passions and Affections (1728)',
         'hutcheson-inquiry-1726': 'Hutcheson, An Inquiry into the Original of our Ideas of Beauty and Virtue (1726)'}
rows = collections.defaultdict(list); seen = set(); nid = 5000
for tid, pid, uid, t, rec in cands:
    if tid == 'latin':
        if pid in DROP_LATIN: continue
        key = rec['src']
    elif tid in KEEP_ED and (tid, pid) not in DROP_ED: key = tid
    else: continue
    out, fam, auth = FAM[key]
    for part, a0, a1, b0, b1, n in runs(uid, t):
        if n < (5 if tid == 'latin' else 11) or (uid, part, a0) in seen: continue
        seen.add((uid, part, a0))
        a = dict(PARTS(U[uid]))[part]
        notes = ' '.join(x['text'] for x in U[uid].get('notes', []))
        if tid == 'latin':
            work, locus = '%s, %s' % (auth, rec['work']), rec['locus']
            named = 'quotation' ; conf = 0.95 if n >= 8 else 0.85
            reason = '%d words of %s, %s %s, in runs of five or more.' % (n, auth, rec['work'], rec['locus'])
            links = [['Perseus' if 'perseus' in rec.get('url', '') else 'The Latin Library', rec['url']]] if rec.get('url') else []
            src = t[b0:b1]
        else:
            work, locus = WORKN[tid], pid
            nm = 'Hutcheson' in notes
            named = 'quotation' if nm or '“' in a[max(0, a0 - 3):a0 + 2] else 'borrowing'; conf = 0.95 if n >= 20 else 0.85
            reason = '%d words of Hutcheson\'s %s %s in runs of five or more%s.' % (
                n, 'Essay on the Passions' if 'passions' in tid else 'Inquiry', pid, '; Turnbull names Hutcheson in a note of the paragraph' if nm else '')
            links = []; src = t[b0:b1]
        r = {'id': nid, 'unit': uid, 'at': [[part if part != 'm' else 'm', a0, a1]], 'family': fam, 'work': work, 'locus': locus, 'page': '',
             'inNote': part.startswith('n'), 'label': named, 'confidence': conf, 'status': 'match', 'step': 'S', 'passage': a[a0:a1],
             'source': src, 'reason': reason, 'links': links,
             'review': {'step': 'K', 'verdict': 'keep', 'confidence': conf, 'reason': 'Read with both passages: Turnbull quotes or copies the text.', 'date': '2026-12-22'}}
        if tid != 'latin': r['toUnit'] = pid
        rows[out].append(r); nid += 1
STEPS = {'S': 'Shared wording, English and Latin: content-word 5-grams, then word alignment; runs of five words or more (tools/transcription/tur_reuse.py)',
         'K': 'Read by Claude Opus, every candidate: keep or drop'}
LAYER = {'cicero-latin': 'Perseus Digital Library (TEI, CC BY-SA 4.0); The Latin Library for De legibus (tools/transcription/latin_sources.py).',
         'seneca-latin': 'Perseus Digital Library (TEI, CC BY-SA 4.0); The Latin Library for the Dialogi (tools/transcription/latin_sources.py).',
         'hutcheson-passions-1728': "The collection's edition hutcheson-passions-1728 (editions/hutcheson-passions-1728/text.json).",
         'hutcheson-inquiry-1726': "The collection's edition hutcheson-inquiry-1726 (editions/hutcheson-inquiry-1726/text.json)."}
DESC = {'cicero-latin': "Turnbull's quotations of Cicero, read against the Latin text.",
        'seneca-latin': "Turnbull's quotations of Seneca, read against the Latin text.",
        'hutcheson-passions-1728': "Turnbull's quotations of Hutcheson's Essay on the Nature and Conduct of the Passions; he names Hutcheson in most of them (\"whose words I here use\").",
        'hutcheson-inquiry-1726': "Turnbull's quotations of Hutcheson's Inquiry into the Original of our Ideas of Beauty and Virtue."}
SL = {'cicero-latin': 'source (Cicero)', 'seneca-latin': 'source (Seneca)', 'hutcheson-passions-1728': 'source (Hutcheson)', 'hutcheson-inquiry-1726': 'source (Hutcheson)'}
ORDER = {u['id']: i for i, u in enumerate(T)}
os.makedirs(os.path.join(ROOT, 'editions', ED, 'passes'), exist_ok=True)
for tid, R in sorted(rows.items()):
    R.sort(key=lambda r: (ORDER[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
    for i, r in enumerate(R): r['id'] = {'cicero-latin': 5000, 'seneca-latin': 6000, 'hutcheson-passions-1728': 7000, 'hutcheson-inquiry-1726': 8000}[tid] + i
    P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': '2026-12-22', 'textLayer': LAYER[tid],
         'table': {'pass': 'editions/%s/passes/%s.json' % (ED, tid), 'steps': STEPS,
                   'description': DESC[tid] + ' status match: confidence >= 0.5.', 'sourceLabel': SL[tid]},
         'rows': R}
    with open(os.path.join(ROOT, 'editions', ED, 'passes', tid + '.json'), 'w', encoding='utf-8') as f: json.dump(P, f, ensure_ascii=False, indent=1); f.write('\n')
    print(tid, len(R), 'rows', collections.Counter(r['label'] for r in R))
