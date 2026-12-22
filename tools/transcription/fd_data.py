# Build the data of the Fordyce edition from Kennedy's text in the Liberty Fund XML (OLL title 886).
# Usage: python3 tools/transcription/fd_data.py <out dir>
# Reads work/fordyce/oll/Fordyce_0143.xml and the djvu OCR of the Google copy of London 1754 in work/fordyce/ia/.
# Writes <out>/data.json (sections, titles) and <out>/report.json.
# The text is London 1754 (editions/fordyce-elements-1754/provenance/PLAN.md). Kept: the title page, the text with Fordyce's
# notes (* and †) and side-notes, the Conclusion; the manuscript Account of Philosophy (1743/4) and the Advices, which Kennedy
# prints first. Left out: Kennedy's introduction, note on the texts, acknowledgments, notes (arabic numbers, and the * note on the
# Greek epigraph), his additions in square brackets, his dates, glosses and translation in angle brackets, and the index.
# The XML has no 1754 page breaks: each leaf of the Google copy is placed in the text by its OCR (tools/transcription/fd_data.py
# place()); its printed number is the leaf less four.
import collections, difflib, html, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'fordyce')
OUT = sys.argv[1]
report = collections.defaultdict(list)
VOL = 'FOR54'; XML = 'Fordyce_0143.xml'; PRE = 'lf0143'; IA = 'elementsmoralph00fordgoog'; OFFSET = 4
MIN = 300   # a paragraph under MIN characters joins the next

# the divisions: div id -> (book, chap, title). Heads of listed divs are titles, not text; the chapters of Book II section iii
# are not listed: their label and head run on in the text ("CHAP. I. Filial and Fraternal Duty.").
MAP = {'008': ('Tit', '0', None), '009': ('B1', '0', 'Preliminaries'),
       '010': ('B1', '1', 'Section I. Of Man and his Connexions'), '011': ('B1', '2', 'Section II. Of Duty, or Moral Obligation'),
       '012': ('B1', '3', 'Section III. Various Hypotheses concerning Moral Obligation'),
       '013': ('B1', '4', 'Section IV. The Final Causes of our Moral Faculties of Perception and Affection'),
       '015': ('B2', '1', 'Section I. The principal Distinctions of Duty or Virtue'),
       '016': ('B2', '2', 'Section II. Of Man’s Duty to Himself. Of the Nature of Good, and the chief Good'),
       '017': ('B2', '3', 'Section III. Duties to Society'), '025': ('B2', '4', 'Section IV. Duty to God'),
       '027': ('B3', '1', 'Section I. Of Practical Ethics, or the Culture of the Mind'),
       '028': ('B3', '2', 'Section II. Motives to Virtue from personal Happiness'),
       '029': ('B3', '3', 'Section III. Motives to Virtue from the Being and Providence of God'),
       '030': ('B3', '4', 'Section IV. Motive to Virtue from the Immortality of the Soul, &c.'),
       '031': ('Concl', '0', None), '033': ('Acc', '0', None)}
TITLES = {'Tit': 'Title page', 'B1': 'Book I', 'B2': 'Book II', 'B3': 'Book III', 'Concl': 'Conclusion',
          'Acc': 'A brief Account of the Nature, Progress, and Origin of Philosophy (manuscript, 1743/4)',
          'Adv': 'A Few advices to his Scholars Concerning Reading (manuscript)'}
SINGLE = {'Tit'}
KIND = {'Tit': 'title'}
BODY = {'B1', 'B2', 'B3', 'Concl'}   # the printed text: page breaks from the OCR
MS = {'Acc', 'Adv'}                  # the manuscript: no pages
ROMAN = {'i': 'I', 'ii': 'II', 'iii': 'III', 'iv': 'IV', 'v': 'V', 'vi': 'VI', 'vii': 'VII'}
# Kennedy's angle brackets in the manuscript: kept where he supplies a word the sense needs
ANGLE_KEEP = ('he refused', 'ideas')
# Slips of the XML: where Kennedy's text departs from London 1754, read from both copies (fd_vote.py, fd_sheet.py)
# Slips of the XML: places where both copies of 1754 read against Kennedy's text, read from the page images (work/fordyce/vote.json,
# tools/transcription/tur_sheet.py). The last restores the print where Kennedy rewrites a defective phrase.
FIX = [('B1.4.3', 'Frame drawn to the', 'Frame drawing to the'),
       ('B3.1.20', 'who practices most', 'who practises most'),
       ('B1.4.3', 'or repelled by such as are salutary', 'or repel such are salutary')]
