# Build the data of the edition of Kames's Sketches of the History of Man (Edinburgh 1788, the third edition, 4 vols.) from James A.
# Harris's text in the Liberty Fund XML (OLL titles 2032, 2033, 2034: Books I, II and III).
# Usage: python3 tools/transcription/ksk_data.py <out dir>
# Reads work/kames_sketches/oll/Home_1400.0[123].xml and the djvu OCR of the John Carter Brown Library copy of 1788
# (work/kames_sketches/ia/sketchesofhistor0[1-4]kame_djvu.xml). Writes <out>/data.json (sections, titles), <out>/vars.json (Harris's
# textual notes, the variants layer: tools/convert_kames_sketches.py) and <out>/report.json.
# The text is Edinburgh 1788 (editions/kames-sketches-1788/provenance/PLAN.md). Kept: the four title pages of 1788, the preface, the
# address to the reader, the contents, the introduction, the Preliminary Discourse, the three Books with their prefaces and sketches,
# Reid's Account of Aristotle's Logic in Book III, the Appendix of sketches concerning Scotland, with Kames's notes (*, †, ‡ and
# (a), (b) ...) and the translations the 1788 editor added to them. Left out: Harris's introduction, note on the text,
# acknowledgments, his numbered notes and his additions in double square brackets (the textual ones become the variants layer), the
# contents lists Liberty Fund prints at the head of each of its volumes and of each 1788 volume, the list of Latin tags, the
# bibliography and the index.
# Page breaks: Harris's <pb ed="1788"> with the volume of 1788 they fall in (the four volumes number their pages anew). Each page is
# placed on its leaf of the JCB copy by the OCR (word pairs shared with the leaf). A word divided at a page break is joined, and
# the break goes after it.
import collections, difflib, html, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'kames_sketches')
OUT = sys.argv[1]
report = collections.defaultdict(list)
MIN = 300   # a paragraph under MIN characters joins the next
XMLS = ['Home_1400.01.xml', 'Home_1400.02.xml', 'Home_1400.03.xml']
IA = {'V1': 'sketchesofhistor01kame', 'V2': 'sketchesofhistor02kame', 'V3': 'sketchesofhistor03kame', 'V4': 'sketchesofhistor04kame'}
FIRSTVOL = {0: 'V1', 1: 'V2', 2: 'V3'}          # the 1788 volume each Liberty Fund book begins in
NEWVOL = {(0, '024'): 'V2', (1, '025'): 'V3', (2, '046'): 'V4'}   # the 1788 title pages of vols. II-IV
DROP = {(0, '025'), (1, '006'), (1, '026'), (2, '006'), (2, '047'), (2, '071')}   # contents lists of Liberty Fund; Latin tags
# div id -> (division, chapter, title). A division with chapters numbers its units within each chapter.
MAP = {0: {'011': ('Tit1', '0', None), '012': ('Pref', '0', None), '013': ('Read', '0', None), '014': ('Cn', '0', None),
           '015': ('Int', '0', None), '016': ('PD', '0', None),
           '017': ('I1', '0', None), '018': ('I2', '0', None), '019': ('I3', '0', None),
           '020': ('I4', '0', 'Introduction'), '021': ('I4', '1', 'Section I. Useful Arts'),
           '022': ('I4', '2', 'Section II. Progress of Taste and of the Fine Arts'),
           '023': ('I5', '0', None), '024': ('Tit2', '0', None), '026': ('I6', '0', None), '027': ('I6A', '0', None), '028': ('I7', '0', None)},
       1: {'007': ('PrefII', '0', None),
           **{'%03d' % (7 + k): ('II%d' % k, '0', None) for k in range(1, 8)},
           '015': ('II8', '0', 'Preface'), '016': ('II8', '0', 'Preface'), '017': ('II8', '0', 'Preface'),
           '018': ('II8', '1', 'Section I. General Considerations on Taxes'), '019': ('II8', '2', 'Section II. Power of Imposing Taxes'),
           '020': ('II8', '3', 'Section III. Different Sorts of Taxes, with their Advantages and Disadvantages'),
           '021': ('II8', '4', 'Section IV. Manner of Levying Taxes'), '022': ('II8', '5', 'Section V. Rules to be Observed in Taxing'),
           '023': ('II8', '6', 'Section VI. Taxes Examined with Respect to their Effects'),
           '024': ('II8', '7', 'Section VII. Taxes for Advancing Industry and Commerce'),
           '025': ('Tit3', '0', None), '027': ('II9', '0', None), '028': ('II10', '0', None), '029': ('II11', '0', None), '030': ('II12', '0', None)},
       2: {'007': ('PrefIII', '0', None),
           '008': ('III1', '0', 'Introduction'), '009': ('III1', '1', 'Section I. Principles of Reason'),
           '010': ('III1', '2', 'Section II. Progress of Reason'), '011': ('III1', 'A', 'Appendix'),
           '046': ('Tit4', '0', None),
           '048': ('III2', '0', 'Introduction'), '049': ('III2', '0', 'Introduction'),
           '058': ('III2', 'A', 'Part I, Appendix. Upon Chance and Contingency'), '059': ('III2', 'P2', 'Part II. Progress of Morality'),
           '060': ('III3', '0', 'Introduction'), '061': ('III3', '1', 'Chapter I. Existence of a Deity'),
           '062': ('III3', '2', 'Chapter II. Progress of Opinions with respect to Deity'), '063': ('III3', '3', 'Chapter III. Religious Worship'),
           '064': ('III3', '3s1', 'Chapter III, Section I. Religious Worship respecting the Deity singly'),
           '065': ('III3', '3s2', 'Chapter III, Section II. Morality considered as a branch of duty to our Maker'),
           '066': ('S1', '0', None), '067': ('S1', '0', None), '068': ('S2', '0', None), '069': ('S3', '0', None), '070': ('S3', '0', None)}}
for k, t in enumerate(['Human Actions analysed', 'Division of Human Actions into Right, Wrong, and Indifferent',
                       'Laws of Nature respecting our Moral Conduct in Society', 'Principles of Duty and of Benevolence',
                       'Laws respecting Rewards and Punishments', 'Laws respecting Reparation', 'Final Causes of the foregoing Laws of Nature',
                       'Liberty and Necessity considered with respect to Morality'], 1):
    MAP[2]['%03d' % (49 + k)] = ('III2', str(k), 'Part I, Section %s. %s' % ('I II III IV V VI VII VIII'.split()[k - 1], t))
# Reid's Brief Account of Aristotle's Logic (1788 vol. III, pp. 309-432): one division per chapter, chapters = its sections
REID = {'012': ('R1', '0'), '013': ('R1', '0'), '014': ('R1', '1'), '015': ('R1', '2'), '016': ('R1', '3'), '017': ('R1', '4'),
        '018': ('R2', '0'), **{'%03d' % (18 + k): ('R2', str(k)) for k in range(1, 7)},
        '025': ('R3', '0'), **{'%03d' % (25 + k): ('R3', str(k)) for k in range(1, 6)},
        '031': ('R4', '0'), **{'%03d' % (31 + k): ('R4', str(k)) for k in range(1, 8)},
        '039': ('R5', '0'), **{'%03d' % (39 + k): ('R5', str(k)) for k in range(1, 4)},
        '043': ('R6', '0'), '044': ('R6', '1'), '045': ('R6', '2')}
for d, (b, c) in REID.items(): MAP[2][d] = (b, c, None)
TITLES = {'Tit1': 'Title page (vol. I)', 'Pref': 'Preface', 'Read': 'To the Reader', 'Cn': 'Contents', 'Int': 'Introduction',
          'PD': 'Preliminary Discourse, concerning the Origin of Men and of Languages',
          'I1': 'Book I, Sketch I. Progress respecting Food and Population', 'I2': 'Book I, Sketch II. Progress of Property',
          'I3': 'Book I, Sketch III. Origin and Progress of Commerce', 'I4': 'Book I, Sketch IV. Origin and Progress of Arts',
          'I5': 'Book I, Sketch V. Manners', 'Tit2': 'Title page (vol. II)', 'I6': 'Book I, Sketch VI. Progress of the Female Sex',
          'I6A': 'Book I, Sketch VI, Appendix. Concerning Propagation of Animals, and Care of Progeny',
          'I7': 'Book I, Sketch VII. Progress and Effects of Luxury',
          'PrefII': 'Book II, Preface', 'II1': 'Book II, Sketch I. Appetite for Society. Origin of National Societies',
          'II2': 'Book II, Sketch II. General View of Government', 'II3': 'Book II, Sketch III. Different Forms of Government Compared',
          'II4': 'Book II, Sketch IV. Progress of States from Small to Great, and from Great to Small',
          'II5': 'Book II, Sketch V. Great and Small States Compared', 'II6': 'Book II, Sketch VI. War and Peace Compared',
          'II7': 'Book II, Sketch VII. Rise and Fall of Patriotism', 'II8': 'Book II, Sketch VIII. Finances',
          'Tit3': 'Title page (vol. III)', 'II9': 'Book II, Sketch IX. Military Branch of Government',
          'II10': 'Book II, Sketch X. Public Police with respect to the Poor',
          'II11': 'Book II, Sketch XI. A Great City considered in Physical, Moral, and Political Views',
          'II12': 'Book II, Sketch XII. Origin and Progress of American Nations',
          'PrefIII': 'Book III, Preface', 'III1': 'Book III, Sketch I. Principles and Progress of Reason',
          'R1': "Reid, Account of Aristotle's Logic, Chapter I. Of the First Three Treatises", 'R2': 'Reid, Chapter II. Remarks',
          'R3': 'Reid, Chapter III. Account of the First Analytics', 'R4': 'Reid, Chapter IV. Remarks',
          'R5': 'Reid, Chapter V. Account of the remaining books of the Organon',
          'R6': 'Reid, Chapter VI. Reflections on the Utility of Logic, and the Means of its improvement',
          'Tit4': 'Title page (vol. IV)', 'III2': 'Book III, Sketch II. Principles and Progress of Morality',
          'III3': 'Book III, Sketch III. Principles and Progress of Theology',
          'S1': 'Appendix, Sketch I. Scotch Entails considered in Moral and Political Views',
          'S2': 'Appendix, Sketch II. Government of Royal Boroughs in Scotland',
          'S3': 'Appendix, Sketch III. Plan for improving and preserving in order the Highways in Scotland'}
