# mvg_reuse.py <key> [--write]: the shared-wording screen of a Mackintosh edition (key vg, lp, ds, sf; tools/transcription/mvg_data.py)
# against every edition of the collection, the Latin segments of Cicero and Seneca (work/latlib/segments.json), the French corpora
# GRO24, PUF34, DEV56, Justinian's Digest, Code and Institutes (work/latlib/justinian.json), Montesquieu's De l'esprit des loix
# (Geneve 1749, archive.org OCR by leaf, work/mackintosh/montesquieu_xml/), and five keyed texts of ECCO-TCP and EEBO-TCP (CC0) that Mackintosh answers or quotes, saved in
# work/mackintosh/tcp/: Burke, Reflections on the Revolution in France (London: Dodsley, 1790, K043880.000), and A Letter to a Member
# of the National Assembly (1791, K038710.000); Locke, Two Treatises of Government (London 1690, A48901); Paine, Rights of Man (2nd
# ed. 1791, K023278.000); Price, A Discourse on the Love of our Country (the Boston reprint of 1790, N17608; the rows kept are set on
# the first edition, London 1789, read on the page image: PRICE89 below). The method of km_reuse.py: content-word
# 4-grams, one shared 4-gram makes a candidate, runs of four words or more. The TCP texts are cut by printed page. It prints every
# candidate with both passages; with --write it writes the rows kept (KEEP below) to editions/<id>/passes/<text id>.json.
# Verdict (2026-12-23, read by Claude Opus; every candidate read with both passages).
# vg, Vindiciae Gallicae: 78 candidates. Kept 37 rows: 34 of Burke's Reflections (Mackintosh quotes Burke and cites the pages of the
#   first edition of 1790, which the TCP text has: "Burke, p. 50", "Id. p. 53", "P. 270-2"); 2 of Price's Discourse (S5.3, S5.16:
#   "to chuse our own Governors, to cashier them for misconduct", which Mackintosh gives as Price's); 1 of the Letter to Pitt (S5.21,
#   "chamber for registering Ministerial edicts", a phrase Mackintosh uses again in 1792). Dropped: the statute of 1 W. & M. ("the Lords Spiritual and Temporal, and Commons, do, in the name of all the
#   people") and the Act of Settlement, which Burke and Paine quote too; Price's words as Burke and Paine repeat them; Paine's quotations
#   of Burke; Horace, "utilitas justi prope mater" (S4.8; also in Grotius, Heineccius, Thomasius, Vattel, Burke's Letter); the
#   Declaration of Arbroath ("quam nemo bonus nisi simul cum vita amittit", S6.1 note; also in Vattel); Warburton's title "alliance
#   between Church and State"; set phrases ("the Constitution of England", "the peculiar circumstances of modern Europe", "a hundred
#   and fifty thousand men", "into a British Constitution", "be the offspring of convention").
# lp, Letter to Pitt: 10 candidates. Kept 6: Locke, Second Treatise sections 157-158 (App.1.1, five rows across the pages 378-381 of
#   the 1690 edition), which the Appendix prints as Locke's; the Vindiciae phrase (L.25). The Locke rows are found on the keyed text of
#   1690 (key locke-tcp-1690 below) and written on the collection's edition of 1764, locke-two-treatises-1764: the words of 1764, the
#   section as locus, the page of 1690 in the row's note (tools/transcription/lok_mackintosh.py). Dropped: Tacitus, Annals 6.8 ("Tibi summum
#   rerum judicium dii dedere", L.24), which Grotius quotes too and which the collection's Tacitus (Germania, Annals I) does not hold;
#   "the House of Commons".
# ds, Discourse: 61 candidates. Kept 16: Cicero, Pro Balbo 15, De inventione 1.3, De re publica 2.70 and 3.33, Tusculanae 4.5,
#   De officiis 1.36, De legibus 1.17 (twice) and 1.25, each cited by Mackintosh; the Digest 1.1.1.3 (Ulpian) and 1.1.9 (Gaius), cited
#   "D. 1. 1. 1. 3." and "D. 1. 1. 9."; Montesquieu, De l'esprit des loix I.3 (D.41, D.42) and V.14 (D.32 note), cited by book and
#   chapter (the rows give the page of the leaf in the Geneva 1749 OCR, which stands in for 1748); Burke, Reflections pp. 141 and
#   230 (D.36, D.49), quoted as Burke's. Dropped: the Institutes 1.2.pr and 1.2.1, which repeat
#   the Digest Mackintosh cites; "aut per senatum aut per populum" (In Catilinam 4.8), inside the De re publica quotation; the
#   quotations of Cicero, Ulpian and Gaius as Grotius, Suarez, Cumberland, Pufendorf, Carmichael, Culverwell, Heineccius, Turnbull,
#   Burlamaqui and Vattel give them (shared third texts); Horace, Satires 1.3.105 ("Neu quis fur esset", D.24; also in Grotius and
#   Heineccius; not in the collection's Latin); set phrases ("the various relations of human life", "cannot subsist without
#   society", "their interest as well as their duty", "pour ainsi dire aux yeux", "Toutes les nations ont").
# sf, On the State of France in 1815: no candidate.
import sys, os, re, json, difflib, unicodedata, collections, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
KEY = sys.argv[1]
ED = {'vg': 'mackintosh-vindiciae-1791', 'lp': 'mackintosh-letter-pitt-1792', 'ds': 'mackintosh-discourse-1799',
      'sf': 'mackintosh-state-of-france-1815'}[KEY]
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']
U = {u['id']: u for u in T}
STOP = set('the a an and or of to in on at by for with from as is are be been was were it its this that these those which who whom whose '
           'not no nor but if so than then there their they them he his him she her we our us you your i my me all any some such '
           'can could may might must shall should will would do does did have has had what when where how also very more most '
           'into upon unto only own same other others one ever every each thus hath doth et in est non ad ut cum quod qui quae '
           'sed ab de ex quam etiam enim aut vel atque nec si le la les des du un une et en que qui ne pas par pour sur dans'.split())
