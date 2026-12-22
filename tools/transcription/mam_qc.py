# QC of the Liberty Fund text of the Meditations (Glasgow 1742) against three OCR witnesses: A, the film of 1742 (the base
# edition; series The Eighteenth Century, archive.org); B, the second edition (Glasgow 1749, two volumes, films of the same series); C, the third (Glasgow 1752,
# a film). There is no ECCO-TCP text of any edition. Long s folded with f (the OCR reads one for the other).
# Usage: python3 tools/transcription/mam_qc.py work/aurelius
# Each part of a unit (text, notes) is aligned word by word with the leaves of its 1742 pages (A) and with the stretch of B and C
# that its 5-grams point to. Writes work/aurelius/qc.json: per unit the share of words matched in each witness, and the places (one
# or two words) where two or three witnesses agree against the text. "odd": the text's word is found in no witness and in no English
# edition of the collection. B and C alone are later editions: their agreement may be a revision of 1749. "a_only": the places where
# the 1742 film alone reads against the text (see below).
import collections, difflib, html, json, os, re, sys

D = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
LEAF = json.load(open(os.path.join(D, 'pages.json'), encoding='utf-8'))['leaf_of']
P = 'bim_eighteenth-century_the-meditations-of-the-e_marcus-aurelius-emperor_'


def fold(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('’', '').replace("'", '')
    t = re.sub(r'(\w)[-¬]\s+(\w)', r'\1\2', t)
    return [w.replace('s', 'f') for w in re.findall(r'[a-z]+', t)]


def leaves(f):
    x = open(os.path.join(D, 'ia', f + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    return [fold(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p))) for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)]


A = leaves(P + '1742')
B = [w for v in ('1749_1', '1749_2') for lf in leaves(P + v) for w in lf]
C = [w for lf in leaves(P + '1752') for w in lf]
VOC = collections.Counter(w for lf in A for w in lf) + collections.Counter(B) + collections.Counter(C)
for ed in ('hutcheson-inquiry-1726', 'hutcheson-passions-1728', 'hutcheson-system-1755', 'turnbull-principles-1740', 'fordyce-elements-1754', 'kames-essays-1779'):
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']:
        VOC.update(fold(u['text'] + ' ' + ' '.join(n['text'] for n in u.get('notes', []))))


def index(W):
    ix = collections.defaultdict(list)
    for i in range(len(W) - 4): ix[tuple(W[i:i + 5])].append(i)
    return ix


IB, IC = index(B), index(C)


