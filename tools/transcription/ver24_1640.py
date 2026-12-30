# ver24_1640.py <mode>: Grotius's own last edition, Paris 1640 (Sébastien Cramoisy, "Editio nova, additis annotationibus"; archive.org
# bub_gb_N_rOpPIeLwUC, the Naples copy, Google scan, 624 images), collated with the edition grotius-de-veritate-1724 (Le Clerc's third
# recension, The Hague 1724) in Grotius's text (Books I-VI) and his annotations, for the layer of the changes between the two prints.
# Run with python3 -I (the OCR and the page images are downloaded data).
#   leaves    the OCR of the 1640 scan (the item's djvu.xml) read into pages: the kind of each leaf (text pp. 1-219, annotations
#             pp. 220-581), its printed page, its lines and words with their boxes; the running head, the catchword and signature,
#             and the words of the margins (Grotius's marginal summaries of the text, the "Pag. n" references of the annotations)
#             set apart; the leaves the scan repeats left out (work/ver24_1640/leaves.json).
#   tess      a second OCR of the kept leaves: Tesseract 5 (English model, --psm 6) on the page images (archive.org
#             page/n<leaf>_w2000.jpg, work/ver24_1640/img/), reduced to 0.6 (work/ver24_1640/tess/n<leaf>.tsv).
#   collate   the 1724 text and Grotius's annotations aligned with the 1640 OCR, word by word, and again with the Tesseract
#             reading; the differences sorted (work/ver24_1640/collate.json).
#   round1    the batches of the first readers (work/ver24_1640/round1/; jobs file work/open_problems/readers/ver24_1640_round1.json):
#             the Latin places (Claude Sonnet, READ_1640_PROMPT_VER.md), a pilot of the Greek (Claude Opus, GREEK_1640_PROMPT_VER.md),
#             the Greek runs that the present text joins (Claude Sonnet, GLOSS_PROMPT_VER.md).
#   qc        round 1 read by the script (work/ver24_1640/round1/qc.json): each reading against the 1724 stretch (the same words,
#             spelling only, or a word that differs); the crops the readers found cut or without the place; the Greek pilot's
#             differences (Greek words, Latin words).
#   round2    the batches of round 2, all Claude Opus (work/ver24_1640/round2/; jobs file work/open_problems/readers/ver24_1640_round2.json):
#             the places of the present collation that no valid reading of round 1 covers, on new crops (more lines, wider), and the
#             cut places of round 1 whose reader found a difference (READ_1640_PROMPT_VER.md); a check of a third of the valid readings
#             of round 1, drawn within each answer of the reader, and every mark of doubt and "præcipuæ" (CHECK_1640_PROMPT_VER.md);
#             the Greek: its cost per place measured on the pilot's transcripts; all of it if that comes under $6, else a random tenth
#             of the places the pilot did not read (GREEK_1640_PROMPT_VER.md).
#   items     the items of the layer, without writing them (work/ver24_1640/items_preview.json), and the counts of what is not an item.
#   write     the layer editions/<ed>/layers/changes-1640.json; its marks in data.json (work/ver24/ver24_data.json, mil_collate.mark_data:
#             tools/convert_grotius_de_veritate_1724.py reads them back); the layer's entry in edition.json and version 1.2; the
#             glosses of the 23 Greek runs that round 1 joined (layers/glosses.json). Order: ver24_data.py, ver24_1640.py write, the
#             converter, en_align_ver.py.
# Method (write). The evidence, by rank: the readings of Claude Opus (round 2, and its corrections in the check of round 1), then those
# of Claude Sonnet (round 1); inside the stretch a reading holds (its place with six words on each side) a reading of lower rank
# gives way. Each reading is aligned with the 1724 stretch word by word; a difference of words is an item, not one of spelling
# (skel, variant), abbreviation, chapter and verse figures, a word cut at the crop's edge, Greek inside a Latin reading, Le Clerc's
# words, a summary that 1640 prints in the margin and 1724 as a sentence, or a mark of doubt (an item of its own). Where no reading
# holds a place, the places both OCRs confirm give the words of the OCR. The Greek: the word differences of Claude Opus's readings
# (pilot and sample), accents and breathings set aside. The Addenda and the Loca praetermissa stand as moved passages. Each mark of
# doubt of 1724 in Grotius's parts, and "præcipuæ", carries what 1640 reads there, as evidence only. Pages: pages1640().
# Method (collate). Both prints are read as words of letters: lower case, accents off, long s and f as one letter (the OCR reads
# long s as f), j as i, v as u, æ and œ as ae and oe. Greek is set apart: a run of Greek in the 1724 text stands as one token "<g>",
# and is compared on the page images (the OCR does not read the Greek type of 1640). The 1724 side is the units I.1-VI.11 in order
# (their text) and, apart, the notes of those units that are Grotius's: Le Clerc's notes (signed "Clericus" or "Idem") and his
# additions in square brackets inside Grotius's notes are left out (each stands as one token "<lc>", so that the 1640 words around
# it align). The alignment: 4-word sequences found once in each stream, kept in order (the longest increasing chain), then difflib
# between them. Each difference is sorted by what each OCR reads there (classify): the 1724 words but for letters this OCR misreads
# in this type (long s, the ligatures ct, st, ss, æ, œ, accents at a word's end, a stroke for m or n: "typeface"), spelling
# (quidquam and quicquam, adfert and affert), a word not in the Latin editions of the collection ("no word"), or a real word
# that differs ("read"). Then (verdict): one OCR reads the 1724 words: no difference; both read the same real word, not a usual
# misreading of a letter: confirmed; one reads a real word that differs, or loses a word, and the other does not read 1724: a
# reader reads the place on a crop; no OCR reads a real word: noise (a sample is read as a check). Not compared: figures and
# references (book, chapter), the running heads and marginal summaries, Le Clerc's notes and additions, æ against a or e.
# The Addenda of 1640 (leaves 614-616): the 1724 stretches that their OCR covers are taken out of the annotations before these are
# aligned, and stand as differences of their own ("addenda": 1640 prints them at the end, 1724 in the note).
import bisect, collections, difflib, glob, html, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK

ED = 'grotius-de-veritate-1724'
ITEM = 'bub_gb_N_rOpPIeLwUC'
W = os.path.join(WORK, 'ver24_1640')
XML = os.path.join(W, 'ia', ITEM, ITEM + '_djvu.xml')
TEXT = os.path.join(ROOT, 'editions', ED, 'text.json')
BOOKS = ('I', 'II', 'III', 'IV', 'V', 'VI')
LINK = 'https://archive.org/details/%s/page/n%%d/mode/1up' % ITEM
TEXT_LEAVES = (18, 233)     # pp. 1-219: the text (leaf 18, p. 1, opens with the title and the address to Bignon)
NOTE_LEAVES = (238, 616)    # pp. 220-581: "Annotata ad Librum I ..." and the "Addenda ad Annotata"
GREEK = re.compile(r'[Ͱ-Ͽἀ-῿\u0590-\u05ff]')   # Greek, and the few Hebrew words, which go with it
WORD = re.compile(r'[^\W\d_⁰¹²³⁴⁵⁶⁷⁸⁹]+')


def fold(s):
    s = s.replace('ſ', 's').replace('æ', 'ae').replace('Æ', 'ae').replace('œ', 'oe').replace('Œ', 'oe')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c)).lower()
    return s.replace('s', 'f').replace('j', 'i').replace('v', 'u')


# ---------- the 1640 OCR ----------
def read_xml():
    x = open(XML, encoding='utf-8', errors='replace').read()
    leaves = []
    for obj in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
        wd = int(re.search(r'width="(\d+)"', obj).group(1)); ht = int(re.search(r'height="(\d+)"', obj).group(1))
        lines = []
        for l in re.findall(r'<LINE[^>]*>(.*?)</LINE>', obj, re.S):   # notes and captions are <LINE x-struct="caption">
            ws = []
            for c, t in re.findall(r'<WORD coords="([^"]*)"[^>]*>([^<]*)</WORD>', l):
                a = list(map(int, c.split(',')[:4]))
                ws.append([html.unescape(t), [a[0], min(a[1], a[3]), a[2], max(a[1], a[3])]])
            if ws: lines.append(ws)
        leaves.append({'w': wd, 'h': ht, 'lines': lines})
    return leaves


def line_text(l): return ' '.join(w for w, _ in l)


HEADRE = re.compile(r'(?i)lib|relig|chri|annot|ann|ad\s|^\W*\d')


