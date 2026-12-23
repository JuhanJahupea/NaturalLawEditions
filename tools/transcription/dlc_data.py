# Build the data of the De Lolme edition from David Lieberman's text in the Liberty Fund XML (OLL title 2089).
# Usage: python3 -I tools/transcription/dlc_data.py <out dir>
# Reads work/delolme/oll/DeLolme_1449.xml and the djvu OCR of the archive.org copies of London 1784 in work/delolme/ia/.
# Writes <out>/data.json (sections, titles) and <out>/report.json.
# The text is London 1784, the fourth edition, De Lolme's last revision of the English (editions/delolme-constitution-1784/
# provenance/PLAN.md). Kept: the title page, the dedication to the King, the contents, the advertisement, the postscript, the
# introduction, Books I and II with De Lolme's notes ((a), (b), ...). Left out: Lieberman's introduction, note on the text,
# acknowledgments, notes (arabic numbers), his additions in double square brackets in De Lolme's notes and in the contents, the
# guide to further reading, the bibliography and the index; Liberty Fund's own page numbers in the contents.
# The 1784 page breaks are Lieberman's <pb ed="1784">. Pages ii and iii of the advertisement, which he does not mark, and the
# unnumbered pages (title, dedication, contents) are found by the OCR. Each page is placed on its leaf of the New York Public
# Library copy (constitutioneng06lolmgoog), the copy of the page links, by the OCR (word pairs shared with the leaf).
import collections, difflib, html, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'delolme')
OUT = sys.argv[1]
report = collections.defaultdict(list)
XML = 'DeLolme_1449.xml'; PRE = 'lfDeLolme'
VOL = 'DLC84'
IA = 'constitutioneng06lolmgoog'   # New York Public Library copy, Google scan: the page links
MIN = 300   # a paragraph under MIN characters joins the next

# div id -> (book, chap). The chapters of Books I and II take their titles from their label and head.
MAP = {'013': ('Tit', '0'), '014': ('Ded', '0'), '015': ('Cn', '0'), '016': ('Adv', '0'), '017': ('PS', '0'), '018': ('Int', '0'),
       '019': ('B1', '0'), '034': ('B2', '0')}
for k in range(14): MAP['%03d' % (20 + k)] = ('B1', str(k + 1))
for k, d in enumerate([35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 53, 54, 55, 56]): MAP['%03d' % d] = ('B2', str(k + 1))
MAP['052'] = ('B2', '17')   # "Second Part of the same Chapter": runs on in chapter XVII, its head a paragraph of the text
SECOND = '052'
TITLES = {'Tit': 'Title page', 'Ded': 'Dedication to the King', 'Cn': 'Contents', 'Adv': 'Advertisement', 'PS': 'Postscript',
          'Int': 'Introduction', 'B1': 'Book I', 'B2': 'Book II'}
SINGLE = {'Tit', 'Ded', 'Cn'}
CHAPTERED = {'B1', 'B2'}
KIND = {'Tit': 'title', 'Cn': 'contents'}
UNNUM = {'Tit', 'Ded', 'Cn'}   # pages without a number: placed by the OCR
INIT = {'016': 'i'}            # the advertisement begins on p. [i]
ROMAN = {'I': 1, 'V': 5, 'X': 10, 'L': 50}
# Slips of the XML (provenance/PLAN.md, steps 2 and 7): (unit, old, new), read on the 1784 copies (tools/transcription/dlc_qc.py,
# dlc_sheet.py; the slips readings). Each old string must occur once in the unit (text and notes).
FIX = [
    ('Cn', 'the attempts that at particular times may be made', 'the attempts that may at particular times be made'),   # the contents
    ('B1.5.6', 'Generalissmo', 'Generalissimo'),
    ('B1.6.4', 'by granting subsides', 'by granting subsidies'),   # the slips readings (Part C), each read on the 1784 scans
    ('B1.10.6', 'necessity of expressly obtaining', 'necessity of expresly obtaining'),
    ('B1.11.11', 'Employers, was illegal', 'Employers, were illegal'),
    ('B2.8.4', 'They have expressly stipulated', 'They have expresly stipulated'),
    ('B2.11.1', 'precautions expressly taken', 'precautions expresly taken'),
    ('B2.12.9', 'spirit and per severance', 'spirit and perseverance'),   # "per-|severance" at a line end
    ('B2.14.14', 'clearly as certained', 'clearly ascertained'),
    ('B2.15.4', 'cautum eft ne', 'cautum est ne'),   # the long s of the print read as f (Livy 2.1)
    ('B2.16.32', 'There are the limitations', 'These are the limitations'),
    ('B2.17.65', 'by slashes and shocks', 'by flashes and shocks'),   # the fl ligature of the print
    ('B2.19.17', 'enemives', 'enemies'),
    ('B2.20.9', 'never was so expressly declared', 'never was so expresly declared'),
    ('B2.20.19', 'Commission that failed for', 'Commission that sailed for'),   # long s in the print; the Carlisle Commission sailed in 1778
]

TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)


def norm(t):
    t = unicodedata.normalize('NFC', t)
    return t.replace('\u200a', '').replace('\u2009', ' ').replace('\xa0', ' ').replace('\u2002', ' ').replace('\u2003', ' ')


def roman(s):
    s = s.upper(); n = 0
    for i, c in enumerate(s):
        v = ROMAN[c]; n += -v if i + 1 < len(s) and ROMAN[s[i + 1]] > v else v
    return n


class Para:
    def __init__(self, target, page):
        self.target = target; self.start = page; self.end = page; self.items = []; self.notes = []; self.force = False

    def text(self): return ''.join(x[1] for x in self.items if x[0] == 'c')


def cut_brackets(items, what):
    """Lieberman's additions in double square brackets: the items from [[ to ]] are dropped."""
    out = []; k = 0; cut = None
    while k < len(items):
        x = items[k]
        if cut is None and x[0] == 'c' and x[1] == '[' and k + 1 < len(items) and items[k + 1][0] == 'c' and items[k + 1][1] == '[':
            cut = []; k += 2; continue
        if cut is not None:
            if x[0] == 'c' and x[1] == ']' and k + 1 < len(items) and items[k + 1][0] == 'c' and items[k + 1][1] == ']':
                report['Lieberman additions cut ' + what].append(''.join(c[1] for c in cut if c[0] == 'c')[:80]); cut = None; k += 2
                nx = items[k] if k < len(items) else None   # the space before the brackets goes when a space, a stop or the end follows
                if nx is None or (nx[0] == 'c' and (nx[1].isspace() or nx[1] in ',.;:)]')):
                    while out and out[-1][0] == 'c' and out[-1][1].isspace(): out.pop()
                continue
            if x[0] != 'c': out.append(x)   # a page break inside the cut stays
            else: cut.append(x)
            k += 1; continue
        out.append(x); k += 1
    assert cut is None, ''.join(c[1] for c in cut if c[0] == 'c')[:200]
    return out


