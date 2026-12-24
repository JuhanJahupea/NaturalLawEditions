# Build the data of the four Mackintosh editions from Winch's text in the Liberty Fund XML (OLL title 1665).
# Usage: python3 tools/transcription/mvg_data.py <key> <out dir>
#   vg  Vindiciae Gallicae, the third edition (London: Robinsons, August 1791)          mackintosh-vindiciae-1791
#   lp  A Letter to the Right Honourable William Pitt (London: Gillet for Symonds, 1792) mackintosh-letter-pitt-1792
#   ds  A Discourse on the Study of the Law of Nature and Nations, the second edition (London: Cadell and Davies, 1799),
#       with the extracts from the lectures that the Memoirs (1836) print                mackintosh-discourse-1799
#   sf  On the State of France in 1815, Edinburgh Review no. 48 (February 1815)          mackintosh-state-of-france-1815
# Reads work/mackintosh/oll/Mackintosh_1301.xml and the djvu OCR of the archive.org copies in work/mackintosh/ia/.
# Writes <out>/data.json (sections, titles) and <out>/report.json.
# The bases and the reasons for four editions: editions/<id>/provenance/PLAN.md. Kept: Mackintosh's text with his notes (*, †, ‡)
# and the title pages. Left out: Winch's introduction, note on the texts, acknowledgments, notes (arabic numbers), his additions in
# square brackets, the chronologies, the dramatis personae and the index.
# Pages. Vindiciae, the Letter and the lectures: Winch's <pb ed="1838ed"> are the pages of the base (his "1838ed" label means
# nothing); each page is placed on its leaf by the OCR (word pairs shared with the leaf). The Discourse and the State of France:
# Winch's page breaks are those of the Miscellaneous Works (1846), so each leaf of the base copy is placed in the text by its first
# words (as tools/transcription/fd_data.py does). Unnumbered pages (title pages, advertisements) are named by their scan, "[n]".
import collections, difflib, html, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'mackintosh')
KEY, OUT = sys.argv[1], sys.argv[2]
report = collections.defaultdict(list)
XML = 'Mackintosh_1301.xml'; PRE = 'lfGallicae'
MIN = 300   # a paragraph under MIN characters joins the next
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']

# Each key: the stretch of the XML (from the string a to the div b), the divisions (div id -> book, chap), the volumes
# (siglum -> archive.org id, OCR file, page mode: 'xml' = Winch's page breaks, ('ocr', first leaf, offset) = leaves placed by the
# OCR, printed page = leaf + offset), the volume of each book, the titles, the units on unnumbered pages.
CFG = {
    'vg': {'a': '<titlepage type="full"', 'b': '029',
           'map': {'title': ('Tit', '0'), '013': ('Adv', '0'), '014': ('Adv3', '0'), '015': ('Intr', '0'), '016': ('S1', '0'),
                   '017': ('S1', '0'), '018': ('S2', '0'), '019': ('S3', '0'), '020': ('S4', '0'), '021': ('S5', '0'), '028': ('S6', '0')},
           'vols': {'VG91': ('bim_eighteenth-century_vindici-gallic-defenc_mackintosh-james-sir_1791_0',
                             'bim_eighteenth-century_vindici-gallic-defenc_mackintosh-james-sir_1791_0', 'xml')}, 'volof': {},
           'titles': {'Tit': 'Title page', 'Adv': 'Advertisement', 'Adv3': 'Advertisement to the Third Edition', 'Intr': 'Introduction',
                      'S1': 'Section I. The General Expediency and Necessity of a Revolution in France',
                      'S2': 'Section II. Of the Composition and Character of the National Assembly',
                      'S3': 'Section III. Popular Excesses which attended the Revolution',
                      'S4': 'Section IV. New Constitution of France',
                      'S5': 'Section V. English Admirers vindicated',
                      'S6': 'Section VI. Speculations on the probable Consequences of the French Revolution in Europe'},
           'single': {'Tit'}, 'unnum': {'Tit', 'Adv', 'Adv3'}, 'init': {'015': 'i'}, 'chapters': set(),
           'unnum_leaf': {'Tit': 0, 'Adv': 2, 'Adv3': 3},   # the film's OCR of the italic advertisements is no use
           # the printed numbers by leaf: the third edition inserts pp. *203-*205 (leaves 206-208; leaf 209 is blank) and then
           # numbers on from 203; Winch's page breaks count the starred pages as 203-205 and run three ahead from there
           'pageno': {'VG91': [(18, 205, '', -3), (206, 208, '*', -3), (210, 400, '', -7)]}},
    'lp': {'a': '029', 'b': '043',
           'map': {'029': ('Tit', '0'), '030': ('Adv', '0'), '031': ('L', '0'), '032': ('App', '0'),
                   **{'%03d' % (32 + k): ('App', str(k)) for k in range(1, 11)}},
           'vols': {'LP92': ('bim_eighteenth-century_a-letter-to-the-right-ho_mackintosh-james-sir_1792',
                             'bim_eighteenth-century_a-letter-to-the-right-ho_mackintosh-james-sir_1792', 'xml')}, 'volof': {},
           'titles': {'Tit': 'Title page', 'Adv': 'Advertisement', 'L': 'A Letter to the Right Honourable William Pitt, &c. &c.',
                      'App': 'Appendix', 'App.0': 'Appendix',
                      'App.1': 'No. I. Opinion of Mr. Locke on Representation', 'App.2': 'No. II. Opinion of Mr. Justice Blackstone',
                      'App.3': 'No. III. Extracts from a letter written by the Duke of Richmond to Lieutenant Colonel Sharman, 1783',
                      'App.4': 'No. IV. Opinion of the City of London', 'App.5': 'No. V. Opinion of Associated English Counties',
                      'App.6': 'No. VI. Thatched House Tavern, May 16, 1782', 'App.7': 'No. VII. {first}', 'App.8': 'No. VIII. {first}',
                      'App.9': 'No. IX. Extracts from the speech of Mr. Thomas Pitt, Proprietor of Old Sarum, on the 7th of May 1783',
                      'App.10': 'Extracts from the speech of the Right Hon. William Pitt, Chancellor of the Exchequer, on the 30th of April, 1792'},
           'single': {'Tit'}, 'unnum': {'Tit'}, 'init': {}, 'chapters': {'App'}},
    'ds': {'a': '043', 'b': '045',
           'map': {'043': ('D', '0'), '044': ('Lec', '0')},
           # the Queen's copy (p. 1 = leaf 4) has every page; the Michigan copy (p. 12 = leaf 22; it lacks pp. 10-11 and 68) helps where the OCR of a page fails
           'vols': {'DS99': ('cihm_46536', 'cihm_46536', ('ocr', 4, -3, 'adiscourseonstu01mackgoog', -10)),
                    'MEM36': ('memoirsoflifeofr01mackuoft', 'memoirsoflifeofr01mackuoft', 'xml')}, 'volof': {'Lec': 'MEM36'},
           'titles': {'Tit': 'Title page', 'D': 'A Discourse on the Study of the Law of Nature and Nations',
                      'Lec': 'Extracts from the lectures (Memoirs, 1836)'},
           'single': {'Tit'}, 'unnum': {'Tit'}, 'init': {'044': '111'}, 'chapters': set(),
           'unnum_leaf': {'Tit': 2}},
    'sf': {'a': '045', 'b': '047',
           'map': {'045': ('F', '0'), '046': ('F', '0')},
           'vols': {'ER15': ('edinburghreviewo24londuoft', 'edinburghreviewo24londuoft', ('ocr', 529, -11))}, 'volof': {},
           'titles': {'F': 'On the State of France in 1815'},
           'single': set(), 'unnum': set(), 'init': {}, 'chapters': set()},
}
C = CFG[KEY]
VOL0 = next(iter(C['vols']))
def volof(book): return C['volof'].get(book, VOL0)
KIND = {'Tit': 'title'}

# The 1799 title page of the Discourse (the XML has none), read from the Queen's University copy, leaf 2, and the Michigan copy,
# leaf 11. Lines of the print; italic as printed.
DS_TITLE = ['A', 'DISCOURSE', 'ON THE', 'STUDY', 'OF THE', '<i>LAW OF NATURE AND NATIONS;</i>', 'INTRODUCTORY TO A',
            'COURSE OF LECTURES', '<i>ON THAT SCIENCE,</i>', 'TO BE COMMENCED IN', 'LINCOLN’S INN HALL,', '<i>On Wednesday, Feb.</i> 13, 1799,',
            'IN PURSUANCE OF AN ORDER OF THE', 'HONOURABLE SOCIETY OF LINCOLN’S INN.', 'BY JAMES MACKINTOSH, ESQ.', 'OF LINCOLN’S INN,',
            '<i>BARRISTER AT LAW.</i>', 'THE SECOND EDITION.', 'London:',
            'PRINTED FOR T. CADELL, JUN. AND W. DAVIES, IN THE STRAND; J. DEBRETT, PICCADILLY; AND W. CLARKE, PORTUGAL STREET, LINCOLN’S INN.',
            '1799.']

# Square brackets of the print (kept; every other bracket is Winch's and is cut with what it holds). The Memoirs (1836) print
# two brackets of their editor in the lectures.
KEEPBR = {'ds': ['[of one grand]', '[my theory of]']}.get(KEY, [])

