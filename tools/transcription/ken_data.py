# ken_data.py: the reading text of Kennett's Pufendorf, The Law of Nature and Nations, 5th ed. London 1749 (siglum K49), from
# the checked page files (work/djng_en/tr/K49c, ken_apply_check.py), in reading order (ken_common.pages: the work by the counted
# page, which is the order of the printed numbers). Run with python3 -I.
# Writes:
#  - editions/pufendorf-de-jure-naturae-1688/provenance/english_kennett.json: the work, cut into the units of the Latin edition
#    (Tit, the book headings I.0.0, the chapter headings I.1.0 with the chapter's CONTENTS, the §§ I.1.1 ...), each unit with its
#    text (paragraphs on lines, page breaks as <N>), its notes and the page where it starts. ken_align.py builds the layer.
#  - work/djng_en/kennett_front.json: the parts kept in the work folder only: the title page, Barrow's dedication, Kennett's
#    preface with Barrow's paragraph, the ADVERTISEMENT, and Barbeyrac's prefatory discourse (Carew's English) with its contents
#    and notes, by section.
# Reading text: long s was read as s; italics, line breaks and the printer's space before ; : ? ! are dropped; a space before a
# comma is dropped; line-end hyphens are joined, except in a word the print also hyphenates inside a line; the quotation marks
# the print repeats at the head of each line of a quotation (“ and ‘) are kept at the first line only; spelling, capitals and
# misprints as printed. Note calls stand in the text as [a] (the author's references, above the rule) and [1] (Barbeyrac's
# notes, below the rule), as printed. A note goes to the unit where its call stands: on each page the notes are paired with the
# calls of the same mark in order; a note continued from the page before is joined to it; a note whose call is not found goes to
# the unit of the page's first call and is listed (unplaced). The notes are marked "Pufendorf" (above the rule) or "Barbeyrac"
# (below the rule; and all the notes of the discourse).
# Page marks: the printed page number (the last figure printed: 232[240] is 240, [521] is 521). The print numbers the pages of
# the work 1-883 with three faults (ken_common.printed); the pages follow the printed order.
# The print has no numeral VIII in Book IV chapter 12 (§ IX follows § VII): the text of the Latin § 8 is cut from the English § VII
# at the paragraph that answers it (SPLIT).
# In VI.2 the print follows Barbeyrac's order (his note on § 10: "Celui-ci est le 11. le suivant, le 12. & le dernier, le 10."):
# its §§ X, XI, XII are the Latin §§ 11, 12, 10. Each goes with the Latin § it translates (ORDER); its numeral stays as printed.
# Kennett follows the Latin in the other chapters where Barbeyrac's numbers differ (III.6, where Barbeyrac's §§ 4 and 5 are
# Latin §§ 5 and 4; VIII.6 and VIII.7, where he leaves out five §§; tools/transcription/djn_map.py): checked on the openings.
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ken_common import W, EDDIR, pages, printed, nfc
from praedae_align import en_sentences

ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII']
SPLIT = {'IV.12.7': ('Again, many do not scruple to acknowledge', 'IV.12.8')}
ORDER = {('VI', 2): {10: 11, 11: 12, 12: 10}}   # (book, chapter): {English §: Latin §}
# Note calls that the pairing by marks cannot settle, read on the page images (work/djng_en/notecheck, KEN_NOTES_PROMPT.md, Claude
# Opus, 2026-12-28; tools/transcription/ken_notecheck.py). Kinds:
#   ('text', scan, field, old, new, why): a slip of the page file (field 'body').
#   ('split', scan, field, mark, at, new mark, why): a note the transcription joined to the note before it, cut at the words `at`.
#   ('nonote', scan, call mark, nth, listed, why): the nth call of that mark on the page has no note of its own; it stays in the text
#       as printed; listed: it is a call no note answers (callsWithoutNote), else a further call of a note already paired.
#   ('pair', scan, call mark, nth, note scan, field, note mark, why): the nth call of that mark takes this note (a misprinted call,
#       or a note printed on the next page).
#   ('innote', scan, field, mark, host field, host mark, why): the note's call stands inside another note: the note goes with it.
#   ('nocall', scan, field, mark, why): the print has no call for the note (it stays unplaced, with the reason).
NOTEFIX = [
 ('text', 129, 'body', '<i>Words at</i> [^b]', '<i>Words at</i> b', 'the b of the side note "Xenophon\'s Words at b are inserted according to the Original" is not a call'),
 ('nonote', 148, '1', 1, True, 'a call printed before "Aristotle" that no note on the page answers; note 1 answers the second call 1'),
 ('nonote', 162, 'a', 1, True, 'a call printed after "Drunkenness" that no note on the page answers; note a (Arrian) answers the second call a'),
 ('innote', 299, 'notes', '*', 'notes', 'a', 'the call * stands inside the author\'s note a ("the * Interpretation of Matth. v. 25.")'),
 ('split', 346, 'bnotes', '2', 'Certaiuly such a Permission', '3', 'a paragraph printed after note 2 without a numeral (Certaiuly as printed) '
  'answers the call 3 after "People": it takes the mark of that call'),
 ('innote', 455, 'notes', '*', 'notes', 'a', 'the call * stands inside the author\'s note a, before "To retain Words that have been long abolished"'),
 ('nocall', 465, 'notes', 'b', 'the print has no call b on p. 325'),
 ('nonote', 476, '1', 2, False, 'the figure 1 after the call 8 points to part 1 of note 8'),
 ('nonote', 476, '2', 2, False, 'the figure 2 after the call 8 points to part 2 of note 8'),
 ('nonote', 476, '3', 2, False, 'the figure 3 after the call 8 points to part 3 of note 8'),
 ('nonote', 476, '4', 2, False, 'the figure 4 after the call 8 points to part 4 of note 8'),
 ('nonote', 476, '8', 2, False, 'a further call of note 8'),
 ('nonote', 476, '8', 3, False, 'a further call of note 8'),
 ('nonote', 476, '8', 4, False, 'a further call of note 8'),
 ('pair', 629, '3', 2, 629, 'bnotes', '4', 'the second call 3 (after "cambire") is a misprint for 4: note 4 answers it by content'),
 ('pair', 629, '4', 1, 629, 'bnotes', '5', 'after the misprinted 3 the calls run one behind the notes: the call 4 (after "Disjunction") takes note 5'),
 ('pair', 629, '5', 1, 630, 'bnotes', '5', 'the call 5 (before "Grotius") takes the note 5 printed at the head of p. 476'),
 ('nocall', 667, 'bnotes', '2', 'the print has no call 2 on p. 511'),
]
PB, PE, CB, CE = '\x01', '\x02', '\x03', '\x04'
st = collections.Counter()