REIDT = {'R1': ['A Brief Account of Aristotle’s Logic. With Remarks', 'Of the Author', 'Of Porphyry’s Introduction', 'Of the Categories',
                'Of the book concerning Interpretation'],
         'R2': [None, 'On the Five Predicables', 'On the Ten Categories, and on Divisions in general', 'On Distinctions', 'On Definitions',
                'On the Structure of Speech', 'On Propositions'],
         'R3': [None, 'Of the Conversion of Propositions', 'Of the Figures and Modes of pure Syllogisms', 'Of the Invention of a Middle Term',
                'Of the remaining part of the First Book', 'Of the Second Book of the First Analytics'],
         'R4': [None, 'Of the Conversion of Propositions', 'On Additions made to Aristotle’s Theory', 'On Examples used to illustrate this Theory',
                'On the Demonstration of the Theory', 'On this Theory, considered as an Engine of Science', 'On Modal Syllogisms',
                'On Syllogisms that do not belong to Figure and Mode'],
         'R5': [None, 'Of the Last Analytics', 'Of the Topics', 'Of the book concerning Sophisms'],
         'R6': [None, 'Of the Utility of Logic', 'Of the Improvement of Logic']}
CHAPTERED = {'I4', 'II8', 'III1', 'III2', 'III3', 'R1', 'R2', 'R3', 'R4', 'R5', 'R6'}
SINGLE = {'Tit1', 'Tit2', 'Tit3', 'Tit4', 'Cn', 'Read'}
KIND = {'Tit1': 'title', 'Tit2': 'title', 'Tit3': 'title', 'Tit4': 'title', 'Cn': 'contents'}
TITLEPAGE = {'Tit1', 'Tit2', 'Tit3', 'Tit4'}
# the first page of a division where no page break marks it (a new page of 1788): (book, div) -> printed page
INIT = {(0, '012'): 'v', (0, '026'): '1', (1, '007'): '155', (1, '027'): '1', (2, '007'): '186', (2, '048'): '1'}

TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)


def norm(t):
    t = unicodedata.normalize('NFC', t)
    return t.replace('\u200a', '').replace('\u2009', ' ').replace('\xa0', ' ').replace('\u2002', ' ').replace('\u2003', ' ')


class Para:
    def __init__(self, target, page, dp=None):
        self.target = target; self.start = page; self.items = []; self.notes = []; self.dp = dp

    def text(self): return ''.join(x[1] for x in self.items if x[0] == 'c')


def note_label(inner):
    lab = re.search(r'<label[^>]*>(.*?)</label>', inner, re.S)
    return html.unescape(re.sub(r'<[^>]+>', '', lab.group(1))).strip() if lab else ''


def parse(bk):
    s = open(os.path.join(W, 'oll', XMLS[bk]), encoding='utf-8').read()
    a = s.find('<div type="part"'); b = s.find('<div type="bibliography"')
    if b < 0: b = s.find('</document>')
    x = s[a:b]
    paras = []; cur = [None]; target = [None]; ital = [0]; sc = [0]; divstack = []
    note = [None]; nstack = []; in_head = [None]; histack = []; verse = [False]; in_p = [0]; heads = collections.defaultdict(list)
    vol = [FIRSTVOL[bk]]; page = [None]; titled = set(); dpc = [0]   # dpc: the print's paragraph (div type="para") a Para stands in
    hmarks = []   # Harris's numbered notes: {book, n, xid, html, where: 'text' | 'note' | 'head', para, target}
    toks = TOK.findall(x); k = 0

    def para():
        if note[0] is not None:
            p = Para(None, None); note[0]['paras'].append(p); return p
        dp = next((d for d in reversed(divstack) if isinstance(d, tuple)), None)
        p = Para(target[0], page[0], (bk,) + dp if dp else None); paras.append(p); cur[0] = p; return p

    def close():
        if note[0] is not None: note[0]['cur'] = None; return
        cur[0] = None

    def emit(ch):
        if note[0] is not None:
            p = note[0]['cur'] or para(); note[0]['cur'] = p
            p.items.append(('c', ch, bool(ital[0]))); return
        if in_head[0] is not None: in_head[0].append(ch); return
        if target[0] is None: return
        if cur[0] is None:
            if not ch.strip(): return
            para()
        cur[0].items.append(('c', ch, bool(ital[0])))

    def harris(xid, num, inner):
        body = re.sub(r'<label[^>]*>.*?</label>', '', inner, count=1, flags=re.S)
        rec = {'book': bk, 'n': num, 'xid': xid, 'html': body, 'target': target[0]}
        if in_head[0] is not None or (note[0] is None and cur[0] is None and target[0] is not None and verse[0] is False and False):
            rec['where'] = 'head'
        elif note[0] is not None:
            p = note[0]['cur'] or para(); note[0]['cur'] = p
            rec['where'] = 'note'; p.items.append(('h', len(hmarks)))
        elif target[0] is None:
            rec['where'] = 'outside'
        else:
            if cur[0] is None:
                rec['where'] = 'head' if in_head[0] is not None else 'between'
            else:
                rec['where'] = 'text'; cur[0].items.append(('h', len(hmarks)))
        hmarks.append(rec)

    while k < len(toks):
        t = toks[k]; k += 1
        if t == '<!--endnote-->':
            ital[0], sc[0] = note[0]['saved']
            if note[0].get('pb') and not nstack:   # a page break at the end of a note: the next page begins after the note's call
                cur[0].items.append(('pb',) + note[0]['pb']); report['page break at the end of a note, put after its call'].append(note[0]['pb'])
            note[0] = nstack.pop() if nstack else None; continue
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
            if at.get('ed') != '1788': continue
            while not toks[k].startswith('</pb'): k += 1
            k += 1
            n = at['n']; page[0] = (vol[0], n)
            if note[0] is not None: (nstack[0] if nstack else note[0])['pb'] = (vol[0], n); continue
            if in_head[0] is not None: report['page break in a heading'].append((vol[0], n)); continue
            if cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('pb', vol[0], n))
            elif cur[0] is not None: cur[0].start = page[0]
            continue
        if tag == 'div':
            if cl:
                if divstack: divstack.pop()
                continue
            if at.get('type') == 'para':
                dpc[0] += 1; divstack.append(('para', dpc[0])); continue
            did = at.get('id', '')[-3:] if at.get('id', '').startswith('lfHome_div_') else None
            if (bk, did) in DROP:
                depth = 1
                while depth:
                    y = toks[k]; k += 1
                    if re.match(r'<div\b', y): depth += 1
                    elif y.startswith('</div'): depth -= 1
                report['contents list of Liberty Fund left out'].append((bk, did)); continue
            divstack.append(did)
            if did in MAP[bk]:
                close(); target[0] = MAP[bk][did]
                if (bk, did) in NEWVOL: vol[0] = NEWVOL[(bk, did)]; page[0] = None
                if (bk, did) in INIT: page[0] = (vol[0], INIT[(bk, did)])
            continue
        if tag == 'note' and cl: continue
        if tag == 'note' and not cl:
            depth = 1; j = k; body = []
            while depth:
                y = toks[j]; j += 1
                if re.match(r'<note\b', y): depth += 1
                elif y.startswith('</note'): depth -= 1
                if depth: body.append(y)
            k = j; inner = ''.join(body)
            lab = note_label(inner)
            if re.fullmatch(r'\d+\.', lab):
                harris(at.get('id', ''), lab.rstrip('.'), inner); continue
            lab = lab.replace(' ', '')
            if not re.fullmatch(r'[*†‡]|\([a-h]\)', lab): report['note with an odd label'].append(lab)
            inner = re.sub(r'<label[^>]*>.*?</label>', '', inner, count=1, flags=re.S)
            n = {'mark': lab, 'paras': [], 'cur': None}
            if note[0] is not None:   # a note on a note: the print sets it as a footnote of its own, after the note it answers
                report['note on a note'].append(lab); nstack.append(note[0])
                cur[0].notes.append(n); n['saved'] = (ital[0], sc[0]); ital[0] = sc[0] = 0; note[0] = n
                toks[k:k] = TOK.findall(inner) + ['<!--endnote-->']
                continue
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
            continue   # a tocpage ref: its number is the page of 1788, kept in the contents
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
        if tag == 'label':
            if cl: continue
            if note[0] is not None or in_p[0]:   # a label inside a paragraph or a list item: the print's numbering
                continue
            # a label of a division (SKETCH I, SECTION II): a title, not text; Liberty Fund's note on the contents stands in one
            depth = 1
            while depth:
                y = toks[k]; k += 1
                if re.match(r'<label\b', y): depth += 1
                elif y.startswith('</label'): depth -= 1
                elif re.match(r'<note\b', y): report['note in a division label left out'].append(target[0])
            continue
        if tag == 'head':
            if note[0] is not None: continue
            if not cl:
                if verse[0]:   # a heading inside a poem: a line of the poem
                    if cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('br',))
                    in_head[0] = None; continue
                close()
                dd = divstack[-1] if divstack and not isinstance(divstack[-1], tuple) else None
                if dd in MAP[bk] and dd not in titled: titled.add(dd); in_head[0] = []
                else: report['heading kept as text'].append(dd)
                continue
            if verse[0]: continue
            if in_head[0] is not None:
                ht = re.sub(r'\s+', ' ', ''.join(in_head[0])).strip(); in_head[0] = None
                heads[target[0]].append(ht)
            close(); continue
        if tag == 'gap':   # a blank left in the print (Harris's note: a sum Kames did not fill in)
            for ch in '\u2003\u2003\u2003': emit(ch)
            report['gap'].append(target[0]); continue
        if tag == 'br':
            if note[0] is None and cur[0] is not None: cur[0].items.append(('br',))
            continue
        if tag == 'l':
            if cl: continue
            if note[0] is not None:
                if note[0]['cur'] is not None and note[0]['cur'].text().strip(): note[0]['cur'].items.append(('br',))
                continue
            if verse[0] and cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('br',))
            elif note[0] is None and not verse[0]: close()
            verse[0] = True; continue
        if tag == 'lg':
            if note[0] is not None: continue
            if not cl:
                if not verse[0]: close()
                verse[0] = True
            elif at == {} and not re.search(r'<lg\b', ''.join(toks[k:k + 3])):
                # the end of a poem or a stanza: a stanza goes on in the poem's paragraph
                nxt = next((y for y in toks[k:k + 6] if y.startswith('<') and not y.startswith('<!--')), '')
                if not nxt.startswith('<lg'): verse[0] = False; close()
            continue
        if target[0] is not None and target[0][0] in TITLEPAGE:
            if tag == 'p' and cl and cur[0] is not None: cur[0].items.append(('br',))
            continue
        if tag in ('p', 'item', 'closer', 'cit', 'list', 'bibl', 'signed', 'trailer', 'dateline'):
            if tag in ('p', 'item'):
                in_p[0] += -1 if cl else 1
            if tag == 'trailer':   # END of the First Volume
                if not cl:
                    while not toks[k].startswith('</trailer'): k += 1
                    k += 1
                    report['trailer left out'].append(target[0])
                continue
            if note[0] is not None:
                if tag == 'p' and not cl and note[0]['cur'] is not None and note[0]['cur'].text().strip(): note[0]['cur'] = None
                continue
            if target[0] is not None and target[0][0] == 'Cn':
                if tag == 'item' and not cl and cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('br',))
                continue
            if tag == 'p' and verse[0]: continue
            if not cl or tag in ('p', 'item', 'closer', 'signed'): close()
            continue
        if tag in ('figure', 'resource', 'figcaption', 'quote', 'date'): continue
        report['tag'].append(tag)
    close()
    return paras, hmarks, heads


