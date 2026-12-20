# Shared conversion code: a working edition's data.json (section HTML with reuse spans) -> the collection format (docs/FORMAT.md).
import collections, hashlib, html, json, os, re
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(path):
    with open(path, encoding='utf-8') as f: return json.load(f)


def dump(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')


def sha(path):
    with open(path, 'rb') as f: return hashlib.sha256(f.read()).hexdigest()


class PageBreak:
    """The HTML a build inserts for a page break, read from its template ({vol}, {scan}, {printed})."""
    def __init__(self, tpl):
        self.lead, self.trail = tpl.startswith(' '), tpl.endswith(' ')
        m = re.fullmatch(r'<span class="pb" data-pg="([^"]*)">(.*)</span>', tpl.strip(), re.S)
        rx = lambda t: re.compile(re.escape(t).replace(r'\{vol\}', '(?P<vol>[^:]*?)').replace(r'\{scan\}', r'(?P<scan>\d+)')
                                  .replace(r'\{printed\}', '(?P<printed>.*)'), re.S)
        self.attr, self.inner = rx(m.group(1)), rx(m.group(2))

    def read(self, pg, txt):
        a = self.attr.fullmatch(pg).groupdict(); b = self.inner.fullmatch(txt).groupdict()
        vol = a.get('vol') or ''
        assert b.get('vol', vol) == vol, (pg, txt)
        return vol, int(a['scan']), b['printed']


class Parse(HTMLParser):
    """Split the display HTML of one part back into plain text and marks."""
    ALLOWED = {('i', ''), ('a', 'xr'), ('span', 'u'), ('span', 'v73'), ('span', 'para'), ('span', 'pb'), ('span', 'd58')}

    def __init__(self, src, pb, old_title=None):
        super().__init__(convert_charrefs=True)
        self.pb, self.old_title = pb, old_title
        self.chars = []; self.stack = []; self.cap = None; self.skip = False
        self.at = collections.defaultdict(list)  # offset -> inserted elements, in order
        self.feed(src); self.close()
        assert not self.stack and self.cap is None and not self.skip

    def handle_starttag(self, tag, attrs):
        a = dict(attrs); c = a.get('class', '')
        key = (tag, c)
        assert key in self.ALLOWED, key
        assert self.cap is None and not self.skip
        if c == 'para': self.at[len(self.chars)].append(('para',))
        if c in ('pb', 'd58'): self.cap = [c, a, '']
        if c == 'pb' and self.pb.lead:  # the space the build put before the break is not text
            assert self.chars and self.chars[-1] == (' ', None, None, None, ()); self.chars.pop()
        self.stack.append(key + (a,))

    def handle_endtag(self, tag):
        t, c, a = self.stack.pop(); assert t == tag
        if c in ('pb', 'd58'):
            kind, a, txt = self.cap; self.cap = None
            if kind == 'pb':
                self.at[len(self.chars)].append(('pb',) + self.pb.read(a['data-pg'], txt))
                self.skip = self.pb.trail
            else:
                assert a['title'] == self.old_title
                self.at[len(self.chars)].append(('d58', a['data-v'], txt))

    def handle_data(self, d):
        if self.cap is not None: self.cap[2] += d; return
        if self.skip:
            assert d[0] == ' ' and not self.stack; d = d[1:]; self.skip = False
        ital = ref = var = None; cov = ()
        for t, c, a in self.stack:
            if t == 'i': ital = True
            elif c == 'xr': ref = a['href'][1:]
            elif c == 'u': cov = tuple(int(x) for x in a['data-m'].split(','))
            elif c == 'v73': var = a['data-v']
            elif c == 'para': raise AssertionError('text inside para')
        for ch in d: self.chars.append((ch, ital, ref, var, cov))


def runs(vals):
    """[(start, end, value)] for maximal runs of equal non-empty values."""
    out = []; i = 0; n = len(vals)
    while i < n:
        j = i + 1
        while j < n and vals[j] == vals[i]: j += 1
        if vals[i]: out.append((i, j, vals[i]))
        i = j
    return out


def segments(pos):
    """Contiguous [a, b) segments of a sorted list of offsets."""
    out = []
    for p in pos:
        if out and out[-1][1] == p: out[-1][1] = p + 1
        else: out.append([p, p + 1])
    return out


class Split:
    """Turn sections into text.json units; collect the reuse and variant spans for the layers and tables."""
    def __init__(self, sections, unit_head, page_break, old_title=None):
        self.units = []
        self.reuse_at = collections.defaultdict(list); self.var_at = collections.defaultdict(list)
        self.older = collections.defaultdict(list); self.whole = collections.defaultdict(list)
        order = collections.Counter(); pb = PageBreak(page_break)
        for s in sections:
            rec = unit_head(s)
            parts = [('t', s['html'])] + [('n%d' % k, n['html']) for k, n in enumerate(s['notes'])]
            notes = []
            for part, src in parts:
                P = Parse(src, pb, old_title); ch = P.chars
                text = ''.join(c[0] for c in ch)
                assert all(ord(c) <= 0xFFFF for c in text)  # offsets in UTF-16 code units equal code points
                o = {'text': text}
                it = [[a, b] for a, b, _ in runs([c[1] for c in ch])]
                xr = [[a, b, v] for a, b, v in runs([c[2] for c in ch])]
                if it: o['i'] = it
                if xr: o['xr'] = xr
                pos_rows = collections.defaultdict(list); pos_vars = collections.defaultdict(list)
                for k, c in enumerate(ch):
                    for rid in c[4]: pos_rows[rid].append(k)
                    if c[3]: pos_vars[c[3]].append(k)
                for rid, ps in pos_rows.items(): self.reuse_at[rid] += [[part, a, b] for a, b in segments(ps)]
                for vid, ps in pos_vars.items(): self.var_at[vid] += [[part, a, b] for a, b in segments(ps)]
                para = []; pbs = []
                for k in sorted(P.at):
                    els = P.at[k]
                    order[tuple(e[0] for e in els)] += 1
                    for e in els:
                        if e[0] == 'para': assert part == 't'; para.append(k)
                        elif e[0] == 'pb': assert part == 't'; pbs.append([k, e[1], e[2], e[3]])
                        else: self.older[e[1]].append([part, k, e[2]])
                if part == 't':
                    rec.update(o)
                    if para: rec['para'] = para
                    if pbs: rec['pb'] = pbs
                else:
                    ni = int(part[1:]); nt = s['notes'][ni]
                    notes.append(dict({'mark': nt['mark']}, **o))
                    if nt.get('added'):
                        ln = len(text)
                        cand = [vid for vid, ps in pos_vars.items() if ps[0] == 0 and ps[-1] == ln - 1]
                        assert len(cand) == 1, (s['id'], ni, cand)
                        self.whole[cand[0]].append(ni)
            if notes: rec['notes'] = notes
            self.units.append(rec)
        # every inserted element sequence follows the build order: paragraph, older readings, page break
        for seq in order:
            assert list(seq) == sorted(seq, key=lambda x: {'para': 0, 'd58': 1, 'pb': 2}[x]), seq
        # each reuse span lies in its own section
        self.span_unit = {}
        for s in sections:
            for m in re.finditer(r'data-m="([\d,]+)"', s['html'] + ''.join(n['html'] for n in s['notes'])):
                for x in m.group(1).split(','): self.span_unit.setdefault(int(x), set()).add(s['id'])

    def reuse_row(self, r):
        """A data.json row in the reuse-table shape. Rows on a margin or not placed keep an empty 'at' and a 'where'."""
        at = self.reuse_at.get(r['id'], [])
        if r['where'] in ('m', ''):
            assert not at; where = 'margin' if r['where'] == 'm' else 'unplaced'
        else:
            assert len(at) == 1 and at[0][0] == r['where'] and self.span_unit[r['id']] == {r['sec']}, (r['id'], at, r['where'])
            where = None
        row = {'id': r['id'], 'unit': r['sec'], 'at': at}
        if where: row['where'] = where
        row.update({'family': r['fam'], 'work': r['work'], 'locus': r['locus'], 'page': r['page'], 'inNote': r['note'], 'label': r['label'],
                    'confidence': r['conf'], 'status': r['status'], 'step': r['step'], 'passage': r['vp'], 'source': r['sp']})
        if r.get('fr'): row['french'] = r['fr']
        row['reason'] = r['reason']; row['links'] = r['links']
        for k, n in (('ew', 'earliest'), ('near', 'nearer'), ('qa', 'quoting'), ('noteref', 'noteRef'), ('part', 'sourcePart')):
            if r.get(k): row[n] = r[k]
        if r.get('audit'): row['audit'] = r['audit']
        if r.get('labelCheck'): row['labelCheck'] = r['labelCheck']
        if r.get('locusCheck'): row['locusCheck'] = r['locusCheck']
        return row


def restore_pb_spaces(sections, frm, to):
    """The working editions dropped the space between two words where a page break falls: "de<pb>régler" made the text read
    "derégler". Each break written in data.json with template `frm` is written again with template `to`, after a space where
    the characters on both sides of it (tags aside) are not spaces, the one before is not a hyphen, apostrophe or opening
    bracket, and the one after is not a comma, full stop or closing bracket. Returns the number of spaces restored.
    Used by tools/migrate_pb_spaces.py."""
    rx = re.compile(re.escape(frm).replace(r'\{vol\}', '(?P<vol>[^:<]*?)', 1).replace(r'\{vol\}', '(?P=vol)')
                    .replace(r'\{scan\}', r'(?P<scan>\d+)').replace(r'\{printed\}', '(?P<printed>[^<]*?)'))
    n = [0]
    def fix(h):
        assert len(rx.findall(h)) == h.count('class="pb"'), h[:80]
        out = []; last = 0
        for m in rx.finditer(h):
            # the space goes after the last character before the break, inside the tags that close there
            j = m.start() - len(re.search(r'(?:<[^>]*>)*$', h[:m.start()]).group(0))
            pre = html.unescape(h[:j][-12:])[-1:]
            post = html.unescape(re.sub(r'^(?:<[^>]*>)+', '', h[m.end():])[:12])[:1]
            space = bool(pre and post and not pre.isspace() and not post.isspace() and pre not in "-'’(" and post not in ',.)')
            n[0] += space
            g = m.groupdict()
            out += [h[last:j], ' ' if space else '', h[j:m.start()],
                    to.replace('{vol}', g.get('vol') or '').replace('{scan}', g['scan']).replace('{printed}', g['printed'])]
            last = m.end()
        return ''.join(out) + h[last:]
    for s in sections:
        k = s['html'].count('class="pb"'); s['html'] = fix(s['html']); assert s['html'].count('class="pb"') == k
        for nt in s['notes']: nt['html'] = fix(nt['html'])
    return n[0]


def apply_row_edits(rows, edits):
    """Corrections (corrections.json, rowEdits) to reuse rows of data.json: label, status (rejected: the viewer does not show
    the row), audit (a verdict and reason), labelCheck (a label changed by the label check), locus and locusCheck (a corrected
    locus and the one it replaces). Rows are named by id."""
    by = {r['id']: r for r in rows}
    for e in edits:
        r = by[e['id']]
        if 'label' in e: r['label'] = e['label']
        if 'status' in e: r['status'] = e['status']
        if 'audit' in e: r['audit'] = e['audit']
        if 'labelCheck' in e: r['labelCheck'] = e['labelCheck']
        if 'locus' in e: r['locus'] = e['locus']
        if 'locusCheck' in e: r['locusCheck'] = e['locusCheck']


def apply_note_moves(sections, rows, moves):
    """Corrections (editions/<ed>/corrections.json, noteMoves): footnotes the working edition attached to the wrong section.
    Each move names a note by its section and index in data.json (with any continuation notes that follow it) and the
    section whose call it answers. A note moved back to the section before goes after that section's notes; a note moved
    forward goes before them. Reuse rows marked inside a moved note go with it (their unit changes); so do the 1773 changes
    marked there. Returns {row id: new unit} for the rows that moved and {(unit, note index): (unit, note index)} for
    every note of the sections involved, from data.json's numbering to the corrected one."""
    by = {s['id']: s for s in sections}; order = {s['id']: i for i, s in enumerate(sections)}
    old = {}
    take = collections.defaultdict(set); add_back = collections.defaultdict(list); add_fwd = collections.defaultdict(list)
    for m in moves:
        src = by[m['from']]; idx = [m['note']] + m.get('cont', [])
        assert all(0 <= i < len(src['notes']) for i in idx), m
        assert src['notes'][m['note']]['mark'] == m['mark'], (m, src['notes'][m['note']]['mark'])
        take[m['from']] |= set(idx)
        notes = [src['notes'][i] for i in idx]
        (add_back if order[m['to']] < order[m['from']] else add_fwd)[m['to']].append((m['from'], m['note'], notes))
    moved_rows = {}
    for sid, idx in take.items():
        for i in idx:
            h = by[sid]['notes'][i]['html']
            for rid in re.findall(r'data-m="([\d,]+)"', h):
                for x in rid.split(','): moved_rows[int(x)] = None
    dest = {}; vmove = []
    for m in moves:
        src = by[m['from']]; idx = [m['note']] + m.get('cont', [])
        for i in idx:
            for rid in re.findall(r'data-m="([\d,]+)"', src['notes'][i]['html']):
                for x in rid.split(','): dest[int(x)] = m['to']
        # a 1773 change marked only inside the moved note goes with it
        inside = set(v for i in idx for v in re.findall(r'data-v="([^"]+)"', src['notes'][i]['html']))
        rest = ' '.join([src['html']] + [n['html'] for k, n in enumerate(src['notes']) if k not in idx])
        for vid in inside:
            assert 'data-v="%s"' % vid not in rest, (m, vid)
            vmove.append((m['from'], m['to'], vid))
    for f, t, vid in vmove:
        v = next(v for v in by[f]['vars'] if v['id'] == vid); by[f]['vars'].remove(v); by[t]['vars'].append(v)
    for sid in set(take) | set(add_back) | set(add_fwd):
        for i, n in enumerate(by[sid]['notes']): old[id(n)] = (sid, i)
    for sid in set(take) | set(add_back) | set(add_fwd):
        s = by[sid]; keep = [n for i, n in enumerate(s['notes']) if i not in take.get(sid, set())]
        fwd = [n for _, _, ns in sorted(add_fwd.get(sid, []), key=lambda x: (order[x[0]], x[1])) for n in ns]
        back = [n for _, _, ns in sorted(add_back.get(sid, []), key=lambda x: (order[x[0]], x[1])) for n in ns]
        s['notes'] = fwd + keep + back
    nmap = {}
    for sid in set(take) | set(add_back) | set(add_fwd):
        for i, n in enumerate(by[sid]['notes']):
            if id(n) in old: nmap[old[id(n)]] = (sid, i)
    # rows anchored in a note record its index in 'where': the note's new unit and index (rows inside a moved note move with it)
    for r in rows:
        w = r.get('where', '')
        if w.startswith('n') and (r['sec'], int(w[1:])) in nmap:
            u, i = nmap[(r['sec'], int(w[1:]))]; r['sec'], r['where'] = u, 'n%d' % i
        assert r['id'] not in dest or r['sec'] == dest[r['id']], r['id']
    return dest, nmap


def write_text(ed, titles, units):
    dump({'format': 'nle-text/1', 'edition': ed, 'titles': titles, 'units': units}, os.path.join(ROOT, 'editions', ed, 'text.json'))


def load_pass(ed, name):
    """A later pass that replaces part of what the working edition holds: editions/<ed>/passes/<name>.json, or None."""
    p = os.path.join(ROOT, 'editions', ed, 'passes', name + '.json')
    return load(p) if os.path.exists(p) else None


def write_tables(ed, tables, texts, steps, description, extra=None):
    """One reuse table per source text, in the order of `texts`. Returns the catalogue entries and the number of
    working-edition rows replaced by passes.
    A text with a pass (editions/<ed>/passes/<text id>.json) takes the pass's rows and table header, and the pass's
    text layer description; the working edition's rows for that text go to editions/<ed>/provenance/superseded/.
    Rows of editions/<ed>/passes/additions.json are added to the table they name (field table), after its other rows."""
    rdir = os.path.join(ROOT, 'reuse'); sdir = os.path.join(ROOT, 'editions', ed, 'provenance', 'superseded')
    os.makedirs(rdir, exist_ok=True)
    for f in os.listdir(rdir):
        if f.startswith(ed + '__'): os.remove(os.path.join(rdir, f))
    if os.path.isdir(sdir):
        for f in os.listdir(sdir): os.remove(os.path.join(sdir, f))
    out = []; replaced = 0
    # attributions (editions/<ed>/passes/attributions.json): rows where the author names the source for the passage
    A = load_pass(ed, 'attributions'); att = {}
    for a in (A or {}).get('attributions', []):
        k = (a['text'], a['unit'], a['page'], a['passage'], a['source']); assert k not in att, k; att[k] = a
    ADD = load_pass(ed, 'additions'); adds = collections.defaultdict(list)
    for r in (ADD or {}).get('rows', []):
        r = dict(r); adds[r.pop('table')].append(r)
    used = set()
    def attribute(tid, rows):
        for r in rows:
            a = att.get((tid, r['unit'], r['page'], r['passage'], r['source']))
            if a:
                r['attributed'] = {k: a[k] for k in ('form', 'cue', 'cuePart', 'confidence', 'reason', 'review') if k in a}
                used.add((tid, r['unit'], r['page'], r['passage'], r['source']))
    for t in texts:
        rows = sorted(tables.get(t['id'], []), key=lambda r: r['id'])
        P = load_pass(ed, t['id'])
        if not rows and not P and not adds.get(t['id']): continue
        path = 'reuse/%s__%s.json' % (ed, t['id'])
        head = {'format': 'nle-reuse/1', 'from': ed, 'to': t['id']}
        head.update((extra or {}).get(t['id'], {}))
        if P:
            if rows:
                dump({'format': 'nle-reuse/1', 'from': ed, 'to': t['id'], 'supersededBy': 'editions/%s/passes/%s.json' % (ed, t['id']),
                      'steps': {str(k): steps[k] for k in sorted({r['step'] for r in rows}, key=str)}, 'description': description,
                      'rows': rows}, os.path.join(sdir, '%s__%s.json' % (ed, t['id'])))
                replaced += len(rows)
            head.update(P['table']); head['rows'] = P['rows']
            if P.get('textLayer'): t['layer'] = P['textLayer']
        else:
            head['steps'] = {str(k): steps[k] for k in sorted({r['step'] for r in rows}, key=str)}
            head['description'] = description
            head['rows'] = rows
        if adds.get(t['id']):
            ar = adds.pop(t['id']); head['rows'] = head['rows'] + ar
            head['steps'] = dict(head.get('steps', {}), **{s: ADD['steps'][s] for s in sorted({r['step'] for r in ar})})
            head['addedSteps'] = sorted({r['step'] for r in ar})   # the viewer's ?asbuilt=1 leaves these rows out
        attribute(t['id'], head['rows'])
        dump(head, os.path.join(ROOT, path))
        e = {'path': path, 'from': ed, 'to': t['id'], 'rows': len(head['rows'])}
        if 'toLayer' in head: e['toLayer'] = head['toLayer']
        out.append(e)
    assert used == set(att), 'attributions with no row: %s' % sorted(set(att) - used)[:5]
    assert not adds, 'additions for tables the edition does not have: %s' % sorted(adds)
    return out, replaced


def update_catalogue(edition, texts, reuse):
    """Add or replace the edition, the source texts it names, and its reuse tables.
    The result does not depend on the order the converters run in: tables follow the order of the editions,
    texts the order in which the tables first name them; a text named by two projects keeps both sigla.
    Texts that no reuse table names any more are dropped. A text already in the catalogue keeps its entry (fields added or
    edited since, such as first and original, are not overwritten); a converter only adds its sigla."""
    cp = os.path.join(ROOT, 'catalogue.json'); cat = load(cp)
    eds = cat['editions']; i = next((k for k, e in enumerate(eds) if e['id'] == edition['id']), None)
    if i is None: eds.append(edition)
    else: eds[i] = edition
    have = {t['id']: t for t in cat['texts']}
    for t in texts:
        old = have.get(t['id'], {})
        new = dict(old) if old else dict(t)
        for k, v in t.items(): new.setdefault(k, v)
        new['sigla'] = sorted(set(old.get('sigla', [])) | set(t['sigla']))
        have[t['id']] = new
    rank = {e['id']: k for k, e in enumerate(eds)}
    cat['reuse'] = sorted([c for c in cat['reuse'] if c['from'] != edition['id']] + reuse, key=lambda c: rank[c['from']])
    # a source text stays in the catalogue while a reuse table names it; an edited text is listed under editions
    named = []
    for c in cat['reuse']:
        if c['to'] not in rank and c['to'] not in named: named.append(c['to'])
    cat['texts'] = [have[n] for n in named]
    with open(cp, 'w', encoding='utf-8') as f:
        json.dump(cat, f, ensure_ascii=False, indent=2); f.write('\n')


def provenance(ed, src, inputs, note='', script=''):
    d = os.path.join(ROOT, 'editions', ed, 'provenance'); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'README.md'), 'w', encoding='utf-8') as f:
        f.write('# Provenance\n\nConverted by `tools/%s.py` from `%s`:\n\n| File | Bytes | SHA-256 |\n|---|---|---|\n' % (script or 'convert_' + ed.replace('-', '_'), src))
        for n, p in inputs: f.write('| `%s` | %d | `%s` |\n' % (n, os.path.getsize(p), sha(p)))
        if note: f.write('\n' + note + '\n')
