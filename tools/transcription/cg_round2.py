# cg_round2.py agree | build | apply: the second reading of the round of citations between editions (work/open_problems/readers/cg_round1_editions.json).
#  - agree: the Claude Opus sample (read_editions/out/oNNN.json) against the Claude Sonnet readings of the same items (rNNN.json):
#    the verdicts side by side, the share that agree, and the disagreements with both reasons. Writes work/cite_graph/read_editions/agreement.json.
#  - build: the state of every item of round 1 under the extraction as it stands now (work/cite_graph/<edition>.json, after the fixes of
#    cg_extract.py and cg_targets.py), in work/cite_graph/read_editions/state.json, and the round for Claude Opus in
#    work/cite_graph/read_editions2/in/pNNN.txt and .json (outputs read_editions2/out/pNNN.json; prompt CG_CHECK_PROMPT_R2.md; jobs file
#    work/open_problems/readers/cg_round2_editions.json). The round holds:
#      the items a reader of round 1 called unsure; the items whose place the fixes changed; the citations of an annotator's note that
#      stands in the collection (Barbeyrac's translations, Carmichael's notes on De officio), with the note.
#    Each item gives the citing sentence: for a note, the sentence that calls it (its call found in the text by its mark, by its lemma
#    "words]", or by the order of the calls), else the whole unit; for the text, the paragraph before the citation.
#    A citation of an annotator's note that is not in the collection (Ziegler, Boecler, Felden, Hertius, Gronovius, Titius, Thomasius's
#    Anmerckungen) is not read: it points at no row.
#  - apply: the readings of round 2 (read_editions2/out/pNNN.json) into state.json: each item gets "reading2" (the second reading) and
#    "final" (the verdict it ends with, and who gave it). Counts in work/cite_graph/read_editions2/applied.json.
import os, sys, re, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
import cg_batches as CB, cg_targets as TG, cg_sources as SRC
R1 = os.path.join(CB.OUT, 'read_editions')
R2 = os.path.join(CB.OUT, 'read_editions2')
PROMPT2 = os.path.join(ROOT, 'tools', 'transcription', 'CG_CHECK_PROMPT_R2.md')
PER2, MAXCH2 = 25, 150000

def load1():
    built, S, O = {}, {}, {}
    for f in sorted(glob.glob(os.path.join(R1, 'in', 'r*.json'))):
        for m in json.load(open(f)): built[m['key']] = m
    for f in sorted(glob.glob(os.path.join(R1, 'out', 'r*.json'))):
        for v in json.load(open(f))['items']: S[v['key']] = v
    for f in sorted(glob.glob(os.path.join(R1, 'out', 'o*.json'))):
        for v in json.load(open(f))['items']: O[v['key']] = v
    return built, S, O

_cits = {}
def current(m):
    """The citation of the extraction as it stands now at the place of a round-1 item."""
    ed = m['edition']
    if ed not in _cits: _cits[ed] = [c for c in json.load(open(os.path.join(CB.OUT, ed + '.json')))['citations'] if c['kind'] == 'reference']
    a0, e0 = m['at']
    best = None
    for c in _cits[ed]:
        if c['unit'] != m['unit'] or c['part'] != m['part']: continue
        a, e = c['at']
        if a < e0 and a0 < e:
            if c.get('law') and not m['target'].endswith('-latin'): continue
            ov = min(e, e0) - max(a, a0)
            if best is None or ov > best[0]: best = (ov, c)
    return best[1] if best else None

