# djn_export.py: copy the page transcription of Pufendorf, De jure naturae et gentium libri octo (Amsterdam 1688; Carnegie facsimile,
# DLI scan in.ernet.dli.2015.88506) into the repository: work/djng/tr/DJN88/s*.json -> texts/pufendorf-de-jure-naturae-1688/DJN88.json
# (nle-transcription/1).
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
TID = 'pufendorf-de-jure-naturae-1688'
P = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(WORK, 'djng', 'tr', 'DJN88', 's*.json')))]
P.sort(key=lambda p: int(p['scan']))
pages = [{k: p[k] for k in ('scan', 'kind', 'page', 'head', 'margin', 'body', 'notes', 'catch', 'sig', 'notes_scan', 'checked') if k in p} for p in P]
out = {'format': 'nle-transcription/1', 'text': TID, 'volume': 'DJN88',
       'scan': {'source': 'Digital Library of India, at archive.org', 'item': 'in.ernet.dli.2015.88506',
                'url': 'https://archive.org/details/in.ernet.dli.2015.88506',
                'images': 'https://archive.org/details/in.ernet.dli.2015.88506/page/n<scan>/mode/1up',
                'copy': 'Classics of International Law (Carnegie Institution, Oxford 1934), vol. 1: photographic reproduction of the edition of Amsterdam 1688; Kansas City Public Library copy',
                'pages': len(pages), 'scans': [p['scan'] for p in pages],
                'note': 'scan = leaf of the archive.org item (1090 leaves); printed page = scan - 81 from scan 82 (p. 1) to 1011 (p. 930); scans 74-81 are the front matter of 1688 (title, blank, the prefaces of 1684 and 1672)'},
       'pages': pages}
d = os.path.join(ROOT, 'texts', TID); os.makedirs(d, exist_ok=True)
with open(os.path.join(d, 'DJN88.json'), 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(len(pages), 'pages ->', os.path.join(d, 'DJN88.json'))
