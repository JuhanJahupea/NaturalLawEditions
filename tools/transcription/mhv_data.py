# Build the data of the Millar edition from Phillips and Smith's text in the Liberty Fund XML (OLL title 1886, Millar_1365.xml).
# Usage: python3 -I tools/transcription/mhv_data.py <out dir>
# Reads work/millar_view/oll/Millar_1365.xml and the djvu OCR of the four BSB volumes of 1803 in work/millar_view/ia/.
# Writes <out>/data.json (sections, titles) and <out>/report.json.
# The text is London 1803, the four-volume edition John Craig prepared (editions/millar-historical-view-1803/provenance/PLAN.md).
# Kept: the four title pages, Craig's advertisement, the dedication to Fox, the four contents, the text of the four volumes with
# Millar's notes (*, †, ‡, §, ‖) and his own square brackets. Left out: the editors' introduction, note on the text,
# acknowledgments, abbreviations, numbered notes, their additions in double square brackets inside Millar's notes ([[ ]]) and one
# bracketed word in the text ("expelled [from] the kingdom"), the two appendices, the index; the printer's "END OF VOL. I." lines.
# The 1803 page breaks are the editors' <pb ed="1803ed">; the numbers restart in each volume. Each numbered page is placed on its
# leaf of the BSB copy by the OCR (word pairs shared with the leaf). A line-end hyphen at a page break is dropped where the joined
# word stands elsewhere in the text or the hyphenated form does not; a space after a break goes before it.
import collections, html, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'millar_view')
OUT = sys.argv[1]
report = collections.defaultdict(list)
XML = 'Millar_1365.xml'; PRE = 'lfMillar'
BSB = {'I': '10280980bsb', 'II': '10280981bsb', 'III': '10280982bsb', 'IV': '10280983bsb'}
MIN = 300   # a paragraph under MIN characters joins the next
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV']

# the volumes: the div of each volume's title page
VOLDIV = {'015': 'I', '038': 'II', '060': 'III', '078': 'IV'}
# div id -> (division, chapter, title). Titles of chapters and sections take the head of the div after the prefix.
# A chapter with sections is a division of its own (key <vol>c<chapter>): chapter 0 its opening, then its sections.
MAP = {'015': ('Tit1', '0', None), '016': ('Adv', '0', None), '017': ('Ded', '0', None), '018': ('Cn1', '0', None), '019': ('Int', '0', None),
       '038': ('Tit2', '0', None), '039': ('Cn2', '0', None), '060': ('Tit3', '0', None), '061': ('Cn3', '0', None), '063': ('Int3', '0', None),
       '078': ('Tit4', '0', None), '079': ('Cn4', '0', None)}


def chapters(vol, divs, special):
    k = 0
    for d in divs:
        if isinstance(d, tuple):   # a chapter with sections: (chapter div, [section divs], [section labels])
            k += 1; cd, sd, sl = d; key = '%sc%d' % (vol, k)
            MAP[cd] = (key, '0', 'Chap. %s. {head}' % ROMAN[k])
            for j, (s, lab) in enumerate(zip(sd, sl), 1):
                if isinstance(s, tuple):   # a section with parts: a division of its own (key <vol>c<chapter>s<section>)
                    MAP[s[0]] = (key, str(j), 'Chap. %s, %s. {head}' % (ROMAN[k], lab))
                    for jj, p in enumerate(s[1], 1): MAP[p] = ('%ss%d' % (key, j), str(jj), 'Chap. %s, %s, Part %s. {head}' % (ROMAN[k], lab, ROMAN[jj]))
                else: MAP[s] = (key, str(j), 'Chap. %s, %s. {head}' % (ROMAN[k], lab) if lab != 'Conclusion' else '{head}')
        else:
            k += 1; MAP[d] = (vol, str(k), 'Chap. %s. {head}' % ROMAN[k])


S = lambda n: ['Sect. %d' % i for i in range(1, n + 1)]
SR = lambda n: ['Sect. %s' % ROMAN[i] for i in range(1, n + 1)]
chapters('I', ['021', '022', '023', '024', ('025', ['026', '027'], S(2)), '028', '029', '030', '031', '032', '033', '034', '035',
               ('036', ['037'], ['Conclusion'])], {})
chapters('II', ['041', '042', '043', '044', '045', ('046', ['047', '048', '049'], S(3)), ('050', ['051', '052', '053', '054'], S(4)),
                '055', '056', '057', ('058', ['059'], ['Conclusion'])], {})
