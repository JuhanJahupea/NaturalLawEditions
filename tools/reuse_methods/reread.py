# reread.py prepare | apply <date> [--write]: read again the "possible" reuse rows of Vattel II.12-17 that no instrument supports.
# prepare: the pairs (Vattel §, source locus) whose rows in reuse/ are all at status possible and that none of S, T, B
#   (ungapped, identity >= 0.6), passim (default or sensitive) or LaBSE (cosine >= 0.75) finds (compare.py). Their rows go to
#   batches for REREAD_PROMPT.md, grouped by section: work/rm/reread/in_<n>.txt, items.json.
# apply: the verdicts (work/rm/reread/out_<n>.json) into the rows, where they live: passes/<table>.json for pass rows,
#   passes/additions.json for added rows, corrections.json rowEdits for rows of the working edition; and into the built tables
#   in reuse/. right -> match, weak -> possible, wrong -> rejected; a label the reader would change is changed. Every read row
#   carries audit {verdict, reason, date, statusWas, labelWas, earlier}. --write also writes audit/possible-reread-<date>.json.
import sys, os, json, glob, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'transcription'))
from common import load, D
from paths import ROOT
ED = 'vattel-1773'; O = os.path.join(D, 'reread'); os.makedirs(O, exist_ok=True)
TAB = {'pufendorf-barbeyrac-1734': 'PUF34', 'grotius-barbeyrac-1724': 'GRO24', 'burlamaqui-droit-politique-1751': 'PDP51',
       'burlamaqui-1747': 'BUR47', 'wolff-jus-gentium-1749': 'JG49'}
NAME = {'PUF34': "Pufendorf, Droit de la nature et des gens (Barbeyrac 1734)", 'GRO24': 'Grotius, Droit de la guerre et de la paix (Barbeyrac 1724)',
        'PDP51': 'Burlamaqui, Principes du droit politique (1751)', 'BUR47': 'Burlamaqui, Principes du droit naturel (1747)', 'JG49': 'Wolff, Jus gentium (1749)'}
def loc(s): return s.replace('|notes', '')
def jl(p): return json.load(open(p, encoding='utf-8'))

