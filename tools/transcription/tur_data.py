# Build the data of the Turnbull edition from Broadie's text in the Liberty Fund XML (OLL titles 1342 and 1822).
# Usage: python3 tools/transcription/tur_data.py <out dir>
# Reads work/turnbull/oll/Turnbull_0968-01.xml and -02.xml and the djvu OCR of the two archive.org copies in work/turnbull/ia/.
# Writes <out>/data.json (sections, titles) and <out>/report.json.
# The text is London 1740 (editions/turnbull-principles-1740/provenance/PLAN.md). Kept: the title pages, the dedication, the
# epistle dedicatory, the prefaces, the text, the contents and the advertisement, with Turnbull's notes (Broadie letters them a, b,
# ... anew on each of his pages) and his marginal summaries. Left out: Broadie's introduction, note on the text, acknowledgments,
# notes (arabic numbers), his additions in square brackets at the end of Turnbull's notes, the bibliography and the index.
# The 1740 page breaks are Broadie's <pb ed="1740">. Unnumbered pages (title pages, dedication, contents, advertisement) are named
# by their scan, "[n]", found by the OCR. Each numbered page is placed on its leaf by the OCR (word pairs shared with the leaf).
import collections, html, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'turnbull')
OUT = sys.argv[1]
report = collections.defaultdict(list)
VOLS = {'TUR40A': ('Turnbull_0968-01.xml', 'lf0968-01', 'bim_eighteenth-century_the-principles-of-moral-_turnbull-george_1740_1'),
        'TUR40B': ('Turnbull_0968-02.xml', 'lf0968-02', 'bim_eighteenth-century_the-principles-of-moral-_turnbull-george_1740_2')}
MIN = 300   # a paragraph under MIN characters joins the next

# the divisions: div id -> (book, chap, title). A title with {first} takes the first words of the chapter's text. A div not listed
# goes on in the unit stream it stands in. Heads of listed divs are titles, not text; heads of other divs are text.
MAP = {'TUR40A': {
    '009': ('TitA', '0', None), '010': ('Ded', '0', None), '011': ('Ep', '0', None), '012': ('Pref', '0', None),
    '013': ('M1', '0', 'Part I. Introduction'), '014': ('CnA', '0', None), '015': ('CnA', '0', None),
    '016': ('M1', '0', 'Part I. Introduction'),
    **{'%03d' % (16 + k): ('M1', str(k), 'Chapter %s. {first}' % r) for k, r in enumerate('I II III IV V VI VII VIII'.split(), 1)},
    '049': ('M1', '9', 'Chapter IX. {first}'),
    '050': ('M2', '0', 'Part II. Introduction'), '051': ('M2', '0', 'Part II. Introduction'),
    **{'%03d' % (51 + k): ('M2', str(k), 'Chapter %s. {first}' % r) for k, r in enumerate('I II III IV'.split(), 1)},
    '056': ('MC', '0', 'Conclusion'),
    **{'%03d' % (56 + k): ('MC', str(k), 'Corolary %s. {first}' % r) for k, r in enumerate('I II III IV V VI VII VIII IX X XI XII'.split(), 1)},
    '069': ('Adv', '0', None)},
    'TUR40B': {
    '007': ('TitB', '0', None), '008': ('TitC', '0', None), '009': ('PrefC', '0', None), '010': ('CnB', '0', None),
    '011': ('C0', '0', None), '012': ('C0', '0', None)}}
# vol. 2: the sections and their propositions, corolaries and queries, numbered in sequence
SEQ = {'C1': ('013', ['014', '015', '016', '017', '018', '019', '020', '021', '022'],
              'Proposition I,Proposition II,Proposition III,Proposition IV,Proposition V,Proposition VI,Proposition VII,Corolary I,Corolary II'),
       'C2': ('023', ['025', '026', '027', '028', '029', '030'], 'Proposition I,Proposition II,Proposition III,Proposition IV,Corolary I,Corolary II'),
       'C3': ('031', ['033', '034', '035', '036', '037', '038', '039', '040', '041', '042'],
              'Proposition I,Proposition II,Corolary I,Corolary II,Corolary III,Proposition III,Corolary I,Corolary II,Corolary III,Corolary IV'),
       'C4': ('043', ['044', '045', '046', '047', '048', '049', '050', '051', '052', '053', '054', '055', '056', '057', '058', '059', '060',
                      '061', '066', '067', '068', '069', '070', '071'],
              'A preliminary proposition,Corolary I,Corolary II,Proposition I,Proposition II,Proposition III,Query I,Query II,Query III,'
              'Query IV,Query V,Query VI,Query VII,Query VIII,Query IX,Proposition IV,Proposition V,Proposition VI,Corolary I,Corolary II,'
              'Corolary III,Corolary IV,Corolary V,Conclusion')}