chapters('III', [('065', ['066', '067', '068'], SR(3)), '069', '070', ('071', ['072', '073', '074'], SR(3)), '075', '076', '077'], {})
chapters('IV', ['081', '082', '083', '084', '085', ('086', ['087', '088', '089'], SR(3)), '090', ('091', [('092', ['093', '094'])], ['Sect. I'])], {})
BOOKHEAD = {'020': 'I', '040': 'II', '064': 'III', '080': 'IV', '062': 'Int3'}   # heads of books (titles only)
# a book head followed by text of its own (2026-12-28): vol. II, pp. 1-2, Millar's opening paragraph of Book II ("The political
# history of this extensive period ..."), before chapter I. It fell into the contents of vol. II (Cn2) with the label "BOOK II",
# and its page breaks were dropped there. Now a unit of its own, II.0.1. The label "BOOK II" that ended Cn4 (the head of vol. IV,
# p. 1) no longer falls into the contents either.
TITLES = {'Tit1': 'Title page, vol. I', 'Adv': 'Advertisement (1803)', 'Ded': 'Dedication to Charles James Fox', 'Cn1': 'Contents, vol. I',
          'Int': 'Introduction', 'Tit2': 'Title page, vol. II', 'Cn2': 'Contents, vol. II', 'Tit3': 'Title page, vol. III',
          'Cn3': 'Contents, vol. III', 'Int3': 'Introduction to the history from the accession of the House of Stuart',
          'Tit4': 'Title page, vol. IV', 'Cn4': 'Contents, vol. IV',
          'II.0': 'Book II. Of the English Government from the Reign of William the Conqueror, to the Accession of the House of Stewart.'}
BOOKOPEN = {'040': ('II', '0', None)}
SINGLE = {'Tit1', 'Tit2', 'Tit3', 'Tit4', 'Cn1', 'Cn2', 'Cn3', 'Cn4'}
KIND = {k: 'title' for k in ('Tit1', 'Tit2', 'Tit3', 'Tit4')}; KIND.update({k: 'contents' for k in ('Cn1', 'Cn2', 'Cn3', 'Cn4')})
PARAS = {'Adv', 'Ded', 'Int', 'Int3'}   # divisions by paragraph, without chapters
# the first page of a front-matter piece the XML does not mark: Craig's advertisement p. v, the contents of vols. II-IV
INIT = {'016': 'v', '039': 'v', '061': 'iii', '079': 'iii'}
# page breaks of the XML dropped: p. x of vol. I is blank in the BSB copy (leaf 9); the XML sets its break with that of p. ix,
# before the text of p. ix. The XML places the breaks inside the contents at the ends of items: they are dropped, and CN_PB (below) sets them.
DROP_PB = {('I', 'x')}
# Slips of the XML (provenance/PLAN.md, step 2): (unit, old, new), filled after the QC.
# Millar's note on the English landholders after the conquest (vol. II, pp. 31-33) stands once in 1803, marked at "believe.*";
# the XML gives it a second time at "When,".
DROP_NOTE = {'lfMillar_footnote_nt_298'}
# Places where the two copies of 1803 agree against the XML and the scan confirms the print (tools/transcription/mhv_qc.py,
# mhv_look.py). Restored: the editors' one addition in square brackets, words they changed, and period spellings they
# modernised. Kept: their silent corrections of misprints (see provenance/PLAN.md).
FIX = [
    ('Adv.2', 'appears.—A great part', 'appears.—Great part'),
    ('I.3.11', 'Friths', 'Frith'),
    ('I.7.30', 'expelled [from] the', 'expelled the'),
    ('I.4.16', 'ob served', 'observed'),   # slips of the XML: a space inside a word
    ('II.8.19', 'extra ordinary', 'extraordinary'),
    ('I.8.2', 'villeins', 'villains'),
    ('I.11.24', 'n:0:villein', 'villain'),
    ('II.1.32', 'lived the most part', 'lived most part'),
    ('II.1.51', 'villein', 'villain'),
    ('II.1.57', 'the chase. Hunting', 'the chace. Hunting'),
    ('IIc7.3.20', 'praetorian', 'pretorian'),
    ('IIc7.3.23', 'praetorian', 'pretorian'),
    ('IIc11.0.12', 'condemn', 'contemn'),
    ('IIc11.0.30', 'great means of', 'great mean of'),
    ('IIc11.1.8', 'n:1:No te conturbet', 'Non te conturbet'),
    ('IIc11.1.9', 'preeminence', 'preheminence'),
    ('IIIc1.1.3', 'between the villeins', 'between the villains'),
    ('IIIc1.1.3', 'ancient villeins', 'ancient villains'),
    ('IIIc4.0.1', 'develop', 'develope'),
    ('IIIc4.1.50', 'confidant', 'confident'),
    ('IIIc4.3.37', 'half the nation', 'half the nations'),
    ('III.5.34', 'head of Ludlow', 'head of a Ludlow'),
    ('III.5.37', 'ambition or desire', 'ambition to desire'),
    ('III.6.17', 'fear for popery', 'fear of popery'),
    ('III.7.1', 'indispensable', 'indispensible'),
    ('III.7.9', 'reins', 'reigns'),
    ('IV.3.29', 'counterbalance', 'counterballance'),
    ('IV.7.21', 'has occurred', 'have occurred'),
    ('IV.7.21', 'which has been', 'which have been'),
    ('IVc8s1.2.20', 'render us', 'renders us'),
    ('IVc8s1.2.44', 'Vanbrugh', 'Vanburgh'),
    # The reading for slips (Claude Sonnet, then Claude Opus; tools/transcription/mhv_slipcheck.py), each proposal checked on
    # the BSB scan of 1803: the slips of the XML where the print reads the proposal.
    ('I.1.13', 'n:0:only quadrinenties,', 'only quadringenties,'),   # the letter after "g" is faint in both copies of 1803; 1787 "e"
    ('I.2.5', 'n:0:prositeantur', 'profiteantur'),   # found by the gloss reading; 1803 prints f
    ('I.13.7', 'churchdiscipline', 'church-discipline'),
    ('Ic5.0.10', 'folcland as well', 'folc-land as well'),
    ('II.1.23', 'recommendatation', 'recommendation'),
    ('IIc6.3.11', 'n:0:purpose, II Henry IV.', 'purpose, 11 Henry IV.'),
    ('IIc7.3.13', 'Thesettlement', 'The settlement'),
    ('IIc7.4.11', 'When-soever', 'Whensoever'),
    ('IIIc4.1.11', 'n:0:sheriff ’s returns', 'sheriff’s returns'),
    ('IIIc4.1.53', 'n:0:[I Rich. II.]', '[1 Rich. II.]'),
    ('III.5.23', 'n:0:as it favours of', 'as it savours of'),   # long s
    ('III.7.45', 'his adult complexion', 'his adust complexion'),   # long s
    ('IVc6.1.19', 'commerce and manufacturers', 'commerce and manufactures'),
]
# "=" (&#x003D;) stands in the XML text after a word at 24 places in the units ("obscurity; and= we"); the print has nothing there.
# It is dropped where the XML is read.
TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)


