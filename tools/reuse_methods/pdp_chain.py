# pdp_chain.py <set> prepare | collect | apply <date> [--write]: Burlamaqui, Principes du droit politique (1751) read against
# Vattel, Droit des gens, as an intermediary for Grotius and Pufendorf (reports/reuse-methods-vattel.md, change 5).
# Sets: II.12 (against IV.9; work/rm/pdp) and II.13-17 (against the chapters of the Droit politique that treat the same
# matter; work/rm/pdp2). Each set is a list of groups: chapters of Vattel and the Burlamaqui units read with them.
# prepare: batches of up to 8 sections of Vattel (in_<n>.txt, PDP_CHAIN_PROMPT.md). Each batch holds the sections, the
#   Burlamaqui units of its group, the rows that tie those units to Barbeyrac's Grotius and Pufendorf (DNG and Devoirs), the
#   sections of those works that these rows or Vattel's rows name, and Vattel's rows for the sections in every table.
# collect: the finds (out_<n>.json) as one table, with counts (finds.json).
import sys, os, json, glob, collections, textwrap, math, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'transcription'))
from common import D
from paths import ROOT, WORK
SETS = {'II.12': {'dir': 'pdp', 'groups': [(('XII',), ('P4.9',))]},
        'rest': {'dir': 'pdp3', 'groups': None},   # computed in prepare: every section outside II.12-17 with a Burlamaqui row
        'II.13-17': {'dir': 'pdp2', 'groups': [(('XIII',), ('P4.9',)), (('XIV',), ('P4.9', 'P4.12', 'P4.13')),
                                               (('XV',), ('P4.9', 'P4.14', 'P3.4.7')), (('XVI',), ('P4.14',)),
                                               (('XVII',), ('P4.9', 'P4.14', 'P4.2.38-46'))]}}
MAIN = __name__ == '__main__'   # screen.py imports SETS and inspec
SET, CMD, ARGS = (sys.argv[1], sys.argv[2], sys.argv[3:]) if MAIN else (None, None, [])
if MAIN: O = os.path.join(D, SETS[SET]['dir']); os.makedirs(O, exist_ok=True)
def jl(p): return json.load(open(p, encoding='utf-8'))
def inspec(uid, specs):   # 'P4.9': the chapter; 'P3.4.7': one §; 'P4.2.38-46': a run of §§
    for sp in specs:
        if '-' in sp:
            pre, rng = sp.rsplit('.', 1); a, b = map(int, rng.split('-')); up, un = uid.rsplit('.', 1)
            if up == pre and un.isdigit() and a <= int(un) <= b: return True
        elif uid == sp or (sp.count('.') == 1 and uid.startswith(sp + '.')): return True
    return False
NAME = {'GRO24': "Grotius, Droit de la guerre et de la paix (Barbeyrac 1724)", 'PUF34': "Pufendorf, Droit de la nature et des gens (Barbeyrac 1734)",
        'DEV56': "Pufendorf, Devoirs de l'homme et du citoyen (Barbeyrac 1756)"}
TAB = {'grotius-barbeyrac-1724': 'GRO24', 'pufendorf-barbeyrac-1734': 'PUF34', 'pufendorf-devoirs-barbeyrac-1756': 'DEV56'}
VT = {'burlamaqui-droit-politique-1751': 'PDP51', 'grotius-barbeyrac-1724': 'GRO24', 'pufendorf-barbeyrac-1734': 'PUF34',
      'wolff-jus-gentium-1749': 'JG49', 'burlamaqui-1747': 'BUR47', 'wolff-institutiones-1750': 'INST'}

