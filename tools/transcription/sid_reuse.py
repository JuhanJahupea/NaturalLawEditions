# sid_reuse.py list | batches | write <date>: the shared-wording screen of Sidney's Discourses (London 1698; editions/sidney-discourses-1698)
# against every edition of the collection (Filmer's Patriarcha of 1680 among them), Filmer's tracts of 1679 (texts/filmer-tracts-1679,
# a page and the next), the sections of Hooker that Locke quotes (texts/hooker-laws-1888), the Latin segments of Cicero and Seneca
# (work/latlib/segments.json), Justinian's Digest, Code and Institutes (work/latlib/justinian.json) and the French corpora GRO24,
# PUF34, DEV56. The method of mvg_reuse.py: content-word 4-grams (the print's spellings folded: long s, j/i, u/v, "q;" as -que), one
# shared 4-gram makes a candidate, runs of four words or more, aligned word by word.
#  - list: every candidate with both passages, to work/sidney/reuse/candidates.json (and a count by source).
#  - batches: the candidates, 30 a batch or fewer, for Claude Opus (REUSE_PROMPT_SID.md): Sidney's passage with 300 characters around
#    it and the source's run with 300 around it; the reader writes work/sidney/reuse/out/rNN.json with a verdict for each:
#    quotation (Sidney quotes the source), borrowing (his words follow the source without marks), shared (both quote a third text, or
#    the source quotes Sidney's source), phrase (a set phrase or formula) or noise.
#  - write: each candidate judged quotation or borrowing becomes a row of editions/sidney-discourses-1698/passes/<text id>.json (step
#    S, review step K with the reader's reason).
import sys, os, re, json, html, difflib, unicodedata, collections, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'sidney-discourses-1698'; MODE = sys.argv[1]
OUT = os.path.join(WORK, 'sidney', 'reuse'); os.makedirs(os.path.join(OUT, 'in'), exist_ok=True); os.makedirs(os.path.join(OUT, 'out'), exist_ok=True)
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']
U = {u['id']: u for u in T}
STOP = set('the a an and or of to in on at by for with from as is are be been bin was were it its this that these those which who whom whose '
           'not no nor but if so than then there their they them he his him she her we our us you your i my me all any some such '
           'can could may might must shall should will would do does did dos have has had what when where how also very more most '
           'into upon unto only own same other others one ever every each thus hath doth tho et in est non ad ut cum quod qui quae '
           'sed ab de ex quam etiam enim aut vel atque nec si le la les des du un une et en que qui ne pas par pour sur dans'.split())


def norm(w):
    w = unicodedata.normalize('NFD', w.replace('ſ', 's').replace('æ', 'ae').replace('Æ', 'Ae').replace('œ', 'oe').replace('Œ', 'Oe'))
    return ''.join(c for c in w if not unicodedata.combining(c)).lower().replace('j', 'i').replace('v', 'u')


def toks(t, br=()):
    """[(folded word, start, end)]; br: offsets of paragraph starts (a verse line), where the text has no space."""
    out = []
    for m in re.finditer(r'[^\W\d_]+', t):
        cuts = [m.start()] + [b for b in br if m.start() < b < m.end()] + [m.end()]
        for s0, e in zip(cuts, cuts[1:]):
            w = norm(t[s0:e])
            if w.endswith('q') and t[e:e + 1] == ';': w += 'ue'
            out.append((w, s0, e))
    return out


def grams(t, n=4, br=()):
    w = [x[0] for x in toks(t, br) if x[0] not in STOP and len(x[0]) > 2]
    return {' '.join(w[i:i + n]) for i in range(len(w) - n + 1)}


PARTS = lambda u: [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]
BR = {u['id']: set(u.get('para', [])) for u in T}
B = collections.defaultdict(set)
for u in T:
    if u['div'] == 'Tit': continue
    for part, t in PARTS(u):
        for g in grams(t, br=BR[u['id']] if part == 't' else ()): B[g].add(u['id'])


def edition(e):
    for u in json.load(open(os.path.join(ROOT, 'editions', e, 'text.json')))['units']:
        yield u['id'], u['text'] + ' || ' + ' || '.join(n['text'] for n in u.get('notes', [])), {}


