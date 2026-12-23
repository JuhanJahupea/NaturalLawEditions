# tob_reuse.py [--write]: the shared-wording screen of Turnbull's Observations upon Liberal Education (1742) against every edition of
# the collection, the Latin segments of Cicero and Seneca (work/latlib/segments.json, tools/transcription/latin_sources.py) and the
# French corpora GRO24, PUF34, DEV56 (the screen of tools/transcription/tur_reuse.py).
#  - Step S: content words (English and Latin function words left out; j as i, v as u) in 5-grams; a unit (text and notes) and a
#    unit, page or segment of the other text that share two 5-grams or more are a candidate. The shared runs of five words or more
#    are found by word alignment (difflib); a row marks each run of the unit.
#  - Step K: Claude Opus read every candidate with both passages (printed without --write). The verdicts are in KEEP below.
#  - With --write: writes editions/turnbull-observations-1742/passes/<text id>.json.
import sys, os, re, json, difflib, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'turnbull-observations-1742'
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


PARTS = lambda u: [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]
B = collections.defaultdict(set)
for u in T:
    if u['div'] in ('Cn', 'Tit', 'HT1', 'HT2', 'HT3'): continue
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


if '--write' not in sys.argv:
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

# Step K: the verdicts (2026-12-22, read by Claude Opus): 78 candidates.
# Kept: every Latin candidate, Turnbull's quotations of Cicero (De oratore 3.178-181, Tusculans 5.5, De amicitia 4, De officiis 1.1
# and 2.77) and Seneca (Epistles 6.5); his own prose of earlier books, in runs of eleven words or more: the epistle dedicatory of
# A Treatise on Ancient Painting (1740), Ep.7-Ep.17, which chapter V of the Essay gives again, and Christian Philosophy (the
# Principles, vol. II) C4.6.4 on deficiencies in distributive justice, which Part II, paragraph 5 gives in quotation marks.
# Dropped: what both texts take from a common source: verses of Juvenal (Satire 15, also in Grotius, Culverwell, Cumberland),
# Horace, Persius, Milton and Pope (Hutcheson, Kames, the Principles, Ancient Painting, Justin); Cicero's De oratore 3.178-181 in
# Ancient Painting and the Principles, Seneca's "longum iter" in the Principles; Shaftesbury's Characteristicks in the Principles
# (Pref.13, M1.4.21, M1.5.4, M2.3.18; M1.4.21 cites "the Characteristics") and in Ancient Painting (C7.36, C7.38); Pope's "The
# Design" of the Essay on Man in the Principles (Pref.16); Newton's Opticks, Query 28, in Ancient Painting (C7.16, its note names
# the Opticks); Locke's Education in the Principles (C3.3.2). Also dropped: runs under eleven words of English.
KEEP_LATIN = {5322, 5323, 5324, 5325, 7533, 8125, 8564, 8800, 14410}
KEEP_ED = {('turnbull-principles-1740', 'C4.6.4', 'P2.5'),
           ('turnbull-ancient-painting-1740', 'Ep.7', 'P3.5.2'), ('turnbull-ancient-painting-1740', 'Ep.8', 'P3.5.3'),
           ('turnbull-ancient-painting-1740', 'Ep.9', 'P3.5.4'), ('turnbull-ancient-painting-1740', 'Ep.10', 'P3.5.4'),
           ('turnbull-ancient-painting-1740', 'Ep.11', 'P3.5.6'), ('turnbull-ancient-painting-1740', 'Ep.11', 'P3.5.7'),
           ('turnbull-ancient-painting-1740', 'Ep.12', 'P3.5.1'), ('turnbull-ancient-painting-1740', 'Ep.15', 'P3.5.3'),
           ('turnbull-ancient-painting-1740', 'Ep.17', 'P3.5.2')}
FAM = {'CIC': ('cicero-latin', 'C', 'Cicero'), 'SEN': ('seneca-latin', 'S', 'Seneca'),
       'turnbull-principles-1740': ('turnbull-principles-1740', 'T', None), 'turnbull-ancient-painting-1740': ('turnbull-ancient-painting-1740', 'T', None)}
WORKN = {'turnbull-principles-1740': 'Turnbull, The Principles of Moral and Christian Philosophy (1740)',
         'turnbull-ancient-painting-1740': 'Turnbull, A Treatise on Ancient Painting (1740)'}
