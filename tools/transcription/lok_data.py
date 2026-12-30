# Build the data of the Locke edition (locke-two-treatises-1764) from the Online Library of Liberty XML (title 222, Locke_0057.xml):
# the keyed text of Two Treatises of Government, London 1764 ("reprinted, the sixth time"), edited by Thomas Hollis.
# Usage: python3 -I tools/transcription/lok_data.py [<out dir>]      (default work/locke)
# Reads work/locke/oll/Locke_0057.xml and the djvu OCR of the John Carter Brown Library copy (work/locke/ia/, the page links).
# Writes <out>/data.json (sections, titles, rows) and <out>/report.json.
# Kept: the title page, Hollis's note on the text (the verso of the title), the half-title, Locke's preface, the two contents, the
# First Treatise (Book I, §§ 1-169) and the Second (Book II, §§ 1-243), Locke's notes (* and †; the quotations of Hooker), Hollis's
# one note (II.172, "Another copy corrected by Mr. Locke ...") and "FINIS.". Left out: the library's bookplate keyed at the head of
# the XML (United Presbyterian College, Brown-Lindsay Library) and the caption of the frontispiece portrait ("IOHN LOCKE").
# Units: a § of the print is a unit (I.n, II.n; chapters as in the print); the preface by paragraph, a paragraph under 300
# characters joined to the next; the title page, the note, the half-title and each contents one unit.
# Pages: the XML's <pb ed="current" n> are the pages of the 1764 print (1-416). The front pages carry no numbers in the print; they
# are counted in brackets from the title page as the OLL copy binds them ([1] title, [2] Hollis's note, [3] half-title, [5]-[8]
# the preface, [9] and [10] the contents). Each page is placed on its leaf of the John Carter Brown Library copy (page + 15;
# checked by the OCR, word pairs shared with the leaf).
# FIX: slips of the XML corrected from the print (tools/transcription/lok_qc.py lists the places; readers read them on the
# page images). Each entry (unit, old, new, reason): old must occur once in the unit's text or notes (in the plain text with
# its italics as <i>…</i>).
import collections, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lok_shared as S

OUT = sys.argv[1] if len(sys.argv) > 1 else S.W
report = collections.defaultdict(list)
MIN = 300
VOL = 'L64'
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX']

# Read on crops of the John Carter Brown Library copy (lok_read.py, READ_PROMPT_LOK.md): first reading Claude Sonnet, checked by
# Claude Opus (CHECK_PROMPT_LOK.md; the final readings in work/locke/read/readings.json, lok_read.py merge). The OCR of the three
# copies (lok_qc.py) or the keyed text of 1690 (lok_1690.py, s and f) had flagged each place. check_readings() asserts that the final
# reading of the key named in each reason gives the new words.
FIX = [
    # (unit, old, new, reason)
    ('Pref.1', 'slatter', 'flatter', 's for f: the print reads "flatter" (r001)'),
    ('I.10', 'sounded', 'founded', 's for f: the print reads "founded", as 1690 (r009)'),
    ('I.32', 'faith he', 'saith he', 'f for s: the print reads "saith", as 1690 (r010)'),
    ('I.35', 'disinberit', 'disinherit', 'b for h: the print reads "disinherit" (r040; read on a second crop, of leaf 55)'),
    ('I.43', 'oocasion', 'occasion', 'the print reads "occasion"; all three copies (r028)'),
    ('I.44', 'defire', 'desire', 'f for s: the print reads "desire" (r002)'),
    ('I.49', 'consute', 'confute', 's for f: the print reads "confute" (r003)'),
    ('I.51', 'proratione', 'pro ratione', 'the print reads "pro" at the end of a line and "ratione" on the next (r041)'),
    ('I.54', 'defires', 'desires', 'f for s: the print reads "desires" (r004)'),
    ('I.58', 'abborred', 'abhorred', 'b for h: the print reads "abhorred" (r042)'),
    ('I.61', 'Cunsed', 'Cursed', 'the print reads "Cursed"; all three copies (r029)'),
    ('I.110', 'ill found', 'ill sound', 'f for s: the print reads "sound", as 1690 (r014)'),
    ('I.142', 'sorce', 'force', 's for f: the print reads "force" (r021)'),
    ('I.147', 'fince', 'since', 'f for s: the print reads "since" (r005)'),
    ('I.150', 'filent', 'silent', 'f for s: the print reads "silent" (r006)'),
    ('I.157', 'Mases', 'Moses', 'the print reads "Moses"; all three copies (r047)'),
    ('II.70', 'desence', 'defence', 's for f: the print reads "defence" (r007)'),
    ('II.111', 'slattery', 'flattery', 's for f: the print reads "flattery" (r008)'),
    ('II.137', 'and nor by', 'and not by', 'the print reads "not"; all three copies (r032)'),
    ('II.184', 'country be shall', 'country he shall', 'the print reads "he", as 1690 (r110)'),
    ('II.186', 'rules the prescribes', 'rules she prescribes', 'the print reads "she", as 1690 (r111)'),
    ('II.223', 'to quite their', 'to quit their', 'the print reads "quit"; all three copies (r036)'),
    ('II.227', 'rebeliion', 'rebellion', 'the print reads "rebellion"; all three copies (r054)'),
    ('II.232', 'præbehit', 'præbebit', 'h for b: the print reads "præbebit" (r055)'),
]