def locate(uw, W, ix):
    """The stretch of W that the unit's 5-grams point to."""
    hits = collections.Counter()
    for i in range(len(uw) - 4):
        for j in ix.get(tuple(uw[i:i + 5]), [])[:3]: hits[(j - i) // 200] += 1
    if not hits: return None
    k = hits.most_common(1)[0][0]
    a = max(0, k * 200 - 300); return W[a:a + len(uw) + 700]


def plain(h): return html.unescape(re.sub(r'<span class="pb"[^>]*>[^<]*</span>', '', re.sub(r'<(?!span class="pb")[^>]+>', ' ', h)))


def diffs(uw, win):
    """{(i1, i2): reading} for the replacements of one or two words, and the share of uw matched."""
    sm = difflib.SequenceMatcher(None, uw, win, autojunk=False)
    got = sum(b.size for b in sm.get_matching_blocks() if b.size >= 3)
    out = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'replace' and i2 - i1 <= 2 and j2 - j1 <= 2: out[(i1, i2)] = ' '.join(win[j1:j2])
        if tag == 'delete' and i2 - i1 <= 2: out[(i1, i2)] = ''
    return out, got / max(1, len(uw))


out = {'units': {}, 'agree': [], 'odd': []}
for s in DATA['sections']:
    lv = [LEAF[q['printed']] for q in s['pages'] if LEAF.get(q['printed']) is not None]
    if not lv: continue
    winA = [w for lf in A[min(lv):max(lv) + 2] for w in lf]
    parts = [('t', s['html'])] + [('n%d' % k, n['html']) for k, n in enumerate(s['notes'])]
    rec = {}
    for part, h in parts:
        t = plain(h); uw = fold(t)
        if len(uw) < 6: continue
        res = {}; same = {}
        for name, win in (('A', winA), ('B', locate(uw, B, IB)), ('C', locate(uw, C, IC))):
            if not win: res[name] = ({}, 0); same[name] = set(); continue
            res[name] = diffs(uw, win)
            sm = difflib.SequenceMatcher(None, uw, win, autojunk=False)
            same[name] = {i for b in sm.get_matching_blocks() if b.size >= 3 for i in range(b.a, b.a + b.size)}
        rec[part] = {k: round(v[1], 2) for k, v in res.items()}
        # the words of the text as printed in the unit, for the context
        tw = re.findall(r"[A-Za-zſæœÆŒ’']+", t.replace('-', ' '))
        keys = set(res['A'][0]) | set(res['B'][0]) | set(res['C'][0])
        for key in keys:
            reads = {n: res[n][0][key] for n in 'ABC' if key in res[n][0] and res[n][1] > 0.5}
            by = collections.defaultdict(list)
            for n, r in reads.items(): by[r].append(n)
            for r, ws in by.items():
                if len(ws) < 2: continue
                i1, i2 = key
                # what the 1742 film reads there: 'same' (A matches the text), its reading, or '?' (not aligned)
                a = 'same' if all(i in same['A'] for i in range(i1, i2)) else res['A'][0].get(key, '?')
                item = {'unit': s['id'], 'part': part, 'text': ' '.join(uw[i1:i2]), 'read': r, 'by': ''.join(sorted(ws)), 'A': a,
                        'spacing': ''.join(uw[i1:i2]) == r.replace(' ', ''), 'ctx': ' '.join(uw[max(0, i1 - 6):i2 + 6])}
                out['agree'].append(item)
                if any(VOC[w] <= 1 for w in uw[i1:i2]) or ''.join(uw[i1:i2]) == r.replace(' ', ''): out['odd'].append(item)
    out['units'][s['id']] = rec
for n in 'ABC':
    v = [p[n] for r in out['units'].values() for k, p in r.items() if k == 't' and n in p]
    print(n, 'text parts', len(v), 'mean matched', round(sum(v) / max(1, len(v)), 3))
out['read'] = [i for i in out['agree'] if not i['spacing'] and i['A'] != 'same']
# places where the 1742 film alone reads against the text, well aligned on both sides: a word for a like word that the vocabulary
# knows (ancient / antient), or a word of three letters or more that one side lacks. Most are OCR (dropped words, words of the facing
# page). The places not plainly OCR were picked from the list by hand and read on the page images (mam_sheet.py with a list file).
out['a_only'] = []
for s in DATA['sections']:
    lv = [LEAF[q['printed']] for q in s['pages'] if LEAF.get(q['printed']) is not None]
    if not lv: continue
    winA = [w for lf in A[min(lv):max(lv) + 2] for w in lf]
    for part, h in [('t', s['html'])] + [('n%d' % k, n['html']) for k, n in enumerate(s['notes'])]:
        uw = fold(plain(h)); ops = difflib.SequenceMatcher(None, uw, winA, autojunk=False).get_opcodes()
        for k, (tag, i1, i2, j1, j2) in enumerate(ops):
            if not 0 < k < len(ops) - 1 or ops[k - 1][0] != 'equal' or ops[k + 1][0] != 'equal': continue
            if ops[k - 1][2] - ops[k - 1][1] < 3 or ops[k + 1][2] - ops[k + 1][1] < 3: continue
            t, r = ' '.join(uw[i1:i2]), ' '.join(winA[j1:j2])
            if tag == 'replace' and i2 - i1 == 1 and j2 - j1 == 1 and VOC[r] >= 3 and difflib.SequenceMatcher(None, t, r).ratio() > 0.6: pass
            elif tag == 'delete' and i2 - i1 <= 3 and len(t) >= 3: pass
            elif tag == 'insert' and j2 - j1 <= 3 and len(r.replace(' ', '')) >= 3: pass
            else: continue
            out['a_only'].append({'unit': s['id'], 'part': part, 'text': t, 'read': r, 'by': 'A', 'ctx': ' '.join(uw[max(0, i1 - 6):i2 + 6])})
json.dump(out, open(os.path.join(D, 'qc.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('agreements against the text:', len(out['agree']), collections.Counter(i['by'] for i in out['agree']), 'odd:', len(out['odd']))
print('to read (not spacing; the 1742 film does not read as the text):', len(out['read']), collections.Counter(i['by'] for i in out['read']))
print('the 1742 film alone against the text:', len(out['a_only']))
for it in out['read']: print(' ', it['unit'], it['part'], '|', it['text'], '→', it['read'], '|', it['by'], 'A:', it['A'], '|', it['ctx'])
