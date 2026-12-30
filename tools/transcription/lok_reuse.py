# lok_reuse.py [--write]: the shared-wording screen of locke-two-treatises-1764 against every edition of the collection, the Latin
# segments of Cicero and Seneca (work/latlib/segments.json), Hooker's Laws, Books I and III (hooker-laws-1888, Keble's text;
# work/locke/hooker/segments.json, tools/transcription/lok_hooker.py) and Filmer's tracts of 1679 (filmer-tracts-1679, the source
# text the Filmer edition built: texts/filmer-tracts-1679/FT79.json, one record a printed page). The method of mvg_reuse.py: content-word 4-grams, one shared
# 4-gram makes a candidate, runs of four words or more. It prints every candidate with both passages; with --write it writes the
# rows kept (KEEP below) to editions/locke-two-treatises-1764/passes/<text id>.json.
# Verdict: see KEEP and the notes under it (read by Claude Opus, every candidate with both passages).
import collections, difflib, html, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lok_shared as S
ROOT = S.ROOT; ED = S.ED
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']
U = {u['id']: u for u in T}
STOP = set('the a an and or of to in on at by for with from as is are be been was were it its this that these those which who whom whose '
           'not no nor but if so than then there their they them he his him she her we our us you your i my me all any some such '
           'can could may might must shall should will would do does did have has had what when where how also very more most '
           'into upon unto only own same other others one ever every each thus hath doth et in est non ad ut cum quod qui quae '
           'sed ab de ex quam etiam enim aut vel atque nec si'.split())


def norm(w):
    w = unicodedata.normalize('NFD', w.replace('ſ', 's').replace('æ', 'ae').replace('Æ', 'Ae').replace('œ', 'oe').replace('Œ', 'Oe'))
    return ''.join(c for c in w if not unicodedata.combining(c)).lower().replace('j', 'i').replace('v', 'u')


def toks(t): return [(norm(m.group()), m.start(), m.end()) for m in re.finditer(r'[^\W\d_]+', t)]


def grams(t, n=4):
    w = [x[0] for x in toks(t) if x[0] not in STOP and len(x[0]) > 2]
    return {' '.join(w[i:i + n]) for i in range(len(w) - n + 1)}


PARTS = lambda u: [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]
B = collections.defaultdict(set); ORD0 = {u['id']: k for k, u in enumerate(T)}
for u in T:
    if u['div'] in ('Tit', 'HT', 'CnI', 'CnII', 'Adv'): continue
    for _, t in PARTS(u):
        for g in grams(t): B[g].add(u['id'])


def edition(e):
    for u in json.load(open(os.path.join(ROOT, 'editions', e, 'text.json')))['units']:
        yield u['id'], u['text'] + ' || ' + ' || '.join(n['text'] for n in u.get('notes', [])), u


HOOKER = json.load(open(os.path.join(S.W, 'hooker', 'segments.json')))
SEG = json.load(open(os.path.join(ROOT, 'work', 'latlib', 'segments.json')))
FT79 = json.load(open(os.path.join(ROOT, 'texts', 'filmer-tracts-1679', 'FT79.json')))['pages']
FT79N = {p['id']: k for k, p in enumerate(FT79)}


def ft79():
    """Filmer's tracts (London 1679; texts/filmer-tracts-1679, built by the Filmer edition): a page and the next (a passage may
    run over the page), with the marginal notes."""
    for k, p in enumerate(FT79):
        nx = FT79[k + 1] if k + 1 < len(FT79) else None
        t = p['body'] + ' ' + ' '.join(p.get('margin', [])) + (' ' + nx['body'] if nx else '')
        yield p['id'], t, p


SRC = {'latin': ((s['id'], s['text'], s) for s in SEG), 'hooker-laws-1888': ((s['id'], s['text'], s) for s in HOOKER),
       'filmer-tracts-1679': ft79()}
for e in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
    if e != ED and os.path.exists(os.path.join(ROOT, 'editions', e, 'text.json')): SRC[e] = edition(e)