# Slips of the XML: where Winch's text departs from the base, read from the copies (tools/transcription/mvg_qc.py) and their page
# images. (unit, old, new): the old string occurs once in the whole text and notes of the edition; the unit is checked. The new
# string may mark italics with <i> and </i>; without them, each new letter takes the italics of the old letters it stands for.
# They are applied before the pages are placed, so that a restored passage gets its page break.
FIX_VG = [
    ('S1.22', 'arrangements of Go;n-', 'arrangements of Go-'),   # a stray ";n" before Winch's page break
    # hyphens of Winch's line ends left in the XML
    ('Intr.11', 'qui y adhe-roient', 'qui y adheroient'),
    ('S1.9', 'was there-fore had', 'was therefore had'),
    ('S1.34', 'that is sub-ordinate', 'that is subordinate'),
    ('S1.43', 'the circum-stances of', 'the circumstances of'),
    ('S1.63', 'with compla-cence dwell', 'with complacence dwell'),
    ('S2.12', 'the obser-vations of', 'the observations of'),
    ('S4.11', 'French legis-lation', 'French legislation'),
    ('Adv3.2', 'constuction', 'construction'),
    # Winch gives Mackintosh's references to Burke's Reflections (1790) by the pages of his own edition; the print's pages restored
    ('S1.1', 'Page 227, 236–37, 270, and', 'Page 187, 200, 243, and'),
    ('S1.8', 'Publication, page 50.', 'Publication, page 56.'),
    ('S1.17', 'native Provence', 'native Province'),
    ('S1.34', 'Burke, p. 270.', 'Burke, p. 242–3.'),
    ('S1.34', '(p. 107)', '(p. 27)'),
    ('S1.54', 'Reflexions, p. 273–76.', 'Reflexions, p. 248–52.'),
    ('S2.12', 'Reflections, p. 187–91', 'Reflections, p. 145–6'),
    ('S2.17', 'Burke, p. 262–69.', 'Burke, p. 232–41.'),
    ('S3.11', '(Burke, p. 324.)', '(Burke, p. 307–8.)'),
    ('S3.14', 'land.” P. 129.', 'land.” P. 58.'),
    ('S3.14', 'See p. 236–37.', 'See p. 200.'),
    ('S3.15', 'Burke, p. 362.', 'Burke, p. 353.'),
    ('S3.26', 'Burke, p. 174.', 'Burke, p. 118.'),
    ('S4.2', 'Burke, p. 152.', 'Burke, p. 89.'),
    ('S4.2', 'Ibid. p. 151.', 'Ibid. p. 88.'),
    ('S4.2', 'from p. 149 to p. 155.', 'from p. 86 to p. 92.'),
    ('S4.13', 'P. 281–83.', 'P. 257–8.'),
    ('S4.14', 'p. 78–79,', 'p. 78–9,'),
    ('S4.26', 'P. 298. “For', 'P. 270–2. “For'),
    ('S4.29', 'Burke, p. 298.', 'Burke, p. 271.'),
    ('S4.31', 'Burke, p. 123.', 'Burke, p. 50.'),
    ('S4.31', 'Id. p. 125.', 'Id. p. 53.'),
    ('S4.31', 'Id. p. 224.', 'Id. p. 184.'),
    ('S4.31', 'Id. p. 232.', 'Id. p. 295.'),
    ('S4.35', 'conduct of their Representatives', 'conduct of the Representatives'),
    ('S4.43', 'P. 315.', 'P. 301.'),
    ('S4.44', 'Burke, p. 313.', 'Burke, p. 295–6.'),
    ('S5.3', 'Page 100, p. 101.', 'Page 17.'),
    ('S5.18', 'misconduct,” p. 114.', 'misconduct,” p. 37.'),
    ('S5.18', 'Sovereigns,” p. 159.', 'Sovereigns,” p. 98.'),
    ('S5.18', '1648.” p. 97.', '1648.” p. 13.'),
    ('S5.24', 'Id., 631.', 'Id. p. 15.'),
    # the slips reading (2026-12-23): Winch against both copies, read on the page images
    ('S1.5', 'erect and manly part, which', 'erect and manly port, which'),
    ('S1.20', 'Generaux & regement pour', 'Generaux & reglement pour'),
    ('S4.48', 'Tume genus humanum', 'Tune genus humanum'),   # the print's misprint for "Tunc" (both copies)
    # the French, read letter by letter on both copies (2026-12-24: Claude Sonnet, then Claude Opus where the readings differ;
    # tools/transcription/mvg_fr_crops.py, work/mackintosh/vgfr/)
    ('S1.22', 'de tous les coeurs.”—Discours', 'de tous les cœurs.”—Discours'),
    ('S1.22', 'l’Assemblée Nationale. 31 Aout', 'l’Assemblée Nationale, 31 Aout'),
    ('S1.45', '“Ils sont ou salariés, ou', '“Ils sont ou salaries, ou'),
    ('S3.4', 'les ERREURS!”—Addresse', 'les ERREURS!—Addresse'),   # the print opens the quotation and does not close it
    ('S3.16', 'pamphlets of M.M. d’Orleans', 'pamphlets of M. M. d’Orleans'),
    ('S3.17', 'were ex parte. See Procedure', 'were ex parte, See Procedure'),
]
FIX_LP = [
    ('Tit', 'LUCAN PHARSALIA, Lib. i. l. 269–71.', ''),   # Winch's line; the title page prints the three lines of Lucan alone
    ('L.29', 'mediated Reforms', 'meditated Reforms'),
    ('L.33', 'hangs in suspense', 'hangs in suspence'),
    ('App.3.1', 'more effectual one', 'more equal one'),
    ('App.7.2', 'Bossiney  —  1  —', 'Bossiney  —  2  —'),   # the cells of the table stand two spaces apart
    ('App.10.2', 'decency and confidency', 'decency and consistency'),
    # the slips reading (2026-12-23), read on the page images
    ('L.39', 'religious perfection, and', 'religious persecution, and'),
    ('L.42', 'the nomeaning of lofty', 'the <i>no-meaning</i> of lofty'),   # divided at the line end, "no-" and "meaning", italic
    # where neither OCR of the film reads the text (tools/transcription/mvg_lp_check.py, 2026-12-24: Claude Sonnet, then Claude
    # Opus): the print's readings. "mpartial" (L.35) and "mbition" (L.42) are damage to the film's copy, not the setting: kept.
    ('Adv.1', 'prudent to withhold their', 'prudent to withold their'),
    ('L.1', 'referens haec nuncius ibit Pelidae', 'referens hæc nuncius ibit Pelidæ'),
    ('App.3.1', 'from every consideration which', 'from every considederation which'),   # "conside-" / "deration": the print's slip
    ('App.7.2', 'Newport, Wight  —  2', 'Newport, Wight  2'),   # the long name fills the cell: no dash
]
# The Discourse: the keyed text of 1828 where it departs from the second edition (1799), read on the page images of the Queen's
# copy (cihm_46536). The reprint repunctuates, accents Latin and French, and was keyed with slips of its own.
FIX_DS = [
    # punctuation: both copies of 1799 agree against the keyed text; each place read on the image
    ('D.1', 'approbation, I resolved without delay to commence', 'approbation, I resolved, without delay, to commence'),
    ('D.4', 'rules of justice which control', 'rules of justice, which control'),
    ('D.4', 'and the other “the natural', 'and the other, “the natural'),
    ('D.7', 'his name unspotted, and he', 'his name unspotted; and he'),
    ('D.8', 'please nor persuade if they', 'please nor persuade, if they'),
    ('D.10', 'conduct of individuals, and lastly', 'conduct of individuals; and lastly'),
    ('D.12', 'discourse on ethics with an', 'discourse on ethics, with an'),
    ('D.13', 'possesses many advantages which are', 'possesses many advantages, which are'),
    ('D.14', ' where the beginnings of', ', where the beginnings of'),   # after the note call
    ('D.14', 'to the tame, but ancient', 'to the tame but ancient'),
    ('D.14', 'ingenuity, their skill, and their', 'ingenuity, their skill and their'),
    ('D.14', 'bewailed his death in a', 'bewailed his death, in a'),
    ('D.17', 'of this age some degree', 'of this age, some degree'),
    ('D.21', 'tells us, that, because we', 'tells us, that because we'),
    ('D.21', 'to be governed not by', 'to be governed, not by'),
    ('D.25', 'view so apparent; and some', 'view so apparent, and some'),
    ('D.25', 'these fundamental principles: that man', 'these fundamental principles; that man'),
    ('D.31', 'principles of politics; with Aristotle', 'principles of politics: with Aristotle'),
    ('D.31', 'as the present, even to', 'as the present even to'),
    ('D.31', 'bad by themselves; the composition', 'bad by themselves: the composition'),
    ('D.31', 'with his friend, Mr. Burke', 'with his friend Mr. Burke'),
    ('D.32', 'with its changes; and be', 'with its changes, and be'),
    ('D.32', 'les faire agir, donner pour', 'les faire agir donner pour'),
    ('D.32', 'et que rarement on laisse', 'et que rarement, on laisse'),
    ('D.36', 'which they regulate would occasion', 'which they regulate, would occasion'),
    ('D.38', 'of criminal law it will', 'of criminal law, it will'),
    ('D.38', 'duty to found, on a', 'duty to found on a'),
    ('D.41', 'sur ce principe, que les', 'sur ce principe; que les'),
    ('D.6', 'Leibnitz; a great', 'Leibnitz, a great'),
    ('D.24', 'which secure property and regulate marriage.', 'which secure property and regulate marriage:'),
    ('D.49', 'policy of civil society, and any', 'policy of civil society; and any'),
    # words: both copies (and Winch) agree against the keyed text
    ('D.7', 'law of nature, which be justly', 'law of nature, which he justly'),
    ('D.14', 'ancient and immovable civilization', 'ancient and immoveable civilization'),
    ('D.19', 'But, perhaps, further consideration', 'But, perhaps, farther consideration'),
    ('D.28', 'private revenge, find temporary', 'private revenge, and temporary'),
    ('D.35', 'acquaintance with the law of my own', 'acquaintance with the laws of my own'),
    ('D.48', 'he is biased by', 'he is biassed by'),
    ('D.39', 'may be summed up in, the words', 'may be summed up in the words'),
    # capitals
    ('D.1', 'duty to lay before the public the', 'duty to lay before the Public the'),
    ('D.1', 'why the Law of England', 'why the law of England'),
    ('D.4', 'Legislator of the Universe', 'Legislator of the universe'),
    ('D.6', 'claims of the imperial crown', 'claims of the Imperial crown'),
    ('D.12', 'to lay before the public a', 'to lay before the Public a'),
    # the notes, read whole on the images
    ('D.1', 'Lincoln’s-Inn Hall by M. Nolan', 'Lincoln’s-Inn Hall, by M. Nolan'),
    ('D.4', 'D. I. I. I. 3.', 'D. 1. 1. 1. 3.'),
    ('D.4', 'D. I. I. 9.', 'D. 1. 1. 9.'),
    ('D.4', 'I. 2. I. II.', 'I. 2. 1. 11.'),
    ('D.4', 'sanctissimè', 'sanctissime'),
    ('D.4', 'Off. I. II.', 'Off. 1. 11.'),
    ('D.4', 'les Gens,” (Oeuvres, tom. ii. p. 337.) in which', 'les Gens” (Oeuvres, tom. ii. p. 337), in which'),
    ('D.4', 'but I doubt whether innovations', 'but I doubt, whether innovations'),
    ('D.4', 'more specious than solid. See his', 'more specious than solid.—See his'),
    ('D.4', '“Est quidem vera lex', 'Est quidem vera lex'),
    ('D.4', 'vetando à fraude', 'vetando a fraude'),
    ('D.4', 'derogari ex hac aliquid', 'derogari ex hâc aliquid'),
    ('D.4', 'Nec verò aut', 'Nec vero aut'),
    ('D.4', 'maximas poenas', 'maximas pœnas'),
    ('D.4', 'supplicia quæ putantur effugerit.”—Fragm.', 'supplicia quæ putantur effugerit. <i>Fragm.</i>'),
    ('D.5', '“Age verò urbibus', 'Age vero urbibus'),
    ('D.5', 'retinere discerent et aliis', 'retinere discerent, et aliis'),
    ('D.5', 'ac non modò labores', 'ac non modo labores'),
    ('D.5', 'persuadere potuissent.”—', 'persuadere potuissent.—'),
    ('D.5', 'in proëm.', 'in proem.'),
    ('D.6', '[Greek: Dichaiômata tôt polimôt.]', 'Δικαίωματα των πολεμων.'),
    ('D.6', 'Civil. pp. 132-38. edit.', 'Civil. p. 132—138. edit.'),
    ('D.7', 'Pac. Proleg. § 16.', 'Pac. Proleg. 16.'),
    ('D.8', 'Philos. Pref. pp. xiv.', 'Philos. Pref. p. xiv.'),
    ('D.8', 'Grot. Jur. Bell. et Pac.', 'Grot. Jur. Bel. et Pac.'),
    ('D.21', 'Cic. de Leg. lib i. c. 5.', 'Cic. de Leg. lib. i. c. 5.'),
    ('D.21', 'Abraham Tucker, esq., vol. i. pref. p. xxxiii.', 'Abraham Tucker, Esq. vol. i. pref. page xxxiii.'),
    ('D.24', 'Oppida coeperunt', 'Oppida cœperunt'),
    ('D.27', '—— Mulier conjuncta', '——Mulier conjuncta'),
    ('D.27', 'castaque privatæ veneris connubia læta cognita sunt', 'Castaque privatæ Veneris connubia læta Cognita sunt'),
    ('D.27', 'ex se vidère coortam', 'ex se vidêre coortam'),
    ('D.27', 'MOLLESCERE COEPIT', 'MOLLESCERE CŒPIT'),
    ('D.27', '—— puerisque parentum', '——puerique parentum'),
    ('D.27', 'amicitiam coeperunt jungere', 'amicitiam cœperunt jungere'),
    ('D.27', 'muliebreque sêclum', 'muliebreque seclum'),
    ('D.27', 'Lucret. lib. v. 1. 1010-22.', 'Lucret. lib. v. l. 1010—1022.'),
    ('D.28', '“[Greek: Kai oti anthropos physei politikon zôon.]”—Arist.', '“Και ὅτι ανθρωπος φυσει πολιτικον ζωον.” Arist.'),
    ('D.32', 'Moral Sentiments, vol. ii. pp. 101-112,', 'Moral Sentiments, vol. ii. p. 101—112,'),
    ('D.32', 'Mr. Burke’s Speech on Economical Reform; and Sir M. Hale on the Amendment of Laws, in the collection of my learned and most excellent friend, Mr. Hargrave',
             'Mr. Burke’s speech on economical reform; and Sir M. Hale on the amendment of laws, in the collection of my learned and most excellent friend Mr. Hargrave'),
    ('D.32', 'rights of the subjects of a free state', 'rights of the subject of a free state'),
    ('D.32', 'gouvernement modéré, il faut', 'gouvernement moderé, il faut'),
    ('D.32', 'les régler, les tempérer,', 'les regler, les temperer,'),
    ('D.32', 'en état de résister à une autre, c’est un chef-d’oeuvre de législation que le hasard',
             'en état de resister à une autre, c’est un chef d’œuvre de legislation que le hazard'),
    ('D.32', 'il est uniforme partout: comme', 'il est uniforme partout; comme'),
    ('D.32', 'pour l’établir tout', 'pour l’etablir tout'),
    ('D.32', 'bon pour cela.—Montesquieu, de l’Esprit', 'bon pour cela. Montesquieu, De l’Esprit'),
    ('D.34', 'le plus éloquent des', 'le plus eloquent des'),
    ('D.34', 'with some exaggeration.', 'with some exaggeration:'),
    ('D.34', 'Il n’y a point', '“Il n’y a point'),
    ('D.34', 'les tems, et les circonstances.—', 'les tems et les circonstances.”—'),
    ('D.36', 'The casuistical subtleties', '“The casuistical subtleties'),
    ('D.36', 'even necessary.—HUME’s Essays', 'even necessary.”—Hume’s Essays'),
    ('D.37', '12 Mod. 482. FINIS. J. MOYES, TOOK’S COURT, CHANCERY LANE.', '12 Mod. 482.'),
    # Latin and French in the text
    ('D.39', 'repetenda naturâ; considerandæ leges quibus', 'repetenda naturâ; considerandæ legis quibus'),
    ('D.39', 'tum hæc tractanda, quæ composita', 'tum hæc tractanda quæ composita'),
    ('D.39', 'jussa populorum; in quibus.”—Cic. de Leg.', 'jussa populorum; in quibus NE NOSTRI QUIDEM POPULI LATEBUNT QUÆ VOCANTUR JURA CIVILIA.” Cic. de Leg.'),
    ('D.41', 'leurs véritables intérêts', 'leurs veritables intérêts'),
    ('D.41', 'De ce principe et du précédent, doivent dériver', 'De ce principe & du precedent, doivent deriver'),
    ('D.42', 'Ils envoient et reçoivent', 'Ils envoient & reçoivent'),
    ('D.42', 'mangent leurs prisonniers', 'mangent leur prisonniers'),   # both copies of 1799, read by Claude Opus (2026-12-24); 1800 the same
    ('D.42', 'vrais principes.” De l’Esprit', 'vrais principes.”—De l’Esprit'),
    ('D.44', 'judices, cùm in omni', 'judices, cum in omni'),
    ('D.44', 'non facilè discuntur', 'non facile discuntur'),
    ('D.44', 'denique bellijure ac pacis.”—Cic. Orat.', 'denique belli jure ac pacis.” Cic. Orat.'),
    # the lectures (the Memoirs, 1836): the two copies of the Memoirs agree against Winch
    ('Lec.1', 'Something had already been said', 'Something has already been said'),
    ('Lec.1', 'opinions and establishment can also', 'opinions and establishments can also'),
    ('Lec.1', 'Instead of that difference', 'Instead of that diffidence'),
    ('Lec.3', 'felices quodam populos', 'felices quondam populos'),
    ('Lec.7', 'and they can only preserve the', 'and they only can preserve the'),
    ('Lec.10', 'the motive which urge men', 'the motive which urges men'),
    # the slips reading (2026-12-23), read on the page images
    ('D.32', 'of the subjects. “Such a body', 'of the subjects.” Such a body'),
    ('Lec.2', 'nature, only to take to pieces', 'nature, only take to pieces'),
]
# The State of France: Winch prints the text of the Miscellaneous Works (1846), which restyles the Edinburgh Review (1815): the
# places where the two copies of the Review agree against it (tools/transcription/mvg_collate.py), the marks and dashes read on
# the page images, and the passages the Works leave out.
FIX_SF = [
    ('F.1', 'pamphleteers, who', 'pamphleteers who'),
    ('F.1', 'injustice, and', 'injustice and'),
    ('F.2', 'applied, for', 'applied for'),
    ('F.2', 'instance, to', 'instance to'),
    ('F.2', 'and who, in his', 'and who in his'),
    ('F.2', 'Mr. Malthus', 'Mr Malthus'),
    ('F.2', 'France, as', 'France as'),
    ('F.2', 'corn, would', 'corn would'),
    ('F.2', 'Mr. Birkbeck', 'Mr Birkbeck'),
    ('F.10', 'of the confiscated lands among', 'of confiscated land among'),
    ('F.10', 'peasantry must', 'peasantry, must'),
    ('F.10', 'that revolution had', 'that Revolution had'),
    ('F.10', 'pride: the whole', 'pride. The whole'),
    ('F.10', 'which, by', 'which by'),
    ('F.11', 'of the licentiousness', 'of licentiousness'),
    ('F.11', 'the resentment, and the', 'the resentment and the'),
    ('F.11', 'usages, are', 'usages are'),
    ('F.11', 'be a government arising', 'be, a Government arising'),
    ('F.12', 'into being one', 'into one'),
    ('F.12', 'matters, which', 'matters which'),
    ('F.12', 'property might', 'property, might'),
    ('F.12', 'the monarch from', 'the Monarch from'),
    ('F.13', 'contractors grown', 'contractors, grown'),
    ('F.13', 'horrors; but', 'horrors—but'),
    ('F.13', 'character, with its', 'character to its'),
    ('F.13', 'by extensive', 'by the extensive'),
    ('F.13', 'the government.', 'the Government.'),
    ('F.13', 'a government from', 'a Government from'),
    ('F.14', 'nobility,—for', 'nobility—for'),
    ('F.14', 'these desposed chiefs', 'these deposed chiefs'),
    ('F.14', 'intelligent, and', 'intelligent and'),
    ('F.14', 'community—merchants', 'community, merchants'),
    ('F.14', 'Revolution: they rushed', 'Revolution. They rushed'),
    ('F.14', 'beggared, or', 'beggared or'),
    ('F.14', 'proscribed—could', 'proscribed, could'),
    ('F.14', 'fill: the whole government', 'fill: The whole government'),
    ('F.15', 'of a Revolutionary aristocracy,', 'of the Revolutionary Aristocracy,'),
    ('F.15', 'accepting in it secondary', 'accepting its secondary'),
    ('F.15', '., who', '. who'),
    ('F.15', 'French monarchy had rigorously', 'French Monarchy rigorously'),
    ('F.15', 'contained six-and-thirty thousand', 'contained six and thirty thousand'),
    ('F.15', 'afraid, to', 'afraid to'),
    ('F.15', 'dignity; they were', 'dignity. They were'),
    ('F.15', 'whisper; they were', 'whisper. They were'),
    ('F.16', 'government,—the', 'government—the'),
    ('F.16', 'countries directly', 'countries, directly'),
    ('F.16', 'indirectly subject', 'indirectly, subject'),
    ('F.16', 'employment:  their gratitude', 'employment. Their gratitude'),
    ('F.16', 'expectations bound', 'expectations, bound'),
    ('F.17', 'interested, directly', 'interested directly'),
    ('F.17', 'indirectly, in', 'indirectly in'),
    ('F.17', 'transfers, by', 'transfers by'),
    ('F.17', 'mortgage, or', 'mortgage or'),
    ('F.17', ': but one', ': But one'),
    ('F.17', 'the Church and', 'the church and'),
    ('F.17', 'the Crown were', 'the crown were'),
    ('F.17', 'its Revolutionary origin', 'its revolutionary origin'),
    ('F.17', 'peasants; those of', 'peasants. Those of'),
    ('F.17', 'Yet, in', 'Yet in'),
    ('F.17', 'certain, that among', 'certain that, among'),
    ('F.17', 'confusion: but they', 'confusion. But they'),
    ('F.18', 'violence,) have', 'violence) have'),
    ('F.18', 'change,—the', 'change—the'),
    ('F.18', 'weariness,—the', 'weariness—the'),
    ('F.18', 'persecuted,—the', 'persecuted—the'),
    ('F.18', 'it,—all', 'it:—all'),
    ('F.18', 'have characterised a', 'have characterized a'),
    ('F.18', 'Parisian mob were', 'Parisian mobs were'),
    ('F.18', 'conquest,—proud', 'conquest—proud'),
    ('F.18', 'despotism,—proud', 'despotism—proud'),
    ('F.18', 'victorious sovereigns,', 'victorious Sovereigns,'),
    ('F.18', 'sight, which', 'sight which'),
    ('F.18', 'day; but the', 'day. But the'),
    ('F.18', 'foreign enterprise to', 'foreign enterprize to'),
    ('F.19', 'millions; but their', 'millions: But their'),
    ('F.19', 'supported as it was by', 'supported by'),
    ('F.19', 'age than that of the', 'age than of the'),
    ('F.19', 'inheritances had depended', 'inheritances depended'),
    ('F.19', 'which had benevolently', 'which benevolently'),
    ('F.20', 'have had the', 'have the'),
    ('F.21', 'associations which have', 'associations who have'),
    ('F.21', 'on Revolutionary foundations', 'on revolutionary foundations'),
    ('F.21', 'justice,—never', 'justice; never'),
    ('F.22', 'murder: but it', 'murder. But it'),
    ('F.22', 'Mr. Hume', 'Mr Hume'),
    ('F.22', 'those who voted for the death of', 'those who voted the death of'),
    ('F.22', 'the Royal Family.', 'the royal family.'),
    ('F.22', 'morality from', 'morality, from'),
    ('F.22', 'Monarch. Nor', 'Monarch: Nor'),
    ('F.22', 'those Revolutionary authorities', 'those revolutionary authorities'),
    ('F.22', 'the monarchs of', 'the Monarchs of'),
    ('F.22', 'their palaces as ambassadors.', 'their Palaces as Ambassadors.'),
    ('F.22', 'become—indifferent', 'become, indifferent'),
    ('F.22', 'government: but they', 'government. But they'),
    ('F.22', 'All the Terrorists, and', 'All the terrorists, and'),
    ('F.22', 'the Regicides, had', 'the regicides had'),
    ('F.22', 'a Revolutionary despotism', 'a revolutionary despotism'),
    ('F.23', 'of Revolutionists had', 'of revolutionists had'),
    ('F.23', 'the Counter-revolutionists,', 'the counter-revolutionists,'),
    ('F.23', 'fear, and which can', 'fear, which can'),
    ('F.23', 'opinions, at', 'opinions at'),
    ('F.24', 'the palace of', 'the Palace of'),
    ('F.24', 'released Regicides.', 'released regicides.'),
    ('F.24', 'moderation which', 'moderation, which'),
    ('F.24', 'the Court and', 'the court and'),
    ('F.24', 'the Nobility as', 'the nobility as'),
    ('F.24', 'from courts,', 'from Courts,'),
    ('F.24', 'character, nor', 'character nor'),
    ('F.24', 'of palaces.', 'of Palaces.'),
    ('F.24', 'conspiracies, with', 'conspiracies; with'),
    ('F.24', 'reputation for purity', 'reputation of purity'),
    ('F.25', 'on the press, they', 'on the Press, they'),
    ('F.25', 'the half-liberty of', 'the half liberty of'),
    ('F.25', 'formidable,—those', 'formidable—those'),
    ('F.25', 'power, friendly', 'power; friendly'),
    ('F.25', 'of barbarians,', 'of Barbarians,'),
    ('F.25', 'be long-lived in', 'be long lived in'),
    ('F.25', 'universal monarchy,', 'universal Monarchy,'),
    ('F.25', 'on Ministerial Responsibility', 'on ministerial Responsibility'),
    ('F.25', 'free government, and,', 'free government; and,'),
    ('F.25', 'liberty, in', 'liberty in'),
    ('F.26', 'But, not', 'But not'),
    ('F.26', 'a Revolutionary government', 'a revolutionary government'),
    ('F.26', 'Bourbons;  and', 'Bourbons, and'),
    ('F.26', 'his Proclamations,', 'his proclamations,'),
    ('F.27', 'expectations are at', 'expectations may be at'),
    ('F.27', 'and require', 'and may require'),
    ('F.27', 'greatest:—it is', 'greatest. It is'),
    ('F.28', 'laws; because', 'laws,—because'),
    ('F.28', 'commutation in the', 'commutation by the'),
    ('F.28', 'a marshal or', 'a Marshal or'),
    ('F.28', 'a prince,', 'a Prince,'),
    ('F.28', 'itself: and this', 'itself. And this'),
    ('F.28', 'France, neither', 'France neither'),
    ('F.29', 'French (excluding', 'French, (excluding'),
    ('F.29', 'little:—liberty is', 'little. Liberty is'),
    ('F.29', 'enjoy;—and then only', 'enjoy, and they only'),
    ('F.29', 'life:—its long', 'life.—Its long'),
    ('F.29', 'ourselves,—long', 'ourselves:—long'),
    ('F.29', 'impossible: it dissolves', 'impossible. It dissolves'),
    ('F.29', 'virtues; it', 'virtues—it'),
    ('F.29', 'reason; and', 'reason—and'),
    ('F.29', 'leaders, instead', 'leaders instead'),
    ('F.31', 'revolutions as', 'revolutions, as'),
    ('F.31', 'touching ancient-institutions,', 'touching ancient institutions,'),
    ('F.32', 'remaining division of', 'remaining divisions of'),
    ('F.32', 'edifice, it was', 'edifice.—It was'),
    ('F.34', 'whose suffering and', 'whose sufferings and'),
    ('F.35', 'whom resistance', 'whom the resistance'),
    ('F.36', 'XVIII to', 'XVIII. to'),
    ('F.36', 'the Journal of', 'the Journals of'),
    ('F.37', 'France—did', 'France,—did'),
    ('F.37', 'could advise,', 'could devise,'),
    ('F.37', 'given the people of France', 'given the People of France'),
    ('F.37', 'brought in to a', 'brought into a'),
    ('F.37', 'people would not', 'people should not'),
    ('F.38', 'military habits and to', 'military habits, and to'),
    # by hand, on the page images
    ('F.1', 'a good: injustice and', 'a good. Injustice and'),
    ('F.2', 'M. de la Place calculates', '<i>M. De la Place</i> calculates'),
    ('F.2', 'increased one fifth during', 'increased one-fifth during'),
    ('F.2', 'M. de Candolle, a very', '<i>M. Candolles</i>, a very'),
    ('F.10', 'But whatever may', 'But to return—Whatever may'),
    ('F.12', 'servile populace. And, melancholy', 'servile populace. Wherever it is not the companion of democracy, it naturally tends to produce despotism; and, melancholy'),
    ('F.15', 'an array of new against old vanities,—of that of the former roturiers against that of the former nobility.',
            'an array of new vanities against old vanities. The vanity of the former roturiers was embodied against the vanity of the former nobility.'),
    ('F.15', 'their titles: but most civilians', 'their titles. But all gentlemen renounced them on their own part, and laughed at them in others. Most civilians'),
    ('F.25', 'called the “Liberal,” who were', 'called the Liberal; who were'),
    ('F.26', 'fraternity (who are too', 'fraternity, who are too'),
    ('F.26', 'political influence), it will', 'political influence, it will'),
    ('F.32', 'No proprietary nobility, no opulent church, no judiciary bodies, no army.', 'No proprietary nobility—no opulent church—no judiciary bodies—no army.'),
    ('F.32', 'usually do. A Bourbon Prince', 'usually do. The King of France could not be restored. A Bourbon Prince'),
    ('F.15', 'Prince of Beneventum', 'Prince of Benevente'),
    ('F.18', 'so brutalised as', 'so brutalized as'),
    ('F.31', 'institutions, independently of their', 'institutions, independent of their'),
    ('F.37', 'the contemptible ambition of others', 'the contemptible folly of some powers in their internal administration, and by the detestable ambition of others'),
]
FIX = {'vg': FIX_VG, 'lp': FIX_LP, 'ds': FIX_DS, 'sf': FIX_SF}[KEY]
# Names that Winch spells in the modern way throughout (old, new, number of places): the print's spelling restored.
RESPELL = {'vg': [('Necker', 'Neckar', 10)], 'lp': [],
           # the reprint of 1828 spells -ise and shew where the second edition prints -ize and show (both copies; images)
           'ds': [('civilised', 'civilized', 5), ('civilise', 'civilize', 1), ('philosophise', 'philosophize', 2),
                  ('criticised', 'criticized', 1), ('criticise', 'criticize', 1), ('fertilise', 'fertilize', 1),
                  ('shew', 'show', 2), ('shewn', 'shown', 2), ('shews', 'shows', 1)], 'sf': []}[KEY]
