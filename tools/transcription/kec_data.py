# Build the data of the edition of Kames's Elements of Criticism (the sixth edition, Edinburgh 1785) from Peter Jones's text in the
# Liberty Fund XML (OLL titles 1430 and 1431).
# Usage: python3 -I tools/transcription/kec_data.py <out dir>
# Reads work/kames_criticism/oll/Home_1252-01.xml and -02.xml and the djvu OCR of the two archive.org copies of each volume in
# work/kames_criticism/ia/. Writes <out>/data.json (sections, titles), <out>/leaves.json (the leaf of each 1785 page in each copy)
# and <out>/report.json.
# The text is Edinburgh 1785 (editions/kames-criticism-1785/provenance/PLAN.md). Kept: the title pages of the two volumes, the
# dedication to the King, the preface to the second edition, the contents, the introduction, chapters I-XXV, the appendices to
# chapter II part V and to chapter IX, the appendix of terms defined, and Kames's index; Kames's notes (*, †, ‡, §, ∥, ¶). Left out:
# Jones's introduction, editor's note, acknowledgments, notes (arabic numbers), his additions in square brackets in Kames's notes,
# the repeated contents of vol. II, the list of Kames's books, Jones's index, "End of the First Volume" and "FINIS".
# The 1785 page breaks are Jones's <pb ed="1785ed"> (a page begins at its mark). A line-end hyphen at a page break is joined and the
# break stands before the word. A unit is an indented paragraph of the print with the quotations, verse and unindented paragraphs
# that follow it; one under 300 characters joins the next. Verse lines, speeches, the lines of a quotation's reference and the
# entries of the contents and the index stand on lines of their own (paragraph marks). Small capitals as capitals.
# Each printed page is placed on its leaf in each copy by the OCR (word pairs shared with the leaf, as tools/transcription/tur_data.py).
import collections, html, json, os, re, sys, unicodedata
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'kames_criticism')
OUT = sys.argv[1]
report = collections.defaultdict(list)
VOLS = {'KEC85A': 'Home_1252-01.xml', 'KEC85B': 'Home_1252-02.xml'}
PRE = {'KEC85A': 'lf1252-01', 'KEC85B': 'lf1252-02'}
# the copies on archive.org: the ECCO film (page links) and the Bayerische Staatsbibliothek copy (QC)
COPIES = {'KEC85A': {'ecco': 'bim_eighteenth-century_elements-of-criticism-t_home-henry-lord-kames_1785_1', 'bsb': '10574056bsb'},
          'KEC85B': {'ecco': 'bim_eighteenth-century_elements-of-criticism-t_home-henry-lord-kames_1785_2', 'bsb': '10574057bsb'}}
LINK = 'ecco'
MIN = 300   # a paragraph under MIN characters joins the next

ROMAN = 'I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV XXV'.split()
# div id -> (book, chap, title). {head} is the div's heading. A div not listed goes on in the unit stream it stands in; its heading
# is text (the tables of chapter XX).
MAP = {'KEC85A': {'014': ('Ded', '0', None), '015': ('Pref', '0', None), '016': ('Cn', '0', None), '017': ('In', '0', None),
                  '018': ('C1', '0', None), '019': ('C2', '0', '{head}'),
                  '021': ('C2', 'p1s1', 'Part I, Section I. {head}'), '022': ('C2', 'p1s2', 'Part I, Section II. {head}'),
                  '023': ('C2', 'p1s3', 'Part I, Section III. {head}'), '024': ('C2', 'p1s4', 'Part I, Section IV. {head}'),
                  '025': ('C2', 'p1s5', 'Part I, Section V. {head}'), '026': ('C2', 'p1s6', 'Part I, Section VI. {head}'),
                  '027': ('C2', 'p1s7', 'Part I, Section VII. {head}'), '028': ('C2', 'p2', 'Part II. {head}'),
                  '029': ('C2', 'p3', 'Part III. {head}'), '030': ('C2', 'p4', 'Part IV. {head}'), '031': ('C2', 'p5', 'Part V. {head}'),
                  '032': ('C2', 'p5a', 'Appendix to Part V. {head}'), '033': ('C2', 'p6', 'Part VI. {head}'),
                  '034': ('C2', 'p7', 'Part VII. {head}'),
                  **{'%03d' % (32 + k): ('C%d' % k, '0', None) for k in range(3, 10)}, '042': ('C9A', '0', None),
                  **{'%03d' % (33 + k): ('C%d' % k, '0', None) for k in range(10, 18)}},
       'KEC85B': {'007': ('C18', '0', '{head}'), '008': ('C18', 's1', 'Section I. {head}'), '009': ('C18', 's2', 'Section II. {head}'),
                  '011': ('C18', 's3', 'Section III. {head}'), '012': ('C18', 's4', 'Section IV. {head}'), '014': ('C19', '0', None),
                  '017': ('C20', '0', '{head}'), '018': ('C20', 's1', 'Section I. {head}'), '020': ('C20', 's2', 'Section II. {head}'),
                  '022': ('C20', 's3', 'Section III. {head}'), '024': ('C20', 's4', 'Section IV. {head}'),
                  '025': ('C20', 's5', 'Section V. {head}'), '027': ('C20', 's6', 'Section VI. {head}'),
                  '029': ('C20', 's7', 'Section VII. {head}'),
                  '033': ('C21', '0', None), '035': ('C22', '0', None), '036': ('C23', '0', None), '037': ('C24', '0', None),
                  '038': ('C25', '0', None), '039': ('App', '0', None)}}
