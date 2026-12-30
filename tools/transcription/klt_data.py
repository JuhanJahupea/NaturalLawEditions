# Build the data of the Kames edition of the Historical Law-Tracts from James A. Harris's text in the Liberty Fund XML (OLL title
# 2793). Usage: python3 tools/transcription/klt_data.py <out dir>
# Reads work/kames_tracts/oll/Kames_1676.xml and the djvu OCR of the 1792 film (work/kames_tracts/ia/). Writes <out>/data.json
# (sections, titles, vars) and <out>/report.json.
# The text is Edinburgh 1792, the fourth edition (editions/kames-law-tracts-1792/provenance/PLAN.md). Kept: the title page, the
# preface, Tracts I-XIV, the Appendix (Numbers I-XI) with Kames's notes (*, †, ‡, ‖, §, ¶, **, and the longer notes (1), (2) ...).
# Left out: Harris's introduction, editorial principles, acknowledgments, his notes (arabic numbers), his additions in double square
# brackets, the glossary, the bibliography and the index.
# Harris's notes that report the readings of 1758, 1761 and 1776 make the variants layer (vars): each is placed on the 1792 words
# it quotes before its call, or, where an earlier edition adds words, at the call as an older reading. His bracketed statements
# "Note added 1776" (and the like) in Kames's notes make whole-note items.
# The 1792 page breaks are Harris's <pb ed="orig">. Each page is placed on its leaf of the ECCO film by the OCR (word pairs shared
# with the leaf), as tools/transcription/tur_data.py does. A word hyphenated across a page is joined, and the break moves after it.
import collections, html, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'kames_tracts')
OUT = sys.argv[1]
report = collections.defaultdict(list)
XML = 'Kames_1676.xml'; PRE = 'lf1676'
IA = 'bim_eighteenth-century_historical-law-tracts_kames-henry-home-lord_1792'
VOL = 'KLT92'
MIN = 300   # a paragraph under MIN characters joins the next
OLD_TITLE = 'reading of 1758 and 1761'   # the title of an older reading in the text (the variants layer's otherTitle)
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV']

# div id -> (book, chap). Books: Tit, Pref, T1-T14, App (by Number, as chapters). A div not listed goes on in the unit stream it
# stands in, and its head is text (the two bonds of Number III, the heads of Lord Lile's trial).
MAP = {'016': ('Tit', '0'), '017': ('Pref', '0'), **{'%03d' % (17 + k): ('T%d' % k, '0') for k in range(1, 15)},
       '032': ('App', '0'), '033': ('App', '1'), '034': ('App', '2'), '035': ('App', '3'), '038': ('App', '4'), '039': ('App', '5'),
       '040': ('App', '6'), '043': ('App', '7'), '044': ('App', '8'), '045': ('App', '9'), '046': ('App', '10'), '047': ('App', '11')}
TITLES = {'Tit': 'Title page', 'Pref': 'Preface', 'App': 'Appendix'}
SINGLE = {'Tit'}
KIND = {'Tit': 'title'}
UNNUM = {'Tit'}   # pages without a number: placed by the OCR
INIT = {'017': 'iii'}   # the first page of the preface, which Harris does not mark
MARKS = {'||': '‖'}   # Kames's note marks as printed
KEEP_HYPHEN = {'mother-in-law'}
# Harris's "Quotation added 1776" in a note of Kames: the added part begins here (the note's text stands in 1758, ECCO-TCP)
ADDED_FROM = {'nt159': 'We have evidence of the same practice'}   # a compound broken at a page: the hyphen stays

