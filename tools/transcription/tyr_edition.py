# tyr_edition.py <data.json>: write editions/tyrrell-patriarcha-1681/edition.json (James Tyrrell, Patriarcha non monarcha, London
# 1681; tools/transcription/tyr_data.py): the fixed fields below, the divisions and the go-to patterns. An existing file keeps its
# version, date, layers and reuse block.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

D = json.load(open(sys.argv[1], encoding='utf-8')); T = D['titles']
ED = 'tyrrell-patriarcha-1681'
IA = 'bim_early-english-books-1641-1700_patriarcha-non-monarchia_tyrrell-sir-james_1681'
LINK = 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA
PREFIX = 'Tyrrell, Patriarcha non monarcha (London 1681)'
UNIT = 'A unit is a paragraph of the print (a short one joined to the next; a long one cut at a sentence end after a page break).'
E = {'author': 'James Tyrrell',
     'title': "Patriarcha non monarcha. The Patriarch Unmonarch'd: being Observations on a late Treatise and divers other Miscellanies, "
              "published under the name of Sir Robert Filmer Baronet. In which the falseness of those opinions that would make Monarchy "
              "Jure Divino are laid open: and the true principles of government and property (especially in our kingdom) asserted. "
              "By a Lover of Truth and of his Country",
     'short': 'Patriarcha non monarcha · 1681',
     'imprint': 'London: printed for Richard Janeway, in Queens-head-Alley in Pater-Noster-Row, 1681',
     'date': '1681', 'lang': 'en',
     'witness': {'copy': 'Early English Books Online film of the 1681 print (Wing T3591, ESTC R12162; EEBO image set 50833), archive.org '
                         '%s (page links).' % IA,
                 'contents': 'The frontispiece (portrait of Charles II, engraved by F. H. Van Houe), the title page, the preface to the '
                             'reader (signed Philalethes, 6 pp.), chapters I-IV (pp. 1-136, 97-160, 209-260), the errata and the '
                             'addenda (5 pp.). The print numbers pp. 97-136 twice (chapter IV begins on the second p. 97), jumps from '
                             'p. 160 to p. 209, and numbers pp. 158 and 159 the wrong way round.',
                 'note': "The text is the EEBO-TCP keyed text of the 1681 print (A64092, CC0), its gaps read on the page images and its "
                         "keying slips corrected (provenance/PLAN.md, provenance/readings.json). The Online Library of Liberty text "
                         "(title 2168) and the OCR of the film are the check witnesses. Misprints of the print stay; the errata of the "
                         "print are a layer and are not applied. Tyrrell's side-notes are notes of their unit (mark \u201cmarg.\u201d, "
                         "or the print's * or \u2020). This is the only edition of the work."},
     'transcription': "EEBO-TCP A64092 (Text Creation Partnership, Phase 2, CC0): long s as s, line-end hyphens joined, italics as keyed "
                      "(the preface, set in italic, with its roman words as roman). Each page break of the print placed on its leaf of "
                      "the film. Collated word by word with the OLL XML and the OCR of the film (tools/transcription/tyr_qc.py); the "
                      "places where they disagree and the gaps of the keying read on the page images (tools/transcription/tyr_read.py)."}
div = []


def one(key, label, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': label, 'unitMark': '', 'cite': cite})


def paras(key, label, ulabel, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': ulabel + ' ¶ {n}', 'unitMark': '¶',
                'cite': cite, 'railUnits': True})


one('Fr', 'Frontispiece', '{prefix}, frontispiece{page}.')
one('Tit', 'Title page', '{prefix}, title page{page}.')
paras('Pref', 'Preface', 'Pref.', '{prefix}, preface, ¶ {n}{page}.')
for k, r in ((1, 'I'), (2, 'II'), (3, 'III'), (4, 'IV')):
    paras('C%d' % k, 'Chapter %s' % r, 'Ch. %s' % r, '{prefix}, ch. %s, ¶ {n}{page}.' % r)
paras('Err', 'Errata', 'Errata', '{prefix}, errata, ¶ {n}{page}.')
paras('Add', 'Addenda', 'Addenda', '{prefix}, addenda, ¶ {n}{page}.')
goto = []
for k, r in ((1, 'i'), (2, 'ii'), (3, 'iii'), (4, 'iv')):
    a = '(?:%d|%s)' % (k, r)
    goto += [{'re': '^(?:c(?:h(?:ap(?:ter)?)?)?\\.?\\s*)?%s[\\s.,¶]+(\\d+)$' % a, 'id': 'C%d.{1}' % k},
             {'re': '^c(?:h(?:ap(?:ter)?)?)?\\.?\\s*%s$' % a, 'id': 'C%d.1' % k}]
goto += [{'re': '^pref(?:ace)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Pref.{1}'},
         {'re': '^err(?:ata)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Err.{1}'},
         {'re': '^add(?:enda)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Add.{1}'},
         {'re': '^err(?:ata)?$', 'id': 'Err.1'}, {'re': '^add(?:enda)?$', 'id': 'Add.1'},
         {'re': '^fr(?:ontispiece)?$', 'id': 'Fr'}, {'re': '^tit(?:le)?$', 'id': 'Tit'}]
VIEW = {'brand': 'Tyrrell, Patriarcha non monarcha · 1681', 'start': 'Pref.1',
        'searchPlaceholder': 'Search, or go to ch. 2.5, I 12, pref 3, errata',
        'unitsWord': 'paragraphs', 'chapterWord': 'ch.', 'unnumberedLabel': 'no number in the print', 'unnumberedTitle': UNIT,
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', p. {printed}',
        'pageLink': {'url': LINK, 'title': 'Open the scan of the same page (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
        'volumes': {'T81': {'label': '1681', 'pageMark': '', 'pageLink': LINK}}, 'goto': goto}
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
# the date of the build: tyr_edition.py <data.json> [<date>] (default: the date kept in edition.json)
out = {'format': 'nle-edition/1', 'id': ED, 'version': old.get('version', '1.0'), 'changed': sys.argv[2] if len(sys.argv) > 2 else old.get('changed', '2026-12-30')}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])})
if 'reuse' in old: out['reuse'] = old['reuse']
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns')
