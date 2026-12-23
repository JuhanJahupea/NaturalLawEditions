# ksk_edition.py <data.json>: write editions/kames-sketches-1788/edition.json for Kames's Sketches of the History of Man (Edinburgh
# 1788, the third edition, 4 vols.): the fixed fields below, the divisions and the go-to patterns. An existing file keeps its version,
# date, layers and reuse block. data.json comes from tools/transcription/ksk_data.py.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = json.load(open(sys.argv[1])); T = D['titles']
ED = 'kames-sketches-1788'
PREFIX = 'Kames, Sketches of the History of Man (3rd ed., Edinburgh 1788)'
IA = {'V1': 'sketchesofhistor01kame', 'V2': 'sketchesofhistor02kame', 'V3': 'sketchesofhistor03kame', 'V4': 'sketchesofhistor04kame'}
E = {'id': ED, 'author': 'Henry Home, Lord Kames',
     'title': 'Sketches of the History of Man. Considerably enlarged by the last additions and corrections of the author. In four volumes',
     'short': 'Sketches of the History of Man · 1788',
     'imprint': 'Edinburgh: printed for A. Strahan and T. Cadell, London; and for William Creech, Edinburgh, 1788',
     'date': '1788', 'lang': 'en',
     'witness': {'copy': 'John Carter Brown Library copy, archive.org sketchesofhistor01kame to sketchesofhistor04kame (page links). '
                         'Checked against the Eighteenth Century Collections Online films of 1788 '
                         '(bim_eighteenth-century_sketches-of-the-history-_kames-henry-home-lord_1788_1 to _4) and the keyed text of the '
                         'Dublin reprint of the first edition (James Williams, 1774-75, 4 vols., ECCO-TCP K059867.001 to .004).',
                 'contents': 'Vol. I: the title, the preface (pp. v-vii), the address to the reader (p. viii), the contents of the four '
                             'volumes (pp. ix-xii), the introduction and the Preliminary Discourse (pp. 1-84), Book I, Sketches I-V '
                             '(pp. 85-501). Vol. II: the title, Book I, Sketches VI-VII (pp. 1-154), Book II, the preface (p. 155) and '
                             'Sketches I-VIII (pp. 156-467). Vol. III: the title, Book II, Sketches IX-XII (pp. 1-185), Book III, the '
                             'preface (pp. 186-189) and Sketch I (pp. 190-308) with Reid\'s Brief Account of Aristotle\'s Logic (pp. '
                             '309-432). Vol. IV: the title, Book III, Sketches II-III (pp. 1-445), the Appendix of three sketches '
                             'concerning Scotland (pp. 446-492).',
                 'note': "The text is James A. Harris's (Liberty Fund, 2007): the third edition of 1788, published after Kames's death "
                         "with his last additions and corrections, and with English translations of the quotations added by the "
                         "editor of 1788. Harris's notes on the changes between the editions (Edinburgh 1774, 1778, 1788) are the "
                         "variants layer. Left out: Harris's introduction, note on the text, notes and additions in double square "
                         "brackets, the contents lists of the Liberty Fund volumes, the list of Latin tags, the bibliography and the "
                         "index."},
     'transcription': "Harris's text in the Online Library of Liberty XML (titles 2032, 2033, 2034), with the 1788 page breaks he marks, "
                      "each placed on its leaf of the John Carter Brown copy by the OCR. Small capitals as capitals. Checked word by word "
                      "against the OCR of the two 1788 copies and the keyed text of the 1774 reprint (tools/transcription/ksk_qc.py). "
                      "66 slips of the XML corrected, found by this check, a vocabulary screen and two readings for slips (Claude Sonnet, "
                      "Claude Opus), each read in the print (provenance/PLAN.md)."}
