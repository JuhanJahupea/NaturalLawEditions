# suarez_glosses.py <date>: the glosses layer of the Suárez editions. The three texts hold three Greek words; each is
# translated here by Claude Opus, with the reading of the print.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
DATE = sys.argv[1]
G = {'suarez-de-legibus-1612': [
        ('I.1.9', 'νομον', 'law (nomos)', "Printed without accent (νόμον). From Cicero, De legibus I.19: the Greeks call law nomos, from giving each his own (nemein, to distribute).")],
     'suarez-de-triplici-virtute-1621': [
        ('XIII.1.4', 'ἐκδικοῦντες', 'avenging (or defending) yourselves', 'Romans 12:19, the Greek of "Non vos defendentes": Suárez notes that the verb means both.'),
        ('XIII.9.1', 'μονομαχία', 'single combat, duel', '')]}
for ed, items in G.items():
    U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']}
    out = []
    for k, (uid, w, tr, note) in enumerate(items):
        i = U[uid]['text'].find(w); assert i >= 0, (ed, uid, w)
        g = {'id': 'g%d' % (k + 1), 'unit': uid, 'at': [['t', i, i + len(w)]], 'lang': 'grc', 'text': w, 'translation': tr}
        if note: g['note'] = note
        out.append(g)
    json.dump({'format': 'nle-layer/1', 'edition': ed, 'layer': 'glosses', 'kind': 'glosses', 'date': DATE,
               'description': 'English translations of the Greek in the Latin. at: the passage in the unit (part, start, end); lang: ISO 639 code; '
                              'text: the passage; translation: English; note: the source or a doubtful reading. Found by script; translated by Claude Opus.',
               'items': out}, open(os.path.join(ROOT, 'editions', ed, 'layers', 'glosses.json'), 'w'), ensure_ascii=False, indent=0)
    p = os.path.join(ROOT, 'editions', ed, 'edition.json'); E = json.load(open(p))
    E['layers'] = [l for l in E['layers'] if l['id'] != 'glosses'] + [{'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations',
        'default': True, 'tooltip': 'English translations of the Greek in the Latin. Dotted underline in the text: hover to read; the list follows each section.'}]
    json.dump(E, open(p, 'w'), ensure_ascii=False, indent=1)
    print(ed, len(out))
