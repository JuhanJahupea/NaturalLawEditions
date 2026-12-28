# Build the data of the Millar edition from Aaron Garrett's text in the Liberty Fund XML (OLL title 287).
# Usage: python3 tools/transcription/mro_data.py <out dir>
# Reads work/millar_ranks/oll/Millar_1342.xml and the djvu OCR of the Bombay copy of 1806 in work/millar_ranks/ia/.
# Writes <out>/data.json (sections, titles) and <out>/report.json.
# The text is Edinburgh 1806, the fourth edition, as Garrett prints it (editions/millar-ranks-1806/provenance/PLAN.md): the text of
# the third edition (London 1779), Millar's last revision, with its spelling made modern, and John Craig's Account of the author.
# Kept: the title page and contents of 1806 (read from the scan), Craig's dedication and Account with his notes, the Introduction and
# Chapters I-VI with Millar's notes (*, †, ‡, §, ‖, ¶); from Garrett's appendix 2, Millar's Preface to the first edition (London
# 1771). Note marks as 1806 sets them (again on each page). Left out: Garrett's introduction, note on the text, acknowledgments, notes (arabic numbers), his additions in double square
# brackets, appendices 1 and 3, the bibliography and the index.
# Pages: the 1806 breaks of the XML (Garrett's <n>), each page set on its leaf of the Bombay copy by the OCR; a break inside a word goes
# before the word. The 1771 Preface keeps Garrett's page numbers, which are those of the London printing (leaf = 3 + page).
import collections, difflib, html, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'millar_ranks')
OUT = sys.argv[1]
report = collections.defaultdict(list)
XML = 'Millar_1342.xml'; PRE = 'lfMillar'
MIN = 300   # a paragraph under MIN characters joins the next
IA = {'R06': 'india.history.resource.15221', 'O71': 'bim_eighteenth-century_observations-concerning-_millar-john_1771'}
OCR06 = '15221'
FRONT = {'Tit': 4, 'Cn': 8}   # leaves of the Bombay copy: the title page; the contents (v-viii on leaves 8-11)

# div id -> (book, chap). The chapter divs (018, 025, ...) only carry the chapter's title.
MAP = {'013': ('Ded', '0'), '015': ('Acc', '0'), '017': ('Int', '0'),
       '019': ('C1', '1'), '020': ('C1', '2'), '021': ('C1', '3'), '022': ('C1', '4'), '023': ('C1', '5'), '024': ('C1', '6'),
       '026': ('C2', '1'), '027': ('C2', '2'), '029': ('C3', '1'), '030': ('C3', '2'), '032': ('C4', '1'), '033': ('C4', '2'),
       '035': ('C5', '1'), '036': ('C5', '2'), '037': ('C5', '3'),
       '039': ('C6', '1'), '040': ('C6', '2'), '041': ('C6', '3'), '042': ('C6', '4'), '045': ('P71', '0')}
SKIP = {'012', '014', '016', '018', '025', '028', '031', '034', '038', '043', '044', '046', '047', '048'}
TITLES = {'Tit': 'Title page', 'Ded': 'Dedication to John Young', 'Cn': 'Contents',
          'Acc': 'John Craig, Account of the Life and Writings of John Millar, Esq.', 'Int': 'Introduction',
          'C1': 'Chapter I. Of the Rank and Condition of Women in Different Ages',
          'C1.1': 'Section I. The effects of poverty and barbarism, with respect to the condition of women',
          'C1.2': 'Section II. The influence acquired by the mother of a family, before marriage is completely established',
          'C1.3': 'Section III. The refinement of the passions of sex, in the pastoral ages',
          'C1.4': 'Section IV. The consequences of the introduction of agriculture, with respect to the intercourse of the sexes',
          'C1.5': 'Section V. Changes in the condition of women, arising from the improvement of useful arts and manufactures',
          'C1.6': 'Section VI. The effects of great opulence, and the culture of the elegant arts, upon the relative condition of the sexes',
          'C2': 'Chapter II. Of the Jurisdiction and Authority of a Father over His Children',
          'C2.1': 'Section I. The power of a father in early ages',
          'C2.2': 'Section II. The influence of the improvement of arts upon the jurisdiction of the father',
          'C3': 'Chapter III. The Authority of a Chief over the Members of a Tribe or Village',
          'C3.1': 'Section I. The origin of a chief, and the degrees of influence which he is enabled to acquire',
          'C3.2': 'Section II. The powers with which the chief of a rude tribe is commonly invested',
          'C4': 'Chapter IV. The Authority of a Sovereign, and of Subordinate Officers, over a Society Composed of Different Tribes or Villages',
          'C4.1': 'Section I. The constitution of government arising from the union of different tribes or villages',
          'C4.2': 'Section II. The natural progress of government in a rude kingdom',
          'C5': 'Chapter V. The Changes Produced in the Government of a People, by Their Progress in Arts, and in Polished Manners',
          'C5.1': 'Section I. Circumstances, in a polished nation, which tend to increase the power of the Sovereign',
          'C5.2': 'Section II. Other circumstances, which contribute to advance the privileges of the people',
          'C5.3': 'Section III. Result of the opposition between these different principles',
          'C6': 'Chapter VI. The Authority of a Master over His Servants',
          'C6.1': 'Section I. The condition of Servants in the primitive ages of the world',
          'C6.2': 'Section II. The usual effects of opulence and civilized manners, with regard to the treatment of Servants',
          'C6.3': 'Section III. Causes of the freedom acquired by the labouring people in the modern nations of Europe',
          'C6.4': 'Section IV. Political consequences of Slavery',
          'P71': 'Appendix. Preface to the first edition (London 1771)'}
