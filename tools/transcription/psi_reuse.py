# psi_reuse.py: the shared-wording screen of Pufendorf's De statu imperii Germanici (1667) against every edition of the collection,
# the Latin segments of Cicero and Seneca (work/latlib/segments.json) and the French corpora GRO24, PUF34, DEV56, as
# tools/transcription/km_reuse.py: content-word 4-grams (Latin function words left out), one shared 4-gram makes a candidate; then
# word alignment, runs of four words or more. It prints every candidate with both passages; with --write it writes the rows kept
# (KEEP below) to editions/pufendorf-de-statu-imperii-1667/passes/<text id>.json.
# Verdict (2026-12-22, read by Claude Opus): 1 candidate, dropped. Carmichael, Supplementa (1724) II.6.14 shares "Majestatem sive
# summam potestatem" with VI.7, where Pufendorf reports what Hippolithus a Lapide says: a set phrase, not reuse. No 4-gram is shared
# with Cicero, Seneca, Grotius or any other text of the collection. The texts De statu names most (Tacitus, the Golden Bull, the
# Instrumentum pacis of Osnabrueck 1648, the capitulation of Leopold I, Hippolithus a Lapide) are not in the collection. Later texts
# that name the book without shared wording: Carmichael, Supplementa II.8.12 ("in Tractatu de Statu Imperii Germanici ... sub
# simulato nomine Severini de Monzambano"); Thomasius, Von den Mitteldingen (1705) H.1.3 ("wie Monzambano meinet Cap. 8. §. 7.", a
# German paraphrase of VIII.7) and H.1.10 (the Reichs-Lehen as feuda oblata since Conrad I, "wie der Herr von Monzambano beweiset",
# chapter III). No rows are written.
import sys, os, re, json, difflib, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'pufendorf-de-statu-imperii-1667'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']
U = {u['id']: u for u in T}
STOP = set(('et in est non ad ut cum quod qui quae quam si sed de ex a ab e nec aut atque ac quid esse sit se sunt enim autem etiam per hoc '
            'id ea eius eo eam haec hic illa ille ita tam vel neque nam pro sine sub tamen quoque iam tum ne an quidem nos uos me te mihi tibi '
            'sibi suis suo sua suam is erat fuit esset omnia omnes quibus quo qua quem cuius rem re res ius iure iuris que quoque ipse ipsa '
            'ipsum ipsius eorum earum eos eas iis illi illis illud istud iste ista isti hanc hunc huius his hos has quos quas cui qui quorum '
            'dum post ante inter apud contra circa propter quia quoniam quasi uti uelut ubi unde inde sic adeo magis minus plus fere saltem '
            'deinde postea nunc tunc semper nihil aliquid quidquam quicquam nisi etsi licet quidam alius alia aliud alii aliis aliorum '
            'esse fuisse erit sint essent fore potest possit possunt posse debet debere uidetur uidentur facile tantum '
            'the a an and or of to in on at by for with from as is are be been was were it its this that which who not no but if so than '
            'le la les de des du et en un une que qui ne pas il ils se sa son ses au aux par pour dans sur est sont').replace('v', 'u').split())
def norm(w):
    w = unicodedata.normalize('NFD', w.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe'))
    w = ''.join(c for c in w if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u')
    return 'cum' if w == 'quum' else w
def toks(t): return [(norm(m.group()), m.start(), m.end()) for m in re.finditer(r'[^\W\d_]+', t)]
def grams(t, n=4):
    w = [x[0] for x in toks(t) if x[0] not in STOP and len(x[0]) > 2]
    return {' '.join(w[i:i + n]) for i in range(len(w) - n + 1)}
PARTS = lambda u: [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]
B = collections.defaultdict(set)
for u in T:
    if u['div'] in ('Tit', 'Index'): continue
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
        if not sh: continue
        for uid, n in collections.Counter(u for g in sh for u in B[g]).most_common(3): cands.append((tid, pid, uid, t, rec))

def runs(uid, t):
    # the runs of four words or more the unit shares with t: [(part, a0, a1, b0, b1, words)]
    Bt = toks(t); out = []
    for part, a in PARTS(U[uid]):
        A = toks(a)
        sm = difflib.SequenceMatcher(None, [x[0] for x in A], [x[0] for x in Bt], autojunk=False)
        bl = [m for m in sm.get_matching_blocks() if m.size >= 4]
        grp = []
        for m in bl:   # runs closer than 12 words in both texts are one row
            if grp and m.a - (grp[-1].a + grp[-1].size) < 12 and 0 <= m.b - (grp[-1].b + grp[-1].size) < 40: grp.append(m)
            else:
                if grp: out.append(span(part, A, Bt, grp))
                grp = [m]
        if grp: out.append(span(part, A, Bt, grp))
    return out
def span(part, A, Bt, g):
    return (part, A[g[0].a][1], A[g[-1].a + g[-1].size - 1][2], Bt[g[0].b][1], Bt[g[-1].b + g[-1].size - 1][2], sum(m.size for m in g))

if '--write' not in sys.argv:
    seen = set(); k = 0
    for tid, pid, uid, t, rec in cands:
        for part, a0, a1, b0, b1, n in runs(uid, t):
            a = dict(PARTS(U[uid]))[part]
            key = (tid, pid, uid, part, a0)
            if key in seen: continue
            seen.add(key); k += 1
            print('## %d' % k, tid, pid, (rec.get('work', '') + ' ' + rec.get('locus', '')) if tid == 'latin' else '', '|', uid, part, n, 'words')
            print('   T:', a[max(0, a0 - 60):a0], '[[', a[a0:a1][:500], ']]')
            print('   S:', t[max(0, b0 - 60):b0], '[[', t[b0:b1][:400], ']]')
    print(len(cands), 'candidate pairs,', k, 'runs of four words or more')

KEEP = set()   # nothing kept: --write writes no pass
if '--write' in sys.argv: print('no rows kept; no pass written')
