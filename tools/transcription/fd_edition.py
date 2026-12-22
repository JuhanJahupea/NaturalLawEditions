# fd_edition.py <data.json>: write editions/fordyce-elements-1754/edition.json for Fordyce's Elements of Moral Philosophy (London
# 1754) with the Account and the Advices (manuscript): the fixed fields below, the divisions and the go-to patterns. An existing
# file keeps its version, date, layers and reuse block. data.json comes from tools/transcription/fd_data.py.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = json.load(open(sys.argv[1])); T = D['titles']
ED = 'fordyce-elements-1754'
PREFIX = 'Fordyce, The Elements of Moral Philosophy (1754)'
ACC = 'Fordyce, A brief Account of the Nature, Progress, and Origin of Philosophy (MS, 1743/4)'
ADV = 'Fordyce, A Few advices to his Scholars Concerning Reading (MS)'
IA = 'elementsmoralph00fordgoog'
E = {'id': ED, 'author': 'David Fordyce',
     'title': 'The Elements of Moral Philosophy. In Three Books. With A brief Account of the Nature, Progress, and Origin of Philosophy',
     'short': 'Elements of Moral Philosophy · 1754',
     'imprint': 'London: R. and J. Dodsley, 1754. The Account and the Advices: Aberdeen University Library, MS M 184',
     'date': '1754', 'lang': 'en',
     'witness': {'copy': 'Google scan of London 1754, archive.org elementsmoralph00fordgoog (page links). Checked against the Eighteenth '
                         'Century Collections Online film bim_eighteenth-century_the-elements-of-moral-ph_fordyce-david_1754.',
                 'contents': 'The title page; Book I (preliminaries and sections I–IV, pp. 3–118); Book II (sections I–IV, pp. 119–233); '
                             'Book III (sections I–IV, pp. 234–302); the conclusion (pp. 303–312). Then, from the manuscript, A brief '
                             'Account of the Nature, Progress, and Origin of Philosophy (1743/4) and A Few advices … Concerning Reading.',
                 'note': "The text is Thomas Kennedy's (Liberty Fund, 2003): London 1754 with printer's errors corrected and the spelling "
                         "and Fordyce's quotation marks kept. Three places are restored from the print (provenance/PLAN.md). The Greek "
                         "epigraph of Book I is read from the print, which Kennedy does not follow. The Account and the Advices rest on "
                         "Kennedy's transcription of the manuscript alone. Left out: Kennedy's introduction, notes, bracketed additions "
                         "and dates; catchwords, signatures and running heads."},
     'transcription': "Thomas Kennedy's text in the Online Library of Liberty XML (title 886). The 1754 page breaks are placed by the OCR "
                      "of the Google copy (the ECCO film where that OCR fails). Small capitals as capitals. Checked word by word against "
                      "the OCR of both copies (tools/transcription/tur_qc.py, tur_vote.py)."}
VIEW = {'brand': 'Fordyce, The Elements of Moral Philosophy · 1754', 'start': 'B1.0.1',
        'searchPlaceholder': 'Search, or go to I.2 ¶ 3, II.3, concl 4, acc 5',
        'unitsWord': 'paragraphs', 'chapterWord': 'sect.', 'unnumberedLabel': 'no number in the print',
        'unnumberedTitle': 'A unit is a paragraph of the print (a short one joined to the next). The number counts the units of the section.',
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', p. {printed}',
        'pageLink': {'url': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA, 'title': 'Open the scan of the same page (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
        'volumes': {'FOR54': {'label': '1754', 'pageMark': '', 'pageLink': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA}}}
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
div = [{'key': 'Tit', 'label': 'Title page', 'chapterTitle': 'Title page', 'unitLabel': 'Title page', 'unitMark': '', 'cite': '{prefix}, title page{page}.'}]
for k, r in (('B1', 'I'), ('B2', 'II'), ('B3', 'III')):
    d = {'key': k, 'label': 'Book %s' % r, 'chapters': True, 'unitLabel': '%s.{chap} ¶ {n}' % r, 'unitMark': '¶', 'chapterWord': 'sect.',
         'cite': '{prefix}, book %s, section {chap}, ¶ {n}{page}.' % r, 'chapterNumbers': False, 'introWord': ''}   # the titles carry the numbers
    if k == 'B1': d.update({'introLabel': 'I.0 ¶ {n}', 'citeIntro': '{prefix}, book I, preliminaries, ¶ {n}{page}.'})
    div.append(d)
for k, label, ul, cite in (('Concl', 'Conclusion', 'Concl.', '{prefix}, conclusion, ¶ {n}{page}.'),
                           ('Acc', 'A brief Account of Philosophy', 'Acc.', ACC + ', ¶ {n}.'),
                           ('Adv', 'Advices concerning Reading', 'Adv.', ADV + ', ¶ {n}.')):
    div.append({'key': k, 'label': label, 'chapters': True, 'chapterNumbers': False, 'chapterTitle': T.get(k, label), 'unitLabel': ul + ' ¶ {n}',
                'introLabel': ul + ' ¶ {n}', 'unitMark': '¶', 'cite': cite, 'citeIntro': cite, 'introWord': ''})
goto = []
for k, a in (('B1', '(?:1|I)'), ('B2', '(?:2|II)'), ('B3', '(?:3|III)')):
    goto += [{'re': '^(?:b(?:ook)?\\.?\\s*)?%s[\\s.,]+(?:s(?:ect)?\\.?\\s*)?(\\d+)[\\s.,¶]+(\\d+)$' % a, 'id': '%s.{1}.{2}' % k},
             {'re': '^(?:b(?:ook)?\\.?\\s*)?%s[\\s.,]+(?:s(?:ect)?\\.?\\s*)?(\\d+)$' % a, 'id': '%s.{1}.1' % k}]
goto += [{'re': '^prel(?:im(?:inaries)?)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'B1.0.{1}'},
         {'re': '^concl(?:usion)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Concl.0.{1}'},
         {'re': '^acc(?:ount)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Acc.0.{1}'}, {'re': '^adv(?:ices)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Adv.0.{1}'},
         {'re': '^tit(?:le)?$', 'id': 'Tit'}]
VIEW['goto'] = goto
out = {'format': 'nle-edition/1', 'id': ED, 'version': old.get('version', '1.0'), 'changed': old.get('changed', '2026-12-22')}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])})
if 'reuse' in old: out['reuse'] = old['reuse']
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns')
