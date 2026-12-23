# QC of Harris's text of Kames's Historical Law-Tracts (1792) against three witnesses: the djvu OCR of the 1792 film (the same
# edition), the djvu OCR of the Boston copy of 1761 and the ECCO-TCP keyed text of 1758 (K057665.001-.002).
# Usage: python3 -I tools/transcription/klt_qc.py work/kames_tracts
# Each unit's text, and each note, is found in each witness by 5-grams and aligned word by word (long s folded: the OCR reads it as
# f, so s and f are one letter in the comparison). Writes work/kames_tracts/qc.json:
# - units: per unit the share of its words matched in 1792, 1761, 1758;
# - agree: places (one or two words) where the 1792 OCR agrees with 1758 or with 1761 against Harris's text. The OCR of the same
#   edition cannot invent the earlier reading, so such a place is a slip of the XML or a misreading of both;
# - odd: XML words found in no witness and nowhere else in the XML, where the 1792 OCR has another word.
import collections, difflib, html, json, os, re, sys, unicodedata

D = sys.argv[1]
DATA = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
IA92 = 'bim_eighteenth-century_historical-law-tracts_kames-henry-home-lord_1792'
IA61 = 'historicallawtra00kame'


def fold(t):
    t = t.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'").replace('ꝛ', 'r')
    return ''.join(c for c in unicodedata.normalize('NFD', t) if not unicodedata.combining(c))


def words(t): return re.findall(r"[a-z]+", fold(t))


def toks(t):
    """The words of the XML text with their offsets."""
    out = []
    for m in re.finditer(r"[^\W\d_]+", t):
        for w in words(m.group()): out.append((fs(w), m.start(), m.end()))
    return out


def fs(w): return w.replace('s', 'f')   # the OCR reads long s as f


def tcp():
    out = []
    for f in ('K057665.001.xml', 'K057665.002.xml'):
        x = open(os.path.join(D, 'tcp', f), encoding='utf-8').read()
        x = x[x.find('<text'):]
        x = re.sub(r'<g ref="char:EOLhyphen"/>\s*', '', x)
        x = re.sub(r'<g ref="char:[^"]*"/>', '', x)
        notes = ' '.join(re.findall(r'<note\b.*?</note>', x, flags=re.S))
        body = re.sub(r'<note\b.*?</note>', ' ', x, flags=re.S)
        out.append((words(html.unescape(re.sub(r'<[^>]+>', ' ', body))), words(html.unescape(re.sub(r'<[^>]+>', ' ', notes)))))
    return out[0][0] + out[1][0], out[0][1] + out[1][1]


