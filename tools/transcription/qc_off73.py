# qc_off73.py: checks of the transcription of Pufendorf, De officio (Lund 1673): every scan has a file; printed page numbers run
# 1-240 once (the Rome copy OFF73, with p. 160 from the Bamberg copy OFF73B); LIBER and CAPUT markers once each; the § numbers of
# each chapter as printed, against the § count of the same chapter in Barbeyrac's French (DEV56); catchwords against the next
# page's first word.
import os, json, glob, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
def pages():
    P = [json.load(open(f)) for f in sorted(glob.glob(WORK + '/tr/OFF73/s*.json'))]
    B = [json.load(open(f)) for f in sorted(glob.glob(WORK + '/tr/OFF73B/s*.json'))]
    out = []
    for p in P:
        out.append(p)
        if p['scan'] == 236: out.extend(B)     # p. 160, missing from the Rome scan
    return out
if __name__ == '__main__':
    P = pages(); print(len(P), 'page files;', collections.Counter(p['kind'] for p in P))
    miss = [s for s in range(1, 321) if not os.path.exists(WORK + '/tr/OFF73/s%04d.json' % s)]
    print('missing scans', miss)
    nums = [int(p['page']) for p in P if p['kind'] == 'text' and re.fullmatch(r'\d+', p.get('page', ''))]
    exp = list(range(1, 241))
    print('printed pages: %d; not in 1-240 or repeated:' % len(nums), [n for n, c in collections.Counter(nums).items() if c > 1 or n not in exp],
          'absent:', [n for n in exp if n not in nums])
    seq = [(p['vol'], p['scan'], p['page']) for p in P if p['kind'] == 'text']
    bad = [(a, b) for a, b in zip(seq, seq[1:]) if a[2].isdigit() and b[2].isdigit() and int(b[2]) != int(a[2]) + 1]
    print('page steps other than +1:', bad)
    # markers
    book = chap = 0; secs = collections.OrderedDict()
    for p in P:
        for m in re.finditer(r'<<(LIBER|CAPUT|§) (\d+)>>', p.get('body', '')):
            k, n = m.group(1), int(m.group(2))
            if k == 'LIBER': book = n; chap = 0
            elif k == 'CAPUT': chap = n; secs[(book, chap)] = []
            elif book: secs.setdefault((book, chap), []).append((n, p['scan']))
    dev = collections.defaultdict(set)
    D = json.load(open(WORK + '/corpus/DEV56.json'))
    R = {'I': 1, 'II': 2}; rom = lambda s: sum({'I': 1, 'V': 5, 'X': 10}[c] * (-1 if i + 1 < len(s) and {'I': 1, 'V': 5, 'X': 10}[s[i + 1]] > {'I': 1, 'V': 5, 'X': 10}[c] else 1) for i, c in enumerate(s))
    for pg in D['pages']:
        if pg['kind'] != 'text': continue
        for sp in pg['spans']:
            m = re.match(r'Liv\. (I+) ch\. ([IVX]+) § (\d+)', sp[2])
            if m: dev[(R[m.group(1)], rom(m.group(2)))].add(int(m.group(3)))
    tot = 0
    for k, v in secs.items():
        ns = [n for n, s in v]; tot += len(ns); d = max(dev.get(k, {0}))
        odd = [] if ns == list(range(1, len(ns) + 1)) else ns
        flag = '' if len(ns) == d and not odd else '  <-- printed %s; DEV56 %d' % (odd or len(ns), d)
        print('%d.%d: %d §§%s' % (k[0], k[1], len(ns), flag))
    print(len(secs), 'chapters,', tot, '§ markers; DEV56', sum(max(v) for v in dev.values()))
    # catchwords
    cw = []
    for a, b in zip(P, P[1:]):
        c = re.sub(r'<[^>]+>', '', a.get('catch') or '').strip()
        if not c or b['kind'] in ('repeat', 'blank', 'other'): continue
        nb = re.sub(r'<<[^>]+>>|<[^>]+>|[\W_]', '', b.get('body', '')).replace('ſ', 's').lower()
        cc = re.sub(r'[\W_]', '', c).replace('ſ', 's').lower()
        if nb and not nb.startswith(cc): cw.append((a['scan'], c, b.get('body', '')[:20]))
    print('catchwords that differ from the next first word:', len(cw), cw[:30])
