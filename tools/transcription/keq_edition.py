# keq_edition.py <data.json>: write editions/kames-equity-1778/edition.json for Kames's Principles of Equity (Edinburgh 1778, the
# third edition): the fixed fields below, the divisions and the go-to patterns. An existing file keeps its version, date, layers and
# reuse block. data.json comes from tools/transcription/keq_data.py.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = json.load(open(sys.argv[1])); T = D['titles']
ED = 'kames-equity-1778'
PREFIX = 'Kames, Principles of Equity (3rd ed., Edinburgh 1778), ed. Lobban (Liberty Fund 2014)'
IA = {'1767': 'bim_eighteenth-century_principles-of-equity_kames-henry-home-lord_1767',
      'I': 'bim_eighteenth-century_principles-of-equity-th_kames-henry-home-lord_1778_1',
      'II': 'bim_eighteenth-century_principles-of-equity-th_kames-henry-home-lord_1778_2'}
LINK = 'https://archive.org/details/%s/page/n{leaf}/mode/1up'
E = {'id': ED, 'author': 'Henry Home, Lord Kames',
     'title': 'Principles of Equity. The third edition. In two volumes',
     'short': 'Principles of Equity · 1778',
     'imprint': 'Edinburgh: printed for J. Bell and W. Creech, Edinburgh; and T. Cadell, London, 1778',
     'date': '1778', 'lang': 'en',
     'witness': {'copy': 'Eighteenth Century Collections Online films on archive.org (page links): '
                         'bim_eighteenth-century_principles-of-equity-th_kames-henry-home-lord_1778_1 and _1778_2 (1778, two volumes); '
                         'bim_eighteenth-century_principles-of-equity_kames-henry-home-lord_1767 (1767, for the Preliminary Discourse, '
                         'the Notandum Bene and the contents of 1767). Checked against the keyed text of 1767 in ECCO-TCP (K057664.000) '
                         'and the OCR of the Edinburgh "new edition" of 1825 (archive.org principlesequit00kamegoog).',
                 'contents': 'From the second edition (1767): the Preliminary Discourse, being an Investigation of the Moral Laws of '
                             'Society (pp. 1-37 of 1767), and the Notandum Bene (p. 375). From the third edition (1778): vol. I, the '
                             'title, the letter to Lord Mansfield, the prefaces to the second and the present edition, the contents, '
                             'the explanation of Scotch law terms (pp. v-xxiv), the introduction (pp. 1-40), Book I, Part I, chapters '
                             'I-VII (pp. 41-429); vol. II, the title, Book I, Part I, chapters VIII-IX, and Part II (pp. 1-83), Book II '
                             '(pp. 84-135), Book III (pp. 136-378), the principles founded on in this work. Then the contents of the '
                             'first (1760) and second (1767) editions.',
                 'note': "The text is Michael Lobban's (Liberty Fund, 2014): the third edition of 1778, with the 1778 pages he marks, "
                         "preceded by the Preliminary Discourse of 1767, which the third edition left out: Kames had put it, enlarged, into "
                         "his Sketches of the History of Man (1774), Book III, Sketch II (reuse table kames-sketches-1788). His text follows a later "
                         "printing in many small places; 129 readings and 46 spellings of the 1778 print are restored where the films "
                         "and the other witnesses show them (provenance/PLAN.md). The contents of 1778 take the 1778 page numbers. "
                         "Lobban's notes on the readings of 1760 and 1767 and the extracts of his appendix are the variants layer. "
                         "Left out: Lobban's introduction, note on the text, notes, bracketed additions, his essay on the editions, "
                         "glossary, bibliography and index; Kames's index of 1778; the manuscript letter and paper of 1764."},
     'transcription': "Lobban's text in the Online Library of Liberty XML (title 2644), with the 1778 page breaks he marks, placed "
                      "on the leaves of the films by their OCR. Small capitals as capitals. Checked word by word against two OCRs "
                      "of the 1778 films (archive.org's and Tesseract's), the keyed text of 1767 and the OCR of 1825 "
                      "(tools/transcription/keq_qc.py)."}
