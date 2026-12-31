# tur_edition.py <data.json>: write editions/turnbull-principles-1740/edition.json for Turnbull's Principles of Moral and Christian
# Philosophy: the fixed fields below, the divisions and the go-to patterns. An existing file keeps its version, date, layers and
# reuse block. data.json comes from tools/transcription/tur_data.py.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = json.load(open(sys.argv[1])); T = D['titles']
ED = 'turnbull-principles-1740'
PREFIX = 'Turnbull, Principles of Moral and Christian Philosophy (1740)'
IA = {'TUR40A': 'bim_eighteenth-century_the-principles-of-moral-_turnbull-george_1740_1',
      'TUR40B': 'bim_eighteenth-century_the-principles-of-moral-_turnbull-george_1740_2'}
E = {'id': ED, 'author': 'George Turnbull',
     'title': 'The Principles of Moral and Christian Philosophy. Vol. I: The Principles of Moral Philosophy. An Enquiry into the Wise '
              'and Good Government of the Moral World. Vol. II: Christian Philosophy: or, the Christian Doctrine concerning God, '
              'Providence, Virtue, and a Future State',
     'short': 'Principles of Moral and Christian Philosophy · 1740',
     'imprint': 'London: printed for the Author, and sold by A. Millar, 1740 (vol. I); London: printed for J. Noon, 1740 (vol. II)',
     'date': '1740', 'lang': 'en',
     'witness': {'copy': 'Eighteenth Century Collections Online films, archive.org '
                         'bim_eighteenth-century_the-principles-of-moral-_turnbull-george_1740_1 and _1740_2 (page links). Checked against '
                         'the Boston Public Library copy of vol. I (John Adams\'s, principlesofmora00turn) and a second film of vol. II '
                         '(bim_eighteenth-century_christian-philosophy-or_turnbull-george_1740).',
                 'contents': 'Vol. I: the title, the dedication to the Earl of Stanhope, the epistle dedicatory, the preface (pp. i–xv), '
                             'Part I (introduction and chapters I–IX, pp. 1–273), Part II (introduction and chapters I–IV, pp. 275–395), '
                             'the conclusion with twelve corolaries (pp. 396–457), the contents, the advertisement. Vol. II: the general '
                             'title, the title of Christian Philosophy, the preface (pp. vi–xi), the introduction and sections I–IV '
                             '(pp. 1–490), the contents.',
                 'note': "The text is Alexander Broadie's (Liberty Fund, 2005): London 1740 with the errata taken in, manifest misprints "
                         "corrected and the spelling kept. Turnbull's notes are lettered as Broadie letters them (a, b, … anew on each "
                         "page of his edition). Left out: Broadie's introduction, notes and additions to Turnbull's notes; the errata "
                         "list, the publisher's list of books, catchwords, signatures and running heads."},
     'transcription': "Alexander Broadie's text in the Online Library of Liberty XML (titles 1342 and 1822), with the 1740 page breaks "
                      "he marks. Small capitals as capitals. Checked word by word against the OCR of the films "
                      "(tools/transcription/tur_qc.py). The heads of the contents as 1740 prints them (\"CHAP. I.\", \"SECT. I.\"), read on "
                      "the films (tools/transcription/tur_heads.py)."}