# Slips of the XML (provenance/PLAN.md, step 2): (unit, old, new), in the text or a note of the unit; each old string occurs once.
# Each was read in the 1792 OCR (klt_qc.py) and in 1758 (ECCO-TCP) or 1761 (OCR). Words run together, a hyphen kept from a line
# end of the source, a hyphen lost, a wrong letter.
FIX = [
    ('Pref.7', 'lieunder', 'lie under'), ('T1.1', 'Asense', 'A sense'), ('T1.6', 'dis-approbation', 'disapprobation'),
    ('T1.8', 'agreater', 'a greater'), ('T1.14', 'igitursuos', 'igitur suos'), ('T1.16', 'here-ditarii', 'hereditarii'),
    ('T1.28', 'Butearly', 'But early'), ('T1.31', 'manslaughter in particular', 'man-slaughter in particular'),
    ('T1.48', 'noproportion', 'no proportion'), ('T1.52', 'abandonedmorals', 'abandoned morals'),
    ('T1.54', 'igiturextendi', 'igitur extendi'), ('T1.55', 'beingless', 'being less'), ('T1.56', 'acrime', 'a crime'),
    ('T1.59', 'calumniandilicentia', 'calumniandi licentia'), ('T2.9', 'what ever extent', 'whatever extent'),
    ('T3.5', 'condictionemfurtivam', 'condictionem furtivam'), ('T3.5', 'domin ium', 'dominium'),
    ('T3.5', 'Deaction', 'De action'), ('T3.21', 'anti-quary', 'antiquary'), ('T3.56', 'hisdebts', 'his debts'),
    ('T4.2', 'fewernor', 'fewer nor'), ('T4.3', 'anti-chresis', 'antichresis'), ('T4.8', 'a freeman to', 'a free-man to'),
    ('T4.8', 'hismaster', 'his master'), ('T4.12', 'easiermethod', 'easier method'), ('T4.12', 'abovementioned', 'above-mentioned'),
    ('T4.25', 'annual-rent', 'annualrent'), ('T4.25', '“The said defenders', '“The saids defenders'),
    ('T4.26', 'where by matters', 'whereby matters'), ('T4.32', 'tenyears', 'ten years'), ('T5.7', 'andprovides', 'and provides'),
    ('T6.2', 'goodwill', 'good-will'), ('T6.3', 'hold justiceairs', 'hold justice-airs'),
    ('T6.3', 'regulating the justiceairs', 'regulating the justice-airs'),   # broken at a line end in 1792; "justice-airs" mid-line on the same page
    ('T6.13', 'constructed an original', 'construed an original'),
    ('T7.10', 'tomeet', 'to meet'), ('T7.10', 'stew-artry', 'stewartry'), ('T7.13', 'Englishcourt', 'English court'),
    ('T7.17', 'sea-faring', 'seafaring'), ('T7.22', 'suchscandal', 'such scandal'), ('T7.23', 'preciselimits', 'precise limits'),
    ('T7.29', 'l<i>mo,</i>', '1<i>mo,</i>'), ('T7.29', 'forefeited', 'forfeited'), ('T7.33', '5th Geo. ll.', '5th Geo. II.'),
    ('T7.39', 'acitation', 'a citation'), ('T7.41', 'ultravires', 'ultra vires'), ('T7.44', 'finding burghs', 'finding borghs'),
    ('T7.52', 'inferiorcourts', 'inferior courts'), ('T7.59', 'civilcauses', 'civil causes'), ('T7.62', 'appealbe', 'appeal be'),
    ('T8.12', 'particularlywithin', 'particularly within'), ('T9.9', 'defendant’sevidence', 'defendant’s evidence'),
    ('T9.16', 'quisquislegis', 'quisquis legis'), ('T10.8', 'ineffect', 'in effect'), ('T10.16', 'th ebeginning', 'the beginning'),
    ('T12.14', 'anyprevious', 'any previous'), ('T12.34', 'thatcame', 'that came'), ('T13.8', 'as is said, <i>res', 'as said is, <i>res'),
    ('T14.2', 'King’stenant', 'King’s tenant'), ('T14.19', 'Aberbrothock', 'Aberbrothick'),
    ('T14.22', 'abbey of Aberbrothock, there', 'abbey of Aberbrothick, there'),
    ('T14.22', 'abbey of Aberbrothock, dated', 'abbey of Aberbrothick, dated'), ('T14.22', 'intheformer', 'in the former'),
    ('App.1.1', 'takingburden', 'taking burden'), ('App.1.1', 'receavehim', 'receave him'),
    ('App.2.1', 'recuperataepraefato', 'recuperatae praefato'), ('App.2.1', 'secundapostmeridiem', 'secunda postmeridiem'),
    ('App.2.1', 'adsuaevitaenecessaria', 'ad suae vitae necessaria'),
    ('App.2.1', 'possessionemcorporalemexinde', 'possessionem corporalem exinde'),
    ('App.2.2', 'praesenspersonaliter', 'praesens personaliter'), ('App.3.1', 'Dominosempiternam', 'Domino sempiternam'),
    ('App.3.1', 'centumsolidos', 'centum solidos'), ('App.3.1', 'inhieme', 'in hieme'), ('App.4.1', 'stew-artry', 'stewartry'),
    ('App.5.1', 'occasioneguerrae', 'occasione guerrae'), ('App.5.1', 'providentiasfaciendas', 'providentias faciendas'),
    ('App.5.1', 'annogratiae', 'anno gratiae'), ('App.6.3', 'regisjurata', 'regis jurata'), ('App.7.1', 'Porter-stone', 'Porterstone'),
    ('App.7.1', 'confirmationismagnum', 'confirmationis magnum'), ('App.9.1', 'halff', 'haiff'), ('App.9.1', 're-stand', 'restand'),
    ('App.9.2', 'thirletteris', 'thir letteris'), ('App.9.2', 'themessenger', 'the messenger'),
    ('App.9.3', 'Howisonmessenger', 'Howison messenger'), ('App.9.4', 'otherthrie', 'other thrie'),
    ('App.9.5', 'orderliethairfrae', 'orderlie thairfrae'), ('App.10.1', 'eandemterram', 'eandem terram'),
    ('App.10.1', 'plenariamcontentationem', 'plenariam contentationem'), ('App.11.1', 'appretiaridebebunt', 'appretiari debebunt'),
    ('App.11.1', 'memora to', 'memorato'),
    # found by the vocabulary screen (klt_slips.py)
    ('T1.59', 'capitisdiscrimenirruerit', 'capitis discrimen irruerit'), ('T4.19', 'Whenlandcame', 'When land came'),
    ('T5.9', 'oranyother', 'or any other'), ('T5.11', 'betwixttheking’s', 'betwixt the king’s'),
    ('T5.22', 'whentheexercise', 'when the exercise'), ('T7.10', 'Kirkoudbright', 'Kirkcudbright'),
    ('T7.29', 'unpackingmanyhogsheads', 'unpacking many hogsheads'), ('T7.41', 'invertthecase', 'invert the case'),
    ('T8.2', 'sedprincipesregionum', 'sed principes regionum'), ('T8.12', 'placitadecatallis', 'placita de catallis'),
    ('T11.8', 'be token ssavage', 'betokens savage'), ('T14.3', 'nobisincancell.', 'nobis in cancell.'),
    ('App.3.1', 'utpraediciturobligo', 'ut praedicitur obligo'),
    ('App.3.1', 'contraomnesgenteswarrantizabimus', 'contra omnes gentes warrantizabimus'),
    ('App.5.1', 'dicti:Proquibusprisis', 'dicti: Pro quibus prisis'), ('App.7.1', 'debitisetconsuetis', 'debitis et consuetis'),
    ('App.9.2', 'Hendersonthecautioner', 'Henderson the cautioner'), ('App.10.1', 'tertiodiemensis', 'tertio die mensis'),
    ('App.11.1', 'conciliinostridominiscontra', 'concilii nostri dominis contra'),
    ('T8.2', 'aut insert;', 'aut infert;'),   # Caesar: "infert" in 1792 (page image, leaf 323) and 1758
    ('T8.2', 'See p. 21.', 'See p. 20.'),   # a cross-reference: the page of 1792 (Harris gives his own)
    # found by the slips readings (Claude Sonnet, then Claude Opus) and read in the 1792 film (page images); provenance/PLAN.md, step 7
    ('T1.28', 'man slayer', 'man-slayer'), ('T1.40', 'Henry 1.', 'Henry I.'), ('T1.54', 'book</i>1.', 'book</i> 1.'),
    ('T2.13', 'Glanvil, I. 10.', 'Glanvil, l. 10.'), ('T3.1', 'moveables,&amp;c.', 'moveables, &amp;c.'),
    ('T3.38', 'move able', 'moveable'), ('T4.13', 'to fell the', 'to sell the'), ('T4.24', 'Darie,', 'Durie,'),
    ('T7.40', 'notification;and', 'notification; and'), ('T7.54', 'the practices of advocating', 'the practice of advocating'),
    ('T9.3', 'court,<i>obtorto', 'court, <i>obtorto'), ('T9.16', 'animatus:caeterum', 'animatus: caeterum'),
    ('T10.3', 'Edw. l. cap. 18.', 'Edw. I. cap. 18.'), ('App.5.1', 'Regis ant ', 'Regis aut '),
    ('App.9.4', 'witnesses,&amp;c.', 'witnesses, &amp;c.'),
]
# Compounds that 1792 divides at a line end, in the form 1758 and 1761 print in mid-line where Kames did not revise the sentence
# (1758: ECCO-TCP K057665.001; 1761: the djvu OCR of historicallawtra00kame, its lines). The three others of the five stay as Harris
# prints them: "market-cross" (T7.35, note; 1758 divides it at a line end too, and prints "market-cross" in mid-line twice),
# "jury-trial" (T7.59; not in 1758, 1761 prints "jury-trial" in mid-line) and "paterfamilias" (T3.18; not in 1758, 1761 prints
# "pater-familias" in mid-line, but the Digest has "paterfamilias" and the reuse row and the gloss of the quotation stand on it).
# A screen of all the line ends of the 1792 OCR, the lines of the notes among them (kames_collate.py, compounds), found two more:
# "new-comers" (T3.11) and "land-rent" (T14.24), joined by Harris; 1758 and 1761 print both in mid-line with the hyphen, and 1792
# prints "land-rent" in mid-line in T14.21. Hyphened compounds that 1761 prints as two words ("admiral court") stay: 1792 prints
# "admiral-court" in mid-line. So does "land-rent" in T14.23, which Harris joins as "landrent": 1792 divides it at a line end,
# 1758 (ECCO-TCP) and 1761 print "land rent" in mid-line (1761 read on the page image by Claude Opus, kames_screens.py misc M9).
LINE_END = [('T6.2', 'to be withheld from', 'to be with-held from'), ('T6.6', 'of their birth-right.', 'of their birthright.'),
            ('T3.11', 'open to newcomers,', 'open to new-comers,'), ('T14.24', 'as the landrent in', 'as the land-rent in'),
            ('T14.23', 'and the landrent of', 'and the land-rent of')]
