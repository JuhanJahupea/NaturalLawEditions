# Build the data of the edition of Kames's Principles of Equity from Michael Lobban's text in the Liberty Fund XML (OLL title 2644).
# Usage: python3 tools/transcription/keq_data.py <out dir>
# Reads work/kames_equity/oll/Kames_1635.xml and the djvu OCR of the ECCO films of 1778 (two volumes) and 1767 in
# work/kames_equity/ia/. Writes <out>/data.json (sections, titles) and <out>/report.json.
# The text is Edinburgh 1778, the third edition (editions/kames-equity-1778/provenance/PLAN.md), with the Preliminary Discourse
# and the Notandum Bene of the second edition (Edinburgh 1767), which Lobban prints first. Kept: the 1767 pieces; the title pages
# of both volumes, the letter to Lord Mansfield, the two prefaces, the contents, the explanation of Scotch law terms, the
# introduction, Books I-III with Kames's notes (*, †, ‡, §, ||, a, b), and the Principles founded on in this work. Left out:
# Lobban's introduction, note on sources, abbreviations, notes (arabic numbers, and his * notes on two headings), his additions in
# square brackets in the text and in Kames's notes, the running heads caught in the text, Kames's index of 1778 (LF's "Original
# Index"), the essay on variant readings, the extracts of 1760 and 1767 (they become the variants layer:
# tools/transcription/keq_variants.py), the manuscript letter to Robert Dundas and its paper, the glossary, the bibliography and
# the index. The contents of 1760 and 1767, which Lobban prints from those editions, are kept at the end without his references
# to the pages of 1778. The contents of 1778 take the 1778 page of each division in place of LF's pages.
# Page breaks: Lobban's <pb ed="orig"> (the 1778 pagination, the 1767 pagination in the Preliminary Discourse). A word that the
# XML splits at a page break with a hyphen is joined (hyph()), unless the joined form stands nowhere else and the parts are
# words ("marriage-settlement"). Each page is placed on its leaf of the film by the OCR (word pairs shared with the leaf); where
# the djvu OCR of the leaf is noise, by the Tesseract OCR (work/kames_equity/tess/). The unnumbered pages (title
# pages, the front matter of vol. I, the Principles founded on) are placed by the OCR; vol. I's front matter is numbered in roman
# as its leaves show (leaf + 1), the title pages and the Principles by their scan, "[n]".
# Heading units: a division whose heading carries one of Lobban's variant notes (the Notandum Bene, I1c4.3, I1c4.6, IIIc8.3)
# gets a heading unit (kind "heading", number 0: NB.0, I1c4.3.0) with the heading as printed; the note is placed on it.
import collections, html, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'kames_equity')
OUT = sys.argv[1]
report = collections.defaultdict(list)
XML = 'Kames_1635.xml'; PRE = 'lf1635'
VOLS = {'1767': 'bim_eighteenth-century_principles-of-equity_kames-henry-home-lord_1767',
        'I': 'bim_eighteenth-century_principles-of-equity-th_kames-henry-home-lord_1778_1',
        'II': 'bim_eighteenth-century_principles-of-equity-th_kames-henry-home-lord_1778_2'}
MIN = 300   # a paragraph under MIN characters joins the next
ROM = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX']

# div id -> (division, chapter). Divisions: PD, NB (1767); Tit1, Ded, Pref2, Pref3, Cn, Gl, In (vol. I); I (Book I), I1 (its
# Part I), I1c1-I1c9 (the chapters of Part I), I2, I2c1, I2c2 (Part II); II, IIc1-IIc7, IIC (Book II and its conclusion); III,
# IIIc1-IIIc8 (Book III); Tit2 (vol. II); Pr (Principles founded on in this work). In a chapter with sections, the chapter of the
# unit id is the section ('0' the chapter's own opening), an article 's' + 'a' + n: I1c1.3a1 is chapter I, section 3, article 1.
MAP = {'015': ('PD', '0'), '016': ('PD', '1'), '017': ('PD', '2'), '018': ('PD', '3'), '019': ('PD', '4'), '020': ('PD', '5'),
       '021': ('PD', '6'), '022': ('NB', '0'),
       '024': ('Tit1', '0'), '025': ('Ded', '0'), '026': ('Pref2', '0'), '027': ('Pref3', '0'), '028': ('Cn', '0'), '029': ('Gl', '0'),
       '030': ('In', '0'), '031': ('I', '0'), '032': ('I1', '0'),
       '033': ('I1c1', '0'), '034': ('I1c1', '1'), '035': ('I1c1', '2'), '036': ('I1c1', '3'), '037': ('I1c1', '3a1'), '038': ('I1c1', '3a2'),
       '039': ('I1c1', '4'), '040': ('I1c1', '5'), '041': ('I1c2', '0'),
       '042': ('I1c3', '0'), '043': ('I1c3', '1'), '044': ('I1c3', '2'), '045': ('I1c3', '2a1'), '046': ('I1c3', '2a2'), '047': ('I1c3', '2a3'),
       '048': ('I1c4', '0'), '049': ('I1c4', '1'), '050': ('I1c4', '1a1'), '051': ('I1c4', '1a2'), '052': ('I1c4', '1a3'),
       '053': ('I1c4', '2'), '054': ('I1c4', '3'), '055': ('I1c4', '4'), '056': ('I1c4', '5'), '057': ('I1c4', '6'), '058': ('I1c4', '7'),
       '059': ('I1c4', '8'), '060': ('I1c4', '9'),
       '061': ('I1c5', '0'), '062': ('I1c5', '1'), '063': ('I1c5', '1a1'), '064': ('I1c5', '1a2'), '065': ('I1c5', '1a3'),
       '066': ('I1c5', '2'), '067': ('I1c5', '3'),
       '068': ('I1c6', '0'), '069': ('I1c6', '1'), '070': ('I1c6', '2'), '071': ('I1c6', '3'), '072': ('I1c7', '0'),
       '074': ('Tit2', '0'),
       '077': ('I1c8', '0'), '078': ('I1c8', '1'), '079': ('I1c8', '1a1'), '080': ('I1c8', '1a2'), '081': ('I1c8', '1a3'),
       '082': ('I1c8', '1a4'), '083': ('I1c8', '2'), '084': ('I1c8', 'A'), '085': ('I1c9', '0'),
       '086': ('I2', '0'), '087': ('I2c1', '0'), '088': ('I2c2', '0'),
       '089': ('II', '0'), '090': ('IIc1', '0'), '091': ('IIc2', '0'), '092': ('IIc3', '0'), '093': ('IIc4', '0'), '094': ('IIc5', '0'),
       '095': ('IIc6', '0'), '096': ('IIc7', '0'), '097': ('IIC', '0'),
       '098': ('III', '0'), '099': ('IIIc1', '0'), '100': ('IIIc2', '0'), '101': ('IIIc3', '0'), '102': ('IIIc4', '0'), '103': ('IIIc5', '0'),
       '104': ('IIIc6', '0'), '105': ('IIIc7', '0'), '106': ('IIIc8', '0'), '107': ('IIIc8', '1'), '108': ('IIIc8', '2'),
       '109': ('IIIc8', '3'), '110': ('IIIc8', '4'), '111': ('IIIc8', '5'), '112': ('IIIc8', '6'),
       '113': ('Pr', '0'), '115': ('Cn60', '0'), '116': ('Cn67', '0')}
CHAPTERED = {'PD', 'I1c1', 'I1c3', 'I1c4', 'I1c5', 'I1c6', 'I1c8', 'IIIc8'}
SINGLE = {'Tit1', 'Tit2', 'Cn', 'Gl', 'Cn60', 'Cn67'}
KIND = {'Tit1': 'title', 'Tit2': 'title', 'Cn': 'contents', 'Cn60': 'contents', 'Cn67': 'contents'}
CONTENTS = {'Cn', 'Cn60', 'Cn67'}
UNNUM = {'Tit1', 'Ded', 'Pref2', 'Pref3', 'Cn', 'Gl', 'Tit2', 'Pr', 'Cn67'}   # pages without a number in the XML: placed by the OCR
ROMAN_FRONT = {'Ded', 'Pref2', 'Pref3', 'Cn', 'Gl'}                   # vol. I's front matter: roman, leaf + 1
INIT = {'015': '1', '030': '1', '077': '1'}   # the first page of a piece, which Lobban does not mark
FIXED_PAGE = {'NB': '375'}   # 1767, p. 375 (ECCO-TCP); the XML's <41> in it is a cross-reference, not a break
PR_FIRST = 418               # vol. II: leaves 386-416 are Kames's index, 418-419 the Principles founded on in this work


