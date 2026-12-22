# qc_bay.py [BAY86A|BAY86B|BAY87|BAY88]: checks of the transcription of Bayle, Commentaire philosophique (1686-1688): every
# scan has a file; page numbers in sequence (arabic and roman apart); the chapter and extract markers in order; the other
# markers; note calls against notes; catchwords against the next page's first word; the marks of doubt. The OCR check:
# qc_shingle.py BAY86A BAY86B BAY87 BAY88.
import os, json, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
SCANS = {'BAY86A': range(3, 297), 'BAY86B': range(7, 405), 'BAY87': range(7, 281), 'BAY88': range(5, 473)}
ROM = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100}
def rom(s):
    s = s.lower().replace('j', 'i'); v = [ROM.get(c, 0) for c in s]
    return sum(-a if a < b else a for a, b in zip(v, v[1:] + [0])) if s and all(v) else None
for vol in (sys.argv[1:] or list(SCANS)):
    d = WORK + '/tr/' + vol
    P = [json.load(open(d + '/s%04d.json' % s)) for s in SCANS[vol] if os.path.exists(d + '/s%04d.json' % s)]
    print('==', vol, len(P), 'page files;', dict(collections.Counter(p['kind'] for p in P)))
    print('missing scans', [s for s in SCANS[vol] if not os.path.exists(d + '/s%04d.json' % s)])
    for name, conv in (('arabic', lambda x: int(x) if re.fullmatch(r'\d+', x) else None), ('roman', rom)):
        nums = [(p['scan'], conv(p.get('page') or '')) for p in P if p['kind'] != 'table']
        nums = [x for x in nums if x[1] is not None]
        print(name, 'pages', nums[0][1] if nums else None, '-', nums[-1][1] if nums else None, 'breaks (scan, number, previous):',
              [(s, n, m) for (r, m), (s, n) in zip(nums, nums[1:]) if n != m + 1 and s != r + 0][:20])
    marks = [(m, p['scan']) for p in P for m in re.findall(r'<<([^<>]+)>>', p.get('body', '')) if m != 'P']
    for key in ('CHAP', 'AUG'):
        caps = [(int(m.split()[1]), s) for m, s in marks if m.startswith(key + ' ') and m.split()[1].isdigit()]
        if caps: print(key, len(caps), 'last', caps[-1][0], '; out of order:', [x for j, x in enumerate(caps) if j and x[0] != caps[j - 1][0] + 1][:8])
    print('other markers:', [(m, s) for m, s in marks if not m.startswith(('CHAP ', 'AUG ', 'H', 'REPONSE'))][:40])
    print('REPONSE', sum(1 for m, s in marks if m == 'REPONSE'), 'H', sum(1 for m, s in marks if m == 'H'))
    bad = []
    for p in P:
        calls = re.findall(r'\[\^([^\]]+)\]', p.get('body', '')); notes = [n['mark'] for n in p.get('notes', []) if n.get('mark') != 'cont']
        if sorted(calls) != sorted(notes): bad.append((p['scan'], calls, notes))
    print('pages whose calls and notes differ:', len(bad), bad[:12])
    cw = []
    for a, b in zip(P, P[1:]):
        c = re.sub(r'<[^>]+>', '', a.get('catch') or '').strip()
        if not c or b['kind'] in ('blank', 'other', 'title'): continue
        nb = re.sub(r'<<[^>]+>>|<[^>]+>|\[\^[^\]]*\]|[\W_\d]', '', b.get('body', '')).replace('ſ', 's').lower()
        cc = re.sub(r'[\W_\d]', '', c).replace('ſ', 's').lower()
        if nb and not nb.startswith(cc): cw.append((a['scan'], c, b.get('body', '')[:24]))
    print('catchwords that differ from the next first word:', len(cw), cw[:20])
    print('doubts [?]/[...]/[word?]:', sum(len(re.findall(r'\[\?\]|\[\.\.\.\]|\[[^\]^]+\?\]', p.get('body', ''))) for p in P))
    print('notes_scan:', len([p for p in P if p.get('notes_scan')]))