# Notes of the base that Winch does not print as Mackintosh's (unit, the words of the text before the call, mark, note), and notes
# Winch prints that the base does not have (unit, the first words of the note).
NOTEADD = {'vg': [('S5.3', 'and unconstitutional position.” If', '†', 'P. 19.')], 'lp': [], 'ds': [], 'sf': []}[KEY]
NOTEDROP = {'vg': [], 'lp': [], 'ds': [], 'sf': []}[KEY]

TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)


def norm(t):
    t = unicodedata.normalize('NFC', t)
    return t.replace('\u200a', '').replace('\u2009', ' ').replace('\xa0', ' ').replace('\u2002', ' ').replace('\u2003', ' ')


class Para:
    def __init__(self, target, page):
        self.target = target; self.start = page; self.end = page; self.items = []; self.notes = []

    def text(self): return ''.join(x[1] for x in self.items if x[0] == 'c')


def region(s):
    def divpos(d):
        i = s.find('id="%s_div_%s"' % (PRE, d)); return s.rfind('<div', 0, i)
    a = s.find(C['a']) if C['a'].startswith('<') else divpos(C['a'])
    return s[a:divpos(C['b'])]


def parse():
    s = open(os.path.join(W, 'oll', XML), encoding='utf-8').read()
    x = region(s)
    for k in KEEPBR:   # the XML writes the brackets as character references
        for f in (k, k.replace('[', '&#x005B;').replace(']', '&#x005D;')):
            x = x.replace(f, k.replace('[', '\ue000').replace(']', '\ue001'))
    paras = []; cur = [None]; target = [None]; page = [None]; ital = [0]; sc = [0]; divstack = []
    note = [None]; heads = collections.defaultdict(list); in_head = [None]; verse = [False]; histack = []; seen_pg = collections.Counter()
    skip = [0]; br = {'t': 0, 'n': 0, 'buf': [], 'cut': False}
    toks = TOK.findall(x); k = 0

    def pbmode(): return target[0] is not None and C['vols'][volof(target[0][0])][2] == 'xml'

    def para():
        if note[0] is not None:
            p = Para(None, page[0]); note[0]['paras'].append(p); return p
        p = Para(target[0], page[0]); paras.append(p); cur[0] = p; return p

    def close():
        if note[0] is not None: note[0]['cur'] = None; return
        if cur[0] is not None: cur[0].end = page[0]
        cur[0] = None

    def put(ch):
        if note[0] is not None:
            p = note[0]['cur'] or para(); note[0]['cur'] = p
            p.items.append(('c', ch, bool(ital[0]))); return p
        if in_head[0] is not None: in_head[0].append(ch); return None
        if cur[0] is None:
            if not ch.strip(): return None
            para()
        cur[0].items.append(('c', ch, bool(ital[0]))); return cur[0]

    def emit(ch):
        if skip[0]: return
        w = 'n' if note[0] is not None else 't'
        if ch == '[':
            br[w] += 1; br['buf'].append(ch); return
        if br[w]:
            br['buf'].append(ch)
            if ch == ']':
                br[w] -= 1
                if not br[w]:
                    p = note[0]['cur'] if note[0] is not None else cur[0]
                    ctx = p.text()[-40:] if p is not None else ''
                    report['Winch additions in square brackets cut' + (' (notes)' if w == 'n' else ' (text)')].append((ctx, ''.join(br['buf'])[:120]))
                    br['buf'] = []; br['cut'] = True
            return
        if br['cut']:
            # the space before a cut bracket goes when punctuation follows it
            if ch.strip():
                br['cut'] = False
                p = note[0]['cur'] if note[0] is not None else cur[0]
                if ch in '.,;:!?)' and p is not None and p.items and p.items[-1][0] == 'c' and p.items[-1][1] == ' ':
                    p.items.pop()
        put(ch)

    while k < len(toks):
        t = toks[k]; k += 1
        if t == '<!--endnote-->':
            if br['n']: report['bracket open at the end of a note'].append(''.join(br['buf'])[:80]); br['n'] = 0; br['buf'] = []
            ital[0], sc[0] = note[0]['saved']; note[0] = None; continue
        if t.startswith('<!--'): continue
        if not t.startswith('<'):
            txt = norm(html.unescape(t)).replace('\n', ' ')
            if sc[0]: txt = txt.upper()
            for ch in txt: emit(ch)
            continue
        m = re.match(r"<(/?)([\w:-]+)([^>]*?)(/?)>", t, re.S)
        cl, tag, attrs, selfc = m.group(1), m.group(2), m.group(3), m.group(4)
        at = dict(re.findall(r'([\w:]+)\s*="([^"]*)"', attrs))
        if tag == 'pb':
            if at.get('ed') == '1838ed':
                while not toks[k].startswith('</pb'): k += 1
                k += 1
                if not pbmode(): continue
                seen_pg[at['n']] += 1; n = at['n'] if seen_pg[at['n']] == 1 else '%s\x02%d' % (at['n'], seen_pg[at['n']]); page[0] = n
                if note[0] is None and in_head[0] is None and cur[0] is not None and cur[0].text().strip():
                    cur[0].items.append(('pb', n))
                elif note[0] is None and cur[0] is not None: cur[0].start = n
            continue
        if tag == 'titlepage':
            if cl: close(); continue
            if t.find('type="full"') >= 0 and 'title' in C['map']:
                close(); target[0] = C['map']['title'] + ('title',); page[0] = None
            continue
        if tag in ('doctitle', 'titlepart', 'docauthor', 'docedition', 'docimprint', 'pubplace', 'publisher', 'docdate'):
            if tag == 'doctitle' or tag == 'docimprint': continue
            close(); continue
        if tag == 'div':
            if cl:
                if divstack: divstack.pop()
                continue
            did = at.get('id', '')[-3:] if at.get('id', '').startswith(PRE + '_div_') else None
            divstack.append(did)
            if did in C['map']:
                close(); target[0] = C['map'][did] + (did,)
                if target[0][0] in C['unnum'] or not pbmode(): page[0] = None
                if did in C['init']: page[0] = C['init'][did]; seen_pg[page[0]] += 1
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
            lab = norm(html.unescape(re.sub(r'<[^>]+>', '', lab.group(1)))).strip().rstrip('.').strip() if lab else ''
            if re.fullmatch(r'\d+', lab): report['Winch notes dropped'].append(lab); continue
            if lab not in ('*', '†', '‡'): report['note with an odd label'].append(lab)
            inner = re.sub(r'<label[^>]*>.*?</label>', '', inner, count=1, flags=re.S)
            n = {'mark': lab, 'paras': [], 'cur': None}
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
        if tag == 'div-meta':   # the addressee of the Letter, Winch's metadata
            if not cl: skip[0] += 1
            else: skip[0] -= 1
            continue
        if tag == 'label' and note[0] is None:
            # "No. I" before an appendix head: the chapter title carries it
            if not cl: skip[0] += 1
            else: skip[0] -= 1
            continue
        if tag == 'head':
            if note[0] is not None: continue
            if not cl:
                close()
                listed = divstack and divstack[-1] in C['map']
                if listed: in_head[0] = []
                continue
            if in_head[0] is not None:
                ht = re.sub(r'\s+', ' ', ''.join(in_head[0])).strip(); in_head[0] = None
                heads[target[0][:2]].append(ht)
            close(); continue
        if tag == 'subhead':
            if in_head[0] is not None: in_head[0].append(' ')
            elif note[0] is None and cur[0] is not None and not cl: cur[0].items.append(('br',))
            continue
        if tag == 'br':
            if in_head[0] is not None: in_head[0].append(' ')
            elif note[0] is None and cur[0] is not None: cur[0].items.append(('br',))
            continue
        if tag in ('x:table', 'table', 'x:tbody', 'x:colgroup', 'x:col'):
            if note[0] is None and tag == 'x:table': close()
            continue
        if tag == 'x:tr':
            if cl and note[0] is None and cur[0] is not None and cur[0].text().strip() and cur[0].items[-1][0] != 'br': cur[0].items.append(('br',))
            continue
        if tag == 'x:td':
            if not cl: emit(' ')
            continue
        if tag == 'l':
            if cl: continue
            if note[0] is None and verse[0] and cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('br',))
            elif note[0] is not None and verse[0] and note[0]['cur'] is not None and note[0]['cur'].text().strip(): note[0]['cur'].items.append(('c', ' ', False))
            elif note[0] is None: close()
            verse[0] = True; continue
        if tag == 'lg':
            if note[0] is None: close()
            verse[0] = not cl; continue
        if tag in ('p', 'item', 'closer', 'bibl', 'trailer', 'salute', 'dateline', 'signed', 'opener', 'epigraph', 'cit', 'list', 'addressees', 'Addressee'):
            if note[0] is not None:
                if tag == 'p' and not cl and note[0]['cur'] is not None and note[0]['cur'].text().strip(): note[0]['cur'] = None
                if tag == 'bibl' and not cl: emit(' ')
                continue
            if tag == 'p' and verse[0]: continue
            if not cl or tag in ('p', 'item', 'closer', 'bibl', 'trailer', 'salute', 'dateline', 'signed'): close()
            continue
        if tag in ('front', 'date', 'figure', 'resource', 'figcaption', 'quote', 'CharCode', 'PlaceName', 'PersonName', 'PersonNameInverted'): continue
        report['tag'].append(tag)
    close()
    return paras, heads