# Harris gives Kames's cross-references with the pages of his own edition. The heads of the appendix numbers take back the pages of
# 1792, read in the page images of the 1792 film (leaves 474 to 502); the note "See p. 20" of Tract VIII is in FIX.
APP_REF = {'1': ('p. 33.', 'p. 39.'), '2': ('p. 76.', 'p. 113.'), '3': ('p. 110.', 'p. 171.'), '4': ('p. 115.', 'p. 179.'),
           '5': ('p. 130.', 'p. 200.'), '6': ('p. 180.', 'p. 285.'), '7': ('p. 211.', 'p. 336.'), '8': ('p. 217.', 'p. 346.'),
           '9': ('p. 217.', 'p. 355.'), '10': ('p. 233.', 'p. 373.'), '11': ('p. 236.', 'p. 377.')}
# Slips in Harris's notes that quote the earlier editions (variant id, old, new), read in 1758 (ECCO-TCP) and 1761 (OCR).
VFIX = [('T3~2', 'Betwixt pretentions', 'Betwixt pretensions'), ('T14~2', 'values orextents', 'values or extents')]

TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)


def norm(t):
    t = unicodedata.normalize('NFC', t)
    return t.replace('\u200a', '').replace('\u2009', ' ').replace('\xa0', ' ').replace('\u2002', ' ').replace('\u2003', ' ')


def plain(x): return re.sub(r'\s+', ' ', norm(html.unescape(re.sub(r'<[^>]+>', '', x)))).strip()


class Para:
    def __init__(self, target, page):
        self.target = target; self.start = page; self.end = page; self.items = []; self.notes = []

    def text(self): return ''.join(x[1] for x in self.items if x[0] == 'c')


# ---------- Harris's variant notes ----------
VNOTE = re.compile(r'^(1758|1761|1776)\b|^“.*” added (in )?1776\.$|^Paragraph added 1776\.$', re.S)


def harris_variant(body):
    return bool(VNOTE.search(body))


