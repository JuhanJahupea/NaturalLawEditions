# bel_changes.py <mode> [<wit>] [--write]: the changes layers of Bellarmine's De laicis (Paris 1620; bellarmine-de-laicis-1620)
# and of his Tractatus de potestate summi pontificis (Rome 1610; bellarmine-de-potestate-1610), found by a collation of the
# edition's text with two OCRs of each other print (archive.org's djvu OCR and Tesseract), as met_1742.py does for Hutcheson's
# Synopsis. Run with python3 -I (the OCR and the page images are downloaded data). Witnesses (WIT):
#   a88  De laicis, Ingolstadt: Sartorius 1588, tom. I pars altera, "Editio secunda" on its title page (archive.org ARes14206).
#   v3   De laicis, Opera omnia, ed. Fèvre, t. III (Paris: Vivès 1870), Liberty Fund's copy text (operaomnia03bell_0).
#   v12  the Tractatus, Opera omnia t. XII (Paris: Vivès 1870), Liberty Fund's copy text (operaomnia12bell).
#   v99  De laicis, Venice 1599, tom. II (bub_gb_qJrRFGGyVPcC): only for the letters at the cut edge and the marks of doubt of the
#        Paris scan (J25, tools/transcription/bel_j25.py); no layer.
# Modes (files under work/bellarmine/changes/):
#   leaves <wit>   the leaves of the djvu OCR that hold the text (<wit>_leaves.json)
#   fetch <wit>    the page images of those leaves (img/<wit>/n<leaf>.jpg), from archive.org
#   tess <wit>     Tesseract (eng) on them (<wit>_tess.json)
#   collate <wit>  the alignment and the places (<wit>_places.json)
#   read           the readers' batches and the jobs file (round 1), with the J25 items of bel_j25.py
#   layer [--write] the layers from the places and the readings; with --write editions/<ed>/layers/<layer>.json and the marks in
#                  the edition's data.json (work/bellarmine/lai20_data.json, pot10_data.json)
# Method (collate), as met_1742.py.
#  - Each OCR: the words of the page in reading order, rebuilt from the word boxes (the djvu lines of the folio of 1588 run across
#    both columns): the two columns split at the gutter, the lines of each column rebuilt from the boxes. Left out: the running
#    head and the column or page numbers (the first line of a column, short, with a figure or in capitals), the letters A-D that
#    1588 prints in the gutter, and Fèvre's footnotes in Vivès (from the first full-width line that opens with "(1)").
#  - Both texts are read as letters only: lower case, accents off, long s and f as s, t as c, l as i, j and y as i, v as u, m as n
#    (the letters the OCRs confuse, and the tilde of m or n); a tilde, a macron or "q;" written out (an, que); ae and oe as e, h left
#    out; "&" as et (inside a word, the ct ligature); figures, stops and roman numerals in capitals left
#    out. The chapter headings are read with the text (part "h") and not compared.
#  - Anchors of 10, 7 and 5 letters found once in both texts, kept in order (met_1742.py align). The words of the text not matched
#    in both OCRs make regions; each region is read word by word in each OCR (met_1742.py classify_region): both OCRs read the
#    text's words (with OCR errors): no change; both read the same other words: the other print's words, by script; the text's
#    words in neither OCR: words the other print lacks; words in both OCRs between two matched words of the text: words the other
#    print has more; else the place goes to the readers. See PLACE_KINDS.
import bisect, collections, difflib, glob, html, json, os, re, subprocess, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK

W = os.path.join(WORK, 'bellarmine', 'changes')
DL = os.path.join(WORK, 'bellarmine', 'dl')
WIT = {
    'a88': {'ia': 'ARes14206', 'vol': 'LAI20', 'name': 'Ingolstadt 1588', 'year': '1588', 'later': False, 'notes': False, 'gutter': True,
            'unit': 'col.', 'leaves': (330, 372)},
    'v3': {'ia': 'operaomnia03bell_0', 'vol': 'LAI20', 'name': 'Vivès 1870', 'year': '1870', 'later': True, 'notes': True, 'gutter': False,
           'unit': 'p.'},
    'v12': {'ia': 'operaomnia12bell', 'vol': 'POT10', 'name': 'Vivès 1870', 'year': '1870', 'later': True, 'notes': True, 'gutter': False,
            'unit': 'p.'},
    'v99': {'ia': 'bub_gb_qJrRFGGyVPcC', 'vol': 'LAI20', 'name': 'Venice 1599', 'year': '1599', 'later': False, 'notes': False, 'gutter': True,
            'unit': 'col.'},
}
ED = {'LAI20': 'bellarmine-de-laicis-1620', 'POT10': 'bellarmine-de-potestate-1610'}
DATA = {'LAI20': os.path.join(WORK, 'bellarmine', 'lai20_data.json'), 'POT10': os.path.join(WORK, 'bellarmine', 'pot10_data.json')}
OUT_UNITS = ('Tit', 'Imp', 'Ind')   # the title page, the imprimaturs and the index of chapters of 1610: not compared
LINK = 'https://archive.org/details/%s/page/n%d/mode/1up'
MAP = {'f': 's', 't': 'c', 'l': 'i', 'j': 'i', 'y': 'i', 'v': 'u', 'm': 'n'}
WORD = re.compile(r'[^\W\d_]+')
WORDB = re.compile(r'[^\W\d_]+|&')   # the words of the text: "&" standing alone is one
ROMAN = re.compile(r'[IVXLCDM]+[.,;:]?$')
MIN_ADD = 20      # the least size (letters) of words that a print lacks or has more, for the script to take it without a reader
MERGE = 3         # stretches fewer words apart than this are one place
DROP_MIN = 25     # the least content (letters of Latin words) of a passage of the other print that the text lacks


def path(*a): return os.path.join(W, *a)


def load(p): return json.load(open(p, encoding='utf-8'))


def save(obj, p, indent=None):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: json.dump(obj, f, ensure_ascii=False, indent=indent)


# ---------- letters ----------
def fold(s):
    """the letters of s, folded (see the head of the file), with the index in s of each"""
    out, pos = [], []
    n = len(s)
    for i, ch in enumerate(s):
        c = ch.lower()
        if c == 'æ': cs = 'ae'
        elif c == 'œ': cs = 'oe'
        elif c == 'ꝰ': cs = 'us'
        elif c == 'ſ': cs = 's'
        elif c == '&':
            prev = s[i - 1] if i else ' '; nxt = s[i + 1] if i + 1 < n else ' '
            cs = 'ct' if (prev.isalpha() and nxt.isalpha()) else 'et'
        else:
            d = unicodedata.normalize('NFD', c)
            b = d[0]
            if not 'a' <= b <= 'z': continue
            cs = b + ('n' if ('\u0303' in d[1:] or '\u0304' in d[1:]) else '')
            if b == 'q' and i + 1 < n and s[i + 1] in ';:' and (i + 2 >= n or not s[i + 2].isalpha()): cs = 'que'
        for c in cs: out.append(MAP.get(c, c)); pos.append(i)
    # ae, oe as e; h left out
    o2, p2 = [], []
    for k, c in enumerate(out):
        if c == 'h': continue
        if c in 'ao' and k + 1 < len(out) and out[k + 1] == 'e': continue
        o2.append(c); p2.append(pos[k])
    return ''.join(o2), p2


def fw(w): return fold(w)[0]


def lev(a, b):
    if len(a) < len(b): a, b = b, a
    d = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, cb in enumerate(b, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (ca != cb))
    return d[-1]


def amp(raw):
    """& standing alone is et; inside a word it is the ct ligature"""
    return re.sub(r'&', ' et ', re.sub(r'(?<=[^\W\d_])&(?=[^\W\d_])', 'ct', raw))


def latin_vocabulary():
    """the folded words of the Latin editions' texts (text and notes), with their counts"""
    p = path('vocabulary.json')
    if os.path.exists(p): return collections.Counter(load(p))
    V = collections.Counter()
    for f in sorted(glob.glob(os.path.join(ROOT, 'editions', '*', 'edition.json'))):
        if load(f).get('lang') != 'la': continue
        t = os.path.join(os.path.dirname(f), 'text.json')
        if not os.path.exists(t): continue
        for u in load(t)['units']:
            for x in [u.get('text', '')] + [nt.get('text', '') for nt in u.get('notes', [])]:
                for m in WORD.finditer(amp(x)):
                    f2 = fw(m.group())
                    if f2: V[f2] += 1
    save(dict(V), p)
    return V


# ---------- the OCRs: words with boxes, in reading order ----------
def djvu_leaves(wit):
    """leaf -> (width, height, [(word, box)], [line boxes with their first word]) from the djvu XML, for the leaves of the text"""
    cfg = WIT[wit]; ia = cfg['ia']
    cache = path('%s_djvu.json' % wit)
    if os.path.exists(cache):
        D = load(cache); return {int(k): v for k, v in D.items()}
    import xml.etree.ElementTree as ET
    lo, hi = leaf_range(wit)
    out = {}; leaf = -1
    src = os.path.join(DL, ia, ia + '_djvu.xml')
    for ev, el in ET.iterparse(src, events=('start', 'end')):
        if ev == 'start' and el.tag == 'OBJECT':
            leaf += 1; cur = {'w': int(el.get('width') or 0), 'h': int(el.get('height') or 0), 'words': [], 'lines': []}
        elif ev == 'end' and el.tag == 'LINE':
            if lo <= leaf <= hi:
                ws = []
                for w in el.iter('WORD'):
                    c = w.get('coords'); t = (w.text or '').strip()
                    if not c or not t: continue
                    a = [int(v) for v in c.split(',')[:4]]
                    ws.append([t, [a[0], min(a[1], a[3]), a[2], max(a[1], a[3])]])
                if ws:
                    cur['words'] += ws
                    cur['lines'].append([ws[0][0], min(b[0] for _, b in ws), min(b[1] for _, b in ws), max(b[2] for _, b in ws), max(b[3] for _, b in ws)])
            el.clear()
        elif ev == 'end' and el.tag == 'OBJECT':
            if lo <= leaf <= hi: out[leaf] = cur
            el.clear()
    save({str(k): v for k, v in out.items()}, cache)
    return out


def tess_leaves(wit):
    p = path('%s_tess.json' % wit)
    D = load(p)
    out = {}
    for k, ws in D['leaves'].items():
        w, h = D['size'][k]
        out[int(k)] = {'w': w, 'h': h, 'words': [[t, [l, tp, r, b]] for t, l, tp, r, b, _ in ws], 'lines': []}
    return out


def leaf_range(wit):
    p = path('%s_leaves.json' % wit)
    if os.path.exists(p): return tuple(load(p))
    if 'leaves' in WIT[wit]: return WIT[wit]['leaves']
    raise SystemExit('run: bel_changes.py leaves %s' % wit)


def leaves_mode(wit):
    """the leaves whose djvu text shares 8-letter sequences with the edition's text"""
    cfg = WIT[wit]; ia = cfg['ia']
    X = Text(cfg['vol'])
    grams = set(X.S[i:i + 12] for i in range(0, len(X.S) - 12))
    import xml.etree.ElementTree as ET
    pages = []; cur = []
    for ev, el in ET.iterparse(os.path.join(DL, ia, ia + '_djvu.xml'), events=('end',)):
        if el.tag == 'WORD': cur.append(el.text or ''); el.clear()
        elif el.tag == 'OBJECT': pages.append(' '.join(cur)); cur = []; el.clear()
    hits = []
    for k, pg in enumerate(pages):
        f = fw(pg)
        h = sum(1 for i in range(0, len(f) - 12, 3) if f[i:i + 12] in grams)
        hits.append(h)
    good = [k for k, h in enumerate(hits) if h >= 0.2 * max(hits)]
    # the longest run of good leaves (gaps of up to 3 leaves allowed)
    runs = []; cur = None
    for k in good:
        if cur and k - cur[1] <= 4: cur[1] = k
        else:
            cur = [k, k]; runs.append(cur)
    lo, hi = max(runs, key=lambda r: sum(hits[r[0]:r[1] + 1]))
    lo, hi = max(0, lo - 1), min(len(pages) - 1, hi + 1)
    print(wit, 'pages', len(pages), 'leaves', lo, hi, 'hits', hits[lo:hi + 1])
    save([lo, hi], path('%s_leaves.json' % wit))


def fetch_mode(wit):
    ia = WIT[wit]['ia']; lo, hi = leaf_range(wit)
    d = path('img', wit); os.makedirs(d, exist_ok=True)
    for lf in range(lo, hi + 1):
        fn = os.path.join(d, 'n%d.jpg' % lf)
        if os.path.exists(fn) and os.path.getsize(fn) > 10000: continue
        subprocess.run(['curl', '-sfL', '--retry', '3', '-o', fn, 'https://archive.org/download/%s/page/n%d.jpg' % (ia, lf)], check=True)
    print(wit, 'images', len(os.listdir(d)))


def tess_mode(wit):
    from concurrent.futures import ThreadPoolExecutor
    from PIL import Image
    d = path('img', wit); out = path('%s_tess.json' % wit)
    old = load(out) if os.path.exists(out) else {'leaves': {}, 'size': {}}
    files = sorted((int(re.match(r'n(\d+)\.jpg$', f).group(1)), f) for f in os.listdir(d) if re.match(r'n\d+\.jpg$', f))

    def one(lf):
        leaf, f = lf
        if str(leaf) in old['leaves']: return leaf, old['leaves'][str(leaf)], old['size'][str(leaf)]
        p = os.path.join(d, f)
        r = subprocess.run(['tesseract', p, 'stdout', '-l', 'eng', '--psm', '3', 'tsv'], capture_output=True, text=True,
                           env=dict(os.environ, OMP_THREAD_LIMIT='1'))
        ws = []
        for row in r.stdout.splitlines()[1:]:
            c = row.split('\t')
            if len(c) < 12 or c[0] != '5' or not c[11].strip(): continue
            l, t, w, h = map(int, c[6:10])
            ws.append([c[11], l, t, l + w, t + h, '%s.%s.%s' % (c[2], c[3], c[4])])
        return leaf, ws, list(Image.open(p).size)
    with ThreadPoolExecutor(4) as ex:
        for leaf, ws, sz in ex.map(one, files):
            old['leaves'][str(leaf)] = ws; old['size'][str(leaf)] = sz
    save(old, out)
    print(wit, 'tesseract leaves', len(old['leaves']))


def note_cut(page):
    """Vivès: the top of Fèvre's footnotes, from the djvu lines: the first line that opens with "(n)" and runs over both columns
    (a note may be a line of one column only when it is short: then a line that opens with "(n)" below the last text line)"""
    W_ = page['w']; best = None
    for first, x0, y0, x1, y1 in page['lines']:
        if re.match(r'^[(\[{]\s*[0-9Il]{1,2}\s*[)\]}]', first) or re.match(r'^\(\d', first):
            if (x1 - x0) > 0.55 * W_ or y0 > 0.8 * page['h']:
                if best is None or y0 < best: best = y0
    return best


