# hoc_edition.py [edition ...]: write editions/<id>/edition.json for the four editions of rank 41 (tools/transcription/hoc_common.py):
# the fixed fields below, the divisions and the go-to patterns. An existing file keeps its version, date, layers and reuse block.
# The data come from tools/transcription/hoc_data.py (work/hutcheson_occasional/<key>/data.json). Default: all four.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hoc_common import EDS, ROOT, LF, ia_link, data_path
LAU, FAB, BUR, PAT = list(EDS)
TR = ("New transcription of the page images (work/hutcheson_occasional/tr/%s): Claude Sonnet read each page, Claude Opus read it "
      "again against the image (tools/transcription/TRANSCRIBE_PROMPT_HOC.md, CHECK_PROMPT_HOC.md). Reading text "
      "(tools/transcription/hoc_data.py): long s as s, line-end hyphens joined, the quotation marks the print repeats at the line "
      "starts of a quotation dropped, and the space the print sets before ; : ? ! removed; spelling, capitals, italics, other "
      "punctuation and misprints as printed. Small capitals as capitals. A word divided at a page break is joined, and the break "
      "follows it. A paragraph under 300 characters joins the next. Footnotes stand with the paragraph that holds their call, and "
      "the call stays in the text. ")
QC29 = ("Checked word by word against archive.org's OCR of the same film, of the 1734 reissue (the same sheets), of the Oxford copy of "
        "1729 (Google) and of the Glasgow prints of 1750 and 1772 (tools/transcription/hoc_collate.py); every place where two of them "
        "agree against the transcription was read on the image.")
LEFT = ("Left out: Liberty Fund's introduction, notes and translations (not open), and the rest of the volume (the private letters, "
        "the other London Journal letters, two letters in French): editions/hutcheson-laughter-1729/provenance/PLAN.md.")
LFNOTE = ("Liberty Fund's volume (%s) was not open: its contents and copy texts are not known, and this edition was not compared "
          "with it. " % LF)