# the Greek and Hebrew as printed, read letter by letter on the page images (lok_read.py, GLYPH_PROMPT_LOK.md; Claude Opus and
# Claude Sonnet, each on its own; where they differ, the reading of Claude Opus). The XML gives them in wrong letters and the Hebrew
# in visual order; here in logical order (decision 23.5). Two Hebrew words are misprinted in 1764 and stay as printed: the glosses
# give the intended form. (unit, old, new, reason)
GLYPHS = [
    ('I.6', 'Άνϧϛωπίνη ϰτίσιϛ', 'Ἀνθρωπίνη κτίσις', 'Greek as printed (1 Peter 2.13) (g001)'),
    ('I.25', 'השמרה היה', 'חיה הרמשת', 'Hebrew as printed (Genesis 1.28) (g002)'),
    ('I.25', 'היח', 'חיה', 'Hebrew as printed (g003)'),
    ('I.25', 'θηϛία', 'θηρία', 'Greek as printed (Septuagint) (g004)'),
    ('I.25', 'השמרח', 'חרמשת', 'Hebrew as printed: chet for he, a misprint for הרמשת (g005)'),
    ('I.25', 'ἑρπετἀ', 'ἑρπετά', 'Greek as printed (Septuagint); the rough breathing as Claude Opus reads it (g006)'),
    ('I.26', 'היח', 'חיה', 'Hebrew as printed (g007)'),
    ('I.27', 'היח', 'חיה', 'Hebrew as printed (g008)'),
    ('I.27', 'שמרר', 'דרמש', 'Hebrew as printed: four letters, a misprint for רמש (g009)'),
    ('I.27', 'every שמר', 'every רמש', 'Hebrew as printed (Genesis 9.3) (g010)'),
    ('I.27', 'word שמר', 'word רמש', 'Hebrew as printed (g011)'),
]

# the print's own numbering: II § 241 is printed "§. 141." (p. 414); the paragraph "But says our author, when God gave the
# Israelites kings" (p. 181) has no number: other editions number it § 159. Both stay as printed in the text; the units take the
# numbers of the sequence (I.159 marked unnumbered).
MISNUMBERED = {('II', '141'): '241'}
SPLIT = [('I.158', 'But says our author, when God gave', 'I.159')]

TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)
FRONT_PAGE = {'Tit': '[1]', 'Adv': '[2]', 'HT': '[3]', 'Pref': ['[5]', '[6]', '[7]', '[8]'], 'CnI': '[9]', 'CnII': '[10]'}
TITLES = {'Tit': 'Title page', 'Adv': 'Note on this edition (Thomas Hollis)', 'HT': 'Half-title', 'Pref': 'Preface',
          'CnI': 'Contents of Book I', 'CnII': 'Contents of Book II',
          'I': 'Book I. Of Government', 'II': 'Book II. Of Civil-Government'}


class Unit:
    def __init__(self, uid, book, chap, n, kind, page):
        self.id = uid; self.book = book; self.chap = chap; self.n = n; self.kind = kind
        self.items = []; self.notes = []; self.start = page

    def text(self): return ''.join(x[1] for x in self.items if x[0] == 'c')


