# tyr_filmer.py prep|divprep|write <work dir> [<date>]: the rows of tyrrell-patriarcha-1681 (James Tyrrell, Patriarcha non monarcha, London
# 1681) against Filmer: Patriarcha (the edition filmer-patriarcha-1680, Walter Davis's setting of 1680, whose pages Tyrrell cites)
# and the other tracts (the source text filmer-tracts-1679: the Free-holders Grand Inquest, the Observations upon Aristotle, the
# Directions for Obedience, the Observations on Hobbes, Milton and Grotius, the Anarchy, as the volume of 1679 prints them; Tyrrell
# cites its pages).
#  prep   S: the shared wording (content-word 4-grams, then word alignment; runs of four words or more, runs closer than 12 words one
#         row; tools/transcription/km_reuse.py's screen), Tyrrell's text and side-notes against each unit of Patriarcha and each page
#         of the tracts. A row of 12 matched words or more is kept (Tyrrell quotes Filmer, naming "the Author" and his page); a row of
#         fewer, and a span of Tyrrell that matches both Patriarcha and a tract, are read by Claude Sonnet (K; <work>/filmer/check/in/
#         kNN.txt, prompt LEAN_CHECK_PROMPT_TYR.md).
#         C: Tyrrell's references to a page of Filmer ("Patriarcha, p. 16", "Anarchy of limited Monarchy, p. 272", "P. 13.", "(p.
#         11.)"), in his text and side-notes, that no S row of the same unit covers (a row on the page cited, or the next): each with
#         the page cited, in the tract the reference names, or else the tract Tyrrell is answering there (the last tract named before
#         it in his text; the chapter's subject otherwise), and a second candidate where the tract is not named; read by Claude Sonnet
#         (<work>/filmer/cite/in/cNN.txt, prompt LEAN_CITE_PROMPT_TYR_FILMER.md).
#  divprep  the divergence screen (below).
#  write  (after the readers) the kept S rows, the checked ones and the C rows -> editions/tyrrell-patriarcha-1681/passes/
#         filmer-patriarcha-1680.json and passes/filmer-tracts-1679.json.
import collections, difflib, glob, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
from merge_find import find

CMD, W = sys.argv[1], sys.argv[2]
ED = 'tyrrell-patriarcha-1681'
D = os.path.join(W, 'filmer')
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']
U = {u['id']: u for u in T}
PL = {u['id']: u for u in json.load(open(os.path.join(W, 'plain.json'), encoding='utf-8'))['units']}
PA = json.load(open(os.path.join(ROOT, 'editions', 'filmer-patriarcha-1680', 'text.json'), encoding='utf-8'))
PU = {u['id']: u for u in PA['units']}
FT = json.load(open(os.path.join(ROOT, 'texts', 'filmer-tracts-1679', 'FT79.json'), encoding='utf-8'))
FP = {p['id']: p for p in FT['pages']}
TRACT = {'F': 'The Free-holders Grand Inquest', 'O': 'Observations upon Aristotles Politiques', 'D': 'Directions for Obedience to Government',
         'H': 'Observations concerning the Original of Government', 'A': 'The Anarchy of a Limited or Mixed Monarchy'}
STOP = set('the a an and or of to in on at by for with from as is are be been was were it its this that these those which who whom whose '
           'not no nor but if so than then there their they them he his him she her we our us you your i my me all any some such '
           'can could may might must shall should will would do does did have has had what when where how also very more most '
           'into upon unto only own same other others one ever every each thus hath doth et in est non ad ut cum quod qui quae '
           'sed ab de ex quam etiam enim aut vel atque nec si'.split())


def norm(w):
    w = unicodedata.normalize('NFD', w.replace('ſ', 's')); return ''.join(c for c in w if not unicodedata.combining(c)).lower().replace('j', 'i').replace('v', 'u')


def toks(t): return [(norm(m.group()), m.start(), m.end()) for m in re.finditer(r'[^\W\d_]+', t)]


def grams(t, n=4):
    w = [x[0] for x in toks(t) if x[0] not in STOP and len(x[0]) > 2]
    return {' '.join(w[i:i + n]) for i in range(len(w) - n + 1)}


PARTS = lambda u: [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]
OWN = [u for u in T if u['div'] not in ('Fr', 'Tit', 'Err', 'Add')]


def ptext(u): return u['text']


def ftext(p): return p['body'] + (' || ' + ' || '.join(p['margin']) if p.get('margin') else '')


def ft_page_of(pid):
    p = FP[pid]; return p['id']


def pa_page(uid, off):
    u = PU[uid]; pg = u['pages'][0]['printed'] if u.get('pages') else ''; lf = u['pages'][0]['leaf'] if u.get('pages') else None
    for o, vol, scan, pr in u.get('pb', []):
        if o <= off: pg = pr; lf = scan - 1
    return pg, lf


