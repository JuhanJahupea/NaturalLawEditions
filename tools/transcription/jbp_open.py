# jbp_open.py [heineccius-elementa-1738 | cumberland-de-legibus-1672]: writes editions/<edition>/provenance/open.json, the cases left open: the glosses whose
# note doubts the Greek, and the marks of doubt left in the transcription. Lists only; nothing is changed. Default: Grotius 1646.
import json, re, sys
EID = sys.argv[1] if len(sys.argv) > 1 else 'grotius-de-jure-belli-1646'
C = {'grotius-de-jure-belli-1646': ('1.1', ['JBP46'], "Grotius's", '1646', 'bub_gb_9GTcjhD3wRgC'),
     'heineccius-elementa-1738': ('1.1', ['HEI38', 'HEI38N'], "Heineccius's", '1738', 'gottlheineccii00hein (HEI38) or bub_gb_QeiUgZDCT_4C (HEI38N)'),
     'cumberland-de-legibus-1672': ('1.4', ['CUM72', 'CUM72M', 'MAX27'], "Cumberland's", '1672',
                                    'delegibusnaturae00cumb (CUM72), delegibusnatura00cumbgoog (CUM72M) or treatiseoflawsof00cumbuoft (MAX27, Maxwell 1727)')}[EID]
DATE = {'cumberland-de-legibus-1672': '2026-12-28'}.get(EID, '2026-12-09')
# glosses whose Greek has been read on the page images: no longer open (Cumberland, 2026-12-28: g30 and g48 on two copies, the print
# sound and the transcription right; g67 "χῆμα", a misprint of 1672, confirmed on the scan in version 1.1)
CHECKED = {'cumberland-de-legibus-1672': {'g30', 'g48', 'g67'}}.get(EID, set())
ED = 'editions/%s/' % EID
G = json.load(open(ED + 'layers/glosses.json'))['items']
# repeated scans count for Grotius, as in version 1.1 of its list; the volume is named where there are two
T = [dict(p, vol=v) for v in C[1] for p in json.load(open('texts/%s/%s.json' % (EID, v)))['pages'] if EID == 'grotius-de-jure-belli-1646' or not p.get('repeat_of')]
BAD = re.compile(r'transcri|corrupt|garbled|damaged|faulty|cut off|truncat|misprint|error', re.I)
greek = [{'gloss': g['id'], 'unit': g['unit'], 'part': g['at'][0][0], 'text': g['text'], 'note': g['note']}
         for g in G if BAD.search(g.get('note', '')) and g['id'] not in CHECKED]
MARK = re.compile(r'\[[^\]\n]{0,40}\]')
if EID == 'cumberland-de-legibus-1672': MARK = re.compile(r'\[(?:[^\]\n]{0,40}\?|\.\.\.|Hebrew|Greek)\]')   # the 1672 print has square brackets of its own
doubt = []
for p in T:
    for field in ('body', 'notes', 'margin'):
        v = p.get(field) or ''
        if field != 'body':
            v = json.loads(v) if isinstance(v, str) and v.startswith('[') else v
            v = '\n'.join(x['text'] if isinstance(x, dict) else str(x) for x in v) if isinstance(v, list) else v
        for m in MARK.finditer(v):
            a, b = max(0, m.start() - 40), m.end() + 40
            doubt.append(({'vol': p['vol']} if len(C[1]) > 1 else {}) | {'scan': p['scan'], 'page': p.get('page', ''), 'field': field, 'mark': m.group(),
                          'context': v[a:b].replace('\n', ' ')})
out = {'edition': EID, 'version': C[0], 'date': DATE,
       'description': 'Cases left open. greek: glosses whose note says the Greek is corrupt or cut off, in the %s print or in the transcription; '
                      'the sense was taken from %s Latin. doubt: marks of doubt the readers left in the transcription ("[?]", "[...]", "[word?]", "[Hebrew]", "[Greek]"); '
                      'scan: the page of the archive.org PDF %s. Neither list has been read again against the images.' % (C[3], C[2], C[4]),
       'greek': greek, 'doubt': doubt}
if EID == 'cumberland-de-legibus-1672':
    out['description'] = out['description'].replace(' Neither list has been read again against the images.', '') + (
        ' Both lists were read again on full-resolution page images on 2026-12-28 (tools/transcription/cum_doubt_batch.py): the three '
        'Greek glosses are checked and left the list; the marks left are places the print has lost: the errata of 1672 (a letter that '
        'did not print, in two copies) and a tear across the leaf of pp. 155-156 in the only open copy of Maxwell.')
json.dump(out, open(ED + 'provenance/open.json', 'w'), indent=1, ensure_ascii=False); open(ED + 'provenance/open.json', 'a').write('\n')
print('greek', len(greek), 'doubt', len(doubt), 'pages', len({d['scan'] for d in doubt}))
