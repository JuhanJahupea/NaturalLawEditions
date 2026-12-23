# psi_export.py: copy the page transcription of De statu imperii Germanici (1667, Staatsbibliothek zu Berlin PPN575569220) into the
# repository: work/pufendorf_statu/tr/PSI67/s*.json -> texts/pufendorf-de-statu-imperii-1667/PSI67.json (nle-transcription/1).
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
TID = 'pufendorf-de-statu-imperii-1667'
P = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(WORK, 'pufendorf_statu', 'tr', 'PSI67', 's*.json')))]
P.sort(key=lambda p: int(p['scan']))
pages = [{k: p[k] for k in ('scan', 'kind', 'page', 'head', 'margin', 'body', 'notes', 'catch', 'sig', 'notes_scan') if k in p} for p in P]
out = {'format': 'nle-transcription/1', 'text': TID, 'volume': 'PSI67',
       'scan': {'source': 'Staatsbibliothek zu Berlin', 'item': 'PPN575569220', 'url': 'https://digital.staatsbibliothek-berlin.de/werkansicht/?PPN=PPN575569220',
                'images': 'https://content.staatsbibliothek-berlin.de/dc/575569220-<8-digit scan>/full/max/0/default.jpg',
                'pages': len(pages), 'scans': [p['scan'] for p in pages],
                'note': 'scan = image number of the SBB digitization (METS PHYS_<scan>, 271 images); printed page = scan - 30 from scan 31 (p. 1) to 264 (p. 234); scan 192 is printed "168" (p. 162)'},
       'pages': pages}
d = os.path.join(ROOT, 'texts', TID); os.makedirs(d, exist_ok=True)
with open(os.path.join(d, 'PSI67.json'), 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(len(pages), 'pages ->', os.path.join(d, 'PSI67.json'))