def vol_of(book):
    if book in ('PD', 'NB', 'Cn67'): return '1767'
    if book == 'Cn60': return None   # no copy of 1760 was found
    if book in ('Tit2', 'Pr', 'I1c8', 'I1c9', 'I2', 'I2c1', 'I2c2', 'II', 'IIC', 'III') or book.startswith(('IIc', 'IIIc')): return 'II'
    return 'I'


# Slips of the XML: (unit, old, new). Found by tools/transcription/keq_qc.py where the print (two OCRs of the film, P and Q) agrees
# with the 1767 keyed text or the 1825 reprint, or where both OCRs agree on a reading checked on the page image. Lobban's text
# follows a later edition in many small places (the 1825 reprint reads with the XML against the 1778 print in most of them); the
# print's words are restored. The Notandum Bene's two page references are Kames's (1767): Lobban gives his own pages.
# The contents of 1767 are checked against the 1767 film and the keyed text; those of 1760 have no witness here.
FIX = [
    ('PD.0.1', 'means employed to bring', 'means employ’d to bring'),
    ('PD.1.4', 'naked clothed', 'naked cloathed'),
    ('PD.2.4', 'the degree connection', 'the degree of connection'),
    ('PD.2.5', 'I am forced to cut', 'I am forc’d to cut'),
    ('PD.3.2', 'themselves to enforce', 'themselves to inforce'),
    ('PD.4.3', 'a still reward', 'a still higher reward'),
    ('PD.4.4', 'raises any resentment', 'raises my resentment'),
    ('PD.5.2', 'the marketplace', 'the market-place'),
    ('PD.5.2', 'transeuntum', 'transeuntem'),
    ('PD.5.9', 'error in judgment', 'error in judgement'),
    ('PD.5.10', 'of his judgment', 'of his judgement'),
    ('PD.6.11', 'which enforces the duty', 'which inforces the duty'),
    ('PD.6.12', 'we are forced to abandon', 'we are forc’d to abandon'),
    ('NB.1', 'throws stone,', 'throws stones,'),
    ('NB.2', 'are handled in book 1. part 1. chap 1. sect 1.', 'are handled book 1. part 1. chap. 1. sect. 1.'),
    ('NB.2', 'p. &lt;lxii&gt;. we have', 'p. 26. we have'),
    ('NB.2', 'mentioned p. &lt;41&gt;, That', 'mentioned p. 58, That'),
    ('Ded.2', 'absurdity appeared', 'absurdity appear’d'),
    ('Pref2.1', 'is too apt', 'is apt'),
    ('Pref3.1', 'not to be a costly book. Preface to Present Edition', 'not to be a costly book.'),
    ('In.22', 'Roman Praetor', 'Roman Pretor'),
    ('I1c1.0.2', 'the enforcing that principle', 'the inforcing that principle'),
    ('I1c1.1.1', 'some inconveniences', 'some inconveniencies'),
    ('I1c1.1.3', 'upper storey', 'upper story'),
    ('I1c1.1.10', 'after he conveyed', 'after he convey’d'),
    ('I1c1.3a1.1', 'circumvented in any manner', 'circumvened in any manner'),
    ('I1c1.3a2.7', 'as well as other matters', 'as well as in other matters'),
    ('I1c1.4.2', 'a man may be deceived', 'a man be deceived'),
    ('I1c2.4', 'sound in mind', 'sound of mind'),
    ('I1c3.1.7', 'estate of the co-cautioners', 'estate of any of the co-cautioners'),
    ('I1c3.1.8', 'in both causes equally', 'in both cases equally'),
    ('I1c3.1.18', 'growing burdens', 'growing burden'),
    ('I1c3.1.18', 'just as much if', 'just as much as if'),
    ('I1c3.1.19', 'only entitled to', 'only intitled to'),
    ('I1c3.2a1.4', 'money is bestowed', 'money is bestow’d'),
    ('I1c3.2a1.7', 'we borrowed from', 'we borrow from'),
    ('I1c3.2a1.7', 'assoilzie the defendant', 'assoilzie or acquit the defendant'),
    ('I1c3.2a1.8', 'the encroachments', 'the incroachments'),
    ('I1c3.2a2.3', 'was not found liable', 'was found not liable'),
    ('I1c3.2a2.8', 'liable to all casualties', 'liable to all the casualties'),
    ('I1c3.2a3.3', 'when he began', 'when he begun'),
    ('I1c3.2a3.5', 'thrown over board', 'thrown overboard'),
    ('I1c3.2a3.6', 'onerare-tur', 'oneraretur'),
    ('I1c4.1a1.3', '22 January 1758', '22d January 1758'),
    ('I1c4.1a1.7', '22 December 1752', '22d December 1752'),
    ('I1c4.1a2.5', 'Land cannot be conveyed', 'Land cannot be convey’d'),
    ('I1c4.1a2.5', 'bond be conveyed', 'bond be convey’d'),
    ('I1c4.2.6', 'in the meantime', 'in the mean time'),
    ('I1c4.6.9', 'ought not to go further', 'ought not to go farther'),
    ('I1c4.6.23', 'l. 19. §3.', 'l. 19. §3. De condict. indeb.'),
    ('I1c4.8.5', 'culpum', 'culpam'),
    ('I1c4.8.11', 'seamen’s wages', 'seamens wages'),
    ('I1c4.8.11', 'paid where the voyage', 'paid when the voyage'),
    ('I1c4.9.1', 'the candour and', 'the candor and'),
    ('I1c5.0.11', 'by empowering', 'by impowering'),
    ('I1c5.0.11', 'none but the proprietor', 'none but to the proprietor'),
    ('I1c5.0.11', 'statute empowers', 'statute impowers'),
    ('I1c5.0.2', 'a state of society under', 'a state or society under'),
    ('I1c5.1a3.5', 'verba orationes', 'verba orationis'),
    ('I1c5.2.11', 'I say further', 'I say farther'),
    ('I1c5.2.14', 'we next enquire', 'we next inquire'),
    ('I1c5.3.3', 'By the 34 and 35 Henry', 'By the 34th and 35th Henry'),
    ('I1c5.3.4', 'nothing further', 'nothing farther'),
    ('I1c6.1.2', 'upon showing', 'upon shewing'),
    ('I1c6.1.9', 'we began with', 'we begun with'),
    ('I1c6.1.9', 'against the rigour of', 'against the rigor of'),
    ('I1c6.2.4', 'cautioner shows', 'cautioner shews'),
    ('I1c6.2.5', 'man of candour', 'man of candor'),
    ('I1c6.2.10', 'debts bear interest', 'debts bears interest'),
    ('I1c7.2', 'dispone lands', 'dispone land'),
    ('I1c8.1a3.1', 'the end proposed', 'the end purposed'),
    ('I1c8.2.6', 'the rigour of', 'the rigor of'),
    ('I1c8.A.5', '6 November 1747', '6th November 1747'),
    ('I1c8.A.6', 'York-buildings', 'York-building'),
    ('I2c1.12', '§1. Inst. de fideicommiss. hered. (On trusts of estates), Inst 2.23.1].', '§1. Inst. de fideicommiss. hered.'),
    ('I2c1.13', 'the cognizance', 'the cognisance'),
    ('IIc2.1', 'many inconveniences', 'many inconveniencies'),
    ('IIc2.2', 'obstinacy of tailors', 'obstinacy of the tailors'),
    ('IIc4.4', 'to pay C', 'to pay to C'),
    ('IIc6.2', 'with-out', 'without'),
    ('IIc7.5', 'is empowered', 'is impowered'),
    ('IIc7.6', 'as to enquire', 'as to inquire'),
    ('IIC.2', 'justice to enforce', 'justice to inforce'),
    ('IIC.8', 'sustained to avoid', 'sustained to void'),
    ('IIC.10', '(15 January 1778', '(15th January 1778'),
    ('IIIc1.3', 'goes further', 'goes farther'),
    ('IIIc1.3', 'De adquir.', 'De acquir.'),
    ('IIIc1.10', 'rents towards', 'rents toward'),
    ('IIIc2.6', 'at last gave it', 'at last give it'),
    ('IIIc3.2', 'Elucidations respecting the Common', 'Elucidations of Common'),
    ('IIIc3.7', 'De condicion.', 'De condition.'),
    ('IIIc4.14', 'money was farther extended', 'money was far extended'),
    ('IIIc5.15', 'to the wrong or no', 'to the wrong or not'),
    ('IIIc5.32', 'less so in appearance', 'less in appearance'),
    ('IIIc6.3', 'younger children’s portions', 'younger childrens portions'),
    ('IIIc6.6', 'against the donatar', 'against a donatar'),
    ('IIIc6.7', 'with respect to the faculties', 'with respect to faculties'),
    ('IIIc6.17', 'Feuars of Bothkennar', 'Feuers of Bothkennar'),
    ('IIIc7.3', 'distsinguished', 'distinguished'),
    ('IIIc8.0.5', 'is bestowed upon', 'is bestow’d upon'),
    ('IIIc8.0.5', 'its privileges as', 'its privilege as'),
    ('IIIc8.0.6', 'in latter times', 'in later times'),
    ('IIIc8.6.7', 'bankrupt’s lands', 'bankrupt’s land'),
    ('IIIc8.6.9', 'for aught', 'for ought'),
    ('Cn67', 'PART I. Power of a court', 'PART I. Powers of a court'),
    ('Cn67', 'with respect to protecting individuals', 'with respect to the protecting individuals'),
    ('Cn67', 'Where words go beyond will', 'Where the words go beyond will'),
    ('Cn67', 'in certain events', 'in different events'),
    ('Cn67', 'is made is the prospect', 'is made in the prospect'),
    ('Cn67', 'as a means to an end', 'as a mean to an end'),
    ('Cn67', 'with respect to bankrupts', 'with relation to bankrupts'),
    # found by the vocabulary screen of tools/transcription/keq_slips.py, read in both OCRs of the film
    ('PD.2.5', 'legis Aquilae actionem', 'legis Aquiliae actionem'),
    ('Cn', '<i>Bonafides</i>', '<i>Bona fides</i>'),
    ('I1c9.3', 'persevera-verit', 'perseveraverit'),
    ('IIIc5.31', '<i>pari assu;</i>', '<i>pari passu;</i>'),
    ('I1c7.2', 'Rollock contra Corsbies', 'Rollock contra Crosbies'),
    ('IIIc6.9', 'Laird Kilfauns', 'Laird Kinfauns'),
    ('IIIc6.10', 'Eliot of Meikledean', 'Eliot of Meikle-dean'),
    # proposed by the slips reading (Claude Sonnet, Claude Opus) and read in the OCRs and page images of the 1778 film
    ('In.11', 'Si enim porregi debet', 'Si enim porrigi debet'),
    ('In.13', 'interposes as court properly', 'interposes as a court properly'),
    ('I1c1.5.2', 'si cum vi ventorum alio modo', 'si cum vi ventorum navis impulsa esset in funes anchorarum alterius, et nautae funes '
     'praecidissent, si nullo alio modo'),
    ('I1c3.2a2.3', 'original state forever', 'original state for ever'),
    ('I1c4.0.6', 'does not fulfil my promise:', 'does not fulfil my purpose:'),
    ('I1c4.3.6', 'Juventio Celso appertissime', 'Juventio Celso apertissime'),
    ('I1c4.6.16', 'Nor a syllable of eviction', 'Not a syllable of eviction'),
    ('I1c5.0.10', 'not already hardened sinner', 'not already a hardened sinner'),
    ('I1c6.1.9', '<i>procuratoria nomine</i>', '<i>procuratorio nomine</i>'),
    ('I2.2', 'are to be tried and to this', 'are to be tried; and to this'),
    ('I2c1.4', 'to bring an action the answer', 'to bring an action; the answer'),
    # read on the page image in the stops reading (s208): the print has chapter 13, and a full stop after it
    ('I1c5.1a3.4', 'cap. 14, “The', 'cap. 13. “The'),
]