def runs(a, b):
    A = toks(a); Bt = toks(b); out = []
    sm = difflib.SequenceMatcher(None, [x[0] for x in A], [x[0] for x in Bt], autojunk=False)
    bl = [m for m in sm.get_matching_blocks() if m.size >= 4]; grp = []
    for m in bl:
        if grp and m.a - (grp[-1].a + grp[-1].size) < 12 and 0 <= m.b - (grp[-1].b + grp[-1].size) < 40: grp.append(m)
        else:
            if grp: out.append(grp)
            grp = [m]
    if grp: out.append(grp)
    return [(A[g[0].a][1], A[g[-1].a + g[-1].size - 1][2], Bt[g[0].b][1], Bt[g[-1].b + g[-1].size - 1][2], sum(m.size for m in g)) for g in out]


def screen():
    B = collections.defaultdict(set)
    for u in OWN:
        for part, t in PARTS(u):
            for g in grams(t): B[g].add(u['id'])
    srcs = [('P', u['id'], ptext(u)) for u in PA['units'] if u['div'] not in ('Tit', 'Cn', 'Err')] + \
           [('T', p['id'], ftext(p)) for p in FT['pages']]
    cands = []
    for tgt, sid, st in srcs:
        sh = [g for g in grams(st) if g in B]
        if not sh: continue
        for uid in {x for g in sh for x in B[g]}:
            for part, t in PARTS(U[uid]):
                for a0, a1, b0, b1, n in runs(t, st):
                    cands.append({'tgt': tgt, 'sid': sid, 'unit': uid, 'part': part, 'at': [a0, a1], 'src': [b0, b1], 'n': n,
                                  'passage': t[a0:a1], 'source': st[b0:b1]})
    return cands


# ---------- Tyrrell's references to a page of Filmer ----------
NAMED = [(r'Patriar|\bPat\.', 'P'), (r'Anarchy', 'A'), (r'Directions|Obedience to Government', 'D'), (r'Observat\w*\.? (?:on|upon) Grotius|Obs\. P', 'HG'),
         (r'(?:Observations|Obs\w*\.?) (?:on|upon) Milton|Observations upon Milton', 'HM'), (r'Freeholder|Free-holder', 'F'),
         (r'Aristotle', 'O'), (r'Leviathan|Hob', 'HH')]


def tract_named(s):
    for rx, k in NAMED:
        if re.search(rx, s): return k
    return None


def page_rec(k, n):
    """The record(s) of page n in tract k: Patriarcha (edition units), or a page of the tracts."""
    if k == 'P':
        out = []
        for u in PA['units']:
            t = u['text']; starts = [(0, u['pages'][0]['printed'] if u.get('pages') else '')] + [(o, pr) for o, vol, scan, pr in u.get('pb', [])]
            for i, (o, pr) in enumerate(starts):
                e = starts[i + 1][0] if i + 1 < len(starts) else len(t)
                if pr == str(n): out.append(('P', u['id'], o, e))
        return out
    pre = {'A': 'A.', 'D': 'O.', 'O': 'O.', 'F': 'F.', 'HG': 'H.', 'HM': 'H.', 'HH': 'H.'}[k]
    pid = pre + str(n)
    return [('T', pid, 0, len(FP[pid]['body']))] if pid in FP else []


DEFAULT = {'C1': 'P', 'C2': 'D', 'C3': 'O', 'C4': 'HG'}


def refs():
    out = []; last = {}
    for u in OWN:
        div = u['div']
        t = u['text']
        events = []
        for m in re.finditer(r'(?:\b[Pp]age|\b[Pp]ag|\b[Pp])\.?\s*(\d{1,3})\b(?:[.,]?\s*(\d{1,3})\b)?', t): events.append((m.start(), 't', m))
        for i, n in enumerate(u.get('notes', [])):
            pt = PL[u['id']]['text']; at = PL[u['id']]['noteAt'][i]; at -= pt[:at].count('\n')
            nt = n['text']
            if re.search(r'Essay|Temple|Hist\.|Tacit|^\s*Id\.', nt): continue
            if re.search(r'\b(?:Lib|lib|Cap|cap|c|Anno)\.|§', nt) and not re.search(r'\b[Pp]\.\s*\d', nt): continue
            rx = r'(?:\b[Pp]age|\b[Pp]ag|\b[Pp])\.?\s*(\d{1,3})\b(?:[.,]?\s*(\d{1,3})\b)?' if re.search(r'\b[Pp](?:ag|age)?\.\s*\d', nt) else r'^\s*\w*\s*(\d{2,3})\b(?:[.,]?\s*(\d{1,3})\b)?'
            if re.match(r'\s*Id\.', nt): continue
            for m in re.finditer(rx, nt): events.append((at, 'n%d' % i, m))
        names = [(m.start(), k) for rx, k in NAMED for m in re.finditer(rx, t)]
        for pos, part, m in sorted(events, key=lambda x: x[0]):
            src = t if part == 't' else u['notes'][int(part[1:])]['text']
            ctx = src[max(0, m.start() - 60):m.end()] if part == 't' else src
            k = tract_named(ctx)
            if not k:
                prev = [kk for p0, kk in names if p0 < pos]
                k = prev[-1] if prev else last.get(div, DEFAULT[div])
            if re.search(r'Anderson|Petyt|Paris|Spelman|Lambert|Bedam|Treatise pag|Part 1', ctx): continue   # pages of other books
            n1 = int(m.group(1)); alt = None
            if not tract_named(ctx): alt = 'P' if k != 'P' else DEFAULT[div] if DEFAULT[div] != 'P' else 'D'
            if 257 <= n1 <= 312: k, alt = 'A', None              # only the Anarchy has these pages
            out.append({'unit': u['id'], 'part': part, 'pos': pos, 'raw': m.group(0), 'page': n1, 'page2': int(m.group(2)) if m.group(2) else None,
                        'tract': k, 'alt': alt, 'named': bool(tract_named(ctx))})
        if names: last[div] = sorted(names)[-1][1]
    return out


