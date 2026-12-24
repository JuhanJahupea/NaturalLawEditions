# hoc_reuse.py [--write]: the shared-wording screen of the four editions of rank 41 (tools/transcription/hoc_common.py) against every
# edition of the collection (Hutcheson's Inquiry, Passions, System, Institutio and the others, these four included), the Latin
# segments of Cicero and Seneca (work/latlib/segments.json), the corpora GRO24, PUF34, DEV56, Mandeville's Fable of the Bees (4th ed.,
# 1725, archive.org OCR) and Hobbes's Humane Nature (1684, EEBO-TCP A43995) (tools/transcription/hoc_sources.py), and the letters
# of the Burnet print against one another. The screen of tools/transcription/tel_reuse.py: content-word 4-grams, one shared 4-gram
# makes a candidate, runs of four words or more (j as i, v as u, long s as s). It prints every candidate with both passages; with
# --write it writes the rows kept (KEEP and the rules below) to editions/<id>/passes/<text id>.json. A table goes from the later text
# to the earlier.
# Verdict: see VERDICT below (read by Claude Opus, every candidate with both passages).
import sys, os, re, json, difflib, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from hoc_common import EDS, W

MINE = list(EDS)
LAU, FAB, BUR, PAT = MINE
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


PARTS = lambda u: [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]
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


def letter(uid): return uid.split('.')[1] if uid.startswith('L.') else uid.split('.')[0]


WRITER = {'1': 'Philopatris', '2': 'Burnet', '3': 'Hutcheson', '4': 'Burnet', '5': 'Burnet', '6': 'Hutcheson', '7': 'Burnet', '8': 'Burnet',
          'Pref': 'Burnet', 'PS': 'Burnet'}
SEG = json.load(open(os.path.join(WORK, 'latlib', 'segments.json')))
SRC = {'latin': ((s['id'], s['text'], s) for s in SEG)}
for sig in ('GRO24', 'PUF34', 'DEV56'):
    SRC[sig] = ((p['id'], p['text'], p) for p in json.load(open(os.path.join(WORK, 'corpus', sig + '.json')))['pages'])
for sig in ('MAN25', 'HOB84'):
    SRC[sig] = ((p['id'], p['text'], p) for p in json.load(open(os.path.join(W, 'sources', sig + '.json')))['pages'])
for e in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
    if os.path.exists(os.path.join(ROOT, 'editions', e, 'text.json')): SRC[e] = edition(e)
cands = []
for tid, it in SRC.items():
    for pid, t, rec in it:
        sh = [g for g in grams(t) if g in B]
        if not sh: continue
        for (ed, uid), n in collections.Counter(x for g in sh for x in B[g]).most_common(4):
            if ed == tid and not (ed == BUR and WRITER[letter(uid)] != WRITER[letter(pid)]): continue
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


if '--write' not in sys.argv:
    seen = set(); n = 0
    for ed, tid, pid, uid, t, rec in cands:
        rr = [r for r in runs(ed, uid, t) if r[5] >= 4]
        for part, a0, a1, b0, b1, k in rr:
            a = dict(PARTS(U[(ed, uid)]))[part]
            key = (ed, tid, pid, uid, part, a0)
            if key in seen: continue
            seen.add(key); n += 1
            print('##', ed.replace('hutcheson-', ''), uid, part, '|', tid, pid, rec.get('page', '') if isinstance(rec, dict) else '',
                  (rec.get('src', '') + ' ' + rec.get('work', '') + ' ' + rec.get('locus', '')) if tid == 'latin' else '', '|', k, 'words')
            print('   T:', a[max(0, a0 - 60):a0].replace('\n', ' '), '[[', a[a0:a1][:500], ']]')
            print('   S:', t[max(0, b0 - 40):b0].replace('\n', ' '), '[[', t[b0:b1][:400], ']]')
    print('candidates', n)


