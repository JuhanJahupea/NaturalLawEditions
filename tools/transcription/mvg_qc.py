# Where Winch's text (the Liberty Fund XML) differs from the base of a Mackintosh edition: the words where the OCR of the copies
# agree with each other against the text, and the stretches of the copies that no part of the text matches.
# Usage: python3 tools/transcription/mvg_qc.py <key> [<data.json>]   (key: vg, lp, ds, sf; data.json from mvg_data.py)
#   -> work/mackintosh/<key>/qc.json: {'votes': [...], 'single': [...], 'unmatched': [...], 'counts': {...}}
# Copies (work/mackintosh/ia/): the Vindiciae, the ECCO film and the Osmania copy (DLI) of the third edition; the Letter to Pitt,
# the ECCO film (the only copy found); the Discourse (the keyed text of 1828), the Queen's and the Michigan copies of the second
# edition and Winch's text (that of 1846, work/mackintosh/ds/winch_D.txt); the lectures, the Toronto and the New York copies of the Memoirs (1836); the State
# of France, the Toronto copy and the microfilm of the Edinburgh Review vol. 24. Long s is read as f in all (s and f made one
# letter); numbers are words, so that page references are compared.
# votes: two copies agree against the text (for the Discourse, Winch's text counts as a copy). single: a vol. with one copy; its readings that are
# words, other than OCR confusions. spelling: two copies agree on one word that is no word of the vocabulary and is like the text's
# (a spelling or a name that the text regularizes; the votes leave such readings out). numbers: each number of the text that a copy reads otherwise. unmatched: eight or more words
# of a copy, mostly words, that no unit or note matched.
import difflib, html, json, os, re, sys, unicodedata
from collections import defaultdict, Counter
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'mackintosh')
KEY = sys.argv[1]
DATA = sys.argv[2] if len(sys.argv) > 2 else os.path.join(W, KEY, 'data.json')
data = json.load(open(DATA, encoding='utf-8'))
WIT = {'vg': {'VG91': ['bim_eighteenth-century_vindici-gallic-defenc_mackintosh-james-sir_1791_0', 'dli81047']},
       'lp': {'LP92': ['bim_eighteenth-century_a-letter-to-the-right-ho_mackintosh-james-sir_1792']},
       'ds': {'DS99': ['cihm_46536', 'adiscourseonstu01mackgoog', 'winch_D.txt'],
              'MEM36': ['memoirsoflifeofr01mackuoft', 'memoirslifesirj02mackgoog']},
       'sf': {'ER15': ['edinburghreviewo24londuoft', 'sim_edinburgh-review-critical-journal_1815-02_24_48']}}[KEY]
CROP = {'cihm_46536'}


def words(t):
    t = ''.join(c for c in unicodedata.normalize('NFKD', html.unescape(t)) if not unicodedata.combining(c))
    t = t.lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)[-¬]\s+(\w)', r'\1\2', t).replace('-', '')
    return re.findall(r"[a-z0-9]+", t)


