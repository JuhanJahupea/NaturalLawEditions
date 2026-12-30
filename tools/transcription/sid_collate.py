# sid_collate.py: Sidney's Discourses, the first edition (London 1698, editions/sidney-discourses-1698/text.json) against the second
# (London 1704, the ECCO-TCP keyed text K090734.000, CC0, work/sidney/tcp1704/) and the Hollis edition (London 1763, the OCR of the ECCO
# film bim_eighteenth-century_discourses-concerning-go_sidney-algernon_1763, work/sidney/ia1763/djvu.txt). For decision 7 (a changes
# layer): what the later editions change, and whether 1763 follows 1704.
# Usage: python3 -I tools/transcription/sid_collate.py   -> work/sidney/collate/changes.json and counts on stdout.
# Method: the words of each section of 1698 (text and notes, Toland's preface) aligned with the words of the same section of 1704
# (difflib on words folded: lower case, long s, u/v, i/j, apostrophes out). A difference is spelling where the two words fold to
# the same letters with the elisions undone ('d, -ys/-ies, doubled letters, final e, ck/k) or are near (difflib ratio 0.8 or more with
# the same first letter); a word of the TCP with an illegible letter does not count; everything else is a change. Each change of 1704
# is looked up in the 1763 OCR: the 1698 words with ten words of context on each side, the 1704 words likewise, the better match
# (ratio 0.85 or more) decides; else "not read".
import collections, difflib, html, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
W = os.path.join(WORK, 'sidney'); OUT = os.path.join(W, 'collate'); os.makedirs(OUT, exist_ok=True)
T = json.load(open(os.path.join(ROOT, 'editions', 'sidney-discourses-1698', 'text.json')))['units']