SINGLE = {'Tit', 'Cn', 'Ded'}
KIND = {'Tit': 'title', 'Cn': 'contents'}
RANKS = {'Int', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6'}
VOL = dict({b: 'R06' for b in RANKS | {'Tit', 'Ded', 'Cn', 'Acc'}}, P71='O71')

# The title page and the contents of 1806, read from the Bombay copy (leaves 4 and 8-11). Small capitals as capitals. The printer's
# line on the back of the title (G. Caw), which Garrett puts on the title page, is left out.
TIT06 = ('THE ORIGIN OF THE DISTINCTION OF RANKS: OR, AN INQUIRY INTO THE CIRCUMSTANCES WHICH GIVE RISE TO INFLUENCE AND AUTHORITY, '
         'IN THE DIFFERENT MEMBERS OF SOCIETY.\x00P\x00BY JOHN MILLAR, ESQ. PROFESSOR OF LAW IN THE UNIVERSITY OF GLASGOW.\x00P\x00'
         'THE FOURTH EDITION, CORRECTED.\x00P\x00TO WHICH IS PREFIXED, <i>AN ACCOUNT OF THE LIFE AND WRITINGS OF THE AUTHOR,</i> BY '
         'JOHN CRAIG, ESQ.\x00P\x00EDINBURGH: PRINTED FOR WILLIAM BLACKWOOD, SOUTH-BRIDGE STREET; AND LONGMAN, HURST, REES, &amp; '
         'ORME, PATERNOSTER-ROW, LONDON. 1806.')
CN06 = [('CONTENTS.', 0, None), ('ACCOUNT OF THE LIFE AND WRITINGS OF THE AUTHOR i', 0, None), ('INTRODUCTION 1', 0, None),
        ('CHAP. I. OF THE RANK AND CONDITION OF WOMEN IN DIFFERENT AGES.', 0, None),
        ('Sect. I. |The effects of Poverty and barbarism, with respect to the condition of women| 14', 1, None),
        ('Sect. II. |The influence acquired by the mother of a family, before marriage is completely established| 47', 1, None),
        ('Sect. III. |The refinement of the passions of sex, in the pastoral ages| 57', 1, None),
        ('Sect. IV. |The consequences of the introduction of agriculture, with respect to the intercourse of the sexes| 67', 1, None),
        ('Sect. V. |Changes in the condition of women, arising from the improvement of useful arts and manufactures| 87', 1, None),
        ('Sect. VI. |The effects of great opulence, and the culture of the elegant arts, upon the relative condition of the sexes| 99', 1, 'vi'),
        ('CHAP. II. OF THE JURISDICTION AND AUTHORITY OF A FATHER OVER HIS CHILDREN.', 0, None),
        ('Sect. I. |The power of a father in early ages| 109', 1, None),
        ('Sect. II. |The influence of the improvement of arts upon the jurisdiction of the father| 128', 1, None),
        ('CHAP. III. THE AUTHORITY OF A CHIEF OVER THE MEMBERS OF A TRIBE OR VILLAGE.', 0, None),
        ('Sect. I. |The origin of a chief, and the degrees of influence which he is enabled to acquire| 140', 1, None),
        ('Sect. II. |The powers with which the chief of a rude tribe is commonly invested| 161', 1, None),
        ('CHAP. IV. THE AUTHORITY OF A SOVEREIGN, AND OF SUBORDINATE OFFICERS, OVER A SOCIETY COMPOSED OF DIFFERENT TRIBES OR VILLAGES.', 0, 'vii'),
        ('Sect. I. |The constitution of government arising from the union of different tribes or villages| 176', 1, None),
        ('Sect. II. |The natural progress of government in a rude kingdom| 195', 1, None),
        ('CHAP. V. THE CHANGES PRODUCED IN THE GOVERNMENT OF A PEOPLE, BY THEIR PROGRESS IN ARTS, AND IN POLISHED MANNERS.', 0, None),
        ('Sect. I. |Circumstances, in a polished nation, which tend to increase the power of the sovereign| 220', 1, None),
        ('Sect. II. |Other circumstances, which contribute to advance the privileges of the people| 230', 1, None),
        ('Sect. III. |Result of the opposition between these different principles| 236', 1, None),
        ('CHAP. VI. THE AUTHORITY OF A MASTER OVER HIS SERVANTS.', 0, 'viii'),
        ('Sect. I. |The condition of servants in the primitive ages of the world| 243', 1, None),
        ('Sect. II. |The usual effects of opulence and civilized manners, with regard to the treatment of servants| 250', 1, None),
        ('Sect. III. |Causes of the freedom acquired by the labouring people in the modern nations of Europe| 261', 1, None),
        ('Sect. IV. |Political consequence of slavery| 282', 1, None)]

# Slips of the XML: (unit, old, new), found by the QC against the scans (tools/transcription/mro_qc.py) and by reading
# (tools/transcription/SLIPS_PROMPT_MRO.md). Each old string occurs once in the unit (text or one note).
FIX = [
    # Garrett's spelling where 1806 (both copies) and 1779 (both films) agree on the period form
    ('C1.1.31', 'dependence', 'dependance'), ('C1.2.3', 'has borne', 'has born'), ('C5.1.11', 'analogous', 'analagous'),
    ('Acc.7', 'occurred', 'occured'),
    # slips of the XML (1806, both copies)
    ('C3.2.12', 'rein d', 'rien d'), ('C1.1.9', 'chap.= 56', 'chap. 56'), ('C1.1.44', 'he= laid', 'he laid'),
    ('C4.1.9', 'lib. 2].', 'lib. 2.'), ('Acc.80', 'pleasing group of', 'pleasing groupes of'),
    ('C1.4.4', 'vol-untary', 'voluntary'), ('C4.1.7', 'thir-teenth', 'thirteenth'), ('C4.2.4', 'them-selves', 'themselves'),
    ('C1.1.7', 'a-new', 'anew'), ('C3.2.12', 'dèterminê', 'déterminé'),
    ('C4.1.7', 'τρισκαιδέκα ος', 'τρισκαιδέκατος'),   # the print has the tau ligature (Bombay leaf 327)
    # from the two readings of the whole text (SLIPS_PROMPT_MRO.md; tools/transcription/mro_slipcheck.py): 53 proposals, 7 where
    # the 1806 print reads so (Mumbai leaf in brackets); the other 46 propose readings 1806 does not print
    ('C1.1.21', 'απικρεμασας', 'αποκρεμασας'),   # [175]
    ('C1.6.6', 'Trib, pleb.', 'Trib. pleb.'),   # [250]
    ('C3.1.19', 'pre- eminence', 'pre-eminence'),   # [299], mid-line
    ('C6.2.5', 'lib. l. tit. 5.', 'lib. 1. tit. 5.'),   # [400], the figure
    ('C6.3.10', '8.—1. un cod.', '8.—l. un cod.'), ('C6.3.10', 'Thrac. 1. 21.', 'Thrac. l. 21.'),   # [413], the letter (lex)
    ('C6.3.26', 'II. &amp;ad; 1377', 'II. A. D. 1377'),   # [425], an entity the XML leaves unresolved
    # the Preface of 1771, read on the London film (leaves 4-18); the Dublin film has the same words
    ('P71.3', 'customs of people', 'customs of a people'), ('P71.3', 'blamable', 'blameable'),
    ('P71.4', 'men are apt', 'men are too apt'), ('P71.4', 'those general improvements', 'those gentle improvements'),
    ('P71.4', 'therefore in most cases', 'therefore, in most cases'), ('P71.4', 'composed, so there', 'composed; so there'),
    ('P71.6', 'endeavored', 'endeavoured'), ('P71.7', 'acquaintance of wealth', 'acquisition of wealth'),
    ('P71.8', 'upon the branch of', 'upon this branch of'), ('P71.9', 'by the early magistrate', 'by this early magistrate'),
    ('P71.10', 'publick tranquility', 'publick tranquillity'),
]

# The last paragraph of the 1771 Preface (pp. xii-xv), which Garrett replaces by a note in brackets ("identical with the final
# paragraph of the text of the fourth edition"; it is not: it differs in eight places). Read on the London film, leaves 15-18.
P71_GARRETT = '[The final paragraph is identical with the final paragraph of the text of the fourth edition.]'
P71_END = ('With regard to the facts made use of in the following discourse, the reader, who is conversant in history, will readily '
           'perceive the difficulty of obtaining proper materials for speculations of this nature. Historians of reputation have commonly '
           'overlooked the transactions of early ages, as not deserving to be remembered; and even in the history of later and more '
           'cultivated periods, they have been more solicitous to give an exact account of battles, and publick negotiations, than of the '
           'interior police and government of a \x00PBxiii\x00country. Our information, therefore, with regard to the state of mankind in the '
           'more uncivilized parts of the world, is chiefly derived from the relations of travellers, whose character and situation in life '
           'neither set them above the suspicion of being easily deceived, nor of endeavouring to misrepresent the facts which they have '
           'related. From the number, however, and the variety of those relations, they acquire, in many cases, a degree of authority, '
           'upon which we may depend with security, and to which the narration of any single person, how respectable soever, can have no '
           'pretension. When illiterate men, ignorant of the writings of each other, and who, unless upon religious subjects, had no '
           'speculative systems to warp their opinions, have, in distant ages and countries, described the manners of people in similar '
           'circumstances, the reader has an opportunity of comparing their \x00PBxiv\x00several descriptions, and from their agreement or '
           'disagreement is enabled to ascertain the credit that is due to them. According to this method of judging, which throws the '
           'veracity of the relater very much out of the question, we may be convinced of the truth of extraordinary facts, as well as of '
           'those that are more agreeable to our own experience. It may even be remarked, that in proportion to the singularity of any '
           'event, it is the more improbable that different persons, who design to impose upon the world, but who have no concert with each '
           'other, should agree in relating it. When to all this, we are able to add the reasons of those particular customs which have '
           'been uniformly reported, the evidence becomes as complete as the nature of the thing will admit. We cannot refuse our assent '
           'to such evidence, without falling into a degree of scepticism, by which the \x00PBxv\x00credibility of all historical testimony '
           'would be in a great measure destroyed. This observation, it is hoped, will serve as an apology for the multiplicity of facts '
           'that are sometimes stated in confirmation of the following observations. At the same time, from an apprehension of being '
           'tedious, the author has, on other occasions, selected only a few, from a greater number, to the same purpose, that might easily '
           'have been procured.')


def no_period(h):
    """1806 prints Mr, Mrs, Dr and St without a period (once Mr. Mylne); Garrett adds the period."""
    n = len(re.findall(r'\b(?:Mr|Mrs|Dr|St)\.(?! Mylne)', h))
    if n: report['period after Mr, Mrs, Dr, St taken away'].append(n)
    return re.sub(r'\b(Mr|Mrs|Dr|St)\.(?! Mylne)', r'\1', h)

TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)
GREEK_CIRC = {'ι\u0311': 'ῖ', 'η\u0311': 'ῆ', 'α\u0311': 'ᾶ', 'υ\u0311': 'ῦ', 'ω\u0311': 'ῶ'}


