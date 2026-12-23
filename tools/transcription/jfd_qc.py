# jfd_qc.py: check Dorrington's English as Liberty Fund's XML gives it (work/jus_feciale_en/english.json, jfd_english.py) against
# the 1703 print: two Tesseract readings of the ECCO film on archive.org (work/jus_feciale_en/ia/ocr/ and flat/, jfd_ocr.py).
# No keyed text of Dorrington exists (ECCO-TCP has none), so the film is the only witness: a difference is a slip of the XML, a
# silent change of Liberty Fund's, or an OCR error. The places listed were read on the page images (work/jus_feciale_en/ia/img/).
# Usage: python3 -I tools/transcription/jfd_qc.py
# Writes:
#  - work/jus_feciale_en/qc/leaves.tsv: each film leaf, the 1703 page it holds, the page number Tesseract reads in its head band
#    ("dup": a frame the film repeats), the reading used and the line that placed the page break, the share of its words matched,
#    the place in the XML where the page begins.
#  - work/jus_feciale_en/qc/cands.tsv: the places where an OCR reading has other words than the XML (one to three words on a
#    side, with three matched words on each side), the OCR words being words the text uses elsewhere. "both": the two readings
#    agree against the XML.
#  - work/jus_feciale_en/pages1703.json: the 1703 page breaks by unit ({start: {unit: page}, breaks: {unit: [[offset, page]]}},
#    misprints: {page: printed number}), read by jfd_english.py. Each break is placed from the first lines of the page in the
#    reading of the top of the page (top/), matched with the XML between the end of the leaf before and the start of this one.
#    82 breaks were checked on the images: 76 exact, 6 one word off (a word divided across the pages, a speck before the first
#    word).
# Matching: lower case, long s and f as one letter (Tesseract reads the long s as f), u and v, i and j as one; apostrophes out;
# hyphens at line ends joined. A leaf is placed by its 4-word shingles; its words are then matched with the XML in that place.
# Pages: the print numbers its text pages 1-365; the film shows p. 1 on leaf 18 and p. 365 on leaf 384, and repeats two frames
# of the Epitomy (leaves 13-14) and two of the text (171-172, pp. 152-153). A leaf whose text starts where an earlier leaf's starts
# is a repeat. The pages follow the leaves. Tesseract's head numbers are poor; the head bands of all 365 pages were looked at
# instead (MISPRINTS below).
import collections, difflib, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
D = os.path.join(WORK, 'jus_feciale_en')
E = json.load(open(os.path.join(D, 'english.json')))
OUT = os.path.join(D, 'qc'); os.makedirs(OUT, exist_ok=True)
UNITS = {u['id']: u for u in E['units']}

def fold(w):
    w = w.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe')
    return w.replace('f', 's').replace('v', 'u').replace('j', 'i')
WRX = re.compile(r"[A-Za-zÆæŒœſ0-9]+(?:['’][A-Za-z]+)*")
def toks(t):
    """[(start, end, folded word)]; an apostrophe inside a word is dropped ("embrac’d" -> "embracd")"""
    return [(m.start(), m.end(), fold(re.sub(r"['’]", '', m.group()))) for m in WRX.finditer(t)]

# ---- the XML stream: main text of every unit, in the order of the print (Epitomy first)
XW = []   # (unit, start, end, folded)
for u in E['units']:
    for a, b, w in toks(u['text']): XW.append((u['id'], a, b, w))
XF = [x[3] for x in XW]
VOCAB = collections.Counter(XF)
MARG = {u['id']: {w for _, _, w in toks(' '.join(m for _, m in u['margins']))} for u in E['units']}
K = 4
SH = collections.defaultdict(list)
for i in range(len(XF) - K + 1): SH[tuple(XF[i:i + K])].append(i)

def leaf_words(t):
    t = re.sub(r'(\w)[-—=~¬]\s*\n\s*(\w)', r'\1\2', t)      # line-end hyphens (Tesseract also reads them as = or ~)
    return [x[2] for x in toks(t)]