# The Greek epigraph of Book I (Plato, Republic X 618c-e), read from the Google copy, leaf 7: the print's words and forms, its
# ligatures written out. Kennedy prints a shorter, different text.
EPIGRAPH = ('Μάλιστα ἐπιμελητέον ὅπως ἕκαστος ἡμῶν, τῶν ἄλλων Μαθημάτων ἀμελήσας, τούτου τοῦ Μαθήματος, καὶ τηρητὴς καὶ μαθητὴς '
            'ἔσται. ἐάν ποθὲν οἷος τ᾽ ᾖ μαθεῖν καὶ ἐξευρεῖν τίς αὐτὸν ποιήσει δυνατὸν καὶ ἐπιστήμονα, ΒΙΟΝ καὶ ΧΡΗΣΤΟΝ καὶ ΠΟΝΗΡΟΝ '
            'διαγινώσκοντα, τὸν βελτίω ἐκ τῶν δυνατῶν ἀεὶ πανταχοῦ αἱρεῖσθαι. ἀναλογιζόμενον παντα, τὰ νῦν δὴ ῥηθέντα, καὶ '
            'ξυντιθέμενα ἀλλήλοις, καὶ διαιρούμενα, πρὸς ἀρετὴν, βίου πῶς ἔχει. καὶ εἰδέναι τί κάλλος πενίᾳ ἢ πλούτῳ κραθὲν, καὶ '
            'μετὰ ποίας τινὸς ψύχης ἕξεως κακὸν ἢ, ἀγαθὸν ἐργάζεται — καὶ πάντα τὰ τοιαῦτα τῶν φύσει περὶ ψυχὴν ὄντων, καὶ τῶν '
            'ἐπικτήτων, τί ξυγκεραννύμενα πρὸς ἄλληλα ἐργάζεται. ὥστε ἐξ ἁπάντων αὐτῶν δυνατὸν εἶναι συλλογισάμενον αἱρεῖσθαι, πρὸς '
            'τὴν τῆς ΨΥΧΗΣ ΦΥΣΙΝ ἀποβλέποντα, τόν τε χείρω καὶ τὸν ἀμείνω ΒΙΟΝ. <i>Plat.</i> de <i>Repub.</i> Lib. 10.')

TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)


def norm(t):
    t = t.replace('\u0311', '\u0342').replace('\u0315', '’')   # the XML's circumflex (inverted breve) and elision mark in Greek
    t = unicodedata.normalize('NFC', t)
    return t.replace('\u200a', '').replace('\u2009', ' ').replace('\xa0', ' ').replace('\u2002', ' ').replace('\u2003', ' ')


class Para:
    def __init__(self, target):
        self.target = target; self.start = None; self.end = None; self.items = []; self.margins = []; self.notes = []

    def text(self): return ''.join(x[1] for x in self.items if x[0] == 'c')


