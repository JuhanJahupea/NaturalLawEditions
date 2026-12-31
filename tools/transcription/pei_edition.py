# pei_edition.py: write editions/pufendorf-einleitung-1682/edition.json for Pufendorf's Einleitung zu der Historie der
# vornehmsten Reiche und Staaten (Frankfurt am Main 1682): the fixed fields below, the divisions, the go-to patterns and the
# layers. The version and its date are set here (1.1, 2026-12-30: the layers of the changes of 1683 and 1684 and of the Errata,
# the corrections of tools/transcription/pei_fix.py).
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = 'pufendorf-einleitung-1682'
PREFIX = 'Pufendorf, Einleitung zu der Historie der vornehmsten Reiche und Staaten (Frankfurt am Main 1682)'
DTA = ('Deutsches Textarchiv, pufendorf_einleitung_1682 (https://www.deutschestextarchiv.de/pufendorf_einleitung_1682; DTAID 20463, '
       'urn:nbn:de:kobv:b4-20463-5)')
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII']
E = {'format': 'nle-edition/1', 'id': ED, 'version': '1.1', 'changed': '2026-12-30',
     'author': 'Samuel Pufendorf',
     'title': 'Einleitung zu der Historie der Vornehmsten Reiche und Staaten/ so itziger Zeit in Europa sich befinden',
     'short': 'Einleitung zu der Historie · 1682',
     'imprint': 'Franckfurt am Mayn: in Verlegung Friderich Knochens, druckts Johannes Haaß, 1682',
     'date': '1682', 'lang': 'de',
     'witness': {'copy': 'SLUB Dresden, Hist.univ.A.951-1, in the images of the Deutsches Textarchiv (944 images)',
                 'contents': 'The title page (scan 7); the publisher Friedrich Knoch\'s dedication to Ernst Ludwig, hereditary prince of '
                             'Hessen, dated Frankfurt, 6 September 1682 (scans 9–22); Pufendorf\'s Vorrede "An den Günstigen Leser" '
                             '(scans 23–30); twelve chapters in 248 §§ (pp. 1–895, scans 31–925): I the ancient monarchies and Rome, '
                             'II Spain, III Portugal, IV England, V France, VI the Netherlands, VII the Swiss, VIII Germany, IX Denmark, '
                             'X Poland, XI Muscovy, XII the papacy; the Register (scans 927–939); the Errata (scan 940).',
                 'note': 'The first edition. Page = scan − 30 from p. 1. Six page numbers are misprinted; the edition gives the printed '
                         'number with the right one after it ("142 [242]"). Three §§ carry a wrong number in the print: "§. 1." for § 12 '
                         'of chapter II (p. 109), "§. 12." for § 17 of chapter VIII (p. 608), "§. 19." for § 16 of chapter XII (p. 765); '
                         'the units follow the sequence, the text keeps the print. The Errata are printed as a unit; the layer "Errata of '
                         '1682" sets each on the words it corrects, and the text keeps the print. The prints of 1683 and 1684 ("Zum '
                         'andernmal gedruckt und verbessert") are compared in the layer "1683 and 1684 editions". '
                         'Page links open the DTA image of the page.'},
     'transcription': ('The Deutsches Textarchiv\'s double-keyed transcription of this copy (TEI of 2025-02-28), converted to page files '
                       '(texts/pufendorf-einleitung-1682/PEI82.json) and read again against the page images: Claude Sonnet listed the '
                       'differences on every page, Claude Opus decided each of them on the image; 226 corrections and 137 pages of side notes '
                       'replaced, one correction by hand. Later checks corrected 17 side-note words divided at a line end, two Register '
                       'entries run together and one word order (C.8.7), in tools/transcription/pei_fix.py. Reading text with long s as s, line-end hyphens joined (a hyphen before a capital '
                       'kept), no space before a comma, colon, semicolon, question or exclamation mark or before a virgule; spelling, '
                       'misprints, umlauts, tildes, "ꝛc." and italics as printed; roman type among Fraktur is not marked. Running heads, '
                       'signatures and catchwords are left out; headings stand as titles. Side notes stand as the unit\'s margin text. '
                       'Marks of doubt in brackets: [?] a letter, [...] lost letters, [x?] a letter the print does not show clearly.'),
     'source': {'text': DTA, 'licence': 'CC BY-SA 4.0', 'licenceUrl': 'https://creativecommons.org/licenses/by-sa/4.0/',
                'note': 'The text of this edition derives from the Deutsches Textarchiv\'s transcription, distributed under the Creative '
                        'Commons Attribution-ShareAlike 4.0 licence (TEI header of 2025-02-28), and is distributed under the same licence. '
                        'Credit: Deutsches Textarchiv, Berlin-Brandenburgische Akademie der Wissenschaften.'},
     'text': 'text.json', 'aliases': {}}
