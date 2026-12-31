# Build the data of the Turnbull Observations edition from Moore's text in the Liberty Fund XML (OLL title 892).
# Usage: python3 tools/transcription/tob_data.py <out dir>
# Reads work/turnbull_obs/oll/Turnbull_0478.xml and the djvu OCR of the ECCO film of London 1742 in work/turnbull_obs/ia/.
# Writes <out>/data.json (sections, titles) and <out>/report.json.
# The text is London 1742 (editions/turnbull-observations-1742/provenance/PLAN.md). Kept: the title page, the dedication, the
# contents, the three half-titles, the introduction (with the letter it quotes), Parts I and II (Plutarchus Plasmatias to Fundanus,
# with the conversations), Part III (the Essay, chapters I-V) and the conclusion on travelling, with Turnbull's footnotes. Moore
# numbers all the footnotes 1, 2, ... in each part; his own notes are in square brackets and are left out, and so are his bracketed
# translations and identifications inside Turnbull's notes. Turnbull's notes take the print's marks: *, † on each page of 1742.
# Left out: Moore's introduction, editorial note, acknowledgments, notes and index; the publisher's list of books and the errata
# leaf of 1742 (the errata are taken into the text, as Moore takes them in). The XML has the Liberty Fund pages only: the 1742
# page breaks are placed by the OCR of the ECCO film (place()). The contents' page numbers in the XML are Liberty Fund's: the 1742
# numbers are read from the film (CN_PAGES).
import collections, difflib, html, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'turnbull_obs')
OUT = sys.argv[1]
report = collections.defaultdict(list)
VOL = 'TOB42'; XML = 'Turnbull_0478.xml'; PRE = 'lf0478'
IA = 'bim_eighteenth-century_observations-upon-libera_turnbull-george_1742'
MIN = 300   # a paragraph under MIN characters joins the next
VREF = r'(HOR|JUV|PERS|VIRG|EP|ART|TIBUL|LUCAN|SAT|OD)\b\.?'   # the reference under a verse quotation: the poet, in capitals

# div id -> (book, chap, title). Heads of listed divs are titles, but for the title page and the half-titles, where they are text.
MAP = {'008': ('Tit', '0', None), '010': ('Ded', '0', None), '011': ('Cn', '0', None),
       '012': ('HT1', '0', None), '013': ('Int', '0', None), '015': ('P1', '0', None),
       '020': ('HT2', '0', None), '021': ('P2', '0', None),
       '026': ('HT3', '0', None), '027': ('P3', '1', None), '028': ('P3', '2', None), '029': ('P3', '3', None),
       '030': ('P3', '4', None), '031': ('P3', '5', None), '033': ('Concl', '0', None)}
TITLES = {'Tit': 'Title page', 'Ded': 'Dedication to Thomas, Bishop of Derry', 'Cn': 'The Contents',
          'HT1': 'Part I, half-title', 'Int': 'Introduction', 'P1': 'Part I. Plutarchus Plasmatias to his friend Fundanus, concerning Education',
          'HT2': 'Part II, half-title', 'P2': 'Part II. Plutarchus Plasmatias to his friend Fundanus, concerning Liberal Education',
          'HT3': 'Part III, half-title', 'P3': 'Part III. An Essay on Liberal Education',
          'Concl': 'Conclusion. Concerning Travelling'}
SINGLE = {'Tit', 'HT1', 'HT2', 'HT3'}
TEXTHEAD = {'Tit', 'HT1', 'HT2', 'HT3'}
KIND = {'Tit': 'title', 'HT1': 'title', 'HT2': 'title', 'HT3': 'title', 'Cn': 'contents'}
BODY = {'Int', 'P1', 'P2', 'P3', 'Concl'}   # pp. 1-464
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V']

