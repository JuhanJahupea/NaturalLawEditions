# compare.py [E threshold]: compares the methods with each other and with the project's rows (reference R), at the level of
# pairs (query §, source locus; a section and Barbeyrac's notes to it count as one locus) and of the query text they cover.
# Methods: S shared wording (project step S), T TF-IDF, B BLAST (stock BLAST+, ungapped, identity >= 0.6), P passim (defaults),
# Ps passim (sensitive), E LaBSE (cosine >= threshold, default 0.8). Writes work/rm/compare.json and prints the tables.
import sys, os, json, collections, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load, save, D
ET = float(sys.argv[1]) if len(sys.argv) > 1 else 0.8
Q, SRC, R = load('query.json'), load('sources.json'), load('gold.json')
def loc(s): return s.replace('|notes', '')
def get(name, keep=lambda h: True):
    f = os.path.join(D, name)
    if not os.path.exists(f): return None
    d = json.load(open(f)); return {'hits': [h for h in d['hits'] if keep(h)], 'seconds': d.get('seconds')}
M = {'S': get('hits_S.json'), 'T': get('hits_T.json'), 'B': get('hits_B_ungapped.json', lambda h: h['score'] >= 0.6),
     'P': get('hits_P_default.json'), 'Ps': get('hits_P_sensitive.json'), 'E': get('hits_E.json', lambda h: h['score'] >= ET)}
M = {k: v for k, v in M.items() if v}
FRS = {'PUF34', 'GRO24', 'PDP51', 'BUR47'}
def src(s): return s.split(':')[0]
pairs = {k: {(h['v'], loc(h['s'])) for h in v['hits']} for k, v in M.items()}
ref = collections.defaultdict(list)
for r in R: ref[(r['v'], loc(r['s']))].append(r)
RP = set(ref)
def lab(p):  # the strongest label of the reference rows of a pair
    order = ['verbatim', 'translation', 'close paraphrase', 'citation', 'loose paraphrase', 'shared argument', 'open disagreement', 'commonplace']
    ls = [r['label'] for r in ref[p]]
    return min(ls, key=lambda x: order.index(x) if x in order else 99)
out = {'E_threshold': ET}
# 1. size, speed, overlap with R
print('Method  pairs  in R   R-recall(French)  R-recall(JG)  seconds')
for k, ps in pairs.items():
    fr = {p for p in RP if src(p[1]) in FRS}; jg = {p for p in RP if src(p[1]) == 'JG49'}
    print('%-6s %6d %5d   %5.1f%% of %d    %5.1f%% of %d   %s' % (k, len(ps), len(ps & RP), 100 * len(ps & fr) / len(fr), len(fr), 100 * len(ps & jg) / len(jg), len(jg), M[k]['seconds']))
    out[k] = {'pairs': len(ps), 'inR': len(ps & RP), 'seconds': M[k]['seconds']}
# 2. recall of R by label (French sources; E also Latin)
labels = collections.Counter(lab(p) for p in RP)
print('\nRecall of R pairs by strongest label (all sources)')
print('%-18s %5s ' % ('label', 'n') + ' '.join('%6s' % k for k in pairs) + '   none')
byl = {}
for l, n in labels.most_common():
    ps = [p for p in RP if lab(p) == l]
    row = [sum(1 for p in ps if p in pairs[k]) for k in pairs]
    none = sum(1 for p in ps if not any(p in pairs[k] for k in pairs))
    byl[l] = dict(zip(pairs, row), n=n, none=none)
    print('%-18s %5d ' % (l, n) + ' '.join('%6d' % x for x in row) + '   %4d' % none)