INFO = {
    LAU: {'witness': {'copy': 'Eighteenth Century Collections Online film of vol. I, archive.org '
                              'bim_eighteenth-century_a-collection-of-letters-_arbuckle-james_1729_1 (page links). Checked against the '
                              'film of the 1734 reissue (Hibernicus\'s Letters, bim_eighteenth-century_hibernicuss-letters-or_arbuckle-james_1734_1), '
                              'the Oxford copy of 1729 (acollectionlett00arbugoog), Reflections upon Laughter (Glasgow 1750) and the Glasgow '
                              'print of 1772.',
                      'contents': 'The title page of vol. I, and Nos 10, 11 and 12 (pp. 77–107): three letters on laughter, the first '
                                  'addressed to Hibernicus, the second and third to the Author of the Dublin Journal; the third is signed '
                                  'Philomeides.',
                      'note': LFNOTE + "The letters first appeared in James Arbuckle's Dublin Weekly Journal, Nos X–XII, 5, 12 and 19 June 1725. "
                              "Arbuckle's Collection (1729) prints them revised: the address becomes \"To Hibernicus\", No 10 gains a paragraph "
                              "on Aristotle with a Greek quotation, and Hibernicus's covering letter to No X goes. Arbuckle names the author "
                              "of the Inquiry as their writer (Collection, vol. II, p. 429); the Glasgow print of 1750 names Hutcheson. The "
                              "journal's readings are in the layer \"Dublin Weekly Journal\". " + LEFT},
          'transcription': TR % 'HLC29' + QC29},
    FAB: {'witness': {'copy': 'Eighteenth Century Collections Online film of vol. I, archive.org '
                              'bim_eighteenth-century_a-collection-of-letters-_arbuckle-james_1729_1 (page links). Checked against the '
                              'film of the 1734 reissue, the Oxford copy of 1729 (acollectionlett00arbugoog) and the Glasgow prints of 1750 '
                              'and 1772.',
                      'contents': 'The title page of vol. I, and Nos 45, 46 and 47 (pp. 370–407): three letters on the Fable of the Bees, '
                                  'addressed to Hibernicus and signed P. M., with Hutcheson\'s footnotes (the pages of the Fable he quotes).',
                      'note': LFNOTE + "The letters first appeared in the Dublin Weekly Journal, Nos XLV–XLVII, 4, 12 and 19 February 1725/6. "
                              "Arbuckle names the author of the Inquiry as the writer of \"the forty fifth, forty sixth, and forty seventh "
                              "Papers\" (Collection, vol. II, p. 429). The journal's readings are in the layer \"Dublin Weekly Journal\". " + LEFT},
          'transcription': TR % 'HLC29' + QC29},
    BUR: {'witness': {'copy': 'Eighteenth Century Collections Online film, archive.org bim_eighteenth-century_letters-between-the-late_burnet-gilbert_1735 '
                              '(page links). The film loses letters in the gutter of pp. 59, 60, 66 and 68; they are supplied from the '
                              'Glasgow print of 1772 (Letters concerning the True Foundation of Virtue or Moral Goodness, '
                              'bim_eighteenth-century_letters-concerning-the-t_burnet-gilbert_1772), against which the text was also checked. '
                              'The printer\'s first name on the title page is lost in the film.',
                      'contents': 'The whole print: the title page; Burnet\'s preface (pp. iii–viii); the eight letters to Britannicus of the '
                                  'London Journal, 1725 (pp. 1–72): letter 1 signed Philopatris, letters 2, 4, 5, 7 and 8 by Burnet (signed '
                                  'Philaretus), letters 3 and 6 by Hutcheson (signed Philanthropus); Burnet\'s postscript on the words good '
                                  'and evil (pp. 73–85). The title of each letter names its writer.',
                      'note': LFNOTE + "Burnet's preface says the papers signed Philaretus are his; the title page names \"Mr. Hutchinson\" as "
                              "his correspondent. The first letter, which praises Hutcheson's Inquiry and opens the exchange, names no writer. "
                              "Burnet's preface, letters and postscript are kept with Hutcheson's two letters, because the letters answer one "
                              "another. " + LEFT},
          'transcription': TR % 'HBL35' + "Checked word by word against archive.org's OCR of the same film and of the Glasgow print of 1772 "
                           "(tools/transcription/hoc_collate.py)."},
    PAT: {'witness': {'copy': 'Eighteenth Century Collections Online film, archive.org bim_eighteenth-century_considerations-on-patron_hutcheson-francis_1735 '
                              '(page links). Checked against the print of 1774 (bim_eighteenth-century_considerations-on-patron_hutcheson-francis_1774), '
                              'which adds "A State of the Secession in Scotland in the Year 1773", not Hutcheson\'s and left out.',
                      'contents': 'The title page and the essay (pp. 3–24).',
                      'note': LFNOTE + "London 1735 is the only print of Hutcheson's lifetime. Misprints are kept as printed (\"Sco land\", "
                              "\"Tiends\"). " + LEFT},
          'transcription': TR % 'HCP35' + "Checked word by word against archive.org's OCR of the same film and of the print of 1774 "
                           "(tools/transcription/hoc_collate.py)."},
}


