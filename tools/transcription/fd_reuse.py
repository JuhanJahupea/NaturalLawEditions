# fd_reuse.py: the shared-wording screen of Fordyce's Elements of Moral Philosophy (1754), with the Account and the Advices, against
# every edition of the collection, the Latin segments of Cicero and Seneca (work/latlib/segments.json) and the French corpora
# GRO24, PUF34, DEV56. The screen of tools/transcription/tur_reuse.py made wider: content-word 4-grams, one shared 4-gram makes a
# candidate, runs of four words or more. It prints every candidate with both passages.
# Verdict (2026-12-22, read by Claude Opus): 28 candidates, all dropped. They are set phrases of the moral writing of the time
# ("a future State of Rewards and Punishments", "Moral Sense of Right and Wrong", "an infinitely wise and good Providence") and two
# verses of Scripture both texts quote (Proverbs 3.17; Ecclesiasticus 42.24). No reuse table.
import sys, os, re, json, difflib, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'fordyce-elements-1754'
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


if True:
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
