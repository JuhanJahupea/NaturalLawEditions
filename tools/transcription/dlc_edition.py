# dlc_edition.py <data.json>: write editions/delolme-constitution-1784/edition.json for De Lolme's The Constitution of England
# (the fourth edition, London 1784): the fixed fields below, the divisions and the go-to patterns. An existing file keeps its
# layers and reuse block; the version and date are VERSION below. data.json comes from tools/transcription/dlc_data.py.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = json.load(open(sys.argv[1])); T = D['titles']
ED = 'delolme-constitution-1784'
PREFIX = 'De Lolme, The Constitution of England (4th ed., London 1784), ed. Lieberman (Liberty Fund 2007)'
IA = 'constitutioneng06lolmgoog'
E = {'id': ED, 'author': 'Jean Louis De Lolme',
     'title': 'The Constitution of England, or an Account of the English Government; in which it is compared, both with the '
              'Republican Form of Government, and the other Monarchies in Europe. The fourth edition, corrected and enlarged',
     'short': 'The Constitution of England · 1784',
     'imprint': 'London: G. Robinson and J. Murray, 1784',
     'date': '1784', 'lang': 'en',
     'witness': {'copy': 'The New York Public Library copy of 1784, scanned by Google, archive.org constitutioneng06lolmgoog (page '
                         'links). Checked against two more copies of 1784: the Bodleian copy (constitutioneng05lolmgoog) and the '
                         'Eighteenth Century Collections Online film '
                         '(bim_eighteenth-century_the-constitution-of-engl_de-lolme-jean-louis_1784).',
                 'contents': 'The title page; the dedication to the King; the contents; the advertisement (pp. i–xii) and its '
                             'postscript (pp. xii–xvi); the introduction (pp. 1–5); Book I, chapters I–XIV (pp. 6–194); Book II, '
                             'chapters I–XXI (pp. 195–540).',
                 'note': "The text is David Lieberman's (Liberty Fund, 2007): De Lolme's own English version, first published in "
                         "1775, in the fourth edition of 1784, which the later editions follow. Lieberman corrected manifest misprints "
                         "silently and kept the spelling. De Lolme's notes are lettered as in the print, anew on each page. "
                         "The French original (Amsterdam 1771) is not in the collection (provenance/PLAN.md). Left out: Lieberman's "
                         "introduction, note on the text, numbered notes, his additions in double square brackets to De Lolme's notes, "
                         "the guide to further reading and the index; catchwords, signatures and running heads."},
     'transcription': "Lieberman's text in the Online Library of Liberty XML (title 2089), with the 1784 page breaks he marks. Small "
                      "capitals as capitals. Checked word by word against the OCR of three copies of 1784 "
                      "(tools/transcription/dlc_qc.py) and read for slips of the XML by two readers (tools/transcription/SLIPS_PROMPT_DLC.md); "
                      "15 slips of the XML corrected from the print."}
VIEW = {'brand': 'De Lolme, The Constitution of England · 1784', 'start': 'Int.1',
        'searchPlaceholder': 'Search, or go to I.4 ¶ 3, II.17, adv 2, int 1',
        'unitsWord': 'paragraphs', 'chapterWord': 'chap.', 'unnumberedLabel': 'no number in the print',
        'unnumberedTitle': 'A unit is a paragraph of the print (a short one joined to the next). The number counts the units of the chapter.',
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', p. {printed}',
        'pageLink': {'url': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA, 'title': 'Open the scan of the same page (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
        'volumes': {'DLC84': {'label': '1784', 'pageMark': '', 'pageLink': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA}}}
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
div = []
def one(key, label, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': label, 'unitMark': '', 'cite': cite})
def paras(key, label, ulabel, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': ulabel + ' ¶ {n}', 'unitMark': '¶',
                'cite': cite, 'railUnits': True})
def book(key, label, lab):
    div.append({'key': key, 'label': label, 'chapters': True, 'unitLabel': '%s.{chap} ¶ {n}' % lab.split()[1], 'unitMark': '¶',
                'cite': '{prefix}, %s, chap. {chap}, ¶ {n}{page}.' % lab, 'introWord': '', 'introLabel': '%s.0 ¶ {n}' % lab.split()[1],
                'citeIntro': '{prefix}, %s, ¶ {n}{page}.' % lab})
one('Tit', 'Title page', '{prefix}, title page{page}.')
one('Ded', 'Dedication', '{prefix}, dedication to the King{page}.')
one('Cn', 'Contents', '{prefix}, contents{page}.')
paras('Adv', 'Advertisement', 'Adv.', '{prefix}, advertisement, ¶ {n}{page}.')
paras('PS', 'Postscript', 'P.S.', '{prefix}, postscript to the advertisement, ¶ {n}{page}.')
paras('Int', 'Introduction', 'Intr.', '{prefix}, introduction, ¶ {n}{page}.')
book('B1', 'Book I', 'book I')
book('B2', 'Book II', 'book II')
goto = []
for k, a in (('B1', '(?:1|I)'), ('B2', '(?:2|II)')):
    goto += [{'re': '^(?:b(?:ook|k)?\\.?\\s*)?%s[\\s.,]+(?:c(?:hap)?\\.?\\s*)?(\\d+)[\\s.,¶]+(\\d+)$' % a, 'id': '%s.{1}.{2}' % k},
             {'re': '^(?:b(?:ook|k)?\\.?\\s*)?%s[\\s.,]+(?:c(?:hap)?\\.?\\s*)?(\\d+)$' % a, 'id': '%s.{1}.1' % k}]
goto += [{'re': '^adv(?:ertisement)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Adv.{1}'},
         {'re': '^(?:p\\.?\\s*s|postscript)\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'PS.{1}'},
         {'re': '^int(?:r(?:o(?:duction)?)?)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Int.{1}'},
         {'re': '^tit(?:le)?$', 'id': 'Tit'}, {'re': '^ded(?:ication)?$', 'id': 'Ded'}, {'re': '^cont(?:ents)?$', 'id': 'Cn'}]
VIEW['goto'] = goto
VERSION = ('1.1', '2026-12-30')   # 1.1: the variants layer changes-1775 and the French glosses (CHANGELOG.md)
out = {'format': 'nle-edition/1', 'id': ED, 'version': VERSION[0], 'changed': VERSION[1]}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])})
if 'reuse' in old: out['reuse'] = old['reuse']
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns')