VIEW = {'brand': 'Kames, Principles of Equity · 1778', 'start': 'In.1',
        'searchPlaceholder': 'Search, or go to I.1.4.6 2, II.5 3, III.8.3 1, intr 4, pd 2 3',
        'unitsWord': 'paragraphs', 'chapterWord': 'chap.', 'unnumberedLabel': 'no number in the print',
        'unnumberedTitle': 'A unit is a paragraph of the print (a short one joined to the next). The number counts the units of the '
                           'chapter, section or article. In a chapter with sections, §3 is section 3 and §3a1 its article 1; §0 is '
                           'the chapter before its first section.',
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', {vol}, p. {printed}',
        'pageLink': {'url': LINK % IA['I'], 'title': 'Open the scan of the same page (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
        'volumes': {'1767': {'label': '2nd ed. 1767', 'pageMark': '1767', 'pageLink': LINK % IA['1767']},
                    'I': {'label': 'vol. I', 'pageMark': 'I', 'pageLink': LINK % IA['I']},
                    'II': {'label': 'vol. II', 'pageMark': 'II', 'pageLink': LINK % IA['II']}}}
ROM = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX']
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
order = []
for s in D['sections']:
    if s['book'] not in order: order.append(s['book'])
chaptered = {s['book'] for s in D['sections'] if s['id'].count('.') == 2}


def one(key, label, cite):
    return {'key': key, 'label': label, 'chapterTitle': T[key], 'unitLabel': label, 'unitMark': '', 'cite': cite}


def paras(key, label, ulabel, cite):
    return {'key': key, 'label': label, 'chapterTitle': T[key], 'unitLabel': ulabel + ' ¶ {n}', 'unitMark': '¶', 'cite': cite,
            'railUnits': True}


def chap(key, label, ulabel, lab):
    return {'key': key, 'label': label, 'chapters': True, 'chapterNumbers': False, 'introWord': '', 'unitMark': '¶',
            'unitLabel': ulabel + ' §{chap} ¶ {n}', 'introLabel': ulabel + ' ¶ {n}',
            'cite': '{prefix}, %s, sect. {chap}, ¶ {n}{page}.' % lab, 'citeIntro': '{prefix}, %s, ¶ {n}{page}.' % lab}


div = []
for k in order:
    if k == 'PD':
        d = chap(k, 'Preliminary Discourse (1767)', 'PD', 'preliminary discourse (2nd ed., 1767)')
        d.update({'unitLabel': 'PD.{chap} ¶ {n}', 'introLabel': 'PD.0 ¶ {n}', 'cite': '{prefix}, preliminary discourse (2nd ed., 1767), chap. {chap}, ¶ {n}{page}.'})
    elif k == 'NB': d = paras(k, 'Notandum bene (1767)', 'NB', '{prefix}, notandum bene (2nd ed., 1767), ¶ {n}{page}.')
    elif k == 'Tit1': d = one(k, 'Title page, vol. I', '{prefix}, vol. I, title page{page}.')
    elif k == 'Tit2': d = one(k, 'Title page, vol. II', '{prefix}, vol. II, title page{page}.')
    elif k == 'Ded': d = paras(k, 'Letter to Lord Mansfield', 'Ded.', '{prefix}, letter to Lord Mansfield, ¶ {n}{page}.')
    elif k == 'Pref2': d = paras(k, 'Preface to the second edition', 'Pref. 2', '{prefix}, preface to the second edition, ¶ {n}{page}.')
    elif k == 'Pref3': d = paras(k, 'Preface to the present edition', 'Pref. 3', '{prefix}, preface to the present edition, ¶ {n}{page}.')
    elif k == 'Cn': d = one(k, 'Contents', '{prefix}, contents{page}.')
    elif k == 'Gl': d = one(k, 'Scotch law terms', '{prefix}, explanation of some Scotch law terms{page}.')
    elif k == 'In': d = paras(k, 'Introduction', 'Intr.', '{prefix}, introduction, ¶ {n}{page}.')
    elif k == 'I': d = paras(k, 'Book I', 'I', '{prefix}, book I, ¶ {n}{page}.')
    elif k == 'I1': d = paras(k, 'Book I, Part I', 'I.1', '{prefix}, book I, part I, ¶ {n}{page}.')
    elif k == 'I2': d = paras(k, 'Book I, Part II', 'I.2', '{prefix}, book I, part II, ¶ {n}{page}.')
    elif k.startswith('I1c') or k.startswith('I2c'):
        pt, c = k[1], int(k[3:])
        lab = 'book I, part %s, chap. %s' % (ROM[int(pt)], ROM[c])
        label = 'Book I, Part %s, Chapter %s' % (ROM[int(pt)], ROM[c])
        d = chap(k, label, 'I.%s.%d' % (pt, c), lab) if k in chaptered else paras(k, label, 'I.%s.%d' % (pt, c), '{prefix}, %s, ¶ {n}{page}.' % lab)
    elif k == 'II': d = paras(k, 'Book II', 'II', '{prefix}, book II, ¶ {n}{page}.')
    elif k == 'IIC': d = paras(k, 'Conclusion of Book II', 'II.concl.', '{prefix}, book II, conclusion, ¶ {n}{page}.')
    elif k == 'III': d = paras(k, 'Book III', 'III', '{prefix}, book III, ¶ {n}{page}.')
    elif k.startswith('IIIc') or k.startswith('IIc'):
        b, c = k.split('c'); c = int(c)
        lab = 'book %s, chap. %s' % (b, ROM[c]); label = 'Book %s, Chapter %s' % (b, ROM[c])
        ul = '%s.%d' % (b, c)
        d = chap(k, label, ul, lab) if k in chaptered else paras(k, label, ul, '{prefix}, %s, ¶ {n}{page}.' % lab)
    elif k == 'Pr': d = paras(k, 'Principles founded on in this work', 'Princ.', '{prefix}, principles founded on in this work, ¶ {n}{page}.')
    elif k == 'Cn60': d = one(k, 'Contents of 1760', '{prefix}, contents of the first edition (1760).')
    elif k == 'Cn67': d = one(k, 'Contents of 1767', '{prefix}, contents of the second edition (1767){page}.')
    else: raise SystemExit('no division for ' + k)
    div.append(d)
B = '(?:b(?:ook)?\\.?\\s*)?'; C = '(?:c(?:h(?:ap)?)?\\.?\\s*)?'; S = '(?:s(?:ect)?\\.?\\s*|§\\s*)?'; P = '(?:p(?:art)?\\.?\\s*)?'; N = '[\\s.,¶]+'
goto = [{'re': '^%s(?:I|1)[\\s.,]+%s(?:I|1)[\\s.,]+%s([1-9])[\\s.,]+%s(\\d|\\da\\d|a)%s(\\d+)$' % (B, P, C, S, N), 'id': 'I1c{1}.{2}.{3}'},
        {'re': '^%s(?:I|1)[\\s.,]+%s(?:I|1)[\\s.,]+%s([1-9])%s(\\d+)$' % (B, P, C, N), 'id': 'I1c{1}.{2}'},
        {'re': '^%s(?:I|1)[\\s.,]+%s(?:II|2)[\\s.,]+%s([12])%s(\\d+)$' % (B, P, C, N), 'id': 'I2c{1}.{2}'},
        {'re': '^%s(?:III|3)[\\s.,]+%s8[\\s.,]+%s(\\d)%s(\\d+)$' % (B, C, S, N), 'id': 'IIIc8.{1}.{2}'},
        {'re': '^%s(?:III|3)[\\s.,]+%s([1-7])%s(\\d+)$' % (B, C, N), 'id': 'IIIc{1}.{2}'},
        {'re': '^%s(?:II|2)[\\s.,]+%s([1-7])%s(\\d+)$' % (B, C, N), 'id': 'IIc{1}.{2}'},
        {'re': '^%s(?:II|2)[\\s.,]+concl(?:usion)?\\.?%s(\\d+)$' % (B, N), 'id': 'IIC.{1}'},
        {'re': '^(?:pd|prelim(?:inary)?(?:\\s+discourse)?)\\.?\\s*(\\d)%s(\\d+)$' % N, 'id': 'PD.{1}.{2}'},
        {'re': '^intr(?:o(?:duction)?)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'In.{1}'},
        {'re': '^pref(?:ace)?\\.?\\s*(2|3)%s(\\d+)$' % N, 'id': 'Pref{1}.{2}'},
        {'re': '^ded(?:ication)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Ded.{1}'},
        {'re': '^princ(?:iples)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Pr.{1}'},
        {'re': '^cont(?:ents)?$', 'id': 'Cn'}, {'re': '^tit(?:le)?$', 'id': 'Tit1'}]
VIEW['goto'] = goto
out = {'format': 'nle-edition/1', 'id': ED, 'version': old.get('version', '1.0'), 'changed': old.get('changed', '2026-12-22')}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])})
if 'reuse' in old: out['reuse'] = old['reuse']
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns')
