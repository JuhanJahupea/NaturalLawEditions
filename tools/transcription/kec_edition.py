# kec_edition.py <data.json>: write editions/kames-criticism-1785/edition.json for Kames's Elements of Criticism (Edinburgh 1785,
# the sixth edition): the fixed fields below, the divisions and the go-to patterns. An existing file keeps its version, date, layers
# and reuse block. data.json comes from tools/transcription/kec_data.py.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = json.load(open(sys.argv[1])); T = D['titles']
ED = 'kames-criticism-1785'
PREFIX = 'Kames, Elements of Criticism (6th ed., Edinburgh 1785), ed. Jones (Liberty Fund 2005)'
IA = {'KEC85A': 'bim_eighteenth-century_elements-of-criticism-t_home-henry-lord-kames_1785_1',
      'KEC85B': 'bim_eighteenth-century_elements-of-criticism-t_home-henry-lord-kames_1785_2'}
E = {'id': ED, 'author': 'Henry Home, Lord Kames',
     'title': 'Elements of Criticism. The sixth edition. With the author\u2019s last corrections and additions',
     'short': 'Elements of Criticism · 1785',
     'imprint': 'Edinburgh: John Bell and William Creech; London: T. Cadell and G. Robinson, 1785. 2 vols.',
     'date': '1785', 'lang': 'en',
     'witness': {'copy': 'Eighteenth Century Collections Online films, archive.org '
                         'bim_eighteenth-century_elements-of-criticism-t_home-henry-lord-kames_1785_1 and _1785_2 (page links). Checked '
                         'against the OCR of these films and of the Bayerische Staatsbibliothek copy (10574056bsb, 10574057bsb), and '
                         'against the first edition (Edinburgh 1762) in the keyed text of ECCO-TCP (K035616.001–.003).',
                 'contents': 'Vol. I: the title, the dedication to the King (pp. v–ix), the preface to the second edition (pp. xi–xii), the '
                             'contents of both volumes (pp. xiii–xvi), the introduction and chapters I–XVII (pp. 1–518), with the appendix '
                             'to chapter IX. Vol. II: the title, chapters XVIII–XXV (pp. 3–504), the appendix of terms defined or explained '
                             '(pp. 505–537), the index (pp. 539–573).',
                 'note': "The text is Peter Jones's (Liberty Fund, 2005): the sixth edition of 1785, the last Kames prepared, published "
                         "after his death. 30 slips and changes of the XML are corrected against the 1785 print (provenance/PLAN.md). "
                         "Left out: Jones's introduction, editor's note, numbered notes, bracketed additions, bibliography and index. "
                         "Kames's notes and his index are kept."},
     'transcription': "Peter Jones's text in the Online Library of Liberty XML (titles 1430 and 1431), with the 1785 page breaks he marks. "
                      "Small capitals as capitals. Checked word by word against the OCR of two 1785 copies and the keyed text of 1762 "
                      "(tools/transcription/kec_qc.py); the places where they agree against the text read on the page image."}
