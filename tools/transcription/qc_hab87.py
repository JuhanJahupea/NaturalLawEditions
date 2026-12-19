# qc_hab87.py: checks of the transcription of Pufendorf, De habitu religionis (Bremen 1687; HAB87): every scan has a file
# (5, 7-244); printed pages 1-224 once each, page = scan - 20; the markers DEDICATIO, EPITOME, TEXTUS, APPENDIX once each;
# the § markers 1-54 once each and in order; catchwords against the next page's first word. The OCR check: qc_shingle.py HAB87.
import os, json, glob, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
SCANS = [5] + list(range(7, 245))
def pages(): return [json.load(open(WORK + '/tr/HAB87/s%04d.json' % s)) for s in SCANS if os.path.exists(WORK + '/tr/HAB87/s%04d.json' % s)]
if __name__ == '__main__':
    P = pages(); print(len(P), 'page files;', dict(collections.Counter(p['kind'] for p in P)))
    print('missing scans', [s for s in SCANS if not os.path.exists(WORK + '/tr/HAB87/s%04d.json' % s)])
    off = [(p['scan'], p['page']) for p in P if p['scan'] >= 21 and p.get('page') != str(p['scan'] - 20)]
    print('page numbers other than scan - 20 (scans 21-244):', off)
    nums = collections.Counter(p['page'] for p in P if p.get('page'))
    print('repeated page numbers:', [n for n, c in nums.items() if c > 1])
    marks = [(m.group(1), p['scan']) for p in P for m in re.finditer(r'<<([A-Z]+)>>', p.get('body', ''))]
    print('markers:', marks)
    secs = [(int(m.group(1)), p['scan']) for p in P for m in re.finditer(r'<<§ (\d+)>>', p.get('body', ''))]
    ns = [n for n, s in secs]
    print(len(ns), '§ markers; not 1-54 in order:', [x for k, x in enumerate(secs) if x[0] != k + 1][:10], 'missing', sorted(set(range(1, 55)) - set(ns)))
    cw = []
    for a, b in zip(P, P[1:]):
        c = re.sub(r'<[^>]+>', '', a.get('catch') or '').strip()
        if not c or b['kind'] in ('blank', 'other'): continue
        nb = re.sub(r'<<[^>]+>>|<[^>]+>|[\W_“]', '', b.get('body', '')).replace('ſ', 's').lower()
        cc = re.sub(r'[\W_]', '', c).replace('ſ', 's').lower()
        if nb and not nb.startswith(cc): cw.append((a['scan'], c, b.get('body', '')[:20]))
    print('catchwords that differ from the next first word:', len(cw), cw[:30])
    print('margin notes', sum(len(p.get('margin', [])) for p in P), '; doubts [?]/[...]:', sum(len(re.findall(r'\[\?\]|\[\.\.\.\]|\[[^\]]+\?\]', p.get('body', ''))) for p in P))
    print('notes_scan:', [(p['scan'], p['notes_scan'][:80]) for p in P if p.get('notes_scan')][:40])
