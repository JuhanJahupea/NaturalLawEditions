# djn_1672.py <mode>: the additions of 1684 in Pufendorf, De jure naturae et gentium (Amsterdam 1688; edition
# pufendorf-de-jure-naturae-1688), found by a collation of its text with the OCR of the first edition, Lund 1672 (archive.org
# samuelispufendor1672pufe, the Boston Public Library copy). The 1688 print reprints the second edition (Frankfurt 1684), which
# Pufendorf enlarged by more than a quarter; it does not mark the additions. Run with python3 -I (the OCR is downloaded data).
#   lines     the OCR lines of the 1672 and Frankfurt 1706 scans with their boxes, from the djvu.xml files
#             (work/djng/collate/lines_1672.json, lines_1706.json)
#   collate   the alignment and the candidate additions (work/djng/collate/collation.json)
#   checks    the boundary check: 40 candidates with the 1688 text, the 1672 OCR of the place and a crop of the 1672 page
#             (work/djng/collate/check/), and the reader's job line (jobs.json)
#   layer     the layer editions/<ed>/layers/additions-1684.json, with the readers' verdicts (check/out_*.json), and the share
#             of each § that is added (work/djng/collate/units.json)
# Method (collate). Both texts are read as letters only: lower case, accents off, long s and f as s, t as c, l as i, j and y as i,
# v as u (the letters the OCR of 1672 confuses), æ and œ as ae and oe; Greek, figures and stops left out. The 1672 OCR drops the
# running head (the first line of a page) and the catchword or signature (a last line under 15 characters). The 1688 text is the
# units of text.json in order (the preface of 1672, the headings and the §§; not the title, the preface of 1684 or the Index).
# Anchors: 10-letter sequences found once in each text, kept in order (the longest increasing chain) and where three others
# stand on the same diagonal near them; each anchor is extended letter by letter. Between two anchors the same is done with
# sequences of 7 and then 5 letters found once in the two stretches. A stretch of 1688 that no anchor covers is an addition
# when it has 20 letters or more and the 1672 stretch between the same anchors is no longer than a quarter of it and 4 letters
# (OCR noise, a running head missed). A stretch where 1672 has more is a rewriting or a passage the OCR could not read; it is
# counted, not listed. An addition whose 12-letter sequences stand elsewhere in 1672 (0.4 of them or more) was moved, not
# added: counted, not listed. Each addition is cut to whole words and to the units it runs over.
import bisect, collections, json, os, re, sys, unicodedata, urllib.request, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = 'pufendorf-de-jure-naturae-1688'
W = os.path.join(ROOT, 'work', 'djng', 'collate')
TEXT = os.path.join(ROOT, 'editions', ED, 'text.json')
XML = {'1672': os.path.join(ROOT, 'work', 'djng', 'ia', 'samuelispufendor1672pufe', 'samuelispufendor1672pufe_djvu.xml'),
       '1706': os.path.join(ROOT, 'work', 'djng', 'ia', 'bub_gb_eLx22JS4RcAC', 'bub_gb_eLx22JS4RcAC_djvu.xml')}
IA = {'1672': 'samuelispufendor1672pufe', '1706': 'bub_gb_eLx22JS4RcAC'}
LINK = 'https://archive.org/details/%s/page/n%d/mode/1up'
MAP = {'f': 's', 't': 'c', 'l': 'i', 'j': 'i', 'y': 'i', 'v': 'u'}
MIN_ADD = 20
UNITS_OUT = ('Tit', 'Praef2', 'Index')


def fold(s):
    """the letters of s, folded, with the index in s of each"""
    out, pos = [], []
    for i, ch in enumerate(s):
        c = ch.lower()
        if c == 'æ': cs = 'ae'
        elif c == 'œ': cs = 'oe'
        elif c == 'ſ': cs = 's'
        else:
            c = unicodedata.normalize('NFD', c)[0]
            if not 'a' <= c <= 'z': continue
            cs = c
        for c in cs: out.append(MAP.get(c, c)); pos.append(i)
    return ''.join(out), pos


