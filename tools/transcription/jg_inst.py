# jg_inst.py cand <out dir> | write <judge out dir> <date>: the table of Wolff's Jus gentium (1749) against the Pars IV of his
# Institutiones juris naturae et gentium (Halle 1750, §§ 1088-1246), the textbook's law of nations, a later text that condenses
# the Jus gentium. Rows are anchored in the Jus gentium; the table is derivative (the source is the later text).
#  - The Institutiones by § from <WORK>/srcp/INST.json (tools/transcription/srcp.py wolff-institutiones-1750 INST).
#  - Step I1, shared wording: for each § of Pars IV, the Jus gentium §§ that share at least three rare word 4-grams with it (a
#    4-gram in at most three §§ of the Jus gentium; words folded: case, accents, ae/oe, j/i, v/u) are aligned word by word
#    (difflib); matching runs of three words or more, with gaps of at most eight words on both sides, make a stretch; a
#    stretch of eight matched words or more is a row. Coverage = matched words / the longer side's words in the stretch:
#    0.9 or more verbatim, 0.6 or more close paraphrase, else loose paraphrase. Confidence 0.5 + coverage / 2.
#  - Step I2: the §§ of Pars IV with no row in I1 were read by Claude Sonnet with the four Jus gentium §§ nearest by TF-IDF
#    cosine (folded words of four letters or more) and their rows (JG_INST_PROMPT.md) are added.
import sys, os, re, json, glob, math, difflib, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
MODE = sys.argv[1]
ED = 'wolff-jus-gentium-1749'
P = json.load(open(os.path.join(WORK, 'srcp', 'INST.json')))['pages']
SEC = collections.OrderedDict()   # § -> (text, [[offset, page id]])
for p in P:
    t = p['text']; cuts = [0] + [o for o, n in p['starts']] + [len(t)]; nums = [p['carried']] + [n for o, n in p['starts']]
    for i in range(len(cuts) - 1):
        n, x = nums[i], t[cuts[i]:cuts[i + 1]].strip()
        if n is None or not x: continue
        txt, pg = SEC.get(n, ('', []))
        pg = pg + [[len(txt) + (1 if txt else 0), p['id']]]; SEC[n] = (txt + (' ' if txt else '') + x, pg)
PARS4 = [n for n in SEC if n >= 1088]
def toks(s):
    out = []
    for m in re.finditer(r'[A-Za-zÆŒæœ]+', s):
        w = unicodedata.normalize('NFD', m.group(0).lower().replace('æ', 'ae').replace('œ', 'oe').replace('j', 'i').replace('v', 'u'))
        out.append((''.join(c for c in w if not unicodedata.combining(c)), m.start(), m.end()))
    return out
T = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
TT = {uid: toks(u['text']) for uid, u in T.items()}
G = collections.defaultdict(set)
for uid, tk in TT.items():
    w = [x[0] for x in tk]
    for i in range(len(w) - 3): G[' '.join(w[i:i + 4])].add(uid)

def shared(n):
    itext = SEC[n][0]; ik = toks(itext); iw = [x[0] for x in ik]; c = collections.Counter(); rows = []
    for g in {' '.join(iw[i:i + 4]) for i in range(len(iw) - 3)}:
        if len(G.get(g, ())) <= 3:
            for uid in G[g]: c[uid] += 1
    for uid, k in c.most_common(3):
        if k < 3: continue
        jw = [x[0] for x in TT[uid]]
        st = []
        for b in difflib.SequenceMatcher(None, jw, iw, autojunk=False).get_matching_blocks():
            if b.size < 3: continue
            if st and 0 <= b.a - st[-1][1] <= 8 and 0 <= b.b - st[-1][3] <= 8:
                s = st[-1]; st[-1] = [s[0], b.a + b.size, s[2], b.b + b.size, s[4] + b.size]
            else: st.append([b.a, b.a + b.size, b.b, b.b + b.size, b.size])
        for a0, a1, b0, b1, m in st:
            if m < 8: continue
            cov = m / max(a1 - a0, b1 - b0)
            rows.append({'unit': uid, 'at': [['t', TT[uid][a0][1], TT[uid][a1 - 1][2]]], 'inst': n, 'src': (ik[b0][1], ik[b1 - 1][2]),
                         'label': 'verbatim' if cov >= 0.9 else 'close paraphrase' if cov >= 0.6 else 'loose paraphrase',
                         'confidence': round(0.5 + cov / 2, 2), 'step': 'I1', 'reason': '%d words in common, coverage %.2f.' % (m, cov)})
    return rows

