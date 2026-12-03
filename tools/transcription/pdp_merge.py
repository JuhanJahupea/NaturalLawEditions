# pdp_merge.py <reuse dir> check <check dir> [S sample] | <reuse dir> write <check dir> <date> [--write]
# The reuse rows of Burlamaqui's Principes du droit politique (1751) against Barbeyrac's Pufendorf (DNG, Devoirs) and Grotius:
# step S (shared wording, pdp_shared.py: <dir>/rows_S.json) and step J (judges, PDP_JUDGE_PROMPT.md: <dir>/out/j*.json).
#  - check: every J row, placed, and a random sample of S rows (default 100) go to a second reader (Claude Opus,
#    PDP_CHECK_PROMPT.md): <check dir>/kNNN.json.
#  - write: the second reader's verdicts decide the J rows (keep: match, or possible below 0.5; weak: possible, 0.3-0.45;
#    drop: left out) and the S rows it read (the same); S rows it did not read keep the machine's label and confidence.
#    A J row that repeats an S row of the same § and segment with an overlapping passage is left out. Rows go to
#    editions/burlamaqui-droit-politique-1751/passes/<text id>.json; rows where Burlamaqui names the source to attributions.json.
import sys, os, re, json, glob, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
from merge_find import find
D, MODE = sys.argv[1], sys.argv[2]
ED = 'burlamaqui-droit-politique-1751'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
SEG = json.load(open(os.path.join(D, 'segments.json'))); PAGES = json.load(open(os.path.join(D, 'pages.json')))
TID = {'PUF34': 'pufendorf-barbeyrac-1734', 'DEV56': 'pufendorf-devoirs-barbeyrac-1756', 'GRO24': 'grotius-barbeyrac-1724'}
WORK = {'PUF34': 'Pufendorf-Barbeyrac, Le droit de la nature et des gens (1734)', 'DEV56': "Pufendorf, Devoirs de l'homme et du citoyen (Barbeyrac 1756)",
        'GRO24': 'Grotius-Barbeyrac, Le droit de la guerre et de la paix (1724)'}
LAYER = {'PUF34': 'Vision transcription of the archive.org scans (texts/pufendorf-barbeyrac-1734/).',
         'DEV56': 'Vision transcription of the archive.org scans (texts/pufendorf-devoirs-barbeyrac-1756/).',
         'GRO24': 'Vision transcription of the archive.org scans (texts/grotius-barbeyrac-1724/).'}
BASE = {'PUF34': 1000, 'DEV56': 2000, 'GRO24': 3000}
ZOT = {'GRO24T1': 'S9FQXVJC', 'GRO24T2': 'LL8RR8X3', 'PUF34T1': 'L42CQ82S', 'PUF34T2': 'S7XSE8FS'}
IA = {'GRO24T1': 'le-droit-de-la-guerre-t-1-grotius', 'GRO24T2': 'le-droit-de-la-guerre-t-2', 'PUF34T1': 'ledroitdelanatur01pufe',
      'PUF34T2': 'ledroitdelanatur02pufe', 'DEV56T1': 'bub_gb_dDKCHraV9BoC', 'DEV56T2': 'bub_gb_unXpgRJJud0C'}
LABELS = {'verbatim', 'close paraphrase', 'loose paraphrase', 'shared argument', 'citation', 'open disagreement'}
def links(pg):
    vol, scan = pg.split('.p'); scan = int(scan)
    out = [['Zotero p. %d' % scan, 'zotero://open-pdf/library/items/%s?page=%d' % (ZOT[vol], scan)]] if vol in ZOT else []
    return out + [['archive.org', 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA[vol], scan - 1)]] if vol in IA else out
def page_of(sid, off):
    pg = PAGES[sid][0][1]
    for o, pid in PAGES[sid]:
        if o <= off: pg = pid
    return pg
def note_mark(sid, off):
    marks = list(re.finditer(r'(?:^|\s)(\(\s*\d+\s*\)|\(\s*[a-z]\s*\)|\*)\s', SEG[sid]['text'][:off + 1]))
    return re.sub(r'\s', '', marks[-1].group(1)) if marks else ''
def place(u, passage):
    for p, h in [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]:
        f = find(h, passage)
        if f: return [[p, f[0], f[1]]], h[f[0]:f[1]]
    return None, None

# a note the judges read under one § and now attached to another (texts/burlamaqui-droit-politique-1751/README.md: t. I p. 107)
MOVED = {'P2.1.33': 'P2.1.31'}
rows, fails = [], collections.Counter()
for i, r in enumerate(json.load(open(os.path.join(D, 'rows_S.json')))):
    rows.append(dict(r, key='S|%d' % i, step='S', named=None, so=SEG[r['seg']]['text'].find(r['source'])))