STREAM = {}
for v, fs in WIT.items():
    for f in fs:
        ws, pos = [], []   # the words and, for each, (leaf, left, top, right, bottom) of the OCR word it comes from
        if f == 'winch_D.txt':   # Winch's Discourse (the text of 1846), written by mvg_data.py
            t = open(os.path.join(W, 'ds', f), encoding='utf-8').read()
            for w in words(t): ws.append(w); pos.append(None)
        elif f.endswith('.txt'):
            t = open(os.path.join(W, 'ia', f), encoding='latin-1').read()
            t = t[t.find('Before I begin'):]
            for w in words(t): ws.append(w); pos.append(None)
        else:
            x = open(os.path.join(W, 'ia', f + '_djvu.xml'), encoding='utf-8', errors='replace').read()
            for leaf, o in enumerate(re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)):
                wd = int(re.search(r'width="(\d+)"', o).group(1))
                el = re.findall(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)[^"]*"[^>]*>([^<]*)</WORD>', o); i = 0
                while i < len(el):
                    t = html.unescape(el[i][4]); c = tuple(int(q) for q in el[i][:4])
                    if f in CROP and (c[0] < 0.12 * wd or c[2] > 0.93 * wd): i += 1; continue
                    while t.endswith('-') and i + 1 < len(el): i += 1; t = t[:-1] + html.unescape(el[i][4])
                    for w in words(t): ws.append(w); pos.append((leaf, c[0], c[3], c[2], c[1]))
                    i += 1
        idx = defaultdict(list)
        for i in range(len(ws) - 3): idx[tuple(ws[i:i + 4])].append(i)
        STREAM[f] = (ws, idx, pos, [False] * len(ws))


def strip(h): return re.sub(r'<[^>]+>', ' ', re.sub(r'<span class="pb"[^>]*>[^<]*</span>', ' ', h))


def diffs(A, f):
    ws, idx, pos, used = STREAM[f]
    hits = sorted((idx[tuple(A[i:i + 4])][0], i) for i in range(0, len(A) - 3) if len(idx.get(tuple(A[i:i + 4]), ())) == 1)
    if len(hits) < 2 and not (len(A) < 30 and hits): return None
    # the window: from the first to the last anchor near the median (the notes at the foot of each page stand between)
    c = sorted(p - i for p, i in hits)[len(hits) // 2]
    near = [(p, i) for p, i in hits if abs((p - i) - c) < 3 * len(A) + 400]
    a = max(0, min(p - i for p, i in near) - 60); b = min(len(ws), max(p + len(A) - i for p, i in near) + 60)
    O = ws[a:b]; sm = difflib.SequenceMatcher(None, A, O, autojunk=False); out = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for j in range(j1, j2): used[a + j] = True
            continue
        box = [p for p in pos[max(a + j1 - 2, 0):a + j2 + 2] if p]; box = [p for p in box if p[0] == box[len(box) // 2][0]] if box else []
        where = [box[0][0], min(p[1] for p in box), min(p[2] for p in box), max(p[3] for p in box), max(p[4] for p in box)] if box else None
        if tag == 'insert': out[(i1, i1)] = (' '.join(O[j1:j2]), where); continue
        out[(i1, i2)] = (' '.join(O[j1:j2]), where)
    return out


def subseq(a, b):
    it = iter(b); return all(c in it for c in a)


CONF = [('f', 'l'), ('f', 'j'), ('n', 'u'), ('a', 'o'), ('e', 'c'), ('t', 'l'), ('h', 'b'), ('m', 'rn'), ('fi', 'h'), ('ft', 'll'), ('ft', 'fl'),
        ('f', 't'), ('i', 'l'), ('e', 'o'), ('r', 'i'), ('c', 'e'), ('1', 'l'), ('1', 'i'), ('0', 'o'), ('5', 's'), ('5', 'f')]


def ocr_confusion(t, o):
    if abs(len(t) - len(o)) > 1: return False
    for x, y in CONF:
        for i in range(len(t)):
            if t[i:i + len(x)] == x and t[:i] + y + t[i + len(x):] == o: return True
            if o[i:i + len(x)] == x and o[:i] + y + o[i + len(x):] == t: return True
    return False


# the words of the English texts of the collection and of this XML: an OCR reading made of them may be the print's
VOCAB = set()
for ed in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
    try: E = json.load(open(os.path.join(ROOT, 'editions', ed, 'edition.json'), encoding='utf-8'))
    except (FileNotFoundError, NotADirectoryError): continue
    if E.get('lang') != 'en' or ed.startswith('mackintosh-'): continue
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']:
        VOCAB.update(words(u.get('text', '') + ' ' + ' '.join(n.get('text', '') for n in u.get('notes', []))))
VOCAB.update(words(re.sub(r'<[^>]+>', ' ', open(os.path.join(W, 'oll', 'Mackintosh_1301.xml'), encoding='utf-8').read())))
VOCAB.update(str(n) for n in range(1000))


def keep(t, o, two):
    if o.replace(' ', '') == t.replace(' ', ''): return False                       # spacing
    if len(o.split()) > len(t.split()) and subseq(t.replace(' ', ''), o.replace(' ', '')): return False   # words read into the line
    if len(t.split()) == 1 and len(o.split()) == 1 and ocr_confusion(t, o): return False
    if not o and len(t.split()) == 1 and len(t) < 4 and not t.isdigit(): return False   # a short word the OCR lost
    if o and not all(w in VOCAB for w in o.split()): return False                     # the reading is no word
    if not two and not o and len(t.split()) <= 2: return False                        # one copy: a lost word or two
    return True


votes, single, numbers, spelling = [], [], [], []; nonaligned = []
for s in data['sections']:
    if not s['pages']: continue
    v = s['pages'][0]['vol']; fs = WIT[v]
    parts = [('t', s['html'])] + [('n%d' % i, n['html']) for i, n in enumerate(s['notes'])]
    for part, h in parts:
        A = words(strip(h))
        if len(A) < 6: continue
        d = {f: diffs(A, f) for f in fs}
        ok = [f for f in fs if d[f] is not None]
        if not ok: nonaligned.append((s['id'], part)); continue
        # numbers: what each copy reads where the text has a number (Winch gives the Burke references by the pages of his edition)
        for i, w in enumerate(A):
            if not w.isdigit(): continue
            rd = {}
            for f in ok:
                r = next((d[f][k] for k in d[f] if k[0] <= i < k[1]), None)
                rd[f] = r[0] if r else w
            if any(v != w for v in rd.values()):
                numbers.append({'unit': s['id'], 'part': part, 'text': w, 'copies': rd,
                                'where': {f: next((d[f][k][1] for k in d[f] if k[0] <= i < k[1]), None) for f in ok},
                                'context': ' '.join(A[max(0, i - 8):i]) + ' [' + w + '] ' + ' '.join(A[i + 1:i + 4])})
        allk = sorted(set(k for f in ok for k in d[f]))
        for k in allk:
            t = ' '.join(A[k[0]:k[1]])
            if (k[1] - k[0]) > 6: continue
            reads = {f: d[f][k][0] for f in ok if k in d[f]}
            cnt = Counter(reads.values())
            ctx = ' '.join(A[max(0, k[0] - 6):k[0]]) + ' [' + t + '] ' + ' '.join(A[k[1]:k[1] + 6])
            where = {f: d[f][k][1] for f in reads}
            if len(ok) >= 2:
                o, n = cnt.most_common(1)[0]
                if n >= 2 and len(t.split()) == 1 and len(o.split()) == 1 and o not in VOCAB and difflib.SequenceMatcher(None, t, o).ratio() >= 0.6:
                    spelling.append({'unit': s['id'], 'part': part, 'text': t, 'ocr': o, 'copies': sorted(f for f in reads if reads[f] == o),
                                     'where': where, 'context': ctx})
                if n >= 2 and len(o.split()) <= 6 and keep(t, o, True):
                    votes.append({'unit': s['id'], 'part': part, 'text': t, 'ocr': o, 'copies': sorted(f for f in reads if reads[f] == o),
                                  'where': where, 'context': ctx})
            else:
                f = ok[0]; o = reads.get(f)
                if o is not None and len(o.split()) <= 6 and keep(t, o, False):
                    single.append({'unit': s['id'], 'part': part, 'text': t, 'ocr': o, 'where': where, 'context': ctx})
# stretches of the copies that the text does not account for
unmatched = []
for v, fs in WIT.items():
    lo_hi = [p['leaf'] for s in data['sections'] for p in s['pages'] if p['vol'] == v]
    for f in fs:
        ws, idx, pos, used = STREAM[f]
        if not any(used): continue
        first = used.index(True); last = len(used) - 1 - used[::-1].index(True)
        i = first
        while i <= last:
            if used[i]: i += 1; continue
            j = i
            while j <= last and not used[j]: j += 1
            run = ws[i:j]
            good = [w for w in run if w in VOCAB and len(w) > 1]
            if len(run) >= 8 and len(good) >= 0.7 * len(run):
                unmatched.append({'copy': f, 'leaf': pos[i][0] if pos[i] else None, 'n': len(run), 'words': ' '.join(run)[:600],
                                  'before': ' '.join(ws[max(0, i - 8):i])})
            i = j
counts = {'votes': len(votes), 'single': len(single), 'unmatched': len(unmatched), 'parts not aligned': len(nonaligned), 'numbers': len(numbers), 'spelling': len(spelling)}
json.dump({'counts': counts, 'votes': votes, 'single': single, 'numbers': numbers, 'spelling': spelling, 'unmatched': unmatched, 'nonaligned': nonaligned},
          open(os.path.join(W, KEY, 'qc.json'), 'w'), ensure_ascii=False, indent=1)
print(KEY, counts)