def parse():
    s = open(os.path.join(W, 'oll', XML), encoding='ascii').read()
    a = s.find('<div type="originalcontent"'); b = s.find('<div type="section" id="%s_div_057"' % PRE)
    x = s[a:b]
    paras = []; cur = [None]; target = [None]; page = [None]; ital = [0]; sc = [0]; divstack = []
    note = [None]; in_head = [None]; in_label = [None]; histack = []; verse = [False]; force = [False]
    heads = {}; labels = {}
    toks = TOK.findall(x); k = 0

    def para():
        if note[0] is not None:
            p = Para(None, page[0]); note[0]['paras'].append(p); return p
        p = Para(target[0], page[0]); paras.append(p); cur[0] = p
        if force[0]: p.force = True; force[0] = False
        return p

    def close():
        if note[0] is not None: note[0]['cur'] = None; return
        if cur[0] is not None: cur[0].end = page[0]
        cur[0] = None

    def emit(ch):
        if note[0] is not None:
            p = note[0]['cur'] or para(); note[0]['cur'] = p
            p.items.append(('c', ch, bool(ital[0]))); return
        if in_label[0] is not None: in_label[0].append(ch); return
        if in_head[0] is not None: in_head[0].append(ch); return
        if cur[0] is None:
            if not ch.strip(): return
            para()
        cur[0].items.append(('c', ch, bool(ital[0])))

    while k < len(toks):
        t = toks[k]; k += 1
        if t == '<!--endnote-->':
            ital[0], sc[0] = note[0]['saved']; note[0] = None; continue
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
            if at.get('ed') == '1784':
                n = at['n']; page[0] = n
                while not toks[k].startswith('</pb'): k += 1
                k += 1
                assert note[0] is None
                if in_head[0] is None and in_label[0] is None and cur[0] is not None and cur[0].text().strip():
                    cur[0].items.append(('pb', n))
                elif cur[0] is not None: cur[0].start = n
            continue
        if tag == 'div':
            if cl:
                if divstack: divstack.pop()
                continue
            did = at.get('id', '')[-3:] if at.get('id', '').startswith(PRE + '_div_') else None
            divstack.append(did)
            if did in MAP:
                close(); target[0] = MAP[did]
                if MAP[did][0] in UNNUM: page[0] = None
                if did in INIT: page[0] = INIT[did]
                if did == SECOND: force[0] = True
            continue
        if tag == 'note' and not cl:
            depth = 1; j = k; body = []
            while depth:
                y = toks[j]; j += 1
                if re.match(r'<note\b', y): depth += 1
                elif y.startswith('</note'): depth -= 1
                if depth: body.append(y)
            k = j; inner = ''.join(body)
            lab = re.search(r'<label[^>]*>(.*?)</label>', inner, re.S)
            lab = html.unescape(re.sub(r'<[^>]+>', '', lab.group(1))).strip().rstrip('.') if lab else ''
            if re.fullmatch(r'\d+', lab): report['Lieberman notes dropped'].append(lab); continue
            if not re.fullmatch(r'\([a-z]\)', lab): report['note with an odd label'].append(lab)
            assert in_head[0] is None and in_label[0] is None, lab
            inner = re.sub(r'<label[^>]*>.*?</label>', '', inner, count=1, flags=re.S)
            n = {'mark': lab, 'paras': [], 'cur': None}
            if cur[0] is None: para()
            cur[0].notes.append(n); cur[0].items.append(('note', len(cur[0].notes) - 1))
            n['saved'] = (ital[0], sc[0]); ital[0] = sc[0] = 0; note[0] = n
            toks[k:k] = TOK.findall(inner) + ['<!--endnote-->']
            continue
        if tag == 'ref':
            if at.get('type') in ('footnote', 'tocpage'):
                while not toks[k].startswith('</ref'): k += 1
                k += 1
            continue
        if tag == 'hi':
            if cl:
                r = histack.pop()
                if r == 'ital': ital[0] -= 1
                elif r in ('sc', 'csc'): sc[0] -= 1
                continue
            r = at.get('rend', 'other')
            if r == 'sup':
                body = []
                while not toks[k].startswith('</hi'): body.append(toks[k]); k += 1
                k += 1
                sup = ''.join(body).strip()
                assert sup == 'o', sup
                emit('º'); report['superscript o as º'].append(1)
                continue
            histack.append(r)
            if r == 'ital': ital[0] += 1
            elif r in ('sc', 'csc'): sc[0] += 1
            continue
        if tag == 'CharCode':
            body = []
            while not toks[k].startswith('</CharCode'): body.append(toks[k]); k += 1
            k += 1
            g = html.unescape(''.join(body))
            assert 'udaivrgr' in attrs and g == '\u1f51\u0311', (attrs, g)
            # LF codes upsilon with a rough breathing and an inverted breve. The word is εὖ, "well"; the print (p. 293) shows a
            # circumflex over the upsilon and no legible breathing: upsilon with smooth breathing and circumflex.
            for ch in '\u1f56': emit(ch)
            report['Greek character code read'].append(g)
            continue
        if tag == 'label':
            if cl: continue
            if target[0] and target[0][0] == 'Cn':   # a chapter label in the contents: text
                continue
            body = []; depth = 1
            while True:
                y = toks[k]; k += 1
                if re.match(r'<label\b', y): depth += 1
                elif y.startswith('</label'):
                    depth -= 1
                    if not depth: break
                body.append(y)
            inner = re.sub(r'<note\b.*?</note>', '', ''.join(body), flags=re.S)
            inner = re.sub(r'<ref\b[^>]*>.*?</ref>', '', inner, flags=re.S)
            labels[target[0]] = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', inner))).strip()
            continue
        if tag == 'head':
            if note[0] is not None: continue
            if not cl: close(); in_head[0] = []; continue
            ht = re.sub(r'\s+', ' ', ''.join(in_head[0])).strip(); in_head[0] = None
            if divstack and divstack[-1] == SECOND:
                # the head of the second part of chapter XVII: a paragraph of its own, which begins a unit
                force[0] = True
                for ch in ht: emit(ch)
                cur[0].head = True
                close(); continue
            heads[target[0]] = ht; close(); continue
        if tag == 'br':
            if note[0] is None and cur[0] is not None: cur[0].items.append(('br',))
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
        if tag in ('salute', 'dateline', 'signed', 'opener', 'closer'):
            if note[0] is None: close()
            continue
        if tag in ('p', 'item', 'cit', 'list'):
            if note[0] is not None:
                if tag == 'p' and not cl and note[0]['cur'] is not None and note[0]['cur'].text().strip(): note[0]['cur'] = None
                continue
            if target[0][0] == 'Cn':
                if tag == 'item' and not cl and cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('br',))
                continue
            if tag == 'p' and verse[0]: continue
            if not cl or tag in ('p', 'item'): close()
            continue
        if tag in ('figure', 'resource', 'figcaption', 'quote', 'date'): continue
        report['tag'].append(tag)
    close()
    return paras, heads, labels


