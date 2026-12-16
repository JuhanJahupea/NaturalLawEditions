# qc_tho88.py: checks of the transcription of Thomasius's Institutiones jurisprudentiae divinae (Frankfurt and Leipzig 1688; THO88,
# the BSB copy Ph.u. 503, MDZ bsb10047156): every listed scan has a file; printed page numbers in order within each part; LIBER, CAP
# and § markers in order; catchwords against the next page's first word; marks of doubt; and each page's words against the MDZ OCR
# of the same scan and its neighbours (THO88) and of the whole check copy (BSB 999/Jur.202, THO88J1-3). A word of four letters or
# more that neither has is a suspect. With --pages k, the k worst pages for a second reading, by suspects per 100 words.
import os, json, glob, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
from qc_car24 import norm, plain, words

SCANS = [1, 3, 4] + list(range(5, 249)) + [249, 251, 252] + list(range(253, 597)) + [597, 599, 600] + list(range(601, 981))
# the parts of the book: (first scan, last scan, name)
PARTS = [(5, 98, 'Diss'), (99, 248, 'I'), (253, 596, 'II'), (601, 980, 'III')]


def part_of(s):
    for a, b, n in PARTS:
        if a <= s <= b: return n
    return 'front'


def load(vol='THO88'): return [json.load(open(f)) for f in sorted(glob.glob(WORK + '/tr/%s/s*.json' % vol))]


def text_of(p): return p.get('body', '') + '\n' + '\n'.join(n['text'] for n in p.get('notes', []) + p.get('margin', []))


def ocr_words(sig, i):
    f = WORK + '/scans/ocr/%s/%04d.txt' % (sig, i)
    if not os.path.exists(f): return set()
    t = re.sub(r'-\s*\n\s*', '', open(f).read())
    return set(norm(w) for w in re.findall(r'[A-Za-zÀ-ÿſæœÆŒ]+', t) if len(w) >= 4)


def check_vocab():
    V = set()
    for sig in ('THO88J1', 'THO88J2', 'THO88J3'):
        for f in glob.glob(WORK + '/scans/ocr/%s/*.txt' % sig):
            t = re.sub(r'-\s*\n\s*', '', open(f).read())
            V |= set(norm(w) for w in re.findall(r'[A-Za-zÀ-ÿſæœÆŒ]+', t) if len(w) >= 4)
    return V


def suspects(P=None):
    VJ = check_vocab(); out = {}
    for p in P or load():
        s = p['scan']; V = VJ | ocr_words('THO88', s - 1) | ocr_words('THO88', s) | ocr_words('THO88', s + 1)
        ws = words(text_of(p))
        out[s] = (len(ws), [w for w in ws if w not in V])
    return out


def sections(P):
    """§ numbers by chapter: {(part, chapter): [(n, scan)]}; chapter 0 for the Dissertatio."""
    S = collections.OrderedDict(); lib = None; cap = 0
    for p in P:
        part = part_of(p['scan'])
        if part == 'Diss' and lib != 'Diss': lib, cap = 'Diss', 0; S[(lib, 0)] = []
        for line in p.get('body', '').split('\n'):
            m = re.match(r'<<(LIBER|CAP|§)(?: (\d+))?>>$', line.strip())
            if not m: continue
            k, n = m.group(1), int(m.group(2) or 0)
            if k == 'LIBER': lib = {1: 'I', 2: 'II', 3: 'III'}[n]; cap = 0
            elif k == 'CAP': cap = n; S[(lib, cap)] = []
            elif k == '§': S.setdefault((lib, cap), []).append((n, p['scan']))
    return S


if __name__ == '__main__':
    P = load()
    print('THO88', len(P), 'files;', dict(collections.Counter(p['kind'] for p in P)),
          'missing', [s for s in SCANS if not os.path.exists(WORK + '/tr/THO88/s%04d.json' % s)][:80])
    for a, b, n in PARTS:
        seq = [(p['scan'], p['page']) for p in P if a <= p['scan'] <= b and p['page'].strip().isdigit()]
        print('%s: printed pages %d (%s-%s); steps other than +1:' % (n, len(seq), seq[0][1] if seq else '', seq[-1][1] if seq else ''),
              [(x, y) for x, y in zip(seq, seq[1:]) if int(y[1]) != int(x[1]) + 1 or y[0] != x[0] + 1][:30])
    marks = collections.Counter(m.group(1) for p in P for m in re.finditer(r'<<([A-Z§ ]+?)(?: \d+)?>>', p.get('body', '')))
    print('markers', dict(marks))
    S = sections(P)
    for (lib, cap), v in S.items():
        ns = [n for n, s in v]
        bad = [(x, y, s) for (x, _), (y, s) in zip(v, v[1:]) if y != x + 1]
        print('%s.%d: %d §%s' % (lib, cap, len(ns), ('; out of order %s' % bad[:8]) if bad or (ns and ns[0] != 1) else ''))
    cw = []
    for a, b in zip(P, P[1:]):
        c = re.sub(r'<[^>]+>', '', a.get('catch') or '').strip()
        if not c or b['kind'] in ('blank', 'other') or b['scan'] != a['scan'] + 1: continue
        nb = norm(re.sub(r'<<[^>]+>>|<[^>]+>|[\W_\d]', '', b.get('body', '')))
        cc = norm(re.sub(r'[\W_\d]', '', c))
        if nb and cc and not nb.startswith(cc): cw.append((a['scan'], c, b.get('body', '')[:25]))
    print('catchwords that differ from the next first word:', len(cw), cw[:40])
    doubt = sorted([(p['scan'], len(re.findall(r'\[[^\]\n]{0,40}\]', text_of(p)))) for p in P], key=lambda d: -d[1])
    doubt = [d for d in doubt if d[1]]
    print('marks of doubt:', sum(d[1] for d in doubt), 'on', len(doubt), 'pages; most', doubt[:20])
    gk = sorted(((len(re.findall(r'[Ͱ-Ͽἀ-῿]', text_of(p))), p['scan']) for p in P), reverse=True)
    print('pages with Greek:', [(s, g) for g, s in gk if g][:30])
    print('notes or margins:', [(p['scan'], len(p.get('notes', [])), len(p.get('margin', []))) for p in P if p.get('notes') or p.get('margin')][:30])
    SU = suspects(P)
    tot = sum(n for n, b in SU.values()); nb = sum(len(b) for n, b in SU.values())
    print('words of 4+ letters: %d; in neither OCR: %d (%.1f%%)' % (tot, nb, 100 * nb / max(1, tot)))
    rank = sorted(((100 * len(b) / max(1, n), s, n, b) for s, (n, b) in SU.items()), reverse=True)
    if '--pages' in sys.argv:
        k = int(sys.argv[sys.argv.index('--pages') + 1])
        print(' '.join(str(s) for r, s, n, b in rank[:k]))
    else:
        for r, s, n, b in rank[:25]: print('  scan %d: %.1f per 100 (%d words) %s' % (s, r, n, b[:12]))
