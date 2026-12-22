# praedae_segments.py: the source segments of the reuse passes of De jure praedae, Mare liberum and De iure belli ac pacis against
# them (tools/transcription/praedae_shared.py, praedae_merge.py), and of De veritate religionis christianae (1724; base ver); a
# row's seg indexes the list.
import os, json
from paths import ROOT, WORK
BASES = {'djp': {'ed': 'grotius-de-jure-praedae-1605', 'src': ('CIC', 'SEN', 'DIG', 'INST', 'COD'), 'gold': True},
         'ml': {'ed': 'grotius-mare-liberum-1609', 'src': ('DJP', 'CIC', 'SEN', 'DIG', 'INST', 'COD'), 'gold': True},
         'jbp': {'ed': 'grotius-de-jure-belli-1646', 'src': ('DJP', 'ML'), 'gold': False},
         'ver': {'ed': 'grotius-de-veritate-1724', 'src': ('JBP', 'DJP', 'CIC', 'SEN'), 'gold': True}}
EDS = {'DJP': ('grotius-de-jure-praedae-1605', 'Grotius, De jure praedae commentarius (1604-1605)'),
       'ML': ('grotius-mare-liberum-1609', 'Grotius, Mare liberum (1609)'),
       'JBP': ('grotius-de-jure-belli-1646', 'Grotius, De iure belli ac pacis (1646)')}
def segments(base):
    want = BASES[base]['src']; seg = []
    if 'CIC' in want or 'SEN' in want:
        seg += [s for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'))) if s['src'] in want]
    if 'DIG' in want:
        seg += [s for s in json.load(open(os.path.join(WORK, 'latlib', 'justinian.json'))) if s['src'] in want]
    for src in ('DJP', 'ML', 'JBP'):
        if src not in want: continue
        ed, work = EDS[src]
        for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
            if u.get('text') and u.get('kind') not in ('heading', 'title', 'contents'):
                seg.append({'src': src, 'work': work, 'locus': u['id'], 'unit': u['id'], 'url': '', 'text': u['text']})
            for k, n in enumerate(u.get('notes', [])):
                seg.append({'src': src, 'work': work, 'locus': u['id'] + ' note', 'unit': u['id'], 'note': k, 'url': '', 'text': n['text']})
    return seg
