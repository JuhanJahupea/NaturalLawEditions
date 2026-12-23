# klt_edition.py <data.json>: write editions/kames-law-tracts-1792/edition.json for Kames's Historical Law-Tracts (Edinburgh 1792,
# the fourth edition): the fixed fields below, the divisions and the go-to patterns. An existing file keeps its version, date, layers
# and reuse block. data.json comes from tools/transcription/klt_data.py.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = json.load(open(sys.argv[1])); T = D['titles']
ED = 'kames-law-tracts-1792'
PREFIX = 'Kames, Historical Law-Tracts (4th ed., Edinburgh 1792), ed. Harris (Liberty Fund 2019)'
IA = 'bim_eighteenth-century_historical-law-tracts_kames-henry-home-lord_1792'
NFIX = len([x for x in json.load(open(os.path.join(os.path.dirname(sys.argv[1]), 'report.json'), encoding='utf-8'))['slip of the XML corrected']
            if not x[2].startswith('See p.')])   # the FIX entry of a page reference is not a slip
E = {'id': ED, 'author': 'Henry Home, Lord Kames',
     'title': 'Historical Law-Tracts. The Fourth Edition. With Additions and Corrections',
     'short': 'Historical Law-Tracts · 1792',
     'imprint': 'Edinburgh: printed for T. Cadell, London; and Bell & Bradfute, and W. Creech, Edinburgh, 1792',
     'date': '1792', 'lang': 'en',
     'witness': {'copy': 'Eighteenth Century Collections Online film of Edinburgh 1792 on archive.org (%s): page links and OCR. Checked against '
                         'the keyed text of Edinburgh 1758 (ECCO-TCP K057665.001 and K057665.002) and the OCR of the Boston copy of '
                         'Edinburgh 1761 (archive.org historicallawtra00kame).' % IA,
                 'contents': 'The title page; the preface (pp. iii–xiv); Tracts I–XIV (pp. 1–456); the appendix, Numbers I–XI (pp. 457–487). '
                             'The contents of 1792 (two pages without numbers, leaves 14–15 of the film) are not in the XML and are '
                             'left out.',
                 'note': "The text is James A. Harris's (Liberty Fund, 2019): the fourth edition of 1792, Kames's final text, ten years "
                         "after his death. Harris's notes on the readings of 1758, 1761 and 1776 are the variants layer. %d slips of his "
                         "XML are corrected, and the cross-references of the appendix and of one note take back the pages of 1792, where "
                         "Harris gives the pages of his own edition (provenance/PLAN.md). Left out: Harris's introduction, editorial "
                         "principles, explanatory notes, bracketed additions, glossary, bibliography and index; catchwords, signatures "
                         "and running heads." % NFIX},
     'transcription': "Harris's text in the Online Library of Liberty XML (title 2793). Small capitals as capitals. The 1792 page breaks "
                      "are Harris's, placed on the leaves of the film by its OCR. Checked word by word against the OCR of the 1792 film, "
                      "the OCR of 1761 and the keyed text of 1758 (tools/transcription/klt_qc.py, klt_slips.py); doubtful places read "
                      "in the page images of the film. Read for slips of the XML by two readers (tools/transcription/SLIPS_PROMPT_KLT.md); "
                      "each proposal read in the 1792 film."}
VIEW = {'brand': 'Kames, Historical Law-Tracts · 1792', 'start': 'T1.1',
        'searchPlaceholder': 'Search, or go to 1.3, VII.12, app 9.2, pref 4',
        'unitsWord': 'paragraphs', 'chapterWord': 'No.', 'unnumberedLabel': 'no number in the print',
        'unnumberedTitle': 'A unit is a paragraph of the print (a short one joined to the next). The number counts the units of the tract.',
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', p. {printed}',
        'pageLink': {'url': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA, 'title': 'Open the scan of the same page (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
        'volumes': {'KLT92': {'label': '1792', 'pageMark': '', 'pageLink': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA}}}
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV']
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
div = [{'key': 'Tit', 'label': 'Title page', 'chapterTitle': 'Title page', 'unitLabel': 'Title page', 'unitMark': '', 'cite': '{prefix}, title page{page}.'},
       {'key': 'Pref', 'label': 'Preface', 'chapterTitle': 'Preface', 'unitLabel': 'Pref. ¶ {n}', 'unitMark': '¶',
        'cite': '{prefix}, preface, ¶ {n}{page}.', 'railUnits': True}]
for t in range(1, 15):
    k = 'T%d' % t
    div.append({'key': k, 'label': 'Tract %s' % ROMAN[t], 'chapterTitle': T[k].split('. ', 1)[1], 'unitLabel': 'Tr. %s ¶ {n}' % ROMAN[t],
                'unitMark': '¶', 'cite': '{prefix}, tract %s, ¶ {n}{page}.' % ROMAN[t], 'railUnits': True})
div.append({'key': 'App', 'label': 'Appendix', 'chapters': True, 'chapterNumbers': False, 'chapterWord': 'No.', 'introWord': '',
            'unitLabel': 'App. {chap} ¶ {n}', 'unitMark': '¶', 'cite': '{prefix}, appendix, number {chap}, ¶ {n}{page}.'})   # the titles carry the numbers


def num(n): return '(?:%d|%s)' % (n, ROMAN[n].lower())


goto = []
for t in range(14, 0, -1):
    goto += [{'re': '^(?:tr(?:act)?\\.?\\s*)?%s[\\s.,¶]+(\\d+)$' % num(t), 'id': 'T%d.{1}' % t},
             {'re': '^tr(?:act)?\\.?\\s*%s$' % num(t), 'id': 'T%d.1' % t}]
for n in range(11, 0, -1):
    goto += [{'re': '^app(?:endix)?\\.?\\s*(?:no\\.?\\s*|number\\s*)?%s[\\s.,¶]+(\\d+)$' % num(n), 'id': 'App.%d.{1}' % n},
             {'re': '^(?:app(?:endix)?\\.?\\s*)?(?:no\\.?\\s*|number\\s*)%s$|^app(?:endix)?\\.?\\s*%s$' % (num(n), num(n)), 'id': 'App.%d.1' % n}]
goto += [{'re': '^pref(?:ace)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Pref.{1}'}, {'re': '^app(?:endix)?$', 'id': 'App.1.1'},
         {'re': '^tit(?:le)?$', 'id': 'Tit'}]
VIEW['goto'] = goto
out = {'format': 'nle-edition/1', 'id': ED, 'version': old.get('version', '1.0'), 'changed': old.get('changed', '2026-12-22')}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])})
if 'reuse' in old: out['reuse'] = old['reuse']
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns', NFIX, 'FIX entries')
