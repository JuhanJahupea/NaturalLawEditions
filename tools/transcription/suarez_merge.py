# suarez_merge.py <base> <reuse dir> check <check dir> | <base> <reuse dir> write <check dir> <date> [--write]
# The reuse rows of the Suárez editions (base leg, dfi, trv) (tools/transcription/suarez_shared.py: step S, <dir>/rows_S.json;
# step F, <dir>/rows_F.json), as tools/transcription/praedae_merge.py: every row goes to the second reader (Claude Sonnet,
# LEAN_CHECK_PROMPT_SUAREZ.md); keys carry the base (dfi|S|12).
#  - write: the reader's verdicts decide the rows (keep; weak: possible, 0.3-0.45; drop: left out). Rows go to
#    editions/<base edition>/passes/<text id>.json. A row on an edition of the collection names its unit (toUnit).
import sys, os, re, json, glob, random, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from suarez_segments import BASES, segments, OWN
BASE, D, MODE = sys.argv[1], sys.argv[2], sys.argv[3]
ED = BASES[BASE]['ed']
WNAME = {'leg': 'De legibus', 'dfi': 'Defensio fidei', 'trv': 'De triplici virtute', 'ln': 'Light of Nature', 'lai': 'De laicis', 'pot': 'De potestate',
         'dfib': 'Defensio fidei', 'trvb': 'De triplici virtute', 'jbpb': 'De iure belli ac pacis'}[BASE]
AUTHOR = {'ln': 'Culverwell', 'lai': 'Bellarmine', 'pot': 'Bellarmine', 'jbpb': 'Grotius'}.get(BASE, 'Suárez')
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
SEG = segments(BASE)
TID = {'CIC': 'cicero-latin', 'SEN': 'seneca-latin', 'DIG': 'digest-latin', 'INST': 'institutes-latin', 'COD': 'codex-latin',
       'STH': 'aquinas-summa-latin', 'LEG': 'suarez-de-legibus-1612', 'DFI': 'suarez-defensio-fidei-1613',
       'TRV': 'suarez-de-triplici-virtute-1621', 'JBP': 'grotius-de-jure-belli-1646',
       'LAI': 'bellarmine-de-laicis-1620', 'POT': 'bellarmine-de-potestate-1610'}
FAM = {'CIC': 'C', 'SEN': 'S', 'DIG': 'R', 'INST': 'R', 'COD': 'R', 'STH': 'T', 'LEG': 'U', 'DFI': 'U', 'TRV': 'U', 'JBP': 'G', 'LAI': 'B', 'POT': 'B'}
NAME = {'CIC': 'Cicero', 'SEN': 'Seneca', 'DIG': 'Justinian', 'INST': 'Justinian', 'COD': 'Justinian', 'STH': 'Aquinas', 'LEG': 'Suárez', 'DFI': 'Suárez', 'TRV': 'Suárez', 'JBP': 'Grotius', 'LAI': 'Bellarmine', 'POT': 'Bellarmine'}
LAYER = {'CIC': 'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0); De legibus from The Latin Library. Fetched and cut into sections by tools/transcription/latin_sources.py; not kept in the repository.',
         'SEN': 'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0): tragedies, De beneficiis, De clementia, Epistulae; the Dialogi and Naturales quaestiones from The Latin Library. Fetched and cut into sections by tools/transcription/latin_sources.py; not kept in the repository.'}
for k, w in (('DIG', 'Digest'), ('INST', 'Institutes'), ('COD', 'Codex')):
    LAYER[k] = "The Latin Library (thelatinlibrary.com/justinian.html): the %s, cut by %s by tools/transcription/justinian_sources.py; not kept in the repository." % (w, 'paragraph' if k == 'INST' else 'lex')
LAYER['STH'] = "Corpus Thomisticum (corpusthomisticum.org): the Leonine text (Rome 1891-1892), keyed by Roberto Busa SJ, revised by Enrique Alarcón; I-II qq. 90-97, II-II qq. 1-16, 34-43, 57-60, cut by article part by tools/transcription/aquinas_sources.py; not kept in the repository."
LAYER['LEG'] = "The collection's edition suarez-de-legibus-1612: vision transcription of the Boston College copy of Coimbra 1612 (texts/suarez-de-legibus-1612/)."
LAYER['DFI'] = "The collection's edition suarez-defensio-fidei-1613: vision transcription of the Boston College copy of Coimbra 1613 (texts/suarez-defensio-fidei-1613/)."
LAYER['TRV'] = "The collection's edition suarez-de-triplici-virtute-1621: vision transcription of the Lyon 1621 print (texts/suarez-de-triplici-virtute-1621/)."
LAYER['JBP'] = "The collection's edition grotius-de-jure-belli-1646: vision transcription of the Amsterdam 1646 print (texts/grotius-de-jure-belli-1646/)."
LAYER['LAI'] = "The collection's edition bellarmine-de-laicis-1620: vision transcription of the Rome copy of Paris 1620 (texts/bellarmine-de-laicis-1620/)."
LAYER['POT'] = "The collection's edition bellarmine-de-potestate-1610: vision transcription of the Rome copy of Rome 1610 (texts/bellarmine-de-potestate-1610/)."
SEG_WORK = {'LEG': "his own De legibus" if BASE != 'ln' else "Suárez's De legibus", 'DFI': "his own Defensio fidei" if BASE != 'ln' else "Suárez's Defensio fidei",
            'TRV': "Suárez's De triplici virtute", 'LAI': "his own De laicis" if BASE == 'pot' else "Bellarmine's De laicis",
            'POT': "Bellarmine's Tractatus de potestate summi pontificis", 'JBP': "Grotius's De iure belli ac pacis", 'DIG': "Justinian's Digest", 'INST': "Justinian's Institutes", 'COD': "Justinian's Codex", 'STH': "Aquinas's Summa theologiae"}