VIEW = {'brand': 'Pufendorf, Einleitung zu der Historie · 1682', 'start': 'C.1.1',
        'searchPlaceholder': 'Search, or go to 2.12, II § 12, vorrede',
        'unitsWord': '§§', 'chapterWord': 'Capitel', 'unnumberedLabel': 'no number in the print', 'unnumberedTitle': '',
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', p. {printed}',
        'pageLink': {'url': 'https://www.deutschestextarchiv.de/media/images/pufendorf_einleitung_1682/pufendorf_einleitung_1682_{facs}_1600px.jpg',
                     'title': 'Open the DTA image of the same page (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
        'volumes': {'PEI82': {'label': 'SLUB Dresden copy', 'pageMark': ''}},
        'goto': [{'re': '^tit', 'id': 'Tit'}, {'re': '^(?:ded|widm)', 'id': 'Ded'}, {'re': '^(?:vorr|pref)', 'id': 'Vorr'},
                 {'re': '^reg', 'id': 'Reg'}, {'re': '^err', 'id': 'Err'},
                 {'re': '^(?:c(?:ap)?\\.?\\s*)?(\\d+)\\s*(?:[.,:]|§)\\s*§?\\s*(\\d+)$', 'id': 'C.{1}.{2}'}] +
                [{'re': '^(?:c(?:ap)?\\.?\\s*)?%s\\s*(?:[.,:]|§|\\s)\\s*§?\\s*(\\d+)$' % ROMAN[c].lower(), 'id': 'C.%d.{1}' % c} for c in range(12, 0, -1)]}
DIV = [{'key': 'Tit', 'label': 'Titelblatt', 'chapterTitle': 'Titelblatt', 'unitLabel': 'Titelblatt', 'unitMark': '', 'cite': '{prefix}, title page.'},
       {'key': 'Ded', 'label': 'Widmung', 'chapterTitle': 'Widmung an Ernst Ludwig, Erbprinz zu Hessen (Friedrich Knoch, 1682)',
        'unitLabel': 'Widmung', 'unitMark': '', 'cite': '{prefix}, dedication{page}.'},
       {'key': 'Vorr', 'label': 'Vorrede', 'chapterTitle': 'Vorrede/ An den Günstigen Leser.', 'unitLabel': 'Vorrede', 'unitMark': '',
        'cite': '{prefix}, Vorrede{page}.'},
       {'key': 'C', 'label': 'Einleitung', 'chapters': True, 'unitLabel': 'Cap. {chap} § {n}', 'unitMark': '§',
        'cite': '{prefix}, cap. {chap}, § {n}{page}.', 'railUnits': True},
       {'key': 'Reg', 'label': 'Register', 'chapterTitle': 'Register/ Der vornehmsten Sachen.', 'unitLabel': 'Register', 'unitMark': '',
        'cite': '{prefix}, Register{page}.'},
       {'key': 'Err', 'label': 'Errata', 'chapterTitle': 'Errata', 'unitLabel': 'Errata', 'unitMark': '', 'cite': '{prefix}, Errata{page}.'}]
LAYERS = [{'id': 'english', 'file': 'layers/english.json', 'kind': 'translation', 'label': 'English',
           'panelNote': 'Translated by Jodocus Crull, An Introduction to the History of the Principal Kingdoms and States of Europe '
                        '(London 1695), p. {page}, in the text of Michael J. Seidler\'s edition (Indianapolis: Liberty Fund, 2013). '
                        'Seidler\'s notes, insertions and restorations are left out; Crull\'s additions and changes are kept. Crull\'s '
                        'shoulder notes and marginal dates stand as the notes. The page breaks are those of 1695. Crull\'s dedication and '
                        'his chapter XIII (Sweden) have no German counterpart and are not in the layer. Sentence alignment by machine.',
           'toggle': False},
          {'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
           'tooltip': 'English translations of the Latin and French phrases in the German. Dotted underline in the text: hover to read; '
                      'the list follows each section.'},
          {'id': 'changes-1683', 'file': 'layers/changes-1683.json', 'kind': 'variants', 'label': '1683 and 1684 editions',
           'default': False,
           'tooltip': 'Where the revised prints of 1683 and 1684 read other words: found by the OCR of both prints, a sample read on '
                      'the images. Struck through: the 1682 words they change or drop; after them, the words of 1683. Spelling is '
                      'not compared.',
           'tag': '1683', 'otherTag': '1683, 1684', 'baseTag': '1682', 'otherLinkLabel': '1683 page',
           'otherTitle': 'reading of 1683 and 1684', 'otherLater': True},
          {'id': 'corrections', 'file': 'layers/corrections.json', 'kind': 'variants', 'label': 'Errata of 1682', 'default': False,
           'tooltip': 'The Errata printed at the end of the book, on the words they correct. The text keeps the print.',
           'tag': 'Errata', 'otherTag': 'Errata', 'baseTag': '1682', 'otherLinkLabel': '', 'otherTitle': 'reading of the Errata'}]
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
E['reuse'] = old.get('reuse') or {'baseTag': 'Pufendorf', 'sourceLabel': 'source', 'families': []}
E['viewer'] = VIEW; E['divisions'] = DIV
E['layers'] = [l for l in LAYERS] + [l for l in old.get('layers', []) if l['id'] not in {x['id'] for x in LAYERS}]
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(E, f, ensure_ascii=False, indent=1); f.write('\n')
print('edition.json: %d divisions, %d go-to patterns, layers %s' % (len(DIV), len(VIEW['goto']), [l['id'] for l in E['layers']]))
