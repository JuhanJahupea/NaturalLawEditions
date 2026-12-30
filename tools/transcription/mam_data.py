# Build the data of the Marcus Aurelius edition from Moore and Silverthorne's text in the Liberty Fund XML (OLL title 2133).
# Usage: python3 tools/transcription/mam_data.py <out dir>
# Reads work/aurelius/oll/Aurelius_1464.xml and the djvu OCR of the ECCO film of 1742 in work/aurelius/ia/. Writes <out>/data.json
# (sections, titles) and <out>/report.json.
# The text is Glasgow 1742, the first edition (editions/aurelius-meditations-1742/provenance/PLAN.md). Kept: the title page, the
# Introduction with the life of the emperor, Books I-XII by article, the errata, the Maxims of the Stoics, Gataker's Apology, with the
# translators' footnotes, with the marks 1742 prints (*, †, §, **, ... and the letters of the Maxims; provenance/marks-1742.json, read
# on the page images, since 1.1; MAM_EDMARKS=1 keeps the editors' marks). Left out: the editors' introduction, note on the text,
# acknowledgments, endnotes (arabic numbers), their footnote on the errata and their bracketed page references in the errata, the
# note to IX.37 they made from the third erratum, the bibliography and the index. The translators' own square brackets (words not in the Greek) are kept.
# The 1742 page breaks are the editors' <pb ed="1741"> (sic). Each page is placed on its leaf of the ECCO film by the OCR (word
# pairs shared with the leaf). Pages without a number: the title page, the errata leaf and the advertisement, named in brackets.
# The advertisement on the last leaf is not in the XML: it is read from the film (ADV below).
import collections, html, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'aurelius')
OUT = sys.argv[1]
report = collections.defaultdict(list)
XML = 'Aurelius_1464.xml'; PRE = 'lfHutcheson'
IA = 'bim_eighteenth-century_the-meditations-of-the-e_marcus-aurelius-emperor_1742'
MIN = 300   # a paragraph under MIN characters joins the next (the Introduction, the Maxims, the Apology)
ROMAN = 'I II III IV V VI VII VIII IX X XI XII'.split()
BOOKS = set(ROMAN)
# div id -> (division, chapter). The twelve books are divided by the translators' articles (labels in the text).
MAP = {'014': ('Tit', '0'), '015': ('Life', '0'), '028': ('Err', '0'), '029': ('Max', '0'), '030': ('Max', '1'), '031': ('Max', '2'),
       '032': ('Apol', '0')}
for k, r in enumerate(ROMAN): MAP['%03d' % (16 + k)] = (r, '0')
TITLES = {'Tit': 'Title page', 'Life': 'Introduction, containing some of the most memorable passages, preserv’d, of the Life of the Emperor Marcus Antoninus',
          'Err': 'Errata', 'Max': 'Maxims of the Stoics', 'Max.0': 'Introduction', 'Max.1': 'I. Of God, Providence, and the Love of God',
          'Max.2': 'II. Of Man; and the social duties and affection to men, as, by nature, our kinsmen', 'Apol': 'Gataker’s Apology',
          'Adv': 'Advertisement'}
for r in ROMAN: TITLES[r] = 'Book %s' % r
SINGLE = {'Tit', 'Err', 'Adv'}
KIND = {'Tit': 'title', 'Err': 'front', 'Adv': 'front'}
UNNUM = {'Tit': '[title]', 'Err': '[errata]', 'Adv': '[advertisement]'}   # pages without a number
FIRST = {'Life': '1'}   # the first page of the Introduction, p. [1]
# The advertisement of the last leaf (leaf 311 of the film), read from the image: it is not in the XML.
ADV = ('The Printer gives this public notice, that the Translation of ANTONINUS, will be followed by another, of the DISSERTATIONS OF '
       'EPICTETUS preserved by <i>Arrian</i>, and not yet in English: A considerable part of it is already finished; and the whole will '
       'ere long be published.')
