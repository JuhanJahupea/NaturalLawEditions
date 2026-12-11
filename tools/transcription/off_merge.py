# off_merge.py <reuse dir> check <check dir> [S sample] | <reuse dir> write <check dir> <date> [--write]
# The reuse rows of Pufendorf's De officio (Lund 1673) against Barbeyrac's French of the De jure naturae et gentium (PUF34) and of
# Grotius (GRO24): step S (shared wording through Barbeyrac's French of De officio, off_shared.py: <dir>/rows_S.json) and step J
# (judges, LEAN_JUDGE_PROMPT_OFF.md: <dir>/out/j*.json).
#  - check: every J row, placed, and a random sample of S rows (default 100) go to a second reader (Claude Sonnet,
#    LEAN_CHECK_PROMPT_OFF.md): <check dir>/kNNN.txt, one plain-text file per 25 items, and kNNN.json (the keys).
#    check <check dir> --rest: the S rows with no verdict yet, in batches numbered after the last.
#  - write: the second reader's verdicts decide the J rows (keep: match, or possible below 0.5; weak: possible, 0.3-0.45;
#    drop: left out) and the S rows it read (the same); S rows it did not read keep the machine's label and confidence.
#    A J row that repeats an S row of the same unit and segment with an overlapping passage is left out. Rows go to
#    editions/pufendorf-de-officio-1673/passes/<text id>.json.
import sys, os, re, json, glob, random, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
from merge_find import find
D, MODE = sys.argv[1], sys.argv[2]
ED = 'pufendorf-de-officio-1673'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
SEG = json.load(open(os.path.join(D, 'segments.json'))); PAGES = json.load(open(os.path.join(D, 'pages.json')))
FA = json.load(open(os.path.join(D, 'fr_align.json')))
TID = {'PUF34': 'pufendorf-barbeyrac-1734', 'GRO24': 'grotius-barbeyrac-1724'}
WORK = {'PUF34': 'Pufendorf-Barbeyrac, Le droit de la nature et des gens (1734)', 'GRO24': 'Grotius-Barbeyrac, Le droit de la guerre et de la paix (1724)'}
NAME = {'PUF34': 'Pufendorf, Le droit de la nature et des gens (Barbeyrac 1734)', 'GRO24': 'Grotius, Le droit de la guerre et de la paix (Barbeyrac 1724)'}
LAYER = {'PUF34': 'Vision transcription of the archive.org scans (texts/pufendorf-barbeyrac-1734/).',
         'GRO24': 'Vision transcription of the archive.org scans (texts/grotius-barbeyrac-1724/).'}
BASE = {'PUF34': 1000, 'GRO24': 3000}
ZOT = {'GRO24T1': 'S9FQXVJC', 'GRO24T2': 'LL8RR8X3', 'PUF34T1': 'L42CQ82S', 'PUF34T2': 'S7XSE8FS'}
IA = {'GRO24T1': 'le-droit-de-la-guerre-t-1-grotius', 'GRO24T2': 'le-droit-de-la-guerre-t-2', 'PUF34T1': 'ledroitdelanatur01pufe', 'PUF34T2': 'ledroitdelanatur02pufe'}
LABELS = {'close paraphrase', 'loose paraphrase', 'shared argument', 'citation', 'open disagreement'}
def links(pg):
    vol, scan = pg.split('.p'); scan = int(scan)
    out = [['Zotero p. %d' % scan, 'zotero://open-pdf/library/items/%s?page=%d' % (ZOT[vol], scan)]] if vol in ZOT else []
    return out + [['archive.org', 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA[vol], scan - 1)]] if vol in IA else out
def page_of(sid, off):
    pg = PAGES[sid][0][1]
    for o, pid in PAGES[sid]:
        if o <= off: pg = pid
    return pg
rows, fails = [], collections.Counter()
for i, r in enumerate(json.load(open(os.path.join(D, 'rows_S.json')))):
    rows.append(dict(r, key='S|%d' % i, step='S'))