def parse():
    x = open(S.XML, encoding='ascii').read()
    x = x[x.find('<document>'):x.find('</document>') + len('</document>')]
    toks = TOK.findall(x)
    units = []; cur = [None]; page = [None]; rend = []; stack = []
    titles = dict(TITLES); chap_head = [None]; head_buf = [None]; skip = [0]; hide = [None]
    book = [None]; chap = [0]; front = [True]; note = [None]; notes_by_id = {}; calls = []
    zone = [None]   # the front div or the book being read
    pref_n = [0]

    def ital(): return bool(rend) and rend[-1] == 'ital'

    def new_unit(uid, bk, ch, n, kind):
        u = Unit(uid, bk, ch, n, kind, page[0]); units.append(u); cur[0] = u; return u

    def para():
        u = cur[0]
        if u is not None and u.items and u.items[-1][0] != 'para': u.items.append(('para',))

    def put(s):
        if head_buf[0] is not None: head_buf[0].append(s); return
        if note[0] is not None: note[0]['items'] += [('c', ch, ital()) for ch in s]; return
        u = cur[0]
        if u is None:
            if s.strip(): report['text outside a unit'].append(s[:60])
            return
        u.items += [('c', ch, ital()) for ch in s]

    for t in toks:
        if t.startswith('<!--'): continue
        if t.startswith('<'):
            m = re.match(r'<(/?)([A-Za-z]+)([^>]*?)(/?)>', t); close, tag, attrs, empty = m.group(1), m.group(2), m.group(3), m.group(4)
            a = dict(re.findall(r'(\S+?)="([^"]*)"', attrs))
            if close:
                el, had = stack.pop(); assert el == tag, (el, tag)
                if had: rend.pop()
                if hide[0] is not None and len(stack) < hide[0]: hide[0] = None
                if hide[0] is not None: continue
                if tag == 'head' and head_buf[0] is not None:
                    txt = html.unescape(''.join(head_buf[0])); head_buf[0] = None
                    txt = '\x01'.join(re.sub(r'\s+', ' ', z).strip() for z in txt.split('\x01'))
                    if chap_head[0] is not None: titles[chap_head[0]] = txt; chap_head[0] = None
                elif tag in ('label', 'ref') and skip[0]: skip[0] -= 1
                elif tag == 'note': note[0] = None
                elif tag == 'front': front[0] = False
                continue
            had = a.get('rend') in ('ital', 'roman')
            if had: rend.append(a['rend'])
            if not empty: stack.append((tag, had))
            elif had: rend.pop()
            if hide[0] is not None: continue
            if tag == 'pb':
                if note[0] is not None: report['page break inside a note'].append((cur[0].id, a['n'])); continue
                page[0] = a['n']
                if cur[0] is not None and not front[0]: cur[0].items.append(('pb', a['n']))
                continue
            if tag == 'div':
                i = a.get('id', ''); ty = a.get('type')
                if i in ('lf0057_div_001', 'lf0057_div_002'): hide[0] = len(stack); continue
                if i == 'lf0057_div_003': zone[0] = 'Adv'; new_unit('Adv.1', 'Adv', '0', '1', 'section'); continue
                if i == 'lf0057_div_004': zone[0] = 'HT'; new_unit('HT', 'HT', '0', '0', 'title'); continue
                if i == 'lf0057_div_005': zone[0] = 'Pref'; cur[0] = None; continue
                if i == 'lf0057_div_006': zone[0] = 'CnI'; new_unit('CnI', 'CnI', '0', '0', 'contents'); continue
                if i == 'lf0057_div_007': zone[0] = 'CnII'; new_unit('CnII', 'CnII', '0', '0', 'contents'); continue
                if ty == 'part':
                    book[0] = 'I' if book[0] is None else 'II'; zone[0] = book[0]; cur[0] = None; chap[0] = 0; continue
                if ty == 'chapter': chap[0] += 1; continue
                if ty == 'para':
                    if zone[0] == 'Pref':
                        pref_n[0] += 1; new_unit('Pref.%d' % pref_n[0], 'Pref', '0', str(pref_n[0]), 'section')
                    else: para()
                continue
            if tag == 'titlepage': zone[0] = 'Tit'; new_unit('Tit', 'Tit', '0', '0', 'title'); continue
            if tag in ('titlepart', 'docauthor', 'pubplace', 'publisher', 'docdate'): para(); continue
            if tag == 'head':
                head_buf[0] = []
                if zone[0] in ('I', 'II') and chap[0]: chap_head[0] = '%s.%s' % (zone[0], ROMAN[chap[0]])
                continue
            if tag == 'subhead':
                if head_buf[0] is not None: head_buf[0].append('\x01')
                continue
            if tag == 'label':
                if zone[0] in ('CnI', 'CnII') and note[0] is None: continue   # "Chap. I." in the contents is text
                skip[0] += 1; continue
            if tag == 'note':
                note[0] = {'id': a['id'], 'items': [], 'mark': None, 'unit': cur[0]}; notes_by_id[a['id']] = note[0]
                cur[0].notes.append(note[0])
                continue
            if tag == 'p':
                if note[0] is not None and note[0]['items']: note[0]['items'].append(('c', ' ', False))
                continue
            if tag == 'ref':
                if a.get('type') == 'footnote': calls.append((cur[0].id, a['target'])); skip[0] += 1
                elif a.get('type') == 'tocpage': put(' ')
                continue
            if tag in ('l', 'item', 'trailer'): para(); continue
            continue
        if hide[0] is not None: continue
        s = html.unescape(t)
        if skip[0]:
            # a section label opens its unit; a note's label gives its mark; "BOOK I" belongs to the book's heading
            if stack and stack[-1][0] == 'label':
                lab = s.strip()
                if note[0] is not None: note[0]['mark'] = lab
                else:
                    mm = re.fullmatch(r'§\. (\d+)\.', lab)
                    if mm:
                        n = mm.group(1); last = units[-1]
                        if last.book == zone[0] and last.n.isdigit() and int(n) != int(last.n) + 1:
                            report['§ number of the print out of sequence'].append((zone[0], last.n, n))
                            if (zone[0], n) in MISNUMBERED: n = MISNUMBERED[(zone[0], n)]
                        new_unit('%s.%s' % (zone[0], n), zone[0], ROMAN[chap[0]], n, 'section')
                    elif lab not in ('BOOK I', 'BOOK II'): report['label not read'].append(lab)
            continue
        put(s)
    for uid, target in calls:
        assert target in notes_by_id and notes_by_id[target]['unit'].id == uid, (uid, target)
    report['note calls'] = len(calls)
    return units, titles