# ---------- OCR ----------
def owords(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)-\s+(\w)', r'\1\2', t)
    return re.findall(r'[a-z]+', t)


CROP = {'cihm_46536'}   # the Queen's copy: each scan shows the edge of the facing page; its words are left out by their place


def leaves(vol, fn=None):
    fn = fn or C['vols'][vol][1]
    x = open(os.path.join(W, 'ia', fn + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = []
    for o in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
        if fn in CROP:
            wd = int(re.search(r'width="(\d+)"', o).group(1))
            ws = [w for x0, x1, w in re.findall(r'<WORD coords="(\d+),\d+,(\d+),\d+[^"]*"[^>]*>([^<]*)</WORD>', o)
                  if int(x0) >= 0.12 * wd and int(x1) <= 0.93 * wd]
        else: ws = re.findall(r'<WORD[^>]*>([^<]*)</WORD>', o)
        out.append(owords(' '.join(ws)))
    return out


def pairs(ws): return {(a, b) for a, b in zip(ws, ws[1:])}


def place_xml(vol, paras, L, LP):
    """Winch's page breaks: each printed page on its leaf (the leaf that shares most word pairs with the page)."""
    pagew = collections.OrderedDict(); order = []
    for p in paras:
        if p.target is None or volof(p.target[0]) != vol or p.target[0] in C['unnum']: continue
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
        cand = range(prev, min(len(L), prev + 12)) if leaf_of else range(len(L))   # the first page: anywhere in the copy
        best = max((len(ws & LP[c]) / len(ws), c) for c in cand)
        if best[0] < 0.15: low.append((pg, round(best[0], 2), best[1])); continue
        leaf_of[pg] = best[1]; prev = best[1]
    for i, pg in enumerate(order):
        if pg in leaf_of: continue
        a = next((leaf_of[q] + (i - j) for j, q in reversed(list(enumerate(order[:i]))) if q in leaf_of), None)
        leaf_of[pg] = a; report['%s pages placed between neighbours' % vol].append((pg, a))
    report['%s pages placed' % vol] = len(leaf_of)
    report['%s pages with a weak OCR match' % vol] = low
    report['%s leaf steps other than 1' % vol] = [(a, leaf_of[a], b, leaf_of[b]) for a, b in zip(order, order[1:])
                                                  if leaf_of.get(a) is not None and leaf_of.get(b) is not None and leaf_of[b] - leaf_of[a] != 1]
    return leaf_of


def place_ocr(vol, paras, L, first, off, alt=None, off2=None):
    """No page breaks of the base in the XML: each leaf's first words are found in the text after the last leaf's.
    Inserts ('pb', printed) items; the printed number is the leaf + off."""
    tw = []; at = []
    body = [(pi, p) for pi, p in enumerate(paras) if p.target is not None and volof(p.target[0]) == vol and p.target[0] not in C['unnum']]
    for pi, p in body:
        chars = []; idx = []
        for ii, it in enumerate(p.items):
            if it[0] == 'c': chars.append(it[1]); idx.append(ii)
        t = ''.join(chars).lower().replace('s', 'f')
        for m in re.finditer(r'[a-z]+', t): tw.append(m.group()); at.append((pi, idx[m.start()]))
    pos = 0; starts = []

    def find(lw, pos):
        win = tw[pos:pos + 2 * len(lw) + 400 + 500 * fails[0]]
        sm = difflib.SequenceMatcher(None, lw, win, autojunk=False)
        bl = [b for b in sm.get_matching_blocks() if b.size >= 3]
        if not bl: return None
        b0 = bl[0]; a, b = b0.a, b0.b
        while a > 0 and b > 0 and difflib.SequenceMatcher(None, lw[a - 1], win[b - 1]).ratio() >= 0.6: a -= 1; b -= 1
        inside = [x for x in bl if x.b <= b0.b + 1.5 * len(lw)]
        # the share of the leaf's words found, counted from the first word found (a page may open with words the XML lacks)
        return pos + b, sum(x.size for x in inside) / max(len(lw) - a, 1), pos + inside[-1].b + inside[-1].size, a
    fails = [0]
    last = first
    L2 = leaves(vol, alt) if alt else []
    top = max(len(L) - 1 + off, len(L2) - 1 + off2 if L2 else -10 ** 6)
    for pr in range(first + off, top + 1):
        k = pr - off; k2 = pr - off2 if L2 else -1
        lw = L[k][:80] if k < len(L) else []   # the top of the page: the notes at its foot are not in the text stream
        if pos >= len(tw) - 10: break
        r = find(lw, pos) if len(lw) >= 8 else None
        if (r is None or r[1] < 0.4) and 0 <= k2 < len(L2) and len(L2[k2]) >= 8:
            r2 = find(L2[k2][:80], pos)
            if r2 and (r is None or r2[1] > r[1]): report['%s page placed by the second copy' % vol].append((pr, round(r[1], 2) if r else None, round(r2[1], 2))); r = r2
        if r is None: report['%s page not found in the text' % vol].append(pr); fails[0] += 1; continue
        t0, got, end, skipped = r
        if got < 0.4 or len(lw) - skipped < 8: report['%s page with a weak match' % vol].append((pr, round(got, 2))); fails[0] += 1; continue
        fails[0] = 0
        if skipped > 12: report['%s page whose first words are not in the text' % vol].append((pr, skipped))
        if pr > first + off: starts.append((t0, k))
        pos = end; last = k
    breaks = collections.defaultdict(list)
    for t0, k in starts: breaks[at[t0][0]].append((at[t0][1], str(k + off), k))
    leaf_of = {str(first + off): first}
    for t0, k in starts: leaf_of[str(k + off)] = k
    if vol in C.get('link', {}): leaf_of = {pg: int(pg) + C['link'][vol] for pg in leaf_of}   # the leaves of the linked copy
    cur = str(first + off)
    for pi, p in body:
        bs = sorted(breaks.get(pi, []))
        first_c = next((ii for ii, it in enumerate(p.items) if it[0] == 'c' and it[1].strip()), None)
        ins = []
        for ii, pg, k in bs:
            # a dash, an opening quotation mark or bracket goes with the word it opens
            while ii > 0 and p.items[ii - 1][0] == 'c' and p.items[ii - 1][1] in '—‘“(': ii -= 1
            if first_c is not None and ii <= first_c: cur = pg
            else: ins.append((ii, pg))
        p.start = cur
        for ii, pg in sorted(ins, reverse=True): p.items.insert(ii, ('pb', pg))
        if ins: cur = sorted(ins)[-1][1]
        p.end = cur
    report['%s leaves placed' % vol] = len(starts) + 1
    report['%s pages skipped' % vol] = [(a[1] + off, b[1] + off) for a, b in zip(starts, starts[1:]) if b[1] != a[1] + 1]
    report['%s last leaf' % vol] = last
    return leaf_of


def chars(new, olditems):
    """The items of a new string: italics from <i> marks, or else from the old letters it replaces (aligned)."""
    if '<i>' in new or '</i>' in new:
        out = []; it = False
        for part in re.split(r'(</?i>)', new):
            if part == '<i>': it = True
            elif part == '</i>': it = False
            else: out += [('c', ch, it) for ch in part]
        return out
    old = ''.join(x[1] for x in olditems); fl = [x[2] for x in olditems]
    out = [None] * len(new)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        for j in range(j1, j2):
            if tag == 'insert': f = fl[i1 - 1] if i1 > 0 else fl[0]
            else: f = fl[min(i1 + (j - j1), i2 - 1)]
            out[j] = ('c', new[j], f)
    return out


def textparas():
    for p in paras:
        yield p, None
        for n in p.notes:
            for q in n['paras']: yield q, p


def apply_fixes():
    for old, new, n in RESPELL:
        k = 0
        for q, owner in textparas():
            while True:
                m = re.search(r'\b%s\b' % re.escape(old), q.text())
                if not m: break
                cidx = [ii for ii, it in enumerate(q.items) if it[0] == 'c']
                a, b = cidx[m.start()], cidx[m.end() - 1] + 1
                olditems = q.items[a:b]
                assert all(x[0] == 'c' for x in olditems), (old, 'across a break')
                q.items[a:b] = chars(new, olditems); k += 1
        assert k == n, ('RESPELL', old, k, n)
        report['name respelled as the print spells it'].append((old, new, k))
    bad = [(f, n) for f in FIX for n in [sum(len(re.findall(re.escape(f[1]), q.text())) for q, owner in textparas())] if n != 1]
    for f, n in bad:
        # show what the text reads where a missed string would be, spaces loosened
        pat = r'\s*'.join(re.escape(w) for w in f[1].split())
        print('FIX miss', f, n, [q.text()[max(0, m.start() - 20):m.end() + 20] for q, owner in textparas() for m in re.finditer(pat, q.text())])
    assert not bad, ('FIX', bad)
    for f in FIX:
        unit, old, new = f
        hits = [(q, owner, m.start()) for q, owner in textparas() for m in re.finditer(re.escape(old), q.text())]
        assert len(hits) == 1, ('FIX', f, len(hits))
        q, owner, i = hits[0]
        cidx = [ii for ii, it in enumerate(q.items) if it[0] == 'c']
        a, b = cidx[i], cidx[i + len(old) - 1] + 1
        olditems = [x for x in q.items[a:b] if x[0] == 'c']; others = [x for x in q.items[a:b] if x[0] != 'c']
        if others: report['fix across a break or a note call'].append((unit, old))
        q.items[a:b] = chars(new, olditems) + others
        (owner or q).fixes = getattr(owner or q, 'fixes', []) + [f]
    for unit, ctx, mark, note in NOTEADD:
        hits = [(p, m.end()) for p in paras for m in re.finditer(re.escape(ctx), p.text())]
        assert len(hits) == 1, ('NOTEADD', ctx, len(hits))
        p, i = hits[0]
        cidx = [ii for ii, it in enumerate(p.items) if it[0] == 'c']
        at = cidx[i - 1] + 1
        k = sum(1 for x in p.items[:at] if x[0] == 'note')
        q = Para(None, None); q.items = chars(note, [('c', ' ', False)])
        p.notes.insert(k, {'mark': mark, 'paras': [q], 'cur': None})
        p.items = [('note', x[1] + 1) if x[0] == 'note' and x[1] >= k else x for x in p.items]
        p.items.insert(at, ('note', k))
        p.fixes = getattr(p, 'fixes', []) + [(unit, ctx, mark)]
    for unit, start in NOTEDROP:
        hits = [(p, k) for p in paras for k, n in enumerate(p.notes) if ''.join(q.text() for q in n['paras']).strip().startswith(start)]
        assert len(hits) == 1, ('NOTEDROP', start, len(hits))
        p, k = hits[0]
        del p.notes[k]
        p.items = [x for x in p.items if not (x[0] == 'note' and x[1] == k)]
        p.items = [('note', x[1] - 1) if x[0] == 'note' and x[1] > k else x for x in p.items]
        p.fixes = getattr(p, 'fixes', []) + [(unit, start)]


# ---------- the Discourse from the keyed text of 1828 ----------
# Winch's Discourse is the text of the Miscellaneous Works (1846), which the son revised (notes expanded and moved, words changed).
# The reprint of the second edition by Henry Goode (London, 1828), keyed by Project Gutenberg (no. 29372, from the Google scan),
# follows the second edition closely; the Discourse is taken from it and checked against the two copies of 1799.
GUT = 'gut29372.txt'


def curly(t):
    out = []
    for i, ch in enumerate(t):
        j = i - 1
        while j >= 0 and t[j] == '_': j -= 1
        prev = t[j] if j >= 0 else ' '
        if ch == '"': out.append('“' if prev.isspace() or prev in '([—' else '”')
        elif ch == "'": out.append('‘' if prev.isspace() or prev in '([“—' else '’')
        else: out.append(ch)
    return ''.join(out)


def gut_items(t):
    """Items of a stretch of the keyed text: _ marks italics, [n] a note call."""
    items = []; it = False
    t = curly(t.replace('----', '——').replace('--', '—'))
    for m in re.finditer(r'\[(\d+)\]|_|[^_\[]+|\[', t):
        x = m.group()
        if x == '_': it = not it
        elif m.group(1): items.append(('gutnote', int(m.group(1))))
        else: items += [('c', ch, it) for ch in x]
    return items


def gut_block(b, target, in_note=False):
    """A block of lines: prose (lines joined) or verse (indented lines, each a line of the print)."""
    lines = [l for l in b.split('\n') if l.strip()]
    p = Para(target, None)
    if all(l.startswith('    ') for l in lines):
        for i, l in enumerate(lines):
            if i: p.items += [('c', ' ', False)] if in_note else [('br',)]
            p.items += gut_items(l.strip())
    else:
        p.items = gut_items(' '.join(l.strip() for l in lines))
    return p


def gut_paras(target):
    t = open(os.path.join(W, 'ia', GUT), encoding='latin-1').read().replace('\r', '')
    a = t.find('Before I begin'); b = t.find('\nFOOTNOTES'); e = t.find('End of the Project Gutenberg')
    body = t[a:b].strip(); nt = t[b + len('\nFOOTNOTES'):e].strip()
    parts = re.split(r'(?:^|\n)\[(\d+)\] ', nt)
    notes = {int(parts[i]): parts[i + 1].strip() for i in range(1, len(parts), 2)}
    out = []
    for blk in re.split(r'\n\s*\n', body):
        if not blk.strip(): continue
        p = gut_block(blk, target)
        if out and blk.startswith('    ') and len(blk.strip().split('\n')) == 1 and len(blk) - len(blk.lstrip()) >= 20:
            # the reference under a quotation in verse: a line of the verse paragraph
            out[-1].items += [('br',)] + p.items; continue
        out.append(p)
    for p in out:
        items = []
        for x in p.items:
            if x[0] != 'gutnote': items.append(x); continue
            n = {'mark': '', 'paras': [], 'cur': None, 'gut': x[1]}
            for nb in re.split(r'\n\s*\n', notes.pop(x[1])):
                q = gut_block(nb, None, True)
                if n['paras'] and nb.startswith('    ') and len(nb.strip().split('\n')) == 1:
                    n['paras'][-1].items += [('c', ' ', False)] + q.items
                else: n['paras'].append(q)
            p.notes.append(n); items.append(('note', len(p.notes) - 1))
        p.items = items
    assert not notes, notes
    return out


# The State of France: the Works (1846) leave out the quotations from Birkbeck and Scott with the Review's comments on them and
# its two notes (Edinburgh Review, pp. 519-522). They are read from the page images and the two copies of the Review and put
# back after the paragraph that ends "of high value." [n] is a note call; <br> a line break.
SF_INSERT = ('must be allowed to be of high value.', [
    '‘<i>Montpellier</i>, <i>Aug.</i> 18. From Dieppe to this place, we have seen scarcely a working animal whose condition was '
    'not excellent;—oxen, horses, and now mules and asses, fat and well looking, but not pampered. This looks like prosperity. '
    'And when I add, that we have not seen among the labouring people one such famished, worn out, wretched object as may be '
    'met with in every parish of England,[0]—I had almost said on every farm. This, in a country so populous, so entirely '
    'agricultural, denotes real prosperity. Again, from Dieppe to this place, I could not easily point out an acre of waste, a '
    'spot of land that is not <i>industriously</i> cultivated, though not always <i>well</i>, according to our notions. France, '
    'so peopled, so cultivated, moderately taxed, without paper money, without tithes, without poor-rates, almost without poor, '
    'with excellent roads in every direction, and overflowing with corn, wine and oil, must be and really is a rich country.',
    '‘<i>Aug.</i> 19. Waited on M. ——, for whom we had letters. He is better informed probably than any other man on the '
    'actual state of the kingdom; having been occupied for a series of years, under the direction of government, in visiting '
    'the country from department to department, with a view to obtain a precise knowledge of its agriculture and resources. '
    'This gentleman confirms our observations in every particular, and enables us with safety to generalize the result of the '
    'information we have collected.',
    '‘1<i>st</i>, The labouring class, formerly the poor, are now rich,[1] in consequence of the national domains having been '
    'sold in small allotments, at very low rates; and with the indulgence of five years for completing the payment. Thus, '
    'there are few labourers or domestic servants, who are not proprietors of land.',
    '‘2<i>d</i>, By the Revolution, every oppression on agriculture was done away; tithes, game-laws, corveés, &c. &c.',
    '‘3<i>d</i>, Since that time, much new land has been brought into cultivation, and none of the old abandoned.',
    '‘4<i>th</i>, The modes of husbandry have improved in many districts, by the introduction of fallow crops and artificial '
    'grasses—“<i>prairies artificielles.</i>” The general wages of labourers in husbandry, 20d. per day; which, compared with '
    'prices, is equal to 3s. 4d. with us.’ p. 51–53.',
    'We cannot resist the temptation, to copy here, though out of place, the account which this discerning farmer gives of the '
    'first impression made upon his mind by the people of France.',
    '‘There is more appearance of enjoyment, and less of positive suffering, than I ever beheld before, or had any conception '
    'of; but it is not the sort of enjoyment which suits my habits. What a pains-taking, unfortunate race are we,—so busy '
    'about living, that we really have not time to live. Our recreations have so much vice in them, that serious folks have '
    'imagined it impossible to be both merry and wise. <i>The people here, though infinitely behind us in the accommodations of '
    'life, seem to be as much our superiors in the art of living.</i>’ p. 5.',
    'We have no time to point out the exaggeration and mistake, mixed with the truth, which this short passage conveys, in so '
    'striking a manner. They must be allowed to amount at least to the average sacrifice of accuracy to vivacity, which is '
    'required in the manufacture of pointed sentences.',
    'The first impression made on the mind of Mr Scott, on his landing at the same port of Dieppe, is very curious, from its '
    'relation to those terrible events, which it was impossible for him to foresee, and is in itself characteristic of the '
    'powers and habits of mind, which distinguish that eloquent and philosophical traveller. It is less marked than most other '
    'passages of the volume, by that enthusiasm for English manners and institutions, at which only the vulgar can wonder in '
    'the Editor of what is called an Opposition Journal; and by that severe and indignant invective against the vices, and even '
    'the frailties, of the French nation, which sometimes more resembles the language of a moral satyrist, than that of an '
    'estimator of national character.',
    '‘But the most impressive feature of the crowd before us, and that which most struck us with a sense of novelty and of '
    'interest, was its military aspect. Almost every man had some indication of the military profession about his person, '
    'sufficient to denote that he had been engaged in war; at the same time, there was a self-willed variety in the dress of '
    'each, which had a very unpleasant effect, inasmuch as it prevented us from recognizing that <i>stamped assurance of '
    'legitimacy as an armed force</i>, which is impressed on the aspect of British troops. We could scarcely imagine, that the '
    'dark-visaged beings, some in long, loose great coats, some in jackets, some in cocked hats, some in round ones, some in '
    'caps, who darted at us keen looks of a very over-clouded cast, had ever belonged to regiments, steady, controlled, and '
    'lawful;—they seemed, rather, the fragments of broken-up gangs, brave, dexterous, and fierce, but unprincipled, and '
    'unrestrained. Much of this irregularity and angriness of appearance was doubtless occasioned by the great disbandment of '
    'the army that had just taken place. The disbanded had no call to observe the niceties of military discipline, although '
    'they still retained such parts of their military uniform as they found convenient. They had not then either pursuits to '
    'occupy their time, or even prospects to keep up their hopes; they still lounged about in idleness, although their pay had '
    'been stopped; and disappointment and necessity threw into their faces an expression deeper than that of irritation,—'
    'approaching, in fact, to the indications of indiscriminate and inveterate hatred. They carried about with them in their '
    'air, the branded characteristics of forlorn men, whose interests and habits opposed them to the peace of mankind;—men who '
    'would cry with the desperate Constance,<br>“<i>War! war! no peace! peace is to me a war!</i>” KING JOHN.<br>p. 22–24.',
], [
    'The author seems to be aware that he was visited by a propensity to exaggerate, which easily besets careless and animated '
    'writers. But, even if it were literally correct, it would not in the least shake the certain truth, that the condition of '
    'the people of England is superior to that of all other nations. From our populousness, our liberty, our wealth, and '
    'particularly from our mixed character as an agricultural and manufacturing nation, our industry is much more adventurous '
    'and ambitious than that of any other people. Greater objects are aimed at—greater failures must necessarily occur. Some '
    'examples of greater distress than is elsewhere to be seen, may therefore naturally be expected. But the general condition '
    'of a people, whose faculties are roused to the highest pitch of enterprize and energy, must be more desireable.',
    'We must recommend to Mr B., to soften and limit this alarming proposition in the next edition of his valuable and amusing '
    'little book. To change the poor, <i>i. e.</i> the majority, into <i>rich</i>, is not only impracticable, but '
    'inconceivable, and an absolute contradiction in terms, as long as the word <i>rich</i> continues to denote what it does at '
    'present—<i>those who are richer than most others.</i>',
])


def marked_items(s):
    """Items of a string with <i></i>, <br> and [n] note calls."""
    items = []; it = False
    for part in re.split(r'(</?i>|<br>|\[\d+\])', s):
        if part == '<i>': it = True
        elif part == '</i>': it = False
        elif part == '<br>': items.append(('br',))
        elif re.fullmatch(r'\[\d+\]', part): items.append(('mark', int(part[1:-1])))
        else: items += [('c', ch, it) for ch in part]
    return items


def sf_insert(paras):
    end, texts, notes = SF_INSERT
    hits = [i for i, p in enumerate(paras) if p.text().rstrip().endswith(end)]
    assert len(hits) == 1, ('SF_INSERT', len(hits))
    i = hits[0]; at = paras[i]; new = []
    for t in texts:
        p = Para(at.target, at.end); p.end = at.end
        for x in marked_items(t):
            if x[0] != 'mark': p.items.append(x); continue
            q = Para(None, at.end); q.items = marked_items(notes[x[1]])
            p.notes.append({'mark': '*', 'paras': [q], 'cur': None}); p.items.append(('note', len(p.notes) - 1))
        new.append(p)
    paras[i + 1:i + 1] = new
    report['passage of the Review put back'].append((at.target[:2], len(new), sum(len(p.notes) for p in new)))


paras, heads = parse()
if KEY == 'ds':
    # Winch's Discourse is a witness for the QC (work/mackintosh/ds/winch_D.txt); the text is the keyed text of 1828
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'winch_D.txt'), 'w', encoding='utf-8') as f:
        for p in paras:
            if p.target and p.target[0] == 'D':
                f.write(p.text() + '\n')
                for n in p.notes: f.write(' '.join(q.text() for q in n['paras']) + '\n')
    i0 = next(i for i, p in enumerate(paras) if p.target and p.target[0] == 'D')
    tgt = paras[i0].target
    paras = [p for p in paras if not (p.target and p.target[0] == 'D')]
    paras[i0:i0] = gut_paras(tgt)
