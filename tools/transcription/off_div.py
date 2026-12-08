# off_div.py: the divergence layer of Pufendorf's De officio (Lund 1673) against Barbeyrac's French of his De jure naturae et
# gentium (PUF34, from the second edition of 1688) and of Grotius (GRO24).
#   off_div.py screen <out dir> [units per batch]: screen batches (LEAN_DIV_SCREEN_PROMPT_OFF.md). Items: the units with a reuse
#     row (match or possible) in the pass files. Candidates: the source segments of the unit's own rows, at most 4 (most rows
#     first), each cut at 3000 characters. Writes <out>/in/dNNN.txt (the reader's input) and dNNN.json (the items).
#   off_div.py verify <screen dir> <out dir> [min confidence, default 0.5]: the flagged pairs (same question, diverges or partly,
#     confidence >= min) in batches of 8 for LEAN_DIV_VERIFY_PROMPT_OFF.md, each with the whole segment (cut at 15000 characters):
#     <out>/in/vNNN.txt and .json. De officio 1673 used 0.3: the screen cuts segments at 3000 characters, and its readers lowered
#     their confidence where the cut hid the rest of the source. Five of the 13 pairs the verify kept had screen confidence below 0.5.
#   off_div.py write <verify dir> <date> [--write]: the kept verdicts (confidence >= 0.5) ->
#     editions/pufendorf-de-officio-1673/passes/divergences-<text id>.json (nle-pass/1, items of the comments layer).
import sys, os, re, json, glob, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
import off_map as M
ED = 'pufendorf-de-officio-1673'; MODE = sys.argv[1]
SEG = json.load(open(os.path.join(WORK, 'off_reuse', 'segments.json'))); PAGES = json.load(open(os.path.join(WORK, 'off_reuse', 'pages.json')))
FA = json.load(open(os.path.join(WORK, 'off_reuse', 'fr_align.json')))
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units'] if u['kind'] in ('section', 'front')}
TID = {'PUF34': 'pufendorf-barbeyrac-1734', 'GRO24': 'grotius-barbeyrac-1724'}
TITLE = {'PUF34': 'Droit de la nature et des gens', 'GRO24': 'Droit de la guerre et de la paix'}
NAME = {'PUF34': 'Pufendorf, Le droit de la nature et des gens (Barbeyrac 1734)', 'GRO24': 'Grotius, Le droit de la guerre et de la paix (Barbeyrac 1724)'}
ORDER = list(U)
cap = lambda t, n: t if len(t) <= n else t[:n] + ' [... cut]'
def wrap(out): return '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
def seg_block(key, n): s = SEG[key]; return '--- SEGMENT %s ---\n[%s, %s]\n%s\n' % (key, NAME[s['src']], s['locus'], cap(s['text'], n))

