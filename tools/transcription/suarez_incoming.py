# suarez_incoming.py <date>: the incoming links of the Suárez editions that shared wording does not find.
# The shared-word pass (suarez_shared.py, bases jbp, cum, car) found 16 rows in Grotius 1646, Cumberland 1672 and
# Carmichael 1724. All but one are quotations both authors take from a common source (Augustine, Cicero, the Digest, the
# Institutes, the Codex, the Bible) or set phrases; they are not written. Grotius cites De legibus III.10 and III.18, which are
# outside the selections. Carmichael names Suárez twice in his observations on De officio I.2 (1724): those two citations are
# written here as rows of editions/carmichael-supplementa-1724/passes/suarez-de-legibus-1612.json, read against the text by
# Claude Opus.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
DATE = sys.argv[1]
ED, TO = 'carmichael-supplementa-1724', 'suarez-de-legibus-1612'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
L = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', TO, 'text.json')))['units']}
ROWS = [  # unit, passage start, passage end, cue, Suárez unit, source start, source end, reason
    ('I.2.9', 'haud ab re tamen plurimi', 'Lib. I.', 'Vid. Suarez. de Legibus, Lib. I.', 'II.15.20', 'non dispensauit cum Hæbreis', 'laborũ suorũ',
     "Carmichael's note cites Suárez for the view that God, when he seems to dispense in natural law, does so not as legislator but as "
     "supreme lord or supreme judge, who changes the matter of the precept. Suárez argues this in De legibus II.15 (the Hebrews and the "
     "spoils of Egypt, II.15.20; a change of matter, not a dispensation, II.15.24). Carmichael's 'Lib. I.' is a slip for Lib. II."),
    ('I.2.10', 'Ἐπιεικέιαν autem', 'actu contineant', 'rectè negat Suaresius, d. l.', 'II.16.7', 'Propria epijkia non habet locum', 'secũdum se spectato',
     "Carmichael's note says Suárez rightly denies that epikeia has a place in natural laws. De legibus II.16.7: proper epikeia has no "
     "place in any precept of natural law taken in itself, and so cannot be done by man or by God."),
]
def span(text, a, b):
    i = text.find(a); j = text.find(b, i)
    assert i >= 0 and j >= 0, (a, b)
    return i, j + len(b)
rows = []
for k, (uid, pa, pb, cue, to, sa, sb, reason) in enumerate(ROWS):
    u = U[uid]
    part, text = next((('n%d' % n, x['text']) for n, x in enumerate(u.get('notes', [])) if pa in x['text']), ('t', u['text']))
    i, j = span(text, pa, pb); s = L[to]['text']; x, y = span(s, sa, sb)
    rows.append({'id': 11000 + k, 'unit': uid, 'at': [[part, i, j]], 'family': 'Su', 'work': 'Suárez, De legibus (1612)', 'locus': to,
                 'page': '', 'inNote': part != 't', 'label': 'citation', 'confidence': 0.8, 'status': 'match', 'step': 'C',
                 'passage': text[i:j], 'source': s[x:y], 'reason': reason + ' Cue: ' + cue, 'links': [], 'toUnit': to})
P = {'format': 'nle-pass/1', 'edition': ED, 'text': TO, 'date': DATE,
     'textLayer': "The collection's edition suarez-de-legibus-1612: vision transcription of the Boston College copy of Coimbra 1612 (texts/suarez-de-legibus-1612/).",
     'table': {'pass': 'editions/%s/passes/%s.json' % (ED, TO),
               'steps': {'C': "Carmichael's citations of Suárez, each read against the De legibus by Claude Opus (tools/transcription/suarez_incoming.py); "
                              "the shared-word pass (suarez_shared.py) found no reuse of Suárez's own wording"},
               'description': "Carmichael's citations of Suárez's De legibus in his observations (1724). status match: confidence >= 0.5.",
               'sourceLabel': 'source (Suárez)'},
     'rows': rows}
json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', TO + '.json'), 'w'), ensure_ascii=False, indent=0)
print(len(rows), 'rows', [(r['unit'], r['at'], r['toUnit']) for r in rows])
