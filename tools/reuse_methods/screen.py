# screen.py prepare | collect | apply <date> [--write]: the detector screen of the whole Droit des gens (reports/reuse-methods-vattel.md,
# changes 1-3). Pairs (Vattel §, source locus) that two or more of the six detectors find (work/rm: II.12-17; work/rm2: the rest;
# S, T, BLAST ungapped at identity >= 0.6, passim default and sensitive, LaBSE at cosine >= 0.7) and that no row of the five tables
# names, at any status, go to Claude Opus (SCREEN_PROMPT.md). The reader sees every link: Vattel's rows for the § in every table
# with their source passages, the other loci the detectors found on the same stretch, and what a Burlamaqui unit takes from Grotius
# and Pufendorf. Pairs of II.12-17 and the Burlamaqui units already read as intermediary (pdp_chain.py) are left out.
# prepare: work/rm/screen/in_<n>.txt and pairs.json. collect: work/rm/screen/items.json.
# apply: a pair judged right whose locus is the nearest link becomes a row (step D, passes/additions.json, status match, confidence
#   0.55); the built table in reuse/ and its count in catalogue.json follow. Weak and wrong pairs, and pairs whose nearer link is
#   another row or locus (the chain), are kept in the audit file only.
import sys, os, json, glob, collections, textwrap, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'transcription'))
from paths import ROOT, WORK
RM = [os.path.join(WORK, 'rm'), os.path.join(WORK, 'rm2')]
O = os.path.join(WORK, 'rm', 'screen'); os.makedirs(O, exist_ok=True)
def jl(p): return json.load(open(p, encoding='utf-8'))
ED = 'vattel-1773'
TAB = {'pufendorf-barbeyrac-1734': 'PUF34', 'grotius-barbeyrac-1724': 'GRO24', 'burlamaqui-droit-politique-1751': 'PDP51',
       'burlamaqui-1747': 'BUR47', 'wolff-jus-gentium-1749': 'JG49'}
OTHER = {'wolff-institutiones-1750': 'INST', 'wolff-jus-naturae-8-1748': 'JN8', 'formey-principes-1758': 'FOR58', 'montesquieu-esprit-des-loix-1749': 'MON49',
         'wicquefort-ambassadeur-1724': 'WIC24', 'vattel-questions-1762': 'VQ62'}
NAME = {'GRO24': "Grotius, Droit de la guerre et de la paix (Barbeyrac 1724)", 'PUF34': "Pufendorf, Droit de la nature et des gens (Barbeyrac 1734)",
        'PDP51': "Burlamaqui, Principes du droit politique (1751)", 'BUR47': "Burlamaqui, Principes du droit naturel (1747)", 'JG49': "Wolff, Jus gentium (1749)"}
def loc(s): return s.replace('|notes', '')
def key(src, r): return '%s:%s' % (src, r['locus']) if src in ('PUF34', 'GRO24') else '%s:%s' % (src, r.get('toUnit', ''))

def pairs():
    """{(v, locus key): {'m': set of detectors, 'hits': [(m, seg key, va, sa)]}} for the pairs found by 2+ detectors."""
    P = collections.defaultdict(lambda: {'m': set(), 'hits': []})
    keep = {'S': lambda h: True, 'T': lambda h: True, 'B_ungapped': lambda h: h['score'] >= 0.6, 'P_default': lambda h: True,
            'P_sensitive': lambda h: True, 'E': lambda h: h['score'] >= 0.7}
    short = {'S': 'S', 'T': 'T', 'B_ungapped': 'B', 'P_default': 'P', 'P_sensitive': 'Ps', 'E': 'E'}
    for d in RM:
        for f, ok in keep.items():
            for h in jl(os.path.join(d, 'hits_%s.json' % f))['hits']:
                if not ok(h): continue
                x = P[(h['v'], loc(h['s']))]; x['m'].add(short[f]); x['hits'].append((short[f], h['s'], h['va'], h.get('sa')))
    return {k: v for k, v in P.items() if len(v['m']) >= 2}

