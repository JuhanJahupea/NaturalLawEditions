# pei_export.py: copy the PEI82 page files (work/pufendorf_einleitung/tr/PEI82/, the DTA text converted by pei_dta.py, checked
# against the images by CHECK_PROMPT_PEI82.md and VERIFY_PROMPT_PEI82.md, applied by pei_apply.py) into the repository:
# texts/pufendorf-einleitung-1682/PEI82.json, format nle-transcription/1 (docs/FORMAT.md). The text derives from the Deutsches
# Textarchiv's transcription and keeps its licence, CC BY-SA 4.0.
import os, json, glob
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TID = 'pufendorf-einleitung-1682'
SRC = os.path.join(ROOT, 'work', 'pufendorf_einleitung', 'tr', 'PEI82')
KEYS = ['scan', 'kind', 'page', 'head', 'margin', 'body', 'notes', 'catch', 'sig', 'notes_scan', 'checked']
pages = []
for f in sorted(glob.glob(os.path.join(SRC, 's*.json'))):
    p = json.load(open(f, encoding='utf-8'))
    pages.append({k: p[k] for k in KEYS if k in p})
out = {'format': 'nle-transcription/1', 'text': TID, 'volume': 'PEI82',
       'scan': {'source': 'Deutsches Textarchiv', 'item': 'pufendorf_einleitung_1682',
                'url': 'https://www.deutschestextarchiv.de/pufendorf_einleitung_1682',
                'images': 'https://www.deutschestextarchiv.de/media/images/pufendorf_einleitung_1682/pufendorf_einleitung_1682_<NNNN>_1600px.jpg',
                'copy': 'SLUB Dresden, Hist.univ.A.951-1', 'pages': len(pages),
                'note': 'scan = DTA image (facs) number; printed page = scan - 30 from scan 31 (p. 1) to 925 (p. 895)'},
       'source': {'text': 'Deutsches Textarchiv, pufendorf_einleitung_1682 (DTAID 20463, urn:nbn:de:kobv:b4-20463-5), TEI of '
                          '2025-02-28 in dta_kernkorpus_1600-1699_2026-02-10.zip; double-keyed transcription',
                  'licence': 'CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/), as the TEI header gives it',
                  'conversion': 'tools/transcription/pei_dta.py; second reading against the images by Claude Sonnet, decisions by '
                                'Claude Opus, applied by tools/transcription/pei_apply.py'},
       'pages': pages}
d = os.path.join(ROOT, 'texts', TID); os.makedirs(d, exist_ok=True)
with open(os.path.join(d, 'PEI82.json'), 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
print('PEI82: %d pages, %d checked -> texts/%s/PEI82.json' % (len(pages), sum(1 for p in pages if p.get('checked')), TID))
