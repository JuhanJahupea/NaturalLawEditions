# bay_reuse.py: reuse rows of Bayle's Commentaire philosophique from shared wording, against every edition of the collection and
# the French corpora of Barbeyrac's Grotius (GRO24, 1724) and Pufendorf (PUF34, 1734) and of the Devoirs (DEV56).
#  - Step S: content words (French and Latin, function words left out) in 5-grams; a unit and a page or unit of the other text that
#    share two 5-grams or more are a candidate; the shared runs of five words or more are found by word alignment (difflib) and the
#    row marks the span from the first to the last of them.
#  - Step K: Claude Opus read every candidate (16) with both passages. Kept: Barbeyrac's quotations of the Suplément in the
#    preface to his Pufendorf and in a note to his Grotius, and the passage of Jerome that Bayle shares with Grotius, De iure belli
#    ac pacis II.20.51. Dropped: verses and sayings both texts quote from a common source (Virgil, Aeneid I.539-541; Terence,
#    Eunuchus 62-63; Publilius Syrus; Montaigne's chapter on torture; the golden rule; Acts 5.29; Augustine's letters, which
#    Bellarmine quotes in De laicis XXI.13), and Barbeyrac's French of the Jerome passage in Grotius (GRO24 p. 633).
#  - The tables of Barbeyrac's texts are "derivative": later texts that quote the edition.
#  - Writes editions/bayle-commentaire-1686/passes/<text id>.json.
import sys, os, re, json, difflib, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'bayle-commentaire-1686'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']
U = {u['id']: u for u in T}
STOP = set('le la les de des du un une et a au aux en dans que qui quoi ne pas par pour sur se ce ces cet cette il ils elle elles on nous vous '
           'je me te lui leur leurs son sa ses mon ma mes est sont etre ont avoir fait plus ou mais si y d l s n c qu j m t tout tous toute '
           'toutes meme comme dont donc car point bien aussi'.split())
def norm(w):
    w = unicodedata.normalize('NFD', w.replace('ſ', 's')); return ''.join(c for c in w if not unicodedata.combining(c)).lower().replace('y', 'i')
def toks(t): return [(norm(m.group()), m.start(), m.end()) for m in re.finditer(r'[^\W\d_]+', t)]
def grams(t, n=5):
    w = [x[0] for x in toks(t) if x[0] not in STOP and len(x[0]) > 2]
    return {' '.join(w[i:i + n]) for i in range(len(w) - n + 1)}
B = collections.defaultdict(set)
for u in T:
    if not u['div'].startswith('Tab'):
        for g in grams(u['text']): B[g].add(u['id'])
def corpus(sig):
    for p in json.load(open(os.path.join(WORK, 'corpus', sig + '.json')))['pages']:
        yield p['id'], p['text'] + ' || ' + ' || '.join(n.get('text', '') if isinstance(n, dict) else str(n) for n in p.get('notes', [])), p
def edition(e):   # the text and the notes, " || " between
    for u in json.load(open(os.path.join(ROOT, 'editions', e, 'text.json')))['units']:
        yield u['id'], u['text'] + ' || ' + ' || '.join(n['text'] for n in u.get('notes', [])), u
SRC = {'grotius-barbeyrac-1724': corpus('GRO24'), 'pufendorf-barbeyrac-1734': corpus('PUF34'), 'pufendorf-devoirs-barbeyrac-1756': corpus('DEV56')}
for e in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
    if e != ED and os.path.exists(os.path.join(ROOT, 'editions', e, 'text.json')): SRC[e] = edition(e)
cands = []
for tid, it in SRC.items():
    for pid, t, rec in it:
        sh = [g for g in grams(t) if g in B]
        if len(sh) < 2: continue
        uid = collections.Counter(u for g in sh for u in B[g]).most_common(1)[0][0]
        cands.append((tid, pid, uid, t, rec))
print(len(cands), 'candidates:', [(c[0], c[1], c[2]) for c in cands])
# step K: the verdicts (text id, page or unit, Bayle unit): (label, confidence, reason)
KEEP = {
    ('pufendorf-barbeyrac-1734', 'PUF34T1.p66', 'IV.29.10'): ('quotation', 0.95,
        "Barbeyrac's preface (p. XXXVI of the printing of 1734) quotes Bayle's sentence on the councils, bishops and doctors who solicited or praised the penal laws, word for word (44 words)."),
    ('pufendorf-barbeyrac-1734', 'PUF34T1.p84', 'IV.29.9'): ('quotation', 0.8,
        "Barbeyrac's preface (p. LIV) repeats Bayle's report of what the author of the Traité des droits des deux souverains (p. 280) grants: that paganism would still stand, and three quarters of Europe be pagan, had Constantine and his successors not used their authority to abolish it. The wording is Bayle's (26 words)."),
    ('grotius-barbeyrac-1724', 'GRO24T2.p116', 'IV.30.2'): ('quotation', 0.95,
        "Barbeyrac's note on De iure belli ac pacis II.20.50 cites \"Commentaire Philosophique (Supplément, pag. 364. 1. Edit.)\" and gives its point in Bayle's words: the orthodox were the aggressors, who implored Constantine's secular arm against Arianism before the Arians had used any force."),
    ('grotius-de-jure-belli-1646', 'II.20.51', 'II.10.45'): ('shared quotation', 0.4,
        "Bayle quotes Jerome on Daniel 6 (the sacred vessels of the Temple at Babylon: videbantur rem Dei secundum pravam quidem opinionem tamen divino cultui consecrasse) as Grotius does in II.20.51, in the same argument: God spares a false worship sincerely held and punishes profanation. Bayle may have read Jerome himself."),
}
IA = {'GRO24T1': 'le-droit-de-la-guerre-t-1-grotius', 'GRO24T2': 'le-droit-de-la-guerre-t-2', 'PUF34T1': 'ledroitdelanatur01pufe', 'PUF34T2': 'ledroitdelanatur02pufe'}
WORK_ = {'pufendorf-barbeyrac-1734': ('Barbeyrac, preface to Pufendorf, Le droit de la nature et des gens (1706; the printing of 1734)', 'Bb'),
         'grotius-barbeyrac-1724': ("Barbeyrac's notes to Grotius, Le droit de la guerre et de la paix (1724)", 'Bb'),
         'grotius-de-jure-belli-1646': ('Grotius, De iure belli ac pacis (1646)', 'G')}