def rows_by_unit():
    R = collections.defaultdict(list); have = set()
    for t, s in list(TAB.items()) + list(OTHER.items()):
        f = f'{ROOT}/reuse/{ED}__{t}.json'
        if not os.path.exists(f): continue
        for r in jl(f)['rows']:
            if t in TAB: have.add((r['unit'], key(s, r)))
            if r['status'] != 'rejected': R[r['unit']].append((s, r))
    return R, have

if sys.argv[1] == 'prepare':
    PA = pairs(); R, have = rows_by_unit()
    # pairs already read as intermediary: II.12-17 x the Burlamaqui units of pdp_chain.py's groups
    from pdp_chain import SETS, inspec
    VU = {u['id']: u for u in jl(f'{ROOT}/editions/{ED}/text.json')['units']}
    read = set()
    for st in SETS.values():
        for chaps, specs in st['groups']:
            for v, u in VU.items():
                if u.get('div') == 'II' and u.get('chap') in chaps: read.add((v, specs))
    def was_read(v, k):
        return k.startswith('PDP51:') and any(v == rv and inspec(k[6:], sp) for rv, sp in read)
    todo = {k: x for k, x in PA.items() if k not in have and not was_read(*k)}
    print(len(PA), 'pairs found by 2+ detectors;', sum(1 for k in PA if k in have), 'in a table;', sum(1 for k in PA if k not in have and was_read(*k)),
          'read as intermediary;', len(todo), 'to read', dict(collections.Counter(k[1].split(':')[0] for k in todo)))
    SRC = {}
    for d in RM: SRC.update(jl(os.path.join(d, 'sources.json')))
    BR = collections.defaultdict(list)   # what a Burlamaqui unit takes from Grotius and Pufendorf
    for b, s in (('burlamaqui-droit-politique-1751', 'PDP51'), ('burlamaqui-1747', 'BUR47')):
        for t, ss in (('grotius-barbeyrac-1724', 'GRO24'), ('pufendorf-barbeyrac-1734', 'PUF34'), ('pufendorf-devoirs-barbeyrac-1756', 'DEV56')):
            f = f'{ROOT}/reuse/{b}__{t}.json'
            if os.path.exists(f):
                for r in jl(f)['rows']:
                    if r['status'] != 'rejected': BR['%s:%s' % (s, r['unit'])].append((ss, r))
    def cap(t, n): return t if len(t) <= n else t[:n] + ' [...]'
    def window(text, spans, pad=900, cap_=3500):
        if not spans: return cap(text, cap_)
        a = max(0, min(s[0] for s in spans) - pad); b = min(len(text), max(s[1] for s in spans) + pad)
        if b - a > cap_: b = a + cap_
        return ('[...] ' if a else '') + text[a:b] + (' [...]' if b < len(text) else '')
    order = list(VU)
    byv = collections.defaultdict(list)
    for (v, k), x in todo.items(): byv[v].append((k, x))
    allhits = collections.defaultdict(list)   # every 2+ pair on a §, for the other links
    for (v, k), x in PA.items(): allhits[v].append((k, x))
    secs = sorted(byv, key=order.index)
    batches, cur, size = [], [], 0
    for v in secs:
        n = len(VU[v]['text']) + 3000 * len(byv[v])
        if cur and (size + n > 70000 or sum(len(byv[w]) for w in cur) + len(byv[v]) > 14): batches.append(cur); cur, size = [], 0
        cur.append(v); size += n
    if cur: batches.append(cur)
    meta = {}
    for b, vs in enumerate(batches):
        out = []
        for v in vs:
            out.append('=============== VATTEL § %s ===============\n%s\n' % (v, VU[v]['text']))
            out.append("Vattel's rows for § %s (id | table | locus | label | status | Vattel's passage | source passage):\n%s\n" % (v, '\n'.join(
                '  %s | %s | %s | %s | %s | "%s" | "%s"' % (r['id'], s, r.get('toUnit') or r['locus'], r['label'], r['status'], cap(r['passage'], 140), cap(r.get('source', ''), 160))
                for s, r in sorted(R[v], key=lambda x: (x[0], str(x[1]['locus'])))) or '  none'))
            for k, x in sorted(byv[v]):
                pk = '%s|%s' % (v, k); meta[pk] = {'unit': v, 'locus': k, 'detectors': sorted(x['m']), 'batch': b}
                out.append('--- PAIR %s ---' % pk)
                out.append('Detectors: %s.' % ', '.join(sorted(x['m'])))
                for m, sk, va, sa in x['hits']:
                    if m == 'T': continue
                    out.append('  %s aligned: Vattel "%s" ~ source%s "%s"' % (m, cap(VU[v]['text'][va[0]:va[1]], 300), ' (notes)' if sk.endswith('|notes') else '',
                                                                          cap(SRC[sk]['text'][sa[0]:sa[1]], 300) if sa else ''))
                spans = [(va[0], va[1]) for m, sk, va, sa in x['hits'] if m != 'T']
                oth = sorted({k2 for k2, x2 in allhits[v] if k2 != k and any(min(va[1], b2) - max(va[0], a2) > 0 for m2, s2, (a2, b2), _ in x2['hits'] if m2 != 'T' for va in spans)})
                out.append('Other loci the detectors found on the same stretch of Vattel: %s' % (', '.join(oth) or 'none'))
                for sk in sorted({sk for m, sk, va, sa in x['hits']}):
                    sp = [sa for m, s2, va, sa in x['hits'] if s2 == sk and sa]
                    out.append('Source text, %s, %s%s:\n%s' % (NAME[sk.split(':')[0]], sk.split(':', 1)[1].replace('|notes', ''), " (Barbeyrac's notes)" if sk.endswith('|notes') else '',
                                                              window(SRC[sk]['text'], sp)))
                if BR.get(k):
                    out.append("What %s takes from Grotius and Pufendorf (the project's rows): %s" % (k, ' || '.join(
                        '%s %s%s: "%s"' % (s, r['locus'], ' (note)' if r.get('inNote') else '', cap(r['passage'], 120)) for s, r in BR[k][:12])))
                out.append('')
        text = '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
        open(os.path.join(O, 'in_%d.txt' % b), 'w').write(text)
        print('batch %d: %s-%s, %d sections, %d pairs, %d chars' % (b, vs[0], vs[-1], len(vs), sum(len(byv[v]) for v in vs), len(text)))
    json.dump(meta, open(os.path.join(O, 'pairs.json'), 'w'), ensure_ascii=False, indent=1)

