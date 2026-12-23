# hoc_passions.py: the reuse pass of hutcheson-passions-1728 on hutcheson-burnet-letters-1735 (rank 41). Usage:
# python3 tools/transcription/hoc_passions.py
# Section I of the Illustrations on the Moral Sense (Hutcheson, Essay on the Passions, London 1728, IV.1) reworks Hutcheson's letter 6
# to Britannicus in the exchange with Burnet (London Journal, 1725; reprinted London 1735, L.6). The runs were found by
# tools/transcription/hoc_reuse.py (seven words or more; work/hutcheson_occasional/reuse/passions_suggested.json, 14 runs). Verdict
# (Claude Opus, 2026-12-23; the 14 runs read in full, both passages): 12 kept. Dropped: the two runs "an Action to be fit to attain"
# (IV.1.24 against L.6.6 and L.6.13), a phrase letter 6 itself uses twice. Each row stands in the Passions and links to the letter
# (toUnit). The table's dating header (tools/source_dating.py) says the letter is the earlier text.
# Writes editions/hutcheson-passions-1728/passes/hutcheson-burnet-letters-1735.json; then run
# python3 tools/convert_hutcheson_passions_1728.py work/passions/data.json (its TEXTS name this text).
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hoc_common import ROOT, W

PAS, BUR = 'hutcheson-passions-1728', 'hutcheson-burnet-letters-1735'
DROP = {('IV.1.24', 'L.6.6', 'an Action to be fit to attain'), ('IV.1.24', 'L.6.13', 'an Action to be fit to attain')}
WHY = {'IV.1.2': 'Hutcheson repeats the argument of his letter that the conformity of an action to truth cannot be the ground of approbation.',
       'IV.1.7': 'Hutcheson repeats the distinction of exciting and justifying reasons, with the example of the man who pursues wealth.',
       'IV.1.10': 'Hutcheson repeats the appeal to Aristotle on ultimate and subordinate ends.',
       'IV.1.12': 'Hutcheson repeats the question on the reasons of disinterested affections.',
       'IV.1.14': 'Hutcheson repeats the regress of justifying truths ("The Deity is our Benefactor").',
       'IV.1.15': 'Hutcheson repeats the example of the man who casts up heaps.',
       'IV.1.24': 'Hutcheson repeats the question of the truth for conformity to which an ultimate end is called reasonable.',
       'IV.1.36': 'Hutcheson repeats the comparison of the moral sense with the sense of tasting.'}
S = json.load(open(os.path.join(W, 'reuse', 'passions_suggested.json'), encoding='utf-8'))['rows']
PT = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', PAS, 'text.json'), encoding='utf-8'))['units']}
BT = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', BUR, 'text.json'), encoding='utf-8'))['units']}
order = {k: i for i, k in enumerate(PT)}
rows = []
for r in S:
    if (r['unit'], r['toUnit'], r['passage']) in DROP: continue
    t = PT[r['unit']]['text']; a = t.find(r['passage'])
    assert a >= 0 and t.find(r['passage'], a + 1) < 0, r
    assert r['source'] in BT[r['toUnit']]['text'], r
    letter, para = r['toUnit'].split('.')[1:]
    rows.append({'id': 0, 'unit': r['unit'], 'at': [['t', a, a + len(r['passage'])]], 'page': '', 'inNote': False, 'status': 'match', 'step': 'S',
                 'passage': r['passage'], 'family': 'HL', 'work': 'Hutcheson, letter %s to Britannicus, on Burnet (London Journal, 1725)' % letter,
                 'locus': 'Letter %s ¶ %s' % (letter, para), 'toUnit': r['toUnit'], 'label': 'close paraphrase' if r['passage'] != r['source'] else 'verbatim',
                 'confidence': 0.9 if r['words'] >= 10 else 0.8, 'source': r['source'],
                 'reason': '%d words shared with Hutcheson\'s letter %s (%s), in runs of seven or more. %s' % (r['words'], letter, r['toUnit'], WHY[r['unit']]),
                 'links': [],
                 'review': {'step': 'K', 'verdict': 'keep', 'confidence': 0.9 if r['words'] >= 10 else 0.8,
                            'reason': 'Both passages read in full. ' + WHY[r['unit']], 'date': '2026-12-23'}})
rows.sort(key=lambda r: (order[r['unit']], r['at'][0][1]))
for i, r in enumerate(rows): r['id'] = 9500 + i
P = {'format': 'nle-pass/1', 'edition': PAS, 'text': BUR, 'date': '2026-12-23',
     'textLayer': "The collection's edition hutcheson-burnet-letters-1735: a transcription of the London print of 1735 from the ECCO film "
                  "(editions/hutcheson-burnet-letters-1735/).",
     'table': {'pass': 'editions/%s/passes/%s.json' % (PAS, BUR),
               'steps': {'S': 'Shared wording: content-word 4-grams, then word alignment; runs of seven words or more '
                              '(tools/transcription/hoc_reuse.py, tools/transcription/hoc_passions.py)',
                         'K': 'Verdict by Claude Opus, both passages read in full: keep or drop'},
               'description': "Section I of the Illustrations on the Moral Sense reworks Hutcheson's letter 6 in the exchange with Burnet "
                              "(London Journal, 1725), linked to the letter in the edition of 1735. status match: confidence >= 0.5.",
               'sourceLabel': 'source (the letter of 1725)'},
     'rows': rows}
f = os.path.join(ROOT, 'editions', PAS, 'passes', BUR + '.json')
with open(f, 'w', encoding='utf-8') as o: json.dump(P, o, ensure_ascii=False, indent=1); o.write('\n')
print(len(rows), 'rows', [(r['unit'], r['toUnit'], r['label']) for r in rows], f)
