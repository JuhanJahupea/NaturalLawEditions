# QC of Garrett's text of Millar's Ranks against the OCR of the scans. Usage: python3 tools/transcription/mro_qc.py work/millar_ranks
# Witnesses (work/millar_ranks/ia/): A, the ECCO film of London 1779; B, the film of the 1781 issue (the same setting); C, the Bombay
# copy of Edinburgh 1806; D, the Google copy of 1806. For the 1771 Preface: E, the London film of 1771 (a poor OCR); F, the Dublin
# film of 1771 (another setting).
# Each unit's text, and each of its notes, is found in each witness by 5-grams and aligned word by word (long s, s and f made one
# letter). Writes work/millar_ranks/qc.json: per unit the share of its words matched in each witness; "agree", the places (three
# words at most) where the two copies of the base agree against the text (C and D for 1806, E and F for the 1771 Preface), with
# what the other witnesses read there ("=" the text's reading, "?" not aligned); "r79", the places of the Ranks where the two
# copies of 1779 agree against the text and the two copies of 1806 have the text's reading: the fourth edition's changes.
import collections, difflib, html, json, os, re, sys

D = sys.argv[1]
DATA = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
FILES = {'A': 'bim_eighteenth-century_the-origin-of-the-distin_millar-john_1779', 'B': 'bim_eighteenth-century_the-origin-of-the-distin_millar-john_1781',
         'C': '15221', 'D': 'origindistincti00craigoog', 'E': 'bim_eighteenth-century_observations-concerning-_millar-john_1771',
         'F': 'bim_eighteenth-century_observations-concerning-_millar-john-professsor_1771'}


def fold(t):
    return t.lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")


def words(t): return re.findall(r"[a-z]+", fold(t))


def ocr(f):
    x = open(os.path.join(D, 'ia', f + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    t = ' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', x))
    t = html.unescape(t)
    t = re.sub(r'(\w)[-¬]\s+(\w)', r'\1\2', t)
    return words(t)


WIT = {k: ocr(f) for k, f in FILES.items()}


def index(W):
    ix = collections.defaultdict(list)
    for i in range(len(W) - 4): ix[tuple(W[i:i + 5])].append(i)
    return ix


IX = {k: index(v) for k, v in WIT.items()}


def locate(uw, k):
    """The window of witness k that best matches the words uw: where most of their 5-grams fall."""
    W, ix = WIT[k], IX[k]
    hits = collections.Counter()
    for i in range(len(uw) - 4):
        js = ix.get(tuple(uw[i:i + 5]), [])
        if len(js) <= 3:
            for j in js: hits[(j - i) // 200] += 1
    if not hits: return None
    best = None
    for c, _ in hits.most_common(3):
        start = max(0, c * 200 - 300)
        win = W[start:start + len(uw) * 3 + 800]
        sm = difflib.SequenceMatcher(None, uw, win, autojunk=False)
        bl = [b for b in sm.get_matching_blocks() if b.size >= 3]
        got = sum(b.size for b in bl)
        if bl and (best is None or got > best[0]): best = (got, start, bl)
    if best is None: return None
    got, start, bl = best
    a0 = start + bl[0].b; a1 = start + bl[-1].b + bl[-1].size
    return a0, a1, got / max(1, len(uw))


def diffs(uw, k):
    """{(i1, i2): witness words} for the small differences, and the set of text positions the witness matched."""
    r = locate(uw, k)
    if not r or r[2] < 0.4: return None, set(), (r[2] if r else 0)
    w = WIT[k][r[0]:r[1]]
    out = {}; eq = set()
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, uw, w, autojunk=False).get_opcodes():
        if tag == 'equal': eq.update(range(i1, i2))
        elif i2 - i1 <= 3 and j2 - j1 <= 3: out[(i1, i2)] = w[j1:j2]
    return out, eq, r[2]


def reading(d, eq, key):
    if d is None: return '?'
    if key in d: return ' '.join(d[key])
    i1, i2 = key
    if all(i in eq for i in range(i1, i2)) and (i1 != i2 or (i1 - 1 in eq and i1 in eq)): return '='
    return '?'


out = {'units': {}, 'agree': [], 'r79': []}
VOC = collections.Counter()
for k in 'ABCD': VOC.update(WIT[k])
RANKS = {'Int', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6'}
for s in DATA['sections']:
    if s['book'] in ('Tit', 'Cn', 'T06'): continue
    pair = 'EF' if s['book'] == 'P71' else 'CD'
    others = 'AB' if s['book'] in RANKS else ''
    parts = [('t', s['html'])] + [('n%d' % i, n['html']) for i, n in enumerate(s['notes'])]
    rec = {}
    for part, h in parts:
        t = html.unescape(re.sub(r'<span class="pb"[^>]*>[^<]*</span>', ' ', h))
        t = re.sub(r'<[^>]+>', ' ', t)
        uw = words(t)
        if len(uw) < 6: continue
        R = {k: diffs(uw, k) for k in pair + others}
        rec[part] = {k: round(R[k][2], 2) for k in R}
        da, ea, _ = R[pair[0]]; db, eb, _ = R[pair[1]]
        if da is not None and db is not None:
            for key in da:
                if key in db and da[key] == db[key]:
                    c = uw[key[0]:key[1]]
                    if ''.join(c) == ''.join(da[key]): kind = 'division'
                    else: kind = 'words'
                    it = {'unit': s['id'], 'part': part, 'text': ' '.join(c), 'wit': ' '.join(da[key]), 'kind': kind,
                          'ctx': ' '.join(uw[max(0, key[0] - 6):key[0]]) + ' [' + ' '.join(c) + '] ' + ' '.join(uw[key[1]:key[1] + 6])}
                    for o in others: it[o] = reading(R[o][0], R[o][1], key)
                    out['agree'].append(it)
        if others == 'AB' and da is not None and db is not None:
            dA, eA, _ = R['A']; dB, eB, _ = R['B']
            if dA is not None and dB is not None:
                for key in dA:
                    if key in dB and dA[key] == dB[key] and reading(da, ea, key) == '=' and reading(db, eb, key) == '=':
                        c = uw[key[0]:key[1]]
                        out['r79'].append({'unit': s['id'], 'part': part, 'text': ' '.join(c), '1779': ' '.join(dA[key]),
                                           'ctx': ' '.join(uw[max(0, key[0] - 6):key[0]]) + ' [' + ' '.join(c) + '] ' + ' '.join(uw[key[1]:key[1] + 6])})
    out['units'][s['id']] = rec
json.dump(out, open(os.path.join(D, 'qc.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
share = collections.defaultdict(list)
for u, rec in out['units'].items():
    for part, r in rec.items():
        for k, v in r.items(): share[(part == 't', k)].append(v)
for key in sorted(share): print('text' if key[0] else 'notes', key[1], 'mean share', round(sum(share[key]) / len(share[key]), 3), len(share[key]))
print('agree:', len(out['agree']), collections.Counter(i['kind'] for i in out['agree']), ' r79 (1779 against the text and 1806):', len(out['r79']))