def parse():
    s = open(os.path.join(W, 'oll', XML), encoding='utf-8').read()
    a = s.find('<div type="originalcontent"'); b = s.find('<index ')
    x = s[a:b]
    paras = []; cur = [None]; target = [None]; ital = [0]; sc = [0]; divstack = []
    note = [None]; in_head = [None]; verse = [False]; histack = []; in_opener = [False]
    toks = TOK.findall(x); k = 0

    def para():
        if note[0] is not None:
            p = Para(None); note[0]['paras'].append(p); return p
        p = Para(target[0]); paras.append(p); cur[0] = p; return p

    def close():
        if note[0] is not None: note[0]['cur'] = None; return
        cur[0] = None

    def emit(ch):
        if note[0] is not None:
            if note[0]['cut']: return
            if ch == '[': note[0]['cut'] = True; report['Kennedy additions cut from notes'].append(1); return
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
        if tag in ('pb', 'CharCode'): continue
        if tag == 'div':
            if cl:
                if divstack: divstack.pop()
                continue
            did = at.get('id', '')[-3:] if at.get('id', '').startswith(PRE + '_div_') else None
            divstack.append(did)
            if did in MAP: close(); target[0] = MAP[did]
            continue
        if tag == 'note' and not cl:
            depth = 1; j = k; body = []
            while depth:
                y = toks[j]; j += 1
                if re.match(r'<note\b', y): depth += 1
                elif y.startswith('</note'): depth -= 1
                if depth: body.append(y)
            k = j; inner = ''.join(body)
            if at.get('type') == 'margin':
                mt = norm(html.unescape(re.sub(r'<[^>]+>', '', inner))); mt = re.sub(r'\s+', ' ', mt).strip()
                if cur[0] is None: para()
                cur[0].margins.append(mt)
                continue
            lab = re.search(r'<label[^>]*>(.*?)</label>', inner, re.S)
            lab = html.unescape(re.sub(r'<[^>]+>', '', lab.group(1))).strip().rstrip('.') if lab else ''
            if re.fullmatch(r'\d+', lab): report['Kennedy notes dropped'].append(lab); continue
            if in_opener[0]: report['Kennedy note on the Greek epigraph dropped'].append(lab); continue
            if lab not in ('*', '†'): report['note with an odd label'].append(lab)
            inner = re.sub(r'<label[^>]*>.*?</label>', '', inner, count=1, flags=re.S)
            n = {'mark': lab, 'paras': [], 'cur': None, 'cut': False}
            if cur[0] is None: para()
            cur[0].notes.append(n); cur[0].items.append(('note', len(cur[0].notes) - 1))
            saved = (ital[0], sc[0]); ital[0] = sc[0] = 0; note[0] = n
            sub = TOK.findall(inner); toks[k:k] = sub + ['<!--endnote-->']
            n['saved'] = saved
            continue
        if tag == 'ref':
            if at.get('type') == 'footnote':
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
            # the label of an unlisted chapter runs on in the text ("CHAP. I."), and so does a label at the head of a paragraph or
            # an item ("1."); the labels of listed divs are dropped
            prev = toks[k - 2] if k >= 2 else ''
            body = []
            while not toks[k].startswith('</label'): body.append(toks[k]); k += 1
            k += 1
            lt = html.unescape(re.sub(r'<[^>]+>', '', ''.join(body))).strip()
            if note[0] is None and divstack and divstack[-1] not in MAP and re.fullmatch(r'chapter [ivx]+', lt):
                close(); para()
                for ch in 'CHAP. %s. ' % ROMAN[lt.split()[1]]: emit(ch)
            elif re.match(r'<(p|item)\b', prev):
                for ch in norm(lt) + ' ': emit(ch)
                report['paragraph labels kept'].append(lt)
            continue
        if tag == 'head':
            if note[0] is not None: continue
            if not cl:
                listed = divstack and divstack[-1] in MAP
                if listed: close(); in_head[0] = []
                else:
                    # the head of the Advices, inside the Account's div: a new unit stream
                    nxt = html.unescape(re.sub(r'<[^>]+>', '', ''.join(toks[k:k + 6])))
                    if nxt.strip().startswith('A Few advices'): close(); target[0] = ('Adv', '0', None)
                    elif cur[0] is None or not cur[0].text().strip().startswith('CHAP.'): close()
                continue
            if in_head[0] is not None:
                ht = re.sub(r'\s+', ' ', ''.join(in_head[0])).strip(); in_head[0] = None
                report['heads'].append(ht)
            elif target[0][0] != 'Adv':
                emit('.'); report['chapter heads in the text'].append(cur[0].text().strip() if cur[0] else '')
            close(); continue
        if tag == 'opener': in_opener[0] = not cl
        if tag == 'br':
            if in_head[0] is not None: in_head[0].append(' ')
            elif note[0] is None and cur[0] is not None: cur[0].items.append(('br',))
            continue
        if tag == 'l':
            if cl: continue
            if note[0] is None and verse[0] and cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('br',))
            elif note[0] is None: close()
            verse[0] = True; continue
        if tag == 'lg':
            if note[0] is None: close()
            verse[0] = not cl; continue
        if tag in ('p', 'item', 'closer', 'bibl', 'trailer', 'salute', 'dateline', 'signed', 'opener', 'epigraph', 'cit', 'list'):
            if note[0] is not None:
                if tag == 'p' and not cl and note[0]['cur'] is not None and note[0]['cur'].text().strip(): note[0]['cur'] = None
                continue
            if tag == 'p' and verse[0]: continue
            if not cl or tag in ('p', 'item', 'closer', 'bibl', 'trailer', 'salute', 'dateline', 'signed'): close()
            continue
        if tag in ('date', 'figure', 'resource', 'figcaption', 'quote', 'pages', 'seealso', 'headword', 'mainentry', 'subentry', 'alphabreak'): continue
        report['tag'].append(tag)
    close()
    return paras