SECT = {'C1': 'Section I', 'C2': 'Section II', 'C3': 'Section III', 'C4': 'Section IV'}
for b, (head, subs, names) in SEQ.items():
    MAP['TUR40B'][head] = (b, '0', SECT[b] + '. {first}')
    for k, (d, nm) in enumerate(zip(subs, names.split(',')), 1): MAP['TUR40B'][d] = (b, str(k), nm + '. {first}')
MAP['TUR40B']['024'] = ('C2', '0', None); MAP['TUR40B']['032'] = ('C3', '0', None)   # the introductions go on in chapter 0
TITLES = {'TitA': 'Title page (vol. I)', 'Ded': 'Dedication to the Earl of Stanhope', 'Ep': 'The Epistle Dedicatory', 'Pref': 'Preface',
          'M1': 'Part I', 'M2': 'Part II', 'MC': 'Conclusion', 'CnA': 'The Contents (vol. I)', 'Adv': 'Advertisement',
          'TitB': 'Title page (vol. II)', 'TitC': 'Title page of Christian Philosophy', 'PrefC': 'Preface (vol. II)',
          'CnB': 'The Contents (vol. II)', 'C0': 'Introduction. An Explication of the Text', 'C1': 'Section I', 'C2': 'Section II',
          'C3': 'Section III', 'C4': 'Section IV'}
SINGLE = {'TitA', 'Ded', 'TitB', 'TitC', 'Adv'}
KIND = {'TitA': 'title', 'TitB': 'title', 'TitC': 'title', 'CnA': 'contents', 'CnB': 'contents'}
INIT = {('TUR40A', '011'): 'i', ('TUR40B', '011'): '1'}   # pages Broadie does not mark: the epistle's [i], vol. II p. [1]
# Slips of the XML: where Broadie's text departs from London 1740 with no erratum behind it, read from both copies of each volume
# (tools/transcription/tur_vote.py, tur_sheet.py). Broadie's corrections of manifest misprints are kept ("it own", "there
# objection", "does it follows", "an infinity wise", "carry one", "intemperance and self-command", "the ways of which is death",
# "centripedal", "acurately", the repeated section number VI in Part I chapter I), and so is his grammar ("deprives",
# "necessarily implies", "what that means"). Restored: his changes of wording and of spelling.
FIX = [('M1.1.1', 'intervening restraint', 'interveening restraint'), ('M1.1.11', 'good end or it', 'good end for it'),
       ('M1.1.25', 'shew some of us how', 'shew us some how'), ('M1.5.2', 'my treatis on', 'my treatise on'),
       ('M1.6.20', 'powers or qualities', 'powers and qualities'), ('M1.7.3', 'must posses such', 'must possess such'),
       ('M1.9.24', 'after our connexion with', 'after our union with'), ('M1.9.31', 'We annot', 'We cannot'),
       ('M2.2.55', 'the goods in any', 'the goods of any'), ('PrefC.3', 'laws of politics', 'laws of politicks'),
       ('CnB.37', 'our best interests', 'our best interest'), ('C1.1.6', 'we live, above,', 'we live, move,'),
       ('C1.4.7', 'having induced him', 'having indued him'), ('C1.4.7', 'both in the natural and moral world', 'even in the rational world'),
       ('C1.5.1', 'what soever one soweth', 'whatsoever a man soweth'), ('C1.5.4', 'respect to such beings', 'respect to beings'),
       ('C1.5.4', 'consequence sequence', 'consequence'), ('M1.8.8', 'happy con sequences', 'happy consequences'), ('C1.7.12', 'and perfected, is', 'and pursued, is'),
       ('C1.7.15', 'only acquirable', 'only acquireable'), ('C1.7.20', 'real economy', 'real oeconomy'),
       ('C1.7.21', 'powers may be brought', 'powers must be brought'), ('C1.7.23', 'wiser or better', 'wiser nor better'),
       ('C1.7.34', 'absurd assertion', 'absurd question'), ('C1.7.41', 'very subsistence', 'very substance'),
       ('C2.1.7', 'wicked spirits', 'wicked persons'), ('C2.2.26', 'revelation expressly', 'revelation expresly'),
       ('C2.3.14', 'the same of us', 'the same to us'), ('C2.5.2', 'be remembered', 'be remembred'),
       ('C2.5.2', 'well administered', 'well administred'), ('C2.5.3', 'he expressly asserts', 'he expresly asserts'),
       ('C3.6.26', 'see through and', 'see thorough and'), ('C3.6.30', 'specious solicitations', 'specious sollicitations'),
       ('C3.6.30', 'to compleate the', 'to compleat the'), ('C3.6.35', 'the inconveniences and', 'the inconveniencies and'),
       ('C4.6.3', 'reason of that constitution', 'reason of their constitution'), ('C4.6.3', 'different turns to', 'different views to')]
