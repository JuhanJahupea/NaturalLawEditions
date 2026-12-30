# tho_changes.py <mode>: the changes layer of Thomasius, Institutiones jurisprudentiae divinae (Frankfurt and Leipzig 1688; edition
# thomasius-institutiones-1688) against the seventh edition (Halle 1730, two years after Thomasius's death in 1728), with the second (Halle 1694)
# to date each change. Job 15 of docs/handoff-open-problems/CHANGES_LAYERS.md. Run with python3 -I (the OCR is downloaded data).
# Witnesses (archive.org djvu OCR, each in its own folder under work/):
#   1730a  bub_gb_B63jMMFThlwC   Halle 1730, the Naples copy (Google scan, ABBYY OCR)       work/tho1730a/ocr/
#   1730b  bub_gb_H_zZA315MYsC   Halle 1730, the Florence copy (Google scan, ABBYY OCR)     work/tho1730b/ocr/
#   1694   gri_33125010840649    Halle 1694, the Getty copy (Tesseract OCR)                  work/tho1694/ocr/
# Modes:
#   collate   each witness read as a token stream (lines with boxes from the djvu XML; the running head, "Digitized by Google", words
#             of one letter (the note calls) left out; a word divided at a line end joined where the joined form is a word of the
#             1688 text); the 1688 text (the units of text.json in order) aligned with it as a whole (anchors: 5-grams found once in
#             each, kept in order; difflib between them). The notes that the later editions add at the foot of the page are found
#             by the alignment (a block of lines at the foot of a page that the 1688 text does not match, after a catchword or
#             opening with a note call) and taken out of the stream; the body is aligned again. Then the places where the two 1730
#             copies differ from 1688 are judged (Judge.kind: same, ocr, spelling, division, confirmed, read, dropped, greek,
#             vernacular, head, title, summary, end matter). The OCR's letter confusions are learned from the places where one copy
#             reads the 1688 word; a place where one copy lacks the page (a leaf without OCR) is judged by the other copy alone. The
#             alignment is cached in work/tho_changes/align.pkl (--fresh recomputes it). Writes work/tho_changes/collate.json.
#   prep      round 1 for the readers (Claude Sonnet, THO_CHANGES_READ_PROMPT.md): the places of kind read and dropped, and 60
#             controls drawn from the places the script settles (40 ocr, 20 confirmed), each with a crop of the 1730 page (archive.org
#             page images at 1600 px, work/tho_changes/img/), the 1688 context and the OCR of both copies; 25 a batch. Crops of the
#             confirmed places too (for tho_ahnert.py). Writes work/tho_changes/read1/ (crops/, in/cNN.txt, items.json,
#             allcrops.json, jobs.json); the readers write read1/out/cNN.json.
#   prep2     round 2: a Claude Opus check of about a third of round 1 (THO_CHANGES_CHECK_PROMPT.md), the dating of each change by
#             1694 (its OCR, else a crop of the 1694 page read by Claude Sonnet, THO_CHANGES_DATE_PROMPT.md, with 20 controls of the
#             OCR dating) and first readings of the places round 1 did not read (the confirmed places, and the ocr places where both
#             copies read the same other words). Writes work/tho_changes/read2/; the readers write read2/out/kNN.json and dNN.json.
#   layer <date> [--write]   the variants layer layers/changes-1730.json from both rounds (the check's reading stands where it
#             read the place; a place is listed when the 1730 reading differs from the 1688 words beyond spelling, word division
#             and abbreviation: norm_same), and its marks in work/tho/tho88_data.json (mil_collate.mark_data), which
#             tools/convert_thomasius_institutiones_1688.py reads back. Run after tho88_data.py and before the converter.
#   Not compared: Greek, German and French (the OCR fails there); the headings of books and chapters; the notes, the chapter
#   summaries and the Quaestio de definitione favorabilium et odiosorum that the later editions add (they need a transcription, not
#   a collation); the German Programma of 1691 and the index of 1730 (left out of the layer).
import bisect, collections, difflib, html, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK

ED = 'thomasius-institutiones-1688'
OUTD = os.path.join(WORK, 'tho_changes')
WIT = {'1730a': ('bub_gb_B63jMMFThlwC', os.path.join(WORK, 'tho1730a', 'ocr', 'bub_gb_B63jMMFThlwC_djvu.xml'), 'Halle 1730, Naples copy'),
       '1730b': ('bub_gb_H_zZA315MYsC', os.path.join(WORK, 'tho1730b', 'ocr', 'bub_gb_H_zZA315MYsC_djvu.xml'), 'Halle 1730, Florence copy'),
       '1694': ('gri_33125010840649', os.path.join(WORK, 'tho1694', 'ocr', 'gri_33125010840649_djvu.xml'), 'Halle 1694, Getty copy')}
LINK = 'https://archive.org/details/%s/page/n%d/mode/1up'
WORDRE = re.compile(r'[^\W\d_](?:[^\W\d_]|[\u0300-\u036f])*')   # a word: letters, with the combining marks of the 1688 text (m̃, ẽ)
LET = re.compile(r'[^\W\d_]{2,}')
NOTE_CALL = re.compile(r'^\W{0,3}[(\[{]\s*[a-zA-Z*]{1,2}\s*[)\]}>]|^\W{0,3}[a-z]{1,2}\s*\)|^\W{0,3}[Aa]d\s*[$§S5]\s*\.')
HEADING = re.compile(r'caput|cap\.|summari|liber|libri|^\W*lib\.|finis|index', re.I)


def fold(w):
    """A word in the form in which the prints and the OCR are compared: accents off, lower case, long s and f as one letter (the OCR
    reads long s as f), u and v, i and j as one, the ligatures as two letters, the abbreviation -bꝰ as -bus."""
    w = unicodedata.normalize('NFD', w.replace('ꝰ', 'us').replace('ſ', 's'))
    out = []
    for k, c in enumerate(w):
        if c == '\u0303':   # the stroke of an abbreviation: m or n after a vowel, mm or nn on m or n
            prev = out[-1].lower() if out else ''
            nxt = next((d.lower() for d in w[k + 1:] if not unicodedata.combining(d)), '')
            if prev in ('m', 'n'): out.append(prev)
            elif prev: out.append('m' if not nxt or nxt in 'bpm' else 'n')
        elif not unicodedata.combining(c): out.append(c)
    w = ''.join(out).lower()
    return w.replace('æ', 'ae').replace('œ', 'oe').replace('s', 'f').replace('v', 'u').replace('j', 'i')


# ---------- the 1688 text ----------
def base_tokens():
    """The units of text.json and the 1688 tokens in order: (folded, unit, start, end). The titles of books and chapters stand
    before their first unit as units "title:<key>" (they are aligned, not compared)."""
    J = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8')); T = J['units']
    first = {}
    for u in T:
        for key in (u['div'], '%s.%s' % (u['div'], u['chap'])):
            first.setdefault(key, u['id'])
    before = collections.defaultdict(list)
    for key, t in J['titles'].items():
        if key in first: before[first[key]].append(('title:' + key, re.sub(r'<[^>]+>', '', t)))
    toks = []
    for u in T:
        for uid, t in before.get(u['id'], []) + [(u['id'], u.get('text', ''))]:
            for m in WORDRE.finditer(t):
                f = fold(m.group())
                if '\u0303' in unicodedata.normalize('NFD', m.group()) and f[-1:] in 'mn':   # a stroke at the word's end: m or n, as the
                    alt = f[:-1] + ('n' if f[-1] == 'm' else 'm')                         # collection's Latin has it (nõ: non, tamẽ: tamen)
                    if STROKE_V is not None and STROKE_V.get(alt, 0) > STROKE_V.get(f, 0): f = alt
                if len(f) >= 2: toks.append((f, uid, m.start(), m.end()))
    return T, toks


STROKE_V = None   # set by base_tokens' callers that have the vocabulary (collate, load_witnesses)


# ---------- a witness ----------
class Witness:
    def __init__(self, key, vocab):
        self.key = key; self.item, path, self.label = WIT[key]
        x = open(path, encoding='utf-8', errors='replace').read()
        self.leaves = []   # per leaf: (width, height, [[(word, box)]])
        for obj in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
            wd = int(re.search(r'width="(\d+)"', obj).group(1)); ht = int(re.search(r'height="(\d+)"', obj).group(1))
            lines = []
            for l in re.findall(r'<LINE[^>]*>(.*?)</LINE>', obj, re.S):
                ws = []
                for c, t in re.findall(r'<WORD coords="([^"]*)"[^>]*>([^<]*)</WORD>', l):
                    a = list(map(int, c.split(',')[:4]))
                    ws.append((html.unescape(t), (a[0], min(a[1], a[3]), a[2], max(a[1], a[3]))))
                if ws and not re.search(r'Digiti[sz]ed|Google|GoogI', ' '.join(w for w, _ in ws)): lines.append(ws)
            self.leaves.append((wd, ht, lines))
        self.head = {}   # leaf -> the lines of its running head (the first line, and the second when it is also in capitals)
        for lf, (wd, ht, lines) in enumerate(self.leaves):
            hs = set()
            for li in range(min(2, len(lines))):
                t = ' '.join(w for w, _ in lines[li]); letters = [c for c in t if c.isalpha()]
                up = sum(c.isupper() for c in letters) / max(1, len(letters))
                if len(lines[li]) <= 12 and ((li == 0 and any(c.isdigit() for c in t)) or (up > 0.6 and len(letters) >= 4) or len(letters) <= 2):
                    hs.add(li)
                else: break
            if hs: self.head[lf] = hs
        self.vocab = vocab
        self.notes = {}   # leaf -> first line of the note block
        self.build()

    def text(self, lf, li): return ' '.join(w for w, _ in self.leaves[lf][2][li])

    def x0(self, lf, li):
        for w, b in self.leaves[lf][2][li]:
            if LET.search(w): return b[0]
        return self.leaves[lf][2][li][0][1][0]

    def build(self):
        """The token stream: (folded, leaf, line, word[, leaf2, line2, word2] for a word joined across a line end)."""
        raw = []
        for lf, (wd, ht, lines) in enumerate(self.leaves):
            nb = self.notes.get(lf, len(lines))
            for li in range(len(lines)):
                if li in self.head.get(lf, ()) or li >= nb: continue
                for wi, (w, _) in enumerate(lines[li]):
                    w = re.sub(r'(?<=[^\W\d_])&(?=[^\W\d_])', 'ct', w)   # the ct ligature read as &, or as £ before its t
                    w = re.sub(r'£(?=t)', 'c', w)
                    for m in WORDRE.finditer(w):
                        raw.append((fold(m.group()), lf, li, wi, w))
        out = []; i = 0
        while i < len(raw):
            t = raw[i]
            if i + 1 < len(raw) and re.search(r'[-¬=]\W*$', t[4]) and (raw[i + 1][1], raw[i + 1][2]) != (t[1], t[2]) \
                    and (self.vocab.get(t[0] + raw[i + 1][0], 0) > 0 or (raw[i + 1][4][:1].islower() and WORDRE.findall(t[4])[-1] == WORDRE.findall(t[4].rstrip('-¬= '))[-1])):
                out.append((t[0] + raw[i + 1][0], t[1], t[2], t[3], raw[i + 1][1], raw[i + 1][2], raw[i + 1][3])); i += 2; continue
            out.append(t[:4]); i += 1
        self.toks = [t for t in out if len(t[0]) >= 2]
        self.words = [t[0] for t in self.toks]

    def original(self, j1, j2):
        out = []; seen = set()
        for t in self.toks[j1:j2]:
            for k in ((t[1], t[2], t[3]),) + (((t[4], t[5], t[6]),) if len(t) > 4 else ()):
                if k not in seen: seen.add(k); out.append(self.leaves[k[0]][2][k[1]][k[2]][0])
        return ' '.join(out)