def norm(t):
    for a, b in GREEK_CIRC.items(): t = t.replace(a, b)
    t = unicodedata.normalize('NFC', t)
    return t.replace('\u200a', '').replace('\u2009', ' ').replace('\xa0', ' ').replace('\u2002', ' ').replace('\u2003', ' ')


class Para:
    def __init__(self, target, page):
        self.target = target; self.start = page; self.end = page; self.items = []; self.notes = []

    def text(self): return ''.join(x[1] for x in self.items if x[0] == 'c')


def parse():
    s = open(os.path.join(W, 'oll', XML), encoding='utf-8').read()
    a = s.find('<div type="section" HTML="no" id="%s_div_012"' % PRE); b = s.find('<div type="bibliography"')
    x = s[a:b]
    paras = []; cur = [None]; target = [None]; page = [None]; ital = [0]; sc = [0]; divstack = []
    note = [None]; in_head = [None]; histack = []; verse = [False]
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
            p = note[0]['cur'] or para(); note[0]['cur'] = p
            p.items.append(('c', ch, bool(ital[0]))); return
        if in_head[0] is not None: in_head[0].append(ch); return
        if target[0] is None: return
        if cur[0] is None:
            if not ch.strip(): return
            para()
        cur[0].items.append(('c', ch, bool(ital[0])))

    while k < len(toks):
        t = toks[k]; k += 1
        if t == '<!--endnote-->':
            ital[0], sc[0] = note[0]['saved']; note[0] = None; continue
        if t.startswith('<!--') or t.startswith('<?'): continue
        if not t.startswith('<'):
            txt = norm(html.unescape(t)).replace('\n', ' ')
            if sc[0]: txt = txt.upper()
            for ch in txt: emit(ch)
            continue
        m = re.match(r'<(/?)([\w:]+)([^>]*?)(/?)>', t, re.S)
        cl, tag, attrs = m.group(1), m.group(2), m.group(3)
        at = dict(re.findall(r'([\w:-]+)\s*="([^"]*)"', attrs))
        if tag.startswith('x:'):   # a table (one, in a note of VI.ii): a cell ends with a space, a row with a line
            if cl and tag == 'x:td': emit(' ')
            if cl and tag == 'x:tr':
                if note[0] is not None and note[0]['cur'] is not None: note[0]['cur'].items.append(('br',))
                elif cur[0] is not None: cur[0].items.append(('br',))
            continue
        if tag == 'table-wrap': continue
        if tag == 'note' and cl: report['closing note tag'].append(''.join(toks[max(0, k - 6):k])[-200:]); continue
        if tag == 'pb':
            if at.get('ed') != '1806': continue
            n = at['n']
            while not toks[k].startswith('</pb'): k += 1
            k += 1
            if target[0] is None or note[0] is not None:
                if note[0] is not None: report['1806 page break in a note'].append(n)
                continue
            page[0] = n
            if in_head[0] is None and cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('pb', n))
            elif cur[0] is not None: cur[0].start = n
            continue
        if tag == 'titlepage':
            if not cl:
                close(); target[0] = None   # Garrett's title page of 1806: the title page is read from the scan
            else: close(); target[0] = None
            continue
        if tag == 'div':
            if cl:
                if divstack:
                    d = divstack.pop()
                    if d in MAP or d in SKIP: close(); target[0] = None
                    # back in the enclosing listed div (a chapter's sections close inside the chapter div)
                    for e in reversed(divstack):
                        if e in MAP: target[0] = MAP[e]; break
                continue
            did = at.get('id', '')[-3:] if at.get('id', '').startswith(PRE + '_div_') else None
            divstack.append(did)
            if did in MAP:
                close(); target[0] = MAP[did]
                if MAP[did][0] in ('Acc', 'P71'): page[0] = 'i'
                if MAP[did][0] == 'Ded': page[0] = 'iii'
                if MAP[did][0] == 'Int': page[0] = '1'
            elif did in SKIP: close(); target[0] = None
            elif did is not None: report['div not listed'].append(did)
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
            lab = norm(html.unescape(re.sub(r'<[^>]+>', '', lab.group(1)))).strip().rstrip('.') if lab else ''
            if re.fullmatch(r'\d+', lab): report['Garrett notes dropped'].append(lab); continue
            if target[0] is None: continue
            if lab not in ('*', '†', '‡', '§', '‖', '¶'): report['note with an odd label'].append(lab)
            inner = re.sub(r'<label[^>]*>.*?</label>', '', inner, count=1, flags=re.S)
            n = {'mark': lab, 'paras': [], 'cur': None, 'page': ('R' if target[0][0] in RANKS else target[0][0], page[0])}
            if in_head[0] is not None: report['note in a heading'].append(lab); continue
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
            r = at.get('rend', 'other'); histack.append(r)
            if r == 'ital': ital[0] += 1
            elif r in ('sc', 'csc'): sc[0] += 1
            continue
        if tag == 'CharCode': continue   # its text (a Greek letter and a combining breve) is normalised by norm()
        if tag == 'label':   # CHAPTER I, SECTION I: titles of the map
            if note[0] is not None: continue
            if not cl:
                while not toks[k].startswith('</label'): k += 1
                k += 1
            continue
        if tag == 'head':
            if note[0] is not None: continue
            listed = divstack and divstack[-1] in MAP and MAP[divstack[-1]][0] not in ('Ded',)
            if not cl:
                close()
                if listed or target[0] is None: in_head[0] = []
                continue
            if in_head[0] is not None:
                ht = re.sub(r'\s+', ' ', ''.join(in_head[0])).strip(); in_head[0] = None
                report['heads'].append(ht)
            close(); continue
        if tag == 'subhead':
            if note[0] is None and cur[0] is not None and in_head[0] is None: cur[0].items.append(('br',))
            continue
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
        if tag in ('salute', 'signed') and note[0] is None and target[0] is not None:
            # an element set in small capitals
            if not cl and at.get('rend') in ('sc', 'csc'): sc[0] += 1; histack.append('sc-el')
            if cl and histack and histack[-1] == 'sc-el': sc[0] -= 1; histack.pop()
        if tag in ('p', 'closer', 'bibl', 'trailer', 'salute', 'dateline', 'signed', 'opener', 'item', 'list'):
            if note[0] is not None:
                if tag == 'p' and not cl and note[0]['cur'] is not None and note[0]['cur'].text().strip(): note[0]['cur'] = None
                continue
            if tag == 'trailer':
                if not cl:
                    while not toks[k].startswith('</trailer'): k += 1
                    k += 1
                continue
            if tag == 'p' and verse[0]: continue
            if tag == 'p' or tag in ('salute', 'dateline', 'signed', 'bibl', 'closer', 'item'): close()
            continue
        if tag in ('PlaceName', 'date', 'figure', 'resource', 'figcaption', 'quote', 'cit'): continue
        report['tag'].append(tag)
    close()
    return paras


