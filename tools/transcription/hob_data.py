# hob_data.py: build work/hobbes/data.json, the input of tools/convert_hobbes.py, from the EEBO-TCP text of the Head edition of
# Leviathan (A43998) and the changes made to it. Run with python3 -I.
# Usage: python3 -I tools/transcription/hob_data.py
#
# The text is the TCP text, cut into units by hob_shared.tcp_units(). Changes, each recorded as an item of the corrections layer:
#  1. the errata of 1651 (ERRATA below, from the errata leaf of the print, which the TCP keys), applied;
#  2. the readers' readings of the places hob_qc.py sent them (work/hobbes/qc/readings.json, when it is there);
#  3. the changes hob_qc.py makes by rule from the OLL text (work/hobbes/qc/resolve.json): gaps, unreadable stops, hyphens at
#     line ends, the ligatures æ and œ;
#  4. until the readers have read them, the places sent to the readers take the OLL reading ("provisional");
#  5. FIX below: corrections by hand;
#  2b. the parts read whole on the scans by Claude Opus (work/hobbes/read/out_w/T1-T3.json): the folded table of chapter 9 (I.9.3,
#     from "SCIENCE" to the binder's note, which stays), the contents (Cn) and the engraved title page (Fr). The reader's lines
#     are set against the TCP text word by word; each stretch that differs is a corrections item ("read whole on the scan"),
#     and the paragraph breaks of the part are those of the reader's lines (one box of the table, one heading of the contents,
#     one group of engraved words to a paragraph). The table's depths are not kept: the text has no indents.
# Page breaks are the TCP's, with the film's repeated pages left out and the unnumbered pages named; each page is placed on a
# leaf of the Smithsonian copy (archive.org leviathan00hobba) by its OCR, for the page links, and on a leaf of the EEBO film
# (H1) for the readers' crops (work/hobbes/pages.json).
import collections, difflib, html, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hob_shared import *

QC = os.path.join(W, 'qc')
VOL = 'L51'

# The errata of 1651: (page, line or 'm' for the margin, words as printed, words of the errata, the errata's own words)
ERRATA = [
    (48, 'm', 'love Praise', 'love of Praise', 'Page 48. In the Margin, for love Praise, read love of Praise.'),
    (75, 5, 'signied', 'signified', 'p. 75. l. 5. for signied, r. signified.'),
    (88, 1, 'performe', 'forme', 'p. 88. l. 1. for performe, r. forme.'),
    (88, 35, 'Soveraign', 'the Soveraign', 'p. 88. l. 35. for Soveraign, r. the Soveraign.'),
    (94, 14, 'lands', 'hands', 'p. 94. l. 14. for lands, r. hands.'),
    (100, 28, 'in', 'in his', 'p. 100. l. 28. for in, r. in his.'),
    (102, 46, 'in', 'is', 'p. 102. l. 46. for in, r. is.'),
    (105, 'm', 'ver. 10', 'ver. 19. &c.', 'p. 105. in the margin, for ver. 10. r. ver. 19. &c.'),
    (116, 46, 'are involved', 'are not involved', 'p. 116. l. 46. for are involved, r. are not involved.'),
    (120, 42, 'Those Bodies', 'These Bodies', 'p. 120. l. 42. for Those Bodies, r. These Bodies.'),
    (137, None, 'in generall.', 'in generall,', 'p. 137. [l.] a. for in generall. r. in generall,.'),
    (139, 36, 'were', 'where', 'p. 139. l. 36. for were, r. where.'),
    (166, 18, 'benefit.', 'benefits.', 'p. 166. l. 18. for benefit. r. benefits.'),
    (200, 48, 'also', '', 'p. 200. l. 48. dele also.'),
    (200, 49, 'delivered', 'deliver', 'p. 200. l. 49. for delivered, r. deliver.'),
    (203, 35, 'other', 'higher', 'p. 203. l. 35. for other, r. higher.'),
    (204, 15, 'and left', 'if left', 'p. 204. l. 15. for and left, r. if left.'),
    (204, 39, 'write', 'writt', 'p. 204. l. 39. for write, r. writt.'),
    (206, 19, 'of the', 'over the', 'p. 206. l. 19. for of the, r. over the.'),
    (234, 1, 'but of', 'but by mediation of', 'p. 234. l. 1. for but of, r. but by mediation of.'),
    (234, 15, 'and', '', 'p. 234. l. 15. dele and.'),
    (234, 38, 'putting', 'pulling', 'p. 234. l. 38. for putting, r. pulling.'),
    (262, 19, 'tisme', 'Baptisme', 'p. 262. l. 19. for tisme, r. Baptisme.'),
    (268, 48, 'that the', 'that', 'p. 268. l. 48. for that the, r. that.'),
    (271, 1, 'observe', 'obey', 'p. 271. l. 1. for observe, r. obey.'),
    (271, 4, 'contrary the', 'contrary to the', 'p. 271. l. 4. for contrary the, r. contrary to the.'),
    (272, 36, 'our Saviours of life', 'of our Saviours life', 'p. 272. l. 36. for our Saviours of life, r. of our Saviours life.'),
    (275, 18, 'if shall', 'if he shall', 'p. 275. l. 18. for if shall, r. if he shall.'),
    (275, 30, 'haven', 'heaven', 'p. 275. l. 30. for haven, r. heaven.'),
    (275, 45, 'of Church', 'of the Church', 'p. 275. l. 45. for of Church, r. of the Church.'),
    (276, 38, 'inter', '', 'p. 276. l. 38. dele inter.'),
    (276, 46, 'are', '', 'p. 276. l. 46. dele are.'),
    (285, 11, 'he had', 'he hath', 'p. 285. l. 11. for he had, r. he hath.'),
    (287, 10, 'of', '', 'p. 287. l. 10. dele of.'),
    (298, 36, 'to ay', 'to Lay', 'p. 298. l. 36. for to ay, r. to Lay.'),
    (361, 36, 'him', 'them', 'p. 361. l. 36. for him, r. them.'),
]
# where the text keyed differs from the words of the errata: (page, line) -> (words of the text, their correction)
ERRATA_FIND = {(88, 35): ('whom Soveraigne', 'whom the Soveraigne'),        # the errata spell "Soveraign"
               (105, 'm'): ('Verse. 10.', 'Verse. 19. &c.'),                 # the margin prints "Verse. 10."
               (166, 18): ('The benefit which', 'The benefits which'),       # "for benefit. r. benefits."
               (275, 30): None}   # "for haven, r. heaven": the TCP keyers already keyed "heaven" (both copies print "haven")
