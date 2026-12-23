# mro_edition.py <data.json>: write editions/millar-ranks-1806/edition.json for John Millar's The Origin of the Distinction of
# Ranks (Edinburgh 1806, the fourth edition): the fixed fields below, the divisions and the go-to patterns. An existing file keeps
# its version, date, layers and reuse block. data.json comes from tools/transcription/mro_data.py.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = json.load(open(sys.argv[1])); T = D['titles']
ED = 'millar-ranks-1806'
PREFIX = 'Millar, The Origin of the Distinction of Ranks (4th ed., Edinburgh 1806)'
IA = {'R06': 'india.history.resource.15221', 'O71': 'bim_eighteenth-century_observations-concerning-_millar-john_1771'}
E = {'id': ED, 'author': 'John Millar',
     'title': 'The Origin of the Distinction of Ranks: or, an Inquiry into the Circumstances which give rise to Influence and Authority, '
              'in the different Members of Society. The fourth edition, corrected. To which is prefixed, an Account of the Life and '
              'Writings of the Author, by John Craig',
     'short': 'Origin of the Distinction of Ranks · 1806',
     'imprint': 'Edinburgh: William Blackwood; London: Longman, Hurst, Rees, & Orme, 1806',
     'date': '1806', 'lang': 'en',
     'witness': {'copy': 'Edinburgh 1806: the copy of the Asiatic Society of Mumbai on archive.org (india.history.resource.15221, page '
                         'links), checked against a second copy (origindistincti00craigoog). London 1779, the third edition: the ECCO film '
                         '(bim_eighteenth-century_the-origin-of-the-distin_millar-john_1779) and the film of its reissue of 1781 (the same '
                         'setting). The Preface of 1771: the ECCO film of London 1771 (bim_eighteenth-century_observations-concerning-'
                         '_millar-john_1771, page links) and of Dublin 1771.',
                 'contents': 'The title page; John Craig\'s dedication to John Young; the contents; Craig\'s Account of the Life and '
                             'Writings of John Millar (pp. i–cxxxiv); the Introduction and Chapters I–VI (pp. 1–296). In an appendix, '
                             'Millar\'s Preface to the first edition (London 1771, pp. i–xv).',
                 'note': "The text is Aaron Garrett's (Liberty Fund, 2006): the fourth edition of 1806, which prints the text of the third "
                         "(London 1779), Millar's last revision, in a more modern spelling, with the errata of 1806 taken in. 33 readings of "
                         "his XML are corrected against the scans, 4 of them period spellings he made modern (provenance/PLAN.md). The "
                         "period he adds after Mr, Mrs, Dr and St is taken away, as 1806 prints them. The last paragraph of the 1771 "
                         "Preface, which he replaces by a note, is read from the London film. Left out: Garrett's introduction, note "
                         "on the text, notes, additions in double square brackets, his appendices 1 and 3, bibliography and index. The "
                         "page breaks are those of 1806; in the appendix, those of London 1771. The note marks are those of 1806, which start "
                         "again on each page."},
     'transcription': "Garrett's text in the Online Library of Liberty XML (title 287), with the 1806 page breaks he marks. Small capitals "
                      "as capitals. Checked word by word against the OCR of the two copies of 1806 and of the two films of 1779 "
                      "(tools/transcription/mro_qc.py); the Preface of 1771 against the London and Dublin films."}
VIEW = {'brand': 'Millar, The Origin of the Distinction of Ranks · 1806', 'start': 'Int.1',
        'searchPlaceholder': 'Search, or go to I.2.3, ch 4 sect 1 ¶ 2, intr 5, acc 12, pref 3',
        'unitsWord': 'paragraphs', 'chapterWord': 'sect.', 'unnumberedLabel': 'no number in the print',
        'unnumberedTitle': 'A unit is a paragraph of the print (a short one joined to the next). The number counts the units of the section.',
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', p. {printed}',
        'pageLink': {'url': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA['R06'], 'title': 'Open the scan of the same page (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
        'volumes': {'R06': {'label': '1806', 'pageMark': '', 'pageLink': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA['R06']},
                    'O71': {'label': '1771', 'pageMark': '1771', 'pageLink': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA['O71']}}}
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI']
div = []


def one(key, label, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': label, 'unitMark': '', 'cite': cite})


def paras(key, label, ulabel, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': ulabel + ' ¶ {n}', 'unitMark': '¶',
                'cite': cite, 'railUnits': True})


one('Tit', 'Title page', '{prefix}, title page{page}.')
one('Ded', 'Dedication', '{prefix}, Craig, dedication{page}.')
one('Cn', 'Contents', '{prefix}, contents{page}.')
paras('Acc', 'Account of the Life and Writings of the Author', 'Acc.', '{prefix}, Craig, Account of the Life and Writings of the Author, ¶ {n}{page}.')
paras('Int', 'Introduction', 'Intr.', '{prefix}, introduction, ¶ {n}{page}.')
for c in range(1, 7):
    k = 'C%d' % c
    div.append({'key': k, 'label': 'Chapter %s' % ROMAN[c], 'chapters': True, 'chapterWord': 'sect.', 'introWord': '',
                'unitLabel': '%s.{chap} ¶ {n}' % ROMAN[c], 'unitMark': '¶',
                'cite': '{prefix}, chap. %s, sect. {chap}, ¶ {n}{page}.' % ROMAN[c]})
paras('P71', 'Appendix: Preface to the first edition (1771)', 'Pref. 1771', '{prefix}, appendix, preface to the first edition (London 1771), ¶ {n}{page}.')
C = '(?:c(?:h(?:ap(?:ter)?)?)?\\.?\\s*)?'; S = '(?:s(?:ect(?:ion)?)?\\.?\\s*)?'
goto = [{'re': '^%s([1-6])[\\s.,]+%s(\\d+)[\\s.,¶]+(\\d+)$' % (C, S), 'id': 'C{1}.{2}.{3}'},
        {'re': '^%s([1-6])[\\s.,]+%s(\\d+)$' % (C, S), 'id': 'C{1}.{2}.1'},
        {'re': '^intr(?:o(?:duction)?)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Int.{1}'},
        {'re': '^acc(?:ount)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Acc.{1}'},
        {'re': '^pref(?:ace)?\\.?\\s*(?:1771\\s*)?(?:¶\\s*)?(\\d+)$', 'id': 'P71.{1}'},
        {'re': '^tit(?:le)?$', 'id': 'Tit'}, {'re': '^cont(?:ents)?$', 'id': 'Cn'}, {'re': '^ded(?:ication)?$', 'id': 'Ded'}]
VIEW['goto'] = goto
out = {'format': 'nle-edition/1', 'id': ED, 'version': old.get('version', '1.0'), 'changed': old.get('changed', '2026-12-22')}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])})
if 'reuse' in old: out['reuse'] = old['reuse']
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns')
