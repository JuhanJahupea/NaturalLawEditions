# djn_qc.py: checks of the transcription of Pufendorf, De jure naturae et gentium (Amsterdam 1688; Carnegie facsimile, DLI scan
# in.ernet.dli.2015.88506; siglum DJN88), work/djng/tr/DJN88/s<NNNN>.json (scans 74-1011):
#  - every scan has a file; printed page = scan - 81 (pp. 2-928; p. 1 unnumbered), the Index capitum pp. 929-930;
#  - the markers: PRAEFATIO 1684 (scan 76), PRAEFATIO 1672 (78), LIBER 1-8 in order, CAPUT 1-n in each book (9, 6, 9, 13, 13, 3,
#    9, 12), INDEX (1010); the §§ of each chapter 1-n in order; as many summary items as §§; the § counts of Barbeyrac's French
#    (texts/pufendorf-barbeyrac-1734) beside them;
#  - running heads: "LIBRI <book>." on even pages, "CAPUT <chap>." on odd pages, against the book and chapter the page is in;
#  - catchwords against the next page's first word;
#  - witnesses: share of a page's 8-letter sequences (accents folded, long s and f as one letter, u and v, i and j as one) found in
#    (a) the DLI OCR of the same leaf and its neighbours (the same print: a low share points to a misread or misplaced page),
#    (b) the OCR of Frankfurt 1706 (bub_gb_eLx22JS4RcAC) and (c) of Lund 1672 (samuelispufendor1672pufe), anywhere in the book.
#    1672 lacks the 1684 additions, so a low 1672 share marks an addition, not an error.
# Writes work/djng/qc.json (per page shares and the lists) and prints a summary.
import os, json, re, sys, collections, statistics, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
D = os.path.join(WORK, 'djng')
TR = os.path.join(D, 'tr', 'DJN88')
SCANS = list(range(74, 1012))
CHAPS = {1: 9, 2: 6, 3: 9, 4: 13, 5: 13, 6: 3, 7: 9, 8: 12}
ROM = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII']

def fold(s):
    s = re.sub(r'<<[^>]*>>|<[^<>\n]{0,20}>|\[[^\[\]\n]{0,40}\]', '', s); out = []
    for ch in s.lower():
        c = unicodedata.normalize('NFD', ch)[0]
        if c in 'ſf': c = 's'
        if c in 'uv': c = 'u'
        if c == 'j': c = 'i'
        if 'a' <= c <= 'z': out.append(c)
    return ''.join(out)

def grams(t, step=1): return {t[i:i + 8] for i in range(0, len(t) - 7, step)}

def pages():
    return [json.load(open(os.path.join(TR, 's%04d.json' % s))) for s in SCANS if os.path.exists(os.path.join(TR, 's%04d.json' % s))]

def barbeyrac():
    """§ count per (book, chapter) in Barbeyrac's French."""
    out = {}; b = c = 0
    for v in ('T1', 'T2'):
        for p in json.load(open(os.path.join(ROOT, 'texts', 'pufendorf-barbeyrac-1734', 'PUF34%s.json' % v)))['pages']:
            for m in re.finditer(r'<<(LIVRE|CHAP|§) (\d+)>>', p.get('body', '')):
                k, n = m.group(1), int(m.group(2))
                if k == 'LIVRE': b = n
                elif k == 'CHAP': c = n; out[(b, c)] = 0
                elif b: out[(b, c)] = max(out[(b, c)], n)
    return out