def cut_brackets(inner, where):
    """Harris's additions in double square brackets inside a note of Kames: cut. Statements that a note or a quotation was added
    in a later edition are returned."""
    inner = inner.replace('&#x005B;', '[').replace('&#x005D;', ']')
    stm = []

    def cut(m):
        t = plain(m.group(1))
        report['Harris brackets cut'].append(t[:80])
        m2 = re.search(r'((?:Note|Quotation)[^.]*? added (?:in )?17(?:76|92))\.?$', t)
        if m2: stm.append(m2.group(1) + '.')
        return ''
    inner = re.sub(r'\[\[(.*?)\]\]', cut, inner, flags=re.S)
    if '[' in inner or ']' in inner: report['single brackets kept in a note'].append((where, plain(inner)[:120]))
    return inner, stm


def parse():
    s = open(os.path.join(W, 'oll', XML), encoding='utf-8').read()
    a = s.find('<div type="originalcontent"'); b = s.find('<div type="glossary"')
    x = s[a:b]
    paras = []; cur = [None]; target = [None]; page = [None]; ital = [0]; sc = [0]; divstack = []
    note = [None]; in_head = [None]; verse = [False]; histack = []; expect_head = [None]
    heads = collections.defaultdict(list); hyph = [None]
    vars_ = []   # Harris's variant notes, in order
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
        if hyph[0] is not None:
            # a word hyphenated across a page: the break goes after the word
            if not ch.isalpha():
                cur[0].items.append(('pb', hyph[0])); hyph[0] = None
                if ch == ' ': cur[0].items.append(('c', ' ', bool(ital[0]))); return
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
        m = re.match(r'<(/?)([\w:.-]+)([^>]*?)(/?)>', t, re.S)
        cl, tag, attrs = m.group(1), m.group(2), m.group(3)
        at = dict(re.findall(r'([\w:]+)\s*="([^"]*)"', attrs))
        if tag == 'pb':
            if at.get('ed') == 'orig':
                n = at['n']
                while not toks[k].startswith('</pb'): k += 1
                k += 1
                if note[0] is not None: report['page break in a note'].append(n)
                page[0] = n
                if note[0] is None and in_head[0] is None and cur[0] is not None and cur[0].text().strip():
                    its = cur[0].items
                    nxt = next((y for y in toks[k:k + 6] if not y.startswith('<')), '')
                    if its[-1][0] == 'c' and its[-1][1] == '-' and len(its) > 1 and its[-2][0] == 'c' and its[-2][1].isalpha() \
                            and nxt[:1].isalpha():
                        w0 = ''.join(y[1] for y in its[-31:-1] if y[0] == 'c').split(' ')[-1]
                        w = w0 + '-' + re.match(r'[^\W\d_]*', nxt).group()
                        hyph[0] = n
                        if w in KEEP_HYPHEN: report['hyphen kept across a page'].append((n, w))
                        else: its.pop(); report['hyphen joined across a page'].append((n, w))
                    else:
                        cur[0].items.append(('pb', n))
                elif note[0] is None and cur[0] is not None: cur[0].start = n
            continue
        if tag == 'div':
            if cl:
                if divstack: divstack.pop()
                continue
            did = at.get('id', '')[-3:] if at.get('id', '').startswith(PRE + '_div_') else None
            divstack.append(did)
            if did in MAP:
                close(); target[0] = MAP[did]; expect_head[0] = did
                if target[0][0] in UNNUM: page[0] = None
                if did in INIT: page[0] = INIT[did]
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
            lab = plain(lab.group(1)).rstrip('.') if lab else ''
            inner = re.sub(r'<label[^>]*>.*?</label>', '', inner, count=1, flags=re.S)
            if re.fullmatch(r'\d+', lab):
                bt = plain(inner)
                if harris_variant(bt):
                    vars_.append({'k': len(vars_), 'n': lab, 'book': target[0][0], 'note': at.get('id', '')[-5:], 'text': bt})
                    if cur[0] is None: para()
                    cur[0].items.append(('var', len(vars_) - 1))
                    report['Harris variant notes'].append(lab)
                else:
                    report['Harris notes dropped'].append(lab)
                continue
            lab = MARKS.get(lab, lab)
            if not re.fullmatch(r'[*†‡‖§¶]|\*\*|\(\d+\)', lab): report['note with an odd label'].append(lab)
            inner, stm = cut_brackets(inner, at.get('id', '')[-5:])
            n = {'mark': lab, 'paras': [], 'cur': None, 'added': stm, 'xml': at.get('id', '')[-5:]}
            if in_head[0] is not None: report['note in a heading'].append(lab)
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
        if tag in ('hi', 'x:small'):
            if cl:
                r = histack.pop()
                if r == 'ital': ital[0] -= 1
                elif r in ('sc', 'csc', 'small'): sc[0] -= 1
                continue
            r = 'small' if tag == 'x:small' else at.get('rend', 'other'); histack.append(r)
            if r == 'ital': ital[0] += 1
            elif r in ('sc', 'csc', 'small'): sc[0] += 1
            continue
        if tag == 'label':
            # the label of a tract or a Number: the title's first part
            body = []
            while not toks[k].startswith('</label'): body.append(toks[k]); k += 1
            k += 1
            if note[0] is None and expect_head[0]: heads[target[0]].append(plain(''.join(body)))
            continue
        if tag == 'head':
            if note[0] is not None: continue
            if not cl:
                close()
                if expect_head[0] and divstack and divstack[-1] == expect_head[0]: in_head[0] = []
                continue
            if in_head[0] is not None:
                ht = re.sub(r'\s+', ' ', ''.join(in_head[0])).strip(); in_head[0] = None
                heads[target[0]].append(ht); expect_head[0] = None
            close(); continue
        if tag == 'trailer':   # FINIS
            if not cl:
                while not toks[k].startswith('</trailer'): k += 1
                k += 1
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
        if tag in ('x:tr', 'x:caption'):
            if note[0] is None and cl and cur[0] is not None: cur[0].items.append(('br',))
            if note[0] is None and not cl and cur[0] is None: para()
            continue
        if tag == 'x:td':
            if not cl and cur[0] is not None and cur[0].text().strip():
                its = cur[0].items   # cells of a row are joined by a comma; the space that ends a cell goes
                while its and its[-1][0] == 'c' and not its[-1][1].strip(): its.pop()
                if its and its[-1][0] != 'br': emit(','); emit(' ')
            continue
        if tag in ('table-wrap', 'x:table'):
            if note[0] is None: close()
            continue
        if tag.startswith('x:'): continue
        if tag in ('p', 'item', 'closer', 'bibl', 'salute', 'dateline', 'signed', 'opener', 'cit', 'list', 'titlepage'):
            if note[0] is not None:
                if tag == 'p' and not cl and note[0]['cur'] is not None and note[0]['cur'].text().strip(): note[0]['cur'] = None
                continue
            if tag == 'p' and verse[0]: continue
            if tag == 'bibl' and divstack and False: continue
            if not cl or tag in ('p', 'item', 'closer', 'salute', 'dateline', 'signed', 'opener'): close()
            continue
        if tag in ('date', 'figure', 'resource', 'figcaption', 'quote'): continue
        report['tag'].append(tag)
    close()
    return paras, heads, vars_


