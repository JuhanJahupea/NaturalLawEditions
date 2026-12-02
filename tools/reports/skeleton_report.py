# skeleton_report.py <A text id> <B text id>: data report on the skeleton map skeleton/<a>__<b>.json, with a dot plot:
# reports/skeleton-<a>__<b>.md and .svg. Where a reuse table reuse/<a>__<b>.json exists, it joins the map with its match
# rows (four-way table) and, for vattel-1773 x wolff-jus-gentium-1749, measures the map against the rows (calibration)
# and against a hand-made paragraph table of the Préliminaires and the Prolegomena.
import sys, os, re, json, collections, html, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A_ID, B_ID = sys.argv[1], sys.argv[2]
M = json.load(open(os.path.join(ROOT, 'skeleton', '%s__%s.json' % (A_ID, B_ID))))
SA = [n for n in json.load(open(os.path.join(ROOT, 'skeleton', A_ID + '.json')))['nodes'] if n['level'] == 3]
SB = [n for n in json.load(open(os.path.join(ROOT, 'skeleton', B_ID + '.json')))['nodes'] if n['level'] == 3]
ia = {n['id']: i for i, n in enumerate(SA)}; ib = {n['id']: i for i, n in enumerate(SB)}
# the aligned B index of every A section inside a block: its own pair, or interpolated between the pairs around it
aligned = {}
for bl in M['blocks']:
    pts = sorted((ia[a], ib[b]) for a, b, _ in bl['pairs'])
    for (a0, b0), (a1, b1) in zip(pts, pts[1:] + [pts[-1]]):
        for a in range(a0, (a1 if a1 > a0 else a0) + 1):
            aligned.setdefault(a, round(b0 + (b1 - b0) * (a - a0) / (a1 - a0)) if a1 > a0 else b0)
rows = collections.defaultdict(list)
# a unit id of the later text's edition as its skeleton id, where they differ (Wolff: JG.777 and Prol.5 are § 777 and § 5)
SKID = {'wolff-jus-gentium-1749': lambda x: re.sub(r'^(?:JG|Prol)\.(\d+)$', r'§ \1', x)}
RT = os.path.join(ROOT, 'reuse', '%s__%s.json' % (A_ID, B_ID))
if os.path.exists(RT):
    for r in json.load(open(RT))['rows']:
        loc = re.sub(r',\s*n\..*$', '', (r.get('locus') or '').strip())       # a note's locus counts for its §
        u = SKID.get(A_ID, lambda x: x)(r['unit'])
        if r.get('status') == 'match' and u in ia and loc in ib:
            rows[ia[u]].append(ib[loc])
TOL = 3
cls = collections.Counter(); per = {}
for i in range(len(SA)):
    blk = i in aligned; rr = rows.get(i, [])
    if blk and any(abs(b - aligned[i]) <= TOL for b in rr): c = (True, 'aligned')
    elif rr: c = (blk, 'elsewhere')
    else: c = (blk, 'none')
    cls[c] += 1; per[i] = c
# chapters of B (for the calibration): for the Jus gentium, the chapter of a §
BCH = {}
for n in json.load(open(os.path.join(ROOT, 'skeleton', B_ID + '.json')))['nodes']:
    if n['level'] == 3: BCH[ib[n['id']]] = n['parent']
calib = {}
if rows:
    byA = collections.defaultdict(list)
    for i, n in enumerate(SA): byA[n['parent']].append(i)
    agree = tot = 0
    for ch, ii in byA.items():
        ref = collections.Counter(BCH[b] for i in ii for b in rows.get(i, []))
        ali = collections.Counter(BCH[aligned[i]] for i in ii if i in aligned)
        if ref and ali:
            tot += 1; agree += ref.most_common(1)[0][0] == ali.most_common(1)[0][0]
    withrow = [i for i in rows]
    near = sum(1 for i in withrow if i in aligned and any(abs(b - aligned[i]) <= 10 for b in rows[i]))
    calib = {'chapters': tot, 'chapterAgree': agree, 'sectionsWithRow': len(withrow),
             'withRowInBlock': sum(1 for i in withrow if i in aligned), 'within10': near}
HAND = {}
if A_ID == 'vattel-1773' and B_ID == 'wolff-jus-gentium-1749':   # the hand table: Préliminaires § -> Prolegomena §§ (borrowed or changed)
    HAND = {1: [2], 2: [2, 3], 3: [1], 4: [2], 5: [3], 6: [3], 7: [4], 8: [5], 9: [6], 10: [7], 11: [7], 12: [8], 13: [12], 15: [9],
            16: [15], 17: [4], 18: [16], 19: [17, 18], 20: [6], 21: [22], 22: [13], 23: [14], 24: [23], 25: [24], 27: [25, 26]}