SKIP_DIVS = {'KEC85B': {'005', '006', '041', '042'}}   # vol. II: Jones's contents, the contents repeated, the list of books, colophon
CHAPTERED = {'C2', 'C18', 'C20'}
SINGLE = {'TitA', 'TitB', 'Cn'}
KIND = {'TitA': 'title', 'TitB': 'title', 'Cn': 'contents'}
TITLES = {'TitA': 'Title page, vol. I', 'Ded': 'To the King', 'Pref': 'Preface to the second edition', 'Cn': 'Contents',
          'In': 'Introduction', 'C9A': 'Appendix to Chapter IX. Concerning the Works of Nature, chiefly with respect to Uniformity and Variety',
          'TitB': 'Title page, vol. II', 'App': 'Appendix. Terms defined or explained', 'Ix': 'Index'}
# Compounds that the 1785 print divides at a line end, in the form 1762 prints in mid-line in the same sentence (ECCO-TCP
# K035616.001-.003; found by tools/transcription/kames_collate.py, compounds, over all the lines of the OCR, the notes' lines among
# them). "semi-pause" (C18.s4.12; 1762 and most places of 1785 "semipause") stays as Jones prints it: nine glosses of the unit
# stand after it. "over-rate" (C18.s2.20): 1785 prints it in mid-line in the sentence before.
LINE_END = [('C1.6', 'in Whit-sun-week,', 'in Whitsun-week,'), ('C24.29', 'like fairyland:', 'like fairy-land:'),
            ('C18.s2.20', 'as we overrate the', 'as we over-rate the'), ('C25.1', 'upon a signpost before', 'upon a sign-post before')]
