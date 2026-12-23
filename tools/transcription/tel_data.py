# Build the data of the editions made from Liberty Fund's Education for Life (Turnbull, ed. Stewart and Wood, 2014; OLL title 2830).
# Usage: python3 -I tools/transcription/tel_data.py
# Reads work/turnbull_life/oll/Turnbull_1640.xml and the djvu OCR of the scans in work/turnbull_life/ia/. Writes, for each edition of
# tools/transcription/tel_common.py, work/turnbull_life/<key>/data.json (sections, titles), and work/turnbull_life/report.json.
# The plan: editions/turnbull-correspondence-1718/provenance/PLAN.md. Kept: the letters (with the address, date and salutation as the
# editors print them), the manuscript treatise, the title pages of the prints and the texts Liberty Fund prints, with Turnbull's notes
# (symbols and letters) and his marginal summaries. Left out: the editors' introduction, principles, notes on the texts, notes
# (arabic numbers), their additions in square brackets in Turnbull's notes, the heads of the letters (number, addressee, manuscript),
# the half-titles of the pieces, the two graduation theses, the plates, the bibliography and the index. The editors' angle brackets
# in the manuscripts (their supplements of letters, words and punctuation) are kept as printed.
# Page breaks are the editors' <pb ed="orig">: the pages of the prints and of the manuscript treatise. Each printed page is placed on
# its leaf of the scan by the OCR (word pairs shared with the leaf); a title page by the best OCR match before the first page.
import collections, html, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tel_common import EDS, W, XML, SHORTKEY, ia_link, data_path

report = collections.defaultdict(list)
MIN = 300   # a paragraph under MIN characters joins the next
COR, RS, MIR, CHR, IMP, TD, JUS, PAI = list(EDS)

# div id -> (edition, book, chap, title). A title with {first} takes the first words of the chapter's text. A div not listed goes on in
# the unit stream it stands in; SKIP divs and the divs under them are left out. Heads of listed divs are titles, not text.
MAP = {}
LETTERS = ['%03d' % d for d in range(13, 34) if d != 28]
for n, d in enumerate(LETTERS, 1): MAP[d] = (COR, 'L', str(n), None)
MAP['028'] = (COR, 'L', '15', None)   # Andrew Millar's postscript to letter 15
MAP.update({'057': (RS, 'RS', '0', None), '058': (RS, 'PS', '0', None)})
MAP.update({'061': (MIR, 'Tit', '0', None), '062': (MIR, 'Adv', '0', None), '063': (MIR, 'Pref', '0', None), '064': (MIR, 'Adv3', '0', None),
            '065': (MIR, 'P1', '0', 'Introduction'), '066': (MIR, 'P1', '0', 'Introduction')})
ROM = 'I II III IV V VI VII VIII IX X'.split()
for k in range(4): MAP['%03d' % (67 + k)] = (MIR, 'P1', str(k + 1), 'Section %s. {first}' % ROM[k])
MAP['071'] = (MIR, 'P2', '0', None)
for k in range(10): MAP['%03d' % (72 + k)] = (MIR, 'P2', str(k + 1), 'Section %s. {first}' % ROM[k])
MAP['082'] = (MIR, 'P3', '0', None)
for k in range(9): MAP['%03d' % (83 + k)] = (MIR, 'P3', str(k + 1), 'Section %s. {first}' % ROM[k])
MAP['092'] = (MIR, 'Q', '0', None)
for k in range(8): MAP['%03d' % (93 + k)] = (MIR, 'Q', str(k + 1), 'Query %s. {first}' % ROM[k])
MAP['101'] = (MIR, 'App', '0', None)
MAP.update({'104': (CHR, 'Tit', '0', None), '105': (CHR, 'Pref', '0', None),
            '108': (IMP, 'Tit', '0', None), '109': (IMP, 'E', '0', None),
            '112': (TD, 'Tit', '0', None), '113': (TD, 'Ded', '0', None), '114': (TD, 'Pref', '0', None),
            '117': (JUS, 'Tit', '0', None), '118': (JUS, 'Disc', '0', None),
            '121': (PAI, 'Tit', '0', None), '122': (PAI, 'Ded', '0', None), '123': (PAI, 'Ep', '0', None), '124': (PAI, 'Pref', '0', None),
            '125': (PAI, 'C7', '0', None)})