# Misprints of the 1778 print that Lobban corrected: restored as printed (version 1.1; misprints stay as printed, and no layer
# emends them). Both OCRs of the film read them.
MISPRINTS = [
    ('I1c4.3.4', 'payable to himself and to his children', 'payable to to himself and to his children'),
    ('I1c4.4.1', 'a certain end or event:', 'a certain end of event:'),
    ('I2c1.16', 'limit as above the exercise of his property', 'limit as above the exercise his property'),
]

# Stops of the print, where Lobban's text has those of a later printing (version 1.1). Read on the page images of the films
# (Claude Sonnet, then Claude Opus): tools/transcription/keq_ocrcheck.py (the places, the stops) on the candidates of keq_punct.py.
# Generated by keq_ocrcheck.py stops-apply (j11/stops/stops_fix.txt); the places in italics and those where a stretch without tags
# is not unique by hand; s016 by hand (the print: "Propone. To propone a defence is"). Left as the text has them, the print not
# plain: s024, s025, s079, s288.
STOPS = [
    ('I1c4.4.8', 'by his agreement? He', 'by his agreement. He'),
    ('I1c8.2.4', 'of the deceased: and', 'of the deceased; and'),
    ('IIIc4.2', 'declared proprietor, takes', 'declared proprietor takes'),
    # the stops read on the page images where both OCRs read another stop, or the two OCRs two others than the text (keys of
    # work/kames_equity/j11/stops/items.json)
    ('PD.4.6', 'the same are', 'the same, are'),  # s002
    ('PD.6.11', 'Because man, is', 'Because man is'),  # s003
    ('Pref3.1', 'utmost application, any', 'utmost application any'),  # s009
    ('Cn', 'common law, with respect to the protecting', 'common law with respect to the protecting'),  # s010
    ('Cn', 's country or', 's country, or'),  # s011
    ('Gl', 'Arrestment, defined, book 3, chap', 'Arrestment, defined, book 3. chap'),  # s012
    ('Gl', 'forthcoming, defined, book 3, chap', 'forthcoming, defined, book 3. chap'),  # s013
    ('Gl', 'Inhibition, defined, book 3, chap', 'Inhibition, defined, book 3. chap'),  # s014
    ('Gl', 'Propone, to propone a defence, is to state', 'Propone. To propone a defence is to state'),  # s016
    ('In.9', 'provided for, had', 'provided for had'),  # s026
    ('In.11', 'lib. 8, cap. 3, aphor', 'lib. 8. cap. 3. aphor'),  # s028, s029
    ('In.22', 'civilized countries the', 'civilized countries, the'),  # s034
    ('In.22', 'of sederunt, November', 'of sederunt November'),  # s035
    ('In.22', 'infeftments, bonds and', 'infeftments, bonds, and'),  # s037
    ('In.22', 'and now, for', 'and now for'),  # s038
    ('In.24', 'greater sum, in', 'greater sum in'),  # s039
    ('In.24', 'authorised. But, in', 'authorised. But in'),  # s040
    ('In.24', 'a sum, on', 'a sum on'),  # s042
    ('In.26', 'and who, with', 'and who with'),  # s044
    ('I1c1.1.1', 'and independence is', 'and independence, is'),  # s045
    ('I1c1.1.3', 'same ground, the', 'same ground the'),  # s046
    ('I1c1.1.9', 'at law, unless', 'at law unless'),  # s048
    ('I1c1.3a1.1', 'she did. Where', 'she did: Where'),  # s054
    ('I1c1.3a2.6', 'the act 140, parl', 'the act 140. parl'),  # s059
    ('I1c1.4.1', 'common law, seldom', 'common law seldom'),  # s067
    ('I1c1.4.5', 'Vern. 150, Hunsdens', 'Vern. 150. Hunsdens'),  # s074
    ('I1c1.5.1', 'fieri nequit,</i> and', 'fieri nequit;</i> and'),  # s075
    ('I1c1.5.2', 'be stated? Consequential', 'be stated. Consequential'),  # s076
    ('I1c3.1.18', 'great importance, that', 'great importance that'),  # s095
    ('I1c3.1.22', 'De aqua et', 'De aqua, et'),  # s098
    ('I1c3.1.23', 'aemulationem vicini</i> which', 'aemulationem vicini,</i> which'),  # s100
    ('I1c3.2a1.6', 'actiones in factum</i> or', 'actiones in factum,</i> or'),  # s105
    ('I1c3.2a1.8', 'de damno evitando</i> as well', 'de damno evitando,</i> as well'),  # s107
    ('I1c4.1a1.4', 'fee, did, by', 'fee, did by'),  # s124
    ('I1c4.1a2.5', 'this kind? In', 'this kind. In'),  # s130
    ('I1c4.1a2.5', 'following tenor: “And', 'following tenor. “And'),  # s131
    ('I1c4.1a3.5', 'a woman, provided', 'a woman provided'),  # s137
    ('I1c4.1a3.9', 'latter case, would', 'latter case would'),  # s140
    ('I1c4.3.2', 'clearly follows, from', 'clearly follows from'),  # s146
    ('I1c4.3.8', 'of Invercauld, for', 'of Invercauld for'),  # s153
    ('I1c4.4.2', 'the purchase, there', 'the purchase; there'),  # s163
    ('I1c4.6.1', 'est; quia ratio legandi', 'est: quia ratio legandi'),  # s173
    ('I1c4.6.7', 'the Roman law, <i>Error in', 'the Roman law <i>Error in'),  # s176
    ('I1c4.6.22', 'be insolvent? This', 'be insolvent. This'),  # s184
    ('I1c4.6.23', 'justa causa</i> and consequently', 'justa causa;</i> and consequently'),  # s185
    ('I1c4.7.4', 'law, vol. 1., p', 'law, vol. 1. p'),  # s189
    ('I1c4.7.5', 'the rest. Take', 'the rest: Take'),  # s190
    ('I1c4.8.3', 'is guilty, the', 'is guilty the'),  # s195
    ('I1c4.8.4', 'frequently happens, that', 'frequently happens that'),  # s196
    ('I1c4.8.10', 'partial failure? The', 'partial failure. The'),  # s198
    ('I1c5.0.8', 'act 52, parl. 1587, “He', 'act 52, parl. 1587. “He'),  # s202
    ('I1c5.2.5', 'The act 24, parl', 'The act 24. parl'),  # s212
    ('I1c5.2.6', 'Dictionary, vol. 1, p', 'Dictionary, vol. 1. p'),  # s214
    ('I1c5.2.10', 'the act 36, parl', 'the act 36. parl'),  # s215
    ('I1c5.2.10', 'the act 6, parl', 'the act 6. parl'),  # s216
    ('I1c5.2.11', 'An apprising, then', 'An apprising then'),  # s217
    ('I1c5.2.11', 'the legal? The', 'the legal. The'),  # s218
    ('I1c5.2.13', 'laid down. And', 'laid down: And'),  # s220
    ('I1c5.3.9', 'of equity? See', 'of equity. See'),  # s232
    ('I1c6.1.7', 'own name, the', 'own name; the'),  # s237
    ('I1c6.2.2', 'an account? If', 'an account. If'),  # s238
    ('I1c6.2.7', 'transacted sum: for', 'transacted sum; for'),  # s241
    ('I1c6.3.4', 'be imputed? The', 'be imputed. The'),  # s248
    ('I1c6.3.7', 'exclude others it', 'exclude others, it'),  # s250
    ('I1c8.1a1.1', 'them justice, by', 'them justice by'),  # s255
    ('I1c9.15', 'the words, upon', 'the words upon'),  # s275
    ('I2c1.7', 'on me, to', 'on me to'),  # s282
    ('IIc6.1', 'same nature; for', 'same nature: for'),  # s312
    ('IIc7.6', 'by act 24, parl', 'by act 24. parl'),  # s316
    ('IIc7.10', 'statute 1661, act 41, obliging', 'statute 1661, act 41. obliging'),  # s317
    ('IIIc4.5', 'are agreed, that', 'are agreed that'),  # s330
    ('IIIc4.7', 'of forthcoming, it', 'of forthcoming; it'),  # s332
    ('IIIc5.20', 'statute 1621, cap. 18, intitled', 'statute 1621, cap. 18. intitled'),  # s350
    ('IIIc5.21', 'price thereof: in', 'price thereof; in'),  # s351
    ('IIIc5.28', 'too far when', 'too far, when'),  # s353
    ('IIIc5.45', 'favourite creditors, at', 'favourite creditors at'),  # s360
    ('IIIc5.45', 'which time, being', 'which time being'),  # s361
    ('IIIc6.15', 'De receptis: qui', 'De receptis qui'),  # s378
    ('IIIc7.2', 'Henry III, cap', 'Henry III. cap'),  # s379
    ('IIIc7.3', 'Vol. 2, p', 'Vol. 2. p'),  # s381
    ('IIIc8.2.1', 'ever executed: for', 'ever executed; for'),  # s396
    ('IIIc8.3.3', 'his coach and', 'his coach, and'),  # s400
    ('IIIc8.3.3', 'Antiquities, essay 4, where', 'Antiquities, essay 4. where'),  # s401
    ('IIIc8.6.2', 'the rule? This', 'the rule. This'),  # s410
    ('IIIc8.6.2', 'own prescriptions? Questions', 'own prescriptions. Questions'),  # s411
    ('IIIc8.6.3', '<i>cap.</i> 16, declaring', '<i>cap.</i> 16. declaring'),  # s412
    ('IIIc8.6.6', 'See above p', 'See above, p'),  # s413
    ('IIIc8.6.10', 'cap.</i> 12, it is enacted', 'cap.</i> 12. it is enacted'),  # s418
]

