# QC of Lieberman's text of De Lolme's Constitution of England (work/delolme/data.json) against the djvu OCR of three copies of
# London 1784, the fourth edition: the New York Public Library copy (constitutioneng06lolmgoog, the page links), the Oxford copy
# (constitutioneng05lolmgoog), both Google scans, and the ECCO film (bim_eighteenth-century_the-constitution-of-engl_de-lolme-
# jean-louis_1784). Usage: python3 -I tools/transcription/dlc_qc.py work/delolme
# Long s is read as f in all three (s and f made one letter). The text and each of De Lolme's notes are aligned word by word with
# the OCR stream of each copy. Writes work/delolme/qc.json: per unit the share of its words matched in each copy; the places where
# two or three copies read the same against the text, after setting aside spacing, single-letter OCR confusions and readings that
# are no English word ("vote"); and the words of the text that no copy and no English text of the collection holds ("odd").
import collections, difflib, html, json, os, re, sys

D = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
data = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
WIT = ['constitutioneng06lolmgoog', 'constitutioneng05lolmgoog', 'bim_eighteenth-century_the-constitution-of-engl_de-lolme-jean-louis_1784']
SIG = {WIT[0]: 'NY', WIT[1]: 'OX', WIT[2]: 'EC'}


def words(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)-\s+(\w)', r'\1\2', t).replace('-', '')
    return re.findall(r"[a-z]+", t)