elif sys.argv[1] == 'collect':
    meta = jl(os.path.join(O, 'pairs.json'))
    I = [dict(x, batch=os.path.basename(f)) for f in sorted(glob.glob(os.path.join(O, 'out_*.json'))) for x in jl(f)['items']]
    got = {x['key'] for x in I}
    print(len(I), 'items of', len(meta), 'pairs; missing', sorted(set(meta) - got)[:10], '; unknown', sorted(got - set(meta))[:10])
    for x in I: x.update({k: v for k, v in meta.get(x['key'], {}).items() if k not in x})
    json.dump(I, open(os.path.join(O, 'items.json'), 'w'), ensure_ascii=False, indent=1)
    print(dict(collections.Counter(x['verdict'] for x in I)), dict(collections.Counter((x['verdict'], x.get('nearest') == 'this') for x in I)))
    print(dict(collections.Counter((x['locus'].split(':')[0], x['verdict']) for x in I)))

if sys.argv[1] == 'apply':
    from merge_find import find
    date = sys.argv[2]; WRITE = '--write' in sys.argv
    I = jl(os.path.join(O, 'items.json'))
    VU = {u['id']: u for u in jl(f'{ROOT}/editions/{ED}/text.json')['units']}
    TID = {v: k for k, v in TAB.items()}
    WORKN = {'GRO24': 'Grotius-Barbeyrac, Le droit de la guerre et de la paix (1724)', 'PUF34': 'Pufendorf-Barbeyrac, Le droit de la nature et des gens (1734)',
             'PDP51': 'Burlamaqui, Principes du droit politique (1751)', 'BUR47': 'Burlamaqui, Principes du droit naturel (1747)'}
    ZOT = {'GRO24T1': 'S9FQXVJC', 'GRO24T2': 'LL8RR8X3', 'PUF34T1': 'L42CQ82S', 'PUF34T2': 'S7XSE8FS'}
    IA = {'GRO24T1': 'le-droit-de-la-guerre-t-1-grotius', 'GRO24T2': 'le-droit-de-la-guerre-t-2', 'PUF34T1': 'ledroitdelanatur01pufe', 'PUF34T2': 'ledroitdelanatur02pufe'}
    PAGES = {k: jl(os.path.join(WORK, 'corpus', '%s.json' % k))['pages'] for k in ('GRO24', 'PUF34')}
    BU = {'PDP51': {u['id']: u for u in jl(f'{ROOT}/editions/burlamaqui-droit-politique-1751/text.json')['units']},
          'BUR47': {u['id']: u for u in jl(f'{ROOT}/editions/burlamaqui-1747/text.json')['units']}}
    def roman(n):
        out = ''
        for v, c in ((50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
            while n >= v: out += c; n -= v
        return out
    def place(u, passage):
        for p, h in [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]:
            f = find(h, passage)
            if f: return [[p, f[0], f[1]]], h[f[0]:f[1]]
        return None, None
    def gp_source(k, locus, sp):
        """(locus, family, inNote, quoted text, page) of a passage of Barbeyrac's Grotius or Pufendorf in the pages of the locus."""
        base = locus.split(', n.')[0]
        for p in PAGES[k]:
            if not any(l == base or l.startswith(base + ',') for a, b, l in p['spans']) and not any(n['locus'].startswith(base) for n in p['notes']): continue
            for a, b, l in p['spans']:
                f = find(p['text'][a:b], sp)
                if f: return l, {'GRO24': 'G', 'PUF34': 'P'}[k], False, p['text'][a + f[0]:a + f[1]], p
            for n in p['notes']:
                f = find(n['text'], sp)
                if f: return n['locus'], ({'GRO24': 'G', 'PUF34': 'P'}[k] if n['by'] == 'author' else 'Bb'), True, n['text'][f[0]:f[1]], p
        return None
    tabs = {t: jl(f'{ROOT}/reuse/{ED}__{t}.json') for t in TAB}
    add = jl(f'{ROOT}/editions/{ED}/passes/additions.json')
    nid = max(max(r['id'] for r in add['rows']), max(r['id'] for f in glob.glob(f'{ROOT}/reuse/{ED}__*.json') for r in jl(f)['rows'])) + 1
    new, fail = [], []
    for x in I:
        if x['verdict'] != 'right' or x.get('nearest') != 'this': continue
        src, lk = x['locus'].split(':', 1); u = VU[x['unit']]
        at, vp = place(u, x['vattel_passage'])
        if not at: fail.append((x['key'], 'vattel passage')); continue
        r = {'id': nid, 'table': TID[src], 'unit': u['id'], 'at': at}
        if src in ('GRO24', 'PUF34'):
            s = gp_source(src, lk, x['source_passage'])
            if not s: fail.append((x['key'], 'source passage')); continue
            l, fam, innote, sp, p = s; vol, scan = p['id'].split('.p'); scan = int(scan)
            r.update({'family': fam, 'work': WORKN[src], 'locus': l, 'page': p['id'], 'inNote': innote})
            links = [['Zotero p. %d' % scan, 'zotero://open-pdf/library/items/%s?page=%d' % (ZOT[vol], scan)],
                     ['archive.org', 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA[vol], scan - 1)]]
        else:
            bu = BU[src][lk]; part, sp = None, None
            for pt, h in [('t', bu['text'])] + [('n', n['text']) for n in bu.get('notes', [])]:
                f = find(h, x['source_passage'])
                if f: part, sp = pt, h[f[0]:f[1]]; break
            if not sp: fail.append((x['key'], 'source passage')); continue
            pa, ch, n = re.match(r'P(\d)\.(\d+)\.(\d+)$', lk).groups()
            if src == 'PDP51':
                pg = bu['pages'][0]
                for o, vol, scan, printed in bu.get('pb', []):
                    if part == 't' and o <= f[0]: pg = {'vol': vol, 'scan': scan}
                r.update({'family': 'Bu', 'work': WORKN[src], 'locus': 'Part. %s ch. %s § %s' % (roman(int(pa)), roman(int(ch)), roman(int(n))),
                          'page': 'BUR51%s.s%d' % (pg['vol'], pg['scan']), 'inNote': part == 'n'})
                links = []
            else:
                scan = bu['pages'][0]['scan']
                for b in bu.get('pb', []):
                    if part == 't' and b[0] <= f[0]: scan = b[2]
                r.update({'family': 'Bu', 'work': WORKN[src], 'locus': 'Liv. %s ch. %s § %s' % (roman(int(pa)), roman(int(ch)), n), 'page': 'BUR47.p%d' % scan, 'inNote': part == 'n'})
                links = [['Zotero p. %d' % scan, 'zotero://open-pdf/library/items/XKNMUHV3?page=%d' % scan]]
        r.update({'label': x['label'], 'confidence': 0.55, 'status': 'match', 'step': 'D', 'passage': vp, 'source': sp})
        if src in ('PDP51', 'BUR47'): r.update({'toUnit': lk, 'toScore': 1.0})
        r.update({'reason': x['reason'], 'links': links})
        if any(o['unit'] == r['unit'] and o.get('passage') == r['passage'] and o.get('source') == r['source'] for o in tabs[r['table']]['rows']):
            fail.append((x['key'], 'duplicate')); continue
        new.append(r); nid += 1
        print('new row', r['id'], r['unit'], src, r['locus'], r['page'], r['label'], '|', r['passage'][:60])
    print(len(new), 'new rows', dict(collections.Counter(r['table'] for r in new)), '; failed', fail)
    if WRITE:
        add['steps']['D'] = ("Detector screen: pairs that two or more of six detectors (shared rare word runs, TF-IDF, BLAST, passim twice, LaBSE) found "
                             "and no table named, read by Claude Opus with every link of the chain (tools/reuse_methods/screen.py, reports/reuse-methods-vattel.md)")
        add['rows'] += new
        json.dump(add, open(f'{ROOT}/editions/{ED}/passes/additions.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        cp = f'{ROOT}/catalogue.json'; cat = jl(cp)
        for t, T in tabs.items():
            rs = [{k: v for k, v in r.items() if k != 'table'} for r in new if r['table'] == t]
            if not rs: continue
            T['rows'] += rs; T['steps'] = dict(T.get('steps', {}), D=add['steps']['D']); T['addedSteps'] = sorted(set(T.get('addedSteps', [])) | {'D'})
            with open(f'{ROOT}/reuse/{ED}__{t}.json', 'w', encoding='utf-8') as f: json.dump(T, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
            for e in cat['reuse']:
                if e['path'] == f'reuse/{ED}__{t}.json': e['rows'] = len(T['rows'])
        with open(cp, 'w', encoding='utf-8') as f: json.dump(cat, f, ensure_ascii=False, indent=2); f.write('\n')
        print('written')