if MODE == 'screen':
    out = sys.argv[2]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 8; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    own = collections.defaultdict(collections.Counter); lab = collections.defaultdict(list)
    for k, tid in TID.items():
        fn = os.path.join(ROOT, 'editions', ED, 'passes', tid + '.json')
        if not os.path.exists(fn): continue
        for r in json.load(open(fn))['rows']:
            sid = '%s:%s' % (k, r['locus'])
            if sid in SEG: own[r['unit']][sid] += 1; lab[(r['unit'], sid)].append(r['label'])
    items = [{'unit': uid, 'text': U[uid]['text'], 'french': FA.get(uid, {}).get('fr', ''),
              'candidates': [{'key': c, 'reuse': lab[(uid, c)]} for c, _ in own[uid].most_common(4)]} for uid in ORDER if own.get(uid)]
    for b in range(0, len(items), per):
        its = items[b:b + per]; name = 'd%03d' % (b // per); o = []
        for k, it in enumerate(its):
            o.append('=============== ITEM %d: %s ===============\nPUFENDORF, DE OFFICIO (Latin, 1673):\n%s\n' % (k + 1, it['unit'], it['text']))
            o.append("BARBEYRAC'S FRENCH OF THIS § (Devoirs, 1756; for orientation only, do not quote it):\n%s\n" % cap(it['french'], 4000))
            for c in it['candidates']: o.append(seg_block(c['key'], 3000).replace('\n', ' (reuse rows already found: %s)\n' % ', '.join(c['reuse']), 1))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(len(items), 'items;', sum(len(x['candidates']) for x in items), 'pairs;', (len(items) + per - 1) // per, 'batches')
    sys.exit()

if MODE == 'verify':
    sd, out = sys.argv[2:4]; MINC = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    items, seen, st = [], set(), collections.Counter()
    for f in sorted(glob.glob(sd + '/out/d*.json')):
        for it in json.load(open(f))['items']:
            uid = it.get('unit') or it.get('pufendorf_id')
            for pr in it.get('pairs', []):
                st[pr.get('relation') if pr.get('same_question') else 'other'] += 1
                if not pr.get('same_question') or pr.get('relation') not in ('diverges', 'partly'): continue
                if float(pr.get('confidence', 0)) < MINC or pr.get('key') not in SEG or uid not in U or (uid, pr['key']) in seen: continue
                seen.add((uid, pr['key']))
                items.append({'unit': uid, 'source_ref': pr['key'], 'screen': {x: pr.get(x, '') for x in ('relation', 'source_answer', 'pufendorf_answer')} | {'question': it.get('question', '')}})
    for b in range(0, len(items), 8):
        its = items[b:b + 8]; name = 'v%03d' % (b // 8); o = []
        for k, it in enumerate(its):
            sc = it['screen']
            o.append('=============== ITEM %d: %s × %s ===============\nPUFENDORF, DE OFFICIO (Latin, 1673):\n%s\n' % (k + 1, it['unit'], it['source_ref'], U[it['unit']]['text']))
            o.append("BARBEYRAC'S FRENCH OF THIS § (Devoirs, 1756; for orientation only, do not quote it):\n%s\n" % cap(FA.get(it['unit'], {}).get('fr', ''), 4000))
            o.append(seg_block(it['source_ref'], 15000))
            o.append('FIRST READER (check it; do not trust it): question: %s | relation: %s\nsource answer: %s\nPufendorf 1673 answer: %s\n' % (
                sc.get('question', ''), sc.get('relation', ''), sc.get('source_answer', ''), sc.get('pufendorf_answer', '')))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(dict(st), ';', len(items), 'flagged;', (len(items) + 7) // 8, 'batches')
    sys.exit()

vd, DATE = sys.argv[2:4]
ZOT = {'GRO24T1': 'S9FQXVJC', 'GRO24T2': 'LL8RR8X3', 'PUF34T1': 'L42CQ82S', 'PUF34T2': 'S7XSE8FS'}
IA = {'GRO24T1': 'le-droit-de-la-guerre-t-1-grotius', 'GRO24T2': 'le-droit-de-la-guerre-t-2', 'PUF34T1': 'ledroitdelanatur01pufe', 'PUF34T2': 'ledroitdelanatur02pufe'}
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
ins = {(it['unit'], it['source_ref']): it for f in sorted(glob.glob(vd + '/in/v*.json')) for it in json.load(open(f))}
items, fails, seen = [], collections.Counter(), set()
for f in sorted(glob.glob(vd + '/out/v*.json')):
    for v in json.load(open(f))['items']:
        if v.get('verdict') != 'keep': fails['rejected'] += 1; continue
        if float(v.get('confidence', 0)) < 0.5: fails['below 0.5'] += 1; continue
        key = (v.get('unit'), v.get('source_ref'))
        if key not in ins or key in seen: fails['unknown or repeated pair'] += 1; continue
        seen.add(key); u = U[key[0]]; s = SEG[key[1]]
        a = find(u['text'], v.get('pufendorf_passage', '')); b = find(s['text'], v.get('source_passage', ''))
        if not a: fails['Latin passage'] += 1; continue
        if not b: fails['source passage'] += 1; continue
        pg = page_of(key[1], b[0]); k = s['src']
        items.append({'unit': u['id'], 'text': TID[k], 'locus': '%s, %s' % (TITLE[k], s['locus']), 'sourceId': source_id(k, s['locus']),
                      'relation': v['relation'], 'severity': int(v['severity']), 'question': (v.get('question') or ins[key]['screen']['question']).strip(),
                      'comment': v['comment'].strip(), 'passage': u['text'][a[0]:a[1]], 'sourcePassage': s['text'][b[0]:b[1]],
                      'confidence': round(float(v['confidence']), 2), 'family': 'G' if k == 'GRO24' else 'P', 'links': links(pg)})
order = {uid: i for i, uid in enumerate(ORDER)}
items.sort(key=lambda d: (order[d['unit']], -d['severity']))
print(len(items), 'items', dict(collections.Counter(d['relation'] for d in items)), 'severity', dict(collections.Counter(d['severity'] for d in items)),
      'by source', dict(collections.Counter(d['text'] for d in items)), 'dropped', dict(fails))
if '--write' in sys.argv:
    for k, tid in TID.items():
        its = [d for d in items if d['text'] == tid]
        if not its: continue
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': DATE,
             'source': '%s, trad. Barbeyrac (his notes left out), from the transcription: pairs screened by Claude Sonnet on the units with a reuse row, kept or rejected by Claude Opus' % {
                 'PUF34': 'Pufendorf, Le droit de la nature et des gens (1734; the text of 1688)', 'GRO24': 'Grotius, Le droit de la guerre et de la paix (1724)'}[k],
             'items': its}
        json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-%s.json' % tid), 'w'), ensure_ascii=False, indent=1)
    print('written')