for f in sorted(glob.glob(os.path.join(D, 'out', 'j*.json'))):
    for i, it in enumerate(json.load(open(f)).get('rows', [])):
        sid = it.get('seg', ''); u = U.get(it.get('unit'))
        lab = (it.get('label') or '').strip().lower()
        if not u or sid not in SEG: fails['unit or segment'] += 1; continue
        if lab not in LABELS: fails['label'] += 1; continue
        a = find(u['text'], it.get('passage', '')); b = find(SEG[sid]['text'], it.get('source_passage', ''))
        if not a: fails['passage'] += 1; continue
        if not b: fails['source'] += 1; continue
        conf = round(float(it.get('confidence', 0)), 2)
        if conf < 0.3: fails['below 0.3'] += 1; continue
        rows.append({'key': 'J|%s|%d' % (os.path.basename(f)[:-5], i), 'step': 'J', 'unit': u['id'], 'at': [['t', a[0], a[1]]], 'seg': sid, 'src': SEG[sid]['src'],
                     'locus': SEG[sid]['locus'], 'page': page_of(sid, b[0]), 'passage': u['text'][a[0]:a[1]], 'source': SEG[sid]['text'][b[0]:b[1]],
                     'label': lab, 'confidence': conf, 'reason': it.get('reason', '')})
S_at = collections.defaultdict(list)
for r in rows:
    if r['step'] == 'S': S_at[(r['unit'], r['seg'])].append(r['at'][0])
def repeats(r):
    p, a, b = r['at'][0]
    return any(p == q and a < y and x < b for q, x, y in S_at.get((r['unit'], r['seg']), []))
n0 = len(rows); rows = [r for r in rows if r['step'] == 'S' or not repeats(r)]; fails['J repeats S'] = n0 - len(rows)
print(len(rows), 'rows', dict(collections.Counter(r['step'] for r in rows)), 'failed', dict(fails))

