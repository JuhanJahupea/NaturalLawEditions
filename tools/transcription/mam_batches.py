# Batch files for the slips reading of the Marcus Aurelius edition (tools/transcription/SLIPS_PROMPT_MAM.md).
# Usage: python3 tools/transcription/mam_batches.py work/aurelius
# Reads editions/aurelius-meditations-1742/text.json and writes work/aurelius/slips/batch_NN.json, {"units": [{"id", "text"}]}, about
# 40,000 characters a batch. Each translators' note follows the text of its unit on a line of its own: "[n0 *] text of the note".
# The title page is left out.
import json, os, sys
D = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = json.load(open(os.path.join(ROOT, 'editions', 'aurelius-meditations-1742', 'text.json'), encoding='utf-8'))['units']
OUT = os.path.join(D, 'slips'); os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.startswith('batch_'): os.remove(os.path.join(OUT, f))
batches = [[]]; size = 0
for u in T:
    if u['div'] == 'Tit': continue
    t = u['text'] + ''.join('\n[n%d %s] %s' % (k, n['mark'], n['text']) for k, n in enumerate(u.get('notes', [])))
    if size and size + len(t) > 40000: batches.append([]); size = 0
    batches[-1].append({'id': u['id'], 'text': t}); size += len(t)
for k, b in enumerate(batches, 1):
    with open(os.path.join(OUT, 'batch_%02d.json' % k), 'w', encoding='utf-8') as f: json.dump({'units': b}, f, ensure_ascii=False, indent=1)
print(len(batches), 'batches', [len(b) for b in batches], [sum(len(u['text']) for u in b) for b in batches])