def norm(w):
    w = unicodedata.normalize('NFD', w.replace('ſ', 's').replace('æ', 'ae').replace('Æ', 'Ae').replace('œ', 'oe').replace('Œ', 'Oe')); return ''.join(c for c in w if not unicodedata.combining(c)).lower().replace('j', 'i').replace('v', 'u')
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
# the TCP texts: (text id, file, siglum, author, title, imprint, date)
TCP = [('burke-reflections-1790', 'K043880.000', 'BUR90', 'Edmund Burke', 'Reflections on the Revolution in France',
        'London: printed for J. Dodsley, 1790', '1790'),
       ('burke-letter-member-1791', 'K038710.000', 'BUR91', 'Edmund Burke', 'A Letter from Mr. Burke, to a Member of the National Assembly',
        'Paris and London: J. Dodsley, 1791', '1791'),
       ('locke-tcp-1690', 'A48901', 'LOC90', 'John Locke', 'Two Treatises of Government', 'London: printed for Awnsham Churchill, 1690', '1690'),
       ('paine-rights-of-man-1791', 'K023278.000', 'PAI91', 'Thomas Paine', "Rights of Man: being an Answer to Mr. Burke's Attack on the French Revolution",
        'London: J. S. Jordan, 1791. 2nd ed.', '1791'),
       ('price-love-of-country-1790', 'N17608', 'PRI90', 'Richard Price', 'A Discourse on the Love of our Country',
        'Boston: Edward E. Powars, 1790 (reprint of London 1789)', '1790')]


# London 1789, p. 34 (film leaf 35), read on the page image by Claude Opus (work/mackintosh/sfread/out.json, 2026-12-24); the line
# before it begins "Thirdly;"
READ_PRICE89 = 'The right to chuse our own governors; to cashier them for misconduct; and to frame a government for ourselves'


