# qc_jbp46.py: checks of the transcription of Grotius, De iure belli ac pacis (Amsterdam: Blaeu 1646; JBP46): every scan 9-681 has a
# file; the printed page numbers of the text run 1-610 once and in order; LIBER and CAPUT markers once each; the § numbers of each
# chapter as printed, against the § count of the same chapter in Barbeyrac's French (GRO24); catchwords against the next page's
# first word; the marks of doubt the readers left ([?], [...], [word?]).
import os, json, glob, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
FIRST, LAST, PAGES = 9, 681, 610
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
def rom(s): return sum(ROM[c] * (-1 if i + 1 < len(s) and ROM[s[i + 1]] > ROM[c] else 1) for i, c in enumerate(s))
def pages(): return [d for d in (json.load(open(f)) for f in sorted(glob.glob(WORK + '/tr/JBP46/s*.json'))) if not d.get('repeat_of')]
PAGEFIX = {320: 286, 401: 367, 465: 422}   # pp. 286, 367, 422 print "236", "467", "412"
def in_order(P):
    """The pages in the order of the print: front matter by scan, then the text by printed page number (scans 509-552 are bound
    out of order)."""
    keys, last = [], 0
    for p in P:
        s = int(p['scan']); pg = (p.get('page') or '').strip()
        if s < 33: keys.append((0, s, 0)); continue
        n = PAGEFIX.get(s) or (int(pg) if pg.isdigit() else last + 0.5); last = n; keys.append((1, n, s))
    return [p for k, p in sorted(zip(keys, P), key=lambda x: x[0])]
if __name__ == '__main__':
    P = pages(); print(len(P), 'page files;', dict(collections.Counter(p['kind'] for p in P)))
    print('missing scans', [s for s in range(FIRST, LAST + 1) if not os.path.exists(WORK + '/tr/JBP46/s%04d.json' % s)])
    nums = [PAGEFIX.get(p['scan']) or int(p['page']) for p in P if re.fullmatch(r'\d+', p.get('page', '')) and p['scan'] >= 33]
    exp = range(1, PAGES + 1)
    print('printed pages: %d; repeated or out of range:' % len(nums), [n for n, c in collections.Counter(nums).items() if c > 1 or n not in exp],
          'absent:', [n for n in exp if n not in nums])
    seq = [(p['scan'], p['page']) for p in P if p['scan'] >= 33]
    print('page steps other than +1:', [(a, b) for a, b in zip(seq, seq[1:]) if a[1].isdigit() and b[1].isdigit() and int(b[1]) != int(a[1]) + 1])
    book = chap = 0; secs = collections.OrderedDict(); marks = collections.Counter(); P = in_order(P)
    for p in P:
        for m in re.finditer(r'<<([A-Z§]+)(?: (\d+))?>>', p.get('body', '')):
            k, n = m.group(1), int(m.group(2) or 0); marks[k] += 1
            if k == 'LIBER': book = n; chap = 0
            elif k == 'CAPUT': chap = n; secs[(book, chap)] = []
            elif k == '§' and book: secs.setdefault((book, chap), []).append((n, p['scan']))
    print('markers', dict(marks))
    gro = collections.defaultdict(set)
    for pg in json.load(open(WORK + '/corpus/GRO24.json'))['pages']:
        for sp in pg.get('spans', []):
            m = re.match(r'Liv\. ([IVX]+) ch\. ([IVXLC]+) § (\d+)$', sp[2])
            if m: gro[(rom(m.group(1)), rom(m.group(2)))].add(int(m.group(3)))
    tot = 0
    for k, v in secs.items():
        ns = [n for n, s in v]; tot += len(ns); g = max(gro.get(k, {0}))
        odd = [] if ns == list(range(1, len(ns) + 1)) else ns
        if len(ns) != g or odd: print('%d.%d: %d §§  <-- printed %s; GRO24 %d' % (k[0], k[1], len(ns), odd or len(ns), g))
    print(len(secs), 'chapters,', tot, '§ markers; GRO24', sum(max(v) for v in gro.values()), 'in', len(gro), 'chapters')
    cw = []
    for a, b in zip(P, P[1:]):
        c = re.sub(r'<[^>]+>', '', a.get('catch') or '').strip()
        if not c or b['kind'] in ('blank', 'other') or b['scan'] != a['scan'] + 1: continue
        nb = re.sub(r'<<[^>]+>>|<[^>]+>|[\W_]', '', b.get('body', '')).replace('ſ', 's').lower()
        cc = re.sub(r'[\W_]', '', c).replace('ſ', 's').lower()
        if nb and not nb.startswith(cc): cw.append((a['scan'], c, b.get('body', '')[:25]))
    print('catchwords that differ from the next first word:', len(cw), cw[:40])
    doubt = [(p['scan'], len(re.findall(r'\[[^\]\n]{0,40}\]', p.get('body', '') + ' '.join(m['text'] for m in p.get('margin', []))))) for p in P]
    doubt = sorted([d for d in doubt if d[1]], key=lambda d: -d[1])
    print('marks of doubt:', sum(d[1] for d in doubt), 'on', len(doubt), 'pages; most', doubt[:20])
    # annotations whose <<NOTA>> marker is missing: in the annotations, a line that opens with a lemma closed by "]"
    mode = None; miss = []; closed = True
    for p in P:
        L = p.get('body', '').split('\n')
        for i, ln in enumerate(L):
            m = re.match(r'<<(\w+|§)', ln)
            if m:
                k = m.group(1); mode = 'ANN' if k in ('ANNOTATA', 'NOTA') else (mode if k in ('P',) else 'TEXT')
                if k == 'NOTA': closed = False
                continue
            t = re.sub(r'\[[^\]\n]{0,40}\]', '', ln)
            if mode == 'ANN' and re.match(r'(<i>)?[^\]<>]{2,90}(</i>)?\s*\]', t):
                if closed: miss.append((p['scan'], i + 1, ln[:40]))
                closed = True
    print('lemmas without <<NOTA>>:', len(miss), miss[:40])