def lines_mode():
    import xml.etree.ElementTree as ET
    os.makedirs(W, exist_ok=True)
    for year, src in XML.items():
        leaves = []; leaf = -1
        for ev, el in ET.iterparse(src, events=('start', 'end')):
            if ev == 'start' and el.tag == 'OBJECT':
                leaf += 1; cur = {'leaf': leaf, 'w': int(el.get('width') or 0), 'h': int(el.get('height') or 0), 'lines': []}
            elif ev == 'end' and el.tag == 'LINE':
                ws = [(w.text or '').strip() for w in el.iter('WORD')]
                bx = [[int(v) for v in w.get('coords').split(',')] for w in el.iter('WORD') if w.get('coords')]
                if bx:
                    cur['lines'].append({'t': ' '.join(x for x in ws if x),
                                         'box': [min(b[0] for b in bx), min(b[3] for b in bx), max(b[2] for b in bx), max(b[1] for b in bx)]})
                el.clear()
            elif ev == 'end' and el.tag == 'OBJECT':
                leaves.append(cur); el.clear()
        fn = os.path.join(W, 'lines_%s.json' % year)
        json.dump({'source': os.path.basename(src), 'ia': IA[year], 'leaves': leaves}, open(fn, 'w'), ensure_ascii=False)
        print(fn, len(leaves), 'leaves')


def body_lines(lf):
    """the lines of a page that carry text: the running head (first line) and a short last line (catchword, signature) left out"""
    L = list(range(len(lf['lines'])))
    if L and re.search(r'(?i)libr|capu|cap\.|lib\.', lf['lines'][L[0]]['t']) and len(lf['lines'][L[0]]['t']) < 40: L = L[1:]
    while L and len(lf['lines'][L[-1]]['t'].strip()) < 15: L = L[:-1]
    return L


def stream(year):
    """the folded letters of the OCR of a print, with (leaf, line, char) for each"""
    D = json.load(open(os.path.join(W, 'lines_%s.json' % year)))
    S, P = [], []
    for lf in D['leaves']:
        for li in body_lines(lf):
            f, pos = fold(lf['lines'][li]['t']); S.append(f); P += [(lf['leaf'], li, p) for p in pos]
    return ''.join(S), P, D


def units88():
    T = json.load(open(TEXT))['units']
    U = [u for u in T if u['id'] not in UNITS_OUT]
    S, P = [], []
    for k, u in enumerate(U):
        f, pos = fold(u['text']); S.append(f); P += [(k, p) for p in pos]
    return ''.join(S), P, U


def lis(pairs):
    """the longest chain of pairs increasing in both members (pairs sorted by the first)"""
    tails, tidx, prev = [], [], [-1] * len(pairs)
    for n, (i, j) in enumerate(pairs):
        k = bisect.bisect_left(tails, j)
        if k == len(tails): tails.append(j); tidx.append(n)
        else: tails[k] = j; tidx[k] = n
        prev[n] = tidx[k - 1] if k > 0 else -1
    out = []; n = tidx[-1] if tidx else -1
    while n >= 0: out.append(pairs[n]); n = prev[n]
    return out[::-1]


def anchors(A, B, i1, i2, j1, j2, k, cluster):
    """matched blocks (i, j, n) between A[i1:i2] and B[j1:j2] from k-letter sequences found once in each stretch"""
    ca = collections.Counter(A[i:i + k] for i in range(i1, i2 - k + 1))
    cb = {}
    for j in range(j1, j2 - k + 1):
        g = B[j:j + k]
        if ca.get(g) == 1: cb[g] = -1 if g in cb else j
    pairs = [(i, cb[A[i:i + k]]) for i in range(i1, i2 - k + 1) if ca[A[i:i + k]] == 1 and cb.get(A[i:i + k], -1) >= 0]
    ch = lis(pairs)
    if cluster:   # an anchor is kept where three others within 300 letters stand on the same diagonal (within 40)
        keep = []
        for n, (i, j) in enumerate(ch):
            c = sum(1 for m in range(max(0, n - 30), min(len(ch), n + 31))
                    if m != n and abs(ch[m][0] - i) < 300 and abs((ch[m][0] - ch[m][1]) - (i - j)) < 40)
            if c >= 3: keep.append((i, j))
        ch = keep
    blocks = []
    for i, j in ch:   # anchors on one diagonal that touch or overlap make one block
        if blocks and i - blocks[-1][0] == j - blocks[-1][1] and i <= blocks[-1][0] + blocks[-1][2]:
            blocks[-1][2] = max(blocks[-1][2], i + k - blocks[-1][0])
        else: blocks.append([i, j, k])
    out = []
    for n, (i, j, m) in enumerate(blocks):   # extend each block letter by letter, inside the stretch and up to its neighbours
        lo_i = out[-1][0] + out[-1][2] if out else i1; lo_j = out[-1][1] + out[-1][2] if out else j1
        while i > lo_i and j > lo_j and A[i - 1] == B[j - 1]: i -= 1; j -= 1; m += 1
        hi_i = blocks[n + 1][0] if n + 1 < len(blocks) else i2; hi_j = blocks[n + 1][1] if n + 1 < len(blocks) else j2
        while i + m < hi_i and j + m < hi_j and A[i + m] == B[j + m]: m += 1
        if out and (i < out[-1][0] + out[-1][2] or j < out[-1][1] + out[-1][2]): continue
        out.append([i, j, m])
    return out


