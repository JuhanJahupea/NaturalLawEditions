# Where Broadie's text differs from 1740: the words where the OCR of both copies of a volume agree with each other against the text.
# Usage: python3 tools/transcription/tur_vote.py work/turnbull  ->  work/turnbull/vote.json (unit, text words, both OCR readings)
# Copies: vol. I, the ECCO film and the Boston copy; vol. II, two ECCO films. Long s is read as f in all (s and f made one letter).
import difflib, html, json, os, re, sys
from collections import defaultdict
D = sys.argv[1]
data = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
WIT = {'TUR40A': ['bim_eighteenth-century_the-principles-of-moral-_turnbull-george_1740_1', 'principlesofmora00turn'],
       'TUR40B': ['bim_eighteenth-century_the-principles-of-moral-_turnbull-george_1740_2', 'bim_eighteenth-century_christian-philosophy-or_turnbull-george_1740']}
if os.path.basename(os.path.normpath(D)) == 'fordyce':   # Fordyce 1754: the Google copy and the ECCO film
    WIT = {'FOR54': ['elementsmoralph00fordgoog', 'bim_eighteenth-century_the-elements-of-moral-ph_fordyce-david_1754']}


def words(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)-\s+(\w)', r'\1\2', t).replace('-', '')
    return re.findall(r"[a-z]+", t)


STREAM = {}
for v, fs in WIT.items():
    for f in fs:
        x = open(os.path.join(D, 'ia', f + '_djvu.xml'), encoding='utf-8', errors='replace').read()
        ws, pos = [], []   # the words and, for each, (leaf, left, bottom, right, top) of the OCR word it comes from
        for leaf, o in enumerate(re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)):
            el = re.findall(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)[^"]*"[^>]*>([^<]*)</WORD>', o); i = 0
            while i < len(el):
                t = html.unescape(el[i][4]); c = tuple(int(v) for v in el[i][:4])
                while t.endswith('-') and i + 1 < len(el): i += 1; t = t[:-1] + html.unescape(el[i][4])
                for w in words(t): ws.append(w); pos.append((leaf,) + c)
                i += 1
        idx = defaultdict(list)
        for i in range(len(ws) - 3): idx[tuple(ws[i:i + 4])].append(i)
        STREAM[f] = (ws, idx, pos)


def strip(h): return re.sub(r'<[^>]+>', ' ', re.sub(r'<span class="pb"[^>]*>[^<]*</span>', ' ', h))


def diffs(A, f):
    ws, idx, pos = STREAM[f]
    hits = sorted(idx[tuple(A[i:i + 4])][0] - i for i in range(0, len(A) - 3) if len(idx.get(tuple(A[i:i + 4]), ())) == 1)
    if len(hits) < 2: return None
    c = hits[len(hits) // 2]; a = max(0, c - 60); b = min(len(ws), c + len(A) + 60)
    O = ws[a:b]; sm = difflib.SequenceMatcher(None, A, O, autojunk=False); out = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal': continue
        box = pos[max(a + j1 - 2, 0):a + j2 + 2]; box = [p for p in box if p[0] == box[len(box) // 2][0]]
        where = [box[0][0], min(p[1] for p in box), min(p[4] for p in box), max(p[3] for p in box), max(p[2] for p in box)] if box else None
        if tag == 'insert': out[(i1, i1)] = (' '.join(O[j1:j2]), where); continue
        out[(i1, i2)] = (' '.join(O[j1:j2]), where)
    return out


def subseq(a, b):
    it = iter(b); return all(c in it for c in a)


CONF = [('f', 'l'), ('f', 'j'), ('n', 'u'), ('a', 'o'), ('e', 'c'), ('t', 'l'), ('h', 'b'), ('m', 'rn'), ('fi', 'h'), ('ft', 'll'), ('ft', 'fl'), ('f', 't'), ('i', 'l'), ('e', 'o'), ('r', 'i')]


def ocr_confusion(t, o):
    # one OCR misreading of a letter in both copies (long s as l, u as n, ...)
    if len(t) != len(o) and abs(len(t) - len(o)) > 1: return False
    for x, y in CONF:
        for i in range(len(t)):
            if t[i:i + len(x)] == x and t[:i] + y + t[i + len(x):] == o: return True
            if o[i:i + len(x)] == x and o[:i] + y + o[i + len(x):] == t: return True
    return False


# the words of the English texts of the collection: an OCR reading made of them may be the print's
VOCAB = set()
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for ed in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
    try: E = json.load(open(os.path.join(ROOT, 'editions', ed, 'edition.json'), encoding='utf-8'))
    except FileNotFoundError: continue
    if E.get('lang') != 'en': continue
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']:
        VOCAB.update(words(u.get('text', '') + ' ' + ' '.join(n.get('text', '') for n in u.get('notes', []))))
res = []; nonaligned = 0
for s in data['sections']:
    if not s['pages']: continue
    v = s['pages'][0]['vol']
    A = words(strip(s['html']))
    if len(A) < 8: continue
    d = [diffs(A, f) for f in WIT[v]]
    if None in d: nonaligned += 1; continue
    for k, (o, where) in d[0].items():
        t = ' '.join(A[k[0]:k[1]])
        if not t or not (k in d[1] and d[1][k][0] == o and (k[1] - k[0]) <= 4 and len(o.split()) <= 5): continue
        if o.replace(' ', '') == t.replace(' ', ''): continue                       # spacing: the OCR joins or splits words
        if len(o.split()) > len(t.split()) and subseq(t.replace(' ', ''), o.replace(' ', '')): continue   # a margin note read into the line
        if len(t.split()) == 1 and len(o.split()) == 1 and ocr_confusion(t, o): continue
        if not o and len(t.split()) == 1 and len(t) < 4: continue              # a short word the OCR of both lost
        if o and not all(w in VOCAB for w in o.split()): continue               # the OCR reading is no word
        if True:
            # same reading in both copies against the text
            res.append({'unit': s['id'], 'vol': v, 'text': ' '.join(A[k[0]:k[1]]), 'ocr': o, 'where': [where, d[1][k][1]],
                        'context': ' '.join(A[max(0, k[0] - 6):k[0]]) + ' [' + ' '.join(A[k[0]:k[1]]) + '] ' + ' '.join(A[k[1]:k[1] + 6])})
json.dump(res, open(os.path.join(D, 'vote.json'), 'w'), ensure_ascii=False, indent=1)
print('readings of both copies against the text', len(res), 'units not aligned', nonaligned)
for r in res: print(' ', r['unit'], '|', r['context'], '|', r['ocr'])