paras, heads, VARS = parse()
for vid, old, new in VFIX:
    hit = [v for v in VARS if '%s~%s' % (v['book'], v['n']) == vid]
    assert len(hit) == 1 and hit[0]['text'].count(old) == 1, vid
    hit[0]['text'] = hit[0]['text'].replace(old, new); report['slip in a note of Harris corrected'].append((vid, old, new))
# Number I of the appendix (the letter of slains) was added in 1776: Harris on Kames's note to Tract I ("Note, and Appendix, added
# 1776"); the appendix of 1758 begins with the seisin (ECCO-TCP K057665.002). An item of its own, on the whole paragraph.
_p = next(p for p in paras if p.target == ('App', '1') and p.text().strip())
VARS.append({'k': len(VARS), 'n': '1', 'book': 'App', 'note': '', 'synthetic': 'number',
             'text': 'Number I, the letter of slains, was added in 1776 (Harris, on the note of Tract I that refers to it: “Note, and Appendix, '
                     'added 1776”). The appendix of 1758 begins with the copy of a seisin, Number II here.'})
_p.items.append(('var', len(VARS) - 1))

# ---------- OCR: the leaf of each 1792 page ----------
def owords(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)-\s+(\w)', r'\1\2', t)
    return re.findall(r'[a-z]+', t)


def leaves():
    x = open(os.path.join(W, 'ia', IA + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    return [owords(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p))) for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)]


def pairs(ws): return {(a, b) for a, b in zip(ws, ws[1:])}


L = leaves(); LP = [pairs(w) for w in L]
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
    # a page the film repeats (pp. 20-21): the first of the leaves that match as well
    best = min((x for x in sc_ if x[0] >= best[0] - 0.05), key=lambda x: x[1])
    if best[0] < 0.15: low.append((pg, round(best[0], 2), best[1])); continue
    leaf_of[pg] = best[1]; prev = best[1]
for i, pg in enumerate(order):
    if pg in leaf_of: continue
    a = next((leaf_of[q] + (i - j) for j, q in reversed(list(enumerate(order[:i]))) if q in leaf_of), None)
    leaf_of[pg] = a; report['pages placed between neighbours'].append((pg, a))
# Pages placed between their neighbours and read on the page image of the 1792 film by Claude Opus (kames_screens.py misc, M6):
# p. 318 has the head "318 LAW-TRACTS." and six lines, from "liberty to set forth his case in his own words;".
READ_LEAF = {'318': 335}
for pg, lf in READ_LEAF.items(): assert leaf_of[pg] == lf, (pg, leaf_of[pg])
report['pages placed between neighbours'] = [x for x in report['pages placed between neighbours'] if x[0] not in READ_LEAF]
report['pages placed between neighbours and read on the page image'] = sorted(READ_LEAF.items())
LO = min(v for v in leaf_of.values() if v is not None)
report['pages placed'] = len(leaf_of)
report['pages with a weak OCR match'] = low
report['leaf steps other than 1'] = [(a, leaf_of[a], b, leaf_of[b]) for a, b in zip(order, order[1:])
                                     if leaf_of.get(a) is not None and leaf_of.get(b) is not None and leaf_of[b] - leaf_of[a] != 1]

# ---------- units ----------
units = []; titles = dict(TITLES)
bytarget = collections.OrderedDict()
for pi, p in enumerate(paras):
    if p.target is None: report['paragraph outside the map'].append(p.text()[:60]); continue
    if not p.text().strip() and not p.notes and not any(x[0] == 'var' for x in p.items): continue
    bytarget.setdefault(p.target, []).append((pi, p))
for (book, chap), ps in bytarget.items():
    hd = heads.get((book, chap), [])
    if re.fullmatch(r'T\d+', book):
        assert hd[0] == 'TRACT %s' % ROMAN[int(book[1:])], hd
        titles[book] = 'Tract %s. %s' % (ROMAN[int(book[1:])], hd[1])
    elif book == 'App' and chap != '0':
        assert hd[0] == 'NUMBER %s' % ROMAN[int(chap)], hd
        t = hd[1]
        old_ref, new_ref = APP_REF[chap]
        assert t.count(old_ref) == 1, (chap, t)
        titles['App.%s' % chap] = 'Number %s. %s' % (ROMAN[int(chap)], t.replace(old_ref, new_ref))
        report['page reference of 1792 restored'].append(('App.' + chap, old_ref, new_ref))
    if book in SINGLE: groups = [ps]
    else:
        groups = []; pend = []
        for p in ps:
            pend.append(p)
            if sum(len(q[1].text().strip()) for q in pend) >= MIN: groups.append(pend); pend = []
        if pend:
            if groups: groups[-1] += pend
            else: groups.append(pend)
    for n, g in enumerate(groups, 1):
        uid = book if book in SINGLE else ('App.%s.%d' % (chap, n) if book == 'App' else '%s.%d' % (book, n))
        units.append({'id': uid, 'book': book, 'chap': chap, 'para': '0' if book in SINGLE else str(n), 'kind': KIND.get(book, 'section'),
                      'paras': g})