def check_titles(titles):
    for k in list(titles):
        v = titles[k]
        if '\x01' in v:
            a, b = v.split('\x01', 1); titles[k] = b.strip()
            report['chapter heads'].append((k, a.strip()))
        elif re.fullmatch(r'(Chap|CHAP)\. [IVX]+\.', v):
            titles[k] = 'The Introduction'   # the body heads the first chapter of each book "Chap. I." only; the contents name it
            report['chapter heads named from the contents'].append(k)


def tidy_items(u):
    it = u.items
    # whitespace: runs of spaces and newlines to one space; none at a paragraph start or end
    out = []
    for x in it:
        if x[0] == 'c' and x[1] in '\n\t\r': x = ('c', ' ', x[2])
        if x[0] == 'c' and x[1] == ' ' and (not out or (out[-1][0] == 'c' and out[-1][1] == ' ') or out[-1][0] == 'para'): continue
        out.append(x)
    # a space before a paragraph mark or at the end goes; a space before a page break moves after nothing (kept before it)
    res = []
    for x in out:
        if x[0] == 'para':
            while res and res[-1][0] == 'c' and res[-1][1] == ' ': res.pop()
        res.append(x)
    while res and (res[-1][0] in ('para', 'pb') or (res[-1][0] == 'c' and res[-1][1] == ' ')):
        if res[-1][0] == 'pb': report['page break at the end of a unit (the next unit starts on it)'].append(u.id)
        res.pop()
    while res and res[0][0] in ('para',) or (res and res[0][0] == 'c' and res[0][1] == ' '): res.pop(0)
    u.items = res
    for n in u.notes:
        t = re.sub(r'\s+', ' ', ''.join(c[1] for c in n['items'])).strip()
        nit = []; prev = None
        for c in n['items']:
            ch = ' ' if c[1] in '\n\t\r' else c[1]
            if ch == ' ' and (prev == ' ' or not nit): continue
            nit.append(('c', ch, c[2])); prev = ch
        while nit and nit[-1][1] == ' ': nit.pop()
        n['items'] = nit
        n['mark'] = (n['mark'] or '').strip()


