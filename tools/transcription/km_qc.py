# QC of Moran's text of Kames's Essays (1779) against the two earlier editions: 1751 (ECCO-TCP keyed text K059833.000) and 1758
# (the djvu OCR of the ECCO film). No copy of 1779 could be found, so a difference may be Kames's revision or a slip of the XML.
# Usage: python3 tools/transcription/km_qc.py work/kames
# Writes work/kames/qc.json: per unit the share of its words matched in each witness, and the places where 1751 and 1758 agree
# against Moran's text (one or two words); those whose 1779 word is not found anywhere in the three texts are marked "odd".
import collections, difflib, html, json, os, re, sys

D = sys.argv[1]
DATA = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
B58 = 'bim_eighteenth-century_essays-on-the-principles_kames-henry-home-lord_1758'


def fold(t):
    t = t.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    return t


def words(t):
    return re.findall(r"[a-z]+", fold(t))


def tcp():
    x = open(os.path.join(D, 'tcp', 'K059833.000.xml'), encoding='utf-8').read()
    x = x[x.find('<text'):]
    x = re.sub(r'<g ref="char:EOLhyphen"/>\s*', '', x)
    x = re.sub(r'<note\b.*?</note>', ' ', x, flags=re.S)   # notes apart: the text's flow
    x = re.sub(r'<[^>]+>', ' ', x)
    return words(html.unescape(x))


def ocr():
    x = open(os.path.join(D, 'ia', B58 + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    t = ' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', x))
    t = html.unescape(t)
    t = re.sub(r'(\w)[-¬]\s+(\w)', r'\1\2', t)
    t = t.replace('ſ', 's')
    w = words(t)
    return [x.replace('f', 's') if False else x for x in w]


def fs(w): return w.replace('s', 'f')   # the OCR reads long s as f


A = tcp(); B = [fs(x) for x in ocr()]
VOC = collections.Counter(A) + collections.Counter(B)


def index(W):
    ix = collections.defaultdict(list)
    for i in range(len(W) - 4): ix[tuple(W[i:i + 5])].append(i)
    return ix


def locate(uw, W, pos, ix):
    """The window of W that best matches the unit's words: after pos, or where most of its 5-grams fall."""
    best = None
    hits = collections.Counter()
    for i in range(len(uw) - 4):
        for j in ix.get(tuple(uw[i:i + 5]), [])[:3]: hits[(j - i) // 500] += 1
    starts = [pos, max(0, pos - 3000)] + [max(0, k * 500 - 1000) for k, _ in hits.most_common(2)]
    for start in starts:
        win = W[start:start + len(uw) * 3 + 2000]
        sm = difflib.SequenceMatcher(None, uw, win, autojunk=False)
        bl = [b for b in sm.get_matching_blocks() if b.size >= 4]
        got = sum(b.size for b in bl)
        if best is None or got > best[0]: best = (got, start, bl)
        if got / max(1, len(uw)) > 0.6: break
    got, start, bl = best
    if not bl: return None
    a0 = start + bl[0].b; a1 = start + bl[-1].b + bl[-1].size
    return a0, a1, got / max(1, len(uw))


IA, IB = index(A), index(B)
out = {'units': {}, 'agree': [], 'odd': []}
pa = pb = 0
CVOC = collections.Counter()
UW = {}
for s in DATA['sections']:
    t = html.unescape(re.sub(r'<[^>]+>', ' ', s['html']))
    UW[s['id']] = words(t); CVOC.update(UW[s['id']])
for s in DATA['sections']:
    uw = UW[s['id']]
    if len(uw) < 20: continue
    ra = locate(uw, A, max(0, pa - 500), IA); rb = locate([fs(x) for x in uw], B, max(0, pb - 500), IB)
    rec = {'A': round(ra[2], 2) if ra else 0, 'B': round(rb[2], 2) if rb else 0}
    out['units'][s['id']] = rec
    if ra and ra[2] > 0.5: pa = ra[1]
    if rb and rb[2] > 0.5: pb = rb[1]
    if not (ra and rb and ra[2] > 0.5 and rb[2] > 0.5): continue
    wa = A[ra[0]:ra[1]]; wb = B[rb[0]:rb[1]]
    oa = difflib.SequenceMatcher(None, uw, wa, autojunk=False).get_opcodes()
    ob = difflib.SequenceMatcher(None, [fs(x) for x in uw], wb, autojunk=False).get_opcodes()
    da = {(i1, i2): wa[j1:j2] for tag, i1, i2, j1, j2 in oa if tag == 'replace' and i2 - i1 <= 2 and j2 - j1 <= 2}
    for tag, i1, i2, j1, j2 in ob:
        if tag != 'replace' or i2 - i1 > 2 or j2 - j1 > 2: continue
        if (i1, i2) not in da: continue
        ra_ = da[(i1, i2)]; rb_ = wb[j1:j2]
        if [fs(x) for x in ra_] != rb_: continue
        c = uw[i1:i2]
        item = {'unit': s['id'], 'C': ' '.join(c), 'AB': ' '.join(ra_), 'ctx': ' '.join(uw[max(0, i1 - 6):i2 + 6])}
        out['agree'].append(item)
        if any(VOC[w] == 0 and VOC[fs(w)] == 0 and CVOC[w] <= 1 for w in c) or ''.join(c) == ''.join(ra_): out['odd'].append(item)
json.dump(out, open(os.path.join(D, 'qc.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
ua = [v['A'] for v in out['units'].values()]; ub = [v['B'] for v in out['units'].values()]
print('units', len(ua), 'mean A', round(sum(ua) / len(ua), 3), 'mean B', round(sum(ub) / len(ub), 3))
print('A and B agree against C:', len(out['agree']), 'odd:', len(out['odd']))
for it in out['odd']: print(' ', it['unit'], '|', it['C'], '→', it['AB'], '|', it['ctx'])