VIEW = {'brand': 'Kames, Sketches of the History of Man · 1788', 'start': 'Int.1',
        'searchPlaceholder': 'Search, or go to I.4.2.10, II.8.3.2, III.2.P2.5, PD 12, pref 2',
        'unitsWord': 'paragraphs', 'chapterWord': 'sect.', 'unnumberedLabel': 'no number in the print',
        'unnumberedTitle': 'A unit is a paragraph of the print (a short one joined to the next). The number counts the units of the sketch or section.',
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', {vol}, p. {printed}',
        'pageLink': {'url': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA['V1'], 'title': 'Open the scan of the same page (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
        'volumes': {v: {'label': l, 'pageMark': l, 'pageLink': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA[v]}
                    for v, l in (('V1', 'vol. I'), ('V2', 'vol. II'), ('V3', 'vol. III'), ('V4', 'vol. IV'))}}
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII']
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
div = []


def one(key, label, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': label, 'unitMark': '', 'cite': cite})


def paras(key, label, ulabel, cite):
    t = T.get(key, label)
    div.append({'key': key, 'label': label, 'chapterTitle': t.split('. ', 1)[1] if '. ' in t and t.startswith(('Book', 'Appendix,')) else t,
                'unitLabel': ulabel + ' ¶ {n}', 'unitMark': '¶', 'cite': cite, 'railUnits': True})


def part(key, label, lab, ulabel, word, intro='intr.', numbers=True):
    d = {'key': key, 'label': label, 'chapters': True, 'chapterWord': word, 'unitLabel': '%s.{chap} ¶ {n}' % ulabel, 'unitMark': '¶',
         'cite': '{prefix}, %s, %s {chap}, ¶ {n}{page}.' % (lab, word), 'introWord': intro, 'introLabel': '%s.0 ¶ {n}' % ulabel,
         'citeIntro': '{prefix}, %s, %s, ¶ {n}{page}.' % (lab, 'preface' if intro == 'pref.' else 'introduction')}
    if not numbers:
        d['chapterNumbers'] = False; d['introWord'] = ''
        d['cite'] = '{prefix}, %s, %s.{chap} ¶ {n}{page}.' % (lab, ulabel)
    div.append(d)


one('Tit1', 'Title page, vol. I', '{prefix}, title page{page}.')
paras('Pref', 'Preface', 'Pref.', '{prefix}, preface, ¶ {n}{page}.')
one('Read', 'To the Reader', '{prefix}, to the reader{page}.')
one('Cn', 'Contents', '{prefix}, contents{page}.')
paras('Int', 'Introduction', 'Intr.', '{prefix}, introduction, ¶ {n}{page}.')
paras('PD', 'Preliminary Discourse', 'PD', '{prefix}, preliminary discourse, ¶ {n}{page}.')
for b, n in (('I', 1), ('I', 2), ('I', 3), ('I', 4), ('I', 5), ('Tit2', 0), ('I', 6), ('I6A', 0), ('I', 7), ('PrefII', 0),
             *[('II', k) for k in range(1, 9)], ('Tit3', 0), *[('II', k) for k in range(9, 13)], ('PrefIII', 0), ('III', 1),
             *[('R%d' % k, 0) for k in range(1, 7)], ('Tit4', 0), ('III', 2), ('III', 3), ('S', 1), ('S', 2), ('S', 3)):
    if b == 'Tit2': one('Tit2', 'Title page, vol. II', '{prefix}, title page{page}.'); continue
    if b == 'Tit3': one('Tit3', 'Title page, vol. III', '{prefix}, title page{page}.'); continue
    if b == 'Tit4': one('Tit4', 'Title page, vol. IV', '{prefix}, title page{page}.'); continue
    if b == 'I6A': paras('I6A', 'Book I, Sketch VI, Appendix', 'I.6.App.', '{prefix}, book I, sketch VI, appendix, ¶ {n}{page}.'); continue
    if b == 'PrefII': paras('PrefII', 'Book II, Preface', 'II.Pref.', '{prefix}, book II, preface, ¶ {n}{page}.'); continue
    if b == 'PrefIII': paras('PrefIII', 'Book III, Preface', 'III.Pref.', '{prefix}, book III, preface, ¶ {n}{page}.'); continue
    if b.startswith('R'):
        k = int(b[1]); lab = "book III, sketch I, Reid's account of Aristotle's logic, chap. %s" % ROMAN[k]
        part(b, "Reid, Aristotle's Logic, Chapter %s" % ROMAN[k], lab, 'R%d' % k, 'sect.')
        div[-1]['chapterTitle'] = T.get(b, '').split('. ', 1)[-1]
        if k == 1: div[-1]['introWord'] = 'title'
        continue
    if b == 'S':
        paras('S%d' % n, 'Appendix, Sketch %s' % ROMAN[n], 'App.%d' % n, '{prefix}, appendix, sketch %s, ¶ {n}{page}.' % ROMAN[n]); continue
    key = '%s%d' % (b, n); label = 'Book %s, Sketch %s' % (b, ROMAN[n]); lab = 'book %s, sketch %s' % (b, ROMAN[n])
    if key == 'I4': part(key, label, lab, 'I.4', 'sect.')
    elif key == 'II8': part(key, label, lab, 'II.8', 'sect.', intro='pref.')
    elif key in ('III1', 'III2', 'III3'): part(key, label, lab, 'III.%d' % n, {'III1': 'sect.', 'III2': 'part I, sect.', 'III3': 'chap.'}[key], numbers=False)
    else: paras(key, label, '%s.%d' % (b, n), '{prefix}, %s, ¶ {n}{page}.' % lab)
    if key in ('I4', 'II8', 'III1', 'III2', 'III3'): div[-1]['chapterTitle'] = T[key].split('. ', 1)[1]
goto = []
B = {'I': '(?:1|I)', 'II': '(?:2|II)', 'III': '(?:3|III)'}
pre = '^(?:b(?:ook)?\\.?\\s*)?%s[\\s.,]+(?:s(?:k(?:etch)?)?\\.?\\s*)?%s'
for key, b, n in (('I4', 'I', '4'), ('II8', 'II', '8')):
    goto += [{'re': (pre + '[\\s.,]+(?:s(?:ect)?\\.?\\s*)?(\\d+)[\\s.,¶]+(\\d+)$') % (B[b], n), 'id': key + '.{1}.{2}'},
             {'re': (pre + '[\\s.,]+(?:s(?:ect)?\\.?\\s*)?(\\d+)$') % (B[b], n), 'id': key + '.{1}.1'}]
for n in (1, 2, 3):
    goto += [{'re': (pre + '[\\s.,]+([0-9A-Za-z]+)[\\s.,¶]+(\\d+)$') % (B['III'], n), 'id': 'III%d.{1}.{2}' % n}]
goto += [{'re': (pre + '[\\s.,¶]+(\\d+)$') % (B['I'], '([1-7])'), 'id': 'I{1}.{2}'},
         {'re': (pre + '[\\s.,¶]+(\\d+)$') % (B['II'], '([1-9]|1[0-2])'), 'id': 'II{1}.{2}'},
         {'re': '^R([1-6])[\\s.,]+(\\d+)[\\s.,¶]+(\\d+)$', 'id': 'R{1}.{2}.{3}'},
         {'re': '^(?:app(?:endix)?\\.?\\s*)?S([1-3])[\\s.,¶]+(\\d+)$', 'id': 'S{1}.{2}'},
         {'re': '^pd\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'PD.{1}'}, {'re': '^intr(?:o(?:duction)?)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Int.{1}'},
         {'re': '^pref(?:ace)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Pref.{1}'}, {'re': '^tit(?:le)?$', 'id': 'Tit1'},
         {'re': '^cont(?:ents)?$', 'id': 'Cn'}]
VIEW['goto'] = goto
out = {'format': 'nle-edition/1', 'id': ED, 'version': old.get('version', '1.0'), 'changed': old.get('changed', '2026-12-23')}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])})
if 'reuse' in old: out['reuse'] = old['reuse']
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns')