if CMD == 'prepare':
    VU = [u for u in jl(f'{ROOT}/editions/vattel-1773/text.json')['units'] if u.get('div') == 'II']
    PU = jl(f'{ROOT}/editions/burlamaqui-droit-politique-1751/text.json')['units']
    SEG = jl(os.path.join(WORK, 'pdp_reuse', 'segments.json'))
    def segkey(src, r): return '%s:%s%s' % (src, r['locus'], '|notes' if r.get('inNote') else '')
    BR = [(s, r) for t, s in TAB.items() for r in jl(f'{ROOT}/reuse/burlamaqui-droit-politique-1751__{t}.json')['rows'] if r['status'] != 'rejected']
    vrows = collections.defaultdict(list)   # Vattel's rows, every table
    for t, s in VT.items():
        f = f'{ROOT}/reuse/vattel-1773__{t}.json'
        if not os.path.exists(f): continue
        for r in jl(f)['rows']:
            if r['status'] != 'rejected': vrows[r['unit']].append((s, r))
    def cap(t, n): return t if len(t) <= n else t[:n] + ' [... cut]'
    HITS = set()   # (Vattel §, Burlamaqui unit) found by a detector of the experiment (LaBSE from cosine 0.75)
    for f in ('S', 'T', 'B_ungapped', 'P_default', 'P_sensitive', 'E'):
      for d in (D, D + '2'):
        if not os.path.exists(os.path.join(d, 'hits_%s.json' % f)): continue
        for h in jl(os.path.join(d, 'hits_%s.json' % f))['hits']:
            if h['s'].startswith('PDP51:') and (f != 'E' or h['score'] >= 0.75): HITS.add((h['v'], h['s'][6:]))
    SEGCAP = 6000 if SET == 'II.12' else 4000
    groups = SETS[SET]['groups']
    if SET == 'rest':
        VU = jl(f'{ROOT}/editions/vattel-1773/text.json')['units']
        pids = [u['id'] for u in PU]
        def sl(u): return u.get('div') == 'II' and u.get('chap') in ('XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII')
        g = collections.OrderedDict()
        for u in VU:
            if sl(u): continue
            tu = {r.get('toUnit') for s, r in vrows[u['id']] if s == 'PDP51'} - {None, ''}
            if not tu: continue
            x = g.setdefault((u.get('div'), u.get('chap')), [[], set()]); x[0].append(u['id'])
            for t in tu:
                if t in pids:
                    i = pids.index(t); x[1].update(p for p in pids[max(0, i - 1):i + 2] if p.rsplit('.', 1)[0] == t.rsplit('.', 1)[0])
        groups = [(tuple(v[0]), tuple(sorted(v[1], key=pids.index))) for v in g.values()]
    b = 0
    for chaps, specs in groups:
        V = [u for u in VU if (u['id'] in chaps if SET == 'rest' else u.get('chap') in chaps)]
        P = [u for u in PU if inspec(u['id'], specs)]
        pdp_block = '=============== BURLAMAQUI, PRINCIPES DU DROIT POLITIQUE (1751): %s ===============\n' % ', '.join(specs) + \
            '\n'.join('--- %s ---\n%s\n' % (u['id'], u['text']) for u in P)
        pids = {u['id'] for u in P}
        chain = [(s, r) for s, r in BR if r['unit'] in pids]
        chain_block = "=============== WHAT THESE UNITS OF BURLAMAQUI TAKE FROM GROTIUS AND PUFENDORF (the project's rows) ===============\n" + '\n'.join(
            '%s <- %s %s%s | %s | "%s"' % (r['unit'], s, r['locus'], ' (note)' if r.get('inNote') else '', r['label'], cap(r['passage'], 160)) for s, r in chain)
        n = math.ceil(len(V) / 8) if SET == 'II.12' else max(math.ceil(len(V) / 12), math.ceil(sum(len(u['text']) for u in V) / 16000))
        size = math.ceil(len(V) / n)
        for us in [V[i:i + size] for i in range(0, len(V), size)]:
            if SET == 'II.12':   # every source of IV.9, and every Grotius and Pufendorf locus Vattel's rows name
                keys = {segkey(s, r) for s, r in chain} | {segkey(s, r) for u in us for s, r in vrows[u['id']] if s in ('GRO24', 'PUF34')}
            else:   # leaner: the sources of the Burlamaqui units that Vattel's rows or the detectors tie to these sections,
                    # and the sources Burlamaqui and Vattel's rows share
                ids = {u['id'] for u in us}
                linked = {r.get('toUnit') for u in us for s, r in vrows[u['id']] if s == 'PDP51'} | {p for v, p in HITS if v in ids}
                vk = {segkey(s, r) for u in us for s, r in vrows[u['id']] if s in ('GRO24', 'PUF34')}
                chs = {k.split(' § ')[0] for k in (segkey(s, r) for s, r in chain)}
                keys = {segkey(s, r) for s, r in chain if r['unit'] in linked} | {k for k in vk if k.split(' § ')[0] in chs}
            keys = sorted(k for k in keys if k in SEG)
            out = [pdp_block, chain_block, '\n=============== VATTEL ===============\n']
            for u in us:
                out.append('--- VATTEL § %s ---\n%s\n' % (u['id'], u['text']))
                out.append("Vattel's rows for § %s (id | table | locus | label | status | Vattel's passage):\n%s\n" % (u['id'], '\n'.join(
                    '  %s | %s | %s | %s | %s | "%s"' % (r['id'], s, r.get('toUnit') or r['locus'], r['label'], r['status'], cap(r['passage'], 140))
                    for s, r in sorted(vrows[u['id']], key=lambda x: (x[0], str(x[1]['locus'])))) or '  none'))
            out.append('\n=============== GROTIUS AND PUFENDORF: THE SECTIONS AND NOTES NAMED ABOVE ===============\n')
            for k in keys:
                sg = SEG[k]
                out.append('--- %s | %s, %s%s ---\n%s\n' % (k, NAME[sg['src']], sg['locus'], " (Barbeyrac's notes)" if sg['notes'] else '', cap(sg['text'], SEGCAP)))
            text = '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
            open(os.path.join(O, 'in_%d.txt' % b), 'w').write(text)
            print('batch %d: %s-%s, %d sections, %d Burlamaqui units, %d source segments, %d chars' % (b, us[0]['id'], us[-1]['id'], len(us), len(P), len(keys), len(text)))
            b += 1

