# hut_segments.py: the source segments of the Hutcheson reuse pass (tools/transcription/hut_shared.py, hut_merge.py); a row's seg indexes the list.
import os, json
from paths import ROOT, WORK
def segments():
    """The source segments; hut_merge.py builds the same list (a row's seg indexes it)."""
    seg = [s for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'))) if s['src'] in ('CIC', 'SEN')]
    eds = {'CAR': ('carmichael-supplementa-1724', "Carmichael, Supplementa et observationes ad Puffendorfii De officio (1724)"),
           'OFF': ('pufendorf-de-officio-1673', 'Pufendorf, De officio hominis et civis (1673)'),
           'JBP': ('grotius-de-jure-belli-1646', 'Grotius, De iure belli ac pacis (1646)'),
           'CUM': ('cumberland-de-legibus-1672', 'Cumberland, De legibus naturae (1672)')}
    for src, (ed, work) in eds.items():
        for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
            # Carmichael's own words: his preface, the Supplementa, the Appendix and the observations; Pufendorf's text is OFF
            own_text = src != 'CAR' or u['div'] in ('Ded', 'Praef', 'S1', 'S2', 'S3', 'S4', 'App')
            if u.get('text') and u.get('kind') != 'heading' and own_text:
                seg.append({'src': src, 'work': work, 'locus': u['id'], 'unit': u['id'], 'url': '', 'text': u['text']})
            for k, n in enumerate(u.get('notes', [])):
                seg.append({'src': src, 'work': work, 'locus': (('%s, observation %s' % (u['id'], n['mark'])).strip() if src == 'CAR' else u['id'] + ' note'), 'unit': u['id'], 'note': k, 'url': '', 'text': n['text']})
    return seg
