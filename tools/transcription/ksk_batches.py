# Batches for the reading of Kames's Sketches (1788) for slips of the transcription (tools/transcription/SLIPS_PROMPT_KSK.md).
# Usage: python3 tools/transcription/ksk_batches.py  ->  work/kames_sketches/slips/batch_NN.json ({"units": [{"id", "text"}]})
# The text of each unit with a new line at each line break of the print (the paragraph offsets of text.json), then a blank line and
# the notes, each as "[n0] ...". About 40,000 characters a batch; the title pages and the contents are left out.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'kames-sketches-1788'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']


def lines(t, para):
    cut = [0] + sorted(para or []) + [len(t)]
    return '\n'.join(t[a:b] for a, b in zip(cut, cut[1:]))


out = os.path.join(WORK, 'kames_sketches', 'slips'); os.makedirs(out, exist_ok=True)
for f in os.listdir(out):
    if f.startswith('batch_'): os.remove(os.path.join(out, f))
batches, cur, size = [], [], 0
for u in T:
    if u['div'].startswith('Tit') or u['div'] == 'Cn': continue
    x = lines(u['text'], u.get('para'))
    if u.get('notes'): x += '\n\n' + '\n'.join('[n%d] %s' % (k, lines(n['text'], n.get('para')).replace('\n', ' / ')) for k, n in enumerate(u['notes']))
    if cur and size + len(x) > 40000: batches.append(cur); cur, size = [], 0
    cur.append({'id': u['id'], 'text': x}); size += len(x)
if cur: batches.append(cur)
for k, b in enumerate(batches, 1):
    with open(os.path.join(out, 'batch_%02d.json' % k), 'w', encoding='utf-8') as f: json.dump({'units': b}, f, ensure_ascii=False, indent=1)
print(len(batches), 'batches', sum(len(b) for b in batches), 'units', sum(len(u['text']) for b in batches for u in b), 'characters')
