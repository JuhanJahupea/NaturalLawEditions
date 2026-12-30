# hob_reuse.py: the shared-wording screen of Leviathan (1651) and the passes it keeps. Run with python3 -I.
# Usage:
#   python3 -I tools/transcription/hob_reuse.py screen   # candidates -> work/hobbes/reuse/cands.json and reader batches
#   python3 -I tools/transcription/hob_reuse.py write    # the readers' verdicts -> editions/hobbes-leviathan-1651/passes/<text id>.json
#   python3 -I tools/transcription/hob_reuse.py hobbes   # count the mentions of Hobbes in the other editions (for the report)
#   python3 -I tools/transcription/hob_reuse.py parallel # Leviathan I.1-12 against Humane Nature, English against English -> reader batches
#   python3 -I tools/transcription/hob_reuse.py pwrite   # the parallel readers' rows -> step P of passes/hobbes-humane-nature-1684.json
#
# The method of mvg_reuse.py: content-word 4-grams (old spellings folded: long s, u/v, i/j, ae), one shared 4-gram makes a
# candidate, then word alignment; runs of four words or more. Sources: Hobbes's Humane Nature (London 1684; EEBO-TCP A43995,
# by paragraph, work/hutcheson_occasional/sources/HOB84.json), the first part of the Elements of Law that Leviathan reworks in
# its chapters 1-16; the Latin segments of Cicero and Seneca (work/latlib/segments.json), Justinian (work/latlib/justinian.json)
# and Aquinas (work/latlib/aquinas.json); and the editions of the collection dated before 1651 (an edition printed later
# cannot be a source of Leviathan; the later editions that quote Leviathan carry those rows themselves).
# Parallels (step P): Leviathan rewrites the Elements in new words, so shared 4-grams find little (the screen finds 14 candidates).
# Each unit of Leviathan chapters 1-12 (Humane Nature is chapters 1-13 of part 1 of the Elements, which Leviathan I.1-12 follows;
# Leviathan I.13-16 follow Elements I.14-17, De Corpore Politico, not in the source) is set beside the three Humane Nature
# paragraphs nearest it by shared word stems (spelling folded harder: y as i, double letters single, final e dropped; tf-idf
# cosine), and Claude Sonnet decides for each pair (PARALLEL_PROMPT_HOB.md).
# Every candidate is read by Claude Opus (REUSE_PROMPT_HOB.md): the long runs Leviathan shares with Humane Nature are Bible
# verses both quote (1 John 4.2-3, Exodus 28.3), so no run is kept without reading.
import collections, difflib, json, os, re, sys, unicodedata, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK

ED = 'hobbes-leviathan-1651'
OUTD = os.path.join(WORK, 'hobbes', 'reuse')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'REUSE_PROMPT_HOB.md')
LONG = 12
STOP = set('the a an and or of to in on at by for with from as is are be been was were it its this that these those which who whom whose '
           'not no nor but if so than then there their they them he his him she her we our us you your i my me all any some such '
           'can could may might must shall should will would do does did have has had what when where how also very more most '
           'into upon unto only own same other others one ever every each thus hath doth et in est non ad ut cum quod qui quae '
           'sed ab de ex quam etiam enim aut vel atque nec si le la les des du un une et en que qui ne pas par pour sur dans '
           'men man thing things therefore because called'.split())


def norm(w):
    w = unicodedata.normalize('NFD', w.replace('ſ', 's').replace('æ', 'ae').replace('Æ', 'Ae').replace('œ', 'oe').replace('Œ', 'Oe'))
    return ''.join(c for c in w if not unicodedata.combining(c)).lower().replace('j', 'i').replace('v', 'u')


def toks(t): return [(norm(m.group()), m.start(), m.end()) for m in re.finditer(r'[^\W\d_]+', t)]


def grams(t, n=4):
    w = [x[0] for x in toks(t) if x[0] not in STOP and len(x[0]) > 2]
    return {' '.join(w[i:i + n]) for i in range(len(w) - n + 1)}


T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']
U = {u['id']: u for u in T}
PARTS = lambda u: [('t', u['text'])] + ([('m', u['margin'])] if u.get('margin') else [])
SOURCES = [   # (text id, siglum, label of the family)
    ('hobbes-humane-nature-1684', 'HOB84', 'H'), ('cicero-latin', 'CIC', 'C'), ('seneca-latin', 'SEN', 'C'),
    ('digest-latin', 'DIG', 'C'), ('institutes-latin', 'INST', 'C'), ('aquinas-summa-latin', 'STH', 'C')]