# where a word of the errata stands more than once on its page: the place is chosen by the OCR of the line the errata name
# (the EEBO film, H1); ERRATA_PICK overrides that with words around the place, read from the OCR line by hand
ERRATA_PICK = {(200, 'also'): 'this also did Moses', (102, 'in'): 'controversie in decided', (234, 'and'): 'and thereby tells', (287, 'of'): 'made of the Scriptures'}


def ocr_lines(key, label):
    """The OCR lines of the text block of a page, from the top; line 0 is the running head."""
    pg = [p for p in pages if p['label'] == label]
    if not pg or pg[0].get(key) is None: return []
    lf = leaves_xy(key)[pg[0][key]]
    lines = sorted([l for l in lf['lines'] if l], key=lambda l: min(w[2] for w in l))
    mx = max(max(w[3] for w in l) - min(w[1] for w in l) for l in lines)
    return [[fold(w[0]) for w in l] for l in lines if max(w[3] for w in l) - min(w[1] for w in l) > 0.6 * mx]

# corrections by hand: (unit, part, old, new, note)
FIX = [('III.42.23', 't', 'ret◊rned', 'returned', 'A letter the TCP keyers could not read; the OLL text reads "returned". '
         'The word before it is deleted by the errata.')]

# front pages: (unit, k-th page break kept in the unit) -> Smithsonian leaf; the printed name counts the preliminary pages
FRONT = {('Fr', 0): 4, ('Tit', 0): 6, ('Ded', 0): 8, ('Ded', 1): 9, ('Cn', 0): 10, ('Cn', 1): 11}
TABLE_LEAF = {'H2': 54, 'H1': 50}   # the folded table of chapter 9
ROMAN_LC = ['', 'i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x']


class Cell(list):
    """[ch, ital, pre, var]: a character of the text, the page breaks, paragraph breaks and margin notes before it, the
    corrections item it belongs to."""


def cells_of(u):
    main = []; notes = []; pre = []
    for x in u.items:
        if x[0] == 'c': main.append(Cell([x[1], bool(x[2]), pre, None])); pre = []
        elif x[0] == 'note':
            notes.append([Cell([c[1], bool(c[2]), [], None]) for c in x[1] if c[0] == 'c']); pre.append(('note', len(notes) - 1))
        else: pre.append(x)
    return main, notes, pre


