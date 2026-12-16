# qc_praedae.py [--pages k]: checks of the transcriptions of Grotius, De jure praedae (ed. Hamaker, The Hague 1868; HAM68) and
# Mare liberum (Leiden 1609; MLB09): every listed scan has a file; printed page numbers in order; CAP markers in order; footnote
# calls [^n] against the notes of the page (HAM68); marks of doubt; Greek; and each page's words against the OCR. A word of five
# letters or more (accents folded, long s and f as one letter) is a suspect when the OCR has it neither on the same leaf or its
# neighbours (HAM68: the hOCR of the base scan) nor anywhere in the check copy (HAM68: the Harvard scan
# ledroitdeprised02hamagoog; MLB09: the whole djvu text of the base and of the 1618 edition, bub_gb_9AutU4aFPyAC).
# With --pages k: the k worst pages of each volume by suspects per 100 words, for a second reading.
import os, sys, json, glob, re, gzip, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
from ocr_index import fold
SCANS = {'HAM68': [20] + list(range(25, 366)) + list(range(367, 384)), 'MLB09': list(range(12, 92))}
def W(s): return {w for w in fold(re.sub(r'\[\^[^\]]*\]', ' ', s)).split() if len(w) >= 5}
def load(vol): return [json.load(open(f)) for f in sorted(glob.glob(WORK + '/tr/%s/s*.json' % vol))]
def text_of(p):
    m = [x['text'] if isinstance(x, dict) else str(x) for x in p.get('margin', [])]
    t = p.get('body', '') + '\n' + '\n'.join([n['text'] for n in p.get('notes', [])] + m)
    return re.sub(r'-\n(?:<<[^>]*>>\n)?', '', re.sub(r'</?i>', '', t))
def vocab(path): return W(re.sub(r'-\s*\n\s*', '', open(path, errors='replace').read()))
def ocr_pages():
    pi = json.loads(gzip.open(WORK + '/scans/ocr/HAM68_hocr_pageindex.json.gz').read())
    tx = gzip.open(WORK + '/scans/ocr/HAM68_hocr_searchtext.txt.gz').read().decode('utf-8')
    return [re.sub(r'-\s*\n\s*', '', tx[a:b]) for a, b, *_ in pi]
def suspects(vol, P):
    out = {}
    if vol == 'HAM68':
        pages = ocr_pages(); VC = vocab(WORK + '/praedae/ham_harvard_djvu.txt')
        for p in P:
            i = p['scan'] - 1; V = VC.union(*(W(pages[j]) for j in (i - 1, i, i + 1) if 0 <= j < len(pages)))
            ws = W(text_of(p)); out[p['scan']] = (len(ws), sorted(w for w in ws if w not in V))
    else:
        V = vocab(WORK + '/praedae/ml09.djvu.txt') | vocab(WORK + '/praedae/ml18_djvu.txt')
        for p in P:
            ws = W(text_of(p)); out[p['scan']] = (len(ws), sorted(w for w in ws if w not in V))
    return out
if __name__ == '__main__':
    k = int(sys.argv[sys.argv.index('--pages') + 1]) if '--pages' in sys.argv else 0
    for vol in SCANS:
        P = load(vol)
        if not P: continue
        print(vol, len(P), 'files;', dict(collections.Counter(p['kind'] for p in P)),
              'missing', [s for s in SCANS[vol] if not os.path.exists(WORK + '/tr/%s/s%04d.json' % (vol, s))][:40])
        seq = [(p['scan'], p['page']) for p in P if str(p.get('page', '')).strip().isdigit()]
        print('  printed pages %d (%s-%s); steps other than +1:' % (len(seq), seq[0][1] if seq else '', seq[-1][1] if seq else ''),
              [(a, b) for a, b in zip(seq, seq[1:]) if int(b[1]) != int(a[1]) + 1][:30])
        caps = [(int(m.group(1)), p['scan']) for p in P for m in re.finditer(r'<<CAP (\d+)>>', p.get('body', ''))]
        print('  CAP markers:', caps)
        marks = collections.Counter(m for p in P for m in re.findall(r'<<([A-Z§]+)', p.get('body', '')))
        print('  markers:', dict(marks))
        if vol == 'HAM68':
            bad = []
            for p in P:
                calls = re.findall(r'\[\^([^\]]+)\]', p.get('body', '') + ' '.join(x['text'] if isinstance(x, dict) else '' for x in p.get('margin', [])))
                notes = [n['mark'] for n in p.get('notes', []) if n.get('mark') != 'cont']
                if calls != notes: bad.append((p['scan'], calls, notes))
            print('  pages whose calls differ from their notes:', len(bad), bad[:15])
            print('  notes', sum(len(p.get('notes', [])) for p in P), '; continued', sum(1 for p in P for n in p.get('notes', []) if n.get('mark') == 'cont'),
                  '; margins', sum(len(p.get('margin', [])) for p in P))
        doubt = sorted(((len(re.findall(r'\[(?:\?|\.\.\.|[^\]\^\n]{1,40}\?)\]', text_of(p))), p['scan']) for p in P), reverse=True)
        print('  marks of doubt:', sum(d for d, s in doubt), 'on', sum(1 for d, s in doubt if d), 'pages; most', [(s, d) for d, s in doubt if d][:15])
        gk = sorted(((len(re.findall(r'[Ͱ-Ͽἀ-῿]', text_of(p))), p['scan']) for p in P), reverse=True)
        print('  pages with Greek:', sum(1 for g, s in gk if g), [(s, g) for g, s in gk if g][:20])
        S = suspects(vol, P); n = sum(a for a, b in S.values()); x = sum(len(b) for a, b in S.values())
        print('  suspects: %d of %d words (%.1f%%)' % (x, n, 100 * x / max(n, 1)))
        worst = sorted(((100 * len(b) / max(a, 1), s, b) for s, (a, b) in S.items() if a >= 20), reverse=True)
        for r, s, b in worst[:k or 10]: print('   s%04d %.1f' % (s, r), b[:12])
        if k: print('  WORST', vol, sorted(s for r, s, b in worst[:k]))
