# import_tr.py <text id> <SIGLUM>...: the reverse of export_tr.py. Writes the pages of texts/<text id>/<SIGLUM>.json to
# <WORK>/tr/<SIGLUM>/s<NNNN>.json, one file per scan, with "vol" set, so that corpus.py and the QC scripts run in a new
# container (work/ is not in git). Existing page files are left as they are.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
tid, vols = sys.argv[1], sys.argv[2:]
for vol in vols:
    d = json.load(open(os.path.join(ROOT, 'texts', tid, vol + '.json')))
    out = os.path.join(WORK, 'tr', vol); os.makedirs(out, exist_ok=True); n = 0
    for p in d['pages']:
        f = os.path.join(out, 's%04d.json' % p['scan'])
        if os.path.exists(f): continue
        json.dump({'vol': vol, **p}, open(f, 'w', encoding='utf-8'), ensure_ascii=False); n += 1
    print(vol, len(d['pages']), 'pages,', n, 'written')