def ocr(ia):
    """The folded words of a djvu OCR, a hyphen at a line end joined, and the raw text with ' / ' at line ends with the
    offsets of each word in it (to show the place to the reader)."""
    x = open(os.path.join(D, 'ia', ia + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    raw = ' / '.join(html.unescape(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', l)))
                     for l in re.findall(r'<LINE\b.*?</LINE>', x, flags=re.S))
    W, P = [], []
    for m in re.finditer(r"[^\W\d_]+(?:[-¬] / [^\W\d_]+)*", raw):
        for w in words(re.sub(r'[-¬] / ', '', m.group())): W.append(fs(w)); P.append(m.start())
    RAW[ia] = (raw, P)
    return W


RAW = {}


A58, N58 = tcp()
A58 = [fs(w) for w in A58]; N58 = [fs(w) for w in N58]
O92 = ocr(IA92); O61 = ocr(IA61)
WIT = {'1792': O92, '1761': O61, '1758': A58, '1758n': N58}
VOC = collections.Counter(O92) + collections.Counter(O61) + collections.Counter(A58) + collections.Counter(N58)


def index(W):
    ix = collections.defaultdict(list)
    for i in range(len(W) - 4): ix[tuple(W[i:i + 5])].append(i)
    return ix


IX = {k: index(v) for k, v in WIT.items()}


def locate(uw, W, ix, pos=None):
    """The window of W that best matches the words uw: where most of its 5-grams fall (and after pos, if given)."""
    hits = collections.Counter()
    for i in range(len(uw) - 4):
        for j in ix.get(tuple(uw[i:i + 5]), [])[:3]: hits[(j - i) // 300] += 1
    starts = ([max(0, pos - 300)] if pos is not None else []) + [max(0, k * 300 - 600) for k, _ in hits.most_common(3)]
    best = None
    for start in starts:
        win = W[start:start + len(uw) * 2 + 1200]
        sm = difflib.SequenceMatcher(None, uw, win, autojunk=False)
        bl = [b for b in sm.get_matching_blocks() if b.size >= 3]
        got = sum(b.size for b in bl)
        if best is None or got > best[0]: best = (got, start, bl)
        if got / max(1, len(uw)) > 0.8: break
    if best is None or not best[2]: return None
    got, start, bl = best
    return start + bl[0].b, start + bl[-1].b + bl[-1].size, got / max(1, len(uw))


def diffs(uw, W, r, at=None):
    """{(i1, i2): witness words} for the replacements of one or two words in the aligned window (and in at, the place
    in W of each)."""
    win = W[r[0]:r[1]]
    out = {}
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, uw, win, autojunk=False).get_opcodes():
        if tag == 'replace' and i2 - i1 <= 2 and j2 - j1 <= 2: out[(i1, i2)] = win[j1:j2]
        elif tag == 'delete' and i2 - i1 <= 2: out[(i1, i2)] = []
        elif tag == 'insert' and j2 - j1 <= 2: out[(i1, i1)] = win[j1:j2]
        else: continue
        if at is not None: at[(i1, i2)] = r[0] + j1
    return out


XV = collections.Counter()
PARTS = []   # (unit, part, plain text)
for s in DATA['sections']:
    t = html.unescape(re.sub(r'<span class="d58".*?</span>', ' ', s['html']))
    t = html.unescape(re.sub(r'<span class="pb"[^>]*>[^<]*</span>', '', re.sub(r'<span class="d58".*?</span>', ' ', s['html'])))
    t = re.sub(r'<[^>]+>', ' ', t)
    PARTS.append((s['id'], 't', t))
    for k, n in enumerate(s['notes']):
        PARTS.append((s['id'], 'n%d' % k, html.unescape(re.sub(r'<[^>]+>', ' ', n['html']))))
for _, _, t in PARTS: XV.update(fs(w) for w in words(t))

out = {'units': {}, 'agree': [], 'odd': []}
pos = {'1792': 0, '1761': 0, '1758': 0}
for uid, part, t in PARTS:
    TK = toks(t); uw = [x[0] for x in TK]
    if len(uw) < 8: continue
    rec = {}; R = {}
    for k in ('1792', '1761', '1758'):
        W = WIT[k] if (part == 't' or k != '1758') else WIT['1758n']
        ix = IX[k] if (part == 't' or k != '1758') else IX['1758n']
        r = locate(uw, W, ix, pos[k] if part == 't' else None)
        rec[k] = round(r[2], 2) if r else 0
        if r and r[2] > 0.5:
            R[k] = (W, r)
            if part == 't': pos[k] = r[1]
    out['units']['%s:%s' % (uid, part)] = rec
    if '1792' not in R: continue
    AT = {}; d92 = diffs(uw, R['1792'][0], R['1792'][1], AT)
    others = {k: diffs(uw, R[k][0], R[k][1]) for k in ('1761', '1758') if k in R}
    for key, w92 in d92.items():
        c = uw[key[0]:key[1]]
        if key[0] == 0 or key[1] >= len(uw): continue   # the edges of the alignment
        if not c and w92 == ['f']: continue   # a possessive 's read apart
        agree = [k for k, dk in others.items() if key in dk and dk[key] == w92]
        a0 = TK[max(0, key[0] - 1)][1]; a1 = TK[min(len(TK) - 1, key[1])][2]
        item = {'unit': uid, 'part': part, 'xml': ' '.join(c), '1792': ' '.join(w92), 'with': agree, 'ctx': re.sub(r'\s+', ' ', t[max(0, a0 - 30):a1 + 30])}
        raw, P = RAW[IA92]; j = AT[key]
        item['ocr'] = raw[P[max(0, j - 4)]:P[min(len(P) - 1, j + 5)]]
        if agree:
            out['agree'].append(item)
        elif c and any(VOC[w] == 0 and XV[w] <= 1 for w in c) and w92:
            out['odd'].append(item)
# Harris's quotations of 1758 and 1761 (the older readings of the variants layer) against 1758 (text and notes of ECCO-TCP)
out['older'] = {}
for v in DATA['vars']:
    if not v.get('other') or v['id'].endswith('.2'): continue
    uw = [fs(w) for w in words(v['other'])]
    if len(uw) < 3: continue
    best = 0
    for W, ix in ((WIT['1758'], IX['1758']), (WIT['1758n'], IX['1758n'])):
        r = locate(uw, W, ix) if len(uw) >= 5 else None
        if r: best = max(best, r[2])
        elif len(uw) < 5:
            j = ' '.join(W); best = max(best, 1.0 if ' '.join(uw) in j else 0)
    out['older'][v['id']] = round(best, 2)
json.dump(out, open(os.path.join(D, 'qc.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('Harris quotations of 1758/1761 found in 1758: share of words', sorted(out['older'].items(), key=lambda x: x[1])[:8],
      'mean', round(sum(out['older'].values()) / len(out['older']), 3), 'n', len(out['older']))
for k in ('1792', '1761', '1758'):
    v = [r[k] for key, r in out['units'].items() if key.endswith(':t')]
    vn = [r[k] for key, r in out['units'].items() if not key.endswith(':t')]
    print(k, 'text: mean', round(sum(v) / len(v), 3), 'under 0.5:', sum(1 for x in v if x < 0.5), '| notes: mean', round(sum(vn) / max(1, len(vn)), 3))
print('1792 OCR agrees with an earlier edition against the XML:', len(out['agree']), '| odd:', len(out['odd']))
for it in out['agree']: print(' A', it['unit'], it['part'], '|', it['xml'], '→', it['1792'], it['with'], '|', it['ctx'], '\n     OCR:', it['ocr'])
for it in out['odd']: print(' O', it['unit'], it['part'], '|', it['xml'], '→', it['1792'], '|', it['ctx'], '\n     OCR:', it['ocr'])