def label(pg):
    """the digits of a printed page number for a <N> mark: the last figure printed"""
    m = re.findall(r'\d+', pg or '')
    return m[-1] if m else ''

def clean_line(s):
    s = nfc(s)
    s = re.sub(r'</?(?:i|sup)>', '', s)
    n0 = len(s)
    s = re.sub(r'[ \t]+([;:?!])', r'\1', s)
    s = re.sub(r'(?<=\w)[ \t]+,', ',', s)
    if len(s) != n0: st['printer\'s spaces dropped'] += n0 - len(s)
    return s

class Para:
    """a paragraph being built from lines: line-end hyphens joined, repeated quotation marks dropped"""
    def __init__(self, hyph, vocab):
        self.t = ''; self.qopen = False; self.hyph = hyph; self.vocab = vocab
    def add(self, line, pb=None):
        s = line.strip()
        if not s: return
        if s[0] in '“‘':
            if self.qopen and self.t:
                s = s[1:].lstrip(); st['repeated quotation marks dropped'] += 1
            else: self.qopen = True
        elif self.t: self.qopen = False
        k = 1 if s[:1] in '“‘' else 0
        for i, c in enumerate(s[k:], k):
            if c in '“‘': self.qopen = True
            elif c == '”' or (c == '’' and (i + 1 == len(s) or not s[i + 1].isalpha())): self.qopen = False
        mark = PB + pb + PE if pb else ''
        m = re.search(r'(\w+)-$', self.t)
        if m and re.match(r'[\w' + CB + ']', s):
            frag = m.group(1); nxt = re.match(r'[^\s' + CB + PB + ']*', s).group(0)
            nxt_w = re.sub(r'\W+$', '', nxt)
            keep = (frag + '-' + nxt_w).lower() in self.hyph and (frag + nxt_w).lower() not in self.vocab
            if keep: st['line-end hyphen kept (compound)'] += 1
            else: st['line-end hyphens joined'] += 1
            if mark:   # a word divided across two pages stands after the page mark
                self.t = self.t[:m.start(1)] + mark + self.t[m.start(1):]
            self.t = self.t[:-1] + ('-' if keep else '') + s
        else:
            self.t = (self.t + ' ' if self.t else '') + mark + s
    def text(self):
        return re.sub(r'\s+', ' ', self.t).strip()