def owords(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)[-¬]\s+(\w)', r'\1\2', t)
    return re.findall(r'[a-z]+', t)


def leaves(v):
    x = open(os.path.join(W, 'ia', IA[v] + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    return [owords(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p))) for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)]


def pairs(ws): return {(a, b) for a, b in zip(ws, ws[1:])}


ALL = []   # (book, para)
HM = []
for bk in range(3):
    ps, hm, heads = parse(bk)
    base = len(HM)
    for p in ps:
        p.items = [('h', x[1] + base) if x[0] == 'h' else x for x in p.items]
        for n in p.notes:
            for q in n['paras']: q.items = [('h', x[1] + base) if x[0] == 'h' else x for x in q.items]
        ALL.append(p)
    HM += hm
    report['heads %d' % bk] = {'%s.%s' % k[:2]: v for k, v in heads.items() if k}

# the contents: Liberty Fund sets a page break before the page number of the entry; in the print the number ends the page
for p in ALL:
    if p.target is None or p.target[0] != 'Cn': continue
    it = p.items; i = 0
    while i < len(it):
        if it[i][0] == 'pb':
            j = i + 1
            while j < len(it) and it[j][0] == 'c' and it[j][1] == ' ': j += 1
            e = j
            while e < len(it) and it[e][0] == 'c' and it[e][1].isdigit(): e += 1
            if e > j:
                it[i:e] = it[i + 1:e] + [it[i]]; report['contents: page break put after the page number'].append(it[e - 1][2]); i = e; continue
        i += 1

# ---------- Harris's additions in double square brackets in Kames's notes ----------
# Most identify a name or a book, or translate. The textual ones ("Note added in 2nd edition.", "sentence added in 2nd edition",
# "“A . . . B”: added in 3rd edition.") leave an anchor ('hb', k) where they stand; they become items of the variants layer.
HB = []
HBTEXT = re.compile(r'(?:Note|note) added in (?:the )?(2nd|3rd) edit\w*\.?|sentence added in (2nd|3rd) edition\.?|'
                    r'“([^”]+?) \. \. \. ([^”]+?)”: added in (2nd|3rd) edition\.?')
for pi, p in enumerate(ALL):
    for ni, n in enumerate(p.notes):
        for q in n['paras']:
            it = q.items; out = []; i = 0
            while i < len(it):
                if it[i][0] == 'c' and it[i][1] == '[' and i + 1 < len(it) and it[i + 1] == ('c', '[', it[i + 1][2]):
                    j = i + 2
                    while not (it[j][0] == 'c' and it[j][1] == ']' and it[j + 1][0] == 'c' and it[j + 1][1] == ']'): j += 1
                    body = ''.join(x[1] for x in it[i + 2:j] if x[0] == 'c').strip()
                    while out and out[-1][0] == 'c' and out[-1][1] == ' ': out.pop()
                    m = HBTEXT.match(body)
                    if m:
                        out.append(('hb', len(HB))); HB.append({'body': body, 'para': pi, 'note': ni, 'mark': n['mark'], 'target': p.target})
                        report['Harris additions in notes: textual'].append(body[:60])
                    else: report['Harris additions in notes: cut'].append(body[:60])
                    i = j + 2
                    continue
                out.append(it[i]); i += 1
            q.items = out
for p in ALL:
    if '[[' in p.text(): report['double square brackets left in the text'].append(p.text()[:60])
    for n in p.notes:
        for q in n['paras']:
            if '[[' in q.text() or ']]' in q.text(): report['double square brackets left in a note'].append(q.text()[:60])

