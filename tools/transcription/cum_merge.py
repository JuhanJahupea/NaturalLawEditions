# cum_merge.py <reuse dir> check <check dir> | <reuse dir> write <check dir> <date> [--write]
# The reuse rows of Cumberland, De legibus naturae (1672), against Grotius (1646), Cicero and Seneca
# (tools/transcription/cum_shared.py: step S, <dir>/rows_S.json; step F, <dir>/rows_F.json; step C, <dir>/rows_C.json from
# tools/transcription/cum_cite.py), as tools/transcription/hei_merge.py:
#  - check: every F row, every S row of fewer than eight matched words, every Grotius row of fewer than twelve, and a random sample
#    of 40 others go to a second reader (Claude Sonnet, LEAN_CHECK_PROMPT_CUM.md): <check dir>/kNNN.txt and kNNN.json.
#  - write: the reader's verdicts decide the rows it read (keep; weak: possible, 0.3-0.45; drop: left out); F rows without a
#    verdict are left out; S rows it did not read keep the machine's label and confidence. Rows go to
#    editions/cumberland-de-legibus-1672/passes/<text id>.json. A Grotius row names the unit of that edition (toUnit).
import sys, os, re, json, glob, random, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
D, MODE = sys.argv[1], sys.argv[2]
ED = 'cumberland-de-legibus-1672'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
# the segments as tools/transcription/cum_shared.py builds them (the row's seg indexes this list)
SEG = [s for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'))) if s['src'] in ('CIC', 'SEN')]
EDS = {'JBP': ('grotius-de-jure-belli-1646', 'Grotius, De iure belli ac pacis (1646)')}
for src, (ed, work) in EDS.items():
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
        if u.get('text'): SEG.append({'src': src, 'work': work, 'locus': u['id'], 'unit': u['id'], 'url': '', 'text': u['text']})
        for k, n in enumerate(u.get('notes', [])):
            SEG.append({'src': src, 'work': work, 'locus': u['id'] + ' note', 'unit': u['id'], 'note': k, 'url': '', 'text': n['text']})
TID = {'CIC': 'cicero-latin', 'SEN': 'seneca-latin', 'JBP': 'grotius-de-jure-belli-1646', 'OFF': 'pufendorf-de-officio-1673'}
FAM = {'CIC': 'C', 'SEN': 'S', 'JBP': 'G', 'OFF': 'P'}
NAME = {'CIC': 'Cicero', 'SEN': 'Seneca', 'JBP': 'Grotius', 'OFF': 'Pufendorf'}
LAYER = {'CIC': 'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0); De legibus from The Latin Library. Fetched and cut into sections by tools/transcription/latin_sources.py; not kept in the repository.',
         'SEN': 'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0): tragedies, De beneficiis, De clementia, Epistulae; the Dialogi and Naturales quaestiones from The Latin Library. Fetched and cut into sections by tools/transcription/latin_sources.py; not kept in the repository.'}
LAYER['JBP'] = "The collection's edition grotius-de-jure-belli-1646: vision transcription of the Naples copy of Amsterdam 1646 (texts/grotius-de-jure-belli-1646/)."
LAYER['OFF'] = "The collection's edition pufendorf-de-officio-1673: vision transcription of the Rome copy of Lund 1673 (texts/pufendorf-de-officio-1673/)."
BASE = {'CIC': 5000, 'SEN': 7000, 'JBP': 1000, 'OFF': 3000}
LABELS = {'verbatim', 'close paraphrase', 'loose paraphrase', 'shared argument', 'citation', 'commonplace'}
def part_text(uid, part): return U[uid].get('text', '') if part == 't' else U[uid]['notes'][int(part[1:])]['text']
rows = [dict(r, key='S|%d' % i, step='S') for i, r in enumerate(json.load(open(os.path.join(D, 'rows_S.json'))))]
rows += [dict(r, key='F|%d' % i, step='F') for i, r in enumerate(json.load(open(os.path.join(D, 'rows_F.json'))))]
if MODE == 'check':
    CD = sys.argv[3]; os.makedirs(os.path.join(CD, 'out'), exist_ok=True); random.seed(11)
    big = [r for r in rows if r['step'] == 'S' and r['matched'] >= 8]
    big = [r for r in big if r['src'] in ('CIC', 'SEN') or r['matched'] >= 12]
    todo = [r for r in rows if r['step'] == 'F' or r['matched'] < 8 or (r['src'] in ('JBP', 'OFF') and r['matched'] < 12)] + random.sample(big, min(40, len(big)))
    order = {uid: i for i, uid in enumerate(U)}; todo.sort(key=lambda r: (order[r['unit']], r['at'][1]))
    cap = lambda t, n: t if len(t) <= n else t[:n] + ' [... cut]'
    for k in range(0, len(todo), 25):
        part = todo[k:k + 25]; name = 'k%03d' % (k // 25); out = []
        for r in part:
            t = part_text(r['unit'], r['part']); a, b = r['at'][1], r['at'][2]
            ctx = t[max(0, a - 600):a] + ' [[' + t[a:b] + ']] ' + t[b:b + 400]
            s = SEG[r['seg']]
            out.append('ITEM %s | step %s | Cumberland %s, %s | label %s | matched words %d\nCUMBERLAND (the passage in [[ ]], with its context):\n%s\n'
                       'SOURCE SEGMENT: %s, %s %s\n%s\nSOURCE PASSAGE: %s\n' % (
                r['key'], r['step'], r['unit'], 'text' if r['part'] == 't' else 'note %d (%s)' % (int(r['part'][1:]), U[r['unit']]['notes'][int(r['part'][1:])]['mark']),
                r['label'], r['matched'], ctx, NAME[s['src']], s['work'], s['locus'], cap(s['text'], 3000), r['source']))
        text = '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
        open(os.path.join(CD, name + '.txt'), 'w').write(text)
        json.dump([r['key'] for r in part], open(os.path.join(CD, name + '.json'), 'w'))
    print(len(todo), 'items;', (len(todo) + 24) // 25, 'batches')
    sys.exit()
CD, DATE = sys.argv[3], sys.argv[4]
V = {v['key']: v for f in glob.glob(os.path.join(CD, 'out', '*.json')) for v in json.load(open(f)).get('verdicts', [])}
out, stat = collections.defaultdict(list), collections.Counter()
order = {uid: i for i, uid in enumerate(U)}
for r in sorted(rows, key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][1])):
    v = V.get(r['key']); lab, conf = r['label'], r['confidence']; review = None; reason = ''
    if v:
        stat[r['step'] + ' ' + v['verdict']] += 1
        if v['verdict'] == 'drop': continue
        lab = (v.get('label') or lab).lower(); lab = lab if lab in LABELS else r['label']
        conf = round(float(v.get('confidence', conf)), 2)
        if v['verdict'] == 'weak': conf = min(conf, 0.45)
        conf = max(conf, 0.3); review = {'step': 'K', 'verdict': v['verdict'], 'confidence': conf, 'reason': v.get('reason', ''), 'date': DATE}
    elif r['step'] == 'F': stat['F no verdict'] += 1; continue
    if r['step'] == 'S': reason = '%d words shared in a run (coverage %.2f).' % (r['matched'], r['cov'])
    else: reason = 'Near the mention "%s": %d words shared.' % (r['mention'][:60].strip(), r['matched'])
    k = r['src']
    row = {'unit': r['unit'], 'at': [r['at']], 'family': FAM[k], 'work': '%s, %s' % (NAME[k], re.sub(r'\s*\d+$', '', SEG[r['seg']]['work'])),
           'locus': ('%s %s' % (re.search(r'\d+$', SEG[r['seg']]['work']).group(0), r['locus']) if re.search(r'\s\d+$', SEG[r['seg']]['work']) else r['locus']),
           'page': '', 'inNote': r['part'] != 't', 'label': lab, 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': r['step'],
           'passage': r['passage'], 'source': r['source'], 'reason': reason,
           'links': [['Perseus' if 'perseus' in r['url'] else 'The Latin Library', r['url']]] if r['url'] else []}
    if k in ('JBP', 'OFF'): row['work'] = SEG[r['seg']]['work']; row['toUnit'] = SEG[r['seg']]['unit']
    if review: row['review'] = review
    out[k].append(row)
# step C (2026-12-28): citation rows for mentions no other row covers (tools/transcription/cum_cite.py -> <dir>/rows_C.json), after
# the rows of S and F so that their ids stay
fc = os.path.join(D, 'rows_C.json'); KEY = {'C': 'CIC', 'S': 'SEN', 'G': 'JBP'}; CDATE = '2026-12-28'
if os.path.exists(fc):
    for r in sorted(json.load(open(fc)), key=lambda r: (order[r['unit']], r['at'][0][1])):
        conf = r['confidence']
        row = {'unit': r['unit'], 'at': r['at'], 'family': r['family'], 'work': r['work'], 'locus': r['locus'], 'page': '', 'inNote': False,
               'label': 'citation', 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': 'C',
               'passage': r['passage'], 'source': r['source'], 'reason': r['reason'], 'links': r['links']}
        if 'toUnit' in r: row['toUnit'] = r['toUnit']
        out[KEY[r['family']]].append(row); stat['C row'] += 1
print('verdicts', dict(stat)); print({k: (len(v), dict(collections.Counter(x['status'] for x in v)), dict(collections.Counter(x['label'] for x in v))) for k, v in out.items()})
if '--write' in sys.argv:
    pdir = os.path.join(ROOT, 'editions', ED, 'passes'); os.makedirs(pdir, exist_ok=True)
    for k, rs in out.items():
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': TID[k], 'date': CDATE if any(x['step'] == 'C' for x in rs) else DATE, 'textLayer': LAYER[k],
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, TID[k]),
                       'steps': {'S': 'Shared wording, Latin against Latin: rare word 4-grams, then word alignment; a run of four matched words or more; a Grotius row gives way to a Cicero or Seneca row on the same words (tools/transcription/cum_shared.py)',
                                 'F': "Near each mention of %s that no S row covers, word stems against the named work (tools/transcription/cum_shared.py); every F row read by the second reader" % NAME[k],
                                 'K': 'Read again by Claude Sonnet (every F row, every S row of fewer than eight matched words, every Grotius row of fewer than twelve, a sample of the others): keep, weak (possible) or drop',
                                 **({'C': "Citation rows (2026-12-28): Cumberland's mentions of %s that no S or F row covers, each with candidate passages found by shared word stems; "
                                          'Claude Sonnet named the passage or gave none (tools/transcription/cum_cite.py, CITE_PROMPT_CUM.md); '
                                          'three places it gave from memory were checked in the source text' % NAME[k]} if any(x['step'] == 'C' for x in rs) else {})},
                       'description': "Cumberland's quotations and paraphrases of %s in De legibus naturae (1672)%s. "
                                      'status match: confidence >= 0.5; possible: 0.3-0.5.' % (NAME[k], ', and his citations of places he names without quoting (step C)' if any(x['step'] == 'C' for x in rs) else ''),
                       'sourceLabel': 'source (%s)' % NAME[k]},
             'rows': [dict({'id': BASE[k] + i}, **r) for i, r in enumerate(rs)]}
        json.dump(P, open(os.path.join(pdir, '%s.json' % TID[k]), 'w'), ensure_ascii=False, indent=1)
    print('written')
