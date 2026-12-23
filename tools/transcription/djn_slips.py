# djn_slips.py: the batch files for the reading of Pufendorf, De jure naturae et gentium (Amsterdam 1688) for slips of the transcription
# (a word split by a space, two words run together, a letter misread) and for the marks of doubt left in it ("[?]"). Usage:
# python3 -I tools/transcription/djn_slips.py
# Writes work/djng/slips/batch_NN.json, {"units": [{"id", "page", "text", "side"}]}, about 40,000 characters each, from
# editions/pufendorf-de-jure-naturae-1688/text.json (the title page and the Index capitum left out; "page" is the scan of the unit's
# first page). Each batch is read with tools/transcription/SLIPS_PROMPT_DJN.md; the answers go to work/djng/slips/out_NN.json, and the
# slips confirmed against the scans go to SETTLE in tools/transcription/djn_data.py.
import json, os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = os.path.join(WORK, 'djng', 'slips'); os.makedirs(OUT, exist_ok=True)
T = json.load(open(os.path.join(ROOT, 'editions', 'pufendorf-de-jure-naturae-1688', 'text.json'), encoding='utf-8'))
batches, cur, size, doubts = [], [], 0, 0
for u in T['units']:
    if u['kind'] in ('title', 'contents') or not u.get('text'): continue
    rec = {'id': u['id'], 'page': u['pages'][0]['scan'] if u.get('pages') else None, 'text': u['text']}
    if u.get('margin'): rec['side'] = u['margin']
    doubts += len(re.findall(r'\[[^\]]{0,12}\?\]', u['text'] + ' ' + (u.get('margin') or '')))
    n = len(u['text']) + len(u.get('margin') or '')
    if cur and size + n > 40000: batches.append(cur); cur, size = [], 0
    cur.append(rec); size += n
if cur: batches.append(cur)
for f in os.listdir(OUT):
    if f.startswith('batch_'): os.remove(os.path.join(OUT, f))
for i, b in enumerate(batches, 1):
    with open(os.path.join(OUT, 'batch_%02d.json' % i), 'w', encoding='utf-8') as f: json.dump({'units': b}, f, ensure_ascii=False, indent=0)
print(len(batches), 'batches', sum(len(b) for b in batches), 'units;', doubts, 'marks of doubt; largest', max(sum(len(u['text']) + len(u.get('side', '')) for u in b) for b in batches))
