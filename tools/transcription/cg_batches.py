# cg_batches.py build | unsure | cost: the reader round of the citation graph (tools/transcription/CG_CHECK_PROMPT_FULL.md).
#  - build: every resolved reference of the 68 editions (work/cite_graph/<edition>.json) that no row of the reuse tables (HEAD) already
#    covers: a row of the same citing unit on the same table whose target unit (toUnit, or the locus for a source text) is one of the
#    citation's, or a row of label "citation" of the same unit on the cited place. Left out too: the citations read in the round
#    between editions (read_editions/, cg_round2.py), and the citations of an annotator's note that is not in the collection (they
#    point at no row). One item: the citing words with their context (for a note, the sentence of the text that calls it), the
#    cited unit(s) of the target, the units next to it (for "nearby"), and for an edition with a layer of variants, the passages of
#    the unit a later printing added, where the citing work is older. Batches of about 30 items (no more than 110,000 characters) in
#    work/cite_graph/read/in/rNNN.txt and .json, for Claude Sonnet; a random third of the items again (seed 1), for Claude Opus, in
#    oNNN (the round between editions had a tenth). Jobs file: work/open_problems/readers/cg_round1.json. --editions-only: only the citations of editions (a cheaper round),
#    in work/cite_graph/read_editions/ and work/open_problems/readers/cg_round1_editions.json.
#  - sample: a sample of the full plan as build wrote it: up to 50 items a cited work, drawn at random (seed 1), with the keys of the
#    full plan; Claude Opus reads a random third of them again. In work/cite_graph/read_sample/ (rNNN, oNNN); jobs file
#    work/open_problems/readers/cg_round1_sample.json. Once read, a later build leaves these items out.
#  - unsure [--sample]: after the Sonnet outputs (read/out/rNNN.json, or read_sample/out), the items Claude Sonnet called unsure and
#    that are not in the third Claude Opus read already, for Claude Opus, in uNNN; jobs file
#    work/open_problems/readers/cg_round1_unsure.json (cg_round1_sample_unsure.json).
#  - cost: the estimate (prices of tools/agent_cost.py; a past lean reader: 16 items, 106,000 characters, $0.24 with Claude Sonnet).
import os, sys, re, json, glob, random, subprocess, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
import cg_sources as SRC, cg_targets as TG
OUT = os.path.join(WORK, 'cite_graph')
R = os.path.join(OUT, 'read')
JOBS = os.path.join(WORK, 'open_problems', 'readers')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'CG_CHECK_PROMPT_FULL.md')   # the round between editions was read with CG_CHECK_PROMPT.md
PER, MAXCH = 30, 110000
OPUS_SHARE = 1 / 3   # Claude Opus reads again a random third of the items (seed 1), and later every item Claude Sonnet calls unsure
SAMPLE_N = 50       # mode sample: up to 50 items a cited work
UNSURE_RATE = {'high': {'note': 105 / 228, 'text': 16 / 243}, 'low': {'note': 8 / 129, 'text': 8 / 129}}
# unsure rates for the estimate: high, those of Claude Sonnet in the round between editions, which had no calling sentence for a note;
# low, that of Claude Opus in its round 2, which had it
PER_CHAR_SONNET = 0.24 / 106000   # dollars a character of batch, a lean reader of Claude Sonnet; Claude Opus twice that