U, TITLES, R0 = tcp_units()
UNITS = []
for u in U:
    main, notes, tail = cells_of(u)
    UNITS.append({'u': u, 'main': main, 'notes': notes, 'tail': tail})
BY = {x['u'].id: x for x in UNITS}
# a page break after the last words of a unit (before the head of the next part or chapter) goes to the start of the next unit
for ui in range(len(UNITS) - 1):
    x = UNITS[ui]; moved = [p for p in x['tail'] if p[0] == 'pb']
    j = len(x['main'])
    while j > 0 and not x['main'][j - 1][0].strip(): j -= 1
    for c in x['main'][j:]:
        moved += [p for p in c[2] if p[0] == 'pb']; c[2][:] = [p for p in c[2] if p[0] != 'pb']
    if moved:
        x['tail'][:] = [p for p in x['tail'] if p[0] != 'pb']
        nxt = UNITS[ui + 1]['main'][0][2]; nxt[:0] = moved

# ---------- pages ----------
# a run of page breaks with no text between them (the film's repeated pages, an image boundary) keeps one: the last numbered
# one, else the last; a break with no text after it is dropped
seq = []   # (unit index, 'main'|'tail', cell index, pre index, pb item)
for ui, x in enumerate(UNITS):
    for ci, c in enumerate(x['main']):
        for pi, p in enumerate(c[2]):
            if p[0] == 'pb': seq.append((ui, ci, pi, p))
        if c[0].strip(): seq.append(('char',))
    for pi, p in enumerate(x['tail']):
        if p[0] == 'pb': seq.append((ui, -1, pi, p))
keep = {}; run = []
for s in seq:
    if s[0] == 'char':
        if run:
            num = [r for r in run if r[3][1]]
            k = (num or run)[-1]; keep[(k[0], k[1], k[2])] = k[3]
            run = []
    else: run.append(s)
kept = sorted(keep.items())
labels = {}; prev_num = None
nums = [(k, int(p[1])) for k, p in kept if p[1]]
for i, (k, p) in enumerate(kept):
    uid = UNITS[k[0]]['u'].id
    if p[1]: labels[k] = p[1]; continue
    if uid in ('Fr', 'Tit', 'Ded', 'Cn'): labels[k] = None; continue
    if uid == 'I.9.3': labels[k] = '[table]'; continue
    before = [n for kk, n in nums if kk < k]; after = [n for kk, n in nums if kk > k]
    if before and after and after[0] == before[-1] + 2: labels[k] = str(before[-1] + 1)
    else: labels[k] = '?'
# front pages
front_k = collections.Counter(); pages = []   # [{key, label, leaf, unit}]
for k, p in kept:
    uid = UNITS[k[0]]['u'].id
    lab = labels[k]
    if lab is None:
        n = front_k[uid]; front_k[uid] += 1
        leaf = FRONT[(uid, n)]; lab = '[%s]' % ROMAN_LC[leaf - 3]
    pages.append({'key': k, 'label': lab, 'unit': uid})
assert '?' not in [pg['label'] for pg in pages], [pg for pg in pages if pg['label'] == '?']

# the words of each page, for placing it on the scans
pw = collections.defaultdict(list); cur = None
for ui, x in enumerate(UNITS):
    for ci, c in enumerate(x['main']):
        for pi, p in enumerate(c[2]):
            if (ui, ci, pi) in keep: cur = (ui, ci, pi)
            elif p[0] == 'note' and cur is not None: pw[cur].append(' ' + ''.join(cc[0] for cc in x['notes'][p[1]]) + ' ')
        if cur is not None: pw[cur].append(c[0])
plist = [(pg['label'], None, [w for w in (fold(v) for v in ''.join(pw[pg['key']]).split()) if w]) for pg in pages]
for key in ('H2', 'H1'):
    pl = place_pages(key, plist)
    for i, pg in enumerate(pages):
        pg[key] = pl[i][0] if i in pl else None
        pg[key + 'score'] = round(pl[i][1], 3) if i in pl else None
    # fixed: front pages and the table; the rest between placed neighbours
    for i, pg in enumerate(pages):
        if pg['unit'] in ('Fr', 'Tit', 'Ded', 'Cn'):
            if key == 'H2': pg[key] = int(ROMAN_LC.index(pg['label'][1:-1])) + 3
            else: pg[key] = pg[key] if pg[key] is not None else None
        if pg['label'] == '[table]': pg[key] = TABLE_LEAF[key]
    for i, pg in enumerate(pages):
        if pg[key] is None:
            a = max([j for j in range(i) if pages[j][key] is not None], default=None)
            b = min([j for j in range(i + 1, len(pages)) if pages[j][key] is not None], default=None)
            if a is not None and b is not None and pages[b][key] - pages[a][key] == b - a: pg[key] = pages[a][key] + i - a
            elif a is not None and b is None: pg[key] = pages[a][key] + i - a
    bad = [(pg['label'], pg[key]) for i, pg in enumerate(pages) if pg[key] is None or (i and pages[i - 1][key] is not None and pg[key] <= pages[i - 1][key])]
    if bad: print('pages not placed or out of order on', key, bad[:20])