def norm(t):
    t = unicodedata.normalize('NFC', t)
    return t.replace('\u200a', '').replace('\u2009', ' ').replace('\xa0', ' ').replace('\u2002', ' ').replace('\u2003', ' ')


class Para:
    def __init__(self, target, page):
        self.target = target; self.start = page; self.end = page; self.items = []; self.notes = []

    def text(self): return ''.join(x[1] for x in self.items if x[0] == 'c')


def parse():
    s = open(os.path.join(W, 'oll', XML), encoding='utf-8').read()
    a = s.find('<div type="originalcontent"'); b = s.find('<div type="appendix"')
    x = s[a:b]
    paras = []; cur = [None]; target = [None]; vol = [None]; page = [None]; ital = [0]; sc = [0]; divstack = []
    note = [None]; heads = {}; in_head = [None]; verse = [False]; histack = []; head_div = [None]
    toks = TOK.findall(x); k = 0

    def para():
        if note[0] is not None:
            p = Para(None, page[0]); note[0]['paras'].append(p); return p
        p = Para(target[0], (vol[0], page[0]) if page[0] else None); paras.append(p); cur[0] = p; return p

    def close():
        if note[0] is not None: note[0]['cur'] = None; return
        if cur[0] is not None: cur[0].end = (vol[0], page[0]) if page[0] else None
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

    in_cn = lambda: target[0] is not None and target[0][0].startswith('Cn')
    while k < len(toks):
        t = toks[k]; k += 1
        if t == '<!--endnote-->':
            ital[0], sc[0] = note[0]['saved']; note[0] = None; continue
        if t.startswith('<!--'): continue
        if not t.startswith('<'):
            txt = norm(html.unescape(t)).replace('\n', ' ')
            if '=' in txt:
                if target[0] is not None or note[0] is not None:
                    report['"=" of the XML dropped'] += [txt[max(0, m.start() - 15):m.start() + 10] for m in re.finditer('=', txt)]
                txt = txt.replace('=', '')
            if sc[0]: txt = txt.upper()
            for ch in txt: emit(ch)
            continue
        m = re.match(r'<(/?)([\w:]+)([^>]*?)(/?)>', t, re.S)
        cl, tag, attrs = m.group(1), m.group(2), m.group(3)
        at = dict(re.findall(r'(\w+)\s*="([^"]*)"', attrs))
        if tag == 'pb':
            if at.get('ed') == '1803ed':
                n = at['n']
                while not toks[k].startswith('</pb'): k += 1
                k += 1
                assert note[0] is None
                if (vol[0], n) in DROP_PB: report['page break dropped'].append((vol[0], n)); continue
                page[0] = n
                if in_cn(): continue
                if in_head[0] is None and cur[0] is not None and cur[0].text().strip():
                    cur[0].items.append(('pb', (vol[0], n)))
                elif cur[0] is not None: cur[0].start = (vol[0], n)
            continue
        if tag == 'div':
            if cl:
                if divstack: divstack.pop()
                continue
            did = at.get('id', '')[-3:] if at.get('id', '').startswith(PRE + '_div_') else None
            divstack.append(did)
            if did in VOLDIV: vol[0] = VOLDIV[did]; page[0] = None
            if did in MAP:
                close(); target[0] = MAP[did]; head_div[0] = did
                if did in INIT: page[0] = INIT[did]
            elif did in BOOKHEAD:
                close(); head_div[0] = did
                if did in BOOKOPEN: target[0] = BOOKOPEN[did]
                elif in_cn(): target[0] = None   # the head of the book after a contents: not part of the contents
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
            if re.fullmatch(r'\d+', lab): report['editors notes dropped'].append(lab); continue
            if at.get('id') in DROP_NOTE: report['note given twice, dropped'].append(at['id']); continue
            if lab not in ('*', '†', '‡', '§', '‖'): report['note with an odd label'].append(lab)
            inner = re.sub(r'<label[^>]*>.*?</label>', '', inner, count=1, flags=re.S)
            n = {'mark': lab, 'paras': [], 'cur': None}
            if in_head[0] is not None: report['note in a heading'].append(lab)
            if cur[0] is None: para()
            cur[0].notes.append(n); cur[0].items.append(('note', len(cur[0].notes) - 1))
            n['saved'] = (ital[0], sc[0]); ital[0] = sc[0] = 0; note[0] = n
            toks[k:k] = TOK.findall(inner) + ['<!--endnote-->']
            continue
        if tag == 'ref':
            if at.get('type') == 'footnote':
                while not toks[k].startswith('</ref'): k += 1
                k += 1
            elif at.get('type') == 'tocpage' and not cl:
                body = []
                while not toks[k].startswith('</ref'): body.append(toks[k]); k += 1
                k += 1
                for ch in ' ' + ''.join(body).strip(): emit(ch)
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
            else: report['hi rend'].append(r)
            continue
        if tag == 'head':
            if note[0] is not None: continue
            if not cl:
                close()
                if divstack and (divstack[-1] in MAP or divstack[-1] in BOOKHEAD): in_head[0] = []
                else: report['head of an unlisted div'].append(divstack[-1:])
                continue
            if in_head[0] is not None:
                ht = re.sub(r'\s+', ' ', ''.join(in_head[0])).strip(); in_head[0] = None
                heads[head_div[0]] = ht
            close(); continue
        if tag == 'subhead':
            if in_head[0] is not None: in_head[0].append(' ')
            continue
        if tag == 'label':
            if note[0] is not None or cl: continue
            body = []; nd = 0   # a note inside the label (the editors' note on "CONTENTS") has a label of its own
            while nd or not toks[k].startswith('</label'):
                if re.match(r'<note\b', toks[k]): nd += 1
                elif toks[k].startswith('</note'): nd -= 1
                body.append(toks[k]); k += 1
            k += 1
            if in_cn():   # the contents: "CHAP. I.", "SECT. 1." in capitals; "CONTENTS" and the editors' note on it dropped
                lt = html.unescape(re.sub(r'<note.*?</note>|<ref.*?</ref>|<[^>]+>', '', ''.join(body), flags=re.S)).strip()
                if lt.upper().startswith('CONTENTS'): continue
                for ch in norm(lt).upper() + ' ': emit(ch)
            continue
        if tag == 'trailer':   # END OF VOL. I. and the like
            if not cl:
                while not toks[k].startswith('</trailer'): k += 1
                k += 1
                report['trailer dropped'].append(vol[0])
            continue
        if tag == 'br':
            if in_head[0] is not None: in_head[0].append(' ')
            elif note[0] is not None:
                if note[0]['cur'] is not None: note[0]['cur'].items.append(('br',))
            elif cur[0] is not None: cur[0].items.append(('br',))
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
            else:
                if note[0]['cur'] is not None and note[0]['cur'].text().strip(): note[0]['cur'].items.append(('br',))
            verse[0] = not cl; continue
        if in_cn() and tag in ('item', 'list'):
            if not cl and tag == 'item' and cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('br',))
            continue
        if tag in ('p', 'item', 'closer', 'bibl', 'salute', 'dateline', 'signed', 'opener', 'address', 'addrline', 'cit', 'list'):
            if note[0] is not None:   # a new paragraph of a note: a space; a verse's source line: a line break
                if tag in ('p', 'bibl') and not cl and note[0]['cur'] is not None and note[0]['cur'].text().strip():
                    note[0]['cur'].items.append(('br',) if tag == 'bibl' else ('c', ' ', False))
                continue
            if target[0] and target[0][0].startswith('Tit'):
                if cl and tag == 'p' and cur[0] is not None: cur[0].items.append(('br',))
                continue
            if tag == 'p' and verse[0]: continue
            if tag == 'addrline': continue
            if not cl or tag in ('p', 'item', 'closer', 'bibl', 'salute', 'dateline', 'signed', 'address'): close()
            continue
        if tag in ('date', 'figure', 'resource', 'figcaption', 'quote', 'PlaceName'): continue
        report['tag'].append((tag, cl, ''.join(toks[max(0, k - 6):k])[-200:]))
    close()
    return paras, heads


