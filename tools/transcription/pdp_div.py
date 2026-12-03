# pdp_div.py: the divergence layer of Burlamaqui's Principes du droit politique (1751) against Barbeyrac's Pufendorf (DNG 1734,
# Devoirs 1756) and Grotius (1724), with Barbeyrac's notes.
#   pdp_div.py screen <out dir> [units per batch]: screen batches (PDP_DIV_SCREEN_PROMPT.md). Items: the §§ with a reuse row
#     (match or possible) in the pass files. Candidates: the source segments of the §'s own rows (a section's text or its notes),
#     at most 4 (most rows first), each cut at 2500 characters. Every segment, whole: <work>/pdp_reuse/segments.json.
#   pdp_div.py verify <screen dir> <out dir>: the flagged pairs (same question, diverges or partly, confidence >= 0.5) in batches of
#     8 for PDP_DIV_VERIFY_PROMPT.md, each with the whole segment (cut at 15000 characters).
#   pdp_div.py write <verify dir> <date> [--write]: the kept verdicts (confidence >= 0.5) ->
#     editions/burlamaqui-droit-politique-1751/passes/divergences-<text id>.json (nle-pass/1, items of the comments layer).
import sys, os, re, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
ED = 'burlamaqui-droit-politique-1751'; MODE = sys.argv[1]
# screen --notes-only <out>: only the §§ that have rows to Barbeyrac's notes, with those note segments (a supplement to a
# screen built before the note segments were found)
NOTES_ONLY = '--notes-only' in sys.argv
if NOTES_ONLY: sys.argv.remove('--notes-only')
SEG = json.load(open(os.path.join(WORK, 'pdp_reuse', 'segments.json'))); PAGES = json.load(open(os.path.join(WORK, 'pdp_reuse', 'pages.json')))
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units'] if u['kind'] == 'section'}
TID = {'PUF34': 'pufendorf-barbeyrac-1734', 'DEV56': 'pufendorf-devoirs-barbeyrac-1756', 'GRO24': 'grotius-barbeyrac-1724'}
TITLE = {'PUF34': 'Droit de la nature et des gens', 'DEV56': "Devoirs de l'homme et du citoyen", 'GRO24': 'Droit de la guerre et de la paix'}
ORDER = list(U)
cap = lambda t, n: t if len(t) <= n else t[:n] + ' [...]'

