# djn_1672.py <mode>: the additions of 1684 in Pufendorf, De jure naturae et gentium (Amsterdam 1688; edition
# pufendorf-de-jure-naturae-1688), found by a collation of its text with the OCR of the first edition, Lund 1672 (archive.org
# samuelispufendor1672pufe, the Boston Public Library copy). The 1688 print reprints the second edition (Frankfurt 1684), which
# Pufendorf enlarged by more than a quarter; it does not mark the additions. Run with python3 -I (the OCR is downloaded data).
#   lines     the OCR lines of the 1672 and Frankfurt 1706 scans with their boxes, from the djvu.xml files
#             (work/djng/collate/lines_1672.json, lines_1706.json)
#   collate   the alignment and the candidate additions (work/djng/collate/collation.json)
#   checks    the boundary check: 40 candidates with the 1688 text, the 1672 OCR of the place and a crop of the 1672 page
#             (work/djng/collate/check/), and the reader's job line (jobs.json)
#   layer     the candidates refined (work/djng/collate/additions.json, with the share of each § that is added and the
#             candidates dropped) and the layer (work/djng/collate/additions-1684.json; with --write editions/<ed>/layers/
#             additions-1684.json). --no-image skips the check of the 1672 page images where the OCR may have lost a line.
#   score     the first and the refined pass scored against the readers' verdicts (check/out_*.json)
#   checks2   the second boundary check, on the refined additions (work/djng/collate/check2/, its tasks in check2/jobs.json)
#   variants  the places where 1672 has words that 1688 lacks (rewordings, drops), with 1672 crops, for a reading of the 1672
#             wording (work/djng/collate/variants/; --count only counts)
#   relayer   the layer again from additions.json and the 1672 readings (READ3), without the collation; the text must be
#             the one layer ran on (--write as for layer)
# With --write, layer and relayer also write the layer's marks into work/djng/data.json (for tools/check_edition.js). Build order:
# djn_data.py (which writes data.json without the marks), djn_1672.py relayer --write, djn_edition.py, the converter.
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
import bisect, collections, glob, json, os, re, sys, unicodedata, urllib.request, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = 'pufendorf-de-jure-naturae-1688'
W = os.path.join(ROOT, 'work', 'djng', 'collate')
TEXT = os.path.join(ROOT, 'editions', ED, 'text.json')
OLD_TITLE = 'Lund 1672'   # the title of the struck-through 1672 words (edition.json, the layer's otherTitle)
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
        if not os.path.exists(src): print('no', src); continue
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
    if L:   # the running head: CAPUT or LIBRI and the page number, often misread (CAPOT, LIBKI, tIBB): a short first line, in capitals
        t = lf['lines'][L[0]]['t']; let = [c for c in t if c.isalpha()]
        if (re.search(r'(?i)libr|capu|cap\.|lib\.', t) and len(t) < 40) or (len(t.strip()) < 32 and (
                len(let) < 6 or sum(c.isupper() for c in let) >= 0.5 * len(let) or re.search(r'\d', t))): L = L[1:]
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


# --- layer: the candidates refined at their edges, the false ones dropped, the layer written ---
MIN_PIECE = 12   # letters of a refined addition (the candidates have 20 or more)
ORD = re.compile(r'(?i)^(?:prim|secund|terti|quart|quint|sext|septim|octav|non|decim|undecim|duodecim|vi[cg]esim|tri[cg]esim|'
                 r'quadra[cg]esim|quinqua[cg]esim|sexa[cg]esim|septua[cg]esim|octo[cg]esim|nona[cg]esim|centesim|ducentesim|'
                 r'trecentesim|quadringentesim|quingentesim|sexcentesim|septingentesim|octingentesim|nongentesim|millesim)'
                 r'(?:us|a|um|i|ae|æ|o|am|os|as|is|orum|arum)$')
CARD = {'unus', 'una', 'unum', 'duo', 'duae', 'tres', 'tria', 'quatuor', 'quattuor', 'quinque', 'sex', 'septem', 'octo', 'novem',
        'decem', 'undecim', 'duodecim', 'tredecim', 'quatuordecim', 'quindecim', 'sedecim', 'septendecim', 'duodeviginti',
        'undeviginti', 'viginti', 'triginta', 'quadraginta', 'quinquaginta', 'sexaginta', 'septuaginta', 'octoginta', 'nonaginta',
        'centum', 'ducenti', 'trecenti', 'quadringenti', 'quingenti', 'mille'}
MOVE_K = 12   # letters of the n-grams that find moved text
ROMAN = re.compile(r'^[IVXLCDM]+$')
BTOK = []   # the OCR word of each letter of the 1672 stream (set by layer_mode)
REFW = {'capite', 'caput', 'cap', 'c', 'paragrapho', 'paragraphus', 'paragr', 'lib', 'libro', 'liber', 'l', 'p', 'pag', 'pagina',
        'n', 'num', 'numero', 'declam', 'declamat', 'declamatione', 'v', 'vers', 'versu', 'edit', 'epist', 't', 'tit', 'titulo', 'd'}


def tokens88(U, A):
    """the words of the 1688 units: (unit index, start, end, folded letters, first letter index in A); figures have no letters"""
    T = []; n = 0
    for k, u in enumerate(U):
        for m in re.finditer(r'[^\W_]+', u['text']):
            f = fold(m.group())[0]; T.append((k, m.start(), m.end(), f, n)); n += len(f)
    assert n == len(A), (n, len(A))
    return T


def lev(a, b):
    if len(a) < len(b): a, b = b, a
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1): cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def slide(A, B, a, b, ja, jb, starts, ends):
    """the gap A[a:b] (1672 B[ja:jb]) moved along the run of letters it can take, to fall on word edges where it can"""
    best = (-1, 0); t = 0
    while a - t > 0 and A[a - t - 1] == A[b - t - 1] and (ja == jb or B[ja - t - 1] == B[jb - t - 1]) and t < 30: t += 1
    lo = -t; t = 0
    while b + t < len(A) and A[a + t] == A[b + t] and (ja == jb or (jb + t < len(B) and B[ja + t] == B[jb + t])) and t < 30: t += 1
    for d in range(lo, t + 1):
        sc = (a + d in starts) + (b + d in ends)
        if sc > best[0] or (sc == best[0] and abs(d) < abs(best[1])): best = (sc, d)
    d = best[1]
    return a + d, b + d, ja + d, jb + d


