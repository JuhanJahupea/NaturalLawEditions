# hei_merge.py <reuse dir> check <check dir> | <reuse dir> write <check dir> <date> [--write]   [--src DJN, as hei_shared.py]
# The reuse rows of Heineccius, Elementa iuris naturae et gentium (1738), against Grotius (1646), Pufendorf's De officio (1673),
# Cicero and Seneca (tools/transcription/hei_shared.py: step S, <dir>/rows_S.json; step F, <dir>/rows_F.json).
#  - check: every F row, every S row of fewer than eight matched words, every Grotius or Pufendorf row of fewer than twelve, and a
#    random sample of 40 others go to a second reader (Claude Sonnet, LEAN_CHECK_PROMPT_HEI.md): <check dir>/kNNN.txt, one
#    plain-text file per 25 items, and kNNN.json (the keys).
#  - write: the reader's verdicts decide the rows it read (keep; weak: possible, 0.3-0.45; drop: left out); F rows without a
#    verdict are left out; S rows it did not read keep the machine's label and confidence. Rows go to
#    editions/heineccius-elementa-1738/passes/<text id>.json. A Grotius or Pufendorf row names the unit of that edition (toUnit).
#  - --src DJN (2026-12-24): the rows against Pufendorf, De iure naturae et gentium (1688). check: every row goes to the reader
#    (LEAN_CHECK_PROMPT_HEI_DJN.md), but a shared legal citation ("l. 5. D. de adqu. rer. dom.") is dropped by script; the source
#    segment is cut around the matched passage (1,200 characters each side), and the rows of the other passes on the same letters
#    are named; 36 items a batch. write: only the DJN pass; the citation rows of tools/transcription/hei_cite.py are added after it.
import sys, os, re, json, glob, random, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
D, MODE = sys.argv[1], sys.argv[2]
ED = 'heineccius-elementa-1738'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
# the segments as tools/transcription/hei_shared.py builds them (the row's seg indexes this list)
SRCS = sys.argv[sys.argv.index('--src') + 1].split(',') if '--src' in sys.argv else ['CIC', 'SEN', 'JBP', 'OFF']
SEG = [s for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'))) if s['src'] in ('CIC', 'SEN')]
EDS = {'JBP': ('grotius-de-jure-belli-1646', 'Grotius, De iure belli ac pacis (1646)'),
       'OFF': ('pufendorf-de-officio-1673', 'Pufendorf, De officio hominis et civis (1673)'),
       'DJN': ('pufendorf-de-jure-naturae-1688', 'Pufendorf, De iure naturae et gentium (1688)')}
EDS = {k: v for k, v in EDS.items() if k in SRCS}
for src, (ed, work) in EDS.items():
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
        if u.get('text'): SEG.append({'src': src, 'work': work, 'locus': u['id'], 'unit': u['id'], 'url': '', 'text': u['text']})
        for k, n in enumerate(u.get('notes', [])):
            SEG.append({'src': src, 'work': work, 'locus': u['id'] + ' note', 'unit': u['id'], 'note': k, 'url': '', 'text': n['text']})
TID = {'CIC': 'cicero-latin', 'SEN': 'seneca-latin', 'JBP': 'grotius-de-jure-belli-1646', 'OFF': 'pufendorf-de-officio-1673', 'DJN': 'pufendorf-de-jure-naturae-1688'}
FAM = {'CIC': 'C', 'SEN': 'S', 'JBP': 'G', 'OFF': 'P', 'DJN': 'P'}
NAME = {'CIC': 'Cicero', 'SEN': 'Seneca', 'JBP': 'Grotius', 'OFF': 'Pufendorf', 'DJN': 'Pufendorf'}
LAYER = {'CIC': 'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0); De legibus from The Latin Library. Fetched and cut into sections by tools/transcription/latin_sources.py; not kept in the repository.',
         'SEN': 'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0): tragedies, De beneficiis, De clementia, Epistulae; the Dialogi and Naturales quaestiones from The Latin Library. Fetched and cut into sections by tools/transcription/latin_sources.py; not kept in the repository.'}
LAYER['JBP'] = "The collection's edition grotius-de-jure-belli-1646: vision transcription of the Naples copy of Amsterdam 1646 (texts/grotius-de-jure-belli-1646/)."
LAYER['OFF'] = "The collection's edition pufendorf-de-officio-1673: vision transcription of the Rome copy of Lund 1673 (texts/pufendorf-de-officio-1673/)."
LAYER['DJN'] = "The collection's edition pufendorf-de-jure-naturae-1688: vision transcription of the photographic facsimile of Amsterdam 1688 in the Classics of International Law (1934) (texts/pufendorf-de-jure-naturae-1688/)."
BASE = {'CIC': 5000, 'SEN': 7000, 'JBP': 1000, 'OFF': 3000, 'DJN': 9000}
DJN = SRCS == ['DJN']
LEGAL = re.compile(r'^(?:\d+\.?|l\.|D\.|§\.|de|pr\.|[a-z]{2,8}\.?)$')
def legal(p):   # a passage that is only a citation of the Digest or the Code
    t = p.split(); return bool(re.search(r'\b(?:l|ll)\.\s*\d|\bD\.\s*(?:de|ad|quib|fin|pro)\b', p)) and all(LEGAL.match(x) for x in t)
OTHER = {}
if DJN:   # the rows of the other passes, to name them beside a DJN row on the same letters
    for k in ('JBP', 'OFF', 'CIC', 'SEN'):
        f = os.path.join(ROOT, 'editions', ED, 'passes', TID[k] + '.json')
        if os.path.exists(f):
            for r in json.load(open(f))['rows']: OTHER.setdefault((r['unit'], r['at'][0][0]), []).append((r['at'][0][1], r['at'][0][2], '%s, %s, row %d (%s)' % (r['work'], r['locus'], r['id'], r['label'])))
LABELS = {'verbatim', 'close paraphrase', 'loose paraphrase', 'shared argument', 'citation', 'commonplace'}
def part_text(uid, part): return U[uid].get('text', '') if part == 't' else U[uid]['notes'][int(part[1:])]['text']
rows = [dict(r, key='S|%d' % i, step='S') for i, r in enumerate(json.load(open(os.path.join(D, 'rows_S.json'))))]
rows += [dict(r, key='F|%d' % i, step='F') for i, r in enumerate(json.load(open(os.path.join(D, 'rows_F.json'))))]
if MODE == 'check':
    CD = sys.argv[3]; os.makedirs(os.path.join(CD, 'out'), exist_ok=True); random.seed(11)
    big = [r for r in rows if r['step'] == 'S' and r['matched'] >= 8]
    big = [r for r in big if r['src'] in ('CIC', 'SEN') or r['matched'] >= 12]
    todo = [r for r in rows if r['step'] == 'F' or r['matched'] < 8 or (r['src'] in ('JBP', 'OFF') and r['matched'] < 12)] + random.sample(big, min(40, len(big)))
    if DJN: todo = [r for r in rows if not legal(r['passage'])]
    order = {uid: i for i, uid in enumerate(U)}; todo.sort(key=lambda r: (order[r['unit']], r['at'][1]))
    cap = lambda t, n: t if len(t) <= n else t[:n] + ' [... cut]'
    per = 36 if DJN else 25
    for k in range(0, len(todo), per):
        part = todo[k:k + per]; name = 'k%03d' % (k // per); out = []
        for r in part:
            t = part_text(r['unit'], r['part']); a, b = r['at'][1], r['at'][2]
            ctx = t[max(0, a - 600):a] + ' [[' + t[a:b] + ']] ' + t[b:b + 400]
            s = SEG[r['seg']]; seg = cap(s['text'], 3000)
            if DJN:
                ctx = t[max(0, a - 400):a] + ' [[' + t[a:b] + ']] ' + t[b:b + 300]
                i = s['text'].find(r['source']); i = max(i, 0); x, y = max(0, i - 1200), i + len(r['source']) + 1200
                seg = ('[...] ' if x else '') + s['text'][x:y] + (' [...]' if y < len(s['text']) else '')
            also = ['ALSO MATCHED ON THESE WORDS: ' + w for x, y, w in OTHER.get((r['unit'], r['part']), []) if x < r['at'][2] and r['at'][1] < y]
            out.append('ITEM %s | step %s | Heineccius %s, %s | label %s | matched words %d\nHEINECCIUS (the passage in [[ ]], with its context):\n%s\n'
                       'SOURCE SEGMENT: %s %s\n%s\nSOURCE PASSAGE: %s\n%s' % (
                r['key'], r['step'], r['unit'], 'text' if r['part'] == 't' else 'note %d (%s)' % (int(r['part'][1:]), U[r['unit']]['notes'][int(r['part'][1:])]['mark']),
                r['label'], r['matched'], ctx, s['work'] if DJN else NAME[s['src']] + ', ' + s['work'], s['locus'], seg, r['source'], ''.join(x + '\n' for x in also)))
        text = '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
        open(os.path.join(CD, name + '.txt'), 'w').write(text)
        json.dump([r['key'] for r in part], open(os.path.join(CD, name + '.json'), 'w'))
    print(len(todo), 'items;', (len(todo) + per - 1) // per, 'batches', '; legal citations dropped by script: %d' % sum(1 for r in rows if legal(r['passage'])) if DJN else '')
    sys.exit()
CD, DATE = sys.argv[3], sys.argv[4]
V = {v['key']: v for f in glob.glob(os.path.join(CD, 'out', '*.json')) for v in json.load(open(f)).get('verdicts', [])}
out, stat = collections.defaultdict(list), collections.Counter()
order = {uid: i for i, uid in enumerate(U)}
for r in sorted(rows, key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][1])):
    v = V.get(r['key']); lab, conf = r['label'], r['confidence']; review = None; reason = ''
    if DJN and legal(r['passage']): stat['S legal citation (script)'] += 1; continue
    if DJN and not v: stat['S no verdict'] += 1; continue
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
    if k in ('JBP', 'OFF', 'DJN'): row['work'] = SEG[r['seg']]['work']; row['toUnit'] = SEG[r['seg']]['unit']
    if review: row['review'] = review
    out[k].append(row)
print('verdicts', dict(stat)); print({k: (len(v), dict(collections.Counter(x['status'] for x in v)), dict(collections.Counter(x['label'] for x in v))) for k, v in out.items()})
if '--write' in sys.argv:
    pdir = os.path.join(ROOT, 'editions', ED, 'passes'); os.makedirs(pdir, exist_ok=True)
    for k, rs in out.items():
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': TID[k], 'date': DATE, 'textLayer': LAYER[k],
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, TID[k]),
                       'steps': {'S': 'Shared wording, Latin against Latin: rare word 4-grams, then word alignment; a run of four matched words or more; a Grotius or Pufendorf row gives way to a Cicero or Seneca row on the same words (tools/transcription/hei_shared.py)',
                                 'F': "Near each mention of %s that no S row covers, word stems against the named work (tools/transcription/hei_shared.py); every F row read by the second reader" % NAME[k],
                                 'K': 'Read again by Claude Sonnet (every F row, every S row of fewer than eight matched words, every Grotius or Pufendorf row of fewer than twelve, a sample of the others): keep, weak (possible) or drop'},
                       'description': "Heineccius's quotations and paraphrases of %s in the Elementa iuris naturae et gentium (1738): the text and the notes (*). "
                                      'status match: confidence >= 0.5; possible: 0.3-0.5.' % NAME[k],
                       'sourceLabel': 'source (%s)' % NAME[k]},
             'rows': [dict({'id': BASE[k] + i}, **r) for i, r in enumerate(rs)]}
        if DJN:
            P['table']['steps'] = {'S': P['table']['steps']['S'],
                                   'K': 'Every row read again by Claude Sonnet (LEAN_CHECK_PROMPT_HEI_DJN.md): keep, weak (possible) or drop; a shared legal citation dropped by script'}
            P['table']['description'] = ("Heineccius's quotations and paraphrases of Pufendorf's De iure naturae et gentium (the Latin of 1688) in the Elementa "
                                         "iuris naturae et gentium (1738): the text and the notes (*). Many are lines of a third author (a poet, a historian, "
                                         "a Roman law) that both quote: weak, label commonplace, where Heineccius may have them from either. "
                                         "status match: confidence >= 0.5; possible: 0.3-0.5.")
        json.dump(P, open(os.path.join(pdir, '%s.json' % TID[k]), 'w'), ensure_ascii=False, indent=1)
    print('written')