# Spellings the 1778 print never uses (both OCRs of both volumes, with line-end hyphens joined: none of the XML's form, the
# print's form several times). Applied to the text and notes of 1778, not to the 1767 pieces.
SPELL = {'judgment': 'judgement', 'judgments': 'judgements', 'abridgment': 'abridgement', 'acknowledgment': 'acknowledgement',
         'alleged': 'alledged', 'alienated': 'aliened', 'arrestor': 'arrester', 'evictor': 'evicter', 'engrossed': 'ingrossed',
         'expense': 'expence', 'expenses': 'expences', 'overt': 'ouvert', 'subtle': 'subtile', 'Cunningham': 'Cuningham',
         'authorizing': 'authorising', 'choose': 'chuse', 'conveniences': 'conveniencies', 'enclosed': 'inclosed',
         'enclosure': 'inclosure', 'entitle': 'intitle'}
SPELLRX = re.compile(r'(?<![\w-])(%s)(?![\w-])' % '|'.join(sorted({k[0].upper() + k[1:] for k in SPELL} | set(SPELL), key=len, reverse=True)))


def spell(h, uid):
    def one(m):
        w = m.group(1); new = SPELL.get(w) or SPELL[w[0].lower() + w[1:]]
        if w[0].isupper(): new = new[0].upper() + new[1:]
        report['spelling of the print restored'].append((uid, w, new)); return new
    return ''.join(one_part if one_part.startswith('<') else SPELLRX.sub(one, one_part) for one_part in re.split(r'(<[^>]*>)', h))

TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)
# Lobban's notes on the readings of 1760 and 1767 (his variant notes): kept apart for the variants layer
# (tools/transcription/keq_variants.py), each with a mark on the sentence it speaks of. VA, VB delimit a mark in the working text.
VARRX = re.compile(r'\b(first|second)\b[^.]{0,40}\beditions?\b|\b(1760|1767) edition|\bAppendix\b')
VA, VB = '\ue010', '\ue011'
VARNOTES = []


def norm(t):
    t = unicodedata.normalize('NFC', t)
    return t.replace('\u200a', '').replace('\u2009', ' ').replace('\xa0', ' ').replace('\u2002', ' ').replace('\u2003', ' ')


def clean_head(h):
    h = re.sub(r'<note\b.*?</note>', '', h, flags=re.S); h = re.sub(r'<ref\b.*?</ref>', '', h, flags=re.S)
    h = html.unescape(re.sub(r'<[^>]+>', '', h)); h = re.sub(r'\s*\[[^\[\]]*\]', '', h)
    return re.sub(r'\s+', ' ', norm(h)).strip()


class Para:
    def __init__(self, target, page):
        self.target = target; self.start = page; self.end = page; self.items = []; self.notes = []

    def text(self): return ''.join(x[1] for x in self.items if x[0] == 'c')


def cut_lobban(nh, uid=''):
    """Lobban's additions in a note of Kames: every [ … ] is cut, innermost first. A bracket that runs on from a word ("Vern[on]",
    "leg[em] Aquil[iam (the Lex Aquilia), D 9.2.2.pr.]") expands one of Kames's abbreviations: the cut gives back the abbreviation
    with its full stop ("Vern.", "leg. Aquil."), unless a full stop or a letter follows. A bracket that holds another may hold
    words of Kames's as well ("[De condict[ione] indeb[iti] (On the condictio …)]"): those are listed for the check."""
    depth = 0; start = []
    for k, c in enumerate(nh):
        if c == '[': start.append(k)
        elif c == ']' and start:
            st = start.pop()
            if '[' in nh[st + 1:k]: report['bracket holding a bracket (check)'].append((uid, re.sub(r'<[^>]+>', '', nh[st:k + 1])[:120]))
    while True:
        m = re.search(r'\[[^\[\]]*\]', nh)
        if not m: break
        before = re.sub(r'(?:<[^>]*>)+$', '', nh[:m.start()]); after = re.sub(r'^(?:<[^>]*>)+', '', nh[m.end():])
        report['Lobban bracket cut from a note'].append(m.group().strip()[:90])
        if before[-1:].isalpha():
            stop = '' if after[:1] == '.' or after[:1].isalpha() else '.'
            if stop: report['abbreviation restored'].append((uid, re.sub(r'<[^>]+>', '', before)[-12:] + '.'))
            nh = nh[:m.start()] + stop + nh[m.end():]
        else:
            k = m.start()
            while k > 0 and nh[k - 1].isspace(): k -= 1
            nh = nh[:k] + nh[m.end():]
    if '[' in nh or ']' in nh: report['bracket left in a note'].append((uid, nh[:200]))
    nh = re.sub(r'\s+([,.;:])', r'\1', nh)
    nh = re.sub(r'\.\.', '.', nh)
    return re.sub(r'\s+', ' ', nh).strip()


