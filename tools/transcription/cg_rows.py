# The citation graph, phase B: the rows. A checked citation becomes a row labelled "citation" in the reuse table of the
# citing edition against the cited text (docs/FORMAT.md, reuse tables; editions/<ed>/passes/additions.json, step CG).
#
#   python3 cg_rows.py collect   the rows of every citation the readers found to hold its point, by citing edition, in
#                                work/cite_graph/rows/<edition>.json, with the counts in work/cite_graph/rows/summary.json
#   python3 cg_rows.py write ED  writes the rows of edition ED to editions/ED/passes/additions.json (step CG), a family for a
#                                text the edition's tables do not name (edition.json, or cg_tables.families() in a converter
#                                that writes the families), the version step and the CHANGELOG entry (once)
#   then the edition's converter (it calls cg_tables.texts() before write_tables), then, where the edition's tables against an
#   edition carry toScore or repeats, tools/link_editions.py --to <that edition>
#   python3 cg_rows.py check ED  the tables of ED: the rows of HEAD unchanged, the CG rows as additions.json gives them, each
#                                passage the text at its place, each toUnit a unit of the cited edition
#
# A row comes from a citation read in the round between editions (work/cite_graph/read_editions/state.json, its final
# verdict "holds") or in the sample of the full plan (work/cite_graph/read_sample: Claude Opus in the unsure round, read at the
# place the extraction gives now, else Claude Opus, else Claude Sonnet; verdict "holds"), whose place the extraction gives now
# as the readers read it (cg_sample.py changed).
# A later round adds rows: the CG rows of HEAD stay as they are, the new rows take ids above every id of the edition, and the
# edition takes one version step over HEAD with a CHANGELOG entry of DATE. collect leaves out a place a CG row already holds.
#   - unit: the unit of the cited text the reader named; it is one of the units the readers were shown.
#   - at, passage: the reader's citing passage, found in the citing part (the text or the note of the citation); where it is
#     not found as written, the citation itself.
#   - source: the reader's source passage. confidence: the reader's. reason: the reader's point and reason.
#   - left out: a citation whose place a row of the table already holds (an S row on the same words, or a citation row);
#     a second citation in the same unit and part of the same place.
import os, sys, re, json, glob, collections, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cg_batches as CB, cg_targets as TG, cg_tables

ROOT = CB.ROOT; OUT = CB.OUT
RD = os.path.join(OUT, 'rows')
STEP = 'CG'
STEP_TEXT = ("The citation graph (tools/transcription/cg_extract.py, cg_targets.py, cg_sources.py): the explicit citations of the "
             "edition, resolved to a unit of the cited text; each read by Claude Sonnet against the citing passage and the cited "
             "unit, a third and every unsure case read again by Claude Opus (CG_CHECK_PROMPT.md, CG_CHECK_PROMPT_FULL.md, "
             "CG_CHECK_PROMPT_R2.md); a row only where the last reading found that the unit holds the point "
             "(tools/transcription/cg_rows.py)")
DATE = '2026-12-31'   # the first round: 2026-12-30

def cur(ed):
    return {c['id']: c for c in json.load(open(os.path.join(OUT, ed + '.json')))['citations']}

def u16(s, i): return len(s[:i].encode('utf-16-le')) // 2