if KEY == 'sf': sf_insert(paras)
apply_fixes()


# The Letter, appendix No. IX: the print sets the extracts of Thomas Pitt's speech (1783) and of William Pitt's (1792) in two
# columns side by side on pp. 13-16; William Pitt's runs on alone over pp. 17-19. Winch prints the columns one after the other
# and puts his page break "17" before William Pitt's heading. The pages of William Pitt's column, read on the film (Tesseract boxes,
# tools/transcription/mvg_lp_check.py, and the page images): the column starts on p. 13; each later page at the words given ("|"
# marks a word divided at the end of the page: the break goes inside the word).
COLUMN_LP = {'book': ('App', '10'), 'start': '13',
             'breaks': [('for their consideration; the first', '14'), ('Con|stitution he was perfectly ready', '15'),
                        ('condi|tion, he had reason to think', '16'), ('the mind of the public, a desire', '17')]}


def columns(paras):
    C2 = COLUMN_LP; ps = [p for p in paras if p.target and p.target[:2] == C2['book']]
    assert ps and ps[0].start.split('\x02')[0] == '17', ('COLUMN_LP', ps[0].start if ps else None)
    # the appendix numbers its pages afresh: Winch's page names there carry a mark (parse(), seen_pg); the names the first column uses
    name = {'17': ps[0].start}
    for p in paras:
        if p.target and p.target[0] == 'App' and p.target[1] != '10':
            for x in [('pb', p.start)] + p.items:
                if x[0] == 'pb' and x[1]: name.setdefault(x[1].split('\x02')[0], x[1])
    C2 = dict(C2, start=name[C2['start']], breaks=[(w, name[n]) for w, n in C2['breaks']])
    ps[0].start = C2['start']
    for words, n in C2['breaks']:
        want = words.replace('|', ''); cut = words.index('|') if '|' in words else 0
        hits = [(p, m.start()) for p in ps for m in re.finditer(re.escape(want), p.text())]
        assert len(hits) == 1, ('COLUMN_LP', words, len(hits))
        p, i = hits[0]
        cidx = [ii for ii, it in enumerate(p.items) if it[0] == 'c']
        p.items.insert(cidx[i + cut], ('pb', n))
        report['page break of the second column of No. IX'].append((n, words))
    # a paragraph's start and end pages after the new breaks
    cur = C2['start']
    for p in ps:
        p.start = cur
        for x in p.items:
            if x[0] == 'pb': cur = x[1]
        p.end = cur


