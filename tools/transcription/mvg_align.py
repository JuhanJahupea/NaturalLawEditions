# mvg_align.py: shared by tools/transcription/mvg_lp_check.py and mvg_ds1800.py. Two OCRs of one archive.org film (the djvu OCR
# of archive.org and Tesseract, tools/transcription/mvg_tess.py) as word streams with their boxes, the alignment of a part of the
# text (a unit's text or a note) with each stream, and crops of the lines that hold a stretch.
import difflib, html, json, os, re, unicodedata
from collections import defaultdict
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'mackintosh')


def norm(t):
    t = ''.join(c for c in unicodedata.normalize('NFKD', html.unescape(t)) if not unicodedata.combining(c))
    t = t.lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    return t


def wspans(t, breaks=()):
    """The words of a text with their character spans; a word divided by a hyphen and a space is one word. breaks: offsets of
    the text where a line or paragraph ends with no character between (text.json "para"): words do not run across them."""
    if breaks:
        bs = sorted(set(breaks)); t2 = []; back = []; k = 0
        for i, ch in enumerate(t):
            while k < len(bs) and bs[k] == i: t2.append('\n'); back.append(i); k += 1
            t2.append(ch); back.append(i)
        back.append(len(t))
        return [(w, back[a], back[b - 1] + 1) for w, a, b in wspans(''.join(t2))]
    out = []
    for m in re.finditer(r"[^\W_]+(?:[-¬]\s+[^\W_]+)?", t):
        w = re.sub(r'[-¬]\s+', '', m.group())
        for x in re.findall(r'[a-z]+|[0-9]+', norm(w)): out.append((x, m.start(), m.end()))
    return out


class Stream:
    """The words of one OCR of a film, each with (leaf, left, top, right, bottom) in the coordinates of the OCR's page size."""
    def __init__(self, ws, pos, size, lines):
        self.ws, self.pos, self.size, self.lines = ws, pos, size, lines
        self.idx = defaultdict(list)
        for i in range(len(ws) - 3): self.idx[tuple(ws[i:i + 4])].append(i)

    @classmethod
    def djvu(cls, f):
        x = open(os.path.join(W, 'ia', f + '_djvu.xml'), encoding='utf-8', errors='replace').read()
        ws, pos, size, lines = [], [], {}, defaultdict(list)
        for leaf, o in enumerate(re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)):
            size[leaf] = (int(re.search(r'width="(\d+)"', o).group(1)), int(re.search(r'height="(\d+)"', o).group(1)))
            for ln in re.findall(r'<LINE[^>]*>(.*?)</LINE>', o, re.S):   # notes are <LINE x-struct="caption">
                el = re.findall(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)[^"]*"[^>]*>([^<]*)</WORD>', ln)
                if el: lines[leaf].append((min(int(e[0]) for e in el), min(int(e[3]) for e in el), max(int(e[2]) for e in el), max(int(e[1]) for e in el)))
                i = 0
                while i < len(el):
                    t = html.unescape(el[i][4]); c = (leaf, int(el[i][0]), int(el[i][3]), int(el[i][2]), int(el[i][1]))
                    for w in re.findall(r'[a-z]+|[0-9]+', norm(t)): ws.append(w); pos.append(c)
                    i += 1
        return cls(*join_hyphens(ws, pos, None), size, lines)

    @classmethod
    def tess(cls, path):
        T = json.load(open(path, encoding='utf-8'))
        ws, pos, size, lines, raw = [], [], {}, defaultdict(list), []
        for leaf in sorted(T['leaves'], key=int):
            L = int(leaf); size[L] = tuple(T['size'][leaf]); byline = defaultdict(list)
            for w, l, t, r, b, ln in T['leaves'][leaf]:
                byline[ln].append((l, t, r, b))
                raw.append(w)
                for x in re.findall(r'[a-z]+|[0-9]+', norm(w)): ws.append(x); pos.append((L, l, t, r, b))
            for ln, bb in byline.items():
                lines[L].append((min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb), max(b[3] for b in bb)))
        return cls(*join_hyphens(ws, pos, None), size, lines)


def join_hyphens(ws, pos, _):
    # OCR keeps the two halves of a word divided at the end of a line apart: the halves are joined where the first was printed with
    # a hyphen. The djvu and Tesseract words lose the hyphen in norm(), so this is left to the alignment, which takes a split word
    # as a replace of one word by two; see split_ok().
    return ws, pos


def split_ok(a, o):
    """A text word against OCR words: the same word divided at a line end, or two words joined."""
    return ''.join(a.split()) == ''.join(o.split())


