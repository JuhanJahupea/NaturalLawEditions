# QC of Turnbull, Observations upon Liberal Education (work/turnbull_obs/data.json) against the djvu OCR of the ECCO film of
# London 1742, the one copy on archive.org. Usage: python3 tools/transcription/tob_qc.py work/turnbull_obs
# Writes qc.json (the match rate of each unit), vote.json (the places where the OCR reads words of English against the text,
# with the box of the line on the leaf, for tob_sheet.py) and qc_suspects.json (runs of four words or more of the text that the
# OCR holds nowhere). Long s is read as f: s and f are made one letter.
import difflib, html, json, os, re, sys
from collections import Counter, defaultdict

D = sys.argv[1]
IA = 'bim_eighteenth-century_observations-upon-libera_turnbull-george_1742'
data = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))


def words(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)-\s+(\w)', r'\1\2', t).replace('-', '')
    return re.findall(r"[a-z]+", t)


# the OCR as one stream of words, each with (leaf, left, bottom, right, top) of the OCR word it comes from
x = open(os.path.join(D, 'ia', IA + '_djvu.xml'), encoding='utf-8', errors='replace').read()
WS, POS, RAW = [], [], []   # RAW: the OCR token each word comes from, with its punctuation
for leaf, o in enumerate(re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)):
    el = re.findall(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)[^"]*"[^>]*>([^<]*)</WORD>', o); i = 0
    while i < len(el):
        t = html.unescape(el[i][4]); c = tuple(int(v) for v in el[i][:4])
        while t.endswith('-') and i + 1 < len(el): i += 1; t = t[:-1] + html.unescape(el[i][4])
        for w in words(t): WS.append(w); POS.append((leaf,) + c); RAW.append(t)
        i += 1
IDX = defaultdict(list)
for i in range(len(WS) - 3): IDX[tuple(WS[i:i + 4])].append(i)
ALL = ' ' + ' '.join(WS) + ' '


def strip(h): return re.sub(r'<[^>]+>', ' ', re.sub(r'<span class="pb"[^>]*>[^<]*</span>', ' ', h))


FIRST = {}
for i, p in enumerate(POS): FIRST.setdefault(p[0], i)


def align(A, leaves):
    """The text words A against the OCR of the leaves of the unit and the next leaf; without leaves, against the stretch of the
    OCR stream found by 4-grams that occur once in each."""
    if leaves:
        a = FIRST.get(min(leaves), 0); b = min(FIRST.get(max(leaves) + 2, len(WS)), len(WS))
    else:
        hits = sorted(IDX[tuple(A[i:i + 4])][0] - i for i in range(0, len(A) - 3) if len(IDX.get(tuple(A[i:i + 4]), ())) == 1)
        if len(hits) < 2: return None
        c = hits[len(hits) // 2]; a = max(0, c - 40); b = min(len(WS), c + len(A) + 40)
    O = WS[a:b]
    return a, O, difflib.SequenceMatcher(None, A, O, autojunk=False)


CONF = [('f', 'l'), ('f', 'j'), ('n', 'u'), ('a', 'o'), ('e', 'c'), ('t', 'l'), ('h', 'b'), ('m', 'rn'), ('fi', 'h'), ('ft', 'll'),
        ('ft', 'fl'), ('f', 't'), ('i', 'l'), ('e', 'o'), ('r', 'i'), ('c', 'o'), ('u', 'a'), ('b', 'h'), ('ff', 'f')]


def ocr_confusion(t, o):
    """One misreading of a letter or two by the OCR (long s as l, u as n, ...)."""
    if abs(len(t) - len(o)) > 1: return False
    for p, q in CONF:
        for i in range(len(t)):
            if t[i:i + len(p)] == p and t[:i] + q + t[i + len(p):] == o: return True
            if o[i:i + len(p)] == p and o[:i] + q + o[i + len(p):] == t: return True
    return False


def subseq(a, b):
    it = iter(b); return all(c in it for c in a)


# the words of the English texts of the collection: an OCR reading made of them may be the print's
VOCAB = Counter()
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for ed in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
    try: E = json.load(open(os.path.join(ROOT, 'editions', ed, 'edition.json'), encoding='utf-8'))
    except (FileNotFoundError, NotADirectoryError): continue
    if E.get('lang') != 'en' or ed == 'turnbull-observations-1742': continue
    try: T = json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))
    except FileNotFoundError: continue
    for u in T['units']:
        VOCAB.update(words(u.get('text', '') + ' ' + ' '.join(n.get('text', '') for n in u.get('notes', []))))

SHORT = ('a', 'i', 'an', 'as', 'at', 'be', 'by', 'do', 'he', 'if', 'in', 'is', 'it', 'me', 'my', 'no', 'of', 'on', 'or', 'so', 'to',
         'up', 'us', 'we')