def place(words):
    """the XML window of a leaf and its match, or None"""
    votes = collections.Counter()
    for j in range(len(words) - K + 1):
        hits = SH.get(tuple(words[j:j + K]), [])
        if 0 < len(hits) <= 3:
            for i in hits: votes[(i - j) // 20] += 1
    if not votes or votes.most_common(1)[0][1] < 3: return None
    off = votes.most_common(1)[0][0] * 20
    a = max(0, off - 60); b = min(len(XF), off + len(words) + 60)
    sm = difflib.SequenceMatcher(None, XF[a:b], words, autojunk=False)
    blocks = [m for m in sm.get_matching_blocks() if m.size >= 3]
    if not blocks: return None
    return {'a': a, 'sm': sm, 'blocks': blocks, 'matched': sum(m.size for m in blocks), 'first_x': a + blocks[0].a,
            'first_w': blocks[0].b, 'last_x': a + blocks[-1].a + blocks[-1].size}

LEAVES = []
for f in sorted(glob.glob(os.path.join(D, 'ia', 'ocr', 'n*.txt'))):
    name = os.path.basename(f); n = int(name[1:4])
    best = None
    for kind in ('ocr', 'flat'):
        p = os.path.join(D, 'ia', kind, name)
        if not os.path.exists(p): continue
        raw = open(p, encoding='utf-8').read(); w = leaf_words(raw); pl = place(w)
        if pl and (best is None or pl['matched'] > best.get('matched', -1)): best = dict(pl, kind=kind, raw=raw, words=w)
        if best is None: best = {'kind': kind, 'raw': raw, 'words': w}
    hp = os.path.join(D, 'ia', 'head', name)
    best['head'] = open(hp, encoding='utf-8').read() if os.path.exists(hp) else ''
    best['leaf'] = n; LEAVES.append(best)

# ---- repeats, the text leaves and their pages
seen = []
for L in LEAVES:
    L['dup'] = bool('first_x' in L and any(abs(L['first_x'] - s) < 60 for s in seen))
    if 'first_x' in L and not L['dup']: seen.append(L['first_x'])
FIRST = next(L['leaf'] for L in LEAVES if 'first_x' in L and XW[L['first_x']][0] == 'S.1')
LAST = max(L['leaf'] for L in LEAVES if 'last_x' in L and L['last_x'] >= len(XF) - 30)   # the leaf with the end of § 94
# a leaf placed before the leaf before it (a frame the OCR could not read, matched by chance) counts as not placed
prev = -1
for L in LEAVES:
    if not (FIRST <= L['leaf'] <= LAST) or L['dup'] or 'first_x' not in L: continue
    if L['first_x'] <= prev:
        for k in ('first_x', 'blocks', 'sm', 'a', 'matched', 'last_x', 'first_w'): L.pop(k, None)
        continue
    prev = L['first_x']
page = 0
for L in LEAVES:
    if FIRST <= L['leaf'] <= LAST and not L['dup']: page += 1; L['page'] = page
def head_number(t):
    for ln in [l for l in t.split('\n') if l.strip()][:3]:
        if re.search(r'Unit|Prot|Eff|Ess|towa', ln):
            m = re.findall(r'(?<![\w])(\d{1,3})(?![\w])', ln)
            if m: return int(m[-1] if re.search(r'Unit|Prot', ln) else m[0])
    return None
for L in LEAVES: L['hn'] = head_number(L['head'])

# ---- page breaks: the XML word where each text page begins. Between the last matched words of a leaf and the first matched words
# of the next (blocks of three or more) lies a gap of XML words that the OCR read badly; the break is in it. The leaf before gives
# an estimate (its last matched word plus the body words its OCR has after it, without the catchword line), the leaf itself
# another (its first matched word less the body words before it, without the running head line); the break is their mean, kept
# inside the gap. A word split over two pages counts for the page where it begins. A leaf the OCR could not place takes the middle
# (in characters) between the breaks before and after it.
HEADRX = re.compile(r'Unit|Prot|Eff|Ess|towa|Feudal|REPRES', re.I)
HEAD = {'an', 'essay', 'towards', 'the', 'uniting', 'of', 'protestants'}
def body_lines(raw):
    out = []
    for ln in raw.split('\n'):
        w = re.findall(r'[A-Za-zſ]{2,}', ln)
        if len(w) >= 3 and not HEADRX.search(ln): out.append(leaf_words(ln))
    return out
def words_before(L):
    """body words before the leaf's first matched block"""
    target = L['blocks'][0].b; n = 0; seen = 0
    for ln in L['raw'].split('\n'):
        w = leaf_words(ln)
        if seen + len(w) > target:
            if not HEADRX.search(ln) and len(re.findall(r'[A-Za-zſ]{2,}', ln)) >= 3: n += target - seen
            break
        if not HEADRX.search(ln) and len(re.findall(r'[A-Za-zſ]{2,}', ln)) >= 3: n += len(w)
        seen += len(w)
    return n
def words_after(L):
    """body words after the leaf's last matched block, the catchword line left out"""
    bl = L['blocks'][-1]; target = bl.b + bl.size; seen = 0; n = 0
    lines = [ln for ln in L['raw'].split('\n') if ln.strip()]
    if lines and len(re.findall(r'[A-Za-zſ]{2,}', lines[-1])) <= 2: lines = lines[:-1]
    for ln in lines:
        w = leaf_words(ln)
        if seen >= target and len(re.findall(r'[A-Za-zſ]{2,}', ln)) >= 3: n += len(w)
        elif seen < target < seen + len(w): n += seen + len(w) - target
        seen += len(w)
    return n
text_leaves = [L for L in LEAVES if 'page' in L]
for k, L in enumerate(text_leaves):
    if 'first_x' not in L: continue
    if L['page'] == 1: L['x'] = next(i for i, x in enumerate(XW) if x[0] == 'S.1'); continue
    P = text_leaves[k - 1]
    hi = L['first_x']
    est = [hi - words_before(L)]
    lo = P['last_x'] if 'last_x' in P else None
    if lo is not None:
        est.append(lo + words_after(P))
        if hi - lo <= 0: L['x'] = hi; L['gap'] = hi - lo; continue
    x = round(sum(est) / len(est))
    if lo is not None: x = min(max(x, lo), hi)
    L['x'] = max(0, x); L['gap'] = hi - lo if lo is not None else None
    while XW[L['x']][0] != XW[hi][0] and XW[L['x']][1] != 0 and L['x'] < hi: L['x'] += 1   # a break in a unit's last words: not across the boundary
# then the leaf's first body lines are matched, letter by letter, with the XML words from 30 words before the gap to 30 after, in
# the reading of the top of the page (top/), else of the head band (head/), else of the whole page: the first line after the
# running head that matches well (ratio 0.7 or more) gives the place of its first word; the lines above it are then matched
# backwards, each ending where the line below it begins, while they are text (half their letters or more found in the XML);
# a line that is not text (the running head misread, show-through, specks) ends the walk.
# a § heading ("§. LXXXIII."), also after a side note's first words: the § sign or a numeral in capitals, a point, a capital
SECRX = re.compile(r'(?:[§$]\s*[.,:]?\s*[IVXLCHTWl13]{1,9}\s*[.,:]*|\b[IVXLCHTW3l1]{2,9}\s*[.,:]+)\s*(?=[A-Z])')
SHORT = {'a', 'i', 'o', 'an', 'as', 'at', 'be', 'by', 'do', 'he', 'if', 'in', 'is', 'it', 'me', 'my', 'no', 'os', 'on', 'or', 'so', 'to',
         'up', 'us', 'we'}
HEADLN = re.compile(r'Uniti|Prote[fſs]|E[fſsl]{1,2}a[yv]\b|\btowa|Feudal|REPRES', re.I)    # the running head, not "Effects"
def first_lines(raw):
    """the lines after the running head, as (words, opens a §, the speck dropped last); leading specks (one or two letters
    that are not a word, digits in a line of words) are dropped"""
    lines = [ln for ln in raw.split('\n') if ln.strip()]
    for i, ln in enumerate(lines[:3]):
        if HEADLN.search(ln): lines = lines[i + 1:]; break
    out = []
    for ln in lines[:4]:
        m = SECRX.search(ln[:40])
        w = leaf_words(ln[m.end():] if m else ln); frag = None
        digits = sum(x.isdigit() for x in w) > len(w) / 2
        while w and len(w[0]) <= 2 and w[0] not in SHORT and not (digits and w[0].isdigit()): frag = w[0]; w = w[1:]
        out.append((w, bool(m), frag))
    return out
def fragment(x, frag):
    """a page that opens with the end of a divided word ("ed some Degrees", the speck test having dropped "ed"): the break goes
    before the word"""
    if frag and x > 0 and frag.isalpha() and XF[x - 1].endswith(frag) and len(XF[x - 1]) > len(frag) + 1: return x - 1
    return x
def refine(i, lw):
    """the word where the line begins: the first run of four letters or more that the line and the XML words around i share
    ties a line word to an XML word; the line words before it go back word by word while they resemble the XML words (a ratio
    of 0.5, of 0.67 for words of three letters or fewer, which are often specks)"""
    i0 = max(0, i - 3); ws = XF[i0:i + len(lw) + 3]; xs = ''.join(ws); s0 = ''.join(lw)
    xst = []; c = 0
    for w in ws: xst.append(c); c += len(w)
    lst = []; c = 0
    for w in lw: lst.append(c); c += len(w)
    for m in difflib.SequenceMatcher(None, xs, s0, autojunk=False).get_matching_blocks():
        if m.size >= 4:
            a_, b_ = m.a, m.b; j = max(t for t in range(len(lst)) if lst[t] <= b_)
            if b_ > lst[j] and j + 1 < len(lst) and lst[j + 1] - b_ < m.size:    # the run starts inside a line word: go to the next
                a_ += lst[j + 1] - b_; b_ = lst[j + 1]; j += 1
            k = i0 + max(t for t in range(len(xst)) if xst[t] <= a_)
            while j > 0 and k > 0 and (difflib.SequenceMatcher(None, XF[k - 1], lw[j - 1], autojunk=False).ratio()
                                       >= (0.67 if len(lw[j - 1]) <= 3 else 0.5)): j -= 1; k -= 1
            return k
    return i
def back(x, lw):
    """the start of a line that ends just before XML word x: the start that keeps most letters matched and fewest unmatched"""
    s0 = ''.join(lw); best = (0, None, 0)
    if not s0: return None
    for i in range(max(0, x - len(lw) - 6), x):
        xs = ''.join(XF[i:x]); m = sum(b.size for b in difflib.SequenceMatcher(None, xs, s0, autojunk=False).get_matching_blocks())
        if 2 * m - len(xs) > best[0]: best = (2 * m - len(xs), i, m)
    return best[1] if best[1] is not None and best[2] >= 0.45 * len(s0) else None
for k, L in enumerate(text_leaves):
    if 'first_x' not in L or L['page'] == 1: continue
    P = text_leaves[k - 1]; hi = L['first_x']
    lo = P['last_x'] if 'last_x' in P else hi - 150
    name = 'n%03d.txt' % L['leaf']; found = None
    for kind in ('top', 'head', L['kind']):
        p = os.path.join(D, 'ia', kind, name)
        if not os.path.exists(p): continue
        lines = first_lines(open(p, encoding='utf-8').read()); scores = []
        for r, (lw, sec, frag) in enumerate(lines):
            s0 = ''.join(lw); best = (0, None)
            if len(s0) >= 12:
                for i in range(max(0, min(lo, hi) - 30), min(len(XF), max(lo, hi) + 30)):
                    sc = difflib.SequenceMatcher(None, ''.join(XF[i:i + len(lw)]), s0, autojunk=False).ratio()
                    if sc > best[0]: best = (sc, i)
            scores.append(best)
            if best[0] >= 0.7: break
        # the first line that matches at 0.7; if none does (lines of Bible references, read badly), the first line at 0.6
        r = next((r for r, b in enumerate(scores) if b[0] >= 0.7), None)
        if r is None: r = next((r for r, b in enumerate(scores) if b[0] >= 0.6), None)
        if r is None: continue
        lw, sec = lines[r][0], lines[r][1]
        x = refine(scores[r][1], lw)
        if sec and r == 0:      # the page opens with a § heading: the break is at the start of the unit
            j = x
            while j > 0 and XW[j - 1][0] == XW[x][0] and x - j < 4: j -= 1
            if XW[j][1] == 0: x = j
        top = r
        for l in range(r - 1, -1, -1):
            nx = back(x, lines[l][0])
            if nx is None: break
            x = nx; top = l
        if not lines[top][1]: x = fragment(x, lines[top][2])
        found = (max(0, x), kind, r, round(scores[r][0], 2)); break
    if found: L['x'] = found[0]; L['line'] = found[1:]
# a unit that begins near a page break begins the page: a break within the first 12 words of a unit goes to its start
for L in text_leaves:
    if 'x' not in L: continue
    uid, a = XW[L['x']][0], XW[L['x']][1]
    k = L['x']
    while k > 0 and XW[k - 1][0] == uid and L['x'] - k < 12: k -= 1
    if XW[k][1] == 0 and L['x'] - k < 4: L['x'] = k
cum = {}; tot = 0
for u in E['units']: cum[u['id']] = tot; tot += len(u['text']) + 1
def gpos(x): return cum[XW[x][0]] + XW[x][1]
for k, L in enumerate(text_leaves):
    if 'x' in L: continue
    prev = next(M for M in reversed(text_leaves[:k]) if 'x' in M); nxt = next(M for M in text_leaves[k + 1:] if 'x' in M)
    gap = [M for M in text_leaves if prev['leaf'] < M['leaf'] < nxt['leaf']]
    g = gpos(prev['x']) + (gpos(nxt['x']) - gpos(prev['x'])) * (gap.index(L) + 1) / (len(gap) + 1)
    L['x'] = min(range(prev['x'], nxt['x'] + 1), key=lambda i: abs(gpos(i) - g)); L['approx'] = True
start = {}; breaks = collections.defaultdict(list)
for L in text_leaves:
    uid, a = XW[L['x']][0], XW[L['x']][1]
    while a > 0 and UNITS[uid]['text'][a - 1] in '([“‘': a -= 1          # an opening bracket or quote goes with its word
    L['xa'] = a
    if a == 0: start[uid] = L['page']
    else: breaks[uid].append([a, str(L['page'])])
cur = None; brk_at = collections.defaultdict(list)
for L in text_leaves: brk_at[XW[L['x']][0]].append((L['xa'], L['page']))
for u in E['units']:
    uid = u['id']
    if uid == 'Epit': continue
    if uid in start: cur = start[uid]
    elif cur is not None: start[uid] = cur
    for a, p in sorted(brk_at.get(uid, [])): cur = p
# The pages are counted in the order of the leaves. The printed numbers agree with that count except at these pages (checked on the
# head bands of all 365 pages): page -> the number printed. The inner forme of the sheet pp. 337-352 is numbered one too low.
MISPRINTS = {'255': '245', '308': '208', '338': '337', '339': '338', '342': '341', '343': '342', '346': '345', '347': '346',
             '350': '349', '351': '350'}
json.dump({'note': 'jfd_qc.py: the 1703 page breaks, placed from Tesseract readings of the ECCO film (archive.org '
                   'bim_eighteenth-century_the-divine-feudal-law-o_pufendorf-samuel-freih_1703). A break stands before the first '
                   'word of the page; a word divided across two pages stands after the break. Pages are counted in the order of '
                   'the leaves (leaves 171-172 repeat 169-170); misprints gives the numbers the print shows where they differ.',
           'approx': [L['page'] for L in text_leaves if L.get('approx')], 'misprints': MISPRINTS, 'start': start, 'breaks': breaks},
          open(os.path.join(D, 'pages1703.json'), 'w'), indent=1)

rows = []
for L in LEAVES:
    x = XW[L['x']] if 'x' in L else (XW[L['first_x']] if 'first_x' in L else None)
    rows.append([L['leaf'], L.get('page', ''), 'dup' if L['dup'] else ('approx' if L.get('approx') else ''), L.get('hn') or '',
                 L['kind'] + ('' if 'line' not in L else ' / first line in %s, line %d, %.2f' % L['line']),
                 '%.2f' % (L.get('matched', 0) / max(1, len(L['words']))), x[0] if x else '', x[1] if x else '', ' '.join(L['words'][:8])])
open(os.path.join(OUT, 'leaves.tsv'), 'w').write('leaf\tpage\tnote\thead number\treading\tshare\tunit\toffset\tfirst OCR words\n' +
                                                 '\n'.join('\t'.join(map(str, r)) for r in rows) + '\n')
hn = [(L['leaf'], L['page'], L['hn']) for L in text_leaves if L.get('hn')]
print('leaves', len(LEAVES), 'text leaves', FIRST, '-', LAST, 'pages', len(text_leaves), 'repeats', [L['leaf'] for L in LEAVES if L['dup']],
      'placed by interpolation', [(L['leaf'], L['page']) for L in text_leaves if L.get('approx')])
print('head numbers read', len(hn), 'agree', sum(1 for a, b, c in hn if b == c), 'differ', [(a, b, c) for a, b, c in hn if b != c])
print('page breaks', sum(len(v) for v in breaks.values()), 'units starting a page', len([L for L in text_leaves if XW[L['x']][1] == 0]),
      'placed by a first line', collections.Counter(L['line'][0] for L in text_leaves if 'line' in L),
      'by the gap only', [L['leaf'] for L in text_leaves if 'line' not in L and not L.get('approx') and L['page'] > 1])

# ---- candidates, from both readings
def cands_of(L, kind, raw):
    words = leaf_words(raw); pl = place(words)
    if not pl: return []
    a, sm = pl['a'], pl['sm']; ops = sm.get_opcodes(); out = []
    for k, (tag, i1, i2, j1, j2) in enumerate(ops):
        if tag == 'equal' or max(i2 - i1, j2 - j1) > 3: continue
        bef = ops[k - 1] if k else None; aft = ops[k + 1] if k + 1 < len(ops) else None
        if not (bef and bef[0] == 'equal' and bef[2] - bef[1] >= 3 and aft and aft[0] == 'equal' and aft[2] - aft[1] >= 3): continue
        xw = XF[a + i1:a + i2]; ow = words[j1:j2]
        x0 = a + i1 if i2 > i1 else a + i1 - 1
        uid = XW[x0][0]
        if ow and not all(VOCAB[w] for w in ow): continue                   # an OCR word the text never uses: an OCR error
        if tag == 'insert' and set(ow) <= MARG.get(uid, set()) | HEAD: continue   # side-note or running-head words read into the line
        pos = XW[a + i1][1] if i2 > i1 else XW[a + i1 - 1][2]
        out.append((uid, pos, ' '.join(xw), ' '.join(ow), tag))
    return out
C = collections.OrderedDict()
for L in LEAVES:
    if L['dup'] or 'first_x' not in L: continue
    name = 'n%03d.txt' % L['leaf']; got = {}
    for kind in ('ocr', 'flat'):
        p = os.path.join(D, 'ia', kind, name)
        if os.path.exists(p):
            for c in cands_of(L, kind, open(p, encoding='utf-8').read()): got.setdefault(c, []).append(kind)
    for c, kinds in got.items():
        uid, pos = c[0], c[1]; t = UNITS[uid]['text']
        ctx = t[max(0, pos - 40):pos + 50].replace('\n', ' ')
        C[(uid, pos, c[2], c[3])] = [L['leaf'], L.get('page', ''), uid, pos, c[4], 'both' if len(kinds) == 2 else kinds[0], c[2], c[3], ctx]
rows = list(C.values())
open(os.path.join(OUT, 'cands.tsv'), 'w').write('leaf\tpage\tunit\toffset\top\treadings\tXML\tOCR\tcontext\n' + '\n'.join('\t'.join(map(str, r)) for r in rows) + '\n')
print('candidates', len(rows), collections.Counter((r[4], r[5]) for r in rows))