SKIP = {'%03d' % d for d in list(range(1, 13)) + list(range(34, 57)) + [59, 60, 102, 103, 106, 107, 110, 111, 115, 116, 119, 120, 126, 127, 128, 129]}
# (the XML nests its divs wrongly: each listed div holds until the next listed one; a SKIP div leaves out what follows it until then)
# Christianity: the essay follows the preface in the same div; it starts with p. 1
SWITCH = {(CHR, '1'): (CHR, 'E', '0', None)}
TITLES = {
    COR: {'L': 'Letters'},
    RS: {'RS': 'The Religion of the State', 'PS': 'Postscript'},
    MIR: {'Tit': 'Title page', 'Adv': 'Advertisement', 'Pref': 'The Preface', 'Adv3': 'Advertisement to this Edition',
          'P1': 'An Enquiry, &c.: Introduction and Sections I–IV', 'P2': 'Part II', 'P3': 'Part III', 'Q': 'Queries', 'App': 'Appendix'},
    CHR: {'Tit': 'Title page', 'Pref': 'The Preface', 'E': 'The Essay'},
    IMP: {'Tit': 'Title page', 'E': 'An Impartial Enquiry, &c.'},
    TD: {'Tit': 'Title page', 'Ded': 'To Richard Mead, M.D. Physician to his Majesty', 'Pref': 'Preface to the Reader'},
    JUS: {'Tit': 'Title page', 'Disc': 'A Prefatory Discourse, concerning the Advantages Masters ought chiefly to have in view, in reading any ancient Historian, Justin in particular, with young Scholars'},
    PAI: {'Tit': 'Title page', 'Ded': 'Dedication to Lord Viscount Lonsdale', 'Ep': 'An Epistle to the Right Honourable the Lord Viscount Lonsdale, Upon Education, and the Design of this Essay on Painting, &c.',
          'Pref': 'A Preface, concerning Education, Travelling, and the Fine Arts',
          'C7': 'Chapter VII. Observations on the Sameness of good Taste in all the Arts, and in Life and Manners; on the Sources and Foundations of rational Pleasures in our Natures, and the Usefulness of the fine Arts in a liberal Education'}}
CHAPTERED = {(COR, 'L'), (MIR, 'P1'), (MIR, 'P2'), (MIR, 'P3'), (MIR, 'Q')}
SINGLE = {'Tit'} | {(PAI, 'Ded')}
UNNUM = {'Tit'} | {(PAI, 'Ded')}   # pages without a number: placed by the OCR
KIND = {'Tit': 'title'}
# Slips of the XML: (edition, unit, old, new), from the QC against the scans (tools/transcription/tel_qc.py, read against the page
# images) and the readings for slips. Liberty Fund's silent corrections of the printer's misprints are kept (the 1739 Miracles prints
# "PART II." for III on p. 39 and numbers some sections out of sequence; Three Dissertations p. xxii prints "morse" for "more").
FIX = [
    (JUS, 'Tit', 'M.DCC.LXVI.', 'M.DCC.XLVI.'),        # the scan: M.DCC.XLVI. (1746)
    (PAI, 'Tit', 'M.DDC.XL.', 'M.DCC.XL.'),            # the scan: M.DCC.XL.
    (IMP, 'E.19', 'are expressly required', 'are expresly required'),   # p. 20 of the scan
    (IMP, 'E.23', 'his solicitude', 'his sollicitude'),                  # p. 24 of the scan
    # The two readings for slips (work/turnbull_life/slips/out_*.json, out2_*.json), each read on the page image.
    (MIR, 'P1.0.4', 'sine rationeillas rejicere', 'sine ratione illas rejicere'),   # p. 3, note: "ratione illas"
    (MIR, 'P1.2.2', 'a talk so difficult', 'a task so difficult'),                  # p. 6: "taſk"
    (MIR, 'P2.5.2', 'Mark xiii. II, &amp;c.', 'Mark xiii. 11, &amp;c.'),            # p. 19, note: "11"
    (MIR, 'Q.3.1', 'that GODwould let', 'that GOD would let'),                      # p. 86
    (IMP, 'E.6', 'address that favours,', 'address that savours,'),                # p. 6: "ſavours"
    (IMP, 'E.48', 'discourse favours not', 'discourse savours not'),                # p. 55: "ſavours"
    (PAI, 'Ep.6', 'that is sounded upon', 'that is founded upon'),                  # p. vii: "founded"
    (PAI, 'C7.14', 'the manner which they exist', 'the manner in which they exist'),   # p. 133
    (PAI, 'C7.23', 'progresslus', 'progressus'),                                    # p. 135, note: "progreſſus"
    (PAI, 'C7.36', 'Aesluat', 'Aestuat'),                                           # p. 138, note: "Æſtuat"
    (PAI, 'C7.47', 'But not withstanding these', 'But notwithstanding these'),      # p. 142: "notwith-|ſtanding"
    (PAI, 'C7.47', 'no Wonder, the Men arraign', 'no Wonder, that Men arraign'),    # p. 142
    # Two Greek words the gloss readers flagged, read on the page image (the print's στ ligature written out).
    (IMP, 'E.13', 'ὰνἁςαςις', 'ἀνάστασις'),                                       # p. 14, note: "ἀνάϛασις"
    (PAI, 'C7.38', 'ipsa illa <i>ὐϕέλεια</i>', 'ipsa illa <i>ἀϕέλεια</i>'),          # p. 140, note: "ἀϕέλεια"
]

TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)


def norm(t):
    t = unicodedata.normalize('NFC', t)
    return t.replace('\u200a', '').replace('\u2009', ' ').replace('\xa0', ' ').replace('\u2002', ' ').replace('\u2003', ' ')


def single(ed, book): return book in SINGLE or (ed, book) in SINGLE


def unnum(ed, book): return book in UNNUM or (ed, book) in UNNUM


class Para:
    def __init__(self, target, page):
        self.target = target; self.start = page; self.end = page; self.items = []; self.margins = []; self.notes = []

    def text(self): return ''.join(x[1] for x in self.items if x[0] == 'c')


def cut_brackets(items, where):
    """The editors' additions in a note of Turnbull: every [ … ] span (nested ones inside) is cut, with the space before it."""
    out = []; depth = 0; cut = []
    for x in items:
        if x[0] == 'c' and x[1] == '[':
            depth += 1
            if depth == 1:
                cut = []
                while out and out[-1][0] == 'c' and out[-1][1] == ' ': out.pop()
            cut.append('['); continue
        if depth:
            if x[0] == 'c':
                cut.append(x[1])
                if x[1] == ']':
                    depth -= 1
                    if not depth: report['editors\' brackets cut from notes'].append((where, ''.join(cut)[:160]))
            continue
        out.append(x)
    assert not depth, (where, ''.join(cut)[:80])
    return out


