# tho_merge.py <reuse dir> check <check dir> | <reuse dir> write <check dir> <date> [--write]
# The reuse rows of Thomasius's Institutiones jurisprudentiae divinae (1688) against Pufendorf's De officio (1673) and Elementorum (1672),
# Grotius (1646), Cicero and Seneca (tools/transcription/tho_shared.py: step S, <dir>/rows_S.json; step F, <dir>/rows_F.json), as
# tools/transcription/hut_merge.py: every row goes to the second reader (Claude Sonnet, LEAN_CHECK_PROMPT_THO.md).
#  - write: the reader's verdicts decide the rows (keep; weak: possible, 0.3-0.45; drop: left out). Rows go to
#    editions/thomasius-institutiones-1688/passes/<text id>.json. A row on an edition of the collection names its unit (toUnit).
#  - --src DJN (2026-12-29): the rows against Pufendorf, De jure naturae et gentium (1688), as tools/transcription/hei_merge.py --src DJN
#    (tools/transcription/tho_shared.py <dir> --src DJN). check: a passage that is only a book or page citation ("p. m. 27. seqq.") is
#    dropped by script; every other row goes to Claude Sonnet (<check dir>/kNNN.txt), and every row of fewer than eight matched words
#    also to Claude Opus (<check dir>/oNNN.txt), each reading on its own (LEAN_CHECK_PROMPT_THO_DJN.md). The source segment is cut
#    around the matched passage (1,200 characters each side), and the rows of the other passes on the same letters are named; 36 items
#    a batch or fewer, evenly filled. write: the Claude Opus verdict decides a row it read, else the Claude Sonnet verdict; a row
#    without a verdict is left out. Only the DJN pass is written (ids 9000 + n); the citation rows of tools/transcription/tho_cite.py
#    are added after it. write counts the kept rows whose source passage stands, half of it or more, in a 1684 addition of De jure
#    naturae (editions/pufendorf-de-jure-naturae-1688/layers/additions-1684.json; "added", "§ added", "changed in 1684"). Thomasius
#    wrote after 1684, so such a row shows only that he read the enlarged text (Frankfurt 1684); the rows get no mark.
import sys, os, re, json, glob, random, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from tho_segments import segments
D, MODE = sys.argv[1], sys.argv[2]
DJN = '--src' in sys.argv and sys.argv[sys.argv.index('--src') + 1] == 'DJN'
ED = 'thomasius-institutiones-1688'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
SEG = segments(('CIC', 'SEN', 'DJN')) if DJN else segments()
TID = {'ELE': 'pufendorf-elementorum-1672', 'CIC': 'cicero-latin', 'SEN': 'seneca-latin', 'JBP': 'grotius-de-jure-belli-1646', 'OFF': 'pufendorf-de-officio-1673',
       'DJN': 'pufendorf-de-jure-naturae-1688'}
FAM = {'ELE': 'P', 'CIC': 'C', 'SEN': 'S', 'JBP': 'G', 'OFF': 'P', 'DJN': 'P'}
NAME = {'ELE': 'Pufendorf', 'CIC': 'Cicero', 'SEN': 'Seneca', 'JBP': 'Grotius', 'OFF': 'Pufendorf', 'DJN': 'Pufendorf'}
LAYER = {'CIC': 'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0); De legibus from The Latin Library. Fetched and cut into sections by tools/transcription/latin_sources.py; not kept in the repository.',
         'SEN': 'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0): tragedies, De beneficiis, De clementia, Epistulae; the Dialogi and Naturales quaestiones from The Latin Library. Fetched and cut into sections by tools/transcription/latin_sources.py; not kept in the repository.'}
