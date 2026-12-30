# sid_cite.py batches | write <date>: citation rows of Sidney's Discourses (1698) for the places of Grotius, De iure belli ac pacis
# (the collection's Amsterdam 1646 text), that Sidney names ("says Grotius", a note "De jur. bel. & pac. l. 2.") and gives in Latin or
# in English. Modelled on tools/transcription/car_cite.py. Sidney's notes give the book only, often the wrong one; the places were
# found by the words he gives (NAMED in tools/transcription/sid_div.py). A place the shared-wording screen already holds (a candidate
# of tools/transcription/sid_reuse.py) is left to that pass.
#  - batches: one batch for Claude Sonnet (CITE_PROMPT_SID.md): the Sidney unit (text and notes) and the Grotius section (text and
#    notes); work/sidney/cite/in/c01.txt, the reader writes work/sidney/cite/out/c01.json.
#  - write <date>: each verdict "row" becomes a row of step C, added to editions/sidney-discourses-1698/passes/additions.json for the
#    table grotius-de-jure-belli-1646 (ids 9500 + n), placed by tools/transcription/merge_find.py.
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
ED = 'sidney-discourses-1698'; TO = 'grotius-de-jure-belli-1646'; MODE = sys.argv[1]
D = os.path.join(WORK, 'sidney', 'cite'); os.makedirs(D + '/in', exist_ok=True); os.makedirs(D + '/out', exist_ok=True)
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
G = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', TO, 'text.json')))['units']}
NAMED = [('II.7.5', 'I.3.11'), ('III.31.5', 'I.3.11'), ('III.1.15', 'I.4.13'), ('II.30.16', 'I.4.13'), ('III.9.4', 'Prol.27'),
         ('III.10.4', 'I.4.7'), ('III.23.1', 'I.4.10'), ('III.29.5', 'II.18.2'), ('III.42.5', 'II.18.2')]
C = json.load(open(os.path.join(WORK, 'sidney', 'reuse', 'candidates.json')))
HAVE = {(c['unit'], c['pid']) for c in C if c['tid'] == TO}
ITEMS = [(u, g) for u, g in NAMED if (u, g) not in HAVE]


def show(u):
    t = u['text']; br = sorted(u.get('para', [])); cuts = [0] + br + [len(t)]
    return ' '.join(t[a:b] for a, b in zip(cuts, cuts[1:])) + ''.join('\n[note %s] %s' % (n.get('mark', ''), n['text']) for n in u.get('notes', []))


if MODE == 'batches':
    L = ['# Batch c01: %d citations' % len(ITEMS), '']
    for k, (u, g) in enumerate(ITEMS, 1):
        L += ['=============== C%02d: Sidney %s × Grotius %s ===============' % (k, u, g), 'SIDNEY, DISCOURSES CONCERNING GOVERNMENT (1698), %s:' % u,
              show(U[u]), '', '--- GROTIUS, DE IURE BELLI AC PACIS (1646), %s ---' % g, show(G[g]), '']
    fin = D + '/in/c01.txt'; fout = D + '/out/c01.json'
    open(fin, 'w').write('\n'.join(L))
    json.dump([{'id': 'C%02d' % k, 'unit': u, 'to': g} for k, (u, g) in enumerate(ITEMS, 1)], open(D + '/in/c01.json', 'w'))
    json.dump([{'task': 'Sidney 1698: citations of Grotius (c01, %d)' % len(ITEMS), 'model': 'Claude Sonnet', 'batch': 'c01', 'items': len(ITEMS),
                'in': fin, 'out': fout, 'prompt': 'Read %s/tools/transcription/CITE_PROMPT_SID.md and follow it. Input: %s. Output: %s.' % (ROOT, fin, fout)}],
              open(D + '/jobs_cite.json', 'w'), indent=1)
    print(len(ITEMS), 'citations')
elif MODE == 'write':
    DATE = sys.argv[2]
    ins = {it['id']: it for it in json.load(open(D + '/in/c01.json'))}
    rows = []
    for v in json.load(open(D + '/out/c01.json'))['items']:
        it = ins[v['id']]
        if not v.get('row'): continue
        u = U[it['unit']]; g = G[it['to']]
        parts = [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]
        at = None
        for part, t in parts:
            a = find(t, v.get('sidney_passage', ''))
            if a: at = (part, a); break
        gt = g['text'] + ''.join(' ' + n['text'] for n in g.get('notes', []))
        b = find(gt, v.get('source_passage', ''))
        if not at or not b: print('not placed', v['id'], bool(at), bool(b)); continue
        part, a = at; t = dict(parts)[part]
        rows.append({'table': TO, 'id': 9500 + len(rows), 'unit': it['unit'], 'at': [[part, a[0], a[1]]], 'family': 'G',
                     'work': 'Grotius, De iure belli ac pacis', 'locus': it['to'], 'toUnit': it['to'], 'page': '', 'inNote': part != 't',
                     'label': v.get('label', 'citation'), 'confidence': round(float(v.get('confidence', 0.8)), 2), 'status': 'match', 'step': 'C',
                     'passage': t[a[0]:a[1]], 'source': gt[b[0]:b[1]], 'reason': v.get('reason', ''),
                     'links': [['De iure belli ac pacis %s' % it['to'], '?ed=%s#%s' % (TO, it['to'])]],
                     'review': {'step': 'C', 'verdict': 'keep', 'confidence': round(float(v.get('confidence', 0.8)), 2), 'reason': v.get('reason', ''), 'date': DATE}})
    fn = os.path.join(ROOT, 'editions', ED, 'passes', 'additions.json')
    P = json.load(open(fn)) if os.path.exists(fn) else {'format': 'nle-pass/1', 'edition': ED, 'rows': []}
    P['rows'] = [r for r in P['rows'] if r.get('step') != 'C' or r.get('table') != TO] + rows
    P.setdefault('steps', {})['C'] = ('Citation: Sidney names Grotius and gives his words in Latin or English; the section found by his words '
                                      '(tools/transcription/sid_cite.py), read by Claude Sonnet (CITE_PROMPT_SID.md)')
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    json.dump(P, open(fn, 'w'), ensure_ascii=False, indent=1)
    print(len(rows), 'rows')
