# tyr_reuse.py: the shared-wording screen of tyrrell-patriarcha-1681 (James Tyrrell, Patriarcha non monarcha, London 1681) against
# every edition of the collection, the Latin segments of Cicero and Seneca (work/latlib/segments.json) and the French corpora GRO24,
# PUF34, DEV56, and Filmer's tracts of 1679 (texts/filmer-tracts-1679): the screen of tools/transcription/km_reuse.py (content-word 4-grams, one shared 4-gram makes a candidate, runs of four
# words or more). It prints every candidate with both passages. Tyrrell writes English; he quotes Latin (Bracton, Fortescue, Magna
# Carta, charters, Tacitus, Juvenal) and a little French, and paraphrases or translates Grotius and Pufendorf in English, so that a
# row against those comes from his citations (tyr_cite.py), not from this screen.
# Verdict: see VERDICT below (read by Claude Opus).
import sys, os, re, json, difflib, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'tyrrell-patriarcha-1681'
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
    if u['div'] in ('Tit', 'Fr', 'Err'): continue
    for _, t in PARTS(u):
        for g in grams(t): B[g].add(u['id'])
def edition(e):
    for u in json.load(open(os.path.join(ROOT, 'editions', e, 'text.json')))['units']:
        yield u['id'], u['text'] + ' || ' + ' || '.join(n['text'] for n in u.get('notes', [])), u
SEG = json.load(open(os.path.join(WORK, 'latlib', 'segments.json')))
SRC = {'latin': ((s['id'], s['text'], s) for s in SEG)}
for sig in ('GRO24', 'PUF34', 'DEV56'):
    SRC[sig] = ((p['id'], p['text'], p) for p in json.load(open(os.path.join(WORK, 'corpus', sig + '.json')))['pages'])
# Filmer's tracts other than Patriarcha, as the volume of 1679 prints them (texts/filmer-tracts-1679), which Tyrrell cites by page
SRC['filmer-tracts-1679'] = ((p['id'], p['body'] + ' || ' + ' || '.join(p.get('margin') if isinstance(p.get('margin'), list) else []), p)
                             for p in json.load(open(os.path.join(ROOT, 'texts', 'filmer-tracts-1679', 'FT79.json')))['pages'])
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

VERDICT = """Read by Claude Opus, 2026-12-29: 639 candidates of four words or more. Filmer (filmer-patriarcha-1680 89,
filmer-tracts-1679 195): Tyrrell quotes Filmer page by page; these are taken up by tools/transcription/tyr_filmer.py, which reads them
against the page. Locke, Two Treatises (208) and Sidney, Discourses (78): later works (1690, 1698) that quote the same passages of
Filmer, the same verses of Genesis, Bracton, Fortescue and Tacitus; no row (a row would belong to their editions, and they are by
their builders). Millar (22): Tacitus, Germania 11, and Fortescue, De laudibus 9 and 13, which both quote; no row. Kames, De Lolme,
Hutcheson, Turnbull, Fordyce, Mackintosh, Culverwell (47): stock phrases ("power of life and death over", "Honour thy Father and thy
Mother", "Nullum tempus occurrit Regi", "by nature the things contained in the law", Romans 2.14); no row. Cumberland, Grotius,
Pufendorf: no shared wording (Tyrrell writes English and gives them in English); his citations of Grotius and Pufendorf are read
by tools/transcription/tyr_cite.py. Latin segments (Cicero, Seneca) and the French corpora GRO24, PUF34, DEV56: nothing. No row
from this screen."""