PAGE = {pg['key']: pg for pg in pages}
json.dump({'pages': [{k: v for k, v in pg.items() if k != 'key'} for pg in pages]}, open(os.path.join(W, 'pages.json'), 'w'), ensure_ascii=False, indent=0)


# ---------- edits ----------
def part_cells(x, part):
    return x['main'] if part == 't' else x['notes'][int(part[1:])]


def ptext(x, part):
    return ''.join(c[0] for c in part_cells(x, part))


def page_at(ui, ci):
    """The page of a main-text cell."""
    best = None
    for k in sorted(keep):
        if (k[0], k[1]) <= (ui, ci): best = k
        else: break
    return PAGE[best]['label'] if best in PAGE else None


EDITS = collections.defaultdict(list)   # (unit, part) -> [(start, end, new, rec)]
report = collections.defaultdict(list)


def add(uid, part, s, e, new, rec):
    x = BY[uid]; old = ptext(x, part)[s:e]
    if rec.get('old') is not None and rec['old'] != old:
        report['edit does not match the text'].append((uid, part, s, e, rec.get('old'), old, rec.get('cls'))); return False
    for s2, e2, n2, r2 in EDITS[(uid, part)]:
        if s < e2 and s2 < e or (s == e and s2 <= s < e2) or (s2 == e2 and s <= s2 < e) or (s == e == s2 == e2):
            report['edit overlaps an earlier one'].append((uid, part, old, new, rec.get('cls'), r2.get('cls'))); return False
    rec['old'] = old
    EDITS[(uid, part)].append((s, e, new, rec)); return True


# 1. errata
# a unit that starts without a break of its own begins on the page where the unit before ends: fix the start of page_cells
fixed = collections.defaultdict(list); curpage = None
for ui, x in enumerate(UNITS):
    starts = sorted(k for k in keep if k[0] == ui)
    bounds = [(k[1], PAGE[k]['label']) for k in starts]
    segs = []
    if not bounds or bounds[0][0] > 0: segs.append((0, bounds[0][0] if bounds else len(x['main']), curpage))
    for i, (ci, lab) in enumerate(bounds):
        segs.append((ci, bounds[i + 1][0] if i + 1 < len(bounds) else len(x['main']), lab))
    for a, b, lab in segs:
        if b > a or a == 0: fixed[lab].append((x['u'].id, 't', a, b))
    # notes: on the page of the cell they stand before
    for ci, c in enumerate(x['main'] + [Cell([' ', False, x['tail'], None])]):
        for p in c[2]:
            if p[0] == 'note':
                lab = [l for a, b, l in segs if a <= ci < max(b, a + 1)] or [segs[-1][2]]
                fixed[lab[0]].append((x['u'].id, 'm%d' % p[1], 0, len(x['notes'][p[1]])))
    if segs: curpage = segs[-1][2]
page_cells = fixed
CHAR_PAGE = {}   # (unit, part) -> [(a, b, label)]
for lab, lst in page_cells.items():
    for uid, part, a, b in lst: CHAR_PAGE.setdefault((uid, part), []).append((a, b, lab))


def find_on_page(page, words, margin):
    """Places of words on a printed page: [(unit, part, start, end)]; spaces in words match any run of spaces."""
    out = []
    pat = r'(?<![\w])' + r'\s+'.join(re.escape(w) for w in words.split()) + r'(?![\w])'
    for uid, part, a, b in page_cells.get(str(page), []):
        if margin != (part != 't'): continue
        t = ptext(BY[uid], part)
        for m in re.finditer(pat, t[a:b]):
            out.append((uid, part, a + m.start(), a + m.end(), (m.start()) / max(1, b - a)))
    return out