# Slips of the XML (provenance/PLAN.md, step 1): (unit, old, new), applied to the unit's HTML or one of its notes; old must occur
# once. Filled from the QC (tools/transcription/kec_qc.py) and the readings for slips (SLIPS_PROMPT_KEC.md), each checked against the
# OCR of the two 1785 copies.
FIX = [
    # Jones's words that the 1785 print does not have, and his slips (the two 1785 copies agree, checked on the page image).
    ('C2.p1s7.18', 'such amanner', 'such a manner'),
    ('C2.p2.16', 'altogether together artificial', 'altogether artificial'),
    ('C2.p2.16', 'banished [in] France', 'banished France'),            # Jones's bracketed addition
    ('C2.p5a.3', 'moves, inv his', 'moves, in his'),
    ('C8.3', 'slight and trivia;', 'slight and trivial;'),
    ('C12.2', 'In acomposition', 'In a composition'),
    ('C12.4', 'nor processes to make', 'nor professes to make'),
    ('C12.10', 'barks of treesy,', 'barks of trees,'),
    ('C16.15', 'draw’st his wheels', 'draw’st his triumphant wheels'),
    ('C16.32', 'Herculis Octe,', 'Herculis Oete,'),
    ('C18.s2.49', 'we have as sense of order', 'we have a sense of order'),
    ('C19.18', 'Deus obstruit auris.', 'Deus obstruit aures.'),
    ('C20.s7.14', 'What are thou', 'What art thou'),
    ('C20.s7.24', 'the talk to guide', 'the task to guide'),
    ('C21.35', 'Sorround me', 'Surround me'),
    ('C22.13', 'est tonjours celui', 'est toujours celui'),
    ('C25.21', 'the every slightest singularity', 'the very slightest singularity'),
    ('Ix.P', 'makes us with others', 'makes us wish others'),
    # Jones's spelling or hyphenation where the 1785 print differs (page image).
    ('C1.6', 'thy bookoath', 'thy book-oath'),
    ('C2.p3.8', 'lover over-value', 'lover overvalue'),
    ('C2.p4.15', 'four-score ducats at a sitting', 'fourscore ducats at a sitting'),
    ('C5.8', 'of a waterfall', 'of a water-fall'),
    ('C7.4', 'it is un-necessary', 'it is unnecessary'),
    ('C8.11', 'to depreciate beforehand', 'to depretiate beforehand'),
    ('C8.16', 'only cooperates with', 'only co-operates with'),
    ('C13.6', 'Here of comes it', 'Hereof comes it'),
    ('C17.21', 'a world of woe.', 'a world of wo.'),
    ('C17.22', 'If burnt and scattered in', 'If burnt and scatter’d in'),
    ('C22.24', 'in avem Procne vertatur', 'in avem Progne vertatur'),
    # A word divided at a page break without its hyphen in the XML.
    ('C20.s6.1', 'common pa <span class="pb" data-pg="KEC85B:278"> p. 276 </span>rent,', 'common <span class="pb" data-pg="KEC85B:278"> p. 276 </span>parent,'),
    # Word divisions of the XML (kec_slips.py, the QC list of words joined or split; the 1785 OCR, the page image where noted).
    ('C2.p4.26', 'Verso di luisì dolce', 'Verso di lui sì dolce'),
    ('C4.9', 'little or in different.', 'little or indifferent.'),
    ('C7.5', 'puppies, fifteeni’ th’ litter', 'puppies, fifteen i’ th’ litter'),
    ('C14.1', 'familiarity render sit in different;', 'familiarity renders it indifferent;'),     # page image
    ('C15.1', 'to all be holders emotions', 'to all beholders emotions'),                   # page image
    ('C15.21', 'signifying in ternal action', 'signifying internal action'),
    ('C15.27', 'resolvable in to colour', 'resolvable into colour'),                          # page image
    ('C16.16', 'Pestis et bellu aimmanis', 'Pestis et bellua immanis'),
    ('C16.28', 'qu’àmaflâme elle', 'qu’à ma flâme elle'),
    ('C16.28', 'Je lui vouloís du mal', 'Je lui voulois du mal'),
    ('C17.16', 'He that dy’da Wednesday', 'He that dy’d a Wednesday'),                       # page image
    ('C17.19', 'by abrutal murder', 'by a brutal murder'),
    ('C18.s1.7', 'the standard abovementioned is', 'the standard above mentioned is'),            # page image
    ('C18.s2.22', 'coelique, subquoaluntur, mutat', 'coelique, sub quo aluntur, mutat'),
    ('C18.s4.7', 'one of there quisites of verse', 'one of the requisites of verse'),
    ('C18.s4.15', 'subitô comdmota columba', 'subitô com | mota columba'),                     # the semi-pause mark
    ('C18.s4.37', 'by a pauseanactive verb', 'by a pause an active verb'),
    ('C18.s4.50', 'capable of anaccent.', 'capable of an accent.'),
    ('C18.s4.71', 'an emotion moderatelygay without', 'an emotion moderately gay without'),
    ('C18.s4.75', 'in morals, improvesdaily;', 'in morals, improves daily;'),
    ('C19.10', 'great numbers, apoet, to give', 'great numbers, a poet, to give'),
    ('C19.14', 'the rout of the rebelangels,', 'the rout of the rebel-angels,'),                  # page image
    ('C19.23', 'ought to have noquarter,', 'ought to have no quarter,'),
    ('C21.4', 'les plusrapides flots', 'les plus rapides flots'),
    ('C21.18', 'sans nom suivrà la', 'sans nom suivra la'),
    ('C21.19', 'de la mer. Lestrésors y', 'de la mer. Les trésors y'),
    ('C21.24', 'yet everyone of taste', 'yet every one of taste'),
    ('C21.27', 'per saltus, perpaludes;', 'per saltus, per paludes;'),
    ('C22.5', 'misfortunes. Amoral composition', 'misfortunes. A moral composition'),
    ('C22.13', 'tous ceux quiviennent d’expirer', 'tous ceux qui viennent d’expirer'),
    ('C22.14', 'from it; nothingis more', 'from it; nothing is more'),
    ('C22.20', 'be confined with in their own sphere', 'be confined within their own sphere'),          # page image
    ('C22.28', 'ridiculous to everyone who', 'ridiculous to every one who'),
    ('C23.16', 'ridiculous, that acritic, who', 'ridiculous, that a critic, who'),
    ('C23.28', 'a zealous sectary follow simplicitly ancient', 'a zealous sectary follows implicitly ancient'),
    ('C24.29', 'that end, everything appears', 'that end, every thing appears'),                   # page image
    ('App.35', 'of a body. Noman will say', 'of a body. No man will say'),
    ('C18.s2.43', 'brought by her tire woman,', 'brought by her tirewoman,'),                     # page image
    ('C20.s6.10', 'by over-straining the mind', 'by overstraining the mind'),                     # page image
    ('C21.19', 'donna à Phaé- ton son char', 'donna à Phaéton son char'),                        # a line-end hyphen of the print
    ('C22.13', 'ils son- gent toujours', 'ils songent toujours'),                                 # a line-end hyphen of the print
    ('C25.4', 'There may be sub divisions without end', 'There may be subdivisions without end'),
    ('C22.13', 'Engénéral il y a', 'En général il y a'),                                       # found in preparing the glosses
    ('C22.13', 'permet jamais àla passion', 'permet jamais à la passion'),
    ('C21.19', 'tenezvous centre les deux', 'tenez-vous centre les deux'),                      # "centre" as printed
    ('C2.p4.26', '<i>Corisea.</i> Chi vide mai', '<i>Corisca.</i> Chi vide mai'),                # page image
    # The readings for slips (SLIPS_PROMPT_KEC.md; Claude Sonnet, then Claude Opus), each checked against the OCR of the two 1785
    # copies and the page image. Accepted only where the 1785 print reads so; Kames's misquotations and the print's own slips are kept.
    ('Cn', 'VOLUME 1', 'VOLUME I'),
    ('C2.p4.10', 'At vobis male fit,', 'At vobis male sit,'),                                   # long s of the print read as f
    ('C2.p4.26', 'M’affale Amore', 'M’assale Amore'),                                         # long s
    ('C4.13', 'Doth with a two fold vigour', 'Doth with a twofold vigour'),
    ('C4.13', 'Which to our general fire gave', 'Which to our general sire gave'),             # long s
    ('C12.13', '<i>Aen.</i> 1. 1.', '<i>Aen.</i> l. 1.'),                                     # l. (liber) read as 1
    ('C13.15', 'To break ah oath', 'To break an oath'),
    ('C13.15', 'mihi crede, tu orum est.', 'mihi crede, tuorum est.'),                         # divided at a line end ("tu." | "orum")
    ('C14.15', 'The flow and reiterated acts', 'The slow and reiterated acts'),               # long s
    ('C15.14', 'signs that to aspect at or appear', 'signs that to a spectator appear'),
    ('C16.16', 'Titus Livius, 1. 29.', 'Titus Livius, l. 29.'),                               # l. read as 1
    ('C16.26', 'il a pûdérober,', 'il a pû dérober,'),
    ('C16.30', 'Euripides,Hippolytus, wishing', 'Euripides, Hippolytus, wishing'),            # the space after the note mark
    ('C17.9', 'or Fortune’s fear)', 'or Fortune’s scar)'),                                    # the print: "ſcar" (the reader: "star")
    ('C17.13', 'That grows to feed:', 'That grows to seed:'),                                 # long s
    ('C18.s2.14', 'et superb a civium', 'et superba civium'),
    ('C18.s2.37', 'transacted in Changealley.', 'transacted in Change-alley.'),
    ('C18.s3.3', 'of melancholy, tho belonging', 'of melancholy, tho’ belonging'),
    ('C18.s3.19', '<i>De oratore,</i> 1. 3.', '<i>De oratore,</i> l. 3.'),                     # l. read as 1
    ('C18.s4.12', 'Ludere que vellem', 'Ludere quae vellem'),                                 # the print: "quæ"
    ('C18.s4.23', 'brought with in an arrow compass', 'brought within a narrow compass'),
    ('C18.s4.74', 'Era l’ire del cor.', 'Fra l’ire del cor.'),
    ('C19.11', 'Which to our general fire gave', 'Which to our general sire gave'),           # long s
    ('C19.18', 'my life should fail,', 'my life should sail,'),                               # long s
    ('C20.s1.18', 'Un sou rempli d’erreurs', 'Un fou rempli d’erreurs'),                      # f of the print read as long s
    ('C20.s2.1', '#x2014;——', '———'),                                                         # a broken character entity of the XML
    ('C20.s6.6', 'Me tabulâ facer', 'Me tabulâ sacer'),                                       # long s
    ('C20.s6.12', 'coeperis translation is, hoc', 'coeperis translationis, hoc'),
    ('C21.26', 'have eaten four grapes', 'have eaten sour grapes'),                           # long s
    ('C21.31', 'ingenti fata laeta', 'ingenti sata laeta'),                                   # long s
    ('C25.6', 'the difficulties to been countered', 'the difficulties to be encountered'),     # "en-" at a line end
    ('App.28', 'nor voice<span class="para"></span>is seen or heard', 'nor voice<span class="para"></span>Is seen or heard'),
    ('App.35', 'he can for many idea of beauty', 'he can form any idea of beauty'),
]
ENT = {'&ad;': 'A.D.', '&bc;': 'B.C.', '&archival;': 'archival'}