# Slips of the XML (provenance/PLAN.md, step 1): (unit, old, new), each old string once in the unit (text or a note).
FIX = [
    # slips of the XML, read in the OCR of the text and on the page images
    ('V.3', 'under[xnvalue', 'undervalue'),
    ('Life.47', 'B.= I. 14', 'B. I. 14'),
    ('VI.55', 'the sailorsr the other', 'the sailors, or the other'),
    ('II.5', 'withsout', 'without'),   # “withs-” at the foot of p. 65
    ('V.17', '’tisimpossible', '’tis impossible'),   # no space after the note in the XML
    ('Err', 'behave with &amp;”', 'behave with,”.'),
    ('Err', 'who, perhaps. 223', 'who, perhaps, 223'),
    # the 1742 spelling, changed in the Liberty Fund text (mam_qc.py: two or three witnesses agree; mam_sheet.py: read on the page)
    ('Life.29', 'early atchievements', 'early atchievments'),
    ('Life.47', 'ministering', 'ministring'),
    ('I.8', 'somehow', 'some how'),
    ('I.13', 'headach', 'head-ach'),
    ('II.14', 'shortest lives', 'shortest liver'),
    ('III.14', 'ancient Greeks', 'antient Greeks'),
    ('IV.3', 'noisy echo', 'noisy eccho'),
    ('IV.20', 'further than its', 'further then its'),
    ('V.28', 'armpits', 'arm-pits'),
    ('VI.15', 'immediately out', 'immediatly out'),
    ('VIII.47', 'anything', 'any thing'),
    ('IX.23', 'a separate interest', 'a seperate interest'),
    ('IX.28', 'somehow', 'some how'),
    ('X.8', 'same jaw and', 'same jaws and'),
    ('X.10', 'the behavior of', 'the behaviour of'),
    ('X.8', 'themselves; selves; as', 'themselves; as'),
    # found by the slips readings (provenance/PLAN.md, step 7), read on the 1742 page image
    ('VIII.3', 'Alexander, Caius Pompey', 'Alexander, Caius, Pompey'),
    ('VIII.7', 'which ‡ cannot', 'which cannot'),   # the XML prints the mark before its note call
    ('X.8', '(<i>f</i> )', '(<i>f</i>)'),   # a thin space in the XML
    ('X.30', 'practiced', 'practised'),
    ('X.31', 'Tropaiophorus', 'Tropaeophorus'),
    ('X.34', 'the forest breed', 'the forrest breed'),
    ('X.35', 'a mill for', 'a miln for'),
    ('XII.36', 'denizen', 'denizon'),
]

TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)


def norm(t):
    t = unicodedata.normalize('NFC', t)
    return t.replace('\u200a', '').replace('\u2009', ' ').replace('\xa0', ' ').replace('\u2002', ' ').replace('\u2003', ' ')


class Para:
    def __init__(self, target, page):
        self.target = target; self.start = page; self.end = page; self.items = []; self.notes = []

    def text(self): return ''.join(x[1] for x in self.items if x[0] == 'c')


def errata_text(inner):
    """An erratum of the 1742 list: its label (page and line) and its correction; the editors' "[this edition: ...]" cut."""
    inner = inner.replace('&#x005B;', '[').replace('&#x005D;', ']')
    lab = re.search(r'<label[^>]*>(.*?)</label>', inner, re.S).group(1).strip()
    rest = re.sub(r'<label[^>]*>.*?</label>', '', inner, count=1, flags=re.S)
    rest = re.sub(r'</?p>', '', rest).strip()
    n = len(re.findall(r'\[this edition:[^\]]*\]', rest)); report['editors’ page references cut from the errata'].append(n)
    rest = re.sub(r'\s*\[this edition:[^\]]*\]', '', rest).strip()
    rest = re.sub(r'^((?:<[^>]+>)*[^<]*?\.(?:</hi>)?)\.', r'\1', rest)   # "ult.</hi>. others" -> "ult.</hi> others"
    if rest.startswith('.'): rest = rest[1:].strip()
    return lab + '. ' + rest + ' '