# ---------- OCR ----------
def fold(t):
    """Lower case with long s, s and f made one letter; one character for one, so that offsets hold."""
    return t.lower().replace('ſ', 'f').replace('s', 'f').replace('æ', 'a').replace('œ', 'o')


def owords(t):
    t = fold(html.unescape(t))
    t = re.sub(r'(\w)-\s+(\w)', r'\1\2', t)
    return re.findall(r'[a-z]+', t)


SECOND, OFFSET2 = 'bim_eighteenth-century_the-elements-of-moral-ph_fordyce-david_1754', 1   # the ECCO film: printed page = leaf less one


def leaves(ia=IA):
    x = open(os.path.join(W, 'ia', ia + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    return [owords(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p))) for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)]


def place(paras, L):
    """Insert the 1754 page breaks: each leaf's first words are found in the text after the last leaf's."""
    tw = []; at = []   # the words of the printed text and, for each, (para, item) of its first letter
    for pi, p in enumerate(paras):
        if p.target is None or p.target[0] not in BODY: continue
        chars = []; idx = []
        for ii, it in enumerate(p.items):
            if it[0] == 'c': chars.append(it[1]); idx.append(ii)
        for m in re.finditer(r'[a-z]+', fold(''.join(chars))): tw.append(m.group()); at.append((pi, idx[m.start()]))
    pos = 0; starts = []
    first = next(k for k, l in enumerate(L) if k > 5 and fold('preliminaries') in l)
    L2 = leaves(SECOND)

    def find(lw, pos):
        win = tw[pos:pos + 2 * len(lw) + 300]
        sm = difflib.SequenceMatcher(None, lw, win, autojunk=False)
        bl = [b for b in sm.get_matching_blocks() if b.size >= 3]
        if not bl: return None
        b0 = bl[0]
        # back over the leaf's first words where they are close to the text's (a misread word at the head of the page)
        a, b = b0.a, b0.b
        while a > 0 and b > 0 and difflib.SequenceMatcher(None, lw[a - 1], win[b - 1]).ratio() >= 0.6: a -= 1; b -= 1
        inside = [x for x in bl if x.b <= b0.b + 1.5 * len(lw)]
        return pos + b, sum(x.size for x in inside) / len(lw), pos + inside[-1].b + inside[-1].size
    for k in range(first, len(L)):
        lw = L[k]
        if len(lw) < 8 or pos >= len(tw): continue
        r = find(lw, pos)
        if r is None or r[1] < 0.5:
            # a poor scan or OCR: the same page in the ECCO film
            k2 = k - OFFSET + OFFSET2
            r2 = find(L2[k2], pos) if 0 <= k2 < len(L2) and len(L2[k2]) >= 8 else None
            if r2 and (r is None or r2[1] > r[1]): report['leaf placed by the ECCO film'].append((k, round(r[1], 2) if r else None, round(r2[1], 2))); r = r2
        if r is None: report['leaf not found in the text'].append(k); continue
        t0, got, end = r
        if got < 0.5: report['leaf with a weak match'].append((k, round(got, 2)))
        if k > first: starts.append((t0, k))
        pos = end
    # the pages: the leaf less OFFSET
    breaks = collections.defaultdict(list)
    for t0, k in starts: breaks[at[t0][0]].append((at[t0][1], str(k - OFFSET), k))
    leaf_of = {str(first - OFFSET): first}
    for t0, k in starts: leaf_of[str(k - OFFSET)] = k
    # each paragraph: the page it starts on and its breaks
    cur = str(first - OFFSET)
    for pi, p in enumerate(paras):
        if p.target is None or p.target[0] not in BODY: continue
        bs = sorted(breaks.get(pi, []))
        first_c = next((ii for ii, it in enumerate(p.items) if it[0] == 'c' and it[1].strip()), None)
        ins = []
        for ii, pg, k in bs:
            if first_c is not None and ii <= first_c: cur = pg
            else: ins.append((ii, pg))
        p.start = cur
        for ii, pg in sorted(ins, reverse=True): p.items.insert(ii, ('pb', pg))
        if ins: cur = max(ins)[1] if False else sorted(ins)[-1][1]
        p.end = cur
    report['leaves placed'] = len(starts) + 1
    gaps = [(a[1], b[1], b[0] - a[0]) for a, b in zip(starts, starts[1:]) if b[1] != a[1] + 1]
    report['leaves skipped'] = gaps
    return leaf_of


