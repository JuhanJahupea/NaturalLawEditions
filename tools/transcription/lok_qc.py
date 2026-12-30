# Where the Liberty Fund XML (OLL title 222) differs from the 1764 print: each unit and note aligned word by word with the OCR of
# three copies of 1764 on archive.org (lok_shared.COPIES: J, the John Carter Brown Library copy; E, the ECCO film of the British
# Library copy; Y, the York University copy). Long s is read as f in all (s and f made one letter); numbers are words, so that
# page references are compared. Model: tools/transcription/mvg_qc.py.
# Usage: python3 -I tools/transcription/lok_qc.py [<data.json>]      -> work/locke/qc.json
# votes: two or three copies agree on a reading against the text, the reading made of words (VOCAB), not a spacing, a lost short
# word or a common OCR confusion. numbers: a number of the text that two copies read otherwise. nonaligned: a part no copy
# aligns with. unmatched: eight words or more of a copy, mostly words, that no part of the text matched (the running heads
# and catchwords are left out by their place).
import collections, difflib, json, os, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lok_shared as S

DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(S.W, 'data.json')
data = S.load(DATA)
COPIES = ['J', 'E', 'Y']

STREAM = {}
for c in COPIES:
    ident = S.COPIES[c]['id']; LL = S.leaf_lines(ident)
    ws, pos = [], []
    for leaf, lf in enumerate(LL):
        el = lf['words']; i = 0
        # the head line of a body page (running title and page number) is not text
        top = min((w['box'][1] for w in el), default=0)
        while i < len(el):
            t = el[i]['text']; j = i
            while t.endswith(('-', '¬', '—')) and j + 1 < len(el) and t.endswith(('-', '¬')): j += 1; t = t[:-1] + el[j]['text']
            box = el[i]['box']
            for w in S.words(t): ws.append(w); pos.append((leaf, i, j))
            i = j + 1
    idx = defaultdict(list)
    for i in range(len(ws) - 3): idx[tuple(ws[i:i + 4])].append(i)
    STREAM[c] = (ws, idx, pos, [False] * len(ws))


EQ = {c: {} for c in COPIES}
RANGE = {c: None for c in COPIES}   # the leaves of the copy where the unit's text was aligned: its notes are looked for there   # for the part being compared: index of a text word -> its OCR word, where the two are equal


