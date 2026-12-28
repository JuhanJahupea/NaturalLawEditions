# Helpers for collating the two Millar editions with the OCR of other printings (tools/transcription/mro_r79.py,
# mro_marks.py, mhv_early.py, mhv_pages.py). Not a script.
# - fold(): the form in which words are compared: accents dropped, lower case, long s as s, then s and f as one letter (the OCR of
#   these prints reads long s as f), ae and oe for the ligatures.
# - Witness: the djvu OCR of a scan (archive.org *_djvu.xml): per leaf its lines and words with their boxes; a token stream of the
#   body (the running head, the first line, and a catchword or signature, the last line, left out; a word divided at a line end
#   joined where the joined form is a known word).
# - align(): the place of a list of tokens in a witness stream, and the differences (difflib opcodes, witness indices absolute).
# - crop(): the lines of a leaf image that hold given stream tokens, from the page image on archive.org (downloaded once).
import collections, difflib, glob, html, json, os, re, subprocess, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORDRE = re.compile(r"[^\W\d_]+")


def fold(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return s.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('s', 'f')


def tokens(text):
    """[(folded token, start, end)] of a reading text."""
    return [(fold(m.group()), m.start(), m.end()) for m in WORDRE.finditer(text)]


def vocabulary(skip=()):
    """Folded words of every edition's text.json (text and notes), with their counts."""
    V = collections.Counter()
    for f in sorted(glob.glob(os.path.join(ROOT, 'editions', '*', 'text.json'))):
        if os.path.basename(os.path.dirname(f)) in skip: continue
        for u in json.load(open(f, encoding='utf-8'))['units']:
            for t in [u.get('text', '')] + [n.get('text', '') for n in u.get('notes', [])]:
                V.update(fold(m.group()) for m in WORDRE.finditer(t))
    return V


def _digits(s): return any(c.isdigit() for c in s)


class Witness:
    def __init__(self, path, item, imgdir, prefix, vocab=None, head=True, notes=True):
        """notes: the djvu OCR of archive.org marks many lines of the notes (and some others) <LINE x-struct="caption">; they are
        read with the rest. notes=False leaves them out, as the first readings of 2026-12-24 did (kept only to map those readings
        to the places of the corrected collation)."""
        x = open(path, encoding='utf-8', errors='replace').read()
        LRE = r'<LINE[^>]*>(.*?)</LINE>' if notes else r'<LINE>(.*?)</LINE>'
        self.item, self.imgdir, self.prefix = item, imgdir, prefix
        self.leaves = []   # per leaf: (width, height, [[(word, (x0, y0, x1, y1))]])
        for obj in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
            wd = int(re.search(r'width="(\d+)"', obj).group(1)); ht = int(re.search(r'height="(\d+)"', obj).group(1))
            lines = []
            for l in re.findall(LRE, obj, re.S):
                ws = []
                for c, t in re.findall(r'<WORD coords="([^"]*)"[^>]*>([^<]*)</WORD>', l):
                    a = list(map(int, c.split(',')[:4]))
                    ws.append((html.unescape(t), (a[0], min(a[1], a[3]), a[2], max(a[1], a[3]))))
                if ws: lines.append(ws)
            self.leaves.append((wd, ht, lines))
        self.head = {}; self.body = {}
        for lf, (wd, ht, lines) in enumerate(self.leaves):
            b = list(range(len(lines)))
            if head and b:
                t = ' '.join(w for w, _ in lines[0]); letters = [c for c in t if c.isalpha()]
                up = sum(c.isupper() for c in letters) / max(1, len(letters))
                if len(lines[0]) <= 12 and (_digits(t) or up > 0.6): self.head[lf] = t; b = b[1:]
            self.body[lf] = b
        # catchwords and signatures: the last line of a page, of one or two words, that is the first word of the next page or a signature
        for lf in range(len(self.leaves)):
            b = self.body[lf]
            if not b: continue
            last = self.leaves[lf][2][b[-1]]
            if len(last) > 3: continue
            t = ' '.join(w for w, _ in last)
            al = [fold(m.group()) for m in WORDRE.finditer(t)]
            nxt = next((self.body[k] for k in range(lf + 1, min(lf + 3, len(self.leaves))) if self.body[k]), None)
            first = []
            if nxt:
                k = next(k for k in range(lf + 1, len(self.leaves)) if self.body[k] is nxt)
                first = [fold(m.group()) for m in WORDRE.finditer(' '.join(w for w, _ in self.leaves[k][2][nxt[0]]))]
            sig = re.fullmatch(r'[\W_]*(?:vol\.?\s*[ivx]+\.?\s*)?[A-Z]{1,3}\s*\d?[\W_]*', t.strip(), re.I) and len(re.sub(r'\W', '', t)) <= 8
            catch = al and first and (first[0].startswith(al[0]) or al[0].startswith(first[0])) and len(al) <= 2
            if sig or catch or not al: self.body[lf] = b[:-1]
        # the stream
        self.toks = []   # (folded token, leaf, line, word)
        for lf in range(len(self.leaves)):
            for li in self.body[lf]:
                for wi, (w, _) in enumerate(self.leaves[lf][2][li]):
                    for m in WORDRE.finditer(w): self.toks.append((fold(m.group()), lf, li, wi))
        # words divided at a line end: joined where the joined form is a known word
        if vocab is not None:
            out = []; i = 0; T = self.toks
            while i < len(T):
                t = T[i]
                w = self.leaves[t[1]][2][t[2]][t[3]][0]
                line = self.leaves[t[1]][2][t[2]]
                endw = all(not re.search(r'[^\W\d_]', x) for x, _ in line[t[3] + 1:])
                if i + 1 < len(T) and endw and re.search(r'[-¬]\W*$', w) and WORDRE.findall(w) and fold(WORDRE.findall(w)[-1]) == t[0] \
                        and (T[i + 1][1], T[i + 1][2]) != (t[1], t[2]) and vocab.get(t[0] + T[i + 1][0], 0) > 0:
                    out.append((t[0] + T[i + 1][0], t[1], t[2], t[3], T[i + 1][1], T[i + 1][2], T[i + 1][3])); i += 2; continue
                out.append(t); i += 1
            self.toks = out
        self.words = [t[0] for t in self.toks]
        self.ix = collections.defaultdict(list)
        for i in range(len(self.words) - 4): self.ix[tuple(self.words[i:i + 5])].append(i)

    def place(self, i):
        """(leaf, line) pairs of stream token i."""
        t = self.toks[i]
        return [(t[1], t[2])] + ([(t[4], t[5])] if len(t) > 4 else [])

    def original(self, j1, j2):
        """The OCR words of stream tokens j1..j2."""
        out = []; seen = set()
        for t in self.toks[j1:j2]:
            for k in ((t[1], t[2], t[3]),) + (((t[4], t[5], t[6]),) if len(t) > 4 else ()):
                if k not in seen: seen.add(k); out.append(self.leaves[k[0]][2][k[1]][k[2]][0])
        return ' '.join(out)

    def image(self, lf):
        os.makedirs(self.imgdir, exist_ok=True)
        fn = os.path.join(self.imgdir, '%s_n%d.jpg' % (self.prefix, lf))
        if not os.path.exists(fn) or os.path.getsize(fn) < 1000:
            url = 'https://archive.org/download/%s/page/n%d_w2000.jpg' % (self.item, lf)
            subprocess.run(['curl', '-sfL', '--retry', '3', '-o', fn, url], check=True)
        return fn

    def lines_of(self, idx, pad_lines=0, below=0):
        """The lines of the stream tokens idx, per leaf: [(leaf, first line, last line)]."""
        byleaf = collections.defaultdict(set)
        for i in idx:
            for lf, li in self.place(i): byleaf[lf].add(li)
        out = []
        for lf in sorted(byleaf):
            lis = sorted(byleaf[lf])
            out.append((lf, max(0, lis[0] - pad_lines), min(len(self.leaves[lf][2]) - 1, lis[-1] + pad_lines + below)))
        return out

    def crop(self, idx, pad_lines=0, maxw=1500, below=0, spans=None):
        """A crop of the full lines that hold the stream tokens idx (and pad_lines lines above and below, below more lines below),
        or of the given spans [(leaf, first line, last line)], per leaf: [(leaf, PIL image)]."""
        from PIL import Image
        out = []
        for lf, lo, hi in (spans if spans is not None else self.lines_of(idx, pad_lines, below)):
            wd, ht, lines = self.leaves[lf]
            boxes = [b for li in range(lo, hi + 1) for _, b in lines[li]]
            x0 = min(b[0] for b in boxes); x1 = max(b[2] for b in boxes); y0 = min(b[1] for b in boxes); y1 = max(b[3] for b in boxes)
            lh = (y1 - y0) / max(1, hi - lo + 1)
            im = Image.open(self.image(lf)); f = im.width / wd
            box = (max(0, int((x0 - 0.6 * lh) * f)), max(0, int((y0 - 0.45 * lh) * f)), min(im.width, int((x1 + 0.6 * lh) * f)), min(im.height, int((y1 + 0.35 * lh) * f)))
            c = im.crop(box).convert('L')
            if c.width > maxw: c = c.resize((maxw, int(c.height * maxw / c.width)))
            out.append((lf, c))
        return out

    def page(self, lf, width=1500):
        """The whole page image of a leaf, as a PIL image no wider than width."""
        from PIL import Image
        im = Image.open(self.image(lf)).convert('L')
        if im.width > width: im = im.resize((width, int(im.height * width / im.width)))
        return im

    def line_text(self, lf, li): return fold(' '.join(w for w, _ in self.leaves[lf][2][li]))

    def page_numbers(self):
        """leaf -> printed page (arabic), from the figures of the running heads, filled where the offset leaf - page holds."""
        got = {}
        for lf, t in self.head.items():
            ns = [int(n) for n in re.findall(r'\b(\d{1,3})\b', t)]
            if len(ns) == 1: got[lf] = ns[0]
        off = collections.Counter(lf - n for lf, n in got.items())
        out = {}
        for lf in range(len(self.leaves)):
            near = [(abs(k - lf), k - got[k]) for k in got if abs(k - lf) <= 6]
            if not near: continue
            cn = collections.Counter(o for _, o in near)
            c = max(cn, key=lambda o: (cn[o], off[o]))   # a tie goes to the offset most heads give (a misread figure, 258 for 358, is rare)
            out[lf] = lf - c
        return out


def leaf_offset(Wa, Wb):
    """The usual difference leaf of Wb - leaf of Wa for the same printed page (0 if the heads give none)."""
    pa, pb = Wa.page_numbers(), Wb.page_numbers()
    ib = collections.defaultdict(list)
    for lf, n in pb.items(): ib[n].append(lf)
    c = collections.Counter(lb - la for la, n in pa.items() for lb in ib.get(n, []))
    return c.most_common(1)[0][0] if c else 0


def match_lines(Wa, spans, Wb, off=0, window=3):
    """The lines of Wb that best match the lines spans [(leaf, first, last)] of Wa (two copies of one setting): the same kind of
    spans for Wb, or [] where no line matches well."""
    got = collections.defaultdict(list)
    for lf, lo, hi in spans:
        for li in range(lo, hi + 1):
            t = Wa.line_text(lf, li)
            if len(t) < 8: continue
            best = (0, None)
            for lb in range(max(0, lf + off - window), min(len(Wb.leaves), lf + off + window + 1)):
                for k in range(len(Wb.leaves[lb][2])):
                    sm = difflib.SequenceMatcher(None, t, Wb.line_text(lb, k), autojunk=False)
                    if sm.real_quick_ratio() > best[0] and sm.quick_ratio() > best[0]:
                        r = sm.ratio()
                        if r > best[0]: best = (r, (lb, k))
            if best[0] > 0.6: got[best[1][0]].append(best[1][1])
    return [(lb, min(v), max(v)) for lb, v in sorted(got.items())]


def locate(T, W):
    """The window of the stream of W where the tokens T stand: (start, end) or None."""
    hits = collections.Counter()
    for i in range(len(T) - 4):
        js = W.ix.get(tuple(T[i:i + 5]), [])
        if len(js) <= 3:
            for j in js: hits[(j - i) // 200] += 1
    if not hits: return None
    best = None
    for c, _ in hits.most_common(3):
        start = max(0, c * 200 - 300)
        win = W.words[start:start + len(T) * 3 + 800]
        sm = difflib.SequenceMatcher(None, T, win, autojunk=False)
        bl = [b for b in sm.get_matching_blocks() if b.size >= 3]
        got = sum(b.size for b in bl)
        if bl and (best is None or got > best[0]): best = (got, start, bl)
    if best is None: return None
    got, start, bl = best
    a0 = start + bl[0].b - bl[0].a; a1 = start + bl[-1].b + bl[-1].size + (len(T) - bl[-1].a - bl[-1].size)
    return max(0, a0 - 3), min(len(W.words), a1 + 3), got / max(1, len(T))


def align(T, W):
    """(share of T matched, opcodes [(tag, i1, i2, j1, j2)] with j absolute, set of i matched, {i: j} matched) or None."""
    r = locate(T, W)
    if not r or r[2] < 0.4: return None
    a0, a1, _ = r
    win = W.words[a0:a1]
    sm = difflib.SequenceMatcher(None, T, win, autojunk=False)
    ops = []; eq = set(); m = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            eq.update(range(i1, i2)); m.update({i: a0 + j1 + (i - i1) for i in range(i1, i2)}); continue
        # at either end the window runs on into the text around: the witness side keeps as many words as the text side
        if i1 == 0 and tag == 'insert': continue
        if i2 == len(T) and tag == 'insert': continue
        if i1 == 0 and j2 - j1 > i2 - i1: j1 = j2 - (i2 - i1)
        if i2 == len(T) and j2 - j1 > i2 - i1: j2 = j1 + (i2 - i1)
        ops.append(('delete' if j1 == j2 else tag, i1, i2, a0 + j1, a0 + j2))
    return len(eq) / max(1, len(T)), ops, eq, m


def near(al, i1, i2, span=6):
    """Stream indices (j1, j2) around text tokens i1..i2 from the nearest matched words."""
    if al is None: return None
    js = [j for i, j in al[3].items() if i1 - span <= i < i2 + span]
    return (min(js), max(js) + 1) if js else None


def reading(al, i1, i2):
    """What an aligned witness reads at text tokens i1..i2: '=' (the text), its tokens, or '?' (not aligned)."""
    if al is None: return '?'
    _, ops, eq, _ = al
    for tag, a, b, j1, j2 in ops:
        if (a, b) == (i1, i2): return ('W', j1, j2)
    if i1 == i2: return '=' if (i1 - 1 in eq and i1 in eq) and not any(a < i1 < b or (a == b == i1) for _, a, b, _, _ in ops) else '?'
    return '=' if all(i in eq for i in range(i1, i2)) else '?'


def stack(parts, out, width=1500):
    """parts: [(label, PIL image)] stacked under red labels; saved as JPEG."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(size=26)
    H = sum(c.height + 40 for _, c in parts); Wd = max([c.width for _, c in parts] + [600])
    im = Image.new('RGB', (Wd, H), 'white'); d = ImageDraw.Draw(im); y = 0
    for lab, c in parts:
        d.text((8, y + 6), lab, fill='red', font=font); y += 40; im.paste(c.convert('RGB'), (0, y)); y += c.height
    if im.width > width: im = im.resize((width, int(im.height * width / im.width)))
    im.save(out, quality=82)
    return im.size


# ---------- the kind of a difference between the text and an OCR reading (folded tokens)
SMALL = {fold(w) for w in 'a i o an as at be by do he if in is it me my no of on or so to up us we ye'.split()}
# usual OCR confusions of letters (folded forms: s is f)
PAIRS = {('c', 'e'), ('e', 'c'), ('n', 'u'), ('u', 'n'), ('h', 'li'), ('li', 'h'), ('h', 'b'), ('b', 'h'), ('rn', 'm'), ('m', 'rn'), ('c', 't'),
         ('t', 'c'), ('i', 'l'), ('l', 'i'), ('v', 'y'), ('y', 'v'), ('e', 'o'), ('o', 'e'), ('v', 'r'), ('r', 'v'), ('k', 'l'),
         ('n', 'h'), ('h', 'n'), ('r', 'x'), ('l', 'j'), ('a', 'u'), ('f', 'c'), ('c', 'f'), ('w', 'av'), ('ct', 'r'), ('ct', ''),
         ('r', 'n'), ('n', 'r'), ('i', 'r'), ('f', 't'), ('t', 'f'), ('e', 'a'), ('a', 'e'), ('o', 'c'), ('c', 'o'), ('d', 'a'), ('a', 'd')}


def ops_of(a, b): return [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != 'equal']


def lev(a, b):
    d = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, cb in enumerate(b, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (ca != cb))
    return d[-1]


def longs(a, b):
    """b is a with one long s (f here) lost, or read as l, i, t, j, b; or ff, fi read as fl, fi, ft, h."""
    for i, c in enumerate(a):
        if c != 'f': continue
        if a[:i] + a[i + 1:] == b: return True
        for r in 'litjb':
            if a[:i] + r + a[i + 1:] == b: return True
    for y in ('ff', 'fi'):
        for x in ('fl', 'fi', 'ft', 'h', 'f', 'ii', 'il', 'fh'):
            if y in a and a.replace(y, x, 1) == b: return True
    return False


def ocr_letters(a, b):
    """Every difference of the letters of a and b is a usual OCR confusion."""
    ops = ops_of(a, b)
    return bool(ops) and all(o[0] == 'replace' and (a[o[1]:o[2]], b[o[3]:o[4]]) in PAIRS for o in ops)


def spelling(a, b):
    """b differs from a only by period spellings: a letter doubled or single, an e or a u added or dropped, e and i at the start
    (encrease, intitled), y and i, ou and o."""
    for tag, i1, i2, j1, j2 in ops_of(a, b):
        x, y = a[i1:i2], b[j1:j2]
        if tag == 'insert' and (y in ('e', 'u') or (len(y) == 1 and ((j1 > 0 and b[j1 - 1] == y) or (j2 < len(b) and b[j2] == y)))): continue
        if tag == 'delete' and (x in ('e', 'u') or (len(x) == 1 and ((i1 > 0 and a[i1 - 1] == x) or (i2 < len(a) and a[i2] == x)))): continue
        if tag == 'replace' and ({x, y} in ({'y', 'i'}, {'ie', 'y'}) or (i1 == 0 and {x, y} == {'e', 'i'})): continue
        return False
    return True


def classify1(a, b, V, orig_text, orig_ocr, strict):
    """One word of the text (a) and of the film (b), folded."""
    if a == b: return 'same'
    if len(a) == 1 or len(b) == 1: return 'letters'
    if longs(a, b): return 'long s'
    ops = ops_of(a, b)
    if len(ops) == 1 and ops[0][0] == 'delete' and ops[0][2] - ops[0][1] == 1 and re.search(r'[^\x00-\x7f]', orig_text): return 'accent'
    if spelling(a, b): return 'read'
    if ocr_letters(a, b) and (V.get(b, 0) == 0 or V.get(b, 0) * 300 < max(1, V.get(a, 0))): return 'ocr letters'
    if V.get(b, 0) == 0 and b in a: return 'cut short'
    if strict and V.get(b, 0) == 0: return 'no word'
    return 'read'


def classify(tt, wt, V, orig_text, orig_ocr, part, i1, notewords, same06, strict, heads=()):
    """tt: text tokens, wt: film tokens (folded). Used by mro_r79.py and mhv_early.py. 'read': to be read on the film; otherwise the kind of OCR confusion. strict: one
    film only (the other's OCR lost the place): every film word must be a word of the collection or a period spelling."""
    if ''.join(tt) == ''.join(wt): return 'division'
    if same06: return 'read'   # a copy of the base print reads as the film
    if re.search(r'\d', orig_ocr): return 'figure'
    if not wt: return 'read'
    if any(w in heads for w in wt): return 'running head'
    if part == 't' and i1 == 0 and wt and (len(wt) > len(tt) or len(wt[0]) <= 3 or tt[0].endswith(wt[0])): return 'initial'
    if len(tt) == 1 and len(wt) == 1 and tt[0].startswith(wt[0]) and re.search(r'[-¬]\W*$', orig_ocr): return 'cut short'
    if not tt:
        if part == 't' and i1 <= 2: return 'heading'
        if all(len(w) <= 2 and (w not in SMALL or part != 't') for w in wt): return 'letters'
        if ' '.join(wt) in notewords: return 'note in the text'
        return 'read' if all(V.get(w, 0) > 0 for w in wt) else 'no word'
    if strict and difflib.SequenceMatcher(None, ''.join(tt), ''.join(wt)).ratio() < 0.6: return 'unrelated'
    if len(tt) == len(wt):
        ks = [classify1(a, b, V, orig_text, orig_ocr, strict) for a, b in zip(tt, wt)]
        return 'read' if 'read' in ks else sorted(k for k in ks if k != 'same')[0]
    a, b = ''.join(tt), ''.join(wt)
    if spelling(a, b): return 'read'
    if ocr_letters(a, b): return 'ocr letters'
    if strict and any(V.get(w, 0) == 0 for w in wt): return 'no word'
    return 'read'


# ---------- readings of the readers
def place_tokens(reads, before, words, after):
    """The folded words of a reading (a stretch copied from the first word of before to the last word of after; | marks a line
    end) that stand where the text has words. None if the reading does not begin with the first word and end with the last word
    of the stretch (the reader did not find it)."""
    R = [t[0] for t in tokens(re.sub(r'-?\|', '', reads))]
    B, M, A = ([t[0] for t in tokens(x)] for x in (before, words, after))
    E = B + M + A
    if not R or not E: return None
    sim = lambda a, b: difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() >= 0.6
    if not (sim(R[0], E[0]) and sim(R[-1], E[-1])): return None
    nb, nm = len(B), len(M)
    out = []
    for tag, e1, e2, r1, r2 in difflib.SequenceMatcher(None, E, R, autojunk=False).get_opcodes():
        if tag == 'equal':
            out += [R[r1 + k] for k in range(e2 - e1) if nb <= e1 + k < nb + nm]
        elif (e1 < nb + nm and e2 > nb) or (e1 == e2 and nb <= e1 <= nb + nm) or (nm == 0 and e1 <= nb <= e2):
            out += R[r1:r2]
    return out


def join_lines(reads):
    """A reading with its line ends (|) taken out: a word divided at a line end is joined, the printed hyphen dropped
    ("supe-|riour" -> "superiour"); a line end between words becomes a space."""
    s = re.sub(r'(?<=[^\W\d_])(?:-\||\|-)\s*[“"‘\']?\s*(?=[^\W\d_])', '', reads)   # pa-|“ tre: a hyphen printed, a quotation mark at the line start
    return re.sub(r'\s+', ' ', s.replace('|', ' ')).strip()


def place_text(reads, before, words, after, divided=False):
    """The words of a reading that stand where the text has `words`, as the reader wrote them (line ends joined); '' where the
    reading has nothing there; None where the reading does not hold the stretch (see place_tokens)."""
    s = join_lines(re.sub(r'(?<=[^\W\d_])\s*\|\s*(?=[^\W\d_])', '-|', reads) if divided else reads)   # divided: a word broken at the line end without a hyphen
    R = [(fold(m.group()), m.start(), m.end()) for m in WORDRE.finditer(s)]
    B, M, A = ([t[0] for t in tokens(x)] for x in (before, words, after))
    E = B + M + A
    if not R or not E: return None
    sim = lambda a, b: difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() >= 0.6
    if not (sim(R[0][0], E[0]) and sim(R[-1][0], E[-1])): return None
    nb, nm = len(B), len(M)
    got = []
    for tag, e1, e2, r1, r2 in difflib.SequenceMatcher(None, E, [r[0] for r in R], autojunk=False).get_opcodes():
        if tag == 'equal':
            got += [r1 + k for k in range(e2 - e1) if nb <= e1 + k < nb + nm]
        elif (e1 < nb + nm and e2 > nb) or (e1 == e2 and nb <= e1 <= nb + nm) or (nm == 0 and e1 <= nb <= e2):
            got += list(range(r1, r2))
    if not got: return ''
    return s[R[min(got)][1]:R[max(got)][2]]


def letters(t):
    """The letters of a passage, folded, for comparison: capitals, accents, long s, punctuation and word division aside."""
    t = ''.join(c for c in unicodedata.normalize('NFD', t) if not unicodedata.combining(c))
    t = t.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe')
    return ''.join(m.group() for m in WORDRE.finditer(t))


def sentence(text, a, b):
    """The bounds of the sentence (or sentences) of text that hold text[a:b]."""
    s = max([m.end() for m in re.finditer(r'[.!?][”’"]?\s+', text[:a])] + [0])
    m = re.search(r'[.!?][”’"]?(?=\s|$)', text[max(b, a):])
    e = max(b, a) + m.end() if m else len(text)
    return s, e


# ---------- the marks of a variants layer in data.json (2026-12-28) ----------
# The collection's way (tools/transcription/hoc_variants.py, kames_collate.py): the working edition's data.json carries the marks
# of its variants layer, a span "v73" data-v=<id> on the words of an item and a span "d58" holding the other print's words where
# the base drops them, as the viewer composes them (viewer/compose.js), so that tools/check_edition.js rebuilds it exactly. The
# HTML of each part is read back (tools/nle.py Parse, marks of an earlier run set aside) and rendered again with the items' marks.
def _esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;').replace("'", '&#x27;')


def _render(chars, addv, breaks, fam):
    """viewer/compose.js renderPart: chars [(ch, ital, ref, var, cover)], addv [vid], breaks {pos: html}, fam {row id: family}."""
    n = len(chars)
    ckey = [','.join(str(x) for x in sorted(c[4])) for c in chars]
    sig = lambda k: (ckey[k], addv[k], chars[k][2] or '', bool(chars[k][1]))
    out = []; i = 0
    while i < n:
        if i in breaks: out.append(breaks[i])
        j = i + 1
        while j < n and j not in breaks and sig(j) == sig(i): j += 1
        h = _esc(''.join(c[0] for c in chars[i:j]))
        if chars[i][1]: h = '<i>%s</i>' % h
        if chars[i][2]: h = '<a class="xr" href="#%s">%s</a>' % (chars[i][2], h)
        if ckey[i]: h = '<span class="u" data-m="%s" data-f="%s">%s</span>' % (ckey[i], ' '.join(sorted({fam[x] for x in chars[i][4]})), h)
        if addv[i]: h = '<span class="v73" data-v="%s">%s</span>' % (addv[i], h)
        out.append(h); i = j
    if n in breaks: out.append(breaks[n])
    return ''.join(out)


def mark_data(data_path, items, old_title, page_break):
    """Write the marks of the variants items into data.json; check first that the HTML without them comes back unchanged."""
    import sys
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    from nle import Parse, PageBreak
    D = json.load(open(data_path, encoding='utf-8')); pbt = PageBreak(page_break)
    fam = {r['id']: r.get('fam', '') for r in D.get('rows', [])}
    var = collections.defaultdict(list); old = collections.defaultdict(lambda: collections.defaultdict(list))
    for it in items:
        for p, a, b in it.get('at', []): var[(it['unit'], p)].append((a, b, it['id']))
        for p, pos, txt in it.get('otherReadings', []):
            old[(it['unit'], p)][pos].append('<span class="d58" data-v="%s" title="%s">%s</span>' % (it['id'], _esc(old_title), _esc(txt)))
    units = {s['id'] for s in D['sections']}
    assert {k[0] for k in var} | {k[0] for k in old} <= units

    def part(uid, p, src, marks):
        P = Parse(src, pbt, old_title); ch = P.chars; n = len(ch)
        tb = {}
        def add(pos, h): tb[pos] = tb.get(pos, '') + h
        ob = old[(uid, p)] if marks else {}
        pbs = {}
        for k in sorted(P.at):
            for e in P.at[k]:
                if e[0] == 'para':
                    assert p == 't'
                    if 0 < k < n: add(k, '<span class="para"></span>')
                elif e[0] == 'pb':
                    vol, scan, pr = e[1:]
                    pbs[k] = page_break.replace('{vol}', vol).replace('{scan}', str(scan)).replace('{printed}', _esc(pr))
        for k in sorted(set(ob) | set(pbs)):
            for h in ob.get(k, []): add(k, h)
            if k in pbs: add(k, pbs[k])
        addv = [''] * n
        for a, b, v in (var[(uid, p)] if marks else []):
            for q in range(a, min(b, n)): addv[q] = v
        return _render(ch, addv, tb, fam)
    for s in D['sections']:
        srcs = [('t', s['html'])] + [('n%d' % k, nt['html']) for k, nt in enumerate(s['notes'])]
        for p, h in srcs:   # unmarked HTML is rendered back as it stands
            if 'class="v73"' not in h and 'class="d58"' not in h: assert part(s['id'], p, h, False) == h, (s['id'], p, 'the HTML does not come back')
        s['html'] = part(s['id'], 't', s['html'], True)
        for k, nt in enumerate(s['notes']): nt['html'] = part(s['id'], 'n%d' % k, nt['html'], True)
    with open(data_path, 'w', encoding='utf-8') as f: json.dump(D, f, ensure_ascii=False, indent=1)
    return D