paras = parse()

# ---------- note marks: Garrett's marks follow neither 1806 nor 1779. 1806 starts its marks again on each page (*, †, ‡, §, ‖, ¶), in
# the order of the anchors; each note takes the mark of its place on the page of its anchor. All 235 marks were read on the Mumbai
# and Google copies of 1806 (tools/transcription/mro_marks.py; Claude Sonnet, Claude Opus where open, 2026-12-24 and 28): the rule
# gives 232 of them. MARKS_READ holds the other three, (group, page, place on the page): the only anchored note of the page is
# marked †, as the foot of the page begins with the end of a note carried over from the page before (p. 266; pp. 134 and 216 alike).
MARKS = '*†‡§‖¶'
MARKS_READ = {('R', '134', 0): '†', ('R', '216', 0): '†', ('R', '266', 0): '†'}
onpage = collections.Counter()
for p in paras:
    if p.target is None: continue
    for n in p.notes:
        k = onpage[n['page']]; onpage[n['page']] += 1
        if k >= len(MARKS): report['page with more than six notes'].append(n['page']); continue
        mk = MARKS_READ.get(n['page'] + (k,), MARKS[k])
        if n['page'] + (k,) in MARKS_READ: report['note mark as read, not by the rule'].append((n['page'][1], MARKS[k], mk))
        if n['mark'] != mk: report['note mark set by its 1806 page'].append((n['page'][1], n['mark'], mk))
        n['mark'] = mk