def parse():
    s = open(XML, encoding='utf-8').read()
    a = s.find('<div type="part" id="lf1640_div_011"'); b = s.find('<div type="bibliography"')
    x = s[a:b]
    paras = []; cur = [None]; target = [None]; page = collections.defaultdict(lambda: None); ital = [0]; sc = [0]
    note = [None]; heads = collections.defaultdict(list); in_head = [None]; verse = [False]; histack = []
    letter = {}; ms = [None]; in_opener = [False]; joinbr = [0]
    toks = TOK.findall(x); k = 0

    def ed(): return target[0][0] if target[0] else None

    def para():
        if note[0] is not None:
            p = Para(None, None); note[0]['paras'].append(p); return p
        p = Para(target[0], page[ed()]); paras.append(p); cur[0] = p; return p

    def close():
        if note[0] is not None: note[0]['cur'] = None; return
        if cur[0] is not None: cur[0].end = page[ed()]
        cur[0] = None

    def emit(ch):
        if target[0] is None: return
        if note[0] is not None:
            p = note[0]['cur'] or para(); note[0]['cur'] = p
            p.items.append(('c', ch, bool(ital[0]))); return
        if in_head[0] is not None: in_head[0].append(ch); return
        if cur[0] is None:
            if not ch.strip(): return
            para()
        cur[0].items.append(('c', ch, bool(ital[0])))

    def skip_to(close_tag):
        nonlocal k
        depth = 1; name = close_tag
        while depth:
            y = toks[k]; k += 1
            if re.match(r'<%s\b' % name, y) and not y.endswith('/>'): depth += 1
            elif y.startswith('</%s' % name): depth -= 1

    while k < len(toks):
        t = toks[k]; k += 1
        if t == '<!--endnote-->':
            ital[0], sc[0] = note[0]['saved']; nt = note[0]; note[0] = None
            for q in nt['paras']: q.items = cut_brackets(q.items, (target[0][0], target[0][1], nt['mark']))
            continue
        if t.startswith('<!--'): continue
        if not t.startswith('<'):
            txt = norm(html.unescape(t)).replace('\n', ' ')
            if sc[0]: txt = txt.upper()
            for ch in txt: emit(ch)
            continue
        m = re.match(r'<(/?)([\w:.-]+)([^>]*?)(/?)>', t, re.S)
        cl, tag, attrs, selfc = m.group(1), m.group(2), m.group(3), m.group(4)
        at = dict(re.findall(r'([\w:]+)\s*="([^"]*)"', attrs))
        if tag == 'pb':
            if at.get('ed') == 'orig':
                while not toks[k].startswith('</pb'): k += 1
                k += 1
                if target[0] is None: continue
                n = at['n']; e = ed()
                if (e, n) in SWITCH:
                    page[e] = n
                    if cur[0] is not None: cur[0].items.append(('pb', n))
                    close(); target[0] = SWITCH[(e, n)]; continue
                if note[0] is not None: report['page break in a note'].append((e, n)); page[e] = n; continue
                page[e] = n
                if in_head[0] is None and cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('pb', n))
                elif cur[0] is not None: cur[0].start = n
            continue
        if tag == 'div':
            # the XML does not close its divs where they end (each letter holds the next): a listed div holds until the next one
            if cl: continue
            did = at.get('id', '')[-3:] if at.get('id', '').startswith('lf1640_div_') else None
            if did in SKIP: close(); target[0] = None; continue
            if did in MAP:
                close(); target[0] = MAP[did][:3] + (did,)
                if MAP[did][1] == 'L' and did != '028': letter[MAP[did][2]] = {'did': did}
                if unnum(MAP[did][0], MAP[did][1]): page[MAP[did][0]] = None
            continue
        if tag == 'div-meta' and not cl: skip_to('div-meta'); continue
        if tag in ('figure', 'trailer', 'table-wrap') and not cl: skip_to(tag); continue
        if tag == 'note' and not cl:
            depth = 1; j = k; body = []
            while depth:
                y = toks[j]; j += 1
                if re.match(r'<note\b', y): depth += 1
                elif y.startswith('</note'): depth -= 1
                if depth: body.append(y)
            k = j; inner = ''.join(body)
            if target[0] is None: continue
            if at.get('type') == 'margin':
                mt = norm(html.unescape(re.sub(r'<[^>]+>', '', inner))); mt = re.sub(r'\s+', ' ', mt).strip()
                if cur[0] is None: para()
                cur[0].margins.append(mt); continue
            lab = re.search(r'<label[^>]*>(.*?)</label>', inner, re.S)
            lab = html.unescape(re.sub(r'<[^>]+>', '', lab.group(1))).strip().rstrip('.') if lab else ''
            if re.fullmatch(r'\d+', lab): report['editors\' notes dropped'].append(lab); continue
            plain = html.unescape(re.sub(r'<[^>]+>', '', inner))
            if re.search(r'\bMS:', plain): report['editors\' note on a manuscript dropped'].append(plain.strip()[:60]); continue
            if in_head[0] is not None: report['note of Turnbull in a heading'].append((target[0][:2], lab)); 
            if not re.fullmatch(r'[a-z]+|[*†‡§‖¶]+', lab): report['note with an odd label'].append(lab)
            inner = re.sub(r'<label[^>]*>.*?</label>', '', inner, count=1, flags=re.S)
            n = {'mark': lab, 'paras': [], 'cur': None}
            if cur[0] is None: para()
            cur[0].notes.append(n); cur[0].items.append(('note', len(cur[0].notes) - 1))
            n['saved'] = (ital[0], sc[0]); ital[0] = sc[0] = 0; note[0] = n
            toks[k:k] = TOK.findall(inner) + ['<!--endnote-->']
            continue
        if target[0] is None: continue
        if tag == 'ref':
            if at.get('type') in ('footnote', 'tocpage') and not cl: skip_to('ref')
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
        if tag == 'label' and not cl:
            # a label before the head of a div (the letter's number, "CHAPTER VII") belongs to the title
            j = k; body = []
            while not toks[j].startswith('</label'): body.append(toks[j]); j += 1
            nxt = next((y for y in toks[j + 1:j + 4] if y.strip()), '')
            if nxt.startswith('<head') and cur[0] is None:
                k = j + 1; heads[target[0]].append(html.unescape(re.sub(r'<[^>]+>', '', ''.join(body))).strip())
            continue
        if tag == 'label': continue
        if tag == 'head':
            if note[0] is not None: continue
            if not cl: close(); in_head[0] = []; continue
            ht = re.sub(r'\s+', ' ', ''.join(in_head[0])).strip(); in_head[0] = None
            heads[target[0]].append(ht); close(); continue
        if tag == 'subhead':
            if in_head[0] is not None and not cl: in_head[0].append(' ')
            continue
        if tag == 'br':
            if in_head[0] is not None or joinbr[0]: emit(' ')
            elif note[0] is None and cur[0] is not None: cur[0].items.append(('br',))
            elif note[0] is not None and note[0]['cur'] is not None: note[0]['cur'].items.append(('br',))
            continue
        if tag == 'opener':
            in_opener[0] = not cl
            if note[0] is None: close()
            continue
        if tag == 'p' and in_opener[0] and not cl and note[0] is None:
            # the source of a letter ("MS: BL Add. MS 4465, fols. 17–18; unpubl."): the editors', for the title
            j = k; body = []; nd = 0
            while nd or not toks[j].startswith('</p'):
                if re.match(r'<note\b', toks[j]): nd += 1
                elif toks[j].startswith('</note'): nd -= 1
                body.append(toks[j]); j += 1
            pt = html.unescape(re.sub(r'<note.*?</note>|<ref\b.*?</ref>', '', ''.join(body), flags=re.S))
            pt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', pt)).strip()
            if pt.startswith('MS:'):
                k = j + 1; ms[0] = pt
                if target[0][1] == 'L': letter[target[0][2]]['ms'] = pt
                continue
        if tag in ('addrline', 'dateline', 'salute', 'signed', 'address'):
            if note[0] is None: close()
            joinbr[0] = 0 if cl else 1
            if tag == 'dateline' and cl and target[0][1] == 'L' and target[0][3] != '028':
                letter[target[0][2]].setdefault('date', paras[-1].text().strip() if paras else '')
            continue
        if tag == 'l':
            if cl: continue
            if note[0] is not None:
                if note[0]['cur'] is not None and note[0]['cur'].text().strip(): note[0]['cur'].items.append(('br',))
                continue
            if verse[0] and cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('br',))
            else: close()
            verse[0] = True; continue
        if tag == 'lg':
            if note[0] is None: close()
            verse[0] = not cl; continue
        if tag in ('p', 'item', 'closer', 'bibl', 'salute', 'opener', 'epigraph', 'cit', 'list', 'quote', 'docimprint'):
            if note[0] is not None:
                if tag == 'p' and not cl and note[0]['cur'] is not None and note[0]['cur'].text().strip(): note[0]['cur'] = None
                continue
            if tag == 'p' and verse[0]: continue
            if tag in ('quote',): continue
            if not cl or tag in ('p', 'item', 'closer', 'bibl'): close()
            continue
        if tag in ('date', 'PlaceName', 'resource', 'figcaption'): continue
        report['tag'].append(tag)
    close()
    return paras, heads, letter