# ---------- the variant notes: their spans ----------
EDS = r'((?:1758|1761|1776)(?:(?:, | and )(?:1758|1761|1776))*)'


def lemma_of(v):
    """(kind, editions, start words, end words, other reading) of a variant note of Harris. read: the earlier editions read
    otherwise for the 1792 words quoted ("A . . . B" gives the first and last words); add: they have words that 1792 drops at the
    call; added: 1776 adds the words quoted; paragraph: 1776 adds the paragraph; continues: the earlier paragraph goes on at the
    call; note: the earlier editions have a note at the call."""
    t = v['text']
    if v.get('synthetic') == 'number': return 'paragraph', '1776', None, None, None
    m = re.match(r'^%s(?: read)?: “(.+?)” ?= ?“(.+)”$' % EDS, t, re.S)
    if m:
        lem = m.group(2); a, _, b = lem.partition(' . . . ')
        return 'read', m.group(1), a.strip(), (b or a).strip(), m.group(3)
    m = re.match(r'^%s add: “(.+)”$' % EDS, t, re.S)
    if m: return 'add', m.group(1), None, None, m.group(2)
    m = re.match(r'^“(.+?)” added (?:in )?(1776)\.$', t, re.S)
    if m:
        lem = m.group(1); a, _, b = lem.partition(' . . . ')
        return 'added', m.group(2), a.strip(), (b or a).strip(), None
    if t == 'Paragraph added 1776.': return 'paragraph', '1776', None, None, None
    m = re.match(r'^(1758(?:, 1761)?):? (?:the )?paragraph continues(?: with [^:]*)?: “(.+)”$', t, re.S)
    if m: return 'continues', m.group(1), None, None, m.group(2)
    m = re.match(r'^(1758 and 1761) add a note here: “(.+)”$', t, re.S)
    if m: return 'note', m.group(1), None, None, m.group(2)
    # "1758, 1761: “…”" without a lemma: the words the earlier editions have at the call (read against ECCO-TCP: T1~21, T1~22, T2~3)
    m = re.match(r'^%s: “([^“”]+)”' % EDS, t, re.S)
    if m and ' = ' not in t: return 'add', m.group(1), None, None, m.group(2)
    return 'other', None, None, None, None


def letters(chars):
    """The letters and digits of a string, lower case, with the index of each in the string."""
    return ''.join(c.lower() for c in chars if c.isalnum()), [i for i, c in enumerate(chars) if c.isalnum()]


for u in units:
    for pi, p in u['paras']: p.unit = u['id']
POS = {}   # var k -> (para index, item index)
for pi, p in enumerate(paras):
    for j, it in enumerate(p.items):
        if it[0] == 'var': POS[it[1]] = (pi, j)
OLDER = {}   # var k -> older reading text placed at its call
for v in VARS:
    kind, eds, a, b, other = lemma_of(v)
    v.update({'kind': 'number added' if v.get('synthetic') else kind, 'eds': eds, 'other': other})
    pi, j = POS[v['k']]; p = paras[pi]
    if kind in ('add', 'continues'):
        OLDER[v['k']] = other; v['placed'] = True; continue
    if kind in ('note', 'other'):
        v['placed'] = False; report['variant not placed'].append((v['book'], v['n'], v['text'][:80])); continue
    # the stream: the paragraphs of the same target back to 12 before the call, and the rest of the call's paragraph
    stream = []   # (para index, item index, char)
    call = None
    for qi in range(max(0, pi - 12), pi + 1):
        q = paras[qi]
        if q.target != p.target: continue
        if stream and qi != stream[-1][0]: stream.append((None, None, ' '))
        for jj, it in enumerate(q.items):
            if qi == pi and jj == j: call = len(stream)
            if it[0] == 'c': stream.append((qi, jj, it[1]))
    if call is None: call = len(stream)
    if kind == 'paragraph':
        a0 = next(i for i, c in enumerate(stream) if c[0] == pi)
        v['span'] = (a0, call)
    else:
        sf, idx = letters([c[2] for c in stream])
        cf = sum(1 for i in idx if i < call)   # letters before the call
        fa, fb = letters(a)[0], letters(b)[0]
        # the end: its last occurrence that ends at the call; then the start, the last before it
        e = st = -1
        for tb in (fb, letters(' '.join(b.split()[-2:]))[0]):
            e = next((x for x in range(cf - len(tb), -1, -1) if sf.startswith(tb, x)), -1)
            if e >= 0:
                st = e if fa == fb else sf.rfind(fa, 0, e)
                if st >= 0:
                    if tb != fb: report['lemma end found by its last two words'].append((v['book'], v['n'], b))
                    fb = tb; break
        if st < 0:
            # the lemma runs on past the call (T14~2): the start before the call, the end after it
            st = sf.rfind(fa, 0, cf); e = sf.find(fb, st + len(fa)) if st >= 0 else -1
            if st < 0 or e < 0: v['placed'] = False; report['lemma not found'].append((v['book'], v['n'], a, b)); continue
            report['lemma runs past the call'].append((v['book'], v['n'], b))
        if cf - (e + len(fb)) > 2: report['lemma ends before the call'].append((v['book'], v['n'], b, sf[e + len(fb):cf][:40]))
        v['span'] = (idx[st], idx[e + len(fb) - 1] + 1)
    sp = [c for c in stream[v['span'][0]:v['span'][1]] if c[0] is not None]
    v['placed'] = True
    us = []
    for qi, jj, ch in sp:
        it = paras[qi].items[jj]
        if paras[qi].unit not in us: us.append(paras[qi].unit)
        if len(it) > 3: report['variant spans overlap'].append((v['k'], it[3])); continue
        part = us.index(paras[qi].unit)
        paras[qi].items[jj] = it + ('V%d' % v['k'] + ('.%d' % (part + 1) if part else ''),)
    v['units'] = us
    if len(us) > 1: report['variant in two units'].append((v['book'], v['n'], us))