# ---------- alignment of two token lists ----------
def align(A, B, n=5):
    """A, B: lists of folded tokens. Returns m: for each index of A the index of B it is matched with (equal tokens), or None."""
    def grams(X):
        c = collections.Counter(); first = {}
        for i in range(len(X) - n + 1):
            g = tuple(X[i:i + n]); c[g] += 1; first.setdefault(g, i)
        return c, first
    ca, fa = grams(A); cb, fb = grams(B)
    pairs = sorted((fa[g], fb[g]) for g in ca if ca[g] == 1 and cb.get(g) == 1)
    # the longest chain increasing in both
    tails, tidx, prev = [], [], [None] * len(pairs)
    for k, (i, j) in enumerate(pairs):
        p = bisect.bisect_left(tails, j)
        if p == len(tails): tails.append(j); tidx.append(k)
        else: tails[p] = j; tidx[p] = k
        prev[k] = tidx[p - 1] if p > 0 else None
    chain = []; k = tidx[-1] if tidx else None
    while k is not None: chain.append(pairs[k]); k = prev[k]
    chain.reverse()
    m = [None] * len(A)
    # anchors: n tokens each; between anchors difflib (blocks of two tokens or more, or one where the gap is one to one)
    pts = []
    for i, j in chain:
        if pts and i < pts[-1][0] + n: continue
        pts.append((i, j))
    prev_i, prev_j = 0, 0
    for i, j in pts + [(len(A), len(B))]:
        if j < prev_j: continue
        ga, gb = A[prev_i:i], B[prev_j:j]
        if ga and gb and len(ga) * len(gb) < 4e7:
            sm = difflib.SequenceMatcher(None, ga, gb, autojunk=False)
            for bl in sm.get_matching_blocks():
                if bl.size >= 2 or (bl.size == 1 and (len(ga) <= 3 and len(gb) <= 3 or len(ga[bl.a]) >= 7)):
                    for k in range(bl.size): m[prev_i + bl.a + k] = prev_j + bl.b + k
        if i < len(A):
            for k in range(n):
                if i + k < len(A) and j + k < len(B): m[i + k] = j + k
        prev_i, prev_j = i + n, j + n
    return m


def opcodes(A, B, m):
    """(tag, i1, i2, j1, j2) over A from the matches m: equal runs, and between them replace / delete / insert."""
    ops = []; i = 0; pj = 0
    while i < len(A):
        if m[i] is not None:
            j = m[i]
            if j > pj: ops.append(('insert', i, i, pj, j))
            k = i
            while k + 1 < len(A) and m[k + 1] is not None and m[k + 1] == m[k] + 1: k += 1
            ops.append(('equal', i, k + 1, j, m[k] + 1)); pj = m[k] + 1; i = k + 1; continue
        k = i
        while k < len(A) and m[k] is None: k += 1
        nj = m[k] if k < len(A) else len(B)
        ops.append(('replace' if nj > pj else 'delete', i, k, pj, max(pj, nj))); pj = max(pj, nj); i = k
    if pj < len(B): ops.append(('insert', len(A), len(A), pj, len(B)))
    return ops


# ---------- the note blocks ----------
def find_notes(W, A, m):
    """For each leaf, the first line of the block of notes at its foot, from the alignment of the whole stream: the lines from there
    to the foot match no 1688 word (or very few), and the block opens with a note call or follows a catchword (a short line at the
    right, or a line that ends in a § number at the right)."""
    hit = collections.Counter(); tot = collections.Counter()
    matched = set(j for j in m if j is not None)
    for j, t in enumerate(W.toks):
        tot[(t[1], t[2])] += 1
        if j in matched: hit[(t[1], t[2])] += 1
    notes = {}
    for lf, (wd, ht, lines) in enumerate(W.leaves):
        n = len(lines)
        share = [hit[(lf, li)] / tot[(lf, li)] if tot[(lf, li)] else None for li in range(n)]
        # the block: from the foot up, lines that match little; a last line (catchword, signature) may be anything short
        end = n
        if n and len(LET.findall(W.text(lf, n - 1))) <= 4: end = n - 1
        s = end
        while s > 2 and (share[s - 1] is None or share[s - 1] < 0.34): s -= 1
        if s >= end: continue
        # the opening of the block: after a catchword line in it (the 1730 print sets the catchword above the notes); else the first
        # line that opens with a note call; else after a line that ends in a catchword (a § number and a word part at the right)
        def catch(k):
            t = W.text(lf, k)
            return W.x0(lf, k) > 0.33 * wd and len(LET.findall(t)) <= 4 and not HEADING.search(t)
        def tail(k):
            return bool(re.search(r'\d{1,3}\W{0,3}\s*[^\W\d_]{0,6}\W{0,2}$', W.text(lf, k))) and W.leaves[lf][2][k][-1][1][2] > 0.8 * wd
        start = None
        for k in range(max(1, s - 1), end - 1):
            if catch(k): start = k + 1; break
        if start is None:
            for k in range(s, end):
                if NOTE_CALL.search(W.text(lf, k)): start = k; break
        if start is None:
            for k in range(max(1, s - 1), end):
                if tail(k): start = k + 1; break
        if start is not None and start < n: notes[lf] = start
    return notes


def drop_catchwords(W):
    """The catchword (or signature) at the end of the body of each page: the last body line if it is short and at the right."""
    for lf, (wd, ht, lines) in enumerate(W.leaves):
        nb = W.notes.get(lf, len(lines))
        if nb == 0: continue
        li = nb - 1
        if li >= 1 and W.x0(lf, li) > 0.33 * wd and len(LET.findall(W.text(lf, li))) <= 4 and not HEADING.search(W.text(lf, li)):
            W.notes[lf] = li


def witness(key, A, vocab):
    W = Witness(key, vocab)
    m = align(A, W.words)
    W.notes = find_notes(W, A, m)
    drop_catchwords(W)
    W.build()
    return W


def vocabulary():
    """Folded words of the 1688 text and of the collection's other Latin texts, with their counts."""
    V = collections.Counter()
    for ed in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
        f = os.path.join(ROOT, 'editions', ed, 'edition.json'); t = os.path.join(ROOT, 'editions', ed, 'text.json')
        if not os.path.exists(f) or not os.path.exists(t): continue
        if json.load(open(f, encoding='utf-8')).get('lang') != 'la': continue
        for u in json.load(open(t, encoding='utf-8'))['units']:
            for x in [u.get('text', '')] + [n.get('text', '') for n in u.get('notes', [])]:
                V.update(fold(w) for w in WORDRE.findall(x))
    return V


# ---------- the places where the 1730 copies differ from 1688 ----------
def ortho(w):
    """A folded word with the period spellings taken as one: ae, oe and e; y and i; ph, th, ch and f, t, c; h dropped; ti and ci
    before a vowel; double letters single; mpt and mt; quum and cum; the -q; abbreviation of -que."""
    if w.endswith('q'): w += 'ue'
    w = w.replace('ae', 'e').replace('oe', 'e').replace('y', 'i').replace('ph', 'f').replace('th', 't').replace('ch', 'c').replace('k', 'c')
    w = w.replace('h', '')
    w = re.sub(r'ti(?=[aeiou])', 'ci', w)
    w = re.sub(r'(.)\1+', r'\1', w)
    return w.replace('mpt', 'mt').replace('mpf', 'mf').replace('quum', 'cum').replace('qu', 'cu')


def places(n, ms):
    """The 1688 token ranges where some witness of ms does not read the same tokens: [(i1, i2)] (i1 == i2: words a witness adds
    between tokens i1-1 and i1). The token before and the token after each range are matched in every witness."""
    iv = []
    for m in ms:
        i = 0
        while i < n:
            if m[i] is None:
                k = i
                while k < n and m[k] is None: k += 1
                iv.append((i, k)); i = k; continue
            if i > 0 and m[i - 1] is not None and m[i] > m[i - 1] + 1: iv.append((i, i))
            i += 1
    iv.sort()
    out = []
    for a, b in iv:
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b)); continue
        out.append((a, b))
    return out


def ratio(a, b): return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


GREEK = re.compile(r'[\u0370-\u03ff\u1f00-\u1fff]')
VERN = {fold(w) for w in ('und der das ich nicht zu mit den dem ein eine ist sie wir auch auf daß dass von sich so wie wann wenn '
                          'aber oder als hat haben wird werden sein seyn ihr ihre ihm ihn man nach noch nur gar sehr diese dieser '
                          'le la les une un qu il ils du au aux sont pas cette ce elle nous vous leur ont fait').split()}


def learn_confusions(A, Ws, ms):
    """Letter differences the OCR makes: from the places where one 1730 copy reads the 1688 words and the other does not."""
    conf = collections.Counter()
    for i1, i2 in places(len(A), [ms['1730a'], ms['1730b']]):
        X = A[i1:i2]; ra, rb = (read_tokens(Ws[k], ms[k], i1, i2) for k in ('1730a', '1730b'))
        if ra is None or rb is None: continue
        x = ''.join(X)
        for r, o in ((ra, rb), (rb, ra)):
            if o == X and r and len(r) <= len(X) + 2:
                conf.update((x[a:b], ''.join(r)[c:d]) for t, a, b, c, d in difflib.SequenceMatcher(None, x, ''.join(r), autojunk=False).get_opcodes() if t != 'equal')
    return {k: v for k, v in conf.items() if v >= 3}


def read_tokens(W, m, i1, i2):
    j = stream_range(W, m, i1, i2)
    return None if j is None else W.words[j[0]:j[1]]


def para_start(W, j):
    """Whether the stream token j opens a paragraph: the first word of its line (after a § number), the line indented or opening
    with a § sign or a number."""
    import statistics
    t = W.toks[j]; lf, li, wi = t[1], t[2], t[3]; line = W.leaves[lf][2][li]
    if any(LET.search(w) and not re.search(r'[\d§]', w) and len(w) > 3 for w, _ in line[:wi]): return False
    xs = [W.x0(lf, k) for k in range(len(W.leaves[lf][2])) if k not in W.head.get(lf, ())]
    return W.x0(lf, li) - statistics.median(xs) > 0.015 * W.leaves[lf][0] or bool(re.match(r'\W{0,2}[§\d]', line[0][0]))


def stream_range(W, m, i1, i2, reach=1):
    """The tokens of a witness stream between the matched 1688 tokens around i1..i2: (j1, j2), or None. reach: how far to look for a
    matched token on either side (1 for the 1730 copies, whose places are bounded by matched tokens; 60 for 1694)."""
    lo = next((k for k in range(i1 - 1, max(-1, i1 - 1 - reach), -1) if m[k] is not None), None) if i1 > 0 else -1
    hi = next((k for k in range(i2, min(len(m), i2 + reach)) if m[k] is not None), None) if i2 < len(m) else len(m)
    if lo is None or hi is None: return None
    j1 = m[lo] + 1 if lo >= 0 else 0; j2 = m[hi] if hi < len(m) else len(W.words)
    return (j1, j2) if j2 >= j1 else None