# ---------- OCR: the leaves of the BSB copy ----------
def owords(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)[-¬]\s+(\w)', r'\1\2', t)
    return re.findall(r'[a-z]+', t)


def leaves(vol):
    x = open(os.path.join(W, 'ia', BSB[vol] + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    return [owords(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p))) for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)]


def pairs(ws): return {(a, b) for a, b in zip(ws, ws[1:])}


paras, heads = parse()
# ---------- page breaks inside the contents (2026-12-28) ----------
# The XML sets the breaks of the contents at the ends of items, and parse() drops them. Each page of the contents was read on the
# BSB scans (work/millar_view/pages13/, Claude Opus): the words that open each page after the first. Vol. II, leaf 7 (p. viii) is
# blank. A break inside a word ("contri-|buted", vol. IV) is set inside it; the hyphen pass below drops the hyphen.
CN_PB = [('Cn1', 'I', 'xii', 'SECT. 2. The Establishment of Christianity in Britain'),
         ('Cn2', 'II', 'vi', 'SECT. 1. The Introduction of the Representatives of Counties'),
         ('Cn2', 'II', 'vii', 'CHAP. IX. Of Henry the Seventh'),
         ('Cn3', 'III', 'iv', 'Commerce and Manufactures—Institutions for National Defence'),
         ('Cn4', 'IV', 'iv', 'buted to the Extension and Diffusion of Knowledge')]
