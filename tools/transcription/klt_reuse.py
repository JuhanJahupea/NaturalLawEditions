# klt_reuse.py: the shared-wording screen of Kames's Historical Law-Tracts (1792) against every edition of the collection, the Latin
# segments of Cicero and Seneca (work/latlib/segments.json), Justinian's Digest, Code and Institutes (work/latlib/justinian.json),
# Tacitus's Germania and Annals I and Caesar's Gallic War VI (The Latin Library, saved in work/kames_tracts/latin/) and the French
# corpora GRO24, PUF34, DEV56: content-word 4-grams, one shared 4-gram makes a candidate, runs of four words or more (model:
# km_reuse.py). It prints every candidate with both passages; with --write it writes the rows kept (KEEP below) to
# editions/kames-law-tracts-1792/passes/<text id>.json.
# Usage: python3 -I tools/transcription/klt_reuse.py [--write]
# Verdict (2026-12-22, read by Claude Opus): 90 candidates. Kept 15, all quotations Kames cites or names: Justinian's Digest 7
# (D. 5.1.1, 5.1.71, 5.1.73, 28.2.11, 48.4.11, 48.19.5, 50.1.23) and Code 3 (C. 9.8.5, 9.47.22, 11.6.1); Tacitus's Germania 3
# (chs. 20, 21, 25); Caesar's Gallic War 6.23; Cicero's De oratore 1.236 ("to use some of Tully's words", Pref.7). Dropped: the
# same Latin where Grotius, Heineccius or Millar quote it too (Kames cites the ancient text, not them); Institutes 2.19.2, a shorter
# copy of the Digest place Kames quotes; the Twelve Tables formula "suae rei, ita jus esto" (five words; the law as Kames gives it
# is in neither Digest 50.16.120 nor Institutes 2.22.pr); Kames's references to his own Essays by title; Millar's later wording
# (1803, 1806); set phrases ("both in civil and criminal matters", "a regular chain of causes and effects", "confined within
# narrow bounds").
import sys, os, re, json, difflib, unicodedata, collections, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'kames-law-tracts-1792'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']
U = {u['id']: u for u in T}
STOP = set('the a an and or of to in on at by for with from as is are be been was were it its this that these those which who whom whose '
           'not no nor but if so than then there their they them he his him she her we our us you your i my me all any some such '
           'can could may might must shall should will would do does did have has had what when where how also very more most '
           'into upon unto only own same other others one ever every each thus hath doth et in est non ad ut cum quod qui quae '
           'sed ab de ex quam etiam enim aut vel atque nec si said'.split())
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


# Tacitus and Caesar from The Latin Library: one segment a chapter ([n] in the HTML)
LATIN = {'tacitus_tac.ger.shtml': ('TAC', 'Tacitus', 'Germania', 'https://www.thelatinlibrary.com/tacitus/tac.ger.shtml'),
         'tacitus_tac.ann1.shtml': ('TAC', 'Tacitus', 'Annales I', 'https://www.thelatinlibrary.com/tacitus/tac.ann1.shtml'),
         'caesar_gall6.shtml': ('CAES', 'Caesar', 'De bello Gallico VI', 'https://www.thelatinlibrary.com/caesar/gall6.shtml')}
def latlib():
    k = 900000
    for f, (src, auth, work, url) in LATIN.items():
        x = open(os.path.join(WORK, 'kames_tracts', 'latin', f), encoding='utf-8', errors='replace').read()
        x = H.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?is)<head.*?</head>', '', x)))
        for m in re.finditer(r'\[\s*(\d+)\s*\](.*?)(?=\[\s*\d+\s*\]|$)', x, re.S):
            k += 1
            t = re.sub(r'\s+', ' ', re.sub(r'(?<=\s)\d+(?=\s)', ' ', m.group(2))).strip()   # section numbers out
            yield k, t, {'src': src, 'work': work, 'locus': m.group(1), 'url': url, 'id': k, 'auth': auth}


SEG = json.load(open(os.path.join(WORK, 'latlib', 'segments.json')))
JUS = json.load(open(os.path.join(WORK, 'latlib', 'justinian.json')))
SRC = {'latin': ((s['id'], s['text'], s) for s in SEG), 'justinian': ((s['id'], s['text'], s) for s in JUS), 'latlib': latlib()}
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
    # the runs of four words or more the unit shares with t: [(part, a0, a1, b0, b1, words)]
    Bt = toks(t); out = []
    for part, a in PARTS(U[uid]):
        A = toks(a)
        sm = difflib.SequenceMatcher(None, [x[0] for x in A], [x[0] for x in Bt], autojunk=False)
        bl = [m for m in sm.get_matching_blocks() if m.size >= 4]
        grp = []   # runs closer than 12 words in both texts are one row
        for m in bl:
            if grp and m.a - (grp[-1].a + grp[-1].size) < 12 and 0 <= m.b - (grp[-1].b + grp[-1].size) < 40: grp.append(m)
            else:
                if grp: out.append(span(part, A, Bt, grp))
                grp = [m]
        if grp: out.append(span(part, A, Bt, grp))
    return out


def span(part, A, Bt, g):
    return (part, A[g[0].a][1], A[g[-1].a + g[-1].size - 1][2], Bt[g[0].b][1], Bt[g[-1].b + g[-1].size - 1][2], sum(m.size for m in g))


def label(tid, rec):
    if tid in ('latin', 'justinian', 'latlib'): return '%s %s' % (rec.get('work', ''), rec.get('locus', ''))
    return ''