SEG = json.load(open(os.path.join(WORK, 'latlib', 'segments.json')))
JUS = json.load(open(os.path.join(WORK, 'latlib', 'justinian.json')))
SRC = {'latin': ((s['id'], s['text'], s) for s in SEG), 'justinian': ((s['id'], s['text'], s) for s in JUS)}
for sig in ('GRO24', 'PUF34', 'DEV56'):
    SRC[sig] = ((p['id'], p['text'], p) for p in json.load(open(os.path.join(WORK, 'corpus', sig + '.json')))['pages'])
FT79 = json.load(open(os.path.join(ROOT, 'texts', 'filmer-tracts-1679', 'FT79.json')))['pages']


def tract(pid):
    """The tract of a page of the 1679 volume (texts/filmer-tracts-1679/README.md)."""
    seq, n = pid.split('.', 1); k = int(re.sub(r'\D', '', n) or 0); u = n.startswith('u')
    if seq == 'F': return 'The Free-holders Grand Inquest'
    if seq == 'O': return 'Observations upon Aristotles Politiques' if u or k <= 64 else 'Directions for Obedience to Government'
    if seq == 'H':
        if u: return 'Observations concerning the Original of Government, preface'
        return 'Observations concerning the Original of Government: ' + ('on Hobbes' if k <= 16 else 'on Milton' if k <= 32 else 'on Grotius')
    return 'The Anarchy of a Limited or Mixed Monarchy' if u and k <= 6 or not u and k <= 312 else 'An Advertisement to the Jury-men of England'


def plain(h): return html.unescape(re.sub(r'<[^>]+>', '', h))


def ft79():
    """Filmer's tracts (London 1679; texts/filmer-tracts-1679, built by the Filmer edition): a page and the next, since a passage
    may run over the page, with the marginal notes. A run that starts on the next page belongs to the next page's record."""
    for k, p in enumerate(FT79):
        nx = FT79[k + 1] if k + 1 < len(FT79) else None
        own = plain(p['body']) + ' ' + plain(' '.join(p.get('margin', [])))
        yield p['id'], own + (' ' + plain(nx['body']) if nx else ''), {'work': tract(p['id']), 'locus': 'p. %s' % (p['page'] or '[%s]' % p['id']), 'url': p.get('url', ''), 'own': len(own)}


SRC['filmer-tracts-1679'] = ft79()
SRC['hooker-laws-1888'] = ((s['id'], s['text'], {'work': 'Laws of Ecclesiastical Polity', 'locus': s['label']})
                           for s in json.load(open(os.path.join(ROOT, 'texts', 'hooker-laws-1888', 'HOO88.json')))['sections'])
for e in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
    if e != ED and os.path.exists(os.path.join(ROOT, 'editions', e, 'text.json')): SRC[e] = edition(e)
UNCAPPED = {'filmer-patriarcha-1680', 'filmer-tracts-1679'}


def span(part, A, Bt, g):
    return (part, A[g[0].a][1], A[g[-1].a + g[-1].size - 1][2], Bt[g[0].b][1], Bt[g[-1].b + g[-1].size - 1][2], sum(m.size for m in g))


def runs(uid, t):
    """The runs of four words or more the unit shares with t: [(part, a0, a1, b0, b1, words)]."""
    Bt = toks(t); out = []
    for part, a in PARTS(U[uid]):
        A = toks(a, BR[uid] if part == 't' else ())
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


def content(a): return len([w for w, *_ in toks(a) if w not in STOP and len(w) > 2])


def show(uid, part, a0, a1):   # a stretch of a part, with a space at each paragraph start
    a = dict(PARTS(U[uid]))[part]; br = sorted(b for b in (BR[uid] if part == 't' else ()) if a0 < b < a1)
    cuts = [a0] + br + [a1]
    return ' '.join(a[x:y] for x, y in zip(cuts, cuts[1:]))


