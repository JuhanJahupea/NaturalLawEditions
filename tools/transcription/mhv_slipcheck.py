# mhv_slipcheck.py: check the slips proposed by the two readings of Millar's Historical View (work/millar_view/slips/out_NN.json,
# Claude Sonnet; out2_NN.json, Claude Opus) against the OCR of the two copies of 1803 (the BSB copy of the page links and a second
# copy), and of 1787 and 1790 for Books I and II. Usage: python3 -I tools/transcription/mhv_slipcheck.py work/millar_view
# For each proposal: "old" must occur once in its unit (text or note) of editions/millar-historical-view-1803/text.json; a
# "joined" proposal must not fall at a paragraph offset (the batch text joins paragraphs with no separator). The words of the
# unit are aligned with each witness; the witness words that stand where "old" stands are given raw (line ends marked "|"), with
# the verdict of the comparison: "new" (the witness reads the proposal), "old" (it reads the text), "?" (neither).
# Writes work/millar_view/slips/check.json. The proposals accepted after reading go to FIX in mhv_data.py. Run it on the text
# before those corrections: after them, the "old" of an accepted proposal no longer occurs.
# Verdicts (2026-12-22; provenance/PLAN.md, step 5): of 104 proposals, 17 "=" signs (dropped with the other 7 in mhv_data.py),
# 12 slips and "profiteantur" (from the gloss reading) accepted; the rest rejected, the 1803 print reading the text.
# 2026-12-24: the lines the OCR marks <LINE x-struct="caption"> (most notes of 1787) are now read too; the verdicts above were read
# on the page images and stand.
import collections, difflib, glob, html, json, os, re, sys

D = sys.argv[1]
ED = 'millar-historical-view-1803'
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}
BSB = {'I': '10280980bsb', 'II': '10280981bsb', 'III': '10280982bsb', 'IV': '10280983bsb'}
SECOND = {'I': 'dli41277', 'II': 'historicalviewof02milluoft', 'III': 'dli41275', 'IV': 'anhistoricalvie03millgoog'}
EARLY = {'E87': 'bim_eighteenth-century_an-historical-view-of-th_millar-john_1787', 'E90': 'historicalviewof00milluoft'}


def fold(t):
    """Lower case, long s and s as f; the length is kept, so that offsets hold."""
    t = html.unescape(t).lower()
    return ''.join({'ſ': 'f', 's': 'f', 'æ': 'a', 'œ': 'o', '’': "'"}.get(c, c) for c in t)


def toks(t):
    return [(m.group(), m.start(), m.end()) for m in re.finditer(r'[a-z0-9]+', fold(t))]


