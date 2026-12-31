# jbp_cite.py batches | apply [--write]: Grotius's citations of Cicero and Seneca in De iure belli ac pacis (1646) that no row of the
# reuse tables covers (provenance/PLAN.md step 4; docs/OPEN_PROBLEMS.md), read by Claude Sonnet (tools/transcription/CITE_PROMPT_JBP.md).
#  - The mentions: the gold set of tools/transcription/jbp_shared.py (the author's name, and the work named in the 45 characters after
#    it), against the rows now in passes/cicero-latin.json and seneca-latin.json: a mention that names a work is covered by a row of
#    the same unit on that work; a mention that names none, by any row of the unit on that author. Two mentions of one author within
#    25 characters of each other are one item.
#  - Seneca the Elder: a mention with "controversia", "suasoria", "excerpta", "con." after the name, or "pater" next to it, cites the
#    Controversiae or Suasoriae, which the collection's Latin sources (the younger Seneca only) do not hold. No reader.
#  - Candidates: the segments of work/latlib/segments.json (tools/transcription/latin_sources.py) of the named work (of all the
#    author's works where the citation names none, or names one the sources do not hold), ranked by the rare word stems (first five
#    letters) they share with Grotius's words around the mention (150 characters before, 400 after), a segment of the book the
#    citation names first; four candidates, a long segment cut to 900 characters around its shared stems.
#  - batches: work/jbp_cite/in/cNN.txt and .json, jobs file work/jbp_cite/jobs_read.json.
#  - apply: the readers' rows (work/jbp_cite/out/cNN.json): the passage must stand in the unit (the occurrence nearest the
#    mention), the source in the candidate. Rows go into the two pass files (step C, ids above the others); every mention with its
#    verdict into provenance/citations.json.
import sys, os, re, json, glob, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'grotius-de-jure-belli-1646'
EDD = os.path.join(ROOT, 'editions', ED)
W = os.path.join(WORK, 'jbp_cite')
DATE = '2026-12-24'
T = json.load(open(os.path.join(EDD, 'text.json')))
U = {u['id']: u for u in T['units']}
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jbp_shared.py')).read()
_ns = {'re': re}
exec(re.search(r'^WORKS = \[.*?\]\n', _src, re.S | re.M).group(0), _ns)   # the gold set's patterns, as jbp_shared.py has them
exec(re.search(r'^NAME = .*\n', _src, re.M).group(0), _ns)
WORKS, NAME = _ns['WORKS'], _ns['NAME']
PASS = {'CIC': 'cicero-latin', 'SEN': 'seneca-latin'}
AUTH = {'CIC': 'Cicero', 'SEN': 'Seneca'}
STOP = set('et in est non ad ut cum quod qui quae quam si sed de ex a ab e nec aut atque ac quid esse sit se sunt enim autem etiam per hoc '
           'id ea eius eo eam haec hic illa ille ita tam vel neque nam pro sine sub tamen quoque iam tum ne an quidem nos uos me te mihi tibi '
           'sibi suis suo sua suam is erat fuit esset omnia omnes quibus quo qua quem cuius rem re res inquit ait dixit libro lib cap '
           'cicero ciceronem ciceronis seneca senecam senecae tullius idem apud uide'.replace('v', 'u').split())

