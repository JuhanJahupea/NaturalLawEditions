# mro_slipcheck.py: the slips proposed by the two readings of Millar's Ranks (work/millar_ranks/slips/out_NN.json, Claude Sonnet;
# out2_NN.json, Claude Opus), each shown against the witnesses. Usage: python3 tools/transcription/mro_slipcheck.py work/millar_ranks
# For each proposal: the unit's 1806 leaves; the words around "old" located in the OCR of the two copies of 1806 (C: Mumbai
# 15221, D: Google) and of 1779 (A) by the three words before and the three words after; what each OCR reads between them; and
# whether the OCR stretch is nearer "old" or "new". Writes work/millar_ranks/slipcheck.json and prints the list. The verdicts are
# taken by reading this list and, where the OCR is unclear, the page image (work/millar_ranks/img/); the accepted slips go to FIX
# in tools/transcription/mro_data.py.
import difflib, glob, html, json, os, re, sys, unicodedata
D = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', 'millar-ranks-1806', 'text.json'), encoding='utf-8'))['units']}
FILES = {'C': '15221', 'D': 'origindistincti00craigoog', 'A': 'bim_eighteenth-century_the-origin-of-the-distin_millar-john_1779'}


def fold(w):
    w = unicodedata.normalize('NFD', w.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe'))
    return ''.join(c for c in w if not unicodedata.combining(c)).replace('s', 'f')


def words(t): return [(fold(m.group()), m.start(), m.end()) for m in re.finditer(r'[^\W_]+', t)]


def ocr(f):
    x = open(os.path.join(D, 'ia', f + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = []
    for leaf, o in enumerate(re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)):
        for w in re.findall(r'<WORD[^>]*>([^<]*)</WORD>', o):
            for m in re.finditer(r'[^\W_]+', html.unescape(w)): out.append((fold(m.group()), m.group(), leaf))
    return out


W = {k: ocr(f) for k, f in FILES.items()}


def find(ws, before, after):
    """the OCR words between the best match of `before` and of `after` (both lists of folded words), within 15 words"""
    seq = [w[0] for w in ws]; best = None
    for i in range(len(seq) - len(before)):
        sb = sum(difflib.SequenceMatcher(None, a, b).ratio() for a, b in zip(seq[i:i + len(before)], before))
        if sb < 0.75 * len(before): continue
        j0 = i + len(before)
        for j in range(j0, min(j0 + 15, len(seq) - len(after))):
            sa = sum(difflib.SequenceMatcher(None, a, b).ratio() for a, b in zip(seq[j:j + len(after)], after))
            if sa >= 0.75 * len(after) and (best is None or sb + sa > best[0]): best = (sb + sa, j0, j)
    if best is None: return None
    _, a, b = best
    return ' '.join(w[1] for w in ws[a:b]), ws[a][2] if a < len(ws) else None


props = []
for pat, who in (('out_*.json', 'Sonnet'), ('out2_*.json', 'Opus')):
    for f in sorted(glob.glob(os.path.join(D, 'slips', pat))):
        d = json.load(open(f, encoding='utf-8'))
        for x in (d if isinstance(d, list) else d.get('slips', [])): props.append(dict(x, reader=who, file=os.path.basename(f)))
res = []
for x in props:
    u = U[x['unit']]; t = u['text'] if x['where'] == 't' else u['notes'][int(x['where'][1:])]['text']
    r = dict(x, count=t.count(x['old']))
    if r['count'] == 1:
        a = t.index(x['old']); b = a + len(x['old'])
        pre = [w[0] for w in words(t[:a])][-3:]; post = [w[0] for w in words(t[b:])][:3]
        for k in W:
            got = find(W[k], pre, post) if len(pre) == 3 and len(post) == 3 else None
            if got:
                s, leaf = got
                ro = difflib.SequenceMatcher(None, fold(s), fold(x['old'])).ratio(); rn = difflib.SequenceMatcher(None, fold(s), fold(x['new'])).ratio()
                r[k] = {'ocr': s, 'leaf': leaf, 'old': round(ro, 2), 'new': round(rn, 2)}
            else: r[k] = None
        r['leaves'] = [p['leaf'] for p in u['pages']]; r['inpara'] = any(a <= p < b for p in u.get('para', [])) if x['where'] == 't' else False
    res.append(r)
json.dump(res, open(os.path.join(D, 'slipcheck.json'), 'w'), ensure_ascii=False, indent=1)
for r in res:
    print('%-7s %-8s %-3s %s -> %s  [%s%s]' % (r['reader'], r['unit'], r['where'], r['old'], r['new'], 'sure' if r.get('sure') else 'unsure', '' if r['count'] == 1 else ', count %d' % r['count']))
    for k in 'CDA':
        if r.get(k): print('        %s leaf %s: %s  (old %.2f new %.2f)' % (k, r[k]['leaf'], r[k]['ocr'], r[k]['old'], r[k]['new']))
        elif k in r: print('        %s: not found' % k)
