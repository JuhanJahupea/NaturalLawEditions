# Collation of a Mackintosh text with two OCR copies of its base, for a text whose transcription source is a later revision
# (the State of France: Winch prints the text of the Miscellaneous Works, 1846, which restyles the Edinburgh Review of 1815).
# Each paragraph is aligned, as words and the marks , ; : . ? !, with each copy; where the two copies read the same thing against
# the text (one to three tokens: words of the vocabulary, a capital, a mark, or nothing), the place is proposed as a FIX entry
# (unit, old, new), the old string unique in the edition. The entries are read on the page images (mvg_sheet.py on 'pick')
# before they go into FIX_<KEY> of mvg_data.py.
# Usage: python3 tools/transcription/mvg_collate.py <key> [data.json]  -> work/mackintosh/<key>/collate.json
import difflib, html, json, os, re, sys, unicodedata
from collections import defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'mackintosh')
KEY = sys.argv[1]
DATA = sys.argv[2] if len(sys.argv) > 2 else os.path.join(W, KEY, 'data.json')
data = json.load(open(DATA, encoding='utf-8'))
COPIES = {'sf': ['edinburghreviewo24londuoft', 'sim_edinburgh-review-critical-journal_1815-02_24_48']}[KEY]
MARKS = ',;:.?!'
TOK = re.compile(r"[^\W_]+(?:[-'’][^\W_]+)*|[,;:.?!]")


def fold(w):
    w = ''.join(c for c in unicodedata.normalize('NFKD', w) if not unicodedata.combining(c))
    return w.lower().replace('’', "'").replace('æ', 'ae').replace('œ', 'oe')


VOCAB = set()
for ed in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
    try: E = json.load(open(os.path.join(ROOT, 'editions', ed, 'edition.json'), encoding='utf-8'))
    except (FileNotFoundError, NotADirectoryError): continue
    if E.get('lang') != 'en' or ed.startswith('mackintosh-'): continue
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']:
        for t in [u.get('text', '')] + [n.get('text', '') for n in u.get('notes', [])]:
            VOCAB.update(fold(w) for w in TOK.findall(t) if w not in MARKS)
VOCAB.update(fold(w) for w in TOK.findall(re.sub(r'<[^>]+>', ' ', open(os.path.join(W, 'oll', 'Mackintosh_1301.xml'), encoding='utf-8').read())))