# The heads of the contents as 1740 prints them (TRIAGE J33, item 21.4, 2026-12-31): Broadie sets "CHAPTER I.", "SECTION I." and
# "PART I Introduction."; 1740 has "CHAP. I.", "SECT. I." and "PART I." over "INTRODUCTION.", on two lines. Read on the film
# (tools/transcription/tur_heads.py: Claude Sonnet; the head of Part II checked by Claude Opus). INTRODUCTION. of vol. II and the
# CONCLUSION. stand as 1740 prints them.
HEADS = [('CnA.1', 'PART I <i>Introduction.</i>', 'PART I.<span class="para"></span>INTRODUCTION.'),
         ('CnA.36', 'PART II <i>Introduction.</i>', 'PART II.<span class="para"></span>INTRODUCTION.')]
HEADS += [(k, 'CHAPTER %s. ' % n, 'CHAP. %s. ' % n) for k, n in (('CnA.5', 'I'), ('CnA.10', 'II'), ('CnA.13', 'III'), ('CnA.17', 'IV'),
          ('CnA.20', 'V'), ('CnA.22', 'VI'), ('CnA.26', 'VII'), ('CnA.27', 'VIII'), ('CnA.29', 'IX'), ('CnA.36', 'I'), ('CnA.37', 'II'),
          ('CnA.40', 'III'), ('CnA.43', 'IV'))]
HEADS += [(k, 'SECTION %s. ' % n, 'SECT. %s. ' % n) for k, n in (('CnB.1', 'I'), ('CnB.17', 'II'), ('CnB.31', 'III'), ('CnB.45', 'IV'))]
MINB = {'CnA': 1000, 'CnB': 1000}
UNNUM = {'TitA', 'Ded', 'TitB', 'TitC', 'CnA', 'CnB', 'Adv'}   # pages without a number: placed by the OCR

TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)


def norm(t):
    t = unicodedata.normalize('NFC', t)
    return t.replace('\u200a', '').replace('\u2009', ' ').replace('\xa0', ' ').replace('\u2002', ' ').replace('\u2003', ' ')


class Para:
    def __init__(self, target, page):
        self.target = target; self.start = page; self.end = page; self.items = []; self.margins = []; self.notes = []

    def text(self): return ''.join(x[1] for x in self.items if x[0] == 'c')


