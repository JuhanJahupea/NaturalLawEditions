# hutlat_merge.py <edition id> <reuse dir> <date> [--write]
# The reuse rows of Hutcheson's Latin textbooks (tools/transcription/hutlat_shared.py: step S, <dir>/rows_S.json; step F,
# <dir>/rows_F.json), read by hand against both texts (step K). The rows in KEEP are kept with the label, confidence and reason given
# there; every other row is left out (four- and five-word stock phrases, Hutcheson's own terms of art). Rows go to
# editions/<edition>/passes/<text id>.json. A row on an edition of the collection names its unit (toUnit).
#  - hutcheson-de-socialitate-1756: 15 rows; 8 kept (Cicero, Pro Archia 1 and De amicitia 26, 50; De officio II.1.9; Institutio I.1.9, I.1.17).
#  - hutcheson-synopsis-metaphysicae-1744: 38 rows; 22 kept (Cicero, De natura deorum II in Part III ch. 1; De finibus 2.99, 5.48;
#    Institutio I.2.6, I.2.2, I.1.14, I.1.5, I.5.1).
#  - hutcheson-logicae-compendium-1778: 4 rows; 1 kept (the Cassian "cui bono").
import sys, os, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED, D, DATE = sys.argv[1], sys.argv[2], sys.argv[3]
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
# the segments as tools/transcription/hutlat_shared.py builds them (the row's seg indexes this list)
SEG = [s for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'))) if s['src'] in ('CIC', 'SEN')]
EDS = {'INS': ('hutcheson-institutio-1745', 'Hutcheson, Philosophiae moralis institutio compendiaria (1745)'),
       'OFF': ('pufendorf-de-officio-1673', 'Pufendorf, De officio hominis et civis (1673)'),
       'CAR': ('carmichael-supplementa-1724', 'Carmichael, Supplementa et observationes ad Pufendorfii De officio (1724)'),
       'CUM': ('cumberland-de-legibus-1672', 'Cumberland, De legibus naturae (1672)'),
       'JBP': ('grotius-de-jure-belli-1646', 'Grotius, De iure belli ac pacis (1646)')}
for src, (ed, work) in EDS.items():
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
        if u.get('text'): SEG.append({'src': src, 'work': work, 'locus': u['id'], 'unit': u['id'], 'url': '', 'text': u['text']})
        for k, n in enumerate(u.get('notes', [])):
            SEG.append({'src': src, 'work': work, 'locus': u['id'] + ' note', 'unit': u['id'], 'note': k, 'url': '', 'text': n['text']})
TID = {'CIC': 'cicero-latin', 'INS': 'hutcheson-institutio-1745', 'OFF': 'pufendorf-de-officio-1673'}
FAM = {'CIC': 'C', 'INS': 'H', 'OFF': 'P'}
NAME = {'CIC': 'Cicero', 'INS': 'Hutcheson', 'OFF': 'Pufendorf'}
LAYER = {'CIC': 'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0); De legibus from The Latin Library. Fetched and cut into sections by tools/transcription/latin_sources.py; not kept in the repository.',
         'INS': "The collection's edition hutcheson-institutio-1745: Turco's text of the 1745 Latin (editions/hutcheson-institutio-1745/text.json).",
         'OFF': "The collection's edition pufendorf-de-officio-1673: vision transcription of the Rome copy of Lund 1673 (texts/pufendorf-de-officio-1673/)."}
BASE = {'CIC': 5000, 'INS': 2000, 'OFF': 3000}
WHO = {'hutcheson-de-socialitate-1756': 'De naturali hominum socialitate (1756)', 'hutcheson-synopsis-metaphysicae-1744': 'Synopsis metaphysicae (1744)',
       'hutcheson-logicae-compendium-1778': 'Logicae compendium (1778)'}[ED]
NDII = "Part III ch. 1 follows Cicero's argument from design in De natura deorum II: "
# (unit, source key, locus, first words of the passage or '') -> (label, confidence, reason): the rows kept after reading
KEEP = {
 'hutcheson-de-socialitate-1756': {
    ('O.3', 'CIC', '1', 'ratio'): ('close paraphrase', 0.9, "The exordium of Cicero's Pro Archia turned to the University: the studies 'a quibus nullum aetatis meae tempus abhorruit'."),
    ('O.3', 'CIC', '1', 'ad'): ('close paraphrase', 0.85, "Pro Archia 1 continued: the University, like Archias, 'princeps ad suscipiendam et ingrediendam rationem horum studiorum'."),
    ('O.10', 'INS', 'I.1.17', ''): ('close paraphrase', 0.5, "Man 'animal acutum, sagax, memor': the same words in Institutio I.1.17 (after Cicero, De legibus 1.22)."),
    ('O.12', 'OFF', 'II.1.9', ''): ('close paraphrase', 0.7, "Pufendorf's natural man, 'animal nudum, mutum, inops' (De officio II.1.9), extended into a list and mocked ('si Diis placet')."),
    ('O.19', 'CIC', '50', ''): ('verbatim', 0.8, "Benevolence 'quae populos universos tueri eisque optime consulere' (Cicero, De amicitia 50)."),
    ('O.19', 'CIC', '26', ''): ('verbatim', 0.95, "The question of De amicitia 26, whether friendship springs from weakness, 'ut dandis recipiendisque meritis' each gets from another what he lacks, put to benevolence."),
    ('O.22', 'INS', 'I.1.9', 'aliorum'): ('close paraphrase', 0.85, 'Pleasures increased by company, joy that asks to be shared: the same sentences in Institutio I.1.9.'),
    ('O.22', 'INS', 'I.1.9', 'facetum'): ('close paraphrase', 0.85, 'The same sentence in Institutio I.1.9: nothing jocose that does not break out of the breast towards others.'),
 },
 'hutcheson-synopsis-metaphysicae-1744': {
    ('I.3.11', 'INS', 'I.2.6', ''): ('close paraphrase', 0.6, "Duration gives pleasure and pain their 'ad vitam vel beatam vel miseram momentum': the phrase of Institutio I.2.6."),
    ('I.3.13', 'CIC', '1.27', ''): ('close paraphrase', 0.75, "Repletive presence 'intelligentiae nostrae vim et notionem fugere videntur': Velleius on Pythagoras's god in De natura deorum 1.27."),
    ('II.1.22', 'INS', 'I.1.14', ''): ('close paraphrase', 0.7, 'The sense of the ridiculous: base faults without grave pain or ruin move laughter, as in Institutio I.1.14.'),
    ('II.1.23', 'INS', 'I.2.6', ''): ('close paraphrase', 0.6, "'ad vitam vel beatam vel miseram momentum': the phrase of Institutio I.2.6."),
    ('II.1.25', 'INS', 'I.2.2', ''): ('close paraphrase', 0.6, "'boni cujusvis ad vitam beatam momentum': the phrase of Institutio I.2.2 on the measure of goods."),
    ('II.2.1', 'INS', 'I.1.5', ''): ('close paraphrase', 0.5, 'The calm desire of good: of several goods that cannot be had together the mind turns to the greater, as in Institutio I.1.5.'),
    ('II.2.14', 'CIC', '2.99', ''): ('close paraphrase', 0.9, "Cicero on Epicurus's will (De finibus 2.99): care of friends at death shows 'innatam esse homini probitatem gratuitam'; Hutcheson extends it to the deaths of ordinary men."),
    ('III.1.2', 'CIC', '2.87', ''): ('verbatim', 0.85, NDII + "the parts of the world so made 'ut neque ad usum meliores potuerint esse neque ad speciem pulchriores' (2.87)."),
    ('III.1.5', 'CIC', '2.97', ''): ('close paraphrase', 0.85, NDII + "the heavens bring 'vicissitudines anniversarias cum summa salute et conservatione' (2.97)."),
    ('III.1.6', 'CIC', '2.91', ''): ('verbatim', 0.9, NDII + "the earth 'circumfusa animali spirabilique natura cui nomen est aer' (2.91)."),
    ('III.1.6', 'CIC', '2.98', ''): ('verbatim', 0.95, NDII + "the earth 'vestita floribus herbis arboribus frugibus' (2.98)."),
    ('III.1.7', 'CIC', '2.121', ''): ('verbatim', 0.95, NDII + "'Animantium vero quanta varietas' (2.121)."),
    ('III.1.8', 'CIC', '2.121', 'Pastum'): ('verbatim', 0.95, NDII + "food given to animals, 'eum qui cuique aptus' (2.121)."),
    ('III.1.8', 'CIC', '2.121', 'capessendum'): ('verbatim', 0.95, NDII + "'quam sollers subtilisque descriptio partium' (2.121)."),
    ('III.1.8', 'CIC', '2.121', 'ita'): ('verbatim', 0.95, NDII + "nothing in the body 'supervacaneum', nothing not needed for life (2.121)."),
    ('III.1.9', 'CIC', '2.122', 'ut'): ('close paraphrase', 0.85, NDII + "sense and appetite given to animals, 'ut altero conatum haberent' (2.122)."),
    ('III.1.9', 'CIC', '2.122', 'altero'): ('close paraphrase', 0.85, NDII + "'altero secernerent pestifera a salutaribus' (2.122)."),
    ('III.1.10', 'CIC', '2.120', ''): ('close paraphrase', 0.6, NDII + "'eorum quae gignuntur e terra' (2.120)."),
    ('III.1.10', 'CIC', '2.128', ''): ('verbatim', 0.95, NDII + "the mother's food turns to milk, and the young seek the breast 'sine magistro duce natura' (2.128)."),
    ('III.1.12', 'CIC', '2.150', ''): ('close paraphrase', 0.8, NDII + "the hands 'aptas quamque multarum artium ministras' (2.150)."),
    ('III.1.13', 'CIC', '5.48', ''): ('close paraphrase', 0.7, "'animi partes, quarum est conspectus illustrior': Cicero, De finibus 5.48."),
    ('III.1.14', 'INS', 'I.5.1', ''): ('close paraphrase', 0.7, "The good love the good 'quasi propinquitate conjunctos et natura': Institutio I.5.1, quoting Cicero, De amicitia 50."),
 },
 'hutcheson-logicae-compendium-1778': {
    ('App.1', 'CIC', '2.35', ''): ('citation', 0.6, "The Cassian maxim 'cui bono', as Cicero gives it (Philippics 2.35; Pro Milone 32)."),
 }}[ED]
rows = [dict(r, key='S|%d' % i, step='S') for i, r in enumerate(json.load(open(os.path.join(D, 'rows_S.json'))))]
rows += [dict(r, key='F|%d' % i, step='F') for i, r in enumerate(json.load(open(os.path.join(D, 'rows_F.json'))))]
def verdict(r):
    for (u, k, l, w), v in KEEP.items():
        if (u, k, l) == (r['unit'], r['src'], r['locus']) and r['passage'].startswith(w): return (u, k, l, w), v
    return None, None
out, stat, found = collections.defaultdict(list), collections.Counter(), set()
order = {uid: i for i, uid in enumerate(U)}
for r in sorted(rows, key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][1])):
    key, v = verdict(r)
    stat[r['step'] + (' keep' if v else ' drop')] += 1
    if not v: continue
    found.add(key)
    lab, conf, why = v
    review = {'step': 'K', 'verdict': 'keep', 'confidence': conf, 'reason': why, 'date': DATE}
    if r['step'] == 'S': reason = '%d words shared in a run (coverage %.2f).' % (r['matched'], r['cov'])
    else: reason = 'Near the mention "%s": %d words shared.' % (r['mention'][:60].strip(), r['matched'])
    k = r['src']; w = SEG[r['seg']]['work']
    row = {'unit': r['unit'], 'at': [r['at']], 'family': FAM[k], 'work': '%s, %s' % (NAME[k], re.sub(r'\s*\d+$', '', w)),
           'locus': ('%s %s' % (re.search(r'\d+$', w).group(0), r['locus']) if re.search(r'\s\d+$', w) else r['locus']),
           'page': '', 'inNote': r['part'] != 't', 'label': lab, 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': r['step'],
           'passage': r['passage'], 'source': r['source'], 'reason': reason,
           'links': [['Perseus' if 'perseus' in r['url'] else 'The Latin Library', r['url']]] if r['url'] else []}
    if k in EDS: row['work'] = w; row['toUnit'] = SEG[r['seg']]['unit']
    row['review'] = review
    out[k].append(row)
