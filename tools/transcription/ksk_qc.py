# Where Harris's text differs from 1788: the words where the OCR of both copies of 1788 agree with each other against the text.
# Usage: python3 tools/transcription/ksk_qc.py work/kames_sketches  ->  work/kames_sketches/vote.json
# Copies of each volume: the John Carter Brown Library copy (sketchesofhistor0Nkame) and the ECCO film
# (bim_eighteenth-century_sketches-of-the-history-_kames-henry-home-lord_1788_N). Long s is read as f in all (s and f made one
# letter). Each place also gets the reading of the keyed Dublin reprint of 1774-75 (ECCO-TCP K059867.001-.004) where the unit is
# found there: the first edition, before Kames's revisions. Text and notes are checked; units and notes under 8 words are not.
# Prints the share of each unit's words found in the same order in each copy, and the places.
import collections, difflib, html, json, os, re, sys
from collections import defaultdict
D = sys.argv[1]
data = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
WIT = {'V%d' % k: ['sketchesofhistor0%dkame' % k, 'bim_eighteenth-century_sketches-of-the-history-_kames-henry-home-lord_1788_%d' % k] for k in range(1, 5)}


def words(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)[-¬]\s+(\w)', r'\1\2', t).replace('-', '')
    return re.findall(r"[a-z]+", t)


