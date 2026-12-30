# fil_edition.py <data.json>: write editions/filmer-patriarcha-1680/edition.json (tools/transcription/fil_data.py builds data.json):
# the fixed fields below, the divisions and the go-to patterns. An existing file keeps its version, date, layers and reuse block.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = json.load(open(sys.argv[1], encoding='utf-8')); T = D['titles']
ED = 'filmer-patriarcha-1680'
IA = 'bim_early-english-books-1641-1700_patriarcha-or-the-natu_filmer-sir-robert_1680'
LINK = 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA
PREFIX = 'Filmer, Patriarcha (London 1680)'
E = {'author': 'Sir Robert Filmer',
     'title': 'Patriarcha: or the Natural Power of Kings',
     'short': 'Patriarcha · 1680',
     'imprint': 'London: printed, and are to be sold by Walter Davis, book-binder, in Amen-Corner, near Pater-noster-row, 1680',
     'date': '1680', 'lang': 'en',
     'witness': {'copy': 'The Bodleian Library copy (Wing F922), on the EEBO microfilm (Early English Books 1641-1700, reel 1441:70), '
                         'archive.org %s (page links).' % IA,
                 'contents': "The engraved caption of the frontispiece (a portrait of Charles II); the title page; the copy of a "
                             "letter from Peter Heylyn to Sir Edward Filmer; the contents; the errata; chapters I–III (pp. 1–141), "
                             "each opening with the list of its numbered sections.",
                 'note': "The first edition. Two settings of Patriarcha are dated 1680: this one, sold by Walter Davis, and one "
                         "printed for Richard Chiswell, Matthew Gillyflower and William Henchman, which corrects Davis's erratum and "
                         "most of his misprints and adds misprints of its own, page for page. The Online Library of Liberty (title "
                         "221) gives the Chiswell setting, modernized. Locke and Tyrrell quote the Davis readings (\u201cSir John "
                         "Heyward\u201d, \u201cAbram commanded\u201d). The edition of 1685, \u201ccorrected according to the Original "
                         "Manuscript\u201d by Edmund Bohun, is the layer \u201c1685 edition\u201d where it changes the wording "
                         "(provenance/PLAN.md). The erratum of 1680 is applied (layer Corrections). The print numbers p. 110 "
                         "\u201c101\u201d, and sections 11 and 14 of chapter III \u201c(12.)\u201d and \u201c(15.)\u201d; the "
                         "pages and units here follow the true sequence."},
     'transcription': "The EEBO-TCP keyed text of this copy (TCP A41308, CC0), with its page breaks placed on the leaves of the film. "
                      "Spelling, capitals, italics and punctuation as keyed; long s as s; line-end hyphens joined; æ as the keyers "
                      "give it (ae). The Greek the keyers left out read from the scan. Collated word by word with an independent "
                      "keying of the same sheets (TCP A41310), the OCR of the film and the Online Library of Liberty text; "
                      "disagreements read on the page images (tools/transcription/fil_qc.py, provenance/PLAN.md)."}
div = []


def one(key, label, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': label, 'unitMark': '', 'cite': cite})


one('Tit', 'Title page', '{prefix}, title page{page}.')
one('Let', "Heylyn's letter", "{prefix}, Heylyn's letter{page}.")
one('Cn', 'Contents', '{prefix}, contents{page}.')
one('Err', 'Errata', '{prefix}, errata{page}.')
for k, R in ((1, 'I'), (2, 'II'), (3, 'III')):
    div.append({'key': R, 'label': 'Chapter %s' % R, 'chapterTitle': T[R], 'unitLabel': 'Ch. %s § {n}' % R, 'unitMark': '§',
                'cite': '{prefix}, ch. %s, § {n}{page}.' % R, 'citeIntro': '{prefix}, ch. %s, list of sections{page}.' % R,
                'railUnits': True})
goto = []
for k, R in ((1, 'I'), (2, 'II'), (3, 'III')):
    a = '(?:%d|%s)' % (k, R.lower())
    goto += [{'re': '^(?:ch(?:ap(?:ter)?)?\\.?\\s*)?%s[\\s.,§]+(\\d+)$' % a, 'id': R + '.{1}'},
             {'re': '^ch(?:ap(?:ter)?)?\\.?\\s*%s$' % a, 'id': R + '.0'}]
goto += [{'re': '^let(?:ter)?$|^heylyn$', 'id': 'Let'}, {'re': '^con(?:tents)?$', 'id': 'Cn'}, {'re': '^err(?:ata)?$', 'id': 'Err'},
         {'re': '^tit(?:le)?$', 'id': 'Tit'}]
VIEW = {'brand': 'Filmer, Patriarcha · 1680', 'start': 'I.1', 'searchPlaceholder': 'Search, or go to I.3, ch. 2 § 5, letter',
        'unitsWord': 'sections', 'chapterWord': 'ch.', 'unnumberedLabel': 'list of sections',
        'unnumberedTitle': 'The list of the sections of the chapter, as the print sets it at the head of the chapter. Each item is also '
                           'the side title of its section.',
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', p. {printed}',
        'pageLink': {'url': LINK, 'title': 'Open the scan of the same page (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
        'volumes': {'P80': {'label': '1680', 'pageMark': '', 'pageLink': LINK}},
        'goto': goto}
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
out = {'format': 'nle-edition/1', 'id': ED, 'version': old.get('version', '1.0'), 'changed': old.get('changed', '2026-12-30')}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])})
if 'reuse' in old: out['reuse'] = old['reuse']
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns')