def parse():
    s = open(os.path.join(W, 'oll', XML), encoding='utf-8').read()
    s = s.replace('&ad;', 'A. D.')
    a = s.find('<div type="originalcontent"'); b = s.find('<div type="notes" id="%s_div_033"' % PRE)
    x = s[a:b]
    paras = []; cur = [None]; target = [None]; page = [None]; ital = [0]; sc = [0]; histack = []; divstack = []
    note = [None]; in_head = [None]; verse = [False]; headnotes = []; heads = collections.defaultdict(list); seen_pg = collections.Counter()
    saved = [None]   # the page before an unnumbered leaf (the errata), taken up again after it
    toks = TOK.findall(x); k = 0

    def para():
        if note[0] is not None:
            p = Para(None, page[0]); note[0]['paras'].append(p); return p
        p = Para(target[0], page[0]); paras.append(p); cur[0] = p
        if headnotes and headnotes[0][0] == target[0]:
            for _, n in headnotes:
                p.notes.append(n); p.items.append(('note', len(p.notes) - 1)); report['note of a heading put on the first paragraph'].append(target[0])
            del headnotes[:]
        return p

    def close():
        if note[0] is not None: note[0]['cur'] = None; return
        if cur[0] is not None: cur[0].end = page[0]
        cur[0] = None

    def emit(ch):
        if note[0] is not None:
            p = note[0]['cur'] or para(); note[0]['cur'] = p
            p.items.append(('c', ch, bool(ital[0]))); return
        if in_head[0] is not None: in_head[0].append(ch); return
        if cur[0] is None:
            if not ch.strip(): return
            para()
        cur[0].items.append(('c', ch, bool(ital[0])))

    while k < len(toks):
        t = toks[k]; k += 1
        if t == '<!--endnote-->':
            ital[0], sc[0] = note[0]['saved']; n = note[0]; note[0] = None
            if n.get('head'): headnotes.append((target[0], n))
            continue
        if t.startswith('<!--'): continue
        if not t.startswith('<'):
            txt = norm(html.unescape(t)).replace('\n', ' ')
            if sc[0]: txt = txt.upper()
            for ch in txt: emit(ch)
            continue
        m = re.match(r'<(/?)(\w+)([^>]*?)(/?)>', t, re.S)
        cl, tag, attrs = m.group(1), m.group(2), m.group(3)
        at = dict(re.findall(r'(\w+)\s*="([^"]*)"', attrs))
        if tag == 'pb':
            if at.get('ed') == '1741':
                n = at['n']; seen_pg[n] += 1; assert seen_pg[n] == 1, n; page[0] = n
                while not toks[k].startswith('</pb'): k += 1
                k += 1
                assert note[0] is None and in_head[0] is None, n
                if cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('pb', n))
                elif cur[0] is not None: cur[0].start = n
            continue
        if tag == 'div':
            if cl:
                if divstack: divstack.pop()
                continue
            did = at.get('id', '')[-3:] if at.get('id', '').startswith(PRE + '_div_') else None
            divstack.append(did)
            if did in MAP:
                close(); target[0] = MAP[did] if MAP[did][0] not in BOOKS else (MAP[did][0], None)
                if MAP[did][0] in UNNUM: saved[0] = page[0]; page[0] = UNNUM[MAP[did][0]]
                elif saved[0] is not None: page[0] = saved[0]; saved[0] = None
                if MAP[did][0] in FIRST: page[0] = FIRST[MAP[did][0]]
            continue
        if tag == 'note' and not cl:
            depth = 1; j = k; body = []
            while depth:
                y = toks[j]; j += 1
                if re.match(r'<note\b', y): depth += 1
                elif y.startswith('</note'): depth -= 1
                if depth: body.append(y)
            k = j; inner = ''.join(body)
            if at.get('type') == 'endnote':
                assert target[0] and target[0][0] == 'Err', at
                toks[k:k] = TOK.findall(errata_text(inner)); continue
            lab = re.search(r'<label[^>]*>(.*?)</label>', inner, re.S)
            lab = html.unescape(re.sub(r'<[^>]+>', '', lab.group(1))).strip().rstrip('.').strip() if lab else ''
            body_t = html.unescape(re.sub(r'<[^>]+>', '', inner))
            if re.search(r'Eds\.\s*$', body_t.strip()):
                report['editors’ footnote dropped'].append(body_t.strip()[:80]); continue
            if 'target="e0003"' in inner:   # IX.37 "Others thus read the text": the editors' note, made from the third erratum. 1742
                # prints these words only in the errata (p. 223, "note. line ult."); pp. 223-24 have no such note and no call for it
                report['the editors’ note made from the third erratum, dropped'].append(body_t.strip()[:80]); continue
            if not re.fullmatch(r'[*†‡§]+|[a-z]', lab): report['note with an odd label'].append(lab)
            inner = re.sub(r'<label[^>]*>.*?</label>', '', inner, count=1, flags=re.S)
            n = {'mark': lab, 'paras': [], 'cur': None}
            if in_head[0] is not None:
                n['head'] = True
            else:
                if cur[0] is None: para()
                cur[0].notes.append(n); cur[0].items.append(('note', len(cur[0].notes) - 1))
            n['saved'] = (ital[0], sc[0]); ital[0] = sc[0] = 0; note[0] = n
            toks[k:k] = TOK.findall(inner) + ['<!--endnote-->']
            continue
        if tag == 'ref':
            if at.get('target') in ('e0001', 'e0002'):   # the editors' link to an erratum they took in: its words stay
                j = k
                while not toks[j].startswith('</ref'): j += 1
                del toks[j]; report['erratum taken in by the editors (their link dropped, the words kept)'].append(at['target']); continue
            if at.get('target') == 'e0004':   # the words of the fourth erratum, which the editors put into the note of X.8: not 1742's note
                report['erratum’s words put into a note by the editors, dropped'].append(at['target'])
            elif at.get('type') == 'endnote': report['editors’ endnote calls dropped'].append(1)
            while not toks[k].startswith('</ref'): k += 1
            k += 1
            continue
        if tag == 'hi':
            if cl:
                r = histack.pop()
                if r == 'ital': ital[0] -= 1
                elif r in ('sc', 'csc'): sc[0] -= 1
                continue
            r = at.get('rend', 'other'); histack.append(r)
            if r == 'ital': ital[0] += 1
            elif r in ('sc', 'csc'): sc[0] += 1
            continue
        if tag == 'label':
            body = []
            while not toks[k].startswith('</label'): body.append(toks[k]); k += 1
            k += 1
            lt = html.unescape(re.sub(r'<[^>]+>', '', ''.join(body))).strip()
            if note[0] is None and in_head[0] is None and target[0] and target[0][0] in BOOKS:
                assert re.fullmatch(r'\d+\.', lt), lt
                close(); target[0] = (target[0][0], lt.rstrip('.'))
            elif note[0] is None: report['label skipped'].append((target[0], lt))
            continue
        if tag == 'head':
            if note[0] is not None: continue
            if not cl: close(); in_head[0] = []; continue
            ht = re.sub(r'\s+', ' ', ''.join(in_head[0])).strip(); in_head[0] = None
            heads[target[0]].append(ht); close(); continue
        if tag == 'subhead' and in_head[0] is not None:
            in_head[0].append(' '); continue
        if tag == 'br':
            if in_head[0] is not None: in_head[0].append(' ')
            elif note[0] is None and cur[0] is not None: cur[0].items.append(('br',))
            continue
        if tag == 'l':
            if cl: continue
            if note[0] is not None:
                if note[0]['cur'] is not None and note[0]['cur'].text().strip(): note[0]['cur'].items.append(('br',))
                continue
            if verse[0] and cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('br',))
            elif note[0] is None: close()
            verse[0] = True; continue
        if tag == 'lg':
            if note[0] is None: close()
            verse[0] = not cl; continue
        if tag == 'trailer':   # FINIS
            if not cl:
                while not toks[k].startswith('</trailer'): k += 1
                k += 1
            continue
        if tag in ('p', 'closer', 'cit', 'bibl'):
            if note[0] is not None:
                if tag in ('p', 'bibl') and not cl and note[0]['cur'] is not None and note[0]['cur'].text().strip():
                    if tag == 'bibl': note[0]['cur'].items.append(('br',))
                    else: note[0]['cur'] = None
                continue
            if target[0] and target[0][0] == 'Tit':
                if cl and tag == 'p' and cur[0] is not None: cur[0].items.append(('br',))
                continue
            if tag == 'p' and verse[0]: continue
            if not cl or tag in ('p', 'closer'): close()
            continue
        if tag in ('figure', 'resource', 'figcaption', 'quote', 'date'): continue
        report['tag'].append(tag)
    close()
    assert not headnotes, headnotes
    return paras, heads