def parse():
    s = open(os.path.join(W, 'oll', XML), encoding='utf-8').read()
    a = s.find('<div type="section" id="%s_div_015">' % PRE); b = s.find('<index HTML="no" id="%s_index_001">' % PRE)
    c = s.find('<div type="section" id="%s_div_113">' % PRE); d = s.find('<div type="section" id="%s_div_114">' % PRE)
    e = s.find('<div type="toc" HTML="no" id="%s_div_115">' % PRE); f = s.find('<div type="appendix" id="%s_div_117">' % PRE)
    assert 0 < a < b < c < d < e < f
    x = s[a:b] + s[c:d] + s[e:f]
    paras = []; cur = [None]; target = [None]; page = [None]; ital = [0]; sc = [0]; divstack = []
    note = [None]; in_head = [None]; histack = []; verse = [False]; lfpage = [None]
    heads = collections.defaultdict(str); labels = collections.defaultdict(str)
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
        if cur[0] is None:
            if not ch.strip(): return
            para()
        cur[0].items.append(('c', ch, bool(ital[0])))

    def did_now():
        return next((d for d in reversed(divstack) if d), None)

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
        m = re.match(r'<(/?)([\w:-]+)([^>]*?)(/?)>', t, re.S)
        cl, tag, attrs, selfc = m.group(1), m.group(2), m.group(3), m.group(4)
        at = dict(re.findall(r'(\w+)\s*="([^"]*)"', attrs))
        if tag == 'pb':
            if at.get('ed') == 'current': lfpage[0] = at.get('n')
            if at.get('ed') != 'orig': continue
            n = at['n']
            if not selfc:
                while not toks[k].startswith('</pb'): k += 1
                k += 1
            book = target[0][0] if target[0] else None
            if book in FIXED_PAGE:   # a page reference of Lobban's, written as a break: kept as text for FIX
                for ch in '<%s>' % n: emit(ch)
                report['page mark kept as text (a cross-reference)'].append((book, n)); continue
            page[0] = n
            if note[0] is not None:   # the note runs on to the next page: the page joins the unit's pages, without a mark
                p = note[0]['cur'] or para(); note[0]['cur'] = p; p.items.append(('pb', n))
            elif in_head[0] is not None:
                report['page break inside a heading'].append(n)
            elif cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('pb', n))
            elif cur[0] is not None: cur[0].start = n
            continue
        if tag == 'div':
            if cl:
                if divstack: divstack.pop()
                continue
            did = at.get('id', '')[-3:] if at.get('id', '').startswith(PRE + '_div_') else None
            divstack.append(did)
            if did in MAP:
                close(); target[0] = MAP[did] + (did,)
                book = target[0][0]
                if book in UNNUM: page[0] = None
                if did in INIT: page[0] = INIT[did]
                if book in FIXED_PAGE: page[0] = FIXED_PAGE[book]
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
            if re.fullmatch(r'\d+', lab):
                report['Lobban notes dropped'].append(lab)
                body = re.sub(r'<label[^>]*>.*?</label>', '', inner, count=1, flags=re.S)
                txt = re.sub(r'\s+', ' ', norm(html.unescape(re.sub(r'<[^>]+>', '', body)))).strip()
                if VARRX.search(txt) and target[0]:
                    vid = 'L%03d' % (len(VARNOTES) + 1)
                    rec = {'id': vid, 'lfPage': lfpage[0], 'label': lab, 'text': txt, 'book': target[0][0], 'chap': target[0][1],
                           'where': 'heading' if in_head[0] is not None else 'note' if note[0] is not None else 'text', 'did': target[0][2]}
                    VARNOTES.append(rec)
                    if in_head[0] is None:
                        if note[0] is not None:
                            q = note[0]['cur'] or para(); note[0]['cur'] = q; q.items.append(('var', vid))
                        else:
                            if cur[0] is None: para()
                            cur[0].items.append(('var', vid))
                continue
            if in_head[0] is not None:
                report['note on a heading dropped (Lobban)'].append(html.unescape(re.sub(r'<[^>]+>', '', inner))[:70]); continue
            if lab not in ('*', '†', '‡', '§', '||', '**', '††', 'a', 'b'): report['note with an odd label'].append(lab)
            inner = re.sub(r'<label[^>]*>.*?</label>', '', inner, count=1, flags=re.S)
            n = {'mark': lab, 'paras': [], 'cur': None}
            if cur[0] is None: para()
            cur[0].notes.append(n); cur[0].items.append(('note', len(cur[0].notes) - 1))
            n['saved'] = (ital[0], sc[0]); ital[0] = sc[0] = 0; note[0] = n
            toks[k:k] = TOK.findall(inner) + ['<!--endnote-->']
            continue
        if tag == 'ref':
            book = target[0][0] if target[0] else None
            if at.get('type') == 'tocpage' and book in ('Cn60', 'Cn67'): continue   # Kames's pages of 1760 and 1767: kept
            if at.get('type') == 'tocpage' and book == 'Cn' and not cl: emit('\ue000')   # LF's pages: 1778's put in their place
            if at.get('type') in ('footnote', 'tocpage') and not selfc and not cl:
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
            elif r == 'sup': report['superscript kept as text'].append(toks[k][:20])
            continue
        if tag == 'label':
            if note[0] is not None: continue
            body = []; depth = 1
            while True:
                y = toks[k]; k += 1
                if re.match(r'<label\b', y): depth += 1
                elif y.startswith('</label'):
                    depth -= 1
                    if not depth: break
                body.append(y)
            inner = ''.join(body)
            if target[0] and target[0][0] in CONTENTS:
                for ch in clean_head(inner).upper() + ' ': emit(ch)
                continue
            d = did_now()
            if d in MAP and not labels[d]: labels[d] = clean_head(inner)
            continue
        if tag == 'trailer':   # END OF THE FIRST VOLUME
            if not cl:
                while not toks[k].startswith('</trailer'): k += 1
                k += 1
            continue
        if tag == 'head':
            if note[0] is not None: continue
            if not cl: close(); in_head[0] = []; continue
            ht = re.sub(r'\s+', ' ', ''.join(in_head[0])).strip(); in_head[0] = None
            d = did_now()
            if d in MAP and not heads[d]: heads[d] = re.sub(r'\s*\[[^\[\]]*\]', '', ht).strip()
            report['heads'].append((d, ht)); close(); continue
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
        if tag in ('signed', 'dateline', 'salute', 'opener', 'closer'):
            if note[0] is None: close()
            continue
        if tag in ('p', 'item', 'cit', 'list', 'bibl'):
            if note[0] is not None:
                if tag == 'p' and not cl and note[0]['cur'] is not None and note[0]['cur'].text().strip(): note[0]['cur'] = None
                continue
            if target[0] and target[0][0] in CONTENTS:
                # Lobban's lines in the contents of 1760 and 1767: his note on them, and the pages of 1778 he gives in italics
                if tag == 'p' and not cl and re.match(r'<hi rend="ital">', toks[k]) and re.match(r'\s*(i|ii): |The numbers', toks[k + 1]):
                    report['Lobban line cut from the old contents'].append(toks[k + 1][:30])
                    while not toks[k].startswith('</p'): k += 1
                    k += 1; continue
                if tag in ('item', 'p') and not cl and cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('br',))
                continue
            if tag == 'p' and verse[0]: continue
            if not cl or tag in ('p', 'item'): close()
            continue
        if tag in ('figure', 'resource', 'figcaption', 'quote', 'date', 'div-meta', 'authors', 'DistinctAuthor', 'PersonName',
                   'PersonNameInverted', 'addressees', 'Addressee'):
            if tag == 'div-meta' and not cl:
                while not toks[k].startswith('</div-meta'): k += 1
                k += 1
            continue
        report['tag'].append(tag)
    close()
    return paras, heads, labels


paras, heads, labels = parse()