hand = []
for n, ss in HAND.items():
    i = ia.get('Prelim.%d' % n)
    al = aligned.get(i)
    got = int(SB[al]['id'][2:]) if al is not None else None
    hand.append((n, ss, got, got is not None and any(abs(got - s) <= 1 for s in ss)))
# --- SVG dot plot
W, H, PAD = 900, 880, 60
sx = lambda i: PAD + i * (W - PAD - 10) / max(1, len(SA) - 1)
sy = lambda j: PAD + j * (H - PAD - 30) / max(1, len(SB) - 1)
esc = lambda t: html.escape(t, quote=True)
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="sans-serif" font-size="11">' % (W, H, W, H),
       '<rect width="100%" height="100%" fill="#fff"/>']
prev = None
for j, n in enumerate(SB):
    if n['parent'] != prev:
        svg.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="#ddd"/><text x="%d" y="%.1f" fill="#888">%s</text>' % (PAD, W - 10, sy(j), sy(j), 22, sy(j) + 4, esc(n['parent'])))
        prev = n['parent']
prev = None; lastx = -99
for i, n in enumerate(SA):
    d = n['id'].split('.')[0]
    if d != prev:
        svg.append('<line y1="%d" y2="%d" x1="%.1f" x2="%.1f" stroke="#ddd"/>' % (PAD, H - 30, sx(i), sx(i)))
        if sx(i) - lastx > 28: svg.append('<text y="%d" x="%.1f" fill="#888">%s</text>' % (PAD - 8, sx(i) + 2, esc(d))); lastx = sx(i)
        prev = d
best = {}
for a, b, s in M['anchors']:
    if a not in best or s > best[a][1]: best[a] = (b, s)
for a, (b, s) in best.items():
    svg.append('<circle cx="%.1f" cy="%.1f" r="1.3" fill="#c8c8c8"/>' % (sx(ia[a]), sy(ib[b])))
for i, bb in rows.items():
    for b in bb:
        near = i in aligned and abs(b - aligned[i]) <= TOL
        if not near:
            svg.append('<circle cx="%.1f" cy="%.1f" r="1.6" fill="#e08a1e"><title>%s | %s (reuse row, not at the aligned place)</title></circle>' % (sx(i), sy(b), esc(SA[i]['id']), esc(SB[b]['id'])))
for bl in M['blocks']:
    for a, b, s in bl['pairs']:
        i, j = ia[a], ib[b]; withw = any(abs(x - j) <= TOL for x in rows.get(i, []))
        col = '#2a7f3f' if withw else '#2b59c3'
        svg.append('<circle cx="%.1f" cy="%.1f" r="2.2" fill="%s"><title>%s: %s | %s: %s (cos %.2f)</title></circle>' % (sx(i), sy(j), col, esc(a), esc(SA[i]['label'][:80]), esc(b), esc((SB[j].get('labelFr') or SB[j]['label'])[:80]), s))
svg.append('<text x="%d" y="%d">%s sections →</text><text x="14" y="%d" text-anchor="end" transform="rotate(-90 14 %d)">%s sections ↓</text>' % (PAD, H - 8, esc(A_ID), PAD + 10, PAD + 10, esc(B_ID)))
for k, (col, lab) in enumerate((('#c8c8c8', 'nearest by label'), ('#2b59c3', 'block, no reuse row'), ('#2a7f3f', 'block confirmed by a reuse row'), ('#e08a1e', 'reuse row away from the aligned place'))):
    x = W - 260; y = PAD + 30 + k * 16
    svg.append('<circle cx="%d" cy="%d" r="4" fill="%s"/><text x="%d" y="%d">%s</text>' % (x, y, col, x + 10, y + 4, esc(lab)))