if __name__ == '__main__':
    P = pages(); R = {}
    print(len(P), 'page files;', dict(collections.Counter(p.get('kind') for p in P)))
    R['missing'] = [s for s in SCANS if not os.path.exists(os.path.join(TR, 's%04d.json' % s))]
    want = lambda s: str(s - 81) if 83 <= s <= 1011 else ''
    R['pages'] = [(p['scan'], p.get('page'), want(p['scan'])) for p in P if (p.get('page') or '') != want(p['scan'])]
    print('missing scans', R['missing']); print('page numbers other than expected:', len(R['pages']), R['pages'][:30])
    # markers and structure
    seq = []; book = chap = 0; units = collections.OrderedDict(); summ = collections.Counter(); heads = []
    mode = None
    for p in P:
        L = p.get('body', '').split('\n')
        hb, hc = book, chap   # the book and chapter at the top of the page
        for i, ln in enumerate(L, 1):
            m = re.match(r'<<([A-Z§]+)(?: (\d+))?>>$', ln.strip())
            if m:
                k, n = m.group(1), int(m.group(2)) if m.group(2) else None; mode = k
                if k not in ('§', 'P', 'SUMMARIUM'): seq.append((k, n, p['scan']))
                if k == 'LIBER': book = n; chap = 0
                elif k == 'CAPUT': chap = n; units[(book, chap)] = []
                elif k == '§': units.setdefault((book, chap), []).append((n, p['scan']))
                continue
            if mode == 'SUMMARIUM' and re.match(r'(?:<i>)?\d+\s*[.,]', ln.strip()): summ[(book, chap)] += 1
        h = re.sub(r'\s+', ' ', (p.get('head') or '').strip())
        pg = p.get('page') or ''
        if pg.isdigit() and p['scan'] <= 1009 and h:
            n = int(pg)
            exp = ('LIBRI %s.' % ROM[hb]) if n % 2 == 0 else ('CAPUT %s.' % ROM[hc] if hc else '')
            alt = ('LIBRI %s.' % ROM[book]) if n % 2 == 0 else ('CAPUT %s.' % ROM[chap])
            hh = h.replace('PRIMUM', 'I')
            if hh not in (exp, alt): heads.append((p['scan'], pg, h, exp))
    caps = collections.defaultdict(list)
    for k, n, s in seq:
        if k == 'LIBER': cur = n
        if k == 'CAPUT': caps[cur].append(n)
    print('markers (not § / P / SUMMARIUM):', [(k, n, s) for k, n, s in seq if k != 'CAPUT'])
    for b in range(1, 9):
        c = caps.get(b, []); print('book %d: chapters %s%s' % (b, c, '' if c == list(range(1, CHAPS[b] + 1)) else '  <-- expected 1-%d' % CHAPS[b]))
    BB = barbeyrac(); R['chapters'] = []
    for (b, c), ns in units.items():
        nums = [n for n, s in ns]; bad = [(n, s) for k, (n, s) in enumerate(ns) if n != k + 1]
        row = {'chap': '%s.%d' % (ROM[b], c), 'paras': len(nums), 'summary': summ.get((b, c), 0), 'barbeyrac': BB.get((b, c)), 'out_of_sequence': bad[:8],
               'scan': ns[0][1] if ns else None}
        R['chapters'].append(row)
    print('chapters: %d; §§ %d; Barbeyrac §§ %d' % (len(R['chapters']), sum(r['paras'] for r in R['chapters']), sum(v for v in BB.values())))
    for r in R['chapters']:
        if r['out_of_sequence'] or r['summary'] != r['paras'] or r['barbeyrac'] != r['paras']:
            print('  %-8s §§ %3d  summary %3d  Barbeyrac %s  out of sequence %s' % (r['chap'], r['paras'], r['summary'], r['barbeyrac'], r['out_of_sequence']))
    R['heads'] = heads; print('running heads other than expected:', len(heads), heads[:40])
    cw = []
    for a, b in zip(P, P[1:]):
        c = re.sub(r'<[^>]+>', '', a.get('catch') or '').strip()
        if b['scan'] != a['scan'] + 1 or a['scan'] < 76: continue
        if not c:
            if a.get('kind') in ('text', 'preface') and b.get('kind') in ('text', 'preface'): cw.append((a['scan'], 'no catchword'))
            continue
        nb = fold(re.sub(r'<<[^>]+>>', '', b.get('body', ''))); cc = fold(c)
        if nb and cc and not nb.startswith(cc): cw.append((a['scan'], c, re.sub(r'<<[^>]+>>\n?', '', b.get('body', ''))[:24]))
    R['catch'] = cw; print('catchwords that differ from the next first word:', len(cw), cw[:40])
    print('margin notes', sum(len(p.get('margin', [])) for p in P), '; footnotes', sum(len(p.get('notes', [])) for p in P),
          '; doubts [?]/[...]:', sum(len(re.findall(r'\[\?\]|\[\.\.\.\]|\[[^\]]+\?\]', p.get('body', ''))) for p in P))
    # witnesses
    O = json.load(open(os.path.join(D, 'ocr', 'dli88506.json')))['leaves']
    OL = {x['leaf']: grams(fold(' '.join(x['lines']))) for x in O}
    W = {}
    for name in ('rome1706', 'bpl1672'):
        t = fold(' '.join(l for x in json.load(open(os.path.join(D, 'ocr', name + '.json')))['leaves'] for l in x['lines'])); W[name] = grams(t)
    res = []
    for p in P:
        mine = fold(p.get('body', ''))
        if len(mine) < 300: continue
        M = [mine[i:i + 8] for i in range(0, len(mine) - 7, 4)]; s = p['scan']
        same = OL.get(s, set()) | OL.get(s - 1, set()) | OL.get(s + 1, set())
        own = sum(m in OL.get(s, set()) for m in M) / len(M)
        res.append({'scan': s, 'dli': round(sum(m in same for m in M) / len(M), 3), 'dli_own': round(own, 3),
                    'h1706': round(sum(m in W['rome1706'] for m in M) / len(M), 3), 'l1672': round(sum(m in W['bpl1672'] for m in M) / len(M), 3)})
    R['witness'] = res
    for k in ('dli', 'h1706', 'l1672'):
        v = sorted((r[k], r['scan']) for r in res)
        print('witness %s: %d pages; median %.2f; lowest %s' % (k, len(v), statistics.median(x[0] for x in v), v[:12]))
    lowown = [(r['scan'], r['dli_own'], r['dli']) for r in res if r['dli'] - r['dli_own'] > 0.15]
    print('pages that match a neighbouring leaf better than their own:', lowown[:20])
    json.dump(R, open(os.path.join(D, 'qc.json'), 'w'), ensure_ascii=False, indent=0)