# ---------- the verdict and the rows kept ----------
# VERDICT (2026-12-23, Claude Opus). What was read: the 213 candidates the screen printed, with both passages as printed (cut at
# 400-500 characters); the candidates against the Passions under seven words, and those of the letters among themselves under six,
# by their header lines only. For the Fable of the Bees, the runs of four words or more on the pages the footnotes cite were listed
# and read; the scans of the Fable were not consulted.
#  Kept. (1) The letters on the Fable quote Mandeville's Fable of the Bees and cite its pages in their footnotes: kept by rule, every
#  run of four words or more shared with a cited page or the page after it, with the Preface ("the first Paragraph of his
#  Preface"); one run is dropped (MAN_DROP). (2) No 10 of the letters on laughter quotes Hobbes's definition of laughter (Humane Nature, ch. 9, §13; 53 words).
#  (3) Philopatris's letter (L.1) quotes the preface and Treatise II, sections 1-2, of Hutcheson's Inquiry, with page numbers;
#  Burnet's letter 5 quotes the Inquiry's definition of the moral sense (II.1.8); Burnet's preface paraphrases the Inquiry's
#  question (II.0.0). Hutcheson's letter 3 repeats the argument of the Inquiry II.5.5 (a being wholly selfish and without a moral
#  sense). (4) The letters quote one another: Burnet's letters 4, 5, 7 and 8 quote Hutcheson's letters 3 and 6; Hutcheson's letter
#  3 quotes Burnet's letter 2; Burnet's letter 2 takes up words of Philopatris's letter 1. (5) The motto of the Burnet title page:
#  Cicero, De finibus 5.38 (the title page is outside the screen; compared on its own).
#  Dropped. The title of the Inquiry or of the Fable quoted as a title; phrases of Hutcheson's idiom common to many texts ("our
#  Moral Sense determines us to approve", "the Good of others", "desire of private good", "morally good or evil", "naturally apt to
#  give"); the Fable's "Offspring of Flattery begot upon Pride" in the Inquiry II.5.5 (the letters quote the Fable itself); a third
#  text found in both (Juvenal in Cumberland and Turnbull, Horace and Hudibras in Kames); rows towards later texts (Turnbull's
#  Principles 1740 and Observations 1742, Hutcheson's System 1755, Kames, Mackintosh); four-word phrases ("three or four hundred
#  Pounds", "Lawyers, Attorneys, Physicians, Surgeons").
#  2026-12-24 (open problems 2.5 and 2.6, tools/transcription/hoc_srcpages.py): the 31 pages of the Fable the footnotes cite (and
#  the first paragraph of the Preface) were read on the page images (Claude Sonnet, then Claude Opus); MAN25.json takes that
#  reading in place of the OCR, and the screen ran again on it. The same 15 rows: four are longer by the words the OCR had broken,
#  and the sources of all are the print's words. The rows against the Inquiry carry the words of its first edition (London
#  1725), read on the film, as their earliest witness (INQ25 below).
#  Not written here: Hutcheson's Illustrations on the Moral Sense (in the Passions, 1728, section I) reuse his letter 6 to Burnet:
#  those rows belong to hutcheson-passions-1728, the later text. --write lists them in
#  work/hutcheson_occasional/reuse/passions_suggested.json.
INQ = 'hutcheson-inquiry-1726'; PAS = 'hutcheson-passions-1728'
KEEP = {   # (edition, text, source unit, unit) -> (label, confidence, least run, why)
    (BUR, INQ, 'Pref.6', 'L.1.1'): ('quotation', 0.95, 11, 'Philopatris quotes the preface of the Inquiry ("Pref. p. vi").'),
    (BUR, INQ, 'Pref.7', 'L.1.1'): ('quotation', 0.95, 11, 'Philopatris quotes the preface of the Inquiry.'),
    (BUR, INQ, 'Cont', 'L.1.2'): ('citation', 0.9, 7, 'Philopatris names the second section of the second treatise by its title.'),
    (BUR, INQ, 'II.2.1', 'L.1.2'): ('quotation', 0.95, 11, 'Philopatris quotes Treatise II, section II, art. I.'),
    (BUR, INQ, 'II.2.2', 'L.1.2'): ('quotation', 0.95, 5, 'Philopatris quotes Treatise II, section II, art. II.'),
    (BUR, INQ, 'II.2.3', 'L.1.2'): ('quotation', 0.95, 11, 'Philopatris quotes Treatise II, section II, art. III ("p. 129").'),
    (BUR, INQ, 'II.2.5', 'L.1.3'): ('quotation', 0.9, 11, 'Philopatris quotes Treatise II, section II, art. V.'),
    (BUR, INQ, 'II.2.11', 'L.1.3'): ('quotation', 0.95, 11, 'Philopatris quotes Treatise II, section II, art. XI ("p. 147").'),
    (BUR, INQ, 'II.1.8', 'L.5.6'): ('quotation', 0.95, 11, "Burnet quotes the Inquiry's definition of the moral sense."),
    (BUR, INQ, 'II.0.0', 'Pref.7'): ('close paraphrase', 0.6, 8, "Burnet's preface states the question of the Inquiry in its own words."),
    (BUR, INQ, 'II.5.5', 'L.3.4'): ('shared argument', 0.6, 4, 'Hutcheson repeats the argument of the Inquiry II.5.5: a being wholly selfish and without a moral sense.'),
    (BUR, INQ, 'II.5.5', 'L.3.11'): ('shared argument', 0.6, 7, 'Hutcheson repeats the phrase and argument of the Inquiry II.5.5.'),
    # the letters quote one another (a table from the edition to itself: the later letter to the earlier)
    (BUR, BUR, 'L.1.4', 'L.2.1'): ('quotation', 0.85, 10, "Burnet's first letter takes up Philopatris's words."),
    (BUR, BUR, 'L.2.13', 'L.3.16'): ('quotation', 0.9, 9, "Hutcheson quotes Burnet's proposition."),
    (BUR, BUR, 'L.3.1', 'L.4.2'): ('quotation', 0.9, 6, 'Burnet quotes the words Philanthropus names.'),
    (BUR, BUR, 'L.3.1', 'L.4.3'): ('quotation', 0.95, 11, 'Burnet quotes Philanthropus.'),
    (BUR, BUR, 'L.3.2', 'L.4.8'): ('quotation', 0.9, 11, 'Burnet quotes Philanthropus.'),
    (BUR, BUR, 'L.3.6', 'L.4.6'): ('quotation', 0.9, 6, 'Burnet quotes Philanthropus.'),
    (BUR, BUR, 'L.3.6', 'L.4.7'): ('quotation', 0.95, 11, 'Burnet quotes Philanthropus.'),
    (BUR, BUR, 'L.3.7', 'L.4.10'): ('quotation', 0.85, 7, 'Burnet quotes Philanthropus.'),
    (BUR, BUR, 'L.3.16', 'L.4.11'): ('quotation', 0.95, 9, 'Burnet quotes Philanthropus.'),
    (BUR, BUR, 'L.3.13', 'L.5.6'): ('quotation', 0.95, 11, 'Burnet quotes Philanthropus ("PHILANTHROPUS thinks, I have not happened ...").'),
    (BUR, BUR, 'L.6.12', 'L.7.3'): ('quotation', 0.95, 11, 'Burnet quotes Philanthropus.'),
    (BUR, BUR, 'L.6.10', 'L.7.12'): ('quotation', 0.95, 11, 'Burnet quotes Philanthropus.'),
    (BUR, BUR, 'L.6.13', 'L.7.13'): ('quotation', 0.9, 6, 'Burnet quotes Philanthropus ("as PHILANTHROPUS afterwards puts it").'),
    (BUR, BUR, 'L.6.14', 'L.8.2'): ('quotation', 0.95, 11, 'Burnet quotes Philanthropus.'),
    (BUR, BUR, 'L.6.14', 'L.8.4'): ('quotation', 0.9, 7, 'Burnet quotes Philanthropus.'),
    (BUR, BUR, 'L.6.14', 'L.8.6'): ('quotation', 0.95, 11, 'Burnet quotes Philanthropus ("he admits that").'),
    (BUR, BUR, 'L.6.15', 'L.8.9'): ('quotation', 0.95, 11, 'Burnet quotes Philanthropus.'),
    (BUR, BUR, 'L.6.15', 'L.8.11'): ('quotation', 0.95, 11, 'Burnet quotes Philanthropus ("he admits that").'),
}
CIC_KEEP = {(BUR, 7116, 'Tit')}   # the motto of the title page: De finibus 5.38
HOB_KEEP = {(LAU, 'HOB84.9.33', 'N.10.3')}
PREFACE = {('N.47.2', 2), ('N.47.2', 3)}   # "the first Paragraph of his Preface"
MAN_DROP = {('N.47.4', '472', 'all this, and much more')}   # p. 472 is cited for "his Vanity he could never conquer" (a run of three
# words, under the screen's four); "all this and much more" on that page stands in another sentence
SUGGEST = {('L.6.2', 'IV.1.2'), ('L.6.3', 'IV.1.2'), ('L.6.4', 'IV.1.7'), ('L.6.7', 'IV.1.10'), ('L.6.9', 'IV.1.12'), ('L.6.11', 'IV.1.15'),
           ('L.6.13', 'IV.1.14'), ('L.6.13', 'IV.1.24'), ('L.6.6', 'IV.1.24'), ('L.6.14', 'IV.1.36')}
