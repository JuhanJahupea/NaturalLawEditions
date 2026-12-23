# ksk_reuse.py: the shared-wording screen of Kames's Sketches of the History of Man (3rd ed., 1788) against every edition of the
# collection, the Latin segments of Cicero and Seneca (work/latlib/segments.json) and the French corpora GRO24, PUF34, DEV56: the
# screen of tools/transcription/km_reuse.py (content-word 4-grams, one shared 4-gram makes a candidate, runs of four words or more).
# It prints every candidate with both passages; with --write it writes the rows kept (KEEP below) to
# editions/kames-sketches-1788/passes/<text id>.json.
# Usage: python3 -I tools/transcription/ksk_reuse.py [--write]
# Besides the model's sources: Justinian's Digest and Code (work/latlib/justinian.json), Tacitus's Germania and Annals I and Caesar's
# Gallic War VI (The Latin Library pages saved by the Law-Tracts screen, copied to work/kames_sketches/latin/; The Latin Library now
# refuses scripts). The reasons of the rows from Kames's
# own books give the share of the passage in their first editions (ECCO-TCP: Essays 1751, Elements 1762, Law-Tracts 1758, copied to
# work/kames_sketches/tcp_kames/) and in the Sketches of 1774 (work/kames_sketches/tcp/).
# Verdict (2026-12-22, read by Claude Opus): 478 candidates. Kept 76 rows from 61 candidates.
# Rerun 2026-12-23 on the final texts of the Elements and the Law-Tracts and on the corrected text of the Sketches: 812 candidates.
# The new ones are from editions added since (the Principles of Equity 325, Mackintosh 7) and from ties between units, now broken
# in id order. All read; none kept (see Dropped). The same 76 rows.
# - Latin, all quotations Kames gives in Latin: Cicero 6 (De inventione 1.2, Pro Archia 23, De officiis 1.57, De fato 28, Ad Atticum
#   1.16.5, Ad Brutum 1.12.2); Digest 3 (D. 9.2.29, 9.2.49, 18.1.1); Code 2 (C. 9.8.5, 9.47.22); Tacitus's Germania 8 (chs. 7, 8, 10,
#   15, 18 twice, 24, 35); Caesar's Gallic War 3 (6.19, 6.23 twice). Kames names the author or cites the place, except De officiis
#   1.57 (II7.1) and Germania 15 (I5.17, note), given without a name, and De fato 28 (III2.A.6), the ignava ratio of Chrysippus.
# - Kames's own books: the Essays (29 rows), the Elements of Criticism (14) and the Historical Law-Tracts (11). Kames repeats
#   paragraphs of the Essays in Book III, Sketch II and its appendix (liberty and necessity, chance and contingency, the moral sense);
#   of the Elements on propriety, the common nature of man, resentment, Plautus's raillery and the sentence against Ravaillac; of the
#   Law-Tracts on the punishment of children for the crimes of parents, meals in the shepherd state, entails and private revenge.
#   Most passages are in the Sketches of 1774 in full; in the first editions of the other books some are in part, some not at all
#   (the Plautus passage and the Ravaillac sentence are not in the Elements of 1762; the knitting and the musical instrument, III2.1.5,
#   are in neither the Essays of 1751 nor the Sketches of 1774). The tables give the facts, not the order of writing.
# Dropped:
# - Quotations of a third text that Kames's other books or other authors also quote: Macpherson's Ossian (12 candidates with the
#   Elements), the Bible (Genesis 42.21, Ezekiel 18, Micah 6.6-8, Ruth 3, Proverbs 31, Acts 10.34, James 1.27, Romans 14.17), Quintilian
#   12.10.9 on Phidias, Virgil, Horace, Terence's "Homo sum", Shakespeare, Pope's Homer, the scholastic mnemonics in Reid's account of
#   Aristotle's logic; the same Latin of Cicero, Tacitus, the Digest and the Code where Grotius, Heineccius, Hutcheson, Millar, Seneca or
#   the Law-Tracts quote it too (Kames cites the ancient text). Hume's History (Leolf and King Edmund, I5.38), which Millar's
#   Historical View also follows: Kames died in 1782 and the Historical View is of 1787.
# - The Principles of Equity (kames-equity-1778): its table into this edition records the passages the two books share (188 rows);
#   the pair has one table. Mackintosh (1791, 1799): references to L'Esprit des loix by title and a set phrase.
# - Kames's references to his own books by title ("See Essays on Morality and Natural Religion", "Elements of Criticism, vol."),
#   runs under eight words with his other books, and set phrases ("a future state of rewards and punishments", "the three angles of a
#   triangle are equal to two right angles", "a regular chain of causes and effects", "power of life and death over", "putting an
#   enemy to death in cold blood", "the Cape of Good Hope", French "pour ainsi dire").
import sys, os, re, json, difflib, unicodedata, collections, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'kames-sketches-1788'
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
    if u['div'].startswith('Tit') or u['div'] == 'Cn': continue
    for _, t in PARTS(u):
        for g in grams(t): B[g].add(u['id'])
