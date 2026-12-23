# QC of Jones's text of Kames's Elements of Criticism (1785) against the OCR of the two 1785 copies on archive.org (the ECCO film
# and the Bayerische Staatsbibliothek copy) and the keyed text of the first edition (ECCO-TCP K035616.001-.003, 1762).
# Usage: python3 -I tools/transcription/kec_qc.py work/kames_criticism
# Each unit (its text, then each note) is aligned word by word with the OCR of the leaves its pages stand on, in each copy (long s
# and f folded: the OCR reads one for the other). Writes work/kames_criticism/qc.json: per unit the share of its words matched in
# each witness; "agree": the places where the two 1785 copies read the same one or two words against Jones's text, with the 1762
# reading where the unit stands in 1762; "agree62": the places where the ECCO copy and 1762 read the same against the text.
import collections, difflib, html, json, os, re, sys

D = sys.argv[1]
DATA = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
LEAF = json.load(open(os.path.join(D, 'leaves.json')))
COPIES = {'KEC85A': {'ecco': 'bim_eighteenth-century_elements-of-criticism-t_home-henry-lord-kames_1785_1', 'bsb': '10574056bsb'},
          'KEC85B': {'ecco': 'bim_eighteenth-century_elements-of-criticism-t_home-henry-lord-kames_1785_2', 'bsb': '10574057bsb'}}


def fold(t):
    return t.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'").replace('ﬅ', 'st').replace('ﬁ', 'fi')


def words(t): return re.findall(r"[a-z]+", fold(t))


def fs(w): return w.replace('s', 'f')


def plain(h):
    h = re.sub(r'<span class="pb"[^>]*>[^<]*</span>', '', h)
    return html.unescape(re.sub(r'<[^>]+>', ' ', h))


def leaves(item):
    x = open(os.path.join(D, 'ia', item + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = []
    for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
        t = html.unescape(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p)))
        t = re.sub(r'(\w)[-¬—]\s+(\w)', r'\1\2', t)
        out.append([fs(w) for w in words(t)])
    return out


OCR = {v: {c: leaves(it) for c, it in cp.items()} for v, cp in COPIES.items()}


def tcp():
    W = []
    for k in ('001', '002', '003'):
        x = open(os.path.join(D, 'tcp', 'K035616.%s.xml' % k), encoding='utf-8').read()
        x = x[x.find('<text'):]
        x = re.sub(r'<g ref="char:EOLhyphen"/>\s*', '', x)
        x = re.sub(r'<[^>]+>', ' ', x)
        W += [fs(w) for w in words(html.unescape(x))]
    return W


A = tcp()
IA = collections.defaultdict(list)
for i in range(len(A) - 4): IA[tuple(A[i:i + 5])].append(i)


def window(vol, cp, pages):
    lf = LEAF[vol][cp]
    ls = [lf.get(p['printed']) for p in pages if lf.get(p['printed']) is not None]
    if not ls: return []
    a, b = min(ls) - 1, max(ls) + 2
    W = []
    for k in range(max(0, a), min(len(OCR[vol][cp]), b + 1)): W += OCR[vol][cp][k]
    return W


def in1762(uw):
    hits = collections.Counter()
    for i in range(len(uw) - 4):
        for j in IA.get(tuple(uw[i:i + 5]), [])[:3]: hits[(j - i) // 300] += 1
    if not hits: return None, 0
    k = hits.most_common(1)[0][0]; s0 = max(0, k * 300 - 600)
    win = A[s0:s0 + len(uw) + 1200]
    sm = difflib.SequenceMatcher(None, uw, win, autojunk=False)
    got = sum(b.size for b in sm.get_matching_blocks())
    return win, got / max(1, len(uw))


def diffs(uw, W):
    sm = difflib.SequenceMatcher(None, uw, W, autojunk=False)
    got = sum(b.size for b in sm.get_matching_blocks() if b.size >= 3)
    d = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ('replace', 'delete', 'insert') and i2 - i1 <= 2 and j2 - j1 <= 2:
            d[(i1, i2)] = tuple(W[j1:j2])
    return d, got / max(1, len(uw))


out = {'units': {}, 'agree': [], 'agree62': []}
for s in DATA['sections']:
    vol = s['pages'][0]['vol'] if s['pages'] else None
    if vol is None: continue
    rec = {}
    parts = [('t', s['html'])] + [('n%d' % i, n['html']) for i, n in enumerate(s['notes'])]
    W = {cp: window(vol, cp, s['pages']) for cp in ('ecco', 'bsb')}
    for part, h in parts:
        raw = words(plain(h)); uw = [fs(w) for w in raw]
        if len(uw) < 4: continue
        de, se = diffs(uw, W['ecco']); db, sb = diffs(uw, W['bsb'])
        if part == 't': rec = {'ecco': round(se, 3), 'bsb': round(sb, 3)}
        win, s62 = in1762(uw) if len(uw) >= 8 else (None, 0)
        if part == 't': rec['1762'] = round(s62, 3)
        d62 = diffs(uw, win)[0] if win and s62 > 0.5 else None
        if d62 is not None:
            for k, v in de.items():
                if k in d62 and d62[k] == v and not (k in db and db[k] == v):
                    i1, i2 = k
                    out['agree62'].append({'unit': s['id'], 'part': part, 'text': ' '.join(raw[i1:i2]), 'ocr': ' '.join(v),
                                           'bsb': ' '.join(db[k]) if k in db else '=', 'ctx': ' '.join(raw[max(0, i1 - 6):i2 + 6])})
        for k, v in de.items():
            if k in db and db[k] == v:
                i1, i2 = k
                item = {'unit': s['id'], 'part': part, 'text': ' '.join(raw[i1:i2]), 'ocr': ' '.join(v),
                        'ctx': ' '.join(raw[max(0, i1 - 6):i2 + 6]), 'score': [round(se, 2), round(sb, 2)]}
                if d62 is not None:
                    item['1762'] = ' '.join(d62[k]) if k in d62 else '=' + ' '.join(uw[i1:i2])
                out['agree'].append(item)
    out['units'][s['id']] = rec
json.dump(out, open(os.path.join(D, 'qc.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
U = [v for v in out['units'].values() if v]
for k in ('ecco', 'bsb', '1762'):
    xs = [v[k] for v in U]
    print(k, 'mean share of words matched', round(sum(xs) / len(xs), 3), 'units under 0.8:', sum(1 for x in xs if x < 0.8))
print('both copies agree against the text:', len(out['agree']), collections.Counter(i['part'][0] for i in out['agree']))
print('the ECCO copy and 1762 agree against the text (the BSB copy not):', len(out['agree62']))
