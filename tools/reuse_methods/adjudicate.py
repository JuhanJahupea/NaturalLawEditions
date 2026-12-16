# adjudicate.py prepare [E threshold] | score: a blind third reading of pairs on which the instruments disagree.
# prepare: samples (seed 7) pairs from these groups, shuffles them into three batches (work/rm/adj/in_<n>.txt, ADJUDICATE_PROMPT.md):
#   new2   pairs not in the project's rows (R) that two or more methods find: all;
#   newS   pairs not in R found by S, B or passim with defaults (one method): all;
#   newPs  pairs not in R found only by passim, sensitive: 15;   newT  only TF-IDF: 10;
#   newEf  only LaBSE, French source: 12;   newEl  only LaBSE, Latin (Wolff): 12;
#   R0     pairs in R that no method finds: 15;   RE  pairs in R with Wolff that LaBSE finds: 6 (a control).
# score: verdicts per group (work/rm/adj/out_<n>.json).
import sys, os, json, random, collections, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'transcription'))
from common import load, save, D
from merge_find import find
A = os.path.join(D, 'adj'); os.makedirs(A, exist_ok=True)
Q, SRC, R = load('query.json'), load('sources.json'), load('gold.json')
def loc(s): return s.replace('|notes', '')
TAG = os.environ.get('ADJ', 'a')
if sys.argv[1] == 'prepare':
    ET = float(sys.argv[2]) if len(sys.argv) > 2 else 0.8
    def get(name, keep=lambda h: True):
        f = os.path.join(D, name)
        return [h for h in json.load(open(f))['hits'] if keep(h)] if os.path.exists(f) else []
    H = {'S': get('hits_S.json'), 'T': get('hits_T.json'), 'B': get('hits_B_ungapped.json', lambda h: h['score'] >= 0.6),
         'P': get('hits_P_default.json'), 'Ps': get('hits_P_sensitive.json'), 'E': get('hits_E.json', lambda h: h['score'] >= ET)}
    best = collections.defaultdict(dict)   # pair -> method -> hit with the highest score
    for k, hs in H.items():
        for h in hs:
            p = (h['v'], loc(h['s']))
            if k not in best[p] or h['score'] > best[p][k]['score']: best[p][k] = h
    RP = collections.defaultdict(list)
    for r in R: RP[(r['v'], loc(r['s']))].append(r)
    def n_methods(ms): return len({('P' if m == 'Ps' else m) for m in ms})
    groups = collections.defaultdict(list)
    for p, ms in best.items():
        if p in RP: continue
        if n_methods(ms) >= 2: groups['new2'].append(p)
        elif set(ms) & {'S', 'B', 'P'}: groups['newS'].append(p)
        elif set(ms) == {'Ps'}: groups['newPs'].append(p)
        elif set(ms) == {'T'}: groups['newT'].append(p)
        elif set(ms) == {'E'}: groups['newEl' if p[1].startswith('JG49') else 'newEf'].append(p)
    done = set()
    if TAG != 'a' and os.path.exists(os.path.join(A, 'items_a.json')):   # a later round skips pairs already judged
        done = {(it['v'], loc(it['s'])) for it in load('adj/items_a.json')}
        for g in groups: groups[g] = [p for p in groups[g] if p not in done]
    for p in RP:
        ms = best.get(p, {})
        if p in done: continue
        if not ms: groups['R0'].append(p)
        elif p[1].startswith('JG49') and 'E' in ms: groups['RE'].append(p)
    random.seed(7)
    N = {'new2': 99, 'newS': 99, 'newPs': 15, 'newT': 10, 'newEf': 12, 'newEl': 12, 'R0': 15, 'RE': 6}
    items = []
    for g, n in N.items():
        ps = sorted(groups[g]); random.shuffle(ps)
        for p in ps[:n]:
            ms = best.get(p, {})
            h = max(ms.values(), key=lambda x: (('sa' in x), x['score'])) if ms else None
            if h is None:
                r = RP[p][0]; va = r['at'][0] if r['at'] else [0, 0]
                seg = [k for k in SRC if loc(k) == p[1]]; s = seg[0]
                for k in seg:
                    f = find(SRC[k]['text'], r['source']) if r['source'] else None
                    if f: s = k; break
                sa = f[:2] if r['source'] and f else None
            else: va, s, sa = h['va'], h['s'], h.get('sa')
            items.append({'group': g, 'v': p[0], 's': s, 'va': va, 'sa': sa, 'methods': sorted(ms), 'inR': p in RP})
    print({g: (len(groups[g]), min(N[g], len(groups[g]))) for g in N})
    random.shuffle(items)
    for i, it in enumerate(items): it['id'] = '%s%03d' % (TAG.upper(), i)
    save('adj/items_%s.json' % TAG, items)
    def window(t, sp, w=1400):
        if len(t) <= 2 * w + 400 or not sp: return t[:2 * w + 400] + (' [...]' if len(t) > 2 * w + 400 else '')
        a, b = max(0, sp[0] - w), min(len(t), sp[1] + w)
        return ('[...] ' if a else '') + t[a:b] + (' [...]' if b < len(t) else '')
    NAME = {'PUF34': "Pufendorf, Droit de la nature et des gens (Barbeyrac 1734)", 'GRO24': 'Grotius, Droit de la guerre et de la paix (Barbeyrac 1724)',
            'PDP51': 'Burlamaqui, Principes du droit politique (1751)', 'BUR47': 'Burlamaqui, Principes du droit naturel (1747)', 'JG49': 'Wolff, Jus gentium (1749)'}
    NB = 3 if len(items) > 40 else 1
    for b in range(NB):
        out = []
        for it in items[b::NB]:
            src = it['s'].split(':')[0]
            out.append('=============== ITEM %s ===============\nVATTEL § %s:\n%s\n\nSOURCE: %s, %s%s:\n%s\n' % (
                it['id'], it['v'], window(Q[it['v']], it['va']), NAME[src], it['s'].split(':', 1)[1].replace('|notes', ''),
                " (Barbeyrac's notes)" if it['s'].endswith('|notes') else '', window(SRC[it['s']]['text'], it['sa'])))
        open(os.path.join(A, 'in_%s%d.txt' % (TAG, b)), 'w').write('\n'.join(out))
        print('batch', b, len(items[b::NB]), 'items', sum(len(x) for x in out), 'chars')
else:
    items = {it['id']: it for t in ('a', 'e') if os.path.exists(os.path.join(A, 'items_%s.json' % t)) for it in load('adj/items_%s.json' % t)}
    v = {}
    for f in [os.path.join(A, x) for x in sorted(os.listdir(A)) if x.startswith('out_')]:
        for x in json.load(open(f))['items']: v[x['id']] = x
    tab = collections.defaultdict(collections.Counter)
    for i, it in items.items():
        tab[it['group']][v.get(i, {}).get('verdict', 'missing')] += 1
    for g in ('new2', 'newS', 'newPs', 'newT', 'newEf', 'newEl', 'R0', 'RE'):
        c = tab[g]; n = sum(c.values())
        if n: print('%-6s n %2d  yes %2d  possible %2d  no %2d  %s' % (g, n, c['yes'], c['possible'], c['no'], '' if not c['missing'] else 'missing %d' % c['missing']))
    save('adj/scored.json', [dict(items[i], **{k: v[i].get(k) for k in ('verdict', 'label', 'reason', 'vattel_passage', 'source_passage')}) for i in items if i in v])