cands = []
for tid, it in SRC.items():
    for pid, t, rec in it:
        sh = [g for g in grams(t) if g in B]
        if not sh: continue
        for uid in sorted({u for g in sh for u in B[g]}, key=lambda u: ORD0[u]):   # every unit that shares a 4-gram, in text order
            cands.append((tid, pid, uid, t, rec))


def runs(uid, t):
    """The runs of four words or more the unit shares with t: [(part, a0, a1, b0, b1, words)]."""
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


def span(part, A, Bt, g):
    return (part, A[g[0].a][1], A[g[-1].a + g[-1].size - 1][2], Bt[g[0].b][1], Bt[g[-1].b + g[-1].size - 1][2], sum(m.size for m in g))


def content(a): return len([w for w, *_ in toks(a) if w not in STOP and len(w) > 2])


def own(tid, rec, b0):
    """A run of a Filmer tracts record that starts on the next page belongs to the next page's record."""
    return tid != 'filmer-tracts-1679' or b0 < len(rec['body']) + 1 + len(' '.join(rec.get('margin', [])))


def tract(pid):
    """The tract of a page of the 1679 volume (texts/filmer-tracts-1679/README.md)."""
    seq, n = pid.split('.', 1); k = int(re.sub(r'\D', '', n) or 0); u = n.startswith('u')
    if seq == 'F': return 'The Free-holders Grand Inquest'
    if seq == 'O': return 'Observations upon Aristotles Politiques' if u or k <= 64 else 'Directions for Obedience to Government'
    if seq == 'H':
        if u: return 'Observations concerning the Original of Government, preface'
        return 'Observations concerning the Original of Government: ' + ('on Hobbes' if k <= 16 else 'on Milton' if k <= 32 else 'on Grotius')
    return 'The Anarchy of a Limited or Mixed Monarchy' if u and k <= 6 or not u and k <= 312 else 'An Advertisement to the Jury-men of England'


def listing():
    seen = set(); out = []
    for tid, pid, uid, t, rec in cands:
        for part, a0, a1, b0, b1, n in [r for r in runs(uid, t) if r[5] >= 4 and own(tid, rec, r[3])]:
            a = dict(PARTS(U[uid]))[part]
            k = (tid, pid, uid, part, a0)
            if k in seen: continue
            seen.add(k)
            out.append({'text': tid, 'pid': pid, 'unit': uid, 'part': part, 'words': n, 'content': content(a[a0:a1]),
                        'passage': a[a0:a1], 'before': a[max(0, a0 - 80):a0], 'source': t[b0:b1]})
    return out


if __name__ == '__main__' and '--write' not in sys.argv:
    L = listing()
    S.dump(L, os.path.join(S.W, 'reuse_candidates.json'))
    print(len(L), 'candidates', dict(collections.Counter(c['text'] for c in L)))


