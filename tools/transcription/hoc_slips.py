# hoc_slips.py: the batch files for the reading of the four editions of Hutcheson's occasional writings (tools/transcription/hoc_common.py)
# for slips of the transcription (a word split by a space, two words run together, a letter misread). Usage:
# python3 tools/transcription/hoc_slips.py
# Writes work/hutcheson_occasional/slips/batch_NN.json, {"units": [{"id", "text", "notes": {"n0": ...}}]}, about 40,000 characters each,
# from editions/<id>/text.json (title pages left out). A unit id is "<key>:<unit>" (key: lau, fab, bur, pat). Each batch is read with
# tools/transcription/SLIPS_PROMPT_HOC.md; the answers go to work/hutcheson_occasional/slips/out_NN.json, and the slips confirmed against
# the scans go to SETTLE in tools/transcription/hoc_data.py.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hoc_common import ROOT, W, EDS

OUT = os.path.join(W, 'slips')
os.makedirs(OUT, exist_ok=True)
batches, cur, size = [], [], 0
for ed, e in EDS.items():
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']:
        if u['div'] == 'Tit': continue
        rec = {'id': '%s:%s' % (e['key'], u['id']), 'text': u['text']}
        notes = {'n%d' % i: n['text'] for i, n in enumerate(u.get('notes', []))}
        if notes: rec['notes'] = notes
        n = len(u['text']) + sum(len(x) for x in notes.values())
        if cur and size + n > 40000: batches.append(cur); cur, size = [], 0
        cur.append(rec); size += n
if cur: batches.append(cur)
for f in os.listdir(OUT):
    if f.startswith('batch_'): os.remove(os.path.join(OUT, f))
for i, b in enumerate(batches, 1):
    with open(os.path.join(OUT, 'batch_%02d.json' % i), 'w', encoding='utf-8') as f: json.dump({'units': b}, f, ensure_ascii=False, indent=0)
print(len(batches), 'batches', sum(len(b) for b in batches), 'units', [len(b) for b in batches],
      [sum(len(u['text']) + sum(len(x) for x in u.get('notes', {}).values()) for u in b) for b in batches])
