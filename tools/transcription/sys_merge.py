# sys_merge.py <reuse dir> check <check dir> | <reuse dir> write <check dir> <date> [--write]
# The shared-wording rows of Hutcheson's System of Moral Philosophy (1755) against his Inquiry (1726), his Essay on the Passions
# (1730), Cicero, Seneca, Carmichael (1724), De officio (1673), Grotius (1646) and Cumberland (1672) (tools/transcription/sys_shared.py:
# step S, <dir>/rows_S.json; step F, <dir>/rows_F.json), as tools/transcription/hut_merge.py: every row goes to the second reader
# (Claude Sonnet, LEAN_CHECK_PROMPT_SYS.md).
#  - write: the reader's verdicts decide the rows (keep; weak: possible, 0.3-0.45; drop: left out). Rows go to
#    editions/hutcheson-system-1755/passes/<text id>.json. A row on an edition of the collection names its unit (toUnit).
import sys, os, re, json, glob, random, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from sys_sources import segments
D, MODE = sys.argv[1], sys.argv[2]
ED = 'hutcheson-system-1755'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
SEG = segments()
TID = {'HUT26': 'hutcheson-inquiry-1726', 'HUT30': 'hutcheson-passions-1730', 'CAR': 'carmichael-supplementa-1724', 'CIC': 'cicero-latin', 'SEN': 'seneca-latin', 'JBP': 'grotius-de-jure-belli-1646', 'OFF': 'pufendorf-de-officio-1673', 'CUM': 'cumberland-de-legibus-1672'}
FAM = {'HUT26': 'Hu', 'HUT30': 'Hu', 'CAR': 'Cm', 'CIC': 'C', 'SEN': 'S', 'JBP': 'G', 'OFF': 'P', 'CUM': 'Cu'}
NAME = {'HUT26': 'Hutcheson', 'HUT30': 'Hutcheson', 'CAR': 'Carmichael', 'CIC': 'Cicero', 'SEN': 'Seneca', 'JBP': 'Grotius', 'OFF': 'Pufendorf', 'CUM': 'Cumberland'}
LAYER = {'CIC': 'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0); De legibus from The Latin Library. Fetched and cut into sections by tools/transcription/latin_sources.py; not kept in the repository.',
         'SEN': 'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0): tragedies, De beneficiis, De clementia, Epistulae; the Dialogi and Naturales quaestiones from The Latin Library. Fetched and cut into sections by tools/transcription/latin_sources.py; not kept in the repository.'}