# ---------- OCR ----------
def owords(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)-\s+(\w)', r'\1\2', t)
    return re.findall(r'[a-z]+', t)


def leaves(item):
    x = open(os.path.join(W, 'ia', item + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    return [owords(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p))) for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)]


def pairs(ws): return {(a, b) for a, b in zip(ws, ws[1:])}


R2I = {'i': 1, 'v': 5, 'x': 10, 'l': 50}


def roman(n):
    v = 0
    for a, b in zip(n, n[1:] + ' '):
        v += -R2I[a] if R2I.get(b, 0) > R2I[a] else R2I[a]
    return v


def to_roman(v):
    out = ''
    for a, r in ((50, 'l'), (40, 'xl'), (10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')):
        while v >= a: out += r; v -= a
    return out


def prev_page(n):
    if re.fullmatch(r'\d+', n): return str(int(n) - 1)
    return to_roman(roman(n) - 1)


paras, heads, letter = parse()
for k, v in letter.items():
    if 'ms' not in v: report['letter without a source line'].append(k)
# pages of the paragraphs before the first break of their work: the page before that break
byed = collections.defaultdict(list)
for p in paras:
    if p.target is not None: byed[p.target[0]].append(p)
for e, ps in byed.items():
    nxt = None
    for p in reversed(ps):
        pbs = [x[1] for x in p.items if x[0] == 'pb']
        if pbs: nxt = pbs[0]
        if p.start is not None: nxt = p.start
        elif not unnum(e, p.target[1]) and nxt is not None:
            p.start = prev_page(nxt); p.end = p.end or p.start; report['first page inferred'].append((e, p.target[1], p.start))

sections_by = collections.defaultdict(list); titles_by = {e: dict(TITLES.get(e, {})) for e in EDS}
for e in EDS:
    ps = byed.get(e, [])
    info = EDS[e]; item = info['ia']; L = leaves(item) if item else []; LP = [pairs(w) for w in L]
    # the words of each numbered page, from the text (not the notes)
    pagew = collections.OrderedDict(); order = []
    for p in ps:
        if unnum(e, p.target[1]): continue
        pg = p.start
        for it in p.items:
            if it[0] == 'pb': pg = it[1]
            elif it[0] == 'c' and pg is not None:
                if pg not in pagew: pagew[pg] = []; order.append(pg)
                pagew[pg].append(it[1])
    leaf_of = {}; prev = 0; low = []
    if L:
        for pg in order:
            ws = pairs(owords(''.join(pagew[pg])))
            if not ws: continue
            sc_ = [(len(ws & LP[c]) / len(ws), c) for c in range(prev, min(len(L), prev + 12))]
            best = max(sc_) if sc_ else (0, prev)
            if best[0] < 0.15:   # a gap in the extract (chapters left out): the best leaf after prev
                far = max((len(ws & LP[c]) / len(ws), c) for c in range(prev, len(L)))
                if far[0] >= 0.25: best = far; report['%s page found after a gap' % SHORTKEY[e]].append((pg, round(far[0], 2), far[1]))
            if best[0] < 0.15: low.append((pg, round(best[0], 2), best[1])); continue
            leaf_of[pg] = best[1]; prev = best[1]
        for i, pg in enumerate(order):
            if pg in leaf_of: continue
            a = next((leaf_of[q] + (i - j) for j, q in reversed(list(enumerate(order[:i]))) if q in leaf_of), None)
            leaf_of[pg] = a; report['%s pages placed between neighbours' % SHORTKEY[e]].append((pg, a))
        jumps = [(a, leaf_of[a], b, leaf_of[b]) for a, b in zip(order, order[1:]) if leaf_of.get(a) is not None and leaf_of.get(b) is not None and leaf_of[b] - leaf_of[a] != 1]
        report['%s leaf steps other than 1' % SHORTKEY[e]] = jumps
        report['%s pages with a weak OCR match' % SHORTKEY[e]] = low
        report['%s pages placed' % SHORTKEY[e]] = len(leaf_of)
    first_leaf = min([v for v in leaf_of.values() if v is not None] or [len(L)])
    # group paragraphs into units
    bytarget = collections.OrderedDict()
    for p in ps:
        if not p.text().strip() and not p.notes: continue
        bytarget.setdefault(p.target[1:3], []).append(p)
    units = []
    for (book, chap), gp in bytarget.items():
        dids = [d for d in MAP if MAP[d][0] == e and MAP[d][1:3] == (book, chap)]
        tl = next((MAP[d][3] for d in dids if MAP[d][3]), None)
        first = re.sub(r'\s+', ' ', gp[0].text()).strip()
        if book == 'L':
            lt = letter[chap]; hd = heads.get((e, book, chap, lt['did']), [])
            num = hd[0].rstrip('.') if hd else chap; to = hd[1] if len(hd) > 1 else ''
            to = re.sub(r"[A-Z][A-Z'’]+", lambda m: m.group().capitalize() if len(m.group()) > 1 else m.group(), to)
            tl = '%s. %s. %s' % (num, to, lt.get('date', '').rstrip('.,'))
            if chap == '15': tl += '; with a postscript by Andrew Millar'
            if lt.get('ms'): tl += ' (%s)' % re.sub(r';\s*unpubl\.?$', '', lt['ms'][3:].strip())
            assert num == chap, (num, chap)
        if tl:
            fw = first.split(' ')
            tl = tl.replace('{first}', ' '.join(fw[:10]) + ('…' if len(fw) > 10 else ''))
            titles_by[e]['%s.%s' % (book, chap) if (e, book) in CHAPTERED else book] = tl
        if single(e, book): groups = [gp]
        else:
            groups = []; pend = []
            for p in gp:
                pend.append(p)
                if sum(len(q.text().strip()) for q in pend) >= MIN: groups.append(pend); pend = []
            if pend:
                if groups: groups[-1] += pend
                else: groups.append(pend)
        for n, g in enumerate(groups, 1):
            uid = book if single(e, book) else ('%s.%s.%d' % (book, chap, n) if (e, book) in CHAPTERED else '%s.%d' % (book, n))
            units.append({'id': uid, 'book': book, 'chap': chap, 'para': '0' if single(e, book) else str(n), 'kind': KIND.get(book, 'section'), 'paras': g})
    report['%s heads' % SHORTKEY[e]] = {'%s.%s' % k[1:3]: v for k, v in heads.items() if k and k[0] == e}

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

    def scan_of(pg):
        lf = leaf_of.get(pg)
        if lf is None and re.fullmatch(r'\d+', pg or ''):
            n = int(pg)
            lf = leaf_of[str(n - 1)] + 1 if leaf_of.get(str(n - 1)) is not None else (leaf_of[str(n + 1)] - 1 if leaf_of.get(str(n + 1)) is not None else None)
        return lf

    last_unnum = 0

    def join_split(items, e, uid):
        """A word divided at a page break ("Chri-<pb/>stian"): the word is joined and the break follows it."""
        i = 0; items = list(items)
        while i < len(items):
            x = items[i]
            if (x[0] == 'pb' and i >= 2 and items[i - 1][:2] == ('c', '-') and items[i - 2][0] == 'c' and items[i - 2][1].isalpha()
                    and i + 1 < len(items) and items[i + 1][0] == 'c' and items[i + 1][1].isalpha()):
                del items[i - 1]; i -= 1; pbx = items.pop(i)
                k = i
                while k < len(items) and items[k][0] == 'c' and items[k][1] != ' ': k += 1
                w = ''.join(y[1] for y in items[max(0, i - 12):k] if y[0] == 'c').split(' ')[-1]
                report['words divided at a page break, joined'].append((SHORTKEY[e], uid, w))
                items.insert(k + 1 if k < len(items) and items[k][0] == 'c' else k, pbx); i = k + 1
            i += 1
        return items

    for u in units:
        items = []; notes = []; margins = []; pg = u['paras'][0].start
        for i, p in enumerate(u['paras']):
            if i:
                items.append(('para',))
                if p.start != u['paras'][i - 1].end and p.start is not None: items.append(('pb', p.start))
            base = len(notes)
            for x in p.items: items.append(('note', x[1] + base) if x[0] == 'note' else x)
            notes += p.notes; margins += [m for m in p.margins if m]
        items = join_split(items, e, u['id'])
        while items and items[-1][0] == 'c' and not items[-1][1].strip(): items.pop()
        while items and items[0][0] == 'c' and not items[0][1].strip(): items.pop(0)
        h = build(items)
        h = re.sub(r' *\x00P\x00 *', '\x00P\x00', h); h = re.sub(r'(\x00P\x00)+', '\x00P\x00', h)
        h = re.sub(r'  +', ' ', h)
        nrecs = []
        for nt in notes:
            nitems = []
            for i, q in enumerate(nt['paras']):
                if i: nitems.append(('c', ' ', False))
                nitems += q.items
            nh = re.sub(r'\s+', ' ', build(nitems)).replace('\x00P\x00', ' / ').strip()
            nh = re.sub(r'\s*/\s*$', '', re.sub(r'^\s*/\s*', '', nh))
            nh = re.sub(r'\s*<i>\s*</i>\s*', ' ', nh).strip(); nh = re.sub(r'<i>(\s+)', r'\1<i>', nh); nh = re.sub(r'(\s+)</i>', r'</i>\1', nh)
            nh = re.sub(r'  +', ' ', nh).strip()
            nrecs.append({'mark': nt['mark'], 'html': nh})
        h = re.sub(r'\x00N\d+\x00', '', h)   # note calls: dropped from the text (the notes keep their order)
        pages = []

        def add(tok, leaf):
            if e == RS:
                pages.append({'vol': 'MS', 'scan': int(tok), 'printed': tok, 'leaf': 0, 'tok': tok}); return   # no scan: the page number
            pages.append({'vol': info['vol'], 'scan': leaf + 1 if leaf is not None else 0, 'printed': tok, 'leaf': leaf if leaf is not None else 0, 'tok': tok})
        if e == COR: pass
        elif unnum(e, u['book']):
            if L:
                win = (last_unnum, first_leaf)
                ws = pairs(owords(' '.join(p.text() for p in u['paras'])))
                scr, lf = max(((len(ws & LP[c]) / max(1, len(ws)), c) for c in range(*win)), default=(0, 0))
                last_unnum = lf + 1
                if scr < 0.2: report['unnumbered unit with a weak OCR match'].append((SHORTKEY[e], u['id'], round(scr, 2), lf))
                add('[%d]' % (lf + 1), lf)
        else:
            if pg is None: report['unit without a page'].append((SHORTKEY[e], u['id'])); add('', None)
            else: add(pg, scan_of(pg))

        def pbsub(m):
            add(m.group(1), scan_of(m.group(1))); q = pages[-1]
            return ' <span class="pb" data-pg="%s:%d"> p. %s </span> ' % (q['vol'], q['scan'], q['printed'])
        h = re.sub(r'\x00PB([^\x00]+)\x00', pbsub, h)
        h = re.sub(r' +', ' ', h)
        h = h.replace('\x00P\x00', '<span class="para"></span>')
        h = re.sub(r' +</i>', '</i> ', h); h = re.sub(r'<i> +', ' <i>', h); h = re.sub(r'  +', ' ', h)
        if e == COR:   # the editors' conjectures in square brackets (a place in a dateline): left out, as in the notes
            for m in re.findall(r'\[[^\]]*\],? ?', h): report['editors\' brackets cut from the letters'].append((u['id'], m))
            h = re.sub(r'\[[^\]]*\],? ?', '', h)
        h = re.sub(r'\s*(<span class="para"></span>)\s*', r'\1', h)
        h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*(<span class="para"></span>)', r'\2\1', h).strip()
        h = re.sub(r'^(<span class="para"></span>)+', '', h)
        m_end = re.search(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*$', h)
        if m_end: h = h[:m_end.start()]; pages.pop(); report['page break at the end of a unit, moved on'].append((SHORTKEY[e], u['id']))
        m_start = re.match(r'^<span class="pb"[^>]*>[^<]*</span>\s*', h)
        if m_start: h = h[m_start.end():]; report['page break at the start of a unit'].append((SHORTKEY[e], u['id']))
        seen = set(); pages[:] = [q for q in pages if not (q['tok'] in seen or seen.add(q['tok']))]
        for q in pages:
            del q['tok']; q['z'] = ia_link(item).replace('{leaf}', str(q['leaf'])) if item else ''
        for q in pages:
            if item and q['printed'] and not q['scan']: report['page without a leaf'].append((SHORTKEY[e], u['id'], q['printed']))
        for fe, k_, old, new in FIX:
            if fe == e and k_ == u['id']:
                where = [i for i, x in enumerate([h] + [n['html'] for n in nrecs]) if old in x]
                assert len(where) == 1 and ([h] + [n['html'] for n in nrecs])[where[0]].count(old) == 1, (e, k_, old, where)
                if where[0] == 0: h = h.replace(old, new)
                else: nrecs[where[0] - 1]['html'] = nrecs[where[0] - 1]['html'].replace(old, new)
                report['slip of the XML corrected'].append((SHORTKEY[e], k_, old, new))
        sections_by[e].append({'id': u['id'], 'book': u['book'], 'chap': u['chap'], 'para': u['para'], 'kind': u['kind'], 'html': h, 'notes': nrecs,
                               'pages': pages, 'margin': ' · '.join(margins), 'citedBy': []})

assert len(report['slip of the XML corrected']) == len(FIX), (len(report['slip of the XML corrected']), len(FIX))
for e in EDS:
    S = sections_by[e]
    ids = [s['id'] for s in S]
    dup = [k for k, v in collections.Counter(ids).items() if v > 1]
    assert not dup, (e, dup)
    os.makedirs(os.path.dirname(data_path(e)), exist_ok=True)
    json.dump({'sections': S, 'titles': titles_by[e], 'rows': []}, open(data_path(e), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    LN = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in S)
    print('%-38s %4d units, %3d notes, %3d margins, length min/median/max %d/%d/%d' % (e, len(S), sum(len(x['notes']) for x in S),
          sum(1 for x in S if x['margin']), LN[0], LN[len(LN) // 2], LN[-1]), dict(collections.Counter(x['book'] for x in S)))
rep = {k: v for k, v in report.items()}
rep['editors\' notes dropped'] = len(report['editors\' notes dropped'])
json.dump(rep, open(os.path.join(W, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in rep.items():
    if 'heads' in k: continue
    print(' ', k, len(v) if isinstance(v, (list, dict)) else v, (v[:6] if isinstance(v, list) else ''))