def match_side(W, Z, junk=2, abbr=()):
    """the words W (folded letters, the outermost first) matched to Z from its start: each word matched starts at most `junk`
    letters after the end of the last match (OCR noise); a word may stay unmatched (a word 1688 added at the edge). Tolerance:
    the two outermost words, where the OCR is most often garbled next to the anchor, half their length in edits (1 for 2 or 3
    letters); the others a third (none for 3 letters; 2 letters never). One letter never. A word that 1688 abbreviates (Diod.)
    may have up to 6 letters of junk next to it (Diodorus). Returns (the indices matched, letters of Z used)."""
    best = {(0, 0): (0, ())}   # (words done, Z used) -> (score, matched)
    for i, w in enumerate(W):
        L = len(w); tol = ((L + 1) // 2 if L >= 4 else 1 if L >= 2 else -1) if i < 2 else (L // 3 if L >= 4 else 0 if L == 3 else -1)
        nxt = {}
        for (_, j), (sc, mt) in best.items():
            if (i + 1, j) not in nxt or nxt[(i + 1, j)][0] < sc: nxt[(i + 1, j)] = (sc, mt)
            if tol < 0: continue
            jk = 6 if (i in abbr or i - 1 in abbr) else junk   # Diod. for Diodorus: the rest of the word is junk
            for j1 in range(j, min(len(Z), j + jk) + 1):
                for j2 in range(j1 + max(1, L - tol), min(len(Z), j1 + L + tol) + 1):
                    d = lev(w, Z[j1:j2]); v = L - 1.5 * d
                    if d <= tol and v > 0 and ((i + 1, j2) not in nxt or nxt[(i + 1, j2)][0] < sc + v):
                        nxt[(i + 1, j2)] = (sc + v, mt + (i,))
        best = nxt
    out = {}   # Z letters used -> (score, matched)
    for (_, j), v in best.items():
        if j not in out or out[j][0] < v[0]: out[j] = v
    return out


def raw72(D, PB, ja, jb):
    """the raw OCR of 1672 between the letter before ja and the letter at jb (what the OCR has in the gap, stops and figures too)"""
    L = {lf['leaf']: lf for lf in D['leaves']}
    (l1, n1, c1), (l2, n2, c2) = PB[max(0, ja - 1)], PB[min(jb, len(PB) - 1)]
    out = []
    for leaf in range(l1, l2 + 1):
        lf = L[leaf]
        for li in body_lines(lf):
            if (leaf, li) < (l1, n1) or (leaf, li) > (l2, n2): continue
            t = lf['lines'][li]['t']
            a = c1 + 1 if (leaf, li) == (l1, n1) else 0; b = c2 if (leaf, li) == (l2, n2) else len(t)
            out.append(t[a:b])
    return ' '.join(out)


def lost_line(PB, ja, jb):
    """whether the 1672 OCR lost a line at the place: the next OCR line stands 1.5 lines or more below, and the page image has ink
    between them (a band of at least 40 % of a line's height, across 30 % of the column at least); or the place ends a page and
    such a band, starting at the left of the column (not a catchword), stands under its last OCR line"""
    import numpy as np
    from PIL import Image
    (l1, n1, _), (l2, n2, _) = PB[max(0, ja - 1)], PB[min(jb, len(PB) - 1)]
    lf = leaf_lines('1672', l1); tops = [x['box'][1] for x in lf['lines']]
    dif = sorted(y - x for x, y in zip(tops, tops[1:]) if y > x); pitch = dif[len(dif) // 2] if len(dif) > 4 else 75
    box = lf['lines'][n1]['box']
    if l1 == l2 and n2 == n1 + 1: y0, y1 = box[3] + 6, lf['lines'][n2]['box'][1] - 6
    elif l1 != l2 and n1 == body_lines(lf)[-1]: y0, y1 = box[3] + 6, box[3] + int(1.6 * pitch)
    else: return False
    if y1 - y0 < 0.5 * pitch: return False
    if '--no-image' in sys.argv: return None
    im = Image.open(fetch('1672', l1)).convert('L'); sx, sy = im.width / lf['w'], im.height / lf['h']
    xs = [x['box'][0] for x in lf['lines']] + [x['box'][2] for x in lf['lines']]
    a = np.asarray(im.crop((int(min(xs) * sx), int(y0 * sy), int(max(xs) * sx), int(min(lf['h'], y1) * sy))))
    rows = (a < 110).mean(1); band = rows > 0.02
    if band.sum() < 0.4 * (box[3] - box[1]) * sy: return False
    cols = (a[band] < 110).mean(0) > 0.01   # a lost line of text, not a catchword: ink across half the column at least
    return cols.sum() >= 0.3 * a.shape[1] if l1 == l2 else (np.nonzero(cols)[0].size and np.nonzero(cols)[0][0] < 0.3 * a.shape[1]
                                                              and cols.sum() >= 0.3 * a.shape[1])


def btokens(PB, D):
    """the OCR word of each letter of the 1672 stream: letters with no space between them on one line have one number"""
    L = {lf['leaf']: lf for lf in D['leaves']}; out = []; n = 0; last = None
    for leaf, li, c in PB:
        if last and last[:2] == (leaf, li) and not re.search(r'\s', L[leaf]['lines'][li]['t'][last[2] + 1:c]): pass
        else: n += 1
        out.append(n); last = (leaf, li, c)
    return out


def unmoved(A, T, res, free12, st):
    """the pieces with the stretches that the 1672 text not placed by the alignment has (30 letters or more, holes of 6 or fewer
    letters closed) left out: text moved in 1684, not added"""
    out = []
    for first, last in res:
        a0, a1 = T[first][4], T[last][4] + len(T[last][3])
        cov = bytearray(a1 - a0)
        for x in range(a0, a1 - MOVE_K + 1):
            if A[x:x + MOVE_K] in free12: cov[x - a0:x - a0 + MOVE_K] = b'\x01' * MOVE_K
        runs = []; x = 0
        while x < len(cov):
            if cov[x]:
                y = x
                while y < len(cov) and (cov[y] or any(cov[y:y + 7])): y += 1
                if y - x >= 30: runs.append((a0 + x, a0 + y))
                x = y
            else: x += 1
        if not runs: out.append((first, last)); continue
        st['moved stretches inside additions'] += len(runs); st['letters moved, not added'] += sum(b - a for a, b in runs)
        keep = [i for i in range(first, last + 1) if not T[i][3] or not any(
            min(b, T[i][4] + len(T[i][3])) - max(a, T[i][4]) > len(T[i][3]) / 2 for a, b in runs)]
        cur = []; sub = []
        for i in range(first, last + 1):   # the pieces between the moved stretches, cut to words with letters at both ends
            if i in keep: cur.append(i)
            else:
                if cur: sub.append(cur); cur = []
        if cur: sub.append(cur)
        for n, p in enumerate(sub):   # a short piece with moved text on both sides is OCR noise inside the moved text
            if 0 < n < len(sub) - 1 or (n == 0 and T[p[0]][4] > a0) or (n == len(sub) - 1 and T[p[-1]][4] + len(T[p[-1]][3]) < a1):
                flanked = (n > 0 or T[p[0]][4] > a0) and (n < len(sub) - 1 or T[p[-1]][4] + len(T[p[-1]][3]) < a1)
                if flanked and sum(len(T[i][3]) for i in p) < 40: st['short pieces between moved stretches'] += 1; continue
            out.append(p)
    res2 = []
    for p in out:
        if isinstance(p, tuple): res2.append(p); continue
        while p and not T[p[0]][3]: p = p[1:]
        while p and not T[p[-1]][3]: p = p[:-1]
        if p and sum(len(T[i][3]) for i in p) >= MIN_PIECE: res2.append((p[0], p[-1]))
    return res2


DROPPED = []
def refine(A, B, PB, D72, U, T, X, gap, st):
    """the refined additions of one candidate gap: [(first token, last token)], and the 1672 place (ja, jb)"""
    a, b, ja, jb, el = gap
    starts, ends, TA = X
    a, b, ja, jb = slide(A, B, a, b, ja, jb, starts, ends)
    i0 = bisect.bisect_right(TA, a) - 1
    while i0 < len(T) and (not T[i0][3] or T[i0][4] + len(T[i0][3]) <= a): i0 += 1
    i1 = i0
    while i1 + 1 < len(T) and T[i1 + 1][4] < b: i1 += 1
    while i1 > i0 and not T[i1][3]: i1 -= 1
    lw = [i for i in range(i0, i1 + 1) if T[i][3]]
    # a word the gap cuts stands partly in an anchored block: 1672 has it (the gap was moved to word edges where it could be)
    def outside(i): return max(0, a - T[i][4]) + max(0, T[i][4] + len(T[i][3]) - b)
    cut = {i for i in lw if outside(i) >= 2 or 2 * outside(i) > len(T[i][3])}
    if ja < jb and BTOK:   # a word that crosses an edge where the 1672 OCR also has one word across it: the same word
        for i in lw:
            if outside(i) and i not in cut and ((T[i][4] < a and ja > 0 and BTOK[ja - 1] == BTOK[ja]) or
                                                (T[i][4] + len(T[i][3]) > b and jb < len(BTOK) and BTOK[jb - 1] == BTOK[jb])):
                cut.add(i); st['words across an edge in both prints'] += 1
    lw = [i for i in lw if i in cut or not outside(i)] + [i for i in lw if i not in cut and outside(i)]
    lw.sort()
    if cut: st['words cut by the gap edge, taken as in 1672'] += len(cut)
    Z = B[ja:jb]
    inner = [i for i in lw if i not in cut]
    # the letters of a cut word inside the gap stand for the first (last) letters of Z; then the words at each edge are matched
    # to Z from that edge (one-letter words next to each other, l. d. t., as one)
    def groups_of(ids):
        g = []
        for i in ids:
            if g and len(T[i][3]) == 1 and len(T[g[-1][-1]][3]) == 1 and not any(T[x][3] for x in range(min(i, g[-1][-1]) + 1, max(i, g[-1][-1]))):
                g[-1].append(i)
            else: g.append([i])
        return g
    matched = set(cut); mg = 0
    if Z:
        head = [x for x in cut if T[x][4] < a]; tail = [x for x in cut if T[x][4] + len(T[x][3]) > b]
        hw = [T[x][3][a - T[x][4]:] for x in head]; tw = [T[x][3][:b - T[x][4]] for x in tail]
        lead = groups_of(inner[:5]); trail = groups_of(inner[::-1][:5])
        W1 = hw + [''.join(T[i][3] for i in g) for g in lead]
        W2 = [w[::-1] for w in tw] + [''.join(T[i][3] for i in g)[::-1] for g in trail]
        isab = lambda i: bool(re.match(r'\.', U[T[i][0]]['text'][T[i][2]:T[i][2] + 1])) and len(T[i][3]) >= 3
        ab1 = {len(hw) + n for n, g in enumerate(lead) if isab(g[-1])}; ab2 = {len(tw) + n for n, g in enumerate(trail) if isab(g[0])}
        S1, S2 = match_side(W1, Z, abbr=ab1), match_side(W2, Z[::-1], abbr=ab2)   # the two edges share Z: the split that matches most
        _, (_, m1), (_, m2) = max((v1[0] + v2[0], v1, v2) for u1, v1 in S1.items() for u2, v2 in S2.items() if u1 + u2 <= len(Z))
        for x in m1:
            if x >= len(hw): matched |= set(lead[x - len(hw)]); mg += len(lead[x - len(hw)])
        for x in m2:
            if x >= len(tw): matched |= set(trail[x - len(tw)]); mg += len(trail[x - len(tw)])
    if mg: st['words found in the 1672 OCR of the place'] += mg
    pieces = []; cur = []
    for i in lw:
        if i in matched:
            if cur: pieces.append(cur); cur = []
        else: cur.append(i)
    if cur: pieces.append(cur)
    raw = raw72(D72, PB, ja, jb); figs = bool(re.search(r'\d', raw))
    word = lambda i: U[T[i][0]]['text'][T[i][1]:T[i][2]]
    if pieces and figs:   # a reference tail at the start of the first piece (c. 5.) that 1672 has in figures: not added
        p = pieces[0]; k = 0
        while k < len(p) - 1 and (word(p[k]).lower() in REFW and len(word(p[k])) <= 3 or ROMAN.match(word(p[k]))) \
                and (re.match(r'[\s.,;:§]*\d', U[T[p[k]][0]]['text'][T[p[k]][2]:]) or ROMAN.match(word(p[k]))):
            k += 1
        if k: pieces[0] = p[k:]; st['reference tails at the start left out'] += 1
    out = []
    for p in pieces:
        letters = sum(len(T[i][3]) for i in p)
        if letters < MIN_PIECE: st['pieces under %d letters' % MIN_PIECE] += 1; continue
        ws = [T[i][3] for i in p]; texts = [U[T[i][0]]['text'][T[i][1]:T[i][2]] for i in p]
        num = [x for x in texts if ORD.match(x) or x.lower() in CARD]
        rest = sum(len(f) for f, x in zip(ws, texts) if not (ORD.match(x) or x.lower() in CARD or x.lower() in REFW))
        if num and rest < 12 and figs:
            st['dropped: figures in 1672, words in 1688'] += 1; DROPPED.append((p[0], p[-1], 'figures in 1672, words in 1688', ja, jb)); continue
        first, last = p[0], p[-1]
        if p is pieces[-1]:   # figures after the last word belong to the addition when 1672 has no figures there
            k = last
            while k + 1 < len(T) and T[k + 1][0] == T[last][0] and not T[k + 1][3] and T[k + 1][1] - T[k][2] <= 6 \
                    and re.fullmatch(r'[\s.,;:§]*', U[T[k][0]]['text'][T[k][2]:T[k + 1][1]]) and re.fullmatch(r'\d+', U[T[k][0]]['text'][T[k + 1][1]:T[k + 1][2]]) \
                    and U[T[k][0]]['text'][T[k + 1][1]:T[k + 1][2]] not in re.findall(r'\d+', raw):
                k += 1
            if k != last: st['figures after the last word joined'] += 1; last = k
        if letters <= 90:
            ll = lost_line(PB, ja, jb)
            if ll is None: st['image check skipped'] += 1
            elif ll: st['dropped: the 1672 OCR lost a line there'] += 1; DROPPED.append((first, last, 'the 1672 OCR lost a line there', ja, jb)); continue
        out.append((first, last))
    return out, (ja, jb)


def layer_mode():
    A, PA, U = units88()
    B, PB, D72 = stream('1672')
    T = tokens88(U, A)
    X = ({t[4] for t in T if t[3]}, {t[4] + len(t[3]) for t in T if t[3]}, [t[4] for t in T])
    blocks = align(A, B)
    BTOK[:] = btokens(PB, D72)
    c12 = collections.Counter(B[j:j + 12] for j in range(len(B) - 11))
    st = collections.Counter(); gaps = []
    G = []; prev = (0, 0)   # every gap of the alignment, with the length of the block after it
    for i, j, m in blocks + [[len(A), len(B), 0]]:
        G.append([prev[0], i, prev[1], j, m]); prev = (i + m, j + m)
    isadd = lambda g: g[1] - g[0] >= MIN_ADD and g[3] - g[2] <= 0.25 * (g[1] - g[0]) + 4
    for a0, i, b0, j, m in G:
        if isadd((a0, i, b0, j)):
            g = [A[x:x + 12] for x in range(a0, i - 11)]
            el = sum(1 for x in g if c12.get(x)) / len(g) if len(g) >= 20 else 0
            if el >= 0.4: st['moved'] += 1
            else: gaps.append((a0, i, b0, j, el))
    st['candidates'] = len(gaps)
    # 1672 text the alignment did not place: a stretch of an addition found there (30 letters or more) was moved, not added
    inblock = bytearray(len(B))
    for i, j, m in blocks: inblock[j:j + m] = b'\x01' * m
    free12 = {B[j:j + MOVE_K] for j in range(len(B) - MOVE_K + 1) if not any(inblock[j:j + MOVE_K])}
    items = []
    for gap in gaps:
        res, (ja, jb) = refine(A, B, PB, D72, U, T, X, gap, st)
        res = unmoved(A, T, res, free12, st)
        raw = raw72(D72, PB, ja, jb)
        for first, last in res:
            ka, kb = T[first][0], T[last][0]
            for k in range(ka, kb + 1):
                t = U[k]['text']
                s = T[first][1] if k == ka else 0
                e = T[last][2] if k == kb else len(t)
                while s < e and not (t[s].isalnum() or t[s] in '(§&'): s += 1
                if k == ka and re.search(r'(?:^|[\s.,;:])&\s*$', t[:s]) and '&' not in raw and not re.search(r'(?i)\b(?:sc|8c|et)\b', raw):
                    s = t.rindex('&', 0, s); st['& before an addition joined'] += 1   # 1672 has no & there
                m = re.match(r'[.,;:?!)]+', t[e:])
                if m: e += m.end()
                while e > s and t[e - 1].isspace(): e -= 1
                letters = len(fold(t[s:e])[0])
                if letters < MIN_PIECE: continue
                whole = not fold(t[:s])[0] and not fold(t[e:])[0]
                if whole: s, e = 0, len(t)
                leaf = PB[min(ja, len(PB) - 1)][0]
                items.append({'unit': U[k]['id'], 'kind': U[k]['kind'], 'at': [s, e], 'passage': t[s:e], 'letters': letters,
                              'whole': whole, 'j': [ja, jb], 'leaf1672': leaf, 'before': t[max(0, s - 80):s], 'after': t[e:e + 80],
                              'ocr1672': ocr_text(B, PB, D72, ja, jb)})
    tot = {u['id']: len(fold(u['text'])[0]) for u in U}
    share = collections.defaultdict(int)
    for it in items: share[it['unit']] += it['letters']
    st['items'] = len(items); st['letters'] = sum(it['letters'] for it in items)
    dropped = []
    for f, l, why, ja, jb in DROPPED:
        t = U[T[f][0]]['text']; s0, e0 = T[f][1], (T[l][2] if T[f][0] == T[l][0] else len(t))
        dropped.append({'unit': U[T[f][0]]['id'], 'at': [s0, e0], 'passage': t[s0:e0], 'why': why, 'j': [ja, jb],
                        'leaf1672': PB[min(ja, len(PB) - 1)][0], 'line1672': PB[max(0, ja - 1)][1], 'letters': len(fold(t[s0:e0])[0]),
                        'before': t[max(0, s0 - 80):s0], 'after': t[e0:e0 + 80], 'ocr1672': ocr_text(B, PB, D72, ja, jb)})
    out = {'note': 'Additions of 1684: the candidates of collate refined (tools/transcription/djn_1672.py layer).',
           'stats': dict(st), 'items': items, 'dropped': dropped,
           'units': {k: {'added': v, 'letters': tot[k], 'share': round(v / tot[k], 3)} for k, v in share.items()}}
    json.dump(out, open(os.path.join(W, 'additions.json'), 'w'), ensure_ascii=False, indent=0)
    print(dict(st))
    write_layer(out)


LAYER_DESC = (
    "Passages of the 1688 text that the first edition (Lund 1672) does not have: Pufendorf's additions in the second edition "
    "(Frankfurt 1684), which the Amsterdam print of 1688 reprints. Found by a collation of the 1688 transcription with the OCR "
    "of the Lund 1672 scan (archive.org samuelispufendor1672pufe, the Boston Public Library copy; "
    "tools/transcription/djn_1672.py). Both texts are compared as letters only, with the letters the OCR confuses taken as one; "
    "a stretch of 1688 of 20 letters or more that has no counterpart in 1672 is a candidate. Its edges are moved to whole words: "
    "a word cut by an edge is taken as in 1672 when two of its letters or more stand outside, or when the 1672 OCR also has one "
    "word across that edge; the words at each edge that the OCR of the place has, read with the OCR's errors allowed, are left "
    "out, and so is a reference at the start that 1672 gives in figures. Left out as not added: a stretch whose words stand "
    "elsewhere in 1672 (moved), in whole or in part (30 letters or more found in the 1672 text the collation did not place), "
    "the figures 1688 spells out in words, and the places where the OCR lost a line of 1672 (the page image has a line of ink "
    "there). Readers' checks (Claude Opus, on the 1672 page images): of 38 "
    "candidates of the first pass, 17 had right edges, 18 wrong edges and 3 were not additions (error 55%). The edge rules were "
    "then made on these 38. A fresh sample of 40 from the refined layer (32 additions by size, 2 at a page end, 2 whole §§, 4 "
    "candidates left out), on which the rules were not tuned, had 35 right: the untuned error is 12%. 4 additions had an edge a "
    "word or two off, and one whole § holds 1672 text that 1684 moved there. The 1672 wording: where the 1672 OCR between two "
    "anchors has real Latin words that 1688 lacks there (a word of three letters or more that the 1688 text has three times or "
    "more, unlike any 1688 word at the place; away from an addition, two such words or one long one), Claude Sonnet and Claude "
    "Opus read the 1672 page images: 68 places. They gave the same verdicts; where their readings differ, Claude Opus's is "
    "taken. 46 places differ, 17 read the same, and 5 were not seen (II.4.3, II.4.16: the crops miss the place). The 46 give "
    "17 items 'changed in 1684' (the 1672 words, struck through, stand before the 1688 words they were replaced by; where the "
    "machine had cut a rewritten passage at chance letter matches, one item gives the whole 1672 passage) and 10 'dropped in "
    "1684' (1672 words that 1688 lacks), and they set the edges of 10 additions. Rewordings are given only at these 68 places. "
    "Not compared: rewordings of a single word (the few the filter met are given), the 768 places where 1688 has Greek (the "
    "OCR of the 1672 Greek is noise), the 115 places at chapter headings, and the 1672 chapter summaries. Elsewhere a sentence "
    "that 1684 recast shows only in part: the words 1672 shares with it are not marked, and the words 1684 put in place of "
    "others are marked as added. Misprints of both prints stay as printed (1672 'censares', 1688 'ittelligendus'). Additions "
    "under 12 letters are listed only where the readers saw them.")


# The 1672 readings of the variants places (work/djng/collate/variants/out/v01-v03_opus.json, Claude Opus, 2026-12-28; Claude
# Sonnet read the same places and gave the same verdicts), cleaned to whole words, and the edges of the additions they show.
# (keys, unit, what, 1688 place, 1672 reading as printed, note). what: 'added' sets an addition to these words; 'changed' gives
# the 1672 words that stand in place of these 1688 words; 'dropped' gives 1672 words that 1688 lacks, at the point '|'. A 1688
# place is 'start … end', or a span in [ ] with words round it to find it. The machine's additions give way where they overlap.
# Places cut by the machine at chance letter matches in a rewritten passage are one item: V0007-V0011 (I.6.14), V0013-V0015
# and V0017-V0021 (II.2.2), V0049-V0050 (VI.1.27). V0037 and V0046, whose crops end too soon, and V0043 and V0049 are read
# further on the 1672 page by Claude Opus. Not seen, left out: V0023-V0027 (II.4.3, II.4.16; the crops miss the place).
# Confirmed as they stand: the additions at V0030, V0059, V0066, V0068 (1672 has only the words round them).
READ3 = [
    ('V0003', 'I.1.3', 'changed', 'in ordinem [dirigendæ]', 'digerendæ', ''),
    ('V0004', 'I.2.6', 'changed', 'qualem [ei, quem creaturus erat,]', 'homini', ''),
    ('V0007-V0011', 'I.6.14', 'changed', 'eaque pars solet vocari sanctio. … Atque inde est, quod',
     'Quod poſterius tamen leges naturales paulo obſcurius faciunt; dum ratio quidem dictitat, non paſſurum omnipotens Numen, & tam '
     'bene de mortalibus meritum, ut ipſius voluntas abs creatura ſua per petulantiam ſpernatur. Quæ tamen & quanta pœna pro quovis '
     'delicto ſit infligenda, non determinat. Sed', 'rewritten in 1684'),
    ('V0012', 'II.2.1', 'added', 'aut homini divinitus suggesta,', '', ''),
    ('V0013-V0015', 'II.2.2', 'changed', 'omne subsidium humanum post nativitatem … neq; eundem',
     'ullam curam opemq; ab alio homine accedentem, & prout plurimæ partes naturæ rerum nondum per induſtriam humanam ad uſum '
     'hominis erant excultæ ac diſpoſitæ, ſtatum ipſius longe miſerrimum fuiſſe, manifeſtum eſt; ſi vel maxime jam juſta præditum '
     'ſtatura ac robore ponamus, quum primum exiſtere cœpiſſet. Inde licet de originibus primorum hominum ſacræ literæ tacerent, '
     'tamen ipſa mortalium primæva indigentia, & imbecillitas indubiam nobis fidem facerent, primam hominis ſtirpem ſervari non '
     'potuiſſe ſine', 'rewritten in 1684'),
    ('V0016', 'II.2.2', 'changed', 'foveri. Hujus conditio … Sane infanti miserrimè fuisset',
     'recentem, & adhuc attonitum orbis incolam media vitæ neceſſaria adhibere docentis. Et ſi vel maxime credere quis poſſet, quod '
     'nemo cordatus faciet, ex recentibus adhuc elementis, vigore ſolis, ac mollitie cœli obſtetricante, potuiſſe provenire hominem; '
     'inopia tamen miſere', 'rewritten in 1684'),
    ('V0016', 'II.2.2', 'dropped', 'pereundum|, nisi velut', 'ipſi iterum fuerat', ''),
    ('V0017-V0021', 'II.2.2', 'changed', 'per miraculum brutum … nunquam in mentem plurimis fuerit venturum.',
     'familiariter à Numine fuiſſet informatus, quomodo neceſſitatibus corporis foret ſubveniendum. Et ſane omnem fidem excederet, '
     'primorum parentum liberos ac nepotes ſat tolerabilem habuiſſe jam tum vivendi adparatum, ni peculiari revelatione divina iſtos '
     'pleraq; percepiſſe conſtaret. vid. <i>Geneſ.</i> III. 21. IV. 2. 17. 22.', 'rewritten in 1684'),
    ('V0022', 'II.2.2', 'changed', 'veras origines generis humani ex divinis literis', 'iſta', ''),
    ('V0029', 'II.6.6', 'dropped', 'velut in |meo jure', 'medio poſitas', ''),
    ('V0031', 'III.3.11', 'dropped', 'invidere |usum', 'alteri', ''),
    ('V0033', 'III.6.16', 'added', 'quippe cum validius habeatur, … declinare potest.', '', ''),
    ('V0034', 'III.7.1', 'dropped', 'sit caritura.|', 'Quæ autem talia ſunt, ea moraliter pro nullis habentur.', ''),
    ('V0036', 'III.7.4', 'added', 'Et quidem æque in conventione dandi, … liberari posse.', '', ''),
    ('V0036', 'III.7.4', 'changed', 'Enimvero ubi quod conventum fuit', 'Hoc ubi forte', ''),
    ('V0037', 'IV.1.6', 'changed', '& hoc observandum est, quod plurimæ voces … oritur, quod alia vocabula',
     'eſt quoq; obſervanda peculiaris indolis impoſitio circa vocabula, qua alia', 'rewritten in 1684'),
    ('V0039', 'IV.1.21', 'dropped', 'diceret. |Cicero pro Cluentio',
     'Inde <i>Autori ad Herennium</i> l. II. aliud eſt <i>de moribus</i> alicujus <i>apud cenſares</i>, aliud <i>de criminibus '
     'adverſariorum apud judices dicere</i>. Et', ''),
    ('V0041', 'IV.6.3', 'added', 'Sic & Apalchitæ … part. 2. c. 8. n. 8.', '', ''),
    ('V0042', 'IV.11.16', 'changed', 'dandis vel [reddendis]', 'accipiendis', ''),
    ('V0043', 'V.7.9', 'changed', 'siquidem d. l. Deut … sit ittelligendus.',
     'Nam d. l. <i>Deut.</i> 23. Judæi utiq; non de Cananæis duntaxat, ſed quibusvis gentibus intellexerunt.', ''),
    ('V0045', 'V.12.5', 'dropped', 'decisionem, |Ducis de Ossuna', 'ni fallor,', ''),
    ('V0046', 'V.13.9', 'changed', 'Et inde servus iste apud Plautum … prohibuit Edictum Regis Theodorici c. 101.',
     'Cui tamen legi poſtea fraudem invenit Tiberius apud <i>Tacitum Ann.</i> II.', 'rewritten in 1684'),
    ('V0047', 'V.13.10', 'dropped', 'uti Grotius |l. 2. c. 7.', 'loquitur', ''),
    ('V0048', 'VI.1.10', 'added', 'Etsi enim alicubi … velit adsciscere juvenis.', '', ''),
    ('V0048', 'VI.1.10', 'changed', 'juvenis. [Hoc posito] sane', 'Quod ubi fit,', ''),
    ('V0049', 'VI.1.27', 'added', 'Grotius ad d. l. hanc rationem affert; … ex Jerem. III. 12.', '', ''),
    ('V0049-V0050', 'VI.1.27', 'changed', 'In Alcorano licet reducere … Amurathes Temiri dedit',
     'Sicuti etiam apud Turcas ſemel repudiatam recipere in turpiſſimis habetur. Inde non poterat ignominioſius reſponſum reponere '
     'Amurathes Temiri, bellum minitanti, quam hoc', 'rewritten in 1684'),
    ('V0051', 'VI.1.29', 'dropped', 'Istius porro |ratio', 'pudoris', ''),
    ('V0055', 'VII.3.4', 'added', '( Add. quæ apud Petrum Suavem, … concretive sumtorum constet.', '', ''),
    ('V0056', 'VII.4.11', 'added', 'Et jure regulandi doctrinas amisso, … suis ipsorum phantasiis.', '', ''),
    ('V0056', 'VII.4.11', 'added', '& Leviath. c. 29.', '', ''),
    ('V0057', 'VII.4.14', 'dropped', 'proventura, |metiendum esse',
     'non ſtatim inferri debere, iſtud plane non poſſe dari. Jus quippe', ''),
    ('V0058', 'VII.5.11', 'dropped', 'tanquam species |dictæ, sunt', 'proprie', ''),
    ('V0060', 'VIII.1.7', 'changed', 'senatus [affectum]', 'afflictum', ''),
    ('V0061', 'VIII.2.1', 'added', 'Quin & ubi res civitatis … Diodorus Sicul. l. 1. c. 73.', '', ''),
    ('V0062', 'VIII.3.6', 'changed', 'pœnam tamen [etiam positivam humanam] in se', 'ipſam', ''),
    ('V0065', 'VIII.4.12', 'changed', '[regem] suos designabant', 'reges', ''),
]


def locate(t, spec):
    """the span [s, e) of a READ3 place in the text t (s == e for a point)"""
    if '|' in spec:
        l, r = spec.split('|'); assert t.count(l + r) == 1, spec
        s = t.index(l + r) + len(l); return s, s
    m = re.fullmatch(r'(.*?)\[(.*)\](.*)', spec, re.S)
    l, sp, r = m.groups() if m else ('', spec, '')
    a, b = sp.split(' … ') if ' … ' in sp else (sp, '')
    key = l + a if b else l + a + r
    assert t.count(key) == 1, spec
    s = t.index(key) + len(l); e = s + len(a)
    if b: e = t.index(b, e) + len(b)
    assert t.startswith(r, e), spec
    return s, e


def apply_read3(items, T):
    """the READ3 readings put into the layer's items. A machine addition that overlaps an addition the readers set is dropped;
    one that overlaps a changed place is cut to the parts outside it (12 letters or more)."""
    P = {p['key']: p for p in json.load(open(os.path.join(W, 'variants', 'places.json')))['places']}
    spans = []
    for keys, u, what, spec, r72, note in READ3:
        s, e = locate(T[u], spec); spans.append((u, s, e))
    added = [(u, s, e) for (u, s, e), r in zip(spans, READ3) if r[2] == 'added']
    kept = []
    for it in items:
        u, (a, b) = it['unit'], it['at'][0][1:]
        if any(v == u and s < b and a < e for v, s, e in added): continue   # an addition the readers set anew: its old edges go
        pieces = [(a, b)]
        for v, s, e in spans:
            if v != u or e <= s: continue
            nxt = []
            for x, y in pieces:
                if y <= s or x >= e: nxt.append((x, y)); continue
                if x < s: nxt.append((x, s))
                if y > e: nxt.append((e, y))
            pieces = nxt
        t = T[u]
        for x, y in pieces:
            while x < y and not (t[x].isalnum() or t[x] in '(§&'): x += 1
            while y > x and t[y - 1].isspace(): y -= 1
            if (x, y) == (a, b): kept.append(it); continue
            if len(fold(t[x:y])[0]) < MIN_PIECE: continue
            words = len(re.findall(r'[^\W\d_]+', t[x:y]))
            kept.append(dict(it, type='added in 1684', content='not in Lund 1672 (%d word%s)' % (words, '' if words == 1 else 's'),
                             passage=t[x:y], at=[['t', x, y]]))
    for (keys, u, what, spec, r72, note), (_, s, e) in zip(READ3, spans):
        t = T[u]; leaf = P[keys[:5]]['leaf1672']
        printed = re.sub(r'</?i>', '', r72); plain = printed.replace('ſ', 's'); words = len(re.findall(r'[^\W\d_]+', plain))
        it = {'unit': u, 'placed': True, 'otherPassage': printed, 'otherPages': 'Lund 1672, leaf n%d' % leaf,
              'otherLink': LINK % (IA['1672'], leaf), 'read': keys}
        short = plain if len(plain) <= 70 else '%d words' % words
        if what == 'added':
            w88 = len(re.findall(r'[^\W\d_]+', t[s:e]))
            it.update(type='added in 1684', content='not in Lund 1672 (%d word%s)' % (w88, '' if w88 == 1 else 's'),
                      passage=t[s:e], at=[['t', s, e]], otherPassage='')
        elif what == 'changed':
            it.update(type='changed in 1684', content='Lund 1672 reads otherwise: ' + short, passage=t[s:e], at=[['t', s, e]],
                      otherReadings=[['t', s, plain + ' ']])
        else:
            pre = ' ' if s > 0 and not t[s - 1].isspace() else ''; post = ' ' if s < len(t) and not (t[s].isspace() or t[s] in '.,;:') else ''
            it.update(type='dropped in 1684', content='Lund 1672 has words here that 1688 lacks: ' + short, passage='',
                      otherReadings=[['t', s, pre + plain + post]])
        if note: it['content'] += ' (%s)' % note
        kept.append(it)
    return kept


def write_layer(out):
    T = {u['id']: u['text'] for u in json.load(open(TEXT))['units']}
    order = {k: i for i, k in enumerate(T)}
    raw = [{'unit': it['unit'], 'type': '§ added in 1684' if it['whole'] else 'added in 1684', 'whole': it['whole'], 'passage': it['passage'],
            'at': [['t', it['at'][0], it['at'][1]]], 'leaf': it['leaf1672']} for it in out['items']]
    for it in raw:
        words = len(re.findall(r'[^\W\d_]+', it['passage']))
        it.update(content='the whole § is not in Lund 1672' if it.pop('whole') else 'not in Lund 1672 (%d word%s)' % (words, '' if words == 1 else 's'),
                  placed=True, otherPassage='', otherPages='Lund 1672, leaf n%d' % it['leaf'], otherLink=LINK % (IA['1672'], it.pop('leaf')))
    merged = apply_read3(raw, T)
    pos = lambda it: (order[it['unit']], it['at'][0][1] if it.get('at') else it['otherReadings'][0][1], 0 if it.get('at') else -1)
    items = []; n = collections.Counter()
    for it in sorted(merged, key=pos):
        k = n[it['unit']]; n[it['unit']] += 1; it.pop('read', None)
        keys = ['id', 'unit', 'type', 'content', 'placed', 'passage', 'at', 'otherPassage', 'otherReadings', 'otherPages', 'otherLink']
        it['id'] = '%s~%d' % (it['unit'], k)
        items.append({x: it[x] for x in keys if x in it})
    print('READ3:', collections.Counter(i['type'] for i in items))
    L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'additions-1684', 'kind': 'variants',
         'base': 'Amsterdam 1688 (the text of Frankfurt 1684)', 'other': 'Lund 1672 (the Boston Public Library copy, archive.org: its OCR, and readings of its page images)',
         'description': LAYER_DESC, 'items': items}
    fn = os.path.join(W, 'additions-1684.json')
    if '--write' in sys.argv: fn = os.path.join(ROOT, 'editions', ED, 'layers', 'additions-1684.json')
    with open(fn, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, indent=0); f.write('\n')
    print(len(items), 'items ->', fn)
    if '--write' in sys.argv:
        # the marks of the layer in work/djng/data.json, for tools/check_edition.js, as the collection's other variants layers
        # (tools/transcription/mil_collate.py mark_data: a span "v73" on the words of an item, a span "d58" with the 1672 words)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import mil_collate
        PBT = json.load(open(os.path.join(ROOT, 'editions', ED, 'edition.json'), encoding='utf-8'))['viewer']['pageBreak']
        mil_collate.mark_data(os.path.join(ROOT, 'work', 'djng', 'data.json'), items, OLD_TITLE, PBT)
        print('marks written into work/djng/data.json')


CHECK2_N = {'<50': 9, '50-199': 11, '200-999': 9, '1000+': 3}
def checks2_mode():
    """the second boundary check: a fresh sample of the refined additions (additions.json), stratified by size, two at a page end
    of 1672, the two whole §§ the first check could not see (II.4.9, II.4.13) on whole pages, and four of the candidates dropped
    (two where the OCR lost a line, two where 1688 spells out figures); items of the first check left out"""
    import random
    C = json.load(open(os.path.join(W, 'additions.json')))
    B, PB, D72 = stream('1672')
    old = json.load(open(os.path.join(W, 'check', 'picked.json')))
    seen = {(p['unit'], p['at'][0] // 400) for p in old}
    size = lambda it: '<50' if it['letters'] < 50 else '50-199' if it['letters'] < 200 else '200-999' if it['letters'] < 1000 else '1000+'
    rnd = random.Random(1684)
    items = [dict(it, n=n, src='item') for n, it in enumerate(C['items'])]
    fresh = [it for it in items if (it['unit'], it['at'][0] // 400) not in seen and it['kind'] == 'section' and not it['whole']]
    pick = []
    for cls, k in CHECK2_N.items():
        pick += [dict(it, why='size ' + cls) for it in rnd.sample([it for it in fresh if size(it) == cls], k)]
    edge = [it for it in fresh if it not in pick and PB[max(0, it['j'][0] - 1)][0] != PB[min(it['j'][1], len(PB) - 1)][0]]
    pick += [dict(it, why='at a page end of 1672') for it in rnd.sample(edge, 2)]
    pick += [dict(it, why='a whole \u00a7, whole pages') for it in items if it['unit'] in ('II.4.9', 'II.4.13') and it['whole']]
    D = [dict(x, n=n, src='dropped', kind='section', whole=False) for n, x in enumerate(C['dropped'])]
    for w in ('the 1672 OCR lost a line there', 'figures in 1672, words in 1688'):
        pick += [dict(x, why='dropped: ' + w) for x in rnd.sample([x for x in D if x['why'] == w], 2)]
    rnd.shuffle(pick)
    out = os.path.join(W, 'check2'); os.makedirs(os.path.join(out, 'img'), exist_ok=True); os.makedirs(os.path.join(out, 'in'), exist_ok=True)
    for f in glob.glob(os.path.join(out, 'img', '*.jpg')): os.remove(f)
    rows = []
    for q, it in enumerate(pick, 1):
        key = 'B%02d' % q; it['key'] = key
        if it['whole']:   # the 1672 pages where the § would stand: the page of the place and the next, whole
            leaf = PB[max(0, it['j'][0] - 1)][0]; fns = []
            for lf in (leaf, leaf + 1):
                lfd = leaf_lines('1672', lf); n = len(lfd['lines'])
                fn = os.path.join(out, 'img', '%s_n%d.jpg' % (key, lf)); fns.append(fn)
                stack([('Lund 1672, leaf n%d (archive.org %s), the whole page' % (lf, IA['1672']), crop_lines('1672', lf, 0, n - 1, width=1400))], fn)
            img = ' and '.join(fns)
        else:
            parts = [('Lund 1672, leaf n%d (archive.org %s)' % (leaf, IA['1672']), crop_lines('1672', leaf, l0 - 2, l1 + 2))
                     for leaf, l0, l1 in place_lines(PB, *it['j'])]
            img = os.path.join(out, 'img', key + '.jpg'); stack(parts, img)
        ps = it['passage'] if len(it['passage']) < 700 else it['passage'][:300] + ' [...] ' + it['passage'][-300:]
        rows.append('ITEM %s | %s | %d letters%s\nIMAGE: %s\n1688 TEXT (the passage the 1672 OCR lacks in [[ ]]):\n   ...%s [[%s]] %s...\n'
                    '1672 OCR of the place (machine reading, poor; [[ ]] marks what the OCR has between the same words):\n   %s\n' % (
                        key, it['unit'], it['letters'], ' | the whole \u00a7: say whether 1672 has this \u00a7 anywhere on these pages' if it['whole'] else '',
                        img, it['before'], ps, it['after'], it['ocr1672']))
    half = (len(rows) + 1) // 2
    jobs = []
    for b, part in enumerate((rows[:half], rows[half:])):
        fin = os.path.join(out, 'in', 'c%d.txt' % (b + 1)); open(fin, 'w').write('\n'.join(part))
        jobs.append({'task': 'AD%02d' % (b + 1), 'model': 'Claude Opus', 'items': len(part),
                     'prompt': 'Read %s and follow it. Input %s, output %s.' % (
                         os.path.join(ROOT, 'tools', 'transcription', 'ADDITIONS_CHECK_PROMPT_DJN.md'), fin, os.path.join(out, 'out_%d.json' % (b + 1)))})
    json.dump(jobs, open(os.path.join(out, 'jobs.json'), 'w'), ensure_ascii=False, indent=1)
    json.dump([{k: it.get(k) for k in ('key', 'src', 'n', 'unit', 'at', 'letters', 'whole', 'why', 'j', 'leaf1672')} for it in pick],
              open(os.path.join(out, 'picked.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(pick), 'items in', len(jobs), 'tasks ->', os.path.join(out, 'jobs.json'))


GREEKCH = re.compile(r'[\u0370-\u03ff\u1f00-\u1fff]')
VAR_N = 25   # places a batch
def variants_mode():
    """the places where the 1672 OCR has words that 1688 lacks between two anchors: 1672 words that 1684 replaced (rewordings,
    and the words in place of an addition) and 1672 text that 1684 dropped. A place is kept where the OCR has a word of three
    letters or more, found three times or more in the 1688 text (a real word, not OCR noise), with no word like it in the
    1688 text there (40 characters on each side; at an addition, the 60 characters at each edge), and one such word of four
    letters or more; away from an addition, two such words, 8 letters, none within half its length in edits of a 1688 word. Left out: Greek in 1688 (its OCR in 1672 is noise), chapter headings, the 1672 chapter summaries before
    § 1. Writes work/djng/collate/variants/places.json, batches in/vNN.txt with crops img/<key>.jpg, and jobs.json: each
    batch read by Claude Sonnet and by Claude Opus (prompt VARIANTS_1672_PROMPT_DJN.md)."""
    A, PA, U = units88(); B, PB, D72 = stream('1672')
    blocks = align(A, B)
    LEX = collections.Counter(fold(w)[0] for u in U for w in re.findall(r'[^\W\d_]+', u['text']))
    def ctext(k, c0, c1): return U[k]['text'][max(0, c0):max(0, c1)]
    def near(w, x):   # OCR distance, an abbreviation (atq; atque), the ct ligature read as d, or part of a word
        return lev(w, x) <= max(1, len(w) // 3) or (min(len(w), len(x)) >= 3 and (x.startswith(w) or w.startswith(x))) \
            or ('d' in w and lev(w.replace('d', 'cc'), x) <= max(1, len(w) // 3)) \
            or (len(w) >= 4 and (w in x or w.replace('d', 'cc') in x))   # part of a 1688 word the OCR split at a line end
    st = collections.Counter(); places = []; prev = (0, 0)
    for i, j, m in blocks + [[len(A), len(B), 0]]:
        a, b, ja, jb = prev[0], i, prev[1], j; prev = (i + m, j + m)
        if jb - ja < 3 or a == 0 or b >= len(A): continue
        (k1, c1), (k2, c2) = PA[a - 1], PA[b]   # the last letter before the gap and the first after it
        span = ctext(k1, c1 + 1, c2) if k1 == k2 else ctext(k1, c1 + 1, len(U[k1]['text'])) + ' ' + ctext(k2, 0, c2)
        if GREEKCH.search(span): st['left out: Greek in 1688'] += 1; continue
        if U[k1]['id'].endswith('.0') or U[k2]['id'].endswith('.0'): st['left out: chapter heading'] += 1; continue
        if U[k2]['id'].endswith('.1') and c2 < 12: st['left out: 1672 chapter summary'] += 1; continue
        isadd = b - a >= MIN_ADD and jb - ja <= 0.25 * (b - a) + 4
        if isadd: ctx = ctext(k1, c1 - 60, c1 + 61) + ' ' + ctext(k2, c2 - 60, c2 + 60)
        else: ctx = ctext(k1, c1 - 40, len(U[k1]['text']) if k1 != k2 else c2 + 40) + (' ' + ctext(k2, 0, c2 + 40) if k1 != k2 else '')
        aw = [fold(w)[0] for w in re.findall(r'[^\W\d_]+', ctx)]
        raw = raw72(D72, PB, ja, jb)
        only = [fold(w)[0] for w in re.findall(r'[^\W\d_]+', raw)]
        only = [w for w in only if len(w) >= 3 and LEX[w] >= 3 and not re.fullmatch('[iuxlcdmsf]+', w) and not any(near(w, x) for x in aw)]
        if not only or max(len(w) for w in only) < 4: continue
        if not isadd:   # away from an addition the OCR's garbles are often real words: two words, 8 letters, none half like a 1688 word
            only = [w for w in only if not any(lev(w, x) <= len(w) // 2 for x in aw)]
            if not only or (len(only) < 2 or sum(map(len, only)) < 8) and max(map(len, only)) < 6: continue
        kind = 'at an addition' if isadd else 'dropped' if b - a < 3 else 'reworded'
        st[kind] += 1
        places.append({'unit': U[k1]['id'] if k1 == k2 else U[k1]['id'] + '|' + U[k2]['id'], 'kind': kind, 'a': [a, b], 'j': [ja, jb],
                       'at88': [c1 + 1, c2] if k1 == k2 else None, 'span88': span, 'before': ctext(k1, c1 - 90, c1 + 1),
                       'after': ctext(k2, c2, c2 + 90), 'ocr1672': raw, 'words1672': only, 'leaf1672': PB[ja][0]})
    st['places'] = len(places)
    out = os.path.join(W, 'variants'); os.makedirs(os.path.join(out, 'img'), exist_ok=True); os.makedirs(os.path.join(out, 'in'), exist_ok=True)
    print(dict(st))
    if '--count' in sys.argv:
        import random
        for pl in random.Random(5).sample(places, 30): print(pl['kind'][:5], pl['unit'], repr(pl['span88'][:50]), '|', repr(pl['ocr1672'][:60]), pl['words1672'])
        return
    for f in glob.glob(os.path.join(out, 'img', '*.jpg')): os.remove(f)
    rows = []
    for q, pl in enumerate(places, 1):
        key = 'V%04d' % q; pl['key'] = key
        parts = [('Lund 1672, leaf n%d (archive.org %s)' % (leaf, IA['1672']), crop_lines('1672', leaf, l0 - 1, l1 + 1)) for leaf, l0, l1 in place_lines(PB, *pl['j'])]
        img = os.path.join(out, 'img', key + '.jpg'); stack(parts, img)
        sp = pl['span88'] if len(pl['span88']) <= 400 else pl['span88'][:180] + ' [...] ' + pl['span88'][-180:]
        rows.append('ITEM %s | %s | %s\nIMAGE: %s\n1688: ...%s⟦%s⟧%s...\n1672 OCR between the same words (machine reading, poor): %s\n' % (
            key, pl['unit'], pl['kind'], img, pl['before'][-80:], sp, pl['after'][:80], pl['ocr1672']))
    json.dump({'note': variants_mode.__doc__, 'stats': dict(st), 'places': places}, open(os.path.join(out, 'places.json'), 'w'), ensure_ascii=False, indent=0)
    jobs = []
    for b in range(0, len(rows), VAR_N):
        name = 'v%02d' % (b // VAR_N + 1); fin = os.path.join(out, 'in', name + '.txt'); open(fin, 'w').write('\n'.join(rows[b:b + VAR_N]))
        for model, tag in (('Claude Sonnet', 'sonnet'), ('Claude Opus', 'opus')):
            jobs.append({'task': '%s_%s' % (name.upper(), tag), 'model': model, 'items': len(rows[b:b + VAR_N]),
                         'prompt': 'Read %s and follow it. Input %s, output %s.' % (
                             os.path.join(ROOT, 'tools', 'transcription', 'VARIANTS_1672_PROMPT_DJN.md'), fin, os.path.join(out, 'out', '%s_%s.json' % (name, tag)))})
    os.makedirs(os.path.join(out, 'out'), exist_ok=True)
    json.dump(jobs, open(os.path.join(out, 'jobs.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(places), 'places in', len(jobs) // 2, 'batches,', len(jobs), 'tasks ->', os.path.join(out, 'jobs.json'))


def tok_norm(s):
    return [fold(w)[0] or w for w in re.findall(r'[^\W_]+', s)]


def score_mode():
    """the refined additions (additions.json) and the candidates (collation.json) scored against the readers' verdicts on the
    40 places (check/out_*.json): right (the edges as read), shift (the first and last words the reader gives), not added (none)"""
    P = {p['key']: p for p in json.load(open(os.path.join(W, 'check', 'picked.json')))}
    V = {}
    for fn in sorted(glob.glob(os.path.join(W, 'check', 'out_*.json'))):
        for a in json.load(open(fn))['answers']: V[a['item']] = a
    old = json.load(open(os.path.join(W, 'collation.json')))['items']
    new = json.load(open(os.path.join(W, 'additions.json')))['items']
    def ok(items, key):
        p = P[key]; v = V[key]; s0, e0 = p['at']
        near = [it for it in items if it['unit'] == p['unit'] and it['at'][1] > s0 - 150 and it['at'][0] < e0 + 150]
        if v['verdict'] == 'not added': return not any(it['at'][1] > s0 and it['at'][0] < e0 for it in near), near
        if v['verdict'] == 'right':
            ref = tok_norm(old[p['n']]['passage']); a, b = ref[:2], ref[-2:]
        else:
            a, b = tok_norm(v['starts'])[:2], tok_norm(v['ends'])[-2:]
        return any(tok_norm(it['passage'])[:len(a)] == a and tok_norm(it['passage'])[-len(b):] == b for it in near), near
    res = collections.Counter(); rows = []
    for key in sorted(V):
        if V[key]['verdict'] == 'not seen': continue
        o, _ = ok(old, key); n, near = ok(new, key)
        res['checked'] += 1; res['old right'] += o; res['new right'] += n
        rows.append((key, V[key]['verdict'], o, n, [it['passage'][:50] + ' ... ' + it['passage'][-40:] for it in near]))
    for r in rows: print('%s %-9s old %s new %s %s' % (r[0], r[1], 'ok ' if r[2] else 'BAD', 'ok ' if r[3] else 'BAD', r[4] if not r[3] else ''))
    print('first sample (the rules were tuned on it), checked %d: first pass %d right (error %.0f%%), refined %d right (error %.0f%%)' % (
        res['checked'], res['old right'], 100 * (1 - res['old right'] / res['checked']), res['new right'], 100 * (1 - res['new right'] / res['checked'])))
    # the second sample (check2): drawn from the refined layer of 2026-12-24 (check2/ref.json), read 2026-12-28
    R = json.load(open(os.path.join(W, 'check2', 'ref.json'))); V2 = {}
    for fn in sorted(glob.glob(os.path.join(W, 'check2', 'out_*.json'))):
        for a in json.load(open(fn))['answers']: V2[a['item']] = a
    def ok2(items, key):
        r = R[key]; v = V2[key]; s0, e0 = r['at']
        near = [it for it in items if it['unit'] == r['unit'] and it['at'][1] > s0 - 150 and it['at'][0] < e0 + 150]
        if v['verdict'] == 'not added': return not any(it['at'][1] > s0 and it['at'][0] < e0 for it in near), near
        if v['verdict'] == 'part':   # added, but for the stretches 1672 has elsewhere
            bad = any(any(m in it['passage'] for m in v['moved']) for it in near)
            return bool(near) and not bad, near
        ref = tok_norm(r['passage']) if v['verdict'] == 'right' else None
        a, b = (ref[:2], ref[-2:]) if ref else (tok_norm(v['starts'])[:2], tok_norm(v['ends'])[-2:])
        return any(tok_norm(it['passage'])[:len(a)] == a and tok_norm(it['passage'])[-len(b):] == b for it in near), near
    res2 = collections.Counter()
    for key in sorted(V2):
        if V2[key]['verdict'] == 'not seen': continue
        n, near = ok2(new, key); before = V2[key]['verdict'] in ('right', 'not added') and (R[key]['src'] == 'item') == (V2[key]['verdict'] == 'right')
        res2['checked'] += 1; res2['before'] += before; res2['after'] += n
        if not (n and before): print('%s %-9s before %s after %s %s' % (key, V2[key]['verdict'], 'ok ' if before else 'BAD', 'ok ' if n else 'BAD',
                                    '' if n else [it['passage'][:50] + ' ... ' + it['passage'][-40:] for it in near]))
    print('second sample (fresh), checked %d: as read %d right (error %.0f%%), now %d right (error %.0f%%)' % (
        res2['checked'], res2['before'], 100 * (1 - res2['before'] / res2['checked']), res2['after'], 100 * (1 - res2['after'] / res2['checked'])))


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'lines': lines_mode()
    elif mode == 'collate': collate_mode()
    elif mode == 'checks': checks_mode()
    elif mode == 'layer': layer_mode()
    elif mode == 'score': score_mode()
    elif mode == 'checks2': checks2_mode()
    elif mode == 'variants': variants_mode()
    elif mode == 'relayer': write_layer(json.load(open(os.path.join(W, 'additions.json'))))
    else: sys.exit('usage: djn_1672.py lines | collate | checks | layer | score | checks2 | variants | relayer')