def tcp_pages(f):
    """The printed pages of a TCP text: (page id, text)."""
    x = open(os.path.join(WORK, 'mackintosh', 'tcp', f + '.xml'), encoding='utf-8').read()
    x = x[x.find('<text'):]
    x = re.sub(r'<note\b[^>]*>', ' [', x); x = x.replace('</note>', '] ')
    out = []; pg = None; buf = []
    for m in re.finditer(r'<pb\b([^>]*)/>|<[^>]+>|[^<]+', x):
        g = m.group()
        if g.startswith('<pb'):
            if buf: out.append((pg, re.sub(r'\s+', ' ', html.unescape(''.join(buf))).strip()))
            n = re.search(r'\bn="([^"]+)"', m.group(1)); pg = 'p. ' + n.group(1) if n else pg; buf = []
        elif g.startswith('<'): buf.append(' ' if re.match(r'</?(p|l|head|lg|div\d?|note|item|cell|row)\b', g[1:].lstrip('/')) else '')
        else: buf.append(g)
    if buf: out.append((pg, re.sub(r'\s+', ' ', html.unescape(''.join(buf))).strip()))
    return [(p, t) for p, t in out if p and t]


def montesquieu():
    # De l'esprit des loix (Geneve: Barrillot, 1749), archive.org OCR (bub_gb_qq8hNilO1RkC, djvu.xml), saved in
    # work/mackintosh/montesquieu_xml/: one stretch for each leaf, the leaf and the next (a passage may run over the page); the
    # printed page of a leaf from the running heads (the number in the first line, page = leaf - offset, the offset most heads give)
    x = open(os.path.join(WORK, 'mackintosh', 'montesquieu_xml', 'bub_gb_qq8hNilO1RkC_djvu.xml'), encoding='utf-8').read()
    leaves = []; heads = {}
    for k, o in enumerate(re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)):
        lines = [' '.join(html.unescape(w) for w in re.findall(r'<WORD[^>]*>([^<]*)</WORD>', l)) for l in re.findall(r'<LINE>(.*?)</LINE>', o, re.S)]
        if lines:
            m = re.search(r'(?:LOIX|ESPRIT)\W*?(\d{1,3})\s*$|^\s*(\d{1,3})\s+DE', lines[0])
            if m: heads[k] = k - int(m.group(1) or m.group(2))
        t = re.sub(r'-\s*\n\s*', '', '\n'.join(lines)); leaves.append(re.sub(r'\s+', ' ', t))
    for k in range(len(leaves)):
        near = collections.Counter(heads[j] for j in range(k - 12, k + 13) if j in heads)
        page = k - near.most_common(1)[0][0] if near else None
        yield k, leaves[k] + ' ' + (leaves[k + 1] if k + 1 < len(leaves) else ''), {'leaf': k, 'page': page}


SEG = json.load(open(os.path.join(WORK, 'latlib', 'segments.json')))
JUS = json.load(open(os.path.join(WORK, 'latlib', 'justinian.json')))
SRC = {'latin': ((s['id'], s['text'], s) for s in SEG), 'justinian': ((s['id'], s['text'], s) for s in JUS),
       'montesquieu-esprit-des-loix-1749': montesquieu()}
for sig in ('GRO24', 'PUF34', 'DEV56'):
    SRC[sig] = ((p['id'], p['text'], p) for p in json.load(open(os.path.join(WORK, 'corpus', sig + '.json')))['pages'])
for tid, f, *_ in TCP:
    SRC[tid] = ((p, t, {}) for p, t in tcp_pages(f))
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


def content(a):
    return len([w for w, *_ in toks(a) if w not in STOP and len(w) > 2])


if '--write' not in sys.argv:
    seen = set()
    for tid, pid, uid, t, rec in cands:
        rr = [r for r in runs(uid, t) if r[5] >= 4]
        for part, a0, a1, b0, b1, n in rr:
            a = dict(PARTS(U[uid]))[part]
            k = (tid, pid, uid, part, a0)
            if k in seen: continue
            seen.add(k)
            print('##', tid, pid, (rec.get('work', '') + ' ' + rec.get('locus', '')) if tid in ('latin', 'justinian') else '', '|', uid, part, n, 'words',
                  content(a[a0:a1]), 'content')
            print('   T:', a[max(0, a0 - 60):a0], '[[', a[a0:a1][:500], ']]')
            print('   S:', t[b0:b1][:300])