def sources():
    out = {}
    out['hobbes-humane-nature-1684'] = [(p['id'], p['text'], p) for p in json.load(open(os.path.join(WORK, 'hutcheson_occasional', 'sources', 'HOB84.json'), encoding='utf-8'))['pages']]
    seg = json.load(open(os.path.join(WORK, 'latlib', 'segments.json'), encoding='utf-8'))
    jus = json.load(open(os.path.join(WORK, 'latlib', 'justinian.json'), encoding='utf-8'))
    aq = json.load(open(os.path.join(WORK, 'latlib', 'aquinas.json'), encoding='utf-8'))
    for tid, src, lst in (('cicero-latin', 'CIC', seg), ('seneca-latin', 'SEN', seg), ('digest-latin', 'DIG', jus),
                          ('institutes-latin', 'INST', jus), ('aquinas-summa-latin', 'STH', aq)):
        out[tid] = [(k, x['text'], x) for k, x in enumerate(lst) if x.get('src') == src]
    cat = json.load(open(os.path.join(ROOT, 'catalogue.json'), encoding='utf-8'))
    for e in cat['editions']:
        d = re.match(r'\d{4}', str(e.get('date', '')))
        if e['id'] == ED or not d or int(d.group()) >= 1651: continue
        p = os.path.join(ROOT, 'editions', e['id'], 'text.json')
        if not os.path.exists(p): continue
        out[e['id']] = [(u['id'], u['text'] + ' || ' + ' || '.join(n['text'] for n in u.get('notes', [])), {'unit': u['id']})
                        for u in json.load(open(p, encoding='utf-8'))['units']]
        SOURCES.append((e['id'], e['id'], 'E'))
    return out


def runs(uid, t):
    """The runs of four words or more the unit shares with t: [(part, a0, a1, b0, b1, words)]."""
    Bt = toks(t); out = []
    for part, a in PARTS(U[uid]):
        A = toks(a)
        sm = difflib.SequenceMatcher(None, [x[0] for x in A], [x[0] for x in Bt], autojunk=False)
        bl = [m for m in sm.get_matching_blocks() if m.size >= 4]
        grp = []
        for m in bl:
            if grp and m.a - (grp[-1].a + grp[-1].size) < 12 and 0 <= m.b - (grp[-1].b + grp[-1].size) < 40: grp.append(m)
            else:
                if grp: out.append(span(part, A, Bt, grp))
                grp = [m]
        if grp: out.append(span(part, A, Bt, grp))
    return out


def span(part, A, Bt, g):
    return (part, A[g[0].a][1], A[g[-1].a + g[-1].size - 1][2], Bt[g[0].b][1], Bt[g[-1].b + g[-1].size - 1][2], sum(m.size for m in g))


def content(a): return len([w for w, *_ in toks(a) if w not in STOP and len(w) > 2])