VIEW = {'brand': 'Kames, Elements of Criticism · 1785', 'start': 'In.1',
        'searchPlaceholder': 'Search, or go to 14.3, 2.1.5 4, 18.4 12, app 3, index C',
        'unitsWord': 'paragraphs', 'chapterWord': 'chap.', 'unnumberedLabel': 'no number in the print',
        'unnumberedTitle': 'A unit is a paragraph of the print with its quotations (a short one joined to the next). The number counts the units of the chapter or section.',
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', {vol}, p. {printed}',
        'pageLink': {'url': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA['KEC85A'], 'title': 'Open the scan of the same page (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
        'volumes': {v: {'label': l, 'pageMark': '', 'pageLink': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA[v]}
                    for v, l in (('KEC85A', 'vol. I'), ('KEC85B', 'vol. II'))}}
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX',
         'XX', 'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV']
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
div = []
def one(key, label, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': label, 'unitMark': '', 'cite': cite})
def paras(key, label, ulabel, cite, title=None):
    div.append({'key': key, 'label': label, 'chapterTitle': title or T.get(key, label), 'unitLabel': ulabel + ' ¶ {n}', 'unitMark': '¶',
                'cite': cite, 'railUnits': True})
def parted(key, n, word):
    # a chapter by part or section: the units' chap is the code of the part (p1s1, p2, p5a) or section (s1); 0 the opening
    div.append({'key': key, 'label': 'Chapter %s' % ROMAN[n], 'chapters': True, 'chapterNumbers': False, 'chapterWord': word, 'introWord': '',
                'unitLabel': '%s.{chap} ¶ {n}' % key, 'introLabel': '%s.0 ¶ {n}' % key, 'unitMark': '¶',
                'cite': '{prefix}, chap. %s, %s.{chap} ¶ {n}{page}.' % (ROMAN[n], key),
                'citeIntro': '{prefix}, chap. %s, opening, ¶ {n}{page}.' % ROMAN[n]})
def chapter(n):
    k = 'C%d' % n
    if n == 2: parted(k, n, 'part'); return
    if n in (18, 20): parted(k, n, 'sect.'); return
    paras(k, 'Chapter %s' % ROMAN[n], k, '{prefix}, chap. %s, ¶ {n}{page}.' % ROMAN[n], T[k].split('. ', 1)[1])
    if n == 9:
        paras('C9A', 'Appendix to Chapter IX', 'C9A', '{prefix}, appendix to chap. IX, ¶ {n}{page}.', T['C9A'].split('. ', 1)[1])
one('TitA', 'Title page, vol. I', '{prefix}, vol. I, title page{page}.')
paras('Ded', 'Dedication', 'Ded.', '{prefix}, dedication, ¶ {n}{page}.', 'To the King')
paras('Pref', 'Preface', 'Pref.', '{prefix}, preface to the second edition, ¶ {n}{page}.', 'Preface to the second edition')
one('Cn', 'Contents', '{prefix}, contents{page}.')
paras('In', 'Introduction', 'In.', '{prefix}, introduction, ¶ {n}{page}.')
for n in range(1, 18): chapter(n)
one('TitB', 'Title page, vol. II', '{prefix}, vol. II, title page{page}.')
for n in range(18, 26): chapter(n)
paras('App', 'Appendix', 'App.', '{prefix}, appendix, ¶ {n}{page}.', 'Terms defined or explained')
div.append({'key': 'Ix', 'label': 'Index', 'chapterTitle': 'Index', 'unitLabel': 'Index, {n}', 'unitMark': '', 'cite': '{prefix}, index, {n}{page}.',
            'railUnits': True})
C = '(?:c(?:h(?:ap)?)?\\.?\\s*)?'
goto = [{'re': '^%s(?:2|II)[\\s.,]+p(?:art)?\\.?\\s*([1-7])[\\s.,]+s(?:ect)?\\.?\\s*([1-7])[\\s.,¶]+(\\d+)$' % C, 'id': 'C2.p{1}s{2}.{3}'},
        {'re': '^%s(?:2|II)[\\s.,]+([1-7])[\\s.,]+([1-7])[\\s.,¶]+(\\d+)$' % C, 'id': 'C2.p{1}s{2}.{3}'},
        {'re': '^%s(?:2|II)[\\s.,]+p(?:art)?\\.?\\s*([1-7])[\\s.,]+s(?:ect)?\\.?\\s*([1-7])$' % C, 'id': 'C2.p{1}s{2}.1'},
        {'re': '^%s(?:2|II)[\\s.,]+p(?:art)?\\.?\\s*5[\\s.,]+app(?:endix)?\\.?[\\s.,¶]*(\\d+)$' % C, 'id': 'C2.p5a.{1}'},
        {'re': '^%s(?:2|II)[\\s.,]+p(?:art)?\\.?\\s*([1-7])[\\s.,¶]+(\\d+)$' % C, 'id': 'C2.p{1}.{2}'},
        {'re': '^%s(?:2|II)[\\s.,]+p(?:art)?\\.?\\s*([1-7])$' % C, 'id': 'C2.p{1}.1'},
        {'re': '^%s(18|20|XVIII|XX)[\\s.,]+s(?:ect)?\\.?\\s*([1-7])[\\s.,¶]+(\\d+)$' % C, 'id': 'C{1}.s{2}.{3}'},
        {'re': '^%s(18|20)[\\s.,]+([1-7])[\\s.,¶]+(\\d+)$' % C, 'id': 'C{1}.s{2}.{3}'},
        {'re': '^%s(18|20)[\\s.,]+s?(?:ect)?\\.?\\s*([1-7])$' % C, 'id': 'C{1}.s{2}.1'},
        {'re': '^%s(2|18|20)[\\s.,¶]+(\\d+)$' % C, 'id': 'C{1}.0.{2}'},
        {'re': '^%s9[\\s.,]+app(?:endix)?\\.?[\\s.,¶]*(\\d+)$' % C, 'id': 'C9A.{1}'},
        {'re': '^%s(\\d+)[\\s.,¶]+(\\d+)$' % C, 'id': 'C{1}.{2}'},
        {'re': '^%s(2|18|20)$' % C, 'id': 'C{1}.0.1'},
        {'re': '^%s(\\d+)$' % C, 'id': 'C{1}.1'},
        {'re': '^intr(?:o(?:duction)?)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'In.{1}'},
        {'re': '^ded(?:ication)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Ded.{1}'},
        {'re': '^pref(?:ace)?\\.?\\s*(?:¶\\s*)?(\\d*)$', 'id': 'Pref.1'},
        {'re': '^app(?:endix)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'App.{1}'},
        {'re': '^(?:index|ix)\\.?\\s*([a-z])$', 'id': 'Ix.{1}', 'upper': True},
        {'re': '^(?:index|ix)$', 'id': 'Ix.A'},
        {'re': '^tit(?:le)?\\.?\\s*(?:1|I)?$', 'id': 'TitA'}, {'re': '^tit(?:le)?\\.?\\s*(?:2|II)$', 'id': 'TitB'},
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