def edition(e):
    for u in json.load(open(os.path.join(ROOT, 'editions', e, 'text.json')))['units']:
        yield u['id'], u['text'] + ' || ' + ' || '.join(n['text'] for n in u.get('notes', [])), u
# Tacitus (Germania, Annals I) and Caesar (Gallic War VI): The Latin Library pages saved by the Law-Tracts screen
# (work/kames_tracts/latin/), copied to work/kames_sketches/latin/; one segment a chapter. The same texts as the collection's records
# tacitus-latin and caesar-latin.
LATIN = {'tacitus_tac.ger.shtml': ('TAC', 'Tacitus', 'Germania', 'https://www.thelatinlibrary.com/tacitus/tac.ger.shtml', ''),
         'tacitus_tac.ann1.shtml': ('TAC', 'Tacitus', 'Annales I', 'https://www.thelatinlibrary.com/tacitus/tac.ann1.shtml', ''),
         'caesar_gall6.shtml': ('CAES', 'Caesar', 'De bello Gallico', 'https://www.thelatinlibrary.com/caesar/gall6.shtml', '6.')}
def latlib():
    k = 900000
    for f, (src, auth, work, url, pre) in LATIN.items():
        x = open(os.path.join(WORK, 'kames_sketches', 'latin', f), encoding='utf-8', errors='replace').read()
        x = H.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?is)<head.*?</head>', '', x)))
        for m in re.finditer(r'\[\s*(\d+)\s*\](.*?)(?=\[\s*\d+\s*\]|$)', x, re.S):
            k += 1
            t = re.sub(r'\s+', ' ', re.sub(r'(?<=\s)\d+(?=\s)', ' ', m.group(2))).strip()
            yield k, t, {'src': src, 'work': work, 'locus': pre + m.group(1), 'url': url, 'id': k, 'auth': auth}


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
        for uid, n in sorted(collections.Counter(u for g in sh for u in B[g]).items(), key=lambda x: (-x[1], x[0]))[:3]:   # ties in id order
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
            print('##', len(seen), tid, pid, (rec.get('work', '') + ' ' + rec.get('locus', '')) if tid in ('latin', 'justinian', 'latlib') else '', '|', uid, part, n, 'words')
            print('   T:', a[max(0, a0 - 60):a0], '[[', a[a0:a1][:500], ']]')
            print('   S:', t[b0:b1][:300])