# ---------- titles ----------
TITLES = {'PD': 'Preliminary Discourse, being an Investigation of the Moral Laws of Society (2nd ed., 1767)',
          'NB': 'Notandum Bene (2nd ed., 1767)', 'Tit1': 'Title page, vol. I', 'Ded': 'Letter to Lord Mansfield',
          'Pref2': 'Preface to the second edition', 'Pref3': 'Preface to the present edition', 'Cn': 'Contents',
          'Gl': 'Explanation of some Scotch law terms used in this work', 'In': 'Introduction', 'Tit2': 'Title page, vol. II',
          'Pr': 'Principles founded on in this work', 'Cn60': 'Contents of the first edition (1760)',
          'Cn67': 'Contents of the second edition (1767)'}


def cap(lab):
    """CHAPTER IV -> Chapter IV; ARTICLE I. -> Article I; Part I stays."""
    lab = lab.strip().rstrip('.')
    m = re.fullmatch(r'([A-Za-z]+)\s+([IVXL]+)', lab)
    return '%s %s' % (m.group(1).capitalize(), m.group(2)) if m else lab.capitalize() if lab.isupper() else lab


titles = dict(TITLES)
for d, (book, chap) in MAP.items():
    if book in TITLES: continue
    lab, hd = labels.get(d, ''), heads.get(d, '')
    lab = re.sub(r'\s*\[[^\[\]]*\]', '', lab)
    if d == '021': lab = 'CHAPTER VI'   # the 1767 print reads CHAP. V.; Lobban supplies [I]
    if d == '084': lab = ''             # the label "2." is Lobban's note mark
    t = ('%s. %s' % (cap(lab), hd) if lab else hd).strip()
    if t.isupper(): t = t.capitalize()
    t = t.replace('Conclusion of book ii', 'Conclusion of Book II').replace('Appendix to chapter viii', 'Appendix to Chapter VIII').replace('Book iii', 'Book III')
    key = '%s.%s' % (book, chap) if book in CHAPTERED else book
    titles[key] = t
titles['PD.0'] = 'Preliminary Discourse, being an Investigation of the Moral Laws of Society'

# ---------- OCR: the leaves of the three films ----------
def owords(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)-\s+(\w)', r'\1\2', t)
    return re.findall(r'[a-z]+', t)


def leaves(vol):
    x = open(os.path.join(W, 'ia', VOLS[vol] + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = []
    for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
        out.append(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p)))
    return out


def pairs(ws): return {(a, b) for a, b in zip(ws, ws[1:])}


RAW = {v: leaves(v) for v in VOLS}
LP = {v: [pairs(owords(t)) for t in RAW[v]] for v in VOLS}
LW = {v: [set(owords(t)) for t in RAW[v]] for v in VOLS}

# the words of each numbered page, from the text (not the notes), by volume
pagew = {v: collections.OrderedDict() for v in VOLS}
for p in paras:
    if p.target is None: continue
    v = vol_of(p.target[0]); pg = p.start
    for it in p.items:
        if it[0] == 'pb': pg = it[1]
        elif it[0] == 'c' and pg is not None and p.target[0] not in UNNUM:
            pagew[v].setdefault(pg, []).append(it[1])
leaf_of = {}; lo_hi = {}
for v in VOLS:
    # each page on the leaf that shares most word pairs with it: near the last placed page (0.15 at least), or anywhere (0.3 at
    # least) at the first page, after a jump in the numbers, or after three weak pages
    lf = {}; prev = None; prevn = None; weak = 0; low = []; order = list(pagew[v])
    for pg in order:
        ws = pairs(owords(''.join(pagew[v][pg])))
        if not ws: continue
        jump = prevn is None or not (pg.isdigit() and prevn.isdigit() and 0 < int(pg) - int(prevn) <= 3)
        glob = prev is None or jump or weak >= 3
        cand = range(len(LP[v])) if glob else range(max(0, prev - 2), min(len(LP[v]), prev + 12))
        best = max((len(ws & LP[v][c]) / len(ws), c) for c in cand)
        if best[0] < (0.3 if glob else 0.15): low.append((pg, round(best[0], 2), best[1])); weak += 1; continue
        lf[pg] = best[1]; prev = best[1]; prevn = pg; weak = 0
    # a page whose leaf the djvu OCR reads as noise (vol. I pp. 104, 108, 256; vol. II p. 1): the leaf between its placed
    # neighbours that shares most word pairs with the Tesseract OCR of the leaves (tools/transcription/keq_tess.py), 0.3 at least
    for i, pg in enumerate(order):
        if pg in lf: continue
        ws = pairs(owords(''.join(pagew[v][pg])))
        a = next((lf[q] for q in reversed(order[:i]) if lf.get(q) is not None), None)
        b = next((lf[q] for q in order[i + 1:] if lf.get(q) is not None), None)
        sc = []
        for c in range((a + 1) if a is not None else max(0, b - 4), b if b is not None else a + 4):
            f = os.path.join(W, 'tess', v, '%d.txt' % c)
            if ws and os.path.exists(f): sc.append((len(ws & pairs(owords(open(f, encoding='utf-8').read()))) / len(ws), c))
        if sc and max(sc)[0] >= 0.3:
            lf[pg] = max(sc)[1]; report['%s pages placed by the Tesseract OCR' % v].append((pg, max(sc)[1], round(max(sc)[0], 2)))
    for i, pg in enumerate(order):
        if pg in lf: continue
        a = next((lf[q] + (i - j) for j, q in reversed(list(enumerate(order[:i]))) if lf.get(q) is not None), None)
        if a is None: a = next((lf[q] - (j - i) for j, q in enumerate(order) if j > i and lf.get(q) is not None), None)
        lf[pg] = a; report['%s pages placed between neighbours' % v].append((pg, a))
    leaf_of[v] = lf
    vals = [x for x in lf.values() if x is not None]
    lo_hi[v] = (min(vals), max(vals))
    report['%s pages placed' % v] = len(lf)
    report['%s pages with a weak OCR match' % v] = low
    report['%s leaf steps other than 1' % v] = [(a, lf[a], b, lf[b]) for a, b in zip(order, order[1:]) if lf.get(a) is not None and lf.get(b) is not None and lf[b] - lf[a] != 1]

# ---------- units ----------
units = []
bytarget = collections.OrderedDict()
for p in paras:
    if p.target is None: report['paragraph outside the map'].append(p.text()[:60]); continue
    if not p.text().strip() and not p.notes: continue
    bytarget.setdefault(p.target[:2], []).append(p)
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
        if book in SINGLE: uid = book
        elif book in CHAPTERED: uid = '%s.%s.%d' % (book, chap, n)
        else: uid = '%s.%d' % (book, n)
        units.append({'id': uid, 'book': book, 'chap': chap, 'para': '0' if book in SINGLE else str(n), 'kind': KIND.get(book, 'section'),
                      'paras': g, 'vol': vol_of(book)})

# ---------- vocabulary for the hyphens at page breaks ----------
# a page break is \x02 here: a hyphen at a break is not counted as a compound
def marked(p): return ''.join(x[1] if x[0] == 'c' else '\x02' if x[0] == 'pb' else ' ' for x in p.items)


ALLTXT = ' '.join(marked(p) for p in paras) + ' ' + ' '.join(marked(q) for p in paras for n in p.notes for q in n['paras'])
HYPH = collections.Counter(m.group().lower() for m in re.finditer(r'[A-Za-z]+-[A-Za-z]+', ALLTXT))
WORDS = collections.Counter(w.lower() for w in re.findall(r'[A-Za-z]+', re.sub(r'[A-Za-z]+-?\s*\x02\s*[A-Za-z]+', ' ', ALLTXT)))
KEEP_HYPHEN = set()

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
            elif x[0] == 'var': out.append(VA + x[1] + VB)
    flush()
    return ''.join(out)


