# latin_confidence.py: does the reader's confidence on Latin rows (Vattel x Wolff, Jus gentium and Institutiones) track a
# measured similarity, and is it calibrated against the audit verdicts?
#   sample     all audited rows of the two tables + 300 unaudited match/possible rows, stratified by label (seed SEED)
#   mt_prepare blind batches for the MT reader: Wolff's Latin alone, Vattel's French alone (work/rm/latin/mt_in/)
#   mt_collect the outputs of Claude Haiku 5.5 run on each batch with MT_PROMPT.md: Latin -> French (route 1), French -> Latin
#              (route 3), into work/rm/latin/mt.json
#   luzac      Luzac's French Institutions (Leiden 1772, archive.org institutionsdudr00wolf, OCR): for each Institutiones row
#              the window of its § that best matches the row's `french` (route 2b)
#   measure    overlaps (label_overlap.py's measure; a Latin fold for route 3) and the analysis; writes
#              audit/latin-confidence-<date>.json and prints the tables of the report
import sys, os, json, re, random, time, glob, collections, unicodedata
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'transcription'))
from paths import ROOT, WORK
from label_overlap import fold as ffold, overlap as fr_overlap
import difflib
D = os.path.join(WORK, 'rm', 'latin'); os.makedirs(D, exist_ok=True)
SEED = 20261216; N_UNAUDITED = 300; FLOOR = 25
TABLES = ('wolff-jus-gentium-1749', 'wolff-institutiones-1750')
def jl(p): return json.load(open(p, encoding='utf-8'))
def save(n, x): json.dump(x, open(os.path.join(D, n), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
CMD = sys.argv[1]; ARGS = sys.argv[2:]

def allrows():
    for t in TABLES:
        for r in jl(f'{ROOT}/reuse/vattel-1773__{t}.json')['rows']:
            yield t, r

if CMD == 'sample':
    aud, un = [], collections.defaultdict(list)
    for t, r in allrows():
        if r.get('audit'): aud.append((t, r))
        elif r['status'] in ('match', 'possible'): un[r['label']].append((t, r))
    tot = sum(len(v) for v in un.values())
    # floor of FLOOR per label (all rows if fewer), the rest in proportion to the label's share of the unaudited rows
    alloc = {l: min(len(v), FLOOR) for l, v in un.items()}
    rest = N_UNAUDITED - sum(alloc.values())
    big = {l: len(v) - alloc[l] for l, v in un.items() if len(v) > alloc[l]}
    share = {l: rest * n / sum(big.values()) for l, n in big.items()}
    for l in share: alloc[l] += int(share[l])
    for l in sorted(share, key=lambda l: share[l] - int(share[l]), reverse=True)[:N_UNAUDITED - sum(alloc.values())]: alloc[l] += 1
    rnd = random.Random(SEED); S = []
    for l in sorted(un):
        pool = sorted(un[l], key=lambda x: (x[0], x[1]['id']))
        S += [('sample', t, r) for t, r in rnd.sample(pool, alloc[l])]
    S = [('audited', t, r) for t, r in aud] + S
    out = [{'set': s, 'table': t, 'id': r['id'], 'unit': r['unit'], 'locus': r['locus'], 'step': r.get('step'), 'label': r['label'],
            'labelWas': (r.get('audit') or {}).get('labelWas'), 'confidence': r['confidence'], 'status': r['status'],
            'verdict': (r.get('audit') or {}).get('verdict'), 'passage': r['passage'], 'source': r['source'], 'french': r.get('french', '')} for s, t, r in S]
    save('sample.json', out)
    print(len(aud), 'audited;', sum(alloc.values()), 'sampled of', tot, 'unaudited:', dict(sorted(alloc.items())), '; per label in pool', {l: len(v) for l, v in sorted(un.items())})

if CMD == 'mt_prepare':
    # blind batches: Wolff's Latin alone (la_N.txt) and Vattel's French alone (fr_N.txt), one passage per line, up to 14,000 characters
    S = jl(os.path.join(D, 'sample.json')); M = os.path.join(D, 'mt_in'); os.makedirs(M, exist_ok=True)
    for d, field in (('la', 'source'), ('fr', 'passage')):
        B, cur, size = [], [], 0
        for x in S:
            t = ' '.join(x[field].split())
            if cur and size + len(t) > 14000: B.append(cur); cur, size = [], 0
            cur.append((f"{x['table'][:9]}:{x['id']}", t)); size += len(t)
        B.append(cur)
        for i, b in enumerate(B): open(os.path.join(M, f'{d}_{i}.txt'), 'w').write('\n'.join(f'{k}\t{t}' for k, t in b) + '\n')
        print(d, len(B), 'batches')

if CMD == 'mt_collect':
    # the readers' outputs (MT_PROMPT.md) into mt.json, keyed <table>:<id>:la-fr and <table>:<id>:fr-la
    S = jl(os.path.join(D, 'sample.json')); short = {f"{x['table'][:9]}:{x['id']}": f"{x['table']}:{x['id']}" for x in S}
    MT = {}
    for d, key in (('la', 'la-fr'), ('fr', 'fr-la')):
        for f in sorted(glob.glob(os.path.join(D, 'mt_in', f'out_{d}_*.json'))):
            for it in jl(f)['items']: MT[f"{short[it['id']]}:{key}"] = {'out': it['translation'], 'batch': os.path.basename(f)}
    missing = [k for x in S for k in (f"{x['table']}:{x['id']}:la-fr", f"{x['table']}:{x['id']}:fr-la") if k not in MT]
    json.dump(MT, open(os.path.join(D, 'mt.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(MT), 'translations;', len(missing), 'missing', missing[:10])

def roman(s):
    v = {'M': 1000, 'D': 500, 'C': 100, 'L': 50, 'X': 10, 'V': 5, 'I': 1}; n = 0
    for a, b in zip(s, s[1:] + ' '): n += -v[a] if b != ' ' and v[b] > v[a] else v[a]
    return n
def luzac_heads(t):
    """§ headings of the OCR (§. MLXXXIX., often read as g. or $.), kept where their numbers rise (longest increasing run)."""
    import bisect
    H = [(m.start(), roman(m.group(2))) for m in re.finditer(r'(?<![(\w])([§g$S8%&])\.\s*([MDCLXVI]{1,9})\s*\.', t)]
    H = [h for h in H if 1 <= h[1] <= 1229]
    tails, idx, prev = [], [], [None] * len(H)
    for i, h in enumerate(H):
        k = bisect.bisect_left(tails, h[1])
        if k == len(tails): tails.append(h[1]); idx.append(i)
        else: tails[k] = h[1]; idx[k] = i
        prev[i] = idx[k - 1] if k > 0 else None
    out = []; i = idx[-1]
    while i is not None: out.append(H[i]); i = prev[i]
    return out[::-1]
def sfold(s): return [w.replace('f', 's') for w in ffold(s)]   # OCR of the long s: f and s as one letter, on both sides
def seq(A, B):
    if not A or not B: return 0.0
    m = difflib.SequenceMatcher(None, A, B, autojunk=False)
    return sum(x.size for x in m.get_matching_blocks()) / min(len(A), len(B))

if CMD == 'luzac':
    t = open(os.path.join(D, 'luzac1772_djvu.txt'), encoding='utf-8').read()
    t = re.sub(r'-\s*\n\s*', '', t)   # words broken at the line end
    H = luzac_heads(t); nums = [h[1] for h in H]
    S = jl(os.path.join(D, 'sample.json')); out = {}
    for x in S:
        if x['table'] != 'wolff-institutiones-1750': continue
        n = int(re.search(r'\d+', x['locus']).group())
        a = max([h for h in H if h[1] <= n] or [H[0]])
        b = min([h for h in H if h[1] > n] or [(len(t), 9999)])
        span = t[a[0]:b[0]]
        words = re.findall(r'\S+', span); W = sfold(span)
        F = sfold(x['french']); L = len(F)
        if not W or not F: continue
        best = (0, 0)
        for i in range(0, max(1, len(W) - L + 1)):
            s = seq(W[i:i + L], F)
            if s > best[0]: best = (s, i)
        win = ' '.join(W[best[1]:best[1] + L])
        out[f"{x['table']}:{x['id']}"] = {'paragraphs': [a[1], b[1]], 'spanWords': len(W), 'matchFrench': round(best[0], 3), 'window': win}
    save('luzac.json', out)
    print(len(out), 'Institutiones rows; § headings found', len(H), '; span width (§§) median', sorted(v['paragraphs'][1] - v['paragraphs'][0] for v in out.values())[len(out) // 2],
          '; match to french median', sorted(v['matchFrench'] for v in out.values())[len(out) // 2])

LREP = {'j': 'i', 'v': 'u', 'æ': 'e', 'œ': 'e', 'ſ': 's'}
def lfold(s):
    """Latin: accents off, lower case, j/i, v/u, ae/e, oe/e, & as et."""
    s = unicodedata.normalize('NFD', s.replace('&', ' et ')); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()
    s = ''.join(LREP.get(c, c) for c in s).replace('ae', 'e').replace('oe', 'e')
    return re.findall(r'[a-z]+', s)
def auc(y, s):
    """Mann-Whitney AUC, ties counted one half."""
    pos = [v for v, t in zip(s, y) if t]; neg = [v for v, t in zip(s, y) if not t]
    if not pos or not neg: return None
    g = sum((p > q) + 0.5 * (p == q) for p in pos for q in neg)
    return g / (len(pos) * len(neg))
def spearman(a, b):
    from scipy.stats import spearmanr
    if len(a) < 5: return None
    r = spearmanr(a, b).statistic
    return None if r != r else r
def boot(f, idx, n=2000, seed=SEED):
    rnd = random.Random(seed); vals = []
    for _ in range(n):
        v = f([idx[rnd.randrange(len(idx))] for _ in idx])
        if v is not None: vals.append(v)
    vals.sort()
    return (round(vals[int(0.025 * len(vals))], 3), round(vals[int(0.975 * len(vals)) - 1], 3)) if vals else None
def med(v): v = sorted(v); return None if not v else (v[len(v) // 2] if len(v) % 2 else (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2)

ROUTES = ['r1_mt', 'r2a_french', 'r2b_luzac', 'r3_mt_latin', 'r13_min', 'r13_mean']
if CMD == 'measure':
    date = ARGS[0]
    S = jl(os.path.join(D, 'sample.json')); MT = jl(os.path.join(D, 'mt.json')); LZ = jl(os.path.join(D, 'luzac.json'))
    rows = []
    for x in S:
        k = f"{x['table']}:{x['id']}"
        fr = MT[k + ':la-fr']['out']; la = MT[k + ':fr-la']['out']
        r1 = fr_overlap(x['passage'], fr)[0]; r2a = fr_overlap(x['passage'], x['french'])[0] if x['french'] else None
        lz = LZ.get(k); r2b = round(seq(sfold(x['passage']), lz['window'].split()), 3) if lz and lz['matchFrench'] >= 0.3 else None
        r3 = round(seq(lfold(la), lfold(x['source'])), 3)
        rows.append(dict(x, mt_fr=fr, mt_la=la, luzac=(lz or {}).get('window') if r2b is not None else None, luzac_paragraphs=(lz or {}).get('paragraphs'),
                         r1_mt=r1, r2a_french=r2a, r2b_luzac=r2b, r3_mt_latin=r3, r13_min=min(r1, r3), r13_mean=round((r1 + r3) / 2, 3)))
    rid = list(range(len(rows)))
    res = {'n': len(rows), 'nAudited': sum(1 for r in rows if r['set'] == 'audited'), 'nSample': sum(1 for r in rows if r['set'] == 'sample')}
    # medians per route and label
    labels = [l for l, _ in collections.Counter(r['label'] for r in rows).most_common()]
    res['medians'] = {}
    for route in ROUTES:
        res['medians'][route] = {}
        for l in labels + ['all']:
            v = [r[route] for r in rows if (l == 'all' or r['label'] == l) and r[route] is not None]
            ii = list(range(len(v)))
            res['medians'][route][l] = {'n': len(v), 'median': round(med(v), 3) if v else None, 'ci': boot(lambda s: med([v[i] for i in s]), ii, 1000) if len(v) > 4 else None}
    # Spearman of confidence with each route
    res['spearman'] = {}
    for route in ROUTES:
        res['spearman'][route] = {}
        for l in labels + ['all']:
            ii = [i for i in rid if (l == 'all' or rows[i]['label'] == l) and rows[i][route] is not None]
            f = lambda s: spearman([rows[i]['confidence'] for i in s], [rows[i][route] for i in s])
            res['spearman'][route][l] = {'n': len(ii), 'rho': round(f(ii), 3) if f(ii) is not None else None, 'ci': boot(f, ii, 1000) if len(ii) > 9 else None}
    res['routeAgreement'] = {'r1_vs_r3': round(spearman([r['r1_mt'] for r in rows], [r['r3_mt_latin'] for r in rows]), 3),
                             'r1_vs_r2a': round(spearman([r['r1_mt'] for r in rows if r['r2a_french'] is not None], [r['r2a_french'] for r in rows if r['r2a_french'] is not None]), 3),
                             'r2a_vs_r2b': round(spearman([r['r2a_french'] for r in rows if r['r2b_luzac'] is not None], [r['r2b_luzac'] for r in rows if r['r2b_luzac'] is not None]), 3)}
    # AUC on audited rows: right against weak + wrong
    def aucs(sel, tag):
        A = [i for i in rid if rows[i]['set'] == 'audited' and sel(rows[i])]
        out = {'n': len(A), 'right': sum(1 for i in A if rows[i]['verdict'] == 'right')}
        for m in ['confidence'] + ROUTES:
            ii = [i for i in A if rows[i][m] is not None]
            f = lambda s: auc([rows[i]['verdict'] == 'right' for i in s], [rows[i][m] for i in s])
            out[m] = {'n': len(ii), 'auc': round(f(ii), 3) if f(ii) is not None else None, 'ci': boot(f, ii, 2000)}
        res['auc_' + tag] = out
    aucs(lambda r: True, 'all')
    aucs(lambda r: r['step'] in ('3b', 'P', 'F'), 'readingPasses')
    aucs(lambda r: r['label'] in ('translation', 'close paraphrase', 'loose paraphrase'), 'wordLabels')
    # does overlap add to confidence? logistic regression, likelihood ratio and cross-validated AUC
    import numpy as np
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedKFold
    from scipy.stats import chi2
    A = [r for r in rows if r['set'] == 'audited']
    def ll(X, y):
        m = LogisticRegression(penalty=None, max_iter=1000).fit(X, y); p = m.predict_proba(X)[:, 1]
        return float(np.sum(y * np.log(p) + (1 - y) * np.log(1 - p)))
    def cvauc(X, y, reps=20):
        v = []
        for k in range(reps):
            pr = np.zeros(len(y))
            for tr, te in StratifiedKFold(5, shuffle=True, random_state=SEED + k).split(X, y):
                pr[te] = LogisticRegression(penalty=None, max_iter=1000).fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
            v.append(auc(list(y), list(pr)))
        return round(float(np.mean(v)), 3)
    res['addsToConfidence'] = {}
    for m in ('r1_mt', 'r3_mt_latin', 'r13_mean', 'r2a_french'):
        B = [r for r in A if r[m] is not None]; y = np.array([r['verdict'] == 'right' for r in B], int)
        c = np.array([[r['confidence']] for r in B]); X = np.array([[r['confidence'], r[m]] for r in B])
        lr = 2 * (ll(X, y) - ll(c, y))
        res['addsToConfidence'][m] = {'n': len(B), 'lr': round(lr, 2), 'p': float('%.3g' % chi2.sf(lr, 1)),
                                      'confidenceOnly_cvAUC': cvauc(c, y), 'both_cvAUC': cvauc(X, y), 'overlapOnly_cvAUC': cvauc(X[:, 1:], y)}
    # calibration: share right by confidence band
    bands = [(0, 0.45), (0.45, 0.55), (0.55, 0.7), (0.7, 0.8), (0.8, 1.0)]
    res['calibration'] = [{'band': '%.2f-%.2f' % (lo, hi if hi < 1 else 0.95), 'n': len(v), 'meanConfidence': round(sum(r['confidence'] for r in v) / len(v), 3) if v else None,
                           'shareRight': round(sum(r['verdict'] == 'right' for r in v) / len(v), 3) if v else None}
                          for lo, hi in bands for v in [[r for r in A if lo <= r['confidence'] < hi + (1e-9 if hi == 1.0 else 0)]]]
    # high confidence, low overlap by both MT routes
    q1 = sorted(r['r1_mt'] for r in rows)[len(rows) // 4]; q3 = sorted(r['r3_mt_latin'] for r in rows)[len(rows) // 4]
    res['lowOverlapCut'] = {'r1_mt': q1, 'r3_mt_latin': q3, 'confidence': 0.75}
    for r in rows: r['flagHighConfLowOverlap'] = r['confidence'] >= 0.75 and r['r1_mt'] <= q1 and r['r3_mt_latin'] <= q3
    res['flagged'] = collections.Counter(r['label'] for r in rows if r['flagHighConfLowOverlap'])
    res['flaggedVerdicts'] = collections.Counter(r['verdict'] or 'unaudited' for r in rows if r['flagHighConfLowOverlap'])
    out = {'format': 'nle-audit/1', 'date': date, 'kind': 'latin-confidence', 'edition': 'vattel-1773', 'tables': list(TABLES),
           'description': ("Does the reader's confidence on Latin rows (Vattel x Wolff's Jus gentium and Institutiones) track a measured overlap, and is it "
                           "calibrated against the audit verdicts? Sample: every audited row and %d unaudited match or possible rows, stratified by label "
                           "(seed %d). Overlap: tools/transcription/label_overlap.py's measure (share of the shorter passage's words found in the same order in "
                           "the other). Route 1: Vattel against a blind machine translation of Wolff's Latin into French (Claude Haiku 5.5, claude-haiku-5-5, tools/reuse_methods/MT_PROMPT.md; it saw only the Latin passages). Route 2a: against the row's `french` (a model "
                           "reader's rendering). Route 2b: against Luzac's French Institutions (Leiden 1772, archive.org institutionsdudr00wolf, OCR; f and s "
                           "folded as one letter), the window of the § that best matches `french`, where it matches at 0.3 or more. Route 3: the same "
                           "system's blind Latin of Vattel's passage against Wolff's Latin, with j/i, v/u, ae/e, oe/e and &/et folded. tools/reuse_methods/latin_confidence.py.") % (N_UNAUDITED, SEED),
           'mt': {'system': 'Claude Haiku 5.5 (claude-haiku-5-5) as a blind translator: one language per batch, no pair in view', 'prompt': 'tools/reuse_methods/MT_PROMPT.md', 'date': date,
                  'tried': 'Opus-MT tc-big-itc-itc and MADLAD-400 3B copied or invented text on Wolff\'s Latin; Google Translate (web endpoint) refused further requests (HTTP 429) after a few batches'},
           'seed': SEED, 'results': res,
           'rows': [{k: r[k] for k in ('set', 'table', 'id', 'unit', 'locus', 'step', 'label', 'labelWas', 'confidence', 'status', 'verdict', 'passage', 'source', 'french',
                                       'mt_fr', 'mt_la', 'luzac_paragraphs', 'luzac') + tuple(ROUTES) + ('flagHighConfLowOverlap',)} for r in rows]}
    with open(f'{ROOT}/audit/latin-confidence-{date}.json', 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
    print(json.dumps(res, ensure_ascii=False, indent=1))