# ---------- 1806 breaks inside a word: the break goes before the word; the hyphen is dropped unless the text has the word with a hyphen
VOC = collections.Counter()
for p in paras: VOC.update(re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", ''.join(x[1] if x[0] == 'c' else ' ' for x in p.items)))
for p in paras:
    if p.target is None or VOL[p.target[0]] != 'R06': continue
    items = p.items; i = 0
    while i < len(items):
        if items[i][0] == 'pb' and i > 0 and items[i - 1][0] == 'c' and items[i - 1][1] == '-' and i + 1 < len(items) and items[i + 1][0] == 'c' and items[i + 1][1].isalpha():
            w1 = ''.join(x[1] for x in items[max(0, i - 30):i - 1] if x[0] == 'c'); w1 = re.search(r'[A-Za-z]*$', w1).group()
            w2 = re.match(r'[A-Za-z]*', ''.join(x[1] for x in items[i + 1:i + 30] if x[0] == 'c')).group()
            if VOC[w1 + w2] == 0 and VOC[w1 + '-' + w2] > 0:
                report['1806 break in a word: hyphen kept'].append(w1 + '-' + w2)
                pb = items.pop(i); j = i - 1
            else:
                pb = items.pop(i); items.pop(i - 1); j = i - 1
                report['1806 break in a word: hyphen dropped'].append(w1 + w2 + ('' if VOC[w1 + w2] else ' (only here)'))
            while j > 0 and items[j - 1][0] == 'c' and (items[j - 1][1].isalpha() or items[j - 1][1] == '-'): j -= 1
            items.insert(j, pb); i = j + 1; continue
        if items[i][0] == 'pb' and i > 0 and items[i - 1][0] == 'c' and items[i - 1][1].isalpha() and i + 1 < len(items) and items[i + 1][0] == 'c' and items[i + 1][1].isalpha():
            report['1806 break inside a word without a hyphen'].append(p.text()[-30:])
        i += 1


# ---------- OCR: each 1806 page on its leaf of the Bombay copy
def owords(t):
    t = html.unescape(t).lower()
    t = re.sub(r'(\w)[-¬]\s+(\w)', r'\1\2', t)
    return re.findall(r'[a-z]+', t)


def leaves(f):
    x = open(os.path.join(W, 'ia', f + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    return [owords(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p))) for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)]


