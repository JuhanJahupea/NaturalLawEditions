# djn_edition.py <data.json>: write editions/pufendorf-de-jure-naturae-1688/edition.json (nle-edition/1) for Pufendorf, De jure naturae
# et gentium (Amsterdam 1688). Layers are listed only where their file exists (the English layer is written by the Kennett builder,
# the divergences and glosses layers by later steps). Run before tools/convert_pufendorf_de_jure_naturae_1688.py.
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
ED = 'pufendorf-de-jure-naturae-1688'
OUT = os.path.join(ROOT, 'editions', ED)
D = json.load(open(sys.argv[1]))
ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII']
NUM = {r: i + 1 for i, r in enumerate(ROM)}
old = json.load(open(os.path.join(OUT, 'edition.json'))) if os.path.exists(os.path.join(OUT, 'edition.json')) else {}
# the reuse families: the keys of the pass rows (tools/transcription/djn_merge.py, FAM); colours as in the other Latin editions
FAMILIES = [{'key': 'G', 'label': 'Grotius', 'color': '#2f6b4f', 'dark': '#7cc4a0'},
            {'key': 'Cu', 'label': 'Cumberland', 'color': '#5a6b12', 'dark': '#bccf5f'},
            {'key': 'P', 'label': 'Pufendorf (Elementorum)', 'color': '#6a4c93', 'dark': '#b9a1e0'},
            {'key': 'C', 'label': 'Cicero', 'color': '#8a3b2e', 'dark': '#e39a8c'},
            {'key': 'S', 'label': 'Seneca', 'color': '#2c4f86', 'dark': '#8fb0ea'},
            {'key': 'R', 'label': 'Roman law', 'color': '#7a5c1e', 'dark': '#d9b872'},
            {'key': 'T', 'label': 'Aquinas', 'color': '#8a5a7a', 'dark': '#e0a8cc'}]

goto = [{'re': '^tit(?:ulus)?$', 'id': 'Tit'},
        {'re': '^praef(?:atio)?\\.?\\s*(?:2|II|1684)?$', 'id': 'Praef2'},
        {'re': '^praef(?:atio)?\\.?\\s*(?:1|I|1672)$', 'id': 'Praef1'},
        {'re': '^ind(?:ex)?$', 'id': 'Index'}]
for r in ROM:
    goto.append({'re': '^(?:l(?:ib)?\\.?\\s*)?(?:%d|%s)[\\s.,]+(?:c(?:ap)?\\.?\\s*)?(\\d+)[\\s.,§]+(\\d+)$' % (NUM[r], r), 'id': r + '.{1}.{2}'})
    goto.append({'re': '^(?:l(?:ib)?\\.?\\s*)?(?:%d|%s)[\\s.,]+(?:c(?:ap)?\\.?\\s*)?(\\d+)$' % (NUM[r], r), 'id': r + '.{1}.1'})

divisions = [
    {'key': 'Tit', 'label': 'Titulus', 'chapterTitle': 'Titulus', 'unitLabel': 'Titulus', 'unitMark': '', 'cite': '{prefix}, title page{page}.'},
    {'key': 'Praef2', 'label': 'Praefatio 1684', 'chapterTitle': 'Praefatio alteri editioni praemissa (1684)', 'unitLabel': 'Praefatio 1684', 'unitMark': '',
     'cite': '{prefix}, preface of 1684{page}.'},
    {'key': 'Praef1', 'label': 'Praefatio 1672', 'chapterTitle': 'Lectori benevolo S. P. (preface of 1672)', 'unitLabel': 'Praefatio 1672', 'unitMark': '',
     'cite': '{prefix}, preface of 1672{page}.'}]
for r in ROM:
    divisions.append({'key': r, 'label': 'Liber %s' % r, 'chapters': True, 'unitLabel': '%s.{chap} § {n}' % r, 'unitMark': '§',
                      'cite': '{prefix}, lib. %s, cap. {chap}, § {n}{page}.' % r})
divisions.append({'key': 'Index', 'label': 'Index capitum', 'chapterTitle': 'Index capitum', 'unitLabel': 'Index', 'unitMark': '', 'cite': '{prefix}, Index capitum{page}.'})

layers = []
L = {x['id']: x for x in old.get('layers', [])}
if os.path.exists(os.path.join(OUT, 'layers', 'english.json')):
    layers.append({'id': 'english', 'file': 'layers/english.json', 'kind': 'translation', 'label': 'English',
                   'panelNote': "The Law of Nature and Nations, Basil Kennett's translation (Books V and VIII by Percivale and Itchiner), with Barbeyrac's "
                                "notes, fifth edition (London 1749), the text Liberty Fund announced; p. {page} of the 1749 print. Transcribed from the ECCO "
                                "film, every page read twice. Notes: [a] the author's references (marked Pufendorf), [1] Barbeyrac's notes. Each chapter "
                                "heading carries Kennett's CONTENTS. The print has no § VIII in IV.12; the English of § 8 is cut from its § VII. "
                                "Pufendorf's prefaces have no English; Kennett's preface, the dedication and Barbeyrac's prefatory discourse are left out. "
                                "Sentence alignment by machine.", 'toggle': False})
if os.path.exists(os.path.join(OUT, 'layers', 'additions-1684.json')):   # written by djn_1672.py layer --write
    layers.append({'id': 'additions-1684', 'file': 'layers/additions-1684.json', 'kind': 'variants', 'label': '1684 changes', 'default': False,
                   'tooltip': 'Marked: added or reworded in the second edition (Frankfurt 1684). Struck through: the words of the first '
                              '(Lund 1672) that 1684 changed or dropped, where they were read.',
                   'tag': '1684', 'otherTag': '1672', 'otherLinkLabel': '1672 page', 'otherTitle': 'Lund 1672'})
