# cg_sample.py score | changed: the sample of the full plan (cg_batches.py sample; work/cite_graph/read_sample/).
#  - score: the readings by cited work (Claude Sonnet, rNNN; Claude Opus, the third, oNNN; Claude Opus, the unsure round, uNNN, read at
#    the place the extraction gives now): holds, nearby, note, not, unsure; and Claude Sonnet against Claude Opus on the items both
#    read (the same verdict; the same class, holds or nearby / not / unsure). The final verdict is that of the unsure round, else of
#    the third, else of Claude Sonnet.
#    Writes work/cite_graph/read_sample/score.json.
#  - changed: the items whose place the extraction gives now (work/cite_graph/<edition>.json) differs from the place they were
#    read at (read_sample/in/rNNN.json), by cited work and verdict. Writes work/cite_graph/read_sample/changed.json; with --also,
#    the same for the items of the round between editions (read_editions/state.json, the place of round 2).
import os, sys, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cg_batches as CB
RS = CB.RS

def load(folder=RS):
    built, _ = CB.load_built(folder)
    return built, CB.outputs(folder, 'r'), CB.outputs(folder, 'o'), CB.outputs(folder, 'u')
def cls(v): return {'holds': 'supported', 'nearby': 'supported', 'note': 'supported'}.get(v, v)
def final(k, S, O, U={}):
    """The verdict an item of the sample ends with: Claude Opus in the unsure round, else Claude Opus (the third), else Claude Sonnet."""
    v = U.get(k) or O.get(k) or S.get(k) or {}
    return v.get('verdict'), v.get('unit'), 'Claude Opus, the unsure round' if k in U else 'Claude Opus' if k in O else 'Claude Sonnet'

