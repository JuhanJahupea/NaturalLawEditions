# qc_hutlat.py [VOL ...]: checks of the transcription of Hutcheson's Latin textbooks (LOG78, MET44, SOC56; prompt
# TRANSCRIBE_PROMPT_HUTLAT.md): every scan has a file; printed pages in sequence (scan - page constant between breaks);
# the opening markers; <<PARS n>> and <<CAP n>> in order; <<COLS>>/<<COL2>>/<<COLEND>> balanced; catchwords against the next
# page's first word; side notes, footnotes, marks of doubt. The OCR check: qc_shingle.py LOG78 MET44 SOC56.
import os, json, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
N = {'LOG78': 109, 'MET44': 132, 'SOC56': 41}
OPEN = {'LOG78': ['DISS', 'LOGICA'], 'MET44': ['ARGUMENTA', 'ERRATA', 'TEXTUS'], 'SOC56': ['ORATIO']}
def pages(vol):
    return [json.load(open(WORK + '/tr/%s/s%04d.json' % (vol, s))) for s in range(1, N[vol] + 1) if os.path.exists(WORK + '/tr/%s/s%04d.json' % (vol, s))]
def check(vol):
    P = pages(vol); print('==', vol, len(P), 'page files;', dict(collections.Counter(p['kind'] for p in P)))
    print('missing scans', [s for s in range(1, N[vol] + 1) if not os.path.exists(WORK + '/tr/%s/s%04d.json' % (vol, s))])
    runs = []
    for p in P:
        if not re.fullmatch(r'\d+', p.get('page') or ''): continue
        d = p['scan'] - int(p['page'])
        if not runs or runs[-1][0] != d: runs.append([d, p['scan'], p['scan']])
        else: runs[-1][2] = p['scan']
    print('scan - page (offset, first scan, last scan):', runs)
    nums = collections.Counter(p['page'] for p in P if p.get('page'))
    print('repeated page numbers:', [n for n, c in nums.items() if c > 1])
    marks = [(m.group(1), p['scan']) for p in P for m in re.finditer(r'<<([A-Z]+)>>', p.get('body', '')) if m.group(1) not in ('P', 'H', 'COLS', 'COL2', 'COLEND')]
    print('opening markers:', marks, '' if [m for m, s in marks] == OPEN[vol] else '(expected %s)' % OPEN[vol])
    st = [(m.group(1), int(m.group(2)), p['scan']) for p in P for m in re.finditer(r'<<(PARS|CAP) (\d+)>>', p.get('body', ''))]
    print('parts and chapters:', ' '.join('%s%d@%d' % (k[0], n, s) for k, n, s in st))
    bad = []
    for p in P:
        seq = re.findall(r'<<(COLS|COL2|COLEND)>>', p.get('body', ''))
        if ''.join(x[3:] or 'S' for x in seq).replace('S2END', '') : bad.append((p['scan'], seq))
    print('column markers out of order:', bad)
    nh = [(p['scan']) for p in P for m in re.finditer(r'<<(?:PARS|CAP) \d+>>\n(?!<<H>>)', p.get('body', ''))]
    print('PARS/CAP not followed by <<H>>:', nh)
    cw = []
    for a, b in zip(P, P[1:]):
        c = re.sub(r'<[^>]+>', '', a.get('catch') or '').strip()
        if not c or b['kind'] in ('blank', 'other', 'ads'): continue
        nb = re.sub(r'<<[^>]+>>|<[^>]+>|[\W_“”«]', '', b.get('body', '')).replace('ſ', 's').lower()
        cc = re.sub(r'[\W_]', '', c).replace('ſ', 's').lower()
        if nb and not nb.startswith(cc): cw.append((a['scan'], c, re.sub(r'<<[^>]+>>\n', '', b.get('body', ''))[:20]))
    print('catchwords that differ from the next first word:', len(cw), cw[:30])
    print('margin notes', sum(len(p.get('margin', [])) for p in P), '; footnotes', sum(len(p.get('notes', [])) for p in P),
          '; doubts [?]/[...]/[word?]:', [(p['scan'], len(re.findall(r'\[\?\]|\[\.\.\.\]|\[[^\]]+\?\]', p.get('body', '')))) for p in P if re.search(r'\[\?\]|\[\.\.\.\]|\[[^\]]+\?\]', p.get('body', ''))])
    print('notes_scan:', [(p['scan'], p['notes_scan'][:90]) for p in P if p.get('notes_scan')][:60])
if __name__ == '__main__':
    for v in sys.argv[1:] or list(N): check(v)
