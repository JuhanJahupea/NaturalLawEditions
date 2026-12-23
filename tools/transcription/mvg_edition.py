# mvg_edition.py <key> <data.json>: write editions/<id>/edition.json for one of the four Mackintosh editions (key vg, lp, ds, sf;
# tools/transcription/mvg_data.py): the fixed fields below, the divisions and the go-to patterns. An existing file keeps its version,
# date, layers and reuse block.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
KEY = sys.argv[1]
D = json.load(open(sys.argv[2])); T = D['titles']
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']
IA = {'VG91': 'bim_eighteenth-century_vindici-gallic-defenc_mackintosh-james-sir_1791_0',
      'LP92': 'bim_eighteenth-century_a-letter-to-the-right-ho_mackintosh-james-sir_1792',
      'DS99': 'cihm_46536', 'MEM36': 'memoirsoflifeofr01mackuoft', 'ER15': 'edinburghreviewo24londuoft'}
WINCH = "Donald Winch's text (Liberty Fund, 2006) in the Online Library of Liberty XML (title 1665)"
LEFT = ("Left out: Winch's introduction, note on the texts, acknowledgments, chronologies, notes (arabic numbers), his additions "
        "in square brackets and the index.")
UNIT = 'A unit is a paragraph of the print (a short one joined to the next). The number counts the units of the division.'


def link(vol): return 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA[vol]


def view(brand, start, ph, prefix, vols):
    return {'brand': brand, 'start': start, 'searchPlaceholder': ph,
            'unitsWord': 'paragraphs', 'chapterWord': 'no.', 'unnumberedLabel': 'no number in the print', 'unnumberedTitle': UNIT,
            'citeUnnumbered': '', 'citePrefix': prefix, 'citePage': ', p. {printed}',
            'pageLink': {'url': link(vols[0][0]), 'title': 'Open the scan of the same page (p. {printed})'},
            'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
            'volumes': {v: {'label': l, 'pageMark': m, 'pageLink': link(v)} for v, l, m in vols}}


div = []