def pairs(ws): return {(a, b) for a, b in zip(ws, ws[1:])}


def grp(book): return 'R' if book in RANKS else book


L06 = leaves(OCR06); LP06 = [pairs(w) for w in L06]
pagew = collections.OrderedDict()
for p in paras:
    if p.target is None or VOL[p.target[0]] != 'R06': continue
    pg = p.start
    for it in p.items:
        if it[0] == 'pb': pg = it[1]
        elif it[0] == 'c' and pg is not None: pagew.setdefault((grp(p.target[0]), pg), []).append(it[1])
leaf06 = {}; prev = 0
for pg, chars in pagew.items():
    ws = pairs(owords(''.join(chars)))
    if not ws: continue
    sc_ = [(len(ws & LP06[c]) / len(ws), c) for c in range(prev, min(len(L06), prev + 12))]
    best = max(sc_)
    if best[0] < 0.15: report['1806 page with a weak OCR match'].append((pg, round(best[0], 2), best[1])); continue
    leaf06[pg] = best[1]; prev = best[1]
report['1806 pages placed'] = len(leaf06)
jumps = [(a, leaf06[a], b, leaf06[b]) for a, b in zip(pagew, list(pagew)[1:]) if a in leaf06 and b in leaf06 and leaf06[b] - leaf06[a] != 1]
report['1806 leaf steps other than 1'] = jumps


