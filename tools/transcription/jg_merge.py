# jg_merge.py <batches dir> check <check dir> [rows per batch] | <batches dir> write <check dir> <date> [--write]
# The Grotius rows of the reuse pass of Wolff's Jus gentium (1749) (JG_JUDGE_PROMPT.md; <batches dir>/out/*.json).
#  - check: every row the judges wrote on Grotius, placed (Wolff's passage in the unit's text, the source passage in its
#    segment), goes to a second reader (Claude Opus, JG_CHECK_PROMPT.md): <check dir>/kNNN.json.
#  - write: the second reader's verdicts (<check dir>/out/*.json) decide: keep (match, or possible below 0.5), weak
#    (possible, 0.3-0.45), drop (left out); the verdict is kept in `review`. The rows go to
#    editions/wolff-jus-gentium-1749/passes/grotius-barbeyrac-1724.json; the rows where Wolff names Grotius for the passage
#    to passes/attributions.json. The judges' Pufendorf rows (pilot batches b*) are not written: the pilot found them weak.
import sys, os, re, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
from merge_find import find
BD, MODE = sys.argv[1], sys.argv[2]
ED = 'wolff-jus-gentium-1749'
T = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
SEG = json.load(open(os.path.join(BD, 'segments.json'))); PAGES = json.load(open(os.path.join(BD, 'pages.json')))
LABELS = {'quotation', 'close paraphrase', 'loose paraphrase', 'shared argument', 'citation', 'open disagreement'}
ZOT = {'GRO24T1': 'S9FQXVJC', 'GRO24T2': 'LL8RR8X3'}
IA = {'GRO24T1': 'le-droit-de-la-guerre-t-1-grotius', 'GRO24T2': 'le-droit-de-la-guerre-t-2'}
def links(page):
    vol, scan = page.split('.p'); scan = int(scan)
    return [['Zotero p. %d' % scan, 'zotero://open-pdf/library/items/%s?page=%d' % (ZOT[vol], scan)],
            ['archive.org', 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA[vol], scan - 1)]]
def page_of(sid, off):
    pg = PAGES[sid][0][1]
    for o, pid in PAGES[sid]:
        if o <= off: pg = pid
    return pg

rows, fails, failed, seen = [], collections.Counter(), [], set()
for f in sorted(glob.glob(os.path.join(BD, 'out', '*.json'))):
    for it in json.load(open(f)).get('rows', []):
        sid = it.get('seg', ''); u = T.get(it.get('unit'))
        if not sid.startswith('GRO24:'): fails['not Grotius'] += 1; continue
        lab = (it.get('label') or '').strip().lower()
        if not u or sid not in SEG: fails['unit or segment'] += 1; failed.append(it); continue
        if lab not in LABELS: fails['label'] += 1; failed.append(it); continue
        a = find(u['text'], it.get('passage', '')); b = find(SEG[sid]['text'], it.get('source_passage', ''))
        if not a: fails['passage'] += 1; failed.append(it); continue
        if not b: fails['source'] += 1; failed.append(it); continue
        conf = round(float(it.get('confidence', 0)), 2)
        if conf < 0.3: fails['below 0.3'] += 1; continue
        vp = u['text'][a[0]:a[1]]; sp = SEG[sid]['text'][b[0]:b[1]]
        if (u['id'], sid, vp, sp) in seen: fails['duplicate'] += 1; continue
        seen.add((u['id'], sid, vp, sp))
        rows.append({'key': '%s|%d' % (os.path.basename(f)[:-5], len(rows)), 'unit': u['id'], 'at': [['t', a[0], a[1]]], 'seg': sid,
                     'locus': SEG[sid]['locus'], 'page': page_of(sid, b[0]), 'label': lab, 'confidence': conf, 'passage': vp, 'source': sp,
                     'stance': it.get('stance', ''), 'named': it.get('named'), 'quoting': it.get('quoting', ''), 'reason': it.get('reason', '')})
print(len(rows), 'Grotius rows;', collections.Counter(r['label'] for r in rows), 'failed', dict(fails))
for it in failed[:8]: print('  FAIL', it.get('unit'), it.get('seg'), (it.get('passage') or '')[:50], '|', (it.get('source_passage') or '')[:50])

