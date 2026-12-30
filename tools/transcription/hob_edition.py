# hob_edition.py <data.json>: write editions/hobbes-leviathan-1651/edition.json (tools/transcription/hob_data.py): the fixed
# fields below, the divisions, the layers and the go-to patterns. An existing file keeps its version, date and reuse block.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = json.load(open(sys.argv[1])); T = D['titles']
ED = 'hobbes-leviathan-1651'
IA = 'leviathan00hobba'
PREFIX = 'Hobbes, Leviathan (London 1651)'
LINK = 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA
PART_CH = {'I': (1, 16), 'II': (17, 31), 'III': (32, 43), 'IV': (44, 47)}
PART_NAME = {'I': 'Part I. Of Man', 'II': 'Part II. Of Common-wealth', 'III': 'Part III. Of a Christian Common-wealth',
             'IV': 'Part IV. Of the Kingdome of Darknesse'}

E = {'author': 'Thomas Hobbes',
     'title': 'Leviathan, or The Matter, Forme, & Power of a Common-wealth Ecclesiasticall and Civill',
     'short': 'Leviathan · 1651',
     'imprint': 'London: printed for Andrew Crooke, at the Green Dragon in St. Pauls Church-yard, 1651. Folio. The first edition, '
                'with the head ornament on the title page (Wing H2246)',
     'date': '1651', 'lang': 'en',
     'witness': {'copy': 'The keyed text of the Text Creation Partnership (EEBO-TCP A43998, CC0), from the EEBO film of the Head '
                         'edition (Wing H2246, ESTC R17253). Page links go to the Smithsonian Libraries copy of the Head edition on '
                         'archive.org (leviathan00hobba).',
                 'contents': 'The engraved title page, the title page, the dedication to Francis Godolphin (Paris, 15/25 April '
                             '1651), the contents, the Introduction, Parts I–IV (chapters 1–47, pp. 1–396), A Review, and Conclusion. '
                             'The errata leaf is applied to the text and listed in the corrections layer.',
                 'note': 'Three editions bear the date 1651: the Head (Andrew Crooke, printed by William Wilson), and the Bear and the '
                         'Ornaments, both printed later with the false date. The Head is the first and the only one Hobbes saw through '
                         'the press; the Latin Leviathan (Amsterdam 1668) is a different text. The Online Library of Liberty text (title '
                         '869) is the Oxford reprint of 1909 of the Head, with its errata corrected and its letters u, v, i, j and its '
                         'small capitals modernized; it served, with the OCR of two copies of the Head, to check the keyed text '
                         '(provenance/PLAN.md).'},
     'transcription': 'The TCP text, checked word by word against the OLL text of the 1909 reprint and the OCR of two copies of the '
                      'Head edition. Where the TCP text disagrees with the OLL text and the OCR of a copy reads with the OLL, or the '
                      'keyers marked letters as illegible and the OLL reading does not fit, readers looked at the page images. Gaps, '
                      'unreadable stops, the hyphens of compounds broken at a line end, and the ligatures æ and œ are taken from the '
                      'OLL text where it fits the letters the keyers read. The misprints of 1651 stay as printed; the 1909 editor\'s '
                      'additions are left out. Each change to the TCP text is an item of the corrections layer. The marginal notes of '
                      'a paragraph are its marginal summary, joined by " · "; the asterisks that tie 31 of them to a word are not '
                      'keyed. Paragraphs are the print\'s, numbered within their chapter.'}