RV_READ = 'Read in the screen printout, both passages: '
RV_RULE = ('Kept by rule: a run on a page that the footnote cites (or the Preface the text names); the source is the reading of the '
           'page image (work/hutcheson_occasional/tr/MAN25). ')
DATE = {'mandeville-fable-1725': '2026-12-24', INQ: '2026-12-24'}   # the tables changed on 2026-12-24; the others stay of 2026-12-23
# INQ25: the first edition of the Inquiry (London 1725), which the letters of 1725 quote; the table's text is the second (1726).
# tools/transcription/hoc_srcpages.py align reads the 1725 words of each row (work/hutcheson_occasional/inq25/readings.json).
INQ25_ID = 'bim_eighteenth-century_an-inquiry-into-the-orig_hutcheson-francis_1725'
INQ25_WITNESS = 'Hutcheson, Inquiry 1725'   # the heritage graph's lane: "Hutcheson, Inquiry", 1725 (viewer/app.js wnode)


def inq25(rd):
    """The row's earliest witness and its link: the 1725 words and where they differ from 1726."""
    pg = [x for x in rd['pages'] if x]
    loc = 'contents' if pg == ['contents'] else ('p. %s' % pg[0] if len(pg) == 1 else 'pp. %s–%s' % (pg[0], pg[-1]))
    q = lambda t: '"%s"' % t
    who = {'1725': 'the letter reads as 1725', '1726': 'the letter reads as 1726', 'both': 'the letter reads as both'}
    W_ = lambda t: [w for w, _, _ in toks(t)]

    def place(d):
        a, b = d['1725'], d['1726']; wa, wb = W_(a), W_(b)
        if len(wb) > len(wa) + 6 and wb[:len(wa)] == wa:   # a passage of 1726 that 1725 has not: name it, not the word before
            extra = b[toks(b)[len(wa)][1]:].lstrip('. ,;')
            txt = 'lacks %s' % q(extra)
        else: txt = 'reads %s for %s%s' % (q(a), q(b), ', a spelling' if d['kind'] == 'spelling' else '')
        return '%s (%s)' % (txt, who.get(d['letter']) or 'the letter reads %s' % q(d.get('letterWords', '')))
    if not rd['diffs']:
        why = 'The first edition (London 1725, %s) has the same words and spelling; capitals and stops were not compared.' % loc
    else:
        nw = sum(d['kind'] == 'words' for d in rd['diffs'])
        why = ('The first edition (London 1725, %s) %s. %s' % (loc, '; '.join(place(d) for d in rd['diffs']),
               ('The words of this row were revised in 1726.' if nw else 'Only the spelling differs.')))
    ew = {'witness': INQ25_WITNESS, 'locus': loc, 'passage': rd['passage1725'],
          'reason': why + ' Read on the film of 1725 (archive.org %s; Claude Sonnet, then Claude Opus).' % INQ25_ID}
    link = ['1725, %s' % loc, 'https://archive.org/details/%s/page/n%d/mode/1up' % (INQ25_ID, rd['leaves'][0])]
    return ew, link