def score():
    built, S, O, U = load()
    by = collections.defaultdict(lambda: {'Claude Sonnet': collections.Counter(), 'Claude Opus (the third)': collections.Counter(), 'Claude Opus (the unsure round)': collections.Counter(), 'final': collections.Counter(), 'pairs': 0, 'same verdict': 0, 'same class': 0})
    M = collections.Counter(); dis = []
    for k, m in sorted(built.items()):
        b = by[m['target']]
        if k in S: b['Claude Sonnet'][S[k]['verdict']] += 1
        if k in O: b['Claude Opus (the third)'][O[k]['verdict']] += 1
        if k in U: b['Claude Opus (the unsure round)'][U[k]['verdict']] += 1
        b['final'][final(k, S, O, U)[0]] += 1
        if k in S and k in O:
            s, o = S[k]['verdict'], O[k]['verdict']
            b['pairs'] += 1; b['same verdict'] += s == o; b['same class'] += cls(s) == cls(o); M[(s, o)] += 1
            if s != o: dis.append({'key': k, 'target': m['target'], 'raw': m['raw'], 'sonnet': [s, S[k].get('unit'), S[k].get('reason')], 'opus': [o, O[k].get('unit'), O[k].get('reason')]})
    tot = {x: sum((b[x] for b in by.values()), collections.Counter()) for x in ('Claude Sonnet', 'Claude Opus (the third)', 'Claude Opus (the unsure round)', 'final')}
    uin = {m['key']: m for f in glob.glob(os.path.join(RS, 'in', 'u*.json')) for m in json.load(open(f))}
    was = collections.Counter((final(k, S, O)[0], U[k]['verdict']) for k in U)
    pairs = sum(b['pairs'] for b in by.values())
    rep = {'items': len(built), 'read by Claude Sonnet': len(S), 'read by Claude Opus': len(O), 'read in the unsure round': len(U),
           'missing readings': {'Claude Sonnet': sorted(set(built) - set(S)), 'Claude Opus': sorted({m['key'] for f in glob.glob(os.path.join(RS, 'in', 'o*.json')) for m in json.load(open(f))} - set(O)),
                                'the unsure round': sorted(set(uin) - set(U))},
           'unsure round': {'items': len(uin), 'read': len(U), 'the place changed': sum(1 for k in U if uin[k].get('placeChanged')),
                            'verdict before / after': {'%s / %s' % k: v for k, v in sorted(was.items(), key=lambda kv: -kv[1])},
                            'holds': sorted(k for k in U if U[k]['verdict'] == 'holds')},
           'all': {x: dict(c.most_common()) for x, c in tot.items()},
           'agreement': {'pairs': pairs, 'same verdict': sum(b['same verdict'] for b in by.values()), 'same class': sum(b['same class'] for b in by.values()),
                         'matrix (sonnet / opus)': {'%s / %s' % k: v for k, v in sorted(M.items(), key=lambda kv: -kv[1])}},
           'by cited work': {t: {x: (dict(b[x].most_common()) if isinstance(b[x], collections.Counter) else b[x]) for x in b} for t, b in sorted(by.items(), key=lambda kv: -sum(kv[1]['Claude Sonnet'].values()))},
           'disagreements': dis}
    json.dump(rep, open(os.path.join(RS, 'score.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k not in ('disagreements', 'by cited work')}, indent=1, ensure_ascii=False))
    for t, b in rep['by cited work'].items():
        print('%-26s S %-52s O %-42s U %-40s final %-55s agree %d/%d (class %d)' % (t, b['Claude Sonnet'], b['Claude Opus (the third)'], b['Claude Opus (the unsure round)'], b['final'], b['same verdict'], b['pairs'], b['same class']))

def now(ed, unit, part, at): return CB.current_at(ed, unit, part, at)
def place(c):
    if not c: return ('no citation',)
    T = c.get('target') or {}
    if T.get('status') != 'resolved': return (T.get('status') or 'none', T.get('id'))
    A = c.get('annotation')
    if A and not A.get('in'): return ('annotator note not in the collection', T.get('id'))
    return ('resolved', T['id'], tuple(T['units']))
def changed():
    built, S, O, U = load()
    out = {}; C = collections.Counter()
    for k, m in sorted(built.items()):
        c = now(m['edition'], m['unit'], m['part'], m['at'])
        old = ('resolved', m['target'], tuple(m['units'])); new = place(c)
        v = final(k, S, O, U)[0]
        if new != old:
            out[k] = {'edition': m['edition'], 'unit': m['unit'], 'raw': m['raw'], 'verdict': v, 'was': [m['target'], m['units']], 'now': list(new[1:]) if new[0] == 'resolved' else [new[0]] + list(new[1:]),
                      **({'note': c['target'].get('note')} if c and (c.get('target') or {}).get('note') else {}), **({'annotation': c['annotation'].get('by')} if c and c.get('annotation') else {})}
            C[(m['target'], v, new[0])] += 1
    rep = {'items': len(built), 'changed': len(out), 'by cited work, verdict and now': {'%s / %s / %s' % k: n for k, n in sorted(C.items())}, 'items changed': out}
    if '--also' in sys.argv:
        st = json.load(open(os.path.join(CB.R1E, 'state.json'))); o2 = {}; C2 = collections.Counter()
        R1 ={m['key']: m for f in glob.glob(os.path.join(CB.R1E, 'in', 'r*.json')) for m in json.load(open(f))}
        for k, s in st.items():
            n = s.get('now') or {}
            if 'target' not in n: continue
            m = R1[k]
            c = now(m['edition'], m['unit'], m['part'], m['at'])
            new = place(c); old = ('resolved', n['target'], tuple(n['units']))
            if s.get('annotation') and not s['annotation'].get('in'): old = ('annotator note not in the collection', n['target'])
            if new != old:
                o2[k] = {'edition': s['edition'], 'raw': s['raw'], 'final': s.get('final', {}).get('verdict'), 'was': list(old[1:]), 'now': list(new[1:]) if new[0] == 'resolved' else [new[0]] + list(new[1:])}
                C2[(s.get('final', {}).get('verdict'), new[0])] += 1
        rep['round between editions'] = {'items': len(st), 'changed': len(o2), 'by final verdict and now': {'%s / %s' % k: n for k, n in sorted(C2.items())}, 'items changed': o2}
    json.dump(rep, open(os.path.join(RS, 'changed.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != 'items changed'} | ({'round between editions': {k: v for k, v in rep['round between editions'].items() if k != 'items changed'}} if 'round between editions' in rep else {}), indent=1, ensure_ascii=False))

if __name__ == '__main__':
    {'score': score, 'changed': changed}[sys.argv[1]]()