for f in sorted(glob.glob(os.path.join(D, 'out', 'j*.json'))):
    for i, it in enumerate(json.load(open(f)).get('rows', [])):
        sid = it.get('seg', ''); u = U.get(it.get('unit'))
        lab = (it.get('label') or '').strip().lower()
        if not u or sid not in SEG: fails['unit or segment'] += 1; continue
        if lab not in LABELS: fails['label'] += 1; continue
        at, vp = place(u, it.get('passage', ''))
        if not at and u['id'] in MOVED: u = U[MOVED[u['id']]]; at, vp = place(u, it.get('passage', ''))
        b = find(SEG[sid]['text'], it.get('source_passage', ''))
        if not at: fails['passage'] += 1; continue
        if not b: fails['source'] += 1; continue
        conf = round(float(it.get('confidence', 0)), 2)
        if conf < 0.3: fails['below 0.3'] += 1; continue
        rows.append({'key': 'J|%s|%d' % (os.path.basename(f)[:-5], i), 'step': 'J', 'unit': u['id'], 'at': at, 'seg': sid, 'src': SEG[sid]['src'],
                     'locus': SEG[sid]['locus'], 'notes': SEG[sid]['notes'], 'page': page_of(sid, b[0]), 'passage': vp, 'source': SEG[sid]['text'][b[0]:b[1]],
                     'so': b[0], 'label': lab, 'confidence': conf, 'named': it.get('named'), 'reason': it.get('reason', '')})
# a J row that repeats an S row (same §, segment, overlapping passage) is left out
S_at = collections.defaultdict(list)
for r in rows:
    if r['step'] == 'S': S_at[(r['unit'], r['seg'])].append(r['at'][0])
def repeats(r):
    p, a, b = r['at'][0]
    return any(p == q and a < y and x < b for q, x, y in S_at.get((r['unit'], r['seg']), []))
n0 = len(rows); rows = [r for r in rows if r['step'] == 'S' or not repeats(r)]; fails['J repeats S'] = n0 - len(rows)
print(len(rows), 'rows', collections.Counter(r['step'] for r in rows), 'failed', dict(fails))