paras, heads, labels = parse()
for p in paras:
    p.items = cut_brackets(p.items, 'from the text')
    for n in p.notes:
        for q in n['paras']: q.items = cut_brackets(q.items, 'from notes')
titles = dict(TITLES)
for (book, chap), ht in heads.items():
    if chap == '0': continue
    lab = labels[(book, chap)]
    mm = re.fullmatch(r'CHAPTER ([IVXL]+)', lab); assert mm and roman(mm.group(1)) == int(chap), (book, chap, lab)
    titles['%s.%s' % (book, chap)] = 'Chapter %s. %s' % (mm.group(1), ht)
assert all(('B1', str(c)) in heads for c in range(1, 15)) and all(('B2', str(c)) in heads for c in range(1, 22))

# a hyphen before a page break in the middle of a word: the line-end hyphen of the print, joined, unless the word stands
# hyphenated elsewhere in the text
def marked(items): return ''.join(x[1] if x[0] == 'c' else '\x01' for x in items)   # a page break is no part of a word here
ALLTXT = ' '.join(marked(p.items) for p in paras) + ' ' + ' '.join(marked(q.items) for p in paras for n in p.notes for q in n['paras'])
for p in paras:
    for i, x in enumerate(p.items):
        if x[0] != 'pb' or i < 2 or i + 1 >= len(p.items): continue
        a, b = p.items[i - 1], p.items[i + 1]
        if not (a[0] == 'c' and a[1] == '-' and p.items[i - 2][0] == 'c' and p.items[i - 2][1].isalpha() and b[0] == 'c' and b[1].isalpha()): continue
        left = re.search(r'(\w+)-$', ''.join(y[1] for y in p.items[max(0, i - 30):i] if y[0] == 'c')).group(1)
        right = re.match(r'\w+', ''.join(y[1] for y in p.items[i + 1:i + 30] if y[0] == 'c')).group()
        hy = '%s-%s' % (left, right)
        if re.search(r'\b%s\b' % re.escape(hy), ALLTXT) and not re.search(r'\b%s%s\b' % (re.escape(left), re.escape(right)), ALLTXT):
            report['hyphen at a page break kept'].append(hy); continue
        p.items[i - 1] = ('skip',); report['hyphen at a page break joined'].append(left + right)
for p in paras: p.items = [x for x in p.items if x[0] != 'skip']


# ---------- OCR: the leaves of the copy for the page links ----------
def owords(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)-\s+(\w)', r'\1\2', t)
    return re.findall(r'[a-z]+', t)


def leaves(f):
    x = open(os.path.join(W, 'ia', f + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    return [owords(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p))) for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)]


def pairs(ws): return {(a, b) for a, b in zip(ws, ws[1:])}


L = leaves(IA); LP = [pairs(w) for w in L]


# Pages ii and iii of the advertisement, which Lieberman does not mark: read on the New York copy (leaves 15-17). Page ii begins
# "lities, I was enabled" (abi-|lities), page iii "ragement; at least" (encou-|ragement). (page, words, letters before the break)
BREAKS = [('ii', 'natural abilities', 11), ('iii', 'real encouragement', 10)]


def find_breaks():
    for pg, word, cut in BREAKS:
        hits = []
        for p in paras:
            if p.target != ('Adv', '0'): continue
            t = ''.join(x[1] if x[0] == 'c' else '\x01' for x in p.items)
            hits += [(p, m.start()) for m in re.finditer(r'\b%s\b' % word, t)]
        assert len(hits) == 1, (pg, word, len(hits))
        p, i = hits[0]
        p.items.insert(i + cut, ('pb', pg)); report['page break placed from the print'].append((pg, word[:cut] + '|' + word[cut:]))