# ---------- the rows kept (verdict in the header) ----------
# Latin: every run of four words or more of the candidate. Kames's own books: the runs of eight words or more, less those in DROPRUN.
KEEP = {('latin', 2347, 'I4.2.72'), ('latin', 4227, 'I6.6'), ('latin', 8538, 'III2.A.6'), ('latin', 8619, 'II7.1'),
        ('latin', 10339, 'I5.51'), ('latin', 12027, 'III2.P2.12'),
        ('justinian', 1529, 'III2.3.4'), ('justinian', 1549, 'III2.3.4'), ('justinian', 2560, 'I3.2'),
        ('justinian', 12151, 'III2.P2.13'), ('justinian', 12388, 'III2.P2.13'),
        ('latlib', 900007, 'I5.106'), ('latlib', 900008, 'I5.106'), ('latlib', 900010, 'III3.2.27'), ('latlib', 900015, 'I5.17'),
        ('latlib', 900018, 'I6.31'), ('latlib', 900024, 'I5.57'), ('latlib', 900035, 'PD.27'),
        ('latlib', 900146, 'I6.31'), ('latlib', 900150, 'II1.17'), ('latlib', 900150, 'II1.22'),
        # Essays (1751; the edition of 1779)
        ('kames-essays-1779', 'I2.3.11', 'III2.5.5'), ('kames-essays-1779', 'I2.3.13', 'III2.7.8'),
        ('kames-essays-1779', 'I2.4.2', 'III2.5.11'), ('kames-essays-1779', 'I2.4.4', 'III2.5.12'),
        ('kames-essays-1779', 'I2.5.9', 'III2.7.7'), ('kames-essays-1779', 'I2.6.14', 'III2.7.9'),
        ('kames-essays-1779', 'I2.7.6', 'III2.3.10'), ('kames-essays-1779', 'I2.8.5', 'III2.P2.4'),
        ('kames-essays-1779', 'I2.9.38', 'III2.7.5'), ('kames-essays-1779', 'I3.21', 'III2.8.4'),
        ('kames-essays-1779', 'I3.26', 'III2.8.23'), ('kames-essays-1779', 'I3.29', 'III2.8.16'),
        ('kames-essays-1779', 'I3.31', 'III2.8.20'), ('kames-essays-1779', 'I3.36', 'III2.A.2'),
        ('kames-essays-1779', 'I3.39', 'III2.A.1'), ('kames-essays-1779', 'I3.40', 'III2.A.3'),
        ('kames-essays-1779', 'I3.40', 'III2.A.4'), ('kames-essays-1779', 'I4.11', 'III2.2.17'),
        ('kames-essays-1779', 'II4.7', 'III2.1.5'),
        # Elements of Criticism (1762; the edition of 1785)
        ('kames-criticism-1785', 'C2.p1s5.5', 'III2.P2.14'), ('kames-criticism-1785', 'C2.p1s7.15', 'III1.2.13'),
        ('kames-criticism-1785', 'C2.p2.16', 'I4.2.7'), ('kames-criticism-1785', 'C2.p7.8', 'III2.5.4'),
        ('kames-criticism-1785', 'C3.14', 'I4.2.61'), ('kames-criticism-1785', 'C10.20', 'III2.7.11'),
        ('kames-criticism-1785', 'C10.20', 'III2.3.15'), ('kames-criticism-1785', 'C10.21', 'III2.5.7'),
        ('kames-criticism-1785', 'C11.8', 'I7.14'), ('kames-criticism-1785', 'C25.7', 'III2.2.17'),
        ('kames-criticism-1785', 'C25.8', 'III2.2.18'), ('kames-criticism-1785', 'C25.17', 'III2.2.12'),
        ('kames-criticism-1785', 'C25.20', 'I7.26'),
        # Historical Law-Tracts (1758; the edition of 1792)
        ('kames-law-tracts-1792', 'T1.12', 'III2.P2.12'), ('kames-law-tracts-1792', 'T1.15', 'III2.P2.13'),
        ('kames-law-tracts-1792', 'T1.17', 'III2.P2.12'), ('kames-law-tracts-1792', 'T1.55', 'II2.5'),
        ('kames-law-tracts-1792', 'T3.8', 'I7.2'), ('kames-law-tracts-1792', 'T3.57', 'S1.6'),
        ('kames-law-tracts-1792', 'T3.57', 'S1.2'), ('kames-law-tracts-1792', 'T4.14', 'I5.18')}