def stream(f):
    """Tokens of a copy, with (leaf, l, t, r, b); the first line of each page (the running head) left out, line-end hyphens joined."""
    x = open(os.path.join(W, 'ia', f + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = []; pending = None
    for leaf, o in enumerate(re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)):
        for k, ln in enumerate(re.findall(r'<LINE[^>]*>.*?</LINE>', o, re.S)):   # notes are <LINE x-struct="caption">
            if k == 0: continue
            ws = re.findall(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)[^"]*"[^>]*>([^<]*)</WORD>', ln)
            for j, (c0, c1, c2, c3, w) in enumerate(ws):
                w = html.unescape(w); box = (leaf, int(c0), int(c3), int(c2), int(c1))
                if pending: w = pending[0][:-1] + w; box = pending[1]; pending = None
                if j == len(ws) - 1 and len(w) > 1 and w.endswith('-'): pending = (w, box); continue
                for m in TOK.finditer(w): out.append((m.group(), box))
    return out


S = {}
for f in COPIES:
    toks = stream(f); low = [fold(t) for t, b in toks]
    idx = defaultdict(list)
    for i in range(len(low) - 3): idx[tuple(low[i:i + 4])].append(i)
    S[f] = (toks, low, idx)

# paragraphs of the text as FIX sees them: each paragraph's text, pb spans left out
PARAS = []
for s in data['sections']:
    parts = [('t', s['html'])] + [('n%d' % i, n['html']) for i, n in enumerate(s['notes'])]
    for part, h in parts:
        h = re.sub(r'<span class="pb"[^>]*>[^<]*</span>', '', h)
        for p in re.split(r'<span class="para"></span>', h):
            PARAS.append((s['id'], part, html.unescape(re.sub(r'<[^>]+>', '', p))))
ALL = [t for u, p, t in PARAS]
def count(x): return sum(t.count(x) for t in ALL)


out = []
for unit, part, t in PARAS:
    toks = [(m.group(), m.start(), m.end()) for m in TOK.finditer(t)]
    A = [fold(x[0]) for x in toks]
    if len(A) < 6: continue
    R = {}
    for f in COPIES:
        ctoks, low, idx = S[f]
        hits = sorted(idx[tuple(A[i:i + 4])][0] - i for i in range(len(A) - 3) if len(idx.get(tuple(A[i:i + 4]), ())) == 1)
        if len(hits) < 2: R[f] = None; continue
        c = hits[len(hits) // 2]; a = max(0, c - 20); b = min(len(low), c + len(A) + 20)
        r = {}
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, low[a:b], autojunk=False).get_opcodes():
            if tag == 'equal':
                for k in range(i2 - i1):   # a capital
                    if ctoks[a + j1 + k][0] != toks[i1 + k][0] and ctoks[a + j1 + k][0].lower() == toks[i1 + k][0].lower():
                        r[(i1 + k, i1 + k + 1)] = ([ctoks[a + j1 + k][0]], ctoks[a + j1 + k][1])
                continue
            if i2 - i1 <= 3 and j2 - j1 <= 3 and 0 < i1 and i2 < len(A):
                r[(i1, i2)] = ([x[0] for x in ctoks[a + j1:a + j2]], ctoks[a + min(j1, b - a - 1)][1])
        R[f] = r
    if any(v is None for v in R.values()): print('not aligned', unit, part, t[:60]); continue
    f0, f1 = COPIES
    agreed = []
    for k in sorted(set(R[f0]) & set(R[f1])):
        r0, r1 = R[f0][k][0], R[f1][k][0]
        if r0 != r1: continue
        if not all(x in MARKS or fold(x) in VOCAB for x in r0): continue
        agreed.append((k, r0, R[f0][k][1], R[f1][k][1]))
    # places a token or less apart make one entry (a mark and the capital after it)
    clusters = []
    for k, r0, w0, w1 in agreed:
        if clusters and k[0] <= clusters[-1][-1][0][1] + 1: clusters[-1].append((k, r0, w0, w1))
        else: clusters.append([(k, r0, w0, w1)])
    for cl in clusters:
        i1, i2 = cl[0][0][0], cl[-1][0][1]
        rep = {k[0]: (k[1], r0) for k, r0, w0, w1 in cl}
        # the old string: from the token before to the token after, widened until it is unique
        lo, hi = i1 - 1, i2
        while True:
            a0 = toks[lo][1]; b0 = toks[hi][2]
            old = t[a0:b0]
            if count(old) == 1 or (lo == 0 and hi == len(toks) - 1): break
            if lo > 0: lo -= 1
            if hi < len(toks) - 1: hi += 1
        # the new string: kept tokens with the text's own characters between neighbours, new tokens spaced as words and marks
        seg = []; j = lo
        while j <= hi:
            if j in rep:
                e, r0 = rep[j]; seg += [(None, x) for x in r0]
                if e == j: seg.append((j, toks[j][0])); j += 1   # an insertion before token j
                else: j = e
                continue
            seg.append((j, toks[j][0])); j += 1
        new = ''
        for n, (j, x) in enumerate(seg):
            if n == 0: new = x; continue
            pj = seg[n - 1][0]
            if j is not None and pj is not None and j == pj + 1: new += t[toks[pj][2]:toks[j][1]] + x
            else: new += ('' if x in MARKS else ' ') + x
        if new == old: continue
        out.append({'unit': unit, 'part': part, 'old': old, 'new': new,
                    'text': ' | '.join(' '.join(x[0] for x in toks[k[0]:k[1]]) for k, r0, w0, w1 in cl),
                    'ocr': ' | '.join(' '.join(r0) for k, r0, w0, w1 in cl),
                    'context': t[max(0, toks[lo][1] - 40):toks[hi][2] + 30],
                    'where': {f0: list(cl[0][2]), f1: list(cl[0][3])}})
json.dump(out, open(os.path.join(W, KEY, 'collate.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for r in out: print(r['unit'], r['part'], '|', repr(r['old']), '->', repr(r['new']))
print(len(out), 'places')