svg.append('</svg>')
base = 'skeleton-%s__%s' % (A_ID, B_ID)
open(os.path.join(ROOT, 'reports', base + '.svg'), 'w').write('\n'.join(svg))
# --- report
md = ['# Skeleton map: %s against %s' % (A_ID, B_ID), '',
      '*Data report, generated by `tools/reports/skeleton_report.py` on %s from `skeleton/%s__%s.json`.*' % (datetime.date.today().isoformat(), A_ID, B_ID), '',
      '![Each dot is a section of %s (horizontal) set against a section of %s (vertical). Grey: its nearest section by label. Blue: a pair inside a block of the skeleton map, with no reuse row there. Green: a block pair that a reuse row confirms. Orange: a reuse row away from the aligned place.](%s.svg)' % (A_ID, B_ID, base), '',
      'The map compares printed labels and first sentences only; it does not read the reuse tables. %s has %d sections, %s %d. %d chains passed the minimum score; %d of them beat 99 per cent of %d shuffles of %s\'s order (cut %.2f). Cut where they jump more than %d sections, they give %d blocks. %d of the blocks go back in %s against the block before them.' % (
          A_ID, len(SA), B_ID, len(SB), M.get('chains', 0), M.get('chainsKept', 0), M['method']['shuffles'], B_ID, M['method']['cut99'], M['method'].get('jump', 0), len(M['blocks']), sum(b['transposed'] for b in M['blocks']), B_ID), '',
      '%d of %d sections of %s lie in a block; %d of %d sections of %s lie in a block\'s span.' % (len(aligned), len(SA), A_ID, len(SB) - len(M['omissions']), len(SB), B_ID), '']
if rows:
    md += ['| | Row to the aligned place (±%d) | Row elsewhere | No row |' % TOL, '|---|---|---|---|',
           '| In a block | %d | %d | %d |' % (cls[(True, 'aligned')], cls[(True, 'elsewhere')], cls[(True, 'none')]),
           '| Not in a block | – | %d | %d |' % (cls[(False, 'elsewhere')], cls[(False, 'none')]), '',
           'Rows: the match rows of `reuse/%s__%s.json` that name a section of %s (a note counts for its section).' % (A_ID, B_ID, B_ID), '']
if calib:
    md += ['## Against the reuse rows', '',
           '- Chapters: in %d of %d chapters of %s with both a match row and an aligned section, the main chapter of %s by the map is the main chapter by the rows (%.0f%%).' % (calib['chapterAgree'], calib['chapters'], A_ID, B_ID, 100 * calib['chapterAgree'] / max(1, calib['chapters'])),
           '- Sections: %d sections have a match row. %d of them lie in a block. For %d (%.0f%% of the %d) the aligned § is within 10 §§ of a row\'s §.' % (calib['sectionsWithRow'], calib['withRowInBlock'], calib['within10'], 100 * calib['within10'] / max(1, calib['sectionsWithRow']), calib['sectionsWithRow']), '']
if hand:
    ok = sum(1 for h in hand if h[3]); md += ['## Against the hand table of the Préliminaires', '',
        'A paragraph table made by hand (2026-10-31) pairs %d paragraphs of the Préliminaires with paragraphs of Wolff\'s Prolegomena as borrowed or changed. The map puts %d of them within one § of the hand table\'s §; %d have no aligned §.' % (len(hand), ok, sum(1 for h in hand if h[2] is None)), '',
        '| Prelim. § | Hand table | Map |', '|---|---|---|'] + ['| %d | %s | %s |' % (n, ', '.join('§ %d' % s for s in ss), ('§ %d' % g) if g else '–') for n, ss, g, _ in hand] + ['']
import glob as _g
au = sorted(_g.glob(os.path.join(ROOT, 'audit', 'skeleton-%s__%s-*.json' % (A_ID, B_ID))))
if au:
    V = collections.Counter(v['verdict'] for v in json.load(open(au[-1]))['verdicts']); n = sum(V.values())
    md += ['## Accuracy', '', 'Claude Opus read a random sample of %d aligned pairs from the blocks (labels, first sentences, chapter titles; `%s`): same topic %d, a part of it (narrower or broader) %d, a neighbouring topic %d, another topic %d. The French renderings of Wolff\'s labels were wrong in %d.' % (
        n, os.path.relpath(au[-1], ROOT), V['same'], V['narrower'] + V['broader'], V['related'], V['different'], sum(1 for v in json.load(open(au[-1]))['verdicts'] if v.get('frWrong'))), '']
md += ['## Limits', '', '- The labels are the printed summaries; where a section has none, its first sentence. For a Latin text the labels and first sentences were put into French by a model reader (`tools/skeleton/SKELETON_FR_PROMPT.md`); matching rests on that rendering.',
       '- Matching is by shared vocabulary of short strings. Two labels of one topic in different words can be missed; generic labels can match by chance, which the shuffle test controls only at the level of whole chains.',
       '- Method parameters: %s.' % ', '.join('%s %s' % (k, v) for k, v in M['method'].items())]
open(os.path.join(ROOT, 'reports', base + '.md'), 'w').write('\n'.join(md) + '\n')
print('\n'.join(md[6:40]))