def split_units(units):
    out = []
    for u in units:
        out.append(u)
        for uid, start, new in SPLIT:
            if u.id != uid: continue
            t = u.text(); k = t.find(start); assert k > 0 and t.find(start, k + 1) < 0, (uid, start)
            # the character index k -> item index
            c = -1
            for i, x in enumerate(u.items):
                if x[0] == 'c': c += 1
                if c == k: break
            assert u.items[i - 1][0] == 'para', u.items[i - 2:i + 1]
            pg = u.start
            for x in u.items[:i]:
                if x[0] == 'pb': pg = x[1]
            v = Unit(new, u.book, u.chap, new.split('.')[1], 'section', pg); v.unnumbered = True
            v.items = u.items[i:]; u.items = u.items[:i - 1]
            out.append(v); report['units split where the print gives no §'].append((uid, new))
    return out


def join_short(units):
    """A preface paragraph under MIN characters joins the next."""
    out = []; carry = None
    for u in units:
        if u.book != 'Pref':
            out.append(u); continue
        if carry is not None:
            carry.items += [('para',)] + u.items; carry.notes += u.notes
            if len(carry.text()) >= MIN: out.append(carry); carry = None
            continue
        if len(u.text()) < MIN: carry = u; continue
        out.append(u)
    if carry is not None: out.append(carry)
    k = 0
    for u in out:
        if u.book == 'Pref': k += 1; u.id = 'Pref.%d' % k; u.n = str(k)
    return out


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
            elif x[0] == 'para': out.append('\x00P\x00')
    flush()
    return ''.join(out)


def italics_out(h):
    """A space or stop at the edge of an italic run goes outside it."""
    h = re.sub(r'<i>(\s+)', r'\1<i>', h); h = re.sub(r'(\s+)</i>', r'</i>\1', h)
    h = re.sub(r'<i></i>', '', h)
    return h


def check_readings():
    """Each FIX whose reason names a reading (rNNN) rests on it: the final reading gives the new words (spelling of the print aside)."""
    p = os.path.join(S.W, 'read', 'readings.json')
    if not os.path.exists(p): return
    RD = S.load(p)
    for uid, old, new, why in FIX:
        k = re.search(r'\b(r\d{3})\b', why)
        if not k: continue
        v = RD[k.group(1)]; pw = S.words(v['print']); nw = S.words(new)
        assert v['unit'] == uid and v['reads'] in ('B', 'other') and pw and \
            any(nw[i:i + len(pw)] == pw for i in range(len(nw) - len(pw) + 1)), (uid, old, new, v)


def apply_fixes(units):
    check_readings()
    """FIX and GLYPHS on the items of each unit and its notes. old/new may hold <i>…</i>."""
    done = []
    by = {u.id: u for u in units}
    for uid, old, new, why in FIX + GLYPHS:
        u = by[uid]
        parts = [('t', u.items)] + [('n%d' % k, n['items']) for k, n in enumerate(u.notes)]
        hits = []
        for pname, items in parts:
            # a plain view of the items with <i> marks, and a map from its characters to item indices
            view = []; idx = []; prev = False
            for k, x in enumerate(items):
                if x[0] != 'c': continue
                if x[2] != prev: view.append('<i>' if x[2] else '</i>'); idx.append(None); prev = x[2]
                view.append(x[1]); idx.append(k)
            if prev: view.append('</i>'); idx.append(None)
            s = ''.join(view); start = 0
            while True:
                p = s.find(old, start)
                if p < 0: break
                hits.append((pname, items, view, idx, p)); start = p + 1
        assert len(hits) == 1, (uid, old, len(hits))
        pname, items, view, idx, p = hits[0]
        # character positions in s -> view element positions
        pos = []; c = 0
        for e, v in enumerate(view):
            for _ in v: pos.append(e)
        e0, e1 = pos[p], pos[p + len(old) - 1]
        ks = [idx[e] for e in range(e0, e1 + 1) if idx[e] is not None]
        k0, k1 = ks[0], ks[-1]
        base_it = items[k0][2] if items[k0][0] == 'c' else False
        new_items = []; it_on = base_it; i = 0
        while i < len(new):
            if new.startswith('<i>', i): it_on = True; i += 3; continue
            if new.startswith('</i>', i): it_on = False; i += 4; continue
            new_items.append(('c', new[i], it_on)); i += 1
        # keep page breaks that stood inside the replaced stretch, after the new text
        inner = [x for x in items[k0:k1 + 1] if x[0] != 'c']
        items[k0:k1 + 1] = new_items + inner
        done.append((uid, pname, old, new, why))
    return done