# ---------- OCR of the 1742 film ----------
def owords(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)-\s+(\w)', r'\1\2', t)
    return re.findall(r'[a-z]+', t)


def leaves():
    x = open(os.path.join(W, 'ia', IA + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    raw = [re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p) for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)]
    # the page number in the running head: a number among the first words of the leaf
    head = {}
    for i, ws in enumerate(raw):
        for w in ws[:12]:
            w = w.strip('[]().,;:|')
            if re.fullmatch(r'\d{1,3}', w) and abs(int(w) + 1 - i) <= 3: head.setdefault(w, i); break
    return [owords(html.unescape(' '.join(ws))) for ws in raw], head


def pairs(ws): return {(a, b) for a, b in zip(ws, ws[1:])}


paras, heads = parse()
paras.append(Para(('Adv', '0'), UNNUM['Adv']))   # the advertisement, from the film
paras[-1].items = [('raw', ADV)]
report['advertisement read from the film (leaf 311)'].append(1)
# the note marks 1742 prints (provenance/marks-1742.json, read on the page images: tools/transcription/mam_j23.py marks), page by
# page in the order of the calls, in place of the editors' marks (anew on each page of their edition)
MK = os.path.join(ROOT, 'editions', 'aurelius-meditations-1742', 'provenance', 'marks-1742.json')
if os.path.exists(MK) and not os.environ.get('MAM_EDMARKS'):
    MARKS = json.load(open(MK, encoding='utf-8'))['pages']; seen_mk = collections.Counter()
    for p in paras:
        pg = p.start
        for it in p.items:
            if it[0] == 'pb': pg = it[1]
            elif it[0] == 'note':
                n = p.notes[it[1]]; k = seen_mk[pg]; seen_mk[pg] += 1
                m = MARKS[pg][k]
                if m != n['mark']: report['note mark of 1742 for the editors\' mark'].append((pg, n['mark'], m))
                else: report['note mark of 1742 as the editors\''].append(pg)
                n['mark'] = m
    assert dict(seen_mk) == {pg: len(v) for pg, v in MARKS.items()}, 'the notes of a page and the marks read differ in number'