# ---------- the rows kept ----------
# Verdict (2026-12-29, read by Claude Opus; every candidate read with both passages).
# hooker-laws-1888: 20 candidates. Kept 17 rows: Locke's quotations of Hooker in the Second Treatise, each with Hooker's name and
#   book and section: II.5 (I.8.7), II.15 (I.10.1), II.60 (I.7.4), II.61 (I.6.5), and in the notes II.74 (I.10.4), II.90 (I.16.5),
#   II.91 (I.10.4), II.94 (I.10.5 and I.10.13), II.111 (I.10.5), II.134 (I.10.8, three runs), II.135 (I.10.1), II.136 (I.10.7 and
#   III.9.2). Dropped: "let the earth bring forth" (Genesis, I.25), and three runs of four common words ("the law of nature").
# filmer-patriarcha-1680: 109 candidates. Kept the rows of Locke's quotations of Patriarcha in the First Treatise, most with the
#   page of the 1680 edition ("p. 12"), and of the phrases of Filmer he takes up again in the sections after a quotation ("the
#   ancient and prime right of lineal succession to paternal government", I.159-169), where four words or more are content words
#   or the phrase is Filmer's own. Dropped: the contents of 1680 (Cn), which repeat the heading of chapter I; Genesis 1.28 and
#   27.29 as Locke discusses the verses (I.23, I.33, I.117); "had over the whole world", "the power of the father"; "absolute power of
#   life and death" and "power of life and death over" where Locke uses the words as his own (I.11, I.48, I.51, II.86); "like all
#   the nations" (1 Samuel 8, II.109); James I's speech of 1609, which Filmer and Locke both quote (II.200: "a king governing in a
#   settled kingdom ..."); runs of four words or fewer content words inside a kept passage ("by the law of", "but only in the",
#   "each son his part").
# filmer-tracts-1679 (the source text of the Filmer edition, texts/filmer-tracts-1679): 201 candidates, 93 once a run that starts
#   on the next page is left to that page's record. Kept the rows of Locke's quotations of the Observations (on Aristotle, with its
#   preface; on Hobbes, Milton and Grotius), the Anarchy and the Directions for Obedience, cited by the pages of 1684
#   ("Observations, 254."), and of Filmer's phrases Locke takes up again ("natural and private dominion of Adam"). Where the same
#   words stand twice in the tracts, the page Locke cites is kept (I.21: Observations on Grotius, 1684 p. 210, not the Directions).
#   The words of Patriarcha that Filmer repeats in the Observations go to Patriarcha where Locke cites its page (I.8: "A perfect
#   kingdom is that ...", p. 100). Dropped: Genesis 9 and the fifth commandment as Locke discusses them; "power of life and death over", "power of parents over
#   their children", "an absolute arbitrary power", "the state of nature and the state of war" and other set phrases; runs of
#   four words with one or two content words; I.11 ("that enjoyns obedience to queens, is delivered in the terms of"), Locke's
#   parody of Patriarcha, whose words the Anarchy shares by chance.
# Not kept: sidney-discourses-1698 (50 candidates) and tyrrell-patriarcha-1681 (146): Sidney and Tyrrell quote the same passages of
#   Filmer (Patriarcha, and the Observations on Grotius, Hobbes and Aristotle, which Locke cites as "O."); a shared third text.
#   Barclay's "Qui potestati resistit, Dei ordinationi resistit" (Romans 13.2, II.235; also in Bellarmine, Suarez and Grotius) and
#   "Salus populi suprema lex" (Cicero, De legibus 3.8, II.158; also in Carmichael, Grotius, Pufendorf, Thomasius and Vattel):
#   commonplaces. The later editions that quote Locke (Kames, Sketches II8.2.1 and II2.1; Mackintosh, Letter to Pitt App.1.1) and
#   set phrases of later works ("power of life and death over", "an absolute power over the lives of"): their own tables.
KEEP = ([('hooker-laws-1888', p, u, part) for p, u, part in [
            ('I.8.7', 'II.5', 't'), ('I.10.1', 'II.15', 't'), ('I.7.4', 'II.60', 't'), ('I.6.5', 'II.61', 't'),
            ('I.10.4', 'II.74', 'n0'), ('I.16.5', 'II.90', 'n0'), ('I.10.4', 'II.91', 'n0'), ('I.10.5', 'II.94', 'n0'),
            ('I.10.13', 'II.94', 'n1'), ('I.10.5', 'II.111', 'n0'), ('I.10.8', 'II.134', 'n0'), ('I.10.1', 'II.135', 'n0'),
            ('I.10.7', 'II.136', 'n0'), ('III.9.2', 'II.136', 'n0')]]
        + [('filmer-patriarcha-1680', p, u, 't') for p, u in [
            ('I.0', 'I.78'), ('I.1', 'I.4'), ('I.1', 'I.67'), ('I.3', 'I.68'), ('I.3', 'I.12'), ('I.3', 'I.20'), ('I.4', 'I.129'),
            ('I.4', 'I.108'), ('I.4', 'I.130'), ('I.5', 'I.144'), ('I.5', 'I.141'), ('I.5', 'I.77'), ('I.6', 'I.142'), ('I.6', 'I.148'),
            ('I.6', 'I.150'), ('I.7', 'I.154'), ('I.7', 'I.162'), ('I.7', 'I.163'), ('I.8', 'I.113'), ('I.8', 'I.78'), ('I.8', 'I.112'),
            ('I.9', 'I.104'), ('I.10', 'I.11'), ('I.10', 'I.134'), ('I.10', 'I.60'), ('II.1', 'I.12'), ('II.3', 'I.8'), ('III.1', 'I.8'),
            ('III.2', 'I.8'), ('III.5', 'I.8'), ('III.8', 'I.8'), ('III.11', 'I.8'), ('III.8', 'I.78'),
            ('I.3', 'I.8'), ('I.3', 'I.50'), ('I.3', 'I.70'), ('I.4', 'I.8'), ('I.4', 'I.50'), ('I.4', 'I.69'), ('I.4', 'I.120'),
            ('I.4', 'I.136'), ('I.4', 'I.137'), ('I.4', 'I.138'), ('I.4', 'I.147'), ('I.5', 'I.138'), ('I.5', 'I.139'), ('I.5', 'I.143'),
            ('I.5', 'I.145'), ('I.5', 'I.147'), ('I.5', 'I.165'), ('I.7', 'I.150'), ('I.7', 'I.151'), ('I.7', 'I.152'), ('I.7', 'I.156'),
            ('I.7', 'I.157'), ('I.7', 'I.158'), ('I.7', 'I.159'), ('I.7', 'I.160'), ('I.7', 'I.161'), ('I.7', 'I.166'), ('I.7', 'I.167'),
            ('I.7', 'I.168'), ('I.7', 'I.169'), ('I.8', 'I.8'), ('I.8', 'I.71'), ('I.8', 'I.111'), ('I.10', 'I.66'), ('I.10', 'I.6')]]
        + [('filmer-tracts-1679', p, u, part) for p, u, part in [
            ('O.70', 'I.6', 'n0'), ('A.259', 'I.7', 't'), ('A.299', 'I.8', 't'), ('O.u6', 'I.8', 't'),
            ('O.67', 'I.8', 't'), ('H.59', 'I.8', 't'), ('A.265', 'I.8', 't'), ('H.1', 'I.14', 't'), ('O.u5', 'I.15', 't'),
            ('A.274', 'I.16', 't'), ('O.u5', 'I.16', 't'), ('H.59', 'I.18', 't'), ('O.u5', 'I.19', 't'), ('H.46', 'I.21', 't'),
            ('O.u5', 'I.21', 't'), ('O.u5', 'I.23', 't'), ('O.u5', 'I.31', 't'), ('H.47', 'I.32', 't'), ('H.47', 'I.35', 't'),
            ('H.47', 'I.37', 't'), ('H.47', 'I.38', 't'), ('A.264', 'I.49', 't'), ('A.265', 'I.49', 't'), ('O.68', 'I.50', 't'),
            ('H.59', 'I.50', 't'), ('O.71', 'I.53', 't'), ('H.8', 'I.55', 't'), ('A.274', 'I.60', 't'), ('H.8', 'I.62', 't'),
            ('O.70', 'I.63', 't'), ('O.67', 'I.65', 't'), ('H.58', 'I.73', 't'), ('O.20', 'I.73', 't'), ('O.70', 'I.73', 't'),
            ('O.68', 'I.74', 't'), ('O.66', 'I.75', 't'), ('O.66', 'I.76', 't'), ('O.70', 'I.77', 't'), ('H.58', 'I.77', 't'),
            ('O.u5', 'I.78', 't'), ('A.273', 'I.78', 't'), ('O.70', 'I.78', 't'), ('H.26', 'I.78', 't'), ('A.273', 'I.104', 't'),
            ('A.264', 'I.111', 't'), ('O.66', 'I.112', 't'), ('O.70', 'I.116', 't'), ('A.274', 'I.120', 't'), ('A.273', 'I.121', 't'),
            ('H.47', 'I.139', 't'), ('A.274', 'I.140', 't'), ('O.u5', 'I.154', 't')]])
