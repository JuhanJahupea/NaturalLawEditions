# pdp_chain.py prepare | collect: Burlamaqui, Principes du droit politique (1751) IV.9 read against Vattel, Droit des gens II.12,
# as an intermediary for Grotius and Pufendorf (reports/reuse-methods-vattel.md, change 5).
# prepare: batches of about 8 sections of Vattel (work/rm/pdp/in_<n>.txt, PDP_CHAIN_PROMPT.md). Each batch holds the sections,
#   the whole of PDP IV.9, the rows that tie PDP IV.9 to Barbeyrac's Grotius and Pufendorf (DNG and Devoirs), the sections of
#   those works that these rows or Vattel's rows name, and Vattel's rows for the sections in every table.
# collect: the finds (work/rm/pdp/out_<n>.json) as one table, with counts (work/rm/pdp/finds.json).
import sys, os, json, glob, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'transcription'))
from common import D
from paths import ROOT, WORK
O = os.path.join(D, 'pdp'); os.makedirs(O, exist_ok=True)
def jl(p): return json.load(open(p, encoding='utf-8'))
NAME = {'GRO24': "Grotius, Droit de la guerre et de la paix (Barbeyrac 1724)", 'PUF34': "Pufendorf, Droit de la nature et des gens (Barbeyrac 1734)",
        'DEV56': "Pufendorf, Devoirs de l'homme et du citoyen (Barbeyrac 1756)"}
TAB = {'grotius-barbeyrac-1724': 'GRO24', 'pufendorf-barbeyrac-1734': 'PUF34', 'pufendorf-devoirs-barbeyrac-1756': 'DEV56'}
VT = {'burlamaqui-droit-politique-1751': 'PDP51', 'grotius-barbeyrac-1724': 'GRO24', 'pufendorf-barbeyrac-1734': 'PUF34',
      'wolff-jus-gentium-1749': 'JG49', 'burlamaqui-1747': 'BUR47', 'wolff-institutiones-1750': 'INST'}

if sys.argv[1] == 'prepare':
    V = [u for u in jl(f'{ROOT}/editions/vattel-1773/text.json')['units'] if u.get('div') == 'II' and u.get('chap') == 'XII']
    P = [u for u in jl(f'{ROOT}/editions/burlamaqui-droit-politique-1751/text.json')['units'] if u['id'].startswith('P4.9.')]
    SEG = jl(os.path.join(WORK, 'pdp_reuse', 'segments.json'))
    def segkey(src, r): return '%s:%s%s' % (src, r['locus'], '|notes' if r.get('inNote') else '')
    chain = []   # PDP IV.9 -> Grotius, Pufendorf
    for t, s in TAB.items():
        for r in jl(f'{ROOT}/reuse/burlamaqui-droit-politique-1751__{t}.json')['rows']:
            if r['unit'].startswith('P4.9.') and r['status'] != 'rejected': chain.append((s, r))
    vrows = collections.defaultdict(list)   # Vattel's rows in II.12
    ids = {u['id'] for u in V}
    for t, s in VT.items():
        f = f'{ROOT}/reuse/vattel-1773__{t}.json'
        if not os.path.exists(f): continue
        for r in jl(f)['rows']:
            if r['unit'] in ids and r['status'] != 'rejected': vrows[r['unit']].append((s, r))
    def cap(t, n): return t if len(t) <= n else t[:n] + ' [... cut]'
    pdp_block = '=============== BURLAMAQUI, PRINCIPES DU DROIT POLITIQUE (1751), PART IV, CH. IX, WHOLE ===============\n' + \
        '\n'.join('--- %s ---\n%s\n' % (u['id'], u['text']) for u in P)
    chain_block = "=============== WHAT BURLAMAQUI IV.9 TAKES FROM GROTIUS AND PUFENDORF (the project's rows) ===============\n" + '\n'.join(
        '%s <- %s %s%s | %s | "%s"' % (r['unit'], s, r['locus'], ' (note)' if r.get('inNote') else '', r['label'], cap(r['passage'], 160)) for s, r in chain)
    chain_keys = {segkey(s, r) for s, r in chain}
    batches = [V[i:i + 8] for i in range(0, len(V), 8)]
    for b, us in enumerate(batches):
        keys = set(chain_keys)
        for u in us:
            for s, r in vrows[u['id']]:
                if s in ('GRO24', 'PUF34'): keys.add(segkey(s, r))
        keys = sorted(k for k in keys if k in SEG)
        out = [pdp_block, chain_block, '\n=============== VATTEL ===============\n']
        for u in us:
            out.append('--- VATTEL § %s ---\n%s\n' % (u['id'], u['text']))
            out.append("Vattel's rows for § %s (id | table | locus | label | status | Vattel's passage):\n%s\n" % (u['id'], '\n'.join(
                '  %s | %s | %s | %s | %s | "%s"' % (r['id'], s, r.get('toUnit') or r['locus'], r['label'], r['status'], cap(r['passage'], 140))
                for s, r in sorted(vrows[u['id']], key=lambda x: (x[0], str(x[1]['locus'])))) or '  none'))
        out.append('\n=============== GROTIUS AND PUFENDORF: THE SECTIONS AND NOTES NAMED ABOVE ===============\n')
        for k in keys:
            s = SEG[k]
            out.append('--- %s | %s, %s%s ---\n%s\n' % (k, NAME[s['src']], s['locus'], " (Barbeyrac's notes)" if s['notes'] else '', cap(s['text'], 6000)))
        text = '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
        open(os.path.join(O, 'in_%d.txt' % b), 'w').write(text)
        print('batch %d: %s-%s, %d sections, %d source segments, %d chars' % (b, us[0]['id'], us[-1]['id'], len(us), len(keys), len(text)))