L, HEAD = leaves(); LP = [pairs(w) for w in L]
# the words of each page, from the text and the notes
pagew = collections.OrderedDict()
for p in paras:
    pg = p.start
    for it in p.items:
        if it[0] == 'pb': pg = it[1]
        elif it[0] == 'c' and pg is not None: pagew.setdefault(pg, []).append(it[1])
        elif it[0] == 'raw': pagew.setdefault(pg, []).append(re.sub(r'<[^>]+>', '', it[1]))
        elif it[0] == 'note' and pg is not None:   # a note is printed on the page of its call
            for q in p.notes[it[1]]['paras']: pagew.setdefault(pg, []).extend(c[1] for c in q.items if c[0] == 'c')
            pagew.setdefault(pg, []).append(' ')
order = list(pagew)
leaf_of = {}; prev = -1; low = []
for pg in order:
    if HEAD.get(pg) == prev + 1:   # the next leaf, whose running head the OCR reads with this number
        leaf_of[pg] = prev = prev + 1; report['pages placed by the running head'].append(pg); continue
    ws = pairs(owords(''.join(pagew[pg])))
    if not ws: continue
    cand = range(max(0, prev), min(len(L), prev + 12))
    sc_ = [(len(ws & LP[c]) / len(ws), c) for c in cand]; best = max(sc_)
    nxt = [x for x in sc_ if x[1] == prev + 1]
    if nxt and nxt[0][0] >= 0.15 and nxt[0][0] >= 0.5 * best[0]: best = nxt[0]   # the next leaf, unless another matches far better
    if best[0] < 0.15: low.append((pg, round(best[0], 2), best[1])); continue
    leaf_of[pg] = best[1]; prev = best[1]
