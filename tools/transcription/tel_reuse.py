# tel_reuse.py [--write]: the shared-wording screen of the eight editions made from Education for Life (tools/transcription/tel_common.py)
# against every edition of the collection (each other included), the Latin segments of Cicero and Seneca (work/latlib/segments.json)
# and the French corpora GRO24, PUF34, DEV56: the screen of tools/transcription/km_reuse.py (content-word 4-grams, one shared 4-gram
# makes a candidate, runs of four words or more; j as i, v as u). It prints every candidate with both passages; with --write it writes
# the rows kept (KEEP below) to editions/<id>/passes/<text id>.json. A table goes from the later text to the earlier.
# Verdict (2026-12-22, read by Claude Opus, all 423 candidates with both passages):
#  Kept. (1) Turnbull's quotations of Cicero in Latin: the notes of the Ancient Painting (ch. VII; 49 rows), the Three Dissertations'
#  dedication and preface (In Verrem, Pro Archia), Christianity neither False nor Useless E.28 (Tusculans 3.2), the Miracles P1.0.4 note
#  (De senectute 85), the Justin's maxim Disc.14 (De officiis 1.62). (2) Ancient Painting Ep.15 copies "the various natural Principles or
#  natural Dispositions of Mankind" from the preface of Hutcheson's Passions (1728). (3) Turnbull's reuse of his own earlier works:
#  the Impartial Enquiry E.42 repeats the Miracles P2.7.2 on the fig-tree and the swine; Impartial Enquiry E.29 shares 40 words of
#  its paraphrase of Matthew 5.46-48 with the Principles C3.6.35 (both 1740: the order is not known); Christianity E.15 names the
#  Philosophical Enquiry and repeats its phrase "divine commission to teach these doctrines" (P2.8.1); the Three Dissertations
#  (whose preface says the Augustus print "is already publish'd in my Treatise on Ancient Painting") repeat the Ancient Painting's
#  plea for ancient art as a help to read "ancient Authors; the Poets in particular" (Ded.4 ~ Pref.3).
#  Dropped. Bible wording common to two texts (Romans 1, Matthew 5.45 and 22.32, Mark 2.27, Acts 10.38, Revelation 22.12); set
#  phrases ("a future state of rewards and punishments", "we have good reason to conclude, that", "the great business of education",
#  "private as well as publick misery", "see the Remains of ancient Arts", "being sent of God"); quotations of a third text found in
#  both (Persius 2.69-75 and 3, Cicero quoted also by Hutcheson's Institutio, Thomasius, Kames, the Principles); the Impartial Enquiry
#  E.55-56, which abridges James Foster's sermon on friendship and the love of country, as the Principles C3.6.38-42 do ("Mr. Foster
#  in his admirable Sermons, whose reasoning I here abridge"); rows towards later texts (Hutcheson's System 1755, Fordyce 1754,
#  Kames, Millar, De Lolme); Cicero De finibus 1.55 (the words are De finibus 2.107, which Turnbull cites); Tusculans 3.58 and
#  Barbeyrac's Pufendorf (four words each, inside other quotations).
#  Not written here: the rows from the Principles (1740) to the Miracles, the Ancient Painting, Christianity, the Religion of the State
#  and letter 16 (Turnbull's abstract of the Principles for Birch, 7 April 1739). They belong to turnbull-principles-1740; the list is
#  work/turnbull_life/reuse/principles_suggested.json (--suggest).
import sys, os, re, json, difflib, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from tel_common import EDS

