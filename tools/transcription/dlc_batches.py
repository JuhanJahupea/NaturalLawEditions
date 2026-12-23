# dlc_batches.py: the batch files of the slips reading of De Lolme's The Constitution of England (1784), from the built text
# (editions/delolme-constitution-1784/text.json). Each batch holds whole units, about 40,000 characters: {"units": [{"id", "text"}]},
# the unit's notes appended after a blank line as "[n0] …", "[n1] …". The prompt is tools/transcription/SLIPS_PROMPT_DLC.md.
# Usage: python3 tools/transcription/dlc_batches.py work/delolme
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = sys.argv[1]; OUT = os.path.join(D, 'slips'); os.makedirs(OUT, exist_ok=True)
SIZE = 40000
T = json.load(open(os.path.join(ROOT, 'editions', 'delolme-constitution-1784', 'text.json'), encoding='utf-8'))['units']
batches, cur, n = [], [], 0
for u in T:
    t = u['text'] + ''.join('\n\n[n%d] %s' % (i, x['text']) for i, x in enumerate(u.get('notes', [])))
    if cur and n + len(t) > SIZE: batches.append(cur); cur, n = [], 0
    cur.append({'id': u['id'], 'text': t}); n += len(t)
if cur: batches.append(cur)
for f in os.listdir(OUT):
    if f.startswith('batch_'): os.remove(os.path.join(OUT, f))
for k, b in enumerate(batches, 1):
    with open(os.path.join(OUT, 'batch_%02d.json' % k), 'w', encoding='utf-8') as f: json.dump({'units': b}, f, ensure_ascii=False, indent=1)
print(len(batches), 'batches', [(len(b), sum(len(x['text']) for x in b)) for b in batches])