if KEY == 'lp': columns(paras)
if KEY == 'ds':
    # the 1799 title page
    p = Para(('Tit', '0', 'title'), None)
    for i, line in enumerate(DS_TITLE):
        if i: p.items.append(('br',))
        it = False
        for part in re.split(r'(</?i>)', line):
            if part == '<i>': it = True
            elif part == '</i>': it = False
            else: p.items += [('c', ch, it) for ch in part]
    paras.insert(0, p)
L = {}; LP = {}; LEAF = {}; lo_hi = {}
for vol, (ia, fn, mode) in C['vols'].items():
    L[vol] = leaves(vol); LP[vol] = [pairs(w) for w in L[vol]]
    LEAF[vol] = place_xml(vol, paras, L[vol], LP[vol]) if mode == 'xml' else place_ocr(vol, paras, L[vol], *mode[1:])
    v = [x for x in LEAF[vol].values() if x is not None]
    lo_hi[vol] = (min(v), max(v)); report['%s leaves of the numbered pages' % vol] = lo_hi[vol]
if KEY == 'ds':
    # the keyed text numbers the notes; the print marks them *, †, ‡ afresh on each page
    MARKS = ['*', '†', '‡', '§', '‖', '¶']; pg = None; k = 0
    for p in paras:
        if not (p.target and p.target[0] == 'D'): continue
        if p.start != pg: pg = p.start; k = 0
        for x in p.items:
            if x[0] == 'pb' and x[1] != pg: pg = x[1]; k = 0
            elif x[0] == 'note': p.notes[x[1]]['mark'] = MARKS[k]; k += 1