def fold(w):
    w = unicodedata.normalize('NFKD', w.replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe'))
    w = ''.join(c for c in w if not unicodedata.combining(c)).lower().replace('’', "'")
    return w.replace('j', 'i').replace('v', 'u')


def toks(t): return [fold(m.group()) for m in re.finditer(r"[^\W_]+(?:'[^\W_]+)*|◊|•", t)]


FORMS = {'em': 'them', 'thro': 'through', 'has': 'hath', 'dos': 'doth', 'bin': 'been', 'yoak': 'yoke', 'leud': 'lewd', 'haue': 'hath',
         'embassador': 'ambassador', 'embassadors': 'ambassadors', 'inquire': 'enquire', 'intire': 'entire', 'intrusted': 'entrusted',
         'intrust': 'entrust', 'past': 'passed', 'dy': 'die', 'dyd': 'died', 'learnd': 'learnt'}


def spell(w):
    w = w.replace("'", '').replace('ʋ', 'u').replace('uu', 'w')
    w = FORMS.get(w, w)
    w = w.replace('f', 's')   # long s keyed as f, or f as s, in either TCP text
    w = re.sub(r'yd$', 'ied', w); w = re.sub(r'([^aeiou])st$', r'\1ssed', w) if len(w) > 5 else w
    w = re.sub(r'ies$', 'ys', w); w = re.sub(r'ck', 'k', w); w = re.sub(r'(.)\1', r'\1', w); w = re.sub(r'e$', '', w)
    w = re.sub(r'ed$', 'd', w)
    return w


def same_spelling(a, b):
    if spell(a) == spell(b): return True
    if '◊' in a or '•' in b: return True
    return a[:1] == b[:1] and difflib.SequenceMatcher(None, a, b).ratio() >= 0.8


# 1698: by section
S98 = collections.OrderedDict()
for u in T:
    if u['div'] == 'Tit': continue
    k = 'Pref' if u['div'] == 'Pref' else '%s.%s' % (u['div'], u['chap'])
    if k == 'I.15': k = 'I.14'   # 1704 has no heading for I.15 either
    t = u['text']; br = sorted(u.get('para', [])); cuts = [0] + br + [len(t)]
    t = ' '.join(t[a:b] for a, b in zip(cuts, cuts[1:]))
    S98.setdefault(k, []).append((u['id'], t + ' ' + ' '.join(n['text'] for n in u.get('notes', []))))

# 1704: the TCP text by section
X = open(os.path.join(W, 'tcp1704', 'K090734.000.xml'), encoding='utf-8').read()
X = X[X.find('<text'):]
X = re.sub(r'<g ref="char:EOLhyphen"/>\s*', '', X)
X = re.sub(r'<gap[^>]*/>|<gap[^>]*>.*?</gap>', '•', X, flags=re.S)
ROM = {'I': 1, 'II': 2, 'III': 3}
S04 = {}; chap = 0; cur = None; ndisc = 0
for p in re.split(r'(<div [^>]*>)', X):
    m = re.match(r'<div ([^>]*)>', p)
    if m:
        typ = re.search(r'type="([a-z_]+)"', m.group(1)).group(1); n = re.search(r'n="(\d+)"', m.group(1)); n = int(n.group(1)) if n else None
        if typ == 'discourse': ndisc += 1; cur = None
        elif typ == 'preface': cur = 'Pref'
        elif ndisc < 2: cur = None
        elif typ == 'chapter' and n == chap + 1 and n <= 3: chap = n; cur = None
        elif typ in ('section', 'chapter') and chap: cur = '%s.%d' % (['', 'I', 'II', 'III'][chap], n)   # 1704 types III.44-45 as chapters
        else: cur = None
        continue
    if cur: S04[cur] = S04.get(cur, '') + ' ' + html.unescape(re.sub(r'<[^>]+>', ' ', p))

# 1763: the OCR, one stream
O63 = open(os.path.join(W, 'ia1763', 'djvu.txt'), encoding='utf-8', errors='replace').read()
O63 = re.sub(r'-\s*\n\s*', '', O63)
W63 = toks(O63)
IDX63 = collections.defaultdict(list)
for i in range(len(W63) - 2): IDX63[tuple(W63[i:i + 3])].append(i)


def in63(ctx_a, mid, ctx_b):
    """The best ratio of ctx_a + mid + ctx_b against the 1763 OCR near the place the contexts anchor."""
    best = 0; seq = ctx_a + mid + ctx_b
    cands = set()
    for k in range(0, max(1, len(ctx_a) - 2)):
        for i in IDX63.get(tuple(ctx_a[k:k + 3]), [])[:20]: cands.add(i - k)
    for k in range(0, max(1, len(ctx_b) - 2)):
        for i in IDX63.get(tuple(ctx_b[k:k + 3]), [])[:20]: cands.add(i - len(ctx_a) - len(mid) - k)
    for i in cands:
        if i < 0: continue
        r = difflib.SequenceMatcher(None, seq, W63[i:i + len(seq) + 3], autojunk=False).ratio()
        best = max(best, r)
    return best


changes = []; st = collections.Counter()
for k, us in S98.items():
    a_t = ' '.join(t for _, t in us); A = toks(a_t); B = toks(S04.get(k, ''))
    if not B: st['section not found in 1704'] += 1; print('no 1704 section', k); continue
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if op == 'equal': continue
        x, y = A[i1:i2], B[j1:j2]
        if len(x) == len(y) and all(same_spelling(p, q) for p, q in zip(x, y)): st['spelling'] += 1; continue
        if ''.join(x) == ''.join(y) or spell(''.join(x)) == spell(''.join(y)): st['word division'] += 1; continue
        if max(len(x), len(y)) > 40: st['long stretch (section out of step)'] += 1; continue
        ca, cb = A[max(0, i1 - 10):i1], A[i2:i2 + 10]
        r98 = in63(ca, x, cb); r04 = in63(ca, y, cb)
        f63 = '1698' if r98 >= 0.85 and r98 > r04 else '1704' if r04 >= 0.85 and r04 > r98 else 'not read'
        st['change'] += 1; st['1763 reads with ' + f63] += 1
        changes.append({'section': k, 'op': op, '1698': ' '.join(x), '1704': ' '.join(y), '1763': f63, 'ctx': ' '.join(ca) + ' ⟦' + ' '.join(x) + '⟧ ' + ' '.join(cb)})
json.dump(changes, open(os.path.join(OUT, 'changes.json'), 'w'), ensure_ascii=False, indent=1)
print(dict(st))
print(collections.Counter(c['op'] for c in changes))
