# jbp_open.py: writes editions/grotius-de-jure-belli-1646/provenance/open.json, the cases left open in version 1.1:
# the glosses whose note doubts the Greek, and the marks of doubt left in the transcription. Lists only; nothing is changed.
import json, re
ED = 'editions/grotius-de-jure-belli-1646/'
G = json.load(open(ED + 'layers/glosses.json'))['items']
T = json.load(open('texts/grotius-de-jure-belli-1646/JBP46.json'))['pages']
BAD = re.compile(r'transcri|corrupt|garbled|damaged|faulty|cut off|truncat|misprint|error', re.I)
greek = [{'gloss': g['id'], 'unit': g['unit'], 'part': g['at'][0][0], 'text': g['text'], 'note': g['note']}
         for g in G if BAD.search(g.get('note', ''))]
MARK = re.compile(r'\[[^\]\n]{0,40}\]')
doubt = []
for p in T:
    for field in ('body', 'notes', 'margin'):
        v = p.get(field) or ''
        if field != 'body':
            v = json.loads(v) if isinstance(v, str) and v.startswith('[') else v
            v = '\n'.join(x['text'] if isinstance(x, dict) else str(x) for x in v) if isinstance(v, list) else v
        for m in MARK.finditer(v):
            a, b = max(0, m.start() - 40), m.end() + 40
            doubt.append({'scan': p['scan'], 'page': p.get('page', ''), 'field': field, 'mark': m.group(),
                          'context': v[a:b].replace('\n', ' ')})
out = {'edition': 'grotius-de-jure-belli-1646', 'version': '1.1', 'date': '2026-12-09',
       'description': 'Cases left open. greek: glosses whose note says the Greek is corrupt or cut off, in the 1646 print or in the transcription; '
                      'the sense was taken from Grotius\'s Latin. doubt: marks of doubt the readers left in the transcription ("[?]", "[...]", "[word?]", "[Hebrew]", "[Greek]"); '
                      'scan: the page of the archive.org PDF bub_gb_9GTcjhD3wRgC. Neither list has been read again against the images.',
       'greek': greek, 'doubt': doubt}
json.dump(out, open(ED + 'provenance/open.json', 'w'), indent=1, ensure_ascii=False); open(ED + 'provenance/open.json', 'a').write('\n')
print('greek', len(greek), 'doubt', len(doubt), 'pages', len({d['scan'] for d in doubt}))