VIEW = {'brand': 'Hobbes, Leviathan · 1651', 'start': 'Intr.1', 'searchPlaceholder': 'Search, or go to 13.9, I.13.9, intr 2, rc 5',
        'unitsWord': 'paragraphs', 'chapterWord': 'Chap.', 'unnumberedLabel': 'no number in the print',
        'unnumberedTitle': 'The print numbers no paragraphs. A unit is a paragraph of the print; the number counts the paragraphs '
                           'of the chapter (13.9 is the ninth paragraph of chapter 13).',
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', p. {printed}',
        'pageLink': {'url': LINK, 'title': 'Open the scan of the same page (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
        'volumes': {'L51': {'label': 'London 1651', 'pageMark': '', 'pageLink': LINK}}}

div = [
    {'key': 'Fr', 'label': 'Engraved title page', 'chapterTitle': T.get('Fr', 'The engraved title page'), 'unitLabel': 'Engraved title', 'unitMark': '',
     'cite': '{prefix}, engraved title page{page}.'},
    {'key': 'Tit', 'label': 'Title page', 'chapterTitle': T.get('Tit', 'The title page'), 'unitLabel': 'Title page', 'unitMark': '',
     'cite': '{prefix}, title page{page}.'},
    {'key': 'Ded', 'label': 'Dedication', 'chapterTitle': T.get('Ded', 'Dedication'), 'unitLabel': 'Dedication', 'unitMark': '',
     'cite': '{prefix}, dedication{page}.'},
    {'key': 'Cn', 'label': 'Contents', 'chapterTitle': T.get('Cn', 'The Contents of the Chapters.'), 'unitLabel': 'Contents', 'unitMark': '',
     'cite': '{prefix}, contents{page}.'},
    {'key': 'Intr', 'label': 'Introduction', 'chapterTitle': T.get('Intr', 'The Introduction.'), 'unitLabel': 'Intr. ¶ {n}', 'unitMark': '¶',
     'cite': '{prefix}, Introduction, ¶ {n}{page}.', 'railUnits': True},
]
for k in ('I', 'II', 'III', 'IV'):
    div.append({'key': k, 'label': PART_NAME[k], 'chapters': True, 'unitLabel': '{chap}.{n}', 'unitMark': '¶',
                'cite': '{prefix}, ch. {chap}, ¶ {n}{page}.'})
div.append({'key': 'RC', 'label': 'A Review, and Conclusion', 'chapterTitle': T.get('RC', 'A Review, and Conclusion.'),
            'unitLabel': 'R&C ¶ {n}', 'unitMark': '¶', 'cite': '{prefix}, A Review, and Conclusion, ¶ {n}{page}.', 'railUnits': True})

goto = [{'re': '^fr(?:ont(?:ispiece)?)?$|^engr', 'id': 'Fr'},
        {'re': '^tit(?:le)?$', 'id': 'Tit'},
        {'re': '^ded(?:ication)?$', 'id': 'Ded'},
        {'re': '^(?:cn|contents?)$', 'id': 'Cn'},
        {'re': '^intr(?:o(?:duction)?)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Intr.{1}'},
        {'re': '^(?:rc|r&c|review|conclusion)\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'RC.{1}'}]
for k, (a, b) in PART_CH.items():
    goto.append({'re': '^%s[\\s.,]+(?:c(?:h(?:ap)?)?\\.?\\s*)?(\\d+)[\\s.,¶]+(\\d+)$' % k, 'id': k + '.{1}.{2}'})
for k, (a, b) in PART_CH.items():   # chapter.paragraph: the part from the chapter number
    nums = '|'.join(str(n) for n in range(b, a - 1, -1))
    goto.append({'re': '^(?:c(?:h(?:ap)?)?\\.?\\s*)?(%s)[\\s.,¶]+(\\d+)$' % nums, 'id': k + '.{1}.{2}'})
VIEW['goto'] = goto

LAYERS = [
    {'id': 'corrections', 'file': 'layers/corrections.json', 'kind': 'variants', 'label': 'Corrections', 'default': False,
     'tooltip': 'What this text changes in the EEBO-TCP keyed text: the errata of 1651, applied; the words read from the page '
                'images; the gaps, stops, hyphens and ligatures taken from the 1909 reprint. Green: the words concerned.',
     'tag': '1651', 'otherTag': 'TCP', 'otherLinkLabel': '', 'otherTitle': 'TCP reading'},
    {'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
     'tooltip': 'English translations of the Latin and Greek in the text. Dotted underline in the text: hover to read; the list '
                'follows each paragraph.'},
]

p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
out = {'format': 'nle-edition/1', 'id': ED, 'version': old.get('version', '1.0'), 'changed': old.get('changed', '2026-12-30')}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': LAYERS})
if 'reuse' in old: out['reuse'] = old['reuse']
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns')