HEAD = {'obfervationf', 'upon', 'liberal', 'education', 'introduction', 'contentf', 'dedication'}
out = {}; tot = [0, 0]; vote = []; sus = []; nonaligned = []
for s in data['sections']:
    seqs = [('text', strip(s['html']))] + [('note %s' % n['mark'], strip(n['html'])) for n in s['notes']]
    for where_, t in seqs:
        A = words(t)
        if len(A) < 8: continue
        r = align(A, [p['leaf'] for p in s['pages'] if p.get('leaf') is not None])
        if r is None: nonaligned.append((s['id'], where_)); continue
        a, O, sm = r
        m = sum(b.size for b in sm.get_matching_blocks()); tot[0] += m; tot[1] += len(A)
        if where_ == 'text': out[s['id']] = {'words': len(A), 'matched': round(m / len(A), 3)}
        ops = sm.get_opcodes()
        for oi, (tag, i1, i2, j1, j2) in enumerate(ops):
            if tag == 'equal': continue
            # the OCR is trusted only where it reads three words or more right on either side
            flank = 0 < oi < len(ops) - 1 and ops[oi - 1][0] == ops[oi + 1][0] == 'equal' and \
                ops[oi - 1][2] - ops[oi - 1][1] >= 3 and ops[oi + 1][2] - ops[oi + 1][1] >= 3
            tt, o = ' '.join(A[i1:i2]), ' '.join(O[j1:j2])
            if tag == 'insert' and (j2 - j1 > 3 or i1 == 0 or i2 == len(A)): continue
            if i2 - i1 >= 4:
                miss = [i for i in range(i1, i2 - 2) if ' %s ' % ' '.join(A[i:i + 3]) not in ALL]
                if len(miss) == i2 - i1 - 2: sus.append((s['id'], where_, tt, o[:120]))
                continue
            if tag == 'delete' or j2 - j1 > 4 or not flank: continue
            if o.replace(' ', '') == tt.replace(' ', ''): continue                 # spacing
            if len(o.split()) > len(tt.split()) and subseq(tt.replace(' ', ''), o.replace(' ', '')): continue
            if i2 - i1 == 1 and j2 - j1 == 1 and ocr_confusion(tt, o): continue
            if tag == 'insert' and (o.split() == A[i2:i2 + j2 - j1] or o.split() == A[i1 - (j2 - j1):i1]): continue   # catchword
            if tag == 'insert' and set(o.split()) & HEAD: continue                                                  # running head
            if not all(VOCAB[w] >= 20 and (len(w) > 2 or w in SHORT) for w in o.split()): continue
            if tag == 'replace' and i2 - i1 == 1 and j2 - j1 == 1 and VOCAB[o] < 100 and difflib.SequenceMatcher(None, tt, o).ratio() >= 0.75: continue
            box = POS[a + j1:a + j2]; box = [p for p in box if p[0] == box[0][0]]
            wh = [box[0][0], min(p[1] for p in box), min(p[4] for p in box), max(p[3] for p in box), max(p[2] for p in box)]
            vote.append({'unit': s['id'], 'in': where_, 'text': tt, 'ocr': o, 'where': wh,
                         'context': ' '.join(A[max(0, i1 - 6):i1]) + ' [' + tt + '] ' + ' '.join(A[i2:i2 + 6])})
json.dump({'units': out}, open(os.path.join(D, 'qc.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(vote, open(os.path.join(D, 'vote.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(sus, open(os.path.join(D, 'qc_suspects.json'), 'w'), ensure_ascii=False, indent=1)
print('words matched', round(tot[0] / tot[1], 3), 'units', len(out), 'not aligned', len(nonaligned), nonaligned[:10])
for k, v in sorted(out.items(), key=lambda kv: kv[1]['matched'])[:12]: print(' ', k, v['words'], v['matched'])
print('places where the OCR reads words against the text', len(vote))
for r in vote: print(' ', r['unit'], r['in'], '|', r['context'], '|', r['ocr'])
print('runs of four words or more in no OCR', len(sus))
for k, w, a, o in sus: print('  ', k, w, '|', a[:110], '|', o[:70])

# Quotation marks. Moore supplies quotation marks that Turnbull left open, and the XML does not mark them. For each mark of the
# text, the OCR tokens beside the word it stands at are searched for a quotation mark (the OCR reads the 1742 marks as “ ” „ « »
# or "). A mark with none beside it is a candidate for Moore's.
QM = '“”"„«»'
quotes = []
for s in data['sections']:
    seqs = [('text', strip(s['html']))] + [('note %s' % n['mark'], strip(n['html'])) for n in s['notes']]
    for where_, t in seqs:
        t = html.unescape(t)
        if '“' not in t and '”' not in t: continue
        A = words(t)
        r = align(A, [p['leaf'] for p in s['pages'] if p.get('leaf') is not None])
        if r is None: continue
        a, O, sm = r
        m = {}
        for blk in sm.get_matching_blocks():
            for k in range(blk.size): m[blk.a + k] = blk.b + k
        for pos, ch in enumerate(t):
            if ch not in '“”': continue
            i = len(words(t[:pos])); i = i if ch == '“' else i - 1
            j = m.get(i)
            ctx = t[max(0, pos - 50):pos + 50].replace('\n', ' ')
            if j is None: quotes.append({'unit': s['id'], 'in': where_, 'mark': ch, 'seen': None, 'context': ctx}); continue
            near = RAW[a + j - 1:a + j + 2]
            seen = any(c in tok for tok in near for c in QM)
            quotes.append({'unit': s['id'], 'in': where_, 'mark': ch, 'seen': seen, 'context': ctx, 'where': list(POS[a + j])})
json.dump(quotes, open(os.path.join(D, 'quotes.json'), 'w'), ensure_ascii=False, indent=1)
print('quotation marks', len(quotes), 'with a mark in the OCR beside them', sum(1 for q in quotes if q['seen']),
      'without', sum(1 for q in quotes if q['seen'] is False), 'word not aligned', sum(1 for q in quotes if q['seen'] is None))
for ch in '“”':
    print('  ', ch, sum(1 for q in quotes if q['mark'] == ch and q['seen']), sum(1 for q in quotes if q['mark'] == ch and q['seen'] is False))