# ---------- the rows kept ----------
# (text id, page or segment id, unit, part): the candidates kept; DROPRUN: runs of a kept candidate left out (unit, words)
KEEP = {
    'vg': [('burke-reflections-1790', 'p. %d' % pg, u, part) for pg, u, part in [
        (10, 'S5.28', 't'), (11, 'S5.28', 't'), (13, 'S5.18', 't'), (17, 'S5.3', 't'), (25, 'S5.4', 't'), (27, 'S1.34', 'n1'),
        (37, 'S5.18', 't'), (38, 'S5.5', 't'), (42, 'S5.18', 't'), (50, 'S4.31', 'n0'), (51, 'S4.39', 't'), (53, 'S4.31', 'n0'),
        (58, 'S3.14', 'n0'), (80, 'S5.27', 't'), (87, 'S4.3', 'n1'), (87, 'S4.6', 't'), (88, 'S4.2', 't'), (89, 'S4.2', 't'),
        (97, 'S5.16', 't'), (112, 'S3.22', 't'), (113, 'S3.22', 't'), (116, 'S1.39', 't'), (118, 'S3.26', 't'), (184, 'S4.31', 'n0'),
        (195, 'S4.31', 'n0'), (232, 'S2.17', 't'), (233, 'S2.17', 't'), (242, 'S1.34', 't'), (242, 'S1.34', 'n0'), (271, 'S4.26', 'n0'),
        (271, 'S4.29', 'n0'), (307, 'S3.11', 't'), (352, 'S5.29', 't')]]
          + [('price-love-of-country-1790', 'p. 30', 'S5.16', 't'), ('price-love-of-country-1790', 'p. 30', 'S5.3', 't'),
             ('mackintosh-letter-pitt-1792', 'L.25', 'S5.21', 't')],
    'lp': [('locke-tcp-1690', 'p. %d' % pg, 'App.1.1', 't') for pg in (378, 379, 380, 381)]
          + [('mackintosh-vindiciae-1791', 'S5.21', 'L.25', 't')],
    'ds': [('latin', 3067, 'D.44', 't'), ('latin', 4228, 'D.5', 'n0'), ('latin', 6358, 'D.49', 't'), ('latin', 6384, 'D.4', 'n2'),
           ('latin', 7449, 'Lec.1', 't'), ('latin', 8599, 'D.4', 'n0'), ('latin', 16550, 'D.39', 't'), ('latin', 16550, 'D.21', 'n0'),
           ('latin', 16567, 'D.21', 'n1'), ('justinian', 0, 'D.4', 'n0'), ('justinian', 8, 'D.4', 'n0'),
           ('montesquieu-esprit-des-loix-1749', 40, 'D.41', 't'), ('montesquieu-esprit-des-loix-1749', 40, 'D.42', 't'),
           ('montesquieu-esprit-des-loix-1749', 90, 'D.32', 'n2'),
           ('burke-reflections-1790', 'p. 141', 'D.36', 't'), ('burke-reflections-1790', 'p. 230', 'D.49', 't')],
    'sf': []}[KEY]
DROPRUN = {('S4.6', 5), ('S5.21', 4), ('L.25', 4), ('D.41', 4)}
# a kept run that stops short of the quotation's end: (unit, part, first words) -> (last words of the passage, of the source)
EXTEND = {('D.4', 'n0', 'Belli quidem'): ('feciali jure perscripta est', 'iure perscripta est')}
# a kept run that starts after the quotation's first words (the OCR reads "eft", "fur", and the first words match an earlier line):
# (unit, part, first words) -> (first words of the passage, of the source)
START = {('D.41', 't', 'ce principe; que'): ('Le droit des gens est', 'Le Droit des Gens eft naturellement')}
# loci given by hand: The Latin Library numbers the paragraphs of De legibus otherwise; the Digest segment is the whole lex;
# Montesquieu's book and chapter (the page is the leaf's, montesquieu() above)
LOCUS = {('latin', 16550): ('De legibus', '1.17'), ('latin', 16567): ('De legibus', '1.25'),
         ('justinian', 0): ('Digest', 'D. 1.1.1.3'), ('justinian', 8): ('Digest', 'D. 1.1.9'),
         ('montesquieu-esprit-des-loix-1749', 40): ('', 'Liv. I ch. 3'), ('montesquieu-esprit-des-loix-1749', 90): ('', 'Liv. V ch. 14')}