def vocabularies(P):
    hyph, vocab = set(), set()
    for r in P:
        p = r['p']
        for t in [p.get('body', '')] + [n.get('text', '') for n in (p.get('notes') or []) + (p.get('bnotes') or [])]:
            t = re.sub(r'</?i>|\[\^[^\]]*\]|<<[^>]*>>', '', t)
            for line in t.split('\n'):
                body = line.rstrip()
                if body.endswith('-'): body = body[:-1]
                for w in re.findall(r"[A-Za-zÆæŒœ]+(?:-[A-Za-zÆæŒœ]+)+", body): hyph.add(w.lower())
                for w in re.findall(r"[A-Za-zÆæŒœ]+", re.sub(r'\w+-$', '', line.rstrip())): vocab.add(w.lower())
    return hyph, vocab

def notefix_pages(P):
    """the 'text' and 'split' fixes of NOTEFIX applied to the page files (copies)"""
    import copy
    by = {r['scan']: r for r in P}
    for fx in NOTEFIX:
        if fx[0] not in ('text', 'split') or fx[1] not in by: continue
        r = by[fx[1]]; r['p'] = copy.deepcopy(r['p']); p = r['p']
        if fx[0] == 'text':
            _, scan, field, old, new, why = fx
            assert p[field].count(old) == 1, fx; p[field] = p[field].replace(old, new); st['note calls fixed (page files)'] += 1
        else:
            _, scan, field, mark, at, nmark, why = fx
            i = next(i for i, n in enumerate(p[field]) if str(n.get('mark')) == mark); t = p[field][i]['text']
            assert t.count(at) == 1, fx; k = t.index(at)
            p[field][i] = dict(p[field][i], text=t[:k].rstrip()); p[field].insert(i + 1, {'mark': nmark, 'text': t[k:]})
            st['notes split'] += 1

def nth_call(calls, mark, nth):
    ks = [k for k, c in enumerate(calls) if c == mark]
    assert len(ks) >= nth, (mark, nth, calls); return ks[nth - 1]

def note_index(p, field, mark):
    ks = [i for i, n in enumerate(p.get(field) or []) if str(n.get('mark', '')).strip() == mark]
    assert len(ks) == 1, (field, mark); return ks[0]

