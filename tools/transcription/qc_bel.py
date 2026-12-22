# qc_bel.py [LAI20|POT10]: checks of the transcription of Bellarmine, De laicis (Paris 1620; LAI20, scans 270-295) and the
# Tractatus de potestate summi pontificis (Rome 1610; POT10, scans 3-284): every scan has a file; page (POT10) or column
# (LAI20) numbers in sequence; the chapter markers in order; the other markers; catchwords against the next page's first word;
# the marks of doubt. The OCR check: qc_shingle.py LAI20 POT10.
import os, json, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
SCANS = {'LAI20': range(270, 296), 'POT10': range(3, 285)}
for vol in (sys.argv[1:] or ['LAI20', 'POT10']):
    d = WORK + '/tr/' + vol
    P = [json.load(open(d + '/s%04d.json' % s)) for s in SCANS[vol] if os.path.exists(d + '/s%04d.json' % s)]
    print('==', vol, len(P), 'page files;', dict(collections.Counter(p['kind'] for p in P)))
    print('missing scans', [s for s in SCANS[vol] if not os.path.exists(d + '/s%04d.json' % s)])
    if vol == 'LAI20':
        nums = [(p['scan'], int(x)) for p in P for x in re.findall(r'\d+', p.get('page') or '')]
    else:
        nums = [(p['scan'], int(p['page'])) for p in P if re.fullmatch(r'\d+', p.get('page') or '')]
    print('number breaks (scan, number, previous):', [(s, n, m) for (r, m), (s, n) in zip(nums, nums[1:]) if n != m + 1])
    marks = [(m, p['scan']) for p in P for m in re.findall(r'<<([^<>]+)>>', p.get('body', '')) if m != 'P']
    caps = [(int(m[4:]), s) for m, s in marks if m.startswith('CAP ')]
    print('chapters:', len(caps), 'last', caps[-1][0] if caps else None, '; out of order:', [x for j, x in enumerate(caps) if x[0] != j + 1][:8])
    print('other markers:', [(m, s) for m, s in marks if not m.startswith('CAP ')])
    cw = []
    for a, b in zip(P, P[1:]):
        c = re.sub(r'<[^>]+>', '', a.get('catch') or '').strip()
        if not c or b['kind'] in ('blank', 'other'): continue
        nb = re.sub(r'<<[^>]+>>|<[^>]+>|[\W_\d]', '', b.get('body', '')).replace('ſ', 's').lower()
        cc = re.sub(r'[\W_\d]', '', c).replace('ſ', 's').lower()
        if nb and not nb.startswith(cc): cw.append((a['scan'], c, b.get('body', '')[:24]))
    print('catchwords that differ from the next first word:', len(cw), cw[:20])
    print('doubts [?]/[...]/[word?]:', sum(len(re.findall(r'\[\?\]|\[\.\.\.\]|\[[^\]]+\?\]', p.get('body', ''))) for p in P))
    print('notes_scan:', len([p for p in P if p.get('notes_scan')]))