if MODE == 'check':
    CD = sys.argv[3]; NS = int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4].isdigit() else 100; os.makedirs(os.path.join(CD, 'out'), exist_ok=True)
    random.seed(11); S = [r for r in rows if r['step'] == 'S']; START = 0
    if '--rest' in sys.argv:
        done = {k for f in glob.glob(os.path.join(CD, 'k*.json')) for k in json.load(open(f))}; START = len(glob.glob(os.path.join(CD, 'k*.json')))
        pick = [r for r in S if r['key'] not in done]; todo = sorted(pick, key=lambda r: (r['unit'], r['seg']))
    else:
        pick = random.sample(S, min(NS, len(S))); todo = sorted([r for r in rows if r['step'] == 'J'] + pick, key=lambda r: (r['unit'], r['seg']))
    cap = lambda t, n: t if len(t) <= n else t[:n] + ' [... cut]'
    for k in range(0, len(todo), 25):
        part = todo[k:k + 25]; name = 'k%03d' % (k // 25 + START); out = ['=============== PUFENDORF, DE OFFICIO (Latin, 1673) ===============\n']
        for uid in dict.fromkeys(r['unit'] for r in part):
            out.append('--- %s ---\n%s\nBARBEYRAC\'S FRENCH OF IT (Devoirs, 1756; for orientation):\n%s\n' % (uid, U[uid]['text'], cap(FA.get(uid, {}).get('fr', ''), 4000)))
        out.append('=============== SOURCE SEGMENTS ===============\n')
        for sid in dict.fromkeys(r['seg'] for r in part):
            s = SEG[sid]; out.append('--- SEGMENT %s ---\n[%s, %s]\n%s\n' % (sid, NAME[s['src']], s['locus'], cap(s['text'], 8000)))
        out.append('=============== ITEMS ===============\n')
        for r in part:
            out.append('ITEM %s | step %s | %s | segment %s | label %s | confidence %s\nLATIN: %s\nSOURCE: %s\n%sREASON: %s\n' % (
                r['key'], r['step'], r['unit'], r['seg'], r['label'], r['confidence'], r['passage'], r['source'],
                ("BARBEYRAC'S FRENCH OF THE LATIN (shared words): %s\n" % r['french']) if r.get('french') else '', r['reason']))
        text = '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
        open(os.path.join(CD, name + '.txt'), 'w').write(text)
        json.dump([r['key'] for r in part], open(os.path.join(CD, name + '.json'), 'w'))
    print(len(todo), 'items to check (J %d, S %d);' % (len(todo) - len(pick), len(pick)), (len(todo) + 24) // 25, 'batches from k%03d' % START)
    sys.exit()

CD, DATE = sys.argv[3], sys.argv[4]
V = {v['key']: v for f in glob.glob(os.path.join(CD, 'out', '*.json')) for v in json.load(open(f)).get('verdicts', [])}
out, stat = collections.defaultdict(list), collections.Counter()
order = {uid: i for i, uid in enumerate(U)}
for r in sorted(rows, key=lambda r: (order[r['unit']], r['at'][0][1])):
    v = V.get(r['key']); lab, conf = r['label'], r['confidence']; review = None
    if v:
        stat[r['step'] + ' ' + v['verdict']] += 1
        if v['verdict'] == 'drop': continue
        lab = (v.get('label') or lab).lower(); lab = lab if lab in LABELS else r['label']
        conf = round(float(v.get('confidence', conf)), 2)
        if v['verdict'] == 'weak': conf = min(conf, 0.45)
        conf = max(conf, 0.3); review = {'step': 'K', 'verdict': v['verdict'], 'confidence': conf, 'reason': v.get('reason', ''), 'date': DATE}
    elif r['step'] == 'J': stat['J no verdict'] += 1; continue
    k = r['src']
    row = {'unit': r['unit'], 'at': r['at'], 'family': 'G' if k == 'GRO24' else 'P', 'work': WORK[k], 'locus': r['locus'], 'page': r['page'], 'inNote': False,
           'label': lab, 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': r['step'], 'passage': r['passage'],
           'source': r['source'], 'reason': r['reason'], 'links': links(r['page'])}
    if review: row['review'] = review
    out[k].append(row)
print('verdicts', dict(stat)); print({k: (len(v), dict(collections.Counter(x['status'] for x in v))) for k, v in out.items()})
if '--write' in sys.argv:
    pdir = os.path.join(ROOT, 'editions', ED, 'passes'); os.makedirs(pdir, exist_ok=True)
    for k, rs in out.items():
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': TID[k], 'date': DATE, 'textLayer': LAYER[k],
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, TID[k]),
                       'steps': {'S': "Shared wording through Barbeyrac's French: his Devoirs (1756) against his French of the source, rare word 5-grams, then word alignment; "
                                      'the Latin passage is the sentences aligned with the shared French (tools/transcription/off_shared.py)',
                                 'J': 'The units whose reference in the 1716 margins no shared wording covers, and the units with no shared wording, read by Claude Sonnet '
                                      'with candidate sections (the cited chapter, the nearest sections by vocabulary)',
                                 'K': 'Every row read again by Claude Sonnet: keep, weak (possible) or drop. It dropped 59 of 615 S rows (a Latin passage off by a sentence, a stock phrase, or Latin I.13 §§ 4-10, which Barbeyrac folds into one §) and no J row'},
                       'description': "Reuse of the source in Pufendorf's De officio (1673), judged across the languages: the Latin against Barbeyrac's French. "
                                      "The collection holds the De jure naturae et gentium only in Barbeyrac's French, of the revised Latin of 1688; Grotius is matched "
                                      "in Barbeyrac's French of 1724. Both translations are later than De officio: the source passages are Barbeyrac's wording, and "
                                      "the rows mark where De officio runs parallel to the earlier Latin works. Barbeyrac's notes are left out. "
                                      'status match: confidence >= 0.5; possible: 0.3-0.5.',
                       'sourceLabel': 'source (Barbeyrac\'s French)'},
             'rows': [dict({'id': BASE[k] + i}, **r) for i, r in enumerate(rs)]}
        json.dump(P, open(os.path.join(pdir, '%s.json' % TID[k]), 'w'), ensure_ascii=False, indent=1)
    print('written')
