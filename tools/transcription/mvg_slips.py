# mvg_slips.py: the batch files for the reading of the four Mackintosh editions for slips of the XML (a word split by a space, two
# words run together, a letter that leaves a non-word). Usage: python3 tools/transcription/mvg_slips.py
# Writes work/mackintosh/<key>/slips/batch_NN.json (key vg, lp, ds, sf), {"units": [{"id", "text", "notes": {"n0": ...}}]}, about
# 40,000 characters each, from editions/<id>/text.json (title pages left out). Each batch is read with
# tools/transcription/SLIPS_PROMPT_MVG.md; the answers go to work/mackintosh/<key>/slips/out_NN.json, and the slips confirmed
# against the scans go to FIX in tools/transcription/mvg_data.py.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

EDS = {'vg': 'mackintosh-vindiciae-1791', 'lp': 'mackintosh-letter-pitt-1792', 'ds': 'mackintosh-discourse-1799',
       'sf': 'mackintosh-state-of-france-1815'}
for key, ed in EDS.items():
    out = os.path.join(ROOT, 'work', 'mackintosh', key, 'slips')
    T = json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.startswith('batch_'): os.remove(os.path.join(out, f))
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
        with open(os.path.join(out, 'batch_%02d.json' % i), 'w', encoding='utf-8') as f: json.dump({'units': b}, f, ensure_ascii=False, indent=0)
    print(key, ed, len(batches), 'batches', sum(len(b) for b in batches), 'units',
          [sum(len(r['text']) + sum(len(v) for v in r.get('notes', {}).values()) for r in b) for b in batches])