def parse(vol):
    fn, pre, ia = VOLS[vol]
    s = open(os.path.join(W, 'oll', fn), encoding='utf-8').read()
    a = s.find('<div type="originalcontent"'); b = s.find('<div type="bibliography"')
    if b < 0: b = s.find('</document>')
    x = s[a:b]
    paras = []; cur = [None]; target = [None]; page = [None]; ital = [0]; sc = [0]; hstack = []; divstack = []
    note = [None]; heads = collections.defaultdict(list); in_head = [None]; verse = [False]; histack = []; seen_pg = collections.Counter()
    toks = TOK.findall(x); k = 0

    def para():
        if note[0] is not None:
            p = Para(None, page[0]); note[0]['paras'].append(p); return p
        p = Para(target[0], page[0]); paras.append(p); cur[0] = p; return p

    def close():
        if note[0] is not None: note[0]['cur'] = None; return
        if cur[0] is not None: cur[0].end = page[0]
        cur[0] = None

    def emit(ch):
        if note[0] is not None:
            if note[0]['cut']: return
            if ch == '[': note[0]['cut'] = True; report['Broadie additions cut from notes'].append(vol); return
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
        cl, tag, attrs, selfc = m.group(1), m.group(2), m.group(3), m.group(4)
        at = dict(re.findall(r'(\w+)\s*="([^"]*)"', attrs))
        if tag == 'pb':
            if at.get('ed') == '1740':
                seen_pg[at['n']] += 1; n = at['n'] if seen_pg[at['n']] == 1 else '%s\x02%d' % (at['n'], seen_pg[at['n']]); page[0] = n
                # skip the marker text "<n>" and the closing tag
                while not toks[k].startswith('</pb'): k += 1
                k += 1
                if note[0] is None and in_head[0] is None and cur[0] is not None and cur[0].text().strip():
                    cur[0].items.append(('pb', n))
                elif note[0] is None and cur[0] is not None: cur[0].start = n
            continue
        if tag == 'div':
            if cl:
                if divstack: divstack.pop()
                continue
            did = at.get('id', '')[-3:] if at.get('id', '').startswith(pre + '_div_') else None
            divstack.append(did)
            if did in MAP[vol]:
                close(); target[0] = MAP[vol][did]
                if target[0][0] in UNNUM: page[0] = None
                if (vol, did) in INIT: page[0] = INIT[(vol, did)]; seen_pg[page[0]] += 1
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
                # a margin note between two sentences with no space round it: the space it took
                last = [x for x in cur[0].items if x[0] == 'c'][-1:]
                if k < len(toks) and re.match(r'[A-Za-z]', toks[k]) and last and last[0][1] in '.;:,!?':
                    cur[0].items.append(('c', ' ', last[0][2])); report['space put for a margin note'].append(cur[0].text()[-25:])
                continue
            lab = re.search(r'<label[^>]*>(.*?)</label>', inner, re.S)
            lab = html.unescape(re.sub(r'<[^>]+>', '', lab.group(1))).strip().rstrip('.') if lab else ''
            if re.fullmatch(r'\d+', lab): report['Broadie notes dropped'].append(lab); continue
            if not re.fullmatch(r'[a-z*†]+', lab): report['note with an odd label'].append(lab)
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
        if tag == 'head':
            if note[0] is not None: continue
            if not cl:
                close()
                listed = divstack and divstack[-1] in MAP[vol]
                if listed: in_head[0] = []
                continue
            if in_head[0] is not None:
                ht = re.sub(r'\s+', ' ', ''.join(in_head[0])).strip(); in_head[0] = None
                heads[target[0]].append(ht)
            close(); continue
        if tag == 'subhead' and in_head[0] is not None:
            in_head[0].append(' '); continue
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
        if tag in ('label', 'date', 'figure', 'resource', 'figcaption', 'quote'): continue
        report['tag'].append(tag)
    close()
    return paras, heads


# ---------- OCR ----------
def owords(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)-\s+(\w)', r'\1\2', t)
    return re.findall(r'[a-z]+', t)


def leaves(vol):
    x = open(os.path.join(W, 'ia', VOLS[vol][2] + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    return [owords(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p))) for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)]


def pairs(ws): return {(a, b) for a, b in zip(ws, ws[1:])}