def ptext(u, p): return U[u]['text'] if p == 't' else U[u]['notes'][int(p[1:])]['text']
def fold(w):
    w = unicodedata.normalize('NFD', w.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe'))
    w = ''.join(c for c in w if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u')
    return 'cum' if w == 'quum' else w
def stems(s): return [fold(m.group(0))[:5] for m in re.finditer(r'[A-Za-zÀ-ÿſæœÆŒ]+', s) if fold(m.group(0)) not in STOP and len(m.group(0)) > 2]
def wkey(w): return re.sub(r'\s*\d+$', '', w)

def rows():
    out = []
    for au, f in PASS.items():
        for r in json.load(open(os.path.join(EDD, 'passes', f + '.json')))['rows']:
            out.append(dict(r, src=au))
    return out

def mentions():
    gold = []
    for u in T['units']:
        parts = [('t', u.get('text', ''))] + [('n%d' % k, n['text']) for k, n in enumerate(u.get('notes', []))]
        for part, text in parts:
            for m in NAME.finditer(text):
                au = 'CIC' if m.group(1)[0] in 'CT' else 'SEN'
                win = text[m.end():m.end() + 45]
                work = next((w for a, rx, w in WORKS if a == au and re.search(rx, win, re.I)), '')
                gold.append({'unit': u['id'], 'part': part, 'src': au, 'work': work, 'at': m.start(), 'end': m.end(), 'name': m.group(0)})
    R = [r for r in rows() if r['status'] != 'rejected']
    for g in gold:
        rs = [r for r in R if r['unit'] == g['unit'] and r['src'] == g['src']]
        g['covered'] = [r['id'] for r in rs if not g['work'] or g['work'] in ('a speech', 'Consolationes', 'Hercules') or wkey(r['work'].split(', ', 1)[1]) == g['work']]
    return gold

def items():
    """The mentions no row covers, two of one author within 25 characters joined; with their class (elder or read)."""
    out = []
    for g in mentions():
        if g['covered']: continue
        if out and out[-1]['unit'] == g['unit'] and out[-1]['part'] == g['part'] and out[-1]['src'] == g['src'] and g['at'] - out[-1]['end'] <= 25:
            out[-1]['end'] = g['end']; out[-1]['names'].append(g['name']); continue
        out.append(dict(g, names=[g['name']]))
    for k, it in enumerate(out):
        t = ptext(it['unit'], it['part'])
        after, before = t[it['end']:it['end'] + 80], t[max(0, it['at'] - 25):it['at']]
        it['id'] = 'm%03d' % (k + 1)
        it['elder'] = it['src'] == 'SEN' and bool(re.search(r'contr|suasor|excerpt|\bcon\.', after, re.I) or re.search(r'\bpatr|\bpater', before + after[:12], re.I))
    return out

ROMAN = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
ORD = {'primo': 1, 'prima': 1, 'priore': 1, 'secundo': 2, 'secunda': 2, 'altero': 2, 'tertio': 3, 'tertia': 3, 'quarto': 4, 'quinto': 5, 'quinta': 5,
       'sexto': 6, 'septimo': 7, 'octavo': 8, 'octava': 8, 'nono': 9, 'decimo': 10}
def book(win):
    """The book number the citation names in the words after the author's name, if any."""
    m = re.search(r'\b(?:lib(?:ro|\.)?\s*|epist(?:ola)?\.?\s*|ep\.\s*)?([IVXLC]+|\d+)\b', win)
    w = re.search(r'\b(' + '|'.join(ORD) + r')\b', win, re.I)
    if w: return ORD[w.group(1).lower()]
    if m:
        v = m.group(1)
        if v.isdigit(): return int(v)
        if re.fullmatch(r'[IVXLC]+', v): return sum(ROMAN[c] * (-1 if i + 1 < len(v) and ROMAN[v[i + 1]] > ROMAN[c] else 1) for i, c in enumerate(v))
    return None

def candidates(it, SEG, IDF, BYAU):
    t = ptext(it['unit'], it['part'])
    ctx = t[max(0, it['at'] - 150):it['end'] + 400]
    q = set(stems(ctx))
    pool = [i for i in BYAU[it['src']] if not it['work'] or it['work'] in ('a speech', 'Consolationes', 'Hercules') or wkey(SEG[i]['work']) == it['work']]
    if not pool: pool = BYAU[it['src']]
    bk = book(t[it['end']:it['end'] + 45]) if it['work'] else None
    scored = []
    for i in pool:
        st = SEG[i]['_st']; sh = q & st
        if not sh: continue
        sc = sum(IDF[x] for x in sh)
        lb = re.match(r'(\d+)', SEG[i]['locus']); wb = re.search(r'(\d+)$', SEG[i]['work'])
        inbook = bk is not None and ((lb and int(lb.group(1)) == bk) or (wb and int(wb.group(1)) == bk))
        scored.append((sc + (3 if inbook else 0), i, sh))
    scored.sort(key=lambda x: -x[0])
    out = []
    for sc, i, sh in scored[:4]:
        s = SEG[i]['text']
        if len(s) > 900:   # the 900 characters with the most shared stems
            pos = [m.start() for m in re.finditer(r'[A-Za-z]+', s) if fold(m.group(0))[:5] in sh]
            best = max(range(0, len(s) - 900 + 1, 50), key=lambda a: sum(a <= p < a + 900 for p in pos))
            a = max(0, s.rfind(' ', 0, best) + 1); s = ('…' if a else '') + s[a:a + 900] + '…'
        out.append({'seg': i, 'work': SEG[i]['work'], 'locus': SEG[i]['locus'], 'text': s, 'score': round(sc, 1)})
    return out

def load_seg():
    SEG = json.load(open(os.path.join(WORK, 'latlib', 'segments.json')))
    df = collections.Counter()
    for s in SEG:
        s['_st'] = set(stems(s['text'])); df.update(s['_st'])
    import math
    IDF = {k: math.log(len(SEG) / v) for k, v in df.items()}
    BYAU = collections.defaultdict(list)
    for i, s in enumerate(SEG): BYAU[s['src']].append(i)
    return SEG, IDF, BYAU

if __name__ == '__main__' and sys.argv[1] == 'batches':
    IT = items(); SEG, IDF, BYAU = load_seg()
    read = [it for it in IT if not it['elder']]
    print('mentions without a row', len(IT), '(names: %d)' % sum(len(i['names']) for i in IT), 'elder', sum(i['elder'] for i in IT), 'to read', len(read))
    os.makedirs(W + '/in', exist_ok=True); os.makedirs(W + '/out', exist_ok=True)
    PER = 33; B = [read[k:k + PER] for k in range(0, len(read), PER)]
    if len(B) > 1 and len(B[-1]) < 15: last = B.pop(); B[-1] = B[-1] + last
    jobs = []
    for k, part in enumerate(B):
        txt, js = [], []
        for it in part:
            t = ptext(it['unit'], it['part']); u = U[it['unit']]
            a = max(0, it['at'] - 350); b = min(len(t), it['end'] + 450)
            a = t.rfind(' ', 0, a) + 1 if a else 0
            cands = candidates(it, SEG, IDF, BYAU)
            where = 'the text' if it['part'] == 't' else 'note %s (%s)' % (it['part'], u['notes'][int(it['part'][1:])].get('mark', ''))
            txt.append('ITEM %s | %s, %s | names: %s | work named: %s\nGROTIUS: %s%s%s\n' % (
                it['id'], it['unit'], where, ' / '.join(it['names']), it['work'] or '(none)', '…' if a else '', t[a:b], '…' if b < len(t) else ''))
            for n, c in enumerate(cands):
                txt.append('  CANDIDATE %d | %s, %s %s\n  %s\n' % (n + 1, AUTH[it['src']], c['work'], c['locus'], c['text']))
            if not cands: txt.append('  (no candidate)\n')
            txt.append('')
            js.append({'id': it['id'], 'unit': it['unit'], 'part': it['part'], 'src': it['src'], 'at': it['at'], 'end': it['end'], 'work': it['work'],
                       'cands': [{k2: c[k2] for k2 in ('seg', 'work', 'locus')} for c in cands]})
        name = 'c%02d' % (k + 1)
        open('%s/in/%s.txt' % (W, name), 'w').write('\n'.join(txt)); json.dump(js, open('%s/in/%s.json' % (W, name), 'w'), ensure_ascii=False, indent=0)
        jobs.append({'agent': k + 1, 'model': 'Claude Sonnet', 'batch': name, 'items': len(part), 'images': 0,
                     'in': '%s/in/%s.txt' % (W, name), 'out': '%s/out/%s.json' % (W, name),
                     'prompt': 'Read %s/tools/transcription/CITE_PROMPT_JBP.md and follow it. Your batch: read %s/in/%s.txt and write %s/out/%s.json.' % (ROOT, W, name, W, name)})
    json.dump(jobs, open(W + '/jobs_read.json', 'w'), indent=1); print(len(B), 'batches', [len(b) for b in B], W + '/jobs_read.json')

if __name__ == '__main__' and sys.argv[1] == 'check':
    # round 2: the rows the first reader gave at confidence 0.4 ("possible"), with its reading, for Claude Opus
    # (CITE_CHECK_PROMPT_JBP.md): work/jbp_cite/in2/k01.txt, jobs file work/jbp_cite/jobs_check.json.
    first = {}
    for f in sorted(glob.glob(W + '/out/c*.json')):
        for r in json.load(open(f))['items']: first[r['id']] = r
    blocks = {}
    for f in sorted(glob.glob(W + '/in/c*.txt')):
        for b in re.split(r'\n(?=ITEM )', open(f).read()):
            if b.startswith('ITEM '): blocks[b.split(' ', 2)[1]] = b.rstrip('\n')
    pick = [i for i, r in first.items() if r.get('verdict') == 'row' and r.get('confidence') == 0.4]
    os.makedirs(W + '/in2', exist_ok=True); os.makedirs(W + '/out2', exist_ok=True)
    txt = []
    for i in pick:
        r = first[i]
        txt.append(blocks[i] + '\n  FIRST READING: ' + json.dumps({k: r[k] for k in ('verdict', 'cand', 'passage', 'source', 'label', 'confidence', 'reason') if k in r}, ensure_ascii=False) + '\n')
    open(W + '/in2/k01.txt', 'w').write('\n'.join(txt))
    jobs = [{'agent': 1, 'model': 'Claude Opus', 'batch': 'k01', 'items': len(pick), 'images': 0, 'in': W + '/in2/k01.txt', 'out': W + '/out2/k01.json',
             'prompt': 'Read %s/tools/transcription/CITE_CHECK_PROMPT_JBP.md and follow it. Your batch: read %s/in2/k01.txt and write %s/out2/k01.json.' % (ROOT, W, W)}]
    json.dump(jobs, open(W + '/jobs_check.json', 'w'), indent=1); print('rows at 0.4', len(pick), pick)

if __name__ == '__main__' and sys.argv[1] == 'apply':
    # apply [--write] (2026-12-30, version 1.5): the readers' rows into the two pass tables, step C; every mention into
    # provenance/citations.json. The item ids are those of `batches` (the mentions are found again in the text as it is now: the
    # same items, in the same order, some at other offsets after the corrections of 1.5). A row at confidence 0.4 takes Claude
    # Opus's reading (work/jbp_cite/out2/k01.json: confirmed or revised) in place of Claude Sonnet's.
    WRITE = '--write' in sys.argv; TODAY = '2026-12-30'
    _rows = rows
    def rows(): return [r for r in _rows() if r.get('step') != 'C']   # coverage as the readers had it: a second run gives the same items
    IT = {it['id']: it for it in items()}
    SEG = json.load(open(os.path.join(WORK, 'latlib', 'segments.json')))
    IN = {}
    for f in sorted(glob.glob(W + '/in/c*.json')):
        for it in json.load(open(f)): IN[it['id']] = it
    for i, o in IN.items(): assert (IT[i]['unit'], IT[i]['part'], IT[i]['src'], IT[i]['work']) == (o['unit'], o['part'], o['src'], o['work']), i
    first, check = {}, {}
    for f in sorted(glob.glob(W + '/out/c*.json')):
        for r in json.load(open(f))['items']: first[r['id']] = r
    for r in json.load(open(W + '/out2/k01.json'))['items']: check[r['id']] = r
    assert set(first) == set(IN) and set(check) <= set(first)
    STEP_C = {'CIC': 'Near each mention of Cicero that no S or F row covers, the four sections of the named work (of all his works where it names none) '
                     'that share the most rare word stems with Grotius\'s words around it, read by Claude Sonnet (CITE_PROMPT_JBP.md); the rows at '
                     'confidence 0.4 checked by Claude Opus (CITE_CHECK_PROMPT_JBP.md; tools/transcription/jbp_cite.py)',
              'SEN': 'Near each mention of Seneca that no S or F row covers, the four sections of the named work (of all his works where it names none) '
                     'that share the most rare word stems with Grotius\'s words around it, read by Claude Sonnet (CITE_PROMPT_JBP.md); the rows at '
                     'confidence 0.4 checked by Claude Opus (CITE_CHECK_PROMPT_JBP.md; tools/transcription/jbp_cite.py)'}
    tables = {au: json.load(open(os.path.join(EDD, 'passes', f + '.json'))) for au, f in PASS.items()}
    for au, d in tables.items(): d['rows'] = [r for r in d['rows'] if r.get('step') != 'C']   # a second run replaces its rows
    nid = {au: max(r['id'] for r in d['rows']) + 1 for au, d in tables.items()}
    def place(it, passage):
        """The passage in the part, the occurrence nearest the mention; a passage of the 1.4 text found by its words where 1.5 corrected one."""
        t = ptext(it['unit'], it['part'])
        occ = [m.start() for m in re.finditer(re.escape(passage), t)]
        if not occ:   # the same words with the spaces and the corrected letters allowed to differ
            ws = re.findall(r'\w+', passage)
            rx = r'\W+'.join(r'\w{%d,%d}' % (max(1, len(w) - 2), len(w) + 2) if k in (0, len(ws) - 1) else re.escape(w) for k, w in enumerate(ws))
            cand = [(m.start(), m.end()) for m in re.finditer(rx, t)]
            if not cand: return None
            a, b = min(cand, key=lambda c: abs(c[0] - it['at'])); return a, b
        a = min(occ, key=lambda p: abs(p - it['at'])); return a, a + len(passage)
    out, cites, st = collections.defaultdict(list), [], collections.Counter()
    for i in sorted(IN):
        it, r = IT[i], first[i]; k = check.get(i)
        use = dict(k) if k else r
        cite = {'id': i, 'unit': it['unit'], 'where': 'text' if it['part'] == 't' else 'note %s (%s)' % (it['part'], U[it['unit']]['notes'][int(it['part'][1:])].get('mark', '')),
                'names': it['names'], 'author': AUTH[it['src']], 'work': it['work'], 'verdict': use['verdict'] if use['verdict'] in ('row', 'none') else 'row',
                'reader': 'Claude Opus' if k else 'Claude Sonnet', 'reason': use.get('reason', '')}
        if k: cite['check'] = k['verdict']
        if use['verdict'] == 'none':
            cite['why'] = use.get('why', ''); cites.append(cite); st['none: ' + cite['why']] += 1; continue
        c = IN[i]['cands'][use['cand'] - 1]; seg = SEG[c['seg']]
        assert re.sub(r'\s+', ' ', use['source']).strip(' .…') in re.sub(r'\s+', ' ', seg['text']), (i, 'source not in the candidate')
        pa = place(it, use['passage'])
        assert pa, (i, 'passage not in the part', use['passage'])
        t = ptext(it['unit'], it['part'])
        work, locus = seg['work'], seg['locus']
        m = re.match(r'(.*) (\d+)$', work)
        if m: work, locus = m.group(1), m.group(2) + ' ' + locus
        conf = use['confidence']
        row = {'id': nid[it['src']], 'unit': it['unit'], 'at': [[it['part'], pa[0], pa[1]]], 'family': it['src'][0], 'work': AUTH[it['src']] + ', ' + work,
               'locus': locus, 'page': '', 'inNote': it['part'] != 't', 'label': use['label'], 'confidence': conf,
               'status': 'match' if conf >= 0.5 else 'possible', 'step': 'C', 'passage': t[pa[0]:pa[1]], 'source': use['source'],
               'reason': r['reason'] if not k else 'Claude Sonnet: ' + r['reason'],
               'links': [['Perseus' if 'perseus' in seg['url'] else 'The Latin Library', seg['url']]] if seg.get('url') else []}
        if k: row['review'] = {'step': 'C', 'verdict': {'confirmed': 'keep', 'revised': 'keep'}[k['verdict']], 'confidence': k['confidence'],
                               'reason': 'Claude Opus (%s): %s' % (k['verdict'], k['reason']), 'date': TODAY}
        nid[it['src']] += 1; out[it['src']].append(row)
        cite['rows'] = ['%s %d' % (PASS[it['src']], row['id'])]; cites.append(cite)
        st['row %s' % row['status']] += 1
        if t[pa[0]:pa[1]] != use['passage']: st['passage found by its words'] += 1; print('  passage as now:', i, repr(use['passage'][:60]), '->', repr(t[pa[0]:pa[1]][:60]))
    # the mentions a row of S or F covers, and the Seneca the Elder ones (no reader): listed too, so that the file has every mention
    for g in mentions():
        if g['covered']: cites.append({'unit': g['unit'], 'where': 'text' if g['part'] == 't' else 'note ' + g['part'], 'names': [g['name']],
                                       'author': AUTH[g['src']], 'work': g['work'], 'verdict': 'row', 'rows': ['%s %d' % (PASS[g['src']], x) for x in g['covered']]})
    for i, it in IT.items():
        if it['elder']: cites.append({'id': i, 'unit': it['unit'], 'where': 'text' if it['part'] == 't' else 'note ' + it['part'], 'names': it['names'],
                                     'author': 'Seneca', 'work': it['work'], 'verdict': 'none', 'why': 'elder', 'reader': ''}); st['elder, not read'] += 1
    order = {u['id']: n for n, u in enumerate(T['units'])}
    cites.sort(key=lambda c: (order[c['unit']], c['where'] != 'text', c['where']))
    print(dict(st), {au: len(v) for au, v in out.items()}, 'mentions listed', len(cites))
    if WRITE:
        for au, d in tables.items():
            d['rows'] += out[au]; d['table']['steps']['C'] = STEP_C[au]; d['date'] = TODAY
            json.dump(d, open(os.path.join(EDD, 'passes', PASS[au] + '.json'), 'w'), ensure_ascii=False, indent=1)
        json.dump({'format': 'nle-citations/1', 'edition': ED, 'date': TODAY,
                   'description': "Every mention of Cicero and Seneca by name in De iure belli ac pacis (1646), text and notes (the gold set of "
                                  "tools/transcription/jbp_shared.py): the rows of passes/cicero-latin.json and seneca-latin.json that cover it, or "
                                  "the reader's verdict (tools/transcription/jbp_cite.py apply). verdict none, why: general (the author named without a "
                                  "passage), not found (no candidate held the passage), elder (Seneca the Elder, whose works the sources lack; not "
                                  "read), other.",
                   'citations': cites}, open(os.path.join(EDD, 'provenance', 'citations.json'), 'w'), ensure_ascii=False, indent=1)
        print('written')