for cn, v, n, words in CN_PB:
    hit = []
    rx = re.compile(r'\s+'.join(re.escape(w) for w in words.split()))
    for p in paras:
        if p.target is None or p.target[0] != cn: continue
        cs = [i for i, x in enumerate(p.items) if x[0] == 'c']; t = ''.join(p.items[i][1] for i in cs)
        ms = list(rx.finditer(t))
        if ms: hit.append((p, cs[ms[0].start()], len(ms)))
    assert len(hit) == 1 and hit[0][2] == 1, (cn, words, len(hit))
    hit[0][0].items.insert(hit[0][1], ('pb', (v, n))); report['page break set inside the contents'].append((v, n, words[:30]))
for p in paras:   # no book head is left at the end of a contents (BOOKOPEN, above)
    if p.target is not None and p.target[0].startswith('Cn'): assert not p.text().rstrip().endswith('BOOK II'), p.text()[-40:]
# ---------- hyphens and spaces at page breaks ----------
VOC = collections.Counter(); HYV = collections.Counter()
for p in paras:   # the words of the text, a page break splitting a word in two
    t = ''.join(x[1] if x[0] == 'c' else '\x01' for x in p.items if x[0] in ('c', 'pb'))
    VOC.update(w.lower() for w in re.findall(r'[A-Za-z]+', t)); HYV.update(w.lower() for w in re.findall(r'[A-Za-z]+-[A-Za-z]+', t))
for p in paras:
    it = p.items; out = []
    for i, x in enumerate(it):
        if x[0] == 'pb':
            prev = next((j for j in range(len(out) - 1, -1, -1) if out[j][0] == 'c'), None)
            nxt = next((j for j in range(i + 1, len(it)) if it[j][0] == 'c'), None)
            pc = out[prev][1] if prev is not None else ''; nc = it[nxt][1] if nxt is not None else ''
            if pc == '-' and nc.isalpha() and nc.islower():
                a = re.search(r'([A-Za-z]+)-$', ''.join(y[1] for y in out[max(0, prev - 30):prev + 1] if y[0] == 'c'))
                b = re.match(r'[A-Za-z]+', ''.join(y[1] for y in it[nxt:nxt + 30] if y[0] == 'c'))
                w1, w2 = (a.group(1) if a else ''), (b.group() if b else '')
                if VOC[(w1 + w2).lower()] > 0 or HYV[(w1 + '-' + w2).lower()] == 0:
                    del out[prev]; report['hyphen at a page break dropped'].append(w1 + '-' + w2)
                else: report['hyphen at a page break kept'].append(w1 + '-' + w2)
            elif nc == ' ' and pc and pc != ' ':
                # the space after the break goes before it
                out.append(it[nxt]); it[nxt] = ('skip',)
            elif pc.isalpha() and nc.isalpha():
                report['page break inside a word'].append(''.join(y[1] for y in out[-12:] if y[0] == 'c') + '|' + ''.join(y[1] for y in it[i + 1:i + 12] if y[0] == 'c'))
        if x[0] != 'skip': out.append(x)
    p.items = out

# ---------- units ----------
units = []; titles = dict(TITLES); sections = []
bytarget = collections.OrderedDict()
for p in paras:
    if p.target is None: report['paragraph outside the map'].append(p.text()[:60]); continue
    if not p.text().strip() and not p.notes: continue
    bytarget.setdefault(p.target[:2], []).append(p)