out['by_label'] = byl
# 3. agreement between methods (Jaccard), French sources
print('\nJaccard of pair sets, French sources only')
ks = list(pairs)
frp = {k: {p for p in v if src(p[1]) in FRS} for k, v in pairs.items()}
frp['R'] = {p for p in RP if src(p[1]) in FRS}
ks2 = ks + ['R']
print('      ' + ' '.join('%5s' % k for k in ks2))
jac = {}
for a in ks2:
    row = []
    for b in ks2:
        u = len(frp[a] | frp[b]); row.append(len(frp[a] & frp[b]) / u if u else 0)
    jac[a] = dict(zip(ks2, row)); print('%-5s ' % a + ' '.join('%5.2f' % x for x in row))
out['jaccard'] = jac
# 4. convergence: how many methods find a pair, and whether R has it
mech = [k for k in ('S', 'B', 'P', 'Ps', 'T', 'E') if k in pairs]
U = set().union(*pairs.values()) | RP
conv = collections.Counter(); newp = []
for p in U:
    n = sum(1 for k in mech if p in pairs[k] and k != 'Ps') + (1 if 'Ps' in pairs and p in pairs['Ps'] and p not in pairs.get('P', set()) else 0)
    conv[(n, p in RP)] += 1
    if p not in RP and n >= 2: newp.append(p)
print('\nPairs by number of independent methods that find them (S, B, P, T, E; Ps counted with P)')
for n in range(0, len(mech) + 1):
    a, b = conv[(n, True)], conv[(n, False)]
    if a or b: print('  %d methods: %5d in R, %6d not in R' % (n, a, b))
out['convergence'] = {'%d|%s' % k: v for k, v in conv.items()}
out['new_2plus'] = sorted(newp)
# 5. text covered in the query
def cover(spans_by_v):
    return sum(len(set().union(*[set(range(a, b)) for a, b in sp])) for sp in spans_by_v.values() if sp)
cv = {}
for k, v in M.items():
    d = collections.defaultdict(list)
    for h in v['hits']:
        if k != 'T': d[h['v']].append(h['va'])
    cv[k] = cover(d)
d = collections.defaultdict(list)
for r in R:
    for a, b in r['at']: d[r['v']].append((a, b))
cv['R'] = cover(d)
tot = sum(len(t) for t in Q.values())
print('\nShare of the query text covered by a hit: ' + ', '.join('%s %.1f%%' % (k, 100 * c / tot) for k, c in cv.items() if k != 'T'))
out['coverage'] = {k: c / tot for k, c in cv.items()}
save('compare.json', out)
# 6. pairs not in R that a string method finds (S, B, P, Ps): does R hold the same stretch of Vattel with another source?
ov = collections.Counter(); ex = collections.defaultdict(list)
Rat = collections.defaultdict(list)
for r in R:
    for a, b in r['at']: Rat[r['v']].append((a, b, loc(r['s'])))
for k in ('S', 'B', 'P', 'Ps'):
    if k not in M: continue
    seen = set()
    for h in M[k]['hits']:
        p = (h['v'], loc(h['s']))
        if p in RP or (k, p) in seen: continue
        seen.add((k, p))
        others = {s for a, b, s in Rat[h['v']] if min(b, h['va'][1]) - max(a, h['va'][0]) > 20}
        same_work = {s for s in others if s.split(':')[0] == p[1].split(':')[0]}
        c = 'same stretch, same work, other locus' if same_work else 'same stretch, other work' if others else 'stretch not in R'
        ov[(k, c)] += 1
        if len(ex[c]) < 4: ex[c].append((p, sorted(others)[:2]))
print('\nPairs not in R found by a string method, by what R holds for the same stretch of Vattel')
for k in ('S', 'B', 'P', 'Ps'):
    print('  %-3s ' % k + ', '.join('%s %d' % (c, ov[(k, c)]) for c in ('same stretch, same work, other locus', 'same stretch, other work', 'stretch not in R')))
for c, xs in ex.items(): print('   e.g. %s: %s' % (c, xs[:2]))
out['new_by_stretch'] = {'%s|%s' % k: v for k, v in ov.items()}
save('compare.json', out)