CF = os.path.join(OUT, 'candidates.json')
if MODE == 'list':
    cands = []; seen = set()
    for tid, it in SRC.items():
        for pid, t, rec in it:
            sh = [g for g in grams(t) if g in B]
            if not sh: continue
            for uid, n in collections.Counter(u for g in sh for u in B[g]).most_common(None if tid in UNCAPPED else 3):
                for part, a0, a1, b0, b1, nw in runs(uid, t):
                    a = dict(PARTS(U[uid]))[part]
                    if nw < 4 or content(a[a0:a1]) < 3 or b0 >= rec.get('own', len(t)): continue
                    k = (tid, pid, uid, part, a0)
                    if k in seen: continue
                    seen.add(k)
                    cands.append({'tid': tid, 'pid': pid, 'unit': uid, 'part': part, 'a': [a0, a1], 'b': [b0, b1], 'words': nw,
                                  'content': content(a[a0:a1]), 'passage': a[a0:a1], 'source': t[b0:b1],
                                  'ctxA': [show(uid, part, max(0, a0 - 300), a0), show(uid, part, a1, min(len(a), a1 + 300))], 'shown': show(uid, part, a0, a1), 'ctxB': [t[max(0, b0 - 300):b0], t[b1:b1 + 300]],
                                  'work': rec.get('work', ''), 'locus': rec.get('locus', ''), 'url': rec.get('url', '')})
    for i, c in enumerate(cands, 1): c['id'] = 'R%04d' % i
    json.dump(cands, open(CF, 'w'), ensure_ascii=False, indent=1)
    print(len(cands), 'candidates'); print(collections.Counter(c['tid'] for c in cands).most_common())
    print('by words', collections.Counter(min(c['words'], 12) for c in cands))