rows = collections.defaultdict(list); seen = set()
for tid, pid, uid, t, rec in cands:
    if tid == 'latin':
        if pid not in KEEP_LATIN: continue
        key = rec['src']
    elif (tid, pid, uid) in KEEP_ED: key = tid
    else: continue
    out, fam, auth = FAM[key]
    for part, a0, a1, b0, b1, n in runs(uid, t):
        if n < (5 if tid == 'latin' else 11) or (uid, part, a0) in seen: continue
        seen.add((uid, part, a0))
        a = dict(PARTS(U[uid]))[part]
        if tid == 'latin':
            work, locus = '%s, %s' % (auth, rec['work']), rec['locus']
            label = 'quotation'; conf = 0.95 if n >= 8 else 0.85
            reason = '%d words of %s, %s %s, in runs of five or more.' % (n, auth, rec['work'], rec['locus'])
            links = [['Perseus' if 'perseus' in rec.get('url', '') else 'The Latin Library', rec['url']]] if rec.get('url') else []
            why = 'Read with both passages: Turnbull quotes the text.'
        else:
            work, locus = WORKN[tid], pid
            # a quotation: the run opens with a quotation mark or stands inside one left open before it
            quoted = '“' in a[max(0, a0 - 3):a0 + 2] or a[:a0].count('“') > a[:a0].count('”')
            label = 'quotation' if quoted else 'borrowing'; conf = 0.95 if n >= 20 else 0.85
            reason = "%d words of Turnbull's %s %s in runs of five or more." % (
                n, 'Christian Philosophy' if 'principles' in tid else 'Treatise on Ancient Painting', pid)
            links = []
            why = 'Read with both passages: Turnbull gives again his own words of 1740.'
        r = {'id': 0, 'unit': uid, 'at': [[part, a0, a1]], 'family': fam, 'work': work, 'locus': locus, 'page': '',
             'inNote': part.startswith('n'), 'label': label, 'confidence': conf, 'status': 'match', 'step': 'S', 'passage': a[a0:a1],
             'source': t[b0:b1], 'reason': reason, 'links': links,
             'review': {'step': 'K', 'verdict': 'keep', 'confidence': conf, 'reason': why, 'date': '2026-12-22'}}
        if tid != 'latin': r['toUnit'] = pid
        rows[out].append(r)
STEPS = {'S': 'Shared wording, English and Latin: content-word 5-grams, then word alignment; runs of five words or more (tools/transcription/tob_reuse.py)',
         'K': 'Read by Claude Opus, every candidate: keep or drop'}
LAYER = {'cicero-latin': 'Perseus Digital Library (TEI, CC BY-SA 4.0); The Latin Library for De legibus (tools/transcription/latin_sources.py).',
         'seneca-latin': 'Perseus Digital Library (TEI, CC BY-SA 4.0); The Latin Library for the Dialogi (tools/transcription/latin_sources.py).',
         'turnbull-principles-1740': "The collection's edition turnbull-principles-1740 (editions/turnbull-principles-1740/text.json).",
         'turnbull-ancient-painting-1740': "The collection's edition turnbull-ancient-painting-1740 (editions/turnbull-ancient-painting-1740/text.json)."}
DESC = {'cicero-latin': "Turnbull's quotations of Cicero, read against the Latin text.",
        'seneca-latin': "Turnbull's quotation of Seneca, read against the Latin text.",
        'turnbull-principles-1740': "Wording Turnbull's text shares with his Christian Philosophy (The Principles of Moral and Christian Philosophy, vol. II).",
        'turnbull-ancient-painting-1740': "Wording Turnbull's text shares with his Treatise on Ancient Painting: the epistle dedicatory, given again in chapter V of the Essay."}
SL = {'cicero-latin': 'source (Cicero)', 'seneca-latin': 'source (Seneca)', 'turnbull-principles-1740': 'source (Turnbull)', 'turnbull-ancient-painting-1740': 'source (Turnbull)'}
BASE = {'cicero-latin': 5000, 'seneca-latin': 6000, 'turnbull-principles-1740': 7000, 'turnbull-ancient-painting-1740': 8000}
ORDER = {u['id']: i for i, u in enumerate(T)}
os.makedirs(os.path.join(ROOT, 'editions', ED, 'passes'), exist_ok=True)
for tid, R in sorted(rows.items()):
    R.sort(key=lambda r: (ORDER[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
    for i, r in enumerate(R): r['id'] = BASE[tid] + i
    P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': '2026-12-22', 'textLayer': LAYER[tid],
         'table': {'pass': 'editions/%s/passes/%s.json' % (ED, tid), 'steps': STEPS,
                   'description': DESC[tid] + ' status match: confidence >= 0.5.', 'sourceLabel': SL[tid]},
         'rows': R}
    with open(os.path.join(ROOT, 'editions', ED, 'passes', tid + '.json'), 'w', encoding='utf-8') as f: json.dump(P, f, ensure_ascii=False, indent=1); f.write('\n')
    print(tid, len(R), 'rows', collections.Counter(r['label'] for r in R), [(r['unit'], r['locus'], len(r['passage'])) for r in R])