def align(A, B):
    blocks = anchors(A, B, 0, len(A), 0, len(B), 10, True)
    for k in (7, 5):
        new = []; prev = (0, 0)
        for i, j, m in blocks + [[len(A), len(B), 0]]:
            if i - prev[0] >= 2 * k and j - prev[1] >= 2 * k: new += anchors(A, B, prev[0], i, prev[1], j, k, False)
            if m: new.append([i, j, m])
            prev = (i + m, j + m)
        blocks = new
    return blocks


def words_span(t, a, b):
    """the stretch t[a:b] cut to whole words (a word cut by the start or the end is left out), with a stop after the last word"""
    isw = lambda c: c.isalpha() or c in '\u0300\u036f'
    if a > 0 and isw(t[a - 1]):
        while a < b and isw(t[a]): a += 1
    if b < len(t) and isw(t[b]):
        while b > a and isw(t[b - 1]): b -= 1
    while a < b and not (t[a].isalnum() or t[a] in '(§&'): a += 1
    while b > a and t[b - 1].isspace(): b -= 1
    m = re.match(r'[.,;:?!)]+', t[b:])
    if m: b += m.end()
    return a, b


def collate_mode():
    A, PA, U = units88()
    B, PB, D72 = stream('1672')
    print('letters: 1688 %d, 1672 OCR %d' % (len(A), len(B)))
    blocks = align(A, B)
    cov = sum(m for i, j, m in blocks)
    print('blocks', len(blocks), 'covered %.3f of 1688' % (cov / len(A)))
    c12 = collections.Counter(B[j:j + 12] for j in range(len(B) - 11))
    gaps = []; prev = (0, 0); stats = collections.Counter()
    for i, j, m in blocks + [[len(A), len(B), 0]]:
        ga, gb = i - prev[0], j - prev[1]
        if ga > 0:
            if ga >= MIN_ADD and gb <= 0.25 * ga + 4:
                g = [A[x:x + 12] for x in range(prev[0], i - 11)]
                el = sum(1 for x in g if c12.get(x)) / len(g) if len(g) >= 20 else 0
                if el >= 0.4: stats['moved'] += 1; stats['moved letters'] += ga
                else: gaps.append((prev[0], i, prev[1], j, el))
            elif gb > 0.25 * ga + 4 and ga >= MIN_ADD: stats['rewritten or not read'] += 1; stats['rewritten letters'] += ga
            else: stats['small'] += 1
        elif gb > 0: stats['1672 only'] += 1; stats['1672 only letters'] += gb
        prev = (i + m, j + m)
    print('additions', len(gaps), 'letters', sum(b - a for a, b, _, _, _ in gaps), dict(stats))
    # cut to units and words
    items = []
    for a, b, ja, jb, el in gaps:
        ka, kb = PA[a][0], PA[b - 1][0]
        for k in range(ka, kb + 1):
            u = U[k]; t = u['text']
            s = PA[a][1] if k == ka else 0
            e = PA[b - 1][1] + 1 if k == kb else len(t)
            s, e = words_span(t, s, e)
            if e - s < 3 or len(fold(t[s:e])[0]) < MIN_ADD and not (k != ka and k != kb): continue
            if len(fold(t[s:e])[0]) < MIN_ADD: continue
            whole = not fold(t[:s])[0] and not fold(t[e:])[0]
            leaf = PB[min(ja, len(PB) - 1)][0]
            items.append({'unit': u['id'], 'kind': u['kind'], 'at': [s, e], 'passage': t[s:e], 'letters': len(fold(t[s:e])[0]),
                          'whole': whole, 'gap1688': b - a, 'gap1672': jb - ja, 'elsewhere': round(el, 2),
                          'j': [ja, jb], 'leaf1672': leaf,
                          'before': t[max(0, s - 80):s], 'after': t[e:e + 80],
                          'ocr1672': ocr_text(B, PB, D72, ja, jb)})
    # the share of each § that is added
    share = collections.defaultdict(int)
    for it in items: share[it['unit']] += it['letters']
    tot = {u['id']: len(fold(u['text'])[0]) for u in U}
    os.makedirs(W, exist_ok=True)
    out = {'note': 'Candidate additions of 1684: stretches of the 1688 text that the 1672 OCR lacks (tools/transcription/djn_1672.py collate).',
           'stats': dict(stats), 'letters1688': len(A), 'covered': cov, 'items': items,
           'units': {k: {'added': v, 'letters': tot[k], 'share': round(v / tot[k], 3)} for k, v in share.items()}}
    json.dump(out, open(os.path.join(W, 'collation.json'), 'w'), ensure_ascii=False, indent=0)
    secs = [it for it in items if it['kind'] == 'section']
    print('items', len(items), 'in §§', len(secs), 'whole §§', sum(1 for it in secs if it['whole']),
          'letters in §§', sum(it['letters'] for it in secs), 'of', sum(v for k, v in tot.items() if re.match(r'[IVX]+\.\d+\.[1-9]', k)))
    print('size of items:', collections.Counter('<50' if it['letters'] < 50 else '<200' if it['letters'] < 200 else '<1000' if it['letters'] < 1000 else '1000+' for it in items))