paras = parse()
L = leaves()
leaf_of = place(paras, L)

units = []; titles = dict(TITLES); sections = []
bytarget = collections.OrderedDict()
for p in paras:
    if p.target is None: report['paragraph outside the map'].append(p.text()[:60]); continue
    if not p.text().strip() and not p.notes: continue
    bytarget.setdefault(p.target[:2], []).append(p)
for (book, chap), ps in bytarget.items():
    tl = next((MAP[d][2] for d in MAP if MAP[d][:2] == (book, chap) and MAP[d][2]), None)
    if tl: titles['%s.%s' % (book, chap)] = tl
    if book in SINGLE: groups = [ps]
    elif book in MS:
        # Fordyce's numbered paragraphs; the Advices one unit a maxim, joined to 300 characters
        groups = []; pend = []
        for p in ps:
            num = lambda q: re.match(r'\d+\.\s', q.text().strip())
            if pend and (book == 'Acc' and num(p) and any(num(q) for q in pend) or book == 'Adv' and sum(len(q.text().strip()) for q in pend) >= MIN):
                groups.append(pend); pend = []
            pend.append(p)
        if pend: groups.append(pend)
    else:
        groups = []; pend = []
        for p in ps:
            pend.append(p)
            if sum(len(q.text().strip()) for q in pend) >= MIN: groups.append(pend); pend = []
        if pend:
            if groups: groups[-1] += pend
            else: groups.append(pend)
    for n, g in enumerate(groups, 1):
        uid = book if book in SINGLE else '%s.%s.%d' % (book, chap, n)
        units.append({'id': uid, 'book': book, 'chap': chap, 'para': '0' if book in SINGLE else str(n), 'kind': KIND.get(book, 'section'), 'paras': g})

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
    flush()
    return ''.join(out)


def title_leaf(u):
    ws = set(owords(' '.join(p.text() for p in u['paras'])))
    return max(((len(ws & set(L[c])) / max(1, len(ws)), c) for c in range(0, 10)))[::-1]