STOP = set('quae quod quam quia quoniam etiam enim tamen autem igitur itaque consequenter adeoque nimirum scilicet vero esse sunt fuit fuerit eius eorum earum eadem eodem idem ipsa ipse ipsum illa ille illud alia alius aliud alter altera quis quid quod sive seu atque quoque veluti dicitur dicuntur gentis gentes gentium gentem gens nisi'.split())
def bag(t): return collections.Counter(w for w, a, b in toks(t) if len(w) >= 4 and w not in STOP)
if MODE == 'cand':
    OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
    have = {r['inst'] for n in PARS4 for r in shared(n)}
    todo = [n for n in PARS4 if n not in have]
    B = {uid: bag(u['text'] + ' ' + u.get('margin', '')) for uid, u in T.items()}
    df = collections.Counter(w for b in B.values() for w in b); N = len(B)
    def vec(b): v = {w: c * math.log(N / (1 + df[w])) for w, c in b.items()}; s = math.sqrt(sum(x * x for x in v.values())) or 1; return {w: x / s for w, x in v.items()}
    V = {uid: vec(b) for uid, b in B.items()}
    items = []
    for n in todo:
        q = vec(bag(SEC[n][0])); sc = sorted(((sum(q[w] * V[uid].get(w, 0) for w in q), uid) for uid in V), reverse=True)[:4]
        items.append({'inst': n, 'text': SEC[n][0], 'candidates': [{'unit': uid, 'margin': T[uid].get('margin', ''), 'text': T[uid]['text'], 'cos': round(c, 3)} for c, uid in sc]})
    json.dump({'items': items}, open(os.path.join(OUT, 'inst_batch.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(PARS4), 'Pars IV §§;', len(have), 'with shared wording;', len(todo), 'to judge')
    sys.exit()

JD, DATE = sys.argv[2], sys.argv[3]
def src_page(n, off):
    pg = SEC[n][1][0][1]
    for o, pid in SEC[n][1]:
        if o <= off: pg = pid
    return pg
rows = []
for n in PARS4:
    for r in shared(n):
        a, b = r.pop('src'); r['source'] = SEC[n][0][a:b]; r['page'] = src_page(n, a); rows.append(r)
judged = [x for f in sorted(glob.glob(os.path.join(JD, '*.json'))) for x in json.load(open(f)).get('rows', [])]
fails = collections.Counter()
for x in judged:
    u = T.get(x.get('unit')); n = x.get('inst')
    if not u or n not in SEC: fails['unit or §'] += 1; continue
    f = find(u['text'], x.get('passage', '')); g = find(SEC[n][0], x.get('source_passage', ''))
    if not f or not g: fails['passage' if not f else 'source'] += 1; continue
    conf = round(float(x.get('confidence', 0)), 2)
    if conf < 0.3: fails['below 0.3'] += 1; continue
    rows.append({'unit': u['id'], 'at': [['t', f[0], f[1]]], 'inst': n, 'source': SEC[n][0][g[0]:g[1]], 'page': src_page(n, g[0]),
                 'label': x['label'], 'confidence': conf, 'step': 'I2', 'reason': x.get('reason', '')})
order = {uid: i for i, uid in enumerate(T)}
rows.sort(key=lambda r: (order[r['unit']], r['at'][0][1]))
out = []
for i, r in enumerate(rows):
    scan = int(r['page'].split('.pdf')[1])
    out.append({'id': i, 'unit': r['unit'], 'at': r['at'], 'family': 'W', 'work': 'Wolff, Institutiones (1750)', 'locus': '§ %d' % r['inst'],
                'page': r['page'], 'inNote': False, 'label': r['label'], 'confidence': r['confidence'],
                'status': 'match' if r['confidence'] >= 0.5 else 'possible', 'step': r['step'],
                'passage': T[r['unit']]['text'][r['at'][0][1]:r['at'][0][2]], 'source': r['source'], 'reason': r['reason'],
                'links': [['PDF p. %d' % scan, 'file:///C:/PhD_library/vattel-reuse/sources/Institutiones_juris_naturae_et_gentium_i.pdf#page=%d' % scan]]})   # as the Vattel table's rows
PASS = {'format': 'nle-pass/1', 'edition': ED, 'text': 'wolff-institutiones-1750', 'date': DATE,
        'textLayer': 'Vision transcription of the Google Books scans (texts/wolff-institutiones-1750/INST.json).',
        'table': {'pass': 'editions/%s/passes/wolff-institutiones-1750.json' % ED,
                  'steps': {'I1': 'Shared wording: rare word 4-grams, then word alignment (tools/transcription/jg_inst.py)',
                            'I2': 'The Pars IV §§ with no shared wording, read by Claude Sonnet with the four nearest §§ of the Jus gentium'},
                  'description': "Wolff's Institutiones juris naturae et gentium (1750), Pars IV (§§ 1088-1246), the textbook's law of nations, against the Jus gentium it condenses. "
                                 'The source is the later text. Step I1 finds shared wording by machine; step I2 is read by a language model. '
                                 'status match: confidence >= 0.5; possible: 0.3-0.5.',
                  'sourceLabel': 'Institutiones (transcription)'},
        'rows': out}
print(len(out), 'rows;', collections.Counter(r['step'] for r in out), collections.Counter(r['label'] for r in out), 'Pars IV §§ with a row', len({r['locus'] for r in out}), 'of', len(PARS4), 'failed', dict(fails))
if '--write' in sys.argv:
    os.makedirs(os.path.join(ROOT, 'editions', ED, 'passes'), exist_ok=True)
    json.dump(PASS, open(os.path.join(ROOT, 'editions', ED, 'passes', 'wolff-institutiones-1750.json'), 'w'), ensure_ascii=False, indent=1)
    print('written')
