# tob_edition.py <data.json>: write editions/turnbull-observations-1742/edition.json for Turnbull's Observations upon Liberal
# Education: the fixed fields below, the divisions and the go-to patterns. An existing file keeps its version, date, layers and
# reuse block. data.json comes from tools/transcription/tob_data.py.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = json.load(open(sys.argv[1])); T = D['titles']
ED = 'turnbull-observations-1742'
PREFIX = 'Turnbull, Observations upon Liberal Education (1742)'
IA = 'bim_eighteenth-century_observations-upon-libera_turnbull-george_1742'
E = {'id': ED, 'author': 'George Turnbull',
     'title': 'Observations upon Liberal Education, in All Its Branches: Containing the Substance of what hath been said upon that '
              'important Subject by the best Writers Ancient or Modern; with many new Remarks interspersed',
     'short': 'Observations upon Liberal Education · 1742',
     'imprint': 'London: printed for A. Millar, 1742',
     'date': '1742', 'lang': 'en',
     'witness': {'copy': 'Eighteenth Century Collections Online film, archive.org '
                         'bim_eighteenth-century_observations-upon-libera_turnbull-george_1742 (page links and QC).',
                 'contents': 'The title, the dedication to Thomas Rundle, Bishop of Derry (pp. [iii]–vi), the contents (pp. [vii]–xxv), the '
                             'errata; Part I, the Introduction (pp. 1–10) and the letter of Plutarchus Plasmatias to Fundanus concerning '
                             'education (pp. 11–80); Part II, his letter concerning liberal education (pp. 81–171); Part III, An Essay '
                             'on Liberal Education, chapters I–V (pp. 175–460), and the Conclusion, concerning travelling (pp. 461–464).',
                 'note': "The text is Terrence O. Moore's (Liberty Fund, 2003): London 1742 with the errata taken in. Moore supplies "
                         "quotation marks that Turnbull left open. Each of his double marks was read on the film (provenance/quotes.json); "
                         "the 64 that 1742 does not print are left out, and one doubtful mark stands. The 1742 page breaks "
                         "are placed from the OCR of the film, the page numbers of the contents read from the film. Turnbull's notes "
                         "carry the marks of the print (*, †, ‡ …, anew on each page). Left out: Moore's introduction, editorial note, "
                         "notes and bracketed additions, his bibliography and index; the errata list, catchwords, signatures and "
                         "running heads."},
     'transcription': "Terrence O. Moore's text in the Online Library of Liberty XML (title 892). Small capitals as capitals. Checked "
                      "word by word against the OCR of the film (tools/transcription/tob_qc.py); the title page, the half-titles, the "
                      "contents and two readings of the text restored from the print."}
VIEW = {'brand': 'Turnbull, Observations upon Liberal Education · 1742', 'start': 'Int.1',
        'searchPlaceholder': 'Search, or go to I 12, II 40, III.2 ¶ 5, intr 3, concl 2',
        'unitsWord': 'paragraphs', 'chapterWord': 'chap.', 'unnumberedLabel': 'no number in the print',
        'unnumberedTitle': 'A unit is a paragraph of the print (a short one joined to the next). The number counts the units of the part or chapter.',
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', p. {printed}',
        'pageLink': {'url': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA, 'title': 'Open the scan of the same page (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
        'volumes': {'TOB42': {'label': '1742', 'pageMark': '', 'pageLink': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA}}}
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
div = []


def one(key, label, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': label, 'unitMark': '', 'cite': cite})


def paras(key, label, ulabel, cite, rail=True):
    d = {'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': ulabel + ' {n}', 'unitMark': '¶' if rail else '', 'cite': cite}
    if rail: d['railUnits'] = True; d['unitLabel'] = ulabel + ' ¶ {n}'
    div.append(d)


one('Tit', 'Title page', '{prefix}, title page{page}.')
paras('Ded', 'Dedication', 'Ded.', '{prefix}, dedication, ¶ {n}{page}.')
paras('Cn', 'Contents', 'Contents', '{prefix}, contents{page}.', rail=False)
one('HT1', 'Part I, half-title', '{prefix}, part I, half-title{page}.')
paras('Int', 'Introduction', 'Intr.', '{prefix}, introduction, ¶ {n}{page}.')
paras('P1', 'Part I', 'I', '{prefix}, part I, ¶ {n}{page}.')
one('HT2', 'Part II, half-title', '{prefix}, part II, half-title{page}.')
paras('P2', 'Part II', 'II', '{prefix}, part II, ¶ {n}{page}.')
one('HT3', 'Part III, half-title', '{prefix}, part III, half-title{page}.')
div.append({'key': 'P3', 'label': 'Part III', 'chapters': True, 'unitLabel': 'III.{chap} ¶ {n}', 'unitMark': '¶',
            'cite': '{prefix}, part III, chap. {chap}, ¶ {n}{page}.'})
paras('Concl', 'Conclusion', 'Concl.', '{prefix}, conclusion, ¶ {n}{page}.')
goto = [{'re': '^(?:p(?:art)?\\.?\\s*)?(?:3|III)[\\s.,]+(?:c(?:hap)?\\.?\\s*)?([1-5])[\\s.,¶]+(\\d+)$', 'id': 'P3.{1}.{2}'},
        {'re': '^(?:p(?:art)?\\.?\\s*)?(?:3|III)[\\s.,]+(?:c(?:hap)?\\.?\\s*)?([1-5])$', 'id': 'P3.{1}.1'},
        {'re': '^(?:p(?:art)?\\.?\\s*)?(?:1|I)[\\s.,¶]+(\\d+)$', 'id': 'P1.{1}'},
        {'re': '^(?:p(?:art)?\\.?\\s*)?(?:2|II)[\\s.,¶]+(\\d+)$', 'id': 'P2.{1}'},
        {'re': '^intr(?:o(?:duction)?)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Int.{1}'},
        {'re': '^concl(?:usion)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Concl.{1}'},
        {'re': '^ded(?:ication)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Ded.{1}'},
        {'re': '^tit(?:le)?$', 'id': 'Tit'}]
VIEW['goto'] = goto
VERSION, CHANGED = '1.1', '2026-12-31'   # 1.1: Moore's quotation marks read on the film, those 1742 lacks left out (CHANGELOG.md)
out = {'format': 'nle-edition/1', 'id': ED, 'version': VERSION, 'changed': CHANGED}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])})
if 'reuse' in old: out['reuse'] = old['reuse']
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns')
