# jfd_merge.py <reuse dir> write <date> [--write]
# The reuse rows of Pufendorf's Jus feciale divinum (1695) (tools/transcription/jfd_shared.py: step S, <dir>/rows_S.json; step F,
# <dir>/rows_F.json). 53 rows, read by hand against both texts (step K): the rows in KEEP are kept with the label, confidence and
# reason given there; every other row is left out (shared Bible verses, four- and five-word stock phrases). Rows go to
# editions/pufendorf-jus-feciale-1695/passes/<text id>.json. A row on an edition of the collection names its unit (toUnit).
import sys, os, re, json, glob, random, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
D, MODE = sys.argv[1], sys.argv[2]
ED = 'pufendorf-jus-feciale-1695'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
# the segments as tools/transcription/jfd_shared.py builds them (the row's seg indexes this list)
SEG = [s for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'))) if s['src'] in ('CIC', 'SEN')]
EDS = {'JBP': ('grotius-de-jure-belli-1646', 'Grotius, De iure belli ac pacis (1646)'), 'OFF': ('pufendorf-de-officio-1673', 'Pufendorf, De officio hominis et civis (1673)'),
       'ELE': ('pufendorf-elementorum-1672', 'Pufendorf, Elementorum jurisprudentiae universalis (1672)'),
       'HAB': ('pufendorf-de-habitu-1687', 'Pufendorf, De habitu religionis christianae ad vitam civilem (1687)'),
       'THO': ('thomasius-institutiones-1688', 'Thomasius, Institutiones jurisprudentiae divinae (1688)')}
for src, (ed, work) in EDS.items():
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
        if u.get('text'): SEG.append({'src': src, 'work': work, 'locus': u['id'], 'unit': u['id'], 'url': '', 'text': u['text']})
        for k, n in enumerate(u.get('notes', [])):
            SEG.append({'src': src, 'work': work, 'locus': u['id'] + ' note', 'unit': u['id'], 'note': k, 'url': '', 'text': n['text']})
TID = {'CIC': 'cicero-latin', 'SEN': 'seneca-latin', 'JBP': 'grotius-de-jure-belli-1646', 'OFF': 'pufendorf-de-officio-1673', 'HAB': 'pufendorf-de-habitu-1687'}
FAM = {'CIC': 'C', 'SEN': 'S', 'JBP': 'G', 'OFF': 'P', 'HAB': 'P'}
NAME = {'CIC': 'Cicero', 'SEN': 'Seneca', 'JBP': 'Grotius', 'OFF': 'Pufendorf', 'HAB': 'Pufendorf'}
LAYER = {'CIC': 'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0); De legibus from The Latin Library. Fetched and cut into sections by tools/transcription/latin_sources.py; not kept in the repository.',
         'SEN': 'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0): tragedies, De beneficiis, De clementia, Epistulae; the Dialogi and Naturales quaestiones from The Latin Library. Fetched and cut into sections by tools/transcription/latin_sources.py; not kept in the repository.'}
LAYER['JBP'] = "The collection's edition grotius-de-jure-belli-1646: vision transcription of the Naples copy of Amsterdam 1646 (texts/grotius-de-jure-belli-1646/)."
LAYER['OFF'] = "The collection's edition pufendorf-de-officio-1673: vision transcription of the Rome copy of Lund 1673 (texts/pufendorf-de-officio-1673/)."
BASE = {'CIC': 5000, 'SEN': 7000, 'JBP': 1000, 'OFF': 3000, 'HAB': 2000}
LAYER['HAB'] = "The collection's edition pufendorf-de-habitu-1687: vision transcription of the Rome copy of Bremen 1687 (texts/pufendorf-de-habitu-1687/)."
LABELS = {'verbatim', 'close paraphrase', 'loose paraphrase', 'shared argument', 'citation', 'commonplace'}
def part_text(uid, part): return U[uid].get('text', '') if part == 't' else U[uid]['notes'][int(part[1:])]['text']
rows = [dict(r, key='S|%d' % i, step='S') for i, r in enumerate(json.load(open(os.path.join(D, 'rows_S.json'))))]
rows += [dict(r, key='F|%d' % i, step='F') for i, r in enumerate(json.load(open(os.path.join(D, 'rows_F.json'))))]
# (unit, source key, locus) -> (label, confidence, reason): the rows kept after reading
KEEP = {
    ('S.3', 'HAB', 'S.53'): ('close paraphrase', 0.6, 'The same maxim: truth by the nature of things can only be one (De habitu § 53, of the one Church).'),
    ('S.5', 'HAB', 'Tit'): ('citation', 0.9, 'Pufendorf cites his De habitu religionis christianae ad vitam civilem, § 51, on political toleration.'),
    ('S.27', 'HAB', 'S.32'): ('close paraphrase', 0.65, 'Each person enters for himself, "citra respectum ad alios": in De habitu § 32 the Church, here the covenant with God.'),
    ('S.31', 'HAB', 'S.12'): ('close paraphrase', 0.6, 'God gave Israel laws "tam circa sacra, quam civilia": the account of Moses in De habitu § 12.'),
    ('S.37', 'JBP', 'III.9.10'): ('verbatim', 0.95, 'Quoted by name: "Grotius de Jure B. & P. l. III. c. 9. §. 11", the ransomed captive serving his redeemer.'),
    ('S.39', 'CIC', '2.102'): ('verbatim', 0.9, 'Quoted by name: "Cicero de Oratore", one man bearing three personae.'),
    ('S.83', 'HAB', 'S.17'): ('close paraphrase', 0.7, 'God does not drag men into heaven "obtorto collo": De habitu § 17.'),
}
CD, DATE = None, sys.argv[3]
HAB51 = next(u['text'] for u in json.load(open(os.path.join(ROOT, 'editions', 'pufendorf-de-habitu-1687', 'text.json')))['units'] if u['id'] == 'S.51')
out, stat = collections.defaultdict(list), collections.Counter()
order = {uid: i for i, uid in enumerate(U)}
for r in sorted(rows, key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][1])):
    v = KEEP.get((r['unit'], r['src'], r['locus']))
    stat[r['step'] + (' keep' if v else ' drop')] += 1
    if not v: continue
    lab, conf, why = v
    review = {'step': 'K', 'verdict': 'keep', 'confidence': conf, 'reason': why, 'date': DATE}
    if r['step'] == 'S': reason = '%d words shared in a run (coverage %.2f).' % (r['matched'], r['cov'])
    else: reason = 'Near the mention "%s": %d words shared.' % (r['mention'][:60].strip(), r['matched'])
    k = r['src']
    row = {'unit': r['unit'], 'at': [r['at']], 'family': FAM[k], 'work': '%s, %s' % (NAME[k], re.sub(r'\s*\d+$', '', SEG[r['seg']]['work'])),
           'locus': ('%s %s' % (re.search(r'\d+$', SEG[r['seg']]['work']).group(0), r['locus']) if re.search(r'\s\d+$', SEG[r['seg']]['work']) else r['locus']),
           'page': '', 'inNote': r['part'] != 't', 'label': lab, 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': r['step'],
           'passage': r['passage'], 'source': r['source'], 'reason': reason,
           'links': [['Perseus' if 'perseus' in r['url'] else 'The Latin Library', r['url']]] if r['url'] else []}
    if k in EDS: row['work'] = SEG[r['seg']]['work']; row['toUnit'] = SEG[r['seg']]['unit']
    if (r['unit'], k) == ('S.5', 'HAB'):   # the § it names, not the title the words match: the source is that §'s first words
        row['locus'] = row['toUnit'] = 'S.51'; t = HAB51; row['source'] = t[:t.index(' ', 110)]
    row['review'] = review
    out[k].append(row)