def norm(t):
    t = unicodedata.normalize('NFC', t)
    return t.replace('\u200a', '').replace('\u2009', ' ').replace('\xa0', ' ').replace('\u2002', ' ').replace('\u2003', ' ').replace('\r', '')


class Group:
    """An indented paragraph of the print with the blocks that follow it: items ('c', ch, ital), ('br',), ('note', k), ('pb', n)."""
    def __init__(self, target, page, vol):
        self.target = target; self.start = page; self.vol = vol; self.items = []; self.notes = []; self.letter = None

    def text(self): return ''.join(x[1] for x in self.items if x[0] == 'c')


class Note:
    def __init__(self, mark): self.mark = mark; self.items = []


def label_of(note):
    lab = note.find('label')
    return re.sub(r'\s+', ' ', ''.join(lab.itertext())).strip().rstrip('.') if lab is not None else ''


def parse(vol):
    s = open(os.path.join(W, 'oll', VOLS[vol]), encoding='utf-8').read()
    for k, v in ENT.items(): s = s.replace(k, v)
    root = ET.fromstring(s[s.find('<publication'):])
    doc = root.find('document')
    pre = PRE[vol]
    st = {'target': None, 'cur': None, 'ital': 0, 'sc': 0, 'note': None, 'page': None, 'head': None, 'quote': 0, 'on': False,
          'block': False, 'speaker': False}
    groups = []; heads = {}; pagewords = collections.OrderedDict()

    def new_group():
        g = Group(st['target'], st['page'], vol); groups.append(g); st['cur'] = g; st['block'] = False; return g

    def close(): st['cur'] = None

    def brk(kind='\x01'):
        """A block break: the next text starts a new line of the current group. In a note: ' / ' between lines (\x01), a space
        between paragraphs (\x02). The first line of a speech stays on its speaker's line."""
        if st['speaker']: return
        if st['note'] is not None:
            it = st['note'].items
            if it and ''.join(x[1] for x in it if x[0] == 'c').strip() and not (it[-1][0] == 'c' and it[-1][1] in '\x01\x02'):
                it.append(('c', kind, False))
            return
        g = st['cur']
        last = [x for x in g.items if x[0] != 'pb'][-1:] if g is not None else []
        if g is not None and g.text().strip() and last and last[0][0] != 'br': g.items.append(('br',))

    def emit(t):
        if not t: return
        t = norm(t).replace('\n', ' ')
        if st['sc']: t = t.upper()
        if st['head'] is not None: st['head'].append(t); return
        if not st['on'] or st['target'] is None: return
        if t.strip(): st['speaker'] = False
        if st['note'] is not None:
            for ch in t: st['note'].items.append(('c', ch, bool(st['ital'])))
            return
        g = st['cur']
        if g is None:
            if not t.strip(): return
            g = new_group()
        for ch in t: g.items.append(('c', ch, bool(st['ital'])))
        if st['page'] is not None and st['note'] is None:
            pagewords.setdefault(st['page'], []).append(t)

    def walk(el, listed=False):
        tag = el.tag; at = el.attrib
        rend = at.get('rend', '')
        if tag == 'pb':
            if at.get('ed') == '1785ed':
                n = at['n']; assert st['note'] is None, n
                st['page'] = n
                g = st['cur']
                if st['head'] is None and g is not None and g.text().strip(): g.items.append(('pb', n))
                elif g is not None: g.start = n
            emit(el.tail); return
        if tag == 'titlepage':
            if at.get('type') == 'full':
                close(); st['target'] = ('TitA' if vol == 'KEC85A' else 'TitB', '0', None); st['on'] = True
                for c in el: walk(c)
                close()
            emit(el.tail); return
        if tag == 'div':
            did = at.get('id', '')
            k = did[-3:] if did.startswith(pre + '_div_') else None
            if k in SKIP_DIVS.get(vol, set()) or at.get('type') in ('figure', 'copyright.page'):
                emit(el.tail); return
            if k in MAP[vol]:
                close(); st['target'] = MAP[vol][k]; st['on'] = True
                lab = el.find('label'); hd = el.find('head')
                txt = []
                for x in (lab, hd):
                    if x is None: continue
                    y = ET.tostring(x, encoding='unicode')
                    y = re.sub(r'<(note|ref|pb)\b[^>]*?(?:/>|>.*?</\1>)', '', y, flags=re.S)
                    y = re.sub(r'<br\s*/>', ' ', y)
                    txt.append(re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', y))).strip())
                heads[MAP[vol][k][:2]] = txt
                for c in el:
                    if c.tag in ('label', 'head'):
                        for pb in c.iter('pb'):
                            if pb.attrib.get('ed') == '1785ed': st['page'] = pb.attrib['n']
                        for n in c.iter('note'):
                            if not re.fullmatch(r'\d+', label_of(n)): report['note on a heading'].append((MAP[vol][k][:2], label_of(n)))
                        emit(c.tail); continue
                    walk(c)
                close()
            else:
                if at.get('type') == 'table-wrap': close()
                for c in el: walk(c)
            emit(el.tail); return
        if tag == 'index':
            if '_index_001' in at.get('id', ''):
                close(); st['target'] = ('Ix', '0', None); st['on'] = True
                for c in el: walk(c)
                close()
            else: st['on'] = False
            emit(el.tail); return
        if tag in ('back',):
            emit(el.tail); return
        if tag == 'note':
            lab = label_of(el)
            if re.fullmatch(r'\d+', lab) or not st['on'] or st['target'] is None:
                report['Jones notes dropped'].append(lab); emit(el.tail); return
            if lab not in ('*', '†', '‡', '§', '∥', '¶'): report['note with an odd label'].append(lab)
            if st['note'] is not None: report['note in a note'].append(lab)
            n = Note(lab)
            g = st['cur'] or new_group()
            g.notes.append(n); g.items.append(('note', len(g.notes) - 1))
            saved = (st['ital'], st['sc'], st['quote']); st['ital'] = st['sc'] = 0; st['note'] = n
            first = True
            for c in el:
                if c.tag == 'label' and first: first = False; continue
                walk(c)
            st['note'] = None; st['ital'], st['sc'], st['quote'] = saved
            emit(el.tail); return
        if tag in ('ref', 'ptr'):
            if at.get('type') == 'tocpage': emit(el.text)
            emit(el.tail); return
        if tag in ('figure', 'trailer'):
            emit(el.tail); return
        if tag == 'head':
            # a heading of an unlisted div (the tables of chapter XX): text, a group of its own
            close(); new_group() if st['on'] and st['target'] else None
        # block structure
        quote_el = tag in ('lg', 'cit', 'sp', 'closer', 'list', 'opener')
        if tag == 'p':
            ind = at.get('indent', '')
            if st['note'] is not None: brk('\x02' if not st['quote'] else '\x01')
            elif st['quote'] or st['target'] is None or st['target'][0] in SINGLE or st['target'][0] == 'Ix': brk()
            elif ind in ('no', 'center', 'justify-right'):
                if st['cur'] is None: new_group()
                else: brk()
            else:
                close(); new_group()
        elif tag == 'subentry': emit(' ')   # run on in its entry's paragraph, as printed
        elif quote_el or tag in ('l', 'speaker', 'bibl', 'item', 'br', 'salute', 'signed', 'dateline', 'subhead', 'stage',
                                 'titlepart', 'docedition', 'docimprint', 'publisher', 'docdate', 'mainentry'):
            if tag in ('titlepart', 'docedition', 'docimprint', 'publisher', 'docdate'):
                if st['target'] and st['target'][0] in ('TitA', 'TitB'): brk()
            elif tag in ('mainentry',):
                # one unit a letter; I and J, U and V are one letter, as in the print; an entry out of order stays where it is
                hw = el.find('headword'); first = re.sub(r'\W', '', ''.join(hw.itertext()) if hw is not None else '')[:1].upper()
                first = {'J': 'I', 'V': 'U'}.get(first, first)
                g = st['cur']
                if g is None or (first and g.letter and first > g.letter and first.isalpha()):
                    close(); g = new_group()
                if g.letter is None and first.isalpha(): g.letter = first
                brk()
            elif tag == 'stage' and st['cur'] is not None and st['cur'].items and st['cur'].items[-1][0] == 'c' and st['note'] is None:
                pass   # a stage direction in a line of verse or a speech stays on its line
            else:
                if st['note'] is None and st['cur'] is None and st['on'] and st['target'] and st['target'][0] not in SINGLE:
                    new_group()
                brk()
        if quote_el: st['quote'] += 1
        # character styles
        pushed = []
        if tag == 'hi' or rend:
            if rend == 'ital': st['ital'] += 1; pushed.append('ital')
            elif rend in ('sc', 'csc'): st['sc'] += 1; pushed.append('sc')
            elif rend == 'roman': pushed.append(('roman', st['ital'])); st['ital'] = 0
        emit(el.text)
        for c in el: walk(c)
        for p in pushed:
            if p == 'ital': st['ital'] -= 1
            elif p == 'sc': st['sc'] -= 1
            else: st['ital'] = p[1]
        if quote_el: st['quote'] -= 1
        if tag == 'speaker': emit(' '); st['speaker'] = True
        if tag == 'headword': emit(' ')
        if tag in ('p', 'l', 'item', 'bibl', 'head', 'lg', 'cit', 'sp', 'closer') and st['note'] is None: brk()
        if tag == 'head': close()
        emit(el.tail)

    walk(doc)
    return groups, heads, pagewords


# ---------- OCR ----------
def owords(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)[-¬]\s+(\w)', r'\1\2', t)
    return [w.replace('s', 'f') for w in re.findall(r'[a-z]+', t)]


def leaves(item):
    x = open(os.path.join(W, 'ia', item + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    return [owords(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p))) for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)]