if os.path.exists(os.path.join(OUT, 'layers', 'divergences.json')):
    layers.append(L.get('divergences') or {'id': 'divergences', 'file': 'layers/divergences.json', 'kind': 'comments', 'label': 'Divergences',
                                           'tooltip': 'Places where Grotius answers the question of a § and Pufendorf answers it differently'})
if os.path.exists(os.path.join(OUT, 'layers', 'glosses.json')):
    layers.append(L.get('glosses') or {'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Glosses',
                                       'tooltip': 'English glosses of the Greek'})

E = {
 'format': 'nle-edition/1', 'id': ED, 'version': '1.3', 'changed': '2026-12-28',
 'author': 'Samuel Pufendorf',
 'title': 'De jure naturae et gentium libri octo. Editio ultima, auctior multo, et emendatior',
 'short': 'De jure naturae et gentium · 1688',
 'imprint': 'Amstelodami: apud Andream ab Hoogenhuysen, 1688',
 'date': '1688', 'lang': 'la',
 'witness': {
  'copy': 'The photographic facsimile of the edition of 1688 in the Classics of International Law (Carnegie Institution; Oxford: Clarendon Press, 1934), vol. I; '
          'Kansas City Public Library copy, scanned by the Digital Library of India (archive.org in.ernet.dli.2015.88506, 600 ppi)',
  'contents': 'The title (leaf 74), the preface of 1684 (76-77), the preface of 1672 (78-81), Books I-VIII (pp. 1-928, leaves 82-1009) and the Index capitum '
              '(pp. 929-930, leaves 1010-1011). Not transcribed: the Index rerum (pp. 930-936) and the Carnegie matter.',
  'note': 'The 1688 edition reprints the text of the second edition (Frankfurt 1684), which Pufendorf enlarged by more than a quarter and declared final '
          '(preface of 1684), with both prefaces. Barbeyrac translated from it; the Carnegie translators translated from it. It does not mark the additions of 1684. '
          'Its misprints are kept; the Carnegie list of errata (vol. I, pp. 937-954) served as a check aid only. The Frankfurt 1694 edition, which Simons calls revised '
          'by the author, was not reachable and is not checked.'},
 'transcription': 'Vision transcription of the page images, one diplomatic file per image (texts/pufendorf-de-jure-naturae-1688/DJN88.json), every page read twice. '
                  'Reading text with long s as s, line-end hyphens joined, a space after a comma, semicolon or colon, no space before a comma, full stop, colon, '
                  'semicolon, question or exclamation mark (the print often sets one); spelling, accents, e caudata, tildes, "q;", "ij" and italics as printed; '
                  'the italic ss ligature as ss; the Greek ου and στ ligatures and the abbreviation of τῶν written out; misprints kept. Running heads, '
                  'signatures and catchwords are left out. '
                  'The items of each chapter summary stand as side titles of their §§. Where the print misnumbers a §, the id takes the number due and the text '
                  'keeps the printed one (IV.3.6, V.3.6, VII.1.11, VIII.3.23). 103 of the 145 marks of doubt the readers left were settled on the images '
                  '(tools/transcription/djn_data.py, SETTLE). Two further readings looked for slips (Claude Sonnet, Claude Opus); their 2,825 proposals were '
                  'settled against the OCR of the scan, the Carnegie errata and the page images (Claude Opus; tools/transcription/djn_slipcheck.py): '
                  '103 transcription errors corrected (djn_data.py, SLIPS), 2,710 readings kept as printed (provenance/kept_as_printed.json). '
                  'The marks of doubt and doubtful readings left were read again on the 1688 images beside Lund 1672 and Frankfurt 1706 '
                  '(Claude Opus): 2 marks settled, 2 στ ligatures and a grave accent corrected (djn_data.py, DOUBTS). 15 marks of doubt '
                  'remain, most of them figures in citations.',
 'text': 'text.json',
 'aliases': {},
 'reuse': {'baseTag': 'Pufendorf', 'sourceLabel': 'source', 'families': FAMILIES},
 'viewer': {
  'brand': 'Pufendorf, De jure naturae et gentium · 1688',
  'start': 'I.1.1',
  'searchPlaceholder': 'Search, or go to II.3 § 4, praef, index',
  'unitsWord': '§§', 'chapterWord': 'Caput',
  'citePrefix': 'Pufendorf, De jure naturae et gentium (Amsterdam 1688)',
  'citePage': ', p. {printed}',
  'pageLink': {'url': 'https://archive.org/details/in.ernet.dli.2015.88506/page/n{leaf}/mode/1up',
               'title': 'Open the scan of the same page (Carnegie facsimile, p. {printed})'},
  'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
  'volumes': {'DJN88': {'label': 'Carnegie facsimile', 'pageMark': ''}},
  'goto': goto},
 'divisions': divisions,
 'layers': layers,
}
for k in ('reuseLayers',):
    if k in old: E[k] = old[k]
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'edition.json'), 'w', encoding='utf-8') as f: json.dump(E, f, ensure_ascii=False, indent=1); f.write('\n')
print('edition.json:', len(divisions), 'divisions,', len(goto), 'goto patterns, layers', [x['id'] for x in layers])