# runs of a kept candidate left out: (unit, part, words) of four words (I.8: "by the law of", "The superiority of princes", "are
# above the laws", "Adam was lord of"; I.60: "but only in the"; I.66: "power of the magistrate"; I.77: "division of the world",
# "each son his part"; I.161 and I.168: "God gave the Israelites") and the short echo of I.163
DROPRUN = {('I.8', 't', 4), ('I.60', 't', 4), ('I.77', 't', 4), ('I.163', 't', 6), ('I.161', 't', 4), ('I.168', 't', 4), ('I.66', 't', 4),
           ('I.73', 't', 4)}
META = {   # text id: (family, row id base, work, name in the reason, table description, source label)
    'filmer-tracts-1679': ('T', 3000, 'Filmer, political tracts (London 1679)', "Filmer's tracts",
                           "Locke's quotations of Filmer's other tracts (the Observations on Aristotle, on Hobbes, Milton and Grotius, the "
                           "Anarchy, the Directions for Obedience), read against the collected volume of 1679 (texts/filmer-tracts-1679). Locke "
                           "cites them as \"Observations\" or \"O.\" with the pages of the collection of 1684, which the locus gives.",
                           'source (Filmer)'),
    'filmer-patriarcha-1680': ('F', 1000, 'Filmer, Patriarcha (London 1680)', "Filmer's Patriarcha",
                               "Locke's quotations of Filmer's Patriarcha in the First Treatise, read against the edition of 1680, whose pages he "
                               "cites.", 'source (Filmer)'),
    'hooker-laws-1888': ('H', 2000, 'Hooker, Of the Laws of Ecclesiastical Polity (Keble, 1888)', "Hooker's Laws of Ecclesiastical Polity",
                         "Locke's quotations of Hooker's Laws of Ecclesiastical Polity, Books I and III, in the Second Treatise, read against "
                         "Keble's text (Oxford 1888). Locke's \"l. i. sect. 10\" is Keble's book I, chapter 10.", 'source (Hooker)')}