if os.environ.get('HOB_PAGE'):   # debugging: print the text of a page
    for pgl in os.environ['HOB_PAGE'].split(','):
        for uid, part, a, b in page_cells.get(pgl, []): print(pgl, uid, part, ptext(BY[uid], part)[a:b][:3000]); print()
    sys.exit()
EVARS = []
for i, (page, line, printed, right, words) in enumerate(ERRATA):
    if (page, line) in ERRATA_FIND:
        if ERRATA_FIND[(page, line)] is None: report['erratum already in the TCP text'].append((page, line, printed)); continue
        printed, right = ERRATA_FIND[(page, line)]
    hits = find_on_page(page, printed, line == 'm')
    rec = {'cls': 'erratum', 'erratum': words, 'id': 'E%d' % (i + 1)}
    if not hits:
        report['erratum not found'].append((page, line, printed)); continue
    if len(hits) > 1:
        if (page, printed) in ERRATA_PICK:
            ctx = ERRATA_PICK[(page, printed)]
            h = [h for h in hits if ctx in ptext(BY[h[0]], h[1])[max(0, h[2] - 40):h[3] + 40]]
            assert len(h) == 1, (page, printed, len(h)); h = h[0]
        elif isinstance(line, int):
            OL = ocr_lines('H1', str(page))
            def score(h):
                t = ptext(BY[h[0]], h[1])
                ctx = [fold(w) for w in t[max(0, h[2] - 60):h[3] + 60].split()]
                sc = 0
                for d, wgt in ((0, 3), (-1, 1), (1, 1)):
                    if 0 <= line + d < len(OL): sc += wgt * len(set(ctx) & set(OL[line + d]))
                return sc
            sc = sorted(((score(h), k) for k, h in enumerate(hits)), reverse=True)
            h = hits[sc[0][1]]
            if sc[0][0] < 4 or sc[0][0] - sc[1][0] < 3: rec['sure'] = False
            report['erratum placed by the OCR of its line'].append((page, line, printed, sc[:3], ptext(BY[h[0]], h[1])[max(0, h[2] - 40):h[3] + 30]))
        else: h = hits[0]; rec['sure'] = False
    else: h = hits[0]
    uid, part, s, e = h[:4]
    t = ptext(BY[uid], part)
    if right == '':   # dele: the word goes with the space before it; the item marks the word before
        m = re.search(r'(\S+)(\s+)$', t[:s])
        s = m.start(1); new = m.group(1)
    else: new = right
    rec['printed'] = t[s:e]
    add(uid, part, s, e, new, rec)

# 2. readings of the readers
READ = {}
if os.path.exists(os.path.join(QC, 'readings.json')):
    # by the place (unit, part, start, keyed words): the ids follow the order of readers.json, which a new run of hob_qc.py may change
    READ = {(r['unit'], r['part'], r['start'], r['old']): r for r in json.load(open(os.path.join(QC, 'readings.json'), encoding='utf-8'))['readings']}
RD = json.load(open(os.path.join(QC, 'readers.json'), encoding='utf-8'))['readers']
for k, r in enumerate(RD): r.setdefault('id', 'Q%03d' % (k + 1))


def tcp_form(t):
    """A reading in the encoding of the TCP text: composed (NFC), except a letter with the stroke of abbreviation (ō), which the
    TCP keys as the letter and U+0304."""
    t = unicodedata.normalize('NFC', t)
    return ''.join(unicodedata.normalize('NFD', c) if unicodedata.normalize('NFD', c)[1:] == '\u0304' else c for c in t)


def detok(tokens):
    s = ' '.join(tokens)
    s = re.sub(r'\s+([,.;:?!)\]’])', r'\1', s); s = re.sub(r'([(\[])\s+', r'\1', s)
    s = re.sub(r'\s*-\s*', '-', s)
    return s


# Two press states: at these places the two copies differ, both clearly printed, and the lines were reset. The base is the
# copy the TCP keyed (the Yale copy, the EEBO film): its reading stands, and the other state (the Smithsonian copy) is listed
# in provenance/PLAN.md. id -> (unit, the film's reading, the Smithsonian copy's reading)
PRESS = {'Q067': ('II.21.4', '', 'they'), 'Q109': ('III.33.4', 'Prophesie', 'Prophecy'), 'Q195': ('III.42.101', 'abstain', 'abstaine'),
         'Q196': ('III.42.101', 'Idoles', 'Idols'), 'Q229': ('IV.45.5', 'than', 'then'), 'Q230': ('IV.45.6', '', 'them'),
         'Q253': ('IV.46.23', '; as', ': As')}