if MODE == 'check':
    CD = sys.argv[3]; PER = int(sys.argv[4]) if len(sys.argv) > 4 else 20; os.makedirs(os.path.join(CD, 'out'), exist_ok=True)
    rows.sort(key=lambda r: (r['unit'], r['seg']))
    for k in range(0, len(rows), PER):
        part = rows[k:k + PER]
        json.dump({'units': {r['unit']: {'margin': T[r['unit']].get('margin', ''), 'text': T[r['unit']]['text']} for r in part},
                   'segments': {r['seg']: SEG[r['seg']]['text'] for r in part},
                   'items': [{x: r[x] for x in ('key', 'unit', 'passage', 'seg', 'locus', 'source', 'label', 'confidence', 'stance', 'reason')} for r in part]},
                  open(os.path.join(CD, 'k%03d.json' % (k // PER)), 'w'), ensure_ascii=False, indent=1)
    print((len(rows) + PER - 1) // PER, 'check batches')
    sys.exit()

CD, DATE = sys.argv[3], sys.argv[4]
V = {v['key']: v for f in glob.glob(os.path.join(CD, 'out', '*.json')) for v in json.load(open(f)).get('verdicts', [])}
out, attrs, stat = [], [], collections.Counter()
order = {uid: i for i, uid in enumerate(T)}
for r in sorted(rows, key=lambda r: (order[r['unit']], r['at'][0][1])):
    v = V.get(r['key'])
    if not v: stat['no verdict'] += 1; continue
    verdict = v.get('verdict'); stat[verdict] += 1
    if verdict == 'drop': continue
    lab = (v.get('label') or r['label']).lower(); lab = lab if lab in LABELS else r['label']
    conf = round(float(v.get('confidence', r['confidence'])), 2)
    if verdict == 'weak': conf = min(conf, 0.45)
    conf = max(conf, 0.3)
    row = {'id': len(out), 'unit': r['unit'], 'at': r['at'], 'family': 'G', 'work': 'Grotius-Barbeyrac, Le droit de la guerre et de la paix (1724)',
           'locus': r['locus'], 'page': r['page'], 'inNote': False, 'label': lab, 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible',
           'step': 'J', 'passage': r['passage'], 'source': r['source'], 'reason': r['reason'],
           'review': {'step': 'K', 'verdict': verdict, 'confidence': conf, 'reason': v.get('reason', ''), 'date': DATE}, 'links': links(r['page'])}
    if r['quoting']: row['quoting'] = r['quoting']
    out.append(row)
    nm = r['named']
    if isinstance(nm, dict) and nm.get('cue') and nm.get('form') in ('quotation', 'reference'):
        if nm['cue'] in T[r['unit']]['text']:
            attrs.append({'text': 'grotius-barbeyrac-1724', 'unit': r['unit'], 'page': r['page'], 'passage': r['passage'], 'source': r['source'],
                          'form': nm['form'], 'cue': nm['cue'], 'cuePart': 't', 'confidence': conf, 'reason': r['reason']})
        else: stat['cue not found'] += 1
# rows the second reader dropped for pointing to the wrong section, written anew against the section it named
# (<check dir>/replace/out.json, Claude Opus): step K2
RP = os.path.join(CD, 'replace', 'out.json')
for it in (json.load(open(RP))['rows'] if os.path.exists(RP) else []):
    sid = it['seg']; u = T[it['unit']]; a = find(u['text'], it['passage']); b = find(SEG[sid]['text'], it['source_passage'])
    if not a or not b: stat['replaced, not placed'] += 1; continue
    conf = max(0.3, round(float(it['confidence']), 2)); pg = page_of(sid, b[0]); vp = u['text'][a[0]:a[1]]; sp = SEG[sid]['text'][b[0]:b[1]]
    out.append({'id': 0, 'unit': u['id'], 'at': [['t', a[0], a[1]]], 'family': 'G', 'work': 'Grotius-Barbeyrac, Le droit de la guerre et de la paix (1724)',
                'locus': SEG[sid]['locus'], 'page': pg, 'inNote': False, 'label': it['label'], 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible',
                'step': 'K2', 'passage': vp, 'source': sp, 'reason': it['reason'], 'links': links(pg)})
    stat['replaced'] += 1
    nm = it.get('named')
    if isinstance(nm, dict) and nm.get('cue') in u['text']:
        attrs.append({'text': 'grotius-barbeyrac-1724', 'unit': u['id'], 'page': pg, 'passage': vp, 'source': sp, 'form': nm.get('form', 'reference'),
                      'cue': nm['cue'], 'cuePart': 't', 'confidence': conf, 'reason': it['reason']})
out.sort(key=lambda r: (order[r['unit']], r['at'][0][1]))
for i, r in enumerate(out): r['id'] = i
print('verdicts', dict(stat), '; rows', len(out), collections.Counter(r['status'] for r in out), collections.Counter(r['label'] for r in out), '; attributions', len(attrs))
if '--write' in sys.argv:
    pdir = os.path.join(ROOT, 'editions', ED, 'passes'); os.makedirs(pdir, exist_ok=True)
    P = {'format': 'nle-pass/1', 'edition': ED, 'text': 'grotius-barbeyrac-1724', 'date': DATE,
         'textLayer': "Vision transcription of the archive.org scans (texts/grotius-barbeyrac-1724/). Barbeyrac's French: Wolff read the Latin.",
         'table': {'pass': 'editions/%s/passes/grotius-barbeyrac-1724.json' % ED,
                   'steps': {'J': "Candidates (the loci Wolff cites; Grotius's sections that Vattel reuses where he also reuses the § of Wolff; the nearest sections by the skeleton map), judged by Claude Sonnet",
                             'K': 'Every row read again by Claude Opus: keep, weak (possible) or drop',
                             'K2': 'Rows the second reader dropped for pointing to the wrong section of Grotius, written anew by Claude Opus against the section it named'},
                   'description': "Reuse of Grotius's De jure belli ac pacis in Wolff's Jus gentium, judged by sense across the languages: Wolff's Latin against Barbeyrac's French (1724), without Barbeyrac's notes. "
                                  'Sections with no candidate (395 of 1,069) were not read. status match: confidence >= 0.5; possible: 0.3-0.5.',
                   'sourceLabel': 'Grotius (Barbeyrac)'},
         'rows': out}
    json.dump(P, open(os.path.join(pdir, 'grotius-barbeyrac-1724.json'), 'w'), ensure_ascii=False, indent=1)
    json.dump({'format': 'nle-pass/1', 'edition': ED, 'date': DATE,
               'description': "Rows where Wolff names the source for the passage, as the reuse readers marked them: form quotation or reference; cue is Wolff's words that name the source, in part cuePart.",
               'attributions': attrs}, open(os.path.join(pdir, 'attributions.json'), 'w'), ensure_ascii=False, indent=1)
    print('written')