units = []; titles = dict(TITLES); sections = []; lo_hi = {}
for vol in VOLS:
    paras, heads = parse(vol)
    L = leaves(vol); LP = [pairs(w) for w in L]
    # the words of each numbered page, from the text (not the notes)
    pagew = collections.OrderedDict(); order = []
    for p in paras:
        pg = p.start
        for it in p.items:
            if it[0] == 'pb': pg = it[1]
            elif it[0] == 'c' and pg is not None:
                if pg not in pagew: pagew[pg] = []; order.append(pg)
                pagew[pg].append(it[1])
    leaf_of = {}; prev = 0; low = []
    for pg in order:
        ws = pairs(owords(''.join(pagew[pg])))
        if not ws: continue
        cand = range(prev, min(len(L), prev + 12))
        sc_ = [(len(ws & LP[c]) / len(ws), c) for c in cand]
        best = max(sc_)
        if best[0] < 0.15: low.append((pg, round(best[0], 2), best[1])); continue
        leaf_of[pg] = best[1]; prev = best[1]
    # pages with no words of their own or a weak match: between their neighbours
    for i, pg in enumerate(order):
        if pg in leaf_of: continue
        a = next((leaf_of[q] + (i - j) for j, q in reversed(list(enumerate(order[:i]))) if q in leaf_of), None)
        leaf_of[pg] = a; report['%s pages placed between neighbours' % vol].append((pg, a))
    lo_hi[vol] = (min(v for v in leaf_of.values() if v is not None), max(v for v in leaf_of.values() if v is not None))
    report['%s pages placed' % vol] = len(leaf_of)
    report['%s pages with a weak OCR match' % vol] = low
    jumps = [(a, leaf_of[a], b, leaf_of[b]) for a, b in zip(order, order[1:]) if a in leaf_of and b in leaf_of and leaf_of[b] - leaf_of[a] != 1]
    report['%s leaf steps other than 1' % vol] = jumps
    # group paragraphs into units
    bytarget = collections.OrderedDict()
    for p in paras:
        if p.target is None: report['paragraph outside the map'].append(p.text()[:60]); continue
        if not p.text().strip() and not p.notes: continue
        bytarget.setdefault(p.target[:2], []).append(p)
    ttl = {}
    for (book, chap), ps in bytarget.items():
        # the title: the MAP's, the first one for the chapter
        tl = next((MAP[vol][d][2] for d in MAP[vol] if MAP[vol][d][:2] == (book, chap) and MAP[vol][d][2]), None)
        first = re.sub(r'\s+', ' ', ps[0].text()).strip()
        if tl:
            fw = first.split(' ')
            tl = tl.replace('{first}', ' '.join(fw[:10]) + ('…' if len(fw) > 10 else ''))
            titles['%s.%s' % (book, chap)] = tl
        if book in SINGLE: groups = [ps]
        else:
            groups = []; pend = []
            for p in ps:
                pend.append(p)
                if sum(len(q.text().strip()) for q in pend) >= MINB.get(book, MIN): groups.append(pend); pend = []
            if pend:
                if groups: groups[-1] += pend
                else: groups.append(pend)
        for n, g in enumerate(groups, 1):
            uid = book if book in SINGLE else ('%s.%s.%d' % (book, chap, n) if book in ('M1', 'M2', 'MC', 'C1', 'C2', 'C3', 'C4') else '%s.%d' % (book, n))
            units.append({'id': uid, 'vol': vol, 'book': book, 'chap': chap, 'para': '0' if book in SINGLE else str(n),
                          'kind': KIND.get(book, 'section'), 'paras': g, 'leaf_of': leaf_of, 'L': LP})
    report['%s heads' % vol] = {'%s.%s' % k[:2]: v for k, v in heads.items() if k}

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


def unnum_leaf(u, lo, hi):
    """The leaf of a unit on unnumbered pages: the best OCR match of its words among leaves lo..hi."""
    ws = pairs(owords(' '.join(p.text() for p in u['paras'])))
    if not ws: return lo, 0
    return max(((len(ws & u['L'][c]) / len(ws), c) for c in range(lo, min(hi, len(u['L'])))))[::-1]