elif MODE == 'batches':
    cands = json.load(open(CF)); PER = 30
    nb = (len(cands) + PER - 1) // PER; size = (len(cands) + nb - 1) // nb; jobs = []
    for k in range(nb):
        part = cands[k * size:(k + 1) * size]
        L = ['# Batch r%02d: %d candidates' % (k + 1, len(part)), '']
        for c in part:
            src = c['tid'] + (' (%s %s)' % (c['work'], c['locus']) if c['work'] else '') + ', ' + str(c['pid'])
            L += ['## %s' % c['id'], 'Sidney %s %s, %d words shared' % (c['unit'], 'text' if c['part'] == 't' else 'note', c['words']),
                  'SIDNEY: …%s⟦%s⟧%s…' % (c['ctxA'][0], c['shown'], c['ctxA'][1]),
                  'SOURCE %s: …%s⟦%s⟧%s…' % (src, c['ctxB'][0], c['source'], c['ctxB'][1]), '']
        fin = os.path.join(OUT, 'in', 'r%02d.txt' % (k + 1)); fout = os.path.join(OUT, 'out', 'r%02d.json' % (k + 1))
        open(fin, 'w').write('\n'.join(L).replace('\n\n\n', '\n\n'))
        jobs.append({'task': 'Sidney 1698: judge shared-wording candidates (r%02d, %d)' % (k + 1, len(part)), 'model': 'Claude Opus',
                     'batch': 'r%02d' % (k + 1), 'items': len(part), 'in': fin, 'out': fout,
                     'prompt': 'Read %s/tools/transcription/REUSE_PROMPT_SID.md and follow it. Input: %s. Output: %s.' % (ROOT, fin, fout)})
    json.dump(jobs, open(os.path.join(OUT, 'jobs_reuse.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(jobs), 'batches')
elif MODE == 'write':
    # The judged candidates -> editions/sidney-discourses-1698/passes/<text id>.json, one pass a source text. A candidate becomes a row
    # where Claude Opus judged it quotation or borrowing (VERDICT overrides the reader). The reader's sidneyFrom/To and sourceFrom/To
    # carry a row past the shared run to the whole quotation. The candidates were cut in the text the readers of stop 1 saw; each row
    # is placed in the text of the edition by tools/transcription/sid_remap.py.
    from sid_remap import OLD, NEW, remap, widen, part_text
    DATE = sys.argv[2]
    VERDICT = {'R0005': ('phrase', 'Salus populi suprema Lex: a common maxim (Cicero, De legibus 3.8, has "salus populi suprema lex esto"); '
                                   'Sidney does not quote Cicero.')}
    cands = json.load(open(CF)); V = {x['id']: x for f in glob.glob(os.path.join(OUT, 'out', 'r*.json')) for x in json.load(open(f))['items']}
    SEGI = {s['id']: s for s in SEG}
    HOO = {s['id']: s for s in json.load(open(os.path.join(ROOT, 'texts', 'hooker-laws-1888', 'HOO88.json')))['sections']}
    FTI = {p['id']: k for k, p in enumerate(FT79)}
    EDT = {}

    def source(tid, pid):
        """The source text the candidate was cut from (as in list), and its record."""
        if tid == 'latin': s = SEGI[pid]; return s['text'], s
        if tid == 'hooker-laws-1888': s = HOO[pid]; return s['text'], s
        if tid == 'filmer-tracts-1679':
            k = FTI[pid]; p = FT79[k]; nx = FT79[k + 1] if k + 1 < len(FT79) else None
            own = plain(p['body']) + ' ' + plain(' '.join(p.get('margin', [])))
            return own + (' ' + plain(nx['body']) if nx else ''), p
        if tid not in EDT: EDT[tid] = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', tid, 'text.json')))['units']}
        u = EDT[tid][pid]
        return u['text'] + ' || ' + ' || '.join(n['text'] for n in u.get('notes', [])), u

    def flex(t, s, lo, hi, last=False):
        """Where s stands in t[lo:hi], spaces free (a paragraph start has none; the reader's copy had one). Start or end offset."""
        s = re.sub(r'[⟦⟧…]', '', s or '').strip()
        if not s: return None
        pat = r'\s*'.join(re.escape(c) for c in s.replace(' ', ''))
        ms = list(re.finditer(pat, t[max(0, lo):hi]))
        if not ms: return None
        m = ms[-1] if last else ms[0]
        return max(0, lo) + (m.end() if last else m.start())

    META = {   # text id -> (family, row id base, work, source label)
        'filmer-patriarcha-1680': ('F', 1000, 'Filmer, Patriarcha (London 1680)', 'source (Filmer)'),
        'filmer-tracts-1679': ('T', 3000, 'Filmer, political tracts (London 1679)', 'source (Filmer)'),
        'hooker-laws-1888': ('H', 4000, 'Hooker, Of the Laws of Ecclesiastical Polity', 'source (Hooker)'),
        'grotius-de-jure-belli-1646': ('G', 5000, 'Grotius, De iure belli ac pacis (Amsterdam 1646)', 'source (Grotius)'),
        'cicero-latin': ('C', 6000, 'Cicero', 'source (Cicero)'),
        'seneca-latin': ('S', 6500, 'Seneca', 'source (Seneca)')}
    rows = collections.defaultdict(list); st = collections.Counter()
    for c in cands:
        v = V[c['id']]; verdict, why = VERDICT.get(c['id'], (v['verdict'], v.get('reason', '')))
        if verdict not in ('quotation', 'borrowing'): st[verdict] += 1; continue
        tid = c['tid'] if c['tid'] != 'latin' else {'CIC': 'cicero-latin', 'SEN': 'seneca-latin'}[SEGI[c['pid']]['src']]
        uid, part = c['unit'], c['part']
        ta = part_text(OLD[uid], part); a0, a1 = c['a']
        x = flex(ta, v.get('sidneyFrom'), a0 - 1500, a1 + 50); y = flex(ta, v.get('sidneyTo'), a0 - 50, a1 + 1500, last=True)
        if v.get('sidneyFrom') and x is None: st['sidneyFrom not found'] += 1
        if v.get('sidneyTo') and y is None: st['sidneyTo not found'] += 1
        if x is not None and x < a1: a0 = x
        if y is not None and y > a0: a1 = y
        tb, rec = source(c['tid'], c['pid']); b0, b1 = c['b']
        x = flex(tb, v.get('sourceFrom'), b0 - 1500, b1 + 50); y = flex(tb, v.get('sourceTo'), b0 - 50, b1 + 1500, last=True)
        if x is not None and x < b1: b0 = x
        if y is not None and y > b0: b1 = y
        a, b = remap(uid, part, a0, a1); tn = part_text(NEW[uid], part); a, b = widen(tn, a, b)
        fam, base, work, sl = META[tid]
        conf = round(float(v.get('confidence', 0.8)), 2)
        r = {'id': 0, 'unit': uid, 'at': [[part, a, b]], 'family': fam, 'work': work, 'locus': '', 'page': '', 'inNote': part != 't',
             'label': verdict, 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': 'S',
             'passage': tn[a:b], 'source': re.sub(r'\s+', ' ', tb[b0:b1]).strip(' |'), 'reason': why.strip(), 'links': [],
             'review': {'step': 'K', 'verdict': 'keep', 'confidence': conf, 'reason': 'Read with both passages by Claude Opus (REUSE_PROMPT_SID.md).', 'date': DATE}}
        if tid in ('filmer-patriarcha-1680', 'grotius-de-jure-belli-1646'):
            r['locus'] = c['pid']; r['toUnit'] = c['pid']; r['links'] = [['%s %s' % (work.split(' (')[0], c['pid']), '?ed=%s#%s' % (tid, c['pid'])]]
        elif tid == 'filmer-tracts-1679':
            pg = c['pid'].split('.', 1)[1]
            r['locus'] = '%s, %s' % (tract(c['pid']), 'p. ' + pg if not pg.startswith('u') else 'unnumbered page')
            r['links'] = [['archive.org, 1679', rec['url']]] if rec.get('url') else []
        elif tid == 'hooker-laws-1888':
            r['locus'] = rec['label']; r['links'] = [['archive.org, 1888, p. %s' % rec['page'], rec['scan']['url']]]
        else:
            s = SEGI[c['pid']]; r['work'] = '%s, %s' % (work, s['work']); r['locus'] = s['locus']; r['links'] = [['Perseus', s['url']]] if s.get('url') else []
        if any(q['unit'] == uid and q['at'][0][0] == part and q['at'][0][1] < b and q['at'][0][2] > a and q['source'] == r['source'] for q in rows[tid]):
            st['repeated'] += 1; continue
        rows[tid].append(r); st['row ' + tid] += 1
    STEPS = {'S': 'Shared wording: content-word 4-grams, then word alignment; runs of four words or more (tools/transcription/sid_reuse.py)',
             'K': 'Read by Claude Opus, every candidate: quotation, borrowing, shared, phrase or noise; quotation and borrowing kept'}
    DESC = {'filmer-patriarcha-1680': "Sidney's quotations of Filmer's Patriarcha (London 1680), the book the Discourses answer section by section.",
            'filmer-tracts-1679': "Sidney's quotations of Filmer's other tracts, read against the collected volume of 1679 (texts/filmer-tracts-1679).",
            'hooker-laws-1888': "Sidney's quotations of Hooker, Laws of Ecclesiastical Polity I.10 (II.6.4), read against Keble's text (texts/hooker-laws-1888).",
            'grotius-de-jure-belli-1646': "Sidney's quotations of Grotius, De iure belli ac pacis, read against the Latin of 1646.",
            'cicero-latin': "Sidney's quotations of Cicero.", 'seneca-latin': "Sidney's quotations of Seneca's tragedies."}
    ORD = {u: i for i, u in enumerate(NEW)}
    pdir = os.path.join(ROOT, 'editions', ED, 'passes'); os.makedirs(pdir, exist_ok=True)
    for tid in META:
        f = os.path.join(pdir, tid + '.json')
        if os.path.exists(f): os.remove(f)
    for tid, R in rows.items():
        R.sort(key=lambda r: (ORD[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
        for i, r in enumerate(R): r['id'] = META[tid][1] + i
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': DATE,
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, tid), 'steps': STEPS,
                       'description': DESC[tid] + ' status match: confidence >= 0.5.', 'sourceLabel': META[tid][3]},
             'rows': R}
        json.dump(P, open(os.path.join(pdir, tid + '.json'), 'w'), ensure_ascii=False, indent=1)
    print(dict(st))
