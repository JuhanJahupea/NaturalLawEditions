# tho_segments.py: the source segments of the Thomasius reuse pass (tools/transcription/tho_shared.py, tho_merge.py); a row's seg indexes the list.
#  - segments(srcs): Cicero and Seneca (work/latlib/segments.json), then the editions of the collection named in srcs, in the order
#    of EDS. The default is the first pass (2026-12-15): CIC, SEN, OFF, ELE, JBP. The pass against De jure naturae (2026-12-29)
#    takes CIC, SEN and DJN: a DJN row gives way to a classical row on the same words, and the rarity of a 4-gram is counted
#    without De officio, which abridges De jure naturae.
import os, json
from paths import ROOT, WORK
EDS = {'OFF': ('pufendorf-de-officio-1673', 'Pufendorf, De officio hominis et civis (1673)'),
       'ELE': ('pufendorf-elementorum-1672', 'Pufendorf, Elementorum jurisprudentiae universalis libri II (1672)'),
       'JBP': ('grotius-de-jure-belli-1646', 'Grotius, De iure belli ac pacis (1646)'),
       'DJN': ('pufendorf-de-jure-naturae-1688', 'Pufendorf, De jure naturae et gentium (1688)')}
FIRST = ('CIC', 'SEN', 'OFF', 'ELE', 'JBP')
def segments(srcs=FIRST):
    """The source segments; tho_merge.py builds the same list (a row's seg indexes it)."""
    seg = [s for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'))) if s['src'] in ('CIC', 'SEN') and s['src'] in srcs]
    for src, (ed, work) in EDS.items():
        if src not in srcs: continue
        for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
            if u.get('text') and u.get('kind') != 'heading':
                seg.append({'src': src, 'work': work, 'locus': u['id'], 'unit': u['id'], 'url': '', 'text': u['text']})
            for k, n in enumerate(u.get('notes', [])):
                seg.append({'src': src, 'work': work, 'locus': u['id'] + ' note', 'unit': u['id'], 'note': k, 'url': '', 'text': n['text']})
    return seg