def find_passage(t, p, near):
    """The span of the reader's citing passage in the part's text: as written, else with the spaces and quotes made
    alike; the occurrence nearest the citation."""
    p = (p or '').strip()
    if len(p) < 8: return None
    hits = [m.start() for m in re.finditer(re.escape(p), t)]
    if hits:
        a = min(hits, key=lambda x: abs(x - near)); return a, a + len(p)
    # spaces, quotes and the long s alike
    def canon(s): return re.sub(r'\s+', ' ', s.replace('ſ', 's').replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"'))
    ws = r'\s+'
    pat = ws.join(re.escape(canon(w)).replace("'", "['’‘]").replace('"', '["“”]').replace('s', '[sſ]') for w in canon(p).split(' '))
    hits = [(m.start(), m.end()) for m in re.finditer(pat, t)]
    if hits: return min(hits, key=lambda x: abs(x[0] - near))
    return None

def in_unit(src, txt):
    def k(s): return re.sub(r'[^a-z]', '', s.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('j', 'i').replace('v', 'u'))
    a, b = k(src), k(txt)
    return bool(a) and a in b

# ---- the readings
def between():
    """The round between editions: (key, edition, citation id, reading, by) of each citation found to hold."""
    st = json.load(open(os.path.join(CB.R1E, 'state.json')))
    S, O = CB.outputs(CB.R1E, 'r'), CB.outputs(CB.R1E, 'o')
    built, _ = CB.load_built(CB.R1E)
    out = []
    for k, v in sorted(st.items()):
        f = v.get('final') or {}
        if f.get('verdict') != 'holds' or not v.get('now'): continue
        by = f['by']
        rd = v['reading2'] if 'round 2' in by else O[k] if by.startswith('Claude Opus') else S[k]
        assert rd['verdict'] == 'holds' and rd.get('unit') == f['unit'], k
        m = built[k]; c = CB.current_at(m['edition'], m['unit'], m['part'], m['at'])   # the ids of the extraction change when it is run again: the span
        if not c: continue
        out.append((k, v['edition'], c['id'], rd, by, v['now']['units'], v['now']['target']))
    return out

def sample():
    """The sample of the full plan: Claude Opus where it read the item, else Claude Sonnet; holds, at the place read."""
    built, _ = CB.load_built(CB.RS)
    S, O, U = CB.outputs(CB.RS, 'r'), CB.outputs(CB.RS, 'o'), CB.outputs(CB.RS, 'u')
    uin = {m['key']: m for f in glob.glob(os.path.join(CB.RS, 'in', 'u*.json')) for m in json.load(open(f))}
    ch = json.load(open(os.path.join(CB.RS, 'changed.json')))['items changed']
    out, st = [], collections.Counter()
    for k, m in sorted(built.items()):
        rd = U.get(k) or O.get(k) or S.get(k)
        if not rd or rd.get('verdict') != 'holds': continue
        if k in U:   # read again at the place the extraction gives now
            m = uin[k]; by = 'Claude Opus, the unsure round of the sample'
        else:
            by = 'Claude Opus, the sample' if k in O else 'Claude Sonnet, the sample'
            if k in ch: st['the place changed with the fixes'] += 1; continue
        c = CB.current_at(m['edition'], m['unit'], m['part'], m['at'])
        if not c: st['no citation now'] += 1; continue
        out.append((k, m['edition'], c['id'], rd, by, m['units'], m['target']))
    return out, st

# ---- the labels of a table
FAM = {}
def fam_work(frm, to, unit):
    """family and work as the tables against the text give them; for a source text the work is named from the unit."""
    if to not in FAM:
        C = collections.Counter(); P = collections.Counter()
        for f in glob.glob(os.path.join(ROOT, 'reuse', '*__%s.json' % to)):
            d = json.load(open(f))
            for r in d['rows']:
                C[r.get('family')] += 1
                if d['from'] == frm: P[r.get('family')] += 1
        FAM[to] = (C, P)
    C, P = FAM[to]
    fam = (P or C).most_common(1)[0][0] if (P or C) else None
    if to in CB.TGT:
        e = CB.EDS.get(to) or {}
        W = collections.Counter(r.get('work') for f in glob.glob(os.path.join(ROOT, 'reuse', '*__%s.json' % to)) for r in json.load(open(f))['rows'] if r.get('family') == fam)
        work = W.most_common(1)[0][0] if W else '%s, %s (%s)' % (e.get('authorShort', ''), e.get('short', ''), e.get('date', ''))
        return fam, work, unit
    AUTH = {'cicero-latin': 'Cicero', 'seneca-latin': 'Seneca', 'tacitus-latin': 'Tacitus', 'caesar-latin': 'Caesar'}
    if to in AUTH:
        m = re.match(r'(.*?)\s+(\d.*)$', unit)
        w, loc = (m.group(1), m.group(2)) if m else (unit, '')
        if to == 'caesar-latin': w = w + ' VI'
        return fam, '%s, %s' % (AUTH[to], w), loc
    if to in ('digest-latin', 'codex-latin', 'institutes-latin'):
        return fam, 'Justinian, ' + {'digest-latin': 'Digest', 'codex-latin': 'Codex', 'institutes-latin': 'Institutes'}[to], unit
    if to == 'aquinas-summa-latin':
        return fam, 'Aquinas, Summa theologiae ' + unit.split()[1], unit
    if to == 'wolff-philosophia-practica-1738':
        return fam, 'Wolff, Philosophia practica universalis I (1738)', unit
    return fam, to, unit

def held(frm, to):
    """The rows of the table now (working tree), not rejected."""
    p = os.path.join(ROOT, 'reuse', '%s__%s.json' % (frm, to))
    return [r for r in json.load(open(p))['rows'] if r.get('status') != 'rejected'] if os.path.exists(p) else []

def place_of(r, to): return CB.row_place(r, to)

def collect():
    os.makedirs(RD, exist_ok=True)
    B = between(); Sm, sst = sample()
    st = collections.Counter({'sample: ' + k: v for k, v in sst.items()})
    by_ed = collections.defaultdict(list); seen = set(); C = {}
    for src, items in (('between editions', B), ('sample', Sm)):
        for k, ed, cid, rd, by, units, to in items:
            st[src + ': holds'] += 1
            if ed not in C: C[ed] = cur(ed)
            c = C[ed].get(cid)
            if not c: st[src + ': no citation now'] += 1; continue
            T = c.get('target') or {}
            if T.get('id') != to or T.get('units') != units: st[src + ': the place changed'] += 1; continue
            uid = rd['unit']
            if uid not in units and uid not in CB.order(to): st[src + ': the unit named is not in the cited text'] += 1; continue
            # a row already on the place
            rs = [r for r in held(ed, to) if r.get('unit') == c['unit']]
            hit = next((r for r in rs if place_of(r, to) == uid or (r.get('label') == 'citation' and place_of(r, to) in units)), None)
            if hit: st[src + ': a row of the table holds the place (%s)' % ('citation' if hit.get('label') == 'citation' else 'S or other')] += 1; continue
            kk = (ed, c['unit'], c['part'], to, uid)
            if kk in seen: st[src + ': a second citation of the place in the same part'] += 1; continue
            seen.add(kk)
            # the citing passage: in the part of the citation, else in another part of the unit (the text a note's call stands in)
            U = TG.units(ed)[c['unit']]
            parts = [c['part']] + [x for x in ['t'] + ['n%d' % i for i in range(len(U.get('notes', [])))] if x != c['part']]
            for part in parts:
                t = CB.ptext(ed, c['unit'], part)
                near = c['at'][0] if part == c['part'] else (CB.call_pos(U, int(c['part'][1:]))[0] or 0) if part == 't' else 0
                sp = find_passage(t, rd.get('citing_passage'), near)
                if sp: break
            how = 'the citing passage' + ('' if part == c['part'] else ', in the text of the unit' if part == 't' else ', in another note')
            if not sp: part = c['part']; t = CB.ptext(ed, c['unit'], part); sp = tuple(c['at']); how = 'the citation (the citing passage is not found as written)'
            st[src + ': at ' + how] += 1
            src_txt = CB.unit_text(to, uid, 10 ** 6)
            sfound = in_unit(rd.get('source_passage', ''), src_txt)
            st[src + ': the source passage %s the unit' % ('is in' if sfound else 'is not found in')] += 1
            fam, work, locus = fam_work(ed, to, uid)
            conf = float(rd.get('confidence') or 0.5)
            row = {'unit': c['unit'], 'at': [[part, u16(t, sp[0]), u16(t, sp[1])]], 'family': fam, 'work': work, 'locus': locus,
                   'page': '', 'inNote': part != 't', 'label': 'citation', 'confidence': round(conf, 2),
                   'status': 'match' if conf >= 0.5 else 'possible', 'step': STEP, 'passage': t[sp[0]:sp[1]],
                   'source': rd.get('source_passage', ''), **({'toUnit': uid} if to in CB.TGT else {}),
                   'reason': ' '.join(x for x in (rd.get('point', '').strip(), rd.get('reason', '').strip()) if x), 'links': [],
                   'citation': c['raw'], 'table': to,
                   'check': {'key': k, 'by': by, 'citation': cid, 'units shown': units, 'atFrom': how, 'sourceFound': sfound}}
            by_ed[ed].append(row)
    for f in glob.glob(os.path.join(RD, '*.json')):   # an edition with no row left to write
        if os.path.basename(f)[:-5] not in by_ed and os.path.basename(f) not in ('summary.json', 'written.json'): os.remove(f)
    for ed, rs in by_ed.items():
        json.dump({'edition': ed, 'rows': rs}, open(os.path.join(RD, ed + '.json'), 'w'), ensure_ascii=False, indent=1)
    summ = {'counts': dict(sorted(st.items())), 'rows by edition': {ed: len(rs) for ed, rs in sorted(by_ed.items())},
            'rows by edition and table': {ed: dict(collections.Counter(r['table'] for r in rs)) for ed, rs in sorted(by_ed.items())},
            'families': {ed: dict(collections.Counter('%s %s' % (r['table'], r['family']) for r in rs)) for ed, rs in sorted(by_ed.items())}}
    json.dump(summ, open(os.path.join(RD, 'summary.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(summ, ensure_ascii=False, indent=1))

# ---- writing an edition's rows
FAMILY, SPARE = cg_tables.FAMILY, cg_tables.SPARE   # the family a citation row takes where the edition has no table against the text
TITLE_OF = {'cicero-latin': 'Cicero', 'seneca-latin': 'Seneca', 'digest-latin': 'the Digest', 'codex-latin': 'the Codex', 'institutes-latin': 'the Institutes',
            'aquinas-summa-latin': 'Aquinas, *Summa theologiae*', 'tacitus-latin': 'Tacitus', 'caesar-latin': 'Caesar',
            'wolff-philosophia-practica-1738': 'Wolff, *Philosophia practica universalis* I (1738)'}

def title_of(to):
    if to in TITLE_OF: return TITLE_OF[to]
    e = CB.EDS.get(to) or {}
    return '%s, *%s* (%s)' % (e.get('authorShort') or e.get('author', ''), (e.get('short') or e.get('title', '')).split(' · ')[0], e.get('date', ''))

def all_ids(ed):
    ids = []
    for f in glob.glob(os.path.join(ROOT, 'reuse', ed + '__*.json')) + glob.glob(os.path.join(ROOT, 'editions', ed, 'passes', '*.json')) + \
             glob.glob(os.path.join(ROOT, 'editions', ed, 'provenance', 'superseded', '*.json')):
        d = json.load(open(f))
        ids += [r['id'] for r in d.get('rows', []) if isinstance(r.get('id'), int) and r.get('step') != STEP]
    return ids

def edit_manifest(mp, version, new_fams):
    """edition.json is laid out by hand: the version, the date of the change and the new families are written into its text."""
    s = open(mp, encoding='utf-8').read()
    s = re.sub(r'("version":\s*")[^"]*(")', lambda m: m.group(1) + version + m.group(2), s, count=1)
    s = re.sub(r'("changed":\s*")[^"]*(")', lambda m: m.group(1) + DATE + m.group(2), s, count=1)
    have = {f['key'] for f in json.load(open(mp))['reuse'].get('families', [])}
    add = [f for f in new_fams if f['key'] not in have]
    if add:
        u = len(re.search(r'\n( +)"version"', s).group(1))
        m = re.search(r'\n( *)"families":\s*\[', s); fi = len(m.group(1))
        i = m.end(); depth = 1
        while depth:
            depth += {'[': 1, ']': -1}.get(s[i], 0); i += 1
        close = i - 1
        def item(f):
            body = (',\n').join(' ' * (fi + 2 * u) + '%s: %s' % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in f.items())
            return ' ' * (fi + u) + '{\n' + body + '\n' + ' ' * (fi + u) + '}'
        inner = s[m.end():close]
        if inner.strip(): s = s[:m.end()] + inner.rstrip() + ',\n' + ',\n'.join(item(f) for f in add) + '\n' + ' ' * fi + s[close:]
        else: s = s[:m.end()] + '\n' + ',\n'.join(item(f) for f in add) + '\n' + ' ' * fi + s[close:]
    json.loads(s)
    open(mp, 'w', encoding='utf-8').write(s)

def s_held(ed, r):
    """The row of another step (an S row) of the table that holds the place of the citation row r, in the same unit."""
    to = r['table']; p = place_of(r, to)
    return next((x for x in held(ed, to) if x.get('unit') == r['unit'] and x.get('step') != STEP and place_of(x, to) == p), None)

def write(ed):
    """editions/<ed>/passes/additions.json (the rows of step CG; rows of other steps stay), edition.json (a family for a text the
    edition's tables do not name; the version, once), CHANGELOG.md (the entry, once). The converter is run after."""
    rp = os.path.join(RD, ed + '.json')
    D = json.load(open(rp)) if os.path.exists(rp) else {'rows': []}
    mp = os.path.join(ROOT, 'editions', ed, 'edition.json'); M = json.load(open(mp))
    HM = CB.git_json('editions/%s/edition.json' % ed) or M
    kept = [r for r in (CB.git_json('editions/%s/passes/additions.json' % ed) or {}).get('rows', []) if r.get('step') == STEP]   # the CG rows of HEAD
    dropped = [r for r in kept if s_held(ed, r)]   # an S row of the table holds the place: the row goes
    kept = [r for r in kept if r not in dropped]
    kid = {r['id'] for r in kept}
    def before(to): return [x for x in held(ed, to) if x.get('step') != STEP or x.get('id') in kid]   # the rows of the table, not this round's
    fams = M.setdefault('reuse', {}).setdefault('families', [])
    declared = {f['key']: f for f in fams}
    rows, new_fams, st = [], [], collections.Counter()
    for r in D['rows']:
        to = r['table']
        # the place is held by a row of the table now (an S row or a citation row of an earlier round)
        rs = [x for x in before(to) if x.get('unit') == r['unit']]
        uid = r.get('toUnit') or r['check']['units shown'][0]
        place = place_of(r, to)
        if any(place_of(x, to) == place for x in rs): st['a row of the table holds the place now'] += 1; continue
        # the family: the table's own, else a family of the edition with the same label, else a new one
        tb = collections.Counter(x.get('family') for x in before(to))
        if tb: fam = tb.most_common(1)[0][0]
        else:
            k, lab, col, dark = FAMILY[to]
            same = [f['key'] for f in fams if f.get('label') == lab]
            if same: fam = same[0]
            else:
                key = k
                n = 2
                while key in declared: key = (k + str(n)) if len(k) > 1 else k + 'x' * (n - 1); n += 1
                used = {f.get('color') for f in fams}
                if col in used: col = next(c for c in SPARE if c not in used)
                f = {'key': key, 'label': lab, 'color': col, 'dark': dark}
                fams.append(f); declared[key] = f; new_fams.append(f); fam = key
        row = {k: v for k, v in r.items() if k not in ('check',)}
        row['family'] = fam
        rows.append(row); st['rows'] += 1
    base = max(all_ids(ed) + list(kid) + [0]) + 1
    if not kept: base = -(-base // 100) * 100
    for i, r in enumerate(rows): r['id'] = base + i
    ap = os.path.join(ROOT, 'editions', ed, 'passes', 'additions.json')
    A = json.load(open(ap)) if os.path.exists(ap) else {'format': 'nle-additions/1', 'edition': ed, 'date': DATE, 'description': '', 'steps': {}, 'rows': []}
    A['rows'] = [r for r in A['rows'] if r.get('step') != STEP] + kept + [{'id': r['id'], 'table': r['table'], **{k: v for k, v in r.items() if k not in ('id', 'table')}} for r in rows]
    A['steps'][STEP] = STEP_TEXT
    A['date'] = DATE
    if not A.get('description') or A['description'].startswith('Citation rows'):
        A['description'] = ('Citation rows: places of other texts of the collection that the edition names and that hold the point it '
                            'cites them for (step CG).')
    os.makedirs(os.path.dirname(ap), exist_ok=True)
    with open(ap, 'w', encoding='utf-8') as f: json.dump(A, f, ensure_ascii=False, indent=1); f.write('\n')
    # the version (one step over HEAD) and the changelog entry of DATE, once
    log = os.path.join(RD, 'written.json'); W = json.load(open(log)) if os.path.exists(log) else {}
    a, b = HM['version'].split('.'); w = {'from': HM['version'], 'to': '%s.%d' % (a, int(b) + 1), 'rows': len(rows)}
    edit_manifest(mp, w['to'], new_fams)
    by_t = collections.Counter(r['table'] for r in rows)
    old_t = {t for t in by_t if before(t)}
    if kept or dropped:   # a later round
        lines = ['## %s (%s)' % (w['to'], DATE), '']
        nu = len({r['unit'] for r in rows})
        if rows: lines += ['- Citation rows (`passes/additions.json`, step CG; `tools/transcription/cg_rows.py`): %d more %s labelled citation, in %d %s, '
                           'from the citations whose first reading was unsure. Claude Opus read %s again at the place the resolver gives now and found '
                           'that the unit holds the point. The method is that of %s; the other citation rows of %s stay as they were.'
                           % (len(rows), 'row' if len(rows) == 1 else 'rows', nu, 'unit' if nu == 1 else 'units', 'it' if len(rows) == 1 else 'them', HM['version'], HM['version']),
                           '- By table: ' + '; '.join('%s %d%s' % (title_of(t), n, '' if t in old_t else ' (a new table)') for t, n in sorted(by_t.items(), key=lambda x: -x[1])) + '.']
        if dropped: lines += ['- Removed: %d citation rows of %s whose place an S row of the same table already holds (%s). The rule of %s leaves such a '
                              'citation out; its check missed these because the S rows write the locus another way ("6.19" for "6 19").'
                              % (len(dropped), HM['version'], '; '.join('row %d in %s, %s %s, held by row %d' % (r['id'], r['unit'], title_of(r['table']), r['locus'], s_held(ed, r)['id']) for r in dropped), HM['version'])]
    else: lines = ['## %s (%s)' % (w['to'], DATE), '',
             '- Citation rows (`passes/additions.json`, step CG; `tools/transcription/cg_rows.py`): %d rows labelled citation, in %d units. '
             'Each is a place the edition names in another text of the collection, read against the cited unit and found to hold the point.' % (len(rows), len({r['unit'] for r in rows})),
             '- By table: ' + '; '.join('%s %d%s' % (title_of(t), n, '' if t in old_t else ' (a new table)') for t, n in sorted(by_t.items(), key=lambda x: -x[1])) + '.',
             '- Method: the citations were found and resolved by script (`tools/transcription/cg_extract.py`, `cg_targets.py`, `cg_sources.py`). '
             'Claude Sonnet read each against the citing passage and the cited unit; Claude Opus read a third of them again, and the cases Claude Sonnet '
             'called unsure (`CG_CHECK_PROMPT.md`, `CG_CHECK_PROMPT_R2.md`, `CG_CHECK_PROMPT_FULL.md`). A row stands only where the last reading found '
             'that the unit holds the point. `passage` is the reader\'s citing passage, found in the unit (in the note of the citation, or in the text it is '
             'called from); `source` is the reader\'s words from the cited unit. `toUnit`, for a table against an edition, is the cited unit.',
             '- Left out: a citation whose place a row of the table already holds, and a second citation of the same place in the same part of a unit.']
    h = {f['key'] for f in (CB.git_json('editions/%s/edition.json' % ed) or {}).get('reuse', {}).get('families', [])}
    added = [f for f in json.load(open(mp))['reuse']['families'] if f['key'] not in h]   # this run's and an earlier run's
    if added: lines.append('- New source families in `edition.json`: ' + ', '.join('%s (%s)' % (f['label'], f['key']) for f in added) + '.')
    cp = os.path.join(ROOT, 'editions', ed, 'CHANGELOG.md'); C = open(cp).read()
    C = re.sub(r'(?ms)^## %s \(%s\)\n.*?(?=^## )' % (re.escape(w['to']), DATE), '', C)   # an earlier run of this script
    i = C.index('\n## ') + 1
    C = C[:i] + '\n'.join(lines) + '\n\n' + C[i:]
    open(cp, 'w').write(C)
    w['removed'] = [r['id'] for r in dropped]
    if kept or dropped: W.setdefault(DATE, {})[ed] = w
    else: W[ed] = w
    json.dump(W, open(log, 'w'), indent=1)
    print(ed, dict(st), 'ids from', base, 'version', w, 'new families', [f['key'] for f in new_fams], dict(by_t))

def check(ed):
    """After the converter: each table of the edition holds its rows of HEAD unchanged and, after them, its CG rows of
    additions.json; each CG row quotes the text at its place; its toUnit is a unit of the cited edition."""
    A = json.load(open(os.path.join(ROOT, 'editions', ed, 'passes', 'additions.json')))
    mine = collections.defaultdict(list)
    for r in A['rows']:
        if r['step'] == STEP: mine[r['table']].append({k: v for k, v in r.items() if k != 'table'})
    bad = []; n = 0
    paths = {os.path.basename(f) for f in glob.glob(os.path.join(ROOT, 'reuse', ed + '__*.json'))}
    head = set(subprocess.run(['git', 'ls-tree', '--name-only', 'HEAD', 'reuse/'], cwd=ROOT, capture_output=True, text=True).stdout.split())
    head = {os.path.basename(x) for x in head if os.path.basename(x).startswith(ed + '__')}
    if head - paths: bad.append('tables gone: %s' % sorted(head - paths))
    for f in sorted(paths):
        to = f[len(ed) + 2:-5]
        cur = json.load(open(os.path.join(ROOT, 'reuse', f)))
        old = CB.git_json('reuse/' + f)
        def cg(r, d): return r.get('step') == STEP and STEP in d.get('addedSteps', [])
        o_rows = [r for r in old['rows'] if not cg(r, old)] if old else []
        o_cg = [{k: v for k, v in r.items() if k != 'toScore'} for r in old['rows'] if cg(r, old)] if old else []
        c_rows = [r for r in cur['rows'] if not cg(r, cur)]
        if c_rows != o_rows: bad.append('%s: rows of HEAD changed' % f)
        c_cg = [{k: v for k, v in r.items() if k != 'toScore'} for r in cur['rows'] if cg(r, cur)]
        gone = [r for r in o_cg if r not in c_cg]
        if [r for r in o_cg if r in c_cg] != c_cg[:len(o_cg) - len(gone)]: bad.append('%s: CG rows of HEAD changed' % f)
        for r in gone:   # a row removed: not in additions.json, its place held by an S row
            if any(a.get('id') == r['id'] for a in A['rows']) or not s_held(ed, dict(r, table=to)): bad.append('%s: CG row %s of HEAD gone' % (f, r['id']))
            else: print('  removed: row %s (%s, %s), held by row %s' % (r['id'], r['unit'], r['locus'], s_held(ed, dict(r, table=to))['id']))
        if old and {k: v for k, v in old.items() if k not in ('rows', 'steps', 'addedSteps')} != {k: v for k, v in cur.items() if k not in ('rows', 'steps', 'addedSteps')}: bad.append('%s: header changed' % f)
        got = [r for r in cur['rows'] if r not in c_rows]
        if [{k: v for k, v in r.items() if k != 'toScore'} for r in got] != mine.get(to, []): bad.append('%s: CG rows differ from additions.json' % f)   # toScore: tools/link_editions.py
        mine.pop(to, None)
        for r in got:
            n += 1
            (part, a, b), = r['at']
            t = CB.ptext(ed, r['unit'], part)
            u = t.encode('utf-16-le')
            if u[2 * a:2 * b].decode('utf-16-le') != r['passage']: bad.append('row %s: passage is not the text at its place' % r['id'])
            if 'toUnit' in r and r['toUnit'] not in TG.units(to): bad.append('row %s: no unit %s in %s' % (r['id'], r['toUnit'], to))
    if mine: bad.append('additions with no table: %s' % sorted(mine))
    print(ed, 'CG rows in the tables', n, 'OK' if not bad else 'PROBLEMS')
    for x in bad: print('  ', x)

if __name__ == '__main__':
    {'collect': collect, 'write': write, 'check': check}[sys.argv[1]](*sys.argv[2:])
