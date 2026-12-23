# psi_qc.py [--dir PSI67]: checks of the transcription of Pufendorf, De statu imperii Germanici ("Veronae, apud Franciscum
# Giulium" 1667; Staatsbibliothek zu Berlin PPN575569220; siglum PSI67), work/pufendorf_statu/tr/PSI67/s<NNNN>.json:
# every scan 7-264 has a file; printed pages 1-234 once each, page = scan - 30; the markers EPISTOLA (scan 9), INDEX (29),
# TEXTUS (31) and CAPUT 1-8 at the scans the Index gives (pp. 1, 28, 59, 79, 94, 150, 171, 200); the § markers 1-n in order
# in each chapter, against the number of §§ in Bohun's translation (work/pufendorf_statu/english.json); catchwords against the
# next page's first word. The witness check: share of a page's 8-letter sequences (accents folded, long s and f as one
# letter, u and v as one) found anywhere in archive.org's OCR of the Verona 1668 edition (bub_gb_5zdnxCnLq_8C and
# bub_gb_9bFDAAAAcAAJ; the 1668 text is enlarged, so a low share can be the 1668 change, not a reading error).
import os, json, re, sys, collections, statistics, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
D = os.path.join(WORK, 'pufendorf_statu')
VOL = sys.argv[sys.argv.index('--dir') + 1] if '--dir' in sys.argv else 'PSI67'
TR = os.path.join(D, 'tr', VOL)
SCANS = list(range(7, 265))
CAPUT = {1: 31, 2: 58, 3: 89, 4: 109, 5: 124, 6: 180, 7: 201, 8: 230}   # scan = page + 30, pages from the Index

def fold(s):
    s = re.sub(r'<<[^>]*>>|<[^<>\n]{0,20}>|\[[^\[\]\n]{0,40}\]', '', s); out = []
    for ch in s.lower():
        c = unicodedata.normalize('NFD', ch)[0]
        if c in 'ſf': c = 's'
        if c in 'uv': c = 'u'
        if c == 'j': c = 'i'
        if 'a' <= c <= 'z': out.append(c)
    return ''.join(out)

def pages():
    return [json.load(open(os.path.join(TR, 's%04d.json' % s))) for s in SCANS if os.path.exists(os.path.join(TR, 's%04d.json' % s))]

if __name__ == '__main__':
    P = pages(); print(len(P), 'page files in', TR, dict(collections.Counter(p.get('kind') for p in P)))
    print('missing scans', [s for s in SCANS if not os.path.exists(os.path.join(TR, 's%04d.json' % s))])
    print('page numbers other than scan - 30 (scans 31-264):', [(p['scan'], p.get('page')) for p in P if p['scan'] >= 31 and p.get('page') != str(p['scan'] - 30)])
    print('page numbers in the front matter:', [(p['scan'], p.get('page')) for p in P if p['scan'] < 31 and p.get('page')])
    nums = collections.Counter(p['page'] for p in P if p.get('page'))
    print('repeated page numbers:', [n for n, c in nums.items() if c > 1])
    marks = [(m.group(1), p['scan']) for p in P for m in re.finditer(r'<<([A-Z]+)(?: (\d+))?>>', p.get('body', '')) if m.group(1) != 'CAPUT']
    want = [('EPISTOLA', 9), ('INDEX', 29), ('TEXTUS', 31)]
    print('markers:', marks, '' if marks == want else '(expected %s)' % want)
    caps = [(int(m.group(1)), p['scan']) for p in P for m in re.finditer(r'<<CAPUT (\d+)>>', p.get('body', ''))]
    print('CAPUT markers not at the Index\'s scans:', [c for c in caps if CAPUT.get(c[0]) != c[1]], 'missing', sorted(set(CAPUT) - {c for c, s in caps}))
    try:
        E = json.load(open(os.path.join(D, 'english.json')))
        BOHUN = collections.Counter(u['chapter'] for u in E['units'] if u.get('section'))
    except Exception:
        BOHUN = {}
    seq = []; ch = 0
    for p in P:
        for m in re.finditer(r'<<CAPUT (\d+)>>|<<§ (\d+)>>', p.get('body', '')):
            if m.group(1): ch = int(m.group(1)); seq.append((ch, None, p['scan']))
            else: seq.append((ch, int(m.group(2)), p['scan']))
    for c in range(1, 9):
        ns = [(n, s) for cc, n, s in seq if cc == c and n is not None]
        bad = [x for k, x in enumerate(ns) if x[0] != k + 1]
        print('chap. %d: %d § markers; Bohun %s; out of sequence %s' % (c, len(ns), BOHUN.get(str(c), BOHUN.get(c, '?')), bad[:6]))
    cw = []
    for a, b in zip(P, P[1:]):
        c = re.sub(r'<[^>]+>', '', a.get('catch') or '').strip()
        if b['scan'] != a['scan'] + 1: continue
        if not c:
            if a['scan'] >= 9 and a.get('kind') in ('text', 'letter') and b.get('kind') in ('text', 'letter'): cw.append((a['scan'], 'no catchword'))
            continue
        nb = re.sub(r'<<[^>]+>>|<[^>]+>|[\W_“]', '', b.get('body', '')).replace('ſ', 's').lower()
        cc = re.sub(r'[\W_]', '', c).replace('ſ', 's').lower()
        if nb and not nb.startswith(cc): cw.append((a['scan'], c, b.get('body', '')[:20]))
    print('catchwords that differ from the next first word:', len(cw), cw[:30])
    print('margin notes', sum(len(p.get('margin', [])) for p in P), '; footnotes', sum(len(p.get('notes', [])) for p in P),
          '; doubts [?]/[...]:', sum(len(re.findall(r'\[\?\]|\[\.\.\.\]|\[[^\]]+\?\]', p.get('body', ''))) for p in P))
    print('notes_scan:', [(p['scan'], p['notes_scan'][:80]) for p in P if p.get('notes_scan')][:60])
    # witness: the Verona 1668 OCR
    O = set()
    for f in ('ia/bub_gb_5zdnxCnLq_8C/bub_gb_5zdnxCnLq_8C_djvu.txt', 'ia/bub_gb_9bFDAAAAcAAJ/bub_gb_9bFDAAAAcAAJ_djvu.txt'):
        fn = os.path.join(D, f)
        if os.path.exists(fn):
            o = fold(open(fn, encoding='utf-8', errors='replace').read()); O |= {o[i:i + 8] for i in range(len(o) - 7)}
    res = []
    for p in P:
        mine = fold(p.get('body', ''))
        if len(mine) < 300 or not O: continue
        M = [mine[i:i + 8] for i in range(0, len(mine) - 7, 4)]
        res.append((round(sum(m in O for m in M) / len(M), 2), p['scan']))
    if res:
        res.sort(); print('witness 1668 OCR: %d pages; median %.2f; lowest %s' % (len(res), statistics.median(r[0] for r in res), res[:15]))