def stream_ia(f):
    x = open(os.path.join(D, 'ia', f + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    ws, pos = [], []
    for leaf, o in enumerate(re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)):
        el = re.findall(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)[^"]*"[^>]*>([^<]*)</WORD>', o); i = 0
        while i < len(el):
            t = html.unescape(el[i][4])
            while t.endswith(('-', '¬')) and i + 1 < len(el): i += 1; t = t[:-1] + html.unescape(el[i][4])
            for w in words(t): ws.append(w); pos.append(leaf)
            i += 1
    return ws, pos


def index(ws):
    idx = defaultdict(list)
    for i in range(len(ws) - 3): idx[tuple(ws[i:i + 4])].append(i)
    return idx


STREAM = {}
for v, fs in WIT.items():
    for f in fs:
        ws, pos = stream_ia(f); STREAM[f] = (ws, index(ws), pos)
tx = ''
for k in range(1, 5):
    y = open(os.path.join(D, 'tcp', 'K059867.%03d.xml' % k), encoding='utf-8').read()
    y = re.sub(r'<g ref="char:EOLhyphen"/>\s*', '', y[y.find('<text'):]); y = re.sub(r'<note\b.*?</note>', lambda m: ' ' + m.group(0) + ' ', y, flags=re.S)
    tx += ' ' + html.unescape(re.sub(r'<[^>]+>', ' ', y))
TW = words(tx); STREAM['TCP'] = (TW, index(TW), [0] * len(TW))


def strip(h): return re.sub(r'<[^>]+>', ' ', re.sub(r'<span class="(?:pb|d58)"[^>]*>[^<]*</span>', ' ', h))


def diffs(A, f):
    ws, idx, pos = STREAM[f]
    hits = sorted(idx[tuple(A[i:i + 4])][0] - i for i in range(0, len(A) - 3) if len(idx.get(tuple(A[i:i + 4]), ())) == 1)
    if len(hits) < 2: return None, 0.0
    c = hits[len(hits) // 2]; a = max(0, c - 60); b = min(len(ws), c + len(A) + 60)
    O = ws[a:b]; sm = difflib.SequenceMatcher(None, A, O, autojunk=False); out = {}
    share = sum(bl.size for bl in sm.get_matching_blocks()) / len(A)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal': continue
        out[(i1, i1) if tag == 'insert' else (i1, i2)] = (' '.join(O[j1:j2]), pos[min(a + j1, len(pos) - 1)])
    return out, share


def subseq(a, b):
    it = iter(b); return all(c in it for c in a)


CONF = [('f', 'l'), ('f', 'j'), ('n', 'u'), ('a', 'o'), ('e', 'c'), ('t', 'l'), ('h', 'b'), ('m', 'rn'), ('fi', 'h'), ('ft', 'll'), ('ft', 'fl'),
        ('f', 't'), ('i', 'l'), ('e', 'o'), ('r', 'i'), ('c', 't'), ('ct', 'd'), ('u', 'a')]


def ocr_confusion(t, o):
    if abs(len(t) - len(o)) > 1: return False
    for x, y in CONF:
        for i in range(len(t)):
            if t[i:i + len(x)] == x and t[:i] + y + t[i + len(x):] == o: return True
            if o[i:i + len(x)] == x and o[:i] + y + o[i + len(x):] == t: return True
    return False


VOCAB = set()
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for ed in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
    try: E = json.load(open(os.path.join(ROOT, 'editions', ed, 'edition.json'), encoding='utf-8'))
    except (FileNotFoundError, json.JSONDecodeError): continue
    if E.get('lang') != 'en' or ed == 'kames-sketches-1788': continue
    try: T = json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))
    except (FileNotFoundError, json.JSONDecodeError): continue
    for u in T['units']: VOCAB.update(words(u.get('text', '') + ' ' + ' '.join(n.get('text', '') for n in u.get('notes', []))))
VOCAB.update(TW)
res = []; nonaligned = []; shares = defaultdict(list); tcp_share = []
for s in data['sections']:
    if not s['pages']: continue
    v = s['pages'][0]['vol']
    for part, h in [('t', s['html'])] + [('n%d' % k, n['html']) for k, n in enumerate(s['notes'])]:
        A = words(strip(h))
        if len(A) < 8: continue
        got = [diffs(A, f) for f in WIT[v]]
        for f, (d, sh) in zip(WIT[v], got): shares[f].append(sh)
        td, tsh = diffs(A, 'TCP'); tcp_share.append(tsh)
        if got[0][0] is None or got[1][0] is None: nonaligned.append((s['id'], part)); continue
        d0, d1 = got[0][0], got[1][0]
        for k, (o, leaf) in d0.items():
            t = ' '.join(A[k[0]:k[1]])
            if not t or not (k in d1 and d1[k][0] == o and (k[1] - k[0]) <= 4 and len(o.split()) <= 5): continue
            if o.replace(' ', '') == t.replace(' ', ''): continue                       # spacing: the OCR joins or splits words
            if len(o.split()) > len(t.split()) and subseq(t.replace(' ', ''), o.replace(' ', '')): continue
            if len(t.split()) == 1 and len(o.split()) == 1 and ocr_confusion(t, o): continue
            if not o and len(t.split()) == 1 and len(t) < 4: continue
            if o and not all(w in VOCAB for w in o.split()): continue               # the OCR reading is no word
            r1774 = None
            if td is not None:
                r1774 = td[k][0] if k in td else t
            res.append({'unit': s['id'], 'part': part, 'vol': v, 'text': t, 'ocr': o, 'leaf': [leaf, d1[k][1]], '1774': r1774,
                        'context': ' '.join(A[max(0, k[0] - 6):k[0]]) + ' [' + t + '] ' + ' '.join(A[k[1]:k[1] + 6])})
json.dump(res, open(os.path.join(D, 'vote.json'), 'w'), ensure_ascii=False, indent=1)
mean = lambda x: round(sum(x) / len(x), 3) if x else 0
print('parts checked', sum(len(x) for x in shares.values()) // 2, 'not aligned', len(nonaligned), nonaligned[:10])
for f, x in shares.items(): print('  mean share of words matched', f, mean(x), 'parts', len(x))
print('  mean share matched in TCP 1774', mean(tcp_share), 'parts with share >= 0.8', sum(1 for x in tcp_share if x >= 0.8), 'of', len(tcp_share))
print('readings of both copies against the text', len(res), 'with 1774 agreeing with the copies', sum(1 for r in res if r['1774'] == r['ocr']))
for r in res: print(' ', r['unit'], r['part'], '|', r['context'], '| 1788 OCR:', r['ocr'], '| 1774:', r['1774'])