# ---------- words divided at a page break: joined (or the hyphen kept, where the text has the hyphenated word elsewhere) ----------
plain = ' '.join(p.text() for p in ALL) + ' ' + ' '.join(q.text() for p in ALL for n in p.notes for q in n['paras'])
VOC = collections.Counter(re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", plain.lower()))
for p in ALL:
    it = p.items; i = 0
    while i < len(it):
        if it[i][0] == 'pb' and i >= 2 and it[i - 1][0] == 'c' and it[i - 1][1] == '-' and it[i - 2][0] == 'c' and it[i - 2][1].isalpha():
            j = i + 1
            while j < len(it) and it[j][0] != 'c': j += 1
            if j < len(it) and it[j][1].isalpha():
                a = i - 2
                while a > 0 and it[a - 1][0] == 'c' and it[a - 1][1].isalpha(): a -= 1
                e = j
                while e < len(it) and it[e][0] == 'c' and (it[e][1].isalpha() or it[e][1] in '’\''): e += 1
                w1 = ''.join(x[1] for x in it[a:i - 1]); w2 = ''.join(x[1] for x in it[j:e])
                joined, hyph = (w1 + w2).lower(), (w1 + '-' + w2).lower()
                keep = VOC[hyph] - 1 > VOC[joined]   # this division itself counts once as the hyphenated form
                pb = it[i]
                # the break goes after the word and the punctuation and space that follow it
                f = e
                while f < len(it) and it[f][0] == 'c' and not it[f][1].isspace(): f += 1
                while f < len(it) and it[f][0] == 'c' and it[f][1].isspace(): f += 1
                new = it[:i - 1] + ([it[i - 1]] if keep else []) + it[i + 1:f] + [pb] + it[f:]
                report['word divided at a page break %s' % ('kept with its hyphen' if keep else 'joined')].append(w1 + '-' + w2)
                p.items = it = new
                i = f; continue
        i += 1

# ---------- units ----------
units = []; titles = dict(TITLES)
bytarget = collections.OrderedDict()
for pi, p in enumerate(ALL):
    if p.target is None: report['paragraph outside the map'].append(p.text()[:60]); continue
    if not p.text().strip() and not p.notes: continue
    bytarget.setdefault(p.target[:2], []).append((pi, p))
for (book, chap), ps in bytarget.items():
    tl = next((v[2] for bk in MAP for d, v in MAP[bk].items() if v[:2] == (book, chap) and v[2]), None)
    if book in REIDT and REIDT[book][int(chap)]: tl = REIDT[book][int(chap)] if chap == '0' else 'Section %s. %s' % (chap, REIDT[book][int(chap)])
    if tl: titles['%s.%s' % (book, chap)] = tl
    if book in SINGLE: groups = [ps]
    else:
        groups = []; pend = []
        for k, p in enumerate(ps):
            pend.append(p)
            # a paragraph of the print that holds a quotation set apart (two or more p of the XML) stays in one unit
            nxt = ps[k + 1][1] if k + 1 < len(ps) else None
            same = nxt is not None and p[1].dp is not None and nxt.dp == p[1].dp
            if sum(len(q[1].text().strip()) for q in pend) >= MIN and not same: groups.append(pend); pend = []
        if pend:
            if groups: groups[-1] += pend
            else: groups.append(pend)
    for n, g in enumerate(groups, 1):
        if book in SINGLE: uid = book
        elif book in CHAPTERED: uid = '%s.%s.%d' % (book, chap, n)
        else: uid = '%s.%d' % (book, n)
        units.append({'id': uid, 'book': book, 'chap': chap, 'para': '0' if book in SINGLE else str(n), 'kind': KIND.get(book, 'section'), 'paras': g})

# ---------- pages: each printed page of 1788 on its leaf of the JCB copy ----------
pend = {}   # paragraph index -> its end page
for p in ALL:
    pg = p.start
    for x in p.items:
        if x[0] == 'pb': pg = (x[1], x[2])
    p.end = pg
pagew = collections.OrderedDict()
for p in ALL:
    if p.target is None: continue
    pg = p.start
    for x in p.items:
        if x[0] == 'pb': pg = (x[1], x[2])
        elif x[0] == 'c' and pg is not None and pg[1] is not None: pagew.setdefault(pg, []).append(x[1])
LEAF = {}; LP = {}
for v in IA:
    L = leaves(v); LP[v] = [pairs(w) for w in L]
    order = [pg for pg in pagew if pg[0] == v]
    prev = 0; low = []
    for pg in order:
        ws = pairs(owords(''.join(pagew[pg])))
        if len(ws) < 5: continue
        cand = range(prev, min(len(L), prev + (14 if LEAF.get(order[0]) is not None or prev else 60)))
        best = max((len(ws & LP[v][c]) / len(ws), c) for c in cand)
        if best[0] < 0.12: low.append((pg[1], round(best[0], 2), best[1])); continue
        LEAF[pg] = best[1]; prev = best[1]
    for i, pg in enumerate(order):
        if pg in LEAF: continue
        a = next(((LEAF[q] + (i - j)) for j, q in reversed(list(enumerate(order[:i]))) if LEAF.get(q) is not None), None)
        LEAF[pg] = a; report['%s pages placed between neighbours' % v].append((pg[1], a))
    report['%s pages placed' % v] = len(order)
    report['%s pages with a weak OCR match' % v] = low
    steps = [(a[1], LEAF[a], b[1], LEAF[b]) for a, b in zip(order, order[1:]) if LEAF.get(a) is not None and LEAF.get(b) is not None and LEAF[b] - LEAF[a] != 1]
    report['%s leaf steps other than 1' % v] = steps
# Pages placed between their neighbours and read on the page images of the scan (the John Carter Brown copy) by Claude Opus
# (kames_screens.py misc, M7 and M8): vol. II p. 439 has one line of text ("The encouragement given to foreign", catchword "linen-")
# and the end of the note from p. 438; vol. IV p. 446 is the blank verso after p. 445, without a number.
READ_LEAF = {('V2', '439'): 454, ('V4', '446'): 461}
for (v, pg), lf in READ_LEAF.items():
    assert LEAF[(v, pg)] == lf, (v, pg, LEAF[(v, pg)])
    report['%s pages placed between neighbours' % v] = [x for x in report['%s pages placed between neighbours' % v] if x[0] != pg]
    report['pages placed between neighbours and read on the page image'].append((v, pg, lf))


def title_leaf(v, words_, lo, hi):
    ws = pairs(owords(words_))
    if not ws: return lo, 0
    sc_, c = max(((len(ws & LP[v][c]) / len(ws), c) for c in range(lo, min(hi, len(LP[v])))))
    return c, sc_




# ---------- the parts of each unit: plain text, italics, and the places of breaks, note calls and Harris's anchors ----------
ESC5 = {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#x27;'}
def esc(t): return ''.join(ESC5.get(c, c) for c in t)


def flatten(toks):
    """tokens -> chars [(ch, ital)] and marks [(pos, marker)]. Spaces collapse; none at the start, at the end or beside a paragraph
    break."""
    seq = [['c', ' ' if x[1] in '\n\t\r ' else x[1], x[2], True] if x[0] == 'c' else [x, None, None, True] for x in toks]
    state = True; prev_space = False
    for e in seq:
        if e[0] == 'c':
            if e[1] == ' ':
                if state or prev_space: e[3] = False
                else: prev_space = True
            else: state = False; prev_space = False
        elif e[0][0] == 'para': state = True; prev_space = False
    state = True
    for e in reversed(seq):
        if e[0] == 'c':
            if not e[3]: continue
            if e[1] == ' ':
                if state: e[3] = False
            else: state = False
        elif e[0][0] == 'para': state = True
    chars = []; marks = []
    for e in seq:
        if e[0] == 'c':
            if e[3]: chars.append([e[1], e[2]])
        else: marks.append([len(chars), e[0]])
    return chars, marks


def note_tokens(n):
    out = []
    for k, q in enumerate(n['paras']):
        if k: out.append(('c', ' ', False))
        for x in q.items:
            if x[0] == 'br': out += [('c', ' ', False), ('c', '/', False), ('c', ' ', False)]
            elif x[0] == 'pb': report['page break left in a note'].append(x)
            else: out.append(x)
    return out


VOLOF = {'Tit1': 'V1', 'Tit2': 'V2', 'Tit3': 'V3', 'Tit4': 'V4'}
UD = []; NOTEAT = {}; PARAAT = {}   # NOTEAT (para index, note index) -> (unit index, note index in the unit); PARAAT para -> unit index
for ui, u in enumerate(units):
    toks = []; notes = []
    for i, (pi, p) in enumerate(u['paras']):
        if i:
            toks.append(('para',))
            prev = u['paras'][i - 1][1]
            if p.start is not None and p.start != prev.end: toks.append(('pb',) + p.start)
        base = len(notes)
        toks.append(('ps', pi))
        for x in p.items:
            if x[0] == 'note': toks.append(('note', x[1] + base))
            elif x[0] == 'br': toks.append(('para',))
            else: toks.append(x)
        toks.append(('pe', pi))
        for ni, n in enumerate(p.notes): NOTEAT[(pi, ni)] = (ui, base + ni)
        notes += p.notes; PARAAT[pi] = ui
    parts = [flatten(toks)] + [flatten(note_tokens(n)) for n in notes]
    UD.append({'u': u, 'parts': parts, 'marks': [n['mark'] for n in notes]})

# ---------- slips of the XML corrected from the print (tools/transcription/ksk_qc.py): (unit, old, new); each old occurs once in the unit
FIX = [   # from the vote of the two 1788 copies (ksk_qc.py); 1774 (TCP) agrees with them in each
    ('I2.5', 'deserves that name', 'deserves the name'), ('I5.38', 'coat of breeches', 'coat or breeches'),
    ('I5.84', 'maid that had denied', 'maid that has denied'), ('I5.114', 'a view of music', 'a view to music'),
    ('I6.37', 'the expense of', 'the expence of'), ('II1.9', 'plough or wagon', 'plough or waggon'),
    ('II5.8', 'Turky, Janissaries', 'Turky, Janisaries'), ('II8.1.1', 'warlike intruder', 'warlike invader'),
    ('III2.8.6', 'If there by any doubt', 'If there be any doubt'), ('III3.0.1', 'will only permit', 'will only admit'),
    ('S1.2', 'to soothe his', 'to sooth his'), ('II5.7', 'fortune engenders luxury', 'fortune engender luxury'),
    # from the vocabulary screen (ksk_slips.py), read against the OCR of both copies of 1788
    ('I4.2.65', 'pro nouncing', 'pronouncing'), ('II8.5.2', 'importationduty', 'importation-duty'), ('I4.2.74', 'similiar', 'similar'),
    ('I5.31', 'Tle polemus', 'Tlepolemus'), ('III1.2.29', 'arobbing', 'a-robbing'), ('II12.30', 'Emperorelect', 'Emperor-elect'),
    ('II1.9', 'masterox', 'master-ox'), ('II1.5', 'damdike', 'dam-dike'), ('II9.18', 'militiaman', 'militia-man'),
    ('III1.2.9', 'pinetree', 'pine-tree'), ('II12.14', 'liquers', 'liquors'), ('III3.2.12', 'Deumad', 'Deum ad'),
    ('III3.2.3', 'sidea', 'si dea'), ('I5.91', 'sudistis', 'fudistis'), ('I7.24', 'favoureux', 'savoureux'),
    ('III3.2.3', 'feturam', 'futuram'), ('III3.3s1.12', 'stiffnecked', 'stiff-necked'), ('I5.106', 'exfugere', 'exsugere'),
    ('I7.19', 'lieud’assaisonement', 'lieu d’assaisonement'), ('I5.51', 'dedit. I am vero', 'dedit. Jam vero'),   # the last seen in the viewer
    # from the two readings for slips (Claude Sonnet, Claude Opus), each read in the OCR of both copies of 1788 and, where the OCR
    # is in doubt, in the page images; the rest of the 158 proposals are readings of the 1788 print and stay
    ('I4.2.9', '[de ira ]', '[de ira]'), ('I5.51', 'situa- tion', 'situation'), ('I7.13', 'majore ad- parari', 'majore adparari'),
    ('I5.62', 'quia impossible est', 'quia impossibile est'), ('III3.2.36', 'quia impossible est', 'quia impossibile est'),
    ('III3.3s1.34', 'quia impossible est', 'quia impossibile est'), ('R4.2.6', 'per impossible,', 'per impossibile,'),
    ('I5.38', 'to make then run', 'to make them run'),            # the ECCO copy; the JCB copy has "then"
    ('I6.61', 'monde en n’a plus', 'monde on n’a plus'),          # the JCB copy; the ECCO copy has "en"
    ('II1.7', 'pasturefields', 'pasture-fields'), ('II9.7', 'francarchers', 'franc-archers'), ('II9.49', 'publicspirited', 'public-spirited'),
    ('III1.2.33', 'corncountry', 'corn-country'), ('III2.8.24', 'The ground work', 'The ground-work'),
    ('II1.38', 'quid fit invidia', 'quid sit invidia'), ('II1.41', 'ne sera plus tarir', 'ne fera plus tarir'),
    ('II6.9', 'qu’on fait maintenant', 'qu’on sait maintenant'), ('II6.9', 'On fait que ce sont', 'On sait que ce sont'),
    ('II9.16', 'qui se sont par', 'qui se font par'), ('III1.2.36', 'to favour more', 'to savour more'),
    ('III3.3s1.13', 'favour that', 'savour that'), ('R5.1.2', 'syllogisins', 'syllogisms'), ('III2.P2.13', 'that the slew', 'that he slew'),
    ('III2.6.11', '1. 8. §. 1. ad leg.', 'l. 8. §. 1. ad leg.'), ('S2.1', ';st 45.', '§ 45.'), ('II8.7.25', 'cap. 11.§ 26.', 'cap. 11. § 26.'),
    ('II6.2', '“My dear. I must.”', '“My dear, I must.”'), ('II6.2', 'dead?”—”Who', 'dead?”—“Who'),
    ('II6.2', 'being taken storm', 'being taken by storm'),       # "by" is the catchword of the page; the next page begins "storm"
    ('II6.4', 'and= cowardly', 'and cowardly'), ('II8.1.5', 'on= every', 'on every'), ('II6.4', 'defence,- is', 'defence, is'),
    ('II8.7.28', 'importation- would', 'importation would'), ('II8.7.25', 'af-ford', 'afford'),
]
for k, old, new in FIX:
    d = next(d for d in UD if d['u']['id'] == k)
    where = [(pk, ''.join(c[0] for c in ch).count(old)) for pk, (ch, mk) in enumerate(d['parts'])]
    hits = [(pk, c) for pk, c in where if c]
    assert len(hits) == 1 and hits[0][1] == 1, (k, old, hits)
    pk = hits[0][0]; ch, mk = d['parts'][pk]
    a = ''.join(c[0] for c in ch).index(old); b = a + len(old)
    it = ch[a][1] if a < len(ch) else False
    ch[a:b] = [[c, it] for c in new]
    for m in mk:
        if m[0] >= b: m[0] += len(new) - len(old)
        elif m[0] > a: m[0] = a + min(m[0] - a, len(new))
    report['slip of the XML corrected from the print'].append((k, old, new))
assert len(report['slip of the XML corrected from the print']) == len(FIX)

# the XML has a space before many note references ("with all his children (a)."): with the mark gone, the space would stand before
# the punctuation. It goes, where a note reference (Kames's or Harris's) follows the space and punctuation follows the reference.
for d in UD:
    for pk, (ch, mk) in enumerate(d['parts']):
        at = sorted({m[0] for m in mk if m[1][0] in ('note', 'h', 'hb')})
        for pos in reversed(at):
            if 0 < pos < len(ch) and ch[pos - 1][0] == ' ' and ch[pos][0] in '.,;:?!)”’':
                del ch[pos - 1]
                for m in mk:
                    if m[0] >= pos: m[0] -= 1
                report['space before a note reference dropped'].append((d['u']['id'], pk))
# a note reference between the period of an abbreviation and the period of the sentence ("L. 1, 10 s. (a). As"): with the mark gone,
# the two periods would meet. The second goes (the slips reading found one).
for d in UD:
    for pk, (ch, mk) in enumerate(d['parts']):
        at = sorted({m[0] for m in mk if m[1][0] in ('note', 'h', 'hb')})
        for pos in reversed(at):
            if 0 < pos < len(ch) and ch[pos - 1][0] == '.' and ch[pos][0] == '.' and (pos + 1 == len(ch) or ch[pos + 1][0] != '.'):
                del ch[pos]
                for m in mk:
                    if m[0] > pos: m[0] -= 1
                report['period after a note reference after an abbreviation dropped'].append((d['u']['id'], pk))


def ptext(ui, pk): return ''.join(c[0] for c in UD[ui]['parts'][pk][0])


# where each paragraph of the XML stands: para index -> (unit index, start, end) in the unit's text
PSPAN = {}
for ui, d in enumerate(UD):
    for pos, m in d['parts'][0][1]:
        if m[0] == 'ps': PSPAN[m[1]] = [ui, pos, None]
        elif m[0] == 'pe': PSPAN[m[1]][2] = pos

# ---------- Harris's textual notes: the variants layer ----------
def hplain(h): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h))).strip()