class Judge:
    """conf: the letter differences the OCR makes, with their counts (learn_confusions). A difference counted 20 times or more is
    systematic: both copies make it at the same place as often as not."""
    HI = 20

    def __init__(self, conf, V, heads):
        self.conf, self.V, self.heads = conf, V, heads
        self.hi = {k for k, v in conf.items() if v >= self.HI}

    def ops(self, x, r):
        return [(x[i1:i2], r[j1:j2], i1, i2) for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, x, r, autojunk=False).get_opcodes() if t != 'equal']

    def lo_op(self, a, b):
        if self.conf.get((a, b), 0): return True
        return len(a) == len(b) > 1 and all(p == q or self.conf.get((p, q), 0) for p, q in zip(a, b))

    def hi_op(self, a, b):
        """a read as b by a chain of systematic differences (up to 8 letters on either side)."""
        if (a, b) in self.hi: return True
        if len(a) > 8 or len(b) > 8: return False
        memo = {}
        def can(i, j):
            if i == len(a) and j == len(b): return True
            if (i, j) not in memo:
                memo[(i, j)] = any((a[i:p] == b[j:q] or (a[i:p], b[j:q]) in self.hi) and can(p, q)
                                   for p in range(i, min(len(a), i + 3) + 1) for q in range(j, min(len(b), j + 3) + 1) if (p, q) != (i, j))
            return memo[(i, j)]
        return can(0, 0)

    def explained(self, x, r, hi=False):
        """r is x as the OCR misreads it: every letter difference one the OCR makes (hi: a chain of systematic ones)."""
        if x == r: return True
        if len(r) > len(x) * 1.6 + 3 or len(r) < len(x) * 0.5 - 2: return False
        f = self.hi_op if hi else self.lo_op
        return all(f(p, q) for p, q, _, _ in self.ops(x, r))

    def evidence(self, X, a, b):
        """Signs, seen in both copies, that the 1730 print differs from 1688 here: a word of the collection that both read and that
        is no systematic misreading of a 1688 word of the place (+); a 1688 word of three letters or more that neither copy has,
        where both have fewer words or nothing like it (-); the same letter difference of four letters or more in both (~)."""
        V = self.V; out = []
        for w in sorted(set(a) & set(b) - set(X)):
            if V.get(w, 0) >= 3 and len(w) >= 2 and not any(self.explained(x, w, True) for x in X) and w not in self.heads: out.append('+' + w)
        for x in X:
            if len(x) >= 3 and x not in a and x not in b and not any(self.explained(x, w) or ratio(x, w) >= 0.67 for w in a + b) \
                    and not any(x.startswith(w) or w.startswith(x) for w in a + b if len(w) >= 3) and all(x not in ''.join(r) for r in (a, b)) \
                    and ((len(a) < len(X) and len(b) < len(X)) or all(ratio(x, w) < 0.4 for w in a + b)):
                out.append('-' + x)
        x, ra, rb = ''.join(X), ''.join(a), ''.join(b)
        oa = [o for o in self.ops(x, ra) if not self.hi_op(o[0], o[1])]; ob = [o for o in self.ops(x, rb) if not self.hi_op(o[0], o[1])]
        for p in oa:
            for q in ob:
                if p[2] <= q[3] + 1 and q[2] <= p[3] + 1 and max(len(p[0]), len(p[1]), len(q[0]), len(q[1])) >= 4:
                    if (not p[1] and not q[1]) or (p[1] and q[1] and ratio(p[1], q[1]) >= 0.6):
                        out.append('~' + x[min(p[2], q[2]):max(p[3], q[3])] + '>' + p[1]); break
        return out

    def kind(self, X, a, b, vern=False):
        """The kind of a place: X the 1688 tokens, a and b what the two 1730 copies read there (folded tokens; None: not aligned).
          greek       Greek in the 1688 words (the OCR does not read Greek): not compared
          vernacular  German (in Fraktur) or French around the place: not compared (the OCR fails there)
          head        words a copy adds that are a running head, a title or a catchword
          same        one copy reads the 1688 tokens: the other's OCR fails there
          division    the same letters, divided otherwise
          spelling    a period spelling only (ortho())
          dropped     neither copy has anything there
          ocr         both copies read the same, a systematic misreading of the 1688 words; or the copies differ, one is an OCR
                      misreading of the 1688 words, and nothing in both points to another word; or no sign in both (evidence())
          confirmed   both copies read the same words, all words of the collection, not a systematic misreading
          read        the copies differ and a sign points to other words: to be read on the page image"""
        R = [r for r in (a, b) if r is not None]
        if not R: return 'unaligned', []
        if any(GREEK.search(w) for w in X): return 'greek', []
        if vern: return 'vernacular', []
        if any(r == X for r in R): return 'same', []
        x = ''.join(X)
        if any(''.join(r) == x for r in R): return 'division', []
        if all(not r for r in R): return 'dropped', ['-' + w for w in X]
        if not X and all(not r or sum(w in self.heads for w in r) >= 0.6 * len(r) for r in R): return 'head', []
        if any(ortho(''.join(r)) == ortho(x) for r in R) or (len(R) == 2 and a == b and len(X) == len(a) and all(ortho(p) == ortho(q) for p, q in zip(X, a))):
            return 'spelling', []
        if len(R) == 1:
            if self.explained(x, ''.join(R[0])): return 'ocr', []
            r = R[0]; ev = [w for w in sorted(set(r) - set(X)) if self.V.get(w, 0) >= 3 and not any(self.explained(y, w, True) for y in X)]
            return ('read', ['?one copy'] + ['+' + w for w in ev]) if ev or len(X) != len(r) else ('ocr', [])
        if a == b:
            if self.explained(x, ''.join(a), True): return 'ocr', []
            if all(self.V.get(w, 0) for w in a): return 'confirmed', ['=' + ' '.join(a)]
            if self.explained(x, ''.join(a)): return 'ocr', []   # the same misreading in both copies (or a misprint of 1730)
            return 'read', ['=' + ' '.join(a)]
        ev = self.evidence(X, a, b)
        if not ev: return 'ocr', []
        if (self.explained(x, ''.join(a)) or self.explained(x, ''.join(b))) and not any(e[0] == '+' for e in ev): return 'ocr', []
        return 'read', ev