def git_json(path):
    r = subprocess.run(['git', 'show', 'HEAD:' + path], cwd=ROOT, capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None
CAT = git_json('catalogue.json')
EDS = {e['id']: e for e in CAT['editions']}
TABLES = {(t['from'], t['to']): t['path'] for t in CAT['reuse']}
TGT = set(EDS) | (TG.EDITIONS & set(TG.BUILDING))   # target editions: the catalogue's, and those of wave 1 being built (working tree)
_rows = {}
def rows(frm, to):
    k = (frm, to)
    if k not in _rows:
        d = git_json(TABLES[k]) if k in TABLES else None
        wt = os.path.join(ROOT, 'reuse', '%s__%s.json' % k)
        if d is None and to in TG.BUILDING and os.path.exists(wt): d = json.load(open(wt))   # a table to an edition being built
        _rows[k] = [r for r in (d or {}).get('rows', []) if r.get('status') != 'rejected']
    return _rows[k]
def row_place(r, to):
    if to in TGT: return r.get('toUnit') or r.get('locus')
    w = (r.get('work') or '').split(', ', 1)
    loc = r.get('locus') or ''
    if to in ('cicero-latin', 'seneca-latin') and len(w) > 1: return re.sub(r'\s+\d+$', '', w[1]) + ' ' + loc if not re.search(r'\d$', w[1]) else w[1] + ' ' + loc
    if to == 'tacitus-latin' and len(w) > 1: return w[1] + ' ' + loc   # "Tacitus, Germania", "7": the unit "Germania 7"
    if to == 'caesar-latin' and len(w) > 1:   # "6.23", "23" or "6 23" of book VI: the unit "De bello Gallico 6 23"
        n = re.sub(r'[.\s]+', ' ', loc).strip()
        return 'De bello Gallico ' + (n if ' ' in n else '6 ' + n)
    return loc
def covered(ed, c):
    T = c['target']; to = T['id']
    places = set(T.get('units') or [])
    rs = [r for r in rows(ed, to) if r.get('unit') == c['unit']]
    for r in rs:
        p = row_place(r, to)
        if p in places: return 'a row of the reuse table (%s, %s) on the place' % (r.get('label'), r.get('id'))
        if r.get('label') == 'citation' and any(p and (p.startswith(x) or x.startswith(p)) for x in places): return 'a citation row (%s)' % r.get('id')
    return None

# ---- the words
def ptext(ed, unit, part):
    U = TG.units(ed) if ed in EDS else {}
    u = U.get(unit)
    if not u: return ''
    return u.get('text', '') if part == 't' else u['notes'][int(part[1:])]['text']
def cap(t, n): return t if len(t) <= n else t[:n] + ' [... cut]'
def unit_text(tid, uid, n):
    if tid in TGT:
        u = TG.units(tid).get(uid) or {}
        t = u.get('text', '')
        notes = ' | '.join('(%s) %s' % (x.get('mark', ''), x.get('text', '')) for x in u.get('notes', []))
        return cap(t, n) + ('\n[notes of the unit] ' + cap(notes, n // 3) if notes else '')
    t = SRC.passage(tid, uid)
    ns = SRC.notes_of(tid, uid) if tid in SRC.TRANS else []
    return cap(t, n) + ('\n[notes on its pages] ' + cap(' | '.join(ns), n // 3) if ns else '')
def order(tid):
    if tid in TGT: return list(TG.units(tid))
    SRC.load(tid); return SRC.ORDER.get(tid, [])
def neighbours(tid, uids):
    o = order(tid); idx = {k: i for i, k in enumerate(o)}
    out = []
    for u in (uids[0], uids[-1]):
        i = idx.get(u)
        if i is None: continue
        for j in (i - 1, i + 1):
            if 0 <= j < len(o) and o[j] not in uids and o[j] not in out: out.append(o[j])
    return out
TITLE = {}
def title(tid):
    if tid not in TITLE:
        e = EDS.get(tid) or next((t for t in CAT['texts'] if t['id'] == tid), {})
        if not e and tid in TG.BUILDING: e = json.load(open(os.path.join(ROOT, 'editions', tid, 'edition.json')))
        TITLE[tid] = '%s, %s (%s)' % (e.get('author', ''), e.get('title', ''), e.get('date', ''))
    return TITLE[tid]

# ---- printings: the variants layers of the target editions
PRINT = {'pufendorf-de-jure-naturae-1688': ('layers/additions-1684.json', 1684, 'added in the second edition (Frankfurt 1684), not in Lund 1672'),
         'vattel-1773': ('layers/changes-1773.json', 1773, 'changed or added between the first edition (1758) and 1773'),
         'hutcheson-inquiry-1726': ('layers/editions.json', 1726, 'a reading of another edition of Hutcheson\'s lifetime (1725, 1729, 1738)'),
         'kames-criticism-1785': ('layers/editions.json', 1763, 'a reading of the first edition (1762) or a later one')}
_layer = {}
def variants(tid, uid):
    if tid not in PRINT: return []
    if tid not in _layer:
        d = git_json('editions/%s/%s' % (tid, PRINT[tid][0])) or {'items': []}
        L = collections.defaultdict(list)
        for it in d['items']: L[it['unit']].append(it)
        _layer[tid] = L
    return _layer[tid].get(uid, [])
def printing(c, ed):
    T = c['target']; tid = T['id']
    if tid not in PRINT: return None
    its = [it for u in T['units'] for it in variants(tid, u)]
    if not its: return None
    date = int(re.match(r'\d+', str(EDS[ed].get('first') or EDS[ed].get('date'))).group(0))
    f, year, what = PRINT[tid]
    if tid == 'pufendorf-de-jure-naturae-1688':
        when = 'the citing work (%d) is older than 1684: it read Lund 1672, without these passages' % date if date < 1684 else 'the citing work (%d) could read 1672, 1684 or 1688' % date
    elif tid == 'vattel-1773':
        when = 'the citing work (%d) is older than 1773: it read 1758' % date if date < 1773 else 'the citing work (%d) could read 1758 or 1773' % date
    else:
        when = 'the citing work is of %d' % date
    return {'layer': f, 'items': len(its), 'what': what, 'when': when, 'passages': [it.get('passage', '')[:200] for it in its[:4]]}

R1E = os.path.join(OUT, 'read_editions')   # the round between editions (round 1 and round 2, cg_round2.py)
RS = os.path.join(OUT, 'read_sample')      # the sample of the full plan (mode sample)
def outputs(folder, prefix='r'):
    V = {}
    for f in sorted(glob.glob(os.path.join(folder, 'out', prefix + '*.json'))):
        d = json.load(open(f))
        for v in (d.get('items', []) if isinstance(d, dict) else d): V[v.get('key')] = v
    return V
def read_before():
    """The citations already read: those of the round between editions, and those of the sample that have a reading. Their spans by
    (edition, unit, part), each with the targets it was read against (that of round 1, and that of round 2 where the fixes changed
    the place)."""
    sp = os.path.join(R1E, 'state.json')
    st = json.load(open(sp)) if os.path.exists(sp) else {}
    rb = collections.defaultdict(list)
    for folder in (R1E, RS):
        done = outputs(folder)
        for f in sorted(glob.glob(os.path.join(folder, 'in', 'r*.json'))):
            for m in json.load(open(f)):
                if m['key'] not in done: continue
                tg = {m['target'], (st.get(m['key']) or {}).get('now', {}).get('target') if folder == R1E else None} - {None}
                rb[(m['edition'], m['unit'], m['part'])].append((m['at'], tg))
    return rb
def was_read(rb, ed, c):
    a, e = c['at']
    return any(a < e0 and a0 < e and c['target']['id'] in tg for (a0, e0), tg in rb.get((ed, c['unit'], c['part']), []))

def items(editions_only=False, skip_read=True):
    out, st = [], collections.Counter()
    rb = read_before() if skip_read else {}
    for ed in sorted(EDS):
        p = os.path.join(OUT, ed + '.json')
        if not os.path.exists(p): continue
        for c in json.load(open(p))['citations']:
            T = c.get('target') or {}
            if c['kind'] != 'reference' or T.get('status') != 'resolved': continue
            if editions_only and T['id'] not in TGT: continue
            cv = covered(ed, c)
            if cv: st['covered: ' + cv.split(' (')[0]] += 1; continue
            if was_read(rb, ed, c): st['read in the round between editions'] += 1; continue
            A = c.get('annotation')
            if A and not A.get('in'): st["a citation of an annotator's note not in the collection (no row)"] += 1; continue
            if T.get('scope') in ('question', 'title') : st['to read: ' + T['scope']] += 1
            st['to read'] += 1
            out.append((ed, c))
    return out, st

# ---- the citing sentence: for a note, the sentence of the text that calls it (CG_CHECK_PROMPT_FULL.md, CG_CHECK_PROMPT_R2.md)
CALL = re.compile(r'\(\s*\*+\s*\)|\(\s*[a-z]\s*\)|\(\s*\d{1,2}\s*\)|\[\s*\*+\s*\]|\[\s*[a-z]\s*\]|(?<=[^\s(\[])\*+'
                  r'|(?<=\s)\*+\)?(?=[\s,.;:]|$)|\*+\)|[†‡]+|\|\||[¹²³⁴⁵⁶⁷⁸⁹⁰]+')   # "(a)", "(1)", "word*", " * ", "*)", "†", "||", "¹"
BOUND = re.compile(r'(?<=[.!?;])\s+(?=[A-ZÀ-ÝÆŒ«“"(\[])')
SUP = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789')
def norm_mark(s): return re.sub(r'[\s()\[\]]', '', s or '').translate(SUP)
def call_pos(u, i):
    t = u.get('text', ''); notes = u.get('notes', []); n = notes[i]
    lm = re.match(r'([^\]]{3,80})\]', n.get('text', ''))
    if lm:   # a lemma: "Quod pluribus visum id valere] ..."
        w = re.sub(r'\s+', ' ', lm.group(1)).strip()
        p = t.find(w)
        if p < 0 and len(w) > 12: p = t.find(w[:12])
        if p >= 0: return p, 'by its lemma'
    foot = [j for j, x in enumerate(notes) if x.get('mark', '') not in ('marg.', 'marg')]
    if i not in foot: return None, ''
    calls = list(CALL.finditer(t))
    mk = norm_mark(n.get('mark'))
    if mk and mk not in ('*',):
        same = [c for c in calls if norm_mark(c.group(0)) == mk]
        k = [j for j in foot if norm_mark(notes[j].get('mark')) == mk].index(i)
        if k < len(same): return same[k].start(), 'by its mark'
    if calls and len(calls) == len(foot): return calls[foot.index(i)].start(), 'by the order of the calls'
    if mk == '*':
        same = [c for c in calls if norm_mark(c.group(0)).startswith('*')]
        k = [j for j in foot if norm_mark(notes[j].get('mark')) == '*'].index(i)
        if k < len(same): return same[k].start(), 'by its mark'
    return None, ''
def sentence(t, pos):
    starts = [0] + [m.end() for m in BOUND.finditer(t)]
    a = max([s for s in starts if s <= pos] or [0])
    prev = max([s for s in starts if s < a] or [0]) if a > 0 else 0
    if a - prev < 400: a = prev   # and the sentence before, if short
    nxt = min([s for s in starts if s > pos] or [len(t)])
    a = max(a, pos - 900); nxt = min(nxt, pos + 500)
    return t[a:pos] + '{{CALL}}' + t[pos:nxt]
def citing_block(ed, c, before=700):
    U = TG.units(ed); u = U[c['unit']]
    a, e = c['at']
    if c['part'] == 't':
        t = u.get('text', '')
        return ['CITING TEXT (the citation in [[ ]]; the paragraph before it):', t[max(0, a - before):a] + '[[' + t[a:e] + ']]' + t[e:e + 300]]
    i = int(c['part'][1:]); n = u['notes'][i]; nt = n['text']
    o = ['THE NOTE (mark "%s"; the citation in [[ ]]):' % n.get('mark', ''), nt[max(0, a - 900):a] + '[[' + nt[a:e] + ']]' + nt[e:e + 400]]
    pos, how = call_pos(u, i)
    if pos is not None:
        o += ['THE SENTENCE THAT CALLS THE NOTE (the call found %s, at {{CALL}}):' % how, sentence(u.get('text', ''), pos)]
    else:
        o += ['THE NOTE\'S CALL IS NOT FOUND IN THE TEXT. THE TEXT OF THE UNIT %s:' % c['unit'], cap(u.get('text', ''), 2500)]
    return o

def annot_block(c):
    A = c.get('annotation')
    if not A: return []
    o = ['THE CITATION IS OF AN ANNOTATOR\'S NOTE ON THE PLACE: %s (%s; the words: "%s")' % (', '.join(A['by']), A.get('how'), A.get('words', ''))]
    tx = A.get('in')
    if tx in SRC.TRANS and A.get('locus'):
        ns = SRC.notes_of(tx, A['locus'])
        if A.get('note'):
            first = [x for x in ns if re.match(r'\(\s*%s\s*\)' % re.escape(str(A['note'])), x)]
            ns = first + [x for x in ns if x not in first]
        o.append('--- THE NOTES OF %s ON THE PAGES OF %s ---\n%s' % (title(tx), A['locus'], cap(' | '.join(ns), 4000)))
    elif tx == 'carmichael-supplementa-1724':
        CU = TG.units(tx)
        ids = [x for x in (c['target'].get('units') or []) if x in CU][:6]
        ns = ['(%s %s) %s' % (x, n.get('mark', ''), n.get('text', '')) for x in ids for n in CU[x].get('notes', [])]
        o.append('--- CARMICHAEL\'S NOTES ON DE OFFICIO %s (carmichael-supplementa-1724) ---\n%s' % (', '.join(ids), cap(' | '.join(ns), 4000) if ns else '(no notes on these units)'))
    return o

def item_text(k, ed, c):
    T = c['target']; tid = T['id']; units = T['units']
    e0 = EDS[ed]
    o = ['=============== ITEM %s ===============' % k,
         'CITING WORK: %s, %s (%s), unit %s, %s' % (e0.get('author', ''), e0.get('title', ''), e0.get('first') or e0.get('date'), c['unit'], c['where']),
         'CITATION: %s   (read as: %s, %s, %s)' % (c['raw'].strip(), c['author'], c.get('work') or '', c.get('locus') or c.get('law', {}).get('rubric', '')),
         *citing_block(ed, c),
         'CITED WORK: %s' % title(tid),
         'HOW THE PLACE WAS FOUND: %s%s' % ({'unit': 'the unit the citation names', 'chapter': 'the citation names a chapter: its units, each cut', 'letter': 'the letter the citation names', 'question': 'a question of the Summa: the body of its articles', 'title': 'a title of the Corpus iuris: its first law', 'page': 'the units on the printed page the citation names'}.get(T.get('scope'), T.get('scope')),
                                            ('; ' + T['note']) if T.get('note') else '')]
    if c.get('corrected'): o.append('THE PLACE WAS CORRECTED: %s' % c['corrected'])
    n_each = 3500 if T.get('scope') in ('unit', 'letter', 'page', 'title') and len(units) <= 2 else 900
    for u in units[:10]:
        o.append('--- CITED UNIT %s ---\n%s' % (u, unit_text(tid, u, n_each)))
    if len(units) > 10: o.append('[%d more units of the chapter not shown: %s]' % (len(units) - 10, ', '.join(units[10:])))
    for u in neighbours(tid, units[:10])[:4]:
        o.append('--- NEXT TO IT: %s (the start) ---\n%s' % (u, unit_text(tid, u, 400)))
    o += annot_block(c)
    pr = printing(c, ed)
    if pr:
        o.append('--- PRINTINGS: %d passages of the cited unit(s) are %s; %s. Some of them: %s' % (pr['items'], pr['what'], pr['when'], ' | '.join(pr['passages'])))
    return '\n'.join(o) + '\n', pr
def wrap(s): return '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in s.split('\n'))

def write_batches(its, prefix, start=0):
    names, cur, size, b = [], [], 0, start
    def flush():
        nonlocal cur, size, b
        if not cur: return
        name = '%s%03d' % (prefix, b)
        open(os.path.join(R, 'in', name + '.txt'), 'w').write(wrap(''.join(x[0] for x in cur)))
        json.dump([x[1] for x in cur], open(os.path.join(R, 'in', name + '.json'), 'w'), ensure_ascii=False, indent=0)
        names.append((name, size)); cur, size = [], 0; b += 1
    for txt, meta in its:
        if cur and (len(cur) >= PER or size + len(txt) > MAXCH): flush()
        cur.append((txt, meta)); size += len(txt)
    flush()
    return names
def job(name, model):
    return {'task': 'CG-R1%s-%s' % ({'read_editions': 'E', 'read_sample': 'S'}.get(os.path.basename(R), ''), name), 'model': model,
            'prompt': 'Read %s and follow it. Your batch: input %s, output %s.' % (PROMPT, os.path.join(R, 'in', name + '.txt'), os.path.join(R, 'out', name + '.json'))}

def build(editions_only=False):
    global R
    if editions_only: R = os.path.join(OUT, 'read_editions')   # the cheaper round: its own folder and jobs file
    if glob.glob(os.path.join(R, 'out', '*.json')):   # the readers' outputs refer to these inputs: do not rebuild over them
        sys.exit('%s/out holds readers\' outputs: move them away before a rebuild' % R)
    os.makedirs(os.path.join(R, 'in'), exist_ok=True); os.makedirs(os.path.join(R, 'out'), exist_ok=True)
    for f in glob.glob(os.path.join(R, 'in', '*')): os.remove(f)
    its, st = items(editions_only)
    built = []
    for k, (ed, c) in enumerate(its):
        key = 'R%04d' % k
        txt, pr = item_text(key, ed, c)
        meta = {'key': key, 'edition': ed, 'citation': c['id'], 'unit': c['unit'], 'part': c['part'], 'at': c['at'], 'raw': c['raw'], 'target': c['target']['id'],
                'units': c['target']['units'], 'scope': c['target'].get('scope'), **({'printing': pr} if pr else {})}
        built.append((txt, meta))
    S = write_batches(built, 'r')
    random.seed(1)
    sample = sorted(random.sample(range(len(built)), max(1, round(len(built) * OPUS_SHARE))))
    O = write_batches([built[i] for i in sample], 'o')
    jobs = [job(n, 'Claude Sonnet') for n, _ in S] + [job(n, 'Claude Opus') for n, _ in O]
    os.makedirs(JOBS, exist_ok=True)
    json.dump(jobs, open(os.path.join(JOBS, 'cg_round1.json' if not editions_only else 'cg_round1_editions.json'), 'w'), ensure_ascii=False, indent=1)
    cs = sum(s for _, s in S); co = sum(s for _, s in O)
    rest = [built[i] for i in sorted(set(range(len(built))) - set(sample))]   # the items Claude Opus reads only if Claude Sonnet is unsure
    un = {lv: round(sum(len(t) * r['note' if m['part'] != 't' else 'text'] for t, m in rest) * PER_CHAR_SONNET * 2, 2) for lv, r in UNSURE_RATE.items()}
    rep = {'items': len(built), 'by target': dict(collections.Counter(m['target'] for _, m in built).most_common()), 'by citing edition': dict(collections.Counter(m['edition'] for _, m in built).most_common()),
           'skipped': dict(st), 'sonnet batches': len(S), 'sonnet characters': cs, 'opus sample items': len(sample), 'opus batches': len(O), 'opus characters': co,
           'cost sonnet': round(cs * PER_CHAR_SONNET, 2), 'cost opus sample': round(co * PER_CHAR_SONNET * 2, 2),
           'cost opus unsure (estimate, low and high)': [un['low'], un['high']],
           'cost in all (low, high)': [round(cs * PER_CHAR_SONNET + co * PER_CHAR_SONNET * 2 + un[lv], 2) for lv in ('low', 'high')]}
    json.dump(rep, open(os.path.join(R, 'build.json' if not editions_only else 'build_editions.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k not in ('by target', 'by citing edition')}, indent=1))
    print('by target', rep['by target'])

def sample(n=SAMPLE_N):
    """A sample of the full plan (read/in, as build wrote it): for each cited work, up to n items drawn at random (seed 1), with the
    keys of the full plan. Claude Sonnet reads them all, Claude Opus a random third of them (seed 1), and later the unsure."""
    global R
    full = R; R = RS
    if glob.glob(os.path.join(R, 'out', '*.json')): sys.exit('%s/out holds readers\' outputs: move them away before a rebuild' % R)
    built, txt = load_built(full)
    by = collections.defaultdict(list)
    for k, m in built.items(): by[m['target']].append(k)
    random.seed(1)
    pick = sorted(k for t in sorted(by) for k in (by[t] if len(by[t]) <= n else random.sample(by[t], n)))
    os.makedirs(os.path.join(R, 'in'), exist_ok=True); os.makedirs(os.path.join(R, 'out'), exist_ok=True)
    for f in glob.glob(os.path.join(R, 'in', '*')): os.remove(f)
    its = [(txt[k], built[k]) for k in pick]
    S = write_batches(its, 'r')
    random.seed(1)
    third = sorted(random.sample(range(len(its)), max(1, round(len(its) * OPUS_SHARE))))
    O = write_batches([its[i] for i in third], 'o')
    jobs = [job(x, 'Claude Sonnet') for x, _ in S] + [job(x, 'Claude Opus') for x, _ in O]
    json.dump(jobs, open(os.path.join(JOBS, 'cg_round1_sample.json'), 'w'), ensure_ascii=False, indent=1)
    cs = sum(s for _, s in S); co = sum(s for _, s in O)
    rest = [its[i] for i in sorted(set(range(len(its))) - set(third))]
    un = {lv: round(sum(len(t) * r['note' if m['part'] != 't' else 'text'] for t, m in rest) * PER_CHAR_SONNET * 2, 2) for lv, r in UNSURE_RATE.items()}
    rep = {'items': len(its), 'of the full plan': len(built), 'items a cited work, at most': n,
           'by target (sample of all)': {t: '%d of %d' % (min(n, len(by[t])), len(by[t])) for t in sorted(by, key=lambda t: -len(by[t]))},
           'sonnet batches': len(S), 'sonnet characters': cs, 'opus sample items': len(third), 'opus batches': len(O), 'opus characters': co,
           'cost sonnet': round(cs * PER_CHAR_SONNET, 2), 'cost opus sample': round(co * PER_CHAR_SONNET * 2, 2),
           'cost opus unsure (estimate, low and high)': [un['low'], un['high']],
           'cost in all (low, high)': [round(cs * PER_CHAR_SONNET + co * PER_CHAR_SONNET * 2 + un[lv], 2) for lv in ('low', 'high')]}
    json.dump(rep, open(os.path.join(R, 'build.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(rep, indent=1, ensure_ascii=False))

def load_built(folder):
    built, txt = {}, {}
    for f in sorted(glob.glob(os.path.join(folder, 'in', 'r*.json'))):
        for m in json.load(open(f)): built[m['key']] = m
    for f in sorted(glob.glob(os.path.join(folder, 'in', 'r*.txt'))):
        for blk in re.split(r'(?m)^(?==============+ ITEM )', open(f).read()):
            m = re.match(r'=+ ITEM (R\d+) =+', blk)
            if m: txt[m.group(1)] = blk
    return built, txt

_cur = {}
def current_at(ed, unit, part, at):
    """The reference of the extraction as it stands now at a span: the one that overlaps it most."""
    if ed not in _cur: _cur[ed] = [c for c in json.load(open(os.path.join(OUT, ed + '.json')))['citations'] if c['kind'] == 'reference']
    a0, e0 = at; best = None
    for c in _cur[ed]:
        if c['unit'] != unit or c['part'] != part: continue
        a, e = c['at']
        if a < e0 and a0 < e:
            ov = min(e, e0) - max(a, a0)
            if best is None or ov > best[0]: best = (ov, c)
    return best[1] if best else None
UNSURE_MAX = 1.5   # dollars: above it, a random half of the unsure items (seed 1)
def unsure():
    """The items Claude Sonnet called unsure, not in the third Claude Opus read, at the place the extraction gives now: an item the
    fixes left with no place, or made a citation of a note not in the collection, is not read. The item is built again."""
    built, _ = load_built(R)
    third = {m['key'] for f in glob.glob(os.path.join(R, 'in', 'o*.json')) for m in json.load(open(f))}   # read by Claude Opus already
    us, st = [], collections.Counter()
    for k, v in sorted(outputs(R, 'r').items()):
        if v.get('verdict') != 'unsure' or k not in built: continue
        if k in third: st['read by Claude Opus already'] += 1; continue
        m = built[k]; c = current_at(m['edition'], m['unit'], m['part'], m['at'])
        T = (c or {}).get('target') or {}
        if T.get('status') != 'resolved': st['no place now'] += 1; continue
        if c.get('annotation') and not c['annotation'].get('in'): st["a citation of a note not in the collection now (no row)"] += 1; continue
        changed = T['id'] != m['target'] or T['units'] != m['units']
        st['to read' + (', the place changed' if changed else '')] += 1
        txt, pr = item_text(k, m['edition'], c)
        us.append((txt, {'key': k, 'edition': m['edition'], 'citation': c['id'], 'unit': c['unit'], 'part': c['part'], 'at': c['at'], 'raw': c['raw'], 'target': T['id'],
                         'units': T['units'], 'scope': T.get('scope'), 'placeChanged': changed, **({'printing': pr} if pr else {})}))
    for f in glob.glob(os.path.join(R, 'in', 'u*')): os.remove(f)
    cost = sum(len(t) for t, _ in us) * PER_CHAR_SONNET * 2
    half = cost > UNSURE_MAX
    if half:
        random.seed(1); keep = set(random.sample(range(len(us)), len(us) // 2))
        us = [x for i, x in enumerate(us) if i in keep]
    U = write_batches(us, 'u')
    json.dump([job(n, 'Claude Opus') for n, _ in U], open(os.path.join(JOBS, {'read_sample': 'cg_round1_sample_unsure.json'}.get(os.path.basename(R), 'cg_round1_unsure.json')), 'w'), indent=1)
    rep = {'unsure items': dict(st), 'cost of all (Claude Opus)': round(cost, 2), 'a random half (seed 1)': half, 'items': len(us), 'agents (Claude Opus)': len(U),
           'items an agent': [len(json.load(open(os.path.join(R, 'in', n + '.json')))) for n, _ in U], 'characters': sum(x for _, x in U),
           'cost (Claude Opus)': round(sum(x for _, x in U) * PER_CHAR_SONNET * 2, 2)}
    json.dump(rep, open(os.path.join(R, 'unsure.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(rep, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'build': build('--editions-only' in sys.argv)
    elif mode == 'sample': sample()
    elif mode == 'unsure':
        if '--sample' in sys.argv: R = RS
        unsure()
