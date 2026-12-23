# keq_reuse.py: the shared-wording screen of Kames's Principles of Equity (1778, with the Preliminary Discourse of 1767) against every
# edition of the collection, the Latin segments of Cicero and Seneca (work/latlib/segments.json), Justinian's Digest, Code and
# Institutes (work/latlib/justinian.json) and the French corpora GRO24, PUF34, DEV56: content-word 4-grams, one shared 4-gram makes a
# candidate, runs of four words or more (model: km_reuse.py, klt_reuse.py). The title pages and the contents are left out of the
# screen. It prints every candidate with both passages; with --write it writes the rows kept (kept() below) to
# editions/kames-equity-1778/passes/<text id>.json.
# Usage: python3 -I tools/transcription/keq_reuse.py [--write]
# Verdict: in the header of the rows kept, below.
import sys, os, re, json, difflib, unicodedata, collections, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'kames-equity-1778'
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
    if u['div'] in ('Tit1', 'Tit2', 'Cn', 'Cn60', 'Cn67'): continue
    for _, t in PARTS(u):
        for g in grams(t): B[g].add(u['id'])
def edition(e):
    for u in json.load(open(os.path.join(ROOT, 'editions', e, 'text.json')))['units']:
        yield u['id'], u['text'] + ' || ' + ' || '.join(n['text'] for n in u.get('notes', [])), u


SEG = json.load(open(os.path.join(WORK, 'latlib', 'segments.json')))
JUS = json.load(open(os.path.join(WORK, 'latlib', 'justinian.json')))
SRC = {'latin': ((s['id'], s['text'], s) for s in SEG), 'justinian': ((s['id'], s['text'], s) for s in JUS)}
for sig in ('GRO24', 'PUF34', 'DEV56'):
    SRC[sig] = ((p['id'], p['text'], p) for p in json.load(open(os.path.join(WORK, 'corpus', sig + '.json')))['pages'])
for e in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
    if e != ED and os.path.exists(os.path.join(ROOT, 'editions', e, 'text.json')): SRC[e] = edition(e)
cands = []
for tid, it in SRC.items():
    for pid, t, rec in it:
        sh = [g for g in grams(t) if g in B]
        if len(sh) < 1: continue
        for uid, n in collections.Counter(u for g in sorted(sh) for u in sorted(B[g])).most_common(3):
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
    if tid in ('latin', 'justinian'): return '%s %s' % (rec.get('work', ''), rec.get('locus', ''))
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


