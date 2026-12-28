# cum_doubt_batch.py places <dir> | items <dir>: the second reading of single places of the Cumberland transcription (J17, 2026-12-24)
# on line crops of the page images (tools/transcription/cum_crops.py), for tools/transcription/DOUBT_CHECK_PROMPT_CUM.md.
#   places: <dir>/places.json, one crop a place: each mark of doubt of editions/cumberland-de-legibus-1672/provenance/open.json
#     ("doubt"), on its copy and, for the Latin, on a second copy (the Berkeley pages on the Michigan copy, the Michigan
#     Prolegomena on the EEBO film); the two Greek glosses the open list doubts (II.24 "ὁ πάνυ", V.13 Plutarch) on both copies;
#     Maxwell's scans 331-332 (pp. 127-128) in upper and lower halves. Then run cum_crops.py on it.
#   items: <dir>/items_<A|B|C>.json from <dir>/crops/crops.json: A the Latin and the Greek, B Maxwell's marks, C the two Maxwell
#     pages against their transcription. Each item names its crops (absolute paths) and the transcription as it stands.
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
ED = 'cumberland-de-legibus-1672'
MARK = re.compile(r'\[(?:[^\]\n]{0,40}\?|\.\.\.|Hebrew|Greek)\]')
strip = lambda s: re.sub(r'^[^<]*>|<[^>]*$', '', re.sub(r'<[^>]+>', '', s))
TR = {v: {p['scan']: p for p in json.load(open(os.path.join(ROOT, 'texts', ED, v + '.json')))['pages']} for v in ('CUM72', 'CUM72M', 'MAX27')}
OPEN = json.load(open(os.path.join(ROOT, 'editions', ED, 'provenance', 'open.json')))
words = lambda s: [w for w in re.findall(r'[A-Za-zſæœ]{6,}', s)][:8]
def line_of(v, s, mark, ctx):
    """the body line of a diplomatic page that holds the mark at the context's place"""
    i = ctx.find(mark); before = ctx[max(0, i - 8):i]
    ls = [l for l in TR[v][s]['body'].split('\n') if mark in l]
    return next((l for l in ls if before.strip()[-5:] in l), ls[0])