def pairs(ws): return {(a, b) for a, b in zip(ws, ws[1:])}


def place(order, pagew, L):
    """leaf of each printed page: the best share of the page's word pairs among the next leaves."""
    LP = [pairs(w) for w in L]; leaf_of = {}; prev = 0; low = []
    for pg in order:
        ws = pairs(owords(''.join(pagew[pg])))
        if len(ws) < 3: continue
        cand = range(prev, min(len(L), prev + 14))
        best = max((len(ws & LP[c]) / len(ws), c) for c in cand)
        if best[0] < 0.15:
            # look wider (a run of leaves missing or misplaced)
            wide = max((len(ws & LP[c]) / len(ws), c) for c in range(len(L)))
            if wide[0] >= 0.3: best = wide
            else: low.append((pg, round(best[0], 2), best[1])); continue
        leaf_of[pg] = best[1]; prev = best[1]
    for i, pg in enumerate(order):
        if pg in leaf_of: continue
        a = next((leaf_of[q] + (i - j) for j, q in reversed(list(enumerate(order[:i]))) if q in leaf_of), None)
        leaf_of[pg] = a
    return leaf_of, low


parsed = {}
LEAF = {}
for vol in VOLS:
    groups, heads, pagew = parse(vol)
    parsed[vol] = (groups, heads)
    order = list(pagew)
    LEAF[vol] = {}
    for cp, item in COPIES[vol].items():
        lf, low = place(order, pagew, leaves(item))
        LEAF[vol][cp] = lf
        jumps = [(a, lf[a], b, lf[b]) for a, b in zip(order, order[1:]) if lf.get(a) is not None and lf.get(b) is not None and lf[b] - lf[a] != 1]
        report['%s %s weak pages' % (vol, cp)] = low
        report['%s %s leaf steps other than 1' % (vol, cp)] = jumps
    for (b, c), h in heads.items(): report['heads'].append((b, c, h))