# ---------- render ----------
ESC = {'&': '&amp;', '<': '&lt;', '>': '&gt;'}


def vid_of(v): return '%s~%s' % (v['book'], v['n'])


def build(items):
    out = []; run = None

    def flush():
        if run:
            h = ''.join(ESC.get(c, c) for c in run[2])
            if run[0]: h = '<i>%s</i>' % h
            if run[1]:
                kk, _, part = run[1][1:].partition('.')
                h = '<span class="v73" data-v="%s%s">%s</span>' % (vid_of(VARS[int(kk)]), '.' + part if part else '', h)
            out.append(h)
    for x in items:
        if x[0] == 'c':
            key = (x[2], x[3] if len(x) > 3 else None)
            if run and (run[0], run[1]) == key: run[2].append(x[1])
            else: flush(); run = [key[0], key[1], [x[1]]]
        else:
            flush(); run = None
            if x[0] == 'pb': out.append('\x00PB%s\x00' % x[1])
            elif x[0] in ('br', 'para'): out.append('\x00P\x00')
            elif x[0] == 'note': out.append('\x00N%d\x00' % x[1])
            elif x[0] == 'var' and x[1] in OLDER:
                out.append('\x00O%d\x00' % x[1])
    flush()
    return ''.join(out)


def pb_space(items):
    """A space after a page break goes before it (the text keeps one space between the two words, before the break)."""
    out = []
    for x in items:
        if x[0] == 'c' and x[1] == ' ' and out and out[-1][0] == 'pb':
            k = len(out) - 1
            while k >= 0 and out[k][0] == 'pb': k -= 1
            if k >= 0 and out[k][0] == 'c' and out[k][1] == ' ': report['space after a page break dropped'].append(1); continue
            out.insert(k + 1, x); report['space after a page break moved before it'].append(1); continue
        out.append(x)
    return out


def unnum_leaf(u, lo, hi):
    ws = pairs(owords(' '.join(p.text() for _, p in u['paras'])))
    if not ws: return lo, 0
    return max(((len(ws & LP[c]) / len(ws), c) for c in range(lo, min(hi, len(LP)))))[::-1]