# a word that the print divides at the end of a page: joined, with the page break inside it; a compound keeps its hyphen
KEEPHY = {'short-lived', 'pains-taking'}


def join_breaks(p):
    it = p.items; j = 0
    while j < len(it):
        if it[j][0] != 'pb': j += 1; continue
        k = j - 1
        while k >= 0 and it[k][0] == 'c' and it[k][1] == ' ': k -= 1
        m = j + 1
        while m < len(it) and it[m][0] == 'c' and it[m][1] == ' ': m += 1
        if not (k > 0 and it[k][0] == 'c' and it[k][1] == '-' and it[k - 1][0] == 'c' and it[k - 1][1].isalpha()
                and m < len(it) and it[m][0] == 'c' and (it[m][1].islower() or it[m][1].isupper() and it[k - 1][1].isupper())):   # FOR-|FEITED
            j += 1; continue
        a = k - 1
        while a > 0 and it[a - 1][0] == 'c' and it[a - 1][1].isalpha(): a -= 1
        b = m
        while b < len(it) and it[b][0] == 'c' and it[b][1].isalpha(): b += 1
        word = ''.join(x[1] for x in it[a:k]) + '-' + ''.join(x[1] for x in it[m:b])
        keep = word.lower() in KEEPHY
        report['word divided at a page break, joined' if not keep else 'compound divided at a page break, hyphen kept'].append(word)
        it[k:m] = ([it[k]] if keep else []) + [it[j]]
        j = k + 2