if sys.argv[1] == 'prepare':
    Q, SRC = load('query.json'), load('sources.json')
    rows = []
    for t, p in TAB.items():
        for r in jl(f'{ROOT}/reuse/{ED}__{t}.json')['rows']:
            if r['unit'] not in Q or r['status'] == 'rejected': continue
            key = '%s:%s%s' % (p, r['locus'], '|notes' if r.get('inNote') else '') if p in ('PUF34', 'GRO24') else '%s:%s' % (p, r.get('toUnit', ''))
            if key in SRC: rows.append((t, key, r))
    st = collections.defaultdict(set)
    for t, key, r in rows: st[(r['unit'], loc(key))].add(r['status'])
    def P(f, keep=lambda h: True): return {(h['v'], loc(h['s'])) for h in load(f)['hits'] if keep(h)}
    found = (P('hits_S.json') | P('hits_T.json') | P('hits_B_ungapped.json', lambda h: h['score'] >= 0.6) | P('hits_P_default.json')
             | P('hits_P_sensitive.json') | P('hits_E.json', lambda h: h['score'] >= 0.75))
    pairs = {p for p, s in st.items() if s == {'possible'} and p not in found}
    sel = [(t, key, r) for t, key, r in rows if (r['unit'], loc(key)) in pairs]
    order = {u: i for i, u in enumerate(Q)}
    sel.sort(key=lambda x: (order[x[2]['unit']], x[1], x[2]['id']))
    items = [{'key': 'R%03d' % i, 'table': t, 'id': r['id'], 'step': str(r['step']), 'unit': r['unit'], 'seg': key, 'locus': r['locus'],
              'label': r['label'], 'status': r['status'], 'confidence': r.get('confidence'), 'passage': r['passage'],
              'source': r.get('source', ''), 'reason': r.get('reason', ''), 'audited': 'audit' in r} for i, (t, key, r) in enumerate(sel)]
    json.dump(items, open(os.path.join(O, 'items.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(pairs), 'pairs', len(items), 'rows', dict(collections.Counter(TAB[i['table']] for i in items)), 'audited before', sum(i['audited'] for i in items))
    # batches of about 24 rows, a section's rows kept together
    by = collections.OrderedDict()
    for it in items: by.setdefault(it['unit'], []).append(it)
    batches, cur = [], []
    for u, its in by.items():
        if cur and len(cur) + len(its) > 26: batches.append(cur); cur = []
        cur += its
    if cur: batches.append(cur)
    def cap(t, n=8000): return t if len(t) <= n else t[:n] + ' [... cut]'
    for b, its in enumerate(batches):
        out = []
        for u in dict.fromkeys(it['unit'] for it in its):
            out.append('=============== VATTEL § %s ===============\n%s\n' % (u, Q[u]))
            for it in [x for x in its if x['unit'] == u]:
                src = it['seg'].split(':')[0]; notes = it['seg'].endswith('|notes')
                out.append('--- ITEM %s | %s, %s%s | label %s ---\nVATTEL PASSAGE: %s\nSOURCE PASSAGE: %s\nEARLIER REASON: %s\nWHOLE SOURCE %s:\n%s\n' % (
                    it['key'], NAME[src], loc(it['seg']).split(':', 1)[1], " (Barbeyrac's note)" if notes else '', it['label'],
                    it['passage'], it['source'], it['reason'], 'NOTE' if notes else 'SECTION', cap(SRC[it['seg']]['text'])))
        text = '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
        open(os.path.join(O, 'in_%02d.txt' % b), 'w').write(text)
        print('batch %02d: %d rows, %d sections, %d chars' % (b, len(its), len({x['unit'] for x in its}), len(text)))

else:
    date = sys.argv[2]; WRITE = '--write' in sys.argv
    LABELS = {'verbatim', 'close paraphrase', 'loose paraphrase', 'translation', 'shared argument', 'citation', 'open disagreement', 'commonplace'}
    items = {x['key']: x for x in jl(os.path.join(O, 'items.json'))}
    V = {it['key']: it for f in sorted(glob.glob(os.path.join(O, 'out_*.json'))) for it in jl(f)['items']}
    corr = jl(f'{ROOT}/editions/{ED}/corrections.json'); edits = {e['id']: e for e in corr.get('rowEdits', [])}
    add = jl(f'{ROOT}/editions/{ED}/passes/additions.json'); addby = {r['id']: r for r in add['rows']}
    passes, built = {}, {}
    def pass_row(table, rid):
        p = f'{ROOT}/editions/{ED}/passes/{table}.json'
        if rid in addby: return addby[rid]
        if os.path.exists(p):
            if p not in passes: passes[p] = jl(p)
            pr = {r['id']: r for r in passes[p]['rows']}
            if rid in pr: return pr[rid]
        return None
    def built_row(table, rid):
        p = f'{ROOT}/reuse/{ED}__{table}.json'
        if p not in built: built[p] = jl(p)
        return next(r for r in built[p]['rows'] if r['id'] == rid)
    st = collections.Counter(); labs = collections.Counter(); where = collections.Counter(); out = []
    for k, v in sorted(V.items()):
        x = items[k]; b = built_row(x['table'], x['id']); pr = pass_row(x['table'], x['id'])
        was = b['status']; assert was == x['status'], (k, was)
        a = {'verdict': v['verdict'], 'reason': v['reason'], 'date': date}
        newlab = None
        if not v.get('label_ok', True) and v.get('better_label') and v['better_label'].strip().lower() != b['label']:
            newlab = v['better_label'].strip().lower(); assert newlab in LABELS, newlab
            a['labelWas'] = b['label']; labs[(b['label'], newlab)] += 1
        new = {'right': 'match', 'weak': 'possible', 'wrong': 'rejected'}[v['verdict']]
        if new != was: a['statusWas'] = was
        if b.get('audit'): a['earlier'] = {kk: b['audit'][kk] for kk in ('verdict', 'reason', 'date') if kk in b['audit']}
        for r in (b, pr):
            if r is None: continue
            if newlab: r['label'] = newlab
            r['status'] = new; r['audit'] = a
        if pr is None:   # a row of the working edition: a correction
            e = edits.setdefault(x['id'], {'id': x['id']}); e['status'] = new; e['audit'] = a
            if newlab: e['label'] = newlab
            where['rowEdits'] += 1
        else: where['additions' if x['id'] in addby else 'pass'] += 1
        st[(TAB[x['table']], v['verdict'])] += 1
        out.append({'table': x['table'], 'id': x['id'], 'step': x['step'], 'statusWas': was, 'unit': x['unit'], 'locus': x['locus'],
                    'label': x['label'], 'verdict': v['verdict'], 'labelOk': v.get('label_ok', True), 'betterLabel': v.get('better_label') or '',
                    'reason': v['reason'], 'auditedBefore': x['audited']})
    print(len(V), 'of', len(items), dict(collections.Counter(v['verdict'] for v in V.values())), dict(where))
    for t in TAB.values(): print(' ', t, {vv: st[(t, vv)] for vv in ('right', 'weak', 'wrong')})
    print('labels', sum(labs.values()), labs.most_common(6))
    if WRITE:
        for p, P_ in passes.items(): json.dump(P_, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        json.dump(add, open(f'{ROOT}/editions/{ED}/passes/additions.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        corr['rowEdits'] = sorted(edits.values(), key=lambda e: e['id'])
        with open(f'{ROOT}/editions/{ED}/corrections.json', 'w', encoding='utf-8') as f: json.dump(corr, f, ensure_ascii=False, indent=1); f.write('\n')
        for p, B in built.items():   # the format of tools/nle.py dump
            with open(p, 'w', encoding='utf-8') as f: json.dump(B, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
        json.dump({'format': 'nle-audit/1', 'date': date, 'kind': 'second reading', 'edition': ED,
                   'description': 'Vattel II.12-17: the rows at status possible whose pair (section, source locus) no automatic instrument found '
                                  '(tools/reuse_methods, reports/reuse-methods-vattel.md), read again by Claude Opus (tools/reuse_methods/REREAD_PROMPT.md).',
                   'rows': out}, open(f'{ROOT}/audit/possible-reread-{date}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('written')