if '--write' not in sys.argv:
    seen = set(); n_c = 0
    for tid, pid, uid, t, rec in cands:
        rr = [r for r in runs(uid, t) if r[5] >= 4]
        if not rr: continue
        for part, a0, a1, b0, b1, n in rr:
            a = dict(PARTS(U[uid]))[part]
            k = (tid, pid, uid, part, a0)
            if k in seen: continue
            seen.add(k); n_c += 1
            print('##', tid, pid, label(tid, rec), '|', uid, part, n, 'words')
            print('   T:', a[max(0, a0 - 60):a0], '[[', a[a0:a1][:500], ']]')
            print('   S:', t[b0:b1][:300])
    print('candidates', n_c)

KEEP = {('latin', 4748, 'Pref.7'),
        ('justinian', 869, 'T7.37'), ('justinian', 939, 'T9.3'), ('justinian', 941, 'T9.4'), ('justinian', 3593, 'T3.18'),
        ('justinian', 7862, 'T9.16'), ('justinian', 8073, 'T9.4'), ('justinian', 8350, 'T7.30'),
        ('justinian', 12151, 'T1.16'), ('justinian', 12388, 'T1.14'), ('justinian', 12737, 'T3.3'),
        ('latlib', 900020, 'T3.16'), ('latlib', 900021, 'T1.34'), ('latlib', 900025, 'T4.8'), ('latlib', 900150, 'T8.2')}
if '--write' in sys.argv:
    # text id, family, author: by the source of the segment
    OUTF = {'CIC': ('cicero-latin', 'C', 'Cicero'), 'DIG': ('digest-latin', 'R', 'Justinian'), 'COD': ('codex-latin', 'R', 'Justinian'),
            'INST': ('institutes-latin', 'R', 'Justinian'), 'TAC': ('tacitus-latin', 'A', 'Tacitus'), 'CAES': ('caesar-latin', 'A', 'Caesar')}
    rows = collections.defaultdict(list); seen = set()
    for tid, pid, uid, t, rec in cands:
        if (tid, pid, uid) not in KEEP: continue
        out, fam, auth = OUTF[rec['src']]
        for part, a0, a1, b0, b1, n in runs(uid, t):
            if n < 4 or (uid, part, a0) in seen: continue
            seen.add((uid, part, a0))
            a = dict(PARTS(U[uid]))[part]
            work, locus = '%s, %s' % (auth, rec['work']), rec['locus']
            conf = 0.95 if n >= 8 else 0.85
            if out == 'cicero-latin': why = 'Kames gives the words as Tully’s.'
            elif fam == 'R': why = 'Kames cites the law in his note or the sentence before.'
            else: why = 'Kames names %s.' % auth
            reason = '%d words of %s, %s %s in runs of four or more. %s' % (n, auth, rec['work'], rec['locus'], why)
            links = [['Perseus' if 'perseus' in rec.get('url', '') else 'The Latin Library', rec['url']]] if rec.get('url') else []
            r = {'id': 0, 'unit': uid, 'at': [[part, a0, a1]], 'family': fam, 'work': work, 'locus': locus, 'page': '',
                 'inNote': part.startswith('n'), 'label': 'quotation', 'confidence': conf, 'status': 'match', 'step': 'S',
                 'passage': a[a0:a1], 'source': t[b0:b1], 'reason': reason, 'links': links,
                 'review': {'step': 'K', 'verdict': 'keep', 'confidence': conf,
                            'reason': 'Read with both passages: Kames quotes the text and names its author or cites the place.', 'date': '2026-12-22'}}
            rows[out].append(r)
    STEPS = {'S': 'Shared wording, English and Latin: content-word 4-grams, then word alignment; runs of four words or more (tools/transcription/klt_reuse.py)',
             'K': 'Read by Claude Opus, every candidate: keep or drop'}
    LAYER = {'cicero-latin': 'Perseus Digital Library (TEI, CC BY-SA 4.0); The Latin Library for De legibus (tools/transcription/latin_sources.py).',
             'digest-latin': 'The Latin Library (thelatinlibrary.com/justinian.html): the Digest, cut by lex by tools/transcription/justinian_sources.py; not kept in the repository.',
             'codex-latin': 'The Latin Library (thelatinlibrary.com/justinian.html): the Codex, cut by lex by tools/transcription/justinian_sources.py; not kept in the repository.',
             'tacitus-latin': 'The Latin Library (thelatinlibrary.com/tacitus.html): the Germania and Annals I, cut by chapter by tools/transcription/klt_reuse.py; saved in work/kames_tracts/latin/, not kept in the repository.',
             'caesar-latin': 'The Latin Library (thelatinlibrary.com/caesar.html): De bello Gallico VI, cut by chapter by tools/transcription/klt_reuse.py; saved in work/kames_tracts/latin/, not kept in the repository.'}
    DESC = {'cicero-latin': "Kames's quotation of Cicero (De oratore) in the preface.",
            'digest-latin': "Kames's quotations of Justinian's Digest, each cited in his note.",
            'codex-latin': "Kames's quotations of Justinian's Code, each cited in his note.",
            'tacitus-latin': "Kames's quotations of Tacitus's Germania.",
            'caesar-latin': "Kames's quotation of Caesar's Gallic War."}
    SL = {'cicero-latin': 'source (Cicero)', 'digest-latin': 'source (Justinian)', 'codex-latin': 'source (Justinian)',
          'tacitus-latin': 'source (Tacitus)', 'caesar-latin': 'source (Caesar)'}
    BASE = {'cicero-latin': 5000, 'digest-latin': 6000, 'codex-latin': 6500, 'tacitus-latin': 7000, 'caesar-latin': 7500}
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
        print(tid, len(R), 'rows', [(r['unit'], r['at'][0][0], r['locus'], r['passage'][:40]) for r in R])