def pair(p, fields, skip_calls=(), skip_notes=()):
    """the page's calls (in body order) paired with its notes of the given fields: returns ({call index: [(field, note index)]},
    [(field, note index)] not paired, [call index] without a note). For each field, its calls (figures for Barbeyrac's notes,
    letters and signs for the author's, a sign printed in one field only for that field) are aligned with its notes by their
    marks in order; between two matched pairs, calls and notes left over are paired in order (a mark misread on one side)."""
    import difflib
    calls = [c.strip() for c in re.findall(r'\[\^([^\]]{1,4})\]', p.get('body', ''))]
    marks = {f: [(i, str(n.get('mark', '')).strip()) for i, n in enumerate(p.get(f) or []) if n.get('mark') != 'cont' and (f, i) not in skip_notes]
             for f in fields}
    def field_of(c):
        inf = [f for f in fields if any(m == c for i, m in marks[f])]
        if len(inf) == 1: return inf[0]
        if len(fields) == 1: return fields[0]
        return 'bnotes' if c.isdigit() and 'bnotes' in fields else 'notes'
    out = collections.defaultdict(list); left = []; used = set()
    for f in fields:
        C = [(k, c) for k, c in enumerate(calls) if field_of(c) == f and k not in skip_calls]; N = marks[f]
        sm = difflib.SequenceMatcher(None, [c for k, c in C], [m for i, m in N], autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            n = min(i2 - i1, j2 - j1)
            for t in range(n):
                out[C[i1 + t][0]].append((f, N[j1 + t][0])); used.add(C[i1 + t][0])
                if op != 'equal': st['note paired by order (marks differ)'] += 1
            for t in range(n, j2 - j1): left.append((f, N[j1 + t][0]))
    for f, i in list(left):   # a note and a call of the same mark left over in different places (a sign set out of order)
        m = dict(marks[f])[i]
        k = next((k for k, c in enumerate(calls) if k not in used and k not in skip_calls and c == m), None)
        if k is not None: out[k].append((f, i)); used.add(k); left.remove((f, i))
    return out, left, [k for k in range(len(calls)) if k not in used and k not in skip_calls]

def note_text(t, hyph, vocab):
    pa = Para(hyph, vocab)
    for line in t.split('\n'): pa.add(clean_line(line))
    s = pa.text()
    s = re.sub(r'\[\^([^\]]{1,4})\]', r'[\1]', s)
    return s

class Builder:
    """walks the pages of one part and cuts the text into units at the markers"""
    def __init__(self, hyph, vocab, by):
        self.hyph, self.vocab, self.by = hyph, vocab, by
        self.units = collections.OrderedDict(); self.cur = None; self.para = None
        self.pending = None; self.page = None; self.notes_last = {}; self.unplaced = []; self.nocall = []
        self.callmap = {}; self.xcall = {}
    def start(self, uid, **kw):
        self.flush()
        u = self.units.setdefault(uid, {'id': uid, 'page': None, 'paras': [], 'notes': []})
        u.update(kw); self.cur = u; self.para = None
    def flush(self):
        if self.para is not None and self.para.text(): self.cur['paras'].append(self.para.text())
        self.para = None
    def newpara(self):
        self.flush()
    def line(self, s):
        if self.cur is None: self.start('_before')
        if self.para is None: self.para = Para(self.hyph, self.vocab)
        mark = None
        if self.pending is not None:
            if not self.cur['paras'] and not self.para.t: self.cur['page'] = self.pending
            else: mark = self.pending
            self.pending = None
        if self.cur['page'] is None: self.cur['page'] = self.page
        self.para.add(s, mark)
    def page_break(self, lab):
        self.page = lab; self.pending = lab

def run_part(P, hyph, vocab, unit_of, fields_by):
    """P: pages of a part in order; unit_of(marker, n, state) -> unit id or None; fields_by: {field: author}"""
    B = Builder(hyph, vocab, fields_by); state = {}
    allnotes = []
    for r in P:
        p = r['p']; scan = r['scan']
        lab = label(printed(r['page']) if r['part'] == 'text' else (p.get('page') or r['page']))
        B.page_break(lab)
        # notes of this page: continuations first, then pairing
        objs = {}
        for f, by in fields_by.items():
            for i, n in enumerate(p.get(f) or []):
                t = note_text(n.get('text', ''), hyph, vocab)
                if n.get('mark') == 'cont':
                    last = B.notes_last.get(f)
                    if last is not None:
                        last['text'] = (last['text'][:-1] + t) if re.search(r'\w-$', last['text']) else (last['text'] + ' ' + t)
                        last['pages'].append(lab); st['notes continued'] += 1
                    else: st['continued note with nothing before'] += 1
                    continue
                o = {'by': by, 'mark': str(n.get('mark', '')).strip(), 'sect': (n.get('sect') or '').strip(), 'text': t,
                     'pages': [lab], 'scan': scan, 'placed': True}
                objs[(f, i)] = o; allnotes.append(o); B.notes_last[f] = o
        # the fixes of NOTEFIX for this page
        calls0 = [c.strip() for c in re.findall(r'\[\^([^\]]{1,4})\]', p.get('body', ''))]
        skip_c, skip_n, forced, listed, innote, xnote = set(), set(), {}, [], [], []
        for fx in NOTEFIX:
            if fx[0] == 'nonote' and fx[1] == scan:
                k = nth_call(calls0, fx[2], fx[3]); skip_c.add(k)
                if fx[4]: listed.append((k, fx[5]))
                else: st['calls of a note already paired (NOTEFIX)'] += 1
            elif fx[0] == 'pair' and fx[1] == scan:
                k = nth_call(calls0, fx[2], fx[3]); skip_c.add(k)
                if fx[4] == scan: fi = (fx[5], note_index(p, fx[5], fx[6])); skip_n.add(fi); forced[k] = fi
                else: B.xcall[(fx[4], fx[5], fx[6])] = (scan, k)
                st['calls paired by NOTEFIX'] += 1
            elif fx[0] == 'pair' and fx[4] == scan and fx[1] != scan:
                xnote.append(((fx[5], note_index(p, fx[5], fx[6])), B.xcall[(fx[4], fx[5], fx[6])]))
                skip_n.add(xnote[-1][0])
            elif fx[0] == 'innote' and fx[1] == scan:
                fi = (fx[2], note_index(p, fx[2], fx[3])); skip_n.add(fi); innote.append((fi, (fx[4], note_index(p, fx[4], fx[5]))))
                st['notes placed with the note that holds their call'] += 1
        why_nocall = {(fx[2], fx[3]): fx[4] for fx in NOTEFIX if fx[0] == 'nocall' and fx[1] == scan}
        paired, left, nocall = pair(p, list(fields_by), skip_c, skip_n)
        for k, fi in forced.items(): paired[k] = [fi]
        for fi, (sc, k) in xnote:   # a note printed on this page for a call of an earlier page
            uid = B.callmap.get((sc, k))
            if uid: B.units[uid]['notes'].append(objs[fi]); st['calls paired by NOTEFIX (note on the next page)'] += 1
        calls_seen = []
        body = p.get('body', '')
        k = 0
        def callsub(m):
            nonlocal k
            s = CB + '%d:%d' % (scan, k) + CE; k += 1; return s
        body = re.sub(r'\[\^([^\]]{1,4})\]', callsub, body)
        marks = re.findall(r'\[\^([^\]]{1,4})\]', p.get('body', ''))
        lines = body.split('\n')
        mk = [re.fullmatch(r'<<([A-Z§]+)(?: (\d+))?>>', x.strip()) for x in lines]
        for li, line in enumerate(lines):
            m = mk[li]
            if m:
                key, n = m.group(1), (int(m.group(2)) if m.group(2) else None)
                if key == 'H' and next((x.group(1) for x in mk[li + 1:] if x), None) == 'BOOK': key = 'HBOOK'
                if key == 'P': B.newpara(); continue
                uid = unit_of(key, n, state, B)
                if uid: B.start(uid)
                else: B.newpara()
                continue
            s = clean_line(line)
            for c in re.findall(CB + r'(\d+):(\d+)' + CE, s):
                ci = int(c[1]); calls_seen.append(ci); B.callmap[(scan, ci)] = B.cur['id'] if B.cur else None
            B.line(s)
            if B.cur is None: continue
        # attach notes
        first_unit = B.callmap.get((scan, min(calls_seen))) if calls_seen else (B.cur['id'] if B.cur else None)
        host = {h: fi for fi, h in innote}
        for ci in sorted(calls_seen):
            for fi in paired.get(ci, []):
                B.units[B.callmap[(scan, ci)]]['notes'].append(objs[fi])
                if fi in host: B.units[B.callmap[(scan, ci)]]['notes'].append(objs[host.pop(fi)])
        left += list(host.values())   # a note whose host note found no call
        for fi in left:
            o = objs[fi]; o['placed'] = False
            if first_unit: B.units[first_unit]['notes'].append(o)
            rec = {'scan': scan, 'page': lab, 'by': o['by'], 'mark': o['mark'], 'unit': first_unit, 'start': o['text'][:60]}
            if (fi[0], o['mark']) in why_nocall: rec['why'] = why_nocall[(fi[0], o['mark'])]
            B.unplaced.append(rec)
        for ci in nocall:
            B.nocall.append({'scan': scan, 'page': lab, 'mark': marks[ci], 'unit': B.callmap.get((scan, ci))})
        for ci, why in listed:
            B.nocall.append({'scan': scan, 'page': lab, 'mark': marks[ci], 'unit': B.callmap.get((scan, ci)), 'why': why})
        B.callmarks = getattr(B, 'callmarks', {}); B.callmarks.update({(scan, i): mk for i, mk in enumerate(marks)})
    B.flush()
    return B

def render(B, fields_by):
    """the units' paragraphs with the sentinels turned into [mark] calls and <N> page marks"""
    out = []
    for uid, u in B.units.items():
        paras = []
        for t in u['paras']:
            t = re.sub(CB + r'(\d+):(\d+)' + CE, lambda m: '[%s]' % B.callmarks[(int(m.group(1)), int(m.group(2)))], t)
            t = re.sub(PB + r'(\d*)' + PE, lambda m: '<%s>' % m.group(1) if m.group(1) else '', t)
            t = re.sub(r'\s+', ' ', t).strip()
            paras.append(t)
        out.append({'id': uid, 'page': u['page'], 'paras': paras, 'notes': u['notes'], **{k: v for k, v in u.items() if k not in ('id', 'page', 'paras', 'notes')}})
    return out

def work(P, hyph, vocab):
    def unit_of(key, n, s, B):
        if key == 'HBOOK': return '_pre'   # the general title before a BOOK heading
        if key == 'H': return None
        if key == 'BOOK':
            s['book'] = n; s['chap'] = 0
            uid = '%s.0.0' % ROM[n - 1]
            if '_pre' in B.units:   # the general title goes into the book heading
                pre = B.units.pop('_pre'); B.flush(); B.cur = None
                B.start(uid); B.cur['paras'] += pre['paras']; B.cur['page'] = pre['page']; B.cur['notes'] += pre['notes']
                return None
            return uid
        if key == 'CHAP':
            s['chap'] = n; return '%s.%d.0' % (ROM[s['book'] - 1], n)
        if key == 'SUMMARY':
            return '%s.%d.0#summary' % (ROM[s['book'] - 1], s['chap'])
        if key == '§':
            b = ROM[s['book'] - 1]; m = ORDER.get((b, s['chap']), {}).get(n, n)
            if m != n: st['§ paired by the Latin (%s.%d)' % (b, s['chap'])] += 1
            return '%s.%d.%d' % (b, s['chap'], m)
        return None
    B = run_part(P, hyph, vocab, unit_of, {'notes': 'Pufendorf', 'bnotes': 'Barbeyrac'})
    U = render(B, None)
    # the summaries go into the chapter headings
    byid = collections.OrderedDict((u['id'], u) for u in U)
    for uid in [k for k in byid if k.endswith('#summary')]:
        s = byid.pop(uid); h = byid[uid.split('#')[0]]
        lines = ' '.join(s['paras'])
        items = re.split(r'(?<=[.?!:;\]]) (?=(?:<\d+>)?[IVXL]+[.,] )', lines)   # "II, & III." is one item
        h['contents'] = items; h['notes'] += s['notes']
        st['summary items'] += sum(1 for x in items if re.match(r'(?:<\d+>)?[IVXL]+[.,] ', x))
    # the split of IV.12.7
    for a, (phrase, b) in SPLIT.items():
        u = byid[a]; k = next(i for i, t in enumerate(u['paras']) if re.sub(r'<\d+>', '', t).startswith(phrase))
        new = {'id': b, 'page': None, 'paras': u['paras'][k:], 'notes': []}
        pre_pages = re.findall(r'<(\d+)>', ' '.join(u['paras'][:k]))
        new['page'] = pre_pages[-1] if pre_pages else u['page']
        u['paras'] = u['paras'][:k]
        calls = set(re.findall(r'\[([^\]]{1,4})\]', ' '.join(new['paras'])))
        # notes whose call stands in the part moved: by order of the calls in the unit
        allc = re.findall(r'\[([^\]]{1,4})\]', ' '.join(u['paras'] + new['paras']))
        nfirst = len(re.findall(r'\[([^\]]{1,4})\]', ' '.join(u['paras'])))
        keep, move = [], []
        for i, o in enumerate(u['notes']):
            (keep if i < nfirst else move).append(o)
        u['notes'], new['notes'] = keep, move
        items = list(byid.items()); i = [k for k, _ in items].index(a)
        items.insert(i + 1, (b, new)); byid = collections.OrderedDict(items)
        st['split'] += 1
    return list(byid.values()), B

def front(P, hyph, vocab):
    def unit_of(key, n, s, B):
        names = {'TITLE': 'title', 'DEDICATION': 'dedication', 'PREFACE': 'preface', 'BARROW': 'barrow', 'DCONTENTS': 'discourse-contents',
                 'DISCOURSE': 'discourse-title', 'ADVERTISEMENT': 'advertisement'}
        if key in names: return names[key]
        if key == 'SECT': return 'SECT %d' % n
        return None
    B = run_part(P, hyph, vocab, unit_of, {'notes': 'Barbeyrac', 'bnotes': 'Barbeyrac'})
    return render(B, None), B

def main():
    P = pages()
    assert all(r['p'] for r in P)
    notefix_pages(P)
    hyph, vocab = vocabularies(P)
    WK = [r for r in P if r['part'] == 'text']
    FR = [r for r in P if r['part'] != 'text']
    U, B = work(WK, hyph, vocab)
    F, BF = front(FR, hyph, vocab)
    T = json.load(open(os.path.join(EDDIR, 'text.json')))['units']
    lat = [u['id'] for u in T]
    mine = [u['id'] for u in U]
    extra = [x for x in mine if x not in lat]
    nolat = [x for x in lat if x not in mine]
    # the title page of the translation (scan 1) stands for the Latin Tit
    tp = next(u for u in F if u['id'] == 'title')
    units = [{'id': 'Tit', 'page': '[i]', 'text': '\n'.join(tp['paras']), 'notes': []}]
    words = collections.Counter()
    for u in U:
        rec = {'id': u['id'], 'page': u['page'] or '', 'text': '\n'.join(u['paras']),
               'notes': [{'by': o['by'], 'mark': o['mark'], 'sect': o['sect'], 'text': o['text'], 'pages': o['pages'], 'placed': o['placed']} for o in u['notes']]}
        if u.get('contents'): rec['contents'] = u['contents']
        units.append(rec)
        words['text'] += len(re.sub(r'<\d+>|\[[^\]]{1,4}\]', '', rec['text']).split())
        words['contents'] += sum(len(x.split()) for x in rec.get('contents', []))
        for o in u['notes']: words['notes ' + o['by']] += len(o['text'].split())
    counts = {'units': len(units), 'paragraphs': sum(len(u['paras']) for u in U), 'notes': collections.Counter(o['by'] for u in U for o in u['notes']),
              'notes unplaced': len(B.unplaced), 'calls without a note': len(B.nocall), 'words': dict(words), 'stats': dict(st)}
    counts['notes'] = dict(counts['notes'])
    out = {'format': 'ken-english/1',
           'source': ("Samuel Pufendorf, The Law of Nature and Nations, translated by Basil Kennett (Books V and VIII by the Reverend "
                      "Mr. Percivale and the Reverend Mr. Itchiner, as Kennett's preface says), with M. Barbeyrac's notes translated from "
                      "his fourth edition (the translator is not named; J. Barrow, who signs the dedication, says he added them), the fifth "
                      "edition, London 1749 (J. and J. Bonwicke and others). ECCO film on archive.org, "
                      "bim_eighteenth-century_the-law-of-nature-and-na_pufendorf-samuel-freih_1749."),
           'method': ("Vision transcription of the page images (Claude Sonnet), read a second time against the images (Claude Opus); "
                      "tools/transcription/TRANSCRIBE_PROMPT_KEN.md, CHECK_PROMPT_KEN.md, ken_apply_check.py, ken_qc.py, ken_data.py."),
           'note': ("Units are the Latin edition's (book.chapter.§). text: paragraphs on lines; <N>: a page break of the 1749 print (the "
                    "last figure printed). page: the page where the unit starts. contents: the chapter's CONTENTS (chapter headings). "
                    "notes: in the order of their calls; by: Pufendorf (the author's references, above the rule) or Barbeyrac (below "
                    "the rule); placed: false where the call was not found on the page (the note goes to the unit of the page's first "
                    "call). Tit: the title page of the translation."),
           'counts': counts, 'unplaced': B.unplaced, 'callsWithoutNote': B.nocall,
           'latinWithoutEnglish': [x for x in nolat if x != 'Tit'], 'englishNotLatin': extra, 'units': units}
    with open(os.path.join(EDDIR, 'provenance', 'english_kennett.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
    fr = {'format': 'ken-front/1', 'note': ("Parts of Kennett's Pufendorf (1749) kept out of the edition: the title page, Barrow's dedication, "
                                            "Kennett's preface (1703) with Barrow's paragraph, the ADVERTISEMENT, and Barbeyrac's prefatory "
                                            "discourse in Carew's English (contents, title, SECT 1-33, his notes). Reading text as in "
                                            "english_kennett.json."),
          'unplaced': BF.unplaced, 'callsWithoutNote': BF.nocall,
          'parts': [{'id': u['id'], 'page': u['page'] or '', 'text': '\n'.join(u['paras']),
                     'notes': [{'by': o['by'], 'mark': o['mark'], 'text': o['text'], 'pages': o['pages'], 'placed': o['placed']} for o in u['notes']]}
                    for u in F if u['id'] != '_before']}
    with open(os.path.join(W, 'kennett_front.json'), 'w', encoding='utf-8') as f:
        json.dump(fr, f, ensure_ascii=False, indent=0)
    print(json.dumps(counts, ensure_ascii=False))
    print('Latin units without English:', len(out['latinWithoutEnglish']), out['latinWithoutEnglish'][:10])
    print('English units not in the Latin:', extra)
    print('notes unplaced', len(B.unplaced), B.unplaced[:12])
    print('calls without a note', len(B.nocall), B.nocall[:12])
    print('front parts', [(u['id'], len(u['paras']), len(u['notes'])) for u in F])
    print('front unplaced', len(BF.unplaced), 'calls without note', len(BF.nocall))

if __name__ == '__main__':
    main()