if MODE == 'check':
    CD = sys.argv[3]; NS = int(sys.argv[4]) if len(sys.argv) > 4 else 100; os.makedirs(os.path.join(CD, 'out'), exist_ok=True)
    random.seed(11); S = [r for r in rows if r['step'] == 'S']; pick = random.sample(S, min(NS, len(S)))
    todo = sorted([r for r in rows if r['step'] == 'J'] + pick, key=lambda r: (r['unit'], r['seg']))
    cap = lambda t, n: t if len(t) <= n else t[:n] + ' [...]'
    for k in range(0, len(todo), 25):
        part = todo[k:k + 25]
        json.dump({'units': {r['unit']: U[r['unit']]['text'] for r in part}, 'segments': {r['seg']: cap(SEG[r['seg']]['text'], 12000) for r in part},
                   'items': [{x: r[x] for x in ('key', 'step', 'unit', 'passage', 'seg', 'locus', 'source', 'label', 'confidence', 'reason')} for r in part]},
                  open(os.path.join(CD, 'k%03d.json' % (k // 25)), 'w'), ensure_ascii=False, indent=1)
    print(len(todo), 'items to check (J %d, S sample %d);' % (len(todo) - len(pick), len(pick)), (len(todo) + 24) // 25, 'batches')
    sys.exit()

CD, DATE = sys.argv[3], sys.argv[4]
V = {v['key']: v for f in glob.glob(os.path.join(CD, 'out', '*.json')) for v in json.load(open(f)).get('verdicts', [])}
out, attrs, stat = collections.defaultdict(list), [], collections.Counter()
order = {uid: i for i, uid in enumerate(U)}
RP = os.path.join(CD, 'replace', 'out.json')
REPL = json.load(open(RP))['rows'] if os.path.exists(RP) else []
RK = {it.get('key') for it in REPL if it.get('seg') in SEG}   # a weak row written anew against another section is replaced
for r in sorted(rows, key=lambda r: (order[r['unit']], r['at'][0][0], r['at'][0][1])):
    v = V.get(r['key']); lab, conf = r['label'], r['confidence']; review = None
    if v:
        stat[r['step'] + ' ' + v['verdict']] += 1
        if v['verdict'] == 'drop': continue
        if v['verdict'] == 'weak' and r['key'] in RK: stat['weak, replaced'] += 1; continue
        lab = (v.get('label') or lab).lower(); lab = lab if lab in LABELS else r['label']
        conf = round(float(v.get('confidence', conf)), 2)
        if v['verdict'] == 'weak': conf = min(conf, 0.45)
        conf = max(conf, 0.3); review = {'step': 'K', 'verdict': v['verdict'], 'confidence': conf, 'reason': v.get('reason', ''), 'date': DATE}
    elif r['step'] == 'J': stat['J no verdict'] += 1; continue
    k = r['src']; fam = 'Bb' if r['notes'] else ('G' if k == 'GRO24' else 'P')
    loc = r['locus']   # a note segment's locus names its note ("Liv. VIII ch. VI § 7, n. 2")
    row = {'unit': r['unit'], 'at': r['at'], 'family': fam, 'work': WORK[k], 'locus': loc, 'page': r['page'], 'inNote': r['at'][0][0] != 't',
           'label': lab, 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': r['step'], 'passage': r['passage'],
           'source': r['source'], 'reason': r['reason'], 'links': links(r['page'])}
    if r['notes']: row['sourcePart'] = 'barbeyrac_note'
    if review: row['review'] = review
    out[k].append(row)
    nm = r.get('named')
    if isinstance(nm, dict) and nm.get('cue') and nm.get('form') in ('quotation', 'reference'):
        part = next((p for p, h in [('t', U[r['unit']]['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(U[r['unit']].get('notes', []))] if nm['cue'] in h), None)
        if part: attrs.append({'text': TID[k], 'unit': r['unit'], 'page': r['page'], 'passage': r['passage'], 'source': r['source'], 'form': nm['form'],
                               'cue': nm['cue'], 'cuePart': part, 'confidence': conf, 'reason': r['reason']})
# rows the second reader marked weak or dropped and whose reason names the section that holds what Burlamaqui takes,
# written anew against that section by Claude Opus (<check dir>/replace/out.json): step K2
for it in REPL:
    sid = it.get('seg'); u = U.get(it.get('unit'))
    if not u or sid not in SEG: stat['K2 not placed'] += 1; continue
    at, vp = place(u, it.get('passage', '')); b = find(SEG[sid]['text'], it.get('source_passage', ''))
    lab = (it.get('label') or '').lower()
    if not at or not b or lab not in LABELS: stat['K2 not placed'] += 1; continue
    k = SEG[sid]['src']; conf = max(0.3, round(float(it.get('confidence', 0.5)), 2)); pg = page_of(sid, b[0])
    if any(x['unit'] == u['id'] and x['page'] == pg and x['passage'] == vp for x in out[k]): stat['K2 repeat'] += 1; continue
    row = {'unit': u['id'], 'at': at, 'family': 'Bb' if SEG[sid]['notes'] else ('G' if k == 'GRO24' else 'P'),
           'work': WORK[k], 'locus': SEG[sid]['locus'],
           'page': pg, 'inNote': at[0][0] != 't', 'label': lab, 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': 'K2',
           'passage': vp, 'source': SEG[sid]['text'][b[0]:b[1]], 'reason': it.get('reason', ''), 'links': links(pg)}
    if SEG[sid]['notes']: row['sourcePart'] = 'barbeyrac_note'
    out[k].append(row); stat['K2'] += 1
for k in out: out[k].sort(key=lambda r: (order[r['unit']], r['at'][0][0], r['at'][0][1]))
print('verdicts', dict(stat)); print({k: (len(v), dict(collections.Counter(x['status'] for x in v))) for k, v in out.items()}, 'attributions', len(attrs))
if '--write' in sys.argv:
    pdir = os.path.join(ROOT, 'editions', ED, 'passes'); os.makedirs(pdir, exist_ok=True)
    for k, rs in out.items():
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': TID[k], 'date': DATE, 'textLayer': LAYER[k],
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, TID[k]),
                       'steps': {'S': 'Shared wording: rare word 5-grams, then word alignment (tools/transcription/pdp_shared.py)',
                                 'J': "The §§ whose source in Korkman's notes no shared wording covers, and the §§ near a source section by vocabulary, read by Claude Sonnet",
                                 'K': 'Every J row and a sample of S rows read again by Claude Opus: keep, weak (possible) or drop',
                                 'K2': 'Rows the second reader marked weak or dropped because another section holds what Burlamaqui takes (often a note of Barbeyrac, or Pufendorf summarizing Grotius), written anew against that section by Claude Opus'},
                       'description': "Reuse of the source in Burlamaqui's Principes du droit politique (1751), with Barbeyrac's notes (family Bb). "
                                      'status match: confidence >= 0.5; possible: 0.3-0.5. Source passages are quoted from the transcription.',
                       'sourceLabel': 'source (transcription)'},
             'rows': [dict({'id': BASE[k] + i}, **r) for i, r in enumerate(rs)]}
        json.dump(P, open(os.path.join(pdir, '%s.json' % TID[k]), 'w'), ensure_ascii=False, indent=1)
    json.dump({'format': 'nle-pass/1', 'edition': ED, 'date': DATE,
               'description': "Rows where Burlamaqui names the source for the passage, as the reuse readers marked them: form quotation or reference; cue is his words that name the source, in part cuePart.",
               'attributions': attrs}, open(os.path.join(pdir, 'attributions.json'), 'w'), ensure_ascii=False, indent=1)
    print('written')