def ocr_text(B, PB, D, ja, jb, pad=120):
    """the 1672 OCR from pad letters before ja to pad letters after jb, as printed by the OCR, with [[ ]] round ja..jb"""
    def at(j):
        j = max(0, min(j, len(PB) - 1)); return PB[j]
    L = {lf['leaf']: lf for lf in D['leaves']}
    def piece(p, q):
        (l1, n1, c1), (l2, n2, c2) = p, q
        out = []
        for leaf in range(l1, l2 + 1):
            lf = L[leaf]; idx = body_lines(lf)
            for li in idx:
                if (leaf, li) < (l1, n1) or (leaf, li) > (l2, n2): continue
                t = lf['lines'][li]['t']
                a = c1 if (leaf, li) == (l1, n1) else 0; b = c2 if (leaf, li) == (l2, n2) else len(t)
                out.append(t[a:b])
            if leaf < l2: out.append(' | ')
        return ' '.join(out)
    s0, e1 = at(ja - pad), at(jb + pad)
    if jb > ja:
        p1, p2 = at(ja), at(jb - 1); p2 = (p2[0], p2[1], p2[2] + 1)
        return piece(s0, p1) + ' [[' + piece(p1, p2) + ']] ' + piece(p2, e1)
    p1 = at(ja)
    return piece(s0, p1) + ' [[]] ' + piece(p1, e1)


def fetch(year, leaf):
    """the page image of a leaf of the 1672 or 1706 scan (archive.org), kept in work/djng/collate/img<year>/"""
    d = os.path.join(W, 'img' + year); os.makedirs(d, exist_ok=True)
    fn = os.path.join(d, 'n%d.jpg' % leaf)
    if not os.path.exists(fn) or os.path.getsize(fn) < 10000:
        import subprocess
        url = 'https://archive.org/download/%s/page/n%d.jpg' % (IA[year], leaf)
        for t in range(3):
            r = subprocess.run(['curl', '-sL', '--max-time', '120', '-o', fn, url])
            if r.returncode == 0 and os.path.getsize(fn) > 10000: break
            time.sleep(3)
        else: raise SystemExit('download failed: ' + url)
    return fn


_LINES = {}
def leaf_lines(year, leaf):
    if year not in _LINES: _LINES[year] = {lf['leaf']: lf for lf in json.load(open(os.path.join(W, 'lines_%s.json' % year)))['leaves']}
    return _LINES[year][leaf]


def crop_lines(year, leaf, l0, l1, width=1300):
    """the image of lines l0..l1 (indices of the OCR lines of the leaf, clipped to the page), scaled to at most width pixels"""
    from PIL import Image
    lf = leaf_lines(year, leaf); n = len(lf['lines'])
    l0, l1 = max(0, l0), min(n - 1, l1)
    bx = [lf['lines'][i]['box'] for i in range(l0, l1 + 1)]
    im = Image.open(fetch(year, leaf)).convert('L'); sx, sy = im.width / lf['w'], im.height / lf['h']
    x0 = min(b[0] for b in bx); x1 = max(b[2] for b in bx); y0 = min(b[1] for b in bx); y1 = max(b[3] for b in bx)
    c = im.crop((max(0, int(x0 * sx) - 30), max(0, int(y0 * sy) - 15), min(im.width, int(x1 * sx) + 30), min(im.height, int(y1 * sy) + 15)))
    if c.width > width: c = c.resize((width, int(c.height * width / c.width)), Image.LANCZOS)
    return c