def leaf_check(units):
    """Each body page on its leaf of the linked copy: the share of the page's word pairs found on leaf page + BODY."""
    LL = S.leaf_lines(S.COPIES[S.LINK]['id']); off = S.COPIES[S.LINK]['body']
    pagew = collections.defaultdict(list)
    for u in units:
        if u.book not in ('I', 'II'): continue
        pg = u.start
        for x in u.items:
            if x[0] == 'pb': pg = x[1]
            elif x[0] == 'c': pagew[pg].append(x[1])
    lw = [set(zip(*(lambda w: (w, w[1:]))(S.words(' '.join(z['text'] for z in lf['words']))))) for lf in LL]
    weak = []
    for pg, cs in pagew.items():
        ws = S.words(''.join(cs)); pr = set(zip(ws, ws[1:]))
        if not pr: continue
        k = int(pg) + off
        share = len(pr & lw[k]) / len(pr)
        best = max(((len(pr & lw[j]) / len(pr)), j) for j in range(max(0, k - 3), min(len(lw), k + 4)))
        if best[1] != k: report['page placed on another leaf by the OCR'].append((pg, k, best))
        if share < 0.3: weak.append((pg, round(share, 2)))
    report['pages with a weak OCR match on their leaf'] = weak
    report['body pages checked'] = len(pagew)


def preface_breaks(units):
    """The preface has no page breaks in the XML: each later preface leaf of the linked copy is placed in the text by its first
    words (the catchword of the page before is the same word)."""
    LL = S.leaf_lines(S.COPIES[S.LINK]['id']); fl = S.COPIES[S.LINK]['front']['Pref']
    P = [u for u in units if u.book == 'Pref']
    seq = []   # (word, unit index, item index)
    for ui, u in enumerate(P):
        t = []; ix = []
        for i, x in enumerate(u.items):
            if x[0] == 'c': t.append(x[1]); ix.append(i)
        t = ''.join(t)
        for w, a, b in S.word_spans(t): seq.append((w, ui, ix[a]))
    ws = [w for w, _, _ in seq]; pos = 0; ins = []
    for k, leaf in enumerate(fl[1:], 1):
        lw = [w for w in S.words(' '.join(z['text'] for z in LL[leaf]['words']))][:6]
        hit = None
        for j in range(pos, len(ws) - len(lw)):
            if ws[j:j + len(lw)] == lw: hit = j; break
        if hit is None: report['preface page not placed'].append(FRONT_PAGE['Pref'][k]); continue
        ins.append((seq[hit][1], seq[hit][2], FRONT_PAGE['Pref'][k])); pos = hit + 1
    for ui, ii, lab in sorted(ins, reverse=True):
        u = P[ui]
        if ii == 0 or all(x[0] != 'c' for x in u.items[:ii]): u.start = lab
        else: u.items.insert(ii, ('pb', lab))
    cur = FRONT_PAGE['Pref'][0]
    for u in P:
        if u.start is None or u.start == '1': u.start = cur
        for x in u.items:
            if x[0] == 'pb': cur = x[1]
    report['preface page breaks'] = [(P[a].id, c) for a, b, c in ins]


LEAF_FRONT = {}


def leaf_of(printed):
    if printed in LEAF_FRONT: return LEAF_FRONT[printed]
    return int(printed) + S.COPIES[S.LINK]['body']


def front_leaf(book, k=0):
    f = S.COPIES[S.LINK]['front'][book]
    return f[k] if isinstance(f, list) else f


