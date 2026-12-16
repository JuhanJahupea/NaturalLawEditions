# sys_inst.py: the parallels between Hutcheson's System of Moral Philosophy (1755) and his Institutio (1745), English against Latin.
#   sys_inst.py batches <dir> [items per batch]: batches for LEAN_PARALLEL_PROMPT_SYS.md. Candidates of a System section: the two
#     Institutio sections nearest by vocabulary (tf-idf of word stems against the 1747 English layer of the Institutio, cosine), and
#     the Institutio sections the Liberty Fund editors' notes name for it (work/sys/ednotes.json, "Short Introduction I.1.3-4");
#     at most four. The candidates are given in Latin.
#   sys_inst.py write <dir> <date> [--write]: rows -> editions/hutcheson-system-1755/passes/hutcheson-institutio-1745.json; the pairs
#     the reader marked partly or diverges -> <dir>/flags.json, for the divergence check (tools/transcription/sys_div.py verify).
import sys, os, re, json, glob, collections, math, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
ED = 'hutcheson-system-1755'; INST = 'hutcheson-institutio-1745'; MODE, D = sys.argv[1], sys.argv[2]
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units'] if u['kind'] == 'section'}
IU = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', INST, 'text.json')))['units'] if u['div'] in ('I', 'II', 'III')}
EN = json.load(open(os.path.join(ROOT, 'editions', INST, 'layers', 'english.json')))['units']
def full(u): return u['text'] + ''.join('\n[note %s] %s' % (x['mark'], x['text']) for x in u.get('notes', []))
def shown(u):
    """full(u) with a line break at each paragraph start, for the reader (quotes are placed with free whitespace)."""
    t = u['text']
    for a in sorted(u.get('para', []), reverse=True): t = t[:a] + '\n' + t[a:]
    return t + ''.join('\n[note %s] %s' % (x['mark'], x['text']) for x in u.get('notes', []))
STOP = set('the and of to in a that is as be it by for or not are which this with their our his from have they all any we its but so these those such '
           'more than other own may can will shall very most what when where there whose some each one upon them been were also has had he him who '
           'would should could must into an no nor yet if then only even much many same itself us do does did being was tho though thus how whom let tis'.split())
def bag(t): return collections.Counter(w.lower().replace('’', '')[:6] for w in re.findall(r"[A-Za-z’]+", t) if w.lower() not in STOP and len(w) > 2)
def en_text(k): v = EN.get(k, {}); return ' '.join(v.get('sents', [])) + ' ' + ' '.join(n if isinstance(n, str) else n.get('text', '') for n in v.get('notes', []))
DOCS = {k: bag(en_text(k)) for k in IU if k in EN}
DF = collections.Counter(w for b in DOCS.values() for w in b); NDOC = len(DOCS)
def vec(b):
    v = {w: (1 + math.log(c)) * math.log(NDOC / (1 + DF[w])) for w, c in b.items() if DF.get(w)}
    z = math.sqrt(sum(x * x for x in v.values())) or 1; return {w: x / z for w, x in v.items()}
DV = {k: vec(b) for k, b in DOCS.items()}
def cos(a, b): return sum(x * b.get(w, 0) for w, x in a.items())
def wrap(out): return '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
LOCI = re.compile(r'Short Introduction,?\s*([IVX]+)\.(\d+)(?:\.(\d+))?(?:[–-](\d+))?')
def named():
    """System unit -> the Institutio sections the editors' notes name for it."""
    g = collections.defaultdict(list)
    for e in json.load(open(os.path.join(WORK, 'sys', 'ednotes.json'))):
        if not e['unit'] or e['unit'] not in U: continue
        for m in LOCI.finditer(e['text']):
            b, c, s, s2 = m.groups()
            ks = ['%s.%s.%d' % (b, c, x) for x in range(int(s), int(s2 or s) + 1)] if s else [k for k in IU if k.startswith('%s.%s.' % (b, c))][:2]
            g[e['unit']] += [k for k in ks if k in IU and k not in g[e['unit']]]
    return g

