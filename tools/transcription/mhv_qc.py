# QC of the Millar text (work/millar_view/data.json, from the Liberty Fund XML) against the OCR of two copies of each volume of
# London 1803, and of Books I and II against the first edition (London 1787, ECCO film) and the second (London 1790, Toronto copy).
# Usage: python3 -I tools/transcription/mhv_qc.py work/millar_view
# Each part of a unit (the text, each note) is aligned word by word with the OCR of its leaves in the BSB copy (the base copy of
# the page links) and with the OCR of a second copy (located by shared 5-grams). Long s is read as f by the OCR: s and f are made
# one letter. Writes work/millar_view/qc.json: per unit the share of its words matched in each witness; "agree": the places where
# the two copies of 1803 agree against the text (a replaced, missing or added word or two), with the readings of 1787 and 1790
# where the unit stands there; "odd": the agreements whose text word stands in none of the OCRs.
import collections, difflib, html, json, os, re, sys

D = sys.argv[1]
DATA = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
BSB = {'I': '10280980bsb', 'II': '10280981bsb', 'III': '10280982bsb', 'IV': '10280983bsb'}
SECOND = {'I': 'dli41277', 'II': 'historicalviewof02milluoft', 'III': 'dli41275', 'IV': 'anhistoricalvie03millgoog'}
EARLY = {'E87': 'bim_eighteenth-century_an-historical-view-of-th_millar-john_1787', 'E90': 'historicalviewof00milluoft'}


def words(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'").replace('s', 'f')
    t = re.sub(r'(\w)[-¬]\s+(\w)', r'\1\2', t)
    return re.findall(r'[a-z]+', t)


def leaves(fn):
    x = open(os.path.join(D, 'ia', fn + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    return [words(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p))) for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)]


def flat(L):
    W = []; leaf = []
    for i, ws in enumerate(L): W += ws; leaf += [i] * len(ws)
    return W, leaf


def index(W):
    ix = collections.defaultdict(list)
    for i in range(len(W) - 4): ix[tuple(W[i:i + 5])].append(i)
    return ix


