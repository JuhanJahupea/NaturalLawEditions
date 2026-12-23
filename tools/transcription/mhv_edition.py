# mhv_edition.py <data.json>: write editions/millar-historical-view-1803/edition.json for Millar's An Historical View of the English
# Government (London 1803, four volumes): the fixed fields below, the divisions and the go-to patterns. An existing file keeps its
# version, date, layers and reuse block. data.json comes from tools/transcription/mhv_data.py.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = json.load(open(sys.argv[1])); T = D['titles']
ED = 'millar-historical-view-1803'
PREFIX = 'Millar, An Historical View of the English Government (London 1803), ed. Phillips and Smith (Liberty Fund 2006)'
BSB = {'I': '10280980bsb', 'II': '10280981bsb', 'III': '10280982bsb', 'IV': '10280983bsb'}
E = {'id': ED, 'author': 'John Millar',
     'title': 'An Historical View of the English Government, from the Settlement of the Saxons in Britain to the Revolution in 1688. '
              'To which are subjoined, some Dissertations connected with the History of the Government, from the Revolution to the '
              'Present Time. In four volumes',
     'short': 'Historical View of the English Government · 1803',
     'imprint': 'London: printed for J. Mawman, 1803',
     'date': '1803', 'lang': 'en',
     'witness': {'copy': 'Bayerische Staatsbibliothek copy of the four volumes, archive.org 10280980bsb, 10280981bsb, 10280982bsb and '
                         '10280983bsb (page links). Vol. I, pp. 96–97 (a leaf wanting in that copy) link to the copy of the Digital Library '
                         'of India, in.ernet.dli.2015.41277. Checked against the OCR of a second copy of each volume (in.ernet.dli.2015.41277, '
                         'historicalviewof02milluoft, in.ernet.dli.2015.41275, anhistoricalvie03millgoog), and Books I and II against the '
                         'first edition (London 1787, ECCO film, bim_eighteenth-century_an-historical-view-of-th_millar-john_1787) and the '
                         'second (London 1790, historicalviewof00milluoft).',
                 'contents': 'Vol. I: the title, the advertisement of 1803, the dedication to Charles James Fox (1786), the contents, the '
                             'introduction, Book I (chapters I–XIV and the conclusion of the Saxon period). Vol. II: the title, the contents, '
                             'Book II (chapters I–XI and the conclusion of the period from the Norman conquest). Vol. III: the title, the '
                             'contents, the introduction to the history from the accession of the House of Stuart, Book I (chapters I–VII, '
                             'to the Revolution). Vol. IV: the title, the contents, Book II (chapters I–VIII, the dissertations from the reign '
                             'of William III to the present time).',
                 'note': "The text is Mark Salber Phillips and Dale R. Smith's (Liberty Fund, 2006): the posthumous edition of 1803 that "
                         "John Craig prepared from the first edition (London 1787, Books I and II) and Millar's papers (vols. III and IV). "
                         "Millar's notes are kept with his own square brackets. Left out: the editors' introduction, note on the text, "
                         "numbered notes, their additions in double square brackets, the appendices and the index; the printer's "
                         "\"END OF VOL. I.\" lines, catchwords, signatures and running heads."},
     'transcription': "Phillips and Smith's text in the Online Library of Liberty XML (title 1886, Millar_1365.xml), with the 1803 page "
                      "breaks they mark. Small capitals as capitals. A line-end hyphen at a page break is dropped. Checked word by word "
                      "against the OCR of two copies of each volume and, for Books I and II, of the editions of 1787 and 1790 "
                      "(tools/transcription/mhv_qc.py)."}
