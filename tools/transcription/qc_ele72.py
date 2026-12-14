# qc_ele72.py: checks of the transcription of Pufendorf's Elementorum jurisprudentiae universalis (Cambridge 1672; ELE72, the
# Berkeley copy): every listed scan has a file; the printed page numbers run once and in order; LIBER, DEF, AXIOMA,
# OBSERVATIO and § markers in order; the items of each summary against the §§ that follow; catchwords against the next page's
# first word; the marks of doubt; and each page's words against archive.org's OCR of this copy and of the British Library copy
# on microfilm (ELE72E). A word that neither OCR has is a suspect. With --pages k, the k worst pages for a second reading,
# by suspects per 100 words.
import os, json, glob, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
from qc_car24 import norm, plain, words, ocr_vocab

SCANS = [5] + list(range(7, 371))
ROMAN = {'I': 1, 'V': 5, 'X': 10, 'L': 50}


def roman(s):
    n = 0
    for a, b in zip(s, s[1:] + ' '):
        v = ROMAN[a]; n += -v if b in ROMAN and ROMAN[b] > v else v
    return n


def load(vol='ELE72'): return [json.load(open(f)) for f in sorted(glob.glob(WORK + '/tr/%s/s*.json' % vol))]


def text_of(p): return p.get('body', '') + '\n' + '\n'.join(n['text'] for n in p.get('notes', []) + p.get('margin', []))


def suspects():
    V = ocr_vocab('ELE72') | ocr_vocab('ELE72E')
    out = {}
    for p in load():
        ws = words(text_of(p))
        out[p['scan']] = (len(ws), [w for w in ws if w not in V])
    return out


def parts(P):
    """The §§ and summary items of each definition, axiom, observation: {part: {'§': [(n, scan)], 'sum': [n]}}."""
    S = collections.OrderedDict(); part = None; lib = 0; insum = False
    for p in P:
        for line in p.get('body', '').split('\n'):
            m = re.match(r'<<([A-Z§ ]+?)(?: (\d+))?>>$', line.strip())
            if m:
                k, n = m.group(1), int(m.group(2) or 0); insum = k == 'SUMMARY'
                if k == 'LIBER': lib = n
                elif k in ('DEF', 'AXIOMA', 'OBSERVATIO'):
                    part = '%s %d' % (k, n); S[part] = {'§': [], 'sum': []}
                elif k in ('APPENDIX', 'INDEX', 'PRAEFATIO', 'DEDICATIO'): part = None
                elif k == '§' and part: S[part]['§'].append((n, p['scan']))
                continue
            if insum and part:
                r = re.match(r'\s*([IVXL]+)\s*\.', re.sub(r'<[^>]+>', '', line))
                if r: S[part]['sum'].append(roman(r.group(1)))
    return S


if __name__ == '__main__':
    P = load()
    print('ELE72', len(P), 'files;', dict(collections.Counter(p['kind'] for p in P)),
          'missing', [s for s in SCANS if not os.path.exists(WORK + '/tr/ELE72/s%04d.json' % s)][:60])
    seq = [(p['scan'], p['page']) for p in P if p['page'].strip().isdigit()]
    print('printed pages %d (%s-%s); steps other than +1:' % (len(seq), seq[0][1] if seq else '', seq[-1][1] if seq else ''),
          [(a, b) for a, b in zip(seq, seq[1:]) if int(b[1]) != int(a[1]) + 1][:30])
    print('scan - page other than 20:', [(s, pg) for s, pg in seq if s - int(pg) != 20][:30])
    marks = collections.Counter(m.group(1) for p in P for m in re.finditer(r'<<([A-Z§ ]+?)(?: \d+)?>>', p.get('body', '')))
    print('markers', dict(marks))
    S = parts(P)
    for k in ('DEF', 'AXIOMA', 'OBSERVATIO'):
        ns = [int(c.split()[1]) for c in S if c.startswith(k + ' ')]
        print(k, ns, '' if ns == list(range(1, len(ns) + 1)) else 'OUT OF ORDER')
    for c, v in S.items():
        ns = [n for n, s in v['§']]
        bad = [(a, b, s) for (a, _), (b, s) in zip(v['§'], v['§'][1:]) if b != a + 1]
        sm = v['sum']
        flag = []
        if bad or (ns and ns[0] != 1): flag.append('§ out of order %s' % bad[:8])
        if sm != list(range(1, len(sm) + 1)): flag.append('summary items %s' % sm)
        if len(sm) != len(ns): flag.append('summary %d items, %d §' % (len(sm), len(ns)))
        print('%s: %d §%s' % (c, len(ns), '; ' + '; '.join(flag) if flag else ''))
    cw = []
    for a, b in zip(P, P[1:]):
        c = re.sub(r'<[^>]+>', '', a.get('catch') or '').strip()
        if not c or b['kind'] in ('blank', 'other') or b['scan'] != a['scan'] + 1: continue
        nb = norm(re.sub(r'<<[^>]+>>|<[^>]+>|[\W_\d]', '', b.get('body', '')))
        cc = norm(re.sub(r'[\W_\d]', '', c))
        if nb and cc and not nb.startswith(cc): cw.append((a['scan'], c, b.get('body', '')[:25]))
    print('catchwords that differ from the next first word:', len(cw), cw[:40])
    doubt = sorted([(p['scan'], len(re.findall(r'\[[^\]\n]{0,40}\]', re.sub(r'\[Figura:[^\]]*\]', '', text_of(p))))) for p in P], key=lambda d: -d[1])
    doubt = [d for d in doubt if d[1]]
    print('marks of doubt:', sum(d[1] for d in doubt), 'on', len(doubt), 'pages; most', doubt[:20])
    gk = sorted(((len(re.findall(r'[Ͱ-Ͽἀ-῿]', text_of(p))), p['scan']) for p in P), reverse=True)
    print('pages with Greek:', [(s, g) for g, s in gk if g][:30])
    print('notes or margins:', [(p['scan'], len(p.get('notes', [])), len(p.get('margin', []))) for p in P if p.get('notes') or p.get('margin')][:30])
    SU = suspects()
    tot = sum(n for n, b in SU.values()); nb = sum(len(b) for n, b in SU.values())
    print('words of 4+ letters: %d; in neither OCR: %d (%.1f%%)' % (tot, nb, 100 * nb / max(1, tot)))
    rank = sorted(((100 * len(b) / max(1, n), s, n, b) for s, (n, b) in SU.items()), reverse=True)
    if '--pages' in sys.argv:
        k = int(sys.argv[sys.argv.index('--pages') + 1])
        print(' '.join(str(s) for r, s, n, b in rank[:k]))
    else:
        for r, s, n, b in rank[:25]: print('  scan %d: %.1f per 100 (%d words) %s' % (s, r, n, b[:12]))