def diffs(A, c, leaves=None):
    """leaves: the copy's leaves of the part's pages (one either side); only anchors there count, so that a passage the text
    gives twice (the Hooker notes of II §§ 94 and 111) is aligned with its own page."""
    ws, idx, pos, used = STREAM[c]; EQ[c].clear()
    def one(i):
        h = idx.get(tuple(A[i:i + 4]), ())
        if leaves: h = [p for p in h if leaves[0] <= pos[p][0] <= leaves[1]]
        return h[0] if len(h) == 1 else None
    hits = sorted((one(i), i) for i in range(0, len(A) - 3) if one(i) is not None)
    if len(hits) < 2 and not (len(A) < 30 and hits): return None
    m = sorted(p - i for p, i in hits)[len(hits) // 2]
    near = [(p, i) for p, i in hits if abs((p - i) - m) < 3 * len(A) + 400]
    a = max(0, min(p - i for p, i in near) - 60); b = min(len(ws), max(p + len(A) - i for p, i in near) + 60)
    O = ws[a:b]; sm = difflib.SequenceMatcher(None, A, O, autojunk=False); out = {}
    RANGE[c] = (pos[min(p for p, i in near)][0], pos[max(p for p, i in near)][0])
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for j in range(j1, j2): used[a + j] = True
            for k in range(i2 - i1): EQ[c][i1 + k] = pos[a + j1 + k]
            continue
        # where: the OCR words at the place, or the words either side of a gap: [(leaf, first element, last element)]
        if j2 > j1: at = [pos[a + j] for j in range(j1, j2)]
        else: at = [pos[a + j] for j in (j1 - 1, j1) if 0 <= a + j < len(pos)]
        out[(i1, i2)] = (' '.join(O[j1:j2]), at)
    return out


def subseq(a, b):
    it = iter(b); return all(ch in it for ch in a)


CONF = [('f', 'l'), ('f', 'j'), ('n', 'u'), ('a', 'o'), ('e', 'c'), ('t', 'l'), ('h', 'b'), ('m', 'rn'), ('fi', 'h'), ('ft', 'll'), ('ft', 'fl'),
        ('f', 't'), ('i', 'l'), ('e', 'o'), ('r', 'i'), ('c', 'e'), ('1', 'l'), ('1', 'i'), ('0', 'o'), ('5', 's'), ('5', 'f'),
        ('fh', 'm'), ('ff', 'll'), ('u', 'a'), ('ni', 'm'), ('in', 'm'), ('d', 'cl'), ('fl', 'ft'), ('b', 'h')]


def longs(t, o):
    """The OCR's misreadings of long s and its ligatures (ſt, ſh, ſl, ſſ, ſc): the reading is the text with an f (long s) or a
    group around it read as another letter or dropped."""
    if ' ' in t or ' ' in o: return False
    pats = [('ft', 'd'), ('ft', 'h'), ('ft', 'l'), ('ft', 'il'), ('ft', 'rt'), ('ft', 'he'), ('fh', 'h'), ('fl', 'h'), ('fl', 'f'),
            ('f', ''), ('fc', 'f'), ('fcend', 'fend'), ('ft', 'dr'), ('f', 'l'), ('f', 'i'), ('fte', 'he'), ('fla', 'ha'), ('ff', 'f'),
            ('ief', 'ef'), ('c', 'd'), ('ct', 'ft'), ('ct', 'd'), ('u', 'li'), ('ul', 'ri'), ('st', 'll'), ('ft', 'f'), ('fh', 'f')]
    for x, y in pats:
        i = t.find(x)
        while i >= 0:
            if t[:i] + y + t[i + len(x):] == o: return True
            i = t.find(x, i + 1)
    return False


def ocr_confusion(t, o):
    if longs(t, o): return True
    if abs(len(t) - len(o)) > 1: return False
    for x, y in CONF:
        for i in range(len(t)):
            if t[i:i + len(x)] == x and t[:i] + y + t[i + len(x):] == o: return True
            if o[i:i + len(x)] == x and o[:i] + y + o[i + len(x):] == t: return True
    return False


# the words of the English texts of the collection, of this XML and of the 1690 keyed text: an OCR reading made of them may be
# the print's
VOCAB = set()
for ed in sorted(os.listdir(os.path.join(S.ROOT, 'editions'))):
    try: E = S.load(os.path.join(S.ROOT, 'editions', ed, 'edition.json'))
    except (FileNotFoundError, NotADirectoryError): continue
    if E.get('lang') != 'en' or ed.startswith('locke-'): continue
    for u in S.load(os.path.join(S.ROOT, 'editions', ed, 'text.json'))['units']:
        VOCAB.update(S.words(u.get('text', '') + ' ' + ' '.join(n.get('text', '') for n in u.get('notes', []))))
TCP90 = os.path.join(S.ROOT, 'work', 'mackintosh', 'tcp', 'A48901.xml')
VOCAB.update(S.words(re.sub(r'<[^>]+>', ' ', open(TCP90, encoding='utf-8').read())))
VOCAB.update(str(n) for n in range(1000))
VOCAB0 = set(VOCAB)   # without this XML's words: the non-word screen
# the words unfolded (s and f apart), for the screen of s read as f and f as s by the keyers of the XML: the words of the
# collection's English texts and of the 1690 keyed text (long s as s)
VOCABU = collections.Counter()
UW = re.compile(r"[a-zà-ÿ]+")
for ed in sorted(os.listdir(os.path.join(S.ROOT, 'editions'))):
    try: E = S.load(os.path.join(S.ROOT, 'editions', ed, 'edition.json'))
    except (FileNotFoundError, NotADirectoryError): continue
    if E.get('lang') != 'en' or ed.startswith('locke-'): continue
    for u in S.load(os.path.join(S.ROOT, 'editions', ed, 'text.json'))['units']:
        VOCABU.update(UW.findall((u.get('text', '') + ' ' + ' '.join(n.get('text', '') for n in u.get('notes', []))).lower()))
VOCABU.update(UW.findall(re.sub(r'<[^>]+>', ' ', open(TCP90, encoding='utf-8').read()).replace('ſ', 's').lower()))
VOCAB.update(S.words(re.sub(r'<[^>]+>', ' ', open(S.XML, encoding='ascii').read())))


def keep(t, o):
    if o.replace(' ', '') == t.replace(' ', ''): return False                       # spacing
    if len(o.split()) > len(t.split()) and subseq(t.replace(' ', ''), o.replace(' ', '')): return False   # words read into the line
    if len(t.split()) == 1 and len(o.split()) == 1 and ocr_confusion(t, o): return False
    if not o and len(t.split()) == 1 and len(t) < 4 and not t.isdigit(): return False   # a short word the OCR lost
    if o and not all(w in VOCAB for w in o.split()): return False                     # the reading is no word
    return True


def strip(h): return S.plain(h)


TEXT4 = set()
for s0 in data['sections']:
    for h in [s0['html']] + [n['html'] for n in s0['notes']]:
        w0 = S.words(strip(h)); TEXT4.update(tuple(w0[i:i + 4]) for i in range(len(w0) - 3))


votes, numbers, nonaligned, spelling, nonwords, sf = [], [], [], [], [], []


def swaps(w):
    """The forms of w with one s read as f or one f as s, or every s and f swapped."""
    out = set()
    for k, ch in enumerate(w):
        if ch in 'sf': out.add(w[:k] + ('f' if ch == 's' else 's') + w[k + 1:])
    out.add(w.translate(str.maketrans('sf', 'fs')))
    return out - {w}
for s in data['sections']:
    parts = [('t', s['html'])] + [('n%d' % i, n['html']) for i, n in enumerate(s['notes'])]
    for part, h in parts:
        A = S.words(strip(h))
        if len(A) < 6: continue
        if part == 't':
            d = {c: diffs(A, c) for c in COPIES}; R = {c: RANGE[c] if d[c] is not None else None for c in COPIES}
        else:
            d = {c: diffs(A, c, R[c] and (R[c][0] - 1, R[c][1] + 1)) for c in COPIES}
        ok = [c for c in COPIES if d[c] is not None]
        if len(ok) < 2: nonaligned.append((s['id'], part, ok)); continue
        for i, w in enumerate(A):
            if not w.isdigit(): continue
            rd = {}
            for c in ok:
                r = next((d[c][k] for k in d[c] if k[0] <= i < k[1]), None)
                rd[c] = r[0] if r else w
            cnt = Counter(v for v in rd.values() if v != w)
            if cnt and cnt.most_common(1)[0][1] >= 2:
                numbers.append({'unit': s['id'], 'part': part, 'ix': [i, i + 1], 'text': w, 'copies': rd,
                                'context': ' '.join(A[max(0, i - 8):i]) + ' [' + w + '] ' + ' '.join(A[i + 1:i + 4])})
        # non-words of the text (no word of the collection's English or of the 1690 text): confirmed where two copies read the
        # same word at the place; else listed with each copy's reading
        eq = {c: dict(EQ[c]) for c in ok}
        for i, w in enumerate(A):
            if w in VOCAB0 or w.isdigit() or len(w) < 3: continue
            conf = [c for c in ok if i in eq[c]]
            if len(conf) >= 2: continue
            rd = {}; at = {}
            for c in ok:
                if i in eq[c]: rd[c] = w; at[c] = [eq[c][i]]
                else:
                    k = next((k for k in d[c] if k[0] <= i < k[1]), None)
                    if k: rd[c] = d[c][k][0]; at[c] = d[c][k][1]
            nonwords.append({'unit': s['id'], 'part': part, 'ix': [i, i + 1], 'text': w, 'reads': rd, 'at': at, 'confirmed': conf,
                             'context': ' '.join(A[max(0, i - 6):i]) + ' [' + w + '] ' + ' '.join(A[i + 1:i + 7])})
        # s and f: a word of the XML that no English text of the collection has, whose form with s for f (or f for s) they have
        tl = strip(h)
        for m in re.finditer(r"[A-Za-z]+", tl):
            w = m.group().lower()
            if VOCABU[w] or not ('s' in w or 'f' in w): continue
            alt = [x for x in swaps(w) if VOCABU[x] >= 2]
            if alt: sf.append({'unit': s['id'], 'part': part, 'span': [m.start(), m.end()], 'text': m.group(), 'alt': sorted(alt),
                               'context': tl[max(0, m.start() - 50):m.start()] + '[' + m.group() + ']' + tl[m.end():m.end() + 50]})
        allk = sorted(set(k for c in ok for k in d[c]))
        for k in allk:
            t = ' '.join(A[k[0]:k[1]])
            if (k[1] - k[0]) > 6: continue
            reads = {c: d[c][k][0] for c in ok if k in d[c]}
            cnt = Counter(reads.values())
            o, n = cnt.most_common(1)[0]
            ctx = ' '.join(A[max(0, k[0] - 6):k[0]]) + ' [' + t + '] ' + ' '.join(A[k[1]:k[1] + 6])
            if n >= 2 and len(t.split()) == 1 and len(o.split()) == 1 and o not in VOCAB and difflib.SequenceMatcher(None, t, o).ratio() >= 0.6:
                spelling.append({'unit': s['id'], 'part': part, 'ix': list(k), 'text': t, 'ocr': o,
                                 'copies': sorted(c for c in reads if reads[c] == o), 'context': ctx})
            if n >= 2 and len(o.split()) <= 6 and keep(t, o):
                votes.append({'unit': s['id'], 'part': part, 'ix': list(k), 'text': t, 'ocr': o,
                              'copies': sorted(c for c in reads if reads[c] == o), 'reads': reads,
                              'at': {c: d[c][k][1] for c in reads}, 'context': ctx})
unmatched = []
for c in COPIES:
    ws, idx, pos, used = STREAM[c]
    first = used.index(True); last = len(used) - 1 - used[::-1].index(True)
    i = first
    while i <= last:
        if used[i]: i += 1; continue
        j = i
        while j <= last and not used[j]: j += 1
        run = ws[i:j]
        good = [w for w in run if w in VOCAB and len(w) > 1]
        g4 = [tuple(run[k:k + 4]) for k in range(len(run) - 3)]
        intext = sum(1 for g in g4 if g in TEXT4)
        # a run the text has elsewhere (a leaf filmed twice, a passage given twice) is not missing text
        if len(run) >= 8 and len(good) >= 0.7 * len(run) and intext < 0.3 * max(1, len(g4)):
            unmatched.append({'copy': c, 'leaf': pos[i][0], 'n': len(run), 'words': ' '.join(run)[:600], 'before': ' '.join(ws[max(0, i - 8):i])})
        i = j
counts = {'s or f': len(sf), 'nonwords not confirmed': len(nonwords), 'votes': len(votes), 'votes of three copies': sum(1 for v in votes if len(v['copies']) == 3), 'numbers': len(numbers),
          'spelling': len(spelling), 'unmatched': len(unmatched), 'parts not aligned': len(nonaligned)}
S.dump({'counts': counts, 'sf': sf, 'nonwords': nonwords, 'votes': votes, 'numbers': numbers, 'spelling': spelling, 'unmatched': unmatched, 'nonaligned': nonaligned},
       os.path.join(S.W, 'qc.json'))
print(counts)
