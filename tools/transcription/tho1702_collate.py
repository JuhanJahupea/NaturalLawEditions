# tho1702_collate.py: the Institutiones of 1688 set beside the OCR of the Halle printing of 1702 (archive.org 11224615bsb,
# Augsburg copy; work/tho1702/ocr/, the item's hOCR search text and page index), for the marks of doubt and the translation flags.
#  - Each unit of editions/thomasius-institutiones-1688/text.json is placed on the 1702 leaves by shared letter 8-grams (long s, f and s
#    folded together, u/v and i/j folded, accents dropped, letters only), then aligned with the OCR of its leaves (difflib).
#  - Each translation flag (layers/english.json) gets the 1702 OCR of the place of its Latin words ("fr") and the similarity of the two
#    (0-1). A low similarity means the 1702 text differs there, or the OCR fails there.
#  - Writes work/tho1702/collate.json: {units: {unit: [leaf, ...]}, flags: [{unit, i, fr, en, type, sev, leaf, page, ocr, sim}]}.
import sys, os, re, json, gzip, difflib, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'thomasius-institutiones-1688'
OCR = os.path.join(WORK, 'tho1702', 'ocr')
pi = json.load(gzip.open(os.path.join(OCR, '11224615bsb_hocr_pageindex.json.gz')))
st = gzip.open(os.path.join(OCR, '11224615bsb_hocr_searchtext.txt.gz')).read().decode('utf-8')
PN = {p['leafNum']: p['pageNumber'] for p in json.load(open(os.path.join(OCR, '11224615bsb_page_numbers.json')))['pages']}
LEAVES = [st[a:b] for a, b, *_ in pi]

def fold_map(s):
    """The folded letters of s and, for each, its offset in s."""
    out, pos = [], []
    for i, c in enumerate(s):
        d = unicodedata.normalize('NFD', c.lower())
        d = ''.join(x for x in d if not unicodedata.combining(x))
        d = d.replace('ſ', 's').replace('f', 's').replace('v', 'u').replace('j', 'i').replace('æ', 'ae').replace('œ', 'oe').replace('ß', 'ss')
        for x in d:
            if 'a' <= x <= 'z': out.append(x); pos.append(i)
    return ''.join(out), pos

FL = [fold_map(t) for t in LEAVES]
N = 8
idx = collections.defaultdict(set)
for li, (f, _) in enumerate(FL):
    for k in range(0, len(f) - N + 1): idx[f[k:k + N]].add(li)