def cls(v): return {'holds': 'supported', 'nearby': 'supported'}.get(v, v)
def agree():
    built, S, O = load1()
    M = collections.Counter(); dis = []
    for k, o in sorted(O.items()):
        s = S.get(k, {}); M[(s.get('verdict'), o.get('verdict'))] += 1
        same = s.get('verdict') == o.get('verdict') and (s.get('verdict') not in ('holds', 'nearby') or s.get('unit') == o.get('unit'))
        if not same:
            c = current(built[k])
            dis.append({'key': k, 'edition': built[k]['edition'], 'citation': built[k]['raw'], 'sonnet': [s.get('verdict'), s.get('unit'), s.get('reason')],
                        'opus': [o.get('verdict'), o.get('unit'), o.get('reason')], 'annotation': (c or {}).get('annotation', {}).get('by')})
    n = len(O)
    exact = sum(v for (a, b), v in M.items() if a == b)
    same_unit = n - len(dis)
    by_class = sum(v for (a, b), v in M.items() if cls(a) == cls(b))
    res = {'items': n, 'same verdict': exact, 'same verdict and unit': same_unit, 'same class (holds or nearby / not / unsure)': by_class,
           'matrix (sonnet, opus)': {'%s / %s' % k: v for k, v in sorted(M.items(), key=lambda kv: -kv[1])},
           'disagreements': dis, 'disagreements on an annotator\'s note': sum(1 for d in dis if d['annotation'])}
    json.dump(res, open(os.path.join(R1, 'agreement.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != 'disagreements'}, indent=1, ensure_ascii=False))
    for d in dis: print(d['key'], d['citation'][:40], '| S:', d['sonnet'][0], d['sonnet'][1], '| O:', d['opus'][0], d['opus'][1], '| annot:', d['annotation'])

# ---- the citing sentence
call_pos, sentence, citing_block, annot_block = CB.call_pos, CB.sentence, CB.citing_block, CB.annot_block   # in cg_batches.py, shared with the first readings

def target_block(c):
    T = c['target']; tid = T['id']; units = T['units']
    o = ['CITED WORK: %s' % CB.title(tid),
         'HOW THE PLACE WAS FOUND: %s%s' % ({'unit': 'the unit the citation names', 'chapter': 'the citation names a chapter: its units, each cut', 'page': 'the units on the printed page the citation names'}.get(T.get('scope'), T.get('scope')),
                                            ('; ' + T['note']) if T.get('note') else '')]
    if c.get('corrected'): o.append('THE PLACE WAS CORRECTED: %s' % c['corrected'])
    n_each = 5000 if T.get('scope') in ('unit', 'page') and len(units) <= 2 else 700
    for u in units[:12]:
        o.append('--- CITED UNIT %s ---\n%s' % (u, CB.unit_text(tid, u, n_each)))
    if len(units) > 12: o.append('[%d more units of the chapter not shown: %s]' % (len(units) - 12, ', '.join(units[12:])))
    for u in CB.neighbours(tid, units[:12])[:4]:
        o.append('--- NEXT TO IT: %s (the start) ---\n%s' % (u, CB.unit_text(tid, u, 400)))
    return o

def item2(k, ed, c):
    e0 = CB.EDS[ed]
    o = ['=============== ITEM %s ===============' % k,
         'CITING WORK: %s, %s (%s), unit %s, %s' % (e0.get('author', ''), e0.get('title', ''), e0.get('first') or e0.get('date'), c['unit'], c['where']),
         'CITATION: %s   (read as: %s, %s, %s)' % (c['raw'].strip(), c['author'], c.get('work') or '', c.get('locus') or '')]
    o += citing_block(ed, c, 1500) + target_block(c) + annot_block(c)
    pr = CB.printing(c, ed)
    if pr: o.append('--- PRINTINGS: %d passages of the cited unit(s) are %s; %s. Some of them: %s' % (pr['items'], pr['what'], pr['when'], ' | '.join(pr['passages'])))
    return '\n'.join(o) + '\n'

def build():
    built, S, O = load1()
    state, todo = {}, []
    why = collections.Counter()
    for k, m in sorted(built.items()):
        c = current(m)
        s, o = S.get(k, {}), O.get(k, {})
        st = {'edition': m['edition'], 'unit': m['unit'], 'raw': m['raw'], 'round1': {'target': m['target'], 'units': m['units'], 'sonnet': [s.get('verdict'), s.get('unit')], **({'opus': [o.get('verdict'), o.get('unit')]} if o else {})}}
        if not c or (c.get('target') or {}).get('status') != 'resolved':
            st['now'] = {'status': (c or {}).get('target', {}).get('status', 'no citation'), 'note': (c or {}).get('target', {}).get('note', '') if c else 'the fixes read it as no citation of an edition (a law of the Digest, or the work itself)'}
            st['round2'] = 'not read: no place in an edition now'; state[k] = st; why[st['round2']] += 1; continue
        T = c['target']
        st['now'] = {'citation': c['id'], 'target': T['id'], 'units': T['units'], 'scope': T.get('scope'), **({'note': T['note']} if T.get('note') else {}), **({'corrected': c['corrected']} if c.get('corrected') else {})}
        A = c.get('annotation')
        if A: st['annotation'] = {k2: A[k2] for k2 in ('by', 'how', 'in', 'locus', 'why') if A.get(k2)}
        changed = T['id'] != m['target'] or T['units'] != m['units']
        unsure = s.get('verdict') == 'unsure' or o.get('verdict') == 'unsure'
        if A and not A.get('in'):
            st['round2'] = "not read: a citation of %s's note, not in the collection (no row)" % ' and '.join(A['by'])
        elif unsure or changed or (A and A.get('in')):
            st['round2'] = 'to read: ' + ', '.join(x for x, f in (('unsure in round 1', unsure), ('place changed', changed), ('the note is in the collection', bool(A and A.get('in')))) if f)
            todo.append((k, m, c))
        else:
            st['round2'] = 'round 1 stands'
        state[k] = st; why[st['round2'].split(':')[0] if st['round2'].startswith('to read') else st['round2']] += 1
    os.makedirs(os.path.join(R2, 'in'), exist_ok=True); os.makedirs(os.path.join(R2, 'out'), exist_ok=True)
    for f in glob.glob(os.path.join(R2, 'in', '*')): os.remove(f)
    its = []
    for k, m, c in todo:
        meta = {'key': k, 'edition': m['edition'], 'citation': c['id'], 'unit': c['unit'], 'part': c['part'], 'at': c['at'], 'raw': c['raw'], 'target': c['target']['id'],
                'units': c['target']['units'], 'scope': c['target'].get('scope'), 'why': state[k]['round2'], **({'annotation': c['annotation']} if c.get('annotation') else {})}
        its.append((item2(k, m['edition'], c), meta))
    CB.R = R2; CB.PER, CB.MAXCH = PER2, MAXCH2
    names = CB.write_batches(its, 'p')
    jobs = [{'task': 'CG-R2E-%s' % n, 'model': 'Claude Opus',
             'prompt': 'Read %s and follow it. Your batch: input %s, output %s.' % (PROMPT2, os.path.join(R2, 'in', n + '.txt'), os.path.join(R2, 'out', n + '.json'))} for n, _ in names]
    json.dump(jobs, open(os.path.join(CB.JOBS, 'cg_round2_editions.json'), 'w'), ensure_ascii=False, indent=1)
    json.dump(state, open(os.path.join(R1, 'state.json'), 'w'), ensure_ascii=False, indent=1)
    chars = sum(s for _, s in names)
    reasons = collections.Counter(m['why'] for _, m in its)
    rep = {'round-1 items': len(built), 'state': dict(why), 'round 2 items': len(its), 'round 2 by reason': dict(reasons), 'agents (Claude Opus)': len(names),
           'items an agent': [len(json.load(open(os.path.join(R2, 'in', n + '.json')))) for n, _ in names], 'characters': chars,
           'cost (Claude Opus, from the Claude Sonnet datapoint, twice)': round(chars * CB.PER_CHAR_SONNET * 2, 2)}
    json.dump(rep, open(os.path.join(R2, 'build.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(rep, indent=1, ensure_ascii=False))

def load2():
    V = {}
    for f in sorted(glob.glob(os.path.join(R2, 'out', 'p*.json'))):
        d = json.load(open(f))
        for v in (d['items'] if isinstance(d, dict) else d): V[v['key']] = v
    return V
def final(st):
    """The verdict an item of round 1 ends with: the second reading (Claude Opus) where there is one, else the Claude Opus reading of
    round 1, else the Claude Sonnet one; a citation of a note not in the collection, or with no place in an edition now, has no row."""
    r2 = st['round2']
    if r2.startswith('not read: a citation'): return {'verdict': 'annotator note not in the collection', 'by': 'the script'}
    if r2.startswith('not read'): return {'verdict': 'no place in an edition now', 'by': 'the script'}
    if st.get('reading2'): return {'verdict': st['reading2']['verdict'], 'unit': st['reading2']['unit'], 'by': 'Claude Opus, round 2'}
    r1 = st['round1']
    if r1.get('opus'): return {'verdict': r1['opus'][0], 'unit': r1['opus'][1], 'by': 'Claude Opus, round 1'}
    return {'verdict': r1['sonnet'][0], 'unit': r1['sonnet'][1], 'by': 'Claude Sonnet, round 1'}
def apply():
    """The readings of round 2 (read_editions2/out/pNNN.json) into state.json: each item gets "reading2" and "final"."""
    state = json.load(open(os.path.join(R1, 'state.json')))
    V = load2()
    todo = {k for k, s in state.items() if s['round2'].startswith('to read')}
    if todo - set(V): sys.exit('round 2 has no reading for %d items: %s' % (len(todo - set(V)), sorted(todo - set(V))[:10]))
    for k, s in state.items():
        s.pop('reading2', None)
        if k in V: s['reading2'] = {x: V[k].get(x) for x in ('verdict', 'unit', 'point', 'citing_passage', 'source_passage', 'confidence', 'reason')}
        s['final'] = final(s)
    json.dump(state, open(os.path.join(R1, 'state.json'), 'w'), ensure_ascii=False, indent=1)
    r2 = collections.Counter(V[k]['verdict'] for k in todo)
    by_why = collections.Counter((state[k]['round2'][len('to read: '):], V[k]['verdict']) for k in todo)
    fin = collections.Counter(s['final']['verdict'] for s in state.values())
    fin_by = collections.Counter((s['final']['by'], s['final']['verdict']) for s in state.values())
    rep = {'round 2 items': len(todo), 'round 2 by verdict': dict(r2.most_common()),
           'round 2 by reason and verdict': {'%s / %s' % k: v for k, v in sorted(by_why.items())},
           'round-1 items': len(state), 'final by verdict': dict(fin.most_common()),
           'final by reader and verdict': {'%s / %s' % k: v for k, v in sorted(fin_by.items())}}
    json.dump(rep, open(os.path.join(R2, 'applied.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(rep, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    {'agree': agree, 'build': build, 'apply': apply}[sys.argv[1]]()