for r in RD:
    if r['unit'] in ('Cn', 'I.9.3'): continue
    rd = READ.get((r['unit'], r['part'], r['start'], r['old']))
    if r['id'] in PRESS:
        assert PRESS[r['id']][0] == r['unit'], r['id']
        report['press variant: the film (the TCP copy) stands'].append((r['id'], r['unit'], PRESS[r['id']][1], PRESS[r['id']][2])); continue
    if rd is not None and rd.get('print') is None and (GAP in r['old'] or PUNC in r['old']):
        # not found on the scans by either reading: the 1909 reprint's reading, or the placeholder taken out
        new = detok(r['oll'].split(' ')) if r['oll'] else r['old'].replace(GAP, '').replace(PUNC, '')
        add(r['unit'], r['part'], r['start'], r['end'], new, {'cls': 'unfound', 'qc': r['cls'], 'id': r['id'], 'old': r['old']})
        report['not found on the scans; the 1909 reading'].append(r['id']); continue
    if rd is not None:
        if rd.get('print') is None: report['not found on the scans; the TCP text stands'].append(r['id']); continue
        if tcp_form(rd['print']) == r['old']: report['readers kept the TCP text'].append(r['id']); continue
        add(r['unit'], r['part'], r['start'], r['end'], tcp_form(rd['print']), {'cls': 'read', 'qc': r['cls'], 'id': r['id'], 'old': r['old'], 'sure': rd.get('sure', True),
                                                                      'second': rd.get('second', False), 'by': rd.get('by', 'Claude Sonnet')})
    else:   # provisional: the OLL reading, for the places that are not a matter of the TCP text alone
        if r['cls'] in ('greek', 'gap?', 'stop?'):
            new = detok(r['oll'].split(' ')) if r['oll'] else ''
            if r['cls'] == 'stop?' and not new: new = r['old'].replace(PUNC, '')
            if r['cls'] == 'gap?' and not new: new = r['old'].replace(GAP, '')
            if new != r['old']:
                add(r['unit'], r['part'], r['start'], r['end'], new, {'cls': 'provisional', 'qc': r['cls'], 'id': r['id'], 'old': r['old']})

# 2b. parts read whole
WHOLE = {'T1': ('I.9.3', 'SCIENCE, that is', 'Place this Table'), 'T2': ('Cn', None, None), 'T3': ('Fr', None, None)}
# readings of damaged type: the letter meant, as the TCP keys it (the reader of T2 read "ihe" for a t whose crossbar did not print)
WHOLE_FIX = {'T2': [('Of ihe Rights', 'Of the Rights')]}
WSTRETCH = {}   # unit -> (start, the reader's text without breaks, offsets of its paragraph breaks)
for tid, (uid, a_, b_) in WHOLE.items():
    f = os.path.join(W, 'read', 'out_w', tid + '.json')
    if not os.path.exists(f): continue
    R_ = json.load(open(f, encoding='utf-8'))
    lines = [tcp_form(re.sub(r'^\d+\t', '', l).strip()) for l in R_['lines'] if l.strip() and l.strip() != '[page]']
    for a2, b2 in WHOLE_FIX.get(tid, []):
        lines = [l.replace(a2, b2) for l in lines]
    x = BY[uid]; t = ptext(x, 't')
    s0 = t.find(a_) if a_ else 0; e0 = t.find(b_) if b_ else len(t)
    assert s0 >= 0 and e0 > s0, (tid, s0, e0)
    target = ''.join(lines); paras = []; k = 0
    for l in lines[:-1]: k += len(l); paras.append(k)
    WSTRETCH[uid] = (s0, target, paras)
    tok = lambda z: [m.group() for m in re.finditer(r'\s+|\w+|[^\w\s]', z)]
    A_, B_ = tok(t[s0:e0]), tok(target)
    pa = [0]
    for w in A_: pa.append(pa[-1] + len(w))
    n_ = 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A_, B_, autojunk=False).get_opcodes():
        if op == 'equal': continue
        n_ += 1
        add(uid, 't', s0 + pa[i1], s0 + pa[i2], ''.join(B_[j1:j2]), {'cls': 'whole', 'id': '%s.%d' % (tid, n_), 'task': tid, 'sure': R_.get('sure', True)})
    report['read whole: %s' % tid].append((uid, n_))

