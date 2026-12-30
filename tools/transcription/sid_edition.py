# sid_edition.py <data.json>: write editions/sidney-discourses-1698/edition.json (tools/transcription/sid_data.py): the fixed fields
# below, the divisions and the go-to patterns, the layers and the reuse families.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = json.load(open(sys.argv[1])); T = D['titles']
ED = 'sidney-discourses-1698'
IA = 'bim_early-english-books-1641-1700_discourses-concerning-go_sidney-algernon_1698'
LINK = 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA
PREFIX = 'Sidney, Discourses Concerning Government (London 1698)'
UNIT = ('The print numbers no paragraphs. A unit is a paragraph of the print within a section; a paragraph of fewer than 300 '
        'characters joins the next. The number counts the units of the section.')
E = {'author': 'Algernon Sidney',
     'title': 'Discourses Concerning Government. Published from an Original Manuscript of the Author',
     'short': 'Discourses Concerning Government · 1698',
     'imprint': 'London: printed, and are to be sold by the booksellers of London and Westminster, 1698',
     'date': '1698', 'lang': 'en',
     'witness': {'copy': 'The first edition (Wing S3761, ESTC R11837), the Huntington Library copy as filmed for Early English Books '
                         '(image set 50815): archive.org ' + IA + ' (page links). The filmed copy has the errata corrected in ink.',
                 'contents': "The title page; the preface (two unnumbered pages, by the editor, usually taken to be John Toland); "
                             "chapters I–III with their sections (pp. 3–462). Left out: the Table of the sections (pp. [463–467]) and the "
                             "errata, which are applied (layer Corrections).",
                 'note': "Sidney wrote the Discourses about 1681–1683 in answer to Filmer's Patriarcha (1680); the manuscript was used "
                         "against him at his trial in 1683 and the book was published from it in 1698. The print marks three places "
                         "where the manuscript was wanting (I.14, II.3, end of chapter II). Section I.15 has no heading in the print; "
                         "the marginal heads of its pages read \u201cSect. 15.\u201d Not in this edition: the passage from the trial "
                         "record that Thomas G. West prints at the end of chapter II (Liberty Fund, 1990), which is not in the 1698 "
                         "print; West's editor's notes, translations and index."},
     'transcription': "The EEBO-TCP keyed text of the 1698 print (TCP A60214, Phase 1, CC0), with its page breaks, placed on the leaves "
                      "of the film. Long s as s, line-end hyphens joined (kept for compounds hyphenated elsewhere), spelling, capitals, "
                      "italics and punctuation as keyed. Checked word by word against the Online Library of Liberty text (West's "
                      "edition, title 223) and the OCR of the film; the places where the keyed text disagrees with both were read on "
                      "the page images (tools/transcription/sid_qc.py). Keying slips corrected and the TCP's illegible letters read "
                      "are listed in the layer Corrections."}

div = [{'key': 'Tit', 'label': 'Title page', 'chapterTitle': 'Title page', 'unitLabel': 'Title page', 'unitMark': '',
        'cite': '{prefix}, title page{page}.'},
       {'key': 'Pref', 'label': 'The Preface', 'chapterTitle': T.get('Pref', 'The Preface') + ' (the editor, John Toland?)',
        'unitLabel': 'Pref. ¶ {n}', 'unitMark': '¶', 'cite': '{prefix}, preface, ¶ {n}{page}.', 'railUnits': True}]
goto = []
for k, r in ((1, 'I'), (2, 'II'), (3, 'III')):
    div.append({'key': r, 'label': 'Chapter %s' % r, 'chapters': True, 'chapterNumbers': False, 'chapterWord': 'Sect.',
                'unitLabel': '%s.{chap} ¶ {n}' % r, 'unitMark': '¶', 'cite': '{prefix}, ch. %s, sect. {chap}, ¶ {n}{page}.' % r})
    a = '(?:%d|%s)' % (k, r.lower())
    goto += [{'re': '^(?:ch(?:ap)?\\.?\\s*)?%s[\\s.,]+(?:s(?:ect)?\\.?\\s*)?(\\d+)[\\s.,¶]+(\\d+)$' % a, 'id': '%s.{1}.{2}' % r},
             {'re': '^(?:ch(?:ap)?\\.?\\s*)?%s[\\s.,]+(?:s(?:ect)?\\.?\\s*)?(\\d+)$' % a, 'id': '%s.{1}.1' % r},
             {'re': '^ch(?:ap)?\\.?\\s*%s$' % a, 'id': '%s.1.1' % r}]