# ---------- the rows kept ----------
# Verdict (2026-12-22, read by Claude Opus): 667 candidates. Kept 260 rows from 167 candidates: Digest 37, Code 1, Institutes 3,
# Sketches 188, Essays 14, Elements of Criticism 12, Law-Tracts 5. Three kinds:
# - Roman law: Kames's quotations of Justinian's Digest (34 leges), Code (C. 1.14.5) and Institutes (2.1.12, 2.20.11, 3.15.5), each
#   cited in his note. The segments of work/latlib/justinian.json number some leges and paragraphs otherwise than Kames's notes do
#   (his "l. 81. pr. De heredibus instituendis" is segment D. 28.5.82; his "§31. Instit. de legatis" is segment Inst. 2.20.11); each
#   reason gives his citation.
# - Kames's Sketches of the History of Man (1774; the edition of 1788): the Preliminary Discourse of 1767 is the first form of Book
#   III, Sketch II ("Principles and Progress of Morality"). Kames left the Discourse out of the third edition of the Principles of
#   Equity (1778) after he had put it into the Sketches. All runs of eight words or more of the candidates of the Discourse against
#   Sketch II. Also kept, the Sketches against the book itself: the rule against harming others (I1c1.1.1), errors in lucro
#   captando (I1c3.2a1.3), the moral sense and covenants (I1c4.0.4) and the duty of submission to government (I1c5.0.2).
# - Kames's other books: the Essays on the Principles of Morality and Natural Religion (1751; the edition of 1779), the Elements of
#   Criticism (1762; the edition of 1785), the Historical Law-Tracts (1758; the edition of 1792): runs of eight words or more of the
#   candidates read as one argument in the same words. The Discourse shares with the Essays its account of remorse, of the primary and
#   secondary virtues and of the final causes of benevolence and of the law of restraint; with the Elements its account of the common
#   nature of man (Elements ch. 25), of propriety (ch. 10) and of resentment (ch. 2). The Introduction shares with the Law-Tracts
#   (tract 2) the account of the narrow bounds of the first courts of law; the chapter on wadsets (I1c8.1a3.1) the remedy of chancery
#   for mortgages (tract 10). Each reason gives the share of the passage in the first edition of the other book (ECCO-TCP, copied to
#   work/kames_equity/tcp_kames/) and, for the Sketches, in the edition of 1774.
# Dropped: Latin maxims and phrases several authors quote ("prior tempore potior jure", "factum infectum fieri nequit", "res
# judicata pro veritate", "in turpi causa potior est conditio possidentis", "ne quid respublica detrimenti capiat"); the same Roman
# texts where Grotius, Suarez, Heineccius or the Sketches quote them too (Kames cites the Roman text); short runs inside a longer
# quotation of another lex; Kames's references to his own books by title; legal formulas ("at the market-cross of Edinburgh, pier
# and shore of Leith", "within threescore days of his notour bankruptcy", "the debts and deeds of the tenant in tail"); set phrases
# ("a court of common law", "confined within narrow bounds", "the case is very different with respect to"); the Genesis passage
# on Joseph's brothers in Sketches III.3.1 (the Discourse and the Essays quote it too; the row against the Essays is kept).
DROPJUS = {5259, 83, 8951, 1018, 2002, 2707, 2746, 7555, 9040, 9241, 9273, 5436, 9959}
OWNKEEP = {('kames-essays-1779', 'I2.3.11', 'PD.4.5'), ('kames-essays-1779', 'I2.3.13', 'PD.6.8'), ('kames-essays-1779', 'I2.3.13', 'PD.6.11'),
           ('kames-essays-1779', 'I2.4.2', 'PD.4.10'), ('kames-essays-1779', 'I2.4.4', 'PD.4.11'), ('kames-essays-1779', 'I2.4.5', 'PD.6.13'),
           ('kames-essays-1779', 'I2.5.6', 'PD.6.7'), ('kames-essays-1779', 'I2.5.9', 'PD.6.7'), ('kames-essays-1779', 'I2.6.14', 'PD.6.9'),
           ('kames-essays-1779', 'I2.7.6', 'PD.2.10'), ('kames-essays-1779', 'I2.7.6', 'PD.2.11'), ('kames-essays-1779', 'I4.11', 'PD.1.20'),
           ('kames-criticism-1785', 'C2.p1s1.15', 'PD.0.3'), ('kames-criticism-1785', 'C2.p7.8', 'PD.4.4'), ('kames-criticism-1785', 'C2.p7.9', 'PD.4.5'),
           ('kames-criticism-1785', 'C10.20', 'PD.6.11'), ('kames-criticism-1785', 'C10.20', 'PD.2.16'), ('kames-criticism-1785', 'C10.21', 'PD.4.6'),
           ('kames-criticism-1785', 'C25.7', 'PD.1.20'), ('kames-criticism-1785', 'C25.8', 'PD.1.21'), ('kames-criticism-1785', 'C25.9', 'PD.1.22'),
           ('kames-criticism-1785', 'C25.17', 'PD.1.16'), ('kames-criticism-1785', 'C18.s2.53', 'IIIc5.14'),
           ('kames-law-tracts-1792', 'T2.4', 'In.2'), ('kames-law-tracts-1792', 'T2.5', 'In.2'), ('kames-law-tracts-1792', 'T10.5', 'I1c8.1a3.1'),
           ('kames-sketches-1788', 'II2.1', 'I1c5.0.2'), ('kames-sketches-1788', 'III2.3.14', 'I1c4.0.4'), ('kames-sketches-1788', 'III2.4.2', 'I1c4.0.4'),
           ('kames-sketches-1788', 'III2.6.1', 'I1c1.1.1'), ('kames-sketches-1788', 'III2.7.15', 'I1c3.2a1.3')}


def kept(tid, pid, uid):
    if tid == 'justinian': return pid not in DROPJUS
    if tid == 'kames-sketches-1788' and uid.startswith('PD.') and str(pid).startswith('III2.'): return True
    return (tid, pid, uid) in OWNKEEP


