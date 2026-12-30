# lok_edition.py [<data.json>]: write editions/locke-two-treatises-1764/edition.json (tools/transcription/lok_data.py): the fixed
# fields below, the divisions and the go-to patterns. An existing file keeps its version, date, layers and reuse block.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lok_shared as S

D = S.load(sys.argv[1] if len(sys.argv) > 1 else os.path.join(S.W, 'data.json')); T = D['titles']
J = S.COPIES[S.LINK]['id']
LINK = 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % J
PREFIX = 'Locke, Two Treatises of Government (London 1764)'
E = {
    'author': 'John Locke',
    'title': 'Two Treatises of Government. In the Former the False Principles and Foundation of Sir Robert Filmer and his Followers '
             'are Detected and Overthrown. The Latter is an Essay concerning the True Original Extent and End of Civil Government',
    'short': 'Two Treatises of Government · 1764',
    'imprint': 'London: A. Millar, H. Woodfall, I. Whiston and B. White, and others, 1764 ("London printed MDCLXXXVIIII; reprinted, '
               'the sixth time"). Edited by Thomas Hollis',
    'date': '1764', 'lang': 'en',
    'witness': {
        'copy': 'The John Carter Brown Library copy, archive.org %s (page links). Checked against the ECCO film of the British '
                'Library copy (%s), the York University copy (%s), and the page images of the copy the XML was keyed from (the '
                'Online Library of Liberty PDF, title 222, from the library of the United Presbyterian College).'
                % (J, S.COPIES['E']['id'], S.COPIES['Y']['id']),
        'contents': 'The title page; Thomas Hollis\'s note on the text on its verso; the half-title; the preface; the contents of '
                    'Books I and II; Book I, Of Government (the First Treatise, §§ 1–169, pp. 1–191); Book II, Of Civil-Government '
                    '(the Second Treatise, §§ 1–243, pp. 193–416). The frontispiece portrait is not given.',
        'note': 'Hollis\'s edition, the first to print Locke\'s last corrections: "collated with the first three Editions" and '
                'corrected from the copy Locke gave Pierre Coste, now at Christ\'s College, Cambridge. The front pages carry no '
                'numbers in the print; they are counted in brackets from the title page ([1]–[10]). The print gives the paragraph '
                'between I §§ 158 and 160 no number (here I.159), and prints II § 241 as "§. 141."; both stand as printed. '
                'Misprints of the print are kept ("governwent", II.1).'},
    'transcription': 'The keyed text of the Online Library of Liberty (Liberty Fund, title 222, Locke_0057.xml), with its page breaks '
                     'of 1764. Small capitals as capitals. Checked word by word against the OCR of three copies of 1764 '
                     '(tools/transcription/lok_qc.py); the places where the copies or a non-word screen disagree with the text were '
                     'read on the page images.',
}
UNNUM = ('The print gives this paragraph no § number: it stands between §§ 158 and 160 of Book I. The 1690 edition and later '
         'editions number it § 159.')
div = [
    {'key': 'Tit', 'label': 'Title page', 'chapterTitle': 'Title page', 'unitLabel': 'Title page', 'unitMark': '', 'cite': '{prefix}, title page{page}.'},
    {'key': 'Adv', 'label': 'Note on this edition', 'chapterTitle': T['Adv'], 'unitLabel': 'Note on this edition', 'unitMark': '',
     'cite': '{prefix}, Hollis\'s note on the text{page}.'},
    {'key': 'HT', 'label': 'Half-title', 'chapterTitle': 'Half-title', 'unitLabel': 'Half-title', 'unitMark': '', 'cite': '{prefix}, half-title{page}.'},
    {'key': 'Pref', 'label': 'Preface', 'chapterTitle': 'Preface', 'unitLabel': 'Pref. ¶ {n}', 'unitMark': '¶',
     'cite': '{prefix}, preface, ¶ {n}{page}.', 'railUnits': True},
    {'key': 'CnI', 'label': 'Contents of Book I', 'chapterTitle': 'Contents of Book I', 'unitLabel': 'Contents of Book I', 'unitMark': '',
     'cite': '{prefix}, contents of Book I{page}.'},
    {'key': 'CnII', 'label': 'Contents of Book II', 'chapterTitle': 'Contents of Book II', 'unitLabel': 'Contents of Book II', 'unitMark': '',
     'cite': '{prefix}, contents of Book II{page}.'},
    {'key': 'I', 'label': 'Book I', 'chapters': True, 'unitLabel': 'I § {n}', 'unitMark': '§',
     'cite': '{prefix}, book I (First Treatise), chap. {chap}, § {n}{unnum}{page}.'},
    {'key': 'II', 'label': 'Book II', 'chapters': True, 'unitLabel': 'II § {n}', 'unitMark': '§',
     'cite': '{prefix}, book II (Second Treatise), chap. {chap}, § {n}{unnum}{page}.'},
]
VIEW = {'brand': 'Locke, Two Treatises of Government · 1764', 'start': 'I.1',
        'searchPlaceholder': 'Search, or go to I 23, II 27, pref 2',
        'unitsWord': '§§', 'chapterWord': 'Chap.', 'unnumberedLabel': 'no § number in the print', 'unnumberedTitle': UNNUM,
        'citeUnnumbered': ' (unnumbered in 1764)', 'citePrefix': PREFIX, 'citePage': ', p. {printed}',
        'pageLink': {'url': LINK, 'title': 'Open the scan of the same page of 1764 (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
        'volumes': {'L64': {'label': '1764', 'pageMark': '', 'pageLink': LINK}},
        'goto': [
            {'re': r'^(?:b(?:ook)?\.?\s*)?(?:1|I|1st|first|FT|1T|T1)(?:\s*tr(?:eatise)?\.?)?[\s.,§]+(\d+)$', 'id': 'I.{1}'},
            {'re': r'^(?:b(?:ook)?\.?\s*)?(?:2|II|2nd|second|ST|2T|T2)(?:\s*tr(?:eatise)?\.?)?[\s.,§]+(\d+)$', 'id': 'II.{1}'},
            {'re': r'^pref(?:ace)?\.?\s*(?:¶\s*)?(\d+)$', 'id': 'Pref.{1}'},
            {'re': r'^tit(?:le)?$', 'id': 'Tit'},
            {'re': r'^(?:note|hollis|adv)', 'id': 'Adv.1'},
            {'re': r'^half', 'id': 'HT'},
            {'re': r'^(?:contents?|cn)\s*(?:1|I)$', 'id': 'CnI'},
            {'re': r'^(?:contents?|cn)\s*(?:2|II)$', 'id': 'CnII'},
        ]}
p = os.path.join(S.ROOT, 'editions', S.ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
out = {'format': 'nle-edition/1', 'id': S.ED, 'version': old.get('version', '1.0'), 'changed': old.get('changed', '2026-12-29')}
out.update(E)
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])})
if 'reuse' in old: out['reuse'] = old['reuse']
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(VIEW['goto']), 'go-to patterns')