def locate(uw, W, ix, pos):
    """The window of W that best matches the words uw: near pos, or where most of their 5-grams fall."""
    hits = collections.Counter()
    for i in range(0, max(1, len(uw) - 4)):
        for j in ix.get(tuple(uw[i:i + 5]), [])[:3]: hits[(j - i) // 400] += 1
    starts = [max(0, pos - 200)] + [max(0, k * 400 - 300) for k, _ in hits.most_common(2)]
    best = None
    for st in starts:
        win = W[st:st + len(uw) + 900]
        sm = difflib.SequenceMatcher(None, uw, win, autojunk=False)
        got = sum(b.size for b in sm.get_matching_blocks() if b.size >= 3)
        if best is None or got > best[0]: best = (got, st, win)
        if got / max(1, len(uw)) > 0.7: break
    return best


def strip(h): return re.sub(r'<[^>]+>', ' ', re.sub(r'<span class="pb"[^>]*>[^<]*</span>', ' \x01 ', h))


def diffs(uw, win):
    """Small differences: {(kind, i1, i2): witness words}."""
    out = {}
    sm = difflib.SequenceMatcher(None, uw, win, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal': continue
        if tag == 'replace' and i2 - i1 <= 2 and j2 - j1 <= 2: out[('replace', i1, i2)] = tuple(win[j1:j2])
        elif tag == 'delete' and i2 - i1 <= 2: out[('delete', i1, i2)] = ()
        elif tag == 'insert' and j2 - j1 <= 2: out[('insert', i1, i1)] = tuple(win[j1:j2])
    m = sum(b.size for b in sm.get_matching_blocks())
    return out, m


VOC = collections.Counter()
WIT = {}
for v in BSB:
    LA = leaves(BSB[v]); A, Aleaf = flat(LA); B, _ = flat(leaves(SECOND[v]))
    WIT[v] = (LA, A, Aleaf, index(A), B, index(B)); VOC.update(A); VOC.update(B)
for k, fn in EARLY.items():
    E, _ = flat(leaves(fn)); WIT[k] = (E, index(E)); VOC.update(E)

out = {'units': {}, 'agree': [], 'odd': []}
pos = collections.defaultdict(int)
for s in DATA['sections']:
    if s['kind'] in ('title', 'contents') or not s['pages']: continue
    v = s['pages'][0]['vol']; LA, A, Aleaf, IA, B, IB = WIT[v]
    lv = [p['leaf'] for p in s['pages'] if 'item' not in p]
    lo, hi = (min(lv), max(lv) + 2) if lv else (0, 0)
    winA_full = [w for l in range(max(0, lo - 1), min(hi + 1, len(LA))) for w in LA[l]]
    parts = [('t', s['html'])] + [('n%d' % i, n['html']) for i, n in enumerate(s['notes'])]
    rec = {}
    tot = collections.Counter()
    for part, h in parts:
        raw = strip(h)
        uw = words(raw)
        # word positions next to a page break: running heads, page numbers and catchwords stand there in the OCR
        near_pb = set(); k = 0
        for tok in re.findall(r'\x01|[^\x01]+', raw):
            if tok == '\x01': near_pb |= {k - 1, k, k + 1}
            else: k += len(words(tok))
        if len(uw) < 3: continue
        dA, mA = diffs(uw, winA_full)
        gotB = locate(uw, B, IB, pos[v + 'B'])
        if gotB[0] / len(uw) > 0.6 and part == 't': pos[v + 'B'] = gotB[1]
        dB, mB = diffs(uw, gotB[2])
        tot['n'] += len(uw); tot['A'] += mA; tot['B'] += mB
        early = {}
        if v in ('I', 'II'):
            for k_ in EARLY:
                E, IE = WIT[k_]
                gotE = locate(uw, E, IE, pos[k_])
                if gotE[0] / len(uw) > 0.6 and part == 't': pos[k_] = gotE[1]
                dE, mE = diffs(uw, gotE[2]); early[k_] = dE; tot[k_] += mE
        for key, ra in dA.items():
            if key not in dB or dB[key] != ra: continue
            kind, i1, i2 = key
            if kind == 'insert' and (i1 in near_pb or i1 - 1 in near_pb): continue
            if kind != 'insert' and any(i in near_pb for i in range(i1, i2)) and kind == 'delete': continue
            item = {'unit': s['id'], 'part': part, 'kind': kind, 'text': ' '.join(uw[i1:i2]), 'ocr': ' '.join(ra),
                    'ctx': ' '.join(uw[max(0, i1 - 6):i1]) + ' [' + ' '.join(uw[i1:i2]) + '] ' + ' '.join(uw[i2:i2 + 6])}
            for k_, dE in early.items():
                item[k_] = ' '.join(dE[key]) if key in dE else ('=' if not any(kk[1] <= i1 < kk[2] or kk[1] == i1 for kk in dE) else '?')
            out['agree'].append(item)
            if any(VOC[w] == 0 for w in uw[i1:i2]): out['odd'].append(item)
    if tot['n']:
        rec = {k: round(tot[k] / tot['n'], 3) for k in ('A', 'B', 'E87', 'E90') if k in tot}
        out['units'][s['id']] = rec
json.dump(out, open(os.path.join(D, 'qc.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
U = out['units']
for k in ('A', 'B', 'E87', 'E90'):
    xs = [r[k] for r in U.values() if k in r]
    print(k, 'units', len(xs), 'mean', round(sum(xs) / len(xs), 3), 'under 0.8:', sum(1 for x in xs if x < 0.8))
print('the two copies of 1803 agree against the text:', len(out['agree']), collections.Counter(a['kind'] for a in out['agree']), 'odd:', len(out['odd']))
