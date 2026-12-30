# mam_edition.py <data.json>: write editions/aurelius-meditations-1742/edition.json for Hutcheson and Moor's translation of the
# Meditations (Glasgow 1742): the fixed fields below, the divisions and the go-to patterns. An existing file keeps its
# layers and reuse block. data.json comes from tools/transcription/mam_data.py.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = json.load(open(sys.argv[1], encoding='utf-8')); T = D['titles']
ED = 'aurelius-meditations-1742'
PREFIX = 'Marcus Aurelius, The Meditations, tr. Hutcheson and Moor (Glasgow 1742)'
IA = 'bim_eighteenth-century_the-meditations-of-the-e_marcus-aurelius-emperor_1742'
ROMAN = 'I II III IV V VI VII VIII IX X XI XII'.split()
E = {'id': ED, 'author': 'Marcus Aurelius Antoninus; translated by Francis Hutcheson and James Moor',
     'title': 'The Meditations of the Emperor Marcus Aurelius Antoninus. Newly translated from the Greek: with Notes, and an Account '
              'of his Life',
     'short': 'The Meditations, tr. Hutcheson and Moor · 1742',
     'imprint': 'Glasgow: printed by Robert Foulis; and sold by him at the College; by Mess. Hamilton and Balfour, in Edinburgh; and by '
                'Andrew Millar, London, 1742',
     'date': '1742', 'lang': 'en',
     'witness': {'copy': 'Microfilm of the series The Eighteenth Century (Research Publications), archive.org ' + IA + ' (page links). '
                         'Checked against the films of the second edition (Glasgow: R. and A. Foulis, 1749, two volumes) and the third '
                         '(1752).',
                 'contents': 'The title, the introduction with the life of the emperor (pp. 1–45), Books I–XII (pp. 46–295), the errata '
                             '(an unnumbered leaf), the Maxims of the Stoics (pp. 296–302), Gataker’s Apology (pp. 303–308), the '
                             'advertisement of the printer (the last leaf).',
                 'note': 'The text is James Moore and Michael Silverthorne’s (Liberty Fund, 2008): Glasgow 1742 with errata 1–3 taken in. Twenty '
                         'spellings they modernized are given as 1742 prints them (antient, eccho, any thing). '
                         'The translators’ notes are marked as Moore and Silverthorne mark them (*, †, ‡ … anew on each page of their '
                         'edition; the letters of the Maxims as printed). Left out: the editors’ introduction, notes and page '
                         'references in the errata; catchwords, signatures and running heads. The advertisement is read from the film.'},
     'transcription': 'Moore and Silverthorne’s text in the Online Library of Liberty XML (title 2133), with the 1742 page breaks they '
                      'mark. Small capitals as capitals. Checked word by word against the OCR of the films (tools/transcription/mam_qc.py); '
                      'the places where two films agree against the text read on the page images.'}
VIEW = {'brand': 'Marcus Aurelius, Meditations, tr. Hutcheson and Moor · 1742', 'start': 'I.1',
        'searchPlaceholder': 'Search, or go to IV.3, life 5, max 1.2, apol 3',
        'unitsWord': 'articles', 'chapterWord': 'part', 'unnumberedLabel': 'no number in the print',
        'unnumberedTitle': 'The articles of the twelve books carry the translators’ numbers. In the introduction, the Maxims and the Apology a '
                           'unit is a paragraph of the print (a short one joined to the next); the number counts them.',
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', p. {printed}',
        'pageLink': {'url': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA, 'title': 'Open the 1742 scan of the same page (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
        'volumes': {'MAM42': {'label': '1742', 'pageMark': '', 'pageLink': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA}}}
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
div = []
def one(key, label, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': label, 'unitMark': '', 'cite': cite})
def paras(key, label, ulabel, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': ulabel + ' ¶ {n}', 'unitMark': '¶', 'cite': cite,
                'railUnits': True})
one('Tit', 'Title page', '{prefix}, title page{page}.')
paras('Life', 'Introduction', 'Life', '{prefix}, introduction (life of the emperor), ¶ {n}{page}.')
for r in ROMAN:
    div.append({'key': r, 'label': 'Book %s' % r, 'chapterTitle': T.get(r, 'Book %s' % r), 'unitLabel': '%s.{n}' % r, 'unitMark': '',
                'cite': '{prefix}, book %s, art. {n}{page}.' % r})
one('Err', 'Errata', '{prefix}, errata{page}.')
div.append({'key': 'Max', 'label': 'Maxims of the Stoics', 'chapters': True, 'unitLabel': 'Max.{chap} ¶ {n}', 'unitMark': '¶',
            'cite': '{prefix}, Maxims of the Stoics, part {chap}, ¶ {n}{page}.', 'chapterNumbers': False, 'introWord': '',
            'introLabel': 'Max.0 ¶ {n}', 'citeIntro': '{prefix}, Maxims of the Stoics, introduction, ¶ {n}{page}.'})
paras('Apol', 'Gataker’s Apology', 'Apol.', '{prefix}, Gataker’s Apology, ¶ {n}{page}.')
one('Adv', 'Advertisement', '{prefix}, advertisement{page}.')
goto = []
for k, r in enumerate(ROMAN, 1):
    goto += [{'re': '^(?:b(?:ook)?\\.?\\s*)?(?:%d|%s)[\\s.,]+(?:a(?:rt)?\\.?\\s*)?(\\d+)$' % (k, r), 'id': '%s.{1}' % r},
             {'re': '^b(?:ook)?\\.?\\s*(?:%d|%s)$' % (k, r), 'id': '%s.1' % r}]
goto += [{'re': '^(?:life|intr(?:o(?:duction)?)?)\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Life.{1}'},
         {'re': '^max(?:ims?)?\\.?\\s*([0-2])[\\s.,¶]+(\\d+)$', 'id': 'Max.{1}.{2}'},
         {'re': '^max(?:ims?)?\\.?\\s*([0-2])$', 'id': 'Max.{1}.1'},
         {'re': '^apol(?:ogy)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Apol.{1}'},
         {'re': '^tit(?:le)?$', 'id': 'Tit'}, {'re': '^err(?:ata)?$', 'id': 'Err'}, {'re': '^adv(?:ertisement)?$', 'id': 'Adv'}]
VIEW['goto'] = goto
VERSION, CHANGED = '1.1', '2026-12-30'   # 1.1: the editors' note to IX.37 left out; the open problems of J23 (CHANGELOG.md)
out = {'format': 'nle-edition/1', 'id': ED, 'version': VERSION, 'changed': CHANGED}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])})
if 'reuse' in old: out['reuse'] = old['reuse']
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns')