def build(ed):
    info = EDS[ed]
    D = json.load(open(data_path(ed), encoding='utf-8')); T = D['titles']
    div = []

    def one(k, label, cite):
        div.append({'key': k, 'label': label, 'chapterTitle': T.get(k, label), 'unitLabel': label, 'unitMark': '', 'cite': cite})

    def paras(k, label, ulabel, cite):
        div.append({'key': k, 'label': label, 'chapterTitle': T.get(k, label), 'unitLabel': ulabel + ' ¶ {n}', 'unitMark': '¶', 'cite': cite,
                    'railUnits': True})

    def chaptered(k, label, ulabel, cite):
        div.append({'key': k, 'label': label, 'chapters': True, 'chapterNumbers': False, 'unitLabel': ulabel + ' ¶ {n}', 'unitMark': '¶',
                    'cite': cite, 'introWord': '', 'introLabel': '%s.0 ¶ {n}' % k, 'citeIntro': cite})
    one('Tit', 'Title page', '{prefix}, title page{page}.')
    if ed in (LAU, FAB):
        nos = (10, 11, 12) if ed == LAU else (45, 46, 47)
        chaptered('N', 'The letters', 'No {chap}', '{prefix}, No {chap}, ¶ {n}{page}.')
        a = '|'.join(str(n) for n in nos)
        goto = [{'re': '^(?:n(?:o|um(?:b)?)?\\.?\\s*)?(%s)[\\s.,¶]+(\\d+)$' % a, 'id': 'N.{1}.{2}'},
                {'re': '^(?:n(?:o|um(?:b)?)?\\.?\\s*)?(%s)$' % a, 'id': 'N.{1}.1'}, {'re': '^tit(?:le)?$', 'id': 'Tit'}]
        start = 'N.%d.1' % nos[0]; ph = 'Search, or go to %d.3, no %d' % (nos[1], nos[2])
    elif ed == BUR:
        paras('Pref', 'Preface', 'Pref.', '{prefix}, preface, ¶ {n}{page}.')
        chaptered('L', 'Letters', 'Letter {chap}', '{prefix}, letter {chap}, ¶ {n}{page}.')
        paras('PS', 'Postscript', 'PS', '{prefix}, postscript, ¶ {n}{page}.')
        goto = [{'re': '^(?:l(?:etter)?\\.?\\s*)?([1-8])[\\s.,¶]+(\\d+)$', 'id': 'L.{1}.{2}'}, {'re': '^l(?:etter)?\\.?\\s*([1-8])$', 'id': 'L.{1}.1'},
                {'re': '^pref(?:ace)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Pref.{1}'}, {'re': '^p(?:ost)?s(?:cript)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'PS.{1}'},
                {'re': '^tit(?:le)?$', 'id': 'Tit'}]
        start = 'L.1.1'; ph = 'Search, or go to letter 3, 6.2, pref 4, ps 10'
    else:
        paras('E', 'Considerations on Patronages', 'E', '{prefix}, ¶ {n}{page}.')
        goto = [{'re': '^(?:¶\\s*)?(\\d+)$', 'id': 'E.{1}'}, {'re': '^tit(?:le)?$', 'id': 'Tit'}]
        start = 'E.1'; ph = 'Search, or go to 12'
    VIEW = {'brand': '%s, %s' % ('Hutcheson' if ed != BUR else 'Hutcheson and Burnet', info['short']), 'start': start,
            'searchPlaceholder': ph, 'unitsWord': 'paragraphs', 'chapterWord': 'letter' if ed == BUR else 'No',
            'unnumberedLabel': 'no number in the print',
            'unnumberedTitle': 'A unit is a paragraph of the text (a short one joined to the next). The number counts the units of the '
                               + ('letter or division.' if ed == BUR else 'paper.' if ed in (LAU, FAB) else 'essay.'),
            'citeUnnumbered': '', 'citePrefix': info['cite'], 'citePage': ', p. {printed}',
            'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>', 'goto': goto,
            'pageLink': {'url': ia_link(info['ia']), 'title': 'Open the scan of the same page (p. {printed})'},
            'volumes': {info['vol']: {'label': '', 'pageMark': '', 'pageLink': ia_link(info['ia'])}}}
    p = os.path.join(ROOT, 'editions', ed, 'edition.json')
    old = json.load(open(p)) if os.path.exists(p) else {}
    out = {'format': 'nle-edition/1', 'id': ed, 'version': old.get('version', '1.0'), 'changed': old.get('changed', '2026-12-23'),
           'author': info['author'], 'title': info['title'], 'short': info['short'], 'imprint': info['imprint'], 'date': info['date'],
           'lang': 'en', 'witness': INFO[ed]['witness'], 'transcription': INFO[ed]['transcription'],
           'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])}
    if 'reuse' in old: out['reuse'] = old['reuse']
    out['viewer'] = VIEW
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
    print(p, len(div), 'divisions', len(goto), 'go-to patterns')


for ed in (sys.argv[1:] or list(EDS)): build(ed)