STEPS = {'S': 'Shared wording: content-word 4-grams, then word alignment; runs of four words or more (tools/transcription/lok_reuse.py)',
         'K': 'Read by Claude Opus, every candidate: keep or drop',
         'C': "Citation: Locke names the author and quotes his words; placed by hand (CITE in tools/transcription/lok_reuse.py)"}
DATE = '2026-12-30'


HOO88 = {x['id']: x['scan']['url'] for x in json.load(open(os.path.join(ROOT, 'texts', 'hooker-laws-1888', 'HOO88.json')))['sections']} \
    if os.path.exists(os.path.join(ROOT, 'texts', 'hooker-laws-1888', 'HOO88.json')) else {}


# Citation rows: Locke names an author and quotes his words, not through a shared run of four words. Grotius: Locke quotes
# "generatione jus acquiritur parentibus in liberos" (De iure belli ac pacis II.5.1) as Filmer gives it (Observations, 1684,
# p. 223; the tracts of 1679, H.59), in Filmer's word order; he names Grotius and Filmer's page, not Grotius's place.
# Pufendorf: Locke does not name him. Grotius's other places in the First Treatise (I.76: "Adam's children by donation,
# assignation, or some kind of cession", II.2.2) are Filmer's English and share no words with the Latin.
CITE = [('grotius-de-jure-belli-1646', 'I.18', 'generatione jus acquiritur parentibus in liberos', 'II.5.1',
         'Generatione parentibus jus acquiritur in liberos'),
        ('grotius-de-jure-belli-1646', 'I.50', 'generatione jus acquiritur parentibus in liberos', 'II.5.1',
         'Generatione parentibus jus acquiritur in liberos')]
META['grotius-de-jure-belli-1646'] = ('G', 4000, 'Grotius, De iure belli ac pacis (1646)', 'Grotius',
                                      "Locke's quotation of Grotius, De iure belli ac pacis, which he takes from Filmer's Observations on "
                                      "Grotius, read against the edition of 1646.", 'source (Grotius)')


def cite_rows():
    R = collections.defaultdict(list)
    for tid, uid, words, to, src in CITE:
        a = U[uid]['text']; a0 = a.index(words); a1 = a0 + len(words)
        r = {'id': 0, 'unit': uid, 'at': [['t', a0, a1]], 'family': META[tid][0], 'work': META[tid][2], 'locus': to, 'page': '',
             'inNote': False, 'label': 'citation', 'confidence': 0.8, 'status': 'match', 'step': 'C', 'passage': a[a0:a1], 'source': src,
             'reason': "Locke names Grotius and quotes his sentence as Filmer gives it (Observations, 223), in Filmer's word order.",
             'links': [], 'toUnit': to,
             'review': {'step': 'K', 'verdict': 'keep', 'confidence': 0.8, 'reason': 'Read with both passages.', 'date': DATE}}
        R[tid].append(r)
    return R


