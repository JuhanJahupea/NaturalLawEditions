# qc_suarez.py [--pages k]: checks of the transcriptions of Suárez, De legibus (Coimbra 1612; LEG12), Defensio fidei (Coimbra 1613;
# DFI13) and De triplici virtute theologica (Lyon 1621; TRV21): every selected leaf has a file; printed pages in order; book,
# chapter, disputation and section markers in order; paragraph numbers (<<§ n>>) in sequence within each chapter or section;
# marks of doubt; and each page's words against the OCR. A word of five letters or more (accents folded, long s and f as one
# letter) is a suspect when the OCR has it neither on the same leaf or its neighbours (the base's hOCR) nor anywhere in a check
# copy, or nowhere there once the key is loosened (ae and e, u and v, i and j as one; m or n after a vowel dropped, for the
# tilde) (LEG12: Lyon 1613, tractatusdelegib00suar_1; DFI13: Mainz 1619, rpfranciscisuare00suar_4; TRV21: Aschaffenburg 1622,
# rpfranciscisuare00suar_3; their djvu text). With --pages k: the k worst pages of each volume by suspects per 100 words.
import os, sys, json, glob, re, gzip, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
from ocr_index import fold
SEL = json.load(open(WORK + '/suarez/selection.json'))
BASE = {'LEG12': 'leg12', 'DFI13': 'dfi13', 'TRV21': 'tri21'}
CHECK = {'LEG12': 'leg13', 'DFI13': 'dfi19', 'TRV21': 'trv22'}
ROMAN = {'primvm': 1, 'prima': 1, 'secvnda': 2, 'tertia': 3, 'qvarta': 4, 'qvinta': 5, 'sexta': 6, 'septima': 7, 'octava': 8}
def W(s):
    s = re.sub(r'(?<=[A-Za-zſ])&(?=[A-Za-zſ])', 'ct', s)   # the OCR reads the ct ligature as &
    s = s.replace('æ', 'ae').replace('Æ', 'AE').replace('œ', 'oe').replace('ę', 'e')
    return {w for w in fold(s).split() if len(w) >= 5}
def load(vol): return [json.load(open(f)) for f in sorted(glob.glob(WORK + '/tr/%s/s*.json' % vol))]
def text_of(p):
    m = [x['text'] if isinstance(x, dict) else str(x) for x in p.get('margin', [])]
    t = p.get('body', '') + '\n' + '\n'.join(m)
    t = re.sub(r'<<[^>]*>>', ' ', t)
    return re.sub(r'-\n', '', re.sub(r'</?i>', '', t))
def variants(w):
    # the OCR's usual readings of ct (d, &) and ae (a, e, x)
    out = {w}
    for a, bs in (('ct', ('d', 'cl', 'ft', 'sl')), ('ae', ('a', 'e', 'x'))):
        for v in list(out):
            if a in v:
                for b in bs: out.add(v.replace(a, b))
    return out
def skel(w):
    # a looser key: ae, oe as e; v as u, j as i; m and n after a vowel dropped (the tilde for m or n is folded away)
    w = w.replace('ae', 'e').replace('oe', 'e').replace('v', 'u').replace('j', 'i')
    return re.sub(r'(?<=[aeiouy])[mn]', '', w)
def ocr_pages(vol):
    b = WORK + '/suarez/' + BASE[vol]
    pi = json.loads(gzip.open(b + '.hocr_pageindex.json.gz').read())
    tx = gzip.open(b + '.hocr_searchtext.txt.gz').read().decode('utf-8')
    return [re.sub(r'-\s*\n\s*', '', tx[a:c]) for a, c, *_ in pi]
def suspects(vol, P):
    pages = ocr_pages(vol)
    VC = W(re.sub(r'-\s*\n\s*', '', open(WORK + '/suarez/%s_djvu.txt' % CHECK[vol], errors='replace').read()))
    out = {}
    for p in P:
        i = p['scan']
        V = VC.union(*(W(pages[j]) for j in (i - 1, i, i + 1) if 0 <= j < len(pages))); K = {skel(v) for v in V}
        ws = W(text_of(p)); out[i] = (len(ws), sorted(w for w in ws if not any(v in V or skel(v) in K for v in variants(w))))
    return out
if __name__ == '__main__':
    k = int(sys.argv[sys.argv.index('--pages') + 1]) if '--pages' in sys.argv else 0
    for vol in SEL:
        P = load(vol)
        if not P: continue
        want = SEL[vol]['leaves']
        print(vol, len(P), 'files;', dict(collections.Counter(p['kind'] for p in P)),
              'missing', [s for s in want if not os.path.exists(WORK + '/tr/%s/s%04d.json' % (vol, s))][:60])
        seq = [(p['scan'], p['page']) for p in P if str(p.get('page', '')).strip().isdigit()]
        print('  printed pages %d; steps other than +1 between neighbouring leaves:' % len(seq),
              [(a, b) for a, b in zip(seq, seq[1:]) if b[0] == a[0] + 1 and int(b[1]) != int(a[1]) + 1][:30])
        heads = [(m.group(1), m.group(2), p['scan']) for p in P for m in re.finditer(r'<<(LIBER|CAP|DISP|SECT) ([^>]+)>>', p.get('body', ''))]
        print('  headings:', ' '.join('%s%s@%d' % (a[0], b, s) for a, b, s in heads))
        marks = collections.Counter(m for p in P for m in re.findall(r'<<([A-Z§]+)', p.get('body', '')))
        print('  markers:', dict(marks))
        # paragraph numbers in sequence within each heading
        cur, last, bad = None, 0, []
        for p in P:
            for m in re.finditer(r'<<(CAP|SECT|DISP|LIBER|PROOEMIUM|DEDICATIO|PRAEFATIO)[^>]*>>|<<§ (\d+)>>', p.get('body', '')):
                if m.group(1):
                    if m.group(1) in ('CAP', 'SECT', 'PROOEMIUM', 'DEDICATIO', 'PRAEFATIO', 'LIBER'): last = 0
                    continue
                n = int(m.group(2))
                if n != last + 1 and last: bad.append((p['scan'], last, n))
                last = n
        print('  § out of sequence (scan, previous, this):', bad[:40])
        doubt = sorted(((len(re.findall(r'\[(?:\?|\.\.\.|[^\]\^\n]{1,40}\?)\]', p.get('body', ''))), p['scan']) for p in P), reverse=True)
        print('  marks of doubt:', sum(d for d, s in doubt), 'on', sum(1 for d, s in doubt if d), 'pages; most', [(s, d) for d, s in doubt if d][:15])
        S = suspects(vol, P); n = sum(a for a, b in S.values()); x = sum(len(b) for a, b in S.values())
        print('  suspects: %d of %d words (%.1f%%)' % (x, n, 100 * x / max(n, 1)))
        worst = sorted(((100 * len(b) / max(a, 1), s, b) for s, (a, b) in S.items() if a >= 20), reverse=True)
        for r, s, b in worst[:k or 10]: print('   s%04d %.1f' % (s, r), b[:12])
        if k: print('  WORST', vol, sorted(s for r, s, b in worst[:k]))