for i, pg in enumerate(order):
    if pg in leaf_of: continue
    a = next((leaf_of[q] + (i - j) for j, q in reversed(list(enumerate(order[:i]))) if q in leaf_of), None)
    leaf_of[pg] = a; report['pages placed between neighbours'].append((pg, a))
report['pages placed'] = len(leaf_of)
report['pages with a weak OCR match'] = low
report['leaf steps other than 1'] = [(a, leaf_of[a], b, leaf_of[b]) for a, b in zip(order, order[1:]) if leaf_of[b] - leaf_of[a] != 1]

# ---------- units ----------
bytarget = collections.OrderedDict()
for p in paras:
    if p.target is None or p.target[1] is None: report['paragraph outside the map'].append(p.text()[:60]); continue
    if not p.text().strip() and not p.notes and not any(x[0] == 'raw' for x in p.items): continue
    bytarget.setdefault(p.target, []).append(p)
units = []; titles = dict(TITLES)
for (book, chap), ps in bytarget.items():
    if book in BOOKS:
        units.append({'id': '%s.%s' % (book, chap), 'book': book, 'chap': '0', 'para': chap, 'kind': 'section', 'paras': ps}); continue
    if book in SINGLE:
        units.append({'id': book, 'book': book, 'chap': '0', 'para': '0', 'kind': KIND[book], 'paras': ps}); continue
    groups = []; pend = []
    for p in ps:
        pend.append(p)
        if sum(len(q.text().strip()) for q in pend) >= MIN: groups.append(pend); pend = []
    if pend:
        if groups: groups[-1] += pend
        else: groups.append(pend)
    for n, g in enumerate(groups, 1):
        uid = '%s.%s.%d' % (book, chap, n) if book == 'Max' else '%s.%d' % (book, n)
        units.append({'id': uid, 'book': book, 'chap': chap, 'para': str(n), 'kind': 'section', 'paras': g, 'unnumbered': True})
for b in BOOKS:
    nums = [int(u['para']) for u in units if u['book'] == b]
    assert nums == list(range(1, len(nums) + 1)), (b, nums)
report['heads'] = {'%s.%s' % k: v for k, v in heads.items() if k}

# ---------- render ----------
ESC = {'&': '&amp;', '<': '&lt;', '>': '&gt;'}


def build(items):
    out = []; run = None

    def flush():
        if run:
            h = ''.join(ESC.get(c, c) for c in run[1])
            out.append('<i>%s</i>' % h if run[0] else h)
    for x in items:
        if x[0] == 'c':
            if run and run[0] == x[2]: run[1].append(x[1])
            else: flush(); run = [x[2], [x[1]]]
        else:
            flush(); run = None
            if x[0] == 'pb': out.append('\x00PB%s\x00' % x[1])
            elif x[0] in ('br', 'para'): out.append('\x00P\x00')
            elif x[0] == 'note': out.append('\x00N%d\x00' % x[1])
            elif x[0] == 'raw': out.append(x[1])
    flush()
    return ''.join(out)


# words the text prints with a hyphen inside a line: a hyphen at a page break in such a word is kept
TXT = ' '.join(''.join(c[1] if c[0] == 'c' else '|' for c in p.items) for p in paras)
HYPH = collections.Counter(m.group().lower() for m in re.finditer(r'[A-Za-z]+-[A-Za-z]+', TXT))
WORDS = collections.Counter(w.lower() for w in re.findall(r'[A-Za-z]+', TXT))