# ---------- hyphens and spaces at the page breaks ----------
VOC = collections.Counter()
for vol in VOLS:
    for g in parsed[vol][0]:
        VOC.update(re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", g.text().lower()))


def is_letter(x): return x[0] == 'c' and x[1].isalpha()


def fix_pb(items, gid):
    out = list(items); i = 0
    while i < len(out):
        x = out[i]
        if x[0] != 'pb': i += 1; continue
        prv = [k for k in range(i - 1, -1, -1) if out[k][0] != 'note'][:1]; j = prv[0] if prv else None
        nxt = [k for k in range(i + 1, len(out)) if out[k][0] != 'note'][:1]; k = nxt[0] if nxt else None
        if j is not None and out[j][0] == 'c' and out[j][1] == '-' and j > 0 and is_letter(out[j - 1]):
            k2 = k
            if k2 is not None and out[k2][0] == 'c' and out[k2][1] == ' ': k2 = k2 + 1 if k2 + 1 < len(out) else None
            if k2 is not None and is_letter(out[k2]):
                a = j - 1
                while a > 0 and is_letter(out[a - 1]): a -= 1
                b = k2
                while b + 1 < len(out) and (is_letter(out[b + 1]) or (out[b + 1][0] == 'pb')): b += 1
                w1 = ''.join(y[1] for y in out[a:j]); w2 = ''.join(y[1] for y in out[k2:b + 1] if y[0] == 'c')
                joined, hyph = (w1 + w2).lower(), (w1 + '-' + w2).lower()
                keep = VOC[hyph] > 1 and VOC[joined] == 0   # the hyphenated form stands elsewhere in the text, the joined form nowhere
                report['hyphen at a page break kept' if keep else 'hyphen at a page break joined'].append(w1 + '-' + w2)
                seq = out[a:j] + ([out[j]] if keep else []) + [y for y in out[k2:b + 1] if y[0] == 'c']
                notes = [y for y in out[j + 1:k2] if y[0] == 'note']
                out[a:b + 1] = [x] + seq + notes
                i = a + 1; continue
        pre = out[j] if j is not None else None; post = out[k] if k is not None else None
        if pre is None or pre[0] == 'br':
            i += 1; continue
        if post is None:
            i += 1; continue
        if post[0] == 'br':
            # a break at the end of a line: it goes to the start of the next line
            del out[i]; out.insert(k - 1 + 1, x); i = k + 1; continue
        if pre[0] == 'c' and pre[1] == ' ':
            if post[0] == 'c' and post[1] == ' ': del out[k]
            i += 1; continue
        if post[0] == 'c' and post[1] == ' ':
            # "word<pb> word": the break goes after the space
            del out[i]; out.insert(k, x); i = k + 1; continue
        if pre[0] == 'c' and post[0] == 'c' and pre[1] not in "-'’(\x01" and post[1] not in ',.;:)?!’”':
            out.insert(i, ('c', ' ', pre[2])); report['space put at a page break'].append(gid); i += 2; continue
        i += 1
    return out


# ---------- units ----------
units = []; titles = dict(TITLES); sections = []
for vol in VOLS:
    groups, heads = parsed[vol]
    bytarget = collections.OrderedDict()
    for g in groups:
        if g.target is None: report['group outside the map'].append(g.text()[:60]); continue
        if not g.text().strip() and not g.notes:
            if any(x[0] == 'pb' for x in g.items): report['empty group with a page break'].append(g.target)
            continue
        bytarget.setdefault(g.target[:2], []).append(g)
    for (book, chap), gs in bytarget.items():
        tl = MAP[vol].get(next((d for d in MAP[vol] if MAP[vol][d][:2] == (book, chap)), None), (0, 0, None))[2]
        h = heads.get((book, chap), [])
        if book.startswith('C') and book not in ('Cn', 'C9A') and chap == '0':
            k = int(book[1:]); hd = h[-1] if h else ''
            titles[book] = 'Chapter %s. %s' % (ROMAN[k - 1], hd)
        if tl:
            hd = re.sub(r'—+', '—', h[-1] if h else '').strip()
            titles['%s.%s' % (book, chap)] = tl.replace('{head}', hd).rstrip('.')
        if book in SINGLE: grp = [gs]
        elif book == 'Ix': grp = [[g] for g in gs]
        else:
            grp = []; pend = []
            for g in gs:
                pend.append(g)
                if sum(len(q.text().strip()) for q in pend) >= MIN: grp.append(pend); pend = []
            if pend:
                if grp: grp[-1] += pend
                else: grp.append(pend)
        for n, gg in enumerate(grp, 1):
            if book in SINGLE: uid, para = book, '0'
            elif book == 'Ix': uid, para = 'Ix.%s' % gg[0].letter, gg[0].letter
            elif book in CHAPTERED: uid, para = '%s.%s.%d' % (book, chap, n), str(n)
            else: uid, para = '%s.%d' % (book, n), str(n)
            units.append({'id': uid, 'vol': vol, 'book': book, 'chap': chap, 'para': para, 'kind': KIND.get(book, 'section'), 'groups': gg})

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


def cut_jones(items, uid):
    """Jones's additions in a note of Kames: a closed [ … ] (innermost) is cut with the space before it. An open [ is Kames's (a stage
    direction)."""
    while True:
        cs = [k for k, x in enumerate(items) if x[0] == 'c']
        txt = ''.join(items[k][1] for k in cs)
        m = re.search(r'\s*\[[^\[\]]*\]', txt)
        if not m: return items
        report['Jones additions cut from notes'].append((uid, txt[m.start():m.end()].strip()[:80]))
        drop = set(cs[m.start():m.end()])
        items = [x for k, x in enumerate(items) if k not in drop]


def tidy_note(items):
    h = build(items)
    h = h.replace('\x01', ' / ').replace('\x02', ' ')
    h = re.sub(r'\s+', ' ', h)
    h = re.sub(r'(?:\s*/\s*)+$', '', h); h = re.sub(r'^(?:\s*/\s*)+', '', h)
    h = re.sub(r'(\s*/){2,}', ' /', h)
    h = re.sub(r'<i>\s*</i>', '', h).strip()
    h = re.sub(r'\s+([,.;:])(?=</i>|\s|$)', r'\1', h) if False else h
    return h


for u in units:
    vol = u['vol']; items = []; notes = []
    start = u['groups'][0].start; cur = start
    for i, g in enumerate(u['groups']):
        if i:
            items.append(('br',))
            if g.start and g.start != cur: items.append(('pb', g.start)); cur = g.start
        base = len(notes)
        for x in g.items:
            items.append(('note', x[1] + base) if x[0] == 'note' else x)
            if x[0] == 'pb': cur = x[1]
        notes += g.notes
    while items and (items[-1][0] in ('br', 'pb') or (items[-1][0] == 'c' and not items[-1][1].strip())):
        if items[-1][0] == 'pb': report['page break at the end of a unit, moved on'].append(u['id'])
        items.pop()
    while items and (items[0][0] in ('br', 'pb') or (items[0][0] == 'c' and not items[0][1].strip())):
        x = items.pop(0)
        if x[0] == 'pb': start = x[1]
    if start is None and u['kind'] == 'title':
        k = next(k for k, x in enumerate(items) if x[0] == 'pb'); start = items.pop(k)[1]
    # one space between words; no space at a line's ends
    out = []
    for x in items:
        if x[0] == 'c' and x[1] == ' ' and out and out[-1][0] == 'c' and out[-1][1] == ' ': continue
        if x[0] == 'br':
            while out and out[-1][0] == 'c' and out[-1][1] == ' ': out.pop()
            if [y for y in out if y[0] != 'pb'][-1:] and [y for y in out if y[0] != 'pb'][-1][0] == 'br': continue
        if x[0] == 'c' and x[1] == ' ' and out and out[-1][0] == 'br': continue
        out.append(x)
    items = fix_pb(out, u['id'])
    while items and items[-1][0] == 'pb':
        items.pop(); report['page break at the end of a unit, moved on'].append(u['id'])
        while items and items[-1][0] == 'c' and items[-1][1] == ' ': items.pop()
    while items and items[0][0] == 'pb': start = items.pop(0)[1]
    h = build(items)
    h = re.sub(r'(\x00P\x00)+', '\x00P\x00', h)
    nrecs = []
    for n in notes:
        nh = tidy_note(cut_jones(n.items, u['id']))
        nrecs.append({'mark': n.mark, 'html': nh})
    h = re.sub(r'\x00N\d+\x00', '', h)
    pages = []
    lk = LEAF[vol][LINK]

    def add(pg):
        leaf = lk.get(pg)
        pages.append({'vol': vol, 'scan': leaf + 1 if leaf is not None else 0, 'printed': pg, 'leaf': leaf if leaf is not None else 0,
                      'z': 'https://archive.org/details/%s/page/n%d/mode/1up' % (COPIES[vol][LINK], leaf if leaf is not None else 0)})
        if leaf is None: report['page without a leaf'].append((u['id'], pg))
    if start is None: report['unit without a page'].append(u['id'])
    else: add(start)

    def pbsub(m):
        add(m.group(1)); q = pages[-1]
        return '<span class="pb" data-pg="%s:%d"> p. %s </span>' % (vol, q['scan'], q['printed'])
    h = re.sub(r'\x00PB([^\x00]+)\x00', pbsub, h)
    h = h.replace('\x00P\x00', '<span class="para"></span>')
    assert '\x00' not in h and '\x01' not in h, u['id']
    for k, old, new in FIX + LINE_END:
        if k == u['id']:
            parts = [h] + [n['html'] for n in nrecs]
            where = [i for i, x in enumerate(parts) if old in x]
            assert len(where) == 1 and parts[where[0]].count(old) == 1, (k, old)
            if where[0] == 0: h = h.replace(old, new)
            else: nrecs[where[0] - 1]['html'] = nrecs[where[0] - 1]['html'].replace(old, new)
            report['slip of the XML corrected' if (k, old, new) in FIX else 'line-end compound in the form of 1762'].append((k, old, new))
    sections.append({'id': u['id'], 'book': u['book'], 'chap': u['chap'], 'para': u['para'], 'kind': u['kind'], 'html': h, 'notes': nrecs,
                     'pages': pages, 'margin': '', 'citedBy': []})

assert len(report['slip of the XML corrected']) == len(FIX), (len(report['slip of the XML corrected']), len(FIX))
assert len(report['line-end compound in the form of 1762']) == len(LINE_END)
ids = [s['id'] for s in sections]
dup = [k for k, v in collections.Counter(ids).items() if v > 1]
assert not dup, dup

# The index (one unit a letter): a page number after a volume ("i." or "ii.") links to the unit in which that page of 1785 begins
# (the first unit whose pages hold it). The numbers that follow a volume belong to it until a word; a page not in the edition
# (the preface, the dedication) is left unlinked. citedBy lists the units that link to a unit, in the order of the text.
IXVOL = {'i': 'KEC85A', 'ii': 'KEC85B'}
first_unit = {}
for x in sections:
    for q in x['pages']: first_unit.setdefault((q.get('vol'), q.get('printed')), x['id'])
TOK = re.compile(r'\b(ii|i)\.(?=\s*\d)|\d+|[^\W\d_]+')
for x in sections:
    if x['book'] != 'Ix': continue
    out = []; vol = None
    for seg in re.split(r'(<[^>]+>)', x['html']):
        if seg.startswith('<'): out.append(seg); continue
        res = []; k = 0
        for m in TOK.finditer(seg):
            if m.group(1): vol = IXVOL[m.group(1)]; continue
            if not m.group().isdigit(): vol = None; continue
            if vol is None: continue
            tgt = first_unit.get((vol, m.group()))
            if not tgt: report['index page not in the edition'].append((x['id'], vol, m.group())); continue
            res.append(seg[k:m.start()]); res.append('<a class="xr" href="#%s">%s</a>' % (tgt, m.group())); k = m.end()
            report['index page linked'].append(1)
        res.append(seg[k:]); out.append(''.join(res))
    x['html'] = ''.join(out)
report['index page linked'] = len(report['index page linked'])
cited = collections.defaultdict(list)
for x in sections:
    for t in dict.fromkeys(re.findall(r'<a class="xr" href="#([^"]+)"', x['html'] + ''.join(n['html'] for n in x['notes']))):
        cited[t].append(x['id'])
for x in sections: x['citedBy'] = cited.get(x['id'], [])
assert set(cited) <= set(ids)
os.makedirs(OUT, exist_ok=True)
json.dump({'sections': sections, 'titles': titles, 'rows': []}, open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({v: {c: {p: l for p, l in m.items()} for c, m in d.items()} for v, d in LEAF.items()}, open(os.path.join(OUT, 'leaves.json'), 'w'), indent=0)
rep = {k: v for k, v in report.items()}
for k in ('Jones notes dropped',): rep[k] = len(report[k])
json.dump(rep, open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
LN = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in sections)
print(len(sections), 'units', dict(collections.Counter(x['book'] for x in sections)), 'notes', sum(len(x['notes']) for x in sections))
print('length min/median/max', LN[0], LN[len(LN) // 2], LN[-1], 'total', sum(LN))
for k, v in rep.items():
    if k == 'heads': continue
    print(' ', k, len(v) if isinstance(v, (list, dict)) else v, (v[:10] if isinstance(v, list) else ''))
