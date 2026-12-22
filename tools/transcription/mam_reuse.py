# mam_reuse.py: the shared-wording screen of Hutcheson and Moor's Meditations of Marcus Aurelius (Glasgow 1742) against every
# edition of the collection (Hutcheson's among them), the Latin segments of Cicero and Seneca (work/latlib/segments.json) and the
# French corpora GRO24, PUF34, DEV56: the wider screen of tools/transcription/fd_reuse.py (content-word 4-grams, one shared 4-gram
# makes a candidate, runs of four words or more). It prints every candidate with both passages; with --write it writes the rows kept
# (KEEP below) to editions/aurelius-meditations-1742/passes/<text id>.json.
# Verdict (2026-12-22, read by Claude Opus): 26 candidates. Kept 1: Cicero, De officiis 1.102, which the translators quote and name
# in their note to VII.24. Dropped: the same lines of Cicero in Hutcheson's Institutio (1745) I.6.3 and System (1755) I.5.5, later
# books that quote Cicero with the same reference (the common source is Cicero); the Latin verse the translators quote and other
# editions quote too (Persius 2.73-75 in X.8, Juvenal 8.84 in X.8, Lucan 9.575-80 in XI.12, Virgil, Georgics 4.219-27 in V.27:
# Grotius, Heineccius, Burlamaqui, Turnbull); verses of Scripture in the notes (Acts 17.27, Romans 8.28 and 14.18, Hebrews 1.14,
# Leviticus 11.44, Matthew 5.48), which Turnbull quotes too; set phrases ("infinite power, wisdom, and goodness", "instances of this
# kind"). No shared wording with the English editions of Hutcheson (Inquiry, Passions, System) beyond these.
import sys, os, re, json, difflib, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'aurelius-meditations-1742'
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

KEEP = {('latin', 8664, 'VII.24')}
if '--write' in sys.argv:
    FAM = {'CIC': ('cicero-latin', 'C', 'Cicero')}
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
                reason = '%d words of %s, %s %s, which the translators name.' % (n, auth, rec['work'], rec['locus'])
                links = [['Perseus', rec['url']]] if rec.get('url') else []
            else:
                raise ValueError('only Latin rows are kept: %s' % tid)
            r = {'id': 0, 'unit': uid, 'at': [[part, a0, a1]], 'family': fam, 'work': work, 'locus': locus, 'page': '',
                 'inNote': part.startswith('n'), 'label': 'quotation', 'confidence': conf, 'status': 'match', 'step': 'S',
                 'passage': a[a0:a1], 'source': t[b0:b1], 'reason': reason, 'links': links,
                 'review': {'step': 'K', 'verdict': 'keep', 'confidence': conf, 'reason': 'Read with both passages: the translators quote the text and name its author.', 'date': '2026-12-22'}}
            if tid != 'latin': r['toUnit'] = pid
            rows[out].append(r)
    STEPS = {'S': 'Shared wording, English and Latin: content-word 4-grams, then word alignment; runs of four words or more (tools/transcription/mam_reuse.py)',
             'K': 'Read by Claude Opus, every candidate: keep or drop'}
    LAYER = {'cicero-latin': 'Perseus Digital Library (TEI, CC BY-SA 4.0); The Latin Library for De legibus (tools/transcription/latin_sources.py).'}
    DESC = {'cicero-latin': "The translators' quotation of Cicero (De officiis) in their notes, read against the Latin text."}
    SL = {'cicero-latin': 'source (Cicero)'}
    ORDER = {u['id']: i for i, u in enumerate(T)}
    os.makedirs(os.path.join(ROOT, 'editions', ED, 'passes'), exist_ok=True)
    for tid, R in sorted(rows.items()):
        R.sort(key=lambda r: (ORDER[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
        for i, r in enumerate(R): r['id'] = {'cicero-latin': 5000}[tid] + i
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': '2026-12-22', 'textLayer': LAYER[tid],
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, tid), 'steps': STEPS,
                       'description': DESC[tid] + ' status match: confidence >= 0.5.', 'sourceLabel': SL[tid]},
             'rows': R}
        with open(os.path.join(ROOT, 'editions', ED, 'passes', tid + '.json'), 'w', encoding='utf-8') as f: json.dump(P, f, ensure_ascii=False, indent=1); f.write('\n')
        print(tid, len(R), 'rows', [(r['unit'], r['locus'], r['passage'][:50]) for r in R])
