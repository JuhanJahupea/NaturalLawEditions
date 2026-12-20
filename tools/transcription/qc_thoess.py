# qc_thoess.py [VOL ...]: checks of the transcription of the six Thomasius essays (HNR07, MIT05, KIR25, REL24, HAE97,
# MAG01; prompt TRANSCRIBE_PROMPT_THOESS.md): every scan has a file; printed pages in sequence; the markers in order;
# § numbers in sequence; catchwords against the next page's first word; side notes, footnotes, marks of doubt; and the
# share of a page's 8-letter sequences found in archive.org's djvu OCR of the same scan (work/thoess/ocr/<item>.xml).
import os, json, re, sys, collections, html, statistics, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
SCANS = {'HNR07': (13, 57), 'MIT05': (78, 211), 'KIR25': (189, 220), 'REL24': (21, 63), 'HAE97': (1, 48), 'MAG01': (1, 40)}
OCR = {'HNR07': '11224313bsb', 'MIT05': 'auserlesene', 'KIR25': '11246029bsb', 'REL24': '11246028bsb',
       'HAE97': 'bub_gb_tc8iWKzG2BEC', 'MAG01': 'per_witchcraft-in-europe-and-america_thomasius-christia_1701_965'}
OPEN = {'HNR07': ['UEBERSCHRIFT', 'BEGRIFF', 'VORREDE'], 'MIT05': ['TITULUS', 'ZEUGNISSE'], 'KIR25': ['UEBERSCHRIFT', 'ENDE'],
        'REL24': ['UEBERSCHRIFT', 'VORREDE'], 'HAE97': ['TITULUS', 'UEBERSCHRIFT', 'SUMMARIA', 'EPISTOLA'],
        'MAG01': ['TITULUS', 'SUMMARIA', 'EPISTOLA']}
def pages(vol):
    a, b = SCANS[vol]
    return [json.load(open(WORK + '/tr/%s/s%04d.json' % (vol, s))) for s in range(a, b + 1) if os.path.exists(WORK + '/tr/%s/s%04d.json' % (vol, s))]
def ocr(vol):
    x = open('%s/thoess/ocr/%s.xml' % (WORK, OCR[vol]), encoding='utf-8', errors='replace').read()
    return [html.unescape(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', o))) for o in re.split(r'<OBJECT ', x)[1:]]
def fold(s):
    s = re.sub(r'<[^<>\n]{0,20}>|\[[^\[\]\n]{0,40}\]', '', s); out = []
    for ch in s.lower():
        c = unicodedata.normalize('NFD', ch)[0]
        if c in 'ſf': c = 's'
        if c in 'uv': c = 'u'
        if c in 'ij': c = 'i'
        if 'a' <= c <= 'z': out.append(c)
    return ''.join(out)
def shingle(vol, P):
    O = ocr(vol); res = []
    for p in P:
        mine = fold(p.get('body', ''))
        if len(mine) < 300: continue
        o = fold(O[p['scan'] - 1]) if p['scan'] - 1 < len(O) else ''
        S = {o[i:i + 8] for i in range(len(o) - 7)}
        M = [mine[i:i + 8] for i in range(0, len(mine) - 7, 4)]
        res.append((round(sum(m in S for m in M) / len(M), 2), p['scan']))
    return res
def check(vol):
    a, b = SCANS[vol]; P = pages(vol)
    print('==', vol, len(P), 'page files;', dict(collections.Counter(p['kind'] for p in P)))
    print('missing scans', [s for s in range(a, b + 1) if not os.path.exists(WORK + '/tr/%s/s%04d.json' % (vol, s))])
    runs = []
    for p in P:
        m = re.fullmatch(r'(\d+)\s*\*?', p.get('page') or '')
        if not m: continue
        d = p['scan'] - int(m.group(1))
        if not runs or runs[-1][0] != d: runs.append([d, p['scan'], p['scan']])
        else: runs[-1][2] = p['scan']
    print('scan - page (offset, first scan, last scan):', runs)
    marks = [(m.group(1), p['scan']) for p in P for m in re.finditer(r'<<([A-Z]+)>>', p.get('body', '')) if m.group(1) not in ('P', 'INHALT')]
    print('opening markers:', marks, '' if [m for m, s in marks] == OPEN[vol] else '(expected %s)' % OPEN[vol])
    caps = [(int(m.group(1)), p['scan']) for p in P for m in re.finditer(r'<<CAP (\d+)>>', p.get('body', ''))]
    if caps: print('chapters:', caps, '| Inhalt:', [p['scan'] for p in P if '<<INHALT>>' in p.get('body', '')])
    secs = [(int(m.group(1)), p['scan']) for p in P for m in re.finditer(r'<<§ (\d+)>>', p.get('body', ''))]
    br = [(x, y) for x, y in zip(secs, secs[1:]) if y[0] != x[0] + 1]
    print('§:', len(secs), 'markers,', secs[0][0] if secs else '-', 'to', secs[-1][0] if secs else '-', '; breaks in sequence:', br[:40])
    cw = []
    for x, y in zip(P, P[1:]):
        c = re.sub(r'<[^>]+>', '', x.get('catch') or '').strip()
        if not c or y['kind'] in ('blank', 'other', 'title'): continue
        nb = re.sub(r'<<[^>]+>>|<[^>]+>|[\W_“”«]', '', y.get('body', '')).replace('ſ', 's').lower()
        cc = re.sub(r'[\W_]', '', c).replace('ſ', 's').lower()
        if nb and not nb.startswith(cc): cw.append((x['scan'], c, re.sub(r'<<[^>]+>>\n', '', y.get('body', ''))[:20]))
    print('catchwords that differ from the next first word:', len(cw), cw[:30])
    print('side notes', sum(len(p.get('margin', [])) for p in P), '; footnotes', sum(len(p.get('notes', [])) for p in P),
          '(marks %s)' % ' '.join(n.get('mark', '') for p in P for n in p.get('notes', [])),
          '; doubts [?]/[...]/[word?]:', [(p['scan'], len(re.findall(r'\[\?\]|\[\.\.\.\]|\[[^\]]+\?\]', p.get('body', '')))) for p in P if re.search(r'\[\?\]|\[\.\.\.\]|\[[^\]]+\?\]', p.get('body', ''))])
    sh = shingle(vol, P)
    if sh: print('OCR 8-grams: median', statistics.median(r[0] for r in sh), '; lowest', sorted(sh)[:8])
    print('notes_scan:', [(p['scan'], p['notes_scan'][:100]) for p in P if p.get('notes_scan')][:60])
if __name__ == '__main__':
    for v in sys.argv[1:] or list(SCANS): check(v)