goto += [{'re': '^pref(?:ace)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Pref.{1}'},
         {'re': '^pref(?:ace)?$', 'id': 'Pref.1'},
         {'re': '^tit(?:le)?$', 'id': 'Tit'}]
VIEW = {'brand': 'Sidney, Discourses Concerning Government · 1698', 'start': 'I.1.1',
        'searchPlaceholder': 'Search, or go to I.2.3, III 21 4, pref 2',
        'unitsWord': 'paragraphs', 'chapterWord': 'Sect.', 'unnumberedLabel': 'no number in the print', 'unnumberedTitle': UNIT,
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', p. {printed}',
        'pageLink': {'url': LINK, 'title': 'Open the scan of the same page (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
        'volumes': {'SD98': {'label': 'London 1698', 'pageMark': ''}}, 'goto': goto}
VERSION, CHANGED = '1.0', '2026-12-30'
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
out = {'format': 'nle-edition/1', 'id': ED, 'version': VERSION, 'changed': CHANGED}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
LAYERS = [{'id': 'corrections', 'file': 'layers/corrections.json', 'kind': 'variants', 'label': 'Corrections', 'default': False,
           'tooltip': 'What this edition changes in the EEBO-TCP keyed text: the errata of 1698 applied, keying slips corrected on the '
                      'page images, illegible letters read. Marked in the text; hover for the keyed reading.',
           'tag': '1698', 'otherTag': 'TCP', 'otherLinkLabel': '', 'otherTitle': 'TCP reading'},
          {'id': 'divergences', 'file': 'layers/divergences.json', 'kind': 'comments', 'label': 'Divergences', 'default': True,
           'tooltip': "Places where Filmer, Grotius, Bellarmine or Suárez answer a question of the Discourses differently. Shown as notes under the section.",
           'chip': '≠', 'chipTitle': 'Sidney answers this differently from his source', 'sourceTag': 'Source', 'baseTag': 'Sidney', 'family': 'F'},
          {'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
           'tooltip': 'English translations of the Latin, French, Italian and Spanish, by Claude Sonnet. Dotted underline in the text: '
                      'hover to read; the list follows each section.'}]
REUSE = {'baseTag': 'Sidney', 'sourceLabel': 'source', 'families': [
    {'key': 'F', 'label': 'Filmer, Patriarcha', 'color': '#8a3b2e', 'dark': '#e39a8c', 'sourceLabel': 'source (Filmer)'},
    {'key': 'T', 'label': 'Filmer, other tracts', 'color': '#6a4c93', 'dark': '#c2a8e8', 'sourceLabel': 'source (Filmer)'},
    {'key': 'H', 'label': 'Hooker', 'color': '#2f6b4f', 'dark': '#7cc4a0', 'sourceLabel': 'source (Hooker)'},
    {'key': 'G', 'label': 'Grotius', 'color': '#2c4f86', 'dark': '#8fb0ea', 'sourceLabel': 'source (Grotius)'},
    {'key': 'B', 'label': 'Bellarmine', 'color': '#8a2d5c', 'dark': '#e29bc0', 'sourceLabel': 'source (Bellarmine)'},
    {'key': 'U', 'label': 'Suárez', 'color': '#0f7480', 'dark': '#6fc6cf'},
    {'key': 'C', 'label': 'Cicero', 'color': '#7a5c1e', 'dark': '#d9b872'},
    {'key': 'S', 'label': 'Seneca', 'color': '#5b6b2a', 'dark': '#b8c77a'}]}
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': LAYERS, 'reuse': REUSE})
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns')
