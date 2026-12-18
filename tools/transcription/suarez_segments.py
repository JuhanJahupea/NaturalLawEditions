# suarez_segments.py: the source segments of the reuse passes of the three Suárez editions (tools/transcription/suarez_shared.py);
# a row's seg indexes the list. Sources: Cicero and Seneca (work/latlib/segments.json, latin_sources.py), the Corpus iuris
# (justinian.json, justinian_sources.py), Aquinas's Summa theologiae (aquinas.json, aquinas_sources.py), and Suárez's own earlier
# text in the collection: the Defensio fidei (1613) against the De legibus (1612); the De triplici virtute (1621) against both.
import os, json
from paths import ROOT, WORK
CL = ('CIC', 'SEN', 'DIG', 'INST', 'COD', 'STH')
BASES = {'leg': {'ed': 'suarez-de-legibus-1612', 'src': CL, 'gold': True},
         'dfi': {'ed': 'suarez-defensio-fidei-1613', 'src': ('LEG',) + CL, 'gold': True},
         'trv': {'ed': 'suarez-de-triplici-virtute-1621', 'src': ('LEG', 'DFI') + CL, 'gold': True}}
EDS = {'LEG': ('suarez-de-legibus-1612', 'Suárez, De legibus (1612)'),
       'DFI': ('suarez-defensio-fidei-1613', 'Suárez, Defensio fidei (1613)')}
OWN = tuple(EDS)
def segments(base):
    want = BASES[base]['src']; seg = []
    if 'CIC' in want or 'SEN' in want:
        seg += [s for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'))) if s['src'] in want]
    if 'DIG' in want:
        seg += [s for s in json.load(open(os.path.join(WORK, 'latlib', 'justinian.json'))) if s['src'] in want]
    if 'STH' in want:
        seg += json.load(open(os.path.join(WORK, 'latlib', 'aquinas.json')))
    for src in OWN:
        if src not in want: continue
        ed, work = EDS[src]
        for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
            if u.get('text') and u.get('kind') not in ('heading', 'title', 'contents'):
                seg.append({'src': src, 'work': work, 'locus': u['id'], 'unit': u['id'], 'url': '', 'text': u['text']})
    return seg