def roman(n):
    out = ''
    for v, s_ in ((1000, 'm'), (900, 'cm'), (500, 'd'), (400, 'cd'), (100, 'c'), (90, 'xc'), (50, 'l'), (40, 'xl'), (10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')):
        while n >= v: out += s_; n -= v
    return out


def hyph(m):
    """A word the XML splits at a page break with a hyphen ("fol-<pb>lowing") is joined, unless the joined form stands nowhere else
    in the text and either the hyphened form does or both parts are words ("marriage-settlement", "where-ever")."""
    a, mid, n, mid2, b = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
    j, h = (a + b).lower(), (a + '-' + b).lower()
    if (not WORDS[j] and (HYPH[h] or (WORDS[a.lower()] and WORDS[b.lower()]))) or h in KEEP_HYPHEN:
        report['hyphen kept at a page break (compound)'].append(a + '-' + b); return '%s-%s\x00PB%s\x00%s%s' % (a, mid, n, mid2, b)
    report['hyphen at a page break joined'].append(a + b); return '%s%s\x00PB%s\x00%s%s' % (a, mid, n, mid2, b)


HYRX = re.compile(r'([A-Za-z]+)-\s*((?:</i>)?)\s*\x00PB([^\x00]+)\x00\s*((?:<i>)?)([A-Za-z]+)')   # "<i>fiducia-</i> <pb><i>rius</i>"


def ocr_breaks(h, vol, lo, hi):
    """Page breaks in a unit on unnumbered pages, from the OCR: each word goes to a leaf of lo..hi (in order, a leaf change costing
    one word pair) that has its pair with the next word; a break goes before the first word of each new leaf. Returns the html
    with \\x00PB[leaf]\\x00 marks, the first leaf and the share of pairs found."""
    mask = re.sub(r'<[^>]*>|\x00[^\x00]*\x00|&\w+;', lambda m: ' ' * len(m.group()), h)
    ws = [(m.start(), m.group().lower().replace('s', 'f')) for m in re.finditer(r'[A-Za-z]+', mask)]
    L = list(range(lo, min(hi, len(LP[vol]))))
    if len(ws) < 2: return h, lo, 0
    pair = [[1 if (ws[i][1], ws[i + 1][1]) in LP[vol][c] else 0 for c in L] for i in range(len(ws) - 1)] + [[0] * len(L)]
    hit = [[pair[i][k] + (0.5 if len(ws[i][1]) > 3 and ws[i][1] in LW[vol][c] else 0) for k, c in enumerate(L)] for i in range(len(ws))]
    NEG = -10 ** 9; PEN = 1
    best = [hit[0][:]]; back = [[None] * len(L)]
    for i in range(1, len(ws)):
        prev = best[-1]; row = []; br = []
        run = NEG; arg = None   # the best earlier leaf (strictly lower index)
        for k in range(len(L)):
            stay = prev[k]
            if run - PEN > stay: v, f = run - PEN, arg
            else: v, f = stay, k
            row.append(v + hit[i][k]); br.append(f)
            if prev[k] > run: run, arg = prev[k], k
        best.append(row); back.append(br)
    k = max(range(len(L)), key=lambda k: best[-1][k]); path = [k]
    for i in range(len(ws) - 1, 0, -1):
        k = back[i][k]; path.append(k)
    path.reverse()
    score = sum(pair[i][path[i]] for i in range(len(ws))) / max(1, len(ws) - 1)
    out = []; last = 0
    for i in range(1, len(ws)):
        if path[i] != path[i - 1]:
            j = ws[i][0]
            while j > 0 and h[j - 1] == '>':   # before the tags that open the word
                j = h.rfind('<', 0, j)
            out.append(h[last:j]); out.append('\x00PB[%d]\x00' % (L[path[i]] + 1)); last = j
    out.append(h[last:])
    return ''.join(out), L[path[0]], score


MARKRX = re.compile(VA + r'(L\d+)' + VB)
STOP = '\ue012'
TAGRX = re.compile(r'(<span class="pb"[^>]*>[^<]*</span>|<span class="para"></span>|<[^>]+>|%s)' % STOP)


def wrap_vars(h, uid, part):
    """Each mark of a variant note of Lobban's becomes a v73 span on the sentence that ends at it: back to the last full stop,
    question or exclamation mark before it (the one at the mark aside), the start of the paragraph or the last mark."""
    while True:
        m = MARKRX.search(h)
        if not m: break
        vid = m.group(1); end = m.start()
        toks = TAGRX.split(h[:end])
        # visible characters, back from the mark
        k = len(toks) - 1; start_tok = 0; start_off = 0; seen = ''
        found = False
        while k >= 0 and not found:
            t = toks[k]
            if TAGRX.fullmatch(t or ' ') and t:
                if t == STOP or t == '<span class="para"></span>': start_tok, start_off, found = k + 1, 0, True
            else:
                for j in range(len(t) - 1, -1, -1):
                    ch = t[j]
                    if ch in '.?!' and seen.strip() and re.match(r'\s', (t[j + 1:] + ' ')[0]):
                        start_tok, start_off, found = k, j + 1, True; break
                    seen = ch + seen
            k -= 1
        pre = ''.join(toks[:start_tok]) + (toks[start_tok][:start_off] if start_tok < len(toks) else '')
        seg = ''.join(toks[start_tok:])[start_off:] if start_tok < len(toks) else ''
        lead = re.match(r'\s*', seg).group(); seg = seg[len(lead):]
        out = []
        for t in TAGRX.split(seg):
            if not t: continue
            if TAGRX.fullmatch(t) or not t.strip(): out.append(t)
            else: out.append('<span class="v73" data-v="%s">%s</span>' % (vid, t))
        if not seg.strip(): report['variant mark with no sentence before it'].append((uid, vid))
        VARAT[vid] = (uid, part)
        h = pre + lead + ''.join(out) + STOP + h[m.end():]
    h = h.replace(STOP, '')

    def flip(m):   # italics inside a mark, as the viewer writes them: <span class="v73"><i>…</i></span>
        out = []
        for t in re.split(r'(<span class="v73" data-v="[^"]+">[^<]*</span>)', m.group(1)):
            if not t: continue
            mm = re.fullmatch(r'(<span class="v73" data-v="[^"]+">)([^<]*)</span>', t)
            out.append('%s<i>%s</i></span>' % (mm.group(1), mm.group(2)) if mm else '<i>%s</i>' % t)
        return ''.join(out)
    return re.sub(r'<i>((?:(?!</i>).)*?<span class="v73"(?:(?!</i>).)*?)</i>', flip, h)


VARAT = {}
sections = []; last_unnum = {}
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
    h = re.sub(r' *\x00P\x00 *', '\x00P\x00', h); h = re.sub(r'(\x00P\x00)+', '\x00P\x00', h)
    h = re.sub(r'  +', ' ', h)
    # Lobban's square brackets in the text
    for mm in re.finditer(r'\s*\[[^\[\]<>\x00]*\]', h): report['Lobban bracket cut from the text'].append((u['id'], mm.group().strip()))
    h = re.sub(r'\s*\[[^\[\]<>\x00]*\]', '', h)
    nrecs = []; note_pages = []
    for n in notes:
        nitems = []
        for i, q in enumerate(n['paras']):
            if i: nitems.append(('c', ' ', False))
            nitems += q.items
        nh = re.sub(r'\s+', ' ', build(nitems)).replace('\x00P\x00', ' / ').strip()
        nh = HYRX.sub(hyph, re.sub(r'</i>-(\s*\x00PB)', r'-</i>\1', nh))
        for mm in re.finditer(r'\x00PB([^\x00]*)\x00', nh):
            if re.sub(r'<[^>]*>|\s', '', nh[mm.end():]): note_pages.append(mm.group(1))   # not a break at the very end of the note
        nh = re.sub(r'\x00PB[^\x00]*\x00', '', nh)
        nh = re.sub(r'\s*<i>\s*</i>\s*$', '', nh).strip()
        nh = cut_lobban(nh, u['id'])
        nh = re.sub(r'<i>\s*</i>', '', nh).strip()
        if not nh: report['note empty after the cut'].append(u['id'])
        nrecs.append({'mark': n['mark'], 'html': nh})
    # Lobban writes a comma between two note calls ("land.†,a", "witnesses.‡,12"): not the print's
    rx = re.compile(r'(\x00N\d+\x00|[.;:?!](?:</i>)?)\s*,(?=\x00N|%s|\s*(?:\x00P\x00|\x00PB|$))' % VA)
    for mm in rx.finditer(h): report['comma after a note call cut'].append((u['id'], re.sub(r'[\x00\ue010\ue011]', '|', h[max(0, mm.start() - 25):mm.end() + 12])))
    h = rx.sub(r'\1', h)
    h = re.sub(r'\x00N\d+\x00', '', h)
    h = HYRX.sub(hyph, re.sub(r'</i>-(\s*\x00PB)', r'-</i>\1', h))   # "<i>qua</i>-<pb><i>si</i>"
    pages = []; vol = u['vol']; lf = leaf_of.get(vol, {})

    def add(tok, leaf, printed=None):
        if leaf is None and re.fullmatch(r'\d+', tok):
            n = int(tok)
            leaf = lf[str(n - 1)] + 1 if lf.get(str(n - 1)) is not None else (lf[str(n + 1)] - 1 if lf.get(str(n + 1)) is not None else None)
        pages.append({'vol': vol, 'scan': leaf + 1 if leaf is not None else 0, 'printed': printed if printed is not None else tok,
                      'leaf': leaf if leaf is not None else 0, 'tok': tok})

    def unnum(leaf):
        return roman(leaf + 1) if u['book'] in ROMAN_FRONT else '[%d]' % (leaf + 1)
    if u['book'] in UNNUM:
        lo, hi = lo_hi[vol]
        if u['book'] == 'Pr': win = (max(PR_FIRST, last_unnum.get(vol, 0)), len(LP[vol]))
        else: win = (last_unnum.get(vol, 0), lo)
        if u['book'] in ('Tit1', 'Tit2'):   # the title leaf of each film (the OCR of the title is noise)
            first, scr = 2, 1
        else: h, first, scr = ocr_breaks(h, vol, *win)
        if scr < 0.3: report['unnumbered unit with a weak OCR match'].append((u['id'], round(scr, 2), first))
        report['unnumbered units: leaves'].append((u['id'], first, re.findall(r'\x00PB\[(\d+)\]\x00', h)))
        add('[%d]' % (first + 1), first, unnum(first))
        last_unnum[vol] = max([first] + [int(x) - 1 for x in re.findall(r'\x00PB\[(\d+)\]\x00', h)])
    elif vol is None: report['unit without a copy to link'].append(u['id'])
    else:
        if pg is None: report['unit without a page'].append(u['id']); add('', None)
        else: add(pg, lf.get(pg))

    def pbsub(m):
        t = m.group(1)
        if t.startswith('['): lv = int(t[1:-1]) - 1; add(t, lv, unnum(lv))
        else: add(t, lf.get(t))
        q = pages[-1]
        return '<span class="pb" data-pg="%s:%d"> p. %s </span>' % (vol, q['scan'], q['printed'])
    h = re.sub(r'\x00PB([^\x00]+)\x00', pbsub, h)
    for t in note_pages: add(t, lf.get(t)); report['page of a note that runs on'].append((u['id'], t))
    h = re.sub(r' +', ' ', h)
    h = re.sub(r' (<span class="pb"[^>]*>[^<]*</span>) ', r' \1', h)   # one space between the words, before the break (FORMAT.md)
    h = h.replace('\x00P\x00', '<span class="para"></span>')
    h = re.sub(r'\s*(<span class="para"></span>)\s*', r'\1', h)
    h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*(<span class="para"></span>)', r'\2\1', h).strip()
    h = re.sub(r'^(<span class="para"></span>)+', '', h)
    m_end = re.search(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*$', h)
    if m_end and pages:
        k = h[m_end.start():].count('class="pb"')
        h = h[:m_end.start()]; pages.pop(); report['page break at the end of a unit, moved on'].append(u['id'])
    m_beg = re.match(r'(<span class="para"></span>)*<span class="pb"[^>]*>[^<]*</span>', h)
    if m_beg: report['page break at the start of a unit'].append(u['id'])
    seen = set(); pages[:] = [q for q in pages if not (q['tok'] in seen or seen.add(q['tok']))]
    for q in pages:
        del q['tok']
        q['z'] = 'https://archive.org/details/%s/page/n%d/mode/1up' % (VOLS[q['vol']], q['leaf'])
    for q in pages:
        if q['printed'] and not q['scan']: report['page without a leaf'].append((u['id'], q['printed']))
    if vol in ('I', 'II') and '--nofix' not in sys.argv:
        h = spell(h, u['id'])
        for n in nrecs: n['html'] = spell(n['html'], u['id'])
    for kk, old, new in (FIX + MISPRINTS + STOPS if '--nofix' not in sys.argv else []):
        if kk == u['id']:
            where = [k for k, x in enumerate([h] + [n['html'] for n in nrecs]) if old in x]
            assert len(where) == 1 and ([h] + [n['html'] for n in nrecs])[where[0]].count(old) == 1, (kk, old)
            if where[0] == 0: h = h.replace(old, new)
            else: nrecs[where[0] - 1]['html'] = nrecs[where[0] - 1]['html'].replace(old, new)
            report['misprint of the print restored' if (kk, old, new) in MISPRINTS else 'stop of the print restored' if (kk, old, new) in STOPS
                   else 'slip of the XML corrected'].append((kk, old, new))
    h = wrap_vars(h, u['id'], 't')
    for k, n in enumerate(nrecs): n['html'] = wrap_vars(n['html'], u['id'], 'n%d' % k)
    sections.append({'id': u['id'], 'book': u['book'], 'chap': u['chap'], 'para': u['para'], 'kind': u['kind'], 'html': h, 'notes': nrecs,
                     'pages': pages, 'margin': '', 'citedBy': []})

# the contents of 1778: LF gives its own pages; each line takes the 1778 page of the first unit of its division, in order
BODY = [MAP[d] for d in sorted(MAP) if '030' <= d <= '112' and MAP[d][0] != 'Tit2']
first = {}
for x in sections: first.setdefault((x['book'], x['chap']), x)
cn = next(x for x in sections if x['id'] == 'Cn')
assert cn['html'].count('\ue000') == len(BODY), (cn['html'].count('\ue000'), len(BODY))
it = iter(BODY)
cn['html'] = re.sub('\ue000', lambda m: first[next(it)]['pages'][0]['printed'], cn['html'])
report['contents lines given their 1778 page'] = len(BODY)
if '--nofix' not in sys.argv:
    assert len(report['slip of the XML corrected']) == len(FIX), set(f[:2] for f in FIX) - set(r[:2] for r in report['slip of the XML corrected'])
    assert len(report['misprint of the print restored']) == len(MISPRINTS) and len(report['stop of the print restored']) == len(STOPS)
ids = [s['id'] for s in sections]
dup = [k for k, v in collections.Counter(ids).items() if v > 1]
assert not dup, dup
# heading units: a division whose heading carries a variant note of Lobban's gets its heading as a unit (number 0), on the page of
# the division's first unit, and the note is placed on it. The heading as printed: the label (SECTION III) and the head, in italics
# as the XML has it; "NOTANDUM BENE." with the stop of the 1767 print (ECCO-TCP, the Tesseract OCR of its leaf)
for v in VARNOTES:
    if v['where'] != 'heading': continue
    d = v['did']; book, chap = MAP[d]
    hid = '%s.%s.0' % (book, chap) if book in CHAPTERED else '%s.0' % book
    assert (book, chap) in first and not any(x['id'] == hid for x in sections), (v['id'], hid)
    lab = labels.get(d, ''); hd = heads[d]
    if lab: h = '%s. <i>%s</i>' % (lab.rstrip('.'), ''.join(ESC.get(c, c) for c in hd))
    else: h = ''.join(ESC.get(c, c) for c in hd) + ('' if hd.endswith('.') else '.')
    h = wrap_vars(h + VA + v['id'] + VB, hid, 't')
    f = first[(book, chap)]
    sections.insert(sections.index(f), {'id': hid, 'book': book, 'chap': chap, 'para': '0', 'kind': 'heading', 'html': h, 'notes': [],
                                         'pages': [dict(f['pages'][0])] if f['pages'] else [], 'margin': '', 'citedBy': []})
    report['heading unit with a variant note'].append((hid, v['id'], re.sub(r'<[^>]+>', '', h)))
os.makedirs(OUT, exist_ok=True)
# the variant notes: their unit (a note on a heading goes to its heading unit)
for v in VARNOTES:
    if v['id'] in VARAT: v['unit'], v['part'] = VARAT[v['id']]; v['placed'] = True
    else:
        v['unit'] = first[(v['book'], v['chap'])]['id'] if (v['book'], v['chap']) in first else None; v['placed'] = False
        report['variant note not placed'].append((v['id'], v['where'], v['unit']))
assert all('\ue010' not in x['html'] and all('\ue010' not in n['html'] for n in x['notes']) for x in sections)
report['variant notes of Lobban'] = len(VARNOTES)
json.dump({'sections': sections, 'titles': titles, 'rows': [], 'lobbanVariants': VARNOTES}, open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rep = {k: v for k, v in report.items()}
rep['Lobban notes dropped'] = len(report['Lobban notes dropped'])
json.dump(rep, open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
LN = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in sections)
print(len(sections), 'units', 'notes', sum(len(x['notes']) for x in sections), 'page breaks', sum(x['html'].count('class="pb"') for x in sections))
print(dict(collections.Counter(x['book'] for x in sections)))
print('length min/median/max', LN[0], LN[len(LN) // 2], LN[-1])
for k, v in rep.items():
    if k == 'heads': continue
    print(' ', k, len(v) if isinstance(v, (list, dict)) else v, (v[:10] if isinstance(v, list) else ''))