OUTID = {'latin': 'cicero-latin', 'justinian': 'digest-latin', 'price-love-of-country-1790': 'price-love-of-country-1789',
         'locke-tcp-1690': 'locke-two-treatises-1764'}
# Price: the screen runs on the keyed text of the Boston reprint (1790); the rows kept are set on the first edition (London:
# George Stafford for T. Cadell, 1789), the ECCO film on archive.org: its page and leaf, and its words as read on the page image
# (Claude Opus, 2026-12-24; work/mackintosh/sfread/out.json, part B). The row's source is the stretch of the reading that holds
# the words of the Boston run.
PRICE89 = 'bim_eighteenth-century_a-discourse-on-the-love-_price-richard-dd_1789'
SETON = {('price-love-of-country-1790', 'p. 30'): {'locus': 'p. 34', 'leaf': 35,
         'reading': READ_PRICE89}}
META = {   # text id: (family, row id base, work, name in the reason, link, text layer, table description, source label)
    'burke-reflections-1790': ('B', 1000, 'Burke, Reflections on the Revolution in France (London 1790)', "Burke's Reflections",
                               'https://github.com/textcreationpartnership/K043880.000',
                               'ECCO-TCP K043880.000: the keyed text of the British Library copy of London: Dodsley, 1790 (CC0), cut by printed page by '
                               'tools/transcription/mvg_reuse.py; saved in work/mackintosh/tcp/, not kept in the repository.',
                               "Mackintosh's quotations of Burke's Reflections on the Revolution in France, read against the first edition (1790), whose pages he cites.",
                               'source (Burke)'),
    'price-love-of-country-1789': ('P', 2000, 'Price, A Discourse on the Love of our Country (London 1789)', "Price's Discourse",
                                   'https://archive.org/details/' + PRICE89,
                                   'The first edition (London: George Stafford for T. Cadell, 1789), the ECCO film on archive.org (' + PRICE89 + '): '
                                   'the passages of the rows read on the page image. The screen ran on the keyed text of the Boston reprint '
                                   '(Evans-TCP N17608, CC0), cut by printed page by tools/transcription/mvg_reuse.py; saved in work/mackintosh/tcp/, '
                                   'not kept in the repository.',
                                   "Mackintosh's quotations of Price's Discourse on the Love of our Country (1789), set on the first edition.", 'source (Price)'),
    # Locke: the rows are made on the keyed text of 1690, then repointed to 1764 (lok_mackintosh.repoint), which sets work, locus,
    # source, reason, links and note; the table header is lok_mackintosh.TABLE
    'locke-two-treatises-1764': ('L', 3000, 'Locke, Two Treatises of Government (London 1690)', "Locke's Second Treatise",
                                 'https://github.com/textcreationpartnership/A48901',
                                 'EEBO-TCP A48901: the keyed text of London: Awnsham Churchill, 1690 (CC0), cut by printed page by '
                                 'tools/transcription/mvg_reuse.py; saved in work/mackintosh/tcp/, not kept in the repository.',
                                 "The Appendix's extract from Locke's Second Treatise (sections 157-158), read against the first edition (1690).",
                                 'source (Locke)'),
    'cicero-latin': ('C', 5000, 'Cicero', 'Cicero', None,
                     'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0); De legibus from The Latin Library. Fetched and cut '
                     'into sections by tools/transcription/latin_sources.py; not kept in the repository.',
                     "Mackintosh's quotations of Cicero, each cited in his text or note, read against the Latin text.", 'source (Cicero)'),
    'digest-latin': ('R', 6000, 'Justinian, Digest', 'the Digest', None,
                     'The Latin Library (thelatinlibrary.com/justinian.html): the Digest, cut by lex by tools/transcription/justinian_sources.py; '
                     'not kept in the repository.',
                     "Mackintosh's quotations of Ulpian and Gaius in the Digest, each cited in his note.", 'source (Justinian)'),
    'montesquieu-esprit-des-loix-1749': ('M', 7000, "Montesquieu, De l'esprit des loix (1748; Geneve 1749 text)", "De l'esprit des loix",
                                         'https://archive.org/details/bub_gb_qq8hNilO1RkC',
                                         'archive.org OCR (bub_gb_qq8hNilO1RkC, djvu.xml). Stands in for 1748. Cut by leaf, with the printed page '
                                         'from the running heads, by tools/transcription/mvg_reuse.py; saved in work/mackintosh/montesquieu_xml/, not kept in the repository.',
                                         "Mackintosh's quotations of Montesquieu's De l'esprit des loix, each cited by book and chapter; the page and the leaf are those of the Geneva text of 1749.",
                                         'source (Montesquieu)'),
    'mackintosh-letter-pitt-1792': ('K', 8000, 'Mackintosh, A Letter to the Right Honourable William Pitt (1792)', 'the Letter to Pitt', None,
                                    "The collection's edition mackintosh-letter-pitt-1792 (editions/mackintosh-letter-pitt-1792/text.json).",
                                    'A phrase of the Vindiciae that Mackintosh uses again in his Letter to Pitt (1792).', 'Letter to Pitt'),
    'mackintosh-vindiciae-1791': ('K', 8000, 'Mackintosh, Vindiciae Gallicae (3rd ed., 1791)', 'the Vindiciae Gallicae', None,
                                  "The collection's edition mackintosh-vindiciae-1791 (editions/mackintosh-vindiciae-1791/text.json).",
                                  'A phrase of the Vindiciae Gallicae (1791) that Mackintosh uses again in the Letter.', 'Vindiciae Gallicae')}
