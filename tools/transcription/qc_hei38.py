# qc_hei38.py: checks of the transcription of Heineccius, Elementa iuris naturae et gentium (Halle 1738; HEI38): every scan
# 5-612 has a file; the printed page numbers of the text run once and in order; LIBER and CAPUT markers; the § numbers of each
# book in order, against the §§ of the English of 1741 (Book I 417, Book II 231); catchwords against the next page's first
# word; a note continued at the top of a page without <<NOTA>>; the marks of doubt the readers left ([?], [...], [word?]).
import os, json, glob, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
FIRST, LAST = 5, 612
EN = {1: 417, 2: 231}
def pages():
    # the Getty pages, with the Naples copy's pp. 190-191 (HEI38N, scans 224-225) after Getty scan 225 (p. 189)
    G = [dict(json.load(open(f)), vol='HEI38') for f in sorted(glob.glob(WORK + '/tr/HEI38/s*.json'))]
    N = [dict(json.load(open(f)), vol='HEI38N') for f in sorted(glob.glob(WORK + '/tr/HEI38N/s*.json'))]
    i = next((k + 1 for k, p in enumerate(G) if p['scan'] == 225), len(G)); return G[:i] + N + G[i:]
if __name__ == '__main__':
    P = pages(); print(len(P), 'page files (HEI38N %d);' % sum(p['vol'] == 'HEI38N' for p in P), dict(collections.Counter(p['kind'] for p in P)))
    print('missing scans', [s for s in range(FIRST, LAST + 1) if not os.path.exists(WORK + '/tr/HEI38/s%04d.json' % s)])
    seq = [(p['scan'], p['page']) for p in P if p['scan'] >= 37 and p['page'].isdigit() and not p.get('repeat_of')]
    print('printed pages %d (%s-%s); steps other than +1:' % (len(seq), seq[0][1] if seq else '', seq[-1][1] if seq else ''),
          [(a, b) for a, b in zip(seq, seq[1:]) if int(b[1]) != int(a[1]) + 1])
    print('pages without a number from scan 38:', [p['scan'] for p in P if p['scan'] >= 38 and not p['page'].strip() and p['kind'] == 'text'])
    book = 0; secs = collections.defaultdict(list); marks = collections.Counter(); chaps = collections.defaultdict(list)
    for p in P:
        for m in re.finditer(r'<<([A-Z§]+)(?: (\d+))?>>', p.get('body', '')):
            k, n = m.group(1), int(m.group(2) or 0); marks[k] += 1
            if k == 'LIBER': book = n
            elif k == 'CAPUT': chaps[book].append((n, p['scan']))
            elif k == '§' and book: secs[book].append((n, p['scan']))
    print('markers', dict(marks))
    for b, v in sorted(chaps.items()): print('Liber %d chapters' % b, [n for n, s in v])
    for b, v in sorted(secs.items()):
        ns = [n for n, s in v]; rep = [n for n, c in collections.Counter(ns).items() if c > 1]
        print('Liber %d: %d § markers, last %d, English %d; out of order:' % (b, len(ns), ns[-1], EN[b]),
              [(a, b2, s) for (a, _), (b2, s) in zip(v, v[1:]) if b2 != a + 1][:40], 'repeated', rep[:20])
    cw = []
    for a, b in zip(P, P[1:]):
        c = re.sub(r'<[^>]+>', '', a.get('catch') or '').strip()
        if not c or b['kind'] in ('blank', 'other') or b['scan'] != a['scan'] + 1: continue
        nb = re.sub(r'<<[^>]+>>|<[^>]+>|[\W_]', '', b.get('body', '')).replace('ſ', 's').lower()
        cc = re.sub(r'[\W_]', '', c).replace('ſ', 's').lower()
        if nb and not nb.startswith(cc): cw.append((a['scan'], c, b.get('body', '')[:25]))
    print('catchwords that differ from the next first word:', len(cw), cw[:40])
    # a page that starts with small-type text (a note continued) while the page before ended in a note, without <<NOTA>>
    cont = []; in_note = False
    for p in P:
        L = [l for l in p.get('body', '').split('\n') if l.strip()]
        if L and in_note and not L[0].startswith('<<'): cont.append(p['scan'])
        last = [l for l in L if l.startswith('<<')]
        if last: in_note = last[-1].startswith('<<NOTA')
    print('pages after a note that open without a marker (a note continued, or the § text):', len(cont), cont[:40])
    doubt = [(p['scan'], len(re.findall(r'\[[^\]\n]{0,40}\]', p.get('body', '') + ' '.join(m['text'] for m in p.get('margin', []))))) for p in P]
    doubt = sorted([d for d in doubt if d[1]], key=lambda d: -d[1])
    print('marks of doubt:', sum(d[1] for d in doubt), 'on', len(doubt), 'pages; most', doubt[:20])
    gk = sorted(((len(re.findall(r'[Ͱ-Ͽἀ-῿]', p.get('body', ''))), p['scan']) for p in P), reverse=True)
    print('pages with 150 Greek letters or more:', len([g for g in gk if g[0] >= 150]), [s for g, s in gk if g >= 150])