CONF = [('f', 'l'), ('f', 'j'), ('n', 'u'), ('a', 'o'), ('e', 'c'), ('t', 'l'), ('h', 'b'), ('m', 'rn'), ('fi', 'h'), ('ft', 'll'), ('ft', 'fl'),
        ('f', 't'), ('i', 'l'), ('e', 'o'), ('r', 'i'), ('c', 'e'), ('1', 'l'), ('1', 'i'), ('0', 'o'), ('5', 's'), ('5', 'f'), ('u', 'v'),
        ('ii', 'u'), ('in', 'm'), ('ni', 'm'), ('cl', 'd'), ('li', 'h'), ('rn', 'm'), ('vv', 'w'), ('c', 'o')]


def confusion(t, o):
    """One OCR confusion of a letter or two between the text's word and the OCR's."""
    if t == o: return True
    if abs(len(t) - len(o)) > 1: return False
    for x, y in CONF:
        for i in range(len(t)):
            if t[i:i + len(x)] == x and t[:i] + y + t[i + len(x):] == o: return True
            if o[i:i + len(x)] == x and o[:i] + y + o[i + len(x):] == t: return True
    return False


def align(A, S, lo=None, hi=None):
    """Align the words A with the stream S (within the stream indices lo..hi if given). Returns (ok, ins, at) or None:
    ok[i] True where the OCR reads word i (the same word, a confusion of a letter, or the word divided at a line end);
    ins[i] the OCR words read before word i that the text lacks (i = len(A): after the last); at[i] the stream index of word i
    or of the nearest OCR word."""
    ws = S.ws
    lo = 0 if lo is None else lo; hi = len(ws) if hi is None else hi
    hits = []
    for i in range(len(A) - 3):
        q = [x for x in S.idx.get(tuple(A[i:i + 4]), ()) if lo <= x < hi]
        if len(q) == 1: hits.append((q[0], i))
    if len(hits) < 2 and not (len(A) < 30 and hits): return None
    c = sorted(p - i for p, i in hits)[len(hits) // 2]
    near = [(p, i) for p, i in hits if abs((p - i) - c) < 3 * len(A) + 400]
    a = max(lo, min(p - i for p, i in near) - 40); b = min(hi, max(p + len(A) - i for p, i in near) + 40)
    O = ws[a:b]
    ok = [False] * len(A); ins = [[] for _ in range(len(A) + 1)]; at = [None] * len(A)
    sm = difflib.SequenceMatcher(None, A, O, autojunk=False)
    ops = sm.get_opcodes()
    # the ends of the window are not the text's: an insert at either end is the OCR of what stands around the part
    for k, (tag, i1, i2, j1, j2) in enumerate(ops):
        if tag == 'equal':
            for x in range(i2 - i1): ok[i1 + x] = True; at[i1 + x] = a + j1 + x
            continue
        if tag in ('replace', 'delete'):
            for x in range(i1, i2): at[x] = min(len(ws) - 1, a + min(j1 + (x - i1), max(j1, j2 - 1)))
        if tag == 'replace':
            ta, oa = ' '.join(A[i1:i2]), ' '.join(O[j1:j2])
            if split_ok(ta, oa):
                for x in range(i1, i2): ok[x] = True
            elif i2 - i1 == j2 - j1:
                for x in range(i2 - i1):
                    if confusion(A[i1 + x], O[j1 + x]): ok[i1 + x] = True
            elif j2 - j1 == i2 - i1 + 1 or j2 - j1 == i2 - i1 - 1:
                # one word of either side divided or joined: pair the rest
                sm2 = difflib.SequenceMatcher(None, A[i1:i2], O[j1:j2], autojunk=False)
                for blk in sm2.get_matching_blocks():
                    for x in range(blk.size): ok[i1 + blk.a + x] = True
            if not all(ok[i1:i2]) and k not in (0, len(ops) - 1):
                ins[i1] = O[j1:j2]
        if tag == 'insert' and k not in (0, len(ops) - 1):
            ins[i1] = O[j1:j2]
    return ok, ins, at


def crop_lines(S, img, leaf, y_top, y_bot, out, margin=1.3, width=1500, x_cut=None):
    """The lines of the leaf from y_top to y_bot (OCR coordinates), a line above and below, the width of the text block."""
    ls = sorted(S.lines.get(leaf, []), key=lambda l: l[1])
    hs = sorted(l[3] - l[1] for l in ls) or [60]; lh = hs[len(hs) // 2]
    wide = [l for l in ls if l[2] - l[0] > 0.3 * S.size[leaf][0]] or ls
    x0 = min(l[0] for l in wide) if wide else 0; x1 = max(l[2] for l in wide) if wide else S.size[leaf][0]
    im = Image.open(img).convert('L'); s = im.size[0] / S.size[leaf][0]
    y0 = max(0, int((y_top - margin * lh) * s)); y1 = min(im.size[1], int((y_bot + margin * lh) * s))
    c = im.crop((max(0, int((x0 - 50) * s)), y0, min(im.size[0], int((x1 + 50) * s)), y1))
    if c.size[0] > width: c = c.resize((width, int(c.size[1] * width / c.size[0])), Image.LANCZOS)
    c.save(out, quality=88)
    return out