if '--write' in sys.argv:
    want = {(tid, pid, uid, part) for tid, pid, uid, part in KEEP}
    rows = collections.defaultdict(list); seen = set(); got = set()
    for tid, pid, uid, t, rec in cands:
        for part, a0, a1, b0, b1, n in runs(uid, t):
            if (tid, pid, uid, part) not in want or n < 4 or (uid, n) in DROPRUN or (uid, part, a0) in seen: continue
            seen.add((uid, part, a0)); got.add((tid, pid, uid, part))
            a = dict(PARTS(U[uid]))[part]
            for (eu, ep, ew), (ea, eb) in EXTEND.items():
                if (eu, ep) == (uid, part) and a[a0:].startswith(ew):
                    a1 = a.index(ea, a0) + len(ea); b1 = t.index(eb, b0) + len(eb)
                    n = len(toks(a[a0:a1]))
            for (su, sp, sw), (sa, sb) in START.items():
                if (su, sp) == (uid, part) and a[a0:].startswith(sw):
                    a0 = a.rindex(sa, 0, a0); b0 = t.rindex(sb, 0, b0); n = len(toks(a[a0:a1]))
            out = OUTID.get(tid, tid)
            fam, base, work, name, link, *_ = META[out]
            if tid == 'latin':
                w, locus = LOCUS.get((tid, pid), (rec['work'], rec['locus']))
                work = 'Cicero, %s' % w; name = 'Cicero, %s %s' % (w, locus); links = [['Perseus' if 'perseus' in rec['url'] else 'The Latin Library', rec['url']]]
            elif tid == 'justinian':
                work, locus = 'Justinian, Digest', LOCUS[(tid, pid)][1]; name = 'the Digest, %s' % locus; links = [['The Latin Library', rec['url']]] if rec.get('url') else []
            elif tid.startswith('mackintosh-'):
                locus = pid; links = []
            elif tid.startswith('montesquieu'):
                locus = '%s, p. %d' % (LOCUS[(tid, pid)][1], rec['page']); name = "De l'esprit des loix, %s" % locus
                links = [['archive.org, p. %d' % rec['page'], '%s/page/n%d/mode/1up' % (link, rec['leaf'])]]
            elif (tid, pid) in SETON:
                so = SETON[(tid, pid)]; locus = so['locus']; name = '%s, %s' % (name, locus)
                links = [['archive.org', '%s/page/n%d/mode/1up' % (link, so['leaf'])]]
                rw = [(norm(m.group()), m.start(), m.end()) for m in re.finditer(r'[^\W\d_]+', so['reading'])]
                bw = [x[0] for x in toks(t[b0:b1])]
                k0 = next(k for k in range(len(rw)) if [x[0] for x in rw[k:k + len(bw)]] == bw)
                src89 = so['reading'][rw[k0][1]:rw[k0 + len(bw) - 1][2]]
            else:
                locus = pid; name = '%s, %s' % (name, pid); links = [['TCP', link]]
            if tid.startswith('mackintosh-'):
                label, conf = 'borrowing', 0.7
                reason = '%d words that stand in both of Mackintosh\'s works: "%s".' % (n, a[a0:a1])
                rv = 'Read with both passages: Mackintosh uses the phrase in the Vindiciae (1791) and again in the Letter to Pitt (1792).'
            else:
                label, conf = 'quotation', 0.95 if n >= 8 else 0.85
                reason = '%d words of %s in runs of four or more, which Mackintosh quotes.' % (n, name)
                rv = 'Read with both passages: Mackintosh quotes the text in quotation marks and names its author or cites it.'
            r = {'id': 0, 'unit': uid, 'at': [[part, a0, a1]], 'family': fam, 'work': work, 'locus': locus,
                 'page': 'MON49.p%d' % (rec['leaf'] + 1) if tid.startswith('montesquieu') else '',
                 'inNote': part.startswith('n'), 'label': label, 'confidence': conf, 'status': 'match', 'step': 'S',
                 'passage': a[a0:a1], 'source': src89 if (tid, pid) in SETON else t[b0:b1], 'reason': reason, 'links': links,
                 'review': {'step': 'K', 'verdict': 'keep', 'confidence': conf, 'reason': rv, 'date': '2026-12-23'}}
            if tid.startswith('mackintosh-'): r['toUnit'] = pid
            rows[out].append(r)
    miss = want - got
    assert not miss, miss
    STEPS = {'S': 'Shared wording, English, Latin and French: content-word 4-grams, then word alignment; runs of four words or more (tools/transcription/mvg_reuse.py)',
             'K': 'Read by Claude Opus, every candidate: keep or drop'}
    ORDER = {u['id']: i for i, u in enumerate(T)}
    pdir = os.path.join(ROOT, 'editions', ED, 'passes'); os.makedirs(pdir, exist_ok=True)
    for f in os.listdir(pdir):
        if f.endswith('.json'): os.remove(os.path.join(pdir, f))
    for tid, R in sorted(rows.items()):
        R.sort(key=lambda r: (ORDER[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
        fam, base, work, name, link, layer, desc, sl = META[tid]
        for i, r in enumerate(R): r['id'] = base + i
        if tid == 'locke-two-treatises-1764':
            import lok_mackintosh
            P = lok_mackintosh.write(lok_mackintosh.repoint(R), STEPS); R = P['rows']
            print(tid, len(R), 'rows', [(r['unit'], r['at'][0][0], r['locus'], r['passage'][:40]) for r in R])
            continue
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': '2026-12-23', 'textLayer': layer,
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, tid), 'steps': STEPS,
                       'description': desc + ' status match: confidence >= 0.5.', 'sourceLabel': sl},
             'rows': R}
        with open(os.path.join(pdir, tid + '.json'), 'w', encoding='utf-8') as f: json.dump(P, f, ensure_ascii=False, indent=1); f.write('\n')
        print(tid, len(R), 'rows', [(r['unit'], r['at'][0][0], r['locus'], r['passage'][:40]) for r in R])