# the leaves of the film: leaf -> printed page. Leaf 0 the title, 2-5 the dedication (iii-vi), 6-24 the contents (vii-xxv),
# 25 the errata, 26-27 Millar's list of books, 28 the half-title of Part I, 30-109 pp. 1-80, 110 the half-title of Part II,
# 112-202 pp. 81-171, 204 the half-title of Part III (p. 173), 206-495 pp. 175-464.
def roman(n):
    out = ''
    for v, s in ((10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')):
        while n >= v: out += s; n -= v
    return out


PRINTED = {0: '[1]', 28: '[29]', 110: '[111]', 204: '[173]'}
for k in range(2, 25): PRINTED[k] = roman(k + 1) if k not in (2, 6) else '[%s]' % roman(k + 1)
for k in range(30, 110): PRINTED[k] = str(k - 29)
for k in range(112, 496):
    if k not in (203, 204, 205): PRINTED[k] = str(k - 31)
STREAMS = [('Ded', 2, 5), ('Cn', 6, 24), ('body', 30, 495)]
SKIP = {110, 111, 203, 204, 205}   # half-titles and blank pages inside the body's leaves

# The contents' page numbers of 1742, in order, read from the film (leaves 6-25); the XML gives Liberty Fund's pages.
# (None: 1742 gives no page; Moore adds one.) Read on leaves 6-25 of the film.
CN_PAGES = [10, 20, 22, 25, 31, 35, 48, 53, 55, 70, 75, 80, 97, 99, 122, 124, 126, 133, 144, 158, 160, None, 180, 184, 186, 193, 196, 199, 201, 207, 209, 210, 215, 218, 229, 233, 235, 239, 242, 252, None, 260, 262, 266, 295, 298, 300, 304, 315, 318, 321, 333, 342, 346, 348, 352, 356, 359, 368, 371, 378, 384, 389, 391, 394, 396, 398, 400, 405, 409, 410, 415, 419, 422, 424, 425, 432, 439, 443, 449, 452, 456, 458, 460, None]
# Page starts read on the film where the OCR does not show them (leaf: the first words of the page, folded as fold() does;
# with -1, the page starts one word before them, a word divided over the pages).
START = {3: 'have here laid together upon thif fubject', 4: 'moral culture of young mindf', 7: 'argumentf againft corporal punifhmentf', 8: 'and thingf fubject and thingf not fubject', 9: 'world how men are furnifhed by nature', 10: 'part iii an effay on liberal education', 11: 'from the one to the other if natural and eafy', 12: 'underftandingf difcipline our affectionf', 13: 'pronounced vain philofophy', 14: 'inftruction by previouf moral culture', 15: 'for learning ufeful real knowledge', 16: 'and itf happy effectf when he went to travel', 17: 'how mafterf ought to proceed in teaching', 18: 'virtuef all the ruling paffionf', 19: 'examining into the evidence of particular factf', 20: 'it to obferve how men are made', 21: 'different geniuf', 22: 'and to reafon firft and chiefly', 23: 'ought to be tried and of the falfe tafte', 24: 'fadly degenerated it revived',
         34: 'that which they are obliged to forget', 36: 'only fon to purchafe', 38: 'i need not advife you',
         42: 'foc you miftake the matter much', 46: 'friend either wifdom and virtue', 47: 'of many ladf one againft another',
         55: 'foc another time i fhall be glad', 56: 'thing but i think one may', 58: 'of the whipping and not the pain',
         65: 'what regard to the lawf and magiftratef', 74: 'are not both picturef of the fupreme',
         75: 'writing or painting can be made', 76: 'itfelf makef fomething perfectly',
         86: ('of good impreffionf when due care', -1), 90: 'particular cafe the rule we have',
         98: 'for turning children towardf', 121: 'knowledge or virtue i e moral', 135: 'to be found or where it if',
         154: 'and how if thif leffon to be inculcated', 155: 'acting a right part in every',
         156: 'mind hath been often agreeably moved', 158: 'comprehend it and fo on with',
         159: 'are regarded and that their defire', 160: 'been faid addf that af children',
         162: 'high pleafure in obferving nature', 170: 'improperly be compared with thofe',
         172: 'acquainted with thif meafure', 175: 'thing we had to mind and therefore', 178: 'fpite of all the refiftance',
         202: 'try and judge of all civil', 207: 'acknowledged to mean proper care',
         214: 'what the natural confequence of fuch wife care', 216: 'fufficiently qualified for directing',
         222: 'univerfal good and enablef uf', 230: 'neceffity in order to happineff in order',
         240: 'befidef thif one fcience', 242: 'to prevent good fenfe if to fet up',
         243: ('to have itf increafe and decreafe', -1), 244: 'the fame muft happen in refpect',
         245: 'dief bene ex praeceptif tuif', 246: 'which complex if i have a right idea',
         248: 'requiref much culture in order', 251: 'fomewhat they are only our own', 252: 'fhew that tif not the diflike',
         266: 'grain he fowf if he hath', 285: 'tolerable are now employed', 286: 'properly corrected in their youth',
         288: 'part of whofe bufineff in the world', 308: 'feafon for breaking hardneff',
         316: 'fruitleff becaufe the youngeft children', 334: 'which they were received into the claff',
         340: 'man on account of hif learning', 342: 'exercife in oratory chiefly', 346: 'to fee artf and eloquence',
         348: 'fatiguing but the trouble', 349: 'af they tie up to the rulef', 350: 'dutief of active life were it',
         352: 'favage and ferociouf', 357: 'reafon take occafionf to incite', 361: 'be entertained with nor that we',
         362: 'that he naturally fallf into the decency', 368: 'folely a magiftrate',
         372: 'temperament or moderation that ought', 380: 'only be underftood or unfolded',
         382: 'and moral world nothing can be done', 384: 'if taken of the ufef and endf', 386: 'muft be truly a good one',
         389: 'taking off all the difficultief', 401: 'apprehended af conformity to the character',
         407: 'exalted qualitief which by the', 408: 'conqueftf we find by hiftory', 415: 'and it can never be more',
         416: 'not only for private life', 417: 'by confequence proportionably to the difadvantage',
         422: 'cafuiftf without the power', 423: 'af abfurd to think of executing', 424: 'plorare ergo jubet',
         426: 'of attending to what may properly', 430: 'be faid to be well inftructed',
         448: 'being fufficient at leaft to direct', 467: 'the truthf poetical imitationf ought',
         470: 'and fhew how a people may', 478: 'profoundly knowing but if he be', 480: 'exalted to that fuperior pitch',
         481: 'balance and regular courfe of thingf', 484: 'proper to the fubject and defign',
         485: 'who aye pretending love of fcience', 486: 'that here i fung waf force',
         488: 'polite artf according to the hiftory', 490: 'and architecture nothing if admired',
         494: 'intended to give uf the character of a wife'}
# Slips of the XML: (unit, old, new), restored from the print.
# the notes: (unit, note index, old, new)
NFIX = [
    # 1742 prints "τα εφ ημιν and τα ȣκ, &c."; the XML has "πα ουκ" and puts the "&c." inside Moore's bracket, which is left out
    ('P2.6', 1, 'and πα ουκ the foundation', 'and τα ουκ, &amp;c. the foundation'),
    # Part C: 1742 "under the title of Theages"
    ('P2.79', 0, 'title of The ages:', 'title of Theages:'),
]
FIX = [
    # the title page and the half-titles as 1742 prints them: Moore runs lines together, prints 'Part I' for 'PART FIRST.',
    # and sets the authors of the mottoes after a dash
    ('Tit', 'OBSERVATIONS UPON <i>Liberal Education,</i>In all its Branches<span class="para"></span>containing<span class="para"></span>',
     'OBSERVATIONS<span class="para"></span>UPON<span class="para"></span><i>Liberal Education,</i><span class="para"></span>In all its BRANCHES:<span class="para"></span>CONTAINING<span class="para"></span>'),
    ('Tit', '<i>By George Turnbull, LL. D.</i>',
     'By <i>GEORGE TURNBULL</i>, LL. D.'),
    ('Tit', 'Prince of Wales.',
     'Prince of WALES.'),
    ('Tit', '<i>Gratum est, quod patriae civem, populoque dedisti, Si facis, ut patriae sit idoneus, utilis agris,Utilis &amp; bellorum &amp; pacis rebus agendis.Plurimum enim intererit, quibus artibus, &amp; quibus hunc tu, Moribus instituas.</i>——JUVENAL Sat. 14.',
     '<i>Gratum est, quod patriae civem, populoque dedisti,</i><span class="para"></span><i>Si facis, ut patriae sit idoneus, utilis agris,</i><span class="para"></span><i>Utilis &amp; bellorum &amp; pacis rebus agendis.</i><span class="para"></span><i>Plurimum enim intererit, quibus artibus, &amp; quibus hunc tu,</i><span class="para"></span><i>Moribus instituas.</i> —— JUVENAL Sat. 14.'),
    ('Tit', 'Printed for A. Millar,',
     'Printed for A. MILLAR,'),
    ('HT1', 'PART I<span class="para"></span>Plutarchus Plasmatias:<span class="para"></span>being a recital of conversations,in which<span class="para"></span>',
     'PART FIRST.<span class="para"></span><i>Plutarchus Plasmatias:</i><span class="para"></span>BEING A RECITAL of CONVERSATIONS,<span class="para"></span>IN WHICH<span class="para"></span>'),
    ('HT1', '<span class="para"></span>—JUVENAL',
     '<span class="para"></span>JUVENAL.'),
    ('HT2', 'PART II<span class="para"></span>Plutarchus Plasmatias:<span class="para"></span>being a recital of conversations, in which<span class="para"></span>',
     'PART SECOND.<span class="para"></span><i>Plutarchus Plasmatias:</i><span class="para"></span>BEING A RECITAL of CONVERSATIONS,<span class="para"></span>IN WHICH<span class="para"></span>'),
    ('HT2', '<i>Discite o miseri, &amp; caussas cognoscite rerum, Quid sumus, &amp; quidnam victuri gignimur; ordo Quis datus; ——— ——— ———</i>',
     '<i>Discite o miseri, &amp; caussas cognoscite rerum,</i><span class="para"></span><i>Quid sumus, &amp; quidnam victuri gignimur; ordo</i><span class="para"></span><i>Quis datus;</i> ——— ——— ———'),
    ('HT2', '<span class="para"></span>—PERSIUS',
     '<span class="para"></span>PERSIUS.'),
    ('HT3', 'PART III<span class="para"></span>An Essay on Liberal Education<span class="para"></span>in which<span class="para"></span>',
     'PART THIRD.<span class="para"></span>AN ESSAY ON LIBERAL EDUCATION:<span class="para"></span>IN WHICH<span class="para"></span>'),
    ('HT3', 'Belles- lettres',
     'Belles-lettres'),
    ('HT3', '<i>Doctrina sed vim promovet insitam Rectique cultus pectora roborant.</i><span class="para"></span>—HOR.',
     '<i>Doctrina sed vim promovet insitam</i><span class="para"></span><i>Rectique cultus pectora roborant.</i> HOR.'),
    # Moore's supplied letters; 1742 reads 'country speech'
    ('P3.3.1', 'country[’s] speech', 'country speech'),
    # a reading of the print changed by Moore: 'run' (past tense) where he prints 'runs'
    ('P3.3.26', 'Cicero, in fine, runs through', 'Cicero, in fine, run through'),
    # words split by a space in the XML (two at a Liberty Fund page break): the print has them whole
    ('P3.3.11', 'the dan gers', 'the dangers'),
    ('P3.3.26', 'a com petent share', 'a competent share'),
    ('P3.5.30', 'philoso phy', 'philosophy'),
    # Part C: the slips the two readings proposed (work/turnbull_obs/slips/out_NN.json, out2_NN.json) that the film confirms,
    # each read on tools/transcription/tob_slipcheck.py's contact sheets. Compounds the XML splits after the hyphen; 1742 prints
    # them with the hyphen, in the line or at its end ("school-boy" and "self-" compounds stand whole elsewhere in the book)
    ('P1.10', 'play- fellows', 'play-fellows'),
    ('P1.41', 'self- denial', 'self-denial'),
    ('P1.43', 'self- command', 'self-command'),
    ('P1.64', 'school- boys', 'school-boys'),
    ('P1.98', 'love- potions', 'love-potions'),
    ('P3.2.11', 'belles- lettres', 'belles-lettres'),
    ('P3.2.23', 'self- approving', 'self-approving'),
    ('P3.2.23', 'self- preservation', 'self-preservation'),
    ('P3.2.30', 'hanging- sleeves', 'hanging-sleeves'),
    ('P3.3.12', 'tale- bearing', 'tale-bearing'),
    ('P3.3.13', 'well- bred', 'well-bred'),
    ('P3.3.20', 'such- like', 'such-like'),
    ('P3.4.2', 'soul- rouzing', 'soul-rouzing'),
    ('P3.4.5', 'all- perfect', 'all-perfect'),
    ('P3.4.11', 'co- exist', 'co-exist'),
    # words split or misread in the XML
    ('P3.3.34', 'shame facedness', 'shamefacedness'),
    ('P3.4.7', 'benign est', 'benignest'),
    ('P3.5.13', 'Barmannus', 'Burmannus'),
    ('P3.1.11', 'Scetani', 'Sectani'),   # 1742 "Sectani", with the ct ligature
    ('P3.5.19', '<span class="para"></span>n some fair body', '<span class="para"></span>In some fair body'),
    # 1742 "the τα ȣκ εφ ημιν with respect to them"; the XML drops "ουκ"
    ('P2.6', 'and the τα εφ ημιν with respect to them', 'and the τα ουκ εφ ημιν with respect to them'),
    # 1742 "and enjoined the same tasks"
    ('P3.4.26', 'and enjoined in the same tasks', 'and enjoined the same tasks'),
    # the heads of the contents as 1742 prints them
    ('Cn.1', 'Introduction<span class="para"></span>',
     'INTRODUCTION.<span class="para"></span>'),
    ('Cn.2', 'PART I<span class="para"></span>',
     'PART I.<span class="para"></span>'),
    ('Cn.3', 'PART II<span class="para"></span>',
     'PART II.<span class="para"></span>'),
    ('Cn.4', 'PART III<span class="para"></span>An Essay on Liberal Education',
     'PART III.<span class="para"></span>An ESSAY on LIBERAL EDUCATION.'),
    ('Cn.5', 'Chapter I<span class="para"></span>',
     'CHAP. I.<span class="para"></span>'),
    ('Cn.6', 'Chapter II<span class="para"></span>',
     'CHAP. II.<span class="para"></span>'),
    ('Cn.7', 'Chapter III<span class="para"></span>',
     'CHAP. III.<span class="para"></span>'),
    ('Cn.8', 'Chapter IV<span class="para"></span>',
     'CHAP. IV.<span class="para"></span>'),
    ('Cn.9', 'Chapter V<span class="para"></span>',
     'CHAP. V.<span class="para"></span>'),
    ('Cn.10', 'Conclusion<span class="para"></span>',
     'CONCLUSION.<span class="para"></span>'),
]

# Moore's quotation marks (TRIAGE J13, 2026-12-31): each “ and ” of his text was read on the film (tools/transcription/tob_quotes.py);
# the verdicts are in editions/turnbull-observations-1742/provenance/quotes.json. The marks 1742 does not print ("Moore") are
# dropped, as his other changes are (FIX). A single mark that 1742 prints double ("double") is set double. Marks not settled stay.
MOORE_QM = collections.defaultdict(list)
_qp = os.path.join(ROOT, 'editions', 'turnbull-observations-1742', 'provenance', 'quotes.json')
if os.path.exists(_qp):
    for _q in json.load(open(_qp, encoding='utf-8'))['marks']:
        if _q['verdict'] in ('Moore', 'double'): MOORE_QM[_q['unit']].append(_q)

TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)


def norm(t):
    t = t.replace('\u0315', '’')   # the XML's elision mark in Greek
    t = unicodedata.normalize('NFC', t)
    return t.replace('\u200a', '').replace('\u2009', ' ').replace('\xa0', ' ').replace('\u2002', ' ').replace('\u2003', ' ')


class Para:
    def __init__(self, target):
        self.target = target; self.start = None; self.end = None; self.items = []; self.notes = []; self.cnhead = False

    def text(self): return ''.join(x[1] for x in self.items if x[0] == 'c')


def parse():
    s = open(os.path.join(W, 'oll', XML), encoding='utf-8').read()
    a = s.find('<div type="originalcontent"'); b = s.find('<index ')
    x = s[a:b]
    x = re.sub(r'<div-meta\b.*?</div-meta>', '', x, flags=re.S)
    paras = []; cur = [None]; target = [None]; ital = [0]; sc = [0]; divstack = []
    note = [None]; in_head = [None]; verse = [False]; histack = []; heads_seen = collections.Counter()
    speaker = [None]; in_opener = [False]; argument = [None]; label = [None]; lab_sc = [False]
    toks = TOK.findall(x); k = 0; lfwait = []

    def para():
        if note[0] is not None:
            p = Para(None); note[0]['paras'].append(p); return p
        p = Para(target[0]); paras.append(p); cur[0] = p
        while lfwait: p.items.append(('lf', lfwait.pop(0)))
        if speaker[0]:
            for ch in speaker[0] + ' ': p.items.append(('c', ch, False))
            speaker[0] = None
        return p

    def close():
        if note[0] is not None: note[0]['cur'] = None; return
        cur[0] = None

    def emit(ch):
        if note[0] is not None:
            n = note[0]
            if ch == '[': n['depth'] += 1; n['cutbuf'].append(''); return
            if ch == ']' and n['depth']:
                n['depth'] -= 1; report['Moore brackets cut from Turnbull notes'].append(n['cutbuf'][-1][:80]); return
            if n['depth']: n['cutbuf'][-1] += ch; return
            p = n['cur'] or para(); n['cur'] = p
            p.items.append(('c', ch, bool(ital[0]))); return
        if argument[0] is not None: argument[0].append(ch); return
        if label[0] is not None: label[0].append(ch); return
        if in_head[0] is not None: in_head[0].append(ch); return
        if cur[0] is None:
            if not ch.strip(): return
            para()
        cur[0].items.append(('c', ch, bool(ital[0])))

    while k < len(toks):
        t = toks[k]; k += 1
        if t == '<!--endnote-->':
            ital[0], sc[0] = note[0]['saved']; note[0] = None; continue
        if t.startswith('<?page'):
            # a Liberty Fund page that starts inside a note: marked at the note's call
            if cur[0] is not None and target[0] and target[0][0] in BODY: cur[0].items.append(('lf', re.search(r'\d+', t).group()))
            continue
        if t.startswith('<!--') or t.startswith('<?'): continue
        if not t.startswith('<'):
            txt = norm(html.unescape(t)).replace('\n', ' ')
            if sc[0]: txt = txt.upper()
            for ch in txt: emit(ch)
            continue
        m = re.match(r'<(/?)(\w+)([^>]*?)(/?)>', t, re.S)
        cl, tag, attrs = m.group(1), m.group(2), m.group(3)
        at = dict(re.findall(r'(\w+)\s*="([^"]*)"', attrs))
        if tag == 'CharCode': continue
        if tag == 'pb':
            # Liberty Fund's pages: kept as a mark for the check of the contents' page numbers, not rendered
            if note[0] is None and cur[0] is not None and target[0] and target[0][0] in BODY: cur[0].items.append(('lf', at['n']))
            elif note[0] is None and target[0] and target[0][0] in BODY: lfwait.append(at['n'])
            continue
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
            lab = re.search(r'<label[^>]*>(.*?)</label>', inner, re.S)
            lab = html.unescape(re.sub(r'<[^>]+>', '', lab.group(1))).strip().rstrip('.') if lab else ''
            inner = re.sub(r'<label[^>]*>.*?</label>', '', inner, count=1, flags=re.S)
            plain = re.sub(r'\s+', ' ', norm(html.unescape(re.sub(r'<[^>]+>', '', inner)))).strip()
            if plain.startswith('['):
                report['Moore notes dropped'].append(plain[:70]); continue
            if in_head[0] is not None or argument[0] is not None or label[0] is not None:
                report['Turnbull note in a head'].append(plain[:70])
            n = {'mark': '*', 'paras': [], 'cur': None, 'depth': 0, 'cutbuf': [], 'moore': lab}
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
        if tag == 'speaker':
            if not cl:
                close(); label[0] = []; lab_sc[0] = at.get('rend') in ('sc', 'csc')
                if lab_sc[0]: sc[0] += 1
            else:
                if lab_sc[0]: sc[0] -= 1; lab_sc[0] = False
                speaker[0] = re.sub(r'\s+', ' ', ''.join(label[0])).strip(); label[0] = None
                report['speakers'].append(speaker[0])
            continue
        if tag == 'label':
            if note[0] is not None: continue
            book = target[0][0] if target[0] else None
            if not cl:
                label[0] = []; lab_sc[0] = at.get('rend') in ('sc', 'csc')
                if lab_sc[0]: sc[0] += 1
                continue
            lt = re.sub(r'\s+', ' ', ''.join(label[0])).strip(); label[0] = None
            if lab_sc[0]: sc[0] -= 1; lab_sc[0] = False
            if book == 'Cn':
                close(); p = para(); p.cnhead = True
                for ch in lt: p.items.append(('c', ch, False))
                close()
            elif book in TEXTHEAD:
                close(); p = para()
                for ch in lt: p.items.append(('c', ch, False))
                close()
            else: report['labels dropped'].append(lt)
            continue
        if tag == 'head':
            if note[0] is not None: continue
            book = target[0][0] if target[0] else None
            if not cl:
                close()
                listed = divstack and divstack[-1] in MAP
                heads_seen[divstack[-1] if divstack else None] += 1
                if listed and not (book in TEXTHEAD or (book == 'Cn' and heads_seen[divstack[-1]] > 1)): in_head[0] = []
                continue
            if in_head[0] is not None:
                ht = re.sub(r'\s+', ' ', ''.join(in_head[0])).strip(); in_head[0] = None
                report['heads (titles)'].append('%s.%s: %s' % (target[0][0], target[0][1], ht))
            else:
                report['heads in the text'].append(cur[0].text().strip() if cur[0] else '')
            close(); continue
        if tag == 'subhead':
            if in_head[0] is not None: in_head[0].append(' ')
            elif note[0] is None and cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('br',))
            continue
        if tag == 'opener':
            in_opener[0] = not cl
            if not cl and target[0] and target[0][0] == 'P3' and note[0] is None:
                # the argument of a chapter of Part III: its title
                close(); argument[0] = []
            elif cl and argument[0] is not None:
                at_ = re.sub(r'\s+', ' ', ''.join(argument[0])).strip(); argument[0] = None
                TITLES['P3.%s' % target[0][1]] = 'Chapter %s. %s' % (ROMAN[int(target[0][1])], at_)
            if note[0] is None: close()
            continue
        if tag == 'br':
            if in_head[0] is not None: in_head[0].append(' ')
            elif note[0] is None and cur[0] is not None: cur[0].items.append(('br',))
            continue
        if tag == 'l':
            if cl: continue
            if note[0] is not None:
                if note[0]['cur'] is not None and note[0]['cur'].text().strip(): note[0]['cur'].items.append(('c', ' ', False))
                continue
            if verse[0] and cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('br',))
            else: close()
            verse[0] = True; continue
        if tag == 'lg':
            if note[0] is None: close()
            verse[0] = not cl; continue
        if tag in ('p', 'item', 'closer', 'bibl', 'trailer', 'salute', 'dateline', 'signed', 'epigraph', 'cit', 'list', 'byline', 'sp'):
            if note[0] is not None:
                if tag in ('p', 'bibl') and not cl and note[0]['cur'] is not None and note[0]['cur'].text().strip():
                    note[0]['cur'].items.append(('c', ' ', False))
                continue
            if argument[0] is not None: continue
            if tag == 'p' and verse[0]: continue
            if not cl or tag in ('p', 'item', 'closer', 'bibl', 'trailer', 'salute', 'dateline', 'signed', 'byline'): close()
            continue
        if tag in ('date', 'figure', 'resource', 'figcaption', 'quote', 'greek', 'titlepart', 'doctitle', 'titlepage'): continue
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