LAYER['HUT26'] = 'archive.org OCR (hOCR) of inquiryintoorigi1726hutc, the second edition (London 1726), one segment a printed page.'
LAYER['HUT30'] = 'archive.org OCR (hOCR) of bim_eighteenth-century_an-essay-on-the-nature-a_hutcheson-francis_1730, the second edition (London 1730), one segment a printed page.'
LAYER['JBP'] = "The collection's edition grotius-de-jure-belli-1646: vision transcription of the Naples copy of Amsterdam 1646 (texts/grotius-de-jure-belli-1646/)."
LAYER['CUM'] = "The collection's edition cumberland-de-legibus-1672: vision transcription of the Berkeley copy of London 1672, the Prolegomena from the Michigan copy (texts/cumberland-de-legibus-1672/)."
LAYER['CAR'] = "The collection's edition carmichael-supplementa-1724: vision transcription of the British Museum copy of Edinburgh 1724 on microfilm (texts/carmichael-supplementa-1724/); Carmichael's own words only (preface, Supplementa, Appendix, observations)."
LAYER['OFF'] = "The collection's edition pufendorf-de-officio-1673: vision transcription of the Rome copy of Lund 1673 (texts/pufendorf-de-officio-1673/)."
SEG_WORK = {'HUT26': 'his Inquiry into the Original of our Ideas of Beauty and Virtue (2nd ed., 1726)', 'HUT30': 'his Essay on the Nature and Conduct of the Passions and Affections (2nd ed., 1730)'}
BASE = {'HUT26': 10000, 'HUT30': 11000, 'CAR': 2000, 'CIC': 5000, 'SEN': 7000, 'JBP': 1000, 'OFF': 3000, 'CUM': 9000}
LABELS = {'verbatim', 'close paraphrase', 'loose paraphrase', 'shared argument', 'citation', 'commonplace'}
def part_text(uid, part): return U[uid].get('text', '') if part == 't' else U[uid]['notes'][int(part[1:])]['text']
rows = [dict(r, key='S|%d' % i, step='S') for i, r in enumerate(json.load(open(os.path.join(D, 'rows_S.json'))))]
rows += [dict(r, key='F|%d' % i, step='F') for i, r in enumerate(json.load(open(os.path.join(D, 'rows_F.json'))))]
if MODE == 'check':
    CD = sys.argv[3]; os.makedirs(os.path.join(CD, 'out'), exist_ok=True); random.seed(11)
    todo = list(rows)
    order = {uid: i for i, uid in enumerate(U)}; todo.sort(key=lambda r: (order[r['unit']], r['at'][1]))
    cap = lambda t, n: t if len(t) <= n else t[:n] + ' [... cut]'
    for k in range(0, len(todo), 25):
        part = todo[k:k + 25]; name = 'k%03d' % (k // 25); out = []
        for r in part:
            t = part_text(r['unit'], r['part']); a, b = r['at'][1], r['at'][2]
            ctx = t[max(0, a - 600):a] + ' [[' + t[a:b] + ']] ' + t[b:b + 400]
            s = SEG[r['seg']]
            out.append('ITEM %s | step %s | System %s | label %s | matched words %d\nSYSTEM (the passage in [[ ]], with its context):\n%s\n'
                       'SOURCE SEGMENT: %s, %s %s\n%s\nSOURCE PASSAGE: %s\n' % (
                r['key'], r['step'], r['unit'], r['label'], r['matched'], ctx, NAME[s['src']], s['work'].replace('Hutcheson, ', ''), s['locus'], cap(s['text'], 3000), r['source']))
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
           'page': SEG[r['seg']].get('page', ''), 'inNote': r['part'] != 't', 'label': lab, 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': r['step'],
           'passage': r['passage'], 'source': r['source'], 'reason': reason,
           'links': [[('archive.org, %s' % SEG[r['seg']]['locus']) if 'archive.org' in r['url'] else 'Perseus' if 'perseus' in r['url'] else 'The Latin Library', r['url']]] if r['url'] else []}
    if k in ('HUT26', 'HUT30'): row['work'] = SEG[r['seg']]['work']
    elif k not in ('CIC', 'SEN'): row['work'] = SEG[r['seg']]['work']; row['toUnit'] = SEG[r['seg']]['unit']
    if review: row['review'] = review
    out[k].append(row)
print('verdicts', dict(stat)); print({k: (len(v), dict(collections.Counter(x['status'] for x in v)), dict(collections.Counter(x['label'] for x in v))) for k, v in out.items()})
if '--write' in sys.argv:
    pdir = os.path.join(ROOT, 'editions', ED, 'passes'); os.makedirs(pdir, exist_ok=True)
    for k, rs in out.items():
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': TID[k], 'date': DATE, 'textLayer': LAYER[k],
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, TID[k]),
                       'steps': {'S': ("Shared wording, English against English: rare word 4-grams (in at most three pages), then word alignment; a run of five matched words or more with three content words; s, long s and f as one letter (tools/transcription/sys_shared.py)" if k in ('HUT26', 'HUT30') else
                                       "Shared wording, Latin against Latin, in Hutcheson's Latin quotations: rare word 4-grams, then word alignment; a run of four matched words or more (tools/transcription/sys_shared.py)"),
                                 'F': "Near each mention of %s that no S row covers, word stems against the named work (tools/transcription/sys_shared.py); every F row read by the second reader" % NAME[k],
                                 'K': 'Read again by Claude Sonnet, every row: keep, weak (possible) or drop'},
                       'description': ("Hutcheson's own earlier wording, from %s, in the System (1755). status match: confidence >= 0.5; possible: 0.3-0.5." % SEG_WORK[k]) if k in ('HUT26', 'HUT30') else
                                      "Hutcheson's quotations of %s in the System (1755). status match: confidence >= 0.5; possible: 0.3-0.5." % (
                           "Carmichael's own words (his preface, Supplementa and observations on Pufendorf's De officio)" if k == 'CAR' else NAME[k]),
                       'sourceLabel': 'source (%s)' % ({'HUT26': 'Inquiry', 'HUT30': 'Essay'}.get(k) or NAME[k])},
             'rows': [dict({'id': BASE[k] + i}, **r) for i, r in enumerate(rs)]}
        json.dump(P, open(os.path.join(pdir, '%s.json' % TID[k]), 'w'), ensure_ascii=False, indent=1)
    print('written')