for d, (book, chap, tl) in MAP.items():
    if tl and '{head}' in tl:
        h = heads.get(d, '')
        if not h: report['chapter without a head'].append(d)
        h = re.sub(r'\s*[*†‡§]+\s*$', '', h).strip()
        titles['%s.%s' % (book, chap)] = tl.replace('{head}', h).replace('..', '.')
for d, b in BOOKHEAD.items(): report['book heads'].append((b, heads.get(d)))
for (book, chap), ps in bytarget.items():
    if book in SINGLE: groups = [ps]
    else:
        groups = []; pend = []
        for p in ps:
            pend.append(p)
            if sum(len(q.text().strip()) for q in pend) >= MIN: groups.append(pend); pend = []
        if pend:
            if groups: groups[-1] += pend
            else: groups.append(pend)
    for n, g in enumerate(groups, 1):
        uid = book if book in SINGLE else ('%s.%d' % (book, n) if book in PARAS else '%s.%s.%d' % (book, chap, n))
        units.append({'id': uid, 'book': book, 'chap': chap, 'para': '0' if book in SINGLE else str(n), 'kind': KIND.get(book, 'section'), 'paras': g})

# ---------- pages on the leaves of the BSB copy ----------
LV = {v: leaves(v) for v in BSB}; LP = {v: [pairs(w) for w in L] for v, L in LV.items()}
pagew = collections.OrderedDict()
for p in paras:
    if p.target is None or p.target[0].startswith('Cn') or p.target[0].startswith('Tit'): continue
    pg = p.start
    for it in p.items:
        if it[0] == 'pb': pg = it[1]
        elif it[0] == 'c' and pg is not None: pagew.setdefault(pg, []).append(it[1])
leaf_of = {}
for v in BSB:
    order = [pg for pg in pagew if pg[0] == v]; prev = 0; low = []
    for pg in order:
        ws = pairs(owords(''.join(pagew[pg])))
        if not ws: continue
        cand = range(prev, min(len(LV[v]), prev + 14))
        best = max((len(ws & LP[v][c]) / len(ws), c) for c in cand)
        if best[0] < 0.15: low.append((pg[1], round(best[0], 2), best[1])); continue
        leaf_of[pg] = best[1]; prev = best[1]
    for i, pg in enumerate(order):
        if pg in leaf_of: continue
        a = next((leaf_of[q] + (i - j) for j, q in reversed(list(enumerate(order[:i]))) if q in leaf_of), None)
        leaf_of[pg] = a; report['%s pages placed between neighbours' % v].append((pg[1], a))
        # vol. II, pp. 263 and 482 (leaves 270 and 489): their OCR is weak; seen on the scans (work/millar_view/pages13/, 2026-12-28)
    report['%s pages placed' % v] = len(order)
    report['%s pages with a weak OCR match' % v] = low
    report['%s leaf steps other than 1' % v] = [(a[1], leaf_of[a], b[1], leaf_of[b]) for a, b in zip(order, order[1:])
                                                 if leaf_of.get(a) is not None and leaf_of.get(b) is not None and leaf_of[b] - leaf_of[a] != 1]


def best_leaf(v, text, lo, hi):
    ws = pairs(owords(text))
    if not ws: return lo, 0
    sc_, c = max(((len(ws & LP[v][c]) / len(ws), c) for c in range(lo, min(hi, len(LP[v])))))
    return c, sc_


