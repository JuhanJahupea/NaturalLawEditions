# psi06_export.py: copy the page transcription of the editio posthuma of De statu imperii Germanici (Berlin 1706; archive.org
# bub_gb_AksQ4N0BfhYC, Biblioteca Nazionale Centrale di Firenze, Google digitization) into the repository:
# work/pufendorf_statu/psi06/tr/PSI06/s*.json -> texts/pufendorf-de-statu-imperii-1706/PSI06.json (nle-transcription/1).
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
TID = 'pufendorf-de-statu-imperii-1706'
P = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(WORK, 'pufendorf_statu', 'psi06', 'tr', 'PSI06', 's*.json')))]
P.sort(key=lambda p: int(p['scan']))
pages = [{k: p[k] for k in ('scan', 'kind', 'page', 'head', 'margin', 'body', 'notes', 'catch', 'sig', 'notes_scan') if k in p} for p in P]
out = {'format': 'nle-transcription/1', 'text': TID, 'volume': 'PSI06',
       'scan': {'source': 'Internet Archive (Google Books digitization of a copy in the Biblioteca Nazionale Centrale di Firenze)',
                'item': 'bub_gb_AksQ4N0BfhYC', 'url': 'https://archive.org/details/bub_gb_AksQ4N0BfhYC',
                'images': 'https://archive.org/download/bub_gb_AksQ4N0BfhYC/page/n<scan>.jpg',
                'pages': len(pages), 'scans': [p['scan'] for p in pages],
                'note': 'scan = leaf number of the archive.org item (0-based, 265 leaves); front matter unnumbered to p. [3] (scan 22), pp. 4-8 on scans 23-27; '
                        'text p. 9 (scan 28) to p. 59 (scan 78), page = scan - 19; scans 79-80 repeat pp. 58-59 and are not transcribed; '
                        'p. 60 (scan 81) to p. 240 (scan 261), page = scan - 21. The gutter letters of scan 22 are supplied from the Naples copy, '
                        'archive.org bub_gb_isCqvsZmPLkC, leaf 22.'},
       'pages': pages}
d = os.path.join(ROOT, 'texts', TID); os.makedirs(d, exist_ok=True)
with open(os.path.join(d, 'PSI06.json'), 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(len(pages), 'pages ->', os.path.join(d, 'PSI06.json'))
