# tho_segments.py: the source segments of the Thomasius reuse pass (tools/transcription/tho_shared.py, tho_merge.py); a row's seg indexes the list.
import os, json
from paths import ROOT, WORK
def segments():
    """The source segments; tho_merge.py builds the same list (a row's seg indexes it)."""
    seg = [s for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'))) if s['src'] in ('CIC', 'SEN')]
    eds = {'OFF': ('pufendorf-de-officio-1673', 'Pufendorf, De officio hominis et civis (1673)'),
           'ELE': ('pufendorf-elementorum-1672', 'Pufendorf, Elementorum jurisprudentiae universalis libri II (1672)'),
           'JBP': ('grotius-de-jure-belli-1646', 'Grotius, De iure belli ac pacis (1646)')}
    for src, (ed, work) in eds.items():
        for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
            if u.get('text') and u.get('kind') != 'heading':
                seg.append({'src': src, 'work': work, 'locus': u['id'], 'unit': u['id'], 'url': '', 'text': u['text']})
            for k, n in enumerate(u.get('notes', [])):
                seg.append({'src': src, 'work': work, 'locus': u['id'] + ' note', 'unit': u['id'], 'note': k, 'url': '', 'text': n['text']})
    return seg