if '--write' in sys.argv:
    MAN = {p['id']: p for p in json.load(open(os.path.join(W, 'sources', 'MAN25.json')))['pages']}
    bypage = collections.defaultdict(list)
    for p in MAN.values():
        if p['page']: bypage[p['page']].append(p)
    LAT = {s['id']: s for s in SEG}
    LETTER_FAM = {'Hutcheson': 'H', 'Burnet': 'G', 'Philopatris': 'P'}   # families of tools/convert_hutcheson_occasional.py
    LETTER_WORK = {'Hutcheson': 'Hutcheson (Philanthropus), letter %s (London Journal, 1725)',
                   'Burnet': 'Burnet (Philaretus), letter %s (London Journal, 1725)',
                   'Philopatris': 'Philopatris, letter %s (London Journal, 1725)'}
    WORK_OF = {INQ: ('Hutcheson, An Inquiry into the Original of our Ideas of Beauty and Virtue (1725; 2nd ed. 1726)', 'H'),
               BUR: ('Letters between Burnet and Hutcheson (London Journal, 1725)', 'L')}
    rows = collections.defaultdict(list); seen = set()

    def add(ed, out, uid, found, least, mk):
        for part, a0, a1, b0, b1, n in found:
            if n < least or (ed, out, uid, part, a0) in seen: continue
            seen.add((ed, out, uid, part, a0))
            a = dict(PARTS(U[(ed, uid)]))[part]
            r = mk(n); r.update({'id': 0, 'unit': uid, 'at': [[part, a0, a1]], 'page': '', 'inNote': part.startswith('n'),
                                 'status': 'match', 'step': 'S', 'passage': a[a0:a1]})
            r['source'] = r.pop('_src')[b0:b1]
            r['review'] = {'step': 'K', 'verdict': 'keep', 'confidence': r['confidence'], 'reason': r.pop('_rv'),
                           'date': '2026-12-24' if out == 'mandeville-fable-1725' else '2026-12-23'}
            rows[(ed, out)].append(r)

    # (1) Mandeville: the pages the footnotes cite, compared whole
    for u in TXT[FAB]:
        cited = sorted({int(m.group(1)) for n in u.get('notes', []) for m in re.finditer(r'(\d+)', n['text'])})
        leaves = [(p, pg) for pg in cited for q in (pg, pg + 1) for p in bypage.get(str(q), [])]
        leaves += [(MAN['MAN25.%d' % lf], None) for uid, lf in PREFACE if uid == u['id']]
        for p, pg in leaves:
            def mk(n, p=p, pg=pg):
                loc = 'Preface' if p['page'] == 'Preface' else 'p. %s' % p['page']
                why = ("Hutcheson's footnote cites p. %d." % pg) if pg else 'Hutcheson quotes "the first Paragraph of his Preface".'
                return {'family': 'M', 'work': 'Mandeville, The Fable of the Bees (4th ed., London 1725)', 'locus': loc,
                        'label': 'quotation', 'confidence': 0.9 if n >= 6 else 0.8, 'links': [['archive.org', p['url']]],
                        'reason': '%d words of the Fable of the Bees, %s (%s). %s' % (n, loc, 'read on the page image' if p.get('read') else 'uncorrected OCR', why),
                        '_src': p['text'],
                        '_rv': RV_RULE + why}
            found = [r for r in runs(FAB, u['id'], p['text']) if (u['id'], p['page'], u['text'][r[1]:r[2]]) not in MAN_DROP]
            add(FAB, 'mandeville-fable-1725', u['id'], found, 4, mk)
    # (2) Hobbes, (3) the Inquiry and (4) the letters among themselves
    for ed, tid, pid, uid, t, rec in cands:
        if tid == 'HOB84' and (ed, pid, uid) in HOB_KEEP:
            sec = re.match(r'(\d+)\.', rec['text']); loc = 'ch. %s, §%s' % (rec['chap'], sec.group(1) if sec else '?')
            mk = lambda n, rec=rec, t=t, loc=loc: {'family': 'B', 'work': 'Hobbes, Humane Nature (1650; London 1684)', 'locus': loc,
                                                   'label': 'quotation', 'confidence': 0.95, 'links': [['EEBO-TCP A43995', rec['url']]],
                                                   'reason': '%d words of Hobbes, Humane Nature, %s; the text names Mr. Hobbes.' % (n, loc),
                                                   '_src': t, '_rv': RV_READ + 'Hutcheson quotes Hobbes.'}
            add(ed, 'hobbes-humane-nature-1684', uid, runs(ed, uid, t), 11, mk)
        elif (ed, tid, pid, uid) in KEEP:
            label, conf, least, why = KEEP[(ed, tid, pid, uid)]
            work, fam = WORK_OF[tid]; locus, name = pid, work.split(' (')[0]
            if tid == BUR:   # the letters among themselves: the family and the work name the writer of the earlier letter
                w = WRITER[letter(pid)]; fam, work = LETTER_FAM[w], LETTER_WORK[w] % letter(pid)
                locus = 'Letter %s ¶ %s' % (letter(pid), pid.split('.')[-1]); name = work.split(' (')[0]
            mk = lambda n, pid=pid, label=label, conf=conf, why=why, work=work, fam=fam, t=t, locus=locus, name=name: {
                'family': fam, 'work': work, 'locus': locus, 'label': label, 'confidence': conf, 'links': [], 'toUnit': pid,
                'reason': '%d words shared with %s, %s, in runs of four or more. %s' % (n, name, pid, why), '_src': t,
                '_rv': RV_READ + why}
            add(ed, tid, uid, runs(ed, uid, t), least, mk)
    # (5) Cicero: the title page is outside the screen and is compared here
    for ed, sid, uid in CIC_KEEP:
        s = LAT[sid]
        mk = lambda n, s=s: {'family': 'C', 'work': 'Cicero, ' + s['work'], 'locus': s['locus'], 'label': 'quotation', 'confidence': 0.95,
                             'links': [['Perseus', s['url']]],
                             'reason': '%d words of Cicero, %s %s; the motto names "Cicero de Fin. Bon. & Mal.".' % (n, s['work'], s['locus']),
                             '_src': s['text'], '_rv': RV_READ + 'the motto of the title page.'}
        add(ed, 'cicero-latin', uid, runs(ed, uid, s['text']), 4, mk)
    STEPS = {'S': 'Shared wording: content-word 4-grams, then word alignment; runs of four words or more (tools/transcription/hoc_reuse.py). '
                  'For the Fable of the Bees, the pages the footnotes cite are compared whole.',
             'K': 'Verdict by Claude Opus on the printed candidates, keep or drop; the Fable rows kept by rule (a run on a cited page)'}
    LAYER = {'cicero-latin': 'Perseus Digital Library (TEI, CC BY-SA 4.0) (tools/transcription/latin_sources.py).',
             'mandeville-fable-1725': 'The 1725 print (ECCO film, archive.org bim_eighteenth-century_the-fable-of-the-bees-o_mandeville-bernard_1725), '
                                      'one record a leaf (tools/transcription/hoc_sources.py): the 31 leaves of the pages the footnotes cite and of '
                                      'the first paragraph of the Preface read on the page images (Claude Sonnet, then Claude Opus; '
                                      'tools/transcription/hoc_srcpages.py), the rest archive.org\'s uncorrected OCR; kept in '
                                      'work/hutcheson_occasional/, not in the repository.',
             'hobbes-humane-nature-1684': 'EEBO-TCP A43995: the keyed text of London 1684 (CC0), one record a paragraph (tools/transcription/hoc_sources.py); '
                                          'kept in work/hutcheson_occasional/tcp/, not in the repository.'}
    DESC = {'cicero-latin': 'The motto of the title page, from Cicero.',
            'mandeville-fable-1725': "Hutcheson's quotations of the Fable of the Bees, at the pages his footnotes cite.",
            'hobbes-humane-nature-1684': "Hutcheson's quotation of Hobbes's account of laughter.",
            INQ: ("The letters' quotations of Hutcheson's Inquiry, and Hutcheson's repetition of its argument. The source passages are "
                  "the second edition (1726), the edition the collection holds; the letters of 1725 quote the first (London 1725). Each row "
                  "gives the words of the first edition as its earliest witness, read on the film of 1725, and says where 1725 and 1726 "
                  "differ and whose words the letter has there."),
            BUR: 'The letters quote one another: each row stands in the later letter and names the earlier one; its family is the writer of '
                 'the earlier letter (H Hutcheson, G Burnet, P Philopatris).'}
    SL = {'cicero-latin': 'source (Cicero)', 'mandeville-fable-1725': 'source (Mandeville)', 'hobbes-humane-nature-1684': 'source (Hobbes)',
          INQ: 'source (Hutcheson)', BUR: 'source (the earlier letter)'}
    BASE = {'cicero-latin': 5000, 'mandeville-fable-1725': 6000, 'hobbes-humane-nature-1684': 6500, INQ: 8000, BUR: 9000}
    for (ed, tid), R in sorted(rows.items()):
        ORDER = {u['id']: i for i, u in enumerate(TXT[ed])}
        R.sort(key=lambda r: (ORDER[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
        for i, r in enumerate(R): r['id'] = BASE[tid] + i
        if tid == INQ:   # the 1725 words of each row (tools/transcription/hoc_srcpages.py align)
            RD = {(x['unit'], x['toUnit'], x['source']): x for x in json.load(open(os.path.join(W, 'inq25', 'readings.json'), encoding='utf-8'))['rows']}
            for r in R:
                ew, link = inq25(RD.pop((r['unit'], r['toUnit'], r['source'])))
                r['earliest'] = ew; r['links'] = r['links'] + [link]
            assert not RD, list(RD)
        P = {'format': 'nle-pass/1', 'edition': ed, 'text': tid, 'date': DATE.get(tid, '2026-12-23'),
             'textLayer': LAYER.get(tid, "The collection's edition %s (editions/%s/text.json)." % (tid, tid)),
             'table': {'pass': 'editions/%s/passes/%s.json' % (ed, tid), 'steps': STEPS,
                       'description': DESC[tid] + ' status match: confidence >= 0.5.', 'sourceLabel': SL[tid]},
             'rows': R}
        os.makedirs(os.path.join(ROOT, 'editions', ed, 'passes'), exist_ok=True)
        with open(os.path.join(ROOT, 'editions', ed, 'passes', tid + '.json'), 'w', encoding='utf-8') as f: json.dump(P, f, ensure_ascii=False, indent=1); f.write('\n')
        print(ed, tid, len(R), 'rows', [(r['unit'], r['locus'], len(r['passage'].split())) for r in R])
    # the rows for hutcheson-passions-1728 (the later text): suggested, not written
    PT = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', PAS, 'text.json')))['units']}
    out = []
    for uid, pid in sorted(SUGGEST):
        p = PT[pid]
        for part, a0, a1, b0, b1, n in runs(BUR, uid, p['text']):
            if n < 7: continue
            a = dict(PARTS(U[(BUR, uid)]))[part]
            out.append({'edition': PAS, 'unit': pid, 'toEdition': BUR, 'toUnit': uid, 'words': n, 'passage': p['text'][b0:b1],
                        'source': a[a0:a1], 'label': 'close paraphrase'})
    os.makedirs(os.path.join(W, 'reuse'), exist_ok=True)
    with open(os.path.join(W, 'reuse', 'passions_suggested.json'), 'w', encoding='utf-8') as f:
        json.dump({'note': "Suggested rows for editions/hutcheson-passions-1728 (not written by hoc_reuse.py): the Illustrations on the Moral "
                   "Sense (1728), section I, reuse Hutcheson's letter 6 to Burnet (London Journal, 1725; hutcheson-burnet-letters-1735 "
                   "L.6). Pairs chosen by Claude Opus from the screen printout, 2026-12-23; runs of seven words or more.", 'rows': out},
                  f, ensure_ascii=False, indent=1); f.write('\n')
    print('suggested for the Passions', len(out), [(r['unit'], r['toUnit'], r['words']) for r in out])