R = [('span', re.compile(r'“(?P<q>[^“”]+?)”(?P<c1>\s*\((?:but not the appended note|with note)\))?:\s*added(?P<c2> \(with note\))? in (?:the )?(?P<ed>2nd|3rd) edition\.?')),
     ('span', re.compile(r'Added in (?P<ed>2nd|3rd) edition:\s*“(?P<q>[^“”]+?)”\.?')),
     ('prev', re.compile(r'This and the (?:previous|preceding)(?P<two> two)? paragraphs? (?:were )?added in (?:the )?(?P<ed>2nd|3rd) edition\.?')),
     ('prev', re.compile(r'This paragraph and the preceding one(?: on p\. \d+)? were added in the (?P<ed>2nd|3rd) edition\.?')),
     ('para', re.compile(r'(?:This |The )?[Pp]aragraph(?P<wn> \(with note\))? (?:was )?added in (?:the )?(?P<ed>2nd|3rd) edition\.?')),
     ('quote', re.compile(r'Quotation added in (?P<ed>2nd|3rd) edition\.?')),
     ('old', re.compile(r'(?:In (?:the )?1st(?P<two> and 2nd)? editions?|The 1st edition)(?P<how>[^:“”]*?)(?::|\s(?=“))\s*“(?P<q>.+?)”'
                        r'(?=\s*\[\d|\s*\(|\s*;|\.\s|\.?$|(?<=[.?!]”)\s)(?:\s*\((?P<paren>[^()]*)\))?(?:\s*\[(?P<ref>\d:\d+)(?:[–-]\d+)?\])?\.?')),
     ('info', re.compile(r'In (?:the )?1st edition[^“”]*?\.(?=\s|$)')),
     # read by hand (they were left unread by the patterns above): the title of 1778, the order of Sketches V and VI in 1774, and
     # Harris's inference on the stages of religion (Sketch III.3, note 5)
     ('later', re.compile(r';\s*in 2nd edition:\s*“(?P<q>[^”]+?)\.?”')),
     ('order', re.compile(r'In (?:the )?1st edition, the order of this and Sketch [IVX]+ is reversed: first comes “[^”]+” then “[^”]+”\.?')),
     ('guess', re.compile(r'It would appear that in the 1st edition [^.]*\.'))]


def statements(t):
    found = []
    for kind, rx in R:
        for m in rx.finditer(t):
            if any(not (m.end() <= a or m.start() >= b) for a, b, _, _ in found): continue
            found.append((m.start(), m.end(), kind, m))
    found.sort(key=lambda x: x[0])
    rest = t
    for a, b, _, _ in sorted(found, reverse=True): rest = rest[:a] + rest[b:]
    if re.search(r'\b(1st|2nd|3rd)\b[^.]*edition', rest) and not re.search(r'\b\d(?:st|nd|rd) ed\.,', rest):
        report['Harris statement left unread'].append(rest[:120])
    return found


WRX = re.compile(r"[^\W_]+(?:['’][^\W_]+)*")
def words(t): return [(m.start(), m.end(), m.group().lower().replace('’', "'")) for m in WRX.finditer(t)]


def find_seq(tw, seq):
    n = len(seq)
    return [i for i in range(len(tw) - n + 1) if all(tw[i + k][2] == seq[k] for k in range(n))]


def end_punct(t, e):
    while e < len(t) and t[e] in '.,;:!?’”)': e += 1
    return e


def quote_span(ui, pk, o, q):
    """The passage Harris quotes as "X . . . Y" (or whole), ending at or before the anchor at o: [(unit, part, a, b)] or None."""
    q = q.strip()
    xs, ys = (q.split(' . . . ', 1) + [None])[:2] if ' . . . ' in q else (q, None)
    xw = [w for _, _, w in words(xs)]; yw = [w for _, _, w in words(ys)] if ys else None
    t = ptext(ui, pk); tw = words(t)
    if yw is None:
        hits = [i for i in find_seq(tw, xw) if tw[i + len(xw) - 1][1] <= o + 1] or find_seq(tw, xw)
        if not hits: return None
        i = hits[-1]; return [(ui, pk, tw[i][0], end_punct(t, tw[i + len(xw) - 1][1]))]
    ys_ = [i for i in find_seq(tw, yw) if tw[i + len(yw) - 1][1] <= o + 1]
    if not ys_:
        ys_ = find_seq(tw, yw)
        if not ys_: return None
        report['quoted end found after the anchor'].append((UD[ui]['u']['id'], ys))
    j = ys_[-1]; e = end_punct(t, tw[j + len(yw) - 1][1])
    xs_ = [i for i in find_seq(tw, xw) if tw[i][0] <= tw[j][0]]
    if xs_: return [(ui, pk, tw[xs_[-1]][0], e)]
    if pk != 0: return None
    # the start stands in an earlier unit of the same division
    out = [(ui, 0, 0, e)]; vi = ui - 1
    while vi >= 0 and UD[vi]['u']['book'] == UD[ui]['u']['book'] and vi > ui - 4:
        t2 = ptext(vi, 0); tw2 = words(t2); h = find_seq(tw2, xw)
        if h:
            out.append((vi, 0, tw2[h[-1]][0], len(t2))); report['span begins in an earlier unit'].append(UD[ui]['u']['id'])
            return out
        out.append((vi, 0, 0, len(t2))); vi -= 1
    return None


def dp_groups(pi):
    """The paragraph of the print that holds XML paragraph pi, and the ones before it: lists of para indices."""
    def group(i):
        g = [i]; dp = ALL[i].dp
        if dp is None: return g
        j = i - 1
        while j >= 0 and ALL[j].dp == dp: g.insert(0, j); j -= 1
        j = i + 1
        while j < len(ALL) and ALL[j].dp == dp: g.append(j); j += 1
        return g
    return group