MINE = list(EDS)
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
TXT = {ed: json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units'] for ed in MINE}
U = {(ed, u['id']): u for ed in MINE for u in TXT[ed]}
B = collections.defaultdict(set)
for ed in MINE:
    for u in TXT[ed]:
        if u['div'] == 'Tit': continue
        for _, t in PARTS(u):
            for g in grams(t): B[g].add((ed, u['id']))


def edition(e):
    for u in json.load(open(os.path.join(ROOT, 'editions', e, 'text.json')))['units']:
        if u['div'] == 'Tit': continue
        yield u['id'], u['text'] + ' || ' + ' || '.join(n['text'] for n in u.get('notes', [])) + (' || ' + u['margin'] if u.get('margin') else ''), u


SEG = json.load(open(os.path.join(WORK, 'latlib', 'segments.json')))
SRC = {'latin': ((s['id'], s['text'], s) for s in SEG)}
for sig in ('GRO24', 'PUF34', 'DEV56'):
    SRC[sig] = ((p['id'], p['text'], p) for p in json.load(open(os.path.join(WORK, 'corpus', sig + '.json')))['pages'])
for e in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
    if os.path.exists(os.path.join(ROOT, 'editions', e, 'text.json')): SRC[e] = edition(e)
cands = []
for tid, it in SRC.items():
    for pid, t, rec in it:
        sh = [g for g in grams(t) if g in B]
        if not sh: continue
        for (ed, uid), n in collections.Counter(x for g in sh for x in B[g]).most_common(4):
            if ed == tid: continue
            if tid in MINE and MINE.index(tid) < MINE.index(ed) and False: continue
            cands.append((ed, tid, pid, uid, t, rec))


def runs(ed, uid, t):
    """The runs of four words or more the unit shares with t: [(part, a0, a1, b0, b1, words)]."""
    Bt = toks(t); out = []
    for part, a in PARTS(U[(ed, uid)]):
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


# KEEP: (edition, text, source record, unit) -> (label, confidence, least run, why). Latin: every Cicero candidate but DROP_LAT.
DROP_LAT = {6786, 7418}   # De finibus 1.55 (the words are 2.107); Tusculans 3.58 (four words inside a Latin Phaedo)
LOCUS = {16565: ('De legibus', '1.22'), 16632: ('De legibus', '2.2'), 16635: ('De legibus', '2.4')}   # The Latin Library numbers its paragraphs
KEEP = {
    ('turnbull-impartial-enquiry-1740', 'turnbull-miracles-1739', 'P2.7.2', 'E.42'): ('close paraphrase', 0.8, 8,
        'Turnbull repeats his answer of the Philosophical Enquiry on the two hurtful miracles, the fig-tree and the swine.'),
    ('turnbull-impartial-enquiry-1740', 'turnbull-principles-1740', 'C3.6.35', 'E.29'): ('close paraphrase', 0.8, 30,
        "Turnbull's own paraphrase of Matthew 5.46-48 in both. Both appeared in 1740; which came first is not known."),
    ('turnbull-christianity-1732', 'turnbull-miracles-1739', 'P2.8.1', 'E.15'): ('citation', 0.6, 6,
        'Turnbull refers to his Philosophical Enquiry (1731) for the matter and repeats its phrase.'),
    ('turnbull-three-dissertations-1740', 'turnbull-ancient-painting-1740', 'Pref.3', 'Ded.4'): ('shared argument', 0.6, 6,
        'The plea of the Treatise on Ancient Painting: ancient paintings and sculptures as helps to read the ancient poets.'),
    ('turnbull-ancient-painting-1740', 'hutcheson-passions-1728', 'Pref.8', 'Ep.15'): ('borrowing', 0.85, 9,
        "Hutcheson's phrase for the review of human nature that moral philosophy needs, from the preface of the Passions."),
}
# SUGGEST: rows for turnbull-principles-1740 (the later text) towards these editions: Turnbull's own wording, twelve words or more
# (third texts dropped: Cicero, Longinus, Persius, Pope's Essay on Man, Newton's Opticks, Addison's Spectator 412, the Bible).
SUGGEST = {('turnbull-miracles-1739', 'P2.7.2', 'C4.24.11'), ('turnbull-miracles-1739', 'P2.8.1', 'C4.24.14'),
           ('turnbull-miracles-1739', 'P2.8.2', 'C4.24.14'), ('turnbull-miracles-1739', 'P2.8.3', 'C4.24.14'),
           ('turnbull-miracles-1739', 'P3.4.10', 'C4.24.5'), ('turnbull-ancient-painting-1740', 'C7.17', 'M1.1.34'),
           ('turnbull-ancient-painting-1740', 'C7.38', 'M1.5.4'), ('turnbull-ancient-painting-1740', 'C7.39', 'M1.5.4'),
           ('turnbull-ancient-painting-1740', 'C7.43', 'C3.2.13')}
if '--suggest' in sys.argv:
    out = []
    for ed, tid, pid, uid, t, rec in cands:
        if tid != 'turnbull-principles-1740' or (ed, uid, pid) not in SUGGEST: continue
        for part, a0, a1, b0, b1, n in runs(ed, uid, t):
            if n < 12 or part != 't': continue
            a = dict(PARTS(U[(ed, uid)]))[part]
            out.append({'edition': 'turnbull-principles-1740', 'unit': pid, 'toEdition': ed, 'toUnit': uid, 'words': n,
                        'passage': t[b0:b1], 'source': a[a0:a1], 'label': 'close paraphrase'})
    os.makedirs(os.path.join(WORK, 'turnbull_life', 'reuse'), exist_ok=True)
    with open(os.path.join(WORK, 'turnbull_life', 'reuse', 'principles_suggested.json'), 'w', encoding='utf-8') as f:
        json.dump({'note': 'Suggested rows for editions/turnbull-principles-1740 (not written by tel_reuse.py): the Principles (1740) '
                   'reuses wording of the Philosophical Enquiry (1731; the 3rd ed. of 1739) and of the Treatise on Ancient Painting (1740, '
                   'published before it). Read by Claude Opus, 2026-12-22.', 'rows': out}, f, ensure_ascii=False, indent=1); f.write('\n')
    print('suggested', len(out), [(r['unit'], r['toUnit'], r['words']) for r in out])

if '--write' not in sys.argv and '--suggest' not in sys.argv:
    seen = set(); n = 0
    for ed, tid, pid, uid, t, rec in cands:
        rr = [r for r in runs(ed, uid, t) if r[5] >= 4]
        for part, a0, a1, b0, b1, k in rr:
            a = dict(PARTS(U[(ed, uid)]))[part]
            key = (ed, tid, pid, uid, part, a0)
            if key in seen: continue
            seen.add(key); n += 1
            print('##', ed.replace('turnbull-', ''), uid, part, '|', tid, pid, (rec.get('src', '') + ' ' + rec.get('work', '') + ' ' + rec.get('locus', '')) if tid == 'latin' else '', '|', k, 'words')
            print('   T:', a[max(0, a0 - 60):a0].replace('\n', ' '), '[[', a[a0:a1][:500], ']]')
            print('   S:', t[max(0, b0 - 40):b0].replace('\n', ' '), '[[', t[b0:b1][:400], ']]')
    print('candidates', n)

if '--write' in sys.argv:
    AUTH = {'turnbull-miracles-1739': ('Turnbull, A Philosophical Enquiry concerning the Connexion betwixt the Doctrines and Miracles of Jesus Christ (1731; the 3rd ed. of 1739)', 'T'),
            'turnbull-principles-1740': ('Turnbull, The Principles of Moral and Christian Philosophy (1740)', 'T'),
            'turnbull-ancient-painting-1740': ('Turnbull, A Treatise on Ancient Painting (1740)', 'T'),
            'hutcheson-passions-1728': ('Hutcheson, An Essay on the Nature and Conduct of the Passions and Affections (1728)', 'H')}
    rows = collections.defaultdict(list); seen = set()
    for ed, tid, pid, uid, t, rec in cands:
        if tid == 'latin':
            if rec['src'] != 'CIC' or pid in DROP_LAT: continue
            label, conf0, least, why = 'quotation', None, 4, None
        elif (ed, tid, pid, uid) in KEEP: label, conf0, least, why = KEEP[(ed, tid, pid, uid)]
        else: continue
        out = 'cicero-latin' if tid == 'latin' else tid
        found = runs(ed, uid, t)
        if tid != 'latin':   # a second pass with the matched source words blanked finds runs in the other order (E.42: curse and bless)
            t2 = t
            for r0 in found: t2 = t2[:r0[3]] + re.sub(r'\w', 'x', t2[r0[3]:r0[4]]) + t2[r0[4]:]
            found += [r1 for r1 in runs(ed, uid, t2) if not any(r1[0] == r0[0] and r1[1] < r0[2] and r0[1] < r1[2] for r0 in found)]
        for part, a0, a1, b0, b1, n in found:
            if n < least or (ed, uid, part, a0) in seen: continue
            seen.add((ed, uid, part, a0))
            a = dict(PARTS(U[(ed, uid)]))[part]
            if tid == 'latin':
                w, locus = LOCUS.get(pid, (rec['work'], rec['locus']))
                work = 'Cicero, ' + w; conf = 0.95 if n >= 9 else 0.85
                named = re.search(r'Cic|De (Orat|fin|Nat|Off|Leg|Senect|Partit)|Acad|Tusc|Orator|Bon\. & Mal', a[max(0, a0 - 400):a1 + 200])
                reason = '%d words of Cicero, %s %s%s.' % (n, w, locus, ', which Turnbull names' if named else '')
                if pid in LOCUS: reason += ' (The Latin Library, %s %s.)' % (rec['work'], rec['locus'])
                links = [['Perseus' if 'perseus' in rec.get('url', '') else 'The Latin Library', rec['url']]] if rec.get('url') else []
                fam = 'C'; rv = 'Read with both passages: Turnbull quotes the text.'
            else:
                work, fam = AUTH[tid]; locus = pid; conf = conf0; links = []
                reason = '%d words shared with %s %s in runs of four or more. %s' % (n, work.split(' (')[0], pid, why)
                rv = 'Read with both passages: ' + why
            r = {'id': 0, 'unit': uid, 'at': [[part, a0, a1]], 'family': fam, 'work': work, 'locus': locus, 'page': '',
                 'inNote': part.startswith('n'), 'label': label, 'confidence': conf, 'status': 'match', 'step': 'S',
                 'passage': a[a0:a1], 'source': t[b0:b1], 'reason': reason, 'links': links,
                 'review': {'step': 'K', 'verdict': 'keep', 'confidence': conf, 'reason': rv, 'date': '2026-12-22'}}
            if tid != 'latin': r['toUnit'] = pid
            rows[(ed, out)].append(r)
    STEPS = {'S': 'Shared wording, English and Latin: content-word 4-grams, then word alignment; runs of four words or more (tools/transcription/tel_reuse.py)',
             'K': 'Read by Claude Opus, every candidate: keep or drop'}
    LAYER = {'cicero-latin': 'Perseus Digital Library (TEI, CC BY-SA 4.0); The Latin Library for De legibus (tools/transcription/latin_sources.py).'}
    DESC = {'cicero-latin': "Turnbull's quotations of Cicero, read against the Latin text.",
            'hutcheson-passions-1728': "Turnbull's borrowings from Hutcheson's Essay on the Nature and Conduct of the Passions and Affections.",
            'turnbull-miracles-1739': "Turnbull's reuse of his Philosophical Enquiry concerning the Connexion betwixt the Doctrines and Miracles of Jesus Christ.",
            'turnbull-principles-1740': "Wording Turnbull's text shares with his Principles of Moral and Christian Philosophy.",
            'turnbull-ancient-painting-1740': "Turnbull's reuse of his Treatise on Ancient Painting."}
    SL = {'cicero-latin': 'source (Cicero)', 'hutcheson-passions-1728': 'source (Hutcheson)'}
    BASE = {'cicero-latin': 5000, 'hutcheson-passions-1728': 8000, 'turnbull-miracles-1739': 9000, 'turnbull-principles-1740': 9100,
            'turnbull-ancient-painting-1740': 9200}
    for (ed, tid), R in sorted(rows.items()):
        ORDER = {u['id']: i for i, u in enumerate(TXT[ed])}
        R.sort(key=lambda r: (ORDER[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
        for i, r in enumerate(R): r['id'] = BASE.get(tid, 9000) + i
        P = {'format': 'nle-pass/1', 'edition': ed, 'text': tid, 'date': '2026-12-22',
             'textLayer': LAYER.get(tid, "The collection's edition %s (editions/%s/text.json)." % (tid, tid)),
             'table': {'pass': 'editions/%s/passes/%s.json' % (ed, tid), 'steps': STEPS,
                       'description': DESC[tid] + ' status match: confidence >= 0.5.', 'sourceLabel': SL.get(tid, 'source (Turnbull)')},
             'rows': R}
        os.makedirs(os.path.join(ROOT, 'editions', ed, 'passes'), exist_ok=True)
        with open(os.path.join(ROOT, 'editions', ed, 'passes', tid + '.json'), 'w', encoding='utf-8') as f: json.dump(P, f, ensure_ascii=False, indent=1); f.write('\n')
        print(ed, tid, len(R), 'rows', [(r['unit'], r['locus'], r['passage'][:40]) for r in R])