SCANS = {}; last_unnum = {}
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
    # note calls: dropped from the text (the notes keep their order); the build has no call mark
    h = re.sub(r'\x00N\d+\x00', '', h)
    pages = []

    def add(tok, leaf):
        if leaf is None and re.fullmatch(r'\d+', tok):
            lf = u['leaf_of']; n = int(tok)
            leaf = lf[str(n - 1)] + 1 if lf.get(str(n - 1)) is not None else (lf[str(n + 1)] - 1 if lf.get(str(n + 1)) is not None else None)
        pages.append({'vol': u['vol'], 'scan': leaf + 1 if leaf is not None else 0, 'printed': tok.split('\x02')[0], 'leaf': leaf if leaf is not None else 0, 'tok': tok})
    if u['book'] in UNNUM:
        lo, hi = lo_hi[u['vol']]
        if u['book'] in ('TitA', 'Ded', 'TitB', 'TitC'): win = (0, lo)
        else: win = (max(hi + 1, last_unnum.get(u['book'], 0)), len(u['L']))
        lf, scr = unnum_leaf(u, *win); last_unnum[u['book']] = lf
        if scr < 0.3: report['unnumbered unit with a weak OCR match'].append((u['id'], round(scr, 2), lf))
        add('[%d]' % (lf + 1), lf)
    else:
        if pg is None: report['unit without a page'].append(u['id']); add('', None)
        else: add(pg, u['leaf_of'].get(pg))

    def pbsub(m):
        add(m.group(1), u['leaf_of'].get(m.group(1))); q = pages[-1]
        return ' <span class="pb" data-pg="%s:%d"> p. %s </span> ' % (u['vol'], q['scan'], q['printed'])
    h = re.sub(r'\x00PB([^\x00]+)\x00', pbsub, h)
    h = re.sub(r' +', ' ', h)
    h = h.replace('\x00P\x00', '<span class="para"></span>')
    h = re.sub(r'\s*(<span class="para"></span>)\s*', r'\1', h)
    h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*(<span class="para"></span>)', r'\2\1', h).strip()
    h = re.sub(r'^(<span class="para"></span>)+', '', h)
    m_end = re.search(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*$', h)
    if m_end: h = h[:m_end.start()]; pages.pop(); report['page break at the end of a unit, moved on'].append(u['id'])
    seen = set(); pages[:] = [q for q in pages if not (q['tok'] in seen or seen.add(q['tok']))]
    for q in pages: del q['tok']; q['z'] = 'https://archive.org/details/%s/page/n%d/mode/1up' % (VOLS[q['vol']][2], q['leaf'])
    for q in pages:
        if q['printed'] and not q['scan']: report['page without a leaf'].append((u['id'], q['printed']))
    for k, old, new in FIX:
        if k == u['id']:
            assert h.count(old) == 1, (k, old); h = h.replace(old, new); report['slip of the XML corrected from the print'].append((k, old, new))
    for k, old, new in HEADS:
        if k == u['id']:
            assert h.count(old) == 1, (k, old); h = h.replace(old, new); report['head of the contents set as 1740 prints it'].append((k, old, new))
    rec = {'id': u['id'], 'book': u['book'], 'chap': u['chap'], 'para': u['para'], 'kind': u['kind'], 'html': h, 'notes': nrecs,
           'pages': pages, 'margin': ' · '.join(margins), 'citedBy': []}
    sections.append(rec)

assert len(report['slip of the XML corrected from the print']) == len(FIX)
assert len(report['head of the contents set as 1740 prints it']) == len(HEADS)
ids = [s['id'] for s in sections]
dup = [k for k, v in collections.Counter(ids).items() if v > 1]
assert not dup, dup
data = {'sections': sections, 'titles': titles, 'rows': []}
os.makedirs(OUT, exist_ok=True)
json.dump(data, open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rep = {k: v for k, v in report.items()}
rep['Broadie additions cut from notes'] = dict(collections.Counter(report['Broadie additions cut from notes']))
rep['Broadie notes dropped'] = len(report['Broadie notes dropped'])
json.dump(rep, open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
L = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in sections)
print(len(sections), 'units', dict(collections.Counter(x['book'] for x in sections)), 'notes', sum(len(x['notes']) for x in sections),
      'margins', sum(1 for x in sections if x['margin']))
print('length min/median/max', L[0], L[len(L) // 2], L[-1])
for k, v in rep.items():
    if 'heads' in k: continue
    print(' ', k, len(v) if isinstance(v, (list, dict)) else v, (v[:8] if isinstance(v, list) else v if isinstance(v, dict) else ''))