def para_spans(pis):
    out = collections.OrderedDict()
    for i in pis:
        if i not in PSPAN: continue
        ui, a, b = PSPAN[i]
        if ui in out: out[ui] = (min(out[ui][0], a), max(out[ui][1], b))
        else: out[ui] = (a, b)
    return [(ui, 0, a, b) for ui, (a, b) in out.items()]


def prev_paras(pi, k):
    """pi's print paragraph and the k before it in the same division."""
    group = dp_groups(pi); g = group(pi); allp = list(g)
    for _ in range(k):
        j = g[0] - 1
        while j >= 0 and (ALL[j].target is None or not ALL[j].text().strip()): j -= 1
        if j < 0 or ALL[j].target[0] != ALL[pi].target[0]: report['previous paragraph not in the division'].append(pi); break
        g = group(j); allp = g + allp
    return allp


def align(ui, pk, o, q, lo=None):
    """The words of the text before o that answer to Harris's quotation of 1774 (a reading 1788 changed): (a, b, share) or None."""
    t = ptext(ui, pk); tw = [w for w in words(t) if w[1] <= o + 1]
    qw = [w for _, _, w in words(q)]
    if lo is not None: tw = [w for w in tw if w[0] >= lo][:3 * len(qw) + 20]
    else: tw = tw[-(3 * len(qw) + 20):]
    if not tw or not qw: return None
    sm = difflib.SequenceMatcher(None, qw, [w[2] for w in tw], autojunk=False)
    bl = [b for b in sm.get_matching_blocks() if b.size >= 2 or (b.size == 1 and len(qw) < 6)]
    got = sum(b.size for b in bl)
    if not bl or got / len(qw) < 0.25: return None
    k0 = bl[0].b
    # the first word of the quotation, a little before the first run of shared words, opens the passage
    for k in range(k0 - 1, max(-1, k0 - len(qw) - 2), -1):
        if tw[k][2] == qw[0] and bl[0].a > 0: k0 = k; break
    a = tw[k0][0]; b = tw[bl[-1].b + bl[-1].size - 1][1]
    if lo is not None: a = lo
    if not re.search(r'[.?!]\s', t[b:o]): b = max(b, o)   # the rest of the sentence up to Harris's mark
    return a, end_punct(t, b), round(got / len(qw), 2)


def sentence_before(ui, pk, o):
    t = ptext(ui, pk)
    a = max(t.rfind('. ', 0, max(0, o - 2)), t.rfind('? ', 0, max(0, o - 2)), t.rfind('! ', 0, max(0, o - 2)))
    return [(ui, pk, a + 2 if a >= 0 else 0, o)]


def short(q):
    w = q.split()
    return q if len(w) <= 12 else ' '.join(w[:4]) + ' . . . ' + ' '.join(w[-3:])


def scontent(t, st, n):
    if not st: st = [(0, len(t), 'all', None)]
    c = ' '.join(t[a:b] if kind != 'old' else t[a:b].replace(m.group('q'), short(m.group('q'))) for a, b, kind, m in st)
    return re.sub(r'“([^“”]{200,}?)”', lambda m: '“%s”' % short(m.group(1)), c) + ' (Harris, note %s.)' % n


ED = {'2nd': '1778', '3rd': '1788'}
IA74 = {'1': 'bim_eighteenth-century_sketches-of-the-history-_kames-henry-home-lord_1774_1',
        '2': 'bim_eighteenth-century_sketches-of-the-history-_kames-henry-home-lord_1774_2'}
P74 = {}
for v, ident in IA74.items():
    pn = json.load(open(os.path.join(W, 'ia1774', ident + '_page_numbers.json'), encoding='utf-8'))
    for x in pn['pages']:
        if x['pageNumber'] and x['pageNumber'] not in P74.get(v, {}): P74.setdefault(v, {})[x['pageNumber']] = x['leafNum']


# archive.org's page numbers of the ECCO film of 1774 are two leaves short on vol. I pp. 93-213: the page heads that the OCR reads
# (kames_collate.djvu_heads, kept where two pages within six leaves agree) move a page that lies within four leaves of them.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kames_collate import film_heads
H74 = {v: sorted((int(p), l) for l, p in film_heads(ident).items()) for v, ident in IA74.items()}


def leaf74(v, pg):
    est = P74.get(v, {}).get(pg)
    if est is None or not pg.isdigit(): return est
    p = int(pg); hs = H74[v]
    at = [l for q, l in hs if q == p and abs(l - est) <= 4]
    if at: return at[0]
    lo = [(q, l) for q, l in hs if q < p and p - q <= 15 and abs(l - est) <= 4 + p - q]
    hi = [(q, l) for q, l in hs if q > p and q - p <= 15 and abs(l - est) <= 4 + q - p]
    if lo and hi:
        (q1, l1), (q2, l2) = max(lo), min(hi)
        if l1 - q1 == l2 - q2 and abs(p + l1 - q1 - est) <= 4: return p + l1 - q1
    return est


def other_page(ref):
    if not ref: return {}
    v, pg = ref.split(':')
    out = {'otherPages': '1774, vol. %s, p. %s' % ('I' if v == '1' else 'II', pg)}
    lf = leaf74(v, pg)
    if lf is not None and lf != P74.get(v, {}).get(pg): report['1774 leaf moved by the page heads'].append((ref, P74[v][pg], lf))
    if lf is not None: out['otherLink'] = 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA74[v], lf)
    else: report['1774 page without a leaf'].append(ref)
    return out


# anchors: Harris's note index -> (unit index, part, offset, para index)
ANCH = {}; HBAT = {}
for ui, d in enumerate(UD):
    for pk, (ch, mk) in enumerate(d['parts']):
        cur_pi = None
        for pos, m in mk:
            if m[0] == 'ps': cur_pi = m[1]
            elif m[0] == 'h': ANCH[m[1]] = (ui, pk, pos, cur_pi)
            elif m[0] == 'hb': HBAT[m[1]] = (ui, pk, pos)
# the para index of an anchor in a note: the paragraph whose note it is
for (pi, ni), (ui, k) in NOTEAT.items():
    for i, a in list(ANCH.items()):
        if a[0] == ui and a[1] == k + 1 and a[3] is None: ANCH[i] = a[:3] + (pi,)
first_unit = {}
for ui, d in enumerate(UD):
    first_unit.setdefault((d['u']['book'], d['u']['chap']), ui); first_unit.setdefault((d['u']['book'],), ui)

VITEMS = []   # {id, unit, type, content, placed, spans [(ui, part, a, b)], whole [(ui, k)], older [(ui, part, pos, text)], otherPassage, ...}
for hi, h in enumerate(HM):
    t = hplain(h['html']); st = statements(t)
    if not st: report['Harris notes left out (no textual statement)'].append(hi); continue
    div = h['target'][0] if h['target'] else None
    vid = '%s~%s' % (div, h['n'])
    base = {'id': vid, 'harris': h['n'], 'statement': t, 'content': scontent(t, st, h['n'])}
    if h['where'] == 'head' or hi not in ANCH:
        ui = first_unit.get((div, h['target'][1])) if h['target'][1] != '0' else first_unit.get((div,))
        base['content'] = scontent(t, [], h['n']).lstrip()
        it = dict(base, unit=UD[ui]['u']['id'], type='title in 1774' if re.match(r'In (?:the )?1st edition(?::| this section is entitled)', t) else 'arrangement in 1774',
                  placed=False, spans=[], whole=[], older=[])
        olds = [m for a, b, k, m in st if k == 'old']; later = [m for a, b, k, m in st if k == 'later']
        if olds and it['type'] == 'title in 1774': it['otherPassage'] = olds[0].group('q')
        if olds and later:   # a title of 1774 and another of 1778
            it['type'] = 'title in 1774 and 1778'; it['otherPassage'] = '1774: %s; 1778: %s' % (olds[0].group('q'), later[0].group('q'))
        VITEMS.append(it); continue
    ui, pk, o, pi = ANCH[hi]
    items = []; cur = None
    for a, b, kind, m in st:
        if kind in ('span', 'para', 'prev', 'quote'):
            ed = ED[m.group('ed')]
            if kind == 'span': sp = quote_span(ui, pk, o, m.group('q'))
            elif kind == 'para': sp = para_spans(dp_groups(pi)(pi)) if pk == 0 else None
            elif kind == 'prev': sp = para_spans(prev_paras(pi, 2 if m.groupdict().get('two') else 1)) if pk == 0 else None
            else:   # the quotation: the anchor's paragraph, and the verse before it where that is only the attribution
                g = dp_groups(pi)(pi); k = g.index(pi)
                sp = para_spans(g[k - 1:k + 1] if k and len(ALL[pi].text().strip()) < 80 else [pi]) if pk == 0 else None
            if not sp: report['span not found'].append((vid, t[a:b][:80]))
            cur = dict(base, unit=UD[ui]['u']['id'], type='added in %s' % ed, placed=bool(sp), spans=sp or [], whole=[], older=[], ed=ed,
                       st=[(a, b, kind, m)])
            g = m.groupdict()
            if (g.get('c1') or '').strip() == '(with note)' or g.get('c2') or g.get('wn'):
                cur['withNotes'] = True
            items.append(cur)
        elif kind == 'old':
            how = m.group('how').strip(' ,'); q = m.group('q'); two = bool(m.group('two'))
            ref = other_page(m.group('ref'))
            ins = re.search(r'adds|continues|note is (?:appended|added)|next paragraph begins|following paragraph begins|date is given', how)
            if cur is not None and not ins and not cur.get('otherPassage'):   # the 1774 reading the addition replaces
                cur['otherPassage'] = q; cur.update(ref); cur['type'] = 'rewritten in %s' % cur['ed']; cur['st'].append((a, b, kind, m)); continue
            if ins:
                it = dict(base, unit=UD[ui]['u']['id'], type='dropped in 1788' if two else 'dropped after 1774', placed=True, spans=[], whole=[],
                          older=[(ui, pk, o, ' ' + q)], otherPassage=q, **ref)
                if items and items[-1].get('older') and items[-1]['type'] == it['type']:   # a second reading of the same place
                    items[-1]['older'].append(it['older'][0]); items[-1]['otherPassage'] += ' / ' + q; items[-1]['st'].append((a, b, kind, m)); continue
                it['st'] = [(a, b, kind, m)]; items.append(it); continue
            # a reading of 1774 the text of 1788 changed
            if 'as follows' in how: sp = para_spans(dp_groups(pi)(pi)); share = None
            else:
                lo = PSPAN[pi][1] if 'begins' in how and pk == 0 else None
                al = align(ui, pk, o, q, lo)
                sp = [(ui, pk, al[0], al[1])] if al else None; share = al[2] if al else None
                if not sp and 'ends' in how: sp = sentence_before(ui, pk, o); report['1774 ending: the last sentence of 1788 marked'].append(vid)
            it = dict(base, unit=UD[ui]['u']['id'], type='1774 and 1778 reading' if two else '1774 reading', placed=bool(sp), spans=sp or [], whole=[],
                      older=[], otherPassage=q, aligned=share, **ref)
            if not sp: report['1774 reading not aligned'].append((vid, q[:60]))
            it['st'] = [(a, b, kind, m)]; items.append(it)
        else:
            if items: items[-1]['st'].append((a, b, kind, m)); continue
            items.append(dict(base, unit=UD[ui]['u']['id'], type='arrangement in 1774', placed=False, spans=[], whole=[], older=[], st=[(a, b, kind, m)]))
    for k, it in enumerate(items):
        if k: it['id'] = '%s.%d' % (vid, k)
        it['content'] = scontent(t, [] if it['type'] == 'arrangement in 1774' else it.pop('st'), h['n']); it.pop('st', None)
        VITEMS.append(it)