# 3. rules of hob_qc.py
for k, r in enumerate(json.load(open(os.path.join(QC, 'resolve.json'), encoding='utf-8'))['resolve']):
    add(r['unit'], r['part'], r['start'], r['end'], r['new'], {'cls': r['cls'], 'id': 'R%d' % (k + 1), 'old': r['old'], 'oll': r.get('oll')})

# 5. by hand
for k, (uid, part, old, new, note) in enumerate(FIX):
    t = ptext(BY[uid], part); s = t.find(old); assert s >= 0 and t.find(old, s + 1) < 0, (uid, old)
    add(uid, part, s, s + len(old), new, {'cls': 'fix', 'id': 'F%d' % (k + 1), 'note': note})

json.dump({'edits': [{'unit': uid, 'part': part, 'start': s_, 'end': e_, 'cls': rec['cls'], 'id': rec['id']}
                      for (uid, part), lst in EDITS.items() for s_, e_, n_, rec in lst]},
          open(os.path.join(QC, 'edits.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
# Each page break carries its key (unit, cell, place among the marks before the cell) from here on: the edits change the
# number of cells, and the keys of `keep` and PAGE count the cells of the TCP text.
for ui, x in enumerate(UNITS):
    for ci, c in enumerate(x['main']):
        c[2] = [('pbk', (ui, ci, pi)) if p[0] == 'pb' else p for pi, p in enumerate(c[2])]
    x['tail'][:] = [('pbk', (ui, -1, pi)) if p[0] == 'pb' else p for pi, p in enumerate(x['tail'])]
# apply, from the end of each part
for (uid, part), lst in EDITS.items():
    cells = part_cells(BY[uid], part)
    for s, e, new, rec in sorted(lst, key=lambda z: -z[0]):
        old = cells[s:e]
        pre = [p for c in old for p in c[2]]
        if len(new) == e - s: itals = [c[1] for c in old]
        else:
            it = old[0][1] if old else (cells[s - 1][1] if s > 0 else False)
            itals = [it] * len(new)
        vid = rec['id'] if new else None
        nc = [Cell([ch, itals[j], [], vid]) for j, ch in enumerate(new)]
        if nc: nc[0][2] = pre
        elif s < len(cells): cells[s][2] = pre + cells[s][2]
        else: BY[uid]['tail'][:0] = pre
        cells[s:e] = nc
        rec['unit'] = uid; rec['part'] = part; rec['new'] = new
# the paragraph breaks of the parts read whole: those of the reader's lines
for uid, (s0, target, paras) in WSTRETCH.items():
    cells = BY[uid]['main']
    if ''.join(c[0] for c in cells[s0:s0 + len(target)]) != target:
        report['read whole: the text does not match the reading'].append(uid); continue
    for c in cells[s0 + 1:s0 + len(target)]: c[2] = [p for p in c[2] if p[0] != 'para']
    for k in paras: cells[s0 + k][2] = cells[s0 + k][2] + [('para',)]
    if s0 + len(target) < len(cells) and not any(p[0] == 'para' for p in cells[s0 + len(target)][2]):
        cells[s0 + len(target)][2].append(('para',))   # the binder's note after the table: a paragraph of its own

# ---------- render ----------
PB_TPL = '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>'


ESC = {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#x27;'}


def esc(t): return ''.join(ESC.get(c, c) for c in t)


def render(x, ui):
    """The display HTML of a unit as the viewer composes it (viewer/compose.js): runs of characters with the same marks, the
    italic inside the correction span; a paragraph break, then a page break, before the character at their offset."""
    main = x['main'] + [Cell(['', False, x['tail'], None])]
    chars = []; breaks = collections.defaultdict(list); margin = []
    pend_space = False
    for ci, c in enumerate(main):
        marks = []
        for pi, p in enumerate(c[2]):
            if p[0] == 'para': marks.append(('para',))
            elif p[0] == 'pbk' and p[1] in keep and p[1] in PAGE: marks.append(('pb', PAGE[p[1]]))
            elif p[0] == 'note': margin.append(re.sub(r'\s+', ' ', ''.join(cc[0] for cc in x['notes'][p[1]])).strip())
        if any(m[0] == 'para' for m in marks) and chars:
            pend_space = False
            if 'para' not in [b[0] for b in breaks[len(chars)]]: breaks[len(chars)].append(('para',))
        for m in marks:
            if m[0] == 'pb':
                if pend_space and c[0] and c[0] != ' ':
                    chars.append((' ', chars[-1][1] if chars else False, None)); pend_space = False
                breaks[len(chars)].append(m)
        ch = c[0]
        if not ch: continue
        if ch == ' ':
            if chars: pend_space = True
            continue
        if pend_space:
            # the space takes the marks of the character before it, as the TCP text has it inside or outside the italic
            chars.append((' ', chars[-1][1] if chars else False, chars[-1][2] if chars and chars[-1][2] == c[3] else None)); pend_space = False
        chars.append((ch, c[1], c[3]))
    n = len(chars)
    bh = {}
    for pos, ms in breaks.items():
        h = ''
        for m in sorted(ms, key=lambda m: 0 if m[0] == 'para' else 1):
            if m[0] == 'para':
                if 0 < pos < n: h += '<span class="para"></span>'
            else:
                pg = m[1]; h += PB_TPL.format(vol=VOL, scan=pg['H2'] + 1, printed=esc(pg['label']))
        if h: bh[pos] = h
    out = []; i = 0
    while i < n:
        if i in bh: out.append(bh[i])
        j = i + 1; sig = chars[i][1:]
        while j < n and j not in bh and chars[j][1:] == sig: j += 1
        h = esc(''.join(c[0] for c in chars[i:j]))
        if chars[i][1]: h = '<i>%s</i>' % h
        if chars[i][2]: h = '<span class="v73" data-v="%s">%s</span>' % (chars[i][2], h)
        out.append(h); i = j
    if n in bh: out.append(bh[n])
    return ''.join(out), margin


def unit_pages(ui, x):
    """The pages a unit is on: the page where it begins and those that begin in it."""
    ks = sorted(k for k in keep if k[0] == ui and k in PAGE)
    first = None
    if not ks or ks[0][1] > 0 or any(x['main'][j][0].strip() for j in range(0, ks[0][1] if ks else 0)):
        before = [k for k in sorted(PAGE) if k < (ui, 0, 0)]
        if before: first = PAGE[before[-1]]
    out = ([first] if first else []) + [PAGE[k] for k in ks]
    return [{'vol': VOL, 'scan': pg['H2'] + 1, 'printed': pg['label'], 'leaf': pg['H2'],
             'z': 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA['H2'], pg['H2'])} for pg in out]


sections = []
for ui, x in enumerate(UNITS):
    u = x['u']
    h, margin = render(x, ui)
    sec = {'id': u.id, 'book': u.div, 'chap': u.chap, 'para': u.n or '0', 'kind': u.kind if u.kind != 'section' else 'section',
           'unnumbered': True, 'html': h, 'notes': [], 'pages': unit_pages(ui, x), 'margin': ' · '.join(m for m in margin if m), 'citedBy': []}
    if u.id == 'Tit': sec['kind'] = 'title'
    if u.id in ('Fr', 'Tit', 'Ded', 'Cn'): sec['para'] = '0'; sec.pop('unnumbered')
    sections.append(sec)
    for p in ('◊', '◈', '▪'):
        if p in h or p in sec['margin']: report['placeholder left'].append((u.id, p))

# ---------- corrections items ----------
vars_ = []
order = {x['u'].id: i for i, x in enumerate(UNITS)}
for (uid, part), lst in EDITS.items():
    for s, e, new, rec in lst:
        v = {k: rec[k] for k in ('id', 'cls', 'old', 'new') if k in rec}
        v['unit'] = uid; v['part'] = part
        for k in ('erratum', 'printed', 'sure', 'qc', 'oll', 'note', 'second', 'by', 'task'):
            if k in rec: v[k] = rec[k]
        v['placed'] = part == 't' and bool(new)
        vars_.append(v)
vars_.sort(key=lambda v: (order[v['unit']], v['part'], v['id']))

titles = {}
for k, v in TITLES.items(): titles[k] = re.sub(r'\s+', ' ', v).strip()
titles['Fr'] = 'The engraved title page'
titles['Tit'] = 'The title page'
titles['Cn'] = 'The Contents of the Chapters.'

data = {'sections': sections, 'titles': titles, 'vars': vars_, 'rows': [],
        'pages': [{k: v for k, v in pg.items() if k != 'key'} for pg in pages]}
json.dump(data, open(os.path.join(W, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('units', len(sections), 'pages', len(pages), 'corrections', len(vars_), dict(collections.Counter(v['cls'] for v in vars_)))
for k, v in report.items(): print(k, len(v), v[:12])
