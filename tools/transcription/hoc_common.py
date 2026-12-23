# hoc_common.py: the four editions made for rank 41 (Hutcheson, Correspondence and Occasional Writings, ed. M. A. Stewart and
# James Moore, Liberty Fund 2022), shared by tools/transcription/hoc_edition.py, hoc_variants.py, hoc_reuse.py, hoc_slips.py and
# tools/convert_hutcheson_occasional.py. The plan: editions/hutcheson-laughter-1729/provenance/PLAN.md. Liberty Fund's text is not
# open; each edition is a new transcription of an 18th-century print (work/hutcheson_occasional/tr/<VOL>/).
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'hutcheson_occasional')
LF = 'Hutcheson, Correspondence and Occasional Writings, ed. M. A. Stewart and James Moore (Liberty Fund 2022)'
COLL = ("A Collection of Letters and Essays on Several Subjects, Lately Publish'd in the Dublin Journal. In Two Volumes")
COLL_IMPRINT = ('London: printed by J. Darby and T. Browne in Bartholomew-Close; and sold by J. Osborn and T. Longman in Pater-Noster-Row, '
                'and J. Gray in the Poultry: also by Messieurs Smith and Bruce on the Blind Key, G. Grierson in Essex-street, G. Ewin and '
                'W. Smith in Dames-street, booksellers in Dublin, 1729')
# edition id -> key (work folder), volume, archive.org item of the page links, and the catalogue fields
EDS = {
    'hutcheson-laughter-1729': {
        'key': 'lau', 'vol': 'HLC29', 'ia': 'bim_eighteenth-century_a-collection-of-letters-_arbuckle-james_1729_1',
        'author': 'Francis Hutcheson', 'short': 'Letters on Laughter · 1729', 'menu': 'Hutcheson, Letters on Laughter 1729',
        'date': '1729', 'first': '1725',
        'title': 'Three letters on laughter (The Dublin Weekly Journal, Nos 10–12, 5, 12 and 19 June 1725), in ' + COLL + ', vol. I, pp. 77–107',
        'imprint': COLL_IMPRINT,
        'cite': "Hutcheson, letters on laughter, in A Collection of Letters and Essays (London 1729), vol. I"},
    'hutcheson-fable-1729': {
        'key': 'fab', 'vol': 'HLC29', 'ia': 'bim_eighteenth-century_a-collection-of-letters-_arbuckle-james_1729_1',
        'author': 'Francis Hutcheson', 'short': 'Letters on the Fable of the Bees · 1729', 'menu': 'Hutcheson, Letters on the Fable of the Bees 1729',
        'date': '1729', 'first': '1726',
        'title': 'Three letters on the Fable of the Bees (The Dublin Weekly Journal, Nos 45–47, 4, 12 and 19 February 1725/6), in ' + COLL + ', vol. I, pp. 370–407',
        'imprint': COLL_IMPRINT,
        'cite': "Hutcheson, letters on the Fable of the Bees, in A Collection of Letters and Essays (London 1729), vol. I"},
    'hutcheson-burnet-letters-1735': {
        'key': 'bur', 'vol': 'HBL35', 'ia': 'bim_eighteenth-century_letters-between-the-late_burnet-gilbert_1735',
        'author': 'Francis Hutcheson and Gilbert Burnet', 'short': 'Letters between Burnet and Hutcheson · 1735',
        'menu': 'Hutcheson and Burnet, Letters on the Foundation of Virtue 1735', 'date': '1735', 'first': '1725',
        'title': ('Letters between the Late Mr. Gilbert Burnet, and Mr. Hutchinson, concerning the True Foundation of Virtue or Moral '
                  'Goodness. Formerly published in the London Journal. To which is added, a Preface and a Postscript, wrote by Mr. Burnet '
                  'some time before his Death'),
        'imprint': 'London: printed by Wilkins in Lombard-Street, 1735',
        'cite': 'Letters between the Late Mr. Gilbert Burnet, and Mr. Hutchinson (London 1735)'},
    'hutcheson-patronages-1735': {
        'key': 'pat', 'vol': 'HCP35', 'ia': 'bim_eighteenth-century_considerations-on-patron_hutcheson-francis_1735',
        'author': 'Francis Hutcheson', 'short': 'Considerations on Patronages · 1735', 'menu': 'Hutcheson, Considerations on Patronages 1735',
        'date': '1735',
        'title': 'Considerations on Patronages. Addressed to the Gentlemen of Scotland',
        'imprint': 'London: printed for J. Roberts, near the Oxford-Arms in Warwick-Lane, 1735',
        'cite': 'Hutcheson, Considerations on Patronages (London 1735)'},
}
BYKEY = {v['key']: k for k, v in EDS.items()}


def ia_link(item): return 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % item


def data_path(ed): return os.path.join(W, EDS[ed]['key'], 'data.json')