for bi, b in enumerate(HB):
    ui, pk, o = HBAT[bi]; m = HBTEXT.match(b['body'])
    vid = '%s~n%d' % (b['target'][0], bi)
    ed = ED[m.group(1) or m.group(2) or m.group(5)]
    it = {'id': vid, 'unit': UD[ui]['u']['id'], 'type': 'added in %s' % ed, 'content': b['body'] + ' (Harris, in the note.)', 'statement': b['body'],
          'placed': True, 'spans': [], 'whole': [], 'older': [], 'ed': ed}
    if m.group(1): it['whole'] = [(ui, pk - 1)]
    elif m.group(2): it['spans'] = sentence_before(ui, pk, o)
    else:
        sp = quote_span(ui, pk, o, m.group(3) + ' . . . ' + m.group(4))
        if not sp: report['span not found'].append((vid, b['body'][:80])); it['placed'] = False
        it['spans'] = sp or []
    VITEMS.append(it)

# The stages of religion (Sketch III.3): Harris gives the number 1774 has in place of the number of 1788 (notes 5, 7, 8, 10; the
# keyed Dublin text of 1774 reads "third", "fourth", "fifth" and "sixth" stage). Placed by hand on the word of 1788.
STAGES = {'III3~5': ('constitutes the second stage', 'second', 'third'), 'III3~7': ('makes the third stage', 'third', 'fourth'),
          'III3~8': ('is the fourth stage', 'fourth', 'fifth'), 'III3~10': ('The fifth stage is', 'fifth', 'sixth')}
UIX = {d['u']['id']: ui for ui, d in enumerate(UD)}
for it in VITEMS:
    if it['id'] not in STAGES: continue
    phrase, word, old = STAGES[it['id']]; ui = UIX[it['unit']]
    tx_ = ''.join(c[0] for c in UD[ui]['parts'][0][0])
    assert tx_.count(phrase) == 1, it['id']
    a = tx_.index(phrase) + phrase.index(word)
    it.update(type='1774 reading', placed=True, spans=[(ui, 0, a, a + len(word))], otherPassage=old)
    report['stage of 1774 placed by hand'].append(it['id'])
assert len(report['stage of 1774 placed by hand']) == len(STAGES)

# "with note": the notes called inside the passage were added with it
for it in VITEMS:
    if it.pop('withNotes', False):
        for ui, pk, a, b in it['spans']:
            if pk: continue
            for pos, m in UD[ui]['parts'][0][1]:
                if m[0] == 'note' and a <= pos <= b + 1: it['whole'].append((ui, m[1]))
        if not it['whole']: report['with note: no note in the passage'].append(it['id'])
ids = [it['id'] for it in VITEMS]
assert len(ids) == len(set(ids)), [k for k, v in collections.Counter(ids).items() if v > 1]

# Harris's items read on the page images of the Edinburgh prints of 1774 (ECCO film) and 1778 (ECCO film) by Claude Opus
# (tools/transcription/kames_screens.py harris, kames_round2.py; open problems 7.2). Harris's note stays as he wrote it; what the
# pages show is added to content. Pages are of vol. I of 1774 and of the volume of 1778 named, unless said otherwise.
HREAD = {
    'Int~1': '1778 has the whole paragraph. 1774 has its middle in another form, in the third person, in the Preface (p. vi): '
             '"Above thirty years ago, he began to collect materials for a natural history of man".',
    'I4~14': 'Not in 1774 (p. 110); in 1778 (vol. I pp. 203-205).',
    'I4~27': '1774 (p. 147) prints these words, with "so far as". 1778 (vol. I p. 275) has the reading of 1788.',
    'I4~34': '1774 (p. 155) prints the sentence ("Winckelman"). 1778 (vol. I p. 296) has it not: it was dropped in 1778.',
    'I5~5': 'Not in 1774 (p. 236); in 1778 (vol. I p. 330).',
    'I5~13': 'Not here in 1774 (p. 270); in 1778 (vol. I p. 397). 1774 has the passage on the Caribbeans in Sketch III.2 '
             '(vol. II p. 335; item III2~16.1).',
    'I6~9': 'The passage is not in 1774 (p. 213) and is in 1778 (vol. II pp. 82-83). The earlier words stand in 1774 (pp. 213-214), '
            'with "but a few hands" for Harris\'s "but few hands".',
    'I6~11': 'In 1778 (vol. II pp. 86-87). 1774 has not "In peaceable times ... first visible in monarchy", but has the last part in '
             'an earlier form (pp. 213-214: "In a monarchy, government employs but a few hands ..."). The note holds for the first '
             'part only.',
    'I7~1': 'This sentence is not new in 1778: 1774 prints it on p. 332, after the sentence on the Russians and strong liquors. 1778 '
            '(vol. II pp. 109-110) moved it here.',
    'II1~1': 'Not in 1774 (pp. 357-358); in 1778 (vol. II pp. 158-159).',
    'II1~2': 'This paragraph is in neither 1774 (pp. 359-360) nor 1778 (vol. II pp. 162-164). It was added in 1788.',
    'II1~11': 'In 1778 (vol. II p. 192). 1774 (p. 375) prints the earlier words with "the conduct of man" and "member of a social '
              'state" for Harris\'s "men" and "member of society".',
    'II1~17': 'Only the sentences on Bentivoglio ("Bentivoglio having governed Bologna ... whom the Lord loveth he chasteneth") are '
              'new in 1788: neither 1774 (pp. 381-382) nor 1778 (vol. II p. 205) has them. Both have the first sentence in an '
              'earlier form, without "But nature provides a remedy", and the two sentences on the French.',
    'II5~1': '1774 (p. 425) has the earlier words. 1778 (vol. II pp. 287-288) has the passage, with small differences of pointing.',
    'II7~7': '1774 (p. 450) has the earlier words. 1778 (vol. II p. 337) has the passage.',
    'II8~3': 'Not in 1774 (p. 465); in 1778 (vol. II p. 364).',
    'II8~8': 'This paragraph is in 1774 (pp. 475-476) and in 1778 (vol. II pp. 382-383); 1774 reads "the duty on soap". It was not '
             'added in 1788.',
    'II11~1': '1774 prints the earlier words on vol. II pp. 60-61, not 62-63. 1778 (vol. III p. 117) has the passage.',
    'III2~7': 'Not in 1774 (vol. II p. 278); in 1778 (vol. IV p. 66).',
    'III2~14': 'Not in 1774 (vol. II p. 333); in 1778 (vol. IV pp. 162-163), with "Bozman".',
    'III2~16.1': '1774 (vol. II p. 335) prints the passage on the Caribbeans after the anecdote of Whidah. 1778 (vol. IV p. 163) has '
                 'it not here: 1778 moved it to Sketch I.5 (vol. I p. 397; item I5~13).',
    'III2~17': 'The note is in 1774 (vol. II p. 347) and not in 1778 (vol. IV p. 186).',
    'III3~1': 'Not in 1774 (vol. II p. 352); in 1778 (vol. IV p. 194).',
    'III3~2': '1774 (vol. II pp. 360-361) prints the paragraph as Harris quotes it, with small differences ("the sense of Deity", '
              '"the truly self-existent being"). 1778 (vol. IV pp. 207-208) has the paragraph of 1788.',
    'III3~20': '1774 (vol. II p. 419) has the earlier words ("forc\'d"). 1778 (vol. IV pp. 314-315) has the passage.',
    'III3~34': '1774 (vol. II p. 464) prints "any notion of persecution", not "perfection". 1778 (vol. IV p. 403) has the paragraph '
               'of 1788.',
    'I5~n20': 'Not in 1774 (pp. 278-279); in 1778 (vol. I p. 418).',
    'III2~n48': 'Not in 1774 (vol. II p. 254); in 1778 (vol. IV p. 23).',
    'III3~n60': 'Not in 1774 (vol. II pp. 458-459); in 1778 (vol. IV pp. 393-394).',
}
assert set(HREAD) <= set(ids), sorted(set(HREAD) - set(ids))
for it in VITEMS:
    if it['id'] in HREAD: it['content'] += ' Read on the page images: ' + HREAD[it['id']]