T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']
E = json.load(open(os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')))['units']

TXT = {u['id']: u.get('text', '') for u in T}
ORDER = [u['id'] for u in T if u.get('text')]

def best_leaf(text):
    """The leaf that shares most rare 8-grams (found on at most three leaves) with the text, and their number."""
    f, _ = fold_map(text); c = collections.Counter()
    for k in range(0, len(f) - N + 1, 2):
        s = idx.get(f[k:k + N], ())
        if 0 < len(s) <= 3:
            for li in s: c[li] += 1
    return c.most_common(1)[0] if c else (None, 0)

# anchors: units with six rare 8-grams or more on one leaf. The heaviest chain of anchors whose leaves do not go back (a step forward of at
# most three leaves more than the units it passes) places the units in order; a unit between two anchors lies on the leaves between them.
anc = []
for i, uid in enumerate(ORDER):
    l, n = best_leaf(TXT[uid])
    if n >= 6: anc.append((i, uid, l, n))
dp = [a[3] for a in anc]; prv = [-1] * len(anc)
for i in range(len(anc)):
    for j in range(max(0, i - 300), i):
        if anc[j][2] <= anc[i][2] and anc[i][2] - anc[j][2] <= 3 + (anc[i][0] - anc[j][0]) and dp[j] + anc[i][3] > dp[i]:
            dp[i] = dp[j] + anc[i][3]; prv[i] = j
k = max(range(len(anc)), key=lambda x: dp[x]); chain = []
while k >= 0: chain.append(anc[k]); k = prv[k]
chain.reverse()
units = {}
for i, uid in enumerate(ORDER):
    before = [c for c in chain if c[0] <= i]; after = [c for c in chain if c[0] >= i]
    if before and before[-1][0] == i: units[uid] = [l for l in (before[-1][2] - 1, before[-1][2], before[-1][2] + 1) if 0 <= l < len(FL)]
    elif before and after: units[uid] = list(range(before[-1][2], min(after[0][2], before[-1][2] + 4) + 1))
    else: units[uid] = []

def place(uid, a, b):
    """The OCR of 1702 at the letters a:b of the unit's text: (leaf, OCR snippet, coverage of the flag's letters, coverage of the context).
    Coverage: the share of letters inside blocks of three letters or more that the 1688 text and the 1702 OCR share. The window of 1688
    (the flag's letters with 120 letters of context on either side) is first placed on the OCR of the unit's leaves by shared 6-grams."""
    text = TXT[uid]; ls = units.get(uid) or []
    if not ls: return None, '', None, None
    f0, p0 = fold_map(text)
    fa = next((k for k, p in enumerate(p0) if p >= a), len(p0)); fb = next((k for k, p in enumerate(p0) if p >= b), len(p0))
    wa, wb = max(0, fa - 120), min(len(f0), fb + 120); w = f0[wa:wb]
    ocr = ''.join(LEAVES[l] for l in ls); fo, po = fold_map(ocr)
    g6 = collections.defaultdict(list)
    for k in range(len(fo) - 5): g6[fo[k:k + 6]].append(k)
    votes = collections.Counter()
    for k in range(len(w) - 5):
        for q in g6.get(w[k:k + 6], ())[:5]: votes[(q - k) // 20] += 1
    if not votes or votes.most_common(1)[0][1] < 3: return ls[len(ls) // 2], '', None, None
    st0 = max(0, votes.most_common(1)[0][0] * 20 - 60); seg = fo[st0:st0 + len(w) + 160]
    blocks = [m for m in difflib.SequenceMatcher(None, w, seg, autojunk=False).get_matching_blocks() if m.size >= 3]
    inb = [False] * len(w)
    for m in blocks:
        for x in range(m.a, m.a + m.size): inb[x] = True
    ia, ib = fa - wa, fb - wa
    cov = sum(inb[ia:ib]) / max(1, ib - ia)
    ctx = (sum(inb[:ia]) + sum(inb[ib:])) / max(1, ia + len(w) - ib)
    # the OCR letters between the blocks next to the flag's ends
    left = [m for m in blocks if m.a <= ia]; right = [m for m in blocks if m.a + m.size >= ib]
    oa = st0 + (left[-1].b + min(ia - left[-1].a, left[-1].size) if left else 0)
    ob = st0 + (right[0].b + max(0, ib - right[0].a) if right else len(seg))
    oa, ob = min(oa, len(po) - 1), min(max(ob, oa + 1), len(po))
    ca, cb = po[oa], po[ob - 1] + 1
    off, leaf = 0, ls[0]
    for l in ls:
        if ca < off + len(LEAVES[l]): leaf = l; break
        off += len(LEAVES[l])
    return leaf, ocr[max(0, ca - 80):cb + 80].replace('\n', ' '), round(cov, 2), round(ctx, 2)

def flag_leaves(uid, a, b):
    """The 1702 leaves to read for the letters a:b of a unit: the leaf that shares most rare 8-grams with 300 letters on either side, if
    three or more; else the unit's leaves."""
    rng = units.get(uid) or []
    if not rng: return []
    f, _ = fold_map(TXT[uid][max(0, a - 300):b + 300]); c = collections.Counter()
    ok = set(range(rng[0] - 1, rng[-1] + 2))
    for k in range(0, len(f) - N + 1):
        s_ = idx.get(f[k:k + N], ())
        if 0 < len(s_) <= 3:
            for li in s_:
                if li in ok: c[li] += 1
    if c and c.most_common(1)[0][1] >= 3: return [c.most_common(1)[0][0]]
    return rng

if __name__ == '__main__':
    out = []
    for uid, e in E.items():
        for i, fl in enumerate(e.get('flags', [])):
            a = TXT[uid].find(fl['fr']); b = a + len(fl['fr'])
            leaf, snip, cov, ctx = place(uid, a, b)
            out.append({'unit': uid, 'i': i, 'fr': fl['fr'], 'en': fl['en'], 'type': fl['type'], 'sev': fl['sev'], 'note': fl.get('note', ''),
                        'leaves': flag_leaves(uid, a, b), 'leaf': leaf, 'page': PN.get(leaf, '') if leaf is not None else '', 'ocr': snip, 'cov': cov, 'ctx': ctx})
    json.dump({'units': units, 'flags': out}, open(os.path.join(WORK, 'tho1702', 'collate.json'), 'w'), ensure_ascii=False, indent=0)
    placed = sum(1 for u in units.values() if u)
    print('units placed', placed, 'of', len(units))
    rd = [x for x in out if x['ctx'] is not None and x['ctx'] >= 0.5]
    print('flags', len(out), '| OCR readable at the place (context coverage >= 0.5)', len(rd), '| of these, flag letters coverage < 0.5', sum(1 for x in rd if x['cov'] < 0.5),
          '| not placed', sum(1 for x in out if x['ctx'] is None))