def layout(page, wit, cut=None):
    """the body words of a page in reading order: [(line key, word, box)]"""
    Wd, Ht = page['w'], page['h']
    ws = [(t, b) for t, b in page['words'] if t.strip() and b[2] > b[0] and b[3] > b[1]]
    if cut is not None: ws = [(t, b) for t, b in ws if (b[1] + b[3]) / 2 < cut - 5]
    let = [(t, b) for t, b in ws if re.search(r'[^\W\d_]{2}', t)]
    if not let: return []
    hs = sorted(b[3] - b[1] for _, b in let); h = hs[len(hs) // 2]
    # the gutter: the x of least coverage between 0.35 and 0.65 of the width
    cov = [0] * (Wd + 2)
    for t, b in let:
        for x in range(max(0, b[0]), min(Wd, b[2]), 4): cov[x] += 1
    sm = lambda x: sum(cov[max(0, x - 24):x + 24:4])
    lo, hi = int(0.35 * Wd), int(0.65 * Wd)
    g = min(range(lo, hi, 4), key=lambda x: (sm(x), abs(x - Wd / 2)))
    cols = [[], []]
    for t, b in ws:
        xc = (b[0] + b[2]) / 2
        if WIT[wit]['gutter'] and abs(xc - g) < 1.6 * h and re.fullmatch(r'[\W_]*[A-D][\W_]*', t): continue   # the letters A-D in the gutter
        if re.fullmatch(r'[|!\]\[\\/]+', t): continue
        cols[0 if xc < g else 1].append((t, b))
    out = []
    for ci, cw in enumerate(cols):
        lines = []   # [last box, [words]]
        for t, b in sorted(cw, key=lambda x: x[1][0]):
            yc = (b[1] + b[3]) / 2; best = None
            for L in lines:
                lb = L[0]; ly = (lb[1] + lb[3]) / 2
                if abs(ly - yc) < 0.55 * h and lb[2] <= b[0] + 0.8 * h:
                    d = abs(ly - yc) + 0.02 * (b[0] - lb[2])
                    if best is None or d < best[0]: best = (d, L)
            if best: best[1][0] = b; best[1][1].append((t, b))
            else: lines.append([b, [(t, b)]])
        lines = [L[1] for L in lines]
        lines.sort(key=lambda L: sorted((x[1][1] + x[1][3]) / 2 for x in L)[len(L) // 2])
        # drop the running head and the column or page number: a first line in capitals or figures, or set apart from the text
        # below by more than two line heights
        k = 0
        while k < min(2, len(lines) - 1):
            txt = ' '.join(t for t, _ in lines[k]); lt = [c for c in txt if c.isalpha()]
            ymid = lambda L: sorted((x[1][1] + x[1][3]) / 2 for x in L)[len(L) // 2]
            gap = ymid(lines[k + 1]) - ymid(lines[k])
            caps = bool(lt) and sum(c.isupper() for c in lt) >= 0.6 * len(lt)
            figs = len(lines[k]) <= 3 and bool(re.search(r'\d', txt))
            if caps or figs or not lt or gap > 2.2 * h: lines = lines[1:]
            else: break
        for li, L in enumerate(lines):
            for t, b in L: out.append(('%d.%d' % (ci, li), t, b))
    return out


class Ocr:
    """one OCR of a witness: its words in reading order (leaf, line key, word, box) and its folded letters with the word of each"""
    def __init__(self, wit, kind):
        self.wit, self.name = wit, kind
        lo, hi = leaf_range(wit)
        P = djvu_leaves(wit) if kind == 'djvu' else tess_leaves(wit)
        Dj = djvu_leaves(wit) if WIT[wit]['notes'] else None
        self.size = {lf: (P[lf]['w'], P[lf]['h']) for lf in P}
        self.words = []; S = []; self.wof = []; self.wl = []; n = 0
        for lf in range(lo, hi + 1):
            if lf not in P: continue
            cut = note_cut(Dj[lf]) if Dj and lf in Dj else None
            for key, t, b in layout(P[lf], wit, cut):
                if ROMAN.fullmatch(t): f = ''
                else: f = fw(t)
                S.append(f); self.wof += [len(self.words)] * len(f); self.wl.append((n, n + len(f))); n += len(f)
                self.words.append((lf, key, t, b))
        self.S = ''.join(S)

    def raw(self, k1, k2): return ' '.join(w[2] for w in self.words[k1:k2])


class Text:
    """the edition's text (text.json): its words in order (unit id, part, start, end, word), with the chapter headings (part "h",
    not compared), and its folded letters with the word of each"""
    def __init__(self, vol, src=None):
        self.vol = vol
        T = load(src or os.path.join(ROOT, 'editions', ED[vol], 'text.json'))
        self.units = T['units']; self.U = {u['id']: u for u in self.units}; self.titles = T.get('titles', {})
        self.words = []; S = []; self.wof = []; self.lstart = []; self.lend = []; n = 0
        seen = set()
        for u in self.units:
            if u['id'] in OUT_UNITS: continue
            parts = []
            if u['div'] not in seen:
                seen.add(u['div'])
                hd = self.titles.get(u['div'], '')
                if re.fullmatch(r'[IVXL]+', u['div']): hd = 'CAPVT ' + hd
                parts.append(('h', hd))
            parts += [('t', u['text'])] + [('n%d' % i, n_['text']) for i, n_ in enumerate(u.get('notes', []))]
            for part, t in parts:
                ms = list(WORDB.finditer(t)); i = 0
                while i < len(ms):
                    m = ms[i]; a, b = m.start(), m.end(); i += 1
                    w = t[a:b]
                    if ROMAN.fullmatch(t[a:b + 1]) and w.isupper() and (b >= len(t) or not t[b].isalpha()): continue   # a roman numeral
                    if b < len(t) and t[b] == ';' and w.endswith('q'): b += 1   # q; for que
                    f = fw(t[a:b])
                    if not f: continue   # Greek, Hebrew: not compared
                    self.lstart.append(n); S.append(f); n += len(f); self.lend.append(n); self.wof += [len(self.words)] * len(f)
                    self.words.append((u['id'], part, a, b, t[a:b]))
        self.S = ''.join(S)

    def text(self, uid, part):
        u = self.U[uid]; return u['text'] if part == 't' else self.titles.get(u['div'], '') if part == 'h' else u['notes'][int(part[1:])]['text']


# ---------- the alignment (as met_1742.py and djn_1672.py) ----------
def lis(pairs):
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
    ca = collections.Counter(A[i:i + k] for i in range(i1, i2 - k + 1))
    cb = {}
    for j in range(j1, j2 - k + 1):
        g = B[j:j + k]
        if ca.get(g) == 1: cb[g] = -1 if g in cb else j
    pairs = [(i, cb[A[i:i + k]]) for i in range(i1, i2 - k + 1) if ca[A[i:i + k]] == 1 and cb.get(A[i:i + k], -1) >= 0]
    ch = lis(pairs)
    if cluster:
        keep = []
        for n, (i, j) in enumerate(ch):
            c = sum(1 for m in range(max(0, n - 30), min(len(ch), n + 31))
                    if m != n and abs(ch[m][0] - i) < 300 and abs((ch[m][0] - ch[m][1]) - (i - j)) < 40)
            if c >= 3: keep.append((i, j))
        ch = keep
    blocks = []
    for i, j in ch:
        if blocks and i - blocks[-1][0] == j - blocks[-1][1] and i <= blocks[-1][0] + blocks[-1][2]:
            blocks[-1][2] = max(blocks[-1][2], i + k - blocks[-1][0])
        else: blocks.append([i, j, k])
    out = []
    for n, (i, j, m) in enumerate(blocks):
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


def amap(blocks, n):
    m = [-1] * n
    for i, j, k in blocks:
        for q in range(k): m[i + q] = j + q
    return m


def matched(X, M):
    """per word of the text: its letters stand in order and unbroken in the OCR (word division aside)"""
    return [all(M[i] >= 0 for i in range(a, b)) and all(M[i + 1] == M[i] + 1 for i in range(a, b - 1)) for a, b in zip(X.lstart, X.lend)]


def ocr_words(O, jp, jn):
    """the OCR words between letter jp and letter jn (exclusive)"""
    kp = O.wof[jp] if jp >= 0 else -1
    kn = O.wof[jn] if jn < len(O.S) else len(O.words)
    ks = list(range(kp + 1, kn))
    if jp >= 0 and jp + 1 < jn and jp + 1 < len(O.S) and O.wof[jp + 1] == kp: ks = [kp] + ks
    if jn < len(O.S) and jn - 1 > jp and jn - 1 >= 0 and O.wof[jn - 1] == kn and kn not in ks: ks = ks + [kn]
    return ks


def regions(X, okD, okT):
    out = []; t = 0; n = len(X.words)
    while t < n:
        if okD[t] and okT[t]: t += 1; continue
        t1 = t
        while t < n and not (okD[t] and okT[t]): t += 1
        out.append((t1, t))
    return out


def side(X, O, M, t1, t2):
    jp = max([M[i] for i in range(X.lstart[t1 - 1], X.lend[t1 - 1])] + [-1]) if t1 > 0 else -1
    jn = min([M[i] for i in range(X.lstart[t2], X.lend[t2]) if M[i] >= 0] or [-1]) if t2 < len(X.words) else len(O.S)
    if jn <= jp or (t1 > 0 and jp < 0) or jn < 0: return None
    return O.S[jp + 1:jn], ocr_words(O, jp, jn), jp, jn


def letters_of(raw): return fold(amp(raw))[0]


def otoks(raw):
    """the words of OCR text, folded, a word divided at a line end joined"""
    raw = re.sub(r'(?<=[^\W\d_])[-¬—]\s+(?=[^\W\d_])', '', amp(raw))
    return [f for f in (fw(w) for w in WORD.findall(raw) if not ROMAN.fullmatch(w)) if f]


def near_eq(x, y):
    return x == y or (len(x) >= 4 and lev(x, y) <= max(1, len(x) // 5))


def content(ws, V): return sum(len(w) for w in ws if len(w) >= 3 and V.get(w, 0) > 0)


def word_ops(tt, wt):
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, tt, wt, autojunk=False).get_opcodes():
        if tag == 'replace' and (''.join(tt[i1:i2]) == ''.join(wt[j1:j2]) or
                                 (i2 - i1 == j2 - j1 and all(near_eq(x, y) for x, y in zip(tt[i1:i2], wt[j1:j2])))
                                 or near_eq(''.join(tt[i1:i2]), ''.join(wt[j1:j2]))):
            tag = 'equal'
        if tag == 'replace':
            pre = []; post = []
            while i1 < i2 and j1 < j2 and near_eq(tt[i1], wt[j1]): pre.append(('equal', i1, i1 + 1, j1, j1 + 1)); i1 += 1; j1 += 1
            while i1 < i2 and j1 < j2 and near_eq(tt[i2 - 1], wt[j2 - 1]): post.insert(0, ('equal', i2 - 1, i2, j2 - 1, j2)); i2 -= 1; j2 -= 1
            mid = [] if (i1 == i2 and j1 == j2) else [('replace' if i1 < i2 and j1 < j2 else 'delete' if i1 < i2 else 'insert', i1, i2, j1, j2)]
            out += pre + mid + post; continue
        out.append((tag, i1, i2, j1, j2))
    return out


def subplaces(tt, wts):
    """the stretches of a region where no OCR reads the text's words: [(i1, i2, {ocr: (j1, j2)})] (met_1742.py)"""
    ops = {k: word_ops(tt, wt) for k, wt in wts.items()}
    bad = {k: set() for k in ops}; ins = {k: set() for k in ops}
    for k, oo in ops.items():
        for tag, i1, i2, j1, j2 in oo:
            if tag == 'equal': continue
            if i1 == i2: ins[k].add(i1)
            bad[k].update(range(i1, i2))
    cand = sorted(set.intersection(*bad.values()))
    spans = []
    for i in cand:
        if spans and spans[-1][1] == i: spans[-1][1] = i + 1
        else: spans.append([i, i + 1])
    for i in sorted(set.intersection(*ins.values())):
        if not any(a <= i <= b for a, b in spans): spans.append([i, i])
    spans.sort()
    wide = []
    for sp in spans:
        while True:
            a, b = sp
            for k, oo in ops.items():
                for tag, i1, i2, j1, j2 in oo:
                    if tag == 'equal': continue
                    if (i1 < b and i2 > a) or (a == b and i1 <= a <= i2) or (i1 == i2 and a < i1 < b):
                        sp = [min(sp[0], i1), max(sp[1], i2)]
            if sp == [a, b]: break
        if wide and sp[0] - wide[-1][1] < MERGE: wide[-1][1] = max(wide[-1][1], sp[1])
        else: wide.append(sp)
    out = []
    for sp in wide:
        js = {}
        for k, oo in ops.items():
            if sp[0] == sp[1]:
                insx = [(j1, j2) for tag, i1, i2, j1, j2 in oo if i1 == i2 == sp[0] and tag != 'equal']
                js[k] = insx[0] if insx else None; continue
            j1 = j2 = None
            for tag, i1, i2, a1, a2 in oo:
                if i1 <= sp[0] < i2 or (i1 == i2 == sp[0] and tag != 'equal'):
                    c = a1 + (sp[0] - i1) if tag == 'equal' else a1
                    j1 = c if j1 is None else min(j1, c)
                if i1 < sp[1] <= i2 or (i1 == i2 == sp[1] and tag != 'equal'):
                    c = a1 + (sp[1] - i1) if tag == 'equal' else a2
                    j2 = c if j2 is None else max(j2, c)
            js[k] = (j1, j2) if j1 is not None and j2 is not None else None
        out.append((sp[0], sp[1], js))
    return out


def region_toks(O, k1, k2, V):
    """the words of OCR O from word k1 to k2, folded, each with the OCR word indices it comes from (a word divided at a line end
    joined; specks of one to three letters that are no Latin word left out)"""
    out = []; carry = False
    for kk in range(k1, k2):
        w = O.words[kk][2]
        if ROMAN.fullmatch(w): continue
        w2 = amp(w)
        for m in WORD.finditer(w2):
            f = fw(m.group())
            if not f: continue
            if carry: out[-1] = (out[-1][0] + f, out[-1][1], kk); carry = False; continue
            if len(m.group()) <= 3 and not V.get(f, 0) and not re.search(r'[^\W\d_][-¬—]$', w2): continue
            out.append((f, kk, kk))
        if re.search(r'[^\W\d_][-¬—]$', w2) and out: carry = True
    return out


def place_kind(a2, lt, raws, caps, V):
    """the kind of a stretch: a2 the text's letters, lt the letters of each OCR's reading, raws their words"""
    wts = {k: otoks(r) for k, r in raws.items()}
    cont = {k: content(wts[k], V) for k in wts}
    if len(lt) < 2: return 'reader'
    ks = list(lt)
    if a2 and any(lt[k] == a2 for k in ks): return 'noise'
    if len(a2) >= MIN_ADD and all(len(lt[k]) <= 2 or cont[k] <= 0.25 * len(a2) - 6 for k in ks): return 'base only'
    if a2 and all(near_eq(a2, lt[k]) for k in ks): return 'noise'
    if a2 and min(len(lt[k]) for k in ks) == 0 and any(lt[k] and (near_eq(a2, lt[k]) or (caps and lev(a2, lt[k]) <= len(a2) // 3)) for k in ks):
        return 'noise'   # one OCR lost the line, the other reads the text's words with its errors
    if a2 and any(lt[k] and near_eq(a2, lt[k]) for k in ks) and not all(V.get(w, 0) for k in ks if not near_eq(a2, lt[k]) for w in wts[k]):
        return 'noise'   # one OCR reads the text's words, the other has no Latin words there
    if lt[ks[0]] == lt[ks[1]]:
        wt = wts[ks[0]]
        if a2 and lt[ks[0]] and lev(a2, lt[ks[0]]) <= max(1, len(a2) // 6) and not all(V.get(w, 0) for w in wt): return 'noise'
        if not lt[ks[0]]: return 'both'
        if all(V.get(w, 0) or len(w) >= 5 for w in wt): return 'both'
        return 'reader'
    near = [a2 and lev(a2, lt[k]) <= max(1, len(a2) // 5) for k in ks]
    if all(near): return 'noise'
    if max(cont.values()) >= 2 or a2: return 'reader'
    return 'noise'


def classify_region(X, O2, M2, t1, t2, V):
    """the places of a region of the text's words t1..t2 that are not matched in both OCRs"""
    a = X.S[X.lstart[t1]:X.lend[t2 - 1]]
    rd = {}
    for O, M in zip(O2, M2):
        sd = side(X, O, M, t1, t2)
        if sd is None or sd[3] - sd[2] > 3 * len(a) + 60: rd[O.name] = None; continue
        b, ks, jp, jn = sd
        rd[O.name] = {'k': [ks[0], ks[-1] + 1] if ks else [O.wof[jp] + 1] * 2 if jp >= 0 else [0, 0], 'j': [jp, jn]}
    base = {'t': [t1, t2], 'unit': X.words[t1][0], 'part': X.words[t1][1], 'text': ' '.join(X.words[t][4] for t in range(t1, t2))}
    if not all(rd.values()):
        return [dict(base, kind='order', ocr={k: (dict(v, raw=Ox.raw(*v['k'])) if v else None) for (k, v), Ox in zip(rd.items(), O2)})]
    TT = [fw(X.words[t][4]) for t in range(t1, t2)]
    toks = {O.name: region_toks(O, *rd[O.name]['k'], V) for O in O2}
    sps = subplaces(TT, {k: [x[0] for x in v] for k, v in toks.items()})
    res = []
    for i1, i2, js in sps:
        sub = {'t': [t1 + i1, t1 + i2], 'unit': X.words[min(t1 + i1, len(X.words) - 1)][0], 'part': X.words[min(t1 + i1, len(X.words) - 1)][1],
               'text': ' '.join(X.words[t][4] for t in range(t1 + i1, t1 + i2)), 'ocr': {}}
        lt = {}; raws = {}
        for O in O2:
            k = O.name; jj = js.get(k)
            if not jj or None in jj: sub['ocr'][k] = None; continue
            ws = toks[k][jj[0]:jj[1]]
            k1 = ws[0][1] if ws else (toks[k][jj[0]][1] if jj[0] < len(toks[k]) else rd[k]['k'][1])
            k2 = ws[-1][2] + 1 if ws else k1
            raw = O.raw(k1, k2) if ws else ''
            sub['ocr'][k] = {'raw': raw, 'k': [k1, k2]}
            lt[k] = ''.join(x[0] for x in ws); raws[k] = raw
        a2 = ''.join(TT[i1:i2])
        caps = any(len(X.words[t][4]) >= 2 and X.words[t][4].isupper() for t in range(t1 + i1, t1 + i2))
        kind = place_kind(a2, lt, raws, caps, V)
        if kind == 'base only':   # words at its edges that an OCR reads are in the other print
            jj = {k: list(js[k]) for k in lt}
            nr = lambda x, y: near_eq(x, y) or (len(x) >= 4 and lev(x, y) <= len(x) // 3)
            while i1 < i2 and any(jj[k][0] < jj[k][1] and nr(TT[i1], toks[k][jj[k][0]][0]) for k in jj):
                for k in jj:
                    if jj[k][0] < jj[k][1] and nr(TT[i1], toks[k][jj[k][0]][0]): jj[k][0] += 1
                i1 += 1
            while i2 > i1 and any(jj[k][0] < jj[k][1] and nr(TT[i2 - 1], toks[k][jj[k][1] - 1][0]) for k in jj):
                for k in jj:
                    if jj[k][0] < jj[k][1] and nr(TT[i2 - 1], toks[k][jj[k][1] - 1][0]): jj[k][1] -= 1
                i2 -= 1
            sub.update({'t': [t1 + i1, t1 + i2], 'text': ' '.join(X.words[t][4] for t in range(t1 + i1, t1 + i2))})
            if len(''.join(TT[i1:i2])) < MIN_ADD: kind = 'reader'
        sub['kind'] = kind
        if i1 == i2: sub['after'] = X.words[t1 + i1 - 1][4] if t1 + i1 > 0 else ''
        res.append(sub)
    return res


def insertions(X, O2, M2, ok2, cov2, V):
    """places between two words of the text matched in both OCRs where both OCRs have letters more"""
    out = []
    for t in range(len(X.words) - 1):
        if not all(ok[t] and ok[t + 1] for ok in ok2): continue
        rd = {}
        for O, M, cov in zip(O2, M2, cov2):
            jp = max([M[i] for i in range(X.lstart[t], X.lend[t])] + [-1])
            jn = min([M[i] for i in range(X.lstart[t + 1], X.lend[t + 1]) if M[i] >= 0] or [-1])
            if jp < 0 or jn < 0 or jn - jp <= 1 or jn - jp > 4000: rd[O.name] = None; continue
            ks = [k for k in ocr_words(O, jp, jn) if not any(cov[j] for j in range(*O.wl[k]))]
            if not ks: rd[O.name] = None; continue
            raw = ' '.join(O.words[k][2] for k in ks)
            rd[O.name] = {'raw': raw, 'k': [ks[0], ks[-1] + 1]}
        if not all(rd.values()): continue
        rs = list(rd.values()); lt = [letters_of(r['raw']) for r in rs]
        wts = [otoks(r['raw']) for r in rs]
        cont = [content(wt, V) for wt in wts]
        if min(len(x) for x in lt) == 0 or min(cont) == 0: continue
        if all(len(x) >= MIN_ADD for x in lt) and min(cont) >= MIN_ADD: kind = 'witness only'
        elif lt[0] == lt[1] and all(V.get(w, 0) or len(w) >= 5 for w in wts[0]): kind = 'both'
        elif min(cont) >= 3: kind = 'reader'
        else: continue
        out.append({'t': [t + 1, t + 1], 'kind': kind, 'unit': X.words[t + 1][0], 'part': X.words[t + 1][1], 'text': '',
                    'after': X.words[t][4], 'ocr': rd})
    return out


def free_runs(X, O, M, places, V):
    """stretches of OCR words that no letter of the text is matched with and that no place reads: [(k1, k2, content)]"""
    cov = [False] * len(O.S)
    for j in M:
        if j >= 0: cov[j] = True
    used = set()
    for p in places:
        r = (p.get('ocr') or {}).get(O.name)
        if r and 'k' in r: used.update(range(*r['k']))
    free = lambda k: not any(cov[slice(*O.wl[k])]) and k not in used
    out = []; k = 0; n = len(O.words)
    while k < n:
        if O.wl[k][1] > O.wl[k][0] and free(k):
            k1 = k
            while k < n and (free(k) or O.wl[k][1] == O.wl[k][0]): k += 1
            raw = O.raw(k1, k)
            c = content(otoks(raw), V)
            let = [ch for ch in raw if ch.isalpha()]
            if c >= DROP_MIN and sum(ch.isupper() for ch in let) < 0.6 * len(let): out.append((k1, k, c))
        else: k += 1
    return out


def dropped(X, O2, M2, places, V):
    """passages of the other print that the text lacks: stretches of OCR words that no word of the text is matched with, in both
    OCRs (their words shared), placed after the word of the text matched last before them"""
    (D, T), (MD, MT) = O2, M2
    rD = free_runs(X, D, MD, places, V); rT = free_runs(X, T, MT, places, V)
    inv = {}
    for i, j in enumerate(MD):
        if j >= 0: inv[j] = i
    out = []
    for k1, k2, c in rD:
        wd = set(w for w in otoks(D.raw(k1, k2)) if len(w) >= 3)
        lf = D.words[k1][0]; best = None
        for q1, q2, c2 in rT:
            if abs(T.words[q1][0] - lf) > 1: continue
            wt = set(w for w in otoks(T.raw(q1, q2)) if len(w) >= 3)
            sh = len(wd & wt) / max(1, min(len(wd), len(wt)))
            if sh >= 0.5 and (best is None or sh > best[0]): best = (sh, q1, q2)
        if not best: continue
        j = D.wl[k1][0] - 1
        while j >= 0 and j not in inv: j -= 1
        i = inv.get(j, -1); t = X.wof[i] + 1 if i >= 0 else 0
        if t >= len(X.words): t = len(X.words) - 1
        out.append({'t': [t, t], 'kind': 'witness only', 'unit': X.words[t][0], 'part': X.words[t][1], 'text': '',
                    'after': X.words[t - 1][4] if t > 0 else '', 'leaf': lf, 'free': True,
                    'ocr': {D.name: {'raw': D.raw(k1, k2), 'k': [k1, k2]}, T.name: {'raw': T.raw(best[1], best[2]), 'k': [best[1], best[2]]}}})
    return out


# ---------- what a place is: spelling, abbreviations and references set apart ----------
REF = set('''lib li libro libri libros cap c ca caput capite capit epist epistol epistola epistolam ep q quaest quaestio quaestione ar art
articulo dist distinct distinctio parag par part parte hom homil homilia serm sermo sermone ser tract tractat tractatu tom sess can
col pag p num n seq sequenti sequentibus infra supra alias ibid ibidem idem id vers v cont contra in de ad et ex b s d sanct
beatus beati sanctus sancti divus diui'''.split())
REF = {fold(w)[0] for w in REF}


APP = {fold(w)[0] for w in 'parag par cap c ca lib li num n p pag col q quaest qu art dist vers v tom sess can seq sequent'.split()}


def spfold(f):
    """a folded word with the spellings of the prints set alike: qu as c, doubled letters single, w as u; n (and m) before a
    consonant or at the end of a word left out (the prints' marks of a left-out n or m, which the OCR reads as any accent)"""
    f = f.replace('w', 'u').replace('xs', 'x').replace('qu', 'c').replace('q', 'c')
    f = re.sub(r'(.)\1+', r'\1', f)
    return re.sub(r'n(?=[^aeiou]|$)', '', f)


NUMSTEM = ('''un duo tres tri quatuor quattuor quinque sex septem octo nouem decem undecim duodecim uiginti triginta quadraginta
quinquaginta sexaginta septuaginta octoginta nonaginta centum ducent trecent quadringent quingent mille milia prim secund terti
quart quint sext septim octau non decim undecim duodecim uicesim uigesim tricesim trigesim quadragesim quinquagesim sexagesim
septuagesim octogesim nonagesim centesim ducentesim trecentesim millesim''').split()
NUMWORD = re.compile('^(?:(?:%s)(?:%s)?)+$' % ('|'.join(sorted({fold(w)[0] for w in NUMSTEM}, key=len, reverse=True)),
                                               '|'.join(sorted({fold(w)[0] for w in 'us um o a i e is am os as ae orum'.split()}, key=len, reverse=True))))
ROMAN_LOW = re.compile(r'[ivxlcdm]+[.,;:)]$')


def tok_raw(raw):
    """the words of OCR text or of the text: (folded, as written, written short: a full stop after it), a word divided at a line
    end joined; a number in figures or roman numerals is #"""
    raw = re.sub(r'(?<=[^\W\d_])[-¬—]\s+(?=[^\W\d_])', '', amp(raw))
    out = [('#', '#', False)] if re.search(r'\d', raw) else []
    for m in WORD.finditer(raw):
        w = m.group()
        if (ROMAN.fullmatch(raw[m.start():m.end() + 1]) and w.isupper()) or ROMAN_LOW.fullmatch(raw[m.start():m.end() + 1]):
            out.append(('#', '#', False)); continue
        f = fw(w)
        if f in ('cc', 'ci', 'ei') and len(w) == 2: f = 'ec'   # "et" read as ct, cl, el
        if f: out.append((f, w, raw[m.end():m.end() + 1] in '.:'))
    return out


def text_toks(X, t1, t2):
    out = []
    for t in range(t1, t2):
        u, part, a, b, w = X.words[t]; tx = X.text(u, part)
        out.append((fw(w), w, tx[b:b + 1] == '.'))
    return out


def tok_eq(a, b):
    return a == b or spfold(a) == spfold(b)


def abbrev(x, y):
    """x is y cut short and written so (a full stop after it), or y is x cut short"""
    a, b = spfold(x[0]), spfold(y[0])
    return (len(a) < len(b) and b.startswith(a) and x[2]) or (len(b) < len(a) and a.startswith(b) and y[2])


def is_ref(f, w, d=False): return f in REF or (w[:1].isupper() and len(w) >= 2) or spfold(f) in REF


def residual(TT, W):
    """the words of the text (TT) and of an OCR reading (W), [(folded, written)], that differ once spelling, abbreviations and
    references are set apart: (text words, OCR words, what was set apart)"""
    num = any(x[0] == '#' for x in W)
    TT = [x for x in TT if not (num and NUMWORD.match(x[0]) and len(x[0]) >= 4)]
    W = [x for x in W if x[0] != '#']
    a = [x[0] for x in TT]; b = [x[0] for x in W]
    refctx = any(x[0] in REF and len(x[0]) <= 6 and x[0] not in ('in', 'de', 'ad', 'ec', 'ex', 'idem', 'id', 'contra', 'cont')
                 for x in TT + W) or any(re.search(r'\d', x[1]) for x in TT + W)
    ra, rb, why = [], [], set()
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [spfold(x) for x in a], [spfold(x) for x in b], autojunk=False).get_opcodes():
        if tag == 'equal':
            if a[i1:i2] != b[j1:j2]: why.add('spelling')
            continue
        A, B = TT[i1:i2], W[j1:j2]
        if A and B and spfold(''.join(x[0] for x in A)) == spfold(''.join(x[0] for x in B)): why.add('division'); continue
        # abbreviations, word for word in order
        ia = ib = 0; ua, ub = [], []
        while ia < len(A) and ib < len(B):
            if tok_eq(A[ia][0], B[ib][0]): ia += 1; ib += 1; continue
            if abbrev(A[ia], B[ib]): why.add('abbreviation'); ia += 1; ib += 1; continue
            # a word more on one side
            if ib + 1 < len(B) and (tok_eq(A[ia][0], B[ib + 1][0]) or abbrev(A[ia], B[ib + 1])): ub.append(B[ib]); ib += 1; continue
            if ia + 1 < len(A) and (tok_eq(A[ia + 1][0], B[ib][0]) or abbrev(A[ia + 1], B[ib])): ua.append(A[ia]); ia += 1; continue
            ua.append(A[ia]); ub.append(B[ib]); ia += 1; ib += 1
        ua += A[ia:]; ub += B[ib:]
        if refctx:
            k1 = [x for x in ua if not is_ref(*x)]; k2 = [x for x in ub if not is_ref(*x)]
            if len(k1) < len(ua) or len(k2) < len(ub): why.add('reference')
            ua, ub = k1, k2
        ra += ua; rb += ub
    return ra, rb, why


def near_reads(b1, b2):
    s1 = spfold(''.join(x[0] for x in b1)); s2 = spfold(''.join(x[0] for x in b2))
    return lev(s1, s2) <= max(1, max(len(s1), len(s2)) // 4)


def judge1(TT, raws, V):
    res = {k: residual(TT, tok_raw(r)) for k, r in raws.items()}
    got = list(res.values())
    agree = [not v[0] and not v[1] for v in got]
    why = sorted(set().union(*[v[2] for v in got]))
    if all(agree): return 'same', why, 0
    # letters: the text's and each OCR's, words run together or divided alike
    la = spfold(''.join(x[0] for x in TT)); lb = [spfold(''.join(x[0] for x in tok_raw(r))) for r in raws.values()]
    if la and any(b == la for b in lb): return 'same', why + ['letters'], 0
    if all(not v[0] for v in got) and all(is_ref(x[0], x[1]) or V.get(x[0], 0) < 2 for v in got for x in v[1]):
        return 'same', why + ['heads or no Latin'], 0
    if len(lb) == 2 and la and all(lev(la, b) <= max(1, len(la) // 5) for b in lb):
        shared = {x[0] for x in got[0][1] if V.get(x[0], 0) >= 2} & {x[0] for x in got[1][1] if V.get(x[0], 0) >= 2}
        if not shared: return 'same', why + ['ocr'], 0
    size = sum(len(v[0]) + len(v[1]) for v in got)
    if len(got) < 2: return 'reader', why, size
    (a1, b1, _), (a2, b2, _) = got
    W = [tok_raw(r) for r in raws.values()]
    if any(agree):   # one OCR reads the text; the other's words differ from it by OCR errors, or are no Latin words
        bo = b1 if not agree[0] else b2
        if near_reads(W[0], W[1]) or not any(V.get(x[0], 0) >= 2 and len(x[0]) >= 3 for x in bo): return 'same', why + ['ocr'], size
        return 'reader', why, size
    tnear = lambda a, b: lev(spfold(''.join(x[0] for x in a)), spfold(''.join(x[0] for x in b))) <= max(1, len(spfold(''.join(x[0] for x in a))) // 3)
    if a1 and a2 and tnear(a1, b1) and tnear(a2, b2) and not (len(a1) == len(b1) == 1 and V.get(b1[0][0], 0) >= 2): return 'same', why + ['ocr'], size
    if not a1 and not a2 and not any(V.get(x[0], 0) >= 2 for x in b1 + b2): return 'same', why + ['not Latin'], size
    if [spfold(x[0]) for x in a1] == [spfold(x[0]) for x in a2] and [spfold(x[0]) for x in b1] == [spfold(x[0]) for x in b2]:
        words = [x[0] for x in b1]
        if all(V.get(w, 0) >= 2 for w in words):
            one = len(a1) == 1 and len(b1) == 1 and lev(a1[0][0], b1[0][0]) == 1 and len(a1[0][0]) <= 4
            short = not b1 and all(len(x[0]) <= 3 for x in a1)   # a short word that both OCRs lack
            return ('reader' if one or short else 'both'), why, size
    # no sign of another reading: no OCR has a Latin word (of three letters or more) far from every word of the text here, and
    # every word of the text that is not set apart has something like it in each OCR
    nr = lambda x, y: lev(spfold(x), spfold(y)) <= max(1, len(spfold(x)) // 3)
    tw = [x[0] for x in TT]
    real = [x for v in got for x in v[1] if V.get(x[0], 0) >= 3 and (len(x[0]) >= 4 or (len(x[0]) == 3 and all(lev(x[0], t) >= 2 for t in tw)))
            and not any(nr(x[0], t) or nr(t, x[0]) for t in tw)]

    def seen(x, Wk):   # the text's word, or letters like it (three in five), in the OCR's letters
        f = spfold(x); L = spfold(''.join(y[0] for y in Wk)); n = len(f)
        if f in L: return True
        return any(difflib.SequenceMatcher(None, f, L[i:i + n + d]).ratio() >= 0.6 for d in (-1, 0, 1, 2) for i in range(0, max(1, len(L) - n - d + 1)))
    lost = [x for x in {y for v in got for y in v[0]} if len(x[0]) >= 3 and not any(seen(x[0], Wk) for Wk in W)]
    if not real and not lost: return 'same', why + ['ocr'], size
    return 'reader', why, size


def judge(p, X, O2, V, M2):
    """the kind of a place once spelling, abbreviations and references are set apart (place kinds of collate: see PLACE_KINDS);
    a place between two words, or one whose OCR words run into the words next to it, is read with the word before and the
    word after it as well, whichever gives the least difference"""
    if p['kind'] in ('witness only', 'base only'): return p['kind'], []
    t1, t2 = p['t']
    raws = {O.name: p['ocr'][O.name]['raw'] for O in O2 if (p.get('ocr') or {}).get(O.name)}
    if not raws: return 'reader', []
    best = None
    for d1, d2 in ((0, 0), (1, 0), (0, 1), (1, 1)):
        a, b = t1 - d1, t2 + d2
        if a < 0 or b > len(X.words): continue
        if a < b and X.words[a][:2] != X.words[b - 1][:2] and (d1 or d2): continue
        rw = {}
        for O, M in zip(O2, M2):
            if O.name not in raws: continue
            k1, k2 = p['ocr'][O.name]['k']
            if d1 and a < b:
                js = [M[i] for i in range(X.lstart[a], X.lend[a]) if M[i] >= 0]
                if js: k1 = min(k1, O.wof[min(js)])
            if d2 and a < b:
                js = [M[i] for i in range(X.lstart[b - 1], X.lend[b - 1]) if M[i] >= 0]
                if js: k2 = max(k2, O.wof[max(js)] + 1)
            rw[O.name] = O.raw(k1, k2)
        r = judge1(text_toks(X, a, b), rw, V) + ([a, b], rw)
        if best is None or (r[0] == 'same') > (best[0] == 'same') or ((r[0] == 'same') == (best[0] == 'same') and r[2] < best[2]): best = r
        if r[0] == 'same': break
    p['tw'], p['read'] = best[3], best[4]   # the place as read: the text's words and each OCR's words
    return best[0], best[1]


def collate(wit):
    cfg = WIT[wit]
    X = Text(cfg['vol'])
    O2 = [Ocr(wit, 'djvu'), Ocr(wit, 'tesseract')]
    V = latin_vocabulary()
    print('%s letters: text %d, djvu %d, tesseract %d' % (wit, len(X.S), len(O2[0].S), len(O2[1].S)))
    M2 = []; ok2 = []
    for O in O2:
        bl = align(X.S, O.S); M = amap(bl, len(X.S)); ok = matched(X, M)
        M2.append(M); ok2.append(ok)
        print(' ', O.name, 'blocks', len(bl), 'words matched %.3f' % (sum(ok) / len(X.words)))
    places = [q for t1, t2 in regions(X, *ok2) for q in classify_region(X, O2, M2, t1, t2, V)]
    cov2 = []
    for O, M in zip(O2, M2):
        cov = [False] * len(O.S)
        for j in M:
            if j >= 0: cov[j] = True
        cov2.append(cov)
    places += insertions(X, O2, M2, ok2, cov2, V)
    places += dropped(X, O2, M2, places, V)
    places.sort(key=lambda p: (p['t'][0], p['t'][1]))
    for p in places:
        p['kind0'] = p['kind']; p['kind'], p['why'] = judge(p, X, O2, V, M2)
    return {'X': X, 'O2': O2, 'M2': M2, 'ok2': ok2, 'places': places, 'V': V}


def collate_mode(wit):
    C = collate(wit); P = C['places']
    hd = [p for p in P if p.get('part') == 'h']
    P = [p for p in P if p.get('part') != 'h']
    print('headings (not compared):', len(hd))
    print(collections.Counter(p['kind'] for p in P))
    save({'wit': wit, 'places': P}, path('%s_places.json' % wit), indent=0)


# ---------- the readers' batches ----------
RD = os.path.join(W, 'read')
JOBS = os.path.join(WORK, 'open_problems', 'readers', 'bellarmine_round1.json')
PROMPT_READ = os.path.join(ROOT, 'tools', 'transcription', 'READ_PROMPT_BEL.md')
PER_SONNET, PER_OPUS = 22, 18
SEED = 1620


def label(wit, lf, col):
    """the page or column of the other print at a leaf (column 0 left, 1 right)"""
    if wit == 'a88': return 'Ingolstadt 1588, col. %d' % (2 * lf - 41 + col)
    if wit == 'v99': return 'Venice 1599, col. %d' % (2 * lf - 97 + col)
    return 'Vives 1870, t. %s, p. %d' % ({'v3': 'III', 'v12': 'XII'}[wit], lf - {'v3': 5, 'v12': 9}[wit])


def page_ref(wit, lf, col):
    return label(wit, lf, col).split(', ', 1)[1] if wit in ('a88', 'v99') else 'p. %d' % (lf - {'v3': 5, 'v12': 9}[wit])


def crop(wit, O2, ranges, pad=1):
    """crops of the full column lines of the other print that hold the OCR words of each OCR in ranges ({name: [k1, k2]}),
    pad lines above and below: [(label, PIL image, leaf, column)]"""
    from PIL import Image
    by = collections.defaultdict(list)
    for O in O2:
        r = ranges.get(O.name)
        if not r: continue
        for k in range(max(0, r[0]), min(len(O.words), max(r[1], r[0] + 1))):
            lf, key, t, b = O.words[k]; by[(lf, int(key.split('.')[0]))].append(b)
    out = []
    D = O2[0]
    for (lf, col) in sorted(by):
        bs = by[(lf, col)]
        im = Image.open(path('img', wit, 'n%d.jpg' % lf)).convert('L')
        y0 = min(b[1] for b in bs); y1 = max(b[3] for b in bs)
        hs = sorted(b[3] - b[1] for b in bs); lh = max(30, hs[len(hs) // 2] * 1.3)
        # the column: the djvu words of this column near these lines
        cw = [w[3] for w in D.words if w[0] == lf and int(w[1].split('.')[0]) == col and w[3][1] > y0 - 6 * lh and w[3][3] < y1 + 6 * lh]
        x0 = min([b[0] for b in cw + bs]); x1 = max([b[2] for b in cw + bs])
        box = (max(0, int(x0 - 25)), max(0, int(y0 - (pad + 0.35) * lh)), min(im.width, int(x1 + 25)), min(im.height, int(y1 + (pad + 0.35) * lh)))
        out.append((label(wit, lf, col), im.crop(box), lf, col))
    return out


def text_of(X, t1, t2):
    """the text's words t1..t2 as they stand (a new unit begins after ' ¶ ')"""
    out = []; t = t1
    while t < t2:
        u, part = X.words[t][:2]; a = X.words[t]
        while t < t2 and X.words[t][:2] == (u, part): t += 1
        out.append(X.text(u, part)[a[2]:X.words[t - 1][3]])
    return ' ¶ '.join(out)


def ctx(X, t, n, side):
    """n words of the text before word t (side -1) or from word t on (side +1), within the unit and part"""
    if side < 0:
        t0 = t - 1
        if t0 < 0: return ''
        u = X.words[t0][:2]; t1 = t0
        while t1 > 0 and t0 - t1 < n - 1 and X.words[t1 - 1][:2] == u: t1 -= 1
        return X.text(*u)[X.words[t1][2]:X.words[t0][3]]
    if t >= len(X.words): return ''
    u = X.words[t][:2]; t1 = t
    while t1 + 1 < len(X.words) and t1 - t < n - 1 and X.words[t1 + 1][:2] == u: t1 += 1
    return X.text(*u)[X.words[t][2]:X.words[t1][3]]


def short(X, t1, t2, n=12):
    if t2 - t1 <= 2 * n + 4: return text_of(X, t1, t2)
    return text_of(X, t1, t1 + n) + ' … [%d words] … ' % (t2 - t1 - 2 * n) + text_of(X, t2 - n, t2)


def ocr_range(X, O, M, t1, t2, r=None):
    """the OCR words of the text's words t1..t2 (or of the place's OCR words r), with the words matched around them"""
    if r and 'k' in r and r['k'][1] > r['k'][0]: k1, k2 = r['k']
    else: k1 = k2 = None
    jp = max([M[i] for i in range(X.lstart[t1 - 1], X.lend[t1 - 1])] + [-1]) if t1 > 0 else -1
    jn = min([M[i] for i in range(X.lstart[t2], X.lend[t2]) if M[i] >= 0] or [-1]) if t2 < len(X.words) else -1
    a = O.wof[jp] if jp >= 0 else None; b = O.wof[jn] + 1 if jn >= 0 else None
    if k1 is None:
        if a is not None and b is not None and 0 <= b - a <= 400: return [a, b]
        if a is not None: return [a, a + 6]
        if b is not None: return [max(0, b - 6), b]
        return None
    return [min(k1, a) if a is not None and k1 - a < 30 else k1, max(k2, b) if b is not None and b - k2 < 30 else k2]


def item_of(wit, C, key, t1, t2, kind, extra=None):
    X, O2, M2 = C['X'], C['O2'], C['M2']
    ranges = {}
    for O, M in zip(O2, M2):
        r = ocr_range(X, O, M, t1, t2, (extra or {}).get(O.name))
        if r: ranges[O.name] = r
    parts = crop(wit, O2, ranges)
    if not parts: return None
    img = os.path.join(RD, 'img', key + '.jpg')
    import mil_collate
    mil_collate.stack([(lab, c) for lab, c, lf, col in parts], img)
    words = short(X, t1, t2) if kind == 'base only' else text_of(X, t1, t2)
    it = {'key': key, 'unit': X.words[min(t1, len(X.words) - 1)][0], 'print': WIT[wit]['name'], 'image': img,
          'before': ctx(X, t1, 6, -1), 'words': words, 'after': ctx(X, t2, 6, +1)}
    if kind == 'witness only':
        it['ocr'] = re.sub(r'\s+', ' ', ((extra or {}).get('djvu') or {}).get('raw', '').replace('¬ ', '').replace('ſ', 's'))[:1500]
    meta = {'wit': wit, 't': [t1, t2], 'kind': kind, 'pages': [page_ref(wit, lf, col) for lab, c, lf, col in parts],
            'leaves': [[lf, col] for lab, c, lf, col in parts]}
    return it, meta


def read_items(wit):
    """the items of a witness: the places no script settles (near places together), and the sample of the places the script
    settled (both OCRs read the same other words; the OCRs differ from the text by OCR errors), for Claude Opus"""
    import random
    C = collate(wit); X = C['X']
    P = [p for p in C['places'] if p.get('part') != 'h']
    rp = sorted([p for p in P if p['kind'] in ('reader', 'base only', 'witness only')], key=lambda p: p['t'])
    # a passage at the very start or end of the text that the other print has more is the book before or after it
    first = next(t for t, w in enumerate(X.words) if w[1] == 't')
    rp = [p for p in rp if not (p['kind'] == 'witness only' and (p['t'][0] <= first or p['t'][0] >= len(X.words) - 1))]
    groups = []
    for p in rp:
        g = groups[-1] if groups else None
        t1 = (p.get('tw') or p['t'])[0]
        if g and p['kind'] == 'reader' and all(q['kind'] == 'reader' for q in g) and t1 - g[-1]['t'][1] <= 6 \
                and X.words[min(t1, len(X.words) - 1)][0] == X.words[min(g[0]['t'][0], len(X.words) - 1)][0] and p['t'][1] - g[0]['t'][0] <= 40:
            g.append(p)
        else: groups.append([p])
    items = []
    for n, g in enumerate(groups):
        t1 = min((p.get('tw') or p['t'])[0] for p in g); t2 = max((p.get('tw') or p['t'])[1] for p in g)
        kind = g[0]['kind'] if len(g) == 1 else 'reader'
        extra = g[0].get('ocr') if kind == 'witness only' else None
        r = item_of(wit, C, '%s_r%03d' % (wit, n), t1, t2, kind, extra)
        if r: r[1]['places'] = [[p['t'][0], p['t'][1], p['kind']] for p in g]; items.append(r)
        else: print('no crop', wit, n, t1, t2)
    rnd = random.Random(SEED); sample = []
    both = [p for p in P if p['kind'] == 'both']; same = [p for p in P if p['kind'] == 'same' and 'ocr' in p['why']]
    for kind, ps, k in (('both', both, 15), ('same', same, 10)):
        for p in rnd.sample(ps, min(k, len(ps))):
            t1, t2 = p.get('tw') or p['t']
            r = item_of(wit, C, '%s_s%02d' % (wit, len(sample)), t1, t2, kind)
            if r: r[1]['places'] = [[p['t'][0], p['t'][1], p['kind']]]; sample.append(r)
    return items, sample


def read_mode():
    import random
    for d in ('in', 'out', 'img'): os.makedirs(os.path.join(RD, d), exist_ok=True)
    jobs = []; meta = {}; counts = collections.Counter()

    def batches(its, name, model, task, per):
        if not its: return
        nb = -(-len(its) // per); size = -(-len(its) // nb)
        for b in range(nb):
            bn = '%s%02d' % (name, b); part = its[b * size:(b + 1) * size]
            fi = os.path.join(RD, 'in', bn + '.json'); fo = os.path.join(RD, 'out', bn + '.json')
            with open(fi, 'w', encoding='utf-8') as f: json.dump({'items': part}, f, ensure_ascii=False, indent=1)
            jobs.append({'task': 'BEL %s: %s, %d places' % (bn, task, len(part)), 'model': model,
                         'prompt': 'Read %s and follow it. Read %s and write %s.' % (PROMPT_READ, fi, fo)})
            counts[model] += len(part)
    for wit, title in (('v3', 'De laicis, Vivès 1870 (t. III)'), ('a88', 'De laicis, Ingolstadt 1588'), ('v12', 'Tractatus de potestate, Vivès 1870 (t. XII)')):
        items, sample = read_items(wit)
        for it, m in items + sample: meta[it['key']] = m
        rnd = random.Random(SEED + len(wit))
        # Claude Opus reads afresh every passage one print has more, and a third of the other places; the Sonnet and Opus
        # readings are compared by script (bel_changes.py layer)
        long_ = [it for it, m in items if m['kind'] in ('base only', 'witness only')]
        rest = [it for it, m in items if m['kind'] == 'reader']
        third = rnd.sample(rest, len(rest) // 3)
        batches([it for it, m in items], wit + 'S', 'Claude Sonnet', title + ', read on the page', PER_SONNET)
        batches(long_ + third + [it for it, m in sample], wit + 'O', 'Claude Opus', title + ', read on the page (a check)', PER_OPUS)
        print(wit, 'items', len(items), collections.Counter(m['kind'] for it, m in items), 'Opus', len(long_) + len(third) + len(sample))
    # J25 (tools/transcription/bel_j25.py edges and rows): its batches, if made
    J = os.path.join(WORK, 'bellarmine', 'j25', 'jobs.json')
    if os.path.exists(J):
        for j in load(J): jobs.append(j); counts[j['model']] += j.get('n', 0)
    with open(JOBS, 'w', encoding='utf-8') as f: json.dump([{k: j[k] for k in ('task', 'model', 'prompt')} for j in jobs], f, ensure_ascii=False, indent=1)
    save(meta, os.path.join(RD, 'meta.json'))
    print('jobs', collections.Counter(j['model'] for j in jobs), 'places', dict(counts), JOBS)


def round2_mode(wits):
    """round 2: the places both OCRs read alike, other than the text, that no reader read in round 1 (kind "both"), as crops for
    Claude Opus (read/in/<wit>R2.json; readings in read/out/<wit>O9N.json). Their meta has round 2: word indices of the text as
    it now stands."""
    meta = load(os.path.join(RD, 'meta.json'))
    for wit in wits:
        C = collate(wit); X = C['X']
        M = {k: m for k, m in meta.items() if m['wit'] == wit}
        vol = WIT[wit]['vol']
        mp = remap(Text(vol, ROUND1[vol]), X) if vol in ROUND1 and os.path.exists(ROUND1[vol]) else None
        done = set()
        for k, m in M.items():
            for p in m['places']:
                done.add(tuple(remap_t(mp, p[0], p[1]) if mp and m.get('round', 1) == 1 else p[:2]))
        todo = [p for p in C['places'] if p['kind'] == 'both' and p.get('part') != 'h' and tuple(p['t'][:2]) not in done]
        items = []
        for n, p in enumerate(sorted(todo, key=lambda p: p['t'])):
            t1, t2 = p.get('tw') or p['t']
            r = item_of(wit, C, '%s_c%03d' % (wit, n), t1, t2, 'both')
            if not r: print('no crop', wit, n); continue
            it, m = r; m['kind'] = 'both, read'; m['round'] = 2; m['places'] = [[p['t'][0], p['t'][1], 'both']]
            meta[it['key']] = m; items.append(it)
        with open(os.path.join(RD, 'in', '%sR2.json' % wit), 'w', encoding='utf-8') as f: json.dump({'items': items}, f, ensure_ascii=False, indent=1)
        print(wit, 'round 2 places', len(items))
    save(meta, os.path.join(RD, 'meta.json'))


def same_both(wit, C, V, p):
    """a place the collation took for OCR errors (kind "same") where both OCRs read the same difference by the rule of the readings"""
    return bool(p.get('read')) and bool(ocr_recs(wit, C, p, V, collections.Counter()))


def round3_mode(wits):
    """round 3: the places the collation took for OCR errors (kind "same") where both OCRs read the same difference by the rule
    of the readings (keys <wit>_d###, kind "same, both OCRs"), and a sample of 15 of the other such places (<wit>_e##, kind
    "same, rest"), as crops for Claude Opus (read/in/<wit>R3.json; readings in read/out/<wit>O91.json). The round-1 sample of
    such places is marked with `both` (whether it is of the first kind), for the measure of the places not read."""
    import random
    V = latin_vocabulary()
    meta = load(os.path.join(RD, 'meta.json'))
    for wit in wits:
        C = collate(wit); X = C['X']
        vol = WIT[wit]['vol']
        mp = remap(Text(vol, ROUND1[vol]), X) if vol in ROUND1 and os.path.exists(ROUND1[vol]) else None
        done = set()
        for k, m in meta.items():
            if m['wit'] != wit: continue
            for q in m['places']:
                done.add(tuple(remap_t(mp, q[0], q[1]) if mp and m.get('round', 1) == 1 else q[:2]))
        P = {tuple(p['t'][:2]): p for p in C['places'] if p['kind'] == 'same' and 'ocr' in p['why'] and p.get('part') != 'h'}
        for k, m in meta.items():
            if m['wit'] == wit and m['kind'] == 'same' and m.get('round', 1) == 1:
                q = m['places'][0]; t = tuple(remap_t(mp, q[0], q[1]) if mp else q[:2])
                m['both'] = t in P and same_both(wit, C, V, P[t])
        todo = [p for t, p in sorted(P.items()) if t not in done]
        cand = [p for p in todo if same_both(wit, C, V, p)]
        rest = [p for p in todo if p not in cand]
        smp = sorted(random.Random(SEED + 3).sample(rest, min(15, len(rest))), key=lambda p: p['t'])
        items = []
        for pre, kind, ps in (('d', 'same, both OCRs', cand), ('e', 'same, rest', smp)):
            for n, p in enumerate(ps):
                t1, t2 = p.get('tw') or p['t']
                r = item_of(wit, C, ('%s_%s%03d' if pre == 'd' else '%s_%s%02d') % (wit, pre, n), t1, t2, 'same')
                if not r: print('no crop', wit, pre, n); continue
                it, m = r; m['kind'] = kind; m['round'] = 3; m['places'] = [[p['t'][0], p['t'][1], 'same']]
                meta[it['key']] = m; items.append(it)
        with open(os.path.join(RD, 'in', '%sR3.json' % wit), 'w', encoding='utf-8') as f: json.dump({'items': items}, f, ensure_ascii=False, indent=1)
        print(wit, 'round 3: both OCRs', len(cand), 'sample of the rest', len(smp), 'of', len(rest))
    save(meta, os.path.join(RD, 'meta.json'))


def round4_mode(wits):
    """round 4: every other place the collation took for OCR errors that no round has read (keys <wit>_f###, kind "same, rest"),
    as crops for Claude Opus (read/in/<wit>R4.json; readings in read/out/<wit>O92.json). Run for the Vivès volumes, where these
    places are few; Ingolstadt 1588 has 782 and stays at the round-3 sample."""
    meta = load(os.path.join(RD, 'meta.json'))
    for wit in wits:
        C = collate(wit); X = C['X']
        vol = WIT[wit]['vol']
        mps = [(remap(Text(vol, src), X), rounds) for src, rounds in EARLIER.get(vol, []) if os.path.exists(src)]
        done = {tuple(q[:2]) for k, m in meta.items() if m['wit'] == wit for q in carry(m, mps)['places']}
        P = {tuple(p['t'][:2]): p for p in C['places'] if p['kind'] == 'same' and 'ocr' in p['why'] and p.get('part') != 'h'}
        todo = [p for t, p in sorted(P.items()) if t not in done]
        items = []; n0 = sum(1 for k in meta if k.startswith(wit + '_f'))   # a later run numbers on
        for n, p in enumerate(todo):
            t1, t2 = p.get('tw') or p['t']
            r = item_of(wit, C, '%s_f%03d' % (wit, n0 + n), t1, t2, 'same')
            if not r: print('no crop', wit, n); continue
            it, m = r; m['kind'] = 'same, rest'; m['round'] = 4; m['places'] = [[p['t'][0], p['t'][1], 'same']]
            if mps: m['state'] = len(mps)   # read on the text as it is, after the earlier states
            meta[it['key']] = m; items.append(it)
        fn = os.path.join(RD, 'in', '%sR4%s.json' % (wit, '' if not n0 else '_%d' % n0))
        with open(fn, 'w', encoding='utf-8') as f: json.dump({'items': items}, f, ensure_ascii=False, indent=1)
        print(wit, 'round 4: the rest', len(items), 'of', len(todo))
    save(meta, os.path.join(RD, 'meta.json'))


# ---------- the readings, compared with the text by one rule ----------
# A reader copies the other print's words from the first word of `before` to the last of `after`. The script compares that stretch
# with the text's own stretch (numbers and stops included), whatever the reader's "same" says. Set apart, as in the collation:
# spelling (spfold: u and v, i and j, ae and e, h, doubled letters, a tilde or a left-out m or n), capitals, accents, stops, word
# division, "&" and "et", a word written short with a full stop and the same word in full (abbrev), two reference words for one
# another (REF: "c" and "capite"), and a number in figures, in roman numerals or in words ("1." and "primus") of the same value.
CTOK = re.compile(r"[^\W\d_](?:[^\W\d_]|[\u0300-\u036f])*(?:(?<=q);)?|&|\d+|§")
RVAL = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}


def roman_val(w):
    if re.fullmatch(r'[ivxlc]*[ij]', w) and (w.endswith('j') or 'x' in w) and re.fullmatch(r'[xvij]+|[xlcvij]*[xvij]j', w):
        w = w.upper().replace('J', 'I')   # lowercase numerals ending in j (xxiij) or with an x (xv)
    if not re.fullmatch(r'[IVXLCDM]+', w) or (len(w) == 1 and w not in 'IVX'): return None
    v = 0
    for i, c in enumerate(w):
        x = RVAL[c]; v += -x if i + 1 < len(w) and RVAL[w[i + 1]] > x else x
    return v if v > 0 else None


def clean_read(s):
    """a reader's stretch as plain text: | at a line end and the hyphen before it joined, ¶ and footnote marks out"""
    s = s.replace('ſ', 's').replace('¶', ' ').replace('§', ' parag ').replace('[?]', 'ʔ')
    s = re.sub(r'\(\s*\d+\s*\)', ' ', s)
    s = re.sub(r'[-¬]\s*\|\s*', '', s); s = re.sub(r'(?<=[^\W\d_])\|(?=[^\W\d_])', '', s); s = s.replace('|', ' ')
    return s


def ctoks(s, base=0, where=None):
    """the tokens of a string: {n: the form compared, w: as written, a, b: its place (+ base), dot: a full stop after it, at: where}"""
    out = []
    for m in CTOK.finditer(s):
        w = m.group(); nxt = s[m.end():m.end() + 1]
        if w == 'c' and out and out[-1]['w'] == '&' and out[-1]['b'] == base + m.start():   # "&c" is one token, as "etc"
            out[-1].update({'w': '&c', 'f': 'ecc', 'n': 'ec', 'b': base + m.end(), 'dot': nxt == '.'}); continue
        if 'ʔ' in w:   # a letter or word the reader could not read: fits any letters there
            out.append({'n': 'ʔ' + w, 'w': w, 'f': fw(w.replace('ʔ', '')), 'pat': '.*'.join(re.escape(pf(x)) for x in w.split('ʔ')),
                        'a': base + m.start(), 'b': base + m.end(), 'dot': nxt == '.', 'at': where}); continue
        if w == '§': w = 'parag'
        low_roman = ((re.fullmatch('[ivxlc]*x[ivxlc]*', w) or w in ('ii', 'iii', 'iv', 'vi', 'vii', 'viii')) and roman_val(w.upper())
                     and out and out[-1]['dot'] and (out[-1]['w'][:1].isupper() or (spfold(out[-1]['f']) in APP and 'x' in w)))
        if w.isdigit(): n = '#%d' % int(w)
        elif roman_val(w) and (m.end() >= len(s) or not s[m.end()].isalpha()): n = '#%d' % roman_val(w)
        elif low_roman: n = '#%d' % roman_val(w.upper())   # a numeral in small capitals after a reference word ("Cor. x")
        elif numword_val(w): n = '#%d' % numword_val(w)   # a number in words: compared by its value
        elif w == '&': n = 'ec'
        else:
            f = fw(PMARK.sub(lambda x: PMARKS[x.group()], w))
            if not f: continue   # Greek, Hebrew
            n = spfold(f)
        out.append({'n': n, 'w': w, 'f': 'ec' if w == '&' else fw(PMARK.sub(lambda x: PMARKS[x.group()], w)), 'a': base + m.start(),
                    'b': base + m.end(), 'dot': nxt == '.', 'at': where})
    return out


# a number written as one Latin word, cardinal or ordinal ("secundus", "nongentos"), and its value
_NE = '(?:us|a|um|i|o|am|ae|is|os|as|orum|arum)'
_NV = [(r'un' + _NE, 1), (r'prim' + _NE, 1), (r'duo|duae|duos|duas|duobus|duorum|duarum', 2), (r'secund' + _NE, 2),
       (r'tres|tria|trium|tribus', 3), (r'terti' + _NE, 3), (r'quatt?uor', 4), (r'quart' + _NE, 4), (r'quinque', 5), (r'quint' + _NE, 5),
       (r'sex', 6), (r'sext' + _NE, 6), (r'septem', 7), (r'septim' + _NE, 7), (r'octo', 8), (r'octau' + _NE, 8), (r'nouem', 9),
       (r'non' + _NE, 9), (r'decem', 10), (r'decim' + _NE, 10), (r'undecim' + _NE + '?', 11), (r'duodecim' + _NE + '?', 12),
       (r'uiginti', 20), (r'ui[cg]esim' + _NE, 20), (r'triginta', 30), (r'tri[cg]esim' + _NE, 30), (r'quadraginta', 40),
       (r'quadra[cg]esim' + _NE, 40), (r'quinquaginta', 50), (r'quinqua[cg]esim' + _NE, 50), (r'sexaginta', 60), (r'septuaginta', 70),
       (r'octoginta', 80), (r'nonaginta', 90), (r'centum', 100), (r'centesim' + _NE, 100), (r'ducent' + _NE, 200),
       (r'trecent' + _NE, 300), (r'quadringent' + _NE, 400), (r'quingent' + _NE, 500), (r'se[sx]cent' + _NE, 600),
       (r'septingent' + _NE, 700), (r'octingent' + _NE, 800), (r'nongent' + _NE, 900), (r'mille', 1000), (r'millesim' + _NE, 1000)]
_NVR = [(re.compile(r + '$'), v) for r, v in _NV]


def numword_val(w):
    x = unicodedata.normalize('NFD', w.lower()); x = ''.join(c for c in x if not unicodedata.combining(c))
    x = x.replace('v', 'u').replace('j', 'i').replace('æ', 'ae')
    return next((v for r, v in _NVR if r.match(x)), None)


PMARKS = {'ꝑ': 'per', 'ꝓ': 'pro', 'ꝗ': 'que', 'ꝙ': 'quod'}   # the marked p and q of the prints, written out
PMARK = re.compile('[%s]' % ''.join(PMARKS))


def tilde_short(x, y):
    """x is y written short with a tilde (oẽs for omnes, Dñs for Dominus): x's letters, the tilde aside, are in y in order, with
    the same first and last letter"""
    if not re.search('[\u0303\u0304~]', unicodedata.normalize('NFD', x['w'])): return False
    a, b = pf(x['w']), pf(y['w'])
    if re.search('[\u0303\u0304~]', unicodedata.normalize('NFD', y['w'])):   # both written short (aũt, autẽ)
        return len(a) >= 2 and len(b) >= 2 and a != b and (a.startswith(b) or b.startswith(a))
    if not a or not b or a[0] != b[0] or len(a) >= len(b): return False
    if a[-1] == 'q' and b.startswith(a): return True   # q with a tilde: quam, que, qui
    if a[-1] != b[-1]: return False
    it = iter(b); return all(c in it for c in a)


def pf(w):
    """a word's plain letters for the rules on abbreviations: no accents or tildes, ae and oe kept as written, j as i, v as u"""
    w = w.lower().replace('æ', 'ae').replace('œ', 'oe').replace('ſ', 's').replace('ꝰ', 'us')
    return ''.join(c for c in unicodedata.normalize('NFD', w) if 'a' <= c <= 'z').replace('j', 'i').replace('v', 'u')


def qshort(x, y):
    """x is y cut after a q, the stop or tilde not copied (nunq for nunquam, vndiq for vndique)"""
    a, b = pf(x['w']), pf(y['w'])
    return len(a) >= 3 and a[-1] == 'q' and len(b) > len(a) and b.startswith(a)


def misprint(x, y, V):
    """y is x with one letter wrong and no Latin word, where x is one (a slip of the other print's press, or a reader's). The
    vocabulary holds the misprints of the editions' texts too, so a word is taken as none where it is a hundred times rarer than x,
    or met only once or twice where x is met five times or more. Also a turned letter (n for u, u for n) where y is ten times
    rarer than x, and a syllable set twice or once for twice (cæteterum, repetione) where y is met only once or twice."""
    if x['n'].startswith('#') or y['n'].startswith('#') or len(x['f']) < 2: return False
    a, b = x['f'], y['f']; vx, vy = V.get(a, 0), V.get(b, 0)
    if lev(a, b) == 1 and (vy * 100 < vx or (vy <= 2 and vx >= 5)): return True
    dif = [(p, q) for p, q in zip(a, b) if p != q]
    if len(a) == len(b) and len(dif) == 1 and set(dif[0]) == {'n', 'u'} and vy * 10 < vx: return True
    if vy <= 2 and vx >= 5 and abs(len(a) - len(b)) == 2:
        L, S = (a, b) if len(a) > len(b) else (b, a)
        return any(L[i:i + 2] == L[i + 2:i + 4] and L[:i + 2] + L[i + 4:] == S for i in range(len(L) - 3))
    return False


def book(x, y):
    """x is y written short without a stop, as the name of a book in a reference (Cor and Corinth, Rom and Romanos): a capital, three
    letters or more"""
    return len(x['f']) >= 3 and len(y['f']) > len(x['f']) and y['f'].startswith(x['f']) and x['w'][:1].isupper()


def eq_ab(x, y, ab): return x['n'] == y['n'] or ab(x, y)


def app_short(x, y):
    """two short forms of one reference word, with or without a stop ("li" and "lib", "c" and "cap")"""
    a, b = spfold(x['f']), spfold(y['f'])
    return a in APP and b in APP and a != b and (a.startswith(b) or b.startswith(a))


def wild(x, y):
    """y holds a reader's mark of a letter or word not read ([?], here ʔ), and x fits it"""
    return 'pat' in y and 'pat' not in x and re.fullmatch(y['pat'], pf(x['w'])) is not None


def numlike(t): return t['n'].startswith('#') or (len(t['f']) >= 3 and bool(NUMWORD.match(t['f'])))


def ckinds(A, B):
    """the text's tokens A and the reading's tokens B of one difference (difflib): the tokens that still differ once the rule
    above is applied, and what was set apart"""
    why = set()
    if A and B and spfold(''.join(t['f'] for t in A)) == spfold(''.join(t['f'] for t in B)): return [], [], {'division'}
    if A and B and sorted(t['n'] for t in A) == sorted(t['n'] for t in B): return A, B, {'order'}   # the same words in another order
    if A and B and len(A) + len(B) <= 3:   # a word divided on one side and written short with a tilde on the other (om nes, oẽs)
        mA = {'w': ''.join(t['w'] for t in A), 'f': ''.join(t['f'] for t in A)}; mB = {'w': ''.join(t['w'] for t in B), 'f': ''.join(t['f'] for t in B)}
        if tilde_short(mA, mB) or tilde_short(mB, mA): return [], [], {'abbreviation'}
    if (A or B) and all(numlike(t) or t['f'] in REF for t in A + B) and any(numlike(t) for t in A) and any(numlike(t) for t in B):
        na = sorted(t['n'] for t in A if t['n'].startswith('#')); nb = sorted(t['n'] for t in B if t['n'].startswith('#'))
        if na == nb or not na or not nb: return [], [], {'numbers'}
    ia = ib = 0; ua, ub = [], []
    eq = lambda x, y: x['n'] == y['n'] or wild(x, y) or wild(y, x)
    ab = lambda x, y: not x['n'].startswith('#') and not y['n'].startswith('#') and (ab0(x, y) or app_short(x, y))
    ab0 = lambda x, y: abbrev((x['f'], x['w'], x['dot']), (y['f'], y['w'], y['dot'])) or (x['f'] in REF and y['f'] in REF and x['f'][:1] == y['f'][:1]) \
        or tilde_short(x, y) or tilde_short(y, x) or book(x, y) or book(y, x) or qshort(x, y) or qshort(y, x) or wild(x, y) or wild(y, x)
    # a reference whose number one print gives and the other not (Cor. 5., 1. Corinth. 5.): the rest alike
    na_, nb_ = [t for t in A if not numlike(t)], [t for t in B if not numlike(t)]
    if (len(na_) < len(A)) != (len(nb_) < len(B)) and na_ and len(na_) == len(nb_) and all(eq_ab(x, y, ab) for x, y in zip(na_, nb_)) \
            and any(x['f'] in REF or book(x, y) or book(y, x) for x, y in zip(na_, nb_)):
        return [], [], {'numbers'}
    while ia < len(A) and ib < len(B):
        if eq(A[ia], B[ib]): ia += 1; ib += 1; continue
        if ab(A[ia], B[ib]): why.add('abbreviation'); ia += 1; ib += 1; continue
        kb = next((k for k in range(ib + 1, min(len(B), ib + 7)) if eq(A[ia], B[k]) or ab(A[ia], B[k])), None)
        ka = next((k for k in range(ia + 1, min(len(A), ia + 7)) if eq(A[k], B[ib]) or ab(A[k], B[ib])), None)
        if kb is not None and (ka is None or kb - ib <= ka - ia): ub += B[ib:kb]; ib = kb; continue
        if ka is not None: ua += A[ia:ka]; ia = ka; continue
        ua.append(A[ia]); ub.append(B[ib]); ia += 1; ib += 1
    ua += A[ia:]; ub += B[ib:]
    # numbers of the same value, or a number in words for one in figures, left over on both sides
    if ua and ub and all(numlike(t) for t in ua + ub):
        va = sorted(t['n'] for t in ua if t['n'].startswith('#')); vb = sorted(t['n'] for t in ub if t['n'].startswith('#'))
        if va == vb or len(va) < len(ua) or len(vb) < len(ub): why.add('numbers'); ua, ub = [], []   # figures of other values stay
    # a reference's number or mark one print gives and the other not (quaest. 10., §.)
    if bool(ua) != bool(ub) and all(numlike(t) or t['f'] in APP for t in ua + ub): why.add('numbers'); ua, ub = [], []
    # a word the reader could not read, alone
    if (ua or ub) and all('pat' in t for t in ub) and not ua: why.add('not read'); ua, ub = [], []
    return ua, ub, why


def cdiff(TA, TB, V=None, core=None):
    """the differences of the reading (tokens TB) from the text (TA): [(text tokens, reading tokens, i1, i2, j1, j2, why)]. A word
    more or less beside the same word is moved toward the place's core (core), where the alignment could put it on either side.
    With V, a one-letter slip that makes no Latin word (misprint) is set apart."""
    out = []
    ops = [list(o) for o in difflib.SequenceMatcher(None, [t['n'] for t in TA], [t['n'] for t in TB], autojunk=False).get_opcodes() if o[0] != 'equal']
    # words moved (nati fuissent, fuissent nati): a word more and the same word less, no more than two words apart, are one change
    k = 0
    while k + 1 < len(ops):
        a, b = ops[k], ops[k + 1]
        ins = lambda o: o[1] == o[2] and o[3] < o[4]; dele = lambda o: o[1] < o[2] and o[3] == o[4]
        moved = (ins(a) and dele(b) and [t['n'] for t in TB[a[3]:a[4]]] == [t['n'] for t in TA[b[1]:b[2]]]) or \
                (dele(a) and ins(b) and [t['n'] for t in TA[a[1]:a[2]]] == [t['n'] for t in TB[b[3]:b[4]]])
        if moved and b[1] - a[2] <= 2: ops[k:k + 2] = [['replace', a[1], b[2], a[3], b[4]]]; continue
        k += 1
    for tag, i1, i2, j1, j2 in ops:
        if core and (i1 == i2 or j1 == j2) and not in_core(TA, core, i1, i2):
            kc = [k for k in range(len(TA)) if in_core(TA, core, k, k + 1)] or [k for k in range(len(TA) + 1) if in_core(TA, core, k, k)]
            right = bool(kc) and i2 <= min(kc)
            for _ in range(60):
                if in_core(TA, core, i1, i2): break
                if right and i1 == i2 and i1 < len(TA) and j2 < len(TB) and TB[j1]['n'] == TA[i1]['n'] == TB[j2]['n']: d = 1
                elif right and j1 == j2 and i2 < len(TA) and j1 < len(TB) and TA[i1]['n'] == TB[j1]['n'] == TA[i2]['n']: d = 1
                elif not right and i1 == i2 and i1 > 0 and j1 > 0 and TB[j2 - 1]['n'] == TA[i1 - 1]['n'] == TB[j1 - 1]['n']: d = -1
                elif not right and j1 == j2 and i1 > 0 and j1 > 0 and TA[i2 - 1]['n'] == TB[j1 - 1]['n'] == TA[i1 - 1]['n']: d = -1
                else: break
                i1 += d; i2 += d; j1 += d; j2 += d
        ua, ub, why = ckinds(TA[i1:i2], TB[j1:j2])
        if V is not None and len(ua) == 1 and len(ub) == 1 and (misprint(ua[0], ub[0], V) or misprint(ub[0], ua[0], V)):
            ua, ub = [], []; why.add('misprint')   # a slip of either print
        if ua or ub: out.append((ua, ub, i1, i2, j1, j2, why))
    return out


def stretch(X, t1, t2, n=6):
    """the text's tokens from `before` to `after` of a place (words t1..t2) as the readers had it, with the numbers and stops
    between the words, and the place's core: the characters from the end of the word before it to the start of the word after"""
    tb = t1
    if t1 > 0:
        u = X.words[t1 - 1][:2]; tb = t1 - 1
        while tb > 0 and t1 - 1 - tb < n - 1 and X.words[tb - 1][:2] == u: tb -= 1
    ta = t2
    if t2 < len(X.words):
        u = X.words[t2][:2]
        while ta + 1 < len(X.words) and ta - t2 < n - 1 and X.words[ta + 1][:2] == u: ta += 1
        ta += 1
    toks = []; t = tb
    while t < ta:
        u, part = X.words[t][:2]; a = X.words[t][2]
        while t < ta and X.words[t][:2] == (u, part): t += 1
        b = X.words[t - 1][3]; tx = X.text(u, part)
        toks += ctoks(tx[a:b].replace('[?]', 'ʔʔʔ'), a, (u, part))   # a mark of doubt fits any letters
    core = (X.words[t1 - 1][:2] + (X.words[t1 - 1][3],)) if t1 > 0 else None, (X.words[t2][:2] + (X.words[t2][2],)) if t2 < len(X.words) else None
    return toks, core


def in_core(toks, core, i1, i2):
    """the text's tokens i1..i2 of a difference (or the gap at i1 when i1 == i2) lie in the place's core"""
    lo, hi = core
    def after_lo(t): return lo is None or t['at'] != lo[:2] or t['a'] >= lo[2]
    def before_hi(t): return hi is None or t['at'] != hi[:2] or t['b'] <= hi[2]
    if i1 < i2: return any(after_lo(t) and before_hi(t) for t in toks[i1:i2])
    prev = toks[i1 - 1] if i1 > 0 else None; nxt = toks[i1] if i1 < len(toks) else None
    return (prev is None or before_hi(prev)) and (nxt is None or after_lo(nxt))


# ---------- the layers (bel_changes.py layer [--write]) ----------
# Each place of a witness gives its differences from the text:
#  - a place the readers read (round 1, work/open_problems/readers/bellarmine_round1.json): the reading of Claude Opus where it read
#    the place, else Claude Sonnet's, compared with the text by the rule above (cdiff). A difference in the place's core is taken. A
#    difference the reader saw in the words before or after the place is taken where both readers saw it, or where the two OCRs do
#    not read the text's words there letter for letter (ocr_reads_text); one at the very edge of the stretch is a reader starting or
#    stopping early, and is not taken.
#  - a place where both OCRs read the same other words (kind "both") and no reader read: the words both OCRs read (ocr_diffs).
# Differences no more than two words apart are one item.
LAY = {
    'a88': {'id': 'changes-1588', 'idp': 'c88', 'year': '1588', 'title': 'reading of 1588', 'print': 'Ingolstadt 1588'},
    'v3': {'id': 'changes-1870', 'idp': 'v70', 'year': '1870', 'title': 'reading of Vivès 1870', 'print': 'Vivès 1870'},
    'v12': {'id': 'changes-1870', 'idp': 'v70', 'year': '1870', 'title': 'reading of Vivès 1870', 'print': 'Vivès 1870'},
}
LAYERS = {'LAI20': ['a88', 'v3'], 'POT10': ['v12']}
ADD1608 = {'III', 'XI', 'XX', 'XXII'}   # the chapters where Tutino sets a passage added by hand in 1608 in italic (the English layer's flags)   # in the manifest's order (the viewer shows the last where two mark the same words)
MODELS = {'S': 'Claude Sonnet', 'O': 'Claude Opus'}


def readings():
    """the round-1 items (meta, inputs) and readings {key: {'S': reading, 'O': reading}}"""
    M = load(os.path.join(RD, 'meta.json')); I = {}
    for f in glob.glob(os.path.join(RD, 'in', '*.json')):
        for it in load(f)['items']: I[it['key']] = it
    R = collections.defaultdict(dict)
    for f in sorted(glob.glob(os.path.join(RD, 'out', '*.json'))):
        who = re.match(r'(?:a88|v3|v12)([SO])\d+\.json$', os.path.basename(f)).group(1)
        for r in load(f)['readings']: R[r['key']][who] = r
    return M, I, R


def word_index(X):
    return {(w[0], w[1], w[2]): t for t, w in enumerate(X.words)}


def tok_words(X, WI, toks, gap_at=None, TA=None):
    """the text's word range [t1, t2) of tokens (numbers between words aside); for no tokens, the gap before token gap_at of TA"""
    ts = [WI[(t['at'][0], t['at'][1], t['a'])] for t in toks if (t['at'][0], t['at'][1], t['a']) in WI]
    if ts: return min(ts), max(ts) + 1
    nxt = next((WI[(t['at'][0], t['at'][1], t['a'])] for t in TA[gap_at:] if (t['at'][0], t['at'][1], t['a']) in WI), None) if TA is not None else None
    if nxt is None:
        prv = next((WI[(t['at'][0], t['at'][1], t['a'])] for t in reversed(TA[:gap_at]) if (t['at'][0], t['at'][1], t['a']) in WI), None) if TA is not None else None
        return (prv + 1, prv + 1) if prv is not None else None
    return nxt, nxt


def ocr_reads_text(C, t1, t2):
    """both OCRs read the text's words t1..t2 letter for letter (folded), or, for t1 == t2, have no letters between the words beside"""
    X = C['X']
    for O, M in zip(C['O2'], C['M2']):
        if t1 < t2:
            js = [M[i] for i in range(X.lstart[t1], X.lend[t2 - 1])]
            if not js or any(j < 0 for j in js) or js != list(range(js[0], js[0] + len(js))): return False
        else:
            if t1 <= 0 or t1 >= len(X.words): return False
            jp = [M[i] for i in range(X.lstart[t1 - 1], X.lend[t1 - 1])]; jn = [M[i] for i in range(X.lstart[t1], X.lend[t1])]
            if any(j < 0 for j in jp + jn) or jn[0] != jp[-1] + 1: return False
    return True


RAWV = None


def raw_vocabulary():
    """the words of the Latin editions as written (lower case, long s as s), for the spelling of an OCR word"""
    global RAWV
    if RAWV is None:
        RAWV = collections.Counter()
        for f in sorted(glob.glob(os.path.join(ROOT, 'editions', '*', 'edition.json'))):
            if load(f).get('lang') != 'la' or not os.path.exists(os.path.join(os.path.dirname(f), 'text.json')): continue
            for u in load(os.path.join(os.path.dirname(f), 'text.json'))['units']:
                for x in [u.get('text', '')] + [nt.get('text', '') for nt in u.get('notes', [])]:
                    for m in WORD.finditer(x.replace('ſ', 's')): RAWV[m.group().lower()] += 1
    return RAWV


def ocr_word(w, alt=None):
    """an OCR word as printed: an f the OCR read for a long s set right where the word with s is a word of the collection and the
    word with f is not; the other OCR's word where it is a word of the collection and this one is not"""
    RV = raw_vocabulary(); lw = w.lower()
    if RV.get(lw): return w
    fs = [i for i, c in enumerate(w) if c in 'fſ']
    for n in range(1, 1 << min(len(fs), 4)):
        c = list(w)
        for k, i in enumerate(fs[:4]):
            if n >> k & 1: c[i] = 's'
        if RV.get(''.join(c).lower()): return ''.join(c)
    if alt and RV.get(alt.lower()): return alt
    return w.replace('ſ', 's')


def span_toks(X, t1, t2):
    """the text's tokens of words t1..t2, with the numbers between them"""
    toks = []; t = t1
    while t < t2:
        u, part = X.words[t][:2]; a = X.words[t][2]
        while t < t2 and X.words[t][:2] == (u, part): t += 1
        toks += ctoks(X.text(u, part)[a:X.words[t - 1][3]].replace('[?]', 'ʔʔʔ'), a, (u, part))   # a mark of doubt fits any letters
    return toks


def rec_of(wit, TA, a, b, i1, how, src, pages, leaf, passage, other_passage, reading=None):
    """a difference as a record: the text's tokens a, the other print's tokens b (their string in reading), and for no text
    tokens the gap: the text's tokens before and after (TA[i1 - 1], TA[i1])"""
    gap = (TA[i1 - 1] if i1 > 0 else None, TA[i1] if i1 < len(TA) else None)
    return {'wit': wit, 'ta': a, 'tb': b, 'gap': gap, 'how': how, 'src': src, 'pages': pages, 'leaf': leaf, 'passage': passage,
            'otherPassage': other_passage, 'reading': reading}


def ocr_recs(wit, C, p, V, st):
    """the differences both OCRs read at a place (kind "both"): records with the djvu OCR's words, spelled as printed (ocr_word)"""
    X = C['X']; out = []
    t1, t2 = p.get('tw') or p['t']
    if t1 == t2: t1, t2 = max(0, t1 - 1), min(len(X.words), t2 + 1)   # words the print has more: with the words beside
    TA = span_toks(X, t1, t2)
    ds = {}
    for O in C['O2']:
        raw = (p.get('read') or {}).get(O.name)
        if raw is None: continue
        rd = clean_read(raw.replace('¬ ', '')); TB = ctoks(rd)
        ds[O.name] = (cdiff(TA, TB, V), TB, rd)
    if len(ds) < 2: return out
    (d1, TB1, rd1), (d2, TB2, rd2) = ds['djvu'], ds['tesseract']
    s2 = {(tuple(t['n'] for t in x[0]), tuple(t['n'] for t in x[1])): x for x in d2}
    k = ((p.get('ocr') or {}).get('djvu') or {}).get('k')
    W0 = C['O2'][0].words
    lf, col = (W0[k[0]][0], int(W0[k[0]][1].split('.')[0])) if k and k[0] < len(W0) else (None, 0)
    for x in d1:
        sg = (tuple(t['n'] for t in x[0]), tuple(t['n'] for t in x[1]))
        if sg not in s2: st['OCRs differ, not taken'] += 1; continue
        y = s2[sg]
        ub = [dict(t, w=ocr_word(t['w'], u['w'])) for t, u in zip(x[1], y[1])]
        st['both OCRs'] += 1
        r = rec_of(wit, TA, x[0], ub, x[2], 'both OCRs', None, None, lf, text_of(X, max(0, t1 - 4), min(len(X.words), t2 + 4)),
                   ' '.join(ocr_word(t['w']) for t in TB1), None)
        r['col'] = col; out.append(r)
    return out


# the witnesses whose places read alike by both OCRs, and not read, are taken from the OCRs: measured on the places Claude Opus
# read, the OCRs' differences held at 13 of 14 places in Vivès t. III, at 8 of 15 in 1588 and 7 of 13 in Vivès t. XII
OCR_ONLY = set()   # since round 2 (round2_mode) every such place is read on the page
EDGE_SKIPS = []
ROUND1 = {'LAI20': path('text_round1_LAI20.json')}   # De laicis as the readers had it, before the marks of doubt were supplied (bel_j25.py FIX)
# Earlier states of the text and the rounds read on them, whose places are carried over to the text as it is (remap): De laicis
# before the marks of doubt were supplied; the Tractatus before two words divided at a page end without a hyphen were joined
# (bel_data.py PAGEJOIN, 2026-12-31).
# A place read on a later state carries `state` (the number of earlier states before it; none: 0) and is not carried over again.
EARLIER = {'LAI20': [(ROUND1['LAI20'], {1})], 'POT10': [(path('text_round4_POT10.json'), {1, 2, 3, 4})]}


def carry(m, mps):
    """a meta entry's places on the text as it is: through each earlier state (remap) later than the one it was read on"""
    out = m
    for i, (mp, rounds) in enumerate(mps):
        if out.get('round', 1) in rounds and m.get('state', 0) <= i:
            out = dict(out, t=remap_t(mp, *out['t']), places=[remap_t(mp, p[0], p[1]) + p[2:] for p in out['places']])
    return out


def remap(Xo, X):
    """the index in X of each word of Xo (an earlier state of the text): words of a unit and part matched in order; a word
    joined with the next (Pau[?] lus, Paulus) goes to the joined word"""
    out = [None] * (len(Xo.words) + 1); out[-1] = len(X.words)
    def runs(Y):
        r = collections.OrderedDict()
        for t, w in enumerate(Y.words): r.setdefault(w[:2], []).append(t)
        return r
    ro, rn = runs(Xo), runs(X)
    for k, ts in ro.items():
        tn = rn.get(k, [])
        a = [fw(Xo.words[t][4]) for t in ts]; b = [fw(X.words[t][4]) for t in tn]
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            for i in range(i1, i2):
                out[ts[i]] = tn[j1 + min(i - i1, j2 - j1 - 1)] if j2 > j1 else (tn[j1] if j1 < len(tn) else (tn[-1] + 1 if tn else 0))
    assert None not in out
    return out


def remap_t(mp, t1, t2):
    return [mp[t1], mp[t1]] if t1 == t2 else [mp[t1], mp[t2 - 1] + 1]


def place_records(wit, C, V):
    """the differences of a witness from the text, as records, and the counts of the readings"""
    X = C['X']; WI = word_index(X)
    M, I, R = readings()
    vol = WIT[wit]['vol']
    mps = [(remap(Text(vol, src), X), rounds) for src, rounds in EARLIER.get(vol, []) if os.path.exists(src)]
    M = {k: carry(m, mps) if m['wit'] == wit else m for k, m in M.items()}
    recs = []; st = collections.Counter(); agree = []; sample = {'both': [], 'same': [], 'cand': [], 'rest': []}
    read_places = set()
    for key, m in sorted(M.items()):
        if m['wit'] != wit: continue
        if m.get('superseded'): continue   # the same place read again on a later state of the text (its key)
        rs = R.get(key, {})
        if not rs: st['not read'] += 1; continue
        if m.get('round') in (2, 3, 4): st['round %d places' % m['round']] += 1
        TA, core = stretch(X, *m['t'])
        D = {}
        for who, r in rs.items():
            rd = clean_read(r['reads']); TB = ctoks(rd)
            D[who] = (cdiff(TA, TB, V, core), TB, rd)
        sig = lambda d: [(tuple(t['n'] for t in x[0]), tuple(t['n'] for t in x[1])) for x in d if in_core(TA, core, x[2], x[3])]
        if 'S' in D and 'O' in D and m['kind'] in ('reader', 'base only', 'witness only'):
            agree.append((key, sig(D['S'][0]) == sig(D['O'][0]), sig(D['S'][0]), sig(D['O'][0])))
        who = 'O' if 'O' in D else 'S'
        d, TB, rd = D[who]
        dk = [x for x in d if not set_aside(wit, x)]   # the measures leave out what EXCLUDE sets aside
        if m['kind'] in ('both', 'same') and who == 'O':
            sample[m['kind']].append((key, sig(dk)))
        # the places taken for OCR errors (kind "same"): those where both OCRs read the same difference (round 3, all read) and a
        # sample of the rest (round 1 sample not of that kind, and the round 3 sample), for the measure of the places not read
        if who == 'O' and (m['kind'] == 'same, rest' or (m['kind'] == 'same' and m.get('both') is False)): sample['rest'].append((key, sig(dk)))
        if who == 'O' and (m['kind'] == 'same, both OCRs' or (m['kind'] == 'same' and m.get('both'))): sample['cand'].append((key, sig(dk)))
        for p in m['places']: read_places.add(tuple(p[:2]))
        other = {k: {(tuple(t['n'] for t in x[0]), tuple(t['n'] for t in x[1])) for x in v[0]} for k, v in D.items() if k != who}
        for ua, ub, i1, i2, j1, j2, why in d:
            if (j1 == 0 or j2 == len(TB)) and len(ua) > len(ub):   # words the reading lacks at its start or end: the crop's edge
                st['reading edge, not taken'] += 1; EDGE_SKIPS.append((key, ' '.join(t['w'] for t in ua), ' '.join(t['w'] for t in ub))); continue
            if in_core(TA, core, i1, i2): kind = 'core'
            elif i1 == 0 or i2 == len(TA) or j1 == 0 or j2 == len(TB): st['edge, not taken'] += 1; continue
            else:
                s_ = (tuple(t['n'] for t in ua), tuple(t['n'] for t in ub))
                if other and all(s_ in o for o in other.values()): kind = 'context, both readers'
                else:
                    tw = tok_words(X, WI, ua, i1, TA)
                    if tw and not ocr_reads_text(C, *tw): kind = 'context, OCRs unsure'
                    else: st['context, not taken'] += 1; continue
            st[kind] += 1
            how = ' and '.join(MODELS[k] for k in ('S', 'O') if k in D and (k == who or (tuple(t['n'] for t in ua), tuple(t['n'] for t in ub)) in other.get(k, ())))
            recs.append(rec_of(wit, TA, ua, ub, i1, how, key, m['pages'], m['leaves'][0][0], ' '.join([I[key]['before'], I[key]['words'], I[key]['after']]).strip(), rd, rd))
    # the places both OCRs read alike that no reader read
    places = {}
    for p in C['places']:
        if p['kind'] != 'both' or p.get('part') == 'h': continue
        places[tuple(p['t'][:2])] = p
        if tuple(p['t'][:2]) in read_places: continue
        if wit not in OCR_ONLY: st['both OCRs, not read'] += 1; continue
        for r in ocr_recs(wit, C, p, V, st): recs.append(r)
    # the OCRs' differences at the places Claude Opus read (the sample of round 1 and round 2), against Claude Opus's reading
    for key, m in M.items():
        if m['wit'] != wit or m['kind'] not in ('both', 'both, read') or 'O' not in R.get(key, {}): continue
        p = places.get(tuple(m['places'][0][:2]))
        if p is None: continue
        got = {(tuple(t['n'] for t in r['ta']), tuple(t['n'] for t in r['tb'])) for r in ocr_recs(wit, C, p, V, collections.Counter())}
        TA, core = stretch(X, *m['t']); TB = ctoks(clean_read(R[key]['O']['reads']))
        opus = {(tuple(t['n'] for t in x[0]), tuple(t['n'] for t in x[1])) for x in cdiff(TA, TB, V, core) if in_core(TA, core, x[2], x[3])}
        sample.setdefault('ocr path', []).append((key, bool(got), 'same' if got == opus else ('none' if not opus else 'other')))
    sample['n same ocr unread'] = sum(1 for p in C['places'] if p.get('part') != 'h' and p['kind'] == 'same' and 'ocr' in p['why']
                                      and tuple(p['t'][:2]) not in read_places)
    return recs, st, agree, sample


PUNCT = '.,;:!?)»]'


def how_text(hows):
    hs = [h for h in hows if h != 'both OCRs']
    if not hs: return 'Both OCRs of the print read these words; not read on the page'
    models = sorted({m for h in hs for m in h.split(' and ')}, key=['Claude Sonnet', 'Claude Opus'].index)
    return 'Read on the page by ' + ' and '.join(models) + ('; in part, both OCRs of the print' if 'both OCRs' in hows else '')


def ins_pos(text, prev, nxt, later):
    """where the other print's words go when the text has none there: after the word before and its stops (a later print), or
    before the word after (an earlier print)"""
    if later or nxt is None:
        k = prev['b']
        while k < len(text) and text[k] in PUNCT: k += 1
        return k
    return nxt['a']


# Items set aside by hand, with the reason: De laicis VI.8, 1620 prints "Nã 1.ſa.10." (I for the I of Isa., set as a figure and a
# stop), where 1588 has "Isaiae 10."; the transcription keeps the print's figure, and the script reads a word "sa" that 1588 lacks.
# Vivès t. III has the same place ("Nam Isaiæ X."). Vivès t. III sets the reference "1. Tim. 1" of De laicis XI.5 in a footnote
# (read on the page), so its text does not lack it.
EXCLUDE = {('a88', 'VI.8', 'sa'), ('v3', 'VI.8', 'sa'), ('v3', 'XI.5', 'Tim')}


def set_aside(wit, x):
    """a difference (text tokens, print tokens, ...) that EXCLUDE sets aside by hand"""
    u = next((t['at'][0] for t in x[0] + x[1] if t.get('at')), None)
    s_ = re.sub(r'[\d.\s]', '', ' '.join(t['w'] for t in x[0]) or ' '.join(t['w'] for t in x[1]))
    return any(wit == w and u == uu and s_.startswith(s0) for w, uu, s0 in EXCLUDE)
# Notes on items, by hand: Vivès t. XII sets at the head of p. 17 (in III.9) a line of III.13, which it lacks there (read on the page).
NOTES = {('v12', 'III.9', 'Reges terr'): ' (Vivès sets this line of III.13 at the head of p. 17, out of place)',
         ('v12', 'III.13', 'Reges terr'): ' (Vivès sets this line at the head of p. 17, in III.9)'}


def items_of(wit, recs, X):
    """the layer's items: records of one unit and part no more than two words apart are one item"""
    L = LAY[wit]; later = WIT[wit]['later']; ia = WIT[wit]['ia']
    order = {u['id']: i for i, u in enumerate(X.units)}
    out = []
    for r in recs:
        if r['ta']:
            r['u'], r['p'] = r['ta'][0]['at']; r['a'], r['b'] = r['ta'][0]['a'], r['ta'][-1]['b']
        else:   # no text words: the other print's words go into the gap
            prev, nxt = r['gap']
            ref = prev if (later or nxt is None) and prev is not None else nxt
            if ref is not None and ref['at'][1] == 'h' and nxt is not None and nxt['at'][1] != 'h': ref = nxt   # not in a chapter title (not marked): at the text's start
            if ref is None: print('no place for', r['src'], r['how'], [t['w'] for t in r['tb']][:8]); continue
            r['u'], r['p'] = ref['at']
            tx = X.text(*ref['at'])
            r['a'] = r['b'] = ins_pos(tx, prev if prev is not None and prev['at'] == ref['at'] else {'b': 0},
                                      nxt if nxt is not None and nxt['at'] == ref['at'] else None, later)
        out.append(r)
    out.sort(key=lambda r: (order[r['u']], r['p'], r['a'], r['b']))
    # one difference read twice (two places' stretches): once
    seen = set(); recs2 = []
    for r in out:
        k = (r['u'], r['p'], r['a'], r['b'], tuple(t['n'] for t in r['tb']))
        if k in seen: continue
        seen.add(k); recs2.append(r)
    groups = []
    for r in recs2:
        g = groups[-1] if groups else None
        if g and g[-1]['u'] == r['u'] and g[-1]['p'] == r['p']:
            tx = X.text(r['u'], r['p']); gap = tx[max(x['b'] for x in g):r['a']]
            if r['a'] <= max(x['b'] for x in g) or len(WORDB.findall(gap)) <= 2: g.append(r); continue
        groups.append([r])
    items = []
    for n, g in enumerate(groups, 1):
        u, p = g[0]['u'], g[0]['p']; tx = X.text(u, p)
        a = min(r['a'] for r in g); b = max(r['b'] for r in g)
        base = tx[a:b].strip()
        # the other print's words: for one record its words as read; for several, the text's words between them in their place
        parts = []; k = a
        for r in g:
            if r['a'] > k: parts.append(tx[k:r['a']])
            ow = r['reading'][r['tb'][0]['a']:r['tb'][-1]['b']] if r['tb'] and r['reading'] is not None else ' '.join(t['w'] for t in r['tb'])
            parts.append((' ' if r['a'] == r['b'] and parts and not parts[-1].endswith(' ') else '') + ow + (' ' if r['a'] == r['b'] and r['b'] < b else ''))
            k = max(k, r['b'])
        other = re.sub(r'\s+', ' ', ''.join(parts)).strip()
        tbs = [t for r in g for t in r['tb']]
        if len(g) > 1 and tbs and len({r['src'] for r in g}) == 1 and g[0]['reading'] is not None:   # one reading: the print's words as read
            other = re.sub(r'\s+', ' ', g[0]['reading'][min(t['a'] for t in tbs):max(t['b'] for t in tbs)]).strip()
        hasb = a < b and bool(base); haso = any(r['tb'] for r in g)
        if hasb and haso: typ = 'changed after 1588' if wit == 'a88' else 'changed in Vivès'
        elif hasb: typ = 'added after 1588' if wit == 'a88' else 'dropped in Vivès'
        else: typ = 'dropped after 1588' if wit == 'a88' else 'added in Vivès'
        if wit == 'v3' and typ == 'added in Vivès' and len(WORD.findall(other)) >= 12 and u.split('.')[0] in ADD1608: typ = 'added by Bellarmine in 1608'
        hows = sorted({r['how'] for r in g}, key=lambda h: ('both OCRs', 'Claude Sonnet', 'Claude Sonnet and Claude Opus', 'Claude Opus').index(h))
        pages = []
        for r in g:
            for x in (r['pages'] or ([page_ref(wit, r['leaf'], r.get('col', 0))] if r['leaf'] else [])):
                if x not in pages: pages.append(x)
        q = lambda s: '“%s”' % (s if len(s) <= 300 else s[:140].rsplit(' ', 1)[0] + ' … ' + s[-140:].split(' ', 1)[-1])
        yr = '1588' if wit == 'a88' else 'Vivès'
        if typ.startswith('changed'): content = '%s: %s for %s' % (yr, q(other), q(base))
        elif hasb: content = '%s has not %s' % (yr, q(base))
        else: content = '%s: %s' % (yr, q(other)) + (' (a passage Bellarmine added by hand in 1608 to his copy of Venice 1599, printed after his death; Tutino sets it in italic)' if typ.startswith('added by') else '')
        if any(wit == w and u == uu and re.sub(r'[\d.\s]', '', base or other).startswith(s0) for w, uu, s0 in EXCLUDE): continue
        content += ''.join(nt for (w, uu, s0), nt in NOTES.items() if wit == w and u == uu and (base or other).startswith(s0))
        content += ' (%s). %s.' % ('; '.join(pages) or '?', how_text(hows))
        it = {'id': '%s.%04d' % (L['idp'], len(items) + 1), 'unit': u, 'type': typ, 'content': content, 'placed': True,
              'passage': re.sub(r'\s+', ' ', g[0]['passage']).strip()}
        if hasb: it['at'] = [[p, a, b]]
        it['otherPassage'] = re.sub(r'\s+', ' ', g[0]['otherPassage'] or '').strip()
        if haso:
            pos = b if later else a
            it['otherReadings'] = [[p, pos, (' ' + other) if later else (other + ' ')]]
        lf = g[0]['leaf']
        it['otherPages'] = '%s, %s' % (L['print'] if wit == 'a88' else 'Vivès 1870, t. %s' % {'v3': 'III', 'v12': 'XII'}[wit], '; '.join(pages))
        it['otherLink'] = LINK % (ia, lf)
        items.append(it)
    return items


def retitle(data_path, ids, old, new):
    """the title of the other print's words (span d58) of the items ids: old to new"""
    D = load(data_path); n = 0
    pat = re.compile(r'<span class="d58" data-v="([^"]+)" title="%s">' % re.escape(html.escape(old, quote=True)))
    def sub(m):
        nonlocal n
        if m.group(1) in ids: n += 1; return '<span class="d58" data-v="%s" title="%s">' % (m.group(1), html.escape(new, quote=True))
        return m.group(0)
    for s in D['sections']:
        s['html'] = pat.sub(sub, s['html'])
        for nt in s['notes']: nt['html'] = pat.sub(sub, nt['html'])
    with open(data_path, 'w', encoding='utf-8') as f: json.dump(D, f, ensure_ascii=False, indent=1)
    return n


def describe(wit, items, st, agree, sample, vol):
    L = LAY[wit]; ty = collections.Counter(i['type'] for i in items)
    n_ag = sum(1 for a in agree if a[1])
    sb = sample['both']; ss = sample['same']
    sb_ok = sum(1 for k, s in sb if s); ss_miss = sum(1 for k, s in ss if s)
    op = sample.get('ocr path', []); op_n = sum(1 for k, g, o in op if g); op_ok = sum(1 for k, g, o in op if g and o == 'same')
    op_none = sum(1 for k, g, o in op if g and o == 'none')
    n2 = st.get('round 2 places', 0); n4 = st.get('round 4 places', 0)
    sc = sample['cand']; sr = sample['rest']; sc_d = sum(1 for k, s in sc if s); sr_d = sum(1 for k, s in sr if s)
    n_rest = sample.get('n same ocr unread', 0)   # the places taken for OCR errors that no reader read
    base = {'LAI20': 'Paris 1620', 'POT10': 'Rome 1610'}[vol]
    what = {'a88': 'Ingolstadt 1588 (tom. I pars altera, \u201cEditio secunda\u201d on its title page), which Bellarmine revised for Venice 1599',
            'v3': 'the Opera omnia, ed. Fèvre, t. III (Paris: Vivès, 1870), Liberty Fund\u2019s copy text, which prints the passages Bellarmine added by hand in 1608',
            'v12': 'the Opera omnia, ed. Fèvre, t. XII (Paris: Vivès, 1870), Liberty Fund\u2019s copy text'}[wit]
    d = ('The differences between %s, and this text (%s): its other words, the words it lacks and the words it has more. A script '
         'collated two OCRs of the print (archive.org\u2019s and Tesseract\u2019s) with the text (tools/transcription/bel_changes.py) '
         'and read on crops of the page images the places where the OCRs did not read as the text. In a first round Claude Sonnet '
         'read the places the OCRs did not settle, and Claude Opus read afresh every passage one print has more or less, a third of '
         'the other places and a sample of the rest. In a second round Claude Opus read the %d places where both OCRs read the same '
         'other words. In a third round Claude Opus read the %d places not read before that the script had taken for OCR errors '
         'where both OCRs read the same difference, and a sample of %d of the other places taken for OCR errors. %sWhere both '
         'models read, Claude Opus\u2019s reading is taken. Each reading is compared with the text by one rule, whatever the reader '
         'marked. ' % (what, base, n2, len([k for k, s_ in sc if '_d' in k]), len([k for k, s_ in sr if '_e' in k]),
                       ('In a fourth round Claude Opus read the %d places taken for OCR errors that no round had read. ' % n4) if n4 else ''))
    d += ('Measured: at the places Claude Opus read where both OCRs read other words (%d), the OCRs\u2019 differences were exactly '
          'Claude Opus\u2019s at %d and no difference at %d. Claude Sonnet and Claude Opus agree at %d of the %d places both read. '
          % (op_n, op_ok, op_none, n_ag, len(agree)))
    d += ('Of the places the script took for OCR errors where both OCRs read the same difference, %d of %d show a difference '
          '(now items). ' % (sc_d, len(sc)))
    if n_rest:
        d += ('Of the other places taken for OCR errors, Claude Opus read a sample of %d, and %d showed a difference (now items). '
              'Not read: %d such places. At the sample\u2019s rate about %d of them hold a difference that is not in this layer. '
              % (len(sr), sr_d, n_rest, round(n_rest * sr_d / len(sr)) if sr else 0))
    else:
        sr4 = [(k, s_) for k, s_ in sr if '_f' in k]
        d += ('The other %d places taken for OCR errors are all read, and %d showed a difference (now items); %d of the %d read '
              'in the first three rounds as a sample did. ' % (sample.get('n same ocr', 0) - len(sc), sr_d,
                                                                sr_d - sum(1 for k, s_ in sr4 if s_), len(sr) - len(sr4)))
    d += ('%d items: %s. at: the words of this text; otherReadings: the words of the print, %s. Differences no more than two words '
          'apart are one item. Not items: spelling (u and v, i and j, ae and e, doubled letters, a tilde for m or n), capitals, '
          'accents, punctuation, word division, abbreviations (a word written short and the same word in full), the form of a '
          'reference (B. and beatus, c. and capite, Cor. and Corinth.) and of a number (figures, roman numerals, words), the number '
          'or mark of a reference that one print gives and the other not, a letter or word a reader could not make out, and a '
          'misprint that makes no Latin word (one letter wrong or turned, or a syllable set twice or once for twice). The print\u2019s words are given as the readers copied them. Each item links to the page on archive.org.'
          % (len(items), ', '.join('%d %s' % (v, k) for k, v in sorted(ty.items(), key=lambda x: -x[1])),
             'after the words of this text they replace' if WIT[wit]['later'] else 'before the words of this text that replace them'))
    if wit == 'v3':
        d += (' The four passages Bellarmine added by hand in 1608 that Tutino sets in italic are items of the type \u201cadded by '
              'Bellarmine in 1608\u201d.')
    if wit == 'v12':
        d += (' Most of the words Vivès lacks are lines its compositor skipped where two lines end alike.')
    return d


def layer_mode(write=False):
    V = latin_vocabulary()
    report = {}
    for vol, wits in LAYERS.items():
        ed = ED[vol]; layers = []
        for wit in wits:
            C = collate(wit); X = C['X']
            recs, st, agree, sample = place_records(wit, C, V)
            items = items_of(wit, recs, X)
            n_ocr = sum(1 for p in C['places'] if p.get('part') != 'h' and p['kind'] == 'same' and 'ocr' in p['why'])
            sample['n same ocr'] = n_ocr
            L = LAY[wit]
            lay = {'format': 'nle-layer/1', 'edition': ed, 'layer': L['id'], 'kind': 'variants',
                   'base': {'LAI20': 'Paris: Billaine, 1620 (Disputationes, tom. II)', 'POT10': 'Rome: Zannetti, 1610'}[vol],
                   'other': {'a88': 'Ingolstadt: Sartorius, 1588, Primi tomi pars altera, coll. 628\u2013694 (archive.org ARes14206)',
                             'v3': 'Opera omnia, ed. J. F\u00e8vre, t. III (Paris: Viv\u00e8s, 1870), pp. 4\u201348 (archive.org operaomnia03bell_0)',
                             'v12': 'Opera omnia, ed. J. F\u00e8vre, t. XII (Paris: Viv\u00e8s, 1870), pp. 1\u2013114 (archive.org operaomnia12bell)'}[wit],
                   'description': describe(wit, items, st, agree, sample, vol), 'items': items}
            layers.append((wit, lay))
            report[wit] = {'items': len(items), 'same ocr places': n_ocr, 'types': dict(collections.Counter(i['type'] for i in items)), 'records': dict(st),
                           'agree': [len(agree), sum(1 for a in agree if a[1])], 'disagree': [a for a in agree if not a[1]],
                           'sample both': [len(sample['both']), sum(1 for k, s in sample['both'] if s)],
                           'sample same': [len(sample['same']), sum(1 for k, s in sample['same'] if not s)],
                           'missed': [k for k, s in sample['same'] if s], 'both wrong': [k for k, s in sample['both'] if not s],
                           'same, both OCRs': [len(sample['cand']), sum(1 for k, s in sample['cand'] if s)],
                           'same, rest sample': [len(sample['rest']), sum(1 for k, s in sample['rest'] if s)],
                           'rest missed': [k for k, s in sample['rest'] if s],
                           'ocr path': dict(collections.Counter('OCRs %s, Claude Opus %s' % ('differ' if g else 'none', o) for k, g, o in sample.get('ocr path', []))),
                           'ocr path keys': sample.get('ocr path', [])}
            print(wit, json.dumps(report[wit], ensure_ascii=False)[:1500])
        if write:
            for wit, lay in layers:
                with open(os.path.join(ROOT, 'editions', ed, 'layers', lay['layer'] + '.json'), 'w', encoding='utf-8') as f:
                    json.dump(lay, f, ensure_ascii=False, indent=1); f.write('\n')
            # the marks in data.json: all items in the manifest's order under the first layer's title, then the second layer's
            # spans retitled (a rerun first sets them back)
            import mil_collate
            E = load(os.path.join(ROOT, 'editions', ed, 'edition.json')); PB = E['viewer']['pageBreak']
            t1 = LAY[wits[0]]['title']
            for wit, lay in layers[1:]: retitle(DATA[vol], {i['id'] for i in lay['items']}, LAY[wit]['title'], t1)
            mil_collate.mark_data(DATA[vol], [{k: i[k] for k in ('id', 'unit', 'at', 'otherReadings') if k in i} for w, l in layers for i in l['items']], t1, PB)
            for wit, lay in layers[1:]: print('retitled', retitle(DATA[vol], {i['id'] for i in lay['items']}, t1, LAY[wit]['title']))
        save({wit: lay for wit, lay in layers}, path('layers_%s.json' % vol), indent=1)
    save(report, path('layer_report.json'), indent=1)


if __name__ == '__main__' and len(sys.argv) > 1:
    MODES = {'leaves': leaves_mode, 'fetch': fetch_mode, 'tess': tess_mode, 'collate': collate_mode, 'read': read_mode}
    if sys.argv[1] in MODES: MODES[sys.argv[1]](*sys.argv[2:3])
    elif sys.argv[1] == 'layer': layer_mode('--write' in sys.argv)
    elif sys.argv[1] == 'round2': round2_mode(sys.argv[2:])
    elif sys.argv[1] == 'round3': round3_mode(sys.argv[2:])
    elif sys.argv[1] == 'round4': round4_mode(sys.argv[2:])