def leaves(fn):
    """Per leaf: its raw text (words joined by spaces, lines by ' | ') and its tokens."""
    x = open(os.path.join(D, 'ia', fn + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = []
    for obj in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
        lines = [' '.join(html.unescape(w) for w in re.findall(r'<WORD[^>]*>([^<]*)</WORD>', ln)) for ln in re.findall(r'<LINE[^>]*>.*?</LINE>', obj, re.S)]
        s = ' | '.join(lines)
        out.append((s, toks(s)))
    return out


def flat(L, lo=0, hi=None):
    """Tokens of leaves lo..hi with (leaf, start, end) for each."""
    W, at = [], []
    for i in range(lo, len(L) if hi is None else min(hi, len(L))):
        for w, a, b in L[i][1]: W.append(w); at.append((i, a, b))
    return W, at


def index(W):
    ix = collections.defaultdict(list)
    for i in range(len(W) - 4): ix[tuple(W[i:i + 5])].append(i)
    return ix


def locate(uw, W, ix):
    hits = collections.Counter()
    for i in range(0, max(1, len(uw) - 4)):
        for j in ix.get(tuple(uw[i:i + 5]), [])[:3]: hits[j - i] += 1
    if not hits: return None
    st = max(0, hits.most_common(1)[0][0] - 50)
    return st, st + len(uw) + 100


def mapping(uw, win):
    sm = difflib.SequenceMatcher(None, uw, win, autojunk=False)
    m = [None] * (len(uw) + 1)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        for i in range(i1, i2): m[i] = j1 + (i - i1) if tag == 'equal' else j1
        if tag == 'equal' or i2 > i1: m[i2] = j2
    m[len(uw)] = m[len(uw)] if m[len(uw)] is not None else len(win)
    ratio = sum(b.size for b in sm.get_matching_blocks()) / max(1, len(uw))
    return m, ratio


def reading(L, W, at, lo_j, hi_j):
    if lo_j >= hi_j: return ''
    lf, a, _ = at[lo_j]; lf2, _, b = at[hi_j - 1]
    if lf == lf2: return L[lf][0][a:b]
    return L[lf][0][a:] + ' || ' + L[lf2][0][:b]


WIT = {}
for v in BSB:
    LA = leaves(BSB[v]); LB = leaves(SECOND[v]); B, Bat = flat(LB)
    WIT[v] = (LA, LB, B, Bat, index(B))
for k, fn in EARLY.items():
    L = leaves(fn); E, Eat = flat(L); WIT[k] = (L, E, Eat, index(E))

props = []
for pat, who in (('out_', 'Sonnet'), ('out2_', 'Opus')):
    for f in sorted(glob.glob(os.path.join(D, 'slips', pat + '[0-9][0-9].json'))):
        for r in json.load(open(f, encoding='utf-8')):
            r['reader'] = who; r['batch'] = f[-7:-5]; props.append(r)

res = []
for r in props:
    u = T.get(r['unit']); rec = dict(r)
    if u is None: rec['problem'] = 'no such unit'; res.append(rec); continue
    part = u['text'] if r['where'] == 't' else u['notes'][int(r['where'][1:])]['text']
    n = part.count(r['old'])
    if n != 1: rec['problem'] = 'old occurs %d times' % n; res.append(rec); continue
    p = part.find(r['old'])
    if r['kind'] == 'joined' and r['where'] == 't':
        # the offset where the proposal puts a space or a hyphen: the first place where old and new differ
        k = next((i for i, (a, b) in enumerate(zip(r['old'], r['new'])) if a != b), len(r['old']))
        if p + k in u.get('para', []): rec['problem'] = 'joined at a paragraph offset'
    ut = toks(part); uw = [w for w, _, _ in ut]
    i1 = sum(1 for _, a, b in ut if b <= p); i2 = sum(1 for _, a, b in ut if a < p + len(r['old']))
    rec['oldw'] = [w for w, _, _ in toks(r['old'])]; rec['neww'] = [w for w, _, _ in toks(r['new'])]
    pg = [q for q in u['pages'] if 'item' not in q]
    v = u['pages'][0]['vol']
    LA, LB, B, Bat, IB = WIT[v]
    wit = {}
    if pg:
        lo, hi = min(q['leaf'] for q in pg) - 1, max(q['leaf'] for q in pg) + 3
        A, Aat = flat(LA, max(0, lo), hi)
        wit['A'] = (LA, A, Aat, 0, len(A))
    got = locate(uw, B, IB)
    if got: wit['B'] = (LB, B, Bat) + got
    if v in ('I', 'II'):
        for k in EARLY:
            L, E, Eat, IE = WIT[k]; got = locate(uw, E, IE)
            if got: wit[k] = (L, E, Eat) + got
    for k, (L, W, at, s0, s1) in wit.items():
        win = W[s0:s1]; m, ratio = mapping(uw, win)
        a, b = m[i1], m[i2]
        if a is None or b is None: rec[k] = ('', '?', round(ratio, 2)); continue
        span = win[a:b]
        ctx = reading(L, W, at, s0 + max(0, m[max(0, i1 - 3)] or 0), s0 + min(len(win), (m[min(len(uw), i2 + 3)] or b)))
        verdict = 'new' if span == rec['neww'] else 'old' if span == rec['oldw'] else '?'
        if rec['neww'] == rec['oldw']: verdict = 'same words'
        rec[k] = (ctx, verdict, round(ratio, 2))
    res.append(rec)

json.dump(res, open(os.path.join(D, 'slips', 'check.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for r in res:
    print('%s %s %s %s %s sure=%s  %r -> %r' % (r['reader'], r['batch'], r['unit'], r['where'], r['kind'], r.get('sure'), r['old'], r['new']))
    if 'problem' in r: print('    PROBLEM', r['problem'])
    for k in ('A', 'B', 'E87', 'E90'):
        if k in r: print('    %-3s %-10s %.2f  %s' % (k, r[k][1], r[k][2], r[k][0][:160]))
print(len(res), 'proposals', collections.Counter((r['reader'], r.get('A', ('', '-'))[1], r.get('B', ('', '-'))[1]) for r in res))