def main():
    units, titles = parse()
    check_titles(titles)
    for u in units: tidy_items(u)
    units = split_units(units)
    units = join_short(units)
    done = apply_fixes(units)
    f = S.COPIES[S.LINK]['front']
    for b, lab in FRONT_PAGE.items():
        if isinstance(lab, list):
            for k, l in enumerate(lab): LEAF_FRONT[l] = f[b][k]
        else: LEAF_FRONT[lab] = f[b]
    for u in units:
        if u.book == 'Pref': u.start = None
    preface_breaks(units)
    report['corrections'] = done
    leaf_check(units)
    off = S.COPIES[S.LINK]['body']; ident = S.COPIES[S.LINK]['id']
    sections = []
    for u in units:
        pages = []

        def add(printed, leaf):
            if any(p['printed'] == printed for p in pages): return pages[[p['printed'] for p in pages].index(printed)]
            p = {'vol': VOL, 'scan': leaf + 1, 'printed': printed, 'leaf': leaf, 'z': S.url(ident, leaf)}
            pages.append(p); return p
        if u.book in FRONT_PAGE and u.book != 'Pref': add(FRONT_PAGE[u.book], leaf_of(FRONT_PAGE[u.book]))
        else: add(u.start, leaf_of(u.start))
        h = build(u.items)

        def pbsub(m):
            pg = m.group(1); q = add(pg, leaf_of(pg))
            return '<span class="pb" data-pg="%s:%d"> p. %s </span>' % (VOL, q['scan'], q['printed'])
        h = re.sub(r'\x00PB([^\x00]+)\x00', pbsub, h)
        h = italics_out(h)
        h = re.sub(r' +', ' ', h)
        # one space at a break between words, before the marker (docs/FORMAT.md); none at a break inside a word
        h = re.sub(r'( ?)(<span class="pb"[^>]*>[^<]*</span>)( ?)', lambda m: (' ' if m.group(1) or m.group(3) else '') + m.group(2), h)
        h = h.replace('\x00P\x00', '<span class="para"></span>')
        h = re.sub(r'\s*(<span class="para"></span>)\s*', r'\1', h)
        h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*(<span class="para"></span>)', r'\2\1', h).strip()
        m_end = re.search(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*$', h)
        if m_end: h = h[:m_end.start()]; pages.pop(); report['page break at the end of a unit, moved on'].append(u.id)
        if re.match(r'^<span class="pb"', h): report['page break at the start of a unit'].append(u.id)
        nrecs = []
        for n in u.notes:
            nh = italics_out(build(n['items'])); nh = re.sub(r'\s+', ' ', nh).strip()
            nrecs.append({'mark': n['mark'], 'html': nh})
        rec = {'id': u.id, 'book': u.book, 'chap': u.chap, 'para': u.n, 'kind': u.kind, 'html': h, 'notes': nrecs,
               'pages': pages, 'margin': '', 'citedBy': []}
        if getattr(u, 'unnumbered', False): rec['unnumbered'] = True
        sections.append(rec)
    # pages carried from one unit to the next: a unit that starts on the page the last one ended on keeps it as its first page
    ids = [s['id'] for s in sections]
    dup = [k for k, v in collections.Counter(ids).items() if v > 1]
    assert not dup, dup
    nums = collections.defaultdict(list)
    for s in sections:
        if s['book'] in ('I', 'II'): nums[s['book']].append(int(s['para']))
    for b, ns in nums.items():
        if ns != list(range(1, len(ns) + 1)): report['§ numbers out of sequence'].append((b, [(a, c) for a, c in zip(ns, ns[1:]) if c != a + 1]))
    titles = {k: v for k, v in titles.items()}
    data = {'sections': sections, 'titles': titles, 'rows': []}
    os.makedirs(OUT, exist_ok=True)
    S.dump(data, os.path.join(OUT, 'data.json'))
    S.dump({k: v for k, v in report.items()}, os.path.join(OUT, 'report.json'))
    Ls = sorted(len(S.plain(x['html'])) for x in sections)
    print(len(sections), 'units', dict(collections.Counter(x['book'] for x in sections)), 'notes', sum(len(x['notes']) for x in sections),
          'pb', sum(x['html'].count('class="pb"') for x in sections))
    print('length min/median/max', Ls[0], Ls[len(Ls) // 2], Ls[-1])
    for k, v in report.items():
        print(' ', k, len(v) if isinstance(v, (list, dict)) else v, (v[:6] if isinstance(v, list) else ''))


if __name__ == '__main__':
    main()