find_breaks()
cur = 'i'   # the pages of the advertisement's paragraphs after the two breaks
for p in paras:
    if p.target != ('Adv', '0'): continue
    p.start = cur
    for x in p.items:
        if x[0] == 'pb': cur = x[1]
    p.end = cur

# the words of each page, from the text (not the notes)
pagew = collections.OrderedDict(); order = []
for p in paras:
    pg = p.start
    for it in p.items:
        if it[0] == 'pb': pg = it[1]; continue
        if pg is None: continue
        if pg not in pagew: pagew[pg] = []; order.append(pg)
        if it[0] == 'c': pagew[pg].append(it[1])   # the text only: a note may run on to the next page
leaf_of = {}; prev = 0; low = []
for pg in order:
    ws = pairs(owords(''.join(pagew[pg])))
    if not ws: continue
    cand = range(prev, min(len(L), prev + 12)) if leaf_of else range(len(L))   # the first page: anywhere
    sc_ = [(len(ws & LP[c]) / len(ws), c) for c in cand]
    best = max(sc_)
    nxt = [x for x in sc_ if x[1] == prev + 1]
    if leaf_of and nxt and nxt[0][0] >= 0.05 and nxt[0][0] >= 0.5 * best[0]: best = nxt[0]   # the next leaf, unless another is far better
    if best[0] < 0.15: low.append((pg, round(best[0], 2), best[1])); continue
    leaf_of[pg] = best[1]; prev = best[1]
for i, pg in enumerate(order):
    if pg in leaf_of: continue
    a = next((leaf_of[q] + (i - j) for j, q in reversed(list(enumerate(order[:i]))) if leaf_of.get(q) is not None), None)
    leaf_of[pg] = a; report['pages placed between neighbours'].append((pg, a))
report['pages placed'] = len(leaf_of)
report['pages with a weak OCR match'] = low
report['leaf steps other than 1'] = [(a, leaf_of[a], b, leaf_of[b]) for a, b in zip(order, order[1:])
                                     if leaf_of.get(a) is not None and leaf_of.get(b) is not None and leaf_of[b] - leaf_of[a] != 1]
LO = min(v for v in leaf_of.values() if v is not None)

# ---------- units ----------
units = []
bytarget = collections.OrderedDict()
for p in paras:
    if p.target is None: report['paragraph outside the map'].append(p.text()[:60]); continue
    if not p.text().strip() and not p.notes: continue
    bytarget.setdefault(p.target, []).append(p)
for (book, chap), ps in bytarget.items():
    if book in SINGLE: groups = [ps]
    else:
        groups = []; pend = []
        for p in ps:
            if p.force and pend:
                if groups and sum(len(q.text().strip()) for q in pend) < MIN: groups[-1] += pend
                else: groups.append(pend)
                pend = []
            pend.append(p)
            if sum(len(q.text().strip()) for q in pend) >= MIN: groups.append(pend); pend = []
        if pend:
            if groups: groups[-1] += pend
            else: groups.append(pend)
    for n, g in enumerate(groups, 1):
        if book in SINGLE: uid = book
        elif book in CHAPTERED: uid = '%s.%s.%d' % (book, chap, n)
        else: uid = '%s.%d' % (book, n)
        units.append({'id': uid, 'book': book, 'chap': chap, 'para': '0' if book in SINGLE else str(n), 'kind': KIND.get(book, 'section'), 'paras': g})

# ---------- render ----------
ESC = {'&': '&amp;', '<': '&lt;', '>': '&gt;'}
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'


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
    flush()
    return ''.join(out)


def unnum_leaf(ws, lo, hi):
    ws = pairs(ws)
    if not ws: return lo, 0
    return max(((len(ws & LP[c]) / len(ws), c) for c in range(lo, hi)))[::-1]