LAYER['JBP'] = "The collection's edition grotius-de-jure-belli-1646: vision transcription of the Naples copy of Amsterdam 1646 (texts/grotius-de-jure-belli-1646/)."
LAYER['ELE'] = "The collection's edition pufendorf-elementorum-1672: vision transcription of the Berkeley copy of Cambridge 1672 (texts/pufendorf-elementorum-1672/)."
LAYER['OFF'] = "The collection's edition pufendorf-de-officio-1673: vision transcription of the Rome copy of Lund 1673 (texts/pufendorf-de-officio-1673/)."
LAYER['DJN'] = "The collection's edition pufendorf-de-jure-naturae-1688: vision transcription of the photographic facsimile of Amsterdam 1688 in the Classics of International Law (1934) (texts/pufendorf-de-jure-naturae-1688/)."
SEG_WORK = {'OFF': "Pufendorf's De officio hominis et civis", 'ELE': "Pufendorf's Elementorum jurisprudentiae universalis", 'JBP': "Grotius's De iure belli ac pacis",
            'DJN': "Pufendorf's De jure naturae et gentium"}
BASE = {'ELE': 2000, 'CIC': 5000, 'SEN': 7000, 'JBP': 1000, 'OFF': 3000, 'DJN': 9000}
CW = re.compile(r'^(?:\d+[.,]?|[A-Za-z]{1,2}\.|§\.?|seqq?\.?|sqq?\.|idem|ibid\.?|cap\.|lib\.|&|et|it\.)$', re.I)
def citeonly(p): return all(CW.match(x) for x in p.split())   # a passage that is only a book or page citation
OTHER = {}
if DJN:   # the rows of the other passes, to name them beside a DJN row on the same letters
    for k in ('OFF', 'ELE', 'JBP', 'CIC', 'SEN'):
        f = os.path.join(ROOT, 'editions', ED, 'passes', TID[k] + '.json')
        if os.path.exists(f):
            for r in json.load(open(f))['rows']: OTHER.setdefault((r['unit'], r['at'][0][0]), []).append((r['at'][0][1], r['at'][0][2], '%s, %s, row %d (%s)' % (r['work'], r['locus'], r['id'], r['label'])))
    ADD = collections.defaultdict(list)   # the 1684 additions of De jure naturae, by unit
    for it in json.load(open(os.path.join(ROOT, 'editions', TID['DJN'], 'layers', 'additions-1684.json')))['items']:
        if it['type'] != 'dropped in 1684': ADD[it['unit']] += [(a, b) for p, a, b in it.get('at', []) if p == 't']
def on1684(r):   # the share of the source passage that stands in a 1684 addition
    a, b = r['sat']; return sum(max(0, min(b, y) - max(a, x)) for x, y in ADD[r['toUnit']]) / max(1, b - a)
