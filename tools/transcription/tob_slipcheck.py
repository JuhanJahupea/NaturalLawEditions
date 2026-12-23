# tob_slipcheck.py: place the slips the readers propose (work/turnbull_obs/slips/out_NN.json, Claude Sonnet; out2_NN.json, Claude
# Opus) on the 1742 film, for reading on contact sheets. Usage: python3 tools/transcription/tob_slipcheck.py work/turnbull_obs
# For each proposal: the "old" string in its unit (editions/turnbull-observations-1742/text.json); the unit's words aligned with the
# OCR of its leaves (as tob_qc.py does); the OCR words that stand for "old" and the box of the middle one. Writes
# work/turnbull_obs/slips/check.json in tob_sheet.py's form (unit, in, context, ocr, where) with the proposal and the reader.
# Then: python3 tools/transcription/tob_sheet.py work/turnbull_obs <out dir> work/turnbull_obs/slips/check.json
import difflib, glob, html, json, os, re, sys

D = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IA = 'bim_eighteenth-century_observations-upon-libera_turnbull-george_1742'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', 'turnbull-observations-1742', 'text.json'), encoding='utf-8'))['units']}
S = {s['id']: s for s in json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))['sections']}


def words(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)-\s+(\w)', r'\1\2', t).replace('-', '')
    return [(m.group(), m.start()) for m in re.finditer(r"[a-z]+", t)]


x = open(os.path.join(D, 'ia', IA + '_djvu.xml'), encoding='utf-8', errors='replace').read()
WS, POS, RAW = [], [], []
for leaf, o in enumerate(re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)):
    el = re.findall(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)[^"]*"[^>]*>([^<]*)</WORD>', o); i = 0
    while i < len(el):
        t = html.unescape(el[i][4]); c = tuple(int(v) for v in el[i][:4])
        while t.endswith('-') and i + 1 < len(el): i += 1; t = t[:-1] + html.unescape(el[i][4])
        for w, _ in words(t): WS.append(w); POS.append((leaf,) + c); RAW.append(t)
        i += 1
FIRST = {}
for i, p in enumerate(POS): FIRST.setdefault(p[0], i)

props = []
for tag, who in (('out', 'Sonnet'), ('out2', 'Opus')):
    for f in sorted(glob.glob(os.path.join(D, 'slips', tag + '_*.json'))):
        L = json.load(open(f, encoding='utf-8'))
        for p in (L if isinstance(L, list) else L.get('slips', [])):
            props.append(dict(p, reader=who, file=os.path.basename(f)))
out = []
for k, p in enumerate(props):
    u = U[p['unit']]; part = p.get('where', 't')
    t = u['text'] if part == 't' else u['notes'][int(part[1:])]['text']
    r = {'n': k, 'unit': p['unit'], 'in': part, 'old': p['old'], 'new': p['new'], 'kind': p.get('kind'), 'sure': p.get('sure'),
         'reader': p['reader'], 'found': t.count(p['old'])}
    if r['found'] != 1: out.append(r); continue
    a = t.index(p['old']); b = a + len(p['old'])
    A = words(t); ia = [i for i, (w, s) in enumerate(A) if a <= s < b]
    leaves = sorted({q['leaf'] for q in S[p['unit']]['pages']} | {q['leaf'] for n in S[p['unit']]['notes'] for q in n.get('pages', [])}) \
        if 'pages' in S[p['unit']] else []
    leaves = [l for l in leaves if isinstance(l, int)]
    if not ia or not leaves: out.append(r); continue
    lo = FIRST.get(min(leaves), 0); hi = min(FIRST.get(max(leaves) + 2, len(WS)), len(WS))
    sm = difflib.SequenceMatcher(None, [w for w, _ in A], WS[lo:hi], autojunk=False)
    m = {}
    for blk in sm.get_matching_blocks():
        for j in range(blk.size): m[blk.a + j] = lo + blk.b + j
    # the OCR position of the old string: the matched word nearest its middle, moved by the distance in the text
    mid = ia[len(ia) // 2]; near = sorted(m, key=lambda i: abs(i - mid))
    if not near: out.append(r); continue
    j = m[near[0]] + (mid - near[0]); j = max(0, min(len(WS) - 1, j))
    r.update({'where': list(POS[j]), 'ocr': ' '.join(RAW[max(0, j - 3):j + 4]),
              'context': '%s -> %s (%s%s)' % (p['old'], p['new'], p['reader'], '' if p.get('sure') else ', unsure')})
    out.append(r)
json.dump(out, open(os.path.join(D, 'slips', 'check.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(props), 'proposals;', sum(1 for r in out if r.get('where')), 'placed;', [(r['n'], r['unit'], r['old'], r['found']) for r in out if not r.get('where')])
