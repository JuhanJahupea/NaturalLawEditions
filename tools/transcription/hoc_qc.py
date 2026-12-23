# hoc_qc.py [VOL ...] [--dir SUFFIX]: checks of the transcription of rank 41 (Hutcheson's occasional writings; work folder
# work/hutcheson_occasional, files tr/<VOL>/s<NNNN>.json, sigla HLC29, HDJ25, HBL35, HCP35). The scans to expect are those of
# the transcription batches in work/hutcheson_occasional/batches.json. Checks: every scan has a file; printed page numbers
# against the scan (HLC29: page = scan - 8; HBL35: page = scan - 8 from p. 1; HCP35: page = scan; HDJ25: the page of each
# leaf, in whichever piece shows it); the markers (<<NO n>> at the scans where each paper begins; <<PREFACE>>, <<LETTER n>> in
# order and <<POSTSCRIPT>> in HBL35; <<TEXT>> in HCP35); catchwords against the next page's first word; in HDJ25, lines written
# twice at the cut between two pieces of a column. The witness check: the share of a page's 8-letter sequences (long s and f
# as one letter, u and v, i and j as one) found in archive.org's OCR of the same print (other copies and reissues of the same
# sheets included) and in the OCR of the later prints. A low share against the same print is a reading to look at; against a
# later print it can be a variant. --dir SUFFIX reads tr/<VOL><SUFFIX> (for a test folder). Run with python3 -I.
import os, json, re, sys, collections, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
D = os.path.join(WORK, 'hutcheson_occasional')
SUF = sys.argv[sys.argv.index('--dir') + 1] if '--dir' in sys.argv else ''
ARGS = [a for k, a in enumerate(sys.argv[1:], 1) if not a.startswith('--') and sys.argv[k - 1] != '--dir']
B = json.load(open(os.path.join(D, 'batches.json'), encoding='utf-8'))

def ia(*ids): return [os.path.join(D, 'ia', i, i + '_djvu.txt') for i in ids]
E29 = 'bim_eighteenth-century_a-collection-of-letters-_arbuckle-james_1729_'
E34 = 'bim_eighteenth-century_hibernicuss-letters-or_arbuckle-james_1734_'
LATER_LF = ia('bim_eighteenth-century_reflections-upon-laughte_hutcheson-francis_1750', 'bim_eighteenth-century_letters-concerning-the-t_burnet-gilbert_1772')
SAME29 = ia(E29 + '1', E29 + '2', E34 + '1', E34 + '2', 'acollectionlett00arbugoog', 'acollectionlett01arbugoog', 'hibernicusslett00arbugoog')
WIT = {
    'HLC29': (SAME29, LATER_LF),
    'HDJ25': (ia('dublinweeklyjou00unkngoog'), SAME29 + LATER_LF),
    'HBL35': (ia('bim_eighteenth-century_letters-between-the-late_burnet-gilbert_1735'), ia('bim_eighteenth-century_letters-concerning-the-t_burnet-gilbert_1772')),
    'HCP35': (ia('bim_eighteenth-century_considerations-on-patron_hutcheson-francis_1735'), ia('bim_eighteenth-century_considerations-on-patron_hutcheson-francis_1774')),
}
NO = {'HLC29': {10: 85, 11: 95, 12: 104, 45: 378, 46: 390, 47: 402}, 'HDJ25': {10: 311, 11: 351, 12: 391, 45: 1711, 46: 1751, 47: 1791}}
# the printed page numbers of the newspaper's leaves; the first page of an issue (leaves 31, 35, 39, 171, 175, 179: pp. 37, 41,
# 45, 179, 183, 187) prints none
DJPAGE = {32: 38, 36: 42, 40: 46, 41: 47, 172: 180, 173: 181, 176: 184, 177: 185, 180: 188, 181: 189}

def fold(s):
    s = re.sub(r'<<[^>]*>>|<[^<>\n]{0,20}>|\[[^\[\]\n]{0,40}\]', '', s); out = []
    for c in s.lower():
        if c in 'ſf': c = 's'
        if c == 'v': c = 'u'
        if c == 'j': c = 'i'
        if 'a' <= c <= 'z': out.append(c)
    return ''.join(out)

def grams(files):
    G = set()
    for fn in files:
        if os.path.exists(fn):
            o = fold(open(fn, encoding='utf-8', errors='replace').read()); G |= {o[i:i + 8] for i in range(len(o) - 7)}
    return G

def share(text, G):
    mine = fold(text)
    if len(mine) < 200 or not G: return None
    M = [mine[i:i + 8] for i in range(0, len(mine) - 7, 4)]
    return round(sum(m in G for m in M) / len(M), 2)

def expected(vol):
    return sorted({s for b in B[vol]['transcription']['batches'] for s in b['scans']})

def plain(s): return re.sub(r'<<[^>]+>>|<[^>]+>|[\W_“”"]', '', s).lower()