def leaves_mode():
    L = read_xml()
    out = []
    for lf, P in enumerate(L):
        kind = 'text' if TEXT_LEAVES[0] <= lf <= TEXT_LEAVES[1] else 'note' if NOTE_LEAVES[0] <= lf <= NOTE_LEAVES[1] else 'other'
        lines = P['lines']
        rec = {'leaf': lf, 'kind': kind, 'w': P['w'], 'h': P['h'], 'head': '', 'page': None, 'lines': [], 'margin': [], 'drop': []}
        if kind == 'other' or not lines: out.append(rec); continue
        lh = sorted(b[3] - b[1] for l in lines for _, b in l)[len([1 for l in lines for _ in l]) // 2]
        # the text block. The boxes of this OCR are good for the start of a word that is not the first of its line, and for the
        # bounds of a line; the first word of a line may be set too far right, never too far left. The right edge: the median end of
        # the lines of four words or more. The left edge: the lower quartile of the starts of those lines (the first word that does
        # not stand at the edge of the image, where the gutter shows letters of the facing page), if that leaves a block 930 to
        # 1030 px wide (the block of most leaves is 960 to 1000 px; the images are all 2500 px high); else the median start, if
        # that does; else the right edge less 990 px (the quartile is pulled left where the OCR joins the marginal notes to the
        # lines, and right where the left of the page is cut off in the image)
        ends = sorted(max(b[2] for _, b in l) for l in lines if len(l) >= 4)
        starts = sorted(min(xs) for xs in ([b[0] for _, b in l if b[0] > 0.03 * P['w']] for l in lines if len(l) >= 4) if xs)
        if len(ends) < 5: rec['kind'] = 'other'; out.append(rec); continue
        x1 = ends[len(ends) // 2]
        q1 = starts[len(starts) // 4] if starts else None; med = starts[len(starts) // 2] if starts else None
        x0 = q1 if q1 is not None and 930 <= x1 - q1 <= 1030 else med if med is not None and 930 <= x1 - med <= 1030 else None
        if x0 is None and len(starts) < 10:   # a leaf with few full lines (the title of Book I): the bounds of its lines
            x0, x1 = min(starts), max(ends)
        if x0 is None and starts:
            # neither fits: where most lines start in one place (within 0.8 of a line height), that is the left edge, and the right
            # edge is the median end of the lines without the words past the block (the gutter of the next leaf shows at the right
            # edge of the image, and the OCR joins its letters to the lines); else the right edge less 990 px (the left of the page
            # is cut off in the image)
            best = max(starts, key=lambda s: sum(1 for t in starts if s <= t < s + 0.8 * lh))
            if sum(1 for t in starts if best <= t < best + 0.8 * lh) >= 0.6 * len(starts):
                e2 = sorted(max([b[2] for _, b in l if b[0] < best + 1040] or [0]) for l in lines if len(l) >= 4)
                x0 = best; x1 = e2[len(e2) // 2] if 930 <= e2[len(e2) // 2] - best <= 1030 else best + 990
        if x0 is None: x0 = x1 - 990
        body = []
        for l in lines:
            inn = lambda b: b[0] >= x0 - 0.5 * lh and b[0] <= x1 + 0.2 * lh
            main = [[w, b] for w, b in l if inn(b)]
            marg = [[w, b] for w, b in l if not inn(b)]
            if marg: rec['margin'].append(marg)
            if main: body.append(main)
        body.sort(key=lambda l: min(b[1] for _, b in l))
        # lines that the OCR split in two at one height: joined again, left to right
        merged = []
        for l in body:
            if merged:
                p = merged[-1]
                py = sorted(b[1] for _, b in p)[len(p) // 2]; ly = sorted(b[1] for _, b in l)[len(l) // 2]
                if abs(py - ly) < 0.45 * lh and (max(b[2] for _, b in p) < min(b[0] for _, b in l) or max(b[2] for _, b in l) < min(b[0] for _, b in p)):
                    merged[-1] = sorted(p + l, key=lambda wb: wb[1][0]); continue
            merged.append(l)
        body = merged
        if body:
            t = line_text(body[0])
            if len(body[0]) <= 8 and HEADRE.search(t) and min(b[1] for _, b in body[0]) < 0.15 * P['h']:
                rec['head'] = t; body = body[1:]
        # the catchword and signature: last lines of one to three words under the text block
        while body and len(body[-1]) <= 3:
            t = line_text(body[-1])
            if len(body) >= 2 and min(b[1] for _, b in body[-1]) - max(b[3] for _, b in body[-2]) > 0.25 * lh or re.fullmatch(r'[\W]*[A-Z]{1,2}[\s.,]*[ivxjl1]*[\W]*', t):
                rec['drop'].append(t); body = body[:-1]
            else: break
        rec['col'] = [x0, x1]; rec['lh'] = lh
        rec['lines'] = body
        out.append(rec)
    # printed pages from the running heads (a figure of three digits, the misread ones left out), then filled by the leaf offset
    for r in out:
        m = re.findall(r'(?<![\d])(\d{1,3})(?![\d])', r['head'])
        r['hp'] = int(m[-1]) if m else None
    # the leaves the scan repeats: two leaves within 40 of each other that share 0.3 of their words of four letters or more (other
    # pairs share 0.1 or less); of the two, the one whose OCR has more such words is kept
    S = {r['leaf']: {fold(m) for l in r['lines'] for w, _ in l for m in WORD.findall(w) if len(m) > 3} for r in out if r['kind'] != 'other'}
    for r in out:
        if r['kind'] != 'other': r['dup'] = None
    for a in sorted(S):
        for b in sorted(S):
            if b <= a or b - a > 40 or out[a]['kind'] != out[b]['kind'] or out[a]['dup'] is not None or out[b]['dup'] is not None: continue
            if len(S[a]) >= 15 and len(S[b]) >= 15 and len(S[a] & S[b]) / min(len(S[a]), len(S[b])) >= 0.3:
                if len(S[b]) > len(S[a]): out[a]['dup'] = b
                else: out[b]['dup'] = a
    # the catchword: a last line of one or two words that begins the first line of the next kept leaf of the same kind
    kept = [r for r in out if r['kind'] != 'other' and r['dup'] is None]
    for r, n in zip(kept, kept[1:]):
        if r['kind'] != n['kind'] or not r['lines'] or not n['lines'] or len(r['lines'][-1]) > 2: continue
        a = [fold(m) for w, _ in r['lines'][-1] for m in WORD.findall(w)]
        b = [fold(m) for w, _ in n['lines'][0] for m in WORD.findall(w)]
        if a and b and (b[0].startswith(a[0]) or a[0].startswith(b[0])) and len(a[0]) >= 2:
            r['drop'].append(line_text(r['lines'][-1])); r['lines'] = r['lines'][:-1]
    json.dump(out, open(os.path.join(W, 'leaves.json'), 'w'), ensure_ascii=False)
    c = collections.Counter((r['kind'], r['dup'] is not None if r['kind'] != 'other' else None) for r in out)
    print(os.path.join(W, 'leaves.json'), dict(c))
    print('repeated leaves:', [(r['leaf'], r['dup']) for r in out if r.get('dup') is not None])


# ---------- the two streams ----------
RUN = re.compile(r'(?:[Ͱ-Ͽἀ-῿\u0590-\u05ff][Ͱ-Ͽἀ-῿\u0590-\u05ff̀-ͯ’᾽\'·;:,.\s{}]*)+')   # a run of Greek or Hebrew (as tools/transcription/jbp_gloss.py)
LCRE = re.compile(r'\[(?![?.]|[^\]]*\?\])[^\]]*(?:\]|$)')        # Le Clerc's addition in square brackets (not a mark of doubt)
SIGNED = re.compile(r'(?:Clericus|Idem)\s*\.?\s*\]?\s*$')
ROMAN = re.compile(r'm{0,4}(?:cm|cd|d?c{0,3})(?:xc|xl|l?x{0,3})(?:ix|iv|v?i{0,3})')
LATIN_ROMAN = {'vi', 'dii', 'di', 'mi', 'ii', 'id', 'dic', 'mille', 'cui', 'civi'}


def numeral(orig):
    """a roman numeral: a capital one (II), or a small one that is not also a Latin word (ii, vi, di)"""
    o = re.sub(r'\W', '', orig); w = o.lower().replace('j', 'i')
    return bool(w) and ROMAN.fullmatch(w) is not None and (w not in LATIN_ROMAN or (o.isupper() and len(o) >= 2))


def part_tokens(t, lc=False):
    """[(folded token, start, end, original)] of a 1724 part: a Greek run is one token '<g>', Le Clerc's bracketed additions one '<lc>'"""
    spans = [(m.start(), m.end(), '<g>') for m in RUN.finditer(t) if len(GREEK.findall(m.group())) >= 2]
    if lc: spans += [(m.start(), m.end(), '<lc>') for m in LCRE.finditer(t)]
    spans.sort()
    out = []; k = 0
    for m in WORD.finditer(t):
        while k < len(spans) and spans[k][1] <= m.start(): k += 1
        if k < len(spans) and spans[k][0] <= m.start() < spans[k][1]:
            a, b, tag = spans[k]
            if not out or out[-1][1] != a or out[-1][0] != tag:
                if out and out[-1][0] == tag and tag == '<g>' and not WORD.search(t[out[-1][2]:a].replace(' ', '')): out[-1] = (tag, out[-1][1], b, t[out[-1][1]:b])
                else: out.append((tag, a, b, t[a:b]))
            continue
        if GREEK.search(m.group()): out.append(('<g>', m.start(), m.end(), m.group())); continue
        out.append((fold(m.group()), m.start(), m.end(), m.group()))
    return out


ADD_LEAF = 614   # the Addenda ad Annotata begin on this leaf, under the last annotation to Book VI


def addenda_y(L):
    """the top of the line ADDENDA on leaf 614, in the coordinates of the djvu.xml"""
    r = [x for x in L if x['leaf'] == ADD_LEAF][0]
    for l in r['lines']:
        if any(re.fullmatch(r'\W*ADDENDA\W*', w.strip()) for w, _ in l): return min(b[1] for _, b in l)
    raise SystemExit('ADDENDA not found on leaf %d' % ADD_LEAF)


def in_part(r, l, kind, add_y=None):
    """whether the line l of the leaf r is in the part kind: the annotations ('note') end above ADDENDA on leaf 614; the Addenda
    ('addenda') are the rest of that leaf and the leaves after it"""
    if kind == 'text' or r['leaf'] != ADD_LEAF: return True
    y = sorted(b[1] for _, b in l)[len(l) // 2]
    if add_y is None: add_y = addenda_y([r])
    return (y < add_y - 10) == (kind == 'note')


def kept_leaves(L, kind):
    """the leaves of a part, without the repeated leaves of the scan, in the order of the book: a kept leaf stands where the first
    of its copies stands (the scan repeats leaves 285-298 as 299-313; the better copy may be the second)"""
    part = 'note' if kind == 'addenda' else kind
    first = {}
    for r in L:
        if r.get('dup') is not None: first[r['dup']] = min(first.get(r['dup'], r['dup']), r['leaf'])
    out = [r for r in L if r['kind'] == part and r.get('dup') is None]
    if kind == 'note': out = [r for r in out if r['leaf'] <= ADD_LEAF]
    if kind == 'addenda': out = [r for r in out if r['leaf'] >= ADD_LEAF]
    return sorted(out, key=lambda r: (first.get(r['leaf'], r['leaf']), r['leaf']))


DIRTY = re.compile(r'[^\w\s.,;:!?()\[\]\'’‘"“”\-¬=&]|\d|_|(?<=[^\W\d_])&(?=[^\W\d_])')


def dirty_flags(S):
    """for each token, True if the OCR word it comes from has a sign that is not a letter or a stop (a misread letter: fa&um,
    a£hi, qu*), or a figure"""
    out = []
    for t in S.toks:
        ks = [(t[1], t[2], t[3])] + ([(t[5], t[6], t[7])] if len(t) > 5 else [])
        out.append(any(DIRTY.search(S.leaf[a]['lines'][b][c][0].strip()) for a, b, c in ks))
    return out


class Stream1640:
    """the body words of the kept leaves of one kind, in reading order: (folded, leaf, line, word, original); a word divided at a line end
    (the line's last word ends with a hyphen) is joined with the first word of the next line: (folded, leaf, line, word, original,
    leaf2, line2, word2)"""
    def __init__(self, kind):
        self.L = json.load(open(os.path.join(W, 'leaves.json')))
        self.toks = []
        lines = [(r['leaf'], li, l) for r in kept_leaves(self.L, kind) for li, l in enumerate(r['lines']) if in_part(r, l, kind)]
        carry = None
        for lf, li, l in lines:
            for wi, (w, b) in enumerate(l):
                ms = list(WORD.finditer(w))
                for mi, m in enumerate(ms):
                    last = wi == len(l) - 1 and mi == len(ms) - 1 and re.search(r'[-¬=]\W*$', w)
                    if carry is not None:
                        c = carry; carry = None
                        if (c[1], c[2]) != (lf, li):
                            self.toks.append((c[0] + fold(m.group()), c[1], c[2], c[3], c[4] + m.group(), lf, li, wi)); continue
                        self.toks.append(c)
                    tok = (fold(m.group()), lf, li, wi, m.group())
                    if last: carry = tok
                    else: self.toks.append(tok)
        if carry is not None: self.toks.append(carry)
        self.words = [t[0] for t in self.toks]
        self.leaf = {r['leaf']: r for r in self.L}
        self.dirty = dirty_flags(self)

    def original(self, j1, j2):
        out = []; seen = set()
        for t in self.toks[j1:j2]:
            for k in ((t[1], t[2], t[3]),) + (((t[5], t[6], t[7]),) if len(t) > 5 else ()):
                if k not in seen:
                    seen.add(k); out.append(self.leaf[k[0]]['lines'][k[1]][k[2]][0])
        return ' '.join(out)

    def places(self, j1, j2):
        """(leaf, line) of the tokens j1..j2"""
        out = []
        for t in self.toks[j1:j2]:
            for p in [(t[1], t[2])] + ([(t[5], t[6])] if len(t) > 5 else []):
                if p not in out: out.append(p)
        return out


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


PH = ('<g>', '<lc>')


def anchors(A, B, i1, i2, j1, j2, k, cluster):
    ga = collections.Counter(tuple(A[i:i + k]) for i in range(i1, i2 - k + 1))
    gb = collections.Counter(tuple(B[j:j + k]) for j in range(j1, j2 - k + 1))
    pb = {tuple(B[j:j + k]): j for j in range(j1, j2 - k + 1)}
    pairs = [(i, pb[g]) for i in range(i1, i2 - k + 1) for g in [tuple(A[i:i + k])]
             if ga[g] == 1 and gb.get(g) == 1 and not any(x in PH for x in g) and sum(len(x) for x in g) >= 4 * k]
    ch = lis(pairs)
    if cluster:   # an anchor is kept where two others within 60 words stand on the same diagonal (within 8)
        ch = [(i, j) for n, (i, j) in enumerate(ch)
              if sum(1 for m in range(max(0, n - 12), min(len(ch), n + 13)) if m != n and abs(ch[m][0] - i) < 60 and abs((ch[m][0] - ch[m][1]) - (i - j)) < 8) >= 2]
    return ch


def align(A, B):
    """opcodes (tag, i1, i2, j1, j2) of A against B: anchors of 4 words found once in each, then of 3 and 2 words between them, then
    difflib in each stretch"""
    ch = anchors(A, B, 0, len(A), 0, len(B), 4, True)
    for k in (3, 2):
        new = []; prev = (-1, -1)
        for i, j in ch + [(len(A), len(B))]:
            if i - prev[0] > 2 * k and j - prev[1] > 2 * k:
                new += anchors(A, B, prev[0] + 1, i, prev[1] + 1, j, k, False)
            if i < len(A): new.append((i, j))
            prev = (i, j)
        ch = lis(sorted(set(new)))
    ops = []; pi, pj = 0, 0
    for i, j in ch + [(len(A), len(B))]:
        if i < pi or j < pj: continue
        sm = difflib.SequenceMatcher(None, A[pi:i], B[pj:j], autojunk=False)
        for tag, a1, a2, b1, b2 in sm.get_opcodes(): ops.append((tag, pi + a1, pi + a2, pj + b1, pj + b2))
        if i < len(A): ops.append(('equal', i, i + 1, j, j + 1))
        pi, pj = i + 1, j + 1
    # merge neighbouring equal ops
    out = []
    for o in ops:
        if o[1] == o[2] and o[3] == o[4]: continue
        if out and out[-1][0] == o[0] == 'equal' and out[-1][2] == o[1] and out[-1][4] == o[3]: out[-1] = ('equal', out[-1][1], o[2], out[-1][3], o[4])
        else: out.append(o)
    return out


def unmask(ops, idx, spans, n):
    """the ops of the tokens idx of A (the rest taken out: spans, [(a, b)]) against B, in the indices of A: a span is an op
    'addenda' of its own where it stood, with no tokens of B; an op that it parts is split, the tokens of B going with the first piece
    (equal: one by one)"""
    out = []; pend = sorted(map(tuple, spans))
    def flush(x, j):
        while pend and pend[0][0] < x: a, b = pend.pop(0); out.append(('addenda', a, b, j, j))
    for tag, a1, a2, b1, b2 in ops:
        if a1 == a2:
            flush(idx[a1] if a1 < len(idx) else n, b1); out.append((tag, idx[a1] if a1 < len(idx) else n, idx[a1] if a1 < len(idx) else n, b1, b2)); continue
        segs = []
        for k in range(a1, a2):
            if segs and idx[k] == segs[-1][1]: segs[-1][1] += 1; segs[-1][2] += 1
            else: segs.append([idx[k], idx[k] + 1, 1])
        j = b1
        for m, (s, e, c) in enumerate(segs):
            flush(s, j)
            if tag == 'equal': out.append(('equal', s, e, j, j + c)); j += c
            elif m == 0: out.append((tag, s, e, b1, b2)); j = b2
            else: out.append(('delete', s, e, j, j))
    flush(n + 1, ops[-1][4] if ops else 0)
    return out


def vocabulary():
    V = collections.Counter()
    for f in sorted(glob.glob(os.path.join(ROOT, 'editions', '*', 'text.json'))):
        try: T = json.load(open(f, encoding='utf-8'))
        except Exception: continue
        if T.get('edition') and json.load(open(os.path.join(os.path.dirname(f), 'edition.json'))).get('lang') != 'la': continue
        for u in T['units']:
            for t in [u.get('text', '')] + [n.get('text', '') for n in u.get('notes', [])]:
                V.update(fold(m.group()) for m in WORD.finditer(t) if not GREEK.search(m.group()))
    return V


# ---------- the kinds of a difference ----------
def skel(w):
    """a word in the spelling of neither print: ae, oe as e; y as i; ph as f; h dropped; k as c; qu as c; ti as ci; mpt as mt; xs as x;
    dq as cq (quidquam, quicquam); m as n before c, d, q, t; doubled letters single"""
    w = w.replace('ae', 'e').replace('oe', 'e').replace('y', 'i').replace('ph', 'f').replace('h', '').replace('k', 'c')
    w = w.replace('dqu', 'cqu').replace('qu', 'c').replace('ti', 'ci').replace('mpt', 'mt').replace('mpf', 'mf').replace('xf', 'x')
    w = re.sub(r'm(?=[cdt])', 'n', w)
    w = re.sub(r'^ad(?=[cfglnprt])', 'a', w)   # adfert, affert; adservari, asservari (s is f here)
    return re.sub(r'(.)\1+', r'\1', w)


def ops_of(a, b):
    """the differing stretches of a and b, from an edit-distance alignment (a substitution costs as one deletion): [(tag, i1, i2, j1, j2)]"""
    n, m = len(a), len(b)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + (0 if a[i - 1] == b[j - 1] else 1))
    i, j, steps = n, m, []
    while i or j:
        if i and j and D[i][j] == D[i - 1][j - 1] + (0 if a[i - 1] == b[j - 1] else 1):
            steps.append((i - 1, j - 1, a[i - 1] == b[j - 1])); i -= 1; j -= 1
        elif i and D[i][j] == D[i - 1][j] + 1: steps.append((i - 1, None, False)); i -= 1
        else: steps.append((None, j - 1, False)); j -= 1
    steps.reverse()
    out = []; ci, cj = 0, 0
    for x, y, same in steps:
        if same: ci, cj = x + 1, y + 1; continue
        if out and out[-1][2] == ci and out[-1][4] == cj:
            o = out[-1]; out[-1] = ('replace', o[1], ci + (x is not None), o[3], cj + (y is not None))
        else: out.append(('replace', ci, ci + (x is not None), cj, cj + (y is not None)))
        ci += x is not None; cj += y is not None
    return out


# usual confusions of this OCR (folded forms: s and f are one letter, f)
PAIRS = {('c', 'e'), ('e', 'c'), ('n', 'u'), ('u', 'n'), ('h', 'li'), ('li', 'h'), ('h', 'b'), ('b', 'h'), ('rn', 'm'), ('m', 'rn'),
         ('c', 't'), ('t', 'c'), ('i', 'l'), ('l', 'i'), ('e', 'o'), ('o', 'e'), ('r', 'n'), ('n', 'r'), ('i', 'r'), ('e', 'a'), ('a', 'e'),
         ('o', 'c'), ('c', 'o'), ('d', 'a'), ('a', 'd'), ('in', 'm'), ('m', 'in'), ('ni', 'm'), ('m', 'ni'), ('ii', 'u'), ('u', 'ii'),
         ('cl', 'd'), ('d', 'cl'), ('t', 'r'), ('r', 't'), ('o', 'a'), ('a', 'o'), ('u', 'a'), ('a', 'u'), ('c', 'r'), ('i', 't'),
         ('t', 'i'), ('n', 'ri'), ('ri', 'n'), ('u', 'll'), ('ll', 'u'), ('b', 'l'), ('l', 'b'), ('o', 'q'), ('q', 'o'), ('g', 'q'),
         ('q', 'g'), ('qu', 'pi'), ('q', 'p'), ('p', 'q'), ('u', 'y'), ('y', 'u'), ('n', 'a'), ('a', 'n'), ('e', 'i'), ('i', 'e'), ('o', 'u'), ('u', 'o'), ('m', 'n'), ('n', 'm'),
         ('h', 'k'), ('k', 'h'), ('d', 'cl'), ('i', ''), ('', 'i'), ('l', ''), ('', 'l'), ('', 'e'), ('c', ''), ('', 'c'), ('r', ''), ('', 'r')}
LONGS_TO = set('litjbr') | {''}
LIGS = {('ct', 'd'), ('ct', ''), ('ct', 'cl'), ('ct', 'a'), ('ct', 'c'), ('ct', 't'), ('ct', 'dt'), ('ct', 'ft'), ('ct', 'cf'), ('ct', 'ci'),
        ('ct', 'di'), ('ct', 'r'), ('ct', 'f'), ('ft', 'd'), ('ft', 'fl'), ('ft', 'll'), ('ft', 'il'), ('ft', 'lt'), ('ft', ''), ('ff', 'll'),
        ('ff', 'fl'), ('ff', 'lf'), ('ff', 'li'), ('ff', 'il'), ('ff', 'h'), ('fi', 'h'), ('fl', 'h'), ('ff', 'fi'), ('ff', 'if'), ('ff', ''),
        ('ff', 'lt'), ('ff', 'ii'), ('ff', 'lb'), ('ff', 'b'), ('fi', 'fl'), ('fi', 'li'), ('fi', 'ii'), ('fl', 'll'), ('ff', 'fT'), ('fp', 'lp'),
        ('fc', 'lc'), ('ft', 'fi'), ('ft', 'ff'), ('ft', 'f'), ('ft', 'fr'), ('ft', 'fc'), ('ft', 'li'), ('ft', 'fj'), ('ft', 'it'),
        ('fc', 'fi'), ('fc', 'fe'), ('fc', 'ic'), ('fc', 'c'), ('fi', 'fl'), ('fi', 'jt'), ('fi', 'ft'), ('fi', 'f'), ('ff', 'f'), ('ff', 'fl'),
        ('fp', 'p'), ('fp', 'jp'), ('fp', 'ip'), ('ct', 'cl'), ('ct', 'cr'), ('ct', 'tt'), ('ct', 'it'), ('ae', 'a'), ('ae', 'e'), ('ae', 'x'), ('ae', 'af'), ('ae', 'z'), ('ae', 'c'), ('ae', ''), ('ae', 'f'),
        ('ae', 'ac'), ('ae', 'ce'), ('ae', 'ff'), ('ae', 'fe'), ('cae', 'ex'), ('ae', 'af')}


AE_TO = {'', 'a', 'e', 'x', 'ae', 'af', 'c', 'z', 'f', 'fe', 'ce', 'ac', 'ff', 'as', 'oe'}   # not i, o, u: quae, qui, quo


def fold_ae(s):
    """as fold(), but æ and œ as one letter each (§, ¤): the OCR reads the 1640 æ as a, e, x, a: and others"""
    return fold(s.replace('æ', '§').replace('Æ', '§').replace('œ', '¤').replace('Œ', '¤'))


def typeface(a, b):
    """every difference of the letters of a (1724, folded by fold_ae or fold) and b (1640 OCR) is a long s read as l, i, t, j, b, r or
    lost, a ligature (ct, st, ss, si, sl) misread, or an æ or œ read as a, e, x ..."""
    ops = ops_of(a, b)
    if not ops: return False
    for tag, i1, i2, j1, j2 in ops:
        x, y = a[i1:i2], b[j1:j2]
        if x and set(x) == {'f'} and len(x) <= 2 and len(y) <= len(x) and all(c in LONGS_TO for c in y): continue
        if (x, y) in LIGS: continue
        if (a[i1 - 1:i2], b[j1 - 1:j2]) in LIGS and i1 > 0 and j1 > 0 or (a[i1:i2 + 1], b[j1:j2 + 1]) in LIGS: continue
        # a vowel with a stroke for m or n (quā, nullū, cognitionē)
        if x in ('m', 'n') and not y and i1 > 0 and a[i1 - 1] in 'aeiou' and (i2 == len(a) or a[i2] not in 'aeiou'): continue
        # -que and -bus as q; and b; at the end of a word
        if not y and i2 == len(a) and ((x == 'ue' and a[i1 - 1:i1] == 'q') or (x == 'uf' and a[i1 - 1:i1] == 'b')): continue
        # an accented vowel at the end of a word (verò, à, eâ): the OCR reads b, d, i, k, c or a figure
        if i2 == len(a) and j2 == len(b) and len(x) == 1 and x in 'aeiou' and y in ('b', 'd', 'i', 'k', 'c', 'e', 'a', 'o', 'u', ''): continue
        if ('§' in x or '¤' in x) and len(x) <= 2 and (x.replace('§', '').replace('¤', '') == '' or x.replace('§', '').replace('¤', '') in y) and (y in AE_TO or y.replace(x.replace('§', '').replace('¤', ''), '', 1) in AE_TO): continue
        return False
    return True


def ocr_like(a, b):
    ops = ops_of(a, b)
    return bool(ops) and len(ops) <= 2 and all((a[o[1]:o[2]], b[o[3]:o[4]]) in PAIRS or (a[o[1]:o[2]], b[o[3]:o[4]]) in LIGS for o in ops)


JUNK = re.compile(r'[^\w\-’\']')
HEADW = {'de', 'relig', 'religio', 'chrift', 'chriftian', 'liber', 'annotata', 'ad', 'librum', 'lib', 'pag', 'p', 'ead'}


def junk(o):
    core = re.sub(r'^[(\[„"“‘\']+|[.,;:!?)\]”’"\']+$', '', o)
    return bool(JUNK.search(core)) or bool(re.search(r'\d', core))


REF = {fold(w) for w in '''cap c lib l libro libri v vers verf vs tom pag p sect epist ep part num n art quaest q dist hom serm
    homil ibid idem c cc matth marc luc ioh joh joan ioan act actor rom cor corinth gal eph ephes phil philipp col coloss thess theff tim
    timoth tit hebr heb jac iac petr pet apoc gen genes exod ex lev levit num deut jos iof iud judic iudic ruth sam reg paral chron esdr
    neh nehem tob iudith esth job iob pf psal psalm prov eccl eccles cant sap sir eccli ecclus esa esai ifa ier jer ierem jerem thren
    bar ezech ez dan os ofe hos ioel joel am amos abd ion jon mich nah hab habac soph agg zach zachar mal malach mac macc maccab
    ad et in de ff seqq sequ sequentibus seq fin init capite capitis capita libro libris libri versu versibus versiculo tomo parte
    epistola epistolae homilia sermone sectione numero articulo quaestione dist distinctione capitibus capp'''.split()} - {'ad', 'et', 'in', 'de', 'ex', 'num', 'idem', 'os', 'am', 'part', 'ion', 'fin', 'init', 'bar', 'dan', 'cant', 'sap', 'tit'}
# (left out of REF: Latin words that are also abbreviations: a place where 1640 has or lacks "et", "in", "ex" is compared)


def word1(x, y, ox, oy, V, dot=False, dirty=False):
    """one 1724 word x and one OCR word y (folded), with their originals; dot: a stop follows the 1724 word; dirty: the OCR word has
    signs that are not letters"""
    if x == y: return 'same'
    if skel(x) == skel(y) or ('ae' in x and skel(x.replace('ae', 'a')) == skel(y)): return 'spelling'
    if min(len(x), len(y)) >= 2 and (x.startswith(y) or y.startswith(x)) and (dot or oy.rstrip().endswith('.')): return 'abbreviation'
    if len(y) == 1 and len(x) > 2 and x[0] == y and oy[:1].isupper(): return 'abbreviation'   # R. for Rabbi
    if oy.rstrip().endswith('.') and len(y) >= 2 and any(typeface(x[:n], y) for n in range(len(y), min(len(x), len(y) + 2) + 1)):
        return 'abbreviation'   # Ad. (Act. misread) for Actor
    if x.startswith('act') and re.match(r'(?i)[a-z]{0,3}\W*a[dq&c]', oy) and len(y) <= 5: return 'abbreviation'   # Act. (the ct ligature read d, &, Q)
    if typeface(fold_ae(ox), y) or typeface(x, y): return 'typeface'
    if dirty or junk(oy): return 'junk'
    if len(x) >= 2 and len(y) > len(x) + 1 and (y.endswith(x) or y.startswith(x)): return 'glued'
    if V.get(y, 0) < 3: return 'no word'
    if oy[:1].isupper() and ox[:1].islower() and x[:1] != y[:1]: return 'ocr letters'
    if ocr_like(x, y) and V.get(y, 0) * 30 < V.get(x, 0): return 'ocr letters'
    return 'read'


def pair_words(A, B):
    """[(i or None, j or None)]: the words of A and B paired in order by edit distance (a pair costs its share of differing letters, a
    word alone 0.8)"""
    n, m = len(A), len(B)
    def c(x, y): return sum(max(o[2] - o[1], o[4] - o[3]) for o in ops_of(x, y)) / max(len(x), len(y), 1)
    D = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = 0.8 * i
    for j in range(m + 1): D[0][j] = 0.8 * j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j] + 0.8, D[i][j - 1] + 0.8, D[i - 1][j - 1] + c(A[i - 1], B[j - 1]))
    i, j, out = n, m, []
    while i or j:
        if i and j and abs(D[i][j] - (D[i - 1][j - 1] + c(A[i - 1], B[j - 1]))) < 1e-9: out.append((i - 1, j - 1)); i -= 1; j -= 1
        elif i and abs(D[i][j] - (D[i - 1][j] + 0.8)) < 1e-9: out.append((i - 1, None)); i -= 1
        else: out.append((None, j - 1)); j -= 1
    return out[::-1]


def ref_tail(tt, wt, ot, ow, V):
    """the 1724 words are figures and references (chapter and verse) and then words that the OCR reads at its end, letter-spaced or
    whole ("XIII De": "xj m. D e"); the OCR words before are figures, references, scraps of letters or not words"""
    k = 0
    while k < len(tt) and (numeral(ot[k]) or tt[k] in REF): k += 1
    if k == 0: return False
    A = ''.join(tt[k:])
    if not A:
        return all(numeral(o) or f in REF or len(f) <= 2 or junk(o) or V.get(f, 0) < 3 for o, f in zip(ow, wt))
    B = ''.join(wt)
    if not (B.endswith(A) or (len(B) >= len(A) and skel(B[-len(A):]) == skel(A))): return False
    rest = B[:-len(A)]; got = ''
    for o, f in zip(ow, wt):   # the OCR tokens that make up the rest
        if len(got) >= len(rest): break
        got += f
        if not (numeral(o) or f in REF or len(f) <= 2 or junk(o) or V.get(f, 0) < 3 or f[:len(rest) - len(got) + len(f)] in REF): return False
    return True


def classify(tt, wt, ot, ow, V, titlew, dots=None, dirty=None):
    """tt, wt: the 1724 tokens and the 1640 OCR tokens (folded); ot, ow: their originals; titlew: the folded words of the headings near;
    dots: for each 1724 token, whether a stop follows it; dirty: for each OCR token, whether its word has signs that are not letters"""
    dots = dots or [False] * len(tt)
    dirty = dirty or [False] * len(wt)
    if '<lc>' in tt: return 'leclerc'
    if '<g>' in tt: return 'greek'
    if ''.join(tt) == ''.join(wt): return 'division'
    if all(numeral(x) for x in ot + ow): return 'numeral'
    if tt and all(numeral(o) for o in ot): return 'numeral'
    if all(numeral(o) or f in REF or len(f) == 1 for o, f in zip(ot + ow, tt + wt)): return 'reference'
    if tt and wt and ref_tail(tt, wt, ot, ow, V): return 'reference'
    if not tt:
        if all(w in HEADW or numeral(o) for w, o in zip(wt, ow)): return 'head'
        if len(wt) <= 9 and re.search(r'r\W*e\W*l\W*i\W*g', ''.join(wt)) and re.search(r'c\W*h\W*r', ''.join(wt)): return 'head'
        if all(w in titlew for w in wt): return 'margin'
        if all(len(w) <= 2 for w in wt): return 'letters'
        if any(dirty) or any(junk(o) for o in ow): return 'junk'
        return 'read' if all(V.get(w, 0) >= 3 for w in wt) else 'no word'
    if not wt: return 'read'
    a, b = ''.join(tt), ''.join(wt)
    if skel(a) == skel(b): return 'spelling'
    aa = ''.join(fold_ae(o) for o in ot if o not in PH)
    if typeface(a, b) or typeface(aa, b) or (len(tt) != len(wt) and ocr_like(a, b)): return 'typeface'
    if len(tt) == len(wt):
        ks = [word1(x, y, ox, oy, V, d, z) for x, y, ox, oy, d, z in zip(tt, wt, ot, ow, dots, dirty)]
        if 'read' in ks: return 'read'
        if all(k in ('same', 'typeface', 'spelling', 'abbreviation') for k in ks): return 'typeface' if 'typeface' in ks else sorted(k for k in ks if k != 'same')[0]
        return sorted(k for k in ks if k != 'same')[0]
    # words of unequal number: paired by an alignment of the words (the cost of a pair is the share of letters that differ), each pair
    # and each word left alone judged as above; the group is to be read only if one of them is
    pr = pair_words(tt, wt)
    ks = []
    for a1, b1 in pr:
        if a1 is not None and b1 is not None: ks.append(word1(tt[a1], wt[b1], ot[a1], ow[b1], V, dots[a1], dirty[b1]))
        elif a1 is not None: ks.append('numeral' if numeral(ot[a1]) or tt[a1] in REF else 'read')
        else: ks.append('numeral' if numeral(ow[b1]) or wt[b1] in REF else 'junk' if dirty[b1] or junk(ow[b1]) else 'letters' if len(wt[b1]) <= 2 else 'read' if V.get(wt[b1], 0) >= 3 else 'no word')
    # every 1724 word read (but for misread letters) and the OCR words left over not words: the OCR has more signs there, not words
    k1724 = [k for (a1, b1), k in zip(pr, ks) if a1 is not None]
    kmore = [k for (a1, b1), k in zip(pr, ks) if a1 is None]
    if k1724 and all(k in ('same', 'typeface', 'spelling', 'abbreviation', 'division') for k in k1724) and \
            all(k in ('junk', 'letters', 'no word', 'numeral') for k in kmore): return 'typeface'
    if 'read' not in ks: return sorted(k for k in ks if k != 'same')[0] if any(k != 'same' for k in ks) else 'same'
    if any(dirty) or any(junk(o) for o in ow): return 'junk'
    if any(V.get(w, 0) < 3 for w in wt): return 'no word'
    if all(w in titlew for w in wt if w not in tt): return 'margin'
    return 'read'


def units1724():
    T = json.load(open(TEXT, encoding='utf-8'))
    return [u for u in T['units'] if u['div'] in BOOKS and u['id'] != 'III.Add'], T


def lost_line(S, j):
    """True if the OCR tokens j-1 and j stand on lines of one leaf that are not next to each other, or on two leaves"""
    if j <= 0 or j >= len(S.toks): return True
    a, b = S.toks[j - 1], S.toks[j]
    la = (a[5], a[6]) if len(a) > 5 else (a[1], a[2])
    if la[0] != b[1]: return False if la[1] == len(S.leaf[la[0]]['lines']) - 1 and b[2] == 0 else True
    return b[2] - la[1] > 1


# ---------- the second OCR: Tesseract (English model) on the page images ----------
IMG = os.path.join(W, 'img')
TESS = os.path.join(W, 'tess')


def image(lf):
    fn = os.path.join(IMG, 'n%d.jpg' % lf)
    if not os.path.exists(fn) or os.path.getsize(fn) < 10000:
        import subprocess
        os.makedirs(IMG, exist_ok=True)
        subprocess.run(['curl', '-sfL', '--retry', '4', '-o', fn, 'https://archive.org/download/%s/page/n%d_w2000.jpg' % (ITEM, lf)], check=True)
    return fn


def tess_one(lf):
    import subprocess
    from PIL import Image
    out = os.path.join(TESS, 'n%d' % lf)
    if os.path.exists(out + '.tsv'): return lf
    im = Image.open(image(lf)).convert('L')
    sc = 0.6; tmp = out + '.png'
    im.resize((int(im.width * sc), int(im.height * sc))).save(tmp)
    subprocess.run(['tesseract', tmp, out, '-l', 'eng', '--psm', '6', '--dpi', '200', 'tsv'], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=dict(os.environ, OMP_THREAD_LIMIT='1'))
    os.remove(tmp)
    return lf


def tess_mode():
    """Tesseract 5 (English model, --psm 6) on each kept leaf, the image reduced to 0.6: work/ver24_1640/tess/n<leaf>.tsv"""
    from concurrent.futures import ProcessPoolExecutor
    os.makedirs(TESS, exist_ok=True)
    L = json.load(open(os.path.join(W, 'leaves.json')))
    todo = [r['leaf'] for r in L if r['kind'] != 'other' and r.get('dup') is None]
    if '--have' in sys.argv:   # only the leaves whose image is downloaded
        todo = [lf for lf in todo if os.path.exists(os.path.join(IMG, 'n%d.jpg' % lf)) and os.path.getsize(os.path.join(IMG, 'n%d.jpg' % lf)) > 10000]
    with ProcessPoolExecutor(4) as ex:
        for n, lf in enumerate(ex.map(tess_one, todo)):
            if n % 50 == 0: print(n, lf, flush=True)
    print('tesseract:', len(todo), 'leaves')


class StreamTess(Stream1640):
    """the words of Tesseract's reading, as Stream1640: inside the text block of the leaf (leaves.json) and between the first and the
    last body line of archive.org's OCR; boxes in the coordinates of the djvu.xml"""
    def __init__(self, kind):
        import csv
        from PIL import Image
        self.L = json.load(open(os.path.join(W, 'leaves.json')))
        self.toks = []; self.tl = {}
        carry = None
        add_y = addenda_y(self.L)
        for r in kept_leaves(self.L, kind):
            if not r['lines']: continue
            f = os.path.join(TESS, 'n%d.tsv' % r['leaf'])
            if not os.path.exists(f): continue
            sc = r['w'] / Image.open(image(r['leaf'])).width / 0.6
            x0, x1 = r['col']; lh = r['lh']
            top = min(b[1] for _, b in r['lines'][0]) - 0.6 * lh; bot = max(b[3] for _, b in r['lines'][-1]) + 0.6 * lh
            lines = collections.OrderedDict()
            for row in csv.DictReader(open(f, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
                if row['level'] != '5' or not (row['text'] or '').strip(): continue
                bx = [int(row['left']) * sc, int(row['top']) * sc, (int(row['left']) + int(row['width'])) * sc, (int(row['top']) + int(row['height'])) * sc]
                cy = (bx[1] + bx[3]) / 2
                if not (top <= cy <= bot) or bx[2] < x0 - 0.3 * lh or bx[0] > x1 + 0.2 * lh: continue
                lines.setdefault((row['block_num'], row['par_num'], row['line_num']), []).append([row['text'], [int(v) for v in bx]])
            ls = sorted(lines.values(), key=lambda l: sorted(b[1] for _, b in l)[len(l) // 2])
            ls = [l for l in ls if in_part(r, l, kind, add_y)]
            self.tl[r['leaf']] = ls
            for li, l in enumerate(ls):
                for wi, (w, b) in enumerate(l):
                    ms = list(WORD.finditer(w))
                    for mi, m in enumerate(ms):
                        last = wi == len(l) - 1 and mi == len(ms) - 1 and re.search(r'[-¬=]\W*$', w)
                        if carry is not None:
                            c = carry; carry = None
                            if (c[1], c[2]) != (r['leaf'], li):
                                self.toks.append((c[0] + fold(m.group()), c[1], c[2], c[3], c[4] + m.group(), r['leaf'], li, wi)); continue
                            self.toks.append(c)
                        tok = (fold(m.group()), r['leaf'], li, wi, m.group())
                        if last: carry = tok
                        else: self.toks.append(tok)
        if carry is not None: self.toks.append(carry)
        self.words = [t[0] for t in self.toks]
        self.leaf = {lf: {'lines': ls} for lf, ls in self.tl.items()}
        self.dirty = dirty_flags(self)


def word_map(ops, A, B, most=3600):
    """m[i]: the token of B that the token i of A is paired with, or None: the equal stretches of the alignment ops, and inside each
    replaced stretch the pairs of pair_words (none in a stretch of more than most pairs)"""
    m = [None] * len(A)
    for tag, i1, i2, j1, j2 in ops:
        if tag == 'equal':
            for k in range(i2 - i1): m[i1 + k] = j1 + k
        elif tag == 'replace' and (i2 - i1) * (j2 - j1) <= most:
            for x, y in pair_words(A[i1:i2], B[j1:j2]):
                if x is not None and y is not None and A[i1 + x] not in PH: m[i1 + x] = j1 + y
    return m


def reading_at(m, i1, i2, nb):
    """(e1, e2, j1, j2): the tokens of the other stream that stand for the 1724 tokens e1..e2, the least stretch about i1..i2 whose
    neighbours are paired (m from word_map; nb: the number of tokens of the other stream)"""
    e1 = i1
    while e1 > 0 and m[e1 - 1] is None and i1 - e1 < 12: e1 -= 1
    e2 = i2
    while e2 < len(m) and m[e2] is None and e2 - i2 < 12: e2 += 1
    jl = m[e1 - 1] if e1 > 0 else -1
    jr = m[e2] if e2 < len(m) else nb
    if jl is None or jr is None or jr < jl + 1: return None
    return e1, e2, jl + 1, jr


# ---------- what is done with a difference ----------
SUPPORT = {'same', 'division', 'typeface', 'spelling', 'abbreviation'}   # the OCR reads the 1724 words, but for the letters it misreads
NOT_COMPARED = {'numeral', 'reference', 'head', 'margin', 'leclerc', 'repeat'}


def verdict(d):
    """'leclerc', 'greek', 'not compared', 'agrees' (one OCR reads the 1724 words), 'confirmed' (both OCRs read one real word or
    words that differ from 1724), 'reader' (one OCR reads a real word, or loses one, and the other does not read 1724) or 'noise' (no
    OCR reads a real word that differs)"""
    k, tk = d['kind'], d.get('tk')
    if k in ('leclerc', 'greek', 'addenda'): return k
    if k in NOT_COMPARED: return 'not compared'
    if k in SUPPORT or tk in SUPPORT: return 'agrees'
    if k in ('read', 'lost line') or tk in ('read', 'lost line'):
        a = ''.join(d['aw']); t = ''.join(d.get('tw') or []); x = ''.join(fold(w) for w in WORD.findall(d['w1724']))
        if k == 'read' and tk == 'read' and d.get('tw') is not None and d['aw'] and (d['tw'] == d['aw'] or skel(t) == skel(a)) and not d.get('tess_at'):
            # both OCRs read the same real word: confirmed, unless it is one usual misreading of a letter of the 1724 word
            # (or a word rare in the Latin editions, or a piece of the 1724 word: the rest of it misread or on another line)
            if ocr_like(x, a) or len(ops_of(x, a)) == 1 and max(o[2] - o[1] + o[4] - o[3] for o in ops_of(x, a)) == 1: return 'reader'
            if d.get('rare') or any(x != y and (x.endswith(y) or x.startswith(y)) for y in d['aw']): return 'reader'
            return 'confirmed'
        # the two OCRs read other letters each, both near the 1724 word: the print is hard to read there, not different
        if a and t and a != t and not d.get('tess_at') and len(d['aw']) == len(d['tw']) == len(WORD.findall(d['w1724'])) and \
                all(sum(max(o[2] - o[1], o[4] - o[3]) for o in ops_of(fold(w), y)) <= 1 for w, y in zip(WORD.findall(d['w1724']), d['aw'])) and \
                all(sum(max(o[2] - o[1], o[4] - o[3]) for o in ops_of(fold(w), y)) <= 1 for w, y in zip(WORD.findall(d['w1724']), d['tw'])):
            return 'noise'
        return 'reader'
    return 'noise'


# ---------- the collation ----------
# the marks of doubt of the 1724 transcription that stand in Grotius's text and annotations (docs/OPEN_PROBLEMS.md: 16 marks in 16
# places; the one in In.5, Le Clerc's book, has no 1640 counterpart): (unit, part, offset of the mark's word, the mark)
MARKS = [('I.1', 't', 1870, '[tanquam?]'), ('I.2', 't', 336, '[potuit?]'), ('I.2', 'n1', 351, 'περι[?]εσῶσθαι'), ('I.7', 'n1', 455, '[?]φ'),
         ('I.16', 'n65', 188, 'σύρ[?]γγας'), ('I.16', 'n82', 314, 'Βαιτυλί[?]ν'), ('II.7', 'n0', 947, 'Re[?]urgent'),
         ('II.18', 'n23', 46, 'I[?]I.'), ('II.18', 'n35', 608, '[Germanorum?]'), ('II.19', 't', 1973, '[est?]'),
         ('III.12', 'n2', 84, '[Habet?]'), ('III.16', 'n23', 6, '[Hebræas?]'), ('IV.6', 'n1', 586, '[Hexaëmeron?]'),
         ('IV.9', 'n7', 1083, '[ἀδεξίβιν?]'), ('V.8', 'n4', 128, '[DCXIII?]')]
def collate_mode():
    U, T = units1724()
    V = vocabulary()
    titles = T['titles']
    out = {'stats': {}}
    order = [u['id'] for u in U]
    have_tess = os.path.isdir(TESS)
    for kind in ('text', 'note'):
        S = Stream1640(kind)
        R = StreamTess(kind) if have_tess else None

        def build(lcnotes=(), lctails={}):
            A = []; where = []   # 1724 tokens and their (unit, part, start, end, original, stop after)
            for u in U:
                parts = [('t', u['text'])] if kind == 'text' else [('n%d' % k, n['text']) for k, n in enumerate(u.get('notes', []))]
                for p, t in parts:
                    if (u['id'], p) in lcnotes:
                        A.append('<lc>'); where.append((u['id'], p, 0, len(t), t, False)); continue
                    tail = lctails.get((u['id'], p))
                    for tok, a, b, o in part_tokens(t, lc=(kind == 'note')):
                        if tail is not None and a >= tail:
                            if A[-1] == '<lc>' and where[-1][:2] == (u['id'], p): where[-1] = (u['id'], p, where[-1][2], b, t[where[-1][2]:b], False)
                            else: A.append('<lc>'); where.append((u['id'], p, a, b, t[a:b], False))
                            continue
                        A.append(tok); where.append((u['id'], p, a, b, o, t[b:b + 1] == '.'))
            return A, where
        A, where = build()
        ops = align(A, S.words)
        lcnotes, lctails = set(), {}
        if kind == 'note':
            # Le Clerc's notes (signed "Clericus" or "Idem") that 1640 does not have: those of which less than 0.35 of the words align;
            # in the others, the words after the last that aligns, from the start of the sentence that follows it, are his addition
            eqi = set()
            for tag, i1, i2, j1, j2 in ops:
                if tag == 'equal': eqi.update(range(i1, i2))
            byp = collections.defaultdict(list)
            for i, w in enumerate(where): byp[(w[0], w[1])].append(i)
            Ut = {u['id']: u for u in U}
            for (uid, p), idx in byp.items():
                t = Ut[uid]['notes'][int(p[1:])]['text']
                if not SIGNED.search(t): continue
                lat = [i for i in idx if A[i] not in PH]
                share = sum(i in eqi for i in lat) / max(1, len(lat))
                if share < 0.35: lcnotes.add((uid, p)); continue
                last = max([i for i in lat if i in eqi], default=None)
                if last is None: continue
                e = where[last][3]
                m = re.search(r'[.;:?!]\s+(?=[A-ZÆŒ\[])', t[e:])
                st = e + m.end() if m else e
                if len(WORD.findall(t[st:])) >= 2: lctails[(uid, p)] = st
            A, where = build(lcnotes, lctails)
            ops = align(A, S.words)
            out['stats']['leclerc notes'] = len(lcnotes); out['stats']['leclerc tails'] = len(lctails)
            out['leclerc'] = {'notes': sorted('%s %s' % k for k in lcnotes), 'tails': {'%s %s' % k: v for k, v in sorted(lctails.items())}}
        addm = {}
        if kind == 'note':
            # the Addenda of 1640 (leaves 614-616), which 1724 puts in the annotations: the 1724 tokens that a stretch of three or more
            # equal tokens of the Addenda covers
            AD = Stream1640('addenda')
            for tag, a1, a2, b1, b2 in align(A, AD.words):
                if tag == 'equal' and a2 - a1 >= 3:
                    for x in range(a2 - a1): addm[a1 + x] = b1 + x
            out['addenda'] = {'tokens': len(AD.words), 'equal': len(addm)}
            # the additions themselves: stretches of one note where the covered tokens stand at most 12 apart, six or more of them (the
            # tokens between are words the OCR of the Addenda misreads, and Greek); a stretch is taken out of the 1724 tokens before
            # the annotations are aligned again (else the alignment pairs the words of 1640 after the addition with words inside it),
            # and one that ends five tokens or fewer before the end of its sentence or note runs to that end
            spans = []
            for x in sorted(addm):
                if spans and x - spans[-1][1] <= 12 and where[x][:2] == where[spans[-1][0]][:2]: spans[-1][1] = x + 1; spans[-1][2] += 1
                else: spans.append([x, x + 1, 1])
            spans = [[a, b] for a, b, n in spans if n >= 6]
            for sp in spans:
                if where[sp[1] - 1][5]: continue
                for e in range(sp[1], sp[1] + 6):
                    if e == len(A) or where[e][:2] != where[sp[0]][:2]: sp[1] = e; break
                    if where[e][5]: sp[1] = e + 1; break
            out['addenda']['spans'] = [['%s %s' % tuple(where[a][:2]), where[a][2], where[b - 1][3]] for a, b in spans]
            if spans:
                masked = {x for a, b in spans for x in range(a, b)}
                idx = [x for x in range(len(A)) if x not in masked]
                ops = unmask(align([A[x] for x in idx], S.words), idx, spans, len(A))
                tops = unmask(align([A[x] for x in idx], R.words), idx, spans, len(A)) if R else None
            else: tops = align(A, R.words) if R else None
            addm = {x: y for x, y in addm.items() if not any(a <= x < b for a, b in spans)}
        else: tops = align(A, R.words) if R else None
        tm = word_map(tops, A, R.words) if R else None
        ops1 = []   # the 1724 tokens that the Addenda of 1640 cover: their own ops ('addenda'), cut out of the ops of the annotations
        for tag, i1, i2, j1, j2 in ops:
            if tag == 'equal' or i2 == i1 or not any(x in addm for x in range(i1, i2)): ops1.append((tag, i1, i2, j1, j2)); continue
            runs = []
            for x in range(i1, i2):
                c = x in addm
                if runs and runs[-1][0] == c: runs[-1][2] = x + 1
                else: runs.append([c, x, x + 1])
            free = [r for r in runs if not r[0]]
            big = max(free, key=lambda r: r[2] - r[1]) if free else None
            # the OCR tokens of the op go with the longest stretch the Addenda do not cover
            if big is None and j2 > j1: ops1.append(('insert', i1, i1, j1, j2))
            for c, a, b in runs:
                if c: ops1.append(('addenda', a, b, j1, j1))
                elif big is not None and (a, b) == (big[1], big[2]) and j2 > j1: ops1.append(('replace', a, b, j1, j2))
                else: ops1.append(('delete', a, b, j1, j1))
        ops = ops1
        ops2 = []   # a replacement of as many words on each side is split into single words
        for tag, i1, i2, j1, j2 in ops:
            if tag == 'replace' and i2 - i1 == j2 - j1 > 1 and not any(A[x] in PH for x in range(i1, i2)):
                ops2 += [('replace', i1 + k, i1 + k + 1, j1 + k, j1 + k + 1) for k in range(i2 - i1)]
            else: ops2.append((tag, i1, i2, j1, j2))
        eq = sum(i2 - i1 for tag, i1, i2, _, _ in ops2 if tag == 'equal')
        eq_add = sum(i2 - i1 for tag, i1, i2, _, _ in ops2 if tag == 'addenda')
        teq = sum(i2 - i1 for tag, i1, i2, _, _ in tops if tag == 'equal') if tops else 0
        st = {'1724 tokens': len(A), '1640 tokens (archive.org OCR)': len(S.words), 'equal (archive.org OCR)': eq,
              '1640 tokens (Tesseract)': len(R.words) if R else 0, 'equal (Tesseract)': teq}
        out['stats'][kind] = st
        print(kind, st)
        Ut = {u['id']: u for u in U}
        diffs = []
        for tag, i1, i2, j1, j2 in ops2:
            if tag == 'equal': continue
            ref = where[i1] if i1 < i2 else where[i1 - 1] if i1 > 0 else where[0]
            ui = order.index(ref[0])
            tw = set()
            for x in order[max(0, ui - 1):ui + 2] + [ref[0].split('.')[0]]: tw |= {fold(m) for m in WORD.findall(titles.get(x, ''))}
            tt = A[i1:i2]; wt = S.words[j1:j2]
            ot = [where[x][4] for x in range(i1, i2)]; ow = [S.toks[x][4] for x in range(j1, j2)]
            dots = [where[x][5] for x in range(i1, i2)]
            k = classify(tt, wt, ot, ow, V, tw, dots, S.dirty[j1:j2]) if tag != 'addenda' else 'addenda'
            if k == 'same': continue
            if tag == 'delete' and k == 'read':
                # 1724 words that 1640 has in the margin (a marginal summary that 1724 prints in the text), or that the OCR set in the
                # margin: most of them stand, or nearly (two letters off in a word of five or more), in the margin words of the leaf
                lv = sorted({p[0] for p in S.places(max(0, j1 - 1), j1 + 1)})
                mw = set()
                for lf in lv:
                    gs = sorted(S.leaf[lf]['margin'], key=lambda g: min(b[1] for _, b in g))
                    mt = re.sub(r'[-¬=]\W*\s+', '', ' '.join(w for g in gs for w, _ in g) + ' ' + ' '.join(S.leaf[lf]['drop']))
                    mw |= {fold(m) for m in WORD.findall(mt)}
                def near_m(x):
                    if x in mw: return True
                    return len(x) >= 5 and any(abs(len(y) - len(x)) <= 2 and sum(max(o[2] - o[1], o[4] - o[3]) for o in ops_of(x, y)) <= 2 for y in mw)
                if sum(near_m(x) for x in tt) >= max(1, len(tt) * 0.6): k = 'margin'
            if tag == 'insert' and len(wt) == 1 and ((i1 < len(A) and A[i1] == wt[0]) or (i1 > 0 and A[i1 - 1] == wt[0])): k = 'repeat'
            if k == 'read' and tag == 'delete' and lost_line(S, j1): k = 'lost line'
            at = [where[i1][2], where[i2 - 1][3]] if i2 > i1 else [where[i1 - 1][3]] * 2 if i1 > 0 else [0, 0]
            lem = False
            if kind == 'note' and k not in ('leclerc', 'greek'):
                nt = Ut[ref[0]]['notes'][int(ref[1][1:])]['text']; le = nt.find(']')
                lem = 0 <= le < 300 and at[0] <= le and (i1 == i2 or where[i1][:2] == ref[:2])
            d = {'tag': tag, 'i': [i1, i2], 'j': [j1, j2], 'unit': ref[0], 'part': ref[1],
                 'w1724': ' '.join(ot), 'w1640': S.original(j1, j2), 'kind': k, 'at': at,
                 'leaves': sorted({p[0] for p in S.places(j1, j2)}) if j2 > j1 else sorted({p[0] for p in S.places(max(0, j1 - 1), j1 + 1)})}
            if lem: d['lemma'] = True
            if any(V.get(w, 0) < 10 for w in wt): d['rare'] = True
            if len({(where[x][0], where[x][1]) for x in range(i1, i2)}) > 1: d['parts'] = sorted({'%s %s' % (where[x][0], where[x][1]) for x in range(i1, i2)})
            if tm is not None and k not in ('leclerc', 'greek'):
                r = reading_at(tm, i1, i2, len(R.words))
                if r is None: d['tk'] = 'unaligned'
                else:
                    e1, e2, tj1, tj2 = r
                    et = A[e1:e2]; eo = [where[x][4] for x in range(e1, e2)]
                    d['tess'] = R.original(tj1, tj2)
                    if (e1, e2) != (i1, i2): d['tess_at'] = ' '.join(eo)
                    tk = classify(et, R.words[tj1:tj2], eo, [R.toks[x][4] for x in range(tj1, tj2)], V, tw, [where[x][5] for x in range(e1, e2)], R.dirty[tj1:tj2])
                    if tj1 == tj2 and e2 > e1 and j2 > j1: tk = 'missing'   # Tesseract skips words that the other OCR has
                    elif tk == 'read' and tj1 == tj2 and lost_line(R, tj1): tk = 'lost line'
                    d['tk'] = tk
                    d['tw'] = R.words[tj1:tj2]
            d['aw'] = wt
            diffs.append(d)
        out[kind] = diffs
        # the 1640 tokens of each mark of doubt of Grotius's text and annotations (for round 1: what 1640 reads there)
        am = word_map(ops2, A, S.words)
        for (uid, p, off, mk) in MARKS:
            if (kind == 'text') != (p == 't'): continue
            cand = [x for x, w in enumerate(where) if w[0] == uid and w[1] == p and w[3] > off]
            if not cand: continue
            x = cand[0]
            r = reading_at(am, x, x + 1, len(S.words))
            out.setdefault('marks', []).append({'unit': uid, 'part': p, 'off': off, 'mark': mk, 'i': x, 'token': A[x],
                                                'j': [r[2], r[3]] if r else None, 'ext': [r[0], r[1]] if r else None})
        c = collections.Counter(d['kind'] for d in diffs)
        print(' ', dict(sorted(c.items())))
        if tm is not None:
            c2 = collections.Counter((d['kind'], d.get('tk')) for d in diffs if 'tk' in d)
            print('  with Tesseract:', dict(sorted(c2.items(), key=lambda kv: -kv[1])[:40]))
            c3 = collections.Counter(verdict(d) for d in diffs)
            print('  verdicts:', dict(sorted(c3.items())))
    json.dump(out, open(os.path.join(W, 'collate.json'), 'w'), ensure_ascii=False, indent=0)


# ---------- round 1 of the readers (work/ver24_1640/round1/) ----------
RD = os.path.join(W, 'round1')
PROMPT_READ = os.path.join(ROOT, 'tools', 'transcription', 'READ_1640_PROMPT_VER.md')
PROMPT_GREEK = os.path.join(ROOT, 'tools', 'transcription', 'GREEK_1640_PROMPT_VER.md')
PROMPT_GLOSS = os.path.join(ROOT, 'tools', 'transcription', 'GLOSS_PROMPT_VER.md')
PER = 25          # crops a reader of the Latin places (Claude Sonnet)
PER_GREEK = 13    # crops a reader of the Greek (Claude Opus)
CONTROLS = (40, 20)   # places the script takes for noise, and for agreement of one OCR with 1724, read as a check of the sorting


def crop(S, spans, maxw=1400):
    """[(label, PIL image)]: the lines lo..hi of each leaf (spans: [(leaf, lo, hi)]), the width of the text block"""
    from PIL import Image
    out = []
    for lf, lo, hi in spans:
        r = S.leaf[lf]; ls = r['lines'][lo:hi + 1]
        if not ls: continue
        lh = r.get('lh') or 50
        x0 = min([r['col'][0]] + [l[0][1][0] for l in r['lines'] if l]) - 1.0 * lh   # the leftmost line start of the leaf
        x1 = max([r['col'][1]] + [b[2] for l in ls for _, b in l]) + 0.8 * lh
        y0 = min(b[1] for _, b in ls[0]) - 0.5 * lh; y1 = max(b[3] for _, b in ls[-1]) + 0.4 * lh
        im = Image.open(image(lf)); f = im.width / r['w']
        c = im.crop((max(0, int(x0 * f)), max(0, int(y0 * f)), min(im.width, int(x1 * f)), min(im.height, int(y1 * f)))).convert('L')
        if c.width > maxw: c = c.resize((maxw, int(c.height * maxw / c.width)))
        out.append(('1640   leaf %d   lines %d-%d' % (lf, lo + 1, hi + 1), c))
    return out


def spans_of(S, j1, j2, ctx=3, most=9, pad=1):
    """the lines of the tokens j1-ctx .. j2+ctx, per leaf, and pad lines above and below on the leaf, at most `most` lines in all
    (the first ones)"""
    lo = max(0, j1 - ctx); hi = min(len(S.toks), max(j2, j1 + 1) + ctx)
    by = collections.OrderedDict()
    for lf, li in S.places(lo, hi): by.setdefault(lf, []).append(li)
    out = []; left = most
    keys = list(by)
    for n, lf in enumerate(keys):
        if left <= 0: break
        lis = by[lf]; nl = len(S.leaf[lf]['lines'])
        a = max(0, min(lis) - (pad if n == 0 else 0)); b = min(nl - 1, max(lis) + (pad if n == len(keys) - 1 else 0))
        b = min(b, a + left - 1)
        out.append((lf, a, b)); left -= b - a + 1
    return out


def context(t, a, b, n=6):
    """the n words of t before a and after b"""
    pre = t[:a].split(); post = t[b:].split()
    return ' '.join(pre[-n:]), t[a:b].strip(), ' '.join(post[:n])


def round1_mode():
    import random
    from mil_collate import stack
    C = json.load(open(os.path.join(W, 'collate.json'), encoding='utf-8'))
    T = json.load(open(TEXT, encoding='utf-8')); U = {u['id']: u for u in T['units']}
    for d in ('img', 'in', 'out', 'gin', 'gout'): os.makedirs(os.path.join(RD, d), exist_ok=True)
    def part_text(uid, p): return U[uid]['text'] if p == 't' else U[uid]['notes'][int(p[1:])]['text']
    S = {'text': Stream1640('text'), 'note': Stream1640('note')}
    # the Latin places: the readers' places, merged where two stand within two tokens in one part, and the controls
    places = []
    rng = random.Random(1640)
    for kind in ('text', 'note'):
        D = [d for d in C[kind] if 'parts' not in d]
        rd = [d for d in D if verdict(d) == 'reader']
        merged = []
        for d in rd:
            if merged and merged[-1]['unit'] == d['unit'] and merged[-1]['part'] == d['part'] and d['i'][0] - merged[-1]['i'][1] <= 2 \
                    and d['j'][0] - merged[-1]['j'][1] <= 4:
                m = merged[-1]; m['i'][1] = d['i'][1]; m['j'][1] = max(m['j'][1], d['j'][1]); m['at'][1] = max(m['at'][1], d['at'][1]); m['n'] += 1
            else: merged.append(dict(d, i=list(d['i']), j=list(d['j']), at=list(d['at']), n=1, why='reader'))
        places += [dict(m, kindp=kind) for m in merged]
        for name, n in zip(('noise', 'agrees'), CONTROLS):
            pool = [d for d in D if verdict(d) == name and d['tag'] != 'insert' and d['kind'] not in ('division',)]
            for d in rng.sample(pool, n // 2):
                places.append(dict(d, i=list(d['i']), j=list(d['j']), at=list(d['at']), n=1, why='control ' + name, kindp=kind))
    # the marks of doubt in Latin words, and "præcipuæ" in the Analysis (1640: the Anacephalaeosis, leaf 13)
    for m in C['marks']:
        if m['token'] in PH or m['j'] is None: continue
        t = part_text(m['unit'], m['part'])
        e = m['off'] + len(re.match(r'\S+', t[m['off']:]).group())
        places.append({'unit': m['unit'], 'part': m['part'], 'at': [m['off'], e], 'j': m['j'], 'why': 'mark ' + m['mark'],
                       'kindp': 'text' if m['part'] == 't' else 'note', 'tag': 'mark'})
    for n, c in enumerate(places): c['key'] = 'p%04d' % n
    items = []
    for c in places:
        t = part_text(c['unit'], c['part'])
        before, words, after = context(t, c['at'][0], c['at'][1])
        Sk = S[c['kindp']]
        sp = spans_of(Sk, c['j'][0], c['j'][1])
        fn = os.path.join(RD, 'img', c['key'] + '.jpg')
        stack(crop(Sk, sp), fn)
        c['spans'] = sp; c['image'] = fn
        items.append({'key': c['key'], 'unit': c['unit'], 'where': 'text' if c['part'] == 't' else 'annotation', 'image': fn,
                      'before': before, 'words': words, 'after': after})
    # "præcipuæ": the OCR of leaf 13 cannot be read; the crop is the foot of the leaf (Book IV, XI-XII)
    X = read_xml(); P = X[13]
    from PIL import Image
    im = Image.open(image(13)); f = im.width / P['w']
    ys = [b for l in P['lines'] for _, b in l if re.search(r'Chr\.fi|rthgionis|Pagan|repcriri|Afficit', ' '.join(w for w, _ in l))]
    y0 = min(b[1] for b in ys) - 120; y1 = max(b[3] for b in ys) + 40
    fn = os.path.join(RD, 'img', 'p_anal.jpg')
    stack([('1640   leaf 13 (Anacephalaeosis, Book IV, XII)', im.crop((0, int(y0 * f), im.width, int(y1 * f))).convert('L'))], fn)
    t = U['Anal']['text']; k = t.find('præcipuæ')
    before, words, after = context(t, k, k + len('præcipuæ'))
    places.append({'key': 'p_anal', 'unit': 'Anal', 'part': 't', 'at': [k, k + len('præcipuæ')], 'why': 'præcipuæ', 'image': fn,
                   'spans': [(13, None, None)]})
    items.append({'key': 'p_anal', 'unit': 'Anal (1640: Anacephalaeosis)', 'where': 'text', 'image': fn, 'before': before, 'words': words, 'after': after})
    print('Latin places', len(items), collections.Counter(c['why'].split()[0] if not c['why'].startswith('control') else c['why'] for c in places))
    jobs = []
    nb = -(-len(items) // PER); per = -(-len(items) // nb)   # batches of even size, at most PER
    for b in range(0, len(items), per):
        n = b // per
        fin = os.path.join(RD, 'in', 'r%02d.json' % n); fout = os.path.join(RD, 'out', 'r%02d.json' % n)
        json.dump({'items': items[b:b + per]}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'VER24 1640 r%02d: Grotius, De veritate, Paris 1640 against the 1724 text, Latin places, %d crops' % (n, len(items[b:b + per])),
                     'model': 'Claude Sonnet', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (PROMPT_READ, fin, fout)})
    # the Greek pilot (Claude Opus): the four marks in Greek words and a sample of the Greek of the annotations, on crops of the 1640
    # lines between the Latin words that align (at most 10 lines)
    G = [d for d in C['note'] if d['kind'] == 'greek' and d['tag'] == 'replace' and 'parts' not in d]
    Sn = S['note']
    def nlines(d): return len(Sn.places(d['j'][0], d['j'][1]))
    pool = [d for d in G if 2 <= nlines(d) <= 10]
    gp = []
    for m in C['marks']:
        if m['token'] != '<g>' or m['j'] is None: continue
        d = [x for x in G if x['unit'] == m['unit'] and x['part'] == m['part'] and x['at'][0] <= m['off'] < x['at'][1] + 2]
        if d: gp.append(dict(d[0], why='mark ' + m['mark']))
    gp += [dict(d, why='sample') for d in rng.sample([d for d in pool if not any(g['i'] == d['i'] for g in gp)], 2 * PER_GREEK - len(gp))]
    gitems = []
    marks = {(m['unit'], m['part']): m for m in C['marks'] if m['token'] == '<g>'}
    for n, d in enumerate(gp):
        d['key'] = 'g%03d' % n
        t = part_text(d['unit'], d['part'])
        before, words, after = context(t, d['at'][0], d['at'][1], 5)
        sp = spans_of(Sn, d['j'][0], d['j'][1], ctx=1, most=12, pad=0)
        m = marks.get((d['unit'], d['part']))
        if d['why'].startswith('mark') and m and len(Sn.places(d['j'][0], d['j'][1])) > 10:
            # a long passage: the 1724 words about the mark (28 on each side) and the 1640 lines where the mark should stand, by its
            # place in the passage
            ws = list(re.finditer(r'\S+', t[d['at'][0]:d['at'][1]]))
            k = max(x for x, w in enumerate(ws) if d['at'][0] + w.start() <= m['off'])
            a, b = max(0, k - 28), min(len(ws), k + 29)
            before = ' '.join(w.group() for w in ws[max(0, a - 5):a]) or before
            after = ' '.join(w.group() for w in ws[b:b + 5]) or after
            words = ' '.join(w.group() for w in ws[a:b])
            L = Sn.places(d['j'][0], d['j'][1]); c = round(k / max(1, len(ws)) * (len(L) - 1))
            sel = L[max(0, c - 6):c + 7]
            sp = [(lf, min(li for f, li in sel if f == lf), max(li for f, li in sel if f == lf)) for lf in dict.fromkeys(f for f, _ in sel)]
        fn = os.path.join(RD, 'img', d['key'] + '.jpg')
        stack(crop(Sn, sp), fn)
        d['spans'] = sp; d['image'] = fn
        gitems.append({'key': d['key'], 'unit': d['unit'], 'where': 'annotation', 'image': fn, 'before': before, 'greek': words, 'after': after})
    for b in range(0, len(gitems), PER_GREEK):
        n = b // PER_GREEK
        fin = os.path.join(RD, 'gin', 'g%02d.json' % n); fout = os.path.join(RD, 'gout', 'g%02d.json' % n)
        json.dump({'items': gitems[b:b + PER_GREEK]}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'VER24 1640 g%02d: Grotius, De veritate, the Greek of the annotations, Paris 1640 against 1724, pilot, %d crops' % (n, len(gitems[b:b + PER_GREEK])),
                     'model': 'Claude Opus', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (PROMPT_GREEK, fin, fout)})
    # the Greek runs that the present text joins (the old marks of doubt cut them): new translations (Claude Sonnet)
    gl = gloss_runs()
    if gl:
        gd = os.path.join(RD, 'gloss'); os.makedirs(os.path.join(gd, 'in'), exist_ok=True); os.makedirs(os.path.join(gd, 'out'), exist_ok=True)
        txt = ['RUN %s | %s %s\nBEFORE: ...%s\nGREEK: %s\nAFTER: %s...\n' % (r['id'], r['unit'], 'text' if r['part'] == 't' else 'note', r['before'], r['text'], r['after']) for r in gl]
        open(os.path.join(gd, 'in', 'g000.txt'), 'w', encoding='utf-8').write('\n'.join(txt))
        json.dump(gl, open(os.path.join(gd, 'in', 'g000.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        jobs.append({'task': 'VER24 glosses: Grotius, De veritate, %d Greek runs that the present text joins, new English translations' % len(gl),
                     'model': 'Claude Sonnet', 'prompt': 'Read %s and follow it. Batch: input file %s, output file %s.' % (
                         PROMPT_GLOSS, os.path.join(gd, 'in', 'g000.txt'), os.path.join(gd, 'out', 'g000.json'))})
    json.dump({'places': places, 'greek': gp, 'gloss': gl}, open(os.path.join(RD, 'places.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    jf = os.path.join(WORK, 'open_problems', 'readers', 'ver24_1640_round1.json')
    json.dump(jobs, open(jf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(jf, collections.Counter(j['model'] for j in jobs), 'Greek crops', len(gitems), 'gloss runs', len(gl))


def gloss_runs():
    """the runs of Greek of tools/transcription/jbp_gloss.py (three Greek letters or more) in the present text that do not stand as
    one gloss of layers/glosses.json: those that join two or more glosses (the old marks of doubt cut them), or have new bounds"""
    import subprocess
    gd = os.path.join(W, 'gloss_all')
    subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'transcription', 'jbp_gloss.py'), 'batches', gd, '--ed', ED],
                   check=True, stdout=subprocess.DEVNULL)
    L = json.load(open(os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json'), encoding='utf-8'))
    by = collections.defaultdict(list)
    for g in L['items']:
        for p, a, b in g['at']: by[(g['unit'], p)].append((a, b, g['id']))
    out = []
    for f in sorted(glob.glob(os.path.join(gd, 'in', 'g*.json'))):
        for r in json.load(open(f, encoding='utf-8')):
            a, b = r['at']; cov = [x for x in by[(r['unit'], r['part'])] if x[0] < b and x[1] > a]
            if len(cov) == 1 and cov[0][:2] == (a, b): continue
            r['old'] = [x[2] for x in cov]; out.append(r)
    return out


# ---------- round 1 read: quality control (work/ver24_1640/round1/qc.json) ----------
CUT = re.compile(r'(?i)not in (the )?image|not in (the )?crop|cut|beyond|edge|not shown|not seen|not visible|above the crop|below the crop|'
                 r'(previous|preceding|next) page|outside|crop (ends|starts|goes)|lies above|ends at|is above|is below|before the crop|'
                 r'at the (clipped )?top|top of (the )?page')


def reading_tokens(reads):
    """the folded words of a reader's stretch: a word divided at a line end joined ("pa-|rum"), [Greek] as one token "<g>",
    a word with an unread letter ([?]) as "?"+its letters"""
    t = re.sub(r'(?<=[^\W\d_])(?:-\s*\||\|\s*-)\s*(?=[^\W\d_])', '', reads).replace('|', ' ')   # pa-|rum; a line end between words is a space
    t = t.replace('[Greek]', ' GREEKRUN ')
    out = []
    for w in t.split():
        if w == 'GREEKRUN': out.append('<g>'); continue
        if '[?' in w: out.append('?' + ''.join(fold(m) for m in WORD.findall(w.replace('[?]', '')))); continue
        out += [fold(m) for m in WORD.findall(w)]
    return out


def text_tokens(t):
    t = RUN.sub(' GREEKRUN ', t)
    out = []
    for w in t.split():
        if 'GREEKRUN' in w: out.append('<g>'); continue
        out += [fold(m) for m in WORD.findall(w)]
    return out


def compare_reading(item, reads):
    """('missing' | 'same' | 'spelling' | 'differ', [(1724 words, 1640 words, at the place: bool)]): the reader's stretch against
    before + words + after; spelling: only differences of spelling (skel), abbreviation, figures or unread letters"""
    R = reading_tokens(reads or '')
    B, M, A = (text_tokens(item[k]) for k in ('before', 'words', 'after'))
    E = B + M + A
    if not R or not E: return 'missing', []
    sim = lambda a, b: difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() >= 0.6
    if not (sim(R[0], E[0]) or sim(R[0], E[min(1, len(E) - 1)])) or not (sim(R[-1], E[-1]) or sim(R[-1], E[max(0, len(E) - 2)])):
        return 'missing', []
    nb, nm = len(B), len(M)
    diffs = []; kind = 'same'
    def k1(x, y):
        """the kind of a difference of words x (1724) and y (1640)"""
        if ''.join(x) == ''.join(y) or skel(''.join(x)) == skel(''.join(y)): return 'spelling'
        if any(w.startswith('?') for w in y) or all(numeral(w) or w in REF for w in x + y): return 'spelling'
        if any(w == '<g>' or not re.fullmatch(r'[a-z]+', w) for w in x + y): return 'greek'
        if len(x) == len(y) == 1 and min(len(x[0]), len(y[0])) >= 2 and (x[0].startswith(y[0]) or y[0].startswith(x[0])) and \
                (x[0] in REF or y[0] in REF): return 'spelling'
        if x and y:   # word by word: a pair differs only in spelling; a word alone is a difference
            ks = []
            for a1, b1 in pair_words(x, y):
                if a1 is None or b1 is None: ks.append('differ'); continue
                ks.append(k1([x[a1]], [y[b1]]) if x[a1] != y[b1] and (len(x) > 1 or len(y) > 1) else 'spelling' if x[a1] == y[b1] or skel(x[a1]) == skel(y[b1]) else 'differ')
            return 'differ' if 'differ' in ks else 'spelling'
        return 'differ'
    ops = difflib.SequenceMatcher(None, E, R, autojunk=False).get_opcodes()
    for n, (tag, e1, e2, r1, r2) in enumerate(ops):
        if tag == 'equal': continue
        x, y = E[e1:e2], R[r1:r2]
        at = (e1 < nb + nm and e2 > nb) or (e1 == e2 and nb <= e1 <= nb + nm) or (nm == 0 and e1 <= nb <= e2)
        # words of the context at either end that the reader did not copy (beyond the crop): not a difference
        if not at and (n == 0 or n == len(ops) - 1) and (not y or (len(y) < len(x) and all(w in x for w in y))): k = 'edge'
        else: k = k1(x, y)
        diffs.append((' '.join(x), ' '.join(y), at, k))
        if k == 'differ': kind = 'differ'
        elif kind == 'same' and k in ('spelling', 'greek'): kind = 'spelling'
    return kind, diffs


def qc_mode():
    P = json.load(open(os.path.join(RD, 'places.json'), encoding='utf-8'))
    I = {x['key']: x for f in sorted(glob.glob(os.path.join(RD, 'in', 'r*.json'))) for x in json.load(open(f, encoding='utf-8'))['items']}
    R = {x['key']: x for f in sorted(glob.glob(os.path.join(RD, 'out', 'r*.json'))) for x in json.load(open(f, encoding='utf-8'))['readings']}
    out = {}
    for c in P['places']:
        k = c['key']; x = R.get(k, {}); it = I[k]
        kind, diffs = compare_reading(it, x.get('reads', ''))
        cut = bool(CUT.search(x.get('note', ''))) or kind == 'missing' or not x.get('reads')
        out[k] = {'why': c['why'], 'unit': c['unit'], 'part': c['part'], 'same': x.get('same', ''), 'script': kind, 'diffs': diffs,
                  'cut': cut, 'note': x.get('note', '')}
    json.dump(out, open(os.path.join(RD, 'qc.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    c = collections.Counter((v['same'], v['script']) for v in out.values())
    print('reader / script:', dict(sorted(c.items())))
    print('cut or not in the image:', sum(v['cut'] for v in out.values()))
    for name in ('control noise', 'control agrees'):
        v = [x for x in out.values() if x['why'] == name]
        print(name, len(v), collections.Counter((x['same'], x['script']) for x in v))
    # the Greek pilot
    G = {d['key']: d for d in P['greek']}
    st = collections.Counter(); words = 0
    for f in sorted(glob.glob(os.path.join(RD, 'gout', 'g*.json'))):
        for x in json.load(open(f, encoding='utf-8'))['readings']:
            for dd in x.get('diffs', []):
                a, b = dd.get('w1724', ''), dd.get('w1640', '')
                fa, fb = (greek_fold(z) for z in (a, b))
                if not GREEK.search(a + b): st['Latin'] += 1
                elif fa == fb: st['accent or breathing only'] += 1
                else: st['word-level'] += 1
    print('Greek pilot differences:', dict(st))


def greek_fold(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(ch for ch in s if not unicodedata.combining(ch)).lower().replace('ς', 'σ')
    return re.sub(r'[^\w]', '', s)


# ---------- round 2 (Claude Opus): readings of the places round 1 did not read, a check of a third of round 1, a sample of the Greek ----------
RD2 = os.path.join(W, 'round2')
PROMPT_CHECK = os.path.join(ROOT, 'tools', 'transcription', 'CHECK_1640_PROMPT_VER.md')
PER2 = 20         # crops a reader of the Latin (Claude Opus)
GREEK_LINES = 10  # the most 1640 lines of one Greek place: a longer passage is cut into places of this size or less
PILOT_COST = None  # set by round2_mode from the transcripts (see greek_cost)
# the Greek passages that 1724 moves to its end ("Loca", the units Loca.1-8) stand in 1640 in the annotations: the ops of the 1640 OCR
# that hold them, by the first leaf of the op
LOCA_OPS = {259: 'Loca.1', 467: 'Loca.2', 469: 'Loca.3', 470: 'Loca.3', 475: 'Loca.4', 478: 'Loca.5', 483: 'Loca.6', 486: 'Loca.7',
            488: 'Loca.7', 490: 'Loca.8'}


def spans2(S, j1, j2, ctx=8, pad=1, most=16):
    """the lines of the tokens j1-ctx .. j2+ctx, per leaf, with pad lines above and below; at most `most` lines, the lines of the
    context cut first, never those of j1..j2"""
    core = set(S.places(j1, max(j2, j1 + 1)))
    full = S.places(max(0, j1 - ctx), min(len(S.toks), max(j2, j1 + 1) + ctx))
    while len(full) > most:
        if full[0] not in core: full = full[1:]
        elif full[-1] not in core: full = full[:-1]
        else: break
        if len(full) > most and full[-1] not in core: full = full[:-1]
    by = collections.OrderedDict()
    for lf, li in full: by.setdefault(lf, []).append(li)
    keys = list(by); out = []
    for n, lf in enumerate(keys):
        nl = len(S.leaf[lf]['lines'])
        a = max(0, min(by[lf]) - (pad if n == 0 else 0)); b = min(nl - 1, max(by[lf]) + (pad if n == len(keys) - 1 else 0))
        out.append((lf, a, b))
    return out


def crop2(S, spans, maxw=1500):
    """as crop, wider: from two line heights left of the text block (or of its leftmost line) to more than one right of it"""
    from PIL import Image
    out = []
    for lf, lo, hi in spans:
        r = S.leaf[lf]; ls = r['lines'][lo:hi + 1]
        if not ls: continue
        lh = r.get('lh') or 50
        x0 = min([r['col'][0]] + [l[0][1][0] for l in r['lines'] if l]) - 2.0 * lh
        x1 = max([r['col'][1]] + [b[2] for l in ls for _, b in l]) + 1.2 * lh
        y0 = min(b[1] for _, b in ls[0]) - 0.6 * lh; y1 = max(b[3] for _, b in ls[-1]) + 0.5 * lh
        im = Image.open(image(lf)); f = im.width / r['w']
        c = im.crop((max(0, int(x0 * f)), max(0, int(y0 * f)), min(im.width, int(x1 * f)), min(im.height, int(y1 * f)))).convert('L')
        if c.width > maxw: c = c.resize((maxw, int(c.height * maxw / c.width)))
        out.append(('1640   leaf %d   lines %d-%d' % (lf, lo + 1, hi + 1), c))
    return out


def merged_places(C):
    """the readers' places of the collation, merged where two stand within two tokens in one part (as round 1)"""
    places = []
    for kind in ('text', 'note'):
        merged = []
        for d in [d for d in C[kind] if 'parts' not in d and verdict(d) == 'reader']:
            if merged and merged[-1]['unit'] == d['unit'] and merged[-1]['part'] == d['part'] and d['i'][0] - merged[-1]['i'][1] <= 2 \
                    and d['j'][0] - merged[-1]['j'][1] <= 4:
                m = merged[-1]; m['i'][1] = d['i'][1]; m['j'][1] = max(m['j'][1], d['j'][1]); m['at'][1] = max(m['at'][1], d['at'][1]); m['n'] += 1
            else: merged.append(dict(d, i=list(d['i']), j=list(d['j']), at=list(d['at']), n=1, why='reader'))
        places += [dict(m, kindp=kind) for m in merged]
    return places


def greek_cost():
    """the cost of the round 1 Greek pilot (Claude Opus, two agents) from the transcripts of the session's subagents: tokens priced per
    million (input, cache write, cache read, output) at 4, 5, 0.2, 20 (Claude Opus) and 2, 2.5, 0.1, 10 (Claude Sonnet); and the Latin
    batches of round 1 (Claude Sonnet), for the rate of the Latin"""
    price = {'opus': (4, 5, 0.2, 20), 'sonnet': (2, 2.5, 0.1, 10)}
    base = os.path.expanduser('~/.claude/projects/' + re.sub(r'[^A-Za-z0-9]', '-', ROOT))
    seen = collections.defaultdict(dict); model = {}
    for meta in glob.glob(os.path.join(base, '*', 'subagents', '**', '*.meta.json'), recursive=True):
        try: desc = json.load(open(meta)).get('description', '')
        except (OSError, ValueError): continue
        m = re.fullmatch(r'(?:ver_r1|resume_s) ver_(\d\d)_(sonnet|opus)', desc)   # the jobs of round 1, and those resumed after a limit
        if not m: continue
        n = int(m.group(1)); model[n] = m.group(2)
        for line in open(meta[:-len('.meta.json')] + '.jsonl'):
            d = json.loads(line); u = d.get('message') if isinstance(d.get('message'), dict) else {}
            if u.get('usage'): seen[n][u.get('id')] = u['usage']   # a message counted once, in whichever transcript it stands
    got = {}
    for n, msgs in seen.items():
        t = [sum(x.get(k, 0) for x in msgs.values()) for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens', 'output_tokens')]
        got[n] = (model[n], sum(a * b for a, b in zip(t, price[model[n]])) / 1e6)
    return got


def greek_places(C, S, U):
    """every place of Greek in Grotius's annotations, for the sample: each Greek op of the collation (cut into places of GREEK_LINES
    1640 lines or less where it is longer) and the Loca (1724 Loca.1-8, in 1640 the ops of LOCA_OPS), each with the 1724 Greek of the
    place (a share of the passage as long as its share of the lines) and its 1640 lines"""
    def part_text(uid, p): return U[uid]['text'] if p == 't' else U[uid]['notes'][int(p[1:])]['text']
    out = []
    loca = collections.OrderedDict()
    for d in C['note']:
        if 'parts' in d or d['j'][1] <= d['j'][0]: continue
        lf = S.toks[d['j'][0]][1]
        if d['tag'] in ('insert', 'replace') and d['kind'] != 'greek' and lf in LOCA_OPS and len(S.places(*d['j'])) >= 6:
            loca.setdefault(LOCA_OPS[lf], []).append(d); continue
        if d['kind'] != 'greek' or d['tag'] != 'replace': continue
        t = part_text(d['unit'], d['part'])
        out.append({'src': 'op', 'unit': d['unit'], 'part': d['part'], 'text': t, 'at': list(d['at']), 'lines': S.places(*d['j']), 'i': d['i']})
    for lid, ds in loca.items():
        t = U[lid]['text']; k = t.find(']') + 1 if t.find(']') < 15 else t.find('.', 4) + 1
        lines = [p for d in ds for p in S.places(*d['j'])]
        out.append({'src': 'loca', 'unit': lid, 'part': 't', 'text': t, 'at': [k, len(t)], 'lines': lines, 'i': [ds[0]['i'][0], ds[-1]['i'][1]],
                    'where1640': '%s %s' % (ds[0]['unit'], ds[0]['part'])})
    places = []
    for g in out:
        L = g['lines']; n = -(-len(L) // GREEK_LINES)
        ws = list(re.finditer(r'\S+', g['text'][g['at'][0]:g['at'][1]]))
        for k in range(n):
            a = round(k * len(ws) / n); b = round((k + 1) * len(ws) / n)
            la = round(k * len(L) / n); lb = round((k + 1) * len(L) / n)
            places.append(dict(g, k=k, n=n, w=(a, b), ws=ws, sel=L[max(0, la - (1 if k else 0)):lb + (1 if k < n - 1 else 0)]))
    return places


def round2_mode():
    import random
    from mil_collate import stack
    C = json.load(open(os.path.join(W, 'collate.json'), encoding='utf-8'))
    T = json.load(open(TEXT, encoding='utf-8')); U = {u['id']: u for u in T['units']}
    def part_text(uid, p): return U[uid]['text'] if p == 't' else U[uid]['notes'][int(p[1:])]['text']
    for d in ('img', 'in', 'out', 'cin', 'cout', 'gin', 'gout'): os.makedirs(os.path.join(RD2, d), exist_ok=True)
    S = {'text': Stream1640('text'), 'note': Stream1640('note')}
    P1 = json.load(open(os.path.join(RD, 'places.json'), encoding='utf-8'))
    I1 = {x['key']: x for f in sorted(glob.glob(os.path.join(RD, 'in', 'r*.json'))) for x in json.load(open(f, encoding='utf-8'))['items']}
    R1 = {x['key']: x for f in sorted(glob.glob(os.path.join(RD, 'out', 'r*.json'))) for x in json.load(open(f, encoding='utf-8'))['readings']}
    Q1 = json.load(open(os.path.join(RD, 'qc.json'), encoding='utf-8'))
    valid = {k for k, q in Q1.items() if not q['cut'] and q['script'] != 'missing'}
    rng = random.Random(16402)
    # 1. the places of the present collation that no valid reading of round 1 covers (its crop cut the place, or did not hold it; or a
    # place new in the collation): read by Claude Opus on new crops (more lines of context, wider)
    old = [c for c in P1['places'] if c['key'] in valid and c['why'] != 'præcipuæ']
    def covered(c): return any(o['unit'] == c['unit'] and o['part'] == c['part'] and c['at'][0] <= o['at'][1] + 2 and c['at'][1] >= o['at'][0] - 2 for o in old)
    todo = [c for c in merged_places(C) if not covered(c)]
    # the places of round 1 whose crop was cut, that the present collation no longer marks (the OCR reads the 1724 words now), but
    # whose reader found a difference or could not tell: read again where the words stand on their leaves now
    cutk = [c for c in P1['places'] if c['key'] not in valid and c['why'] != 'præcipuæ' and not c['why'].startswith('mark') and
            R1.get(c['key'], {}).get('same') in ('no', 'unsure')]
    now = [c for c in merged_places(C)]
    adds = [d for kind in ('text', 'note') for d in C[kind] if d['kind'] == 'addenda']
    for c in cutk:
        if any(o['unit'] == c['unit'] and o['part'] == c['part'] and c['at'][0] <= o['at'][1] + 2 and c['at'][1] >= o['at'][0] - 2 for o in now + adds): continue
        Sk = S[c['kindp']]; it = I1[c['key']]
        lv = sorted({lf for sp in c['spans'] for lf in [sp[0]]})
        js = [x for x, t in enumerate(Sk.toks) if t[1] in lv]
        if not js: continue
        want = [fold(m) for m in WORD.findall(' '.join((it['before'], it['words'], it['after'])))]
        sm = difflib.SequenceMatcher(None, [Sk.words[x] for x in js], want, autojunk=False)
        bl = [b for b in sm.get_matching_blocks() if b.size]
        if not bl: continue
        top = max(bl, key=lambda b: b.size)   # the longest run of words that agree, and the runs near it
        bl = [b for b in bl if top.a - 20 <= b.a <= top.a + top.size + 20]
        todo.append(dict(c, j=[js[bl[0].a], js[bl[-1].a + bl[-1].size - 1] + 1], why='again ' + c['why'], round1=c['key']))
    # the marks of doubt in Latin words whose round 1 crop was cut
    for m in C['marks']:
        if m['token'] in PH or m['j'] is None: continue
        k1 = [c['key'] for c in P1['places'] if c['why'] == 'mark ' + m['mark']]
        if k1 and k1[0] in valid: continue
        t = part_text(m['unit'], m['part']); e = m['off'] + len(re.match(r'\S+', t[m['off']:]).group())
        todo.append({'unit': m['unit'], 'part': m['part'], 'at': [m['off'], e], 'j': m['j'] if isinstance(m['j'], list) else [m['j'], m['j'] + 1],
                     'why': 'mark ' + m['mark'], 'kindp': 'text' if m['part'] == 't' else 'note', 'tag': 'mark'})
    items = []
    for n, c in enumerate(todo):
        c['key'] = 'q%04d' % n
        before, words, after = context(part_text(c['unit'], c['part']), c['at'][0], c['at'][1])
        Sk = S[c['kindp']]; sp = spans2(Sk, c['j'][0], c['j'][1], ctx=1 if c['why'].startswith('again') else 8)
        fn = os.path.join(RD2, 'img', c['key'] + '.jpg'); stack(crop2(Sk, sp), fn)
        c['spans'] = sp; c['image'] = fn
        items.append({'key': c['key'], 'unit': c['unit'], 'where': 'text' if c['part'] == 't' else 'annotation', 'image': fn,
                      'before': before, 'words': words, 'after': after})
    # 2. the check: a third of the valid readings of round 1, drawn at random within each answer of the reader (same: yes, no, unsure;
    # all the unsure ones), and every mark of doubt and "præcipuæ"
    pool = collections.defaultdict(list)
    for k in sorted(valid):
        c = next(x for x in P1['places'] if x['key'] == k)
        if c['why'].startswith('mark') or c['why'] == 'præcipuæ': continue
        pool[R1[k]['same']].append(k)
    chk = []
    for ans, ks in sorted(pool.items()):
        chk += ks if ans == 'unsure' else rng.sample(ks, -(-len(ks) // 3))
    chk += [c['key'] for c in P1['places'] if (c['why'].startswith('mark') and c['key'] in valid) or c['why'] == 'præcipuæ']
    chk = sorted(set(chk))
    citems = []
    for k in chk:
        it = I1[k]; r = R1[k]
        citems.append(dict(it, reading=r.get('reads', ''), reader_same=r.get('same', ''), reader_note=r.get('note', '')))
    # 3. the Greek: the cost of the pilot per place; the whole Greek if it comes under $6 at that rate, else a random tenth of the
    # places the pilot did not read (and the two pilot places whose crop was cut, again)
    cost = greek_cost()
    pilot = sum(v for n, (m, v) in cost.items() if m == 'opus'); lat = [v for n, (m, v) in cost.items() if m == 'sonnet' and n <= 22]
    gpl = greek_places(C, S['note'], U)
    G1 = P1['greek']
    def in_pilot(g): return any(x['unit'] == g['unit'] and x['part'] == g['part'] and x['i'] == g['i'] for x in G1) and g['n'] == 1
    rest = [g for g in gpl if not in_pilot(g)]
    rate = pilot / len(G1) if G1 else 0
    full = rate * len(rest)
    take = rest if full < 6 else rng.sample(rest, -(-len(rest) // 10))
    redo = [x for x in G1 if x['key'] in ('g018', 'g022')]
    gitems = []; gp = []
    for n, g in enumerate(take):
        key = 'h%03d' % n
        a, b = g['w']; ws = g['ws']; base = g['at'][0]
        words = ' '.join(w.group() for w in ws[a:b])
        if g['n'] == 1 and g['src'] == 'op':
            before, _, after = context(g['text'], g['at'][0], g['at'][1], 5)
        else:
            before = ' '.join(w.group() for w in ws[max(0, a - 5):a]) or context(g['text'], base, base, 5)[0]
            after = ' '.join(w.group() for w in ws[b:b + 5]) or context(g['text'], g['at'][1], g['at'][1], 5)[2]
        sel = g['sel']
        sp = [(lf, min(li for f, li in sel if f == lf), max(li for f, li in sel if f == lf)) for lf in dict.fromkeys(f for f, _ in sel)]
        fn = os.path.join(RD2, 'img', key + '.jpg'); stack(crop2(S['note'], sp), fn)
        where = 'annotation' + (' (1724 prints this Greek at its end, "%s"; 1640 has it in the annotation to %s)' % (g['unit'], g['where1640']) if g['src'] == 'loca' else '')
        gp.append({'key': key, 'src': g['src'], 'unit': g['unit'], 'part': g['part'], 'window': [g['k'] + 1, g['n']], 'words1724': len(ws[a:b]),
                   'at': [base + ws[a].start(), base + ws[b - 1].end()] if b > a else g['at'], 'spans': sp, 'image': fn})
        gitems.append({'key': key, 'unit': g['unit'] if g['src'] == 'op' else g['where1640'], 'where': where, 'image': fn,
                       'before': before, 'greek': words, 'after': after, 'part_of_passage': '%d of %d' % (g['k'] + 1, g['n']) if g['n'] > 1 else ''})
    for x in redo:
        key = x['key'] + 'r'
        Sn = S['note']; sp = spans2(Sn, x['j'][0], x['j'][1], ctx=2, pad=1, most=14)
        fn = os.path.join(RD2, 'img', key + '.jpg'); stack(crop2(Sn, sp), fn)
        it = next(y for f in sorted(glob.glob(os.path.join(RD, 'gin', 'g*.json'))) for y in json.load(open(f, encoding='utf-8'))['items'] if y['key'] == x['key'])
        gp.append({'key': key, 'src': 'pilot again', 'unit': x['unit'], 'part': x['part'], 'spans': sp, 'image': fn, 'at': x['at']})
        gitems.append(dict(it, key=key, image=fn, part_of_passage=''))
    # the batches and the jobs file
    jobs = []
    def batches(lst, per, d_in, d_out, stem, prompt, what):
        if not lst: return
        nb = -(-len(lst) // per); pe = -(-len(lst) // nb)
        for b in range(0, len(lst), pe):
            n = b // pe
            fin = os.path.join(RD2, d_in, '%s%02d.json' % (stem, n)); fout = os.path.join(RD2, d_out, '%s%02d.json' % (stem, n))
            json.dump({'items': lst[b:b + pe]}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            jobs.append({'task': 'VER24 1640 round 2 %s%02d: Grotius, De veritate, Paris 1640 against 1724, %s, %d crops' % (stem, n, what, len(lst[b:b + pe])),
                         'model': 'Claude Opus', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (prompt, fin, fout)})
    batches(items, PER2, 'in', 'out', 'q', PROMPT_READ, 'Latin places to read')
    batches(citems, PER2, 'cin', 'cout', 'c', PROMPT_CHECK, 'check of first readings')
    batches(gitems, PER_GREEK, 'gin', 'gout', 'h', PROMPT_GREEK, 'Greek of the annotations, a sample')
    json.dump({'read': todo, 'check': chk, 'greek': gp, 'greek_population': len(gpl), 'greek_rest': len(rest),
               'pilot_cost': pilot, 'pilot_places': len(G1), 'latin_cost_round1': sum(lat), 'latin_items_round1': len(I1) - 1},
              open(os.path.join(RD2, 'places.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    jf = os.path.join(WORK, 'open_problems', 'readers', 'ver24_1640_round2.json')
    json.dump(jobs, open(jf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    lines = sum(len(x['sel']) for x in gpl)
    print('to read (Claude Opus):', len(items), collections.Counter(c['why'].split()[0] for c in todo))
    print('checks (Claude Opus):', len(citems), collections.Counter(R1[k]['same'] for k in chk), 'of valid', len(valid))
    print('Greek: places %d (1640 lines %d), pilot %d places $%.3f = $%.4f a place; the rest %d at that rate $%.2f; read %d + %d again' % (
        len(gpl), lines, len(G1), pilot, rate, len(rest), full, len(take), len(redo)))
    print('Latin round 1 (Claude Sonnet): $%.3f for %d crops = $%.4f a crop' % (sum(lat), len(I1), sum(lat) / max(1, len(I1))))
    print(jf, collections.Counter(j['model'] for j in jobs), len(jobs), 'agents')


# ---------- the layer (write): layers/changes-1640.json, its marks in data.json, the glosses of the joined runs ----------
LAYER_ID = 'changes-1640'
LAYER = os.path.join(ROOT, 'editions', ED, 'layers', LAYER_ID + '.json')
OLD_TITLE = 'reading of 1640'      # the tooltip of a 1640 reading in the text; tools/convert_grotius_de_veritate_1724.py reads it back
DATA = os.path.join(WORK, 'ver24', 'ver24_data.json')
VERSION, TODAY = '1.2', '2026-12-30'
SCOPE = re.compile(r'(?:I|II|III|IV|V|VI)\.\d+$')   # Grotius's text and annotations: the sections of Books I-VI
MAN_ENTRY = {'id': LAYER_ID, 'file': 'layers/%s.json' % LAYER_ID, 'kind': 'variants', 'label': '1640 edition', 'default': False,
             'tooltip': "The readings of Grotius's own last edition (Paris 1640) where Le Clerc's text of 1724 differs, in Grotius's text and "
                        "annotations. Green: words 1724 adds or changes. Struck through: words of 1640 that 1724 changes or drops.",
             'tag': '1724', 'otherTag': '1640', 'otherLinkLabel': '1640 page', 'otherTitle': OLD_TITLE}


def pages1640():
    """the printed page of each leaf of the text and annotations: they run on one pagination (the Addenda end it). The OCR misreads
    many running heads, so a head counts where another head within six leaves gives the same offset of page to place in the book and
    it lies within 3 of the trend (the longest chain of such heads that rises with the leaves), or two others do and it lies within
    15 of the trend; a leaf takes the offset of the
    nearest head that counts (the one before it, at equal distance). So a page the print misnumbers keeps its printed number (pp.
    421-429 are printed 411-419)."""
    L = json.load(open(os.path.join(W, 'leaves.json')))
    other = [r for r in L if r['kind'] == 'other' and r.get('dup') is None and 18 < r['leaf'] < 616]
    seq = sorted(kept_leaves(L, 'text') + other, key=lambda r: r['leaf']) + kept_leaves(L, 'note') + [r for r in kept_leaves(L, 'addenda') if r['leaf'] > ADD_LEAF]
    hd = [(k, r['hp']) for k, r in enumerate(seq) if r.get('hp') and r['kind'] != 'other']
    agree = {k: sum(1 for k2, h2 in hd if k2 != k and abs(k2 - k) <= 6 and h2 - k2 == h - k) for k, h in hd}
    hd = [(k, h) for k, h in hd if agree[k]]
    best, back = [1] * len(hd), [-1] * len(hd)
    for i, (k, h) in enumerate(hd):
        for j in range(i):
            k2, h2 = hd[j]
            if h > h2 and abs((h - k) - (h2 - k2)) <= 12 and best[j] + 1 > best[i]: best[i], back[i] = best[j] + 1, j
    i = max(range(len(hd)), key=lambda x: best[x]); chain = []
    while i >= 0: chain.append((hd[i][0], hd[i][1] - hd[i][0])); i = back[i]
    def near(k, pool): return min(pool, key=lambda g: (abs(g[0] - k), g[0] > k))[1]
    good = [(k, h - k) for k, h in hd if abs((h - k) - near(k, chain)) <= (15 if agree[k] >= 2 else 3)]
    return {r['leaf']: k + near(k, good) for k, r in enumerate(seq) if r['kind'] != 'other' and k + near(k, good) >= 1}


def ctx_bounds(t, a, b, n=6):
    """the offsets of the n words before a and after b (the stretch of context())"""
    pre = list(re.finditer(r'\S+', t[:a])); post = list(re.finditer(r'\S+', t[b:]))
    s0 = pre[-n].start() if len(pre) >= n else (pre[0].start() if pre else a)
    e0 = b + post[min(n, len(post)) - 1].end() if post else b
    return s0, e0


def reading_words(reads):
    """[(folded, display word)] of a reader's stretch: a word divided at a line end joined, [Greek] as "<g>", a word with an unread
    letter as "?"+its letters; the display word keeps its stops as the reader wrote them"""
    t = re.sub(r'(?<=[^\W\d_])(?:-\s*\||\|\s*-)\s*(?=[^\W\d_])', '', reads or '').replace('|', ' ')
    t = t.replace('[Greek]', ' \x00 ')
    out = []
    for w in t.split():
        if w == '\x00': out.append(('<g>', '[Greek]')); continue
        if '[?' in w: out.append(('?' + ''.join(fold(m) for m in WORD.findall(w.replace('[?]', ''))), w)); continue
        ms = list(WORD.finditer(w))
        for k, m in enumerate(ms):
            if GREEK.search(m.group()): out.append(('<g>', w)); continue
            out.append((fold(m.group()), w if len(ms) == 1 else m.group()))
    return out


def lc_ranges(C, U):
    """the char ranges of Le Clerc's words in Grotius's parts: his signed notes whole, the tails of notes, his bracketed additions"""
    out = collections.defaultdict(list)
    for k in C['leclerc']['notes']:
        uid, p = k.split(); out[(uid, p)].append((0, 10 ** 9))
    for k, v in C['leclerc']['tails'].items():
        uid, p = k.split(); out[(uid, p)].append((v, 10 ** 9))
    for u in U.values():
        for k, n in enumerate(u.get('notes', [])):
            for m in LCRE.finditer(n['text']): out[(u['id'], 'n%d' % k)].append((m.start(), m.end()))
    return out


def variant(w):
    """a word in neither print's spelling, beyond skel(): d as t at a word's end (haud, haut; apud, aput), n as m at the end of a
    longer word (Gerson, Gersom; Maimoniden, Maimonidem), ch and k as c (Echa, Ecka), np as mp, mpt as mt, mn as nn (solemnia,
    solennia), xt as st, sc as s (Bereschith,
    Beresith), and the names Salomo (Solomo) and Evilmeradochus (Evilmaradochus); dissentio as dissensio"""
    w = skel(w.replace('mpt', 'mt').replace('mn', 'nn').replace('np', 'mp')).replace('falom', 'folom').replace('xt', 'ft').replace('fc', 'f').replace('difenc', 'difenf')   # folded: s is f
    w = w.replace('euilmer', 'euilmar'); w = 'r' if w == 'rabi' else w
    return re.sub(r'(?<=\w{4})n$', 'm', re.sub(r'd$', 't', w))


def word_kind(x, y):
    """the kind of a difference of 1724 tokens x and 1640 tokens y (folded): 'differ' (a word), or 'spelling', 'reference', 'greek',
    'unread' (not an item)"""
    if any(w == '<g>' or (w and not re.fullmatch(r'[a-z?]+', w)) for w in x + y): return 'greek'
    if any(w.startswith('?') for w in y): return 'unread'
    if ''.join(x) == ''.join(y) or ''.join(skel(w) for w in x) == ''.join(skel(w) for w in y) or ''.join(variant(w) for w in x) == ''.join(variant(w) for w in y): return 'spelling'
    def refw(w): return numeral(w) or w in REF or len(w) == 1
    if all(refw(w) for w in x + y): return 'reference'
    if len(x) == len(y) == 1 and min(len(x[0]), len(y[0])) >= 2 and (x[0].startswith(y[0]) or y[0].startswith(x[0])) and (x[0] in REF or y[0] in REF):
        return 'reference'
    if x and y and len(x) + len(y) > 2:
        ks = []
        for a1, b1 in pair_words(x, y):
            if a1 is None: ks.append('reference' if refw(y[b1]) else 'differ')
            elif b1 is None: ks.append('reference' if refw(x[a1]) else 'differ')
            else: ks.append(word_kind([x[a1]], [y[b1]]))
        return 'differ' if 'differ' in ks else 'spelling'
    if x and y and typeface(x[0], y[0]) and len(x[0]) == len(y[0]) and sum(c != d for c, d in zip(x[0], y[0])) == 1 and False: return 'spelling'
    return 'differ'


def abbreviated(t, a, b, y):
    """the 1724 words t[a:b] and the 1640 words y differ only in spelling and abbreviation: each pair of words the same in spelling, or
    the one a beginning of the other, the shorter followed by a stop (Eccl., Eccles.; R., Rabbi)"""
    xs = [(fold(m.group()), t[m.end():m.end() + 1] == '.') for m in WORD.finditer(t[:b + 1]) if m.start() >= a]
    ys = [(fold(m.group()), y[m.end():m.end() + 1] == '.') for m in WORD.finditer(y)]
    pw = pair_words([w for w, _ in xs], [w for w, _ in ys])
    for i, j in pw:
        if i is None or j is None: return False
        (u, su), (v, sv) = xs[i], ys[j]
        if word_kind([u], [v]) == 'spelling': continue
        if (v.startswith(u) and su and len(u) < len(v)) or (u.startswith(v) and sv and len(v) < len(u)): continue
        if variant(u) == variant(v): continue
        return False
    return True


def reading_ops(t, s0, e0, reads):
    """the differences of a reader's stretch with the 1724 words t[s0:e0]: [(1724 token start, end, char start, char end, 1640 display
    words, kind, edge)]; None if the reading does not hold the stretch"""
    A = [(f, a, b) for f, a, b, o in part_tokens(t) if a >= s0 and b <= e0]
    R = reading_words(reads)
    if not A or not R: return None
    sim = lambda a, b: difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() >= 0.6
    E = [x[0] for x in A]; Rf = [x[0] for x in R]
    hs = sim(Rf[0], E[0]) or sim(Rf[0], E[min(1, len(E) - 1)]); he = sim(Rf[-1], E[-1]) or sim(Rf[-1], E[max(0, len(E) - 2)])
    if not (hs or he): return None
    ops = difflib.SequenceMatcher(None, E, Rf, autojunk=False).get_opcodes()
    out = []
    for n, (tag, e1, e2, r1, r2) in enumerate(ops):
        if tag == 'equal': continue
        x, y = E[e1:e2], Rf[r1:r2]
        if x and y and len(x) + len(y) > 2:   # words at the edges that differ in spelling only are not part of the difference
            pw = pair_words(x, y)
            while len(pw) > 1 and None not in pw[0] and word_kind([x[pw[0][0]]], [y[pw[0][1]]]) == 'spelling': pw = pw[1:]
            while len(pw) > 1 and None not in pw[-1] and word_kind([x[pw[-1][0]]], [y[pw[-1][1]]]) == 'spelling': pw = pw[:-1]
            ia = [q[0] for q in pw if q[0] is not None]; ib = [q[1] for q in pw if q[1] is not None]
            f1 = e1 + (ia[0] if ia else 0); f2 = e1 + (ia[-1] + 1 if ia else 0)
            g1 = r1 + (ib[0] if ib else 0); g2 = r1 + (ib[-1] + 1 if ib else 0)
            if not ia: f1 = f2 = e1 + next((q[0] for q in pw if q[0] is not None), 0)
            if not ib: g1 = g2 = r1
            e1, e2, r1, r2 = f1, max(f1, f2), g1, max(g1, g2)
            x, y = E[e1:e2], Rf[r1:r2]
        edge = (n == 0 or n == len(ops) - 1) and (not y or (len(y) < len(x) and all(w in x for w in y)))
        # a reading that stops short of the stretch (the crop ends, or 1640 has other words there): its last op is not a difference
        # (but not where the reading ends a sentence and the stretch runs to the end of the note: 1640 ends the note there)
        ends = reads.rstrip().endswith('.') and not t[e0:].strip(' .')
        if n == len(ops) - 1 and r2 == len(Rf) and reads.rstrip().endswith('-'): edge = True   # the crop ends inside a divided word
        if (n == len(ops) - 1 and not he and (e2 == len(E) or r2 == len(Rf)) and not (ends and r1 == len(Rf))) or (n == 0 and not hs and (e1 == 0 or r1 == 0)): edge = True
        if n == len(ops) - 1 and ends and r1 == len(Rf) and e2 == len(E): edge = False
        ca = A[e1][1] if e1 < len(A) else A[-1][2]; cb = A[e2 - 1][2] if e2 > e1 else ca
        if e1 == e2: ca = cb = A[e1][1] if e1 < len(A) else e0
        disp = []
        for f, w in R[r1:r2]:
            if not disp or disp[-1] != w: disp.append(w)
        out.append((e1, e2, ca, cb, ' '.join(disp), word_kind(x, y), edge))
    return out


def ocr_display(words, voc, before='', after=''):
    """the OCR's 1640 words in the 1724 spelling of each word where the 1724 text has it, else with long s set right (f before t, p, c,
    q, s, and at a word's end); a word at either end that is a piece of the 1724 word before or after (the OCR joined it) dropped"""
    out = []
    ws = [w for w in re.split(r'[\s,;:]+', words) if re.sub(r'\W', '', w)]
    sim = lambda a, b: a and b and (difflib.SequenceMatcher(None, a, b).ratio() >= 0.6 or (len(a) >= 3 and b.endswith(a)))
    while len(ws) > 1 and sim(fold(re.sub(r'\W', '', ws[0])), fold(before)): ws = ws[1:]
    while len(ws) > 1 and sim(fold(re.sub(r'\W', '', ws[-1])), fold(after)): ws = ws[:-1]
    for w in ws:
        core = re.sub(r'^\W+|\W+$', '', w)
        if not core: continue
        f = fold(core)
        if f in voc:
            v = voc[f]; out.append(v[0].upper() + v[1:] if core[:1].isupper() else v)
        else: out.append(re.sub(r'f$', 's', re.sub(r'f(?=[tpcqs])', 's', core)))
    return ' '.join(out)


def short(t, n=8):
    ws = t.split()
    return t if len(ws) <= 2 * n + 3 else '%s … [%d words] … %s' % (' '.join(ws[:n]), len(ws) - 2 * n, ' '.join(ws[-n:]))


def build_items():
    from mil_collate import mark_data
    C = json.load(open(os.path.join(W, 'collate.json'), encoding='utf-8'))
    T = json.load(open(TEXT, encoding='utf-8')); U = {u['id']: u for u in T['units']}
    order = {u['id']: n for n, u in enumerate(T['units'])}
    def part_text(uid, p): return U[uid]['text'] if p == 't' else U[uid]['notes'][int(p[1:])]['text']
    PG = pages1640()
    def pages(lvs):
        ps = sorted({PG[l] for l in lvs if l in PG})
        return '1640, p. %d' % ps[0] if len(ps) == 1 else '1640, pp. %d–%d' % (ps[0], ps[-1]) if ps else '1640, unnumbered page'
    LC = lc_ranges(C, U)
    def in_lc(uid, p, a, b): return any(x <= a and b <= y or (x < b and a < y) for x, y in LC.get((uid, p), []))
    S = {'text': Stream1640('text'), 'note': Stream1640('note')}
    st = collections.Counter()
    # the readings: round 1 (Claude Sonnet), its check (Claude Opus), round 2 (Claude Opus)
    P1 = {c['key']: c for c in json.load(open(os.path.join(RD, 'places.json'), encoding='utf-8'))['places']}
    I1 = {x['key']: x for f in sorted(glob.glob(os.path.join(RD, 'in', 'r*.json'))) for x in json.load(open(f, encoding='utf-8'))['items']}
    R1 = {x['key']: x for f in sorted(glob.glob(os.path.join(RD, 'out', 'r*.json'))) for x in json.load(open(f, encoding='utf-8'))['readings']}
    Q1 = json.load(open(os.path.join(RD, 'qc.json'), encoding='utf-8'))
    P2 = json.load(open(os.path.join(RD2, 'places.json'), encoding='utf-8'))
    I2 = {x['key']: x for f in sorted(glob.glob(os.path.join(RD2, 'in', 'q*.json'))) for x in json.load(open(f, encoding='utf-8'))['items']}
    R2 = {x['key']: x for f in sorted(glob.glob(os.path.join(RD2, 'out', 'q*.json'))) for x in json.load(open(f, encoding='utf-8'))['readings']}
    CK = {x['key']: x for f in sorted(glob.glob(os.path.join(RD2, 'cout', 'c*.json'))) for x in json.load(open(f, encoding='utf-8'))['checks']}
    CI = {x['key']: x for f in sorted(glob.glob(os.path.join(RD2, 'cin', 'c*.json'))) for x in json.load(open(f, encoding='utf-8'))['items']}
    P2r = {c['key']: c for c in P2['read']}
    reads = []   # (priority, key, unit, part, item, reads, by, place leaves)
    for k, x in R1.items():
        c = P1[k]
        if c['why'] == 'præcipuæ': continue
        if Q1[k]['cut'] or Q1[k]['script'] == 'missing': st['round 1: cut, not used'] += 1; continue
        by, rd, pr = 'Claude Sonnet', x.get('reads', ''), 1
        if k in CK:
            v = CK[k].get('verdict')
            if v == 'corrected' and CK[k].get('reads'): by, rd, pr = 'Claude Opus (correcting Claude Sonnet)', CK[k]['reads'], 3
            elif v == 'right': by, pr = 'Claude Sonnet, checked by Claude Opus', 3
            elif v == 'none': st['check: place not in the image'] += 1
        reads.append((pr, k, c['unit'], c['part'], I1[k], rd, by, [sp[0] for sp in c['spans']]))
    for k, x in R2.items():
        c = P2r[k]
        if not x.get('reads'): st['round 2: no reading'] += 1; continue
        reads.append((2, k, c['unit'], c['part'], I2[k], x['reads'], 'Claude Opus', [sp[0] for sp in c['spans']]))
    # the stretch each reading holds (the reading of higher priority decides inside it)
    stretch = {}
    for pr, k, uid, p, it, rd, by, lv in reads:
        t = part_text(uid, p); c = P1.get(k) or P2r.get(k)
        stretch[k] = ctx_bounds(t, c['at'][0], c['at'][1])
    cand = []
    for pr, k, uid, p, it, rd, by, lv in reads:
        if not SCOPE.match(uid): continue
        t = part_text(uid, p); s0, e0 = stretch[k]; c = P1.get(k) or P2r.get(k)
        ops = reading_ops(t, s0, e0, rd)
        if ops is None: st['reading does not hold the stretch'] += 1; continue
        for e1, e2, ca, cb, y, kind, edge in ops:
            if kind != 'differ': st['not an item: ' + kind] += 1; continue
            if edge: st['not an item: context beyond the crop'] += 1; continue
            if in_lc(uid, p, ca, max(cb, ca + 1)): st["not an item: Le Clerc's words"] += 1; continue
            atp = ca <= c['at'][1] + 1 and cb >= c['at'][0] - 1
            cand.append({'pr': pr, 'atp': atp, 'key': k, 'unit': uid, 'part': p, 'a': ca, 'b': cb, 'y': y, 'by': by, 'lv': lv, 'src': 'reading'})
    # a difference inside the stretch of a reading of higher priority (or of one where it stands at the place) is left to that reading
    keep = []
    for d in cand:
        better = [r for r in reads if r[1] != d['key'] and r[2] == d['unit'] and r[3] == d['part'] and stretch[r[1]][0] <= d['a'] and d['b'] <= stretch[r[1]][1]
                  and (r[0] > d['pr'] or (r[0] == d['pr'] and not d['atp'] and (P1.get(r[1]) or P2r[r[1]])['at'][0] - 1 <= d['b'] and d['a'] <= (P1.get(r[1]) or P2r[r[1]])['at'][1] + 1))]
        if better: st['left to a better reading'] += 1; continue
        keep.append(d)
    # the margins: 1724 words that 1640 has only in the margin of the leaf (Grotius's summaries, which 1724 prints as headings)
    def margin_words(lvs):
        mw = set()
        for lf in lvs:
            r = S['text'].leaf.get(lf) or S['note'].leaf.get(lf)
            if not r: continue
            mt = re.sub(r'[-¬=]\W*\s+', '', ' '.join(w for g in r['margin'] for w, _ in g) + ' ' + ' '.join(r['drop']))
            mw |= {fold(m) for m in WORD.findall(mt)}
        return mw
    items = []
    seen = set()
    for d in keep:
        t = part_text(d['unit'], d['part'])
        x = t[d['a']:d['b']]
        if not d['y'] and x and d['part'] == 't' and len(x.split()) <= 8 and t[:d['a']].rstrip().endswith('.') and t[d['b']:].lstrip().startswith('.'):
            st['not an item: a summary that 1640 prints in the margin'] += 1; continue
        if not d['y'] and x:
            mw = margin_words(d['lv']); xs = [fold(m) for m in WORD.findall(x)]
            if xs and sum(w in mw for w in xs) >= 0.6 * len(xs): st['not an item: in the 1640 margin'] += 1; continue
        key = (d['unit'], d['part'], d['a'], d['b'], fold(d['y']) if d['y'] else '')
        if key in seen: continue
        seen.add(key)
        items.append(dict(d))
    # the places both OCRs settle (two OCRs read the same real word), where no reading holds them
    voc = collections.Counter()
    for u in T['units']:
        for tx in [u['text']] + [n['text'] for n in u.get('notes', [])]:
            for m in WORD.finditer(tx): voc[(fold(m.group()), m.group().lower())] += 1
    vbest = {}
    for (f, o), n in voc.most_common():
        vbest.setdefault(f, o)
    for kind in ('text', 'note'):
        for d in C[kind]:
            if verdict(d) != 'confirmed' or not SCOPE.match(d['unit']): continue
            a1, b1 = d['at']
            if any(r[2] == d['unit'] and r[3] == d['part'] and stretch[r[1]][0] <= a1 and b1 <= stretch[r[1]][1] for r in reads):
                st['confirmed by two OCRs, but read'] += 1; continue
            if in_lc(d['unit'], d['part'], a1, max(b1, a1 + 1)): continue
            tx = part_text(d['unit'], d['part'])
            bw = re.findall(r'\w+', tx[:a1]); aw = re.findall(r'\w+', tx[b1:])
            y = ocr_display(d['w1640'], vbest, bw[-1] if bw else '', aw[0] if aw else '') if d['tag'] != 'delete' else ''
            # a 1640 word past the right edge of the column is the margin (the line ran into it)
            S0 = S[kind]; lf = S0.leaf
            def right_edge(r):
                ends = sorted(l[-1][1][2] for l in r['lines'] if len(l) >= 4)
                return ends[len(ends) // 2] if ends else 10 ** 6
            if d['tag'] != 'delete' and any(lf[tk[1]]['lines'][tk[2]][tk[3]][1][2] > right_edge(lf[tk[1]]) + 60 for tk in S0.toks[d['j'][0]:d['j'][1]]):
                st['not an item: OCR words in the margin'] += 1; continue
            items.append({'pr': 0, 'atp': True, 'key': 'ocr', 'unit': d['unit'], 'part': d['part'], 'a': a1, 'b': b1 if d['tag'] != 'insert' else a1,
                          'y': y, 'by': 'OCR', 'lv': d['leaves'], 'src': 'ocr'})
            st['confirmed by two OCRs'] += 1
    # the Greek: the pilot (round 1) and the sample (round 2), Claude Opus
    G1 = {g['key']: g for g in json.load(open(os.path.join(RD, 'places.json'), encoding='utf-8'))['greek']}
    G2 = {g['key']: g for g in P2['greek']}
    gread = [(k, x, G1[k], 'pilot') for f in sorted(glob.glob(os.path.join(RD, 'gout', 'g*.json'))) for x in json.load(open(f, encoding='utf-8'))['readings'] for k in [x['key']]]
    gread += [(k, x, G2[k], 'sample') for f in sorted(glob.glob(os.path.join(RD2, 'gout', 'h*.json'))) for x in json.load(open(f, encoding='utf-8'))['readings'] for k in [x['key']] if k in G2]
    gst = {'pilot places': 0, 'pilot places with a word difference': 0, 'sample places': 0, 'sample places with a word difference': 0,
           'sample Greek words': 0, 'sample word differences': 0, 'accents only': 0, 'Latin': 0, 'not found': 0}
    gplaces = {}
    for k, x, g, src in gread:
        if g.get('src') == 'pilot again': gread_key = k[:-1]
        uid, p = g['unit'], g['part']
        if g.get('src') == 'loca' or uid.startswith('Loca'): uid, p = g['unit'], 't'
        t = part_text(uid, p)
        a0, b0 = g['at'][0], g['at'][1]
        cur = a0; nw = 0
        gk = k[:-1] if k.endswith('r') else k
        rec = gplaces.setdefault(gk, {'diff': False, 'src': src})
        if src == 'sample' and not k.endswith('r'): gst['sample Greek words'] += g.get('words1724', 0)
        for df in x.get('diffs', []):
            w1, w2 = (df.get('w1724') or '').strip(), (df.get('w1640') or '').strip()
            if w1 and w2 and greek_fold(w1) == greek_fold(w2): gst['accents only'] += 1; continue
            if not GREEK.search(w1 + w2): gst['Latin'] += 1
            else:
                rec['diff'] = True
                if src == 'sample' and not k.endswith('r'): gst['sample word differences'] += 1
            anchor = w1 or (df.get('after1724') or '').strip()
            if not anchor: gst['not found'] += 1; continue
            m = None
            for z in re.finditer(re.escape(anchor), t[cur:b0 + 80]):
                m = z; break
            if m is None:
                for z in re.finditer(r'\S+', t[a0:b0 + 80]):
                    if greek_fold(z.group()) == greek_fold(anchor): m = z; break
                if m is not None: ca = a0 + m.start(); cb = a0 + m.end()
            else: ca = cur + m.start(); cb = cur + m.end()
            if m is None: gst['not found'] += 1; continue
            cb = ca + len(t[ca:cb].rstrip('.,;:·'))
            if w1: items.append({'pr': 2, 'atp': True, 'key': k, 'unit': uid, 'part': p, 'a': ca, 'b': cb, 'y': w2, 'by': 'Claude Opus', 'lv': [sp[0] for sp in g['spans']], 'src': 'greek'})
            else:
                nx = re.search(r'\S', t[cb:]); pos = cb + (nx.start() if nx else 0)
                items.append({'pr': 2, 'atp': True, 'key': k, 'unit': uid, 'part': p, 'a': pos, 'b': pos, 'y': w2, 'by': 'Claude Opus', 'lv': [sp[0] for sp in g['spans']], 'src': 'greek'})
            cur = cb
    for gk, rec in gplaces.items():
        gst[rec['src'] + ' places'] += 1; gst[rec['src'] + ' places with a word difference'] += rec['diff']
    # the marks of doubt in Grotius's parts, and "præcipuæ" (the Analysis): what 1640 reads there, as evidence only
    marks = []
    mk1 = {c['why'][5:]: k for k, c in P1.items() if c['why'].startswith('mark ')}
    mk2 = {c['why'][5:]: k for k, c in P2r.items() if c['why'].startswith('mark ')}
    gmk = {}
    for k, x, g, src in gread:
        for m in x.get('marks', []): gmk[m.get('w1724')] = (m.get('w1640'), k)
    for (uid, p, off, mk) in MARKS:
        if in_lc(uid, p, off, off + 1): continue
        t = part_text(uid, p); w = re.match(r'\S+', t[off:]).group().rstrip('.,;:')
        got, by, lv = None, '', []
        if mk in gmk: got, by = gmk[mk][0], 'Claude Opus'; lv = [sp[0] for sp in (G1.get(gmk[mk][1]) or G2.get(gmk[mk][1]))['spans']]
        else:
            for kk, src_by, R, I in ((mk2.get(mk), 'Claude Opus', R2, I2), (mk1.get(mk), 'Claude Sonnet', R1, I1)):
                if not kk or kk not in R or not R[kk].get('reads'): continue
                s0, e0 = ctx_bounds(t, off, off + len(w))
                A = [(f, a, b) for f, a, b, o in part_tokens(t) if a >= s0 and b <= e0]
                Rw = reading_words(R[kk]['reads'])
                sm = difflib.SequenceMatcher(None, [q[0] for q in A], [q[0] for q in Rw], autojunk=False)
                for tag, e1, e2, r1, r2 in sm.get_opcodes():
                    qs = [q for q in range(e1, e2) if off <= A[q][1] < off + len(w)]
                    if not qs: continue
                    if tag == 'equal': r1, r2 = r1 + qs[0] - e1, r1 + qs[-1] - e1 + 1
                    got = ' '.join(dict.fromkeys(q[1] for q in Rw[r1:r2])) if r2 > r1 else '(nothing)'
                    break
                if got is not None:
                    by = src_by; lv = [sp[0] for sp in (P2r.get(kk) or P1[kk])['spans']]; break
        if got and len(got.split()) > 1:   # the word of the reading at the mark ("Act. III." at "I[?]I.")
            bare = mk.replace('[?]', '').strip('[]?.')
            got = max(got.split(), key=lambda g: difflib.SequenceMatcher(None, g.strip('.,;:'), bare).ratio())
        if got: got = got.rstrip(',;:')
        marks.append((uid, p, off, off + len(w), mk, got, by, lv))
    k = U['Anal']['text'].find('præcipuæ')
    pa = R1.get('p_anal', {})
    marks.append(('Anal', 't', k, k + len('præcipuæ'), 'præcipuæ', re.sub(r'\W', '', (re.search(r'praecipu\S*', pa.get('reads', '')) or re.search(r'\S+', 'x')).group()), 'Claude Sonnet', [13]))
    # the Addenda of 1640: the 1724 words that it prints at the end of the annotations
    AD = Stream1640('addenda')
    adds = []
    for d in C['note']:
        if d['kind'] != 'addenda': continue
        if adds and adds[-1]['unit'] == d['unit'] and adds[-1]['part'] == d['part'] and d['at'][0] - adds[-1]['at'][1] <= 3: adds[-1]['at'][1] = d['at'][1]
        else: adds.append({'unit': d['unit'], 'part': d['part'], 'at': list(d['at'])})
    for a in adds:
        t = part_text(a['unit'], a['part'])
        want = [f for f, x0, x1, o in part_tokens(t) if a['at'][0] <= x0 and x1 <= a['at'][1] and f not in PH]
        sm = difflib.SequenceMatcher(None, AD.words, want, autojunk=False)
        bl = max(sm.get_matching_blocks(), key=lambda b: b.size)
        a['leaves'] = sorted({AD.toks[q][1] for q in range(bl.a, bl.a + max(1, bl.size))}) if bl.size else [ADD_LEAF]
    # the Loca: Greek that 1640 prints in the annotations, 1724 at the end of the notes
    loca = collections.OrderedDict()
    for d in C['note']:
        if 'parts' in d or d['j'][1] <= d['j'][0]: continue
        lf = S['note'].toks[d['j'][0]][1]
        if d['tag'] in ('insert', 'replace') and d['kind'] != 'greek' and lf in LOCA_OPS and len(S['note'].places(*d['j'])) >= 6:
            loca.setdefault(LOCA_OPS[lf], []).append(d)
    # the items
    out = []
    def add(it): out.append(it)
    for d in items:
        t = part_text(d['unit'], d['part']); x = t[d['a']:d['b']]; pg = pages(d['lv'][:1])
        y = re.sub(r'[,;:]+$', '', d['y'].strip())
        nx = t[d['b']:d['b'] + 3]
        while y and y[-1] in '.]' and (y[-1] in nx or (y[-1] == '.' and nx[:1] in ('.', ']', ')', ',', ';', ':'))) and not x.endswith(y[-1]): y = y[:-1]
        if d['y'] and not y: continue
        # not a difference of words: the mark of doubt (an item of its own), the spelling (also of the words a Greek reader gave), a word
        # that the transcription divides at a line end ("mu- tare")
        if '[?' in x or '?]' in x: st['not an item: at a mark of doubt'] += 1; continue
        fx = [fold(m) for m in WORD.findall(x)]; fy = [fold(m) for m in WORD.findall(y)]
        if x and y and (GREEK.search(x + y) and greek_fold(x) == greek_fold(y) or not GREEK.search(x + y) and word_kind(fx, fy) == 'spelling'):
            st['not an item: spelling'] += 1; continue
        if x and y and not GREEK.search(x + y) and abbreviated(t, d['a'], d['b'], y):
            st['not an item: an abbreviation'] += 1; continue
        pre = re.search(r'(\w+)- $', t[:d['a']])
        if pre and x and y and fold(pre.group(1) + x) == fold(y): st['not an item: a word the transcription divides'] += 1; continue
        how = {'ocr': '; both OCRs, not read on the page'}.get(d['src'], '')
        it = {'unit': d['unit'], 'placed': True}
        if x and y:
            it.update(type='changed after 1640', content='1640: %s (%s%s).' % (y, pg, how), passage=x, at=[[d['part'], d['a'], d['b']]], otherPassage=y,
                      otherReadings=[[d['part'], d['a'], y + ' ']])
        elif x:
            n = len(x.split())
            it.update(type='added after 1640', content='Not in 1640 (%d word%s; %s%s).' % (n, '' if n == 1 else 's', pg, how), passage=x, at=[[d['part'], d['a'], d['b']]], otherPassage='')
        else:
            it.update(type='dropped after 1640', content='1640 has here: %s (%s%s).' % (y, pg, how), passage='', otherPassage=y, otherReadings=[[d['part'], d['a'], y + ' ']])
        it.update(otherPages=pg, otherLink=LINK % d['lv'][0], by=d['by'], _pos=(order[d['unit']], d['part'] != 't', int(d['part'][1:]) if d['part'] != 't' else -1, d['a']))
        add(it)
    for uid, p, a1, b1, mk, got, by, lv in marks:
        t = part_text(uid, p)
        pg = pages(lv[:1]) if lv else '1640'
        if got is None: content = '1724 marks a doubt here ("%s"). 1640 not read at this place.' % mk
        else: content = '1724 marks a doubt here ("%s"). 1640 reads "%s" (%s; read by %s). Evidence only: 1640 is another print and does not settle the reading of 1724.' % (mk, got, pg, by)
        it = {'unit': uid, 'placed': True, 'type': 'mark of doubt in 1724', 'content': content, 'passage': t[a1:b1], 'at': [[p, a1, b1]],
              'otherPassage': got or ''}
        if lv: it.update(otherPages=pg, otherLink=LINK % lv[0])
        if got is not None and got != '(nothing)' and not (fold(got) == fold(t[a1:b1].replace('[', '').replace('?]', '')) and '[?' not in t[a1:b1]): pass
        it['_pos'] = (order[uid], p != 't', int(p[1:]) if p != 't' else -1, a1)
        add(it)
    for a in adds:
        t = part_text(a['unit'], a['part'])
        pg = pages(a['leaves'])
        add({'unit': a['unit'], 'placed': True, 'type': 'moved after 1640',
             'content': '1640 prints these words in its Addenda at the end of the annotations (%s), not in this note. Their wording is not compared word by word.' % pg,
             'passage': short(t[a['at'][0]:a['at'][1]]), 'otherPassage': '', 'otherPages': pg, 'otherLink': LINK % a['leaves'][0],
             '_pos': (order[a['unit']], True, int(a['part'][1:]), a['at'][0])})
    for lid, ds in loca.items():
        t = U[lid]['text']; k0 = t.find(']') + 1 if 0 <= t.find(']') < 15 else t.find('.', 4) + 1
        while k0 < len(t) and t[k0] == ' ': k0 += 1
        lv = sorted({S['note'].toks[q][1] for d in ds for q in range(d['j'][0], d['j'][1])})
        pg = pages(lv); where = sorted({'%s note %d' % (d['unit'], int(d['part'][1:]) + 1) for d in ds})
        add({'unit': lid, 'placed': True, 'type': 'moved after 1640',
             'content': '1640 prints this Greek in its place, in the annotation to %s (%s). 1724 prints it apart, after the notes. Its words are compared only in the sample of the Greek.' % (', '.join(where), pg),
             'passage': short(t[k0:]), 'otherPassage': '', 'otherPages': pg, 'otherLink': LINK % lv[0],
             '_pos': (order[lid], False, -1, 0)})
    out.sort(key=lambda it: it['_pos'])
    # one item to a place: the same difference read twice (a pilot crop and its re-crop) is one item; of two items whose words overlap,
    # the first stands (a mark of doubt before a reading)
    keep, cover = [], collections.defaultdict(list)
    for it in sorted(out, key=lambda it: it['type'] != 'mark of doubt in 1724'):
        sig = (it['unit'], json.dumps(it.get('at')), json.dumps(it.get('otherReadings')), it['type'])
        spans = [(p, a, b) for p, a, b in it.get('at', [])]
        if sig in cover['sig'] or any(q == p and a < b2 and a2 < b for p, a, b in spans for q, a2, b2 in cover[it['unit']]):
            st['one item to a place'] += 1; continue
        if it.get('at') or it.get('otherReadings'): cover['sig'].append(sig)
        cover[it['unit']] += spans; keep.append(it)
    out = sorted(keep, key=lambda it: it['_pos'])
    by_ct = collections.Counter(it.pop('by', '') for it in out)
    for n, it in enumerate(out):
        it.pop('_pos')
        out[n] = dict({'id': 'c40.%04d' % (n + 1)}, **it)
    types = collections.Counter(it['type'] for it in out)
    return out, st, gst, types, by_ct, marks


GLOSS_NOTE = (' In version 1.2 the glosses of %d runs of Greek that the transcription had cut at a mark of doubt or at a line end were joined '
              'and translated again by Claude Sonnet (tools/transcription/ver24_1640.py write).')


def merge_glosses():
    """the joined runs of round 1 (round1/gloss): each replaces the glosses it joins and takes the id of the first (a run that joins
    none takes the next free id); a source is kept only where its first word stands in the run's context, as jbp_gloss.py merge"""
    p = os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json')
    G = json.load(open(p, encoding='utf-8'))
    R = {r['id']: r for f in sorted(glob.glob(os.path.join(RD, 'gloss', 'in', 'g*.json'))) for r in json.load(open(f, encoding='utf-8'))}
    O = [x for f in sorted(glob.glob(os.path.join(RD, 'gloss', 'out', 'g*.json'))) for x in json.load(open(f, encoding='utf-8'))['glosses']]
    T = json.load(open(TEXT, encoding='utf-8')); order = {u['id']: n for n, u in enumerate(T['units'])}
    base = 472   # the glosses of version 1.1 are g1-g472; a run that joins none is g473 on
    new, drop, st = [], set(), collections.Counter()
    for k, x in enumerate(sorted(O, key=lambda x: int(x['id'][1:]))):
        r = R[x['id']]
        if not (x.get('translation') or '').strip(): st['no translation'] += 1; continue
        gid = r['old'][0] if r['old'] else 'g%d' % (base + 1 + sum(1 for y in O[:k] if not R[y['id']]['old']))
        drop |= set(r['old']) | {gid}
        g = {'id': gid, 'unit': r['unit'], 'at': [[r['part'], r['at'][0], r['at'][1]]], 'lang': 'grc', 'text': r['text'], 'translation': x['translation'].strip()}
        src = (x.get('source') or '').strip()
        w = re.findall(r'[a-z]+', src.lower())
        key = (w[0][:3] if re.match(r'\d', src) else w[0][:5]) if w else ''
        if src and key and key in (r['before'] + r['after']).lower(): g['source'] = src
        elif src: st['source not in context'] += 1
        if x.get('note'): g['note'] = x['note']
        t = U_text(T, r['unit'], r['part'])
        assert t[r['at'][0]:r['at'][1]] == r['text'], r['id']
        new.append(g); st['joined runs'] += 1; st['glosses replaced'] += len(r['old'])
    items = [g for g in G['items'] if g['id'] not in drop] + new
    items.sort(key=lambda g: (order[g['unit']], g['at'][0][0] != 't', int(g['at'][0][0][1:]) if g['at'][0][0] != 't' else -1, g['at'][0][1]))
    G['items'] = items; G['date'] = TODAY
    d = G['description'].split(' In version 1.2 ')[0]
    G['description'] = d + GLOSS_NOTE % st['joined runs']
    with open(p, 'w', encoding='utf-8') as f: json.dump(G, f, ensure_ascii=False, separators=(',', ':'))
    return st, len(items)


def U_text(T, uid, part):
    u = next(u for u in T['units'] if u['id'] == uid)
    return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']


def write_mode():
    from mil_collate import mark_data
    items, st, gst, types, by_ct, marks = build_items()
    # the figures the description states
    assert (gst['sample places'], gst['sample places with a word difference'], gst['sample word differences'], gst['sample Greek words'],
            gst['pilot places'], gst['pilot places with a word difference']) == (53, 22, 39, 1055, 26, 8), gst
    assert st['not an item: a summary that 1640 prints in the margin'] == 3 and types['moved after 1640'] == 15
    C = json.load(open(os.path.join(W, 'collate.json'), encoding='utf-8'))
    P2 = json.load(open(os.path.join(RD2, 'places.json'), encoding='utf-8'))
    vc = collections.Counter()
    for kind in ('text', 'note'):
        for d in C[kind]:
            if SCOPE.match(d['unit']): vc[verdict(d)] += 1
    n1 = len(glob.glob(os.path.join(RD, 'out', 'r*.json')))
    R1 = [x for f in sorted(glob.glob(os.path.join(RD, 'out', 'r*.json'))) for x in json.load(open(f, encoding='utf-8'))['readings']]
    R2 = [x for f in sorted(glob.glob(os.path.join(RD2, 'out', 'q*.json'))) for x in json.load(open(f, encoding='utf-8'))['readings']]
    CK = [x for f in sorted(glob.glob(os.path.join(RD2, 'cout', 'c*.json'))) for x in json.load(open(f, encoding='utf-8'))['checks']]
    ckv = collections.Counter(x['verdict'] for x in CK)
    gpop = P2['greek_population']; gread = gst['pilot places'] + gst['sample places']
    desc = (
        "The readings of Grotius's own last edition (Paris: Sébastien Cramoisy, 1640; Naples copy, archive.org bub_gb_N_rOpPIeLwUC) where "
        "Le Clerc's edition of 1724 (this text) differs, in Grotius's text (Books I–VI) and his annotations. Le Clerc's notes (signed "
        "\"Clericus\" or \"Idem\", and his additions inside or at the end of Grotius's notes), his dedication, addresses to the reader and two books, "
        "the Addenda to Book III, the printer's address and the testimonies have no 1640 counterpart and are left out; so is Grotius's "
        "dedication to Bignon, which the 1640 copy lacks. The Analysis is not compared, except at the mark \"præcipuæ\". Green: the words 1724 "
        "adds or changes. Struck through: the words of 1640 that 1724 changes or drops. "
        "Found by tools/transcription/ver24_1640.py: two OCRs of the 1640 scan (its djvu text and a Tesseract reading) collated with this text "
        "as letters only, the spelling of both prints set aside (long s, u and v, i and j, ae and æ, accents, and the common Latin variants). "
        "Where both OCRs read the same real word against 1724, the layer takes their words (%d items, not read on the page). Where they "
        "disagree, where a difference is long, and at the marks of doubt, Claude Sonnet read the 1640 page images (%d places, one crop each). "
        "Claude Opus read %d places on new crops (%d that round 1 found cut or not in the image, or that the corrected leaves added; %d read "
        "again) and checked %d of Claude Sonnet's readings in the text: %d right, %d corrected in capitals only, so no word wrong. Of 40 places the script set aside as OCR noise, read as a control, 2 hide "
        "a word difference (5%%); of 20 places where both OCRs agree with 1724, none does. "
        "Greek: Claude Opus read the Greek on crops at %d places, a pilot of 26 and a random sample of 53 of the other %d. In the sample 22 of "
        "53 places have a word-level difference (39 words of 1,055 in 1724, 3.7%%); in the pilot 8 of 26. Accents and breathings are not compared. "
        "The other %d Greek places are not compared. "
        "Items: %d changed, %d added and %d dropped (words only: spelling, abbreviations, chapter and verse figures, punctuation, capitals and "
        "accents are not compared); %d moved (7 passages that 1640 prints in its Addenda at the end of the annotations, their wording not "
        "compared word by word; 8 Greek passages that 1640 prints in its annotations and 1724 apart, in the Loca praetermissa); %d marks of "
        "doubt in 1724, each with what 1640 reads there, as evidence only: 1640 is another print and does not settle the reading of 1724. "
        "Misprints of 1724 stay as printed and stand as differences. "
        "Not compared: the %d Greek places outside the sample; the wording of the Addenda; %s places the script set aside as OCR noise; "
        "%s places that neither OCR reads well enough; Grotius's summaries, which 1640 prints in the margin and 1724 as sentences of the text "
        "(3 found). Pages: the 1640 numbers, counted from its running heads; the print misnumbers some pages, and the number given is the "
        "printed one where the heads show it.") % (
        by_ct['OCR'], len(R1), len(R2), sum(1 for r in P2['read'] if r['why'] == 'reader'), sum(1 for r in P2['read'] if r['why'].startswith('again')),
        len(CK), ckv['right'], ckv['corrected'], gread, P2['greek_rest'], P2['greek_rest'] - gst['sample places'], types['changed after 1640'], types['added after 1640'], types['dropped after 1640'],
        types['moved after 1640'], types['mark of doubt in 1724'], P2['greek_rest'] - gst['sample places'], '{:,}'.format(vc['noise']), '{:,}'.format(vc['not compared']))
    L = {'format': 'nle-layer/1', 'edition': ED, 'layer': LAYER_ID, 'kind': 'variants',
         'base': 'The Hague: Vaillant and Prevost, 1724, Le Clerc\'s third recension ("Editio adcuratior")',
         'other': 'Paris: Sébastien Cramoisy, 1640, the last edition Grotius saw, the first with his annotations (archive.org bub_gb_N_rOpPIeLwUC)',
         'description': desc, 'items': items}
    with open(LAYER, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, indent=1); f.write('\n')
    # the marks in data.json, which the converter reads back
    E = json.load(open(os.path.join(ROOT, 'editions', ED, 'edition.json'), encoding='utf-8'))
    mark_data(DATA, items, OLD_TITLE, E['viewer']['pageBreak'])
    # the layer in edition.json; the version
    E['layers'] = [l for l in E['layers'] if l['id'] != LAYER_ID] + [MAN_ENTRY]
    E['version'], E['changed'] = VERSION, TODAY
    with open(os.path.join(ROOT, 'editions', ED, 'edition.json'), 'w', encoding='utf-8') as f: json.dump(E, f, ensure_ascii=False, indent=1)
    gs, gn = merge_glosses()
    print('layer', len(items), dict(types)); print('not items', dict(st)); print('greek', gst); print('evidence', dict(by_ct))
    print('verdicts in scope', dict(vc)); print('glosses', dict(gs), gn)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'leaves': leaves_mode()
    elif mode == 'collate': collate_mode()
    elif mode == 'tess': tess_mode()
    elif mode == 'round1': round1_mode()
    elif mode == 'qc': qc_mode()
    elif mode == 'round2': round2_mode()
    elif mode == 'items':
        its, st, gst, types, by_ct, marks = build_items()
        print(len(its), dict(types)); print(dict(st)); print(gst); print(dict(by_ct))
        json.dump(its, open(os.path.join(W, 'items_preview.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    elif mode == 'write': write_mode()
    else: sys.exit('usage: ver24_1640.py leaves | tess | collate | round1 | qc | round2 | items | write')
