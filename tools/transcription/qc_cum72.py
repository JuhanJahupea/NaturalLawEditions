# qc_cum72.py: checks of the transcriptions of Cumberland, De legibus naturae (London 1672; CUM72, the Berkeley copy; CUM72M,
# the Prolegomena from the Michigan copy) and of Maxwell's English (London 1727; MAX27): every listed scan has a file; the
# printed page numbers run once and in order; CAPUT and CHAP markers; the § numbers of each chapter in order, the Latin against
# the English; catchwords against the next page's first word; the marks of doubt the readers left ([?], [...], [word?]).
import os, json, glob, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
SCANS = {'CUM72': [8, 9] + list(range(11, 18)) + list(range(19, 24)) + list(range(25, 459)),
         'CUM72M': list(range(35, 72)), 'MAX27': list(range(205, 586))}
def load(vol): return [json.load(open(f)) for f in sorted(glob.glob(WORK + '/tr/%s/s*.json' % vol))]
def latin():
    """The Latin pages in reading order: Berkeley front matter and Contenta, the Michigan Prolegomena, Berkeley from Caput I."""
    B = load('CUM72'); M = [p for p in load('CUM72M') if 'repeat_of' not in p]
    return [p for p in B if p['scan'] < 37] + M + [p for p in B if p['scan'] >= 37]
def secs(P, open_re, close=None):
    """{chapter: [(§ n, scan)]}; chapter 0 = the Prolegomena or the Introduction."""
    ch = None; out = collections.defaultdict(list); marks = collections.Counter()
    for p in P:
        for m in re.finditer(r'<<([A-Z§]+)(?: (\d+))?>>', p.get('body', '')):
            k, n = m.group(1), int(m.group(2) or 0); marks[k] += 1
            if k in ('PROLEGOMENA', 'INTRODUCTION'): ch = 0
            elif k in open_re: ch = n; out[ch]
            elif k in ('CONTENTA', 'CONTENTS', 'ERRATA'): ch = None
            elif k == '§' and ch is not None: out[ch].append((n, p['scan']))
    return out, marks
def seq_report(name, S):
    for c, v in sorted(S.items()):
        ns = [n for n, s in v]
        print('%s %s: %d § markers, %s; out of order:' % (name, 'Prol.' if c == 0 else 'Cap. %d' % c, len(ns), '%d-%d' % (ns[0], ns[-1]) if ns else '-'),
              [(a, b, s) for (a, _), (b, s) in zip(v, v[1:]) if b != a + 1][:30])
if __name__ == '__main__':
    for vol in SCANS:
        P = load(vol)
        print(vol, len(P), 'files;', dict(collections.Counter(p['kind'] for p in P)),
              'missing', [s for s in SCANS[vol] if not os.path.exists(WORK + '/tr/%s/s%04d.json' % (vol, s))][:40])
        seq = [(p['scan'], p['page']) for p in P if p['page'].strip().isdigit()]
        print('  printed pages %d (%s-%s); steps other than +1:' % (len(seq), seq[0][1] if seq else '', seq[-1][1] if seq else ''),
              [(a, b) for a, b in zip(seq, seq[1:]) if int(b[1]) != int(a[1]) + 1][:30])
    L = latin(); E = load('MAX27')
    SL, mL = secs(L, ('CAPUT',)); SE, mE = secs(E, ('CHAP',))
    print('Latin markers', dict(mL)); print('English markers', dict(mE))
    seq_report('Latin', SL); seq_report('English', SE)
    for c in sorted(set(SL) | set(SE)):
        a = [n for n, s in SL.get(c, [])]; b = [n for n, s in SE.get(c, [])]
        if a != b: print('chapter %d: Latin §§ not in English %s; English §§ not in Latin %s' % (c, sorted(set(a) - set(b))[:20], sorted(set(b) - set(a))[:20]))
    cw = []
    for a, b in zip(L, L[1:]):
        c = re.sub(r'<[^>]+>', '', a.get('catch') or '').strip()
        if not c or b['kind'] in ('blank', 'other'): continue
        nb = re.sub(r'<<[^>]+>>|<[^>]+>|[\W_]', '', b.get('body', '')).replace('ſ', 's').lower()
        cc = re.sub(r'[\W_]', '', c).replace('ſ', 's').lower()
        if nb and not nb.startswith(cc): cw.append((a.get('vol'), a['scan'], c, b.get('body', '')[:25]))
    print('Latin catchwords that differ from the next first word:', len(cw), cw[:40])
    for name, P in (('Latin', L), ('English', E)):
        doubt = [(p['scan'], len(re.findall(r'\[[^\]\n]{0,40}\]', p.get('body', '') + ' '.join(m['text'] for m in p.get('margin', []))))) for p in P]
        doubt = sorted([d for d in doubt if d[1]], key=lambda d: -d[1])
        print(name, 'marks of doubt:', sum(d[1] for d in doubt), 'on', len(doubt), 'pages; most', doubt[:20])
    gk = sorted(((len(re.findall(r'[Ͱ-Ͽἀ-῿]', p.get('body', ''))), p['scan']) for p in L), reverse=True)
    print('Latin pages with Greek:', [(s, g) for g, s in gk if g][:30])
    print('Latin pages with margins:', [(p['scan'], len(p['margin'])) for p in L if p.get('margin')])