def seg_text(r):
    tgt, sid, a, b = r
    return (PU[sid]['text'][a:b] if tgt == 'P' else FP[sid]['body'] + ('\nMARGIN: ' + ' | '.join(FP[sid]['margin']) if FP[sid].get('margin') else ''))


if CMD == 'prep':
    for d in ('check', 'cite'):
        os.makedirs(os.path.join(D, d, 'in'), exist_ok=True); os.makedirs(os.path.join(D, d, 'out'), exist_ok=True)
    C = screen()
    # one candidate per (unit, part, span, target text): the longest
    best = {}
    for c in C:
        k = (c['unit'], c['part'], c['at'][0], c['tgt'])
        if k not in best or c['n'] > best[k]['n']: best[k] = c
    C = sorted(best.values(), key=lambda c: (list(U).index(c['unit']), c['part'], c['at'][0]))
    # a span matching both Patriarcha and a tract: both go to the reader
    spans = collections.defaultdict(set)
    for c in C: spans[(c['unit'], c['part'], c['at'][0] // 40)].add(c['tgt'])
    for i, c in enumerate(C):
        c['key'] = 's%03d' % i
        c['both'] = len(spans[(c['unit'], c['part'], c['at'][0] // 40)]) > 1
        c['keep'] = c['n'] >= 12 and not c['both']
    json.dump(C, open(os.path.join(D, 'candidates.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    todo = [c for c in C if not c['keep']]
    for bi in range(0, len(todo), 30):
        o = []
        for c in todo[bi:bi + 30]:
            t = dict(PARTS(U[c['unit']]))[c['part']]; a, b = c['at']
            st = PU[c['sid']]['text'] if c['tgt'] == 'P' else ftext(FP[c['sid']])
            where = ('Patriarcha (1680), %s, p. %s' % (c['sid'], pa_page(c['sid'], c['src'][0])[0])) if c['tgt'] == 'P' else \
                    ('%s (1679), p. %s' % (TRACT['D' if c['sid'].startswith('O.') and c['sid'][2:].isdigit() and int(c['sid'][2:]) >= 65 else c['sid'][0]], c['sid']))
            o.append('=============== ITEM %s | Tyrrell %s %s | %d matched words%s ===============' % (
                c['key'], c['unit'], 'text' if c['part'] == 't' else 'side-note', c['n'], ' | the same words also match the other Filmer text: see the neighbouring item' if c['both'] else ''))
            o.append('TYRRELL: ' + t[max(0, a - 500):a] + '[[' + t[a:b] + ']]' + t[b:b + 300])
            o.append('FILMER, %s: %s[[%s]]%s' % (where, st[max(0, c['src'][0] - 400):c['src'][0]], st[c['src'][0]:c['src'][1]], st[c['src'][1]:c['src'][1] + 300]))
            o.append('')
        open(os.path.join(D, 'check', 'in', 'k%02d.txt' % (bi // 30)), 'w', encoding='utf-8').write('\n'.join(o))
    # C: page references not covered by a candidate of the same unit on the page cited (or the next)
    R = refs(); items = []
    covered = collections.defaultdict(set)
    for c in C:
        if c['tgt'] == 'P':
            pg = pa_page(c['sid'], c['src'][0])[0]; covered[c['unit']].add(('P', pg))
        else: covered[c['unit']].add(('T', c['sid']))
    for r in R:
        cands = page_rec(r['tract'], r['page']) + (page_rec(r['alt'], r['page']) if r['alt'] else [])
        keys = {('P', str(r['page'])), ('P', str(r['page'] + 1))} | {('T', x[1]) for x in cands if x[0] == 'T'}
        if keys & covered[r['unit']]: r['covered'] = True; continue
        if not cands: r['nopage'] = True; continue
        r['cands'] = cands; items.append(r)
    for i, r in enumerate(items): r['key'] = 'f%03d' % i
    json.dump({'refs': R, 'items': items}, open(os.path.join(D, 'refs.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    BS = -(-len(items) // -(-len(items) // 12)) if items else 1      # batches of 12 items or fewer, of even size
    for bi in range(0, len(items), BS):
        o = []
        for r in items[bi:bi + BS]:
            t = U[r['unit']]['text']; pos = r['pos']
            ctx = t[max(0, pos - 900):pos] + ('[[' if r['part'] == 't' else '[[side-note: %s]] ' % U[r['unit']]['notes'][int(r['part'][1:])]['text']) + \
                  (t[pos:pos + len(r['raw'])] + ']]' + t[pos + len(r['raw']):pos + 600] if r['part'] == 't' else t[pos:pos + 600])
            o.append('=============== ITEM %s | Tyrrell %s %s | reference: %s ===============' % (r['key'], r['unit'], 'text' if r['part'] == 't' else 'side-note', r['raw']))
            o.append('TYRRELL: ' + ctx)
            for x in r['cands']:
                lab = ('PATRIARCHA (1680), p. %d, unit %s' % (r['page'], x[1])) if x[0] == 'P' else \
                      ('%s (1679), page %s' % (TRACT['D' if x[1].startswith('O.') and int(x[1][2:]) >= 65 else x[1][0]], x[1]))
                o.append('--- CANDIDATE %s:%s | %s ---\n%s' % (x[0], x[1], lab, seg_text(x)))
            o.append('')
        open(os.path.join(D, 'cite', 'in', 'c%02d.txt' % (bi // BS)), 'w', encoding='utf-8').write('\n'.join(o))
    print('S candidates', len(C), 'kept', sum(c['keep'] for c in C), 'to check', len(todo), 'batches', (len(todo) + 29) // 30,
          dict(collections.Counter(c['tgt'] for c in C)))
    print('page references', len(R), 'covered', sum(1 for r in R if r.get('covered')), 'no page', sum(1 for r in R if r.get('nopage')),
          'to read', len(items), 'batches', -(-len(items) // BS))
    sys.exit()

# ---------- divergences: where Tyrrell answers a passage of Filmer and the two answer the question differently ----------
#  divprep  one item per Tyrrell unit that quotes or cites Filmer: the unit (with its side-notes) and the Filmer passages it answers
#           (the candidates of the screen with four matched words or more, best first, at most four; and the pages cited that no
#           candidate covers), each cut to 3,500 characters around the words Tyrrell takes. Batches of 10 items for
#           LEAN_DIV_SCREEN_PROMPT_TYR.md (Claude Sonnet): <work>/filmer/div/in/dNN.txt -> out/dNN.json. The pairs the screen marks
#           diverges or partly go to Claude Opus (DIV_VERIFY_PROMPT_TYR.md) at the next stop.
def untag(s): return re.sub(r'<[^>]+>', '', s)


def cut(t, a, b, n=3500):
    if len(t) <= n: return t, 0
    s = max(0, min(a - 800, (a + b) // 2 - n // 2)); s = min(s, len(t) - n)
    return ('…' if s else '') + t[s:s + n] + ('…' if s + n < len(t) else ''), s


if CMD == 'divprep':
    os.makedirs(os.path.join(D, 'div', 'in'), exist_ok=True); os.makedirs(os.path.join(D, 'div', 'out'), exist_ok=True)
    C = json.load(open(os.path.join(D, 'candidates.json'), encoding='utf-8'))
    RF = json.load(open(os.path.join(D, 'refs.json'), encoding='utf-8'))
    by = collections.defaultdict(dict)
    for c in sorted(C, key=lambda c: -c['n']):
        k = '%s:%s' % (c['tgt'], c['sid'])
        if k not in by[c['unit']]: by[c['unit']][k] = (c['n'], c['tgt'], c['sid'], c['src'][0], c['src'][1], 'shared wording, %d words' % c['n'])
    for r in RF['items']:
        for x in r['cands']:
            k = '%s:%s' % (x[0], x[1])
            if k not in by[r['unit']]: by[r['unit']][k] = (0, x[0], x[1], x[2], x[3], 'Tyrrell cites p. %d' % r['page'])
    items = []
    for uid in [u['id'] for u in OWN]:
        if uid not in by: continue
        segs = sorted(by[uid].values(), key=lambda x: -x[0])[:4]
        items.append((uid, segs))
    meta = {}; out = []
    for bi in range(0, len(items), 10):
        o = []
        for uid, segs in items[bi:bi + 10]:
            u = U[uid]
            o.append('=============== ITEM %s ===============' % uid)
            o.append('TYRRELL %s: %s' % (uid, u['text']))
            for i, n in enumerate(u.get('notes', [])): o.append('[side-note %d] %s' % (i + 1, n['text']))
            for j, (n, tgt, sid, a, b, why) in enumerate(segs):
                key = '%s.%d' % (uid, j + 1)
                if tgt == 'P':
                    t = PU[sid]['text']; txt, s = cut(t, a, b); pg = pa_page(sid, a)[0]
                    lab = 'Filmer, Patriarcha (1680) %s (chapter %s, section %s), p. %s' % (sid, sid.split('.')[0], sid.split('.')[1] if '.' in sid else '', pg)
                    loc = 'Patriarcha %s' % sid
                else:
                    t = ftext(FP[sid]); txt, s = cut(t, a, b)
                    part = 'D' if sid.startswith('O.') and sid[2:].isdigit() and int(sid[2:]) >= 65 else sid[0]
                    lab = 'Filmer, %s (1679), p. %s' % (TRACT[part], sid.split('.')[1]); loc = '%s, p. %s' % (TRACT[part], sid.split('.')[1])
                meta[key] = {'unit': uid, 'tgt': tgt, 'sid': sid, 'label': lab, 'locus': loc}
                o.append('--- SEGMENT %s | %s | %s ---\n%s' % (key, lab, why, txt))
            o.append('')
        open(os.path.join(D, 'div', 'in', 'd%02d.txt' % (bi // 10)), 'w', encoding='utf-8').write('\n'.join(o))
        out.append(len('\n'.join(o)))
    json.dump(meta, open(os.path.join(D, 'div', 'pairs.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('div items', len(items), 'pairs', len(meta), 'batches', len(out), 'chars', out)
    sys.exit()

# ---------- divverify: the Claude Opus check of the pairs the screen marked diverges or partly ----------
#  One item per pair (its key, e.g. C1.9.1), grouped by Tyrrell unit: the unit and its side-notes once, then each Filmer segment
#  (cut to 3,500 characters around the words Tyrrell takes, as the screen saw it) with the screen's question and the two answers as
#  it stated them. Batches of about 14 pairs (70,000 characters or less) for DIV_VERIFY_PROMPT_TYR.md: <work>/filmer/divv/in/vNN.txt
#  -> out/vNN.json. divwrite (next stop) makes layers/divergences.json from the kept items.
def tract_of(sid):
    return TRACT['D' if sid.startswith('O.') and sid[2:].isdigit() and int(sid[2:]) >= 65 else sid[0]]


def next_page(sid):
    ids = [p['id'] for p in FT['pages']]; i = ids.index(sid)
    return ids[i + 1] if i + 1 < len(ids) and ids[i + 1].split('.')[0] == sid.split('.')[0] else None


if CMD == 'divverify':
    DV = os.path.join(D, 'divv'); os.makedirs(DV + '/in', exist_ok=True); os.makedirs(DV + '/out', exist_ok=True)
    for f in glob.glob(DV + '/in/*'): os.remove(f)
    META = json.load(open(os.path.join(D, 'div', 'pairs.json'), encoding='utf-8'))
    C = json.load(open(os.path.join(D, 'candidates.json'), encoding='utf-8'))
    RF = json.load(open(os.path.join(D, 'refs.json'), encoding='utf-8'))
    span = {}
    for c in sorted(C, key=lambda c: -c['n']): span.setdefault((c['unit'], c['tgt'], c['sid']), (c['src'][0], c['src'][1]))
    for r in RF['items']:
        for x in r['cands']: span.setdefault((r['unit'], x[0], x[1]), (x[2], x[3]))
    its = [i for f in sorted(glob.glob(os.path.join(D, 'div', 'out', 'd*.json'))) for i in json.load(open(f, encoding='utf-8')).get('items', [])]
    groups = []
    for it in its:
        ps = [p for p in it.get('pairs', []) if p.get('same_question') and p.get('relation') in ('diverges', 'partly') and p.get('key') in META]
        if ps: groups.append((it['unit'], it.get('question', ''), ps))
    order = {u['id']: i for i, u in enumerate(T)}; groups.sort(key=lambda g: order[g[0]])
    def block(uid, q, ps):
        u = U[uid]; o = ['=============== UNIT %s ===============' % uid, 'TYRRELL %s: %s' % (uid, u['text'])]
        for i, n in enumerate(u.get('notes', [])): o.append('[side-note %d] %s' % (i + 1, n['text']))
        for p in ps:
            m = META[p['key']]; a, b = span.get((uid, m['tgt'], m['sid']), (0, 0))
            t = PU[m['sid']]['text'] if m['tgt'] == 'P' else ftext(FP[m['sid']]) + ('\n[next page] ' + ftext(FP[nx]) if (nx := next_page(m['sid'])) else '')
            txt, _ = cut(t, a, b, 3500 if m['tgt'] == 'P' else 6000)
            o.append('--- ITEM %s | SOURCE %s | %s ---' % (p['key'], m['locus'], m['label']))
            o.append('SCREEN (Claude Sonnet, to be checked): question: %s | relation: %s | Filmer: %s | Tyrrell: %s' % (
                q, p.get('relation'), p.get('filmer_answer', ''), p.get('tyrrell_answer', '')))
            o.append('SOURCE TEXT: ' + untag(txt))
        o.append('')
        return '\n'.join(o)
    batches = [[]]; size = 0
    for g in groups:
        b = block(*g)
        if batches[-1] and (sum(len(x[2]) for x in batches[-1]) + len(g[2]) > 14 or size + len(b) > 70000): batches.append([]); size = 0
        batches[-1].append(g); size += len(b)
    for k, bt in enumerate(batches):
        open(os.path.join(DV, 'in', 'v%02d.txt' % k), 'w', encoding='utf-8').write('\n'.join(block(*g) for g in bt))
    print('pairs', sum(len(g[2]) for g in groups), 'units', len(groups), 'batches', len(batches),
          [(sum(len(g[2]) for g in bt), sum(len(block(*g)) for g in bt)) for bt in batches])
    sys.exit()


# ---------- divwrite: the divergences Claude Opus kept -> passes/divergences-<text>.json (the converter makes the layer) ----------
#  Each kept item: Tyrrell's passage and Filmer's, placed by tools/transcription/merge_find.py (the passage must stand in the unit,
#  the source passage in the Filmer text the pair names); an item whose passages are not found is listed and left out.
if CMD == 'divwrite':
    DATE = sys.argv[3]
    META = json.load(open(os.path.join(D, 'div', 'pairs.json'), encoding='utf-8'))
    V = [v for f in sorted(glob.glob(os.path.join(D, 'divv', 'out', 'v*.json'))) for v in json.load(open(f, encoding='utf-8')).get('items', [])]
    out = {'P': [], 'T': []}; st = collections.Counter()
    for v in V:
        if v.get('verdict') != 'keep': st['rejected'] += 1; continue
        m = META.get(v['id'])
        if not m: st['unknown id'] += 1; print('unknown', v['id']); continue
        uid = m['unit']; u = U[uid]
        a = find(u['text'], v.get('tyrrell_passage', ''))
        passage = u['text'][a[0]:a[1]] if a else None
        if not a:
            for k, n in enumerate(u.get('notes', [])):
                a = find(n['text'], v.get('tyrrell_passage', ''))
                if a: passage = n['text'][a[0]:a[1]]; break
        if m['tgt'] == 'P': src = PU[m['sid']]['text']
        else:
            nx = next_page(m['sid']); src = untag(ftext(FP[m['sid']]) + (' ' + ftext(FP[nx]) if nx else ''))
        b = find(src, v.get('source_passage', ''))
        if not passage or not b: st['passage not found'] += 1; print('not found', v['id'], bool(passage), bool(b)); continue
        if m['tgt'] == 'P':
            loc, sid, fam = 'Patriarcha, %s' % m['sid'], 'PAT.' + m['sid'], 'F'
            links = [['Patriarcha %s' % m['sid'], '?ed=filmer-patriarcha-1680#%s' % m['sid']]]
        else:
            p0 = FP[m['sid']]
            loc, sid, fam = '%s, p. %s' % (tract_of(m['sid']), p0['page']), 'FT.' + m['sid'], 'T'
            links = [['archive.org, 1679', p0['url']]] if p0.get('url') else []
        sev = int(v.get('severity') or 1); rel = v.get('relation') if v.get('relation') in ('diverges', 'partly') else 'partly'
        out[m['tgt']].append({'unit': uid, 'text': 'filmer-patriarcha-1680' if m['tgt'] == 'P' else 'filmer-tracts-1679', 'locus': loc,
                              'sourceId': sid, 'relation': rel, 'severity': max(1, min(3, sev)), 'question': (v.get('question') or '').strip(),
                              'comment': (v.get('comment') or '').strip(), 'passage': passage, 'sourcePassage': src[b[0]:b[1]],
                              'confidence': round(min(0.95, max(0.3, float(v.get('confidence', 0.6)))), 2), 'family': fam, 'links': links})
        st['kept ' + rel] += 1
    print(dict(st), {k: len(x) for k, x in out.items()})
    if '--write' in sys.argv:
        order = {u['id']: i for i, u in enumerate(T)}
        for tgt, to, what in (('P', 'filmer-patriarcha-1680', "Filmer, Patriarcha (London 1680), the collection's edition"),
                              ('T', 'filmer-tracts-1679', 'Filmer, political tracts (London 1679; texts/filmer-tracts-1679)')):
            items = sorted(out[tgt], key=lambda d: (order[d['unit']], -d['severity']))
            P = {'format': 'nle-pass/1', 'edition': ED, 'text': to, 'date': DATE,
                 'source': '%s: every Tyrrell unit that quotes or cites it, screened by Claude Sonnet, kept or rejected by Claude Opus' % what,
                 'items': items}
            json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-%s.json' % to), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('written')
    sys.exit()


# ---------- write: the rows against Filmer ----------
#  S rows kept by script (12 matched words or more, not matching both texts): label quotation where the matched words are four
#  fifths of the span or more, close paraphrase otherwise; the rest read by Claude Sonnet (K: keep or drop, with label and
#  confidence; LEAN_CHECK_PROMPT_TYR.md). C rows: the page references read by Claude Sonnet (LEAN_CITE_PROMPT_TYR_FILMER.md), the
#  passages placed by tools/transcription/merge_find.py. Ids 4000 + n (Patriarcha), 5000 + n (the tracts; Grotius and Pufendorf
#  have 1000 and 2000, tyr_cite.py). LEFT: references left out (the coordinator's decision, 2026-12-30).
# a candidate the reader passed over, read by the editor (2026-12-30)
EDITOR_K = {'s243': {'key': 's243', 'verdict': 'keep', 'label': 'quotation', 'confidence': 0.9,
                     'reason': 'The words stand in italics on p. 282 of the Anarchy, where Filmer quotes Hunton; Tyrrell has them in the same passage. Read by the editor (the reader passed over this item).'}}
LEFT = {'f006': 'Tyrrell cites p. 60 of a Filmer tract; none of the candidate pages holds the point (docs/OPEN_PROBLEMS.md).'}
FIL = ('filmer-patriarcha-1680', 'Filmer, Patriarcha (London 1680)', 'F', 4000)
FTR = ('filmer-tracts-1679', 'Filmer, political tracts (London 1679)', 'T', 5000)



def src_rec(tgt, sid, a, b):
    """locus, toUnit, source passage, links of a stretch of Filmer."""
    if tgt == 'P':
        return sid, sid, PU[sid]['text'][a:b], []
    st = ftext(FP[sid]); p = FP[sid]
    return '%s, p. %s' % (tract_of(sid), p['page']), None, untag(st[a:b]).replace(' || ', ' | '), [['archive.org, 1679', p['url']]] if p.get('url') else []


if CMD == 'write':
    DATE = sys.argv[3]
    C = json.load(open(os.path.join(D, 'candidates.json'), encoding='utf-8'))
    K = {v['key']: v for f in sorted(glob.glob(os.path.join(D, 'check', 'out', 'k*.json'))) for v in json.load(open(f, encoding='utf-8')).get('items', [])}
    K = {**EDITOR_K, **K}
    RF = json.load(open(os.path.join(D, 'refs.json'), encoding='utf-8')); RI = {r['key']: r for r in RF['items']}
    V = [v for f in sorted(glob.glob(os.path.join(D, 'cite', 'out', 'c*.json'))) for v in json.load(open(f, encoding='utf-8')).get('items', [])]
    order = {u['id']: i for i, u in enumerate(T)}
    rows = {'P': [], 'T': []}; st = collections.Counter()
    for c in C:
        t = dict(PARTS(U[c['unit']]))[c['part']]
        # the screen ran before the readings of the page images: the span is placed again by its words, nearest to where it stood
        cands = [m.start() for m in re.finditer(re.escape(c['passage']), t)]
        if cands: a = min(cands, key=lambda x: abs(x - c['at'][0])); b = a + len(c['passage'])
        else:
            f = find(t, c['passage'])
            if not f:
                # by its first and last 20 letters, near where it stood (a reading changed letters inside it)
                h, k = c['passage'][:20], c['passage'][-20:]; lo = max(0, c['at'][0] - 400)
                a0 = t.find(h, lo, c['at'][0] + 400); b0 = t.find(k, a0, c['at'][1] + 420) if a0 >= 0 else -1
                if a0 >= 0 and b0 >= 0 and abs(b0 + 20 - a0 - len(c['passage'])) <= 20: f = [a0, b0 + 20]
            if not f: st['S span not found'] += 1; print('span not found', c['key']); continue
            a, b = f[0], f[1]; st['S span placed fuzzily'] += 1
        nw = len(toks(t[a:b]))
        if c['keep']:
            lab = 'quotation' if c['n'] >= 0.8 * nw else 'close paraphrase'; conf = 0.9; review = None
            reason = "%d words of Filmer's %s in runs of four or more (%d words in Tyrrell's span); kept by the screen." % (
                c['n'], 'Patriarcha' if c['tgt'] == 'P' else tract_of(c['sid']), nw)
            st['S kept by script'] += 1
        else:
            v = K.get(c['key'])
            if not v: st['S not read'] += 1; continue
            if v.get('verdict') != 'keep': st['S dropped by the reader'] += 1; continue
            lab = v.get('label') if v.get('label') in ('quotation', 'close paraphrase', 'loose paraphrase') else 'loose paraphrase'
            conf = round(min(0.95, max(0.5, float(v.get('confidence', 0.7)))), 2)
            reason = "%d words of Filmer's %s in runs of four or more." % (c['n'], 'Patriarcha' if c['tgt'] == 'P' else tract_of(c['sid']))
            review = {'step': 'K', 'verdict': 'keep', 'confidence': conf, 'reason': (v.get('reason') or '').strip(), 'date': DATE}
            st['S kept by the reader'] += 1
        loc, to, src, links = src_rec(c['tgt'], c['sid'], c['src'][0], c['src'][1])
        fam = FIL if c['tgt'] == 'P' else FTR
        r = {'unit': c['unit'], 'at': [[c['part'], a, b]], 'family': fam[2], 'work': fam[1], 'locus': loc, 'page': '',
             'inNote': c['part'] != 't', 'label': lab, 'confidence': conf, 'status': 'match', 'step': 'S', 'passage': t[a:b],
             'source': src, 'reason': reason, 'links': links}
        if review: r['review'] = review
        if to: r['toUnit'] = to
        rows[c['tgt']].append(r)
    for v in V:
        r0 = RI.get(v.get('key'))
        if not r0: st['C unknown key'] += 1; continue
        if v['key'] in LEFT: st['C left out'] += 1; continue
        if v.get('verdict') != 'row': st['C none'] += 1; continue
        tgt, sid = v['cand'].split(':', 1)
        x = next((x for x in r0['cands'] if x[0] == tgt and x[1] == sid), None)
        if not x: st['C candidate unknown'] += 1; print('unknown candidate', v['key'], v['cand']); continue
        t = dict(PARTS(U[r0['unit']]))[r0['part']]
        a = find(t, v.get('tyrrell_passage', '')) or ([0, len(t)] if r0['part'] != 't' else None)
        full = PU[sid]['text'] if tgt == 'P' else ftext(FP[sid])
        b = find(full, v.get('source_passage', ''))
        if b: loc, to, src, links = src_rec(tgt, sid, b[0], b[1])
        elif tgt == 'T':
            # the reader quotes the page without its italics
            b = find(untag(full), v.get('source_passage', ''))
            if b: loc, to, src, links = src_rec(tgt, sid, 0, 0)[0], None, untag(full)[b[0]:b[1]].replace(' || ', ' | '), src_rec(tgt, sid, 0, 0)[3]
        if not a or not b: st['C passage not found'] += 1; print('not found', v['key'], bool(a), bool(b)); continue
        lab = (v.get('label') or 'citation').lower()
        lab = lab if lab in ('quotation', 'close paraphrase', 'loose paraphrase', 'citation', 'open disagreement', 'shared argument') else 'citation'
        conf = round(min(0.95, max(0.3, float(v.get('confidence', 0.6)))), 2)
        fam = FIL if tgt == 'P' else FTR
        r = {'unit': r0['unit'], 'at': [[r0['part'], a[0], a[1]]], 'family': fam[2], 'work': fam[1], 'locus': loc, 'page': '',
             'inNote': r0['part'] != 't', 'label': lab, 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': 'C',
             'passage': t[a[0]:a[1]], 'source': src, 'reason': (v.get('reason') or '').strip(), 'links': links, 'citation': r0['raw']}
        if to: r['toUnit'] = to
        rows[tgt].append(r); st['C row'] += 1
    print(dict(st), {k: len(v) for k, v in rows.items()})
    if '--write' in sys.argv:
        for tgt, (to, work, fam, base) in (('P', FIL), ('T', FTR)):
            rs = sorted(rows[tgt], key=lambda r: (order[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
            what = 'Patriarcha, read against the edition of 1680 (filmer-patriarcha-1680), whose pages he cites' if tgt == 'P' else \
                   'other tracts (the Free-holders Grand Inquest, the Observations upon Aristotle, the Directions for Obedience, the Observations on Hobbes, Milton and Grotius, the Anarchy), read against the collected volume of 1679 (texts/filmer-tracts-1679), whose pages he cites'
            P = {'format': 'nle-pass/1', 'edition': ED, 'text': to, 'date': DATE,
                 'table': {'pass': 'editions/%s/passes/%s.json' % (ED, to),
                           'steps': {'S': 'Shared wording: content-word 4-grams, then word alignment; runs of four words or more, runs closer than 12 words one row '
                                          '(tools/transcription/tyr_filmer.py). A row of 12 matched words or more is kept by the screen; label quotation where '
                                          'the matched words are four fifths of the span or more, close paraphrase otherwise.',
                                     'K': 'Read by Claude Sonnet: the rows of fewer than 12 matched words, and the spans that match both Patriarcha and a '
                                          'tract: keep or drop (LEAN_CHECK_PROMPT_TYR.md).',
                                     'C': 'Tyrrell\'s references to a page of Filmer that no row of the screen covers, each read against the page cited by '
                                          'Claude Sonnet (LEAN_CITE_PROMPT_TYR_FILMER.md).'},
                           'description': "Tyrrell's quotations of Filmer's %s. Tyrrell answers Filmer passage by passage, naming \u201cthe Author\u201d. "
                                          "status match: confidence >= 0.5." % what,
                           'sourceLabel': 'source (Filmer)'},
                 'rows': [dict({'id': base + i}, **r) for i, r in enumerate(rs)]}
            json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', to + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('written')
    sys.exit()