elif CMD == 'collect':
    F = [dict(x, batch=os.path.basename(f)) for f in sorted(glob.glob(os.path.join(O, 'out_*.json')) + glob.glob(os.path.join(O, 'packed', 'out_*.json'))) for x in jl(f)['finds']]
    json.dump(F, open(os.path.join(O, 'finds.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(F), 'finds;', dict(collections.Counter(x['verdict'] for x in F)), dict(collections.Counter(x['nearest'] for x in F)))
    print('covered by a row', sum(1 for x in F if x.get('row')), '; sections with a right find', len({x['unit'] for x in F if x['verdict'] == 'right'}))

# apply <date> [--write]: the finds into the Vattel table for Burlamaqui's Droit politique.
#   A row a find covers gets audit {verdict, reason, date, statusWas, earlier}: right if a find is nearest Burlamaqui and right,
#   else weak (Vattel's wording is nearer Grotius, Pufendorf or Wolff, or Burlamaqui copies his source so closely that Vattel
#   could have either); weak match rows become possible. A find nearest Burlamaqui and right that no row covers becomes a row
#   of passes/additions.json (step B, status match). The built table in reuse/ and its count in catalogue.json follow.
if CMD == 'apply':
    from merge_find import find
    date = ARGS[0]; WRITE = '--write' in ARGS; ED = 'vattel-1773'; TID = 'burlamaqui-droit-politique-1751'
    F = jl(os.path.join(O, 'finds.json'))
    bp = f'{ROOT}/reuse/{ED}__{TID}.json'; B = jl(bp); by = {r['id']: r for r in B['rows']}
    corr = jl(f'{ROOT}/editions/{ED}/corrections.json'); edits = {e['id']: e for e in corr.get('rowEdits', [])}
    add = jl(f'{ROOT}/editions/{ED}/passes/additions.json'); addby = {r['id']: r for r in add['rows']}
    def roman(n):
        out = ''
        for v, c in ((50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
            while n >= v: out += c; n -= v
        return out
    def locus(pdp):   # II.12's two rows were written as '§ N'; later rows name part and chapter, as most rows of the table do
        pa, ch, n = pdp[1:].split('.')
        chn = re.match(r'(\d+)(.*)', ch)   # P4.8bis: the chapter on neutrality after ch. VIII
        return '§ %s' % roman(int(n)) if SET == 'II.12' else 'Part. %s ch. %s%s § %s' % (roman(int(pa)), roman(int(chn.group(1))), (' ' + chn.group(2)) if chn.group(2) else '', roman(int(n)))
    cov = collections.defaultdict(list)
    for x in F:
        if x.get('row'): cov[int(x['row'])].append(x)
    st = collections.Counter()
    for rid, xs in sorted(cov.items()):
        if rid not in by: print('not a Burlamaqui row:', rid, [x['unit'] for x in xs]); continue
        b = by[rid]; was = b['status']
        good = [x for x in xs if x['nearest'] == 'Burlamaqui' and x['verdict'] == 'right']
        x = (good or xs)[0]
        v = 'right' if good else 'weak'
        a = {'verdict': v, 'reason': 'Read with Grotius, Pufendorf and Wolff (nearest: %s). %s' % (x['nearest'], x['evidence']), 'date': date}
        new = 'match' if v == 'right' else 'possible'
        if new != was: a['statusWas'] = was
        if b.get('audit'): a['earlier'] = b['audit']
        b['status'] = new; b['audit'] = a
        if rid in addby: addby[rid]['status'] = new; addby[rid]['audit'] = a
        else: e = edits.setdefault(rid, {'id': rid}); e['status'] = new; e['audit'] = a
        st[(was, v)] += 1
    print('rows read again:', dict(st))
    # new rows
    V = {u['id']: u for u in jl(f'{ROOT}/editions/vattel-1773/text.json')['units']}
    P = {u['id']: u for u in jl(f'{ROOT}/editions/{TID}/text.json')['units']}
    nid = max(max(r['id'] for r in add['rows']), max(r['id'] for f in glob.glob(f'{ROOT}/reuse/{ED}__*.json') for r in jl(f)['rows'])) + 1
    LOCUS_EXTRA = {('II.190', 'P4.9.16'): ', règle 1'}   # the table names Burlamaqui's numbered rules of § XVI
    new_rows = []
    for x in F:
        if x.get('row') or x['nearest'] != 'Burlamaqui' or x['verdict'] != 'right': continue
        u = V[x['unit']]; p = P[x['pdp']]
        fv = find(u['text'], x['vattel_passage']); fp = find(p['text'], x['pdp_passage'])
        assert fv and fp, (x['unit'], x['pdp'], fv, fp)
        pg = p['pages'][0]
        for o, vol, scan, printed in p.get('pb', []):
            if o <= fp[0]: pg = {'vol': vol, 'scan': scan}
        r = {'id': nid, 'table': TID, 'unit': x['unit'], 'at': [['t', fv[0], fv[1]]], 'family': 'Bu', 'work': 'Burlamaqui, Principes du droit politique (1751)',
             'locus': locus(x['pdp']) + LOCUS_EXTRA.get((x['unit'], x['pdp']), ''), 'page': 'BUR51%s.s%d' % (pg['vol'], pg['scan']), 'inNote': False,
             'label': x['label'], 'confidence': 0.55, 'status': 'match', 'step': 'B', 'passage': u['text'][fv[0]:fv[1]], 'source': p['text'][fp[0]:fp[1]],
             'toUnit': x['pdp'], 'toScore': 1.0, 'reason': x['evidence'], 'links': []}
        new_rows.append(r); nid += 1
        print('new row', r['id'], r['unit'], r['toUnit'], r['page'], r['label'], '|', r['passage'][:70])
    if WRITE:
        add['steps']['B'] = "Burlamaqui as intermediary: Claude Opus read Droit des gens against Burlamaqui's Droit politique on the same matter (for II.12-17 the chapters IV.9, IV.12-14, IV.2 §§ XXXVIII-XLVI and III.4 § VII; elsewhere the units the table's rows name, with the § before and after), with the Grotius and Pufendorf they copy and Vattel's rows in every table (tools/reuse_methods/pdp_chain.py)"
        add['rows'] += new_rows
        json.dump(add, open(f'{ROOT}/editions/{ED}/passes/additions.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        corr['rowEdits'] = sorted(edits.values(), key=lambda e: e['id'])
        with open(f'{ROOT}/editions/{ED}/corrections.json', 'w', encoding='utf-8') as f: json.dump(corr, f, ensure_ascii=False, indent=1); f.write('\n')
        B['rows'] += [{k: v for k, v in r.items() if k != 'table'} for r in new_rows]
        if new_rows:
            B['steps'] = dict(B.get('steps', {}), B=add['steps']['B']); B['addedSteps'] = sorted(set(B.get('addedSteps', [])) | {'B'})
        with open(bp, 'w', encoding='utf-8') as f: json.dump(B, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
        cp = f'{ROOT}/catalogue.json'; cat = jl(cp)
        for e in cat['reuse']:
            if e['path'] == f'reuse/{ED}__{TID}.json': e['rows'] = len(B['rows'])
        with open(cp, 'w', encoding='utf-8') as f: json.dump(cat, f, ensure_ascii=False, indent=2); f.write('\n')
        print('written')
