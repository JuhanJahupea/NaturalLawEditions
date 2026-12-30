# fil_reuse.py find | write <date>: shared wording between Filmer's Patriarcha (1680) and his other tracts as printed in 1679
# (texts/filmer-tracts-1679/FT79.json, from EEBO-TCP A41303): runs of eight words or more in the same order, found on word
# 5-grams (spelling folded: long s, u/v, i/j, case), the runs joined across gaps of two words or fewer.
#   find: work/filmer/reuse/runs.json and, for the reader, work/filmer/reuse/in/rNNN.txt (LEAN_REUSE_PROMPT_FIL.md, Claude Sonnet):
#     each run with Filmer's two passages and their contexts; the reader labels each (verbatim, close paraphrase, phrase).
#   write <date>: the runs the reader kept -> editions/filmer-patriarcha-1680/passes/filmer-tracts-1679.json.
import collections, glob, html, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = 'filmer-patriarcha-1680'; TID = 'filmer-tracts-1679'; D = os.path.join(ROOT, 'work', 'filmer', 'reuse')
mode = sys.argv[1]
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8')); U = {u['id']: u for u in T['units']}
F = json.load(open(os.path.join(ROOT, 'texts', TID, 'FT79.json'), encoding='utf-8'))['pages']
TRACT = {'F': 'The Free-holders Grand Inquest', 'O': 'Observations upon Aristotles Politiques', 'H': 'Observations concerning the Originall of Government',
         'A': 'The Anarchy of a Limited or Mixed Monarchy'}
IA = 'bim_early-english-books-1641-1700_the-free-holders-grand-i_filmer-sir-robert_1679'


def fold(w): return w.lower().replace('ſ', 's').replace('v', 'u').replace('j', 'i')


def words(t):
    return [(fold(m.group()), m.start(), m.end()) for m in re.finditer(r"[A-Za-zſ]+", t)]


# the tracts as one stream of words, each with its page record
FW = []
for p in F:
    if p.get('kind') not in ('text', None) and not p.get('body'): continue
    t = html.unescape(re.sub(r'<[^>]+>', '', p.get('body') or ''))
    for w, a, b in words(t): FW.append((w, p['id'], t, a, b))
idx = collections.defaultdict(list)
for i in range(len(FW) - 4): idx[tuple(x[0] for x in FW[i:i + 5])].append(i)