else:
    F = [dict(x, batch=os.path.basename(f)) for f in sorted(glob.glob(os.path.join(O, 'out_*.json'))) for x in jl(f)['finds']]
    json.dump(F, open(os.path.join(O, 'finds.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(F), 'finds;', dict(collections.Counter(x['verdict'] for x in F)), dict(collections.Counter(x['nearest'] for x in F)))
    print('covered by a row', sum(1 for x in F if x.get('row')), '; sections with a right find', len({x['unit'] for x in F if x['verdict'] == 'right'}))

# apply <date> [--write]: the finds into the Vattel table for Burlamaqui's Droit politique.
#   A row a find covers gets audit {verdict, reason, date, statusWas, earlier}: right if a find is nearest Burlamaqui and right,
#   else weak (Vattel's wording is nearer Grotius, Pufendorf or Wolff, or Burlamaqui copies his source so closely that Vattel
#   could have either); weak match rows become possible. A find nearest Burlamaqui and right that no row covers becomes a row
#   of passes/additions.json (step B, status match). The built table in reuse/ and its count in catalogue.json follow.
if sys.argv[1] == 'apply':
    from merge_find import find
    date = sys.argv[2]; WRITE = '--write' in sys.argv; ED = 'vattel-1773'; TID = 'burlamaqui-droit-politique-1751'
    F = jl(os.path.join(O, 'finds.json'))
    bp = f'{ROOT}/reuse/{ED}__{TID}.json'; B = jl(bp); by = {r['id']: r for r in B['rows']}
    corr = jl(f'{ROOT}/editions/{ED}/corrections.json'); edits = {e['id']: e for e in corr.get('rowEdits', [])}
    add = jl(f'{ROOT}/editions/{ED}/passes/additions.json'); addby = {r['id']: r for r in add['rows']}
    cov = collections.defaultdict(list)
    for x in F:
        if x.get('row'): cov[int(x['row'])].append(x)
    st = collections.Counter()
    for rid, xs in sorted(cov.items()):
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
    ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX', 'XXI']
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
             'locus': '§ %s' % ROMAN[int(x['pdp'].split('.')[-1])] + LOCUS_EXTRA.get((x['unit'], x['pdp']), ''), 'page': 'BUR51%s.s%d' % (pg['vol'], pg['scan']), 'inNote': False,
             'label': x['label'], 'confidence': 0.55, 'status': 'match', 'step': 'B', 'passage': u['text'][fv[0]:fv[1]], 'source': p['text'][fp[0]:fp[1]],
             'toUnit': x['pdp'], 'toScore': 1.0, 'reason': x['evidence'], 'links': []}
        new_rows.append(r); nid += 1
        print('new row', r['id'], r['unit'], r['toUnit'], r['page'], r['label'], '|', r['passage'][:70])
    if WRITE:
        add['steps']['B'] = "Burlamaqui as intermediary: Claude Opus read Droit des gens II.12 against Burlamaqui's Droit politique IV.9, with the Grotius and Pufendorf it copies and Vattel's Wolff rows (tools/reuse_methods/pdp_chain.py)"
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