if MODE == 'screen':
    out = sys.argv[2]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 8; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    own = collections.defaultdict(list); lab = collections.defaultdict(list)
    for k, tid in TID.items():
        fn = os.path.join(ROOT, 'editions', ED, 'passes', tid + '.json')
        if not os.path.exists(fn): continue
        for r in json.load(open(fn))['rows']:
            sid = '%s:%s%s' % (k, r['locus'], '|notes' if r.get('sourcePart') == 'barbeyrac_note' else '')   # a note segment's locus names its note
            if sid in SEG and sid not in own[r['unit']]: own[r['unit']].append(sid)
            lab[(r['unit'], sid)].append(r['label'])
    items = []
    for uid in ORDER:
        if uid not in own: continue
        # the §'s own source segments, most rows first, at most four (the neighbours' segments are left out: the PDP copies
        # its sources closely, and its §§ have many rows)
        cnt = collections.Counter({c: len(lab[(uid, c)]) for c in own[uid] if not NOTES_ONLY or c.endswith('|notes')})
        if not cnt: continue
        cand = [c for c, _ in cnt.most_common(4)]; why = {c: 'own rows' for c in cand}; u = U[uid]
        items.append({'burlamaqui_id': uid, 'burlamaqui_text': u['text'],
                      'candidates': [{'key': c, 'source': SEG[c]['src'], 'locus': SEG[c]['locus'] + (" (Barbeyrac's notes)" if SEG[c]['notes'] else ''), 'text': cap(SEG[c]['text'], 2500), 'reuse': lab.get((uid, c), []), 'why': why[c]} for c in cand]})
    for b in range(0, len(items), per): json.dump(items[b:b + per], open('%s/in/%s%03d.json' % (out, 'n' if NOTES_ONLY else 'd', b // per), 'w'), ensure_ascii=False)
    print(len(items), 'items;', sum(len(x['candidates']) for x in items), 'pairs;', (len(items) + per - 1) // per, 'batches')
    sys.exit()

if MODE == 'verify':
    sd, out = sys.argv[2:4]; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    items, seen, st = [], set(), collections.Counter()
    for f in sorted(glob.glob(sd + '/out/d*.json')) + sorted(glob.glob(sd + '/out/n*.json')):
        for it in json.load(open(f))['items']:
            it['wolff_id'] = it.get('burlamaqui_id', it.get('wolff_id'))
            for pr in it.get('pairs', []):
                st[pr.get('relation') if pr.get('same_question') else 'other'] += 1
                if not pr.get('same_question') or pr.get('relation') not in ('diverges', 'partly'): continue
                if float(pr.get('confidence', 0)) < 0.5 or pr.get('key') not in SEG or (it['wolff_id'], pr['key']) in seen: continue
                seen.add((it['wolff_id'], pr['key'])); u = U[it['wolff_id']]
                items.append({'burlamaqui_sec': u['id'], 'burlamaqui_text': u['text'], 'source_ref': pr['key'], 'source_text': cap(SEG[pr['key']]['text'], 15000),
                              'screen': {x: pr.get(x, '') for x in ('relation', 'source_answer', 'burlamaqui_answer', 'source_passage', 'burlamaqui_passage')} | {'question': it.get('question', '')}})
    for b in range(0, len(items), 8): json.dump(items[b:b + 8], open('%s/in/v%03d.json' % (out, b // 8), 'w'), ensure_ascii=False)
    print(dict(st), ';', len(items), 'flagged;', (len(items) + 7) // 8, 'batches')
    sys.exit()

vd, DATE = sys.argv[2:4]
ZOT = {'GRO24T1': 'S9FQXVJC', 'GRO24T2': 'LL8RR8X3', 'PUF34T1': 'L42CQ82S', 'PUF34T2': 'S7XSE8FS'}
IA = {'GRO24T1': 'le-droit-de-la-guerre-t-1-grotius', 'GRO24T2': 'le-droit-de-la-guerre-t-2', 'PUF34T1': 'ledroitdelanatur01pufe',
      'PUF34T2': 'ledroitdelanatur02pufe', 'DEV56T1': 'bub_gb_dDKCHraV9BoC', 'DEV56T2': 'bub_gb_unXpgRJJud0C'}
def page_of(sid, off):
    pg = PAGES[sid][0][1]
    for o, pid in PAGES[sid]:
        if o <= off: pg = pid
    return pg
def links(pg):
    vol, scan = pg.split('.p'); scan = int(scan)
    out = [['Zotero p. %d' % scan, 'zotero://open-pdf/library/items/%s?page=%d' % (ZOT[vol], scan)]] if vol in ZOT else []
    return out + ([['archive.org', 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA[vol], scan - 1)]] if vol in IA else [])
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
def rom(s_):
    n = 0
    for i, c in enumerate(s_):
        v_ = ROM[c]; n += -v_ if i + 1 < len(s_) and ROM[s_[i + 1]] > v_ else v_
    return n
def source_id(k, loc):
    m = re.match(r'Liv\. ([IVX]+) ch\. ([IVXLC]+) § (\d+)$', loc)
    if m: return '%s.%d.%d.%s' % (k, rom(m.group(1)), rom(m.group(2)), m.group(3))
    m = re.match(r'Discours préliminaire § (\d+)$', loc)
    return '%s.Prol.%s' % (k, m.group(1)) if m else k + '.' + loc
ins = {(it['burlamaqui_sec'], it['source_ref']): it for f in sorted(glob.glob(vd + '/in/v*.json')) for it in json.load(open(f))}
items, fails, seen = [], collections.Counter(), set()
for f in sorted(glob.glob(vd + '/out/v*.json')):
    for v in json.load(open(f))['items']:
        if v.get('verdict') != 'keep': fails['rejected'] += 1; continue
        if float(v.get('confidence', 0)) < 0.5: fails['below 0.5'] += 1; continue
        key = (v['burlamaqui_sec'], v['source_ref'])
        if key not in ins or key in seen: fails['unknown or repeated pair'] += 1; continue
        seen.add(key); u = U[v['burlamaqui_sec']]; s = SEG[v['source_ref']]
        a = find(u['text'], v.get('burlamaqui_passage', '')); b = find(s['text'], v.get('source_passage', ''))
        if not a: fails['burlamaqui passage'] += 1; continue
        if not b: fails['source passage'] += 1; continue
        pg = page_of(v['source_ref'], b[0])
        k = s['src']; fam = 'Bb' if s['notes'] else ('G' if k == 'GRO24' else 'P')
        loc = '%s, %s' % (TITLE[k], s['locus']) + (", Barbeyrac's notes" if s['notes'] else '')
        it = {'unit': u['id'], 'text': TID[k], 'locus': loc, 'sourceId': source_id(k, s['locus']) + ('.notes' if s['notes'] else ''),
              'relation': v['relation'], 'severity': int(v['severity']), 'question': (v.get('question') or ins[key]['screen']['question']).strip(),
              'comment': v['comment'].strip(), 'passage': u['text'][a[0]:a[1]], 'sourcePassage': s['text'][b[0]:b[1]],
              'confidence': round(float(v['confidence']), 2), 'family': fam, 'links': links(pg)}
        if s['notes']: it['author'] = 'Barbeyrac'
        items.append(it)
order = {uid: i for i, uid in enumerate(ORDER)}
items.sort(key=lambda d: (order[d['unit']], -d['severity']))
print(len(items), 'items', dict(collections.Counter(d['relation'] for d in items)), 'severity', dict(collections.Counter(d['severity'] for d in items)), 'dropped', dict(fails))
if '--write' in sys.argv:
    for k, tid in TID.items():
        its = [d for d in items if d['text'] == tid]
        if not its: continue
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': DATE,
             'source': '%s, trad. Barbeyrac, with his notes, from the transcription: pairs screened by Claude Sonnet on the §§ with a reuse row, kept or rejected by Claude Opus' % {'PUF34': 'Pufendorf, Le droit de la nature et des gens (1734)', 'DEV56': "Pufendorf, Les devoirs de l'homme et du citoyen (1756 printing)", 'GRO24': 'Grotius, Le droit de la guerre et de la paix (1724)'}[k],
             'items': its}
        json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-%s.json' % tid), 'w'), ensure_ascii=False, indent=1)
    print('written')