def page_hyphens(items, uid):
    """A word divided at a page break ("him-<pb>self"): the hyphen goes and the break follows the word, unless the text prints
    the word with a hyphen elsewhere and never without. A note call after a hyphen ("great-† grandfather") joins the two parts."""
    items = list(items); i = 0
    while i < len(items):
        x = items[i]
        if x[0] == 'pb' and i > 0 and items[i - 1][0] == 'c' and items[i - 1][1] == '-' and i + 1 < len(items) and items[i + 1][0] == 'c' and items[i + 1][1].isalpha():
            a = i - 1
            while a > 0 and items[a - 1][0] == 'c' and items[a - 1][1].isalpha(): a -= 1
            j = i + 1
            while j < len(items) and items[j][0] == 'c' and items[j][1].isalpha(): j += 1
            left = ''.join(c[1] for c in items[a:i - 1]); right = ''.join(c[1] for c in items[i + 1:j])
            # the break goes after the word, its punctuation and the space that follows
            while j < len(items) and items[j][0] == 'c' and not items[j][1].isspace(): j += 1
            if j < len(items) and items[j][0] == 'c' and items[j][1] == ' ': j += 1
            whole = (left + '-' + right).lower()
            if HYPH[whole] and not WORDS[(left + right).lower()]:
                report['hyphen at a page break kept (compound)'].append((uid, left + '-' + right)); i += 1; continue
            report['hyphen at a page break joined'].append((uid, left + right))
            pb = items[i]; del items[i]; del items[i - 1]
            items.insert(j - 2, pb); i = j - 1; continue
        if x[0] == 'note':
            a = i - 1
            while a >= 0 and items[a][0] == 'c' and items[a][1] == ' ': a -= 1
            b = i + 1
            while b < len(items) and items[b][0] == 'c' and items[b][1] == ' ': b += 1
            if a >= 0 and items[a][0] == 'c' and items[a][1] == '-' and b < len(items) and items[b][0] == 'c' and items[b][1].islower() and (a < i - 1 or b > i + 1):
                report['hyphen before a note call joined'].append(uid)
                items[i + 1:b] = []; items[a + 1:i] = []; i = a + 1
            # 1742 prints the call after an opening quotation mark or before a question mark (“† how”, “advantage † ?”): with the
            # call gone, the space that stood after the quotation mark or before the question mark goes too
            elif a >= 0 and items[a][0] == 'c' and items[a][1] in '“‘' and b > i + 1:
                report['space at a note call dropped'].append(uid); items[i + 1:b] = []
            elif a < i - 1 and b < len(items) and items[b][0] == 'c' and items[b][1] in '?!;:,.)' and b == i + 1:
                report['space at a note call dropped'].append(uid); items[a + 1:i] = []; i = a + 1
        i += 1
    return items