def write():
    want = set(KEEP); rows = collections.defaultdict(list); seen = set(); got = set()
    for tid, pid, uid, t, rec in cands:
        for part, a0, a1, b0, b1, n in runs(uid, t):
            if (tid, pid, uid, part) not in want or n < 4 or (uid, part, n) in DROPRUN or (uid, part, a0) in seen: continue
            if not own(tid, rec, b0): continue
            seen.add((uid, part, a0)); got.add((tid, pid, uid, part))
            a = dict(PARTS(U[uid]))[part]
            pre = a[:a0].strip()   # a stop word that opens the part ("At first, when ..."): the run starts with it
            if pre and a0 <= 4 and t[:b0].rstrip().lower().endswith(pre.lower()):
                b0 = len(t[:b0].rstrip()) - len(pre); a0 = a.index(pre)
            fam, base, work, name, desc, sl = META[tid]
            if tid == 'hooker-laws-1888':
                b, c, s = pid.split('.')
                locus = 'book %s, chap. %s, § %s (1888, p. %s)' % (b, c, s, rec['page'])
            elif tid == 'filmer-tracts-1679':
                pg = re.sub(r'^[A-Z]\.', '', pid)
                locus = '%s, %s (1684, %s)' % (tract(pid), 'p. ' + pg if not pg.startswith('u') else 'unnumbered page',
                                              'p. ' + ', '.join(rec['pages1684']) if rec.get('pages1684') else 'page not found')
            else:
                locus = pid
            r = {'id': 0, 'unit': uid, 'at': [[part, a0, a1]], 'family': fam, 'work': work, 'locus': locus, 'page': '',
                 'inNote': part.startswith('n'), 'label': 'quotation', 'confidence': 0.95 if n >= 8 else 0.85, 'status': 'match',
                 'step': 'S', 'passage': a[a0:a1], 'source': t[b0:b1],
                 'reason': '%d words of %s in runs of four or more, which Locke quotes.' % (n, name),
                 'links': [['archive.org, 1679', rec['url']]] if tid == 'filmer-tracts-1679' and rec.get('url') else
                          [['archive.org, 1888, p. %s' % rec['page'], HOO88[pid]]] if tid == 'hooker-laws-1888' and pid in HOO88 else [],
                 'review': {'step': 'K', 'verdict': 'keep', 'confidence': 0.95 if n >= 8 else 0.85,
                            'reason': 'Read with both passages: Locke quotes the text and names its author or cites it.', 'date': DATE}}
            if tid == 'filmer-patriarcha-1680': r['toUnit'] = pid
            rows[tid].append(r)
    miss = want - got
    assert not miss, miss
    for tid, R in cite_rows().items(): rows[tid] += R
    ORDER = {u['id']: i for i, u in enumerate(T)}
    pdir = os.path.join(ROOT, 'editions', ED, 'passes'); os.makedirs(pdir, exist_ok=True)
    for tid in META:
        f = os.path.join(pdir, tid + '.json')
        if os.path.exists(f): os.remove(f)
    for tid, R in sorted(rows.items()):
        R.sort(key=lambda r: (ORDER[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
        fam, base, work, name, desc, sl = META[tid]
        for i, r in enumerate(R): r['id'] = base + i
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': DATE,
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, tid), 'steps': STEPS,
                       'description': desc + ' status match: confidence >= 0.5.', 'sourceLabel': sl},
             'rows': R}
        S.dump(P, os.path.join(pdir, tid + '.json'))
        print(tid, len(R), 'rows')


# Mackintosh's Letter to Pitt (1792) quotes Locke II §§ 157-158 in its Appendix; its pass points to this edition (lok_mackintosh.py).
# The write step redoes that pass on the current text; tools/convert_mackintosh.py lp then writes its reuse table and catalogue entry.
def mackintosh():
    import lok_mackintosh
    lok_mackintosh.refresh()


if __name__ == '__main__' and '--write' in sys.argv:
    write()
    mackintosh()
