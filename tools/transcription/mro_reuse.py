# mro_reuse.py: the shared-wording screen of Millar's The Origin of the Distinction of Ranks (1806), with Craig's Account and the 1771
# Preface, against every edition of the collection, the Latin segments of Cicero and Seneca (work/latlib/segments.json) and the
# French corpora GRO24, PUF34, DEV56: the screen of tools/transcription/km_reuse.py (content-word 4-grams, one shared 4-gram makes a
# candidate, runs of four words or more). It prints every candidate with both passages; with --write it writes the rows kept (KEEP
# below) to editions/millar-ranks-1806/passes/<text id>.json.
# Verdict (2026-12-22, read by Claude Opus): 178 candidates. Kept 15, all with Millar's Historical View of the English Government
# (1787; the collection holds the edition of 1803). 12 are passages of the Ranks that Millar repeats in the Historical View: the
# feudal incidents of relief, marriage, aid and escheat (C4.2.16, C4.2.19, C4.2.21, C4.2.22), the extent of the modern kingdoms
# (C4.1.17), the tribes withdrawn to their places of abode (C4.1.6), the judge and the friends of either party (C1.4.11), the
# independent proprietors (C4.2.23), the trades and professions (C5.2.3), the first union of the sexes (C1.1.6-8). The same 12 pairs
# are kept from the other side in editions/millar-historical-view-1803/passes/millar-ranks-1806.json. 3 are Craig's quotations of the
# Historical View in the Account (Acc.107, Acc.113, Acc.126). Dropped: the titles of the Historical View (Acc.54, 62, 90, 140, 142);
# Millar's quotations of Tacitus and Caesar, which the Historical View, Grotius, Heineccius and Kames's Law Tracts also quote, and of
# Aristotle (Heineccius); short shared phrases ("the power of life and death over", "to multiply the comforts and conveniencies of
# life", "the kings of the first and second race", "formed upon the ruins of the Roman empire"); "reflects honour upon the society to
# which he belongs", in Kames's Law Tracts of another man; French phrases in the notes and the titles of French books.
import sys, os, re, json, difflib, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'millar-ranks-1806'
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
    if u['div'] in ('Tit', 'Cn'): continue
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
    return (part, A[g[0].a][1], A[g[-1].a + g[-1].size - 1][2], Bt[g[0].b][1], Bt[g[-1].b + g[-1].size - 1][2], sum(m.size for m in g), len(g))


if '--write' not in sys.argv:
    seen = set()
    for tid, pid, uid, t, rec in cands:
        rr = [r for r in runs(uid, t) if r[5] >= 4]
        if not rr: continue
        for part, a0, a1, b0, b1, n, nb in rr:
            a = dict(PARTS(U[uid]))[part]
            k = (tid, pid, uid, part, a0)
            if k in seen: continue
            seen.add(k)
            print('##', tid, pid, (rec.get('work', '') + ' ' + rec.get('locus', '')) if tid == 'latin' else '', '|', uid, part, n, 'words')
            print('   T:', a[max(0, a0 - 60):a0], '[[', a[a0:a1][:500], ']]')
            print('   S:', t[b0:b1][:300])

HV = 'millar-historical-view-1803'
KEEP = {(HV, 'I.11.9', 'C4.2.16'), (HV, 'I.11.5', 'C4.2.19'), (HV, 'I.11.7', 'C4.2.21'), (HV, 'I.11.8', 'C4.2.22'), (HV, 'I.4.20', 'C4.1.17'),
        (HV, 'II.5.9', 'C4.1.6'), (HV, 'I.4.31', 'C1.4.11'), (HV, 'IVc6.2.19', 'C1.1.6'), (HV, 'IVc6.2.19', 'C1.1.7'), (HV, 'IVc6.2.19', 'C1.1.8'),
        (HV, 'IIIc1.1.8', 'C4.2.23'), (HV, 'II.10.5', 'C5.2.3'),
        (HV, 'IV.2.32', 'Acc.113'), (HV, 'IV.7.37', 'Acc.126'), (HV, 'IVc8s1.2.9', 'Acc.107')}
if '--write' in sys.argv:
    rows = collections.defaultdict(list); seen = set()
    for tid, pid, uid, t, rec in cands:
        if (tid, pid, uid) not in KEEP: continue
        for part, a0, a1, b0, b1, n, nb in runs(uid, t):
            if n < 4 or (uid, part, a0) in seen: continue
            seen.add((uid, part, a0))
            a = dict(PARTS(U[uid]))[part]
            if uid.startswith('Acc'):
                label = 'quotation'; conf = 0.95
                reason = "%d words of Millar's Historical View %s, which Craig quotes as Millar's." % (n, pid)
                rv = 'Read with both passages: Craig quotes the Historical View and names it or its author.'
            else:
                label = 'verbatim' if nb == 1 else 'close paraphrase'; conf = 0.9 if n >= 10 else (0.8 if n >= 6 else 0.6)
                reason = "%d words of the Historical View %s in runs of four or more: Millar repeats his own wording of the Ranks." % (n, pid)
                rv = 'Read with both passages: the same argument in the same words; the Ranks (1771, 1779) is the earlier text.'
            r = {'id': 0, 'unit': uid, 'at': [[part, a0, a1]], 'family': 'M', 'work': 'Millar, An Historical View of the English Government (1803)',
                 'locus': pid, 'page': '', 'inNote': part.startswith('n'), 'label': label, 'confidence': conf, 'status': 'match', 'step': 'S',
                 'passage': a[a0:a1], 'source': t[b0:b1], 'reason': reason, 'links': [], 'toUnit': pid,
                 'review': {'step': 'K', 'verdict': 'keep', 'confidence': conf, 'reason': rv, 'date': '2026-12-22'}}
            rows[tid].append(r)
    STEPS = {'S': 'Shared wording, English, French and Latin: content-word 4-grams, then word alignment; runs of four words or more (tools/transcription/mro_reuse.py)',
             'K': 'Read by Claude Opus, every candidate: keep or drop'}
    LAYER = {HV: "The collection's edition millar-historical-view-1803 (editions/millar-historical-view-1803/text.json)."}
    DESC = {HV: "Passages of the Ranks that Millar repeats in his Historical View of the English Government (first edition 1787; the "
                "collection holds the edition of 1803), and Craig's quotations of the Historical View in his Account."}
    SL = {HV: 'Historical View'}
    ORDER = {u['id']: i for i, u in enumerate(T)}
    os.makedirs(os.path.join(ROOT, 'editions', ED, 'passes'), exist_ok=True)
    for tid, R in sorted(rows.items()):
        R.sort(key=lambda r: (ORDER[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
        for i, r in enumerate(R): r['id'] = 8000 + i
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': '2026-12-22', 'textLayer': LAYER[tid],
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, tid), 'steps': STEPS,
                       'description': DESC[tid] + ' status match: confidence >= 0.5.', 'sourceLabel': SL[tid]},
             'rows': R}
        with open(os.path.join(ROOT, 'editions', ED, 'passes', tid + '.json'), 'w', encoding='utf-8') as f: json.dump(P, f, ensure_ascii=False, indent=1); f.write('\n')
        print(tid, len(R), 'rows', [(r['unit'], r['locus'], r['label'], r['passage'][:50]) for r in R])