sections = []
for u in units:
    items = []; notes = []; pg = u['paras'][0].start
    for i, p in enumerate(u['paras']):
        if i:
            items.append(('para',))
            if p.start != u['paras'][i - 1].end and p.start is not None: items.append(('pb', p.start))
        base = len(notes)
        for x in p.items: items.append(('note', x[1] + base) if x[0] == 'note' else x)
        notes += p.notes
    while items and items[-1][0] == 'c' and not items[-1][1].strip(): items.pop()
    while items and items[0][0] == 'c' and not items[0][1].strip(): items.pop(0)
    items = page_hyphens(items, u['id'])
    h = build(items)
    h = re.sub(r' *\x00P\x00 *', '\x00P\x00', h); h = re.sub(r'(\x00P\x00)+', '\x00P\x00', h)
    nrecs = []
    for n in notes:
        nitems = []
        for i, q in enumerate(n['paras']):
            if i: nitems.append(('c', ' ', False))
            nitems += q.items
        nh = re.sub(r'\s+', ' ', build(nitems)).replace('\x00P\x00', ' / ').strip()
        nh = re.sub(r'\s*/\s*/\s*', ' / ', nh)
        nh = re.sub(r'\s*<i>\s*</i>\s*', ' ', nh).strip()
        nh = re.sub(r'<i>(\s+)', r'\1<i>', nh); nh = re.sub(r'(\s+)</i>', r'</i>\1', nh)
        nrecs.append({'mark': n['mark'], 'html': nh})
    # note calls: dropped from the text (the notes keep their order)
    h = re.sub(r'\x00N\d+\x00', '', h)
    h = re.sub(r'  +', ' ', h)
    pages = []

    def add(tok):
        leaf = leaf_of.get(tok)
        pages.append({'vol': 'MAM42', 'scan': leaf + 1 if leaf is not None else 0, 'printed': tok, 'leaf': leaf if leaf is not None else 0,
                      'z': 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA, leaf if leaf is not None else 0)})
    if pg is None: report['unit without a page'].append(u['id'])
    else: add(pg)

    def pbsub(m):
        add(m.group(1)); q = pages[-1]
        return '<span class="pb" data-pg="%s:%d"> p. %s </span>' % (q['vol'], q['scan'], q['printed'])
    # a break between two words: the space before it, none after
    def pbspace(m):
        before, after = h[:m.start()], h[m.end():]
        ws = bool(m.group(1) or m.group(3))
        return (' ' if ws and before and not before.endswith('\x00') and after and not after.startswith('\x00') else '') + '\x00PB%s\x00' % m.group(2)
    h = re.sub(r'(\s*)\x00PB([^\x00]+)\x00(\s*)', pbspace, h)
    h = re.sub(r'\x00PB([^\x00]+)\x00', pbsub, h)
    h = h.replace('\x00P\x00', '<span class="para"></span>')
    h = re.sub(r'\s*(<span class="para"></span>)\s*', r'\1', h)
    h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*(<span class="para"></span>)', r'\2\1', h).strip()
    h = re.sub(r'^(<span class="para"></span>)+', '', h); h = re.sub(r'(<span class="para"></span>)+$', '', h)
    h = re.sub(r'<i>(\s+)', r'\1<i>', h); h = re.sub(r'(\s+)</i>', r'</i>\1', h); h = re.sub(r'<i></i>', '', h)
    m_end = re.search(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*$', h)
    if m_end: h = h[:m_end.start()]; pages.pop(); report['page break at the end of a unit, moved on'].append(u['id'])
    seen = set(); pages[:] = [q for q in pages if not (q['printed'] in seen or seen.add(q['printed']))]
    for q in pages:
        if not q['scan']: report['page without a leaf'].append((u['id'], q['printed']))
    for kk, old, new in ([] if os.environ.get('MAM_NOFIX') else FIX):
        if kk == u['id']:
            parts = [h] + [n['html'] for n in nrecs]
            where = [j for j, y in enumerate(parts) if old in y]
            assert len(where) == 1 and parts[where[0]].count(old) == 1, (kk, old)
            if where[0] == 0: h = h.replace(old, new)
            else: nrecs[where[0] - 1]['html'] = nrecs[where[0] - 1]['html'].replace(old, new)
            report['slip of the XML corrected'].append((kk, old, new))
    rec = {'id': u['id'], 'book': u['book'], 'chap': u['chap'], 'para': u['para'], 'kind': u['kind'], 'html': h, 'notes': nrecs,
           'pages': pages, 'margin': '', 'citedBy': []}
    if u.get('unnumbered'): rec['unnumbered'] = True
    sections.append(rec)

assert os.environ.get('MAM_NOFIX') or len(report['slip of the XML corrected']) == len(FIX), [f for f in FIX if f not in report['slip of the XML corrected']]
ids = [s['id'] for s in sections]
dup = [k for k, v in collections.Counter(ids).items() if v > 1]
assert not dup, dup
os.makedirs(OUT, exist_ok=True)
json.dump({'sections': sections, 'titles': titles, 'rows': []}, open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({'leaf_of': leaf_of}, open(os.path.join(OUT, 'pages.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rep = {k: v for k, v in report.items()}
for k in ('editors’ endnote calls dropped', 'pages placed by the running head'): rep[k] = len(report[k])
json.dump(rep, open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
LN = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in sections)
print(len(sections), 'units', dict(collections.Counter(x['book'] for x in sections)), 'notes', sum(len(x['notes']) for x in sections),
      'page breaks', sum(x['html'].count('class="pb"') for x in sections))
print('length min/median/max', LN[0], LN[len(LN) // 2], LN[-1])
for k, v in rep.items():
    if k == 'heads': continue
    print(' ', k, len(v) if isinstance(v, (list, dict)) else v, (v[:8] if isinstance(v, list) else ''))
