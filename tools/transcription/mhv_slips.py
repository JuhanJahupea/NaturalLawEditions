# mhv_slips.py: the batch files for the reading of Millar's Historical View for slips of the XML (a word split by a space, two
# words run together, a letter that leaves a non-word). Usage: python3 tools/transcription/mhv_slips.py
# Writes work/millar_view/slips/batch_NN.json, {"units": [{"id", "text", "notes": {"n0": ...}}]}, about 40,000 characters each, from
# editions/millar-historical-view-1803/text.json (title pages and contents left out). Each batch is read with
# tools/transcription/SLIPS_PROMPT_MHV.md; the answers go to work/millar_view/slips/out_NN.json, and the slips confirmed against the
# scans go to FIX in tools/transcription/mhv_data.py.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

ED = 'millar-historical-view-1803'
OUT = os.path.join(ROOT, 'work', 'millar_view', 'slips')
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']
os.makedirs(OUT, exist_ok=True)
batches, cur, size = [], [], 0
for u in T:
    if u['kind'] in ('title', 'contents'): continue
    rec = {'id': u['id'], 'text': u['text']}
    if u.get('notes'): rec['notes'] = {'n%d' % i: n['text'] for i, n in enumerate(u['notes'])}
    n = len(u['text']) + sum(len(x['text']) for x in u.get('notes', []))
    if cur and size + n > 40000: batches.append(cur); cur, size = [], 0
    cur.append(rec); size += n
if cur: batches.append(cur)
for i, b in enumerate(batches, 1):
    with open(os.path.join(OUT, 'batch_%02d.json' % i), 'w', encoding='utf-8') as f: json.dump({'units': b}, f, ensure_ascii=False, indent=0)
print(len(batches), 'batches', sum(len(b) for b in batches), 'units', [len(b) for b in batches][:5], '...')