VIEW = {'brand': 'Millar, An Historical View of the English Government · 1803', 'start': 'Int.1',
        'searchPlaceholder': 'Search, or go to I.3.12, II.7.2.4, III.4.1.20, IV.8.1.2.3, intro 2',
        'unitsWord': 'paragraphs', 'chapterWord': 'chap.', 'unnumberedLabel': 'no number in the print',
        'unnumberedTitle': 'A unit is a paragraph of the print (a short one joined to the next). The number counts the units of the chapter or section.',
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', p. {printed}',
        'pageLink': {'url': 'https://archive.org/details/{item}/page/n{leaf}/mode/1up', 'title': 'Open the scan of the same page (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> {vol} p. {printed} </span>',
        'volumes': {v: {'label': 'vol. %s' % v, 'pageMark': v, 'item': BSB[v], 'pageLink': 'https://archive.org/details/{item}/page/n{leaf}/mode/1up'}
                    for v in ('I', 'II', 'III', 'IV')}}
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
div = []


def one(key, label, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': label, 'unitMark': '', 'cite': cite})


def paras(key, label, ulabel, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': ulabel + ' ¶ {n}', 'unitMark': '¶', 'cite': cite,
                'railUnits': True})


BOOK = {'I': ('Vol. I, Book I', 'vol. I, book I'), 'II': ('Vol. II, Book II', 'vol. II, book II'),
        'III': ('Vol. III, Book I', 'vol. III, book I'), 'IV': ('Vol. IV, Book II', 'vol. IV, book II')}


def book(v):
    label, lab = BOOK[v]
    div.append({'key': v, 'label': label, 'chapters': True, 'chapterNumbers': False, 'unitLabel': v + '.{chap} ¶ {n}', 'unitMark': '¶',
                'cite': '{prefix}, %s, chap. {chap}, ¶ {n}{page}.' % lab})


def sects(v, ch, word='sect.', concl=None):
    label, lab = BOOK[v]
    d = {'key': '%sc%d' % (v, ch), 'label': label, 'chapters': True, 'chapterNumbers': False, 'introWord': '', 'unitMark': '¶',
         'unitLabel': '%s.%d.{chap} ¶ {n}' % (v, ch), 'introLabel': '%s.%d ¶ {n}' % (v, ch),
         'cite': '{prefix}, %s, chap. %d, %s {chap}, ¶ {n}{page}.' % (lab, ch, word), 'citeIntro': '{prefix}, %s, chap. %d, ¶ {n}{page}.' % (lab, ch)}
    if concl:
        d['unitLabel'] = '%s.concl. ¶ {n}' % v; d['cite'] = '{prefix}, %s, %s, ¶ {n}{page}.' % (lab, concl)
    div.append(d)


one('Tit1', 'Title page, vol. I', '{prefix}, vol. I, title page{page}.')
paras('Adv', 'Advertisement (1803)', 'Adv.', '{prefix}, vol. I, advertisement, ¶ {n}{page}.')
paras('Ded', 'Dedication', 'Ded.', '{prefix}, vol. I, dedication, ¶ {n}{page}.')
one('Cn1', 'Contents, vol. I', '{prefix}, vol. I, contents{page}.')
paras('Int', 'Introduction', 'I.intr.', '{prefix}, vol. I, introduction, ¶ {n}{page}.')
book('I'); sects('I', 5); sects('I', 14, concl='conclusion of the Saxon period')
one('Tit2', 'Title page, vol. II', '{prefix}, vol. II, title page{page}.')
one('Cn2', 'Contents, vol. II', '{prefix}, vol. II, contents{page}.')
book('II'); sects('II', 6); sects('II', 7); sects('II', 11, concl='conclusion of the period from the Norman conquest')
one('Tit3', 'Title page, vol. III', '{prefix}, vol. III, title page{page}.')
one('Cn3', 'Contents, vol. III', '{prefix}, vol. III, contents{page}.')
paras('Int3', 'Vol. III, Introduction', 'III.intr.', '{prefix}, vol. III, introduction, ¶ {n}{page}.')
book('III'); sects('III', 1); sects('III', 4)
one('Tit4', 'Title page, vol. IV', '{prefix}, vol. IV, title page{page}.')
one('Cn4', 'Contents, vol. IV', '{prefix}, vol. IV, contents{page}.')
book('IV'); sects('IV', 6); sects('IV', 8)
div.append({'key': 'IVc8s1', 'label': BOOK['IV'][0], 'chapters': True, 'chapterNumbers': False, 'unitMark': '¶',
            'unitLabel': 'IV.8.1.{chap} ¶ {n}', 'cite': '{prefix}, vol. IV, book II, chap. 8, sect. 1, part {chap}, ¶ {n}{page}.'})
keys = [d['key'] for d in div]
assert len(keys) == len(set(keys))
units = {s['book'] for s in D['sections']}
assert units <= set(keys), units - set(keys)
SECT = {'I': [5, 14], 'II': [6, 7, 11], 'III': [1, 4], 'IV': [6, 8]}
V = '(I|II|III|IV|1|2|3|4)'
goto = [{'re': '^(IV)[\\s.,]+8[\\s.,]+1[\\s.,]+(?:p(?:art)?\\.?\\s*)?(\\d+)[\\s.,¶]+(\\d+)$', 'id': 'IVc8s1.{2}.{3}', 'upper': True}]
for v, chs in SECT.items():
    for ch in chs:
        goto += [{'re': '^%s[\\s.,]+(?:c(?:hap)?\\.?\\s*)?%d[\\s.,]+(?:s(?:ect)?\\.?\\s*)?(\\d+)[\\s.,¶]+(\\d+)$' % (v, ch), 'id': '%sc%d.{1}.{2}' % (v, ch)},
                 {'re': '^%s[\\s.,]+(?:c(?:hap)?\\.?\\s*)?%d[\\s.,¶]+(\\d+)$' % (v, ch), 'id': '%sc%d.0.{1}' % (v, ch)},
                 {'re': '^%s[\\s.,]+(?:c(?:hap)?\\.?\\s*)?%d$' % (v, ch), 'id': '%sc%d.0.1' % (v, ch)}]
goto += [{'re': '^I[\\s.,]+concl(?:usion)?\\.?[\\s.,¶]*(\\d+)$', 'id': 'Ic14.1.{1}'}, {'re': '^II[\\s.,]+concl(?:usion)?\\.?[\\s.,¶]*(\\d+)$', 'id': 'IIc11.1.{1}'},
         {'re': '^(I|II|III|IV)[\\s.,]+(?:c(?:hap)?\\.?\\s*)?(\\d+)[\\s.,¶]+(\\d+)$', 'id': '{1}.{2}.{3}', 'upper': True},
         {'re': '^(I|II|III|IV)[\\s.,]+(?:c(?:hap)?\\.?\\s*)?(\\d+)$', 'id': '{1}.{2}.1', 'upper': True},
         {'re': '^(?:I[\\s.,]+)?intr(?:o(?:duction)?)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Int.{1}'},
         {'re': '^III[\\s.,]+intr(?:o(?:duction)?)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Int3.{1}'},
         {'re': '^adv(?:ertisement)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Adv.{1}'}, {'re': '^ded(?:ication)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Ded.{1}'},
         {'re': '^tit(?:le)?$', 'id': 'Tit1'}, {'re': '^cont(?:ents)?$', 'id': 'Cn1'}]
VIEW['goto'] = goto
out = {'format': 'nle-edition/1', 'id': ED, 'version': old.get('version', '1.0'), 'changed': old.get('changed', '2026-12-22')}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])})
if 'reuse' in old: out['reuse'] = old['reuse']
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns')