if MODE == 'batches':
    per = int(sys.argv[3]) if len(sys.argv) > 3 else 10; os.makedirs(D + '/in', exist_ok=True); os.makedirs(D + '/out', exist_ok=True)
    G = named(); items = []; st = collections.Counter()
    for uid, u in U.items():
        v = vec(bag(full(u)))
        top = [k for k in sorted(DV, key=lambda k: -cos(v, DV[k]))[:2]]
        cands = top + [k for k in G.get(uid, []) if k not in top]
        cands = cands[:4]; st['named'] += len([k for k in G.get(uid, []) if k in cands]); st['pairs'] += len(cands)
        items.append({'unit': uid, 'candidates': cands})
    for b in range(0, len(items), per):
        its = items[b:b + per]; name = 'p%03d' % (b // per); o = []
        for k, it in enumerate(its):
            o.append('=============== ITEM %d: %s ===============\nHUTCHESON, A SYSTEM OF MORAL PHILOSOPHY (English, 1755), the section:\n%s\n' % (k + 1, it['unit'], shown(U[it['unit']])))
            for c in it['candidates']: o.append('--- CANDIDATE %s ---\n[Hutcheson, Philosophiae moralis institutio compendiaria (Latin, 1745), %s]\n%s\n' % (c, c, full(IU[c])))
        open('%s/in/%s.txt' % (D, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (D, name), 'w'), ensure_ascii=False)
    print(len(items), 'items;', dict(st), ';', (len(items) + per - 1) // per, 'batches;', sum(len(open(f).read()) for f in glob.glob(D + '/in/p*.txt')), 'characters')
    sys.exit()

DATE = sys.argv[3]
ins = {it['unit']: it['candidates'] for f in sorted(glob.glob(D + '/in/p*.json')) for it in json.load(open(f))}
order = {uid: i for i, uid in enumerate(U)}
rows, flags, fails, st = [], [], collections.Counter(), collections.Counter()
LABELS = {'close paraphrase', 'loose paraphrase', 'shared argument'}
for f in sorted(glob.glob(D + '/out/p*.json')):
    for it in json.load(open(f))['items']:
        uid = it.get('unit')
        if uid not in ins: fails['unknown unit'] += 1; continue
        for pr in it.get('pairs', []):
            key = pr.get('key')
            if key not in ins[uid] or not pr.get('parallel'): st['not parallel'] += 1; continue
            st['parallel'] += 1
            for r in pr.get('rows', [])[:3]:
                t = full(U[uid]); a = find(t, r.get('system', '')); b = find(full(IU[key]), r.get('latin', ''))
                if not a: fails['System passage not found'] += 1; continue
                if not b: fails['Latin passage not found'] += 1; continue
                conf = round(min(0.95, max(0.3, float(r.get('confidence', 0.5)))), 2)
                lab = r.get('label') if r.get('label') in LABELS else 'shared argument'
                part = 't' if a[0] < len(U[uid]['text']) else None
                if part is None:   # in a note: the note and the offset in it
                    off = len(U[uid]['text'])
                    for k, n in enumerate(U[uid].get('notes', [])):
                        head = '\n[note %s] ' % n['mark']; s0 = off + len(head)
                        if s0 <= a[0] < s0 + len(n['text']): part = 'n%d' % k; a = [a[0] - s0, min(a[1], s0 + len(n['text'])) - s0]; break
                        off = s0 + len(n['text'])
                    if part is None: fails['across parts'] += 1; continue
                else: a = [a[0], min(a[1], len(U[uid]['text']))]
                src_full = full(IU[key])
                rows.append({'unit': uid, 'at': [[part, a[0], a[1]]], 'family': 'H', 'work': 'Hutcheson, Institutio (1745)', 'locus': key, 'page': '',
                             'inNote': part != 't', 'label': lab, 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': 'P',
                             'passage': (U[uid]['text'] if part == 't' else U[uid]['notes'][int(part[1:])]['text'])[a[0]:a[1]],
                             'source': src_full[b[0]:b[1]], 'links': [], 'toUnit': key})
            if pr.get('relation') in ('partly', 'diverges'):
                flags.append({'unit': uid, 'source_ref': 'INST:' + key, 'screen': {x: pr.get(x, '') for x in ('relation', 'question', 'confidence')} |
                              {'source_answer': pr.get('institutio_answer', ''), 'system_answer': pr.get('system_answer', '')}})
            st[pr.get('relation') or 'none'] += 1
# one row per stretch of System text: the higher confidence wins
rows.sort(key=lambda r: (order[r['unit']], r['at'][0][0], r['at'][0][1], -r['confidence']))
keep = []
for r in rows:
    if any(q['unit'] == r['unit'] and q['at'][0][0] == r['at'][0][0] and q['at'][0][1] < r['at'][0][2] and r['at'][0][1] < q['at'][0][2] for q in keep): fails['overlap'] += 1; continue
    keep.append(r)
json.dump(flags, open(os.path.join(D, 'flags.json'), 'w'), ensure_ascii=False, indent=0)
print('pairs', dict(st), '| rows', len(keep), dict(collections.Counter(r['label'] for r in keep)), dict(collections.Counter(r['status'] for r in keep)),
      'sections', len({r['unit'] for r in keep}), '| flags', len(flags), '| dropped', dict(fails))
if '--write' in sys.argv:
    P = {'format': 'nle-pass/1', 'edition': ED, 'text': INST, 'date': DATE,
         'textLayer': "The collection's edition hutcheson-institutio-1745: Turco's text of the 1745 Latin (editions/hutcheson-institutio-1745/text.json).",
         'table': {'pass': 'editions/%s/passes/%s.json' % (ED, INST),
                   'steps': {'P': "Parallels, English against Latin: for each System section, the two Institutio sections nearest by vocabulary (against the 1747 English) and those the Liberty Fund editors name; read by Claude Sonnet, who quotes both passages (tools/transcription/sys_inst.py, LEAN_PARALLEL_PROMPT_SYS.md)"},
                   'description': "Passages of the System and the places of Hutcheson's Latin compend, the Institutio (1742; 1745), that treat the same matter. The System was written in the 1730s, before the compend, and printed in 1755: the rows mark parallels, not borrowing from the Institutio. status match: confidence >= 0.5; possible: 0.3-0.5.",
                   'sourceLabel': 'parallel (Institutio)'},
         'rows': [dict({'id': 20000 + i}, **r) for i, r in enumerate(keep)]}
    os.makedirs(os.path.join(ROOT, 'editions', ED, 'passes'), exist_ok=True)
    json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', INST + '.json'), 'w'), ensure_ascii=False, indent=1)
    print('written')