def screen():
    os.makedirs(os.path.join(OUTD, 'in'), exist_ok=True); os.makedirs(os.path.join(OUTD, 'out'), exist_ok=True)
    B = collections.defaultdict(set)
    for u in T:
        if u['div'] in ('Fr', 'Tit', 'Cn'): continue
        for _, t in PARTS(u):
            for g in grams(t): B[g].add(u['id'])
    S = sources(); cands = []; seen = set()
    for tid, recs in S.items():
        for pid, t, rec in recs:
            sh = sorted(g for g in grams(t) if g in B)   # sorted: the order of a set of strings changes from run to run
            if not sh: continue
            for uid, n in collections.Counter(u for g in sh for u in sorted(B[g])).most_common(4):
                for part, a0, a1, b0, b1, nw in runs(uid, t):
                    a = dict(PARTS(U[uid]))[part]
                    if content(a[a0:a1]) < 3: continue
                    k = (tid, pid, uid, part, a0)
                    if k in seen: continue
                    seen.add(k)
                    cands.append({'key': 'R%04d' % (len(cands) + 1), 'text': tid, 'src': pid, 'unit': uid, 'part': part, 'a': [a0, a1], 'b': [b0, b1],
                                  'words': nw, 'passage': a[a0:a1], 'source': t[b0:b1],
                                  'ctx': a[max(0, a0 - 150):a0] + ' [[' + a[a0:a1] + ']] ' + a[a1:a1 + 150],
                                  'sctx': t[max(0, b0 - 150):b0] + ' [[' + t[b0:b1] + ']] ' + t[b1:b1 + 150],
                                  'locus': (rec.get('work', '') + ' ' + str(rec.get('locus', ''))).strip() if isinstance(rec, dict) else ''})
    for c in cands: c['auto'] = False
    json.dump({'cands': cands}, open(os.path.join(OUTD, 'cands.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    toread = [c for c in cands if not c['auto']]
    jobs = []
    for n, k in enumerate(range(0, len(toread), 35)):
        lst = toread[k:k + 35]; name = 'r%02d' % (n + 1)
        lines = ['# Batch %s: %d candidates' % (name, len(lst)), '']
        for c in lst:
            lines += ['## %s' % c['key'], 'source: %s %s%s' % (c['text'], c['src'], (' (%s)' % c['locus']) if c['locus'] else ''),
                      'Leviathan %s, %s; %d words in runs of four or more' % (c['unit'], 'text' if c['part'] == 't' else 'margin', c['words']),
                      'LEVIATHAN: ' + c['ctx'], 'SOURCE: ' + c['sctx'], '']
        open(os.path.join(OUTD, 'in', name + '.txt'), 'w', encoding='utf-8').write('\n'.join(lines))
        jobs.append({'task': 'Leviathan 1651: read the shared-wording candidates (%s, %d candidates)' % (name, len(lst)), 'model': 'Claude Opus',
                     'prompt': 'Read %s and follow it. Input: %s. Output: %s.' % (PROMPT, os.path.join(OUTD, 'in', name + '.txt'), os.path.join(OUTD, 'out', name + '.json'))})
    json.dump(jobs, open(os.path.join(OUTD, 'jobs_reuse.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('candidates', len(cands), collections.Counter(c['text'] for c in cands), 'kept without reading', sum(c['auto'] for c in cands),
          'to read', len(toread), 'jobs', len(jobs))


LAYER = {'hobbes-humane-nature-1684': 'EEBO-TCP A43995: the keyed text of London 1684 (CC0), one record a paragraph (tools/transcription/hoc_sources.py); kept in work/hutcheson_occasional/tcp/, not in the repository.'}
WORKS = {'hobbes-humane-nature-1684': 'Hobbes, Humane Nature (London 1684)'}


def write():
    for e in json.load(open(os.path.join(ROOT, 'catalogue.json'), encoding='utf-8'))['editions']:
        WORKS.setdefault(e['id'], '%s, %s (%s)' % (e.get('authorShort', e['author']), e['short'].split(' · ')[0], e['date']))
        LAYER.setdefault(e['id'], "The %s edition's transcription (editions/%s/text.json)." % (e['id'], e['id']))
    WORKS.update({'cicero-latin': 'Cicero', 'seneca-latin': 'Seneca', 'digest-latin': 'Justinian, Digesta', 'institutes-latin': 'Justinian, Institutiones',
                  'aquinas-summa-latin': 'Aquinas, Summa theologiae'})
    C = {c['key']: c for c in json.load(open(os.path.join(OUTD, 'cands.json'), encoding='utf-8'))['cands']}
    V = {}
    od = os.path.join(OUTD, 'out')
    for f in sorted(os.listdir(od)) if os.path.isdir(od) else []:
        if f.endswith('.json'):
            for x in json.load(open(os.path.join(od, f), encoding='utf-8'))['items']: V[x['key']] = x
    by = collections.defaultdict(list)
    for k, c in C.items():
        if c['auto']: v = {'verdict': 'keep', 'label': 'parallel', 'confidence': 0.9, 'reason': 'A run of %d words or more of Humane Nature, kept without reading.' % LONG, 'step': 'S'}
        else:
            v = V.get(k)
            if not v or v.get('verdict') != 'keep': continue
            v = dict(v, step='K')
        by[c['text']].append((c, v))
    rid = 1000
    for tid, lst in by.items():
        rows = []
        for c, v in lst:
            # the text may have changed since the screen (the readers' corrections): find the passage again
            t = dict(PARTS(U[c['unit']])).get(c['part'], '')
            i = t.find(c['passage'])
            if i < 0:
                rr = sorted(runs(c['unit'], c['source']), key=lambda r: -r[5])
                rr = [r for r in rr if r[0] == c['part']]
                if not rr: print('lost', c['key']); continue
                c['a'] = [rr[0][1], rr[0][2]]; c['passage'] = t[rr[0][1]:rr[0][2]]
            else: c['a'] = [i, i + len(c['passage'])]
            rows.append({'id': rid, 'unit': c['unit'], 'at': [[c['part'], c['a'][0], c['a'][1]]] if c['part'] == 't' else [],
                         'where': '' if c['part'] == 't' else 'm', 'family': dict((s[0], s[2]) for s in SOURCES).get(tid, 'E'),
                         'work': WORKS.get(tid, tid), 'locus': str(c['src']) + ((' (%s)' % c['locus']) if c['locus'] else ''), 'page': '',
                         'inNote': c['part'] != 't', 'label': v.get('label', 'parallel'), 'confidence': v.get('confidence', 0.8),
                         'status': 'match', 'step': 'S', 'passage': c['passage'], 'source': c['source'],
                         'reason': '%d words of %s in runs of four or more.' % (c['words'], WORKS.get(tid, tid)), 'links': [],
                         'review': {'step': v['step'], 'verdict': 'keep', 'confidence': v.get('confidence', 0.8), 'reason': v.get('reason', ''), 'date': '2026-12-30'}})
            rid += 1
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': '2026-12-30', 'textLayer': LAYER.get(tid, ''),
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, tid),
                       'steps': {'S': 'Shared wording: content-word 4-grams, then word alignment; runs of four words or more (tools/transcription/hob_reuse.py)',
                                 'K': 'Read by Claude Opus: keep or drop'},
                       'description': 'Shared wording of Leviathan with %s.' % WORKS.get(tid, tid), 'sourceLabel': 'source'},
             'rows': rows}
        os.makedirs(os.path.join(ROOT, 'editions', ED, 'passes'), exist_ok=True)
        json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', tid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(tid, len(rows))


def hobbes():
    """Mentions of Hobbes and of Leviathan in the other editions' text and notes."""
    pat = re.compile(r'\b(Hobb(?:e|i)?s?\w*|Hobs\w*|Hobbius|Hobbesi\w*|Leviathan\w*)\b')
    out = {}
    for e in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
        p = os.path.join(ROOT, 'editions', e, 'text.json')
        if e == ED or not os.path.exists(p): continue
        n = collections.Counter(); units = set()
        for u in json.load(open(p, encoding='utf-8'))['units']:
            for t in [u['text'], u.get('margin', '')] + [x['text'] for x in u.get('notes', [])]:
                for m in pat.finditer(t or ''):
                    n['Leviathan' if m.group(1).lower().startswith('leviath') else 'Hobbes'] += 1; units.add(u['id'])
        if n: out[e] = {'Hobbes': n['Hobbes'], 'Leviathan': n['Leviathan'], 'units': len(units)}
    for e, v in sorted(out.items(), key=lambda kv: -kv[1]['Hobbes'] - kv[1]['Leviathan']): print(e, v)
    json.dump(out, open(os.path.join(OUTD, 'hobbes_mentions.json'), 'w', encoding='utf-8'), indent=1)


def stem(w):
    w = norm(w).replace('y', 'i'); w = re.sub(r'(.)\1', r'\1', w); w = re.sub(r'e$', '', w)
    return w[:7]


def bag(t):
    return collections.Counter(stem(w) for w, *_ in toks(t) if w not in STOP and len(w) > 3)


PPROMPT = os.path.join(ROOT, 'tools', 'transcription', 'PARALLEL_PROMPT_HOB.md')
PD = os.path.join(WORK, 'hobbes', 'parallel')
CHAPS = set(range(1, 13))


def parallel():
    import math
    H = json.load(open(os.path.join(WORK, 'hutcheson_occasional', 'sources', 'HOB84.json'), encoding='utf-8'))['pages']
    H = [h for h in H if len(h['text']) > 60]
    L = [u for u in T if u['div'] == 'I' and int(u['chap']) in CHAPS]
    bags = [bag(h['text']) for h in H] + [bag(u['text']) for u in L]
    df = collections.Counter(w for b in bags for w in b); N = len(bags)
    def vec(b):
        v = {w: (1 + math.log(c)) * math.log(N / df[w]) for w, c in b.items() if df[w] < N / 4}
        n = math.sqrt(sum(x * x for x in v.values())) or 1
        return {w: x / n for w, x in v.items()}
    HV = [vec(bags[i]) for i in range(len(H))]
    pairs = []
    for k, u in enumerate(L):
        uv = vec(bags[len(H) + k])
        sc = sorted(((sum(x * HV[i].get(w, 0) for w, x in uv.items()), i) for i in range(len(H))), reverse=True)[:3]
        cands = [(round(s_, 3), H[i]) for s_, i in sc if s_ >= 0.08]
        if cands: pairs.append((u, cands))
    os.makedirs(os.path.join(PD, 'in'), exist_ok=True); os.makedirs(os.path.join(PD, 'out'), exist_ok=True)
    jobs = []; items = []
    for n, k in enumerate(range(0, len(pairs), 20)):
        lst = pairs[k:k + 20]; name = 'p%02d' % (n + 1)
        lines = ['# Batch %s: %d units of Leviathan, each with the nearest paragraphs of Humane Nature' % (name, len(lst)), '']
        for u, cands in lst:
            lines += ['## %s' % u['id'], 'LEVIATHAN %s: %s' % (u['id'], u['text'][:2500] + (' [...]' if len(u['text']) > 2500 else '')), '']
            for s_, h in cands:
                lines += ['CANDIDATE %s: %s' % (h['id'], h['text'][:1500] + (' [...]' if len(h['text']) > 1500 else '')), '']
                items.append({'unit': u['id'], 'src': h['id'], 'score': s_, 'batch': name})
        open(os.path.join(PD, 'in', name + '.txt'), 'w', encoding='utf-8').write('\n'.join(lines))
        jobs.append({'task': 'Leviathan 1651: parallels of Leviathan with Humane Nature (%s, %d units)' % (name, len(lst)), 'model': 'Claude Sonnet',
                     'prompt': 'Read %s and follow it. Input: %s. Output: %s.' % (PPROMPT, os.path.join(PD, 'in', name + '.txt'), os.path.join(PD, 'out', name + '.json'))})
    json.dump({'pairs': items}, open(os.path.join(PD, 'pairs.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump(jobs, open(os.path.join(PD, 'jobs_parallel.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('units', len(L), 'with candidates', len(pairs), 'pairs', len(items), 'jobs', len(jobs))


def pwrite():
    H = {h['id']: h for h in json.load(open(os.path.join(WORK, 'hutcheson_occasional', 'sources', 'HOB84.json'), encoding='utf-8'))['pages']}
    p = os.path.join(ROOT, 'editions', ED, 'passes', 'hobbes-humane-nature-1684.json')
    tid = 'hobbes-humane-nature-1684'
    P = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {
        'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': '2026-12-30', 'textLayer': LAYER[tid],
        'table': {'pass': 'editions/%s/passes/%s.json' % (ED, tid), 'steps': {}, 'sourceLabel': 'source',
                  'description': 'Where Leviathan (1651) reworks Humane Nature, the first part of the Elements of Law (1640; printed 1650, here London 1684).'},
        'rows': []}
    rows = [r for r in P['rows'] if r['step'] != 'P']; rid = 3000; st = collections.Counter()
    for f in sorted(os.listdir(os.path.join(PD, 'out'))):
        if not f.endswith('.json'): continue
        for x in json.load(open(os.path.join(PD, 'out', f), encoding='utf-8'))['items']:
            if x.get('verdict') != 'row': st['none'] += 1; continue
            u = U.get(x['unit']); h = H.get(x['source_id'])
            if not u or not h: st['bad id'] += 1; continue
            i = u['text'].find(x['passage']); j = h['text'].find(x['source'])
            if i < 0:   # the text changed since the batch (a reading, a ligature): the closest stretch of the same length
                L = len(x['passage']); best = (0, -1)
                for k in range(0, max(1, len(u['text']) - L + 1)):
                    if u['text'][k] != x['passage'][0] and u['text'][k:k + 3] != x['passage'][:3]: continue
                    r = difflib.SequenceMatcher(None, u['text'][k:k + L], x['passage'], autojunk=False).ratio()
                    if r > best[0]: best = (r, k)
                if best[0] >= 0.95:
                    i = best[1]; x['passage'] = u['text'][i:i + L]; st['passage found again'] += 1
            if i < 0 or j < 0: st['words not found'] += 1; continue
            rows.append({'id': rid, 'unit': u['id'], 'at': [['t', i, i + len(x['passage'])]], 'family': 'H', 'work': WORKS['hobbes-humane-nature-1684'],
                         'locus': h['id'], 'page': '', 'inNote': False, 'label': x['label'], 'confidence': x.get('confidence', 0.7),
                         'status': 'match' if x.get('confidence', 0.7) >= 0.5 else 'possible', 'step': 'P', 'passage': x['passage'],
                         'source': x['source'], 'reason': x.get('reason', ''), 'links': []})
            rid += 1; st['row ' + x['label']] += 1
    P['rows'] = rows
    P['table']['steps']['P'] = ('Parallels, English against English: each unit of Leviathan chapters 1-12 beside the three paragraphs of Humane Nature '
                                'nearest it by shared word stems; read by Claude Sonnet (tools/transcription/hob_reuse.py, PARALLEL_PROMPT_HOB.md)')
    json.dump(P, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(dict(st))


if __name__ == '__main__':
    {'screen': screen, 'write': write, 'hobbes': hobbes, 'parallel': parallel, 'pwrite': pwrite}[sys.argv[1]]()