def roman(s):
    v = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100}; n = 0
    for a, b in zip(s, s[1:] + ' '):
        n += -v[a] if b != ' ' and v.get(b, 0) > v[a] else v[a]
    return n


def num(pg): return int(pg) if pg.isdigit() else roman(pg)


def leaf_of(vol, pg, book=None):
    if vol == 'R06':
        g = grp(book)
        if (g, pg) in leaf06: return leaf06[(g, pg)]
        # between its neighbours
        n = num(pg)
        for d in (1, 2, 3):
            for q, s in ((n - d, d), (n + d, -d)):
                k = next((k for k in leaf06 if k[0] == g and num(k[1]) == q), None)
                if k: return leaf06[k] + s
        return None
    if vol == 'O71': return 3 + roman(pg)


# ---------- units ----------
units = []; titles = dict(TITLES); sections = []
bytarget = collections.OrderedDict()
for p in paras:
    if p.target is None: report['paragraph outside the map'].append(p.text()[:60]); continue
    if not p.text().strip() and not p.notes: continue
    bytarget.setdefault(p.target[:2], []).append(p)
ORDER = ['Ded', 'Acc', 'Int', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'P71']
keys = sorted(bytarget, key=lambda k: (ORDER.index(k[0]), int(k[1])))
for (book, chap) in keys:
    ps = bytarget[(book, chap)]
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
        if book in SINGLE: uid = book
        elif book.startswith('C'): uid = '%s.%s.%d' % (book, chap, n)
        else: uid = '%s.%d' % (book, n)
        units.append({'id': uid, 'book': book, 'chap': chap, 'para': '0' if book in SINGLE else str(n), 'kind': KIND.get(book, 'section'), 'paras': g})

units[:0] = [{'id': 'Tit', 'book': 'Tit', 'chap': '0', 'para': '0', 'kind': 'title', 'paras': []}]
units[2:2] = [{'id': 'Cn', 'book': 'Cn', 'chap': '0', 'para': '0', 'kind': 'contents', 'paras': []}]
assert [u['id'] for u in units[:4]] == ['Tit', 'Ded', 'Cn', 'Acc.1'], [u['id'] for u in units[:4]]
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


def cut_garrett(items):
    """Garrett's additions in a note: [[ … ]], cut with the space before them."""
    t = ''.join(x[1] if x[0] == 'c' else '\x01' for x in items)
    spans = [(m.start(), m.end()) for m in re.finditer(r'\s*\[\[.*?\]\]', t, re.S)]
    for a, b in spans: report['Garrett additions cut from notes'].append(t[a:b].strip()[:80])
    keep = [x for i, x in enumerate(items) if not any(a <= i < b for a, b in spans)]
    return keep


def page_rec(vol, pg, book=None):
    lf = leaf_of(vol, pg, book)
    if lf is None: report['page without a leaf'].append((vol, pg))
    return {'vol': vol, 'scan': lf + 1 if lf is not None else 0, 'printed': pg, 'leaf': lf if lf is not None else 0,
            'z': 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA[vol], lf if lf is not None else 0)}


def contents_html():
    out = []
    for line, it, pg in CN06:
        if pg: out.append('\x00PB%s\x00' % pg)
        if it:
            a, mid, b = line.split('|')
            out.append('%s<i>%s</i>%s' % (ESC.get(a, a), mid, b))
        else: out.append(line)
        out.append('\x00P\x00')
    return ''.join(out[:-1])