if '--write' in sys.argv:
    def tcpwords(files):
        tx = ''
        for f in files:
            y = open(os.path.join(WORK, 'kames_equity', 'tcp_kames', f), encoding='utf-8').read(); y = re.sub(r'<g ref="char:EOLhyphen"/>\s*', '', y[y.find('<text'):])
            tx += ' ' + H.unescape(re.sub(r'<[^>]+>', ' ', y))
        ws = [norm(w) for w in re.findall(r'[^\W\d_]+', tx)]
        return {tuple(ws[i:i + 4]) for i in range(len(ws) - 3)}
    FIRST = {'E51': tcpwords(['K059833.000.xml']), 'C62': tcpwords(['K035616.00%d.xml' % k for k in (1, 2, 3)]),
             'L58': tcpwords(['K057665.00%d.xml' % k for k in (1, 2)]), 'S74': tcpwords(['K059867.00%d.xml' % k for k in (1, 2, 3, 4)])}
    def share(p, k):
        A = [x[0] for x in toks(p)]
        return round(100 * sum(1 for i in range(len(A) - 3) if tuple(A[i:i + 4]) in FIRST[k]) / max(1, len(A) - 3))
    OWN = {'kames-essays-1779': ('E', 'Kames, Essays on the Principles of Morality and Natural Religion (1751; the edition of 1779)', 'Essays', 'E51', 1751),
           'kames-criticism-1785': ('K', 'Kames, Elements of Criticism (1762; the edition of 1785)', 'Elements of Criticism', 'C62', 1762),
           'kames-law-tracts-1792': ('L', 'Kames, Historical Law-Tracts (1758; the edition of 1792)', 'Historical Law-Tracts', 'L58', 1758),
           'kames-sketches-1788': ('S', 'Kames, Sketches of the History of Man (1774; the edition of 1788)', 'Sketches', 'S74', 1774)}
    OUTF = {'DIG': 'digest-latin', 'COD': 'codex-latin', 'INST': 'institutes-latin'}
    rows = collections.defaultdict(list); seen = set(); ncand = collections.Counter()
    for tid, pid, uid, t, rec in cands:
        if not kept(tid, pid, uid): continue
        k0 = len(seen)
        for part, a0, a1, b0, b1, n in runs(uid, t):
            a = dict(PARTS(U[uid]))[part]
            if (tid, uid, part, a0) in seen: continue
            if tid in OWN and n < 8: continue
            if tid == 'justinian' and n < 8: continue
            seen.add((tid, uid, part, a0))
            if tid in OWN:
                out = tid; fam, work, short, sig, year = OWN[tid]; locus = pid
                ratio = difflib.SequenceMatcher(None, [x[0] for x in toks(a[a0:a1])], [x[0] for x in toks(t[b0:b1])], autojunk=False).ratio()
                label = 'verbatim' if ratio >= 0.9 else 'close paraphrase'; conf = 0.95 if n >= 15 else 0.85
                if tid == 'kames-sketches-1788':
                    reason = ("%d words of Kames's Sketches %s in runs of four or more: Kames repeats his own words. Share of the passage's word "
                              "4-grams in the Sketches of 1774 (ECCO-TCP, the Dublin printing of 1774-75): %d%%." % (n, pid, share(a[a0:a1], 'S74')))
                    if uid.startswith('PD.'): reason += ' The Preliminary Discourse of 1767 is the first form of Sketches Book III, Sketch II.'
                else:
                    reason = ("%d words of Kames's %s %s in runs of four or more: Kames repeats his own words. Share of the passage's word "
                              "4-grams in the first edition (ECCO-TCP): %s %d, %d%%." % (n, short, pid, short, year, share(a[a0:a1], sig)))
                why = "Read with both passages: the same argument in the same words, in two of Kames's books."
                links = []
            else:
                out = OUTF[rec['src']]; fam = 'R'
                work, locus = 'Justinian, %s' % rec['work'], rec['locus']
                label = 'quotation'; conf = 0.95 if n >= 8 else 0.85
                cite = [x['text'] for x in U[uid].get('notes', []) if re.search(r'\b(l\.|§|Inst|C\.)', x['text']) and len(x['text']) < 120]
                lex = int(rec['locus'].split('.')[-1]) if rec['locus'].split('.')[-1].isdigit() else -9
                near = [c for c in cite if re.search(r'\bl\. ult\b', c) or any(abs(int(m) - lex) <= 1 for m in re.findall(r'\bl\. (\d+)', c))]
                if rec['src'] == 'INST': near = [c for c in cite if 'Inst' in c]
                if rec['src'] == 'COD': near = [c for c in cite if 'C.' in c]
                cite = near or cite
                reason = '%d words of Justinian, %s %s in runs of four or more. Kames cites the law in his note%s' % (
                    n, rec['work'], rec['locus'], (': ' + ' / '.join('“%s”' % c for c in cite)) if cite else '.')
                why = 'Read with both passages: Kames quotes the text and cites the place.'
                links = [['The Latin Library', rec['url']]] if rec.get('url') else []
            r = {'id': 0, 'unit': uid, 'at': [[part, a0, a1]], 'family': fam, 'work': work, 'locus': locus, 'page': '',
                 'inNote': part.startswith('n'), 'label': label, 'confidence': conf, 'status': 'match', 'step': 'S',
                 'passage': a[a0:a1], 'source': t[b0:b1], 'reason': reason, 'links': links,
                 'review': {'step': 'K', 'verdict': 'keep', 'confidence': conf, 'reason': why, 'date': '2026-12-22'}}
            if tid in OWN: r['toUnit'] = pid
            rows[out].append(r)
        if len(seen) > k0: ncand[tid] += 1
    STEPS = {'S': 'Shared wording, English and Latin: content-word 4-grams, then word alignment; runs of four words or more (tools/transcription/keq_reuse.py)',
             'K': 'Read by Claude Opus, every candidate: keep or drop'}
    JL = 'The Latin Library (thelatinlibrary.com/justinian.html): the %s, cut by lex by tools/transcription/justinian_sources.py; not kept in the repository.'
    LAYER = {'digest-latin': JL % 'Digest', 'codex-latin': JL % 'Codex', 'institutes-latin': JL % 'Institutes'}
    for e in OWN: LAYER[e] = "The collection's edition %s (editions/%s/text.json)." % (e, e)
    DESC = {'digest-latin': "Kames's quotations of Justinian's Digest, each cited in his note.",
            'codex-latin': "Kames's quotation of Justinian's Code (C. 1.14.5, on acts done in fraud of a law), cited in his note.",
            'institutes-latin': "Kames's quotations of Justinian's Institutes, each cited in his note.",
            'kames-sketches-1788': "Passages of the Principles of Equity that Kames repeats in his Sketches of the History of Man (1774; 3rd ed. 1788). "
                                   "Most are in the Preliminary Discourse of 1767, the first form of Book III, Sketch II. Each reason gives the share of the passage in the Sketches of 1774.",
            'kames-essays-1779': "Passages of the Principles of Equity that repeat Kames's Essays on the Principles of Morality and Natural Religion (1751; 3rd ed. 1779), all in the Preliminary Discourse of 1767. Each reason gives the share of the passage in the Essays of 1751.",
            'kames-criticism-1785': "Passages of the Principles of Equity that repeat Kames's Elements of Criticism (1762; 6th ed. 1785), most in the Preliminary Discourse of 1767. Each reason gives the share of the passage in the Elements of 1762.",
            'kames-law-tracts-1792': "Passages of the Principles of Equity that repeat Kames's Historical Law-Tracts (1758; 4th ed. 1792). Each reason gives the share of the passage in the Law-Tracts of 1758."}
    SL = {'digest-latin': 'source (Justinian)', 'codex-latin': 'source (Justinian)', 'institutes-latin': 'source (Justinian)',
          'kames-essays-1779': 'Essays', 'kames-criticism-1785': 'Elements of Criticism', 'kames-law-tracts-1792': 'Law-Tracts', 'kames-sketches-1788': 'Sketches'}
    BASE = {'digest-latin': 6000, 'codex-latin': 6500, 'institutes-latin': 6700, 'kames-essays-1779': 8000, 'kames-criticism-1785': 8500,
            'kames-law-tracts-1792': 9000, 'kames-sketches-1788': 9500}
    ORDER = {u['id']: i for i, u in enumerate(T)}
    os.makedirs(os.path.join(ROOT, 'editions', ED, 'passes'), exist_ok=True)
    for tid, R in sorted(rows.items()):
        R.sort(key=lambda r: (ORDER[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
        for i, r in enumerate(R): r['id'] = BASE[tid] + i
        assert len(R) < 500
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': '2026-12-22', 'textLayer': LAYER[tid],
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, tid), 'steps': STEPS,
                       'description': DESC[tid] + ' status match: confidence >= 0.5.', 'sourceLabel': SL[tid]},
             'rows': R}
        with open(os.path.join(ROOT, 'editions', ED, 'passes', tid + '.json'), 'w', encoding='utf-8') as f: json.dump(P, f, ensure_ascii=False, indent=1); f.write('\n')
        print(tid, len(R), 'rows', collections.Counter(r['label'] for r in R))
    print('candidates kept', dict(ncand), sum(ncand.values()))
