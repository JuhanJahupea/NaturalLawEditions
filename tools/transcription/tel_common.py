# tel_common.py: the editions made from Liberty Fund's Education for Life (Turnbull, ed. Stewart and Wood, 2014; OLL title 2830), shared
# by tools/transcription/tel_data.py, tel_qc.py, tel_edition.py, tel_reuse.py, tel_slips.py, tel_gloss.py and tools/convert_turnbull_life.py.
# The plan: editions/turnbull-correspondence-1718/provenance/PLAN.md. One edition for each printed work, one for the letters, one
# for the manuscript treatise; the two Latin graduation theses are left out (no copy of the Latin is open).
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'turnbull_life')
XML = os.path.join(W, 'oll', 'Turnbull_1640.xml')
LF = 'ed. M. A. Stewart and Paul Wood, Education for Life (Liberty Fund 2014)'

# edition id -> metadata. vol: the volume key of the pages; ia: the archive.org item of the page links (the base print); qc: the items
# read for the QC (the base first); first: the year of the first printing, where the base is a later one.
EDS = {
    'turnbull-correspondence-1718': {
        'short': 'Correspondence, 1718–1741', 'menu': 'Turnbull, Correspondence 1718–1741', 'date': '1718–1741',
        'title': 'Correspondence, 1718–1741',
        'imprint': 'Manuscripts: British Library, Edinburgh University Library, National Library of Ireland (microfilm); first printed by Stewart and Wood, 2014',
        'vol': '', 'ia': None, 'qc': [],
        'cite': 'Turnbull, Correspondence 1718–1741, %s' % LF},
    'turnbull-religion-of-the-state-1723': {
        'short': 'The Religion of the State · c. 1723', 'menu': 'Turnbull, The Religion of the State c. 1723', 'date': 'c. 1723',
        'title': 'The Religion of the State',
        'imprint': 'Manuscript: Aberdeen University Library, MS 3107/6/14; first printed by Stewart and Wood, 2014',
        'vol': 'MS', 'ia': None, 'qc': [],
        'cite': 'Turnbull, The Religion of the State (MS, c. 1723), %s' % LF},
    'turnbull-miracles-1739': {
        'short': 'Philosophical Enquiry concerning Miracles · 1739', 'menu': 'Turnbull, Miracles and Doctrines of Jesus Christ 1739', 'date': '1739', 'first': '1731',
        'title': 'A Philosophical Enquiry concerning the Connexion between the Miracles and Doctrines of Jesus Christ. In which Miracles are '
                 'considered in a new Light; and it is proved that the Works Jesus Christ performed to evince the Truth of his Doctrines, are a '
                 'natural, proper, and full Proof of them, in the strictest and most philosophical Sense of Proof or Evidence. The Third Edition. '
                 'To which is added, An Appendix',
        'imprint': "London: printed for R. Willock, at Sir Isaac Newton's-Head in Cornhill, 1739",
        'vol': 'MIR39', 'ia': 'bim_eighteenth-century_a-philosophical-enquiry-_turnbull-george_1739',
        'qc': ['bim_eighteenth-century_a-philosophical-enquiry-_turnbull-george_1739', 'bim_eighteenth-century_a-philosophical-enquiry-_turnbull-george_1732',
               'bim_eighteenth-century_a-philosophical-enquiry-_turnbull-george_1731'],
        'cite': 'Turnbull, A Philosophical Enquiry concerning the Connexion between the Miracles and Doctrines of Jesus Christ (3rd ed., London 1739)'},
    'turnbull-christianity-1732': {
        'short': 'Christianity Neither False nor Useless · 1732', 'menu': 'Turnbull, Christianity Neither False nor Useless 1732', 'date': '1732',
        'title': "Christianity neither false nor useless, tho' not as old as the Creation: or, an Essay to prove the Usefulness, Truth, and "
                 "Excellency of the Christian Religion; and to vindicate Dr Clarke's Discourse concerning the Evidences of Natural and Revealed "
                 "Religion, from the Inconsistencies with which it is charged by the Author of Christianity as old as the Creation",
        'imprint': "London: printed for R. Willock, at Sir Isaac Newton's Head near the Royal Exchange in Cornhill, 1732",
        'vol': 'CHR32', 'ia': 'bim_eighteenth-century_christianity-neither-fal_turnbull-george_1732',
        'qc': ['bim_eighteenth-century_christianity-neither-fal_turnbull-george_1732'],
        'cite': "Turnbull, Christianity Neither False nor Useless, Tho' Not as Old as the Creation (London 1732)"},
    'turnbull-impartial-enquiry-1740': {
        'short': 'Impartial Enquiry into the Moral Character of Jesus Christ · 1740', 'menu': 'Turnbull, Moral Character of Jesus Christ 1740', 'date': '1740',
        'title': 'An Impartial Enquiry into the Moral Character of Jesus Christ: wherein he is considered as a Philosopher. In a Letter to a Friend',
        'imprint': 'London: printed for J. Roberts, near the Oxford-Arms in Warwick-Lane. Sold by A. Dodd without Temple-Bar, and E. Nutt at the Royal Exchange, 1740',
        'vol': 'IMP40', 'ia': 'bim_eighteenth-century_an-impartial-enquiry-int_turnbull-george_1740',
        'qc': ['bim_eighteenth-century_an-impartial-enquiry-int_turnbull-george_1740'],
        'cite': 'Turnbull, An Impartial Enquiry into the Moral Character of Jesus Christ (London 1740)'},
    'turnbull-three-dissertations-1740': {
        'short': 'Three Dissertations: dedication and preface · 1740', 'menu': 'Turnbull, Three Dissertations (dedication, preface) 1740', 'date': '1740',
        'title': 'Three Dissertations; one On the Characters of Augustus, Horace and Agrippa, by the Abbe de Vertot; another On the Gallery of Verres, '
                 'by the Abbe Fraguier; a third On the Nature, Origin and Use of Masks, by Mr. Boindin: the dedication to Richard Mead and the '
                 'preface to the reader',
        'imprint': "London: printed for R. Dodsley, at Tully's Head, in Pall-Mall, 1740",
        'vol': 'TD40', 'ia': 'bim_eighteenth-century_three-dissertations-one_turnbull-george_1740',
        'qc': ['bim_eighteenth-century_three-dissertations-one_turnbull-george_1740', 'threedissertati00turngoog'],
        'cite': 'Turnbull, Three Dissertations (London 1740)'},
    'turnbull-justin-1746': {
        'short': 'Justin, History of the World: the Prefatory Discourse · 1746', 'menu': 'Turnbull, Justin: Prefatory Discourse 1746', 'date': '1746', 'first': '1742',
        'title': 'The History of the World Translated from the Latin of Justin: with some necessary Remarks by way of Notes; and a Prefatory '
                 'Discourse, concerning the Advantages that ought chiefly to be had in view, in reading this or any ancient Historian. The Second '
                 'Edition: the Prefatory Discourse',
        'imprint': 'London: printed for S. Birt, and B. Dod, both in Ave-Mary Lane, 1746',
        'vol': 'JUS46', 'ia': 'bim_eighteenth-century_the-history-of-the-world_justinus-marcus-junianu_1746',
        'qc': ['bim_eighteenth-century_the-history-of-the-world_justinus-marcus-junianu_1746', 'bim_eighteenth-century_justins-history-of-the-_justinus-marcus-junianu_1742'],
        'cite': 'Turnbull, The History of the World Translated from the Latin of Justin (2nd ed., London 1746)'},
    'turnbull-ancient-painting-1740': {
        'short': 'Treatise on Ancient Painting: epistle, preface, chap. VII · 1740', 'menu': 'Turnbull, Treatise on Ancient Painting (extracts) 1740', 'date': '1740',
        'title': 'A Treatise on Ancient Painting, containing Observations on the Rise, Progress, and Decline of that Art amongst the Greeks and '
                 'Romans: the dedication, the epistle to Lord Lonsdale, the preface and chapter VII',
        'imprint': 'London: printed for the Author, and sold by A. Millar, 1740',
        'vol': 'PAI40', 'ia': 'gri_33125008696383', 'qc': ['gri_33125008696383'],
        'cite': 'Turnbull, A Treatise on Ancient Painting (London 1740)'},
}
ORDER = list(EDS)
SHORTKEY = {'turnbull-correspondence-1718': 'cor', 'turnbull-religion-of-the-state-1723': 'rs', 'turnbull-miracles-1739': 'mir',
            'turnbull-christianity-1732': 'chr', 'turnbull-impartial-enquiry-1740': 'imp', 'turnbull-three-dissertations-1740': 'td',
            'turnbull-justin-1746': 'jus', 'turnbull-ancient-painting-1740': 'pai'}


def ia_link(item): return 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % item


def data_path(ed): return os.path.join(W, SHORTKEY[ed], 'data.json')