STREAM = {}
for f in WIT:
    x = open(os.path.join(D, 'ia', f + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    ws, pos = [], []
    for leaf, o in enumerate(re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)):
        el = re.findall(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)[^"]*"[^>]*>([^<]*)</WORD>', o); i = 0
        while i < len(el):
            t = html.unescape(el[i][4]); c = tuple(int(v) for v in el[i][:4])
            while t.endswith(('-', '¬')) and i + 1 < len(el): i += 1; t = t[:-1] + html.unescape(el[i][4])
            for w in words(t): ws.append(w); pos.append((leaf,) + c)
            i += 1
    idx = collections.defaultdict(list)
    for i in range(len(ws) - 3): idx[tuple(ws[i:i + 4])].append(i)
    STREAM[f] = (ws, idx, pos)


def strip(h): return re.sub(r'<[^>]+>', ' ', re.sub(r'<span class="pb"[^>]*>[^<]*</span>', '', h))


def align(A, f):
    """The diffs of A against copy f: {(i1, i2): (OCR words, (leaf, left, top, right, bottom))}, and the share matched."""
    ws, idx, pos = STREAM[f]
    hits = sorted(idx[tuple(A[i:i + 4])][0] - i for i in range(0, len(A) - 3) if len(idx.get(tuple(A[i:i + 4]), ())) == 1)
    if len(hits) < 2: return None, 0
    c = hits[len(hits) // 2]; a = max(0, c - 60); b = min(len(ws), c + len(A) + 60)
    O = ws[a:b]; sm = difflib.SequenceMatcher(None, A, O, autojunk=False); out = {}
    blocks = [m for m in sm.get_matching_blocks() if m.size]
    if not blocks: return None, 0
    lo, hi = blocks[0].b, blocks[-1].b + blocks[-1].size   # the OCR between the first and the last word matched
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal': continue
        if j2 <= lo or j1 >= hi: continue
        box = pos[max(a + j1 - 2, 0):a + j2 + 2]; box = [p for p in box if p[0] == box[len(box) // 2][0]]
        where = [box[0][0], min(p[1] for p in box), min(p[4] for p in box), max(p[3] for p in box), max(p[2] for p in box)] if box else None
        out[(i1, i1 if tag == 'insert' else i2)] = (' '.join(O[j1:j2]), where)
    return out, sum(m.size for m in blocks) / len(A)


HEADS = {'the', 'conftitution', 'of', 'england', 'f'}   # the running heads of the print


def noise(t, o):
    """OCR misreadings common to the copies: the ct ligature, a long s lost, the running head, an ae ligature."""
    tt, oo = t.replace(' ', ''), o.replace(' ', '')
    if tt and any(tt.replace('ct', r) == oo for r in ('d', 'ft', 'f', '', 'a', 't', 'c', 'e')): return True
    if tt.startswith('f') and tt[1:] == oo: return True
    if o and set(o.split()) <= HEADS and (not t or 'conftitution' in o or 'england' in o): return True
    if tt.replace('ae', 'a') == oo or tt.replace('ae', '') == oo: return True
    return False


def subseq(a, b):
    it = iter(b); return all(c in it for c in a)


CONF = [('f', 'l'), ('f', 'j'), ('n', 'u'), ('a', 'o'), ('e', 'c'), ('t', 'l'), ('h', 'b'), ('m', 'rn'), ('fi', 'h'), ('ft', 'll'), ('ft', 'fl'),
        ('f', 't'), ('i', 'l'), ('e', 'o'), ('r', 'i'), ('c', 't'), ('b', 'h'), ('ff', 'fl'), ('d', 'cl'), ('u', 'a'), ('v', 'y')]


def ocr_confusion(t, o):
    if abs(len(t) - len(o)) > 1: return False
    for x, y in CONF:
        for i in range(len(t)):
            if t[i:i + len(x)] == x and t[:i] + y + t[i + len(x):] == o: return True
            if o[i:i + len(x)] == x and o[:i] + y + o[i + len(x):] == t: return True
    return False


VOCAB = collections.Counter()
for ed in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
    try: E = json.load(open(os.path.join(ROOT, 'editions', ed, 'edition.json'), encoding='utf-8'))
    except FileNotFoundError: continue
    if E.get('lang') != 'en' or ed.startswith('delolme'): continue
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']:
        VOCAB.update(words(u.get('text', '') + ' ' + ' '.join(n.get('text', '') for n in u.get('notes', []))))
OCRV = collections.Counter(w for f in WIT for w in STREAM[f][0])
TEXTV = collections.Counter()
SEQ = []
for s in data['sections']:
    seqs = [('t', words(strip(s['html'])))] + [('n%d' % k, words(strip(n['html']))) for k, n in enumerate(s['notes'])]
    for part, A in seqs: TEXTV.update(A); SEQ.append((s['id'], part, A))

units = collections.defaultdict(dict); vote = []; nonaligned = []
tot = collections.Counter(); totw = 0
for uid, part, A in SEQ:
    if len(A) < 8: continue
    res = {}
    for f in WIT:
        d, share = align(A, f)
        res[f] = d
        units[uid].setdefault(SIG[f], []).append(round(share, 3))
        if part == 't': tot[f] += share * len(A)
    if part == 't': totw += len(A)
    got = [f for f in WIT if res[f] is not None]
    if len(got) < 2: nonaligned.append((uid, part)); continue
    keys = collections.Counter(k for f in got for k in res[f])
    for k, n in keys.items():
        if n < 2: continue
        rd = collections.defaultdict(list)
        for f in got:
            if k in res[f]: rd[res[f][k][0]].append(f)
        o, fs = max(rd.items(), key=lambda x: len(x[1]))
        if len(fs) < 2: continue
        t = ' '.join(A[k[0]:k[1]])
        if not t and not o: continue
        if (k[1] - k[0]) > 4 or len(o.split()) > 5: continue
        if o.replace(' ', '') == t.replace(' ', ''): continue                       # spacing
        if noise(t, o): continue
        if t and len(o.split()) > len(t.split()) and subseq(t.replace(' ', ''), o.replace(' ', '')): continue
        if len(t.split()) == 1 and len(o.split()) == 1 and ocr_confusion(t, o): continue
        if not o and len(t.split()) == 1 and len(t) < 4: continue                 # a short word lost by the OCR
        if not t and all(len(w) < 3 for w in o.split()): continue                 # specks
        if o and not all(VOCAB[w] or TEXTV[w] for w in o.split()): continue       # the OCR reading is no word
        vote.append({'unit': uid, 'part': part, 'text': t, 'ocr': o, 'copies': [SIG[f] for f in fs],
                     'where': {SIG[f]: res[f][k][1] for f in fs},
                     'context': ' '.join(A[max(0, k[0] - 6):k[0]]) + ' [' + t + '] ' + ' '.join(A[k[1]:k[1] + 6])})
odd = []
for uid, part, A in SEQ:
    for i, w in enumerate(A):
        if not OCRV[w] and not VOCAB[w] and TEXTV[w] <= 1 and len(w) > 2:
            odd.append({'unit': uid, 'part': part, 'word': w, 'context': ' '.join(A[max(0, i - 6):i + 7])})
json.dump({'units': units, 'vote': vote, 'odd': odd, 'nonaligned': nonaligned}, open(os.path.join(D, 'qc.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('words of the text matched:', {SIG[f]: round(tot[f] / totw, 3) for f in WIT}, 'sequences not aligned', len(nonaligned))
print('readings of two or three copies against the text:', len(vote), collections.Counter(len(v['copies']) for v in vote))
print('words in no copy and no English text of the collection:', len(odd))
for v in vote: print(' ', v['unit'], v['part'], '|', v['context'], '|', v['ocr'], v['copies'])