DROPRUN = ('the irregular influence of passion',)   # I3.26 ~ III2.8.23: Kames names the Elements' doctrine by its title
if '--write' in sys.argv:
    import html as HT
    def tcpwords(files):
        tx = ''
        for f in files:
            y = open(os.path.join(WORK, 'kames_sketches', f), encoding='utf-8').read(); y = re.sub(r'<g ref="char:EOLhyphen"/>\s*', '', y[y.find('<text'):])
            tx += ' ' + HT.unescape(re.sub(r'<[^>]+>', ' ', y))
        ws = [norm(w) for w in re.findall(r'[^\W\d_]+', tx)]
        return {tuple(ws[i:i + 4]) for i in range(len(ws) - 3)}
    FIRST = {'E51': tcpwords(['tcp_kames/K059833.000.xml']), 'C62': tcpwords(['tcp_kames/K035616.00%d.xml' % k for k in (1, 2, 3)]),
             'L58': tcpwords(['tcp_kames/K057665.00%d.xml' % k for k in (1, 2)]), 'S74': tcpwords(['tcp/K059867.00%d.xml' % k for k in (1, 2, 3, 4)])}
    def share(p, k):
        A = [x[0] for x in toks(p)]
        return round(100 * sum(1 for i in range(len(A) - 3) if tuple(A[i:i + 4]) in FIRST[k]) / max(1, len(A) - 3))
    OWN = {'kames-essays-1779': ('E', 'Kames, Essays on the Principles of Morality and Natural Religion (1751; the edition of 1779)', 'Essays', 'E51', 1751),
           'kames-criticism-1785': ('K', 'Kames, Elements of Criticism (1762; the edition of 1785)', 'Elements of Criticism', 'C62', 1762),
           'kames-law-tracts-1792': ('L', 'Kames, Historical Law-Tracts (1758; the edition of 1792)', 'Historical Law-Tracts', 'L58', 1758)}
    OUTF = {'CIC': ('cicero-latin', 'C', 'Cicero'), 'DIG': ('digest-latin', 'R', 'Justinian'), 'COD': ('codex-latin', 'R', 'Justinian'),
            'TAC': ('tacitus-latin', 'A', 'Tacitus'), 'CAES': ('caesar-latin', 'A', 'Caesar')}
    NAMED = {'III2.A.6': 'Kames names the ignava ratio of Chrysippus, which Cicero reports in these words.',
             'II7.1': 'Kames gives the words in quotation marks without naming Cicero.',
             'I5.17': 'Kames gives the words in a note without naming Tacitus.'}
    rows = collections.defaultdict(list); seen = set()
    for tid, pid, uid, t, rec in cands:
        if (tid, pid, uid) not in KEEP: continue
        for part, a0, a1, b0, b1, n in runs(uid, t):
            a = dict(PARTS(U[uid]))[part]
            if n < 4 or (tid, uid, part, a0) in seen: continue
            if tid in OWN and (n < 8 or a[a0:a1].startswith(DROPRUN)): continue
            seen.add((tid, uid, part, a0))
            links = []
            if tid in OWN:
                out = tid; fam, work, short, sig, year = OWN[tid]; locus = pid
                ratio = difflib.SequenceMatcher(None, [x[0] for x in toks(a[a0:a1])], [x[0] for x in toks(t[b0:b1])], autojunk=False).ratio()
                label = 'quotation' if ratio >= 0.9 else 'close paraphrase'; conf = 0.95 if n >= 15 else 0.85
                reason = ("%d words of Kames's %s %s in runs of four or more: Kames repeats his own words. Share of the passage's word "
                          "4-grams in the first editions (ECCO-TCP): %s %d, %d%%; Sketches 1774, %d%%." % (n, short, pid, short, year, share(a[a0:a1], sig), share(a[a0:a1], 'S74')))
                why = 'Read with both passages: the same argument in the same words, in two of Kames\'s books.'
            else:
                out, fam, auth = OUTF[rec['src']]
                work, locus = '%s, %s' % (auth, rec['work']), rec['locus']
                label = 'quotation'; conf = 0.95 if n >= 8 else 0.85
                if uid in NAMED: w2 = NAMED[uid]; conf = min(conf, 0.85)
                elif fam == 'R': w2 = 'Kames cites the law in his note or the sentence before.'
                else: w2 = 'Kames names %s.' % auth
                reason = '%d words of %s, %s %s in runs of four or more. %s' % (n, auth, rec['work'], rec['locus'], w2)
                why = 'Read with both passages: Kames quotes the text and names its author or cites the place.'
                if rec.get('url'): links = [['Perseus' if 'perseus' in rec['url'] else 'The Latin Library', rec['url']]]
            r = {'id': 0, 'unit': uid, 'at': [[part, a0, a1]], 'family': fam, 'work': work, 'locus': locus, 'page': '',
                 'inNote': part.startswith('n'), 'label': label, 'confidence': conf, 'status': 'match', 'step': 'S',
                 'passage': a[a0:a1], 'source': t[b0:b1], 'reason': reason, 'links': links,
                 'review': {'step': 'K', 'verdict': 'keep', 'confidence': conf, 'reason': why, 'date': '2026-12-22'}}
            if tid in OWN: r['toUnit'] = pid
            rows[out].append(r)
    STEPS = {'S': 'Shared wording, English and Latin: content-word 4-grams, then word alignment; runs of four words or more (tools/transcription/ksk_reuse.py)',
             'K': 'Read by Claude Opus, every candidate: keep or drop'}
    LAYER = {'cicero-latin': 'Perseus Digital Library (TEI, CC BY-SA 4.0) (tools/transcription/latin_sources.py).',
             'digest-latin': 'The Latin Library (thelatinlibrary.com/justinian.html): the Digest, cut by lex by tools/transcription/justinian_sources.py; not kept in the repository.',
             'codex-latin': 'The Latin Library (thelatinlibrary.com/justinian.html): the Codex, cut by lex by tools/transcription/justinian_sources.py; not kept in the repository.',
             'tacitus-latin': 'The Latin Library (thelatinlibrary.com/tacitus.html): the Germania, cut by chapter by tools/transcription/ksk_reuse.py; saved in work/kames_sketches/latin/, not kept in the repository.',
             'caesar-latin': 'The Latin Library (thelatinlibrary.com/caesar.html): De bello Gallico VI, cut by chapter by tools/transcription/ksk_reuse.py; saved in work/kames_sketches/latin/, not kept in the repository.'}
    for e in OWN: LAYER[e] = "The collection's edition %s (editions/%s/text.json)." % (e, e)
    DESC = {'cicero-latin': "Kames's quotations of Cicero: De inventione, Pro Archia, De officiis, De fato, the letters to Atticus and to Brutus.",
            'digest-latin': "Kames's quotations of Justinian's Digest, each cited in his note.",
            'codex-latin': "Kames's quotations of Justinian's Code, from the edict of Arcadius and Honorius and the law on the sons of traitors.",
            'tacitus-latin': "Kames's quotations of Tacitus's Germania.",
            'caesar-latin': "Kames's quotations of Caesar's Gallic War (book VI).",
            'kames-essays-1779': "Passages of the Sketches that repeat Kames's Essays on the Principles of Morality and Natural Religion (1751; 3rd ed. 1779), mostly in Book III, Sketch II and its appendix. Each reason gives the share of the passage in the Essays of 1751 and in the Sketches of 1774.",
            'kames-criticism-1785': "Passages of the Sketches that repeat Kames's Elements of Criticism (1762; 6th ed. 1785). Each reason gives the share of the passage in the Elements of 1762 and in the Sketches of 1774.",
            'kames-law-tracts-1792': "Passages of the Sketches that repeat Kames's Historical Law-Tracts (1758; 4th ed. 1792). Each reason gives the share of the passage in the Law-Tracts of 1758 and in the Sketches of 1774."}
    SL = {'cicero-latin': 'source (Cicero)', 'digest-latin': 'source (Justinian)', 'codex-latin': 'source (Justinian)',
          'tacitus-latin': 'source (Tacitus)', 'caesar-latin': 'source (Caesar)', 'kames-essays-1779': 'Essays',
          'kames-criticism-1785': 'Elements of Criticism', 'kames-law-tracts-1792': 'Law-Tracts'}
    BASE = {'cicero-latin': 5000, 'digest-latin': 6000, 'codex-latin': 6500, 'tacitus-latin': 7000, 'caesar-latin': 7500,
            'kames-essays-1779': 8000, 'kames-criticism-1785': 8500, 'kames-law-tracts-1792': 9000}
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
        print(tid, len(R), 'rows')
        for r in R: print('   ', r['unit'], r['at'][0][0], r['locus'], r['label'], r['confidence'], '|', r['passage'][:60], '|', r['reason'][-70:])