for u in units:
    vol = VOL[u['book']]
    items = []; notes = []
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
    if u['id'] == 'P71.12':
        assert h.count(P71_GARRETT) == 1; h = h.replace(P71_GARRETT, P71_END); report['last paragraph of the 1771 Preface read from the scan'] = 1
    if VOL[u['book']] == 'R06': h = no_period(h)
    h = re.sub(r' *\x00P\x00 *', '\x00P\x00', h); h = re.sub(r'(\x00P\x00)+', '\x00P\x00', h)
    h = re.sub(r'  +', ' ', h)
    nrecs = []
    for n in notes:
        nitems = []
        for i, q in enumerate(n['paras']):
            if i: nitems.append(('c', ' ', False))
            nitems += q.items
        nitems = cut_garrett(nitems)
        nh = re.sub(r'\s+', ' ', build(nitems)).replace('\x00P\x00', ' / ').strip()
        nh = re.sub(r'\s*<i>\s*</i>\s*', ' ', nh).strip()
        if VOL[u['book']] == 'R06': nh = no_period(nh)
        nh = re.sub(r'\s+([.,;:])', r'\1', nh) if False else nh
        nrecs.append({'mark': n['mark'], 'html': nh})
        if '[' in nh: report['bracket left in a note'].append((u['id'], nh[:120]))
    # where each note is anchored (for the reading of the 1806 note marks, tools/transcription/mro_marks.py)
    for m in re.finditer(r'\x00N(\d+)\x00', h):
        k = int(m.group(1)); bef = re.sub(r'\x00PB[^\x00]*\x00|\x00P\x00', ' ', h[:m.start()])
        bef = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', bef)))
        report['note anchors'].append({'unit': u['id'], 'note': k, 'page': notes[k]['page'][1], 'mark': nrecs[k]['mark'], 'before': bef[-90:],
                                       'start': re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', nrecs[k]['html'])))[:90]})
    h = re.sub(r'\x00N\d+\x00', '', h)
    pages = []
    first = u['paras'][0].start if u['paras'] else None
    if u['book'] == 'Tit':
        h = TIT06; lf = FRONT['Tit']
        pages.append({'vol': 'R06', 'scan': lf + 1, 'printed': '[i]', 'leaf': lf, 'z': 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA['R06'], lf)})
    elif u['book'] == 'Cn':
        h = contents_html(); lf = FRONT['Cn']
        pages.append({'vol': 'R06', 'scan': lf + 1, 'printed': 'v', 'leaf': lf, 'z': 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA['R06'], lf)})
    elif first is not None:
        pages.append(page_rec(vol, first, u['book']))
    else: report['unit without a page'].append(u['id'])

    def pbsub(m):
        if u['book'] == 'Cn':
            lf = FRONT['Cn'] + roman(m.group(1)) - 5
            pages.append({'vol': 'R06', 'scan': lf + 1, 'printed': m.group(1), 'leaf': lf, 'z': 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA['R06'], lf)})
        else: pages.append(page_rec(vol, m.group(1), u['book']))
        q = pages[-1]
        return ' <span class="pb" data-pg="%s:%d"> p. %s </span> ' % (vol, q['scan'], q['printed'])
    h = re.sub(r'\x00PB([^\x00]+)\x00', pbsub, h)
    h = re.sub(r' +', ' ', h)
    h = h.replace('\x00P\x00', '<span class="para"></span>')
    h = re.sub(r'\s*(<span class="para"></span>)\s*', r'\1', h)
    h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*(<span class="para"></span>)', r'\2\1', h).strip()
    h = re.sub(r'^(<span class="para"></span>)+', '', h); h = re.sub(r'(<span class="para"></span>)+$', '', h)
    m_end = re.search(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*$', h)
    if m_end: h = h[:m_end.start()]; pages.pop(); report['page break at the end of a unit, moved on'].append(u['id'])
    seen = set(); pages[:] = [q for q in pages if not (q['printed'] in seen or seen.add(q['printed']))]
    for kk, old, new in FIX:
        if kk == u['id']:
            where = [k for k, x in enumerate([h] + [n['html'] for n in nrecs]) if old in x]
            assert len(where) == 1 and ([h] + [n['html'] for n in nrecs])[where[0]].count(old) == 1, (kk, old)
            if where[0] == 0: h = h.replace(old, new)
            else: nrecs[where[0] - 1]['html'] = nrecs[where[0] - 1]['html'].replace(old, new)
            report['slip of the XML corrected'].append((kk, old, new))
    sections.append({'id': u['id'], 'book': u['book'], 'chap': u['chap'], 'para': u['para'], 'kind': u['kind'], 'html': h, 'notes': nrecs,
                     'pages': pages, 'margin': '', 'citedBy': []})

# a unit that starts on a page break carried over from the unit before: the page it starts on comes first
assert len(report['slip of the XML corrected']) == len(FIX), set((k, o) for k, o, n in FIX) - set((k, o) for k, o, n in report['slip of the XML corrected'])
ids = [s['id'] for s in sections]
dup = [k for k, v in collections.Counter(ids).items() if v > 1]
assert not dup, dup
os.makedirs(OUT, exist_ok=True)
json.dump({'sections': sections, 'titles': titles, 'rows': []}, open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rep = {k: v for k, v in report.items()}
for k in ('Garrett notes dropped',): rep[k] = len(report[k])
json.dump(rep, open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
LN = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in sections)
print(len(sections), 'units', dict(collections.Counter(x['book'] for x in sections)), 'notes', sum(len(x['notes']) for x in sections))
print('length min/median/max', LN[0], LN[len(LN) // 2], LN[-1])
for k, v in rep.items():
    if k == 'heads': continue
    print(' ', k, len(v) if isinstance(v, (list, dict)) else v, (v[:10] if isinstance(v, list) else ''))