report['Harris items read on the page images'] = len(HREAD)

# a passage that runs over two units: an item for each unit
extra = []
for it in VITEMS:
    other = sorted({s[0] for s in it['spans'] if UD[s[0]]['u']['id'] != it['unit']})
    for k, ui in enumerate(other, 1):
        e = dict(it, id='%s+%d' % (it['id'], k), unit=UD[ui]['u']['id'], spans=[s for s in it['spans'] if s[0] == ui],
                 whole=[w for w in it['whole'] if w[0] == ui], older=[])
        extra.append(e); report['passage over two units: item added'].append(e['id'])
    if other:
        it['spans'] = [s for s in it['spans'] if s[0] not in other]; it['whole'] = [w for w in it['whole'] if w[0] not in other]
VITEMS += extra

# the 1774 readings Harris quotes, against the keyed Dublin reprint of 1774-75 (ECCO-TCP K059867.001-.004)
tx = ''
for k in range(1, 5):
    y = open(os.path.join(W, 'tcp', 'K059867.%03d.xml' % k), encoding='utf-8').read()
    y = re.sub(r'<g ref="char:EOLhyphen"/>\s*', '', y[y.find('<text'):]); tx += ' ' + html.unescape(re.sub(r'<[^>]+>', ' ', y))
TW = re.findall(r'[a-z]+', tx.replace('ſ', 's').lower())
TIX = collections.defaultdict(list)
for i in range(len(TW) - 4): TIX[tuple(TW[i:i + 5])].append(i)


def in_tcp(q):
    w = re.findall(r'[a-z]+', q.replace('ſ', 's').lower())
    if len(w) < 8: return None
    hits = collections.Counter(j - i for i in range(len(w) - 4) for j in TIX.get(tuple(w[i:i + 5]), [])[:3])
    if not hits: return 0.0
    off = hits.most_common(1)[0][0]; s0 = max(0, off - 40)
    sm = difflib.SequenceMatcher(None, w, TW[s0:s0 + len(w) + 120], autojunk=False)
    return round(sum(b.size for b in sm.get_matching_blocks()) / len(w), 3)


for it in VITEMS:
    if it.get('otherPassage') and '+' not in it['id']:
        it['tcp'] = in_tcp(it['otherPassage'])
        if it['tcp'] is not None and it['tcp'] < 0.8: report['1774 reading with a weak match in TCP'].append((it['id'], it['tcp']))

# ---------- the variant marks on the characters: a longer passage first, so that a passage inside it keeps its own mark ----------
VAR = [[[None] * len(ch) for ch, mk in d['parts']] for d in UD]
ADDED = {}
jobs = []
for it in VITEMS:
    for ui, k in it['whole']: jobs.append((len(UD[ui]['parts'][k + 1][0]), it['id'], ui, k + 1, 0, len(UD[ui]['parts'][k + 1][0]), True))
    for ui, pk, a, b in it['spans']: jobs.append((b - a, it['id'], ui, pk, a, b, False))
for ln, vid, ui, pk, a, b, whole in sorted(jobs, key=lambda x: -x[0]):
    if whole:
        if (ui, pk - 1) in ADDED: report['note added twice'].append((vid, ADDED[(ui, pk - 1)])); continue
        ADDED[(ui, pk - 1)] = vid
    for c in range(a, b): VAR[ui][pk][c] = vid
# leading and trailing spaces of a passage are not marked
for ui, d in enumerate(UD):
    for pk, (ch, mk) in enumerate(d['parts']):
        v = VAR[ui][pk]
        for c in range(len(ch)):
            if v[c] and ch[c][0] == ' ' and ((c == 0 or v[c - 1] != v[c]) or (c + 1 == len(ch) or v[c + 1] != v[c])):
                if not (pk and (ui, pk - 1) in ADDED): v[c] = None
marked = collections.defaultdict(int)
for ui in range(len(UD)):
    for pk in range(len(VAR[ui])):
        for v in VAR[ui][pk]:
            if v: marked[v] += 1
for it in VITEMS:
    if (it['spans'] or it['whole']) and not marked[it['id']]: report['item whose passage another covers'].append(it['id'])

OLD_TITLE = 'reading of 1774 (or of 1774 and 1778) that the later text drops'
OLDAT = collections.defaultdict(list)
for it in VITEMS:
    for ui, pk, pos, txt in it['older']: OLDAT[(ui, pk, pos)].append('<span class="d58" data-v="%s" title="%s">%s</span>' % (it['id'], esc(OLD_TITLE), esc(txt)))


def render(chars, var, breaks):
    n = len(chars); out = []; i = 0
    while i < n:
        if i in breaks: out.append(breaks[i])
        j = i + 1
        while j < n and j not in breaks and chars[j][1] == chars[i][1] and var[j] == var[i]: j += 1
        h = esc(''.join(c[0] for c in chars[i:j]))
        if chars[i][1]: h = '<i>%s</i>' % h
        if var[i]: h = '<span class="v73" data-v="%s">%s</span>' % (var[i], h)
        out.append(h); i = j
    if n in breaks: out.append(breaks[n])
    return ''.join(out)


def page_rec(vol, n, leaf):
    return {'vol': vol, 'scan': leaf + 1 if leaf is not None else 0, 'printed': n, 'leaf': leaf if leaf is not None else 0,
            'z': 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA[vol], leaf if leaf is not None else 0)}


first_leaf = {v: min(LEAF[pg] for pg in LEAF if pg[0] == v and LEAF[pg] is not None) for v in IA}
sections = []
for ui, d in enumerate(UD):
    u = d['u']; ch, mk = d['parts'][0]; n = len(ch)
    pages = []
    if u['book'] in TITLEPAGE:
        v = VOLOF[u['book']]; lf, scr = title_leaf(v, ''.join(c[0] for c in ch), 0, first_leaf[v])
        if scr < 0.3: report['title page with a weak OCR match'].append((u['id'], round(scr, 2), lf))
        pages.append(page_rec(v, '[%d]' % (lf + 1), lf))
    else:
        pg = u['paras'][0][1].start
        if pg is None: report['unit without a page'].append(u['id'])
        else: pages.append(page_rec(pg[0], pg[1], LEAF.get(pg)))
    brk = collections.defaultdict(list); paras = set()
    for pos, m in mk:
        if m[0] == 'para' and 0 < pos < n and pos not in paras: paras.add(pos); brk[pos].insert(0, '<span class="para"></span>')
    pbs = []
    for pos, m in mk:
        if m[0] != 'pb': continue
        if pos >= n: report['page break at the end of a unit, moved on'].append(u['id']); continue
        pr = page_rec(m[1], m[2], LEAF.get((m[1], m[2])))
        if pr['printed'] in [q['printed'] for q in pages if q['vol'] == pr['vol']]: report['page break repeated'].append((u['id'], m[2])); continue
        pages.append(pr); pbs.append((pos, pr))
    for pos in sorted({p for (ui_, pk_, p) in OLDAT if ui_ == ui and pk_ == 0}):
        brk[pos] += OLDAT[(ui, 0, pos)]
    for pos, pr in pbs: brk[pos].append('<span class="pb" data-pg="%s:%d"> p. %s </span>' % (pr['vol'], pr['scan'], esc(pr['printed'])))
    h = render(ch, VAR[ui][0], {k: ''.join(v) for k, v in brk.items()})
    nrecs = []
    for k, mark in enumerate(d['marks']):
        nch, nmk = d['parts'][k + 1]
        nb = {pos: ''.join(OLDAT[(ui, k + 1, pos)]) for (ui_, pk_, pos) in OLDAT if ui_ == ui and pk_ == k + 1}
        rec = {'mark': mark, 'html': render(nch, VAR[ui][k + 1], nb)}
        if (ui, k) in ADDED: rec['added'] = True
        if not nch: report['empty note'].append((u['id'], mark))
        nrecs.append(rec)
    for q in pages:
        if not q['scan']: report['page without a leaf'].append((u['id'], q['vol'], q['printed']))
    sections.append({'id': u['id'], 'book': u['book'], 'chap': u['chap'], 'para': u['para'], 'kind': u['kind'], 'html': h, 'notes': nrecs,
                     'pages': pages, 'margin': '', 'citedBy': []})

ids = [s['id'] for s in sections]
assert len(ids) == len(set(ids)), [k for k, v in collections.Counter(ids).items() if v > 1]
os.makedirs(OUT, exist_ok=True)
json.dump({'sections': sections, 'titles': titles, 'rows': []}, open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
KEEP = ('id', 'unit', 'type', 'content', 'placed', 'otherPassage', 'otherPages', 'otherLink', 'harris', 'statement', 'tcp', 'aligned')
json.dump({'oldTitle': OLD_TITLE, 'items': [{k: it[k] for k in KEEP if k in it and it[k] is not None} for it in VITEMS]},
          open(os.path.join(OUT, 'vars.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rep = {k: v for k, v in report.items()}
for k in ('Harris additions in notes: cut', 'Harris additions in notes: textual', 'word divided at a page break joined'):
    rep[k] = len(report[k])
json.dump(rep, open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
LN = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in sections)
print(len(sections), 'units', 'notes', sum(len(x['notes']) for x in sections), 'length min/median/max', LN[0], LN[len(LN) // 2], LN[-1])
print('variant items', len(VITEMS), collections.Counter(it['type'] for it in VITEMS), 'not placed', sum(1 for it in VITEMS if not it['placed']))
for k, v in rep.items():
    if k.startswith('heads'): continue
    print(' ', k, len(v) if isinstance(v, (list, dict)) else v, (v[:8] if isinstance(v, list) else ''))