def one(key, label, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': label, 'unitMark': '', 'cite': cite})


def paras(key, label, ulabel, cite, rail=True):
    d = {'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': ulabel + ' ¶ {n}', 'unitMark': '¶', 'cite': cite}
    if rail: d['railUnits'] = True
    div.append(d)


if KEY == 'vg':
    ED = 'mackintosh-vindiciae-1791'
    PREFIX = 'Mackintosh, Vindiciae Gallicae (3rd ed., London 1791)'
    E = {'author': 'James Mackintosh',
         'title': 'Vindiciae Gallicae. Defence of the French Revolution and its English Admirers, against the Accusations of the Right '
                  'Hon. Edmund Burke; including some Strictures on the late Production of Mons. de Calonne',
         'short': 'Vindiciae Gallicae · 1791',
         'imprint': 'London: printed for G. G. J. and J. Robinson, Paternoster-Row, 1791. The third edition, with additions',
         'date': '1791', 'lang': 'en',
         'witness': {'copy': 'Eighteenth Century Collections Online film of the third edition, archive.org '
                             'bim_eighteenth-century_vindici-gallic-defenc_mackintosh-james-sir_1791_0 (page links). Checked against the '
                             'Osmania University copy of the third edition (Digital Library of India, in.ernet.dli.2015.81047).',
                     'contents': 'The title page; the advertisement (April 1791); the advertisement to the third edition; the '
                                 'introduction (pp. i–xiii); Sections I–VI (pp. 1–377), Section VI new in the third edition. The third '
                                 'edition inserts pp. *203–*205 after p. 202.',
                     'note': "The text is Donald Winch's (Liberty Fund, 2006): the third edition (August 1791), with the page numbers "
                             "of that edition. Winch turns Mackintosh's page references to Burke's Reflections into references to the "
                             "Liberty Fund Burke; the references of 1791 are restored (30). 14 slips of the XML are corrected "
                             "(provenance/PLAN.md). " + LEFT},
         'transcription': WINCH + ", with Winch's page breaks of the third edition, placed on the leaves of the film. Small "
                          "capitals as capitals. Checked word by word against the OCR of the two copies (tools/transcription/mvg_qc.py)."}
    VIEW = view('Mackintosh, Vindiciae Gallicae · 1791', 'Intr.1', 'Search, or go to I.12, sect. 4 ¶ 3, intr 2, adv 1', PREFIX,
                [('VG91', '3rd ed.', '')])
    one('Tit', 'Title page', '{prefix}, title page{page}.')
    paras('Adv', 'Advertisement', 'Adv.', '{prefix}, advertisement, ¶ {n}{page}.')
    paras('Adv3', 'Advertisement to the Third Edition', 'Adv. 3', '{prefix}, advertisement to the third edition, ¶ {n}{page}.')
    paras('Intr', 'Introduction', 'Intr.', '{prefix}, introduction, ¶ {n}{page}.')
    for k in range(1, 7):
        paras('S%d' % k, 'Section %s' % ROMAN[k], 'Sect. %s' % ROMAN[k], '{prefix}, sect. %s, ¶ {n}{page}.' % ROMAN[k])
    goto = []
    for k in range(1, 7):
        a = '(?:%d|%s)' % (k, ROMAN[k])
        goto += [{'re': '^(?:s(?:ect(?:ion)?)?\\.?\\s*)?%s[\\s.,¶]+(\\d+)$' % a, 'id': 'S%d.{1}' % k},
                 {'re': '^s(?:ect(?:ion)?)?\\.?\\s*%s$' % a, 'id': 'S%d.1' % k}]
    goto += [{'re': '^intr(?:o(?:duction)?)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Intr.{1}'},
             {'re': '^adv(?:ertisement)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Adv.{1}'},
             {'re': '^adv(?:ertisement)?\\.?\\s*(?:3|iii|third)\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Adv3.{1}'},
             {'re': '^tit(?:le)?$', 'id': 'Tit'}]
elif KEY == 'lp':
    ED = 'mackintosh-letter-pitt-1792'
    PREFIX = 'Mackintosh, A Letter to the Right Honourable William Pitt (London 1792)'
    E = {'author': 'James Mackintosh',
         'title': 'A Letter to the Right Honourable William Pitt, on his Apostacy from the Cause of Parliamentary Reform. To which is '
                  'subjoined an Appendix, containing important Documents on that Subject',
         'short': 'Letter to William Pitt · 1792',
         'imprint': 'London: printed by T. Gillet, (19) Bartholomew-Close, and sold by H. D. Symonds, Paternoster-Row, 1792',
         'date': '1792', 'lang': 'en',
         'witness': {'copy': 'Eighteenth Century Collections Online film, archive.org '
                             'bim_eighteenth-century_a-letter-to-the-right-ho_mackintosh-james-sir_1792 (page links). No other copy was '
                             'found.',
                     'contents': 'The title page; the advertisement (pp. iii–iv); the letter (pp. 1–50); the appendix, Nos. I–IX and '
                                 'the extracts from Pitt\'s speech of 30 April 1792 (pp. 1–18).',
                     'note': "The text is Donald Winch's (Liberty Fund, 2006): the pamphlet of 1792, with its page numbers. Winch marks "
                             "the breaks between the extracts of the appendix with “[…]”; the print sets a space or a rule there, and the "
                             "edition a new paragraph. The two columns of "
                             "appendix No. IX are printed one after the other. 8 slips of the XML are corrected (provenance/PLAN.md). " + LEFT},
         'transcription': WINCH + ", with Winch's page breaks of 1792, placed on the leaves of the film. Small capitals as "
                          "capitals. Checked word by word against the OCR of the film (tools/transcription/mvg_qc.py)."}
    VIEW = view('Mackintosh, A Letter to William Pitt · 1792', 'L.1', 'Search, or go to letter 12, app 3, app 8.2, adv 1', PREFIX,
                [('LP92', '1792', '')])
    one('Tit', 'Title page', '{prefix}, title page{page}.')
    paras('Adv', 'Advertisement', 'Adv.', '{prefix}, advertisement, ¶ {n}{page}.')
    paras('L', 'The Letter', 'Letter', '{prefix}, ¶ {n}{page}.')
    div.append({'key': 'App', 'label': 'Appendix', 'chapters': True, 'chapterNumbers': False, 'introWord': '',
                'unitLabel': 'App. {chap} ¶ {n}', 'unitMark': '¶', 'introLabel': 'App. 0 ¶ {n}',
                'cite': '{prefix}, appendix, App. {chap} ¶ {n}{page}.', 'citeIntro': '{prefix}, appendix{page}.'})
    goto = [{'re': '^(?:l(?:etter)?\\.?\\s*)?(?:¶\\s*)?(\\d+)$', 'id': 'L.{1}'},
            {'re': '^app(?:endix)?\\.?\\s*(?:no\\.?\\s*)?(\\d+)[\\s.,¶]+(\\d+)$', 'id': 'App.{1}.{2}'},
            {'re': '^app(?:endix)?\\.?\\s*(?:no\\.?\\s*)?(\\d+)$', 'id': 'App.{1}.1'},
            {'re': '^adv(?:ertisement)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Adv.{1}'},
            {'re': '^tit(?:le)?$', 'id': 'Tit'}]
elif KEY == 'ds':
    ED = 'mackintosh-discourse-1799'
    PREFIX = 'Mackintosh, A Discourse on the Study of the Law of Nature and Nations (2nd ed., London 1799)'
    E = {'author': 'James Mackintosh',
         'title': "A Discourse on the Study of the Law of Nature and Nations; introductory to a Course of Lectures on that Science, to "
                  "be commenced in Lincoln's Inn Hall, on Wednesday, Feb. 13, 1799, in pursuance of an Order of the Honourable Society "
                  "of Lincoln's Inn. With extracts from the lectures",
         'short': 'Discourse on the Law of Nature and Nations · 1799',
         'imprint': "London: printed for T. Cadell, jun. and W. Davies, in the Strand; J. Debrett, Piccadilly; and W. Clarke, Portugal "
                    "Street, Lincoln's Inn, 1799. The second edition. The extracts from the lectures: Memoirs of the Life of the Right "
                    "Honourable Sir James Mackintosh, edited by his son, Robert James Mackintosh, vol. I (London: Edward Moxon, 1836), pp. 111–22",
         'date': '1799', 'lang': 'en',
         'witness': {'copy': "The second edition: Queen's University (Kingston) copy, CIHM microfiche 46536, archive.org cihm_46536 (page "
                             "links), checked against the University of Michigan copy (adiscourseonstu01mackgoog). The Memoirs: the "
                             "University of Toronto copy of vol. I, archive.org memoirsoflifeofr01mackuoft (page links), checked against "
                             "the New York Public Library copy (memoirslifesirj02mackgoog).",
                     'contents': 'The title page; the Discourse (pp. 1–68) with its notes; the extracts from the lectures that the '
                                 'Memoirs print (vol. I, pp. 111–22).',
                     'note': "Winch prints the Discourse of the Miscellaneous Works (1846), which the son revised. The text here is "
                             "the second edition of 1799: the reprint of 1828 keyed by Project Gutenberg (no. 29372), corrected to 1799 "
                             "where both copies of 1799 agree against it and on the page images (provenance/PLAN.md). The note marks "
                             "*, †, ‡ run anew on each page as in 1799. The notes that the third edition (1800) adds, which Winch quotes, "
                             "are the layer \u201c1800 edition\u201d. The extracts from the lectures are Winch's text of the Memoirs. " + LEFT},
         'transcription': "The Discourse: the keyed text of 1828 (Project Gutenberg 29372), corrected on the two copies of 1799; each "
                          "leaf of the Queen's copy placed in the text by its first words. The extracts: " + WINCH + ", with Winch's "
                          "page breaks of the Memoirs. Checked word by word against the OCR of the copies (tools/transcription/mvg_qc.py)."}
    VIEW = view('Mackintosh, A Discourse on the Law of Nature and Nations · 1799', 'D.1', 'Search, or go to D 12, discourse 30, lec 4',
                PREFIX, [('DS99', '1799', ''), ('MEM36', 'Memoirs i', 'Memoirs i,')])
    one('Tit', 'Title page', '{prefix}, title page{page}.')
    paras('D', 'The Discourse', 'Disc.', '{prefix}, ¶ {n}{page}.')
    paras('Lec', 'Extracts from the lectures', 'Lect.', '{prefix}, extracts from the lectures (Memoirs, vol. I, 1836), ¶ {n}{page}.')
    goto = [{'re': '^(?:d(?:isc(?:ourse)?)?\\.?\\s*)?(?:¶\\s*)?(\\d+)$', 'id': 'D.{1}'},
            {'re': '^lec(?:t(?:ures?)?)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Lec.{1}'},
            {'re': '^tit(?:le)?$', 'id': 'Tit'}]
elif KEY == 'sf':
    ED = 'mackintosh-state-of-france-1815'
    PREFIX = 'Mackintosh, [On the State of France in 1815], Edinburgh Review 24, no. 48 (February 1815)'
    E = {'author': 'James Mackintosh',
         'title': 'On the State of France in 1815',
         'short': 'On the State of France · 1815',
         'imprint': 'The Edinburgh Review, or Critical Journal, vol. XXIV, no. XLVIII (February 1815), art. XIV, pp. 518–37. Edinburgh: '
                    'printed by David Willison, for Archibald Constable and Company, Edinburgh; and Longman, Hurst, Rees, Orme and Brown, '
                    'London, 1815',
         'date': '1815', 'lang': 'en',
         'witness': {'copy': 'The University of Toronto copy of the Edinburgh Review vol. 24, archive.org edinburghreviewo24londuoft '
                             '(page links), checked against a second copy of no. 48 (sim_edinburgh-review-critical-journal_1815-02_24_48).',
                     'contents': 'Art. XIV of the number, a review of tracts by Benjamin Constant, John Scott\'s A Visit to Paris in '
                                 '1814 and Birkbeck\'s Notes on a Journey through France, unsigned. The text runs from p. 518 (“To '
                                 'appreciate the effects of the French Revolution”) to the end of the article on p. 537. The opening of '
                                 'the article (pp. 505–17) is not in Winch and is left out.',
                     'note': "Winch prints the text of the Miscellaneous Works (1846), which the son cut and restyled, and the end of "
                             "the article from the Review. The text here is the Review: the Works' text corrected where the two copies "
                             "of the Review agree against it and on the page images; the passages the Works leave out (the quotations "
                             "from Birkbeck and Scott with two notes, pp. 519–22, and four clauses) are put back from the Review "
                             "(provenance/PLAN.md). " + LEFT},
         'transcription': WINCH + ", corrected to the Review. Each leaf of the Toronto copy placed in the text by its first words. "
                          "Collated word by word with the OCR of the two copies (tools/transcription/mvg_qc.py, mvg_collate.py)."}
    VIEW = view('Mackintosh, On the State of France · 1815', 'F.1', 'Search, or go to F 12, 20', PREFIX, [('ER15', 'ER 24', '')])
    paras('F', 'On the State of France in 1815', 'F', '{prefix}, ¶ {n}{page}.')
    goto = [{'re': '^(?:f\\.?\\s*)?(?:¶\\s*)?(\\d+)$', 'id': 'F.{1}'}]
VIEW['goto'] = goto
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
out = {'format': 'nle-edition/1', 'id': ED, 'version': old.get('version', '1.0'), 'changed': old.get('changed', '2026-12-23')}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])})
if 'reuse' in old: out['reuse'] = old['reuse']
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns')