sections = []; last_unnum = 0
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
    h = build(items)
    nrecs = []
    for n in notes:
        nitems = []
        for i, q in enumerate(n['paras']):
            if i: nitems.append(('c', ' ', False))
            nitems += q.items
        nh = re.sub(r'\s+', ' ', build(nitems)).replace('\x00P\x00', ' / ').strip()
        nh = re.sub(r'\s*<i>\s*</i>\s*', ' ', nh); nh = re.sub(r'  +', ' ', nh).strip()
        nrecs.append({'mark': n['mark'], 'html': nh})
    h = re.sub(r'\s*\x00N\d+\x00', '', h)
    h = re.sub(r'\x00P\x00(\s*\x00P\x00)+', '\x00P\x00', h)   # an empty paragraph (Lieberman's [[BOOK I.]] in the contents)
    h = re.sub(r'\s+', ' ', h)
    pages = []

    def add(tok, leaf):
        if leaf is None and re.fullmatch(r'\d+', tok):
            n = int(tok)
            leaf = leaf_of[str(n - 1)] + 1 if leaf_of.get(str(n - 1)) is not None else (leaf_of[str(n + 1)] - 1 if leaf_of.get(str(n + 1)) is not None else None)
        pages.append({'vol': VOL, 'scan': leaf + 1 if leaf is not None else 0, 'printed': tok, 'leaf': leaf if leaf is not None else 0})
    if u['book'] in UNNUM:
        ws = owords(' '.join(p.text() for p in u['paras']))
        lf, scr = unnum_leaf(ws, max(0, last_unnum), LO)
        if scr < 0.2: report['unnumbered unit with a weak OCR match'].append((u['id'], round(scr, 2), lf))
        last_unnum = lf + 1
        add('[%d]' % (lf + 1), lf)
        report['unnumbered unit placed'].append((u['id'], lf, round(scr, 2)))
    else:
        if pg is None: report['unit without a page'].append(u['id']); add('', None)
        else: add(pg, leaf_of.get(pg))

    def pbsub(m):
        add(m.group(1), leaf_of.get(m.group(1))); q = pages[-1]
        return PB % (VOL, q['scan'], q['printed'])
    h = re.sub(r'\x00PB([^\x00]+)\x00', pbsub, h)
    # a break and a paragraph start at one place: the paragraph first; no space after a break
    h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*\x00P\x00', '\x00P\x00\\1', h)
    h = re.sub(r'\s*\x00P\x00\s*', '<span class="para"></span>', h)
    h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>) +', r' \1', h)
    h = re.sub(r'  +', ' ', h).strip()
    h = re.sub(r'^(<span class="para"></span>)+', '', h); h = re.sub(r'(<span class="para"></span>)+$', '', h)
    m_end = re.search(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*$', h)
    if m_end: h = h[:m_end.start()]; pages.pop(); report['page break at the end of a unit, moved on'].append(u['id'])
    m_beg = re.match(r'(?:<span class="para"></span>)*\s*<span class="pb"[^>]*>[^<]*</span>', h)
    if m_beg: report['page break at the start of a unit'].append(u['id'])
    seen = set(); pages[:] = [q for q in pages if not (q['printed'] in seen or seen.add(q['printed']))]
    for q in pages: q['z'] = 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA, q['leaf'])
    for q in pages:
        if q['printed'] and not q['scan']: report['page without a leaf'].append((u['id'], q['printed']))
    for kk, old, new in FIX:
        if kk == u['id']:
            where = [j for j, y in enumerate([h] + [n['html'] for n in nrecs]) if old in y]
            assert len(where) == 1 and ([h] + [n['html'] for n in nrecs])[where[0]].count(old) == 1, (kk, old)
            if where[0] == 0: h = h.replace(old, new)
            else: nrecs[where[0] - 1]['html'] = nrecs[where[0] - 1]['html'].replace(old, new)
            report['slip of the XML corrected'].append((kk, old, new))
    sections.append({'id': u['id'], 'book': u['book'], 'chap': u['chap'], 'para': u['para'], 'kind': u['kind'], 'html': h, 'notes': nrecs,
                     'pages': pages, 'margin': '', 'citedBy': []})

assert len(report['slip of the XML corrected']) == len(FIX), [f for f in FIX if f not in report['slip of the XML corrected']]
ids = [s['id'] for s in sections]
dup = [k for k, v in collections.Counter(ids).items() if v > 1]
assert not dup, dup
os.makedirs(OUT, exist_ok=True)
json.dump({'sections': sections, 'titles': titles, 'rows': []}, open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rep = {k: v for k, v in report.items()}
for k in ('Lieberman notes dropped', 'superscript o as º'): rep[k] = len(report[k])
json.dump(rep, open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
LN = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in sections)
print(len(sections), 'units', dict(collections.Counter(x['book'] for x in sections)), 'notes', sum(len(x['notes']) for x in sections),
      'page breaks', sum(x['html'].count('class="pb"') for x in sections))
print('length min/median/max', LN[0], LN[len(LN) // 2], LN[-1])
for k, v in rep.items():
    print(' ', k, len(v) if isinstance(v, (list, dict)) else v, (v[:10] if isinstance(v, list) else ''))