def stack(parts, fn, quality=85):
    """images one under another, each under a label line"""
    from PIL import Image, ImageDraw
    w = max(im.width for _, im in parts); h = sum(im.height + 40 for _, im in parts)
    out = Image.new('L', (w, h), 255); d = ImageDraw.Draw(out); y = 0
    for label, im in parts:
        d.rectangle((0, y, w, y + 34), fill=225); d.text((10, y + 10), label, fill=0)
        out.paste(im, (0, y + 38)); y += im.height + 40
    out.save(fn, quality=quality)


def place_lines(PB, ja, jb):
    """the (leaf, first line, last line) pieces of the 1672 OCR from the letter before ja to the letter at jb"""
    a = PB[max(0, ja - 1)]; b = PB[min(jb, len(PB) - 1)]
    if a[0] == b[0]: return [(a[0], min(a[1], b[1]), max(a[1], b[1]))]
    return [(a[0], a[1], a[1] + 99), (b[0], 0, b[1])]


CHECK_N = {'<50': 10, '50-199': 12, '200-999': 10, '1000+': 4}
def checks_mode():
    import random
    C = json.load(open(os.path.join(W, 'collation.json')))
    B, PB, D72 = stream('1672')
    size = lambda it: '<50' if it['letters'] < 50 else '50-199' if it['letters'] < 200 else '200-999' if it['letters'] < 1000 else '1000+'
    rnd = random.Random(1672)
    items = [dict(it, n=n) for n, it in enumerate(C['items'])]
    pick = []
    for cls, k in CHECK_N.items():
        pool = [it for it in items if size(it) == cls and not it['whole'] and it['kind'] == 'section']
        pick += [dict(it, why='size ' + cls) for it in rnd.sample(pool, k)]
    edge = [it for it in items if it['kind'] == 'section' and not it['whole'] and it not in pick
            and PB[max(0, it['j'][0] - 1)][0] != PB[min(it['j'][1], len(PB) - 1)][0]]
    pick += [dict(it, why='at a page end of 1672') for it in rnd.sample(edge, 2)]
    whole = [it for it in items if it['whole']]
    pick += [dict(it, why='a whole \u00a7') for it in rnd.sample(whole, 2)]
    out = os.path.join(W, 'check'); os.makedirs(os.path.join(out, 'img'), exist_ok=True); os.makedirs(os.path.join(out, 'in'), exist_ok=True)
    rows = []
    for q, it in enumerate(pick, 1):
        key = 'A%02d' % q; it['key'] = key
        parts = []
        for leaf, l0, l1 in place_lines(PB, *it['j']):
            parts.append(('Lund 1672, leaf n%d (archive.org %s)' % (leaf, IA['1672']), crop_lines('1672', leaf, l0 - 2, l1 + 2)))
        fn = os.path.join(out, 'img', key + '.jpg'); stack(parts, fn)
        ps = it['passage'] if len(it['passage']) < 700 else it['passage'][:300] + ' [...] ' + it['passage'][-300:]
        rows.append('ITEM %s | %s | %d letters%s\nIMAGE: %s\n1688 TEXT (the passage the 1672 OCR lacks in [[ ]]):\n   ...%s [[%s]] %s...\n'
                    '1672 OCR of the place (machine reading, poor; [[ ]] marks what the OCR has between the same words):\n   %s\n' % (
                        key, it['unit'], it['letters'], ' | the whole \u00a7' if it['whole'] else '', fn, it['before'], ps, it['after'], it['ocr1672']))
    half = (len(rows) + 1) // 2
    jobs = []
    for b, part in enumerate((rows[:half], rows[half:])):
        fin = os.path.join(out, 'in', 'c%d.txt' % (b + 1)); open(fin, 'w').write('\n'.join(part))
        jobs.append({'task': 'AC%02d' % (b + 1), 'items': len(part),
                     'prompt': 'Read %s and follow it. Input %s, output %s.' % (
                         os.path.join(ROOT, 'tools', 'transcription', 'ADDITIONS_CHECK_PROMPT_DJN.md'), fin, os.path.join(out, 'out_%d.json' % (b + 1)))})
    json.dump({'reader': 'Claude Opus', 'jobs': jobs}, open(os.path.join(out, 'jobs.json'), 'w'), ensure_ascii=False, indent=1)
    json.dump([{k: it[k] for k in ('key', 'n', 'unit', 'at', 'letters', 'whole', 'why', 'j', 'leaf1672')} for it in pick],
              open(os.path.join(out, 'picked.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(pick), 'items in', len(jobs), 'tasks ->', os.path.join(out, 'jobs.json'))


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'lines': lines_mode()
    elif mode == 'collate': collate_mode()
    elif mode == 'checks': checks_mode()
    else: sys.exit('usage: djn_1672.py lines | collate | checks | layer')
