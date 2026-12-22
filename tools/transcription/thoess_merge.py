# thoess_merge.py <reuse dir> <date> [--write]
# The reuse rows of the six Thomasius essays (tools/transcription/thoess_shared.py: step S, <dir>/<VOL>/rows_S.json; step F,
# rows_F.json), read by hand against both texts (step K): the rows in KEEP are kept with the label, confidence and reason given
# there; every other row is left out (title formulas, four- and five-word stock phrases, "Thun und Lassen der Menschen", the
# maxim of Constance on faith kept with heretics). Step C: the notes of REL24 that cite De habitu by section ("Pufend. de H. R.
# §. 3.", "Pufend. §. 9. 10. 12."), one row a section cited. Rows go to editions/<essay>/passes/<text id>.json; a row on an
# edition of the collection names its unit (toUnit).
import sys, os, re, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
D, DATE = sys.argv[1], sys.argv[2]
ESS = {'HNR07': 'thomasius-historie-naturrecht-1707', 'MIT05': 'thomasius-mitteldingen-1705', 'KIR25': 'thomasius-kirchengehen-1725',
       'REL24': 'thomasius-religionssachen-1724', 'HAE97': 'thomasius-an-haeresis-1697', 'MAG01': 'thomasius-de-crimine-magiae-1701'}
TID = {'JBP': 'grotius-de-jure-belli-1646', 'HAB': 'pufendorf-de-habitu-1687', 'MIT05': 'thomasius-mitteldingen-1705'}
FAM = {'JBP': 'G', 'HAB': 'P', 'MIT05': 'T'}
NAME = {'JBP': 'Grotius', 'HAB': 'Pufendorf', 'MIT05': 'Thomasius'}
BASE = {'JBP': 1000, 'HAB': 2000, 'MIT05': 4000}
LAYER = {'JBP': "The collection's edition grotius-de-jure-belli-1646: vision transcription of the Naples copy of Amsterdam 1646 (texts/grotius-de-jure-belli-1646/).",
         'HAB': "The collection's edition pufendorf-de-habitu-1687: vision transcription of the Rome copy of Bremen 1687 (texts/pufendorf-de-habitu-1687/).",
         'MIT05': "The collection's edition thomasius-mitteldingen-1705: vision transcription of the German of 1705 (texts/thomasius-mitteldingen-1705/)."}
WORK_NAME = {'JBP': 'Grotius, De iure belli ac pacis (1646)', 'HAB': 'Pufendorf, De habitu religionis christianae ad vitam civilem (1687)',
             'MIT05': 'Thomasius, Recht evangelischer Fürsten in Mittel-Dingen (1705)'}