def check(vol):
    TR = os.path.join(D, 'tr', vol + SUF); S = expected(vol)
    P = [json.load(open(os.path.join(TR, 's%04d.json' % s), encoding='utf-8')) for s in S if os.path.exists(os.path.join(TR, 's%04d.json' % s))]
    print('== %s: %d of %d files in %s %s' % (vol, len(P), len(S), TR, dict(collections.Counter(p.get('kind') for p in P))))
    print('missing scans', [s for s in S if not os.path.exists(os.path.join(TR, 's%04d.json' % s))])
    if vol in ('HLC29', 'HBL35'):
        print('page numbers other than scan - 8:', [(p['scan'], p.get('page')) for p in P if p.get('page', '').isdigit() and p['page'] != str(p['scan'] - 8)])
    if vol == 'HCP35':
        print('page numbers other than scan:', [(p['scan'], p.get('page')) for p in P if p.get('page') and p['page'] != str(p['scan'])])
    if vol == 'HDJ25':
        byleaf = collections.defaultdict(list)
        for p in P:
            if p.get('page'): byleaf[p['scan'] // 10].append(p['page'])
        print('page numbers of the leaves, where not as expected:', {l: v for l, v in byleaf.items() if v != [str(DJPAGE.get(l))]}, '; leaves without one', sorted(set(DJPAGE) - set(byleaf)))
        print('pieces with no letter text (kind other):', [p['scan'] for p in P if p.get('kind') == 'other'])
    nums = collections.Counter(p['page'] for p in P if p.get('page'))
    print('repeated page numbers:', [n for n, c in nums.items() if c > 1])
    marks = [(m.group(1), int(m.group(2)) if m.group(2) else None, p['scan']) for p in P for m in re.finditer(r'<<([A-Z]+)(?: (\d+))?>>', p.get('body', '')) if m.group(1) not in ('P', 'H')]
    if vol in NO:
        got = {n: s for k, n, s in marks if k == 'NO'}
        print('NO markers:', got, 'wrong or missing:', {n: s for n, s in NO[vol].items() if got.get(n) != s})
    if vol == 'HBL35':
        seq = [(k, n) for k, n, s in marks]
        L = [n for k, n in seq if k == 'LETTER']
        print('markers:', [(k, n, s) for k, n, s in marks])
        print('LETTER numbers out of sequence:', [n for i, n in enumerate(L) if n != i + 1], '; PREFACE', sum(k == 'PREFACE' for k, n in seq), '; POSTSCRIPT', sum(k == 'POSTSCRIPT' for k, n in seq))
    if vol == 'HCP35':
        print('markers:', [(k, n, s) for k, n, s in marks], '(expected TEXT at scan 3)')
    other = [(k, s) for k, n, s in marks if k not in ('NO', 'LETTER', 'PREFACE', 'POSTSCRIPT', 'TEXT')]
    if other: print('unknown markers:', other)
    print('<<P>> %d, <<H>> %d' % (sum(p.get('body', '').count('<<P>>') for p in P), sum(p.get('body', '').count('<<H>>') for p in P)))
    if vol != 'HDJ25':
        cw = []
        for a, b in zip(P, P[1:]):
            if b['scan'] != a['scan'] + 1: continue
            c = plain(a.get('catch') or '')
            if not c:
                if a.get('kind') in ('text', 'preface') and b.get('kind') in ('text', 'preface'): cw.append((a['scan'], 'no catchword'))
                continue
            nb = plain(b.get('body', ''))
            if nb and not nb.startswith(c): cw.append((a['scan'], a.get('catch'), re.sub(r'<<[^>]+>>\n?', '', b.get('body', ''))[:20]))
        print('catchwords that differ from the next first word:', len(cw), cw[:30])
    else:
        dup = []
        for a, b in zip(P, P[1:]):
            if b['scan'] != a['scan'] + 1: continue
            la = [plain(x) for x in a.get('body', '').split('\n') if plain(x)][-2:]
            lb = [plain(x) for x in b.get('body', '').split('\n') if plain(x)][:2]
            if set(la) & set(lb): dup.append((a['scan'], b['scan']))
        print('a line in two pieces:', dup)
    print('footnotes', sum(len(p.get('notes', [])) for p in P), '; side notes', sum(len(p.get('margin', [])) for p in P),
          '; doubts [?]/[...]:', sum(len(re.findall(r'\[\?\]|\[\.\.\.\]|\[[^\]]+\?\]', p.get('body', ''))) for p in P))
    print('notes_scan:', [(p['scan'], p['notes_scan'][:90]) for p in P if p.get('notes_scan')][:60])
    same, later = (grams(f) for f in WIT[vol])
    res = []
    for p in P:
        t = p.get('body', '') + '\n' + '\n'.join(n.get('text', '') for n in p.get('notes', []))
        a, b = share(t, same), share(t, later)
        if a is not None: res.append((a, b, p['scan']))
    if res:
        res.sort()
        print('witness, same print: %d pages, median %.2f; lowest %s' % (len(res), statistics.median(r[0] for r in res), [(r[2], r[0]) for r in res[:12]]))
        lr = sorted((r[1], r[2]) for r in res if r[1] is not None)
        if lr: print('witness, later prints: median %.2f; lowest %s' % (statistics.median(r[0] for r in lr), [(s, a) for a, s in lr[:12]]))

if __name__ == '__main__':
    for vol in (ARGS or ['HLC29', 'HDJ25', 'HBL35', 'HCP35']):
        check(vol)
