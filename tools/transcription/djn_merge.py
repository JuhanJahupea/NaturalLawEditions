# djn_merge.py <reuse dir> check <check dir> | <reuse dir> write <check dir> <date> [--write]
# The reuse rows of Pufendorf's De jure naturae et gentium (Amsterdam 1688) (tools/transcription/djn_shared.py, step S,
# <dir>/rows_S.json), as tools/transcription/ele_merge.py:
#  - check: every row of fewer than eight matched words, every Grotius or Cumberland row of fewer than twelve, and a random sample of
#    40 others go to a second reader (LEAN_CHECK_PROMPT_DJN.md): <check dir>/kNNN.txt and kNNN.json, 30 items a batch. The source is
#    shown as a window of 1,500 characters round the matched passage.
#  - write: the reader's verdicts decide the rows it read (keep; weak: possible, 0.3-0.45; drop: left out). Rows without a verdict take
#    the machine's rule (step S): 12 words or more with coverage 0.9: match 0.9; 10 or more: match 0.8; 7-9: match 0.65; 5-6 near a
#    mention of the source (250 characters before the passage): match 0.55, else possible 0.4; 4 words near a mention: possible 0.35,
#    else left out. Rows go to editions/pufendorf-de-jure-naturae-1688/passes/<text id>.json. A row on an edition of the collection
#    names its unit (toUnit). A verdict follows its row by unit, source, locus and passage (kNNN.json), not by the row's index.
import sys, os, re, json, glob, random, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
D, MODE = sys.argv[1], sys.argv[2]
ED = 'pufendorf-de-jure-naturae-1688'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
# the segments as tools/transcription/djn_shared.py builds them (the row's seg indexes this list)
SEG = [s for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'))) if s['src'] in ('CIC', 'SEN')]
SEG += json.load(open(os.path.join(WORK, 'latlib', 'justinian.json')))
SEG += json.load(open(os.path.join(WORK, 'latlib', 'aquinas.json')))
EDS = {'JBP': ('grotius-de-jure-belli-1646', 'Grotius, De iure belli ac pacis (1646)'),
       'CUM': ('cumberland-de-legibus-1672', 'Cumberland, De legibus naturae (1672)'),
       'ELE': ('pufendorf-elementorum-1672', 'Pufendorf, Elementorum jurisprudentiae universalis (1672)')}
for src, (ed, work) in EDS.items():
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
        if u.get('text') and u['kind'] != 'heading': SEG.append({'src': src, 'work': work, 'locus': u['id'], 'unit': u['id'], 'url': '', 'text': u['text']})
        for k, n in enumerate(u.get('notes', [])):
            SEG.append({'src': src, 'work': work, 'locus': u['id'] + ' note', 'unit': u['id'], 'note': k, 'url': '', 'text': n['text']})
TID = {'CIC': 'cicero-latin', 'SEN': 'seneca-latin', 'DIG': 'digest-latin', 'INST': 'institutes-latin', 'COD': 'codex-latin', 'STH': 'aquinas-summa-latin',
       'JBP': 'grotius-de-jure-belli-1646', 'CUM': 'cumberland-de-legibus-1672', 'ELE': 'pufendorf-elementorum-1672'}
FAM = {'CIC': 'C', 'SEN': 'S', 'DIG': 'R', 'INST': 'R', 'COD': 'R', 'STH': 'T', 'JBP': 'G', 'CUM': 'Cu', 'ELE': 'P'}
NAME = {'CIC': 'Cicero', 'SEN': 'Seneca', 'DIG': 'Justinian', 'INST': 'Justinian', 'COD': 'Justinian', 'STH': 'Aquinas', 'JBP': 'Grotius', 'CUM': 'Cumberland',
        'ELE': 'Pufendorf'}
LAYER = {'CIC': 'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0); De legibus from The Latin Library. Fetched and cut into sections by tools/transcription/latin_sources.py; not kept in the repository.',
         'SEN': 'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0): tragedies, De beneficiis, De clementia, Epistulae; the Dialogi and Naturales quaestiones from The Latin Library. Fetched and cut into sections by tools/transcription/latin_sources.py; not kept in the repository.'}
for k, w in (('DIG', 'Digest'), ('INST', 'Institutes'), ('COD', 'Codex')):
    LAYER[k] = "The Latin Library (thelatinlibrary.com/justinian.html): the %s, cut by %s by tools/transcription/justinian_sources.py; not kept in the repository." % (w, 'paragraph' if k == 'INST' else 'lex')
LAYER['STH'] = "Corpus Thomisticum (corpusthomisticum.org): the Leonine text (Rome 1891-1892), keyed by Roberto Busa SJ, revised by Enrique Alarcón; I-II qq. 90-97, II-II qq. 1-16, 34-43, 57-60, cut by article part by tools/transcription/aquinas_sources.py; not kept in the repository."
LAYER['JBP'] = "The collection's edition grotius-de-jure-belli-1646: vision transcription of the Amsterdam 1646 print (texts/grotius-de-jure-belli-1646/)."
LAYER['CUM'] = "The collection's edition cumberland-de-legibus-1672: vision transcription of the Berkeley copy of London 1672, the Prolegomena from the Michigan copy (texts/cumberland-de-legibus-1672/)."
LAYER['ELE'] = "The collection's edition pufendorf-elementorum-1672: vision transcription of Pufendorf's Elementorum jurisprudentiae universalis libri II (Cambridge 1672) (texts/pufendorf-elementorum-1672/)."
BASE = {'JBP': 1000, 'ELE': 2000, 'DIG': 3000, 'INST': 4000, 'COD': 4500, 'CIC': 5000, 'STH': 6000, 'SEN': 7000, 'CUM': 9000}
LABELS = {'verbatim', 'close paraphrase', 'loose paraphrase', 'shared argument', 'citation', 'commonplace'}
MENTION = {'JBP': r'Grot', 'CUM': r'Cumberl', 'ELE': r'Element|Elem\.', 'CIC': r'Cic|Tull', 'SEN': r'Senec|Sen\.', 'DIG': r'\bD\.|\bff\.|\bl\. ?\d|\bleg\.',
           'COD': r'\bC\.|\bCod', 'INST': r'\bInst', 'STH': r'Thom|Aquin'}
def part_text(uid, part): return U[uid].get('text', '')
def near(r):
    t = part_text(r['unit'], r['part']); a, b = r['at'][1], r['at'][2]
    return bool(re.search(MENTION[r['src']], t[max(0, a - 250):b + 60]))
def rule(r):
    m, c = r['matched'], r['cov']
    if m >= 12 and c >= 0.9: return 0.9
    if m >= 10: return 0.8
    if m >= 7: return 0.65
    if m >= 5: return 0.55 if near(r) else 0.4
    return 0.35 if near(r) else None
rows = [dict(r, key='S|%d' % i, step='S') for i, r in enumerate(json.load(open(os.path.join(D, 'rows_S.json'))))]
if MODE == 'check':
    CD = sys.argv[3]; os.makedirs(os.path.join(CD, 'out'), exist_ok=True); random.seed(11)
    todo = [r for r in rows if r['matched'] < 8 or (r['src'] in ('JBP', 'CUM') and r['matched'] < 12)]
    big = [r for r in rows if r not in todo]
    todo += random.sample(big, min(40, len(big)))
    order = {uid: i for i, uid in enumerate(U)}; todo.sort(key=lambda r: (order[r['unit']], r['at'][1]))
    cap = lambda t, n: t if len(t) <= n else t[:n] + ' [... cut]'
    N = 30
    def window(s, src):
        t = s['text']; i = t.find(src)
        if i < 0: return cap(t, 1500)
        a = max(0, i - 800); b = min(len(t), i + len(src) + 700)
        return ('[...] ' if a else '') + t[a:b] + (' [...]' if b < len(t) else '')
    for k in range(0, len(todo), N):
        part = todo[k:k + N]; name = 'k%03d' % (k // N); out = []
        for r in part:
            t = part_text(r['unit'], r['part']); a, b = r['at'][1], r['at'][2]
            ctx = t[max(0, a - 600):a] + ' [[' + t[a:b] + ']] ' + t[b:b + 400]
            s = SEG[r['seg']]
            out.append('ITEM %s | De jure naturae %s | label %s | matched words %d\nPUFENDORF (the passage in [[ ]], with its context):\n%s\n'
                       'SOURCE SEGMENT: %s, %s %s\n%s\nSOURCE PASSAGE: %s\n' % (
                r['key'], r['unit'], r['label'], r['matched'], ctx, NAME[s['src']], s['work'], s['locus'], window(s, r['source']), r['source']))
        text = '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
        open(os.path.join(CD, name + '.txt'), 'w').write(text)
        json.dump([{'key': r['key'], 'unit': r['unit'], 'src': r['src'], 'locus': r['locus'], 'passage': r['passage']} for r in part],
                  open(os.path.join(CD, name + '.json'), 'w'), ensure_ascii=False)
    print(len(todo), 'items;', (len(todo) + N - 1) // N, 'batches', dict(collections.Counter(r['src'] for r in todo)))
    sys.exit()
CD, DATE = sys.argv[3], sys.argv[4]
V0 = {v['key']: v for f in glob.glob(os.path.join(CD, 'out', '*.json')) for v in json.load(open(f)).get('verdicts', [])}
# a verdict follows its row by unit, source, locus and passage, so that a rerun of djn_shared.py (after a change of the text) keeps it
IDS = {x['key']: x for f in glob.glob(os.path.join(CD, 'k*.json')) for x in json.load(open(f)) if isinstance(x, dict)}
def ident(x): return (x['unit'], x['src'], x['locus'], re.sub(r'\s+', ' ', x['passage']).strip())
NOW = {ident(r): r['key'] for r in rows}
V, lost = {}, 0
for k, v in V0.items():
    x = IDS.get(k)
    if x is None: V[k] = v; continue
    if ident(x) in NOW: V[NOW[ident(x)]] = v
    else: lost += 1
if lost: print('verdicts whose row is gone', lost)
out, stat = collections.defaultdict(list), collections.Counter()
order = {uid: i for i, uid in enumerate(U)}
for r in sorted(rows, key=lambda r: (order[r['unit']], r['at'][1])):
    v = V.get(r['key']); lab = r['label']; review = None
    if v:
        stat['read ' + v['verdict']] += 1
        if v['verdict'] == 'drop': continue
        lab = (v.get('label') or lab).lower(); lab = lab if lab in LABELS else r['label']
        conf = round(float(v.get('confidence', 0.5)), 2)
        if v['verdict'] == 'weak': conf = min(conf, 0.45)
        conf = max(conf, 0.3); review = {'step': 'K', 'verdict': v['verdict'], 'confidence': conf, 'reason': v.get('reason', ''), 'date': DATE}
    else:
        conf = rule(r)
        if conf is None: stat['rule drop'] += 1; continue
        stat['rule %s' % ('match' if conf >= 0.5 else 'possible')] += 1
    reason = '%d words shared in a run (coverage %.2f)%s.' % (r['matched'], r['cov'], '' if v or r['matched'] >= 7 else
                                                              (', near a mention of %s' % NAME[r['src']] if near(r) else ', no mention of the source near'))
    k = r['src']; s = SEG[r['seg']]
    row = {'unit': r['unit'], 'at': [r['at']], 'family': FAM[k], 'work': '%s, %s' % (NAME[k], re.sub(r'\s*\d+$', '', s['work'])),
           'locus': ('%s %s' % (re.search(r'\d+$', s['work']).group(0), r['locus']) if re.search(r'\s\d+$', s['work']) else r['locus']),
           'page': '', 'inNote': False, 'label': lab, 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': r['step'],
           'passage': r['passage'], 'source': r['source'], 'reason': reason,
           'links': [['Perseus' if 'perseus' in (r['url'] or '') else 'Corpus Thomisticum' if 'corpusthomisticum' in (r['url'] or '') else 'The Latin Library', r['url']]] if r.get('url') else []}
    if k in EDS: row['work'] = s['work']; row['toUnit'] = s['unit']
    if review: row['review'] = review
    out[k].append(row)
print('verdicts', dict(stat)); print({k: (len(v), dict(collections.Counter(x['status'] for x in v))) for k, v in out.items()})
if '--write' in sys.argv:
    pdir = os.path.join(ROOT, 'editions', ED, 'passes'); os.makedirs(pdir, exist_ok=True)
    for k in set(TID) - set(out):   # a source whose rows all went
        f = os.path.join(pdir, '%s.json' % TID[k])
        if os.path.exists(f) and not any(TID[j] == TID[k] for j in out): os.remove(f)
    by = collections.defaultdict(list)
    for k, rs in out.items(): by[TID[k]] += [(k, r) for r in rs]
    for tid, krs in by.items():
        ks = sorted({k for k, _ in krs}); k0 = ks[0]
        krs.sort(key=lambda x: (order[x[1]['unit']], x[1]['at'][0][1]))
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': DATE, 'textLayer': LAYER[k0],
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, tid),
                       'steps': {'S': "Shared wording, Latin against Latin: rare word 4-grams, then word alignment; a run of four matched words or more; a Grotius, "
                                      "Cumberland or Elementorum row gives way to a classical or legal row on the same words (tools/transcription/djn_shared.py). "
                                      "Rows no reader read take the machine's rule by length and by a mention of the source near (tools/transcription/djn_merge.py)",
                                 'K': 'Read again by a second reader (every row of fewer than eight matched words, every Grotius or Cumberland row of fewer than '
                                      'twelve, a sample of the others): keep, weak (possible) or drop'},
                       'description': (("Where De jure naturae et gentium takes over the wording of Pufendorf's own Elementorum jurisprudentiae universalis (1660; the "
                                        "printing of 1672). " if k0 == 'ELE' else "Pufendorf's quotations and paraphrases of %s in De jure naturae et gentium (1672; "
                                        "the text of 1684 as printed in 1688). " % NAME[k0]) + 'status match: confidence >= 0.5; possible: 0.3-0.5.'),
                       'sourceLabel': 'source (%s)' % NAME[k0]},
             'rows': [dict({'id': BASE[k] + i}, **r) for i, (k, r) in enumerate(krs)]}
        json.dump(P, open(os.path.join(pdir, '%s.json' % tid), 'w'), ensure_ascii=False, indent=1)
    print('written', sorted(by))