BASE_ID = {'LEG': 1000, 'DFI': 2000, 'DIG': 3000, 'INST': 4000, 'COD': 4500, 'CIC': 5000, 'STH': 6000, 'SEN': 7000, 'TRV': 2500, 'JBP': 8000, 'LAI': 9000, 'POT': 9500}
LABELS = {'verbatim', 'close paraphrase', 'loose paraphrase', 'shared argument', 'citation', 'commonplace'}
def part_text(uid, part): return U[uid].get('text', '') if part == 't' else U[uid]['notes'][int(part[1:])]['text']
rows = [dict(r, key='%s|S|%d' % (BASE, i), step='S') for i, r in enumerate(json.load(open(os.path.join(D, 'rows_S.json'))))]
rows += [dict(r, key='%s|F|%d' % (BASE, i), step='F') for i, r in enumerate(json.load(open(os.path.join(D, 'rows_F.json'))))]
if MODE == 'check':
    CD = sys.argv[4]; os.makedirs(os.path.join(CD, 'out'), exist_ok=True); random.seed(11)
    todo = list(rows)
    order = {uid: i for i, uid in enumerate(U)}; todo.sort(key=lambda r: (order[r['unit']], r['at'][1]))
    cap = lambda t, n: t if len(t) <= n else t[:n] + ' [... cut]'
    for k in range(0, len(todo), 25):
        part = todo[k:k + 25]; name = '%s%03d' % (BASE, k // 25); out = []
        for r in part:
            t = part_text(r['unit'], r['part']); a, b = r['at'][1], r['at'][2]
            ctx = t[max(0, a - 600):a] + ' [[' + t[a:b] + ']] ' + t[b:b + 400]
            s = SEG[r['seg']]
            out.append(('ITEM %s | step %s | ' + WNAME + ' %s | label %s | matched words %d\n' + WNAME.upper() + ' (the passage in [[ ]], with its context):\n%s\n'
                       'SOURCE SEGMENT: %s, %s %s\n%s\nSOURCE PASSAGE: %s\n') % (
                r['key'], r['step'], r['unit'], r['label'], r['matched'], ctx, NAME[s['src']], s['work'], s['locus'], cap(s['text'], 3000), r['source']))
        text = '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
        open(os.path.join(CD, name + '.txt'), 'w').write(text)
        json.dump([r['key'] for r in part], open(os.path.join(CD, name + '.json'), 'w'))
    print(len(todo), 'items;', (len(todo) + 24) // 25, 'batches')
    sys.exit()
CD, DATE = sys.argv[4], sys.argv[5]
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
           'links': [['Perseus' if 'perseus' in r['url'] else 'Corpus Thomisticum' if 'thomisticum' in r['url'] else 'The Latin Library', r['url']]] if r['url'] else []}
    if k in OWN: row['work'] = SEG[r['seg']]['work']; row['toUnit'] = SEG[r['seg']]['unit']
    elif k == 'STH': row['work'] = 'Aquinas, ' + SEG[r['seg']]['work']; row['locus'] = r['locus']
    elif k in ('DIG', 'INST', 'COD'): row['work'] = 'Justinian, ' + SEG[r['seg']]['work']
    if review: row['review'] = review
    out[k].append(row)
print('verdicts', dict(stat)); print({k: (len(v), dict(collections.Counter(x['status'] for x in v)), dict(collections.Counter(x['label'] for x in v))) for k, v in out.items()})
if '--write' in sys.argv:
    pdir = os.path.join(ROOT, 'editions', ED, 'passes'); os.makedirs(pdir, exist_ok=True)
    for k, rs in out.items():
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': TID[k], 'date': DATE, 'textLayer': LAYER[k],
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, TID[k]),
                       'steps': {'S': "Shared wording, Latin against Latin: rare word 4-grams, then word alignment; a run of four matched words or more (tools/transcription/suarez_shared.py; six words for %s)" % ("Suárez's own earlier text" if BASE in ('leg', 'dfi', 'trv') else "Bellarmine's own De laicis" if BASE == 'pot' else "the editions of the collection"),
                                 'F': "Near each mention of %s that no S row covers, word stems against the named work (tools/transcription/suarez_shared.py); every F row read by the second reader" % NAME[k],
                                 'K': 'Read again by Claude Sonnet, every row: keep, weak (possible) or drop'},
                       'description': "%s's quotations and paraphrases of %s in %s. status match: confidence >= 0.5; possible: 0.3-0.5." % (
                           AUTHOR, SEG_WORK.get(k, NAME[k]), {'leg': 'De legibus (1612)', 'dfi': 'Defensio fidei (1613)', 'trv': 'De triplici virtute (1621)', 'ln': 'the Discourse of the Light of Nature (1652)',
                            'lai': 'De laicis (1620)', 'pot': 'the Tractatus de potestate summi pontificis (1610)', 'dfib': 'Defensio fidei (1613)',
                            'trvb': 'De triplici virtute (1621)', 'jbpb': 'De iure belli ac pacis (1646)'}[BASE]),
                       'sourceLabel': 'source (%s)' % NAME[k]},
             'rows': [dict({'id': BASE_ID[k] + i}, **r) for i, r in enumerate(rs)]}
        json.dump(P, open(os.path.join(pdir, '%s.json' % TID[k]), 'w'), ensure_ascii=False, indent=1)
    print('written')