LABELS = {'verbatim', 'close paraphrase', 'loose paraphrase', 'shared argument', 'citation', 'commonplace'}
def part_text(uid, part): return U[uid].get('text', '') if part == 't' else U[uid]['notes'][int(part[1:])]['text']
rows = [dict(r, key='S|%d' % i, step='S') for i, r in enumerate(json.load(open(os.path.join(D, 'rows_S.json'))))]
rows += [dict(r, key='F|%d' % i, step='F') for i, r in enumerate(json.load(open(os.path.join(D, 'rows_F.json'))))]
if MODE == 'check' and DJN:
    CD = sys.argv[3]; os.makedirs(os.path.join(CD, 'out'), exist_ok=True)
    order = {uid: i for i, uid in enumerate(U)}
    todo = sorted([r for r in rows if not citeonly(r['passage'])], key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][1]))
    def item(r):
        t = part_text(r['unit'], r['part']); a, b = r['at'][1], r['at'][2]
        ctx = t[max(0, a - 400):a] + ' [[' + t[a:b] + ']] ' + t[b:b + 300]
        s = SEG[r['seg']]; x, y = max(0, r['sat'][0] - 1200), r['sat'][1] + 1200
        seg = ('[...] ' if x else '') + s['text'][x:y] + (' [...]' if y < len(s['text']) else '')
        also = ['ALSO MATCHED ON THESE WORDS: ' + w for x, y, w in OTHER.get((r['unit'], r['part']), []) if x < r['at'][2] and r['at'][1] < y]
        return ('ITEM %s | Institutiones %s | label %s | matched words %d\nINSTITUTIONES (the passage in [[ ]], with its context):\n%s\n'
                'SOURCE SEGMENT: %s %s\n%s\nSOURCE PASSAGE: %s\n%s' % (r['key'], r['unit'], r['label'], r['matched'], ctx, s['work'], s['locus'], seg, r['source'],
                                                                     ''.join(z + '\n' for z in also)))
    for pre, its in (('k', todo), ('o', [r for r in todo if r['matched'] < 8])):
        per = -(-len(its) // -(-len(its) // 36))   # 36 a batch or fewer, evenly filled
        for k in range(0, len(its), per):
            part = its[k:k + per]; name = '%s%03d' % (pre, k // per)
            text = '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(item(r) for r in part).split('\n'))
            open(os.path.join(CD, name + '.txt'), 'w').write(text)
            json.dump([r['key'] for r in part], open(os.path.join(CD, name + '.json'), 'w'))
        print(pre, len(its), 'items;', -(-len(its) // per), 'batches of', per, 'or fewer')
    print('citations only, dropped by script:', sum(1 for r in rows if citeonly(r['passage'])))
    sys.exit()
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
            out.append('ITEM %s | step %s | Institutiones %s | label %s | matched words %d\nINSTITUTIONES (the passage in [[ ]], with its context):\n%s\n'
                       'SOURCE SEGMENT: %s, %s %s\n%s\nSOURCE PASSAGE: %s\n' % (
                r['key'], r['step'], r['unit'], r['label'], r['matched'], ctx, NAME[s['src']], s['work'], s['locus'], cap(s['text'], 3000), r['source']))
        text = '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
        open(os.path.join(CD, name + '.txt'), 'w').write(text)
        json.dump([r['key'] for r in part], open(os.path.join(CD, name + '.json'), 'w'))
    print(len(todo), 'items;', (len(todo) + 24) // 25, 'batches')
    sys.exit()
CD, DATE = sys.argv[3], sys.argv[4]
V = {v['key']: v for f in glob.glob(os.path.join(CD, 'out', '*.json')) for v in json.load(open(f)).get('verdicts', [])}
if DJN:   # the Claude Opus reading (oNNN) decides the rows it read; the Claude Sonnet reading (kNNN) the others
    V1 = {v['key']: v for f in sorted(glob.glob(os.path.join(CD, 'out', 'k*.json'))) for v in json.load(open(f)).get('verdicts', [])}
    V2 = {v['key']: dict(v, step='K2') for f in sorted(glob.glob(os.path.join(CD, 'out', 'o*.json'))) for v in json.load(open(f)).get('verdicts', [])}
    V = dict(V1, **V2)
    both = [k for k in V2 if k in V1]
    print('read twice', len(both), 'same verdict', sum(V1[k]['verdict'] == V2[k]['verdict'] for k in both),
          dict(collections.Counter((V1[k]['verdict'], V2[k]['verdict']) for k in both if V1[k]['verdict'] != V2[k]['verdict'])))
out, stat = collections.defaultdict(list), collections.Counter()
order = {uid: i for i, uid in enumerate(U)}
for r in sorted(rows, key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][1])):
    v = V.get(r['key']); lab, conf = r['label'], r['confidence']; review = None; reason = ''
    if DJN and citeonly(r['passage']): stat['S citation only (script)'] += 1; continue
    if DJN and not v: stat['S no verdict'] += 1; continue
    if v:
        stat[r['step'] + ' ' + v['verdict']] += 1
        if v['verdict'] == 'drop': continue
        lab = (v.get('label') or lab).lower(); lab = lab if lab in LABELS else r['label']
        conf = round(float(v.get('confidence', conf)), 2)
        if v['verdict'] == 'weak': conf = min(conf, 0.45)
        conf = max(conf, 0.3); review = {'step': v.get('step', 'K'), 'verdict': v['verdict'], 'confidence': conf, 'reason': v.get('reason', ''), 'date': DATE}
    elif r['step'] == 'F': stat['F no verdict'] += 1; continue
    if r['step'] == 'S': reason = '%d words shared in a run (coverage %.2f).' % (r['matched'], r['cov'])
    else: reason = 'Near the mention "%s": %d words shared.' % (r['mention'][:60].strip(), r['matched'])
    if DJN and on1684(r) > 0: stat['kept, touching a 1684 addition'] += 1
    if DJN and on1684(r) >= 0.5: stat['kept, on a 1684 addition (half or more)'] += 1; print('  on a 1684 addition:', r['unit'], r['toUnit'], r['passage'][:70])
    k = r['src']
    row = {'unit': r['unit'], 'at': [r['at']], 'family': FAM[k], 'work': '%s, %s' % (NAME[k], re.sub(r'\s*\d+$', '', SEG[r['seg']]['work'])),
           'locus': ('%s %s' % (re.search(r'\d+$', SEG[r['seg']]['work']).group(0), r['locus']) if re.search(r'\s\d+$', SEG[r['seg']]['work']) else r['locus']),
           'page': '', 'inNote': r['part'] != 't', 'label': lab, 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': r['step'],
           'passage': r['passage'], 'source': r['source'], 'reason': reason,
           'links': [['Perseus' if 'perseus' in r['url'] else 'The Latin Library', r['url']]] if r['url'] else []}
    if k not in ('CIC', 'SEN'): row['work'] = SEG[r['seg']]['work']; row['toUnit'] = SEG[r['seg']]['unit']
    if review: row['review'] = review
    out[k].append(row)
print('verdicts', dict(stat)); print({k: (len(v), dict(collections.Counter(x['status'] for x in v)), dict(collections.Counter(x['label'] for x in v))) for k, v in out.items()})
if '--write' in sys.argv:
    pdir = os.path.join(ROOT, 'editions', ED, 'passes'); os.makedirs(pdir, exist_ok=True)
    for k, rs in out.items():
        if DJN and k != 'DJN': continue
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': TID[k], 'date': DATE, 'textLayer': LAYER[k],
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, TID[k]),
                       'steps': {'S': "Shared wording, Latin against Latin: rare word 4-grams, then word alignment; a run of four matched words or more; a row on a later author gives way to a Cicero or Seneca row on the same words (tools/transcription/tho_shared.py)",
                                 'F': "Near each mention of %s that no S row covers, word stems against the named work (tools/transcription/tho_shared.py); every F row read by the second reader" % NAME[k],
                                 'K': 'Read again by Claude Sonnet, every row: keep, weak (possible) or drop'},
                       'description': "Thomasius's quotations and paraphrases of %s in the Institutiones jurisprudentiae divinae (1688). status match: confidence >= 0.5; possible: 0.3-0.5." % (
                           SEG_WORK.get(k, NAME[k])),
                       'sourceLabel': 'source (%s)' % NAME[k]},
             'rows': [dict({'id': BASE[k] + i}, **r) for i, r in enumerate(rs)]}
        if DJN:
            P['table']['steps'] = {'S': "Shared wording, Latin against Latin: rare word 4-grams, then word alignment; a run of four matched words or more; a row gives way to a Cicero or Seneca row on the same words; De officio, which abridges De jure naturae, is matched in its own table (tools/transcription/tho_shared.py --src DJN)",
                                   'K': 'Every row read again by Claude Sonnet (LEAN_CHECK_PROMPT_THO_DJN.md): keep, weak (possible) or drop; a passage that is only a citation dropped by script',
                                   'K2': 'Every row of fewer than eight matched words read on its own by Claude Opus (the same prompt); its verdict decides the row'}
            P['table']['description'] = ("Thomasius's quotations and paraphrases of Pufendorf's De jure naturae et gentium (the Latin of 1688, which reprints Frankfurt 1684) "
                                         "in the Institutiones jurisprudentiae divinae (1688). De officio (1673) abridges De jure naturae: where Thomasius's words stand in both, "
                                         "each has its row in its own table. "
                                         "status match: confidence >= 0.5; possible: 0.3-0.5.")
        json.dump(P, open(os.path.join(pdir, '%s.json' % TID[k]), 'w'), ensure_ascii=False, indent=1)
    print('written')