for p in paras:
    if p.target is not None: join_breaks(p)

# ---------- units ----------
units = []; titles = {}
bytarget = collections.OrderedDict()
for p in paras:
    if p.target is None: report['paragraph outside the map'].append(p.text()[:60]); continue
    if not p.text().strip() and not p.notes:
        if getattr(p, 'fixes', None) and bytarget.get(p.target[:2]): bytarget[p.target[:2]][-1].fixes = getattr(bytarget[p.target[:2]][-1], 'fixes', []) + p.fixes
        continue
    bytarget.setdefault(p.target[:2], []).append(p)
for (book, chap), ps in bytarget.items():
    if book in C['chapters']:
        tl = C['titles'].get('%s.%s' % (book, chap))
        if tl and '{first}' in tl:
            fw = re.sub(r'\s+', ' ', ps[0].text()).strip().split(' ')
            tl = tl.replace('{first}', ' '.join(fw[:10]).rstrip('.,;:') + ('…' if len(fw) > 10 else ''))
        if tl: titles['%s.%s' % (book, chap)] = tl
        if book in C['titles']: titles[book] = C['titles'][book]
    else:
        titles[book] = C['titles'][book]
    if book in C['single']: groups = [ps]
    else:
        groups = []; pend = []
        for p in ps:
            pend.append(p)
            if sum(len(q.text().strip()) for q in pend) >= MIN: groups.append(pend); pend = []
        if pend:
            if groups: groups[-1] += pend
            else: groups.append(pend)
    for n, g in enumerate(groups, 1):
        uid = book if book in C['single'] else ('%s.%s.%d' % (book, chap, n) if book in C['chapters'] else '%s.%d' % (book, n))
        units.append({'id': uid, 'vol': volof(book), 'book': book, 'chap': chap, 'para': '0' if book in C['single'] else str(n),
                      'kind': KIND.get(book, 'section'), 'paras': g})
report['heads'] = {'%s.%s' % k: v for k, v in heads.items() if k}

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
    return ''.join(out).replace('\ue000', '[').replace('\ue001', ']')


def unnum_leaf(u, lo, hi):
    """The leaf of a unit on unnumbered pages: the best OCR match of its words among leaves lo..hi."""
    ws = pairs(owords(' '.join(p.text() for p in u['paras'])))
    if not ws: return lo, 0
    return max(((len(ws & LP[u['vol']][c]) / len(ws), c) for c in range(lo, min(hi, len(LP[u['vol']])))))[::-1]


def url(vol, leaf): return 'https://archive.org/details/%s/page/n%d/mode/1up' % (C['vols'][vol][0], leaf)


sections = []; last_unnum = {}; fixed = []
for u in units:
    items = []; notes = []; vol = u['vol']; leaf_of = LEAF[vol]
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
    nrecs = []
    for n in notes:
        nitems = []
        for i, q in enumerate(n['paras']):
            if i: nitems.append(('c', ' ', False))
            nitems += q.items
        nh = re.sub(r'\s+', ' ', build(nitems)).strip()
        nh = re.sub(r'\s*<i>\s*</i>\s*', ' ', nh).strip()
        nrecs.append({'mark': n['mark'], 'html': nh})
    h = re.sub(r'\x00N\d+\x00', '', h).replace('</i><i>', '')   # a note call inside italics
    pages = []

    def add(tok, leaf):
        if leaf is None and re.fullmatch(r'\d+', tok):
            n = int(tok)
            leaf = leaf_of[str(n - 1)] + 1 if leaf_of.get(str(n - 1)) is not None else (leaf_of[str(n + 1)] - 1 if leaf_of.get(str(n + 1)) is not None else None)
        printed = tok.split('\x02')[0]
        for lo, hi, pre, off in C.get('pageno', {}).get(vol, []):
            if leaf is not None and lo <= leaf <= hi and re.fullmatch(r'\d+', printed):
                if pre + str(leaf + off) != printed: report['%s page numbers of the print other than Winch\'s' % vol].append((printed, pre + str(leaf + off)))
                printed = pre + str(leaf + off)
        pages.append({'vol': vol, 'scan': leaf + 1 if leaf is not None else 0, 'printed': printed, 'leaf': leaf if leaf is not None else 0, 'tok': tok})
    pg = u['paras'][0].start
    if u['book'] in C['unnum']:
        lo, hi = lo_hi[vol]
        win = (last_unnum.get(vol, 0), lo)
        if win[0] >= win[1]: report['unnumbered unit after the numbered pages'].append((u['id'], win)); win = (0, lo)
        lf, scr = unnum_leaf(u, *win)
        if u['book'] in C.get('unnum_leaf', {}): lf, scr = C['unnum_leaf'][u['book']], 1.0
        elif scr < 0.3 and vol in last_unnum: lf = last_unnum[vol]
        last_unnum[vol] = lf
        report['unnumbered units'].append((u['id'], lf, round(scr, 2)))
        if scr < 0.3: report['unnumbered unit with a weak OCR match'].append((u['id'], round(scr, 2), lf))
        add('[%d]' % (lf + 1), lf)
    else:
        if pg is None: report['unit without a page'].append(u['id']); add('', None)
        else: add(pg, leaf_of.get(pg))

    def pbsub(m):
        add(m.group(1), leaf_of.get(m.group(1))); q = pages[-1]
        return '<span class="pb" data-pg="%s:%d"> p. %s </span>' % (vol, q['scan'], q['printed'])
    h = re.sub(r'\x00PB([^\x00]+)\x00', pbsub, h)
    h = re.sub(r' +', ' ', h)
    # one space at a break between words, before the marker (docs/FORMAT.md); none at a break inside a word
    h = re.sub(r'( ?)(<span class="pb"[^>]*>[^<]*</span>)( ?)', lambda m: (' ' if m.group(1) or m.group(3) else '') + m.group(2), h)
    h = h.replace('\x00P\x00', '<span class="para"></span>')
    h = re.sub(r'\s*(<span class="para"></span>)\s*', r'\1', h)
    h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*(<span class="para"></span>)', r'\2\1', h).strip()
    h = re.sub(r'^(<span class="para"></span>)+|(<span class="para"></span>)+$', '', h)
    m_end = re.search(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*$', h)
    if m_end: h = h[:m_end.start()]; pages.pop(); report['page break at the end of a unit, moved on'].append(u['id'])
    seen = set(); pages[:] = [q for q in pages if not (q['tok'] in seen or seen.add(q['tok']))]
    for q in pages: del q['tok']; q['z'] = url(q['vol'], q['leaf'])
    for q in pages:
        if q['printed'] and not q['scan']: report['page without a leaf'].append((u['id'], q['printed']))
    for p in u['paras']:
        for f in getattr(p, 'fixes', []):
            fixed.append(f)
            if f[0] != u['id']: report['correction in another unit than its entry names'].append((f[0], u['id'], f[1][:40]))
    rec = {'id': u['id'], 'book': u['book'], 'chap': u['chap'], 'para': u['para'], 'kind': u['kind'], 'html': h, 'notes': nrecs,
           'pages': pages, 'margin': '', 'citedBy': []}
    sections.append(rec)

report['slip of the XML corrected from the print'] = [f for f in fixed if len(f) == 3 and f in FIX]
report['notes added'] = [f for f in fixed if len(f) == 3 and f not in FIX]
report['notes dropped'] = [f for f in fixed if len(f) == 2]
assert len(fixed) == len(FIX) + len(NOTEADD) + len(NOTEDROP), (len(fixed), len(FIX), len(NOTEADD), len(NOTEDROP))
# the third edition (1800): its changes of wording and its additions, read on the page images (work/mackintosh/ds/changes1800.json,
# tools/transcription/mvg_1800.py): each item marked as the viewer composes it, a span v73 on the 1799 words it changes or drops,
# a span d58 with the 1800 words, for the "1800 edition" layer
if KEY == 'ds' and os.path.exists(os.path.join(W, 'ds', 'changes1800.json')):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import mvg_1800
    mvg_1800.mark(sections, report)
ids = [s['id'] for s in sections]
dup = [k for k, v in collections.Counter(ids).items() if v > 1]
assert not dup, dup
data = {'sections': sections, 'titles': titles, 'rows': []}
os.makedirs(OUT, exist_ok=True)
json.dump(data, open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rep = {k: v for k, v in report.items()}
rep['Winch notes dropped'] = len(report['Winch notes dropped'])
json.dump(rep, open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
Ls = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in sections)
print(KEY, len(sections), 'units', dict(collections.Counter(x['book'] for x in sections)), 'notes', sum(len(x['notes']) for x in sections),
      'pb', sum(x['html'].count('class="pb"') for x in sections))
print('length min/median/max', Ls[0], Ls[len(Ls) // 2], Ls[-1])
for k, v in rep.items():
    if k == 'heads' or k.startswith('Winch additions'): print(' ', k, len(v)); continue
    print(' ', k, len(v) if isinstance(v, (list, dict)) else v, (v[:8] if isinstance(v, list) else v if isinstance(v, dict) and len(v) < 6 else ''))