def collate():
    os.makedirs(OUTD, exist_ok=True)
    global STROKE_V
    V = vocabulary(); STROKE_V = V; T, A = base_tokens(); Af = [t[0] for t in A]
    import pickle
    Ws = {}; ms = {}; pk = os.path.join(OUTD, 'align.pkl')
    if os.path.exists(pk) and '--fresh' not in sys.argv:   # the alignment of an earlier run (it takes some minutes)
        S = pickle.load(open(pk, 'rb'))
        assert S['base'] == Af, 'the 1688 text changed: run collate --fresh'
        for k in WIT:
            W = Witness(k, V); W.notes = S['notes'][k]; W.head = S['heads'][k]; W.build(); Ws[k] = W; ms[k] = S['ms'][k]
    else:
        for k in WIT:
            Ws[k] = witness(k, Af, V); ms[k] = align(Af, Ws[k].words)
        pickle.dump({'base': Af, 'ms': ms, 'notes': {k: Ws[k].notes for k in Ws}, 'heads': {k: Ws[k].head for k in Ws}}, open(pk, 'wb'))
    heads = collections.Counter()
    for k in ('1730a', '1730b'):
        W = Ws[k]
        for lf, hs in W.head.items():
            for li in hs: heads.update(fold(w) for w in WORDRE.findall(W.text(lf, li)))
    for t in A:
        if t[1].startswith('title:'): heads[t[0]] += 1
    heads.update(['caput', 'cap', 'lib', 'liber', 'libri', 'summaria', 'inftit', 'iurifpr', 'iurifprud', 'diu'])   # and the signature line
    conf = learn_confusions(Af, Ws, ms)
    J = Judge(conf, V, heads)
    out = []; cnt = collections.Counter()
    one = {k: places(len(Af), [ms[k]]) for k in ('1730a', '1730b')}

    def broken(k, r, X):   # a copy that lacks the place: a leaf without OCR (missing or blank) in it, or far fewer words
        if r is None: return True
        lv = [t[1] for t in Ws[k].toks[r[0]:r[1]]] or [Ws[k].toks[min(r[0], len(Ws[k].toks) - 1)][1]]
        if any(not Ws[k].leaves[lf][2] for lf in range(min(lv), max(lv) + 1)): return True
        return r[1] - r[0] < 0.4 * len(X)

    work = collections.deque(places(len(Af), [ms['1730a'], ms['1730b']]))
    while work:
        item = work.popleft()
        i1, i2 = item[:2]; only = item[2] if len(item) > 2 else None
        X = Af[i1:i2]; R = {}
        for k in ('1730a', '1730b'): R[k] = stream_range(Ws[k], ms[k], i1, i2)
        if only is None and i2 - i1 > 12:
            bad = [k for k in ('1730a', '1730b') if broken(k, R[k], X)]
            if len(bad) == 1:   # judge the place by the other copy alone, in the smaller places of its own alignment
                good = '1730b' if bad == ['1730a'] else '1730a'
                sub = [(c, d, good) for c, d in one[good] if c >= i1 and d <= i2 and not (c == d and c in (i1, i2))]
                cnt['one copy, split'] += 1; work.extendleft(reversed(sub)); continue
        if only: R = {k: (R[k] if k == only else None) for k in R}
        a, b = (None if R[k] is None else Ws[k].words[R[k][0]:R[k][1]] for k in ('1730a', '1730b'))
        ctx = Af[max(0, i1 - 6):i2 + 6]
        vern = sum(w in VERN for w in ctx) >= max(3, 0.25 * len(ctx)) or any('ß' in w for w in ctx)   # German or French words (Latin homographs left out)
        kind, ev = J.kind(X, a, b, vern)
        if any(A[i][1].startswith('title:') for i in range(i1, max(i2, i1 + 1)) if i < len(A)) and kind not in ('same', 'ocr'): kind = 'title'
        if kind == 'read' and i2 - i1 <= 4 and a is not None and len(a) > 30:
            if i1 >= len(A) - 1: kind = 'end matter'   # the index
            elif 'summaria' in a[:12] or (i1 < len(A) and re.fullmatch(r'[IV]+\.\d+\.1', A[i1][1]) and A[i1][2] < 12): kind = 'summary'
        cnt[kind] += 1
        if kind in ('same', 'division', 'unaligned', 'head', 'title'): continue   # the ocr places are kept: controls are drawn from them
        r94 = stream_range(Ws['1694'], ms['1694'], i1, i2, reach=60)
        k0 = min(i1, len(A) - 1)
        rec = {'i1': i1, 'i2': i2, 'kind': kind, 'ev': ev, 'unit': A[k0][1],
               'units': sorted({A[i][1] for i in range(i1, i2)}, key=lambda u: i1) if i2 > i1 else [A[k0][1]],
               'at': [A[i1][2], A[i2 - 1][3]] if i2 > i1 else ([A[i1][2], A[i1][2]] if i1 < len(A) else None),
               'x': ' '.join(X)}
        if i2 == i1 and i1 > 0 and not A[i1 - 1][1].startswith('title:'):   # words added after the last word before them
            k = '1730a' if R['1730a'] is not None else '1730b'
            if i1 < len(A) and A[i1][1] != A[i1 - 1][1] and not A[i1][1].startswith('title:') and R[k] and R[k][1] > R[k][0] and para_start(Ws[k], R[k][0]):
                pass   # words that open a new paragraph of 1730, before the first word of the next §: they stand at its start
            else:
                rec['unit'] = A[i1 - 1][1]; rec['units'] = [A[i1 - 1][1]]; rec['at'] = [A[i1 - 1][3], A[i1 - 1][3]]
        for k in ('1730a', '1730b'):
            if R[k] is not None: rec[k] = {'j': list(R[k]), 'ocr': Ws[k].original(*R[k]), 'leaves': sorted({t[1] for t in Ws[k].toks[R[k][0]:R[k][1]]})}
        if r94 is not None:
            rec['1694'] = {'j': list(r94), 'ocr': Ws['1694'].original(*r94)[:600], 'words': ' '.join(Ws['1694'].words[r94[0]:r94[1]])[:600]}
        out.append(rec)
    res = {'counts': dict(cnt), 'witnesses': {k: {'item': WIT[k][0], 'label': WIT[k][2], 'tokens': len(Ws[k].words),
                                                  'matched': sum(1 for j in ms[k] if j is not None), 'note leaves': len(Ws[k].notes)} for k in WIT},
           'base tokens': len(Af), 'confusions': len(conf), 'places': out}
    json.dump(res, open(os.path.join(OUTD, 'collate.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('places', sum(cnt.values()), dict(cnt.most_common()))
    print({k: v for k, v in res['witnesses'].items()})
    return res


# ---------- prep: the reader's batches (round 1) ----------
IMG = {k: os.path.join(WORK, 'tho_changes', 'img', k) for k in WIT}
RD = os.path.join(OUTD, 'read1')


def load_witnesses():
    import pickle
    global STROKE_V
    V = vocabulary(); STROKE_V = V; T, A = base_tokens(); S = pickle.load(open(os.path.join(OUTD, 'align.pkl'), 'rb'))
    Ws = {}
    for k in WIT:
        W = Witness(k, V); W.notes = S['notes'][k]; W.head = S['heads'][k]; W.build(); Ws[k] = W
    return V, T, A, Ws, S['ms']


def fetch(key, leaves):
    """The page images of the leaves (archive.org, 1600 px wide), downloaded once, eight at a time."""
    import subprocess
    os.makedirs(IMG[key], exist_ok=True)
    todo = [lf for lf in sorted(set(leaves)) if not (os.path.exists(os.path.join(IMG[key], 'n%d.jpg' % lf)) and os.path.getsize(os.path.join(IMG[key], 'n%d.jpg' % lf)) > 5000)]
    if not todo: return
    lst = os.path.join(IMG[key], 'todo.txt')
    with open(lst, 'w') as f:
        for lf in todo: f.write('https://archive.org/download/%s/page/n%d_w1600.jpg %s\n' % (WIT[key][0], lf, os.path.join(IMG[key], 'n%d.jpg' % lf)))
    subprocess.run('xargs -P 8 -n 2 sh -c \'curl -sfL --retry 4 -o "$1" "$0"\' < %s' % lst, shell=True)


def spans_of(W, j1, j2, pad=1):
    """[(leaf, first line, last line)] of the stream tokens j1..j2 (and pad tokens on either side)."""
    by = collections.defaultdict(set)
    for t in W.toks[max(0, j1 - pad):min(len(W.toks), j2 + pad)]:
        by[t[1]].add(t[2])
        if len(t) > 4: by[t[4]].add(t[5])
    return [(lf, min(v), max(v)) for lf, v in sorted(by.items())]


def crop(W, key, spans, maxw=1500):
    from PIL import Image
    out = []
    for lf, lo, hi in spans:
        wd, ht, lines = W.leaves[lf]
        top = max([-1] + list(W.head.get(lf, ()))) + 1; bot = W.notes.get(lf, len(lines)) - 1
        lo = max(top, min(lo, lo - 1)); hi = min(max(bot, hi), hi + 1)   # a line of context above and below, in the text block
        boxes = [b for li in range(lo, hi + 1) for _, b in lines[li]]
        x0 = min(b[0] for b in boxes); x1 = max(b[2] for b in boxes); y0 = min(b[1] for b in boxes); y1 = max(b[3] for b in boxes)
        lh = (y1 - y0) / max(1, hi - lo + 1)
        im = Image.open(os.path.join(IMG[key], 'n%d.jpg' % lf)); f = im.width / wd
        box = (max(0, int((x0 - 0.8 * lh) * f)), max(0, int((y0 - 0.5 * lh) * f)), min(im.width, int((x1 + 0.8 * lh) * f)), min(im.height, int((y1 + 0.4 * lh) * f)))
        c = im.crop(box).convert('L')
        if c.width > maxw: c = c.resize((maxw, int(c.height * maxw / c.width)))
        out.append((lf, c))
    return out


def stack(parts, path, width=1500):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(size=26)
    H = sum(c.height + 40 for _, c in parts); Wd = max([c.width for _, c in parts] + [600])
    im = Image.new('RGB', (Wd, H), 'white'); d = ImageDraw.Draw(im); y = 0
    for lab, c in parts:
        d.text((8, y + 6), lab, fill='red', font=font); y += 40; im.paste(c.convert('RGB'), (0, y)); y += c.height
    if im.width > width: im = im.resize((width, int(im.height * width / im.width)))
    im.save(path, quality=82)


def context_range(T, A, i1, i2, width=220):
    """The 1688 text around the tokens i1..i2 (a place over several §§: each § after the first on a new paragraph, ¶), the place in [[ ]]."""
    ids = [u['id'] for u in T]; tx = {u['id']: u['text'] for u in T}
    real = [i for i in range(i1, i2) if A[i][1] in tx]   # not the titles
    i1, i2 = real[0], real[-1] + 1
    u1, u2 = A[i1][1], A[i2 - 1][1]
    if u1 == u2: return context(T, u1, [A[i1][2], A[i2 - 1][3]], width)
    k1, k2 = ids.index(u1), ids.index(u2)
    l = tx[u1][max(0, A[i1][2] - width):A[i1][2]]
    if A[i1][2] > width: l = '…' + l[l.find(' ') + 1:]
    mid = tx[u1][A[i1][2]:] + ''.join(' ¶ ' + tx[u] for u in ids[k1 + 1:k2]) + ' ¶ ' + tx[u2][:A[i2 - 1][3]]
    r = tx[u2][A[i2 - 1][3]:A[i2 - 1][3] + width]
    if A[i2 - 1][3] + width < len(tx[u2]): r = r[:r.rfind(' ')] + '…'
    return l + '[[' + mid + ']]' + r


def context(T, unit, at, width=220):
    """The 1688 text of the unit around the place, the place in [[ ]]."""
    t = next(u['text'] for u in T if u['id'] == unit)
    a, b = at
    while b < len(t) and unicodedata.combining(t[b]): b += 1
    l = t[max(0, a - width):a]; r = t[b:b + width]
    if a > width: l = '…' + l[l.find(' ') + 1:]
    if b + width < len(t): r = r[:r.rfind(' ')] + '…'
    return l + '[[' + t[a:b] + ']]' + r


def prep(per=25):
    if os.path.isdir(os.path.join(RD, 'out')) and os.listdir(os.path.join(RD, 'out')):
        sys.exit('round 1 has been read (read1/out/): prep would renumber its places')
    V, T, A, Ws, ms = load_witnesses()
    C = json.load(open(os.path.join(OUTD, 'collate.json'), encoding='utf-8'))
    P = [p for p in C['places'] if p['kind'] in ('read', 'dropped')]
    import random
    rnd = random.Random(1730)   # controls: places the script settles, read the same way, to measure its error
    ctl = rnd.sample([p for p in C['places'] if p['kind'] == 'ocr' and p['i2'] > p['i1']], 40) + rnd.sample([p for p in C['places'] if p['kind'] == 'confirmed'], 20)
    for p in ctl: p['control'] = True
    P = sorted(P + ctl, key=lambda p: (p['i1'], p['i2']))
    units = {u['id'] for u in T}
    import shutil
    if os.path.exists(os.path.join(RD, 'crops')): shutil.rmtree(os.path.join(RD, 'crops'))
    for k, p in enumerate(P): p['id'] = 'r%04d' % (k + 1)
    rest = [p for p in C['places'] if p['kind'] == 'confirmed' and not p.get('control')]   # crops only (tho_ahnert.py uses them)
    for k, p in enumerate(rest): p['id'] = 'k%04d' % (k + 1); p['nobatch'] = True
    P = P + rest
    need = collections.defaultdict(set)
    def gap(W, sp):   # a leaf without OCR (a missing or blank scan) inside the place
        lv = [lf for lf, _, _ in sp]
        return any(not W.leaves[lf][2] for lf in range(lv[0], lv[-1] + 1)) if lv else True
    for p in P:
        key = '1730a' if '1730a' in p else '1730b'; W = Ws[key]
        sp = spans_of(W, *p[key]['j'])
        if gap(W, sp) and '1730b' in p and key == '1730a':
            sp2 = spans_of(Ws['1730b'], *p['1730b']['j'])
            if not gap(Ws['1730b'], sp2): key, sp = '1730b', sp2
        p['key'] = key; p['spans'] = sp
        need[key].update(lf for lf, _, _ in p['spans'])
    for key, lv in need.items(): fetch(key, lv)
    os.makedirs(os.path.join(RD, 'crops'), exist_ok=True); os.makedirs(os.path.join(RD, 'in'), exist_ok=True); os.makedirs(os.path.join(RD, 'out'), exist_ok=True)
    items = []; allc = []
    for p in P:
        W = Ws[p['key']]
        if not p['spans']: continue
        parts = [('1730 (%s), scan n%d' % ('copy 1' if p['key'] == '1730a' else 'copy 2', lf), c) for lf, c in crop(W, p['key'], p['spans'])]
        groups = [[]]   # a crop of at most about 2400 pixels; a longer place has one crop a page
        for lab, c in parts:
            if groups[-1] and sum(x.height for _, x in groups[-1]) + c.height > 2400: groups.append([])
            groups[-1].append((lab, c))
        paths = []
        for gi, g in enumerate(groups):
            path = os.path.join(RD, 'crops', p['id'] + ('' if len(groups) == 1 else '_%d' % (gi + 1)) + '.jpg'); stack(g, path); paths.append(path)
        path = ' ; '.join(paths)
        allc.append({'id': p['id'], 'i1': p['i1'], 'i2': p['i2'], 'kind': p['kind'], 'crop': path, 'witness': p['key']})
        if p.get('nobatch'): continue
        unit = p['unit'] if p['unit'] in units else p['units'][0]
        if unit not in units or p['at'] is None: continue
        ctx = context_range(T, A, p['i1'], p['i2']) if p['i2'] > p['i1'] and A[p['i1']][1] != A[p['i2'] - 1][1] else context(T, unit, p['at'])
        it = {'id': p['id'], 'unit': unit, 'at': p['at'], 'crop': path, 'context': ctx,
              'ocr_a': p.get('1730a', {}).get('ocr', ''), 'ocr_b': p.get('1730b', {}).get('ocr', ''), 'kind': 'insert' if p['at'][0] == p['at'][1] else 'words',
              'leaves': [lf for lf, _, _ in p['spans']], 'witness': p['key'], 'i1': p['i1'], 'i2': p['i2'], 'ev': p['ev'], 'kind0': p['kind'],
              'control': p.get('control', False)}
        if it['kind'] == 'insert' and p['at'][0] == len(next(u['text'] for u in T if u['id'] == unit).rstrip()):   # at the end of a §: show the next
            k = next((n for n, u in enumerate(T) if u['id'] == unit), None)
            if k is not None and k + 1 < len(T): it['context'] += ' ¶ ' + T[k + 1]['text'][:160].rsplit(' ', 1)[0] + '…'
        items.append(it)
    batches = [items[k:k + per] for k in range(0, len(items), per)]
    jobs = []
    for bi, b in enumerate(batches):
        name = 'c%02d' % bi
        with open(os.path.join(RD, 'in', name + '.txt'), 'w', encoding='utf-8') as f:
            f.write('BATCH %s: %d places\n\n' % (name, len(b)))
            for it in b:
                f.write('ITEM %s (%s)\ncrop: %s\ncontext (1688): %s\nOCR, copy 1: %s\nOCR, copy 2: %s\n\n' % (
                    it['id'], 'insert: words added at [[]]?' if it['kind'] == 'insert' else 'words: the 1730 words in place of [[ ]]', it['crop'], it['context'],
                    it['ocr_a'][:1500] or '(none)', it['ocr_b'][:1500] or '(none)'))
        jobs.append({'task': 'THO changes %s: the 1730 reading of %d places, %d crops' % (name, len(b), sum(it['crop'].count(';') + 1 for it in b)), 'model': 'Claude Sonnet',
                     'prompt': 'Read %s and follow it. Input %s, output %s.' % (os.path.join(ROOT, 'tools', 'transcription', 'THO_CHANGES_READ_PROMPT.md'),
                                                                               os.path.join(RD, 'in', name + '.txt'), os.path.join(RD, 'out', name + '.json'))})
    json.dump(items, open(os.path.join(RD, 'items.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump(allc, open(os.path.join(RD, 'allcrops.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump(jobs, open(os.path.join(RD, 'jobs.json'), 'w'), ensure_ascii=False, indent=1)
    print('items', len(items), 'batches', len(batches), 'crops', len(items))


# ---------- round 2 ----------
RD2 = os.path.join(OUTD, 'read2')
OUTSIDE = re.compile(r"outside|before the bracket|after the bracket|after it 1730|1730 also|is also absent|also omitted|also differs|"
                     r"the '&' (?:before|after|that)|before the '&'|just before the bracket|in place of the '&'|where 1688 has '|after the colon", re.I)


def readings1():
    """The round 1 readings, each with its 1688 place as character spans of the units (the token indices of round 1 belong to the
    tokenization of round 1: read1/base_old.json)."""
    import glob
    items = json.load(open(os.path.join(RD, 'items.json'), encoding='utf-8'))
    old = json.load(open(os.path.join(RD, 'base_old.json')))
    out = {}
    for f in sorted(glob.glob(os.path.join(RD, 'out', 'c*.json'))):
        for r in json.load(open(f, encoding='utf-8'))['items']: out[r['id']] = r
    R = []
    for it in items:
        r = out[it['id']]
        rec = dict(id=it['id'], kind=it['kind'], kind0=it['kind0'], control=it['control'], witness=it['witness'], leaves=it['leaves'],
                   crop=it['crop'], context=it['context'], ocr_a=it['ocr_a'], ocr_b=it['ocr_b'],
                   print=r.get('print', ''), same=bool(r.get('same')), where=r.get('where', ''), sure=r.get('sure', True) is not False,
                   seen=r.get('seen', True) is not False, note=r.get('note', ''))
        if it['kind'] == 'insert': rec['anchor'] = [it['unit'], it['at'][0]]; rec['spans'] = []
        else:
            sp = collections.OrderedDict()
            for u, a, b in old[it['i1']:it['i2']]:
                if u.startswith('title:'): continue
                x = sp.setdefault(u, [a, b]); x[0] = min(x[0], a); x[1] = max(x[1], b)
            rec['spans'] = [[u, a, b] for u, (a, b) in sp.items()]
        R.append(rec)
    return R


BYUNIT = {}


def to_new(A, rec):
    """The token range (i1, i2) of the current tokenization for a reading's spans or anchor."""
    if not BYUNIT:
        for i, t in enumerate(A): BYUNIT.setdefault(t[1], []).append(i)
    if rec.get('spans'):
        ids = [i for u, a, b in rec['spans'] for i in BYUNIT.get(u, []) if A[i][2] >= a and A[i][3] <= b]
        return (min(ids), max(ids) + 1) if ids else None
    u, pos = rec['anchor']
    ids = BYUNIT.get(u, [])
    nxt = [i for i in ids if A[i][2] >= pos]
    k = nxt[0] if nxt else (ids[-1] + 1 if ids else None)
    return (k, k) if k is not None else None


def date94(W, m, i1, i2, Y):
    """The 1694 reading at the 1688 tokens i1..i2 from its OCR: '1688' when the OCR reads the 1688 tokens there exactly (and nothing
    between them), '1730' when the OCR between the matched tokens around the place is the 1730 reading Y (folded tokens; spelling
    aside), else None (a reader must look)."""
    lo, hi = i1 - 1, i2
    if lo < 0 or hi >= len(m) or m[lo] is None or m[hi] is None: return None
    inner = [m[i] for i in range(i1, i2)]
    if all(x is not None for x in inner) and [m[lo]] + inner + [m[hi]] == list(range(m[lo], m[hi] + 1)): return '1688'
    if m[hi] - m[lo] - 1 <= 3 * len(Y) + 3:
        S = W.words[m[lo] + 1:m[hi]]
        if S == Y or (S and Y and ortho(''.join(S)) == ortho(''.join(Y))): return '1730'
        if not S and not Y: return '1730'
    return None


def place94(W, m, i1, i2):
    """The lines of 1694 that hold the 1688 tokens i1..i2 ([(leaf, first line, last line)]), or None."""
    r = stream_range(W, m, i1, i2, reach=60)
    if r is None: return None
    j1, j2 = r
    if j2 - j1 > (i2 - i1) * 3 + 40: return None   # the 1694 place is not found closely enough
    return spans_of(W, j1, j2, pad=2) or None


def crop94(W, sp, path, label='1694, scan n%d'):
    stack([(label % lf, c) for lf, c in crop(W, '1694', sp)], path); return path


def agree_places(C, V):
    """ocr places where both 1730 copies read the same words, all words of the collection, other than 1688's (not the æ read as a,
    nor long s read as l): the controls of round 1 found real changes among them (alium/aliam, uti/ut)."""
    def lig(x, y): return x.replace('ae', 'a') == y.replace('ae', 'a') or x.replace('ae', 'a').replace('f', 'l') == y.replace('f', 'l')
    out = []
    for p in C['places']:
        if p['kind'] != 'ocr' or '1730a' not in p or '1730b' not in p: continue
        a = [w for w in (fold(w) for w in WORDRE.findall(p['1730a']['ocr'])) if len(w) >= 2]
        b = [w for w in (fold(w) for w in WORDRE.findall(p['1730b']['ocr'])) if len(w) >= 2]
        X = p['x'].split()
        if a == b and a and a != X and all(V.get(w, 0) >= 3 for w in a):
            if (len(a) == len(X) and all(lig(x, y) for x, y in zip(X, a))) or ''.join(a) == ''.join(X): continue
            out.append(p)
    return out


def prep2(per=25, share=1 / 3):
    """Round 2:
    - check (Claude Opus, THO_CHANGES_CHECK_PROMPT.md): every reading of round 1 not sure or not seen, every reading whose note names
      a difference just outside the brackets (the reader gives it as an extra), every long one (more than 12 words), and a random
      share of the rest, to about a third of round 1;
    - date (Claude Sonnet, THO_CHANGES_DATE_PROMPT.md): each change of round 1 (same false) on a crop of 1694, where the 1694 OCR
      does not settle it (date94);
    - read (Claude Sonnet, the same prompt): the places round 1 did not read that may be changes: the confirmed places (both copies
      read other words of the collection; 2 of 20 controls were OCR errors) and the agree places (agree_places), each on a crop of
      1730, with a crop of 1694 where its OCR does not settle the date.
    Writes work/tho_changes/read2/ (crops/, in/kNN.txt and dNN.txt, items.json, jobs.json, dated.json)."""
    import random, shutil
    V, T, A, Ws, ms = load_witnesses()
    C = json.load(open(os.path.join(OUTD, 'collate.json'), encoding='utf-8'))
    R = readings1()
    for d in ('crops', 'in', 'out'):
        if d != 'out' and os.path.exists(os.path.join(RD2, d)): shutil.rmtree(os.path.join(RD2, d))
        os.makedirs(os.path.join(RD2, d), exist_ok=True)
    W94, m94 = Ws['1694'], ms['1694']
    # --- check
    rnd = random.Random(2)
    must = [r for r in R if not r['sure'] or not r['seen'] or OUTSIDE.search(r['note'])
            or max(len(r['print'].split()), sum(len(r['context'].split('[[')[1].split(']]')[0].split()) for _ in [0])) > 12]
    ids = {r['id'] for r in must}
    rest = [r for r in R if r['id'] not in ids]
    fill = rnd.sample(rest, max(0, round(len(R) * share) - len(must)))
    check = sorted(must + fill, key=lambda r: r['id'])
    for r in check: r['why'] = 'not sure' if not r['sure'] else 'not seen' if not r['seen'] else 'outside' if OUTSIDE.search(r['note']) else 'long' if r['id'] in ids else 'sample'
    # --- date (round 1 changes)
    dated = {}; date_items = []
    for r in R:
        if r['same'] or not r['seen']: continue
        if all(u.startswith('Tit') for u in ([x[0] for x in r['spans']] or [r['anchor'][0]])):
            dated[r['id']] = {'r1694': None, 'by': 'title page: each edition has its own'}; continue
        rng = to_new(A, r)
        if rng is None: dated[r['id']] = {'r1694': None, 'by': 'not placed'}; continue
        Y = [w for w in (fold(w) for w in WORDRE.findall(r['print'])) if len(w) >= 2]
        d = date94(W94, m94, rng[0], rng[1], Y)
        sp = place94(W94, m94, rng[0], rng[1])
        if d: dated[r['id']] = {'r1694': d, 'by': '1694 OCR', 'sp94': sp}; continue
        if not sp: dated[r['id']] = {'r1694': None, 'by': '1694 place not found'}; continue
        date_items.append({'id': 'd' + r['id'][1:], 'task': 'date', 'of': r['id'], 'sp94': sp, 'crop94': os.path.join(RD2, 'crops', 'd_' + r['id'] + '.jpg'),
                           'context': r['context'], 'print1730': r['print'], 'kind': r['kind']})
    # controls of the dating by the 1694 OCR: 12 dated 1688 and 8 dated 1730, read on the crop like the others
    for v, k in (('1688', 12), ('1730', 8)):
        pool = sorted(i for i, x in dated.items() if x['by'] == '1694 OCR' and x['r1694'] == v and x['sp94'])
        for i in rnd.sample(pool, min(k, len(pool))):
            r = next(x for x in R if x['id'] == i)
            date_items.append({'id': 'd' + i[1:], 'task': 'date', 'of': i, 'control': v, 'sp94': dated[i]['sp94'], 'crop94': os.path.join(RD2, 'crops', 'd_' + i + '.jpg'),
                               'context': r['context'], 'print1730': r['print'], 'kind': r['kind']})
    for x in dated.values(): x.pop('sp94', None)
    date_items.sort(key=lambda it: it['id'])
    # --- read (places not read in round 1)
    done = [to_new(A, r) for r in R]; done = [x for x in done if x]
    def overlaps(p): return any(a < p['i2'] and p['i1'] < b or (a == b == p['i1'] == p['i2']) for a, b in done)
    new = [p for p in C['places'] if p['kind'] == 'confirmed' and not overlaps(p)] + [p for p in agree_places(C, V) if not overlaps(p)]
    new.sort(key=lambda p: (p['i1'], p['i2']))
    units = {u['id'] for u in T}; read_items = []
    need = collections.defaultdict(set); P2 = []
    for p in new:
        key = '1730a' if '1730a' in p else '1730b'; sp = spans_of(Ws[key], *p[key]['j'])
        if not sp: continue
        need[key].update(lf for lf, _, _ in sp); P2.append((p, key, sp))
    D94 = {}
    for n, (p, key, sp) in enumerate(P2):
        Y = [w for w in (fold(w) for w in WORDRE.findall(p[key]['ocr'])) if len(w) >= 2]
        d = date94(W94, m94, p['i1'], p['i2'], Y)
        D94[n] = (d, None if d else place94(W94, m94, p['i1'], p['i2']))
    need['1694'] = {lf for it in date_items for lf, _, _ in it['sp94']} | {lf for d, sp in D94.values() if sp for lf, _, _ in sp}
    for key, lv in need.items(): fetch(key, lv)   # all the page images at once, eight at a time
    for it in date_items: crop94(W94, it.pop('sp94'), it['crop94'])
    for n, (p, key, sp) in enumerate(P2):
        iid = 'n%04d' % (n + 1)
        path = os.path.join(RD2, 'crops', iid + '.jpg')
        stack([('1730 (%s), scan n%d' % ('copy 1' if key == '1730a' else 'copy 2', lf), c) for lf, c in crop(Ws[key], key, sp)], path)
        d, sp94 = D94[n]
        c94 = crop94(W94, sp94, os.path.join(RD2, 'crops', 'd_' + iid + '.jpg')) if sp94 else None
        unit = p['unit'] if p['unit'] in units else next((u for u in p['units'] if u in units), None)
        if unit is None: continue
        ctx = context_range(T, A, p['i1'], p['i2']) if p['i2'] > p['i1'] else context(T, unit, p['at'])
        sp88 = collections.OrderedDict()
        for t in A[p['i1']:p['i2']]:
            if t[1] in units: x = sp88.setdefault(t[1], [t[2], t[3]]); x[0] = min(x[0], t[2]); x[1] = max(x[1], t[3])
        read_items.append({'id': iid, 'task': 'read and date' if c94 else 'read', 'kind0': p['kind'], 'crop': path, 'crop94': c94, 'context': ctx,
                           'ocr_a': p.get('1730a', {}).get('ocr', ''), 'ocr_b': p.get('1730b', {}).get('ocr', ''), 'witness': key,
                           'leaves': [lf for lf, _, _ in sp], 'i1': p['i1'], 'i2': p['i2'], 'spans': [[u, a, b] for u, (a, b) in sp88.items()],
                           'kind': 'insert' if p['i1'] == p['i2'] else 'words', 'anchor': [unit, p['at'][0]] if p['i1'] == p['i2'] else None,
                           'r1694': d})
    # --- batches
    jobs = []
    def write(name, its, head, fmt, prompt, model, task):
        with open(os.path.join(RD2, 'in', name + '.txt'), 'w', encoding='utf-8') as f:
            f.write('BATCH %s: %d items\n\n' % (name, len(its)))
            for it in its: f.write(fmt(it) + '\n')
        nc = sum(len([c for c in (it.get('crop') or '').split(' ; ') if c]) + (1 if it.get('crop94') else 0) for it in its)
        jobs.append({'task': 'THO changes %s: %s, %d items, %d crops' % (name, task, len(its), nc), 'model': model,
                     'prompt': 'Read %s and follow it. Input %s, output %s.' % (os.path.join(ROOT, 'tools', 'transcription', prompt),
                                                                               os.path.join(RD2, 'in', name + '.txt'), os.path.join(RD2, 'out', name + '.json'))})
    def fk(r):
        return ('ITEM %s (%s)\ncrop: %s\ncontext (1688): %s\nOCR, copy 1: %s\nOCR, copy 2: %s\nfirst reader: print "%s"; same %s; where "%s"; sure %s; '
                'note: %s\n%s' % (r['id'], 'insert: words added at [[]]?' if r['kind'] == 'insert' else 'words: the 1730 words in place of [[ ]]', r['crop'],
                                  r['context'], r['ocr_a'][:1500] or '(none)', r['ocr_b'][:1500] or '(none)', r['print'], r['same'], r['where'], r['sure'], r['note'],
                                  'check: the note names a difference outside the brackets; give it in extra\n' if r['why'] == 'outside' else ''))
    def fd(it):
        if it['task'] == 'date':
            return ('ITEM %s (date; %s)\ncrop 1694: %s\ncontext (1688): %s\n1730 reads: "%s"\n' % (
                it['id'], 'insert: words 1730 adds at [[]]' if it['kind'] == 'insert' else 'words: 1730 in place of [[ ]]', it['crop94'], it['context'], it['print1730']))
        return ('ITEM %s (%s; %s)\ncrop 1730: %s\n%scontext (1688): %s\nOCR of 1730, copy 1: %s\nOCR of 1730, copy 2: %s\n' % (
            it['id'], it['task'], 'insert: words added at [[]]?' if it['kind'] == 'insert' else 'words: the 1730 words in place of [[ ]]', it['crop'],
            'crop 1694: %s\n' % it['crop94'] if it['crop94'] else '', it['context'], it['ocr_a'][:600] or '(none)', it['ocr_b'][:600] or '(none)'))
    for b in range(0, len(check), per):
        write('k%02d' % (b // per), check[b:b + per], '', fk, 'THO_CHANGES_CHECK_PROMPT.md', 'Claude Opus', 'check of the 1730 readings of round 1')
    D = date_items + read_items; bi = 0; cur = []; cn = 0
    for it in D:   # batches of at most 25 crops
        k = 1 + (1 if it.get('crop94') and it['task'] != 'date' else 0)
        if cur and cn + k > per: write('d%02d' % bi, cur, '', fd, 'THO_CHANGES_DATE_PROMPT.md', 'Claude Sonnet', '1694 dating and new 1730 readings'); bi += 1; cur = []; cn = 0
        cur.append(it); cn += k
    if cur: write('d%02d' % bi, cur, '', fd, 'THO_CHANGES_DATE_PROMPT.md', 'Claude Sonnet', '1694 dating and new 1730 readings')
    json.dump({'check': check, 'date': date_items, 'read': read_items, 'dated': dated}, open(os.path.join(RD2, 'items.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump(jobs, open(os.path.join(RD2, 'jobs.json'), 'w'), ensure_ascii=False, indent=1)
    print('round 1 readings', len(R), 'changes', sum(1 for r in R if not r['same'] and r['seen']))
    print('check', len(check), collections.Counter(r['why'] for r in check))
    print('dated without a reader', collections.Counter((v['by'], v['r1694']) for v in dated.values()), 'date crops', len(date_items),
          'of them controls', sum(1 for it in date_items if it.get('control')))
    print('new places to read', len(read_items), collections.Counter((it['kind0'], it['task']) for it in read_items))
    print('jobs', collections.Counter(j['model'] for j in jobs))


# ---------- the layer ----------
LAYER = os.path.join(ROOT, 'editions', ED, 'layers', 'changes-1730.json')
DATA = os.path.join(WORK, 'tho', 'tho88_data.json')
OLD_TITLE = 'reading of 1730'
CTOK = re.compile(r"[^\W\d_](?:[^\W\d_]|[\u0300-\u036f])*(?:\[\?\])?(?:[^\W\d_]|[\u0300-\u036f])*\.?|&")


def ckey(w, ti=True):
    """A word for the comparison of a reading with the 1688 words: folded (fold), with the period spellings of ortho but "qu" kept
    apart from "c" (cui, qui); "~" for the stroke of an abbreviation on a vowel (m or n), "?" for a letter the transcription marks
    as doubtful."""
    if w == '&': return 'et'
    w = unicodedata.normalize('NFD', w.replace('[?]', '?'))
    w = re.sub(r'([aeiouAEIOU])\u0303', r'\1~', w)
    w = fold(unicodedata.normalize('NFC', w))
    if w.endswith('q'): w += 'ue'
    w = w.replace('ae', 'e').replace('oe', 'e').replace('y', 'i').replace('ph', 'f').replace('th', 't').replace('ch', 'c').replace('k', 'c').replace('h', '')
    if ti: w = re.sub(r'ti(?=[aeiou])', 'ci', w)
    return w.replace('mpt', 'mt').replace('mpf', 'mf').replace('quum', 'cum')


def cjoined(s):
    """The words of s run together, for the comparison across word division (ti and ci taken after the joining)."""
    s = re.sub(r'(\w)-\s+(\w)', r'\1\2', unicodedata.normalize('NFC', s))
    return re.sub(r'ti(?=[aeiou])', 'ci', ''.join(ckey(m.group().rstrip('.'), ti=False) for m in CTOK.finditer(s)))


ABBR = {fold(w) for w in ('c', 'cap', 'v', 'vers', 'vid', 'gr', 'g', 'p', 'pag', 'seq', 'seqq', 'sq', 'lib', 'l', 'n', 'num', 'tit', 'd',
                          'ff', 'art', 'conf', 'cf', 'f', 'it', 'ib', 'ibid', 'resp', 'obj', 'concl', 'part', 'qu', 'quaest', 'dist', 'sect')}
ABV = {}   # the collection's vocabulary (vocabulary()), set by layer(): a word followed by a stop that is a common word ends a sentence


def ckeys(s, short=False):
    """The words of s for the comparison: (key, abbreviated, folded). Figures are left out, and words of one letter unless short
    (the collation does not compare them); a word divided at a line end is joined."""
    s = re.sub(r'(\w)-\s+(\w)', r'\1\2', unicodedata.normalize('NFC', s))
    out = [(ckey(m.group().rstrip('.')), m.group().endswith('.'), fold(m.group().rstrip('.'))) for m in CTOK.finditer(s)]
    return out if short else [x for x in out if len(x[0].replace('~', 'x')) >= 2 or x[1]]


def _pat(x):
    return re.compile(''.join('[mn]' if c == '~' else '.' if c == '?' else re.escape(c) for c in x))


def _single(x): return re.sub(r'(.)\1+', r'\1', x)


def ceq(x, y):
    """Two keys the same: doubled letters as one; "~" (a stroke: m or n) and "?" as wildcards."""
    x, y = _single(x), _single(y)
    if x == y: return True
    if ('~' in x or '?' in x) and _pat(x).fullmatch(y): return True
    if ('~' in y or '?' in y) and _pat(y).fullmatch(x): return True
    return False


def cabbr(t, y=''):
    """A word with a stop that is an abbreviation (of y): of one letter, a common abbreviation, not a word of the collection, or of
    four letters or more and two or more letters shorter than y (a word that ends a sentence is no abbreviation: "ne." and "nec")."""
    k, ab, f = t
    return ab and (len(f) <= 1 or f in ABBR or ABV.get(f, 0) == 0 or (len(k) >= 4 and len(_single(y)) - len(_single(k)) >= 2))


def cprefix(x, y):
    """x begins y and is shorter."""
    x, y = _single(x).replace('~', ''), _single(y)
    return len(x) < len(y) and y.startswith(x)


def norm_same(a, b):
    """The 1730 reading a and the 1688 words b the same apart from spelling (ortho, "qu" kept apart from "c"), accents, word
    division, abbreviations written out or made ("c." and "cap.", "Illustr." and "Illustrem"), punctuation, figures and words of one
    letter."""
    if b.rstrip().endswith('.') and not a.rstrip().endswith('.'): a = a.rstrip() + '.'   # the readers leave out the last stop
    if ceq(cjoined(a), cjoined(b)): return True
    A, B = ckeys(a), ckeys(b)
    if not A and not B: return True
    i = j = 0
    while i < len(A) and j < len(B):
        x, y = A[i][0], B[j][0]
        if ceq(x, y) or (cabbr(A[i], y) and cprefix(x, y)) or (cabbr(B[j], x) and cprefix(y, x)): i += 1; j += 1; continue
        if j + 1 < len(B):
            y2 = y + B[j + 1][0]
            if ceq(x, y2) or (cabbr(A[i], y2) and cprefix(x, y2)): i += 1; j += 2; continue
        if i + 1 < len(A):
            x2 = x + A[i + 1][0]
            if ceq(y, x2) or (cabbr(B[j], x2) and cprefix(y, x2)): i += 2; j += 1; continue
        return False
    return i == len(A) and j == len(B)


def widen(t, a, b):
    """[a, b) widened to whole words: combining marks, a word divided at a line end, the "q;" of -que, a doubt mark "[?]" (the
    places of round 1 were cut by a tokenization that split words at combining marks)."""
    al = lambda c: c.isalpha() or unicodedata.combining(c)
    while True:
        while a > 0 and al(t[a - 1]): a -= 1
        if a >= 3 and t[a - 3:a] == '[?]': a -= 3; continue
        break
    while True:
        while b < len(t) and al(t[b]): b += 1
        if t[b:b + 3] == '[?]': b += 3; continue
        m = re.match(r'-\s+(?=\w)', t[b:b + 4])
        if b and al(t[b - 1]) and m: b += m.end(); continue
        break
    if b < len(t) and t[b] == ';' and t[b - 1] == 'q': b += 1
    return a, b


def cmp_text(t, a, b, follow=True):
    """The 1688 words of [a, b) for the comparison, with the stop after them; with follow, also the figures and abbreviations of one
    letter that follow them ("Matth. 22. v. 37."), which the collation leaves outside the place."""
    m = re.match(r'(?:[\s.,;:]*(?:\d+\.?|[^\W\d_]\.))*\.?' if follow else r'\.?', t[b:])
    return t[a:b + m.end()]


def same_as(prt, parts):
    """The reading prt the same as the 1688 words of parts [(unit text, a, b)], with or without what follows them (cmp_text)."""
    return any(norm_same(prt, ' '.join(cmp_text(t, a, b, f) for t, a, b in parts)) for f in (True, False))


def lev(x, y):
    d = list(range(len(y) + 1))
    for i, cx in enumerate(x, 1):
        p, d[0] = d[0], i
        for j, cy in enumerate(y, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (cx != cy))
    return d[-1]


def misprint(V, x, y):
    """'1688' when the one 1688 word x that the 1730 reading y changes is found nowhere else in the collection's Latin and y is a
    common word a letter or two away; '1730' when y is found nowhere in the collection's Latin and x is common; else ''."""
    X, Y = [k for k, _, _ in ckeys(x)], [k for k, _, _ in ckeys(y)]
    if len(X) != len(Y): return ''
    diff = [(p, q) for p, q in zip(X, Y) if not ceq(p, q)]
    if len(diff) != 1: return ''
    fx = [fold(w) for w in CTOK.findall(x)]; fy = [fold(w) for w in CTOK.findall(y)]
    if len(fx) != len(X) or len(fy) != len(Y): return ''
    k = next(n for n, (p, q) in enumerate(zip(X, Y)) if not ceq(p, q))
    u, w = fx[k].rstrip('.'), fy[k].rstrip('.')
    if '&' in (u, w) or lev(u, w) > 2: return ''
    if V.get(u, 0) <= 1 and V.get(w, 0) >= 3: return '1688'
    if V.get(w, 0) == 0 and V.get(u, 0) >= 3: return '1730'
    return ''


def split_print(parts, text):
    """A reading of 1730 over the 1688 words of several §§ (parts: [(unit, a, b, words)]) cut into one reading for each §, by a word
    alignment: the 1730 words that stand for words of a § go with it; words that replace the words on both sides of a § break, or
    are added at it, go with the § before."""
    P = [(n, ckey(m.group().rstrip('.'))) for n, (_, _, _, w) in enumerate(parts) for m in CTOK.finditer(w)]
    Q = [(m.start(), m.end(), ckey(m.group().rstrip('.'))) for m in CTOK.finditer(text)]
    sm = difflib.SequenceMatcher(None, [_single(k) for _, k in P], [_single(k) for _, _, k in Q], autojunk=False)
    owner = [None] * len(Q)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for d in range(i2 - i1): owner[j1 + d] = P[i1 + d][0]
        elif j2 > j1:
            n = P[i1][0] if i2 > i1 else (P[i1 - 1][0] if i1 > 0 else 0)
            for j in range(j1, j2): owner[j] = n
    for j in range(len(owner)):   # monotone: a word never goes with a § before the one of a word before it
        if j and owner[j] < owner[j - 1]: owner[j] = owner[j - 1]
    out = []
    for n in range(len(parts)):
        js = [j for j in range(len(Q)) if owner[j] == n]
        out.append(text[Q[js[0]][0]:Q[js[-1]][1]] if js else '')
    if Q:   # the words between the first and last word of a part, with the punctuation between them; trailing stops kept for abbreviations
        pass
    return out


def layer(date, do_write=False):
    """The variants layer changes-1730 from the readings: round 1 (read1/out, Claude Sonnet), the check of round 2 (read2/out/kNN,
    Claude Opus: its reading stands where it read the place), the new readings and the dating of round 2 (read2/out/dNN, Claude
    Sonnet), the dating by the 1694 OCR (prep2, read2/items.json dated). A place is a change when the reading of 1730 differs from
    the 1688 words by norm_same: the readers' "same" is a check on it, and the two are counted where they differ. Writes
    layers/changes-1730.json and the marks of its items in work/tho/tho88_data.json (mil_collate.mark_data), which the converter
    reads back."""
    import glob
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import mil_collate as mc
    V, Tl, A, Ws, ms = load_witnesses(); ABV.update(V)
    T = {u['id']: u for u in Tl}; order = {u['id']: n for n, u in enumerate(Tl)}
    col = json.load(open(os.path.join(OUTD, 'collate.json'), encoding='utf-8'))
    same_streams = all(len(Ws[k].words) == col['witnesses'][k]['tokens'] for k in WIT)
    R = readings1(); I2 = json.load(open(os.path.join(RD2, 'items.json'), encoding='utf-8'))
    K, D = {}, {}
    for f in sorted(glob.glob(os.path.join(RD2, 'out', 'k*.json'))):
        for v in json.load(open(f, encoding='utf-8'))['items']: K[v['id']] = v
    for f in sorted(glob.glob(os.path.join(RD2, 'out', 'd*.json'))):
        for v in json.load(open(f, encoding='utf-8'))['items']: D[v['id']] = v
    chk = {r['id']: r for r in I2['check']}
    assert set(K) == set(chk) and set(D) == {x['id'] for x in I2['date'] + I2['read']}
    dated = I2['dated']; dates = {x['of']: x for x in I2['date'] if not x.get('control')}
    st = collections.Counter(); notes = collections.Counter()
    W94, m94 = Ws['1694'], ms['1694']

    def scan94(i1, i2):
        if not same_streams: return None
        sp = place94(W94, m94, i1, i2)
        return sp[0][0] if sp else None

    def when_of(rid, rng):
        """(in1694, by, p1694, scan) for a reading of round 1."""
        if rid in dated:
            d = dated[rid]
            return (d['r1694'], 'the 1694 OCR' if d['r1694'] else d['by'], '', scan94(*rng) if (rng and d['r1694']) else None)
        x = dates.get(rid)
        if x:
            v = D[x['id']]
            r1694 = v.get('r1694') if v.get('seen', True) is not False and v.get('r1694') in ('1688', '1730', 'other') else None
            return (r1694, 'Claude Sonnet, on the 1694 page' if r1694 else 'not found on the 1694 crop', v.get('p1694', ''), scan94(*rng) if rng else None)
        return (None, 'not dated', '', None)

    items = []
    def add(unit, a, b, pos_text, passage, other, kind, src, when, w1730, extra_note='', multi=None):
        items.append({'unit': unit, 'a': a, 'b': b, 'pos': pos_text, 'passage': passage, 'other': other, 'kind': kind, 'src': src,
                      'when': when, 'w1730': w1730, 'note': extra_note, 'multi': multi})

    def words_place(spans, prt, src, when, w1730):
        """A place of 1688 words: one item per § it covers; none where the reading is the 1688 words (norm_same)."""
        parts = []
        for u, a, b in spans:
            if u not in T: continue
            t = T[u]['text']; a2, b2 = widen(t, a, b); parts.append((u, a2, b2, t[a2:b2]))
        if not parts: st['in a heading (not compared)'] += 1; return
        if same_as(prt, [(T[u]['text'], a, b) for u, a, b, _ in parts]): st['same'] += 1; return
        cuts = split_print(parts, prt) if len(parts) > 1 else [prt]
        units = [p[0] for p in parts]
        for (u, a, b, w), c in zip(parts, cuts):
            if same_as(c, [(T[u]['text'], a, b)]): continue
            add(u, a, b, None, w, c, 'words', src, when, w1730, multi=units if len(units) > 1 else None)
        st['changed place'] += 1

    def insert_place(unit, pos, prt, where, src, when, w1730):
        if not prt.strip(): st['same'] += 1; return
        # an insert between two §§: the anchor is the end of the § before or the start of the next; "where" says which § the words close or open
        if where == 'end' and pos == 0 and order[unit] > 0:
            unit = Tl[order[unit] - 1]['id']; pos = len(T[unit]['text'].rstrip()); st['moved to the end of the § before'] += 1
        elif where == 'start' and pos >= len(T[unit]['text'].rstrip()) and order[unit] + 1 < len(Tl):
            unit = Tl[order[unit] + 1]['id']; pos = 0; st['moved to the start of the next §'] += 1
        add(unit, pos, pos, pos, '', prt.strip(), 'insert', src, when, w1730)
        st['changed place'] += 1

    # round 1, with the check of round 2
    disagree = collections.Counter(); extras = []
    for r in R:
        v = K.get(r['id'], r)
        if v.get('seen', True) is False: st['not seen'] += 1; continue
        src = ('Claude Sonnet and Claude Opus' if K[r['id']].get('agree') else 'Claude Opus') if r['id'] in K else 'Claude Sonnet'
        rng = to_new(A, r)
        when = when_of(r['id'], rng)
        w1730 = (r['witness'], r['leaves'][0] if r['leaves'] else None)
        n0 = len(items)
        if r['spans']: words_place(r['spans'], v['print'], src, when, w1730)
        elif r.get('anchor'): insert_place(r['anchor'][0], r['anchor'][1], v['print'], v.get('where', ''), src, when, w1730)
        else: st['in a heading (not compared)'] += 1; continue
        disagree[(bool(v['same']), len(items) > n0)] += 1
        if os.environ.get('THO_DEBUG') and bool(v['same']) == (len(items) > n0): print('  same/script', r['id'], v['same'], repr(' | '.join(T[u]['text'][a:b] for u, a, b in r['spans'] if u in T)[:70]), '->', repr(v['print'][:70]))
        if v.get('sure', True) is False:
            for it in items[n0:]: it['note'] = 'The reader was not sure of every letter.'
        for e in (K[r['id']].get('extra') or []) if r['id'] in K else []: extras.append((r, e, w1730))
    # round 2: the new places
    for x in I2['read']:
        v = D[x['id']]
        if v.get('seen', True) is False: st['not seen'] += 1; continue
        if x['task'] == 'read and date':
            r1694 = v.get('r1694') if v.get('r1694') in ('1688', '1730', 'other') else None
            when = (r1694, 'Claude Sonnet, on the 1694 page' if r1694 else 'not found on the 1694 crop', v.get('p1694', ''),
                    scan94(x['i1'], x['i2']) if r1694 else None)
        else:
            when = (x['r1694'], 'the 1694 OCR' if x['r1694'] else 'not dated', '', scan94(x['i1'], x['i2']) if x['r1694'] else None)
        w1730 = (x['witness'], x['leaves'][0] if x['leaves'] else None)
        n0 = len(items)
        if x['kind'] == 'words': words_place(x['spans'], v['print'], 'Claude Sonnet (round 2)', when, w1730)
        else: insert_place(x['anchor'][0], x['anchor'][1], v['print'], '', 'Claude Sonnet (round 2)', when, w1730)
        disagree[(bool(v['same']), len(items) > n0)] += 1
        if os.environ.get('THO_DEBUG') and bool(v['same']) == (len(items) > n0): print('  same/script', x['id'], v['same'], repr(' | '.join(T[u]['text'][a:b] for u, a, b in x['spans'] if u in T)[:70]), '->', repr(v['print'][:70]))
        if v.get('sure', True) is False:
            for it in items[n0:]: it['note'] = 'The reader was not sure of every letter.'
    # the extras of the check: words that 1730 changes just outside a place, as Claude Opus gave them; they come last, so that they
    # give way to a place read on its own
    for r, e, w1730 in extras:
            st['extra given'] += 1
            u = (r['spans'][0][0] if r['spans'] else r['anchor'][0])
            if u not in T: st['extra not placed'] += 1; continue
            t = T[u]['text']; lo = min(x[1] for x in r['spans'] if x[0] == u) if r['spans'] else r['anchor'][1]
            hi = max(x[2] for x in r['spans'] if x[0] == u) if r['spans'] else r['anchor'][1]
            def near(word):
                if not word: return None
                hits = [m.start() for m in re.finditer(re.escape(word), t) if (m.end() <= lo or m.start() >= hi)]
                hits = [h for h in hits if min(abs(h - lo), abs(h - hi)) < 200]
                return min(hits, key=lambda h: min(abs(h - lo), abs(h - hi))) if hits else None
            if e.get('1688'):
                h = near(e['1688'])
                if h is None: st['extra not placed'] += 1; continue
                a2, b2 = widen(t, h, h + len(e['1688'])) if e['1688'] != '&' else (h, h + 1)
                if norm_same(e.get('1730', ''), t[a2:b2]): st['extra the same'] += 1; continue
                add(u, a2, b2, None, t[a2:b2], e.get('1730', ''), 'words', 'extra', (None, 'not dated', '', None), w1730)
            else:
                h = near(e.get('after', ''))
                if h is None: st['extra not placed'] += 1; continue
                end = widen(t, h, h + len(e['after']))[1]
                add(u, end, end, end, '', e.get('1730', ''), 'insert', 'extra', (None, 'not dated', '', None), w1730)
    # overlaps: a later item (round 2, then the extras) gives way to an earlier one
    keep = []; spans = collections.defaultdict(list)
    def wordset(x): return {ckey(m.group().rstrip('.')) for m in CTOK.finditer(x)}
    for it in items:
        sp = spans[it['unit']]
        # an added word of the check that the item beside it already gives among its 1730 words
        if it['src'] == 'extra' and it['kind'] == 'insert' and any(
                (j['b'] == it['a'] or 0 <= j['a'] - it['a'] <= 2) and wordset(it['other']) <= wordset(j['other'])
                for j in keep if j['unit'] == it['unit'] and j['kind'] == 'words'):
            st['set aside (repeats the item beside it, extra)'] += 1; continue
        if it['kind'] == 'words': clash = any(it['a'] < b and a < it['b'] for a, b, k in sp if k == 'words') or any(it['a'] < p < it['b'] for a, b, k in sp if k == 'insert' for p in [a])
        else: clash = any(a < it['a'] < b for a, b, k in sp if k == 'words') or (it['src'] == 'extra' and any(a == it['a'] for a, b, k in sp if k == 'insert'))
        if clash:
            st['set aside (overlaps another item, %s)' % it['src']] += 1
            if os.environ.get('THO_DEBUG'): print('  overlap', it['unit'], it['a'], it['b'], it['src'], repr(it['passage'][:50]), '->', repr(it['other'][:50]), '| with', [(a, b) for a, b, k in sp if a < it['b'] + 1 and it['a'] < b + 1])
            continue
        sp.append((it['a'], it['b'], it['kind'])); keep.append(it)
    items = keep
    # the layer's items
    WITLABEL = {'1730a': 'Naples copy', '1730b': 'Florence copy'}
    out = []
    for it in sorted(items, key=lambda i: (order[i['unit']], i['a'], i['b'])):
        t = T[it['unit']]['text']
        other = it['other'].strip()
        mp = misprint(V, it['passage'], other) if it['kind'] == 'words' and other else ''
        action = 'added' if it['kind'] == 'insert' else ('dropped' if not other else 'changed')
        r1694, by, p1694, scan = it['when']
        if it['unit'].startswith('Tit'): r1694, by, p1694, scan = None, 'title page', '', None   # each edition has its own title page
        when = {'1730': 'in 1694', '1688': 'after 1694', 'other': 'in 1694 and again after it'}.get(r1694, 'by 1730, not dated')
        if mp == '1688': typ = '1688 misprint corrected ' + when
        elif mp == '1730': typ = 'misprint in 1730'
        else: typ = '%s %s' % (action, when)
        if it['unit'].startswith('Tit'): typ = 'title page of 1730'
        c = []
        if action == 'added': c.append('1730 adds: %s.' % other)
        elif action == 'dropped': c.append('1730 leaves out these words.')
        else: c.append('1730: %s (1688: %s).' % (other, it['passage']))
        if mp == '1688': c.append('The 1688 form is found nowhere else in the collection\'s Latin.')
        if mp == '1730': c.append('The 1730 form is found nowhere in the collection\'s Latin; it stays as printed.')
        if it['multi']: c.append('The change runs over §§ %s to %s.' % (it['multi'][0], it['multi'][-1]))
        sc = ', scan %d of the Getty copy' % scan if scan is not None else ''
        if r1694 == '1730': c.append('1694 already reads so (%s%s).' % (by, sc))
        elif r1694 == '1688': c.append('1694 reads as 1688 (%s%s).' % (by, sc))
        elif r1694 == 'other': c.append('1694 reads "%s" (%s%s).' % (p1694.strip(), by, sc))
        elif it['unit'].startswith('Tit'): c.append('Not dated: each edition has its own title page.')
        elif it['src'] != 'extra':
            c.append('Not dated: %s.' % {'1694 place not found': 'the place was not found in the 1694 OCR', 'not placed': 'the place was not found in the 1694 OCR',
                                         'not found on the 1694 crop': 'the reader did not find the place on the 1694 page',
                                         'not dated': 'the 1694 page was not read here (the first reading found no change)'}.get(by, by))
        rd = {'Claude Sonnet': 'Read on the 1730 page by Claude Sonnet.', 'Claude Sonnet and Claude Opus': 'Read on the 1730 page by Claude Sonnet and checked by Claude Opus.',
              'Claude Opus': 'Read on the 1730 page by Claude Sonnet; Claude Opus corrected the reading.',
              'Claude Sonnet (round 2)': 'Read on the 1730 page by Claude Sonnet.',
              'extra': 'Seen by Claude Opus on the 1730 page, beside a place it checked; not dated.'}[it['src']]
        c.append(rd)
        if it['note']: c.append(it['note'])
        rec = {'id': '', 'unit': it['unit'], 'type': typ, 'content': ' '.join(c), 'placed': True, 'passage': it['passage']}
        if it['kind'] == 'words': rec['at'] = [['t', it['a'], it['b']]]
        if other:
            rec['otherPassage'] = other
            p = it['b'] if it['kind'] == 'words' else it['a']
            gap = ' ' + other if (p > 0 and not t[p - 1].isspace()) or p == len(t) else other + ' '
            rec['otherReadings'] = [['t', p, gap]]
        wk, lf = it['w1730']
        if lf is not None:
            rec['otherPages'] = '1730 (%s), scan %d' % (WITLABEL[wk], lf)
            rec['otherLink'] = LINK % (WIT[wk][0], lf)
        rec['in1694'] = {'1730': 'as 1730', '1688': 'as 1688', 'other': 'otherwise'}.get(r1694, '')
        rec['readBy'] = it['src'].replace(' (round 2)', '')
        out.append(rec)
    for n, rec in enumerate(out, 1): rec['id'] = 'c30.%04d' % n
    types = collections.Counter(r['type'] for r in out)
    # the error of the script dating (controls) and of round 1 (the check's sample)
    ctl = [x for x in I2['date'] if x.get('control')]
    ctl_ok = sum(1 for x in ctl if D[x['id']].get('r1694') == x['control'])
    smp = [r for r in I2['check'] if r['why'] == 'sample']
    smp_dis = [r['id'] for r in smp if not K[r['id']].get('agree')]
    T_ = {u: T[u]['text'] for u in T}
    def is_change(prt, r):
        if r['spans']: return not same_as(prt, [(T_[u],) + widen(T_[u], a, b) for u, a, b in r['spans'] if u in T_])
        return bool(prt.strip())
    flips = [r['id'] for r in smp if is_change(r['print'], r) != is_change(K[r['id']]['print'], r)]
    print('items', len(out), dict(st))
    for k, n in sorted(types.items(), key=lambda x: -x[1]): print('  %4d  %s' % (n, k))
    print('readers\' same against the script (same, item):', dict(disagree))
    print('1694 OCR dating: controls %d of %d agree' % (ctl_ok, len(ctl)))
    print('round 1 against the check, random sample: %d of %d readings changed, %d of them change whether the place is a change: %s' % (
        len(smp_dis), len(smp), len(flips), flips))
    print('in1694', dict(collections.Counter(r['in1694'] for r in out)), 'readBy', dict(collections.Counter(r['readBy'] for r in out)))
    if not same_streams: print('WARNING: the witness streams differ from collate.json; no 1694 scans')
    json.dump(out, open(os.path.join(OUTD, 'layer_items.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    if do_write:
        L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'changes-1730', 'kind': 'variants',
             'base': 'Frankfurt and Leipzig 1688, the first edition',
             'other': ('Halle 1730, the seventh edition, read on the page images of two copies '
                       '(archive.org %s, the Naples copy, and %s, the Florence copy), to which the items link; dated by Halle 1694, the '
                       'second edition (archive.org %s, the Getty copy)') % (WIT['1730a'][0], WIT['1730b'][0], WIT['1694'][0]),
             'description': DESCRIPTION % {'n': len(out), 'ctl': ctl_ok, 'nctl': len(ctl), 'smp': len(smp), 'dis': len(smp_dis), 'flips': len(flips)},
             'items': out}
        with open(LAYER, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, indent=1); f.write('\n')
        PBT = json.load(open(os.path.join(ROOT, 'editions', ED, 'edition.json'), encoding='utf-8'))['viewer']['pageBreak']
        mc.mark_data(DATA, out, OLD_TITLE, PBT)
        print('written', LAYER, 'and the marks in', DATA)


DESCRIPTION = (
    "The readings of the seventh edition (Halle 1730), where its words differ from this text (the "
    "first edition, 1688), each dated by the second edition (Halle 1694) where it can be. Found by a collation of the OCR of two copies "
    "of 1730 with the 1688 text (tools/transcription/tho_changes.py collate); every place where the copies do not both read the 1688 "
    "words, or read other words of the collection, was read on the 1730 page by Claude Sonnet (round 1: 805 places; round 2: 300 "
    "places that both copies read otherwise), and Claude Opus checked about a third of round 1 (268 readings: those the reader was "
    "unsure of, those with words noted outside the place, the long ones and a random sample); its reading stands. In the random "
    "sample Claude Opus changed %(dis)d of %(smp)d readings; %(flips)d of these decides whether the place is a change. The "
    "places the script judged OCR errors (9,405) were not read, except the 137 where both copies agree on other words (round 2). "
    "Of 40 such places read as controls in round 1, 3 were changes, and only 1 of the 3 is of the kind round 2 read: some 5%% of "
    "the places not read may hide a change, most of one word, that is not in the layer. A place is listed when the 1730 "
    "words differ from the 1688 words beyond spelling (ae, e and oe; i and y; u and v; doubled letters; ti and ci; h; accents), "
    "word division, abbreviations written out or made, punctuation, figures and words of one letter. Misprints of 1730 stay as "
    "printed. Dating (in1694): the 1694 OCR settles the place where it reads the 1688 words or the 1730 words exactly; else Claude "
    "Sonnet read it on the 1694 page. The OCR dating agreed with the page in %(ctl)d of %(nctl)d controls. Types: changed, added or "
    "dropped 'in 1694' (1694 already has the 1730 reading), 'after 1694' (1694 has the 1688 reading; the change came later, by 1730), "
    "'in 1694 and again after it' (1694 has a third reading, given in the content); '1688 misprint corrected' and 'misprint in "
    "1730' where the one word changed is found nowhere else in the collection's Latin. at: the 1688 words; otherReadings: the 1730 "
    "words, after them. readBy: who read the place. Not compared: Greek (60 places) and 26 places among German or French words, where the OCR fails; the headings of books and chapters; "
    "the notes, chapter summaries and the Quaestio de definitione favorabilium et odiosorum that the later editions add (they "
    "are not yet transcribed); the German Programma of 1691 and the index of 1730 (left out of the layer). %(n)d items."
)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'collate': collate()
    elif mode == 'prep': prep()
    elif mode == 'prep2': prep2()
    elif mode == 'layer': layer(sys.argv[2], '--write' in sys.argv)
    else: sys.exit('usage: tho_changes.py collate [--fresh] | prep | prep2 | layer <date> [--write]')