if mode == 'find':
    os.makedirs(os.path.join(D, 'in'), exist_ok=True); os.makedirs(os.path.join(D, 'out'), exist_ok=True)
    runs = []
    for u in T['units']:
        if u['div'] not in ('I', 'II', 'III', 'Let'): continue
        W = words(u['text']); hits = {}
        for i in range(len(W) - 4):
            g = tuple(x[0] for x in W[i:i + 5])
            if g in idx and len(idx[g]) <= 3: hits[i] = idx[g]
        # chains: base i, tract j with i+1 -> j+1
        used = set()
        for i in sorted(hits):
            for j in hits[i]:
                if (i, j) in used: continue
                a, b = i, j; end_i, end_j = i + 4, j + 4
                while True:
                    nxt = [(a2, b2) for a2 in range(end_i - 3, end_i + 4) for b2 in hits.get(a2, []) if 0 <= b2 - j - (a2 - i) <= 2 and a2 > a]
                    if not nxt: break
                    a, b = max(nxt); used.add((a, b)); end_i, end_j = a + 4, b + 4
                n = end_i - i + 1
                if n < 8: continue
                runs.append({'unit': u['id'], 'at': [W[i][1], W[end_i][2]], 'pages': sorted({FW[k][1] for k in range(j, end_j + 1)}, key=lambda x: [p['id'] for p in F].index(x)),
                             'tract': [j, end_j], 'words': n})
    # one run per stretch of the base: keep the longest
    runs.sort(key=lambda r: (r['unit'], r['at'][0], -r['words'])); keep = []
    for r in runs:
        if keep and keep[-1]['unit'] == r['unit'] and r['at'][0] < keep[-1]['at'][1]:
            if r['words'] > keep[-1]['words']: keep[-1] = r
            continue
        keep.append(r)
    # runs of one passage broken by a spelling or a changed word: joined where both gaps are short (60 characters of the base,
    # 15 words of the tract)
    joined = []
    for r in keep:
        q = joined[-1] if joined else None
        if q and q['unit'] == r['unit'] and 0 <= r['at'][0] - q['at'][1] <= 60 and 0 <= r['tract'][0] - q['tract'][1] <= 15:
            q['at'][1] = r['at'][1]; q['tract'][1] = r['tract'][1]; q['words'] += r['words']
            q['pages'] = sorted(set(q['pages']) | set(r['pages']), key=lambda x: [p['id'] for p in F].index(x)); continue
        joined.append(r)
    keep = joined
    for k, r in enumerate(keep):
        r['id'] = 'r%d' % (k + 1); t = U[r['unit']]['text']
        r['passage'] = t[r['at'][0]:r['at'][1]]
        j0, j1 = r['tract']
        src = ''; 
        for k2 in range(j0, j1 + 1):
            w, pid, tt, a, b = FW[k2]
            if k2 == j0: src = tt[a:b]; last = (pid, b)
            else: src += (tt[last[1]:a] if pid == last[0] else ' ') + tt[a:b]; last = (pid, b)
        r['source'] = src
        r['before'] = t[max(0, r['at'][0] - 200):r['at'][0]]; r['after'] = t[r['at'][1]:r['at'][1] + 200]
        w, pid, tt, a, b = FW[j0]; r['sbefore'] = tt[max(0, a - 200):a]
        w, pid, tt, a, b = FW[j1]; r['safter'] = tt[b:b + 200]
    json.dump(keep, open(os.path.join(D, 'runs.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    B = [keep[i:i + 30] for i in range(0, len(keep), 30)]
    for k, part in enumerate(B):
        txt = ['RUN %s | Patriarcha %s | %s, 1679 %s | %d words\nPATRIARCHA: ...%s[[%s]]%s...\nTRACT: ...%s[[%s]]%s...\n' % (
            r['id'], r['unit'], TRACT[r['pages'][0][0]], ', '.join(r['pages']), r['words'], r['before'], r['passage'], r['after'], r['sbefore'], r['source'], r['safter'])
            for r in part]
        open(os.path.join(D, 'in', 'r%03d.txt' % k), 'w', encoding='utf-8').write('\n'.join(txt))
    print(len(keep), 'runs', collections.Counter(r['pages'][0][0] for r in keep), collections.Counter(r['unit'] for r in keep).most_common(12), len(B), 'batches')

elif mode == 'write':
    DATE = sys.argv[2]; R = {r['id']: r for r in json.load(open(os.path.join(D, 'runs.json'), encoding='utf-8'))}
    got = {x['id']: x for f in sorted(glob.glob(os.path.join(D, 'out', 'r*.json'))) for x in json.load(open(f, encoding='utf-8')).get('runs', [])}
    rows = []; st = collections.Counter()
    for rid, r in R.items():
        x = got.get(rid)
        if not x or x.get('label') in (None, 'phrase', 'noise'): st['dropped' if x else 'unread'] += 1; continue
        pg = r['pages'][0]; rec = next(p for p in F if p['id'] == pg)
        rows.append({'id': 9000 + len(rows), 'unit': r['unit'], 'at': [['t', r['at'][0], r['at'][1]]], 'family': 'F',
                     'work': 'Filmer, %s (1679)' % TRACT[pg[0]], 'locus': '%s, p. %s' % (TRACT[pg[0]], rec['page']), 'page': 'FT79.' + pg,
                     'inNote': False, 'label': x['label'], 'confidence': x.get('confidence', 0.8), 'status': 'match' if x.get('confidence', 0.8) >= 0.5 else 'possible',
                     'step': 'S', 'passage': r['passage'], 'source': r['source'], 'reason': x.get('reason', '%d words shared in a run.' % r['words']),
                     'links': [['1679 p. %s' % rec['page'], 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA, rec['scan'])]],
                     'review': {'step': 'K', 'verdict': 'keep', 'confidence': x.get('confidence', 0.8), 'reason': x.get('reason', ''), 'date': DATE}})
        st[x['label']] += 1
    P = {'table': {'pass': 'editions/%s/passes/%s.json' % (ED, TID),
                   'steps': {'S': 'Shared wording: word 5-grams with spelling folded, runs of eight words or more (tools/transcription/fil_reuse.py); each run read by Claude Sonnet (keep as verbatim or close paraphrase, or drop as a phrase)'},
                   'description': "Passages of Patriarcha that Filmer's other tracts repeat, as printed in 1679 (texts/filmer-tracts-1679). The tracts were printed in Filmer's lifetime (1648-1653); Patriarcha was written earlier and printed in 1680. status match: confidence >= 0.5.",
                   'sourceLabel': 'other tract (1679)', 'direction': 'derivative'}, 'rows': rows}
    os.makedirs(os.path.join(ROOT, 'editions', ED, 'passes'), exist_ok=True)
    json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', TID + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(dict(st))