def roman(n):
    out = ''
    for v, r in ((10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')):
        while n >= v: out += r; n -= v
    return out


ROMVAL = {roman(i): i for i in range(1, 40)}
# contents and title pages: the leaf by the OCR; a title page's number counted back from the first page after it
first_leaf = {}
for u in units:
    if u['kind'] not in ('title', 'contents'): continue
    v = {'1': 'I', '2': 'II', '3': 'III', '4': 'IV'}[u['book'][-1]]
    txt = ' '.join(p.text() for p in u['paras'])
    if u['kind'] == 'contents':
        lf, scr = best_leaf(v, txt[:600], 0, 20); u['leaf'] = lf; u['printed'] = u['paras'][0].start[1] if u['paras'][0].start else ''
    else:
        lf, scr = best_leaf(v, txt, 0, 8); u['leaf'] = lf
    u['vol'] = v
    if scr < 0.2: report['title or contents with a weak OCR match'].append((u['id'], round(scr, 2), lf))
for u in units:
    if u['kind'] == 'title':
        nxt = next(w for w in units if w['kind'] == 'contents' and w['vol'] == u['vol']) if u['vol'] != 'I' else None
        if u['vol'] == 'I':   # vol. I: the advertisement, p. v
            lf_v = leaf_of.get(('I', 'v')) if ('I', 'v') in leaf_of else None
            base_leaf, base_n = (lf_v, 5) if lf_v is not None else (None, None)
        else: base_leaf, base_n = nxt['leaf'], ROMVAL[nxt['printed']]
        if base_leaf is None:
            adv = next(w for w in units if w['book'] == 'Adv'); base_leaf, base_n = best_leaf('I', adv['paras'][0].text(), 0, 12)[0], 5
        u['printed'] = '[%s]' % roman(max(1, base_n - (base_leaf - u['leaf'])))   # vol. III has two blank leaves after the title
for u in units:
    if u['kind'] == 'contents': leaf_of[(u['vol'], u['printed'])] = u['leaf']
    if u['kind'] == 'title': leaf_of[(u['vol'], u['printed'])] = u['leaf']
for cn, v, n, words in CN_PB:   # the later pages of the contents: the leaves that follow the first, as read on the scans
    u = next(w for w in units if w['book'] == cn)
    leaf_of[(v, n)] = u['leaf'] + ROMVAL[n] - ROMVAL[u['printed']]
# the first page of a front-matter piece not marked in the XML (INIT): by the OCR
for v, pg in (('I', 'v'),):
    if (v, pg) not in leaf_of:
        adv = next(w for w in units if w['book'] == 'Adv'); leaf_of[(v, pg)] = best_leaf('I', adv['paras'][0].text(), 0, 12)[0]

# pages wanting in the BSB copy: vol. I, pp. 96-97 (one leaf, between leaves 106 and 107), from the DLI copy of vol. I
OTHER = {('I', '96'): ('in.ernet.dli.2015.41277', 'dli41277_djvu.xml', 112), ('I', '97'): ('in.ernet.dli.2015.41277', 'dli41277_djvu.xml', 113)}
for pg, (item, fn, lf) in OTHER.items():
    x = open(os.path.join(W, 'ia', fn), encoding='utf-8', errors='replace').read()
    L = [pairs(owords(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', q)))) for q in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)]
    ws = pairs(owords(''.join(pagew[pg])))
    got = max((len(ws & L[c]) / len(ws), c) for c in range(len(L)))
    assert got[1] == lf, (pg, got)
    report['pages from the DLI copy'].append((pg[1], item, lf, round(got[0], 2)))

# ---------- render ----------
ESC = {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#x27;'}
PB = '<span class="pb" data-pg="{vol}:{scan}"> {vol} p. {printed} </span>'


def render(chars, breaks):
    """The viewer's rendering (viewer/compose.js renderPart) of a text with italics and breaks: chars [(ch, ital)], breaks {pos: html}."""
    out = []; i = 0; n = len(chars)
    while i < n:
        if i in breaks: out.append(breaks[i])
        j = i + 1
        while j < n and j not in breaks and chars[j][1] == chars[i][1]: j += 1
        h = ''.join(ESC.get(c[0], c[0]) for c in chars[i:j])
        out.append('<i>%s</i>' % h if chars[i][1] else h); i = j
    if n in breaks: out.append(breaks[n])
    return ''.join(out)


def cut_double(chars):
    """The editors' additions in double square brackets inside Millar's notes: [[ … ]] and the space before it."""
    t = ''.join(c[0] for c in chars); keep = [True] * len(chars)
    for m in re.finditer(r'\s*\[\[.*?\]\]', t, re.S):
        for q in range(m.start(), m.end()): keep[q] = False
        report['editors additions cut from notes'].append(m.group().strip()[:60])
    assert '[[' not in ''.join(c[0] for c, k in zip(chars, keep) if k) and ']]' not in ''.join(c[0] for c, k in zip(chars, keep) if k)
    return [c for c, k in zip(chars, keep) if k]


def tidy(chars):
    """Runs of spaces as one, no space at either end."""
    out = []
    for c in chars:
        if c[0] == ' ' and (not out or out[-1][0] == ' '): continue
        out.append(c)
    while out and out[-1][0] == ' ': out.pop()
    return out


PM, PBM = '\x00P', '\x00PB'   # the markers of a paragraph break and of a page break among the characters


def apply_fix(cells, old, new, where):
    """cells: [(ch, ital)] or markers; old occurs once in the characters and covers no marker."""
    idx = [k for k, c in enumerate(cells) if c[0] not in (PM, PBM)]
    s = ''.join(cells[k][0] for k in idx)
    assert s.count(old) == 1, (where, old, s.count(old))
    a = s.index(old); ks = idx[a:a + len(old)]
    assert ks == list(range(ks[0], ks[-1] + 1)), (where, old, 'covers a marker')
    it = cells[ks[0]][1]
    cells[ks[0]:ks[-1] + 1] = [(ch, it) for ch in new]


fixes = collections.defaultdict(list)
for f in FIX: fixes[f[0]].append(f)
for u in units:
    cells = []; notes = []; pages = []
    for i, p in enumerate(u['paras']):
        if i:
            cells.append((PM,))
            if p.start and p.start != u['paras'][i - 1].end and p.start[1] not in ('',) and u['kind'] != 'contents':
                cells.append((PBM, p.start))
        for x in p.items:
            if x[0] == 'c': cells.append((x[1], x[2]))
            elif x[0] in ('br',): cells.append((PM,))
            elif x[0] == 'pb': cells.append((PBM, x[1]))
            elif x[0] == 'note': pass
        notes += p.notes
    # spaces: runs as one, none around a paragraph break, none at the ends
    out = []
    for c in cells:
        if c[0] == ' ' and (not out or out[-1][0] in (' ', PM)): continue
        if c[0] == PM:
            while out and out[-1][0] == ' ': out.pop()
            if not out or out[-1][0] == PM: continue
        out.append(c)
    while out and out[-1][0] in (' ', PM): out.pop()
    # a page break before a paragraph break goes after it (the viewer's order at one offset: paragraph, then page)
    for k in range(len(out) - 1):
        if out[k][0] == PBM and out[k + 1][0] == PM: out[k], out[k + 1] = out[k + 1], out[k]
    cells = out
    for f in fixes.get(u['id'], []):
        if f[1].startswith('n:'): continue
        apply_fix(cells, f[1], f[2], u['id']); report['slip of the XML corrected'].append(f)
    # the start page; a break at the start of the unit sets it; a break at its end goes to the next unit
    start = u['paras'][0].start
    if u['kind'] in ('title',): start = (u['vol'], u['printed'])
    while cells and cells[0][0] == PBM: start = cells[0][1]; cells.pop(0)
    while cells and cells[-1][0] in (PBM, PM):
        if cells[-1][0] == PBM: report['page break at the end of a unit, moved on'].append(u['id'])
        cells.pop()
    chars = []; breaks = {}

    def add(pg):
        leaf = OTHER[pg][2] if pg in OTHER else leaf_of.get(pg)
        if leaf is None: report['page without a leaf'].append((u['id'], pg))
        q = {'vol': pg[0], 'scan': (leaf + 1) if leaf is not None else 0, 'printed': pg[1], 'leaf': leaf if leaf is not None else 0}
        if pg in OTHER: q['item'] = OTHER[pg][0]; q['scan'] = 1000 + leaf + 1   # a scan number apart from the BSB copy's (the key of a page break)
        pages.append(q); return q
    if start is None: report['unit without a page'].append(u['id'])
    else: add(start)
    for c in cells:
        if c[0] == PM:
            assert chars
            breaks[len(chars)] = breaks.get(len(chars), '') + '<span class="para"></span>'
        elif c[0] == PBM:
            q = add(c[1])
            breaks[len(chars)] = breaks.get(len(chars), '') + PB.replace('{vol}', q['vol']).replace('{scan}', str(q['scan'])).replace('{printed}', html.escape(q['printed']))
        else: chars.append(c)
    seen = set(); pages[:] = [q for q in pages if not ((q['vol'], q['printed']) in seen or seen.add((q['vol'], q['printed'])))]
    for q in pages: q['z'] = 'https://archive.org/details/%s/page/n%d/mode/1up' % (q.get('item', BSB[q['vol']]), q['leaf'])
    h = render(chars, breaks)
    nrecs = []
    for ni, nt in enumerate(notes):
        nc = []
        for j, q in enumerate(nt['paras']):
            if j: nc.append((' ', False))
            for x in q.items:
                if x[0] == 'c': nc.append((x[1], x[2]))
                elif x[0] == 'br': nc += [(' ', False), ('/', False), (' ', False)]
        nc = tidy(cut_double(nc))
        while nc and nc[-1][0] in ' /': nc.pop()
        while nc and nc[0][0] in ' /': nc.pop(0)
        nc = tidy(nc)
        for f in fixes.get(u['id'], []):
            if f[1].startswith('n:'):
                k, old = f[1][2:].split(':', 1)
                if int(k) == ni: apply_fix(nc, old, f[2], (u['id'], ni)); report['slip of the XML corrected'].append(f)
        nrecs.append({'mark': nt['mark'], 'html': render(nc, {})})
    sections.append({'id': u['id'], 'book': u['book'], 'chap': u['chap'], 'para': u['para'], 'kind': u['kind'], 'html': h, 'notes': nrecs,
                     'pages': pages, 'margin': '', 'citedBy': []})

assert len(report['slip of the XML corrected']) == len(FIX), (len(report['slip of the XML corrected']), len(FIX))
ids = [s['id'] for s in sections]
dup = [k for k, v in collections.Counter(ids).items() if v > 1]
assert not dup, dup
os.makedirs(OUT, exist_ok=True)
json.dump({'sections': sections, 'titles': titles, 'rows': []}, open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rep = {k: v for k, v in report.items()}
for k in ('editors notes dropped', 'hyphen at a page break dropped', 'editors additions cut from notes'): rep[k] = len(report[k])
json.dump(rep, open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
LN = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in sections)
print(len(sections), 'units', dict(collections.Counter(x['book'] for x in sections)), 'notes', sum(len(x['notes']) for x in sections))
print('length min/median/max', LN[0], LN[len(LN) // 2], LN[-1])
for k, v in rep.items():
    print(' ', k, len(v) if isinstance(v, (list, dict)) else v, (v[:10] if isinstance(v, list) else ''))