# (essay, unit, source key, locus) -> (label, confidence, reason[, toUnit])
KEEP = {
    ('HAE97', 'S.3', 'JBP', 'II.20.50'): ('verbatim', 0.35, "Augustine's definition of the heretic, in the words Grotius quotes in DIBP II.20.50. Thomasius names Augustine, not Grotius."),
    ('HAE97', 'S.7', 'JBP', 'II.20.50'): ('verbatim', 0.35, "Salvian, De gubernatione Dei V, at the length Grotius quotes it in DIBP II.20.50. Thomasius's note cites Salvian with Rittershusius's notes, not Grotius."),
    ('REL24', 'S.49', 'HAB', 'S.40'): ('verbatim', 0.9, 'The note quotes De habitu § 40 ("in verbis: Nec ad civitatem religione Christiana &c.") as the place where Thomasius departs from Pufendorf.'),
    ('KIR25', 'S.1', 'MIT05', 'H.1.15'): ('close paraphrase', 0.45, 'The same case, a Lutheran prince and his Reformed subjects and the reverse, in the words of the disputation of 1695 (chapter I, § 15).'),
    ('KIR25', 'S.5', 'MIT05', 'E.0'): ('citation', 0.8, "Thomasius names Brenneisen's treatise on the right of Protestant princes, the disputation of 1695.", 'Tit'),
}
HAB = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', TID['HAB'], 'text.json')))['units']}
out, stat = collections.defaultdict(list), collections.Counter()
for vol, ed in ESS.items():
    U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']}
    order = {uid: i for i, uid in enumerate(U)}
    rows = [dict(r, step='S') for r in json.load(open(os.path.join(D, vol, 'rows_S.json')))]
    rows += [dict(r, step='F') for r in json.load(open(os.path.join(D, vol, 'rows_F.json')))]
    for r in rows:
        k = r['src']; v = KEEP.get((vol, r['unit'], k, r['locus']))
        stat[r['step'] + (' keep' if v else ' drop')] += 1
        if not v: continue
        lab, conf, why = v[:3]
        reason = '%d words shared in a run (coverage %.2f).' % (r['matched'], r['cov']) if r['step'] == 'S' else 'Near the mention "%s": %d words shared.' % (r['mention'][:60].strip(), r['matched'])
        row = {'unit': r['unit'], 'at': [r['at']], 'family': FAM[k], 'work': WORK_NAME[k], 'locus': v[3] if len(v) > 3 else r['locus'], 'page': '',
               'inNote': r['part'] != 't', 'label': lab, 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': r['step'],
               'passage': r['passage'], 'source': r['source'], 'reason': reason, 'links': [], 'toUnit': v[3] if len(v) > 3 else r['toUnit'],
               'review': {'step': 'K', 'verdict': 'keep', 'confidence': conf, 'reason': why, 'date': DATE}}
        if len(v) > 3:   # the work it names, not the words it shares: the source is that unit's first words
            SU = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', TID[k], 'text.json')))['units']}
            t = re.sub(r'<[^>]+>', '', SU[v[3]]['text'])
            row['source'] = t[:t.index(' ', 100)] if len(t) > 110 else t
        out[(vol, k)].append(row)
    # step C: REL24's notes citing De habitu
    if vol == 'REL24':
        taken = {(x['unit'], x['toUnit']) for x in out[(vol, 'HAB')]}
        for uid, u in U.items():
            for j, n in enumerate(u.get('notes', [])):
                m = re.search(r'Pufend\w*\.?[^§]{0,30}?(?:§\.|th\.)\s*((?:\d+[\s.,&]*)+)', n['text'])
                if not m: continue
                secs = [x for x in dict.fromkeys(re.findall(r'\d+', m.group(1))) if 'S.' + x in HAB]
                for x in secs:
                    if (uid, 'S.' + x) in taken: continue
                    t = re.sub(r'<[^>]+>', '', HAB['S.' + x]['text']); src = t[:t.index(' ', 100)] if len(t) > 110 else t
                    e = m.end()
                    while n['text'][e - 1].isspace(): e -= 1
                    row = {'unit': uid, 'at': [['n%d' % j, m.start(), e]], 'family': 'P', 'work': WORK_NAME['HAB'], 'locus': 'S.' + x, 'page': '',
                           'inNote': True, 'label': 'citation', 'confidence': 0.9, 'status': 'match', 'step': 'C', 'passage': n['text'][m.start():e],
                           'source': src, 'reason': "Thomasius's note cites De habitu § %s." % x, 'links': [], 'toUnit': 'S.' + x,
                           'review': {'step': 'K', 'verdict': 'keep', 'confidence': 0.9, 'reason': 'The note names De habitu § %s; taken by script.' % x, 'date': DATE}}
                    out[(vol, 'HAB')].append(row); stat['C keep'] += 1
    for key in [k for k in out if k[0] == vol]:
        out[key].sort(key=lambda r: (order[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
miss = [k for k in KEEP if not any(r['unit'] == k[1] and r['step'] == 'S' for r in out.get((k[0], k[2]), []))]
print('verdicts', dict(stat), 'KEEP not found', miss)
print({'%s/%s' % k: (len(v), dict(collections.Counter(x['label'] for x in v))) for k, v in out.items()})
if '--write' in sys.argv:
    for (vol, k), rs in out.items():
        ed = ESS[vol]; pdir = os.path.join(ROOT, 'editions', ed, 'passes'); os.makedirs(pdir, exist_ok=True)
        steps = {'S': "Shared wording: rare word 4-grams, then word alignment; a run of four matched words or more (tools/transcription/thoess_shared.py)",
                 'F': "Near each mention of Grotius, Cicero or Seneca that no S row covers, word stems against the named work (tools/transcription/thoess_shared.py)",
                 'K': 'Every row read by hand against both texts (tools/transcription/thoess_merge.py): title formulas and stock phrases left out'}
        if any(r['step'] == 'C' for r in rs): steps['C'] = "Thomasius's notes that cite De habitu by section, one row a section (tools/transcription/thoess_merge.py)"
        desc = {('REL24', 'HAB'): "Where the theses of 1724 cite Pufendorf's De habitu religionis (1687) by section, and where they quote it. ",
                ('HAE97', 'JBP'): "Quotations of Augustine and Salvian in An haeresis sit crimen? (1697) that Grotius quotes in the same words. ",
                ('KIR25', 'MIT05'): "Where the III. Handel (1725) repeats the wording of the disputation of 1695 on indifferent matters, and where it names it. "}[(vol, k)]
        P = {'format': 'nle-pass/1', 'edition': ed, 'text': TID[k], 'date': DATE, 'textLayer': LAYER[k],
             'table': {'pass': 'editions/%s/passes/%s.json' % (ed, TID[k]), 'steps': steps,
                       'description': desc + 'status match: confidence >= 0.5; possible: 0.3-0.5.', 'sourceLabel': 'source (%s)' % NAME[k]},
             'rows': [dict({'id': BASE[k] + i}, **r) for i, r in enumerate(rs)]}
        json.dump(P, open(os.path.join(pdir, '%s.json' % TID[k]), 'w'), ensure_ascii=False, indent=1)
    print('written')
