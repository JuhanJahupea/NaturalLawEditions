# qc_car24.py: checks of the transcription of Carmichael's Pufendorf (Edinburgh 1724; CAR24, the British Museum copy on
# microfilm): every listed scan has a file; the printed page numbers run once and in order; LIBER, CAPUT, SUPPLEMENTUM and §
# markers in order; observation numbers per § in order; catchwords against the next page's first word; the marks of doubt;
# and each page's words against two other readings of the same text: archive.org's OCR of this copy and of the Basel reprint of
# 1739 (CAR39, the Marroquín copy, a colour scan). A word that neither OCR has is a suspect. With --pages, the worst pages for a
# second reading, by suspects per 100 words.
import os, json, glob, re, sys, collections, gzip, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
SCANS = [1, 3] + list(range(5, 54)) + list(range(55, 575)) + [590]


def load(vol='CAR24'): return [json.load(open(f)) for f in sorted(glob.glob(WORK + '/tr/%s/s*.json' % vol))]


def norm(w):
    """Fold a word for matching against OCR that reads long s as f: accents off, æ œ as ae oe, s and ſ as f, u as v, j as i."""
    w = unicodedata.normalize('NFD', w.lower().replace('æ', 'ae').replace('œ', 'oe'))
    w = ''.join(c for c in w if not unicodedata.combining(c))
    return w.replace('ſ', 'f').replace('s', 'f').replace('u', 'v').replace('j', 'i')


def plain(t):
    t = re.sub(r'<<[^>]+>>|<[^>]+>', ' ', t)
    t = re.sub(r'-\n', '', t)
    return t


def words(t): return [norm(w) for w in re.findall(r'[A-Za-zÀ-ÿſæœÆŒ]+', plain(t)) if len(w) >= 4]


def ocr_vocab(sig):
    txt = gzip.open(WORK + '/scans/ocr/%s_hocr_searchtext.txt.gz' % sig).read().decode()
    txt = re.sub(r'-\s*\n\s*', '', txt)
    return set(norm(w) for w in re.findall(r'[A-Za-zÀ-ÿſæœÆŒ]+', txt) if len(w) >= 4)


def text_of(p): return p.get('body', '') + '\n' + '\n'.join(n['text'] for n in p.get('notes', []))


def suspects():
    V = ocr_vocab('CAR24') | ocr_vocab('CAR39') | ocr_vocab('CAR39N')
    out = {}
    for p in load():
        ws = words(text_of(p))
        bad = [w for w in ws if w not in V]
        out[p['scan']] = (len(ws), bad)
    return out


if __name__ == '__main__':
    P = load()
    print('CAR24', len(P), 'files;', dict(collections.Counter(p['kind'] for p in P)),
          'missing', [s for s in SCANS if not os.path.exists(WORK + '/tr/CAR24/s%04d.json' % s)][:60])
    seq = [(p['scan'], p['page']) for p in P if p['page'].strip().isdigit()]
    print('printed pages %d (%s-%s); steps other than +1:' % (len(seq), seq[0][1] if seq else '', seq[-1][1] if seq else ''),
          [(a, b) for a, b in zip(seq, seq[1:]) if int(b[1]) != int(a[1]) + 1][:30])
    marks = collections.Counter(); part = None; lib = 0; S = collections.defaultdict(list)
    for p in P:
        for m in re.finditer(r'<<([A-Z§ ]+?)(?: (\d+))?>>', p.get('body', '')):
            k, n = m.group(1), int(m.group(2) or 0); marks[k] += 1
            if k == 'LIBER': lib = n
            if k == 'CAPUT': part = 'L%d.C%d' % (lib, n); S[part]
            elif k == 'SUPPLEMENTUM': part = 'S%d' % n; S[part]
            elif k == 'APPENDIX': part = 'App'; S[part]
            elif k in ('INDEX', 'ERRATA', 'ELENCHUS', 'PRAEFATIO', 'AUCTORIS PRAEFATIO', 'DEDICATIO'): part = None
            elif k == '§' and part: S[part].append((n, p['scan']))
    print('markers', dict(marks))
    for c, v in S.items():
        ns = [n for n, s in v]
        bad = [(a, b, s) for (a, _), (b, s) in zip(v, v[1:]) if b != a + 1]
        print('%s: %d §, %s%s' % (c, len(ns), '%d-%d' % (ns[0], ns[-1]) if ns else '-', '; out of order %s' % bad[:10] if bad or (ns and ns[0] != 1) else ''))
    # observations: numbers within a § run 1, 2, 3 …; a § heading resets them
    obs = []
    last = 0
    for p in P:
        for n in p.get('notes', []):
            t = n['text']; mk = n.get('mark', '')
            if re.match(r'\s*§', t): last = 0
            if mk.isdigit():
                if int(mk) != last + 1: obs.append((p['scan'], last, mk, t[:30]))
                last = int(mk)
    print('observation numbers out of order:', len(obs), obs[:40])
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
    SU = suspects()
    tot = sum(n for n, b in SU.values()); nb = sum(len(b) for n, b in SU.values())
    print('words of 4+ letters: %d; in neither OCR: %d (%.1f%%)' % (tot, nb, 100 * nb / max(1, tot)))
    rank = sorted(((100 * len(b) / max(1, n), s, n, b) for s, (n, b) in SU.items()), reverse=True)
    if '--pages' in sys.argv:
        k = int(sys.argv[sys.argv.index('--pages') + 1])
        print(' '.join(str(s) for r, s, n, b in rank[:k]))
    else:
        for r, s, n, b in rank[:25]: print('  scan %d: %.1f per 100 (%d words) %s' % (s, r, n, b[:12]))