for u in units:
    items = []; notes = []; margins = []; pg = u['paras'][0].start
    for i, p in enumerate(u['paras']):
        if i:
            items.append(('para',))
            if p.start != u['paras'][i - 1].end and p.start is not None: items.append(('pb', p.start))
        base = len(notes)
        for x in p.items: items.append(('note', x[1] + base) if x[0] == 'note' else x)
        notes += p.notes; margins += [m for m in p.margins if m]
    while items and items[-1][0] == 'c' and not items[-1][1].strip(): items.pop()
    while items and items[0][0] == 'c' and not items[0][1].strip(): items.pop(0)
    h = build(items)
    h = re.sub(r' *\x00P\x00 *', '\x00P\x00', h); h = re.sub(r'(\x00P\x00)+', '\x00P\x00', h)
    h = re.sub(r'  +', ' ', h)
    nrecs = []
    for n in notes:
        nitems = []
        for i, q in enumerate(n['paras']):
            if i: nitems.append(('c', ' ', False))
            nitems += q.items
        nh = re.sub(r'\s+', ' ', build(nitems)).strip()
        nh = re.sub(r'\s*<i>\s*</i>\s*$', '', nh).strip()
        nrecs.append({'mark': n['mark'], 'html': nh})
    h = re.sub(r'\x00N\d+\x00', '', h)
    pages = []

    def add(tok, leaf):
        pages.append({'vol': VOL, 'scan': leaf + 1 if leaf is not None else 0, 'printed': tok, 'leaf': leaf if leaf is not None else 0})
    if u['book'] == 'Tit':
        lf, scr = title_leaf(u); add('[%d]' % (lf - OFFSET), lf)
        report['title page leaf'] = (lf, round(scr, 2))
    elif u['book'] in BODY:
        add(pg, leaf_of.get(pg))

    def pbsub(m):
        add(m.group(1), leaf_of.get(m.group(1))); q = pages[-1]
        return ' <span class="pb" data-pg="%s:%d"> p. %s </span> ' % (VOL, q['scan'], q['printed'])
    h = re.sub(r'\x00PB([^\x00]+)\x00', pbsub, h)
    h = re.sub(r' +', ' ', h)
    h = h.replace('\x00P\x00', '<span class="para"></span>')
    h = re.sub(r'\s*(<span class="para"></span>)\s*', r'\1', h)
    h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*(<span class="para"></span>)', r'\2\1', h).strip()
    h = re.sub(r'^(<span class="para"></span>)+', '', h)
    m_end = re.search(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*$', h)
    if m_end: h = h[:m_end.start()]; pages.pop(); report['page break at the end of a unit, moved on'].append(u['id'])
    seen = set(); pages[:] = [q for q in pages if not (q['printed'] in seen or seen.add(q['printed']))]
    for q in pages: q['z'] = 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA, q['leaf'])
    for q in pages:
        if q['printed'] and not q['scan']: report['page without a leaf'].append((u['id'], q['printed']))
    if u['book'] in MS:
        def angle(m):
            if m.group(1) in ANGLE_KEEP: return m.group(0)
            report['Kennedy angle brackets dropped'].append(m.group(1)); return ''
        h = re.sub(r'\s*\u3008([^\u3009]*)\u3009', lambda m: angle(m) if m.group(1) not in ANGLE_KEEP else ' ' + m.group(0).strip(), h)   # NFC makes U+2329 U+3008
    if u['id'] == 'B1.0.1':
        assert h.startswith('[Μ]άλιστα') and '<' not in h, h[:80]; h = EPIGRAPH; report['epigraph read from the print'] = 1
    if u['id'] == 'B1.0.2':
        c = '<i>Plat.</i> de <i>Repub.</i> Lib. 10.<span class="para"></span>'; assert h.startswith(c); h = h[len(c):]
    for k, old, new in FIX:
        if k == u['id']:
            assert h.count(old) == 1, (k, old); h = h.replace(old, new); report['slip of the XML corrected from the print'].append((k, old, new))
    rec = {'id': u['id'], 'book': u['book'], 'chap': u['chap'], 'para': u['para'], 'kind': u['kind'], 'html': h, 'notes': nrecs,
           'pages': pages, 'margin': ' · '.join(margins), 'citedBy': []}
    sections.append(rec)

assert len(report['slip of the XML corrected from the print']) == len(FIX)
ids = [s['id'] for s in sections]
dup = [k for k, v in collections.Counter(ids).items() if v > 1]
assert not dup, dup
data = {'sections': sections, 'titles': titles, 'rows': []}
os.makedirs(OUT, exist_ok=True)
json.dump(data, open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rep = {k: v for k, v in report.items()}
rep['Kennedy additions cut from notes'] = len(report['Kennedy additions cut from notes'])
rep['Kennedy notes dropped'] = len(report['Kennedy notes dropped'])
json.dump(rep, open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
LN = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in sections)
print(len(sections), 'units', dict(collections.Counter(x['book'] for x in sections)), 'notes', sum(len(x['notes']) for x in sections),
      'margins', sum(len(x['margin'].split(' · ')) for x in sections if x['margin']))
print('length min/median/max', LN[0], LN[len(LN) // 2], LN[-1])
for k, v in rep.items():
    print(' ', k, len(v) if isinstance(v, (list, dict)) else v, (v[:8] if isinstance(v, list) else v if isinstance(v, dict) else ''))