sections = []; vars_out = []
for u in units:
    items = []; notes = []; pg = u['paras'][0][1].start
    for i, (pi, p) in enumerate(u['paras']):
        if i:
            items.append(('para',))
            if p.start != u['paras'][i - 1][1].end and p.start is not None: items.append(('pb', p.start))
        base = len(notes)
        for x in p.items: items.append(('note', x[1] + base) if x[0] == 'note' else x)
        notes += p.notes
    while items and items[-1][0] == 'c' and not items[-1][1].strip(): items.pop()
    while items and items[0][0] == 'c' and not items[0][1].strip(): items.pop(0)
    items = pb_space(items)
    h = build(items)
    h = re.sub(r' *\x00P\x00 *', '\x00P\x00', h); h = re.sub(r'(\x00P\x00)+', '\x00P\x00', h)
    h = re.sub(r'  +', ' ', h)
    nrecs = []
    for n in notes:
        nitems = []
        for i, q in enumerate(n['paras']):
            if i: nitems.append(('c', ' ', False))
            nitems += q.items
        nh = re.sub(r'\s+', ' ', build(nitems)).replace('\x00P\x00', ' / ').strip()
        nh = re.sub(r'\s*<i>\s*</i>\s*', ' ', nh).strip(); nh = re.sub(r'  +', ' ', nh).replace(' .', '.').replace(' ,', ',')
        rec = {'mark': n['mark'], 'html': nh}
        if n['added']: rec['addedNote'] = n['added']; rec['xml'] = n['xml']
        nrecs.append(rec)
    # the XML has a space before many note references ("in their favour (7)."): with the mark gone, the space goes before
    # punctuation, and two spaces become one
    h, k = re.subn(r' ((?:\x00N\d+\x00)+(?:</i>|</span>)*)(?=[.,;:?!)])', r'\1', h)
    if k: report['space before a note reference dropped'].append((u['id'], k))
    h = re.sub(r'\x00N\d+\x00', '', h); h = re.sub(r'  +', ' ', h).strip()
    pages = []

    def add(tok, leaf):
        if leaf is None and re.fullmatch(r'\d+', tok):
            n = int(tok)
            leaf = leaf_of[str(n - 1)] + 1 if leaf_of.get(str(n - 1)) is not None else (leaf_of[str(n + 1)] - 1 if leaf_of.get(str(n + 1)) is not None else None)
        pages.append({'vol': VOL, 'scan': leaf + 1 if leaf is not None else 0, 'printed': tok, 'leaf': leaf if leaf is not None else 0,
                      'z': 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA, leaf if leaf is not None else 0), 'tok': tok})
    if u['book'] in UNNUM:
        lf, scr = unnum_leaf(u, 0, LO)
        if scr < 0.2: report['unnumbered unit with a weak OCR match'].append((u['id'], round(scr, 2), lf))
        add('[%d]' % (lf + 1), lf)
    else:
        if pg is None: report['unit without a page'].append(u['id']); add('', None)
        else: add(pg, leaf_of.get(pg))

    def pbsub(m):
        add(m.group(1), leaf_of.get(m.group(1))); q = pages[-1]
        return '<span class="pb" data-pg="%s:%d"> p. %s </span>' % (VOL, q['scan'], q['printed'])
    h = re.sub(r'\x00PB([^\x00]+)\x00', pbsub, h)
    h = re.sub(r'\x00O(\d+)\x00', lambda m: '<span class="d58" data-v="%s" title="%s">%s</span>' % (
        vid_of(VARS[int(m.group(1))]), OLD_TITLE, ''.join(ESC.get(c, c) for c in ' ' + OLDER[int(m.group(1))])), h)
    h = h.replace('\x00P\x00', '<span class="para"></span>')
    h = re.sub(r'\s*(<span class="para"></span>)\s*', r'\1', h)
    h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)(<span class="para"></span>)', r'\2\1', h).strip()
    h = re.sub(r'^(<span class="para"></span>)+', '', h); h = re.sub(r'(<span class="para"></span>)+$', '', h)
    # two runs of one variant side by side (the viewer joins them): one span
    h, nj = re.subn(r'(<span class="v73" data-v="([^"]+)">[^<]*)</span><span class="v73" data-v="\2">(?=[^<])', r'\1', h)
    if nj: report['variant runs joined'].append(u['id'])
    m_end = re.search(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*$', h)
    if m_end: h = h[:m_end.start()]; pages.pop(); report['page break at the end of a unit, moved on'].append(u['id'])
    seen = set(); pages[:] = [q for q in pages if not (q['tok'] in seen or seen.add(q['tok']))]
    for q in pages: del q['tok']
    for q in pages:
        if q['printed'] and not q['scan']: report['page without a leaf'].append((u['id'], q['printed']))
    for kk, old, new in FIX + LINE_END:
        if kk == u['id']:
            parts = [h] + [n['html'] for n in nrecs]
            where = [i for i, x in enumerate(parts) if old in x]
            assert len(where) == 1 and parts[where[0]].count(old) == 1, (kk, old)
            if where[0] == 0: h = h.replace(old, new)
            else: nrecs[where[0] - 1]['html'] = nrecs[where[0] - 1]['html'].replace(old, new)
            report['slip of the XML corrected' if (kk, old, new) in FIX else 'line-end compound in the form of 1758 and 1761'].append((kk, old, new))
    sections.append({'id': u['id'], 'book': u['book'], 'chap': u['chap'], 'para': u['para'], 'kind': u['kind'], 'html': h, 'notes': nrecs,
                     'pages': pages, 'margin': '', 'citedBy': []})
    for pi, p in u['paras']:
        for it in p.items:
            if it[0] == 'var': VARS[it[1]]['unit'] = u['id']

assert len(report['slip of the XML corrected']) == len(FIX) and len(report['line-end compound in the form of 1758 and 1761']) == len(LINE_END)
ids = [s['id'] for s in sections]
dup = [k for k, v in collections.Counter(ids).items() if v > 1]
assert not dup, dup
# the variants: Harris's notes, and his statements that a note of Kames was added
for v in VARS:
    us = v.get('units') or [v['unit']]
    for i, uu in enumerate(us):
        rec = {'id': vid_of(v) + ('.%d' % (i + 1) if i else ''), 'unit': uu, 'n': v['n'], 'kind': v['kind'], 'eds': v['eds'], 'note': v['text'],
               'placed': v['placed']}
        if i: rec['continued'] = True
        if v['other']: rec['other'] = v['other']
        vars_out.append(rec)
for s in sections:
    for ni, n in enumerate(s['notes']):
        if n.get('addedNote'):
            vid = '%s~%s' % (s['book'] if s['book'] != 'App' else 'App', n.pop('xml'))
            st = n.pop('addedNote')
            wrap = lambda h: ''.join('<span class="v73" data-v="%s">%s</span>' % (vid, x) for x in re.split(r'(<i>.*?</i>)', h) if x)
            rec = {'id': vid, 'unit': s['id'], 'n': '', 'kind': 'note added', 'eds': re.search(r'17\d\d', st[0]).group(), 'note': ' '.join(st), 'placed': True}
            frm = ADDED_FROM.get(vid.split('~')[1])
            if frm:
                # a quotation added at the end of the note
                i = n['html'].index(frm); n['html'] = n['html'][:i] + wrap(n['html'][i:]); rec['kind'] = 'quotation added'
            else:
                n['added'] = True; n['html'] = wrap(n['html']); rec['wholeNote'] = ni   # the whole note is the variant's span
            vars_out.append(rec)
data = {'sections': sections, 'titles': titles, 'rows': [], 'vars': vars_out}
os.makedirs(OUT, exist_ok=True)
json.dump(data, open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rep = {k: v for k, v in report.items()}
for k in ('Harris notes dropped', 'Harris variant notes', 'Harris brackets cut', 'space after a page break dropped', 'space after a page break moved before it'): rep[k] = len(report[k])
json.dump(rep, open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
LN = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in sections)
print(len(sections), 'units', dict(collections.Counter(x['book'] for x in sections)), 'notes', sum(len(x['notes']) for x in sections),
      'variants', len(vars_out), dict(collections.Counter(v['kind'] for v in vars_out)))
print('length min/median/max', LN[0], LN[len(LN) // 2], LN[-1])
for k, v in rep.items():
    print(' ', k, len(v) if isinstance(v, (list, dict)) else v, (v[:10] if isinstance(v, list) else ''))