miss = set(KEEP) - {(x['unit'], k, x['locus'] if (x['unit'], k) != ('S.5', 'HAB') else 'Tit') for k, v in out.items() for x in v}
print('verdicts', dict(stat), 'KEEP not found', miss); print({k: (len(v), dict(collections.Counter(x['label'] for x in v))) for k, v in out.items()})
if '--write' in sys.argv:
    pdir = os.path.join(ROOT, 'editions', ED, 'passes'); os.makedirs(pdir, exist_ok=True)
    for k, rs in out.items():
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': TID[k], 'date': DATE, 'textLayer': LAYER[k],
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, TID[k]),
                       'steps': {'S': "Shared wording, Latin against Latin: rare word 4-grams, then word alignment; a run of four matched words or more (tools/transcription/jfd_shared.py)",
                                 'F': "Near each mention of %s that no S row covers, word stems against the named work (tools/transcription/jfd_shared.py)" % NAME[k],
                                 'K': 'Every row read by hand against both texts (tools/transcription/jfd_merge.py): shared Bible verses and stock phrases left out'},
                       'description': (("Where Jus feciale divinum (1695) repeats the wording of Pufendorf's De habitu religionis (1687), and where it cites it. "
                                        if k == 'HAB' else "Pufendorf's quotations of %s in Jus feciale divinum (1695). " % NAME[k]) +
                                       'status match: confidence >= 0.5; possible: 0.3-0.5.'),
                       'sourceLabel': 'source (%s)' % NAME[k]},
             'rows': [dict({'id': BASE[k] + i}, **r) for i, r in enumerate(rs)]}
        json.dump(P, open(os.path.join(pdir, '%s.json' % TID[k]), 'w'), ensure_ascii=False, indent=1)
    print('written')
