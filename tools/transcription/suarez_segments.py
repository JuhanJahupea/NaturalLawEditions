# suarez_segments.py: the source segments of the reuse passes of the three Suárez editions (tools/transcription/suarez_shared.py);
# a row's seg indexes the list. Sources: Cicero and Seneca (work/latlib/segments.json, latin_sources.py), the Corpus iuris
# (justinian.json, justinian_sources.py), Aquinas's Summa theologiae (aquinas.json, aquinas_sources.py), and Suárez's own earlier
# text in the collection: the Defensio fidei (1613) against the De legibus (1612); the De triplici virtute (1621) against both.
# Bases jbp, cum, car: Grotius 1646, Cumberland 1672 and Carmichael 1724 against the three Suárez texts (incoming links).
# Base ln: Culverwell 1652 against the three Suárez texts, Grotius 1646 and the classical and legal sources.
import os, json
from paths import ROOT, WORK
CL = ('CIC', 'SEN', 'DIG', 'INST', 'COD', 'STH')
BASES = {'leg': {'ed': 'suarez-de-legibus-1612', 'src': CL, 'gold': True},
         'dfi': {'ed': 'suarez-defensio-fidei-1613', 'src': ('LEG',) + CL, 'gold': True},
         'trv': {'ed': 'suarez-de-triplici-virtute-1621', 'src': ('LEG', 'DFI') + CL, 'gold': True},
         # incoming links: later works in the collection that cite Suárez, against his three texts
         'jbp': {'ed': 'grotius-de-jure-belli-1646', 'src': ('LEG', 'DFI', 'TRV'), 'gold': False},
         'cum': {'ed': 'cumberland-de-legibus-1672', 'src': ('LEG', 'DFI', 'TRV'), 'gold': False},
         'car': {'ed': 'carmichael-supplementa-1724', 'src': ('LEG', 'DFI', 'TRV'), 'gold': False},
         # Culverwell 1652: the Latin he quotes in his English, against Suárez, Grotius 1646 and the classical and legal sources
         'ln': {'ed': 'culverwell-light-of-nature-1652', 'src': ('LEG', 'DFI', 'TRV', 'JBP') + CL, 'gold': False},
         # Bellarmine: De laicis (1620) and the Tractatus against Barclay (1610), with the same sources; the Tractatus also against De laicis
         'lai': {'ed': 'bellarmine-de-laicis-1620', 'src': CL, 'gold': True},
         'pot': {'ed': 'bellarmine-de-potestate-1610', 'src': ('LAI',) + CL, 'gold': True},
         # incoming links: Suárez 1613 and 1621 and Grotius 1646 against the two Bellarmine texts
         'dfib': {'ed': 'suarez-defensio-fidei-1613', 'src': ('LAI', 'POT'), 'gold': False},
         'trvb': {'ed': 'suarez-de-triplici-virtute-1621', 'src': ('LAI', 'POT'), 'gold': False},
         'jbpb': {'ed': 'grotius-de-jure-belli-1646', 'src': ('LAI', 'POT'), 'gold': False}}
EDS = {'LEG': ('suarez-de-legibus-1612', 'Suárez, De legibus (1612)'),
       'DFI': ('suarez-defensio-fidei-1613', 'Suárez, Defensio fidei (1613)'),
       'TRV': ('suarez-de-triplici-virtute-1621', 'Suárez, De triplici virtute (1621)'),
       'JBP': ('grotius-de-jure-belli-1646', 'Grotius, De iure belli ac pacis (1646)'),
       'LAI': ('bellarmine-de-laicis-1620', 'Bellarmine, De laicis (1620)'),
       'POT': ('bellarmine-de-potestate-1610', 'Bellarmine, De potestate summi pontificis (1610)')}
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