print('verdicts', dict(stat), 'KEEP not found', set(KEEP) - found)
print({k: (len(v), dict(collections.Counter(x['label'] for x in v))) for k, v in out.items()})
if '--write' in sys.argv:
    pdir = os.path.join(ROOT, 'editions', ED, 'passes'); os.makedirs(pdir, exist_ok=True)
    for k, rs in out.items():
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': TID[k], 'date': DATE, 'textLayer': LAYER[k],
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, TID[k]),
                       'steps': {'S': "Shared wording, Latin against Latin: rare word 4-grams, then word alignment; a run of four matched words or more (tools/transcription/hutlat_shared.py)",
                                 'F': "Near each mention of %s that no S row covers, word stems against the named work (tools/transcription/hutlat_shared.py)" % NAME[k],
                                 'K': 'Every row read by hand against both texts (tools/transcription/hutlat_merge.py): stock phrases and terms of art left out'},
                       'description': (("Where Hutcheson's %s repeats the wording of his Philosophiae moralis institutio compendiaria (1745). " % WHO if k == 'INS' else
                                        "Hutcheson's borrowings from %s in his %s. " % (NAME[k], WHO)) +
                                       'status match: confidence >= 0.5; possible: 0.3-0.5.'),
                       'sourceLabel': 'source (%s)' % NAME[k]},
             'rows': [dict({'id': BASE[k] + i}, **r) for i, r in enumerate(rs)]}
        json.dump(P, open(os.path.join(pdir, '%s.json' % TID[k]), 'w'), ensure_ascii=False, indent=1)
    print('written')