VIEW = {'brand': 'Turnbull, Principles of Moral and Christian Philosophy · 1740', 'start': 'M1.0.1',
        'searchPlaceholder': 'Search, or go to I.3 ¶ 2, II.1, concl 4, C2.4',
        'unitsWord': 'paragraphs', 'chapterWord': 'chap.', 'unnumberedLabel': 'no number in the print',
        'unnumberedTitle': 'A unit is a paragraph of the print (a short one joined to the next). The number counts the units of the chapter.',
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', p. {printed}',
        'pageLink': {'url': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA['TUR40A'], 'title': 'Open the scan of the same page (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
        'volumes': {v: {'label': l, 'pageMark': '', 'pageLink': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA[v]}
                    for v, l in (('TUR40A', 'vol. I'), ('TUR40B', 'vol. II'))}}
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
div = []
def one(key, label, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': label, 'unitMark': '', 'cite': cite})
def paras(key, label, ulabel, cite, rail=True):
    d = {'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': ulabel + ' {n}', 'unitMark': '¶' if rail else '', 'cite': cite}
    if rail: d['railUnits'] = True; d['unitLabel'] = ulabel + ' ¶ {n}'
    div.append(d)
def part(key, label, lab, intro, word=None, numbers=True):
    d = {'key': key, 'label': label, 'chapters': True, 'unitLabel': '%s.{chap} ¶ {n}' % key, 'unitMark': '¶',
         'cite': '{prefix}, %s, chap. {chap}, ¶ {n}{page}.' % lab, 'introWord': intro,
         'introLabel': '%s.0 ¶ {n}' % key, 'citeIntro': '{prefix}, %s, %s, ¶ {n}{page}.' % (lab, 'introduction' if intro == 'intr.' else 'heading')}
    if word: d['chapterWord'] = word; d['cite'] = '{prefix}, %s, %s {chap}, ¶ {n}{page}.' % (lab, word)
    if not numbers:
        d['chapterNumbers'] = False; d['introWord'] = ''
        d['cite'] = '{prefix}, %s, %s.{chap} ¶ {n}{page}.' % (lab, key)
        d['citeIntro'] = '{prefix}, %s, %s.0 ¶ {n}{page}.' % (lab, key)
    div.append(d)
one('TitA', 'Title page, vol. I', '{prefix}, vol. I, title page{page}.')
one('Ded', 'Dedication', '{prefix}, vol. I, dedication{page}.')
paras('Ep', 'Epistle dedicatory', 'Ep.', '{prefix}, vol. I, epistle dedicatory, ¶ {n}{page}.')
paras('Pref', 'Preface', 'Pref.', '{prefix}, vol. I, preface, ¶ {n}{page}.')
part('M1', 'Part I', 'vol. I, part I', 'intr.')
part('M2', 'Part II', 'vol. I, part II', 'intr.')
part('MC', 'Conclusion', 'vol. I, conclusion', 'concl.', 'cor.')
div[-1]['citeIntro'] = '{prefix}, vol. I, conclusion, ¶ {n}{page}.'
paras('CnA', 'Contents, vol. I', 'Contents I', '{prefix}, vol. I, contents{page}.', rail=False)
one('Adv', 'Advertisement', '{prefix}, vol. I, advertisement{page}.')
one('TitB', 'Title page, vol. II', '{prefix}, vol. II, title page{page}.')
one('TitC', 'Title page, Christian Philosophy', '{prefix}, vol. II, title page of Christian Philosophy{page}.')
paras('PrefC', 'Preface, vol. II', 'Pref. II', '{prefix}, vol. II, preface, ¶ {n}{page}.')
paras('C0', 'Introduction, vol. II', 'C0', '{prefix}, vol. II, introduction, ¶ {n}{page}.')
for k, r in (('C1', 'I'), ('C2', 'II'), ('C3', 'III'), ('C4', 'IV')):
    part(k, 'Section %s' % r, 'vol. II, section %s' % r, '', numbers=False)
paras('CnB', 'Contents, vol. II', 'Contents II', '{prefix}, vol. II, contents{page}.', rail=False)
goto = []
for k, a in (('M1', '(?:1|I)'), ('M2', '(?:2|II)')):
    goto += [{'re': '^(?:p(?:art)?\\.?\\s*)?%s[\\s.,]+(?:c(?:hap)?\\.?\\s*)?(\\d+)[\\s.,¶]+(\\d+)$' % a, 'id': '%s.{1}.{2}' % k},
             {'re': '^(?:p(?:art)?\\.?\\s*)?%s[\\s.,]+(?:c(?:hap)?\\.?\\s*)?(\\d+)$' % a, 'id': '%s.{1}.1' % k}]
goto += [{'re': '^concl(?:usion)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'MC.0.{1}'}, {'re': '^cor(?:olary)?\\.?\\s*(\\d+)[\\s.,¶]+(\\d+)$', 'id': 'MC.{1}.{2}'},
         {'re': '^cor(?:olary)?\\.?\\s*(\\d+)$', 'id': 'MC.{1}.1'},
         {'re': '^pref(?:ace)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Pref.{1}'}, {'re': '^ep(?:istle)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Ep.{1}'},
         {'re': '^C([1-4])[\\s.,]+(\\d+)[\\s.,¶]+(\\d+)$', 'id': 'C{1}.{2}.{3}'}, {'re': '^C([1-4])[\\s.,]+(\\d+)$', 'id': 'C{1}.{2}.1'},
         {'re': '^tit(?:le)?$', 'id': 'TitA'}]
VIEW['goto'] = goto
VERSION, CHANGED = '1.2', '2026-12-31'   # 1.1: the rows towards Turnbull's own earlier books; 1.2: the heads of the contents, divergences from Hutcheson (CHANGELOG.md)
out = {'format': 'nle-edition/1', 'id': ED, 'version': VERSION, 'changed': CHANGED}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])})
if 'reuse' in old: out['reuse'] = old['reuse']
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns')
