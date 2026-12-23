# pei_reuse.py: the shared-wording screen of Pufendorf's Einleitung zu der Historie (Frankfurt am Main 1682) against every edition
# of the collection (the German texts of Thomasius among them), the Latin segments of Cicero and Seneca (work/latlib/segments.json)
# and the French corpora GRO24, PUF34, DEV56 (work/corpus/): content-word 4-grams (long s, umlauts, u/v and i/j folded; German,
# Latin, French and English function words left out), one shared 4-gram makes a candidate, then word alignment; runs of four
# words or more. It prints every candidate with both passages. Rows kept would go to editions/pufendorf-einleitung-1682/passes/;
# none is kept (KEEP below), so the script writes nothing.
# Verdict (2026-12-22, read by Claude Opus): one candidate, kept none. C.8.1, side note "Carolus Magnus. | Ludovicus Pius" against
# Grotius, De iure belli ac pacis I.3.13 ("Carolus Magnus, & Ludovicus Pius"): two names, no borrowing. The German texts of
# Thomasius (1705-1725) share no content-word 4-gram with the Einleitung; the Latin and French texts none. No reuse table, no
# incoming link.
import sys, os, re, json, difflib, unicodedata, collections
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORK = os.path.join(ROOT, 'work')
ED = 'pufendorf-einleitung-1682'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']
U = {u['id']: u for u in T}
STOP = set((
    # German
    'der die das den dem des ein eine einen einem einer eines und oder aber auch als wie so daß dass da daher dann denn doch nicht nur '
    'noch schon sehr mehr viel wol wohl zu zum zur von vom vor nach mit ohne bey bei aus auf auß für vor über unter durch gegen um an am '
    'im in ins ist sind war waren wird werden worden wurde wurden hat haben hatte hatten habe kan kann können konte konnte solte sollen '
    'muß müssen mag mögen will wollen wolte er sie es ihn ihm ihr ihre ihren ihrem ihrer ihres sein seine seinen seinem seiner seines '
    'sich man wir uns ich mir mich du dir dich dieser diese dieses diesen diesem jener jene jenes welcher welche welches welchen welchem '
    'derer dero deren dessen deß was wer wo wann wenn ob weil alle allen aller alles andere andern anderen ander keine kein keinen '
    'selbst selbige selbigen solche solcher solches solchen etwa itzo jetzo nun gar ja nit nicht biß bis gleich zwar sondern also '
    # Latin
    'et in est non ad ut cum quod qui quae sed ab de ex quam etiam enim aut vel atque nec si per pro sub sunt esse '
    # French
    'le la les de des du un une et en que qui ne pas au aux par pour sur dans est sont il ils elle se sa son ses leur leurs '
    # English
    'the a an and or of to on at by for with from as is are be been was were it its this that which not but if so than they them '
    'he his him we our you have has had').split())
def norm(w):
    w = unicodedata.normalize('NFD', w.replace('ſ', 's').replace('ß', 'ss')); w = ''.join(c for c in w if not unicodedata.combining(c)).lower()
    return w.replace('j', 'i').replace('v', 'u').replace('th', 't').replace('y', 'i')
STOP = {norm(w) for w in STOP}   # the stop words in the folded form of the tokens
def toks(t): return [(norm(m.group()), m.start(), m.end()) for m in re.finditer(r'[^\W\d_]+', t)]
def grams(t, n=4):
    w = [x[0] for x in toks(t) if x[0] not in STOP and len(x[0]) > 2]
    return {' '.join(w[i:i + n]) for i in range(len(w) - n + 1)}
PARTS = lambda u: [('t', u['text'])] + ([('m', u['margin'])] if u.get('margin') else [])
B = collections.defaultdict(set)
for u in T:
    if u['div'] in ('Tit', 'Reg', 'Err'): continue
    for _, t in PARTS(u):
        for g in grams(t): B[g].add(u['id'])
def edition(e):
    for u in json.load(open(os.path.join(ROOT, 'editions', e, 'text.json')))['units']:
        yield u['id'], u['text'] + ' || ' + ' || '.join(n['text'] for n in u.get('notes', [])) + (' || ' + u['margin'] if u.get('margin') else ''), u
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
def span(part, A, Bt, g):
    return (part, A[g[0].a][1], A[g[-1].a + g[-1].size - 1][2], Bt[g[0].b][1], Bt[g[-1].b + g[-1].size - 1][2], sum(m.size for m in g))
def runs(uid, t):
    Bt = toks(t); out = []
    for part, a in PARTS(U[uid]):
        A = toks(a)
        sm = difflib.SequenceMatcher(None, [x[0] for x in A], [x[0] for x in Bt], autojunk=False)
        bl = [m for m in sm.get_matching_blocks() if m.size >= 4]
        grp = []
        for m in bl:
            if grp and m.a - (grp[-1].a + grp[-1].size) < 12 and 0 <= m.b - (grp[-1].b + grp[-1].size) < 40: grp.append(m)
            else:
                if grp: out.append(span(part, A, Bt, grp))
                grp = [m]
        if grp: out.append(span(part, A, Bt, grp))
    return out
KEEP = set()   # nothing kept
if True:
    seen = set(); n = 0
    for tid, pid, uid, t, rec in cands:
        for part, a0, a1, b0, b1, k in [r for r in runs(uid, t) if r[5] >= 4]:
            a = dict(PARTS(U[uid]))[part]
            key = (tid, pid, uid, part, a0)
            if key in seen: continue
            seen.add(key); n += 1
            print('##', tid, pid, (rec.get('work', '') + ' ' + rec.get('locus', '')) if tid == 'latin' else '', '|', uid, part, k, 'words')
            print('   T:', a[max(0, a0 - 60):a0], '[[', a[a0:a1][:500], ']]')
            print('   S:', t[max(0, b0 - 60):b0], '[[', t[b0:b1][:400], ']]')
    print('candidates with runs of four words or more:', n, '; pairs screened:', len(cands))