mode, d = sys.argv[1], sys.argv[2]
if mode == 'places':
    P = []
    for n, m in enumerate(OPEN['doubt'], 1):
        v, s = m['vol'], m['scan']; pid = 'd%02d_%s_%d' % (n, v, s)
        if v == 'MAX27' and s in (363, 364):    # the top lines of these two pages are worn or torn: the OCR cannot place a line there
            P.append({'id': pid, 'vol': v, 'scan': s, 'box': [0.0, 0.34]}); continue
        if v == 'MAX27':
            P.append({'id': pid, 'vol': v, 'scan': s, 'anchor': strip(MARK.sub(' ', m['context'])), 'before': 2, 'after': 2})
            continue
        ln = strip(MARK.sub(' ', line_of(v, s, m['mark'], m['context'])))
        P.append({'id': pid, 'vol': v, 'scan': s, 'anchor': ln, 'before': 1, 'after': 1})
        # the Michigan copy runs 35 pages after the Berkeley scan (its Prolegomena and Google's leaves); the EEBO film's
        # Prolegomena page is found by words
        if v == 'CUM72': P.append({'id': pid + '_M', 'vol': 'CUM72M', 'pages': [s + 34, s + 36], 'anchor': ln, 'before': 1, 'after': 1})
        else: P.append({'id': pid + '_E', 'vol': 'EEBO', 'find': words(ln + ' ' + m['context']), 'near': 20, 'anchor': ln, 'before': 1, 'after': 1})
    for gid, s, key, after in (('g30', 176, 'ὁ πάνυ', 1), ('g48', 246, 'Ἐξ ὀρθῶν', 2)):
        ls = TR['CUM72'][s]['body'].split('\n'); k = next(i for i, l in enumerate(ls) if key in l); lat = strip(ls[k])
        P.append({'id': '%s_CUM72_%d' % (gid, s), 'vol': 'CUM72', 'scan': s, 'anchor': lat, 'before': 1, 'after': after})
        P.append({'id': '%s_CUM72_%d_M' % (gid, s), 'vol': 'CUM72M', 'pages': [s + 34, s + 36], 'anchor': lat, 'before': 1, 'after': after})
    for s in (331, 332):
        P.append({'id': 'p_MAX27_%d_a' % s, 'vol': 'MAX27', 'scan': s, 'box': [0.0, 0.53]})
        P.append({'id': 'p_MAX27_%d_b' % s, 'vol': 'MAX27', 'scan': s, 'box': [0.47, 1.0]})
    json.dump(P, open(os.path.join(d, 'places.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(P), 'places')
else:
    C = {c['id']: c for c in json.load(open(os.path.join(d, 'crops', 'crops.json')))}
    canon = {}                                  # crops of the same lines of the same page: the first one stands for all
    for c in C.values(): canon.setdefault((c['vol'], c['ocr_page'], tuple(c['box'])), c['id'])
    img = lambda i: os.path.join(os.path.abspath(d), 'crops', canon[(C[i]['vol'], C[i]['ocr_page'], tuple(C[i]['box']))] + '.jpg')
    def excerpt(v, s, ctx, n=220):
        b = TR[v][s]['body']; i = b.find(ctx)
        return b[max(0, i - n):i + len(ctx) + n] if i >= 0 else ctx
    A, B, Cp = [], [], []
    for n, m in enumerate(OPEN['doubt'], 1):
        v, s = m['vol'], m['scan']; pid = 'd%02d_%s_%d' % (n, v, s)
        mk = {'id': 'd%02d' % n, 'mark': m['mark'], 'context': m['context']}
        crops = [img(pid)] + ([img(pid + ('_M' if v == 'CUM72' else '_E'))] if v != 'MAX27' else [])
        if v != 'MAX27': mk['line'] = line_of(v, s, m['mark'], m['context'])
        else: mk['text'] = excerpt(v, s, m['context'])
        X = B if v == 'MAX27' else A
        if X and X[-1]['crops'] == crops: X[-1]['marks'].append(mk); X[-1]['id'] += '+' + mk['id']; continue
        X.append({'id': mk['id'], 'copy': v, 'scan': s, 'page': m['page'], 'crops': crops, 'marks': [mk]})
    for g in OPEN['greek']:
        if g['gloss'] == 'g67': continue        # VII.9 "χῆμα": a misprint of 1672, already confirmed on the scan
        s = 176 if g['gloss'] == 'g30' else 246; pid = '%s_CUM72_%d' % (g['gloss'], s)
        key = 'ὁ πάνυ' if g['gloss'] == 'g30' else 'Ἐξ ὀρθῶν'
        ls = TR['CUM72'][s]['body'].split('\n'); k = next(i for i, l in enumerate(ls) if key in l)
        A.append({'id': g['gloss'], 'copy': 'CUM72', 'scan': s, 'page': TR['CUM72'][s]['page'], 'unit': g['unit'], 'greek': g['text'],
                  'gloss_note': g['note'], 'line': '\n'.join(ls[k:k + 2]), 'crops': [img(pid), img(pid + '_M')]})
    for s in (331, 332):
        Cp.append({'id': 'p%d' % s, 'copy': 'MAX27', 'scan': s, 'page': TR['MAX27'][s]['page'], 'transcription': TR['MAX27'][s]['body'],
                   'crops': [img('p_MAX27_%d_a' % s), img('p_MAX27_%d_b' % s)]})
    for k, X in (('A', A), ('B', B), ('C', Cp)):
        json.dump({'items': X}, open(os.path.join(d, 'items_%s.json' % k), 'w'), ensure_ascii=False, indent=1)
        print(k, len(X), 'items', sum(len(x['crops']) for x in X), 'crops')