LAYER = {'pufendorf-barbeyrac-1734': 'Vision transcription of the archive.org scans (texts/pufendorf-barbeyrac-1734/).',
         'grotius-barbeyrac-1724': 'Vision transcription of the archive.org scans (texts/grotius-barbeyrac-1724/).',
         'grotius-de-jure-belli-1646': "The collection's edition grotius-de-jure-belli-1646 (editions/grotius-de-jure-belli-1646/text.json)."}
PART = {'pufendorf-barbeyrac-1734': 'preface', 'grotius-barbeyrac-1724': 'barbeyrac_note'}
LOCUS = {('grotius-barbeyrac-1724', 'GRO24T2.p116'): 'Liv. II ch. XX § 50, n. 10, p. 631 (Barbeyrac\'s addition to the note)'}
rows = collections.defaultdict(list); nid = 9000
for tid, pid, uid, t, rec in cands:
    k = KEEP.get((tid, pid, uid))
    if not k: continue
    a = U[uid]['text']; A, Bt = toks(a), toks(t)
    sm = difflib.SequenceMatcher(None, [x[0] for x in A], [x[0] for x in Bt], autojunk=False)
    bl = [m for m in sm.get_matching_blocks() if m.size >= 5]
    a0, a1 = A[bl[0].a][1], A[bl[-1].a + bl[-1].size - 1][2]
    b0, b1 = Bt[bl[0].b][1], Bt[bl[-1].b + bl[-1].size - 1][2]
    shared = sum(m.size for m in bl)
    r = {'id': nid, 'unit': uid, 'at': [['t', a0, a1]], 'family': WORK_[tid][1], 'work': WORK_[tid][0],
         'locus': pid if tid.startswith('grotius-de-jure') else ('Préface du traducteur, p. %s' % rec['page'] if rec.get('sect') == 'preface' else 'p. %s (%s)' % (rec['page'], rec.get('head', '').strip())),
         'page': '' if tid.startswith('grotius-de-jure') else pid, 'inNote': False, 'label': k[0], 'confidence': k[1],
         'status': 'match' if k[1] >= 0.5 else 'possible', 'step': 'S', 'passage': a[a0:a1], 'source': t[b0:b1],
         'reason': '%d words shared in runs of five or more.' % shared, 'links': [],
         'review': {'step': 'K', 'verdict': 'keep' if k[1] >= 0.5 else 'weak', 'confidence': k[1], 'reason': k[2], 'date': '2026-12-22'}}
    if tid.startswith('grotius-de-jure'): r['toUnit'] = pid
    else:
        v, n = pid.split('.p'); r['links'] = [['archive.org', 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA[v], int(n) - 1)]]
    if tid in PART: r['sourcePart'] = PART[tid]
    if (tid, pid) in LOCUS: r['locus'] = LOCUS[(tid, pid)]
    rows[tid].append(r); nid += 1
STEPS = {'S': 'Shared wording, French and Latin: content-word 5-grams, then word alignment; runs of five words or more (tools/transcription/bay_reuse.py)',
         'K': 'Read by Claude Opus, every candidate: keep, weak (possible) or drop'}
DESC = {'pufendorf-barbeyrac-1734': "Barbeyrac's quotations of the Commentaire philosophique in the preface to his translation of Pufendorf. A later text: the rows show where it quotes the edition.",
        'grotius-barbeyrac-1724': "Barbeyrac's quotations of the Commentaire philosophique in his notes to Grotius. A later text: the rows show where it quotes the edition.",
        'grotius-de-jure-belli-1646': "Quotations Bayle shares with Grotius, De iure belli ac pacis."}
os.makedirs(os.path.join(ROOT, 'editions', ED, 'passes'), exist_ok=True)
for tid, R in rows.items():
    P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': '2026-12-22', 'textLayer': LAYER[tid],
         'table': {'pass': 'editions/%s/passes/%s.json' % (ED, tid), 'steps': STEPS, **({'direction': 'derivative'} if 'barbeyrac' in tid else {}),
                   'description': DESC[tid] + ' status match: confidence >= 0.5; possible: 0.3-0.5.', 'sourceLabel': 'source (transcription)'},
         'rows': R}
    with open(os.path.join(ROOT, 'editions', ED, 'passes', tid + '.json'), 'w', encoding='utf-8') as f: json.dump(P, f, ensure_ascii=False, indent=1); f.write('\n')
    print(tid, len(R), 'rows', [(r['unit'], r['locus'], r['status']) for r in R])