def leaves():
    """For each leaf: its OCR words (folded) and the line of each; the lines (foot, left and right edge, text); the edges of the
    text block, the line of the running head (None if not seen), the first line of the text (None if not seen), the distance
    between lines and the letters a pixel of a line holds."""
    x = open(os.path.join(W, 'ia', IA + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = []
    for k, ob in enumerate(re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)):
        ws = []; wl = []; lines = []; carry = None
        for l in re.findall(r'<LINE>(.*?)</LINE>', ob, re.S):
            raw = [(int(c[0]), int(c[1]), int(c[2]), html.unescape(w)) for c, w in
                   ((c.split(','), w) for c, w in re.findall(r'<WORD coords="([^"]*)"[^>]*>([^<]*)</WORD>', l))]
            if not raw: continue
            li = len(lines)
            lines.append((sorted(r[1] for r in raw)[len(raw) // 4], min(r[0] for r in raw), max(r[2] for r in raw), ' '.join(r[3] for r in raw)))
            for x0, _, x1, w in raw:
                toks = re.findall(r'[a-z]+', fold(w))
                if carry is not None and toks:
                    ws[carry] += toks[0]; toks = toks[1:]
                carry = None
                for t in toks: ws.append(t); wl.append((li, x0))
                if toks and w.endswith('-'): carry = len(ws) - 1
        full = [l for l in lines if len(l[3].split()) >= 6]
        P = {'w': ws, 'wl': wl, 'lines': lines, 'head': None, 'first': None, 'left': 0, 'right': 0, 'rate': 0, 'pitch': 171}
        if full:
            left = sorted(f[1] for f in full)[len(full) // 2]; right = sorted(f[2] for f in full)[len(full) // 2]
            body = [f for f in full if abs(f[1] - left) < 300 and abs(f[2] - right) < 300]
            P.update(left=left, right=right, rate=sum(len(f[3]) for f in body) / max(1, sum(f[2] - f[1] for f in body)))
            blk = sorted((l[0], i) for i, l in enumerate(lines) if left - 400 < l[1] < right - 1000)
            heads = [(y, i) for y, i in blk if len(lines[i][3].split()) <= 6 and k in PRINTED and (
                any(re.sub(r'\D', '', w) == PRINTED[k] for w in lines[i][3].split())
                or any(difflib.SequenceMatcher(None, fold(w), t).ratio() >= 0.7 for w in lines[i][3].split()
                       for t in ('obfervationf', 'liberal', 'education.', 'introduction.')))]
            if heads:
                yh, P['head'] = min(heads)
                nxt = [(y, i) for y, i in blk if 120 <= y - yh <= 330]
                if nxt: P['first'] = min(nxt)[1]
        out.append(P)
    return out


def similar(o, t):
    """An OCR word read for a word of the text: the same, the tail of a word divided over the page, or a misreading of four
    letters or more."""
    return o == t or (len(o) >= 2 and t.endswith(o)) or (len(o) >= 4 and difflib.SequenceMatcher(None, o, t).ratio() >= 0.7)


def place(paras, books, lo, hi, L):
    """Insert the 1742 page breaks into the paragraphs of books: each leaf's first words are found in the text after the last
    leaf's. Returns {printed page: leaf}."""
    tw = []; at = []; cpos = []; base = 0   # the words of the text and, for each, (para, item) of its first letter and its letter offset
    for pi, p in enumerate(paras):
        if p.target is None or p.target[0] not in books: continue
        chars = []; idx = []
        for ii, it in enumerate(p.items):
            if it[0] == 'c': chars.append(it[1]); idx.append(ii)
        for m in re.finditer(r'[a-z]+', fold(''.join(chars))): tw.append(m.group()); at.append((pi, idx[m.start()])); cpos.append(base + m.start())
        base += len(chars) + 1
    # each leaf is placed by the 4-grams it shares with the text that occur once in the text; the words before its first such
    # 4-gram are aligned with the text there, and the page starts at the first of them that matches (OCR misreadings allowed)
    cnt = collections.Counter(tuple(tw[i:i + 4]) for i in range(len(tw) - 3))
    uniq = {tuple(tw[i:i + 4]): i for i in range(len(tw) - 3) if cnt[tuple(tw[i:i + 4])] == 1}
    est = []
    for k in range(lo, hi + 1):
        if k in SKIP: continue
        P = L[k]; lw = P['w']
        hits = [(i, uniq[tuple(lw[i:i + 4])]) for i in range(len(lw) - 3) if tuple(lw[i:i + 4]) in uniq]
        if len(hits) < 2: report['leaf with fewer than two anchors'].append(k); continue
        offs = sorted(j - i for i, j in hits); med = offs[len(offs) // 2]
        good = [(i, j) for i, j in hits if abs(j - i - med) <= 30]
        if len(good) < 2: report['leaf with fewer than two anchors'].append(k); continue
        i1, j1 = good[0]
        a_, b_ = i1, j1
        while a_ > 0 and b_ > 0 and similar(lw[a_ - 1], tw[b_ - 1]): a_ -= 1; b_ -= 1
        # The match is sure when it begins at the left of the top line of the text block, and that line sits where the first
        # line sits below the running head. Otherwise the page starts as many letters back in the text as the film shows before
        # the matched word (the lines between, at the letters of a full line, and the part of the word's line before it), at the
        # nearest word, or within ten words of it at a word from which the OCR of the first line reads on (two words alike or
        # more); not before the start of the division. These pages were read on the film, and START holds the corrections.
        if lo >= 30:
            la, xa = P['wl'][a_]
            blk = sorted((l[0], i) for i, l in enumerate(P['lines']) if P['left'] - 400 < l[1] < P['right'] - 1000 and len(l[3].split()) >= 3)
            hy = P['lines'][P['head']][0] if P['head'] is not None else None
            tops = [(y, i) for y, i in blk if hy is None or y - hy >= 120]
            top = tops[0] if tops else (P['lines'][la][0], la)
            sure = la == top[1] and xa - P['lines'][la][1] < 200 and (hy is None or top[0] - hy <= 330)
            if not sure and P['rate']:
                yf = hy + 209 if hy is not None else top[0]
                ya = P['lines'][la][0]
                cpl = (P['right'] - P['left']) * P['rate']
                n = max(0, round((ya - yf) / P['pitch'])) * (cpl + 1) + max(0, xa - P['left']) * P['rate']
                want = cpos[b_] - n; nb = b_
                tgt = paras[at[b_][0]].target
                while nb > 0 and paras[at[nb - 1][0]].target == tgt and abs(cpos[nb - 1] - want) < abs(cpos[nb] - want): nb -= 1
                fl = [w for w, (li, _) in zip(lw, P['wl']) if li == top[1]] if top[1] != la else []
                best = (1.5, None)
                for j in range(max(0, nb - 10), min(b_, nb + 10) + 1):
                    if paras[at[j][0]].target != tgt: continue
                    sc = sum(1 for m_, o in enumerate(fl[:8]) if j + m_ < len(tw) and similar(o, tw[j + m_]))
                    if sc > best[0] or (sc == best[0] and best[1] is not None and abs(j - nb) < abs(best[1] - nb)): best = (sc, j)
                how = 'measure'
                if best[1] is not None: nb = best[1]; how = 'first line'
                report['page start not sure'].append((k, how, b_ - nb, ' '.join(tw[nb:nb + 8])))
                b_ = nb
        if k in START:
            t, off = START[k] if isinstance(START[k], tuple) else (START[k], 0)
            t = t.split(); nb = [j for j in range(max(0, b_ - 600), min(len(tw), b_ + 600)) if tw[j:j + len(t)] == t]
            assert len(nb) == 1, (k, START[k], nb, ' '.join(tw[b_ - 20:b_ + 20]))
            report['page start read on the film'].append((k, b_ - nb[0] - off)); b_ = nb[0] + off
        if a_ > 12: report['leaf whose text starts deep in the OCR'].append((k, a_))
        est.append((b_, k, len(good)))
        report['_starts'].append((k, a_, ' '.join(lw[max(0, a_ - 3):a_ + 5]), ' '.join(tw[max(0, b_ - 3):b_]) + ' | ' + ' '.join(tw[b_:b_ + 5])))
    # monotone: a leaf placed before its predecessor, or after its successor, is dropped
    starts = []
    for n, (t0, k, g) in enumerate(est):
        nxt = est[n + 1][0] if n + 1 < len(est) else len(tw)
        if starts and t0 <= starts[-1][0] or t0 > nxt: report['leaf out of order, dropped'].append((k, t0)); continue
        starts.append((t0, k))
    words = [(k, b - a) for (a, k), (b, _) in zip(starts, starts[1:])]
    med = sorted(w for _, w in words)[len(words) // 2] if words else 0
    report['%s words a page (median)' % '+'.join(sorted(books))] = med
    report['%s pages of unusual length' % '+'.join(sorted(books))] = [(k, w) for k, w in words if w < 0.5 * med or w > 1.6 * med]
    breaks = collections.defaultdict(list)
    leaf_of = {}
    for t0, k in starts:
        if k == lo or (starts and k == starts[0][1]):
            leaf_of[PRINTED[k]] = k; continue
        breaks[at[t0][0]].append((at[t0][1], PRINTED[k], k)); leaf_of[PRINTED[k]] = k
    cur = PRINTED[starts[0][1]] if starts else None
    for pi, p in enumerate(paras):
        if p.target is None or p.target[0] not in books: continue
        bs = sorted(breaks.get(pi, []))
        first_c = next((ii for ii, it in enumerate(p.items) if it[0] == 'c' and it[1].strip()), None)
        ins = []
        for ii, pg, k in bs:
            if first_c is not None and ii <= first_c: cur = pg
            else: ins.append((ii, pg))
        p.start = cur
        for ii, pg in sorted(ins, reverse=True): p.items.insert(ii, ('pb', pg))
        if ins: cur = sorted(ins)[-1][1]
        p.end = cur
    ks = [k for _, k in starts]
    report['%s leaves placed' % '+'.join(sorted(books))] = len(starts)
    report['%s leaves skipped' % '+'.join(sorted(books))] = [k for k in range(lo, hi + 1) if k not in ks and k not in SKIP]
    return leaf_of


paras = parse()
L = leaves()
leaf_of = {}
for name, lo, hi in STREAMS:
    leaf_of.update(place(paras, BODY if name == 'body' else {name}, lo, hi, L))
for k in (0, 28, 110, 204): leaf_of[PRINTED[k]] = k
HTLEAF = {'Tit': 0, 'HT1': 28, 'HT2': 110, 'HT3': 204}

# ---------- units ----------
units = []; titles = dict(TITLES); sections = []
bytarget = collections.OrderedDict()
for p in paras:
    if p.target is None: report['paragraph outside the map'].append(p.text()[:60]); continue
    if not p.text().strip() and not p.notes: continue
    bytarget.setdefault(p.target[:2], []).append(p)
for (book, chap), ps in bytarget.items():
    if book in SINGLE: groups = [ps]
    elif book == 'Cn':
        groups = []; pend = []
        for p in ps:
            if p.cnhead and pend and any(not q.cnhead for q in pend): groups.append(pend); pend = []
            pend.append(p)
        if pend: groups.append(pend)
    else:
        groups = []; pend = []
        for p in ps:
            # the reference under a quotation of verse ("HOR. Art. Poet. l. 312.") stays with the verse, in the unit before
            if not pend and groups and len(p.text().strip()) < 60 and re.match(VREF, p.text().strip()):
                groups[-1].append(p); report['verse reference kept with its verse'].append(p.text().strip()); continue
            pend.append(p)
            if sum(len(q.text().strip()) for q in pend) >= MIN: groups.append(pend); pend = []
        if pend:
            if groups: groups[-1] += pend
            else: groups.append(pend)
    for n, g in enumerate(groups, 1):
        uid = book if book in SINGLE else ('%s.%s.%d' % (book, chap, n) if book == 'P3' else '%s.%d' % (book, n))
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
        elif x[0] == 'lf': continue
        else:
            flush(); run = None
            if x[0] == 'pb': out.append('\x00PB%s\x00' % x[1])
            elif x[0] in ('br', 'para'): out.append('\x00P\x00')
            elif x[0] == 'note': out.append('\x00N%d\x00' % x[1])
    flush()
    return ''.join(out)


def front_leaf(u):
    """The leaf of a unit outside the body: the best OCR match of its words among the leaves of its stream."""
    ws = set(owords(' '.join(p.text() for p in u['paras'])))
    lo, hi = {'Ded': (2, 5), 'Cn': (6, 24)}[u['book']]
    return max(((len(ws & set(L[c])) / max(1, len(ws)), c) for c in range(lo, hi + 1)))[::-1]


# the LF page at each place of the body, and the 1742 page there: for the check of the contents' page numbers
lf_to_1742 = {}   # Liberty Fund page: the 1742 pages it covers
seq = []
for u in units:
    if u['book'] not in BODY: continue
    pg = u['paras'][0].start
    for p in u['paras']:
        if p.start: pg = p.start
        seq.append(('pb', pg))
        for it in p.items:
            if it[0] == 'pb': pg = it[1]; seq.append(('pb', pg))
            elif it[0] == 'lf': seq.append(('lf', it[1]))
cur_lf = None
for kind, v in seq:
    if kind == 'lf': cur_lf = v; lf_to_1742.setdefault(v, [last])
    else:
        last = v
        if cur_lf and v not in lf_to_1742[cur_lf]: lf_to_1742[cur_lf].append(v)

notes_on_page = collections.Counter()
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
    # the marks of Turnbull's notes: *, †, ‡ in the order of their calls on each page of 1742
    cpg = pg
    for x in items:
        if x[0] == 'pb': cpg = x[1]
        elif x[0] == 'note':
            notes_on_page[cpg] += 1; notes[x[1]]['mark'] = '*†‡§‖¶'[notes_on_page[cpg] - 1]; notes[x[1]]['page'] = cpg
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
        nh = re.sub(r'\s+([.,;:])', r'\1', nh)   # the space left where a bracket of Moore's was cut
        nh = re.sub(r'\s*<i>\s*</i>\s*', ' ', nh).strip()
        nh = nh.replace('\x00P\x00', ' ')
        nrecs.append({'mark': n['mark'], 'html': nh})
    h = re.sub(r'\x00N\d+\x00', '', h)
    pages = []

    def add(tok, leaf):
        pages.append({'vol': VOL, 'scan': leaf + 1 if leaf is not None else 0, 'printed': tok, 'leaf': leaf if leaf is not None else 0})
    if u['book'] in HTLEAF: add(PRINTED[HTLEAF[u['book']]], HTLEAF[u['book']])
    elif pg is not None: add(pg, leaf_of.get(pg))
    else:
        lf, scr = front_leaf(u); add(PRINTED[lf], lf); report['unit placed by its words'].append((u['id'], lf, round(scr, 2)))

    def pbsub(m):
        add(m.group(1), leaf_of.get(m.group(1))); q = pages[-1]
        return ' <span class="pb" data-pg="%s:%d"> p. %s </span> ' % (VOL, q['scan'], q['printed'])
    h = re.sub(r'\x00PB([^\x00]+)\x00', pbsub, h)
    # an opening quotation mark set before a page break belongs to the word after it, on the new page
    h = re.sub(r'(^|\s|\x00P\x00)([“‘’])\s*(<span class="pb"[^>]*>[^<]*</span>)\s*(?=\w)', r'\1 \3 \2', h)
    h = re.sub(r' +', ' ', h)
    h = h.replace('\x00P\x00', '<span class="para"></span>')
    h = re.sub(r'\s*(<span class="para"></span>)\s*', r'\1', h)
    h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*(<span class="para"></span>)', r'\2\1', h).strip()
    h = re.sub(r'^(<span class="para"></span>)+', '', h)
    if h.startswith('<span class="pb"'):   # the unit starts on the new page: the page break goes, and so does the page before
        h = re.sub(r'^<span class="pb"[^>]*>[^<]*</span>\s*', '', h); pages.pop(0)
        report['page break at the start of a unit, taken as its first page'].append(u['id'])
    m_end = re.search(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*$', h)
    if m_end: h = h[:m_end.start()]; pages.pop(); report['page break at the end of a unit, moved on'].append(u['id'])
    seen = set(); pages[:] = [q for q in pages if not (q['printed'] in seen or seen.add(q['printed']))]
    for q in pages: q['z'] = 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA, q['leaf'])
    for q in pages:
        if q['printed'] and not q['scan']: report['page without a leaf'].append((u['id'], q['printed']))
    if u['book'] == 'Cn':
        refs = re.findall(r'p\. (\d+)', h)
        report['_cn_refs'].append((u['id'], refs, ['/'.join(lf_to_1742.get(r, ['?'])) for r in refs]))
    for k, old, new in FIX:
        if k == u['id']:
            assert h.count(old) == 1, (k, old); h = h.replace(old, new); report['slip of the XML corrected from the print'].append((k, old, new))
    for k, i, old, new in NFIX:
        if k == u['id']:
            n = nrecs[i]; assert n['html'].count(old) == 1, (k, i, old); n['html'] = n['html'].replace(old, new)
            report['slip of the XML corrected from the print'].append(('%s n%d' % (k, i), old, new))
    # Moore's quotation marks (TRIAGE J13): the marks the film shows 1742 does not print are dropped. Each is named by its
    # place among the marks of its kind in the unit's text or note (provenance/quotes.json, tools/transcription/tob_quotes.py).
    # The drops come first, the last of each kind first; then the single marks set double (their index is among the single marks).
    for q in sorted(MOORE_QM.get(u['id'], []), key=lambda q: (q['verdict'] == 'double', -q['k'])):
        n = None if q['part'] == 't' else nrecs[int(q['part'][1:])]
        hh = h if n is None else n['html']
        at = [i for i, c in enumerate(hh) if c == q['mark']]; assert len(at) > q['k'], (u['id'], q)
        i = at[q['k']]
        def plain(x): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<span class="pb"[^>]*>[^<]*</span>', '', x))).replace('“', '').replace('”', ''))
        pb_, pa_ = plain(hh[max(0, i - 300):i]).rstrip(), plain(hh[i + 1:i + 300]).lstrip()
        assert pb_.endswith(plain(q['before']).rstrip()[-10:]) and pa_.startswith(plain(q['after']).lstrip()[:10]), (u['id'], q, pb_[-30:], pa_[:30])
        if q['verdict'] == 'double':
            hh = hh[:i] + {'‘': '“', '’': '”'}[q['mark']] + hh[i + 1:]
            report["single quotation mark set double, as 1742 prints it"].append((u['id'], q['part'], q['mark'], q['context']))
        else:
            j = i + 2 if hh[i - 1:i] == ' ' and hh[i + 1:i + 2] == ' ' else i + 1   # a mark between two spaces takes one space with it
            hh = hh[:i] + hh[j:]
            report["Moore's quotation mark dropped"].append((u['id'], q['part'], q['mark'], q['context']))
        if n is None: h = hh
        else: n['html'] = hh
    rec = {'id': u['id'], 'book': u['book'], 'chap': u['chap'], 'para': u['para'], 'kind': u['kind'], 'html': h, 'notes': nrecs,
           'pages': pages, 'margin': '', 'citedBy': []}
    sections.append(rec)

# the contents: Liberty Fund's page numbers become the 1742 numbers
refs = [r for _, rr, _ in report['_cn_refs'] for r in rr]
if CN_PAGES:
    assert len(CN_PAGES) == len(refs), (len(CN_PAGES), len(refs))
    it = iter(CN_PAGES)

    def cnsub(m):
        v = next(it)
        if v is None: report['contents: page added by Moore, left out'].append(m.group(0)); return '.'
        return '%sp. %d.' % (m.group(1), v)
    for s in sections:
        if s['book'] == 'Cn': s['html'] = re.sub(r'([,.]? ?)p\. (\d+)\.?', cnsub, s['html'])
    assert next(it, 'end') == 'end'
assert len(report['slip of the XML corrected from the print']) == len(FIX) + len(NFIX)
ids = [s['id'] for s in sections]
dup = [k for k, v in collections.Counter(ids).items() if v > 1]
assert not dup, dup
data = {'sections': sections, 'titles': titles, 'rows': []}
os.makedirs(OUT, exist_ok=True)
json.dump(data, open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rep = {k: v for k, v in report.items()}
rep['lf_to_1742'] = lf_to_1742
json.dump(rep, open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
LN = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in sections)
print(len(sections), 'units', dict(collections.Counter(x['book'] for x in sections)), 'notes', sum(len(x['notes']) for x in sections))
print('length min/median/max', LN[0], LN[len(LN) // 2], LN[-1])
for k, v in rep.items():
    if k in ('lf_to_1742', '_cn_refs', '_starts'): continue
    print(' ', k, len(v) if isinstance(v, (list, dict)) else v, (v[:8] if isinstance(v, list) else ''))
